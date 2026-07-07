"""sonoscript: text-guided audio editing.

The public surface is small: load a clip, describe edits in text, apply them and
write the result back out.
"""

from ._version import __version__
from .clip import AudioClip
from .detection import detect_events
from .editor import Editor, apply_script
from .evaluate import EditReport, evaluate_edit
from .events import SoundEvent
from .io_wav import load_wav, write_wav

__all__ = [
    "AudioClip",
    "EditReport",
    "Editor",
    "SoundEvent",
    "__version__",
    "apply_script",
    "detect_events",
    "evaluate_edit",
    "load_wav",
    "write_wav",
]
