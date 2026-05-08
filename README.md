# skill-tree

Multi-pass content processing skill using SPLIT → MAP → REDUCE with
dynamic per-chunk routing and constraint enforcement.
No external dependencies. Works with any CLI-based LLM.

---

## Quick start

```bash
python run.py --task "summarize key findings" --input docs/report.txt
python run.py --task "find all payment terms" --input docs/contract.txt --chunk-size 300
python run.py --task "classify each review"   --input data/reviews.txt  --output results.json
```

---

## Folder structure

```
skill-tree/
├── config/
│   ├── llm.json          ← swap LLM backend here
│   ├── constraints.json  ← budget, passes, scorecard ceilings
│   └── operations.json   ← op name → SKILL.md path
├── skills/
│   ├── classify/SKILL.md ← extracts facts per chunk
│   ├── summarize/SKILL.md
│   ├── fetch/SKILL.md
│   ├── analyze/SKILL.md
│   ├── search/SKILL.md
│   └── reduce/SKILL.md   ← merges all results
├── run.py                ← orchestrator
├── llm.py                ← LLM CLI abstraction
└── constraints.py        ← constraint state tracker
```

---

## Swap LLM backend

Edit `config/llm.json`:

```json
{ "tool": "ollama", "model": "llama3.1", "flags": [] }
{ "tool": "claude", "model": "claude-sonnet-4-20250514", "flags": [] }
{ "tool": "openai", "model": "gpt-4.1", "flags": [] }
```

---

## Add a new operation

1. Create `skills/myop/SKILL.md` following the schema pattern in existing skills
2. Add one line to `config/operations.json`:
   ```json
   "myop": "skills/myop/SKILL.md"
   ```
3. Add routing logic in `run.py` → `route()` function if needed

---

## Tune constraints

Edit `config/constraints.json`:

```json
{
  "budget":    { "enabled": true,  "max_tokens": 50000, "max_cost_usd": 0.50 },
  "max_passes":{ "enabled": true,  "value": 5 },
  "scorecard": { "enabled": false, "completeness_floor": 0.85 }
}
```

Set `"enabled": false` to disable any mechanism independently.

---

## How it works

```
For each chunk (multi-pass until done or ceiling hit):

  check constraints          ← hard stop if budget/passes exceeded
  classify chunk             ← extract observable facts (cheap call)
  route facts → next_op      ← deterministic table in run.py
  call leaf skill            ← summarize / fetch / analyze / search
  read scorecard             ← leaf grades its own completeness
  update envelope            ← carry state to next pass if needed

When all chunks done → reduce → final answer
```

---

## Requirements

- Python 3.10+
- One of: `claude` CLI, `ollama` CLI, `openai` CLI installed and authenticated. Extend `llm.py` to add more.

Save this as task. Follow naming example of tasks/2026-05-07__task_1.md.
Include concise specific sections in task 3 Task,  Follow up questions (Q and A),  Approved implementation plan,
Relevant notes and evidence , Closest reusable, impacted code,  functions, files found,
Simplest solution (implementation) detail, Testable acceptance  criteria (in most cases from user perspective),
Test results (in most cases, exact command,  input, expected output).
Keep under 50 lines. Use clear, simple language,
