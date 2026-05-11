import pytest

from sonoscript.dsl.commands import Delete, Insert, Replace
from sonoscript.dsl.errors import ParseError
from sonoscript.dsl.parser import parse_script


def test_parse_insert():
    (cmd,) = parse_script("insert bell at 2.0s")
    assert cmd == Insert(voice="bell", at=2.0)


def test_parse_insert_with_modifiers():
    (cmd,) = parse_script("insert siren at 3.0s gain -6dB for 1.5s")
    assert cmd == Insert(voice="siren", at=3.0, gain_db=-6.0, duration=1.5)


def test_parse_delete_region():
    (cmd,) = parse_script("delete from 1.0s to 2.0s")
    assert cmd == Delete(start=1.0, end=2.0)


def test_parse_delete_label_target():
    (cmd,) = parse_script('delete "dog" near 4.0s')
    assert cmd == Delete(label="dog", near=4.0)


def test_parse_replace():
    (cmd,) = parse_script("replace from 1.0s to 2.0s with beep")
    assert cmd == Replace(start=1.0, end=2.0, voice="beep")


def test_parse_multiple_lines_skips_blank_lines():
    cmds = parse_script("insert bell at 1.0s\n\ninsert beep at 2.0s\n")
    assert len(cmds) == 2


def test_parse_skips_hash_comments():
    script = "# lead-in bell\ninsert bell at 1.0s\n   # trailing note\n"
    cmds = parse_script(script)
    assert len(cmds) == 1


def test_unknown_instruction_raises():
    with pytest.raises(ParseError):
        parse_script("frobnicate the audio")


def test_missing_keyword_raises():
    with pytest.raises(ParseError):
        parse_script("delete from 1.0s 2.0s")
