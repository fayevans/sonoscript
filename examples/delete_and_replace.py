"""Delete one region and replace another, then save the result.

    python examples/delete_and_replace.py
"""

from pathlib import Path

import numpy as np

import sonoscript as ss

SCRIPT = """
delete from 1.0s to 1.4s
replace from 3.0s to 3.5s with siren
"""


def main() -> None:
    sample_rate = 16000
    t = np.arange(5 * sample_rate) / sample_rate
    bed = (0.1 * np.sin(2.0 * np.pi * 180.0 * t)).astype(np.float32)
    clip = ss.AudioClip(bed, sample_rate)

    edited = ss.apply_script(clip, SCRIPT)

    out = Path("delete_and_replace.local.wav")
    ss.write_wav(out, edited)
    print(f"{clip.duration_seconds:.1f}s in -> {edited.duration_seconds:.1f}s out ({out})")


if __name__ == "__main__":
    main()
