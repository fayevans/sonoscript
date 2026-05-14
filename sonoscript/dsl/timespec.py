"""Parse the time expressions used in instruction scripts.

A time may be written as seconds (``2.5s`` or a bare ``2.5``), milliseconds
(``500ms``) or ``mm:ss`` (``1:30``). Every form resolves to a plain ``float``
number of seconds.
"""

from __future__ import annotations

from .errors import ParseError


def parse_time(text: str, *, line: int | None = None, column: int | None = None) -> float:
    """Resolve a time expression to seconds.

    Accepts ``2.5s``, ``500ms``, ``mm:ss`` (``1:30``) and a bare number of
    seconds (``2``, ``2.5``). Raises :class:`ParseError` on anything else.
    """
    raw = text.strip().lower()
    try:
        if ":" in raw:
            minutes, _, seconds = raw.partition(":")
            return float(minutes) * 60.0 + float(seconds)
        if raw.endswith("ms"):
            return float(raw[:-2]) / 1000.0
        if raw.endswith("s"):
            return float(raw[:-1])
        return float(raw)
    except ValueError:
        pass
    raise ParseError(
        f"invalid time {text!r} (expected e.g. '2.5s', '500ms' or '1:30')", line, column
    )
