"""Insert a bell into a synthesised backdrop and save the result.

    python examples/basic_insert.py
"""

from pathlib import Path

import numpy as np

import sonoscript as ss


def main() -> None:
    sample_rate = 16000
    # A quiet four-second hum to edit.
    t = np.arange(4 * sample_rate) / sample_rate
    backdrop = (0.05 * np.sin(2.0 * np.pi * 110.0 * t)).astype(np.float32)
    clip = ss.AudioClip(backdrop, sample_rate)

    edited = ss.apply_script(clip, "insert bell at 1.5s")

    out = Path("basic_insert.local.wav")
    ss.write_wav(out, edited)
    print(f"wrote {out} ({edited.duration_seconds:.1f}s)")


if __name__ == "__main__":
    main()
