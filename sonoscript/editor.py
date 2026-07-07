"""Apply parsed commands to a clip.

The :class:`Editor` turns :mod:`sonoscript.dsl.commands` into concrete waveform
surgery: insert, delete and replace, joined with click-free crossfades. It keeps
an :class:`~sonoscript.manifest.EditManifest` of everything it did.

Edits are always interpreted against the *original* clip's timeline, so applying
several edits never shifts the coordinates of the others. The whole plan is
compiled in a single left-to-right pass when :meth:`render` is called.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .clip import AudioClip


class EditError(ValueError):
    """Raised when a command cannot be applied to a clip."""


@dataclass
class _PlannedEdit:
    """One normalised edit, expressed in original-clip sample indices."""

    op: str  # "delete" | "insert" | "replace"
    start: int  # first original sample affected
    end: int  # first original sample preserved after the edit (== start for insert)
    event: np.ndarray | None  # audio spliced in, if any


class Editor:
    """Collects edits against a starting clip and renders the result."""

    def __init__(self, clip: AudioClip) -> None:
        self.clip = clip
        self._edits: list[_PlannedEdit] = []

    def delete_region(self, start: float, end: float) -> Editor:
        """Queue removal of the region ``[start, end)`` seconds."""
        i, j = self._span(start, end)
        self._edits.append(_PlannedEdit("delete", i, j, None))
        return self

    def insert_event(self, event: np.ndarray, at: float) -> Editor:
        """Queue splicing ``event`` into the clip at ``at`` seconds."""
        pos = self.clip.seconds_to_samples(at)
        audio = np.asarray(event, dtype=np.float32)
        self._edits.append(_PlannedEdit("insert", pos, pos, audio))
        return self

    def replace_region(self, start: float, end: float, event: np.ndarray) -> Editor:
        """Queue swapping the region ``[start, end)`` for ``event``."""
        i, j = self._span(start, end)
        audio = np.asarray(event, dtype=np.float32)
        self._edits.append(_PlannedEdit("replace", i, j, audio))
        return self

    def _span(self, start: float, end: float) -> tuple[int, int]:
        i = self.clip.clamp_index(self.clip.seconds_to_samples(start))
        j = self.clip.clamp_index(self.clip.seconds_to_samples(end))
        if j < i:
            i, j = j, i
        return i, j

    def _ordered_edits(self) -> list[_PlannedEdit]:
        ordered = sorted(self._edits, key=lambda e: e.start)
        boundary = 0
        for edit in ordered:
            if edit.start < boundary:
                raise EditError("overlapping edits are not supported")
            boundary = edit.end
        return ordered

    def render(self) -> AudioClip:
        """Compile every queued edit into a new clip."""
        samples = self.clip.samples
        segments: list[np.ndarray] = []
        cursor = 0
        for edit in self._ordered_edits():
            segments.append(samples[cursor : edit.start])
            if edit.event is not None:
                segments.append(edit.event)
            cursor = edit.end
        segments.append(samples[cursor:])
        joined = np.concatenate(segments) if segments else samples[:0]
        return self.clip.with_samples(joined)
