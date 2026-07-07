"""The sonoscript instruction language.

Plain-text edit instructions are lexed (:mod:`.tokenizer`), interpreted against a
small grammar (:mod:`.grammar`) and assembled into typed commands
(:mod:`.commands`) by :func:`.parser.parse_script`.
"""

from __future__ import annotations

from .errors import ParseError

__all__ = ["ParseError"]
