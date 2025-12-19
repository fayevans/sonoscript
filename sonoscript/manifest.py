"""A record of the edits applied to a clip.

The manifest is the bridge between editing and evaluation: it remembers, for
every stretch of the edited clip, whether that audio was kept from the original
(and which samples) or spliced in. That lets :mod:`sonoscript.evaluate` line the
two clips back up.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Segment:
    """One contiguous stretch of the edited clip and where it came from.

    ``kind`` is ``"keep"`` for audio copied from the original (in which case
    ``original`` holds its ``[start, end)`` sample span) or ``"insert"`` for
    synthesised audio. ``edited`` is the span the stretch occupies in the edited
    clip; consecutive segments overlap by the crossfade width.
    """

    kind: str
    edited: tuple[int, int]
    original: tuple[int, int] | None = None


@dataclass
class EditManifest:
    """The provenance of an edited clip, as an ordered list of segments."""

    sample_rate: int
    crossfade: int = 0
    segments: list[Segment] = field(default_factory=list)

    def seams(self) -> list[int]:
        """Edited-clip sample indices where two segments meet."""
        return [seg.edited[0] for seg in self.segments[1:]]

    def preserved_pairs(self) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """Return ``(original_span, edited_span)`` pairs for kept audio.

        Each span is trimmed by the crossfade width so the two slices contain
        only samples that were copied verbatim, which makes them directly
        comparable.
        """
        pairs = []
        margin = self.crossfade
        for seg in self.segments:
            if seg.kind != "keep" or seg.original is None:
                continue
            o0, o1 = seg.original
            e0, e1 = seg.edited
            if (o1 - o0) - 2 * margin <= 0:
                continue
            pairs.append(((o0 + margin, o1 - margin), (e0 + margin, e1 - margin)))
        return pairs

    def to_dict(self) -> dict[str, Any]:
        """A JSON-serialisable view of the manifest."""
        return {
            "sample_rate": self.sample_rate,
            "crossfade": self.crossfade,
            "segments": [
                {
                    "kind": seg.kind,
                    "edited": list(seg.edited),
                    "original": None if seg.original is None else list(seg.original),
                }
                for seg in self.segments
            ],
        }
