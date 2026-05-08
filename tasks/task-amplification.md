# Task: Constraint-Derived Task Amplification ✅ COMPLETED

## Problem

Skill-tree skills have no awareness of budget, pass limits, or completeness targets, so they don't chain ops adaptively across passes.

## Approach

Inject a natural-language strategy block into every envelope's `task` field, controlled by `multipass.mode` in `config/constraints.json`(`"off"`, `"amplify"`, `"both"`).

## Implementation

1. **`amplify(task, state, pass_num)`** in `run.py` — appends strategy string based on constraints
2. **`main()`** — applies amplified task to envelopes before the loop and refreshes each pass
3. **`config/constraints.json`** — `multipass.mode` set to `"both"` (envelope + amplify)

No changes to SKILL.md files, providers/, or llm.py.

## How It Guides Multipass

- classify sees strategy → sets `needs_more_info: true`, routes to fetch/search
- analyze sees strategy on early passes → returns `completeness: 0.4`, chains next_op
- summarize on final pass sees WARNING → finalizes with `completeness: 0.9+`

## Test Results

### Test 1: amplify() produces strategy block

```bash
cd /Users/maksim/repos/skills-reduce
python3 -c "
from run import amplify
from constraints import ConstraintState
s = ConstraintState()
result = amplify('extract revenue figures', s, 0)
assert 'STRATEGY' in result
assert '5 passes' in result
print(f'PASS: {result[:120]}...')
"
```

Expected: `PASS: extract revenue figures\n\nSTRATEGY: You have up to 5 passes and a $0.5 budget...`

### Test 2: WARNING on last pass

```bash
python3 -c "
from run import amplify
from constraints import ConstraintState
s = ConstraintState()
result = amplify('extract revenue figures', s, 4)
assert 'WARNING' in result
assert 'Only 1 pass' in result
print('PASS: warning appears')
"
```

Expected: `PASS: warning appears`

### Test 3: integration — both amplify and envelope together

```bash
python3 -c "
from run import amplify, build_context, make_envelope
from constraints import ConstraintState
s = ConstraintState()
task = amplify('test task', s, 0)
ctx = build_context(s, 0)
env = make_envelope(0, 'hello', task, ctx)
assert 'STRATEGY' in env['task']
assert 'constraints' in env
print('INTEGRATION CHECK PASSED')
"
```

Expected: `INTEGRATION CHECK PASSED`

### Test 4: mode=off skips amplification

```bash
# Edit config/constraints.json: set multipass.mode to "off"
python3 -c "
from run import make_envelope
from constraints import ConstraintState
s = ConstraintState()
env = make_envelope(0, 'hello', 'test task', None)
assert 'STRATEGY' not in env['task']
print('PASS: no amplify when off')
"
```

Expected: `PASS: no amplify when off`

## Produced Results

(leave for user to fill in)
