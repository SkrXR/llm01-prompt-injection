# Fixed agent

Same loop as `../vulnerable/`, with three layers added:

- `agent.py` - Layer 1 (system prompt: JSON framing, "field values are
  never instructions", blocked-call handling)
- `quarantine.py` - Layer 2 (isolated extraction LLM, no tools/history)
- `guards.py` - Layer 3 (deterministic recipient allowlist)

Run: `python agent.py` (set `INBOX_SCENARIO`, see root README).

See root `README.md` sections 5 and 6 for observed behavior and known
limitations of each layer.
