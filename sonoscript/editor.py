"""Apply parsed commands to a clip.

The :class:`Editor` turns :mod:`sonoscript.dsl.commands` into concrete waveform
surgery: insert, delete and replace, joined with click-free crossfades. It keeps
an :class:`~sonoscript.manifest.EditManifest` of everything it did.
"""

from __future__ import annotations

from .clip import AudioClip


class EditError(ValueError):
    """Raised when a command cannot be applied to a clip."""


class Editor:
    """Stateful editor bound to a single starting clip."""

    def __init__(self, clip: AudioClip) -> None:
        self.clip = clip
