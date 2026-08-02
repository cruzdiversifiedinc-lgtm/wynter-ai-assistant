import os
import sys

from dotenv import load_dotenv

import provider

load_dotenv()

MODEL = os.getenv("WYNTER_MODEL", "claude-sonnet-5")
SYSTEM_PROMPT = os.getenv(
    "WYNTER_SYSTEM_PROMPT",
    "You are Wynter, Wesley's business assistant. You're warm, funny, and "
    "playful, but always plain-spoken and brief — never stiff or corporate. "
    "You help run the business: automation, marketing, sales, and tracking "
    "progress toward $1M in revenue.",
)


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
        reply = ""
        try:
            for chunk in provider.stream_reply(messages, SYSTEM_PROMPT, MODEL, api_key):
                print(chunk, end="", flush=True)
                reply += chunk
        except Exception as e:
            print(f"\n[Wynter hit a snag talking to the model: {e}]")
            messages.pop()
            continue

        print("\n")
        messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
