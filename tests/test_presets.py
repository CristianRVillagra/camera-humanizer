"""Tests for the preset files module."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from camera_humanizer import presets


def test_is_valid_name_accepts_normal():
    assert presets.is_valid_name("MyPreset")
    assert presets.is_valid_name("Rock 120bpm")
    assert presets.is_valid_name("preset_001")
    assert presets.is_valid_name("Action-Cam (wide)")


def test_is_valid_name_rejects_empty_and_weird():
    assert not presets.is_valid_name("")
    assert not presets.is_valid_name("   ")
    assert not presets.is_valid_name("evil/../etc")
    assert not presets.is_valid_name("naughty\\backslash")
    assert not presets.is_valid_name("question?")


def test_save_and_load_roundtrip():
    with tempfile.TemporaryDirectory() as tmp:
        data = {"micro_shake_loc_amp_mm": 8.0, "drift_freq_hz": 0.3, "envelope_enabled": True}
        path = presets.save_preset(tmp, "TestPreset", data)
        assert os.path.isfile(path)
        loaded = presets.load_preset(tmp, "TestPreset")
        assert loaded == data


def test_save_preset_creates_dir():
    with tempfile.TemporaryDirectory() as tmp:
        nested = os.path.join(tmp, "deep", "nested", "presets")
        assert not os.path.isdir(nested)
        presets.save_preset(nested, "X", {"a": 1})
        assert os.path.isdir(nested)


def test_save_rejects_invalid_name():
    with tempfile.TemporaryDirectory() as tmp:
        with pytest.raises(ValueError):
            presets.save_preset(tmp, "../escape", {"a": 1})
        with pytest.raises(ValueError):
            presets.save_preset(tmp, "", {"a": 1})


def test_load_returns_none_when_missing():
    with tempfile.TemporaryDirectory() as tmp:
        assert presets.load_preset(tmp, "Nope") is None


def test_load_handles_legacy_flat_format():
    """An older flat file (no envelope) still loads."""
    with tempfile.TemporaryDirectory() as tmp:
        path = presets.preset_path(tmp, "Legacy")
        with open(path, "w") as f:
            json.dump({"foo": 1, "bar": 2.0}, f)
        loaded = presets.load_preset(tmp, "Legacy")
        assert loaded == {"foo": 1, "bar": 2.0}


def test_list_presets_empty_dir():
    with tempfile.TemporaryDirectory() as tmp:
        assert presets.list_presets(tmp) == []


def test_list_presets_returns_alpha_sorted():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("Charlie", "Alpha", "Bravo"):
            presets.save_preset(tmp, name, {})
        names = [m.name for m in presets.list_presets(tmp)]
        assert names == ["Alpha", "Bravo", "Charlie"]


def test_list_presets_ignores_non_json():
    with tempfile.TemporaryDirectory() as tmp:
        presets.save_preset(tmp, "Real", {})
        with open(os.path.join(tmp, "README.md"), "w") as f:
            f.write("not a preset")
        with open(os.path.join(tmp, ".DS_Store"), "wb") as f:
            f.write(b"\x00")
        names = [m.name for m in presets.list_presets(tmp)]
        assert names == ["Real"]


def test_delete_preset_existing_returns_true():
    with tempfile.TemporaryDirectory() as tmp:
        presets.save_preset(tmp, "Doomed", {})
        assert presets.delete_preset(tmp, "Doomed") is True
        assert presets.load_preset(tmp, "Doomed") is None


def test_delete_preset_missing_returns_false():
    with tempfile.TemporaryDirectory() as tmp:
        assert presets.delete_preset(tmp, "Ghost") is False


def test_envelope_includes_format_version():
    with tempfile.TemporaryDirectory() as tmp:
        path = presets.save_preset(tmp, "Test", {"a": 1})
        with open(path, "r") as f:
            envelope = json.load(f)
        assert envelope["format_version"] == presets.PRESET_FORMAT_VERSION
        assert envelope["name"] == "Test"
        assert envelope["data"] == {"a": 1}


def test_names_in_any_language_are_valid():
    for name in ("手ぶれ 強め", "핸드헬드 1", "Câmera na mão", "Run-and-Gun (v2)"):
        assert presets.is_valid_name(name), name


def test_names_that_break_file_systems_are_rejected():
    for name in ("a/b", "a\\b", "a:b", ".hidden", "x" * 65, "what?"):
        assert not presets.is_valid_name(name), name
