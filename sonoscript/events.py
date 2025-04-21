"""Time-aligned sound events.

A :class:`SoundEvent` marks a labelled region of a clip between two timestamps
(in seconds). Events are produced by :mod:`sonoscript.detection` and consumed by
label-targeted edits and by evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SoundEvent:
    """A labelled ``[onset, offset)`` region, measured in seconds."""

    label: str
    onset: float
    offset: float
    score: float = 1.0

    def __post_init__(self) -> None:
        if self.onset < 0:
            raise ValueError(f"onset must be >= 0, got {self.onset}")
        if self.offset < self.onset:
            raise ValueError(
                f"offset ({self.offset}) must be >= onset ({self.onset})"
            )

    @property
    def duration(self) -> float:
        """Length of the event in seconds."""
        return self.offset - self.onset

    @property
    def midpoint(self) -> float:
        """Centre of the event in seconds."""
        return 0.5 * (self.onset + self.offset)

    def overlaps(self, other: SoundEvent) -> bool:
        """Return ``True`` if the two events share any time span."""
        return self.onset < other.offset and other.onset < self.offset

    def shifted(self, delta: float) -> SoundEvent:
        """Return a copy moved later (or earlier) in time by ``delta`` seconds."""
        return SoundEvent(
            label=self.label,
            onset=max(0.0, self.onset + delta),
            offset=max(0.0, self.offset + delta),
            score=self.score,
        )
