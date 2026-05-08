#!/usr/bin/env python3
"""
run.py — skill-tree orchestrator
Usage: python run.py --task "your task" --input file.txt [--chunk-size 500]
"""

import argparse
import json
import uuid
from pathlib import Path

import llm
from constraints import ConstraintState


# ── config loaders ────────────────────────────────────────────────────────────


def load_ops() -> dict:
    raw = json.loads(Path("config/operations.json").read_text())
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def load_skill(path: str) -> str:
    return Path(path).read_text()


def load_special(key: str) -> str:
    ops = json.loads(Path("config/operations.json").read_text())
    return Path(ops[key]).read_text()


# ── routing: facts → next_op ──────────────────────────────────────────────────


def route(facts: dict, ops: dict) -> str | None:
    """
    Deterministic routing table.
    Maps classify facts → operation name.
    Edit this function to change routing logic.
    """
    if facts.get("is_complete"):
        return None
    if facts.get("has_references") and "fetch" in ops:
        return "fetch"
    if facts.get("has_numbers") and not facts.get("is_complete") and "analyze" in ops:
        return "analyze"
    if facts.get("needs_more_info") and "search" in ops:
        return "search"
    if "summarize" in ops:
        return "summarize"
    return None


# ── chunking ──────────────────────────────────────────────────────────────────


def split_input(text: str, chunk_size: int) -> list[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i : i + chunk_size]))
    return chunks


# ── envelope helpers ──────────────────────────────────────────────────────────


def build_context(state: ConstraintState, pass_num: int) -> dict:
    """Build constraint metadata for envelope injection."""
    return {
        "max_passes": state.max_passes,
        "completeness_floor": state.floor,
        "passes_remaining": state.max_passes - pass_num,
        "tokens_remaining": state.max_tokens - state.tokens_used,
    }


def amplify(task: str, state: ConstraintState, pass_num: int = 0) -> str:
    """Derive multipass strategy from constraints and inject into task."""
    floor = state.floor
    max_p = state.max_passes
    cost = state.max_cost
    remaining = state.max_passes - pass_num

    strategy = (
        f"STRATEGY: You have up to {max_p} passes and a ${cost} budget. "
        f"Completeness target is {floor}. "
    )

    if max_p >= 3:
        strategy += (
            "Early passes (1-2): flag incomplete findings aggressively "
            "(completeness 0.3-0.5) and chain ops via next_op. "
            "Mid passes (3-4): consolidate (completeness 0.6-0.8). "
            "Final pass: finalize (completeness >= 0.85). "
        )
    else:
        strategy += (
            "You have few passes. Be thorough each pass. "
            "Aim for completeness >= 0.7 on first pass. "
        )

    if remaining <= 1:
        strategy += (
            f"WARNING: Only {remaining} pass(es) remaining. "
            "Finalize now — set completeness >= 0.85 and next_op to null. "
        )

    return f"{task}\n\n{strategy}"


def make_envelope(chunk_id: int, chunk: str, task: str,
                  constraints: dict | None = None) -> dict:
    return {
        "chunk_id": chunk_id,
        "task": task,
        "chunk": chunk,
        "result": None,
        "status": "pending",
        "next_op": None,
        "passes_done": 0,
        "constraints": constraints or {},
    }


# ── single chunk pass ─────────────────────────────────────────────────────────


def process_chunk(
    envelope: dict, ops: dict, classify_skill: str, state: ConstraintState
) -> dict:

    # hard ceilings check
    if not state.budget_ok():
        print(
            f"  [chunk {envelope['chunk_id']}] budget ceiling — forcing done",
            flush=True,
        )
        state.force_stop()
        envelope["status"] = "done"
        return envelope

    if not state.passes_ok(envelope["passes_done"]):
        print(
            f"  [chunk {envelope['chunk_id']}] max passes reached — forcing done",
            flush=True,
        )
        state.force_stop()
        envelope["status"] = "done"
        return envelope

    # classify
    print(f"  [chunk {envelope['chunk_id']}] classifying...", flush=True)
    facts = llm.call_json(classify_skill, json.dumps(envelope))
    state.consume(facts.get("tokens_used", 100))  # fallback estimate

    # route
    next_op = route(facts, ops)
    if next_op is None:
        envelope["status"] = "done"
        return envelope

    # execute leaf skill
    print(f"  [chunk {envelope['chunk_id']}] running op: {next_op}", flush=True)
    skill_text = load_skill(ops[next_op])
    result = llm.call_json(skill_text, json.dumps(envelope))

    # read scorecard
    scorecard = result.get("scorecard", {})
    tokens = scorecard.get("tokens_used", 200)
    state.consume(tokens)

    # update envelope
    envelope["result"] = result
    envelope["next_op"] = scorecard.get("next_op")
    envelope["passes_done"] += 1

    # scorecard done check
    if state.scorecard_done(scorecard):
        envelope["status"] = "done"
    elif scorecard.get("next_op") is None:
        envelope["status"] = "done"

    return envelope


