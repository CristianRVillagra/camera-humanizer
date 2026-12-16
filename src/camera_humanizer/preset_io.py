"""Presets inside Blender: where they live, and the save / apply / delete operators.

The file format is handled by :mod:`presets` (pure Python).
"""

from __future__ import annotations

import os

import bpy
from bpy.props import StringProperty
from bpy.types import Operator

from . import presets as presets_mod
from .i18n import iface_, rpt_

# Settings stored in a preset. Scene-specific values (camera, MIDI file,
# frame range) are left out on purpose: they don't travel between projects.
PRESET_PROPS = (
    "strength",
    "seed",
    # Hand tremor
    "micro_shake_enabled",
    "micro_shake_loc_amp_mm",
    "micro_shake_rot_amp_deg",
    "micro_shake_freq_hz",
    # Drift
    "drift_enabled",
    "drift_loc_amp_mm",
    "drift_rot_amp_deg",
    "drift_freq_hz",
    # Breathing
    "breathing_enabled",
    "breathing_loc_amp_mm",
    "breathing_rot_amp_deg",
    "breathing_rate_rpm",
    # Energy variation
    "capacity_enabled",
    "capacity_variability",
    "capacity_period_s",
    # Axis variation
    "envelope_enabled",
    "envelope_min_factor",
    "envelope_period_s",
    # Music sync (without the MIDI file itself)
    "midi_enabled",
    "kick_impulse_loc_mm",
    "kick_impulse_decay_ms",
    "kick_fstop_drop",
    "kick_focus_defocus_m",
)

NONE_ID = "__none__"


def get_presets_dir() -> str:
    """Folder where this user's presets are stored."""
    package = __package__ or "camera_humanizer"
    path = None
    if package.startswith("bl_ext.") and hasattr(bpy.utils, "extension_path_user"):
        try:
            path = bpy.utils.extension_path_user(package, path="presets", create=True)
        except (ValueError, RuntimeError):
            path = None
    if path is None:
        path = os.path.join(bpy.utils.user_resource("CONFIG"), "camera_humanizer", "presets")
    return path


def serialize_props(props) -> dict:
    return {p: getattr(props, p) for p in PRESET_PROPS if hasattr(props, p)}


def deserialize_props(props, data: dict) -> int:
    """Apply a preset's values. Returns how many were applied."""
    applied = 0
    for prop, value in data.items():
        if prop in PRESET_PROPS and hasattr(props, prop):
            try:
                setattr(props, prop, value)
                applied += 1
            except (TypeError, ValueError):
                pass  # value of the wrong type in a hand-edited file
    return applied


# Blender keeps only weak references to dynamic enum strings: hold them here.
_enum_cache: list[tuple[str, str, str]] = []


def preset_enum_items(self, context):
    items = [(m.name, m.name, "") for m in presets_mod.list_presets(get_presets_dir())]
    if not items:
        items = [(NONE_ID, iface_("No presets yet"), "")]
    _enum_cache[:] = items
    return _enum_cache


def _selected(props) -> str | None:
    name = props.active_preset
    return None if not name or name == NONE_ID else name


# ---------------------------------------------------------------------------
# Operators.
# ---------------------------------------------------------------------------

class CAMERA_HUMANIZER_OT_save_preset(Operator):
    bl_idname = "camera_humanizer.save_preset"
    bl_label = "Save Preset"
    bl_description = "Save the current settings as a preset you can use in any project"
    bl_options = {"REGISTER"}

    new_name: StringProperty(
        name="Name",
        description="Preset name: letters, numbers, spaces, _ - and ( )",
        default="My Preset",
    )

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=320)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "new_name")
        if self.new_name and not presets_mod.is_valid_name(self.new_name):
            row = layout.row()
            row.alert = True
            row.label(text="Use only letters, numbers, spaces, _ - and ( )", icon="ERROR")

    def execute(self, context):
        props = context.scene.camera_humanizer
        name = (self.new_name or "").strip()
        if not presets_mod.is_valid_name(name):
            self.report({"ERROR"}, rpt_("Invalid preset name: {}").format(name))
            return {"CANCELLED"}
        presets_mod.save_preset(get_presets_dir(), name, serialize_props(props))
        props.active_preset = name
        self.report({"INFO"}, rpt_("Preset saved: {}").format(name))
        return {"FINISHED"}


class CAMERA_HUMANIZER_OT_load_preset(Operator):
    bl_idname = "camera_humanizer.load_preset"
    bl_label = "Apply Preset"
    bl_description = "Load the selected preset into the settings below"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return _selected(context.scene.camera_humanizer) is not None

    def execute(self, context):
        props = context.scene.camera_humanizer
        name = _selected(props)
        try:
            data = presets_mod.load_preset(get_presets_dir(), name)
        except presets_mod.PresetError as exc:
            self.report({"ERROR"}, rpt_("This preset file is damaged and can't be read: {}").format(exc))
            return {"CANCELLED"}
        if data is None:
            self.report({"ERROR"}, rpt_("Preset not found: {}").format(name))
            return {"CANCELLED"}
        deserialize_props(props, data)
        self.report({"INFO"}, rpt_("Preset applied: {}").format(name))
        return {"FINISHED"}


class CAMERA_HUMANIZER_OT_delete_preset(Operator):
    bl_idname = "camera_humanizer.delete_preset"
    bl_label = "Delete Preset"
    bl_description = "Delete the selected preset file"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return _selected(context.scene.camera_humanizer) is not None

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        props = context.scene.camera_humanizer
        name = _selected(props)
        if not presets_mod.delete_preset(get_presets_dir(), name):
            self.report({"WARNING"}, rpt_("Preset not found: {}").format(name))
            return {"CANCELLED"}
        self.report({"INFO"}, rpt_("Preset deleted: {}").format(name))
        return {"FINISHED"}


class CAMERA_HUMANIZER_OT_open_presets_folder(Operator):
    bl_idname = "camera_humanizer.open_presets_folder"
    bl_label = "Open Presets Folder"
    bl_description = "Open the folder with your preset files, to back them up or share them"

    def execute(self, context):
        path = get_presets_dir()
        os.makedirs(path, exist_ok=True)
        bpy.ops.wm.path_open(filepath=path)
        return {"FINISHED"}


CLASSES = (
    CAMERA_HUMANIZER_OT_save_preset,
    CAMERA_HUMANIZER_OT_load_preset,
    CAMERA_HUMANIZER_OT_delete_preset,
    CAMERA_HUMANIZER_OT_open_presets_folder,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
