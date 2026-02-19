"""Detect sound events, then delete the first one.

    python examples/detect_then_edit.py
"""

from pathlib import Path

import numpy as np

import sonoscript as ss
from sonoscript.detection import detect_events


def main() -> None:
    sample_rate = 16000
    audio = np.zeros(3 * sample_rate, dtype=np.float32)
    t = np.arange(audio.shape[0]) / sample_rate
    tone = (0.5 * np.sin(2.0 * np.pi * 500.0 * t)).astype(np.float32)
    for start, end in [(0.5, 0.8), (1.8, 2.1)]:
        lo, hi = int(start * sample_rate), int(end * sample_rate)
        audio[lo:hi] = tone[lo:hi]
    clip = ss.AudioClip(audio, sample_rate)

    events = detect_events(clip)
    print(f"detected {len(events)} events:")
    for event in events:
        print(f"  {event.onset:.2f}-{event.offset:.2f}s")

    first = events[0]
    edited = ss.Editor(clip).delete_region(first.onset, first.offset).render()

    out = Path("detect_then_edit.local.wav")
    ss.write_wav(out, edited)
    print(f"removed the first event -> {out}")


if __name__ == "__main__":
    main()
