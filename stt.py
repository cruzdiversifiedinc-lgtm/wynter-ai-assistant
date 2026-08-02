"""Speech-to-text seam. Wraps Deepgram's prerecorded REST API — swap
providers later by changing only this file."""

import io
import os
import wave

import requests

SAMPLE_RATE = 16000


def _to_wav(pcm_bytes, sample_rate=SAMPLE_RATE):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)  # int16
        wav.setframerate(sample_rate)
        wav.writeframes(pcm_bytes)
    return buf.getvalue()


def transcribe(pcm_bytes, sample_rate=SAMPLE_RATE):
    """Send recorded int16 PCM audio to Deepgram, return the transcript
    (empty string if nothing was understood)."""
    api_key = os.getenv("DEEPGRAM_API_KEY")
    if not api_key:
        raise RuntimeError("DEEPGRAM_API_KEY is not set in .env")

    resp = requests.post(
        "https://api.deepgram.com/v1/listen",
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "audio/wav",
        },
        params={"model": "nova-2", "smart_format": "true"},
        data=_to_wav(pcm_bytes, sample_rate),
        timeout=30,
    )
    resp.raise_for_status()
    result = resp.json()
    try:
        return result["results"]["channels"][0]["alternatives"][0]["transcript"]
    except (KeyError, IndexError):
        return ""
