"""Reading and writing WAV files with only the standard library and NumPy.

sonoscript stays dependency-light on purpose: audio is exchanged as plain
16-bit PCM WAV, decoded through :mod:`wave`. No ``soundfile``/``ffmpeg`` needed.
"""

from __future__ import annotations

import numpy as np


class WavError(ValueError):
    """Raised when a WAV file cannot be read or written."""