# ── main loop ─────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="skill-tree orchestrator")
    parser.add_argument("--task", required=True, help="Task description")
    parser.add_argument("--input", required=True, help="Input text file")
    parser.add_argument(
        "--chunk-size", type=int, default=500, help="Words per chunk (default: 500)"
    )
    parser.add_argument("--output", default=None, help="Save final answer to file")
    args = parser.parse_args()

    # load
    ops = load_ops()
    classify_skill = load_special("_classify")
    reduce_skill = load_special("_reduce")
    state = ConstraintState()
    multipass_mode = json.loads(
        Path("config/constraints.json").read_text()
    ).get("multipass", {}).get("mode", "off")

    text = Path(args.input).read_text()
    chunks = split_input(text, args.chunk_size)

    print("\n=== skill-tree ===", flush=True)
    print(f"task:   {args.task}", flush=True)
    print(f"chunks: {len(chunks)} × {args.chunk_size} words", flush=True)
    print(f"ops:    {list(ops.keys())}\n", flush=True)

    # build envelopes
    constraints = build_context(state, 0) if multipass_mode in ("envelope", "both") else None
    task_str = amplify(args.task, state) if multipass_mode in ("amplify", "both") else args.task
    queue = [make_envelope(i, c, task_str, constraints) for i, c in enumerate(chunks)]

    # multi-pass loop
    pass_num = 0
    while any(e["status"] != "done" for e in queue):
        if not state.passes_ok(pass_num):
            print(f"\n[pass limit reached at pass {pass_num}]", flush=True)
            for e in queue:
                if e["status"] != "done":
                    state.force_stop()
                    e["status"] = "done"
            break

        pending = [e for e in queue if e["status"] != "done"]
        print(
            f"--- pass {pass_num + 1} | {len(pending)} pending chunks ---", flush=True
        )

        if multipass_mode in ("envelope", "both"):
            ctx = build_context(state, pass_num)
            for e in pending:
                e["constraints"] = ctx

        if multipass_mode in ("amplify", "both"):
            task_str = amplify(args.task, state, pass_num)
            for e in pending:
                e["task"] = task_str

        for envelope in pending:
            process_chunk(envelope, ops, classify_skill, state)

        pass_num += 1

    # reduce
    print(f"\n--- reduce: merging {len(queue)} results ---", flush=True)
    reduce_input = {
        "task": args.task,
        "results": [{"chunk_id": e["chunk_id"], "result": e["result"]} for e in queue],
        "forced_stops": state.forced_stops,
    }
    final = llm.call_json(reduce_skill, json.dumps(reduce_input))

    # output
    print("\n=== FINAL ANSWER ===\n", flush=True)
    print(final.get("answer", json.dumps(final, indent=2)), flush=True)

    if final.get("key_points"):
        print("\nKey points:", flush=True)
        for p in final["key_points"]:
            print(f"  • {p}", flush=True)

    stats = state.summary()
    print("\n=== stats ===", flush=True)
    print(f"tokens used:   {stats['tokens_used']}", flush=True)
    print(f"cost (est):   ${stats['cost_usd']}", flush=True)
    print(f"forced stops:  {stats['forced_stops']}", flush=True)
    print(f"passes:        {pass_num}", flush=True)

    # always write session to .local/skill-tree/{session_id}
    session_id = uuid.uuid4().hex[:12]
    session_dir = Path(".local/skill-tree")
    session_dir.mkdir(parents=True, exist_ok=True)
    out = {"answer": final, "stats": stats, "session_id": session_id}
    session_path = session_dir / f"{session_id}.json"
    session_path.write_text(json.dumps(out, indent=2))
    print(f"\nsession: {session_path}", flush=True)

    if args.output:
        Path(args.output).write_text(json.dumps(out, indent=2))
        print(f"saved to  {args.output}", flush=True)


if __name__ == "__main__":
    main()
