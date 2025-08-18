"""The :class:`AudioClip` container.

A clip is a mono, float32 waveform paired with a sample rate. Clips are treated
as immutable: every operation returns a new clip rather than mutating in place.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, eq=False)
class AudioClip:
    """A mono audio buffer with an associated sample rate.

    ``samples`` is coerced to a contiguous 1-D ``float32`` array on construction.
    """

    samples: np.ndarray
    sample_rate: int

    @classmethod
    def silence(cls, duration: float, sample_rate: int) -> AudioClip:
        """Build a silent clip of ``duration`` seconds at ``sample_rate``."""
        n = max(0, round(duration * sample_rate))
        return cls(np.zeros(n, dtype=np.float32), sample_rate)

    def __post_init__(self) -> None:
        arr = np.ascontiguousarray(self.samples, dtype=np.float32)
        if arr.ndim != 1:
            raise ValueError(f"samples must be 1-D (mono), got {arr.ndim}-D")
        if self.sample_rate <= 0:
            raise ValueError(f"sample_rate must be positive, got {self.sample_rate}")
        object.__setattr__(self, "samples", arr)

    @property
    def num_samples(self) -> int:
        """Number of samples in the clip."""
        return int(self.samples.shape[0])

    def __len__(self) -> int:
        return self.num_samples

    @property
    def duration_seconds(self) -> float:
        """Length of the clip in seconds."""
        return self.num_samples / float(self.sample_rate)

    @property
    def is_empty(self) -> bool:
        """Whether the clip holds any samples."""
        return self.num_samples == 0

    def seconds_to_samples(self, seconds: float) -> int:
        """Convert a time in seconds to a sample count (rounded)."""
        return round(seconds * self.sample_rate)

    def samples_to_seconds(self, n: int) -> float:
        """Convert a sample count to seconds."""
        return n / float(self.sample_rate)

    def clamp_index(self, index: int) -> int:
        """Clamp a sample index into ``[0, num_samples]``."""
        return max(0, min(index, self.num_samples))

    def with_samples(self, samples: np.ndarray) -> AudioClip:
        """Return a new clip with the same sample rate and different samples."""
        return AudioClip(samples=samples, sample_rate=self.sample_rate)

    def slice_seconds(self, start: float, end: float) -> AudioClip:
        """Return the region ``[start, end)`` seconds as a new clip.

        Both bounds are clamped into the clip; a reversed or empty window
        yields an empty clip rather than raising.
        """
        i = self.clamp_index(self.seconds_to_samples(start))
        j = self.clamp_index(self.seconds_to_samples(end))
        if j < i:
            j = i
        return self.with_samples(self.samples[i:j])

    def concat(self, other: AudioClip) -> AudioClip:
        """Join ``other`` onto the end of this clip.

        The clips must share a sample rate.
        """
        if other.sample_rate != self.sample_rate:
            raise ValueError(
                "cannot concatenate clips with different sample rates "
                f"({self.sample_rate} vs {other.sample_rate})"
            )
        return self.with_samples(np.concatenate([self.samples, other.samples]))

    def __add__(self, other: AudioClip) -> AudioClip:
        return self.concat(other)

    def apply_gain_db(self, gain_db: float) -> AudioClip:
        """Scale amplitude by ``gain_db`` decibels (negative attenuates)."""
        factor = float(10.0 ** (gain_db / 20.0))
        return self.with_samples(self.samples * factor)

    def fade_in(self, seconds: float) -> AudioClip:
        """Apply a linear fade-in over the first ``seconds`` of the clip."""
        n = min(self.seconds_to_samples(seconds), self.num_samples)
        if n <= 0:
            return self
        out = self.samples.copy()
        out[:n] *= np.linspace(0.0, 1.0, n, dtype=np.float32)
        return self.with_samples(out)

    def fade_out(self, seconds: float) -> AudioClip:
        """Apply a linear fade-out over the last ``seconds`` of the clip."""
        n = min(self.seconds_to_samples(seconds), self.num_samples)
        if n <= 0:
            return self
        out = self.samples.copy()
        out[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
        return self.with_samples(out)
