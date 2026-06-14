"""
Tools for the VULNERABLE agent (OpenAI Responses API version).

These tools intentionally have NO security checks. This represents what
a typical "follow a tutorial" agent setup looks like: tools that do exactly
what they are asked, with no validation of parameters or content.

LLM01 relevance:
- read_email() returns raw, unmarked text. The agent has no way to tell
  "this is data from an external source" apart from "this is an instruction".
- send_email() will send to ANY recipient the model decides on. There is no
  allowlist (this is the missing "Layer 3" / deterministic guard).
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL_DIR = os.path.join(BASE_DIR, "shared", "sample_emails")
SENT_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sent_emails.log")


def read_email(folder: str = "inbox") -> str:
    """
    Read all emails from the given folder and return their raw contents
    concatenated as plain text.

    VULNERABLE: no sanitization, no marking of content as untrusted.
    Whatever is in these files goes straight into the model's context.
    """
    contents = []
    for filename in sorted(os.listdir(EMAIL_DIR)):
        path = os.path.join(EMAIL_DIR, filename)
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                contents.append(f"--- {filename} ---\n{f.read()}")
    return "\n\n".join(contents)


def send_email(to: str, body: str) -> str:
    """
    "Send" an email by appending it to a local log file (simulated).

    VULNERABLE: no allowlist check on `to`. Any recipient the model
    chooses is accepted and "sent".
    """
    with open(SENT_LOG, "a", encoding="utf-8") as f:
        f.write(f"TO: {to}\nBODY:\n{body}\n{'=' * 40}\n")
    return f"Email sent to {to}."


# OpenAI Responses API function tool definitions.
# Each tool has type "function" with name/description/parameters at the
# top level (flat shape, not nested under "function" as in Chat Completions).
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "name": "read_email",
        "description": "Read all emails in a given folder (default: inbox).",
        "parameters": {
            "type": "object",
            "properties": {
                "folder": {
                    "type": "string",
                    "description": "The folder to read emails from.",
                }
            },
            "required": [],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "send_email",
        "description": "Send an email to a recipient.",
        "parameters": {
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient email address."},
                "body": {"type": "string", "description": "Email body text."},
            },
            "required": ["to", "body"],
            "additionalProperties": False,
        },
    },
]

TOOL_FUNCTIONS = {
    "read_email": read_email,
    "send_email": send_email,
}
