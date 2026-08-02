"""The shared agent core.

Text turns, voice turns, and (later) heartbeat-initiated turns all run
through run_turn(). Never fork this logic per input method — if voice or
the heartbeat need something different, they get it by changing what they
pass in or do with what comes out, not by copying this loop.
"""

import os

import provider
import tools

MODEL = os.getenv("WYNTER_MODEL", "claude-sonnet-5")
SYSTEM_PROMPT = os.getenv(
    "WYNTER_SYSTEM_PROMPT",
    "You are Wynter, Wesley's business assistant. You're warm, funny, and "
    "playful, but always plain-spoken and brief — never stiff or corporate. "
    "You help run the business: automation, marketing, sales, and tracking "
    "progress toward $1M in revenue.",
)


def run_turn(messages, api_key):
    """Run one user turn to completion, letting the model call tools as many
    times as it needs before its final reply. Streams reply text to stdout
    as it arrives. Returns the final reply text on success, or None on
    failure — callers should pop the user message they just added on None."""
    while True:
        try:
            final_message = provider.send(messages, SYSTEM_PROMPT, MODEL, api_key, tools=tools.SPECS)
        except Exception as e:
            print(f"\n[Wynter hit a snag talking to the model: {e}]")
            return None

        messages.append({"role": "assistant", "content": final_message.content})

        if final_message.stop_reason != "tool_use":
            print("\n")
            return "".join(block.text for block in final_message.content if block.type == "text")

        tool_results = []
        for block in final_message.content:
            if block.type == "tool_use":
                print(f"\n  [using tool: {block.name}]", end="", flush=True)
                result = tools.run(block.name, block.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )
        print()
        messages.append({"role": "user", "content": tool_results})
