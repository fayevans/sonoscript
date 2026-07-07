import pytest

from sonoscript.dsl.errors import ParseError
from sonoscript.dsl.timespec import parse_time


def test_seconds_suffix():
    assert parse_time("2.5s") == pytest.approx(2.5)


def test_integer_seconds():
    assert parse_time("3s") == pytest.approx(3.0)


def test_milliseconds():
    assert parse_time("500ms") == pytest.approx(0.5)


def test_mm_ss():
    assert parse_time("1:30") == pytest.approx(90.0)
    assert parse_time("0:04.5") == pytest.approx(4.5)


def test_bare_seconds():
    assert parse_time("2") == pytest.approx(2.0)
    assert parse_time("2.5") == pytest.approx(2.5)


def test_invalid_raises():
    with pytest.raises(ParseError):
        parse_time("soon")


def test_garbage_with_colon_raises():
    with pytest.raises(ParseError):
        parse_time("a:b")
