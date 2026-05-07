# skill-tree — Design Provenance

## Inspiration
Two ideas combined:
- **Self-contained AI Skills** — minimalist, portable, no dependencies,
  prompt instructions + optional script, easy to extend by adding files
- **λ-RLM** (lambda-calculus-LLM/lambda-RLM) — solves "long-context rot"
  by decomposing tasks into bounded leaf calls composed via fixed operators
  (SPLIT → MAP → REDUCE), shifting from exhaustive reading to disciplined reduction

Core borrowing from λ-RLM is **conceptual only** — no library used:
- Decompose before executing (plan first)
- Leaf calls never see full input (bounded context)
- Compose with a fixed operator decided at planning time

---

## Three Candidate Designs Explored

| Name | Mechanism | Score |
|------|-----------|-------|
| skill-phi | SPLIT→MAP→REDUCE, operator in prompt header | 7/10 |
| skill-fold | Register accumulator passed between calls | 6/10 |
| **skill-tree** | Folder hierarchy = control flow, chosen | 8/10 |

skill-tree won because structure lives outside the prompt —
control flow holds even if model reasoning wavers.

---

## Key Design Decisions

**Sessions**: Each leaf call = fresh `messages[]` array.
True isolation only when run.py executes outside chat (bash tool or terminal).
Claude Code's bash tool is the bridge — stays in UI, spawns isolated API calls.

**Routing**: Classify skill extracts observable facts only (yes/no).
Deterministic `route()` table in run.py maps facts → next_op.
Model never decides routing. Script decides. Model answers.

**Constraints**: Three mechanisms, independently enable/disable:
- Idea 1 (budget ceiling) — hard stop before any call
- Idea 2 (scorecard) — leaf grades its own completeness
- Max passes — global iteration ceiling

**Multi-pass**: Envelope pattern solves branching without agent loop.
Each chunk carries its own state dict across passes.
Only the envelope (~50 tokens) carries forward, never prior raw content.
