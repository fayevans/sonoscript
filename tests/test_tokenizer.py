import pytest

from sonoscript.dsl.errors import ParseError
from sonoscript.dsl.tokenizer import tokenize


def test_splits_on_whitespace():
    tokens = tokenize("insert bell at 2.0s")
    assert [t.text for t in tokens] == ["insert", "bell", "at", "2.0s"]
    assert all(t.kind == "word" for t in tokens)


def test_keeps_quoted_string_together():
    tokens = tokenize('delete "dog bark" near 3.0s')
    assert [t.kind for t in tokens] == ["word", "string", "word", "word"]
    assert tokens[1].text == "dog bark"


def test_records_columns():
    tokens = tokenize("insert bell")
    assert tokens[0].column == 1
    assert tokens[1].column == 8


def test_unterminated_string_raises():
    with pytest.raises(ParseError):
        tokenize('delete "oops')


def test_blank_line_yields_no_tokens():
    assert tokenize("   ") == []
