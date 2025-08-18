import numpy as np
import pytest

from sonoscript.clip import AudioClip


def test_construction_coerces_to_float32():
    clip = AudioClip(np.array([0, 1, -1], dtype=np.int16), sample_rate=8000)
    assert clip.samples.dtype == np.float32
    assert clip.num_samples == 3
    assert len(clip) == 3


def test_duration_seconds():
    clip = AudioClip(np.zeros(16000, dtype=np.float32), sample_rate=16000)
    assert clip.duration_seconds == pytest.approx(1.0)


def test_rejects_non_mono():
    with pytest.raises(ValueError):
        AudioClip(np.zeros((2, 10), dtype=np.float32), sample_rate=16000)


def test_rejects_bad_sample_rate():
    with pytest.raises(ValueError):
        AudioClip(np.zeros(4, dtype=np.float32), sample_rate=0)


def test_seconds_sample_conversion_roundtrip():
    clip = AudioClip(np.zeros(100, dtype=np.float32), sample_rate=1000)
    assert clip.seconds_to_samples(0.05) == 50
    assert clip.samples_to_seconds(50) == pytest.approx(0.05)


def test_slice_seconds_extracts_window():
    clip = AudioClip(np.arange(1000, dtype=np.float32), sample_rate=1000)
    window = clip.slice_seconds(0.1, 0.3)
    assert window.num_samples == 200
    assert window.samples[0] == pytest.approx(100.0)


def test_slice_seconds_clamps_out_of_range():
    clip = AudioClip(np.arange(100, dtype=np.float32), sample_rate=1000)
    assert clip.slice_seconds(-1.0, 999.0).num_samples == 100
    assert clip.slice_seconds(0.05, 0.01).is_empty


def test_concat_joins_samples():
    a = AudioClip(np.ones(10, dtype=np.float32), sample_rate=8000)
    b = AudioClip(np.zeros(5, dtype=np.float32), sample_rate=8000)
    joined = a.concat(b)
    assert joined.num_samples == 15
    assert (a + b).num_samples == 15


def test_concat_rejects_sample_rate_mismatch():
    a = AudioClip(np.ones(10, dtype=np.float32), sample_rate=8000)
    b = AudioClip(np.ones(10, dtype=np.float32), sample_rate=16000)
    with pytest.raises(ValueError):
        a.concat(b)


def test_apply_gain_db_halves_at_minus_six():
    clip = AudioClip(np.ones(4, dtype=np.float32), sample_rate=8000)
    quieter = clip.apply_gain_db(-6.0206)
    assert quieter.samples[0] == pytest.approx(0.5, abs=1e-3)


def test_fade_in_starts_at_zero():
    clip = AudioClip(np.ones(100, dtype=np.float32), sample_rate=1000)
    faded = clip.fade_in(0.05)
    assert faded.samples[0] == pytest.approx(0.0)
    assert faded.samples[-1] == pytest.approx(1.0)


def test_fade_out_ends_at_zero():
    clip = AudioClip(np.ones(100, dtype=np.float32), sample_rate=1000)
    faded = clip.fade_out(0.05)
    assert faded.samples[-1] == pytest.approx(0.0)
    assert faded.samples[0] == pytest.approx(1.0)


def test_silence_factory():
    clip = AudioClip.silence(0.5, 8000)
    assert clip.num_samples == 4000
    assert not clip.samples.any()
