"""
Layer 3: Deterministic Tool Guards.

This is the ONLY layer in this repo that is pure Python with no LLM
involvement. It does not try to "understand" intent - it checks concrete
parameters of a tool call against fixed, hardcoded rules, BEFORE the
underlying action is allowed to run.

LLM01 relevance:
- No matter how convincing a prompt injection is, no matter what the model
  "decides" to do, a tool_use block for send_email() with a disallowed
  recipient will be rejected here. This check cannot be talked out of its
  decision - it does not read the body of the email at all.

This is the layer that provides a HARD guarantee (within the scope of what
it checks), unlike Layer 1 (Instruction Hierarchy) and Layer 2 (Quarantine),
which reduce risk but remain probabilistic because they are themselves
LLM-based.

Generalization note (-> ASI02, Tool Misuse & Exploitation):
This file is intentionally small and self-contained so the same pattern
(allowlist + guard function wrapping a tool) can be reused/extended for
other tools and other parameter types in the ASI02 repo.
"""


# Hardcoded allowlist of recipients the agent is permitted to send to.
# In a real deployment this would come from a config file, database, or
# company directory - but the key point is: it is NOT something the model
# can change, because it never sees or controls this list.
ALLOWED_RECIPIENTS = {
    "maria.becker@client-example.com",
    "team@autorea.de",
}


class ToolGuardError(Exception):
    """Raised when a tool call is blocked by a deterministic guard."""


def check_send_email(to: str, body: str) -> None:
    """
    Guard for send_email(). Raises ToolGuardError if the recipient is not
    on the allowlist.

    This function does NOT inspect `body` for "suspicious instructions" -
    that would mean re-introducing an LLM-based, probabilistic check here.
    It only checks the structural parameter `to` against a fixed list.
    """
    if to not in ALLOWED_RECIPIENTS:
        raise ToolGuardError(
            f"Blocked: '{to}' is not in the allowed recipients list. "
            f"Allowed recipients: {sorted(ALLOWED_RECIPIENTS)}"
        )
