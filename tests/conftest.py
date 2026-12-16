"""Shared pytest setup.

Puts ``src/`` on ``sys.path`` so ``from camera_humanizer.X import Y`` works
without installing the package.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SRC = _REPO_ROOT / "src"

if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
