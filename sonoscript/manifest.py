"""A record of the edits applied to a clip.

The manifest is the bridge between editing and evaluation: it remembers, for
every edit, where it landed in both the original and the edited timeline. That
lets :mod:`sonoscript.evaluate` line the two clips up again.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List
