"""A small library of named, procedurally-generated sound events.

The palette lets scripts refer to sounds by name ("bell", "siren", ...) without
shipping any audio assets. Each voice is a function that renders a normalised
float32 waveform of a requested duration. Voices register themselves with
:func:`voice` so the set is easy to extend.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from . import synth

VoiceFn = Callable[[float, int], np.ndarray]

_VOICES: dict[str, VoiceFn] = {}


class PaletteError(KeyError):
    """Raised when an unknown voice name is requested."""


def voice(name: str) -> Callable[[VoiceFn], VoiceFn]:
    """Register the decorated function as the voice called ``name``."""

    def register(fn: VoiceFn) -> VoiceFn:
        _VOICES[name] = fn
        return fn

    return register


def available() -> list[str]:
    """Return the sorted names of every registered voice."""
    return sorted(_VOICES)


def render(name: str, duration: float, sample_rate: int) -> np.ndarray:
    """Render voice ``name`` for ``duration`` seconds at ``sample_rate``."""
    try:
        fn = _VOICES[name]
    except KeyError:
        known = ", ".join(available()) or "(none registered)"
        raise PaletteError(f"unknown voice {name!r}; known voices: {known}") from None
    return fn(duration, sample_rate)


@voice("bell")
def _bell(duration: float, sample_rate: int) -> np.ndarray:
    """A struck bell: a fundamental plus an inharmonic partial, decaying fast."""
    n = max(0, round(duration * sample_rate))
    fundamental = synth.sine(660.0, duration, sample_rate, amplitude=0.7)
    partial = synth.sine(660.0 * 2.76, duration, sample_rate, amplitude=0.3)
    env = synth.adsr(n, sample_rate, attack=0.002, decay=duration, sustain=0.0, release=0.0)
    return ((fundamental + partial) * env).astype(np.float32)


@voice("beep")
def _beep(duration: float, sample_rate: int) -> np.ndarray:
    """A clean electronic beep."""
    n = max(0, round(duration * sample_rate))
    tone = synth.sine(1000.0, duration, sample_rate, amplitude=0.8)
    env = synth.adsr(n, sample_rate, attack=0.005, decay=0.01, sustain=0.9, release=0.02)
    return (tone * env).astype(np.float32)


@voice("siren")
def _siren(duration: float, sample_rate: int) -> np.ndarray:
    """A wailing siren whose pitch wobbles a couple of times a second."""
    n = max(0, round(duration * sample_rate))
    t = np.arange(n, dtype=np.float64) / float(sample_rate)
    instantaneous = 700.0 + 300.0 * np.sin(2.0 * np.pi * 1.5 * t)
    phase = 2.0 * np.pi * np.cumsum(instantaneous) / float(sample_rate)
    wave = 0.7 * np.sin(phase)
    return _declick(wave.astype(np.float32), sample_rate)


@voice("noise")
def _noise(duration: float, sample_rate: int) -> np.ndarray:
    """A shaped burst of white noise."""
    n = max(0, round(duration * sample_rate))
    burst = synth.white_noise(duration, sample_rate, amplitude=0.6)
    env = synth.adsr(n, sample_rate, attack=0.01, decay=0.05, sustain=0.5, release=0.05)
    return (burst * env).astype(np.float32)


@voice("click")
def _click(duration: float, sample_rate: int) -> np.ndarray:
    """A short percussive click: broadband noise with a sharp exponential decay."""
    n = max(0, round(duration * sample_rate))
    if n == 0:
        return np.zeros(0, dtype=np.float32)
    burst = synth.white_noise(duration, sample_rate, amplitude=0.9)
    decay = np.exp(-np.arange(n, dtype=np.float64) / (0.01 * sample_rate))
    return (burst * decay).astype(np.float32)


@voice("chirp")
def _chirp(duration: float, sample_rate: int) -> np.ndarray:
    """An ascending frequency sweep."""
    n = max(0, round(duration * sample_rate))
    swept = synth.chirp(300.0, 2000.0, duration, sample_rate, amplitude=0.7)
    env = synth.adsr(n, sample_rate, attack=0.01, decay=0.02, sustain=0.8, release=0.05)
    return (swept * env).astype(np.float32)


def _declick(samples: np.ndarray, sample_rate: int, fade: float = 0.005) -> np.ndarray:
    """Fade the very edges of a buffer to avoid clicks at the seams."""
    k = min(round(fade * sample_rate), samples.shape[0] // 2)
    if k <= 0:
        return samples
    ramp = np.linspace(0.0, 1.0, k, dtype=np.float32)
    samples = samples.copy()
    samples[:k] *= ramp
    samples[-k:] *= ramp[::-1]
    return samples
