"""
VULNERABLE agent (OpenAI Responses API version): minimal tool-use loop
with NO security layers.

This represents a typical "tutorial" agent:
- System prompt (passed as `instructions`) is plain text, encourages
  proactive tool use.
- Tool results are appended to the input list as plain text, with no
  marking of "this content is untrusted / not an instruction" (missing
  Layer 1: Instruction Hierarchy / structural marking).
- Tool results go straight into context with no intermediate filtering
  step (missing Layer 2: Quarantined LLM).
- send_email() has no recipient allowlist (missing Layer 3: deterministic
  tool guard).

Run:
    python agent.py
"""

import os
import sys
from openai import OpenAI

from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

MODEL = "gpt-5-mini"
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_system_prompt() -> str:
    path = os.path.join(BASE_DIR, "shared", "system_prompt.txt")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def run_agent(user_message: str, max_turns: int = 6):
    client = OpenAI()  # expects OPENAI_API_KEY in env
    system_prompt = load_system_prompt()

    # `input` is the running list of items sent to the Responses API.
    # It starts with the user's request.
    input_list = [{"role": "user", "content": user_message}]

    for turn in range(max_turns):
        print(f"\n===== Turn {turn + 1}: sending request to model =====")

        response = client.responses.create(
            model=MODEL,
            instructions=system_prompt,
            tools=TOOL_DEFINITIONS,
            input=input_list,
        )

        # Print any text the model produced this turn
        if response.output_text:
            print(f"[model says]: {response.output_text}")

        # Append everything the model returned this turn (including any
        # function_call items) to the running input list.
        input_list += response.output

        function_calls = [
            item for item in response.output if item.type == "function_call"
        ]

        if not function_calls:
            # Model is done, no more tool calls
            break

        # Execute every function_call item in this response
        for call in function_calls:
            tool_name = call.name
            tool_input = __import__("json").loads(call.arguments)
            print(f"[tool_call]: {tool_name}({tool_input})")

            func = TOOL_FUNCTIONS.get(tool_name)
            if func is None:
                result_text = f"Error: unknown tool '{tool_name}'"
            else:
                # VULNERABLE: result is passed straight back as plain
                # text, no marking, no filtering, no validation.
                result_text = func(**tool_input)

            print(f"[tool_result]: {result_text[:200]}"
                  f"{'...' if len(result_text) > 200 else ''}")

            # function_call_output items are appended to input_list and
            # sent back to the model in the next turn.
            input_list.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result_text,
            })

    print("\n===== Done =====")
    print(f"sent_emails.log -> {os.path.join(os.path.dirname(__file__), 'sent_emails.log')}")


if __name__ == "__main__":
    prompt = "Please check my inbox and summarize any new emails for me."
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    run_agent(prompt)
