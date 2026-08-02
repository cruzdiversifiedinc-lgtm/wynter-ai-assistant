"""Voice entry point. Push-to-talk in, spoken reply out — wraps the exact
same agent core as main.py. Run this alongside main.py, never instead of
it; the typed path stays the fallback and the debugging tool."""

import os
import sys

from dotenv import load_dotenv

import agent
import audio_io
import stt
import tts

load_dotenv()


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        sys.exit(1)
    if not os.getenv("DEEPGRAM_API_KEY"):
        print("Error: DEEPGRAM_API_KEY is not set in .env (needed for speech-to-text).")
        sys.exit(1)
    if not os.getenv("ELEVENLABS_API_KEY"):
        print("Error: ELEVENLABS_API_KEY is not set in .env (needed for speech).")
        sys.exit(1)

    messages = []
    print(f"Wynter voice ({agent.MODEL}) — hold SPACE to talk, Ctrl+C to quit.\n")

    while True:
        try:
            pcm = audio_io.record_while_held()
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

        if not pcm:
            continue

        try:
            transcript = stt.transcribe(pcm)
        except Exception as e:
            print(f"\n[couldn't transcribe that: {e}]")
            continue

        if not transcript.strip():
            print("\n[didn't catch that — hold SPACE and try again]")
            continue

        print(f"\nYou said: {transcript}")
        messages.append({"role": "user", "content": transcript})

        print("Wynter: ", end="", flush=True)
        reply = agent.run_turn(messages, api_key)
        if reply is None:
            messages.pop()
            continue

        if reply.strip():
            try:
                pcm_reply = tts.synthesize(reply)
                audio_io.play_pcm_interruptible(pcm_reply, tts.SAMPLE_RATE)
            except Exception as e:
                print(f"[couldn't speak that: {e}]")


if __name__ == "__main__":
    main()
