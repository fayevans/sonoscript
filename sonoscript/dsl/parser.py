"""Turn instruction lines into typed :mod:`~sonoscript.dsl.commands`.

The grammar is line-oriented — one edit per line:

    insert  <voice> at <time>
    delete  from <time> to <time>
    replace from <time> to <time> with <voice>
"""

from __future__ import annotations

from .commands import Command, Delete, Insert, Replace
from .errors import ParseError
from .timespec import parse_time
from .tokenizer import Token, tokenize


class _Cursor:
    """A tiny forward cursor over the tokens of a single line."""

    def __init__(self, tokens: list[Token], line_no: int) -> None:
        self.tokens = tokens
        self.line_no = line_no
        self.pos = 0

    def at_end(self) -> bool:
        return self.pos >= len(self.tokens)

    def next(self) -> Token:
        if self.at_end():
            raise ParseError("unexpected end of instruction", self.line_no)
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def word(self) -> str:
        tok = self.next()
        if tok.kind != "word":
            raise ParseError(f"expected a word, got {tok.text!r}", self.line_no, tok.column)
        return tok.text

    def expect(self, keyword: str) -> None:
        tok = self.next()
        if tok.kind != "word" or tok.text.lower() != keyword:
            raise ParseError(
                f"expected {keyword!r}, got {tok.text!r}", self.line_no, tok.column
            )

    def time(self) -> float:
        tok = self.next()
        return parse_time(tok.text, line=self.line_no, column=tok.column)

    def gain(self) -> float:
        """Read a gain value, tolerating a trailing ``dB`` unit."""
        tok = self.next()
        raw = tok.text.lower().removesuffix("db")
        try:
            return float(raw)
        except ValueError:
            raise ParseError(f"invalid gain {tok.text!r}", self.line_no, tok.column) from None


def parse_script(text: str) -> list[Command]:
    """Parse a whole script into an ordered list of commands."""
    commands: list[Command] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        tokens = tokenize(raw, line_no=line_no)
        if not tokens:
            continue
        commands.append(_parse_line(tokens, line_no))
    return commands


def _parse_line(tokens: list[Token], line_no: int) -> Command:
    cur = _Cursor(tokens, line_no)
    verb = cur.word().lower()
    if verb == "insert":
        return _parse_insert(cur)
    if verb == "delete":
        return _parse_delete(cur)
    if verb == "replace":
        return _parse_replace(cur)
    raise ParseError(f"unknown instruction {verb!r}", line_no, tokens[0].column)


def _parse_insert(cur: _Cursor) -> Insert:
    voice = cur.word()
    cur.expect("at")
    at = cur.time()
    gain_db = 0.0
    duration: float | None = None
    while not cur.at_end():
        modifier = cur.word().lower()
        if modifier == "gain":
            gain_db = cur.gain()
        elif modifier == "for":
            duration = cur.time()
        else:
            raise ParseError(f"unexpected {modifier!r} in insert", cur.line_no)
    return Insert(voice=voice, at=at, gain_db=gain_db, duration=duration)


def _parse_delete(cur: _Cursor) -> Delete:
    tok = cur.next()
    if tok.kind == "string":
        # Label target: delete the detected event nearest a time.
        cur.expect("near")
        return Delete(label=tok.text, near=cur.time())
    if tok.text.lower() != "from":
        raise ParseError(
            f"expected 'from' or a quoted label, got {tok.text!r}",
            cur.line_no,
            tok.column,
        )
    start = cur.time()
    cur.expect("to")
    end = cur.time()
    return Delete(start=start, end=end)


def _parse_replace(cur: _Cursor) -> Replace:
    cur.expect("from")
    start = cur.time()
    cur.expect("to")
    end = cur.time()
    cur.expect("with")
    voice = cur.word()
    gain_db = 0.0
    while not cur.at_end():
        modifier = cur.word().lower()
        if modifier == "gain":
            gain_db = cur.gain()
        else:
            raise ParseError(f"unexpected {modifier!r} in replace", cur.line_no)
    return Replace(start=start, end=end, voice=voice, gain_db=gain_db)
