import numpy as np

from sonoscript.clip import AudioClip
from sonoscript.editor import Editor
from sonoscript.evaluate import (
    evaluate_edit,
    event_prf,
    preserved_snr,
    seam_discontinuity,
    segmental_snr,
)
from sonoscript.events import SoundEvent


def test_segmental_snr_identical_is_high():
    x = np.random.default_rng(0).uniform(-1, 1, 4096).astype(np.float32)
    assert segmental_snr(x, x.copy()) > 60


def test_segmental_snr_drops_with_noise():
    rng = np.random.default_rng(1)
    x = rng.uniform(-1, 1, 4096).astype(np.float32)
    noisy = x + rng.normal(0, 0.1, 4096).astype(np.float32)
    assert segmental_snr(x, noisy) < 40


def test_preserved_snr_high_for_local_edit():
    rng = np.random.default_rng(2)
    clip = AudioClip(rng.uniform(-0.5, 0.5, 16000).astype(np.float32), 16000)
    editor = Editor(clip)
    editor.delete_region(0.4, 0.5)
    edited = editor.render()
    assert preserved_snr(clip, edited, editor.manifest) > 40


def test_seam_discontinuity_is_non_negative():
    clip = AudioClip(np.ones(16000, dtype=np.float32), 16000)
    editor = Editor(clip)
    editor.delete_region(0.4, 0.6)
    edited = editor.render()
    assert seam_discontinuity(edited, editor.manifest.seams()) >= 0.0


def test_event_prf_perfect_match():
    ref = [SoundEvent("a", 1.0, 1.2), SoundEvent("a", 2.0, 2.2)]
    pred = [SoundEvent("a", 1.01, 1.2), SoundEvent("a", 1.99, 2.2)]
    pr = event_prf(pred, ref)
    assert (pr.precision, pr.recall, pr.f1) == (1.0, 1.0, 1.0)


def test_event_prf_partial_recall():
    ref = [SoundEvent("a", 1.0, 1.2), SoundEvent("a", 5.0, 5.2)]
    pr = event_prf([SoundEvent("a", 1.0, 1.2)], ref)
    assert pr.recall == 0.5


def test_evaluate_edit_summarises():
    clip = AudioClip(np.zeros(32000, dtype=np.float32), 16000)
    report = evaluate_edit(clip, "insert bell at 1.0s").to_dict()
    assert report["num_edits"] == 1
    assert report["num_seams"] >= 1
