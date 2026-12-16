"""Sidebar panels: View3D > Sidebar (N) > Humanizer."""

from __future__ import annotations

import bpy
from bpy.types import Panel

from . import about, rig
from .i18n import iface_

CATEGORY = "Humanizer"


def _settings(context):
    return context.scene.camera_humanizer


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = CATEGORY


class CAMERA_HUMANIZER_PT_main(_Base, Panel):
    bl_label = "Camera Humanizer"
    bl_idname = "CAMERA_HUMANIZER_PT_main"

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        s = _settings(context)
        scene = context.scene

        # --- What and when ---
        col = layout.column()
        row = col.row(align=True)
        row.prop(s, "camera")
        row.operator("camera_humanizer.use_scene_camera", text="", icon="SCENE_DATA")

        col.prop(s, "use_scene_range")
        if s.use_scene_range:
            sub = col.row()
            sub.enabled = False
            sub.label(text=iface_("Frames {start} to {end}").format(
                start=scene.frame_start, end=scene.frame_end))
        else:
            sub = col.column(align=True)
            sub.prop(s, "frame_start")
            sub.prop(s, "frame_end")
        col.prop(s, "strength", slider=True)

        # --- Actions ---
        layout.separator()
        col = layout.column()
        big = col.row()
        big.scale_y = 1.5
        big.operator("camera_humanizer.generate", icon="OUTLINER_OB_CAMERA")
        col.operator("camera_humanizer.remove", icon="LOOP_BACK")

        self._draw_status(layout, s)

    @staticmethod
    def _draw_status(layout, s):
        cam = s.camera
        if cam is None:
            box = layout.box()
            box.label(text="Choose the camera to animate", icon="INFO")
            return

        box = layout.box()
        col = box.column(align=True)
        helper = rig.find_helper(cam)
        if helper is not None:
            col.label(text="Hand-held motion is on", icon="CHECKMARK")
            col.label(text=iface_("Helper object: {}").format(helper.name), icon="EMPTY_AXIS")
        else:
            col.label(text="No hand-held motion yet", icon="INFO")

        blocked = rig.rotation_constraints(cam)
        if blocked:
            warn = box.column(align=True)
            warn.alert = True
            warn.label(text=iface_("Constraint \"{}\" controls the rotation.").format(blocked[0]),
                       icon="ERROR")
            warn.label(text="The rotation shake will not be visible.")

        wants_dof = s.midi_enabled and (s.kick_fstop_drop > 0.0 or s.kick_focus_defocus_m > 0.0)
        if wants_dof and not cam.data.dof.use_dof:
            hint = box.column(align=True)
            hint.label(text="Depth of Field is off on this camera.", icon="INFO")
            hint.label(text="Aperture and focus pulses will be skipped.")


class CAMERA_HUMANIZER_PT_presets(_Base, Panel):
    bl_label = "Presets"
    bl_parent_id = "CAMERA_HUMANIZER_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        s = _settings(context)
        row = self.layout.row(align=True)
        row.prop(s, "active_preset", text="")
        row.operator("camera_humanizer.load_preset", text="Apply")
        row.operator("camera_humanizer.save_preset", text="", icon="ADD")
        row.operator("camera_humanizer.delete_preset", text="", icon="REMOVE")
        row.operator("camera_humanizer.open_presets_folder", text="", icon="FILE_FOLDER")


class _LayerPanel(_Base):
    """A collapsible section with an on/off switch in its header."""
    bl_parent_id = "CAMERA_HUMANIZER_PT_main"
    bl_options = {"DEFAULT_CLOSED"}
    toggle = ""
    props: tuple[str, ...] = ()

    def draw_header(self, context):
        self.layout.prop(_settings(context), self.toggle, text="")

    def draw(self, context):
        s = _settings(context)
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        col = layout.column(align=True)
        col.active = getattr(s, self.toggle)
        for name in self.props:
            col.prop(s, name)


class CAMERA_HUMANIZER_PT_tremor(_LayerPanel, Panel):
    bl_label = "Hand Tremor"
    toggle = "micro_shake_enabled"
    props = ("micro_shake_loc_amp_mm", "micro_shake_rot_amp_deg", "micro_shake_freq_hz")


class CAMERA_HUMANIZER_PT_drift(_LayerPanel, Panel):
    bl_label = "Drift"
    toggle = "drift_enabled"
    props = ("drift_loc_amp_mm", "drift_rot_amp_deg", "drift_freq_hz")


class CAMERA_HUMANIZER_PT_breathing(_LayerPanel, Panel):
    bl_label = "Breathing"
    toggle = "breathing_enabled"
    props = ("breathing_loc_amp_mm", "breathing_rot_amp_deg", "breathing_rate_rpm")


class CAMERA_HUMANIZER_PT_energy(_LayerPanel, Panel):
    bl_label = "Energy Variation"
    toggle = "capacity_enabled"
    props = ("capacity_variability", "capacity_period_s")


class CAMERA_HUMANIZER_PT_axis(_LayerPanel, Panel):
    bl_label = "Axis Variation"
    toggle = "envelope_enabled"
    props = ("envelope_min_factor", "envelope_period_s")


class CAMERA_HUMANIZER_PT_music(_LayerPanel, Panel):
    bl_label = "Music Sync (MIDI)"
    toggle = "midi_enabled"
    props = ("midi_path", "midi_start_frame", "kick_impulse_loc_mm", "kick_impulse_decay_ms",
             "kick_fstop_drop", "kick_focus_defocus_m")

    def draw(self, context):
        super().draw(context)
        col = self.layout.column(align=True)
        col.active = _settings(context).midi_enabled
        col.label(text="Reacts to kick drum notes 35 and 36", icon="INFO")


class CAMERA_HUMANIZER_PT_advanced(_Base, Panel):
    bl_label = "Advanced"
    bl_parent_id = "CAMERA_HUMANIZER_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        s = _settings(context)
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        col = layout.column(align=True)
        col.prop(s, "seed")
        col.prop(s, "frame_step")


class CAMERA_HUMANIZER_PT_about(_Base, Panel):
    bl_label = "About"
    bl_translation_context = "CameraHumanizer"
    bl_parent_id = "CAMERA_HUMANIZER_PT_main"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.label(text=f"{about.NAME} {about.version_string()}", translate=False)
        col.label(text=iface_("Created by {}").format(about.AUTHOR))
        col.label(text="Made for the Free Music Resources channel")
        col = layout.column(align=True)
        col.operator("wm.url_open", text="Website", icon="URL").url = about.WEBSITE_URL
        col.operator("wm.url_open", text="Documentation", icon="HELP").url = about.DOCS_URL
        col.operator("wm.url_open", text="Report a Problem", icon="ERROR").url = about.ISSUES_URL


CLASSES = (
    CAMERA_HUMANIZER_PT_main,
    CAMERA_HUMANIZER_PT_presets,
    CAMERA_HUMANIZER_PT_tremor,
    CAMERA_HUMANIZER_PT_drift,
    CAMERA_HUMANIZER_PT_breathing,
    CAMERA_HUMANIZER_PT_energy,
    CAMERA_HUMANIZER_PT_axis,
    CAMERA_HUMANIZER_PT_music,
    CAMERA_HUMANIZER_PT_advanced,
    CAMERA_HUMANIZER_PT_about,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
