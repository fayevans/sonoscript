import numpy as np
import pytest

from sonoscript.clip import AudioClip
from sonoscript.io_wav import (
    WavError,
    float32_to_int16,
    load_wav,
    write_wav,
)


def test_write_then_load_roundtrip(tmp_path):
    rng = np.random.default_rng(0)
    original = AudioClip(rng.uniform(-0.5, 0.5, 2000).astype(np.float32), 16000)
    path = tmp_path / "clip.wav"

    write_wav(path, original)
    restored = load_wav(path)

    assert restored.sample_rate == 16000
    assert restored.num_samples == original.num_samples
    # 16-bit quantisation error is bounded by one LSB.
    np.testing.assert_allclose(restored.samples, original.samples, atol=1e-4)


def test_float32_to_int16_clips_out_of_range():
    loud = np.array([2.0, -2.0], dtype=np.float32)
    pcm = float32_to_int16(loud)
    assert pcm.max() == 32767
    assert pcm.min() == -32767


def test_load_rejects_non_pcm16(tmp_path):
    import wave

    path = tmp_path / "eight_bit.wav"
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(1)  # 8-bit
        wav.setframerate(8000)
        wav.writeframes(b"\x00" * 16)

    with pytest.raises(WavError):
        load_wav(path)


def _write_stereo(path):
    import wave

    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(np.zeros(64, dtype="<i2").tobytes())


def test_stereo_rejected_by_default(tmp_path):
    path = tmp_path / "stereo.wav"
    _write_stereo(path)
    with pytest.raises(WavError):
        load_wav(path)


def test_stereo_downmix_when_allowed(tmp_path):
    path = tmp_path / "stereo.wav"
    _write_stereo(path)
    clip = load_wav(path, allow_downmix=True)
    assert clip.sample_rate == 16000
    assert clip.num_samples == 32
