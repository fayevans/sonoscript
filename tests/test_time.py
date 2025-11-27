import pytest

from sonoscript.dsl.errors import ParseError
from sonoscript.dsl.grammar import parse_time


def test_seconds_suffix():
    assert parse_time("2.5s") == pytest.approx(2.5)


def test_integer_seconds():
    assert parse_time("3s") == pytest.approx(3.0)


def test_milliseconds():
    assert parse_time("500ms") == pytest.approx(0.5)


def test_invalid_raises():
    with pytest.raises(ParseError):
        parse_time("soon")


def test_bare_number_requires_unit():
    with pytest.raises(ParseError):
        parse_time("2.0")
