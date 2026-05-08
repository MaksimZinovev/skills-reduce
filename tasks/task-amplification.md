# Task: Constraint-Derived Task Amplification

## Problem

Skill-tree runs single-pass by default. The classify/analyze/fetch/search skills have no awareness of budget, pass limits, or completeness targets, so they don't chain ops adaptively.

## Approach

Read `constraints.json` at startup and generate a task-specific instruction block that gets prepended to every skill prompt. The instruction block is computed once from constraints and the original task, then injected via a new `amplify()` function. LLMs follow explicit natural-language instructions better than implicit numeric thresholds.

## Implementation

### 1. Add `amplify()` function in `run.py`

```python
def amplify(task: str, state: ConstraintState, pass_num: int = 0) -> str:
    """Derive multipass strategy from constraints and inject into task."""
    floor = state.floor
    max_p = state.max_passes
    budget = state.max_tokens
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
```

### 2. Replace raw task with amplified task in `main()`

```python
# Build envelopes with amplified task
amplified_task = amplify(args.task, state)
queue = [make_envelope(i, c, amplified_task) for i, c in enumerate(chunks)]
```

### 3. Re-amplify each pass (passes_remaining changes)

```python
# Inside the pass loop, refresh the task for pending envelopes
amplified_task = amplify(args.task, state, pass_num)
for envelope in pending:
    envelope["task"] = amplified_task
```

## How It Guides Multipass

The amplified task flows through every skill automatically:

- **classify** sees: "You have up to 5 passes... Early passes: flag incomplete, chain ops"
  → more likely to set `needs_more_info: true`, `is_complete: false`
  → routes to fetch/search instead of summarize

- **analyze** sees: "completeness 0.3–0.5 on early passes, chain via next_op"
  → returns `completeness: 0.4`, `next_op: "fetch"` → triggers another pass

- **fetch/search** sees: "Mid passes: consolidate (0.6–0.8)"
  → returns `completeness: 0.7`, `next_op: "summarize"` → one more pass

- **summarize** on final pass sees: "finalize (>= 0.85)"
  → returns `completeness: 0.9`, `next_op: null` → done

The strategy is in natural language that the LLM interprets directly, not structured metadata.

## Trade-offs

- **Pro**: LLMs follow explicit instructions better than implicit numeric thresholds
- **Con**: Adds ~100 tokens per call to every skill prompt
- **Pro**: No changes to SKILL.md templates or envelope schema
- **Con**: Strategy is static per pass — doesn't adapt per-chunk

## Testing

Use a task that demands multi-step reasoning:

```bash
python3 run.py \
  --task "extract all revenue figures, validate each claim with cited sources, and analyze growth trajectory" \
  --input "path/to/article.md" \
  --chunk-size 300
```

Expected behavior: chunks chain through fetch → analyze → summarize over 2–3 passes, with scorecards that intentionally stay below 0.85 completeness on early passes.
