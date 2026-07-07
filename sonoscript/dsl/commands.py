"""Typed edit commands produced by the parser.

Each command is an immutable description of one edit. Times are in seconds and
resolved against a concrete clip by :class:`sonoscript.editor.Editor`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Union


@dataclass(frozen=True)
class Insert:
    """Splice a rendered voice into the clip at ``at`` seconds."""

    voice: str
    at: float
    gain_db: float = 0.0
    duration: Optional[float] = None
    fade: float = 0.01


@dataclass(frozen=True)
class Delete:
    """Remove a region.

    Either an explicit ``[start, end)`` window or, when ``label`` is given, the
    detected event with that label nearest to ``near`` seconds.
    """

    start: Optional[float] = None
    end: Optional[float] = None
    label: Optional[str] = None
    near: Optional[float] = None
    crossfade: float = 0.01


@dataclass(frozen=True)
class Replace:
    """Replace the region ``[start, end)`` with a rendered voice of equal length."""

    start: float
    end: float
    voice: str
    gain_db: float = 0.0
    crossfade: float = 0.01


Command = Union[Insert, Delete, Replace]
