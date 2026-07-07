"""A small library of named, procedurally-generated sound events.

The palette lets scripts refer to sounds by name ("bell", "siren", ...) without
shipping any audio assets. Each voice is a function that renders a normalised
float32 waveform of a requested duration. Voices register themselves with
:func:`voice` so the set is easy to extend.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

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
