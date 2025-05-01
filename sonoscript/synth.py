"""Deterministic signal generators used to synthesise the sound palette.

Everything here is a pure function of its arguments (noise is seeded), so the
same request always renders byte-identical audio. That keeps edits and their
evaluation fully reproducible and offline.
"""

from __future__ import annotations

import numpy as np


def _time_axis(duration: float, sample_rate: int) -> np.ndarray:
    """Return a time axis of ``duration`` seconds at ``sample_rate`` Hz."""
    n = max(0, int(round(duration * sample_rate)))
    return np.arange(n, dtype=np.float64) / float(sample_rate)
