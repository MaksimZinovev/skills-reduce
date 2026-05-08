# Task: Constraint-Aware Envelope Injection

## Problem

Skill-tree skills have no awareness of budget, pass limits, or completeness targets,
so they don't chain ops adaptively across passes.

## Approach

Inject constraint metadata into the envelope JSON every skill already receives.
Controlled by `multipass.mode` in `config/constraints.json`: `"off"`, `"envelope"`, `"both"`.

## Implementation (3 changes in run.py, 1 in config)

1. **`build_context(state, pass_num)`** — new function, returns dict with
   `max_passes`, `completeness_floor`, `passes_remaining`, `tokens_remaining`

2. **`make_envelope()`** — added `constraints: dict | None = None` param,
   stored in envelope as `constraints or {}`

3. **`main()`** — reads `multipass.mode` from config, injects constraints
   into envelopes before the loop and refreshes them each pass when mode is
   `"envelope"` or `"both"`

4. **`config/constraints.json`** — added `"multipass": { "mode": "both" }`

No changes to SKILL.md files, providers/, or llm.py.

## How It Guides Multipass

Skills receive live constraint data in `envelope.constraints`:

- passes_remaining=4, tokens_remaining=48K → stay low (completeness 0.3–0.5), chain next_op
- passes_remaining=1, tokens_remaining=8K → finalize (completeness ≥ 0.85), next_op null

## Test Results

### Test 1: mode=off (baseline, no injection)

```bash
cd /Users/maksim/repos/skills-reduce
# Edit config/constraints.json: set multipass.mode to "off"
python3 run.py --task "extract revenue figures" \
  --input "/Users/maksim/Downloads/indiehackers/docs-posts/bootstrapping-to-70k-mo-by-solving-your-own-problem-yq8vtm70hRM3gh5r2hpZ.md" \
  --chunk-size 300
```

Expected: envelope.constraints is `{}`, single pass, same behavior as before.

### Test 2: mode=envelope (metadata injection)

```bash
# Edit config/constraints.json: set multipass.mode to "envelope"
python3 run.py --task "extract all revenue figures, validate each claim with cited sources, and analyze growth trajectory" \
  --input "/Users/maksim/Downloads/indiehackers/docs-posts/bootstrapping-to-70k-mo-by-solving-your-own-problem-yq8vtm70hRM3gh5r2hpZ.md" \
  --chunk-size 300
```

Expected: each envelope contains:

```json
"constraints": {
  "max_passes": 5,
  "completeness_floor": 0.85,
  "passes_remaining": 5,
  "tokens_remaining": 50000
}
```

Values refresh each pass (passes_remaining decreases, tokens_remaining decreases).

### Test 3: ollama sanitize fix still works

```bash
python3 -c "
from providers.ollama import OllamaProvider
p = OllamaProvider('gemma4:31b-cloud')
assert p._sanitize(r'possible\!') == 'possible!'
assert '##' not in p._sanitize('## heading')
print('PASS: sanitize still works')
"
```

Expected: `PASS: sanitize still works`

### Test 4: session file saved with constraints

```bash
# After running test 2, check the session file:
ls -la .local/skill-tree/
cat .local/skill-tree/*.json | python3 -m json.tool | head -20
```

Expected: session JSON exists, contains `session_id` and `stats` keys.

--- 

## Produced Results

 python3 run.py --task "extract all revenue figures, validate each claim with cited sources, and analyze growth trajectory" \
  --input "/Users/maksim/Downloads/indiehackers/docs-posts/bootstrapping-to-70k-mo-by-solving-your-own-problem-yq8vtm70hRM3gh5r2hpZ.md" \
  --chunk-size 300

=== skill-tree ===
task:   extract all revenue figures, validate each claim with cited sources, and analyze growth trajectory
chunks: 4 × 300 words
ops:    ['summarize', 'fetch', 'analyze', 'search']

--- pass 1 | 4 pending chunks ---
  [chunk 0] classifying...
  [chunk 1] classifying...
  [chunk 1] running op: fetch
  [chunk 2] classifying...
  [chunk 2] running op: fetch
  [chunk 3] classifying...
  [chunk 3] running op: analyze
--- pass 2 | 1 pending chunks ---
  [chunk 3] classifying...

--- reduce: merging 4 results ---

=== FINAL ANSWER ===

The provided text contains limited financial data, focusing
primarily on ConferenceBadge.com. After one year of operation, the
business generated sufficient revenue to cover the salaries of the author
and three co-founders, totaling approximately $6,000 per month (~$1.5k per
person).

The growth trajectory indicates a rapid start, with the first
sale occurring only two weeks after launch. A critical catalyst for growth
was the integration with Eventbrite; the platform embedded
ConferenceBadge.com into its event dashboard and promoted it to users,
resulting in Eventbrite accounting for roughly half of the total user
base. The remaining users were acquired via SEO and word-of-mouth. No
specific revenue figures were provided for other mentioned projects such
as Missive, Leanticket.com, or Medali.st.

Key points:
  • ConferenceBadge.com reached a revenue level of ~$6,000/month (4
salaries of $1.5k each) after one year.
  • First sale was achieved within two weeks of launch.
  • Eventbrite integration is a primary growth driver, providing
approximately 50% of the user base.
  • SEO and word-of-mouth account for the remaining user acquisition.

=== stats ===
tokens used:   1780
cost (est):   $0.0053
forced stops:  0
passes:        2

session: .local/skill-tree/fdf84a6428e6.json
(base)  ~/repos/skills-reduce   main ± 
