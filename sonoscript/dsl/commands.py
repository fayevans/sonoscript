"""Typed edit commands produced by the parser.

Each command is an immutable description of one edit. Times are in seconds and
resolved against a concrete clip by :class:`sonoscript.editor.Editor`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class Insert:
    """Splice a rendered voice into the clip at ``at`` seconds."""

    voice: str
    at: float
    gain_db: float = 0.0
    duration: float | None = None
    fade: float = 0.01


@dataclass(frozen=True)
class Delete:
    """Remove a region.

    Either an explicit ``[start, end)`` window or, when ``label`` is given, the
    detected event with that label nearest to ``near`` seconds.
    """

    start: float | None = None
    end: float | None = None
    label: str | None = None
    near: float | None = None
    crossfade: float = 0.01


@dataclass(frozen=True)
class Replace:
    """Replace the region ``[start, end)`` with a rendered voice of equal length."""

    start: float
    end: float
    voice: str
    gain_db: float = 0.0
    crossfade: float = 0.01


# A runtime alias, so it must stay ``Union`` — ``X | Y`` on classes needs 3.10+.
Command = Union[Insert, Delete, Replace]
