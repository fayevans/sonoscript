import json

import numpy as np

from sonoscript.clip import AudioClip
from sonoscript.editor import Editor
from sonoscript.manifest import EditManifest, Segment


def test_to_dict_is_json_serialisable():
    manifest = EditManifest(16000, crossfade=160)
    manifest.segments.append(Segment("keep", (0, 100), (0, 100)))
    manifest.segments.append(Segment("insert", (100, 200), None))

    restored = json.loads(json.dumps(manifest.to_dict()))
    assert restored["sample_rate"] == 16000
    assert restored["crossfade"] == 160
    assert restored["segments"][1]["original"] is None


def test_seams_are_segment_boundaries():
    manifest = EditManifest(8000)
    manifest.segments.extend(
        [Segment("keep", (0, 50), (0, 50)), Segment("keep", (50, 90), (60, 100))]
    )
    assert manifest.seams() == [50]


def test_preserved_pairs_trims_by_crossfade():
    manifest = EditManifest(8000, crossfade=5)
    manifest.segments.append(Segment("keep", (0, 100), (0, 100)))
    assert manifest.preserved_pairs() == [((5, 95), (5, 95))]


def test_editor_populates_manifest():
    clip = AudioClip(np.zeros(16000, dtype=np.float32), 16000)
    editor = Editor(clip)
    editor.delete_region(0.4, 0.6).render()
    assert editor.manifest.to_dict()["segments"]
