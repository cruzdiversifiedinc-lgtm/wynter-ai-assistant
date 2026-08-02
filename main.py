import os
import sys

from dotenv import load_dotenv

import provider
import tools

load_dotenv()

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
    times as it needs before giving its final reply."""
    while True:
        try:
            final_message = provider.send(messages, SYSTEM_PROMPT, MODEL, api_key, tools=tools.SPECS)
        except Exception as e:
            print(f"\n[Wynter hit a snag talking to the model: {e}]")
            return False

        messages.append({"role": "assistant", "content": final_message.content})

        if final_message.stop_reason != "tool_use":
            print("\n")
            return True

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


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    messages = []

    print(f"Wynter ({MODEL}) — type 'exit' or 'quit' to leave.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        print("Wynter: ", end="", flush=True)
        if not run_turn(messages, api_key):
            messages.pop()


if __name__ == "__main__":
    main()
