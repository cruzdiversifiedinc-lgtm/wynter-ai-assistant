"""Text-to-speech seam. Wraps ElevenLabs' REST API and returns raw PCM
audio, ready to play — swap providers later by changing only this file.

v1 is not sentence-streamed (it waits for the full audio before returning);
the AGENT.md checklist notes streaming playback as a follow-up once this
simpler path is proven to work.
"""

import os

import requests

DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # ElevenLabs' "Rachel" preset voice
SAMPLE_RATE = 16000


def synthesize(text):
    """Send text to ElevenLabs, return raw int16 PCM audio bytes at
    SAMPLE_RATE."""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set in .env")
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", DEFAULT_VOICE_ID)

    resp = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        params={"output_format": f"pcm_{SAMPLE_RATE}"},
        json={"text": text, "model_id": "eleven_turbo_v2_5"},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.content
