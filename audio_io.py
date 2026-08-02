"""Push-to-talk capture and interruptible playback — the plumbing behind
voice.py's ears and mouth. Push-to-talk means we never have to guess when
Wesley started or finished talking."""

import threading

import numpy as np
import sounddevice as sd
from pynput import keyboard

SAMPLE_RATE = 16000
PUSH_TO_TALK_KEY = keyboard.Key.space


def record_while_held(key=PUSH_TO_TALK_KEY):
    """Block until `key` is pressed, record until it's released, and return
    the recording as int16 PCM bytes at SAMPLE_RATE (empty bytes if nothing
    was captured)."""
    frames = []
    recording = threading.Event()
    released = threading.Event()

    def on_press(pressed_key):
        if pressed_key == key:
            recording.set()

    def on_release(released_key):
        if released_key == key:
            released.set()
            return False  # stop the listener

    def callback(indata, frame_count, time_info, status):
        if recording.is_set():
            frames.append(indata.copy())

    print("\n[hold SPACE to talk]", end="", flush=True)
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16", callback=callback):
        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            listener.join()

    if not frames:
        return b""
    return np.concatenate(frames, axis=0).tobytes()


def play_pcm_interruptible(pcm_bytes, sample_rate, key=PUSH_TO_TALK_KEY):
    """Play raw int16 PCM audio, stopping immediately if `key` is pressed
    again (barge-in). Returns True if playback was interrupted."""
    audio = np.frombuffer(pcm_bytes, dtype="int16")
    duration = len(audio) / sample_rate
    stop_flag = threading.Event()

    def on_press(pressed_key):
        if pressed_key == key:
            stop_flag.set()
            return False

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    sd.play(audio, sample_rate)
    elapsed = 0.0
    step = 0.05
    while elapsed < duration and not stop_flag.is_set():
        sd.sleep(int(step * 1000))
        elapsed += step
    sd.stop()
    listener.stop()

    if stop_flag.is_set():
        print("\n[interrupted]")
    return stop_flag.is_set()
