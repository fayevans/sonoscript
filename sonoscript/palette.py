"""A small library of named, procedurally-generated sound events.

The palette lets scripts refer to sounds by name ("bell", "siren", ...) without
shipping any audio assets. Each voice is a function that renders a normalised
float32 waveform of a requested duration. Voices register themselves with
:func:`voice` so the set is easy to extend.
"""

from __future__ import annotations

from typing import Callable, Dict

import numpy as np

VoiceFn = Callable[[float, int], np.ndarray]

_VOICES: Dict[str, VoiceFn] = {}


class PaletteError(KeyError):
    """Raised when an unknown voice name is requested."""
