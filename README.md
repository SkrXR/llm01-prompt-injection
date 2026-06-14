![Autorea](assets/autorea-banner.png)

# LLM01 - Prompt Injection

**Autorea Security Lab** | OWASP LLM01 demo: a vulnerable email agent vs. a
fixed one with three defense layers, built from scratch with the raw
OpenAI API (no frameworks).

![Three defense layers diagram](assets/three-layers.png)

## TL;DR

An autonomous email agent reads an inbox and acts without asking first -
realistic for low-effort automation. An injected email convinces the
**vulnerable** agent to autonomously email an unverified sender. The
**fixed** agent adds three layers (instruction rules, an isolated
"quarantine" model, and a hardcoded recipient allowlist) - the same
attempt gets blocked, with zero per-attack code changes.

`We reduce risk, we don't eliminate it.` Layers 1-2 are still LLMs and
remain probabilistic; Layer 3 (plain Python, allowlist) is the one hard
guarantee. See [`DOCS.md`](DOCS.md) for the full writeup, including honest
limitations and the real-world reference (EchoLeak / CVE-2025-32711).

## Quick start

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in OPENAI_API_KEY
export OPENAI_API_KEY=sk-...

cd vulnerable && python agent.py   # or: cd fixed && python agent.py
```

Sent (simulated) emails land in `sent_emails.log` per run - delete it
before each run to evaluate runs independently.

## Repo structure

```
shared/           system prompt + sample inbox (1 normal + 1 injection email)
vulnerable/       no defense layers
fixed/            agent.py (layer 1), quarantine.py (layer 2), guards.py (layer 3)
DOCS.md           full writeup: concept, layers, results, limitations
```

## Series

Part of a 20-repo series covering the OWASP Top 10 for LLMs + Top 10
Agentic Applications. Next up: ASI02 (Tool Misuse & Exploitation), building
directly on `guards.py`'s allowlist pattern.
