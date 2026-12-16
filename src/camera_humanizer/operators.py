"""Operators: Generate, Remove and Use Scene Camera."""

from __future__ import annotations

import os
import re

import bpy
from bpy.types import Operator

from . import anim_compat, dof, rig
from . import constants as C
from . import midi_impulse as mi
from . import planner as planner_mod
from .i18n import rpt_
from .keyframe_writer import write_channel
from .midi_file import MidiFileError, read as read_midi


def _settings(context):
    return context.scene.camera_humanizer


def _camera_in_scene(context, cam) -> bool:
    return cam is not None and context.scene.objects.get(cam.name) is cam


def _load_kicks(path: str) -> list[mi.KickEvent]:
    data = read_midi(bpy.path.abspath(path))
    return [mi.KickEvent(time_s=n.time_s, velocity=n.velocity) for n in data.notes_in(C.KICK_NOTES)]


# ---------------------------------------------------------------------------
# Generate.
# ---------------------------------------------------------------------------

class CAMERA_HUMANIZER_OT_generate(Operator):
    bl_idname = "camera_humanizer.generate"
    bl_label = "Generate Hand-Held Motion"
    bl_description = (
        "Add hand-held motion to the camera. Its own animation and settings are kept, "
        "and generating again replaces the previous take in the same frame range"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        s = _settings(context)
        if not _camera_in_scene(context, s.camera):
            cls.poll_message_set("Choose a camera from this scene first")
            return False
        return True

    def execute(self, context):
        scene = context.scene
        s = _settings(context)
        cam = s.camera
        frame_start, frame_end = s.frame_range(scene)
        if frame_end < frame_start:
            self.report({"ERROR"}, rpt_("The end frame comes before the start frame"))
            return {"CANCELLED"}
        if cam.library is not None:
            self.report({"ERROR"}, rpt_("This camera is linked from another file and can't be changed"))
            return {"CANCELLED"}

        # --- MIDI ---
        kicks: tuple[mi.KickEvent, ...] = ()
        if s.midi_enabled:
            if not s.midi_path:
                self.report({"WARNING"}, rpt_("Music Sync is on but no MIDI file is chosen, so it was skipped"))
            else:
                try:
                    kicks = tuple(_load_kicks(s.midi_path))
                except MidiFileError as exc:
                    self.report({"WARNING"}, rpt_("Could not read the MIDI file: {}").format(exc))
                if not kicks and s.midi_path:
                    self.report({"WARNING"}, rpt_("No kick drum notes (35 or 36) were found in the MIDI file"))

        use_midi = bool(s.midi_enabled and kicks)
        use_fstop = use_focus = False
        if use_midi:
            use_fstop, use_focus, reasons = dof.check(
                cam.data, s.kick_fstop_drop > 0.0, s.kick_focus_defocus_m > 0.0)
            for reason in reasons:
                self.report({"WARNING"}, rpt_(reason))

        base_fstop, base_focus = dof.baseline(cam.data)
        cfg = planner_mod.PlannerConfig(
            fps=scene.render.fps / scene.render.fps_base,
            frame_start=frame_start,
            frame_end=frame_end,
            frame_step=s.frame_step,
            seed=s.seed,
            micro_shake=s.micro_shake_cfg(),
            drift=s.drift_cfg(),
            breathing=s.breathing_cfg(),
            capacity=s.capacity_cfg(),
            envelope=s.envelope_cfg(),
            midi_enabled=use_midi,
            kicks=kicks,
            impulse=s.impulse_cfg(use_fstop, use_focus) if use_midi else None,
            midi_start_frame=s.midi_start_frame,
            dof_baseline_fstop=base_fstop,
            dof_baseline_focus_distance_m=base_focus,
        )
        plan = planner_mod.build_plan(cfg)

        helper = rig.ensure_rig(cam)
        wm = context.window_manager
        wm.progress_begin(0, max(1, len(plan)))
        try:
            values = rig.solve_helper_motion(
                scene, cam, helper, plan,
                progress=lambda i, total: wm.progress_update(i),
            )
        finally:
            wm.progress_end()

        ad = helper.animation_data
        if ad is not None and ad.action is not None and ad.action.users > 1:
            # Shared with a duplicated helper (Alt+D): give this one its own copy
            # so the other camera keeps its motion.
            ad.action = ad.action.copy()
        anim_compat.ensure_action(helper, f"{helper.name}_Action")
        channels = (("location", 0), ("location", 1), ("location", 2),
                    ("rotation_euler", 0), ("rotation_euler", 1), ("rotation_euler", 2))
        for (path, index), vals in zip(channels, values):
            write_channel(helper, path, index, plan.frames, vals, frame_start, frame_end)

        dof.write(cam, plan, frame_start, frame_end, use_fstop, use_focus)

        msg = rpt_("Hand-held motion added to frames {start}-{end}").format(
            start=frame_start, end=frame_end)
        if use_midi:
            if len(kicks) == 1:
                msg += " " + rpt_("(1 kick)")
            else:
                msg += " " + rpt_("({count} kicks)").format(count=len(kicks))
        self.report({"INFO"}, msg)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Remove.
# ---------------------------------------------------------------------------

_LEGACY_ACTION = re.compile(r"_HandheldDelta_Handheld(\.\d+)?$")


class CAMERA_HUMANIZER_OT_remove(Operator):
    bl_idname = "camera_humanizer.remove"
    bl_label = "Remove Hand-Held Motion"
    bl_description = (
        "Remove the hand-held motion and the helper object, and put the camera back "
        "exactly as it was (position, parent and depth of field)"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        cam = _settings(context).camera
        if cam is None:
            cls.poll_message_set("Choose a camera first")
            return False
        if rig.find_helper(cam) is None and dof.STATE_KEY not in cam.data:
            cls.poll_message_set("This camera has no hand-held motion")
            return False
        return True

    def execute(self, context):
        cam = _settings(context).camera
        removed_rig = rig.remove_rig(cam)
        removed_dof = dof.remove(cam.data)

        # Clean up empty actions left behind by earlier, unreleased builds.
        for action in list(bpy.data.actions):
            if action.users == 0 and not action.use_fake_user and _LEGACY_ACTION.search(action.name):
                bpy.data.actions.remove(action)

        context.view_layer.update()
        if removed_rig or removed_dof:
            self.report({"INFO"}, rpt_("Hand-held motion removed. The camera is back to how it was"))
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Helpers.
# ---------------------------------------------------------------------------

class CAMERA_HUMANIZER_OT_use_scene_camera(Operator):
    bl_idname = "camera_humanizer.use_scene_camera"
    bl_label = "Use Scene Camera"
    bl_description = "Pick the active object if it is a camera, otherwise the scene's camera"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = context.active_object
        cam = obj if obj is not None and obj.type == "CAMERA" else context.scene.camera
        if cam is None:
            self.report({"WARNING"}, rpt_("This scene has no camera"))
            return {"CANCELLED"}
        _settings(context).camera = cam
        return {"FINISHED"}


CLASSES = (
    CAMERA_HUMANIZER_OT_generate,
    CAMERA_HUMANIZER_OT_remove,
    CAMERA_HUMANIZER_OT_use_scene_camera,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
