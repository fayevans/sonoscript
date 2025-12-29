"""sonoscript: text-guided audio editing.

The public surface is small: load a clip, describe edits in text, apply them and
write the result back out.
"""

from ._version import __version__
from .clip import AudioClip
from .editor import Editor, apply_script
from .events import SoundEvent
from .io_wav import load_wav, write_wav

__all__ = [
    "AudioClip",
    "Editor",
    "SoundEvent",
    "__version__",
    "apply_script",
    "load_wav",
    "write_wav",
]
