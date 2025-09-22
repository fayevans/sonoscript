"""Deterministic signal generators used to synthesise the sound palette.

Everything here is a pure function of its arguments (noise is seeded), so the
same request always renders byte-identical audio. That keeps edits and their
evaluation fully reproducible and offline.
"""

from __future__ import annotations

import numpy as np


def _time_axis(duration: float, sample_rate: int) -> np.ndarray:
    """Return a time axis of ``duration`` seconds at ``sample_rate`` Hz."""
    n = max(0, round(duration * sample_rate))
    return np.arange(n, dtype=np.float64) / float(sample_rate)


def sine(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> np.ndarray:
    """A pure sine tone."""
    t = _time_axis(duration, sample_rate)
    return (amplitude * np.sin(2.0 * np.pi * frequency * t)).astype(np.float32)


def square(
    frequency: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> np.ndarray:
    """A square wave, generated as the sign of a sine of the same frequency."""
    t = _time_axis(duration, sample_rate)
    wave = np.sign(np.sin(2.0 * np.pi * frequency * t))
    return (amplitude * wave).astype(np.float32)


def white_noise(
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
    seed: int = 0,
) -> np.ndarray:
    """Uniform white noise. Seeded so a given request always renders the same."""
    n = max(0, round(duration * sample_rate))
    rng = np.random.default_rng(seed)
    return (amplitude * rng.uniform(-1.0, 1.0, n)).astype(np.float32)


def normalize(samples: np.ndarray, peak: float = 1.0) -> np.ndarray:
    """Scale ``samples`` so their largest magnitude equals ``peak``.

    A silent buffer is returned unchanged.
    """
    largest = float(np.max(np.abs(samples))) if samples.size else 0.0
    if largest == 0.0:
        return samples.astype(np.float32)
    return (samples * (peak / largest)).astype(np.float32)
