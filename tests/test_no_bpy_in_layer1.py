"""The algorithm modules must not import ``bpy``.

They are pure Python so they can run (and be tested) outside Blender. If one
of them imports bpy, this suite could no longer test the algorithm on its own.
"""

from __future__ import annotations

from pathlib import Path

PURE_MODULES = (
    "about.py",
    "constants.py",
    "utils.py",
    "noise_layers.py",
    "midi_impulse.py",
    "midi_file.py",
    "planner.py",
    "presets.py",
    "translations.py",
)


def test_pure_modules_do_not_import_bpy():
    pkg = Path(__file__).resolve().parent.parent / "src" / "camera_humanizer"
    offenders: list[str] = []
    for fname in PURE_MODULES:
        path = pkg / fname
        assert path.exists(), f"Missing {path}"
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith(("import bpy", "from bpy", "import mathutils", "from mathutils")):
                offenders.append(f"{fname}: {stripped}")
    assert not offenders, "Pure modules import Blender:\n  " + "\n  ".join(offenders)
