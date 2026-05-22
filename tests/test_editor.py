import numpy as np
import pytest

from sonoscript.clip import AudioClip
from sonoscript.editor import EditError, Editor, apply_script


def _ramp(n: int, sample_rate: int = 16000) -> AudioClip:
    return AudioClip(np.linspace(-0.5, 0.5, n, dtype=np.float32), sample_rate)


def test_delete_region_shortens_and_preserves_head():
    clip = _ramp(16000)
    out = Editor(clip).delete_region(0.4, 0.6).render()
    assert out.num_samples < clip.num_samples
    np.testing.assert_allclose(out.samples[:4000], clip.samples[:4000], atol=1e-6)


def test_insert_event_lengthens_clip():
    clip = _ramp(16000)
    event = np.full(1600, 0.2, dtype=np.float32)
    out = Editor(clip).insert_event(event, 0.5).render()
    assert out.num_samples > clip.num_samples


def test_replace_region_swaps_in_new_audio():
    clip = AudioClip(np.zeros(16000, dtype=np.float32), 16000)
    event = np.full(1600, 0.9, dtype=np.float32)
    out = Editor(clip).replace_region(0.5, 0.6, event).render()
    assert np.max(np.abs(out.samples[8200:9400])) > 0.5


def test_overlapping_edits_raise():
    editor = Editor(_ramp(16000))
    editor.delete_region(0.2, 0.5)
    editor.delete_region(0.4, 0.7)
    with pytest.raises(EditError):
        editor.render()


def test_apply_script_runs_every_edit():
    clip = AudioClip(np.zeros(32000, dtype=np.float32), 16000)
    out = apply_script(clip, "insert bell at 1.0s\ndelete from 0.2s to 0.4s")
    assert isinstance(out, AudioClip)
    assert out.num_samples != clip.num_samples


def test_manifest_tracks_segments_and_seams():
    editor = Editor(_ramp(16000))
    editor.delete_region(0.4, 0.6).render()
    assert len(editor.manifest.segments) == 2
    assert editor.manifest.seams()


def test_insert_past_end_is_clamped():
    clip = _ramp(16000)  # one second long
    event = np.full(800, 0.3, dtype=np.float32)
    out = Editor(clip).insert_event(event, 10.0).render()
    # The event is appended at the end rather than lost or erroring.
    assert out.num_samples > clip.num_samples
    assert np.max(np.abs(out.samples[-800:])) > 0.1
