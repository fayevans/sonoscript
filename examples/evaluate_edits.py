"""Apply a script and print a JSON quality report.

    python examples/evaluate_edits.py
"""

import json
from pathlib import Path

import numpy as np

import sonoscript as ss

SCRIPT = """
insert bell at 1.0s
delete from 2.0s to 2.5s
replace from 3.0s to 3.4s with beep
"""


def main() -> None:
    sample_rate = 16000
    t = np.arange(5 * sample_rate) / sample_rate
    bed = (0.08 * np.sin(2.0 * np.pi * 160.0 * t)).astype(np.float32)
    clip = ss.AudioClip(bed, sample_rate)

    report = ss.evaluate_edit(clip, SCRIPT)
    print(json.dumps(report.to_dict(), indent=2))

    edited = ss.apply_script(clip, SCRIPT)
    ss.write_wav(Path("evaluate_edits.local.wav"), edited)


if __name__ == "__main__":
    main()
