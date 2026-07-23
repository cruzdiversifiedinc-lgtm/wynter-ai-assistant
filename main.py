import os
import sys

from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

MODEL = os.getenv("WYNTER_MODEL", "claude-sonnet-5")
SYSTEM_PROMPT = os.getenv("WYNTER_SYSTEM_PROMPT", "You are Wynter, a helpful AI assistant.")


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    client = Anthropic(api_key=api_key)
    messages = []

    print(f"Wynter AI Assistant ({MODEL}) — type 'exit' or 'quit' to leave.\n")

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
            with client.messages.stream(
                model=MODEL,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    print(text, end="", flush=True)
                    reply += text
        except Exception as e:
            print(f"\n[Error: {e}]")
            messages.pop()
            continue

        print("\n")
        messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
