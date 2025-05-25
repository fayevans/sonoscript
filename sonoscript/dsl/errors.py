"""Errors raised while parsing instruction scripts."""

from __future__ import annotations

from typing import Optional


class ParseError(ValueError):
    """A malformed instruction.

    Carries the 1-based ``line`` and ``column`` where parsing failed so callers
    (and the CLI) can point at the offending token.
    """

    def __init__(
        self,
        message: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        self.message = message
        self.line = line
        self.column = column
        location = ""
        if line is not None:
            location = f" (line {line}"
            location += f", col {column})" if column is not None else ")"
        super().__init__(f"{message}{location}")
