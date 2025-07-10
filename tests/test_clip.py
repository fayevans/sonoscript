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
