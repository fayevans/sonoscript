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

from . import palette
from .clip import AudioClip
from .detection import detect_events
from .dsl.commands import Command, Delete, Insert, Replace
from .dsl.parser import parse_script
from .manifest import EditManifest, Segment

#: Duration used for an inserted voice when the instruction gives none.
DEFAULT_EVENT_SECONDS = 0.3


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

    #: Length of the equal-power crossfade applied at every seam, in seconds.
    crossfade_seconds: float = 0.01

    def __init__(self, clip: AudioClip) -> None:
        self.clip = clip
        self._edits: list[_PlannedEdit] = []
        #: Populated by :meth:`render` with the provenance of the last result.
        self.manifest = EditManifest(sample_rate=clip.sample_rate)

    def delete_region(self, start: float, end: float) -> Editor:
        """Queue removal of the region ``[start, end)`` seconds."""
        i, j = self._span(start, end)
        self._edits.append(_PlannedEdit("delete", i, j, None))
        return self

    def insert_event(self, event: np.ndarray, at: float) -> Editor:
        """Queue splicing ``event`` into the clip at ``at`` seconds.

        A position past the end of the clip is clamped to the end, so an insert
        never lands out of bounds.
        """
        pos = self.clip.clamp_index(self.clip.seconds_to_samples(at))
        audio = np.asarray(event, dtype=np.float32)
        self._edits.append(_PlannedEdit("insert", pos, pos, audio))
        return self

    def replace_region(self, start: float, end: float, event: np.ndarray) -> Editor:
        """Queue swapping the region ``[start, end)`` for ``event``."""
        i, j = self._span(start, end)
        audio = np.asarray(event, dtype=np.float32)
        self._edits.append(_PlannedEdit("replace", i, j, audio))
        return self

    def apply(self, command: Command) -> Editor:
        """Queue a parsed :mod:`~sonoscript.dsl.commands` command."""
        rate = self.clip.sample_rate
        if isinstance(command, Insert):
            duration = command.duration or DEFAULT_EVENT_SECONDS
            event = palette.render(command.voice, duration, rate)
            return self.insert_event(_apply_gain(event, command.gain_db), command.at)
        if isinstance(command, Replace):
            duration = max(0.0, command.end - command.start)
            event = palette.render(command.voice, duration, rate)
            return self.replace_region(
                command.start, command.end, _apply_gain(event, command.gain_db)
            )
        if isinstance(command, Delete):
            if command.label is not None:
                return self._delete_label(command.label, command.near)
            if command.start is None or command.end is None:
                raise EditError("delete needs an explicit region or a label")
            return self.delete_region(command.start, command.end)
        raise EditError(f"unsupported command {command!r}")

    def _delete_label(self, label: str, near: float | None) -> Editor:
        """Delete the detected event with ``label`` nearest ``near`` seconds."""
        events = detect_events(self.clip, label=label)
        if not events:
            raise EditError(f"no sound events detected for label {label!r}")
        if near is None:
            target = events[0]
        else:
            target = min(events, key=lambda event: abs(event.midpoint - near))
        return self.delete_region(target.onset, target.offset)

    def apply_all(self, commands: list[Command]) -> Editor:
        """Queue a sequence of commands, in order."""
        for command in commands:
            self.apply(command)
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
        """Compile every queued edit into a new clip.

        Adjacent segments are stitched with a short equal-power crossfade so
        that inserts, deletes and replacements do not leave audible clicks.
        """
        samples = self.clip.samples
        overlap = self.clip.seconds_to_samples(self.crossfade_seconds)

        raw: list[tuple[np.ndarray, str, tuple[int, int] | None]] = []
        cursor = 0
        for edit in self._ordered_edits():
            raw.append((samples[cursor : edit.start], "keep", (cursor, edit.start)))
            if edit.event is not None:
                raw.append((edit.event, "insert", None))
            cursor = edit.end
        raw.append((samples[cursor:], "keep", (cursor, self.clip.num_samples)))
        raw = [item for item in raw if item[0].size > 0]

        manifest = EditManifest(self.clip.sample_rate, crossfade=max(0, overlap))
        if not raw:
            self.manifest = manifest
            return self.clip.with_samples(samples[:0])

        audio, kind, origin = raw[0]
        result = audio
        manifest.segments.append(Segment(kind, (0, result.size), origin))
        for audio, kind, origin in raw[1:]:
            k = int(min(overlap, result.size, audio.size)) if overlap > 0 else 0
            start = result.size - k
            result = _equal_power_join(result, audio, overlap)
            manifest.segments.append(Segment(kind, (start, result.size), origin))

        self.manifest = manifest
        return self.clip.with_samples(result)


def _equal_power_join(left: np.ndarray, right: np.ndarray, overlap: int) -> np.ndarray:
    """Concatenate two buffers, crossfading over ``overlap`` samples.

    The trailing ``overlap`` samples of ``left`` are mixed with the leading
    ``overlap`` of ``right`` using complementary cosine/sine gains, which keeps
    the summed power constant across the seam.
    """
    if overlap <= 0 or left.size == 0 or right.size == 0:
        return np.concatenate([left, right])
    k = int(min(overlap, left.size, right.size))
    ramp = np.linspace(0.0, 1.0, k, dtype=np.float32)
    fade_out = np.cos(ramp * (np.pi / 2.0))
    fade_in = np.sin(ramp * (np.pi / 2.0))
    blended = left[-k:] * fade_out + right[:k] * fade_in
    return np.concatenate([left[:-k], blended, right[k:]])


def _apply_gain(samples: np.ndarray, gain_db: float) -> np.ndarray:
    """Scale ``samples`` by ``gain_db`` decibels."""
    if gain_db == 0.0:
        return samples
    return (samples * float(10.0 ** (gain_db / 20.0))).astype(np.float32)


def apply_script(clip: AudioClip, script: str) -> AudioClip:
    """Parse ``script`` and apply every instruction to ``clip``.

    This is the one-call entry point most users want::

        edited = apply_script(clip, "insert bell at 2.0s")
    """
    editor = Editor(clip)
    editor.apply_all(parse_script(script))
    return editor.render()
