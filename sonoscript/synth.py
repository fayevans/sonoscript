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


def adsr(
    num_samples: int,
    sample_rate: int,
    attack: float = 0.01,
    decay: float = 0.02,
    sustain: float = 0.7,
    release: float = 0.05,
) -> np.ndarray:
    """A classic attack/decay/sustain/release amplitude envelope.

    Segment lengths are shrunk proportionally if the requested envelope is
    longer than ``num_samples``, so the result always fits the buffer.
    """
    if num_samples <= 0:
        return np.zeros(0, dtype=np.float32)

    a = round(attack * sample_rate)
    d = round(decay * sample_rate)
    r = round(release * sample_rate)
    if a + d + r > num_samples:
        scale = num_samples / float(a + d + r)
        a, d, r = int(a * scale), int(d * scale), int(r * scale)
    s = num_samples - a - d - r

    env = np.empty(num_samples, dtype=np.float32)
    pos = 0
    env[pos : pos + a] = np.linspace(0.0, 1.0, a, endpoint=False)
    pos += a
    env[pos : pos + d] = np.linspace(1.0, sustain, d, endpoint=False)
    pos += d
    env[pos : pos + s] = sustain
    pos += s
    env[pos : pos + r] = np.linspace(sustain, 0.0, r)
    return env


def chirp(
    f0: float,
    f1: float,
    duration: float,
    sample_rate: int,
    amplitude: float = 1.0,
) -> np.ndarray:
    """A tone whose frequency sweeps linearly from ``f0`` to ``f1`` Hz."""
    t = _time_axis(duration, sample_rate)
    if duration <= 0:
        return np.zeros(0, dtype=np.float32)
    rate = (f1 - f0) / (2.0 * duration)
    phase = 2.0 * np.pi * (f0 * t + rate * t * t)
    return (amplitude * np.sin(phase)).astype(np.float32)
