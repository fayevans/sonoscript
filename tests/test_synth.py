import numpy as np
import pytest

from sonoscript import synth


def test_sine_length_and_range():
    tone = synth.sine(440.0, 0.5, 16000, amplitude=0.8)
    assert tone.shape[0] == 8000
    assert tone.dtype == np.float32
    assert np.max(np.abs(tone)) <= 0.8 + 1e-6


def test_square_is_two_valued():
    wave = synth.square(100.0, 0.1, 8000)
    assert set(np.unique(np.sign(wave))) <= {-1.0, 0.0, 1.0}


def test_white_noise_is_seeded():
    a = synth.white_noise(0.1, 8000, seed=7)
    b = synth.white_noise(0.1, 8000, seed=7)
    c = synth.white_noise(0.1, 8000, seed=8)
    np.testing.assert_array_equal(a, b)
    assert not np.array_equal(a, c)


def test_adsr_starts_and_ends_at_zero():
    env = synth.adsr(4000, 8000, attack=0.05, decay=0.05, sustain=0.6, release=0.1)
    assert env.shape[0] == 4000
    assert env[0] == pytest.approx(0.0)
    assert env[-1] == pytest.approx(0.0)
    assert env.max() == pytest.approx(1.0, abs=1e-3)


def test_adsr_fits_short_buffers():
    env = synth.adsr(10, 8000, attack=1.0, decay=1.0, sustain=0.5, release=1.0)
    assert env.shape[0] == 10


def test_chirp_length():
    swept = synth.chirp(200.0, 800.0, 0.25, 16000)
    assert swept.shape[0] == 4000
