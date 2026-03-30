"""Quality metrics for an edit.

The metrics here answer three questions about an edit:

* Did the parts we *did not* touch survive intact? (:func:`preserved_snr`)
* Are the seams where audio was joined smooth, or do they click?
  (:func:`seam_discontinuity`)
* If we have ground-truth events, how well does the detector find them?
  (:func:`event_prf`)

They read the :class:`~sonoscript.manifest.EditManifest` produced by the editor
to line the original and edited clips back up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .clip import AudioClip
from .events import SoundEvent
from .manifest import EditManifest

_EPS = 1e-10


def segmental_snr(reference: np.ndarray, test: np.ndarray, frame_size: int = 1024) -> float:
    """Frame-averaged signal-to-noise ratio, in decibels.

    ``test`` is treated as ``reference`` plus noise; frames whose reference
    energy is negligible are skipped so silence does not dominate the average.
    """
    n = min(reference.shape[0], test.shape[0])
    if n == 0:
        return float("inf")
    reference = reference[:n]
    noise = reference - test[:n]

    ratios: list[float] = []
    for i in range(0, n, frame_size):
        sig = float(np.sum(reference[i : i + frame_size] ** 2))
        err = float(np.sum(noise[i : i + frame_size] ** 2))
        if sig <= _EPS:
            continue
        ratios.append(10.0 * np.log10(sig / (err + _EPS)))
    return float(np.mean(ratios)) if ratios else float("inf")


def preserved_snr(
    original: AudioClip, edited: AudioClip, manifest: EditManifest
) -> float:
    """Segmental SNR over the regions the edit was supposed to leave untouched.

    A high value means the edit was well localised — the audio away from the
    edit points came through unchanged.
    """
    ref_parts: list[np.ndarray] = []
    test_parts: list[np.ndarray] = []
    for (o0, o1), (e0, e1) in manifest.preserved_pairs():
        length = min(o1 - o0, e1 - e0)
        if length <= 0:
            continue
        ref_parts.append(original.samples[o0 : o0 + length])
        test_parts.append(edited.samples[e0 : e0 + length])
    if not ref_parts:
        return float("inf")
    return segmental_snr(np.concatenate(ref_parts), np.concatenate(test_parts))


def seam_discontinuity(clip: AudioClip, seams: list[int], radius: int = 8) -> float:
    """Mean sample-to-sample jump around each seam, averaged over all seams.

    Values near zero mean the crossfades did their job; a large value flags an
    audible click. Returns ``0.0`` when there are no seams.
    """
    if not seams:
        return 0.0
    samples = clip.samples
    scores: list[float] = []
    for seam in seams:
        lo = max(1, seam - radius)
        hi = min(samples.shape[0], seam + radius)
        if hi - lo < 2:
            continue
        jumps = np.abs(np.diff(samples[lo:hi]))
        scores.append(float(jumps.max()))
    return float(np.mean(scores)) if scores else 0.0


@dataclass(frozen=True)
class PrecisionRecall:
    """Detection scores against a set of reference events."""

    precision: float
    recall: float
    f1: float
    true_positives: int
    predicted: int
    reference: int


def event_prf(
    predicted: list[SoundEvent],
    reference: list[SoundEvent],
    tolerance: float = 0.1,
) -> PrecisionRecall:
    """Match ``predicted`` events to ``reference`` events by onset time.

    Each reference event may be matched at most once, to the nearest predicted
    onset within ``tolerance`` seconds. Returns precision, recall and F1.
    """
    matched: set[int] = set()
    true_positives = 0
    for event in predicted:
        best_j: int | None = None
        best_distance = tolerance
        for j, ref in enumerate(reference):
            if j in matched:
                continue
            distance = abs(event.onset - ref.onset)
            if distance <= best_distance:
                best_distance = distance
                best_j = j
        if best_j is not None:
            matched.add(best_j)
            true_positives += 1

    false_positives = len(predicted) - true_positives
    false_negatives = len(reference) - true_positives
    precision = _ratio(true_positives, true_positives + false_positives)
    recall = _ratio(true_positives, true_positives + false_negatives)
    denom = precision + recall
    f1 = (2.0 * precision * recall / denom) if denom else 0.0
    return PrecisionRecall(
        precision, recall, f1, true_positives, len(predicted), len(reference)
    )


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 1.0


@dataclass(frozen=True)
class EditReport:
    """A compact summary of how an edit turned out."""

    num_edits: int
    input_seconds: float
    output_seconds: float
    preserved_snr_db: float
    seam_discontinuity: float
    num_seams: int

    def to_dict(self) -> dict[str, Any]:
        """A JSON-friendly view (non-finite SNR becomes ``None``)."""
        snr = self.preserved_snr_db
        return {
            "num_edits": self.num_edits,
            "input_seconds": round(self.input_seconds, 4),
            "output_seconds": round(self.output_seconds, 4),
            "preserved_snr_db": round(snr, 3) if math.isfinite(snr) else None,
            "seam_discontinuity": round(self.seam_discontinuity, 6),
            "num_seams": self.num_seams,
        }


def evaluate_edit(original: AudioClip, script: str) -> EditReport:
    """Apply ``script`` to ``original`` and report on the result."""
    from .dsl.parser import parse_script
    from .editor import Editor

    commands = parse_script(script)
    editor = Editor(original)
    editor.apply_all(commands)
    edited = editor.render()
    manifest = editor.manifest
    return EditReport(
        num_edits=len(commands),
        input_seconds=original.duration_seconds,
        output_seconds=edited.duration_seconds,
        preserved_snr_db=preserved_snr(original, edited, manifest),
        seam_discontinuity=seam_discontinuity(edited, manifest.seams()),
        num_seams=len(manifest.seams()),
    )
