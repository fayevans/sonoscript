"""Reading and writing WAV files with only the standard library and NumPy.

sonoscript stays dependency-light on purpose: audio is exchanged as plain
16-bit PCM WAV, decoded through :mod:`wave`. No ``soundfile``/``ffmpeg`` needed.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

from .clip import AudioClip


class WavError(ValueError):
    """Raised when a WAV file cannot be read or written."""


def int16_to_float32(pcm: np.ndarray) -> np.ndarray:
    """Map signed 16-bit samples onto the ``[-1, 1)`` float range."""
    return pcm.astype(np.float32) / 32768.0


def float32_to_int16(samples: np.ndarray) -> np.ndarray:
    """Quantise float samples to little-endian signed 16-bit PCM.

    Values are clipped to ``[-1, 1]`` first so out-of-range audio does not wrap.
    """
    clipped = np.clip(samples, -1.0, 1.0)
    return np.round(clipped * 32767.0).astype("<i2")


def load_wav(path: str | Path, allow_downmix: bool = False) -> AudioClip:
    """Read a 16-bit PCM WAV file into an :class:`AudioClip`.

    sonoscript works on mono audio, so a multi-channel file raises
    :class:`WavError` by default. Pass ``allow_downmix=True`` to average the
    channels down to mono instead.
    """
    with wave.open(str(path), "rb") as wav:
        if wav.getsampwidth() != 2:
            raise WavError(
                f"only 16-bit PCM WAV is supported, got {wav.getsampwidth() * 8}-bit"
            )
        channels = wav.getnchannels()
        frame_rate = wav.getframerate()
        raw = wav.readframes(wav.getnframes())

    interleaved = np.frombuffer(raw, dtype="<i2")
    if channels > 1:
        if not allow_downmix:
            raise WavError(
                f"expected mono audio, got {channels} channels "
                "(pass allow_downmix=True to average them)"
            )
        interleaved = interleaved.reshape(-1, channels).mean(axis=1).astype("<i2")
    samples = int16_to_float32(interleaved)
    return AudioClip(samples=samples, sample_rate=frame_rate)


def write_wav(path: str | Path, clip: AudioClip) -> None:
    """Write ``clip`` to ``path`` as a mono 16-bit PCM WAV file."""
    pcm = float32_to_int16(clip.samples)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(clip.sample_rate)
        wav.writeframes(pcm.tobytes())
