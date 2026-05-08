# Task: Constraint-Aware Envelope Injection

## Problem

Skill-tree runs single-pass by default. The classify/analyze/fetch/search skills have no awareness of budget, pass limits, or completeness targets, so they don't chain ops adaptively.

## Approach

Inject constraint-derived metadata directly into the envelope JSON that every skill already receives. Zero changes to SKILL.md templates — each skill reads `envelope.constraints` and uses it to shape scorecard decisions.

## Implementation

### 1. Modify `make_envelope()` in `run.py`

Add a `constraints` dict that gets refreshed each pass:

```python
def make_envelope(chunk_id: int, chunk: str, task: str,
                  constraints: dict | None = None) -> dict:
    return {
        "chunk_id":    chunk_id,
        "task":        task,
        "chunk":       chunk,
        "result":      None,
        "status":      "pending",
        "next_op":     None,
        "passes_done": 0,
        "constraints": constraints or {},     # ← new
    }
```

### 2. Build constraint metadata in `main()`

After loading `ConstraintState`, build the metadata dict before the loop:

```python
def build_constraints(state: ConstraintState, pass_num: int) -> dict:
    return {
        "max_passes":        state.max_passes,
        "completeness_floor": state.floor,
        "tokens_remaining":   state.max_tokens - state.tokens_used,
        "passes_remaining":   state.max_passes - pass_num,
    }
```

### 3. Inject into envelopes and refresh each pass

```python
# Before the loop
constraints = build_constraints(state, 0)
queue = [make_envelope(i, c, args.task, constraints)
         for i, c in enumerate(chunks)]

# Inside the pass loop, before processing pending chunks
constraints = build_constraints(state, pass_num)
for envelope in pending:
    envelope["constraints"] = constraints
```

## How It Guides Multipass

Each skill receives the envelope with live constraint data:

- **Early passes** (passes_remaining >= 3, tokens_remaining high):
  LLM sees budget is plentiful → sets `completeness: 0.3–0.5`, chains `next_op: "analyze"`
- **Mid passes** (passes_remaining 1–2):
  LLM sees budget tightening → sets `completeness: 0.6–0.8`, chains one more op
- **Final pass** (passes_remaining 0):
  LLM sees no room left → sets `completeness: 0.9+`, `next_op: null`

The `completeness_floor` from constraints.json becomes a target skills steer toward, not a gate they trip over.

## What NOT to Change

- No modifications to any `SKILL.md` files
- No changes to `llm.py`, `providers/`, or `constraints.py`
- The classify/analyze/fetch/search skills already read the full envelope — they just gain a new field

## Testing

Use a task that demands multi-step reasoning:

```bash
python3 run.py \
  --task "extract all revenue figures, validate each claim with cited sources, and analyze growth trajectory" \
  --input "path/to/article.md" \
  --chunk-size 300
```

Expected behavior: chunks with numbers + references route fetch → analyze over 2–3 passes, with scorecards that intentionally stay below 0.85 completeness on early passes.
