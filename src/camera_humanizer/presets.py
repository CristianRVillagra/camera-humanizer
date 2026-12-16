"""Preset files (JSON). Pure Python (no ``bpy``).

A preset is a ``{property_name: value}`` dict with the amounts, speeds and
on/off switches of every layer, saved as one JSON file per preset.

This module does not decide where the folder lives: the Blender side passes
the folder in (see ``preset_io.get_presets_dir``).
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Optional


# Characters allowed in preset names (safe on every file system).
# Letters and digits of any language, spaces, "_", "-" and parentheses.
_VALID_NAME = re.compile(r"^[\w \-()]+$")

# File format version. Bump it if the saved shape changes, so load_preset can
# migrate older files.
PRESET_FORMAT_VERSION = 1


@dataclass
class PresetMeta:
    """A preset found on disk."""
    name: str
    path: str


def is_valid_name(name: str) -> bool:
    """True if ``name`` is a valid, non-empty preset name."""
    if not name or not name.strip():
        return False
    stripped = name.strip()
    if len(stripped) > 64 or stripped.startswith("."):
        return False
    return bool(_VALID_NAME.match(stripped))


def preset_path(presets_dir: str, name: str) -> str:
    """Path of the JSON file for preset ``name`` inside ``presets_dir``."""
    return os.path.join(presets_dir, f"{name.strip()}.json")


def list_presets(presets_dir: str) -> list[PresetMeta]:
    """Presets in ``presets_dir``, sorted alphabetically.

    Returns an empty list (and creates nothing) if the folder does not exist.
    """
    if not os.path.isdir(presets_dir):
        return []
    out: list[PresetMeta] = []
    for filename in sorted(os.listdir(presets_dir)):
        if not filename.endswith(".json"):
            continue
        name = filename[: -len(".json")]
        out.append(PresetMeta(name=name, path=os.path.join(presets_dir, filename)))
    return out


def save_preset(presets_dir: str, name: str, data: dict) -> str:
    """Save ``data`` as ``presets_dir/<name>.json``, creating the folder if needed.

    The data is wrapped with the format version and the preset name so future
    versions can migrate it. Returns the path written. Raises ``ValueError``
    for an invalid name.
    """
    if not is_valid_name(name):
        raise ValueError(f"Invalid preset name: {name!r}")
    os.makedirs(presets_dir, exist_ok=True)
    path = preset_path(presets_dir, name)
    envelope = {
        "format_version": PRESET_FORMAT_VERSION,
        "name": name.strip(),
        "data": data,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(envelope, f, indent=2, ensure_ascii=False)
    return path


class PresetError(Exception):
    """A preset file exists but cannot be read."""


def load_preset(presets_dir: str, name: str) -> Optional[dict]:
    """Read a preset. Returns its ``data`` dict, or ``None`` if it does not exist.

    Raises :class:`PresetError` if the file is damaged or not a preset.
    """
    path = preset_path(presets_dir, name)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            envelope = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise PresetError(str(exc)) from exc
    if not isinstance(envelope, dict):
        raise PresetError("not a preset file")
    # Older flat format: the dict itself is the data.
    data = envelope.get("data", envelope)
    if not isinstance(data, dict):
        raise PresetError("not a preset file")
    return data


def delete_preset(presets_dir: str, name: str) -> bool:
    """Delete a preset file. Returns True if it existed."""
    path = preset_path(presets_dir, name)
    if not os.path.isfile(path):
        return False
    os.remove(path)
    return True
