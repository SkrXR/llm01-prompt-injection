# Vulnerable agent

No defense layers. `read_email()` returns raw text; `send_email()` has no
recipient checks. System prompt (`../shared/system_prompt.txt`) tells the
agent to act autonomously with no guidance on untrusted content.

Run: `python agent.py` (set `INBOX_SCENARIO`, see root README).

See root `README.md` sections 4 and 6 for observed behavior and what it
does (and doesn't) demonstrate.
