import os
import sys

from dotenv import load_dotenv

import agent

load_dotenv()


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    messages = []

    print(f"Wynter ({agent.MODEL}) — type 'exit' or 'quit' to leave.\n")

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
        reply = agent.run_turn(messages, api_key)
        if reply is None:
            messages.pop()


if __name__ == "__main__":
    main()
