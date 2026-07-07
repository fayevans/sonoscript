"""Parse the time expressions used in instruction scripts.

A time is written with an explicit unit: seconds (``2.5s``) or milliseconds
(``500ms``). Every form resolves to a plain ``float`` number of seconds.
"""

from __future__ import annotations

from .errors import ParseError


def parse_time(text: str, *, line: int | None = None, column: int | None = None) -> float:
    """Resolve a time expression to seconds.

    Raises :class:`ParseError` if ``text`` is not a recognised time.
    """
    raw = text.strip().lower()
    try:
        if raw.endswith("ms"):
            return float(raw[:-2]) / 1000.0
        if raw.endswith("s"):
            return float(raw[:-1])
    except ValueError:
        pass
    raise ParseError(
        f"invalid time {text!r} (expected e.g. '2.5s' or '500ms')", line, column
    )
