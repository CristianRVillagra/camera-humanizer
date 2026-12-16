"""The extension manifest agrees with the code."""

from __future__ import annotations

import tomllib
from pathlib import Path

from camera_humanizer import about

MANIFEST = Path(__file__).resolve().parent.parent / "src" / "camera_humanizer" / "blender_manifest.toml"


def _manifest() -> dict:
    return tomllib.loads(MANIFEST.read_text(encoding="utf-8"))


def test_version_matches():
    assert _manifest()["version"] == about.version_string()


def test_identity_fields():
    m = _manifest()
    assert m["id"] == "camera_humanizer"
    assert m["name"] == about.NAME
    assert m["type"] == "add-on"
    assert m["license"] == ["SPDX:GPL-3.0-or-later"]
    assert m["website"] == about.REPOSITORY_URL


def test_tagline_follows_platform_rules():
    tagline = _manifest()["tagline"]
    assert len(tagline) <= 64
    assert not tagline.endswith(".")


def test_permission_reasons_follow_platform_rules():
    for reason in _manifest()["permissions"].values():
        assert len(reason) <= 64
        assert not reason.endswith(".")
