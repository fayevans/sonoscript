"""Energy-based sound-event detection.

A deliberately simple detector: compute a short-time RMS envelope, threshold it,
and turn the runs above the threshold into :class:`~sonoscript.events.SoundEvent`
objects. It is enough to resolve label targets like ``delete "bark" near 3s`` and
to give evaluation something to score against.
"""

from __future__ import annotations

import numpy as np

from .clip import AudioClip


def _framed(
    clip: AudioClip, frame_seconds: float, hop_seconds: float
) -> tuple[np.ndarray, int, np.ndarray]:
    """Return ``(frame_starts, frame_len, rms)`` for a short-time analysis."""
    frame = max(1, clip.seconds_to_samples(frame_seconds))
    hop = max(1, clip.seconds_to_samples(hop_seconds))
    samples = clip.samples
    n = samples.shape[0]
    if n == 0:
        return np.zeros(0, dtype=int), frame, np.zeros(0, dtype=np.float64)

    starts = np.arange(0, max(1, n - frame + 1), hop)
    rms = np.empty(starts.shape[0], dtype=np.float64)
    for idx, start in enumerate(starts):
        window = samples[start : start + frame]
        rms[idx] = float(np.sqrt(np.mean(window * window)))
    return starts, frame, rms


def rms_envelope(
    clip: AudioClip, frame_seconds: float = 0.02, hop_seconds: float = 0.01
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(frame_times, rms)``, the short-time RMS energy of ``clip``.

    ``frame_times`` are the centres of each analysis frame, in seconds.
    """
    starts, frame, rms = _framed(clip, frame_seconds, hop_seconds)
    times = (starts + frame / 2.0) / float(clip.sample_rate)
    return times, rms
