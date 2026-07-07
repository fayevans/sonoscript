"""The :class:`AudioClip` container.

A clip is a mono, float32 waveform paired with a sample rate. Clips are treated
as immutable: every operation returns a new clip rather than mutating in place.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class AudioClip:
    """A mono audio buffer with an associated sample rate."""

    samples: np.ndarray
    sample_rate: int
