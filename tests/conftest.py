import numpy as np
import pytest

from sonoscript.clip import AudioClip

SAMPLE_RATE = 16000


@pytest.fixture
def sample_rate() -> int:
    return SAMPLE_RATE


@pytest.fixture
def make_tone():
    """Factory building a mono sine clip of a given duration and frequency."""

    def _make(seconds=1.0, freq=220.0, amplitude=0.3, sample_rate=SAMPLE_RATE):
        t = np.arange(int(seconds * sample_rate)) / sample_rate
        samples = (amplitude * np.sin(2.0 * np.pi * freq * t)).astype(np.float32)
        return AudioClip(samples, sample_rate)

    return _make


@pytest.fixture
def make_silence():
    """Factory building a silent clip of a given duration."""

    def _make(seconds=1.0, sample_rate=SAMPLE_RATE):
        return AudioClip.silence(seconds, sample_rate)

    return _make
