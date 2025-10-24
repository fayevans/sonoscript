"""Lex an instruction line into a flat list of tokens.

The tokenizer is deliberately dumb: it splits on whitespace but keeps
double-quoted strings together, and records the column of each token so parse
errors can point at the offending word. Interpreting those tokens is the
parser's job.
"""

from __future__ import annotations

from dataclasses import dataclass

from .errors import ParseError


@dataclass(frozen=True)
class Token:
    """A single lexed token."""

    kind: str  # "word" or "string"
    text: str
    column: int  # 1-based column where the token starts


def tokenize(line: str, *, line_no: int | None = None) -> list[Token]:
    """Split ``line`` into :class:`Token` objects."""
    tokens: list[Token] = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch.isspace():
            i += 1
            continue
        col = i + 1
        if ch == '"':
            j = i + 1
            while j < n and line[j] != '"':
                j += 1
            if j >= n:
                raise ParseError("unterminated string", line_no, col)
            tokens.append(Token("string", line[i + 1 : j], col))
            i = j + 1
        else:
            j = i
            while j < n and not line[j].isspace() and line[j] != '"':
                j += 1
            tokens.append(Token("word", line[i:j], col))
            i = j
    return tokens
