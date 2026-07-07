import numpy as np
import pytest

from sonoscript import palette


def test_expected_voices_are_registered():
    assert set(palette.available()) == {
        "beep",
        "bell",
        "chirp",
        "click",
        "noise",
        "siren",
    }


@pytest.mark.parametrize("name", ["beep", "bell", "chirp", "click", "noise", "siren"])
def test_render_produces_bounded_audio(name):
    out = palette.render(name, 0.2, 16000)
    assert out.dtype == np.float32
    assert out.shape[0] == 3200
    assert np.max(np.abs(out)) <= 1.0


def test_render_is_deterministic():
    a = palette.render("noise", 0.1, 16000)
    b = palette.render("noise", 0.1, 16000)
    np.testing.assert_array_equal(a, b)


def test_unknown_voice_raises():
    with pytest.raises(palette.PaletteError):
        palette.render("foghorn", 0.1, 16000)
