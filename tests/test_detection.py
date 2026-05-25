import numpy as np
import pytest

from sonoscript.clip import AudioClip
from sonoscript.detection import detect_events, rms_envelope


def _clip_with_bursts(sample_rate: int = 16000) -> AudioClip:
    audio = np.zeros(2 * sample_rate, dtype=np.float32)
    t = np.arange(audio.shape[0]) / sample_rate
    tone = 0.6 * np.sin(2.0 * np.pi * 440.0 * t).astype(np.float32)
    for start, end in [(0.3, 0.5), (1.2, 1.5)]:
        lo, hi = int(start * sample_rate), int(end * sample_rate)
        audio[lo:hi] = tone[lo:hi]
    return AudioClip(audio, sample_rate)


def test_detects_two_bursts():
    events = detect_events(_clip_with_bursts())
    assert len(events) == 2
    assert events[0].onset == pytest.approx(0.3, abs=0.05)
    assert events[1].onset == pytest.approx(1.2, abs=0.05)


def test_envelope_times_align_with_energy():
    times, rms = rms_envelope(_clip_with_bursts())
    assert times.shape == rms.shape
    assert rms.max() > 0.0
    loudest = times[int(np.argmax(rms))]
    assert 0.3 <= loudest <= 1.5


def test_min_duration_drops_blips():
    audio = np.zeros(16000, dtype=np.float32)
    audio[100:180] = 0.9  # a ~5 ms spike
    clip = AudioClip(audio, 16000)
    assert detect_events(clip, min_duration=0.05) == []


def test_silent_clip_yields_no_events():
    clip = AudioClip(np.zeros(16000, dtype=np.float32), 16000)
    assert detect_events(clip) == []
