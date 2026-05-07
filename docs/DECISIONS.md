# skill-tree — Preferences & Open Questions

## Stated Preferences
- Python 3.10+, built-ins only, no external libraries
- CLI-based LLM calls (abstracted, any backend)
- Modular: new op = new SKILL.md + one config line, no code change
- Config files for all tuneable settings
- Optimized for weaker models (GPT-4.1 level) — short prompts, JSON only,
  yes/no facts in classify, no ambiguous instructions
- Concise over complete — avoid over-engineering

## Explicit Non-Goals
- No retry logic
- No async / parallel calls
- No caching between runs
- No web fetching in fetch skill (LLM-only resolution)
- No lambda-RLM library or any external dependency

## Ceiling: Where Skills End, Agents Begin
skill-tree handles branching when task types are known at design time
but which branch each chunk needs is decided dynamically at runtime.

It breaks when:
- Chunk A result needed before chunk B can start (cross-chunk dependency)
- Task types are unknown until mid-execution
- Truly open-ended chains where step N+1 cannot be anticipated
→ those cases require a full agent loop (lambda-RLM library earns its place)

## Open Questions
- Parallel leaf calls: safe to add `concurrent.futures` if speed matters?
- Cross-chunk dependencies: envelope could carry a shared_context dict —
  not implemented, would add complexity
- Retry on JSON parse fail: currently retries once — enough for GPT-4.1?
- Token counting: currently uses LLM self-reported estimates —
  replace with tiktoken if accuracy matters (adds one dependency)
