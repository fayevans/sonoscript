"""Energy-based sound-event detection.

A deliberately simple detector: compute a short-time RMS envelope, threshold it,
and turn the runs above the threshold into :class:`~sonoscript.events.SoundEvent`
objects. It is enough to resolve label targets like ``delete "bark" near 3s`` and
to give evaluation something to score against.
"""

from __future__ import annotations

import numpy as np

from .clip import AudioClip
from .events import SoundEvent

#: RMS below this is treated as silence, so a silent clip yields no events.
_SILENCE_FLOOR = 1e-6


def _framed(
    clip: AudioClip, frame_seconds: float, hop_seconds: float
) -> tuple[np.ndarray, int, np.ndarray]:
    """Return ``(frame_starts, frame_len, rms)`` for a short-time analysis."""
    frame = max(1, clip.seconds_to_samples(frame_seconds))
    hop = max(1, clip.seconds_to_samples(hop_seconds))
    samples = clip.samples
    n = samples.shape[0]
    if n == 0:
        return np.zeros(0, dtype=int), frame, np.zeros(0, dtype=np.float64)

    starts = np.arange(0, max(1, n - frame + 1), hop)
    rms = np.empty(starts.shape[0], dtype=np.float64)
    for idx, start in enumerate(starts):
        window = samples[start : start + frame]
        rms[idx] = float(np.sqrt(np.mean(window * window)))
    return starts, frame, rms


def rms_envelope(
    clip: AudioClip, frame_seconds: float = 0.02, hop_seconds: float = 0.01
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(frame_times, rms)``, the short-time RMS energy of ``clip``.

    ``frame_times`` are the centres of each analysis frame, in seconds.
    """
    starts, frame, rms = _framed(clip, frame_seconds, hop_seconds)
    times = (starts + frame / 2.0) / float(clip.sample_rate)
    return times, rms


def detect_events(
    clip: AudioClip,
    threshold: float | None = None,
    frame_seconds: float = 0.02,
    hop_seconds: float = 0.01,
    label: str = "event",
    min_duration: float = 0.05,
    merge_gap: float = 0.03,
) -> list[SoundEvent]:
    """Detect sound events as runs of energy above ``threshold``.

    When ``threshold`` is ``None`` it defaults to a fraction of the loudest
    frame, which adapts to the overall level of the clip. Events closer together
    than ``merge_gap`` are merged, and events shorter than ``min_duration`` are
    dropped as noise.
    """
    starts, frame, rms = _framed(clip, frame_seconds, hop_seconds)
    if rms.shape[0] == 0:
        return []
    peak = float(rms.max())
    if peak <= _SILENCE_FLOOR:
        # Nothing above the noise floor — an adaptive threshold of ~0 would
        # otherwise flag the whole clip as one giant event.
        return []
    if threshold is None:
        threshold = 0.15 * peak

    active = rms >= threshold
    events: list[SoundEvent] = []
    run_start: int | None = None
    for i, loud in enumerate(active):
        if loud and run_start is None:
            run_start = i
        elif not loud and run_start is not None:
            events.append(_event(starts, frame, run_start, i - 1, clip, label, rms))
            run_start = None
    if run_start is not None:
        events.append(_event(starts, frame, run_start, len(active) - 1, clip, label, rms))

    events = _merge_close(events, merge_gap)
    return [event for event in events if event.duration >= min_duration]


def _merge_close(events: list[SoundEvent], gap: float) -> list[SoundEvent]:
    """Merge same-label events separated by less than ``gap`` seconds."""
    if not events:
        return events
    merged = [events[0]]
    for event in events[1:]:
        last = merged[-1]
        if event.label == last.label and event.onset - last.offset <= gap:
            merged[-1] = SoundEvent(
                label=last.label,
                onset=last.onset,
                offset=event.offset,
                score=max(last.score, event.score),
            )
        else:
            merged.append(event)
    return merged


def _event(
    starts: np.ndarray,
    frame: int,
    first: int,
    last: int,
    clip: AudioClip,
    label: str,
    rms: np.ndarray,
) -> SoundEvent:
    sample_rate = clip.sample_rate
    onset = float(starts[first]) / sample_rate
    offset = min(clip.duration_seconds, float(starts[last] + frame) / sample_rate)
    score = float(rms[first : last + 1].max())
    return SoundEvent(label=label, onset=onset, offset=offset, score=score)
