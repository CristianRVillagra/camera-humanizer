"""Add-on settings, stored per scene in ``scene.camera_humanizer``.

Amounts are shown in friendly units (millimetres, degrees, breaths per
minute) and converted to metres / radians when the plan is built.

Property identifiers are kept stable on purpose: preset files store them.
"""

from __future__ import annotations

import math

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import PropertyGroup

from . import constants as C


def _camera_only(self, obj):
    return obj.type == "CAMERA"


def _preset_items_callback(self, context):
    from . import preset_io
    return preset_io.preset_enum_items(self, context)


class CameraHumanizerSettings(PropertyGroup):
    # --- Target -------------------------------------------------------------
    camera: PointerProperty(
        type=bpy.types.Object,
        name="Camera",
        description="The camera that gets the hand-held motion",
        poll=_camera_only,
    )
    use_scene_range: BoolProperty(
        name="Use Scene Frame Range",
        description="Animate the scene's whole frame range. Turn off to choose the frames yourself",
        default=True,
    )
    frame_start: IntProperty(
        name="Start",
        description="First frame that gets hand-held motion",
        default=1,
        min=0,
    )
    frame_end: IntProperty(
        name="End",
        description="Last frame that gets hand-held motion (included)",
        default=250,
        min=0,
    )
    strength: FloatProperty(
        name="Strength",
        description="Scales every movement at once. 1 uses the amounts below as they are, 2 doubles them, 0.5 halves them",
        default=C.DEFAULT_STRENGTH,
        min=0.0,
        soft_max=3.0,
        max=10.0,
    )

    # --- Advanced -----------------------------------------------------------
    frame_step: IntProperty(
        name="Keyframe Step",
        description="Insert a keyframe every N frames. Keep 1 when Hand Tremor is on; higher values make lighter files but smooth out the fast shake",
        default=C.DEFAULT_FRAME_STEP,
        min=1,
        max=10,
    )
    seed: IntProperty(
        name="Seed",
        description="Change it to get a different take with the same settings. The same seed and settings always give the same motion",
        default=42,
        min=0,
    )

    # --- Hand tremor (micro-shake) ------------------------------------------
    micro_shake_enabled: BoolProperty(
        name="Hand Tremor",
        description="Small, fast shake of the hands holding the camera",
        default=True,
    )
    micro_shake_loc_amp_mm: FloatProperty(
        name="Position (mm)",
        description="How far the camera moves, in millimetres",
        default=C.DEFAULT_MICRO_SHAKE_LOC_AMP_MM, min=0.0, soft_max=500.0,
    )
    micro_shake_rot_amp_deg: FloatProperty(
        name="Rotation (°)",
        description="How far the camera turns, in degrees",
        default=C.DEFAULT_MICRO_SHAKE_ROT_AMP_DEG, min=0.0, soft_max=30.0,
    )
    micro_shake_freq_hz: FloatProperty(
        name="Speed (Hz)",
        description="How fast it shakes, in movements per second",
        default=C.DEFAULT_MICRO_SHAKE_FREQ_HZ, min=0.1, soft_max=15.0,
    )

    # --- Drift --------------------------------------------------------------
    drift_enabled: BoolProperty(
        name="Drift",
        description="Slow wandering of the framing, like an operator who can't hold perfectly still",
        default=True,
    )
    drift_loc_amp_mm: FloatProperty(
        name="Position (mm)",
        description="How far the camera moves, in millimetres",
        default=C.DEFAULT_DRIFT_LOC_AMP_MM, min=0.0, soft_max=1000.0,
    )
    drift_rot_amp_deg: FloatProperty(
        name="Rotation (°)",
        description="How far the camera turns, in degrees",
        default=C.DEFAULT_DRIFT_ROT_AMP_DEG, min=0.0, soft_max=30.0,
    )
    drift_freq_hz: FloatProperty(
        name="Speed (Hz)",
        description="How fast it drifts, in movements per second",
        default=C.DEFAULT_DRIFT_FREQ_HZ, min=0.01, soft_max=2.0,
    )

    # --- Breathing ----------------------------------------------------------
    breathing_enabled: BoolProperty(
        name="Breathing",
        description="The operator's breathing: a gentle rise and fall that always follows gravity",
        default=True,
    )
    breathing_loc_amp_mm: FloatProperty(
        name="Position (mm)",
        description="How far the camera rises and falls, in millimetres",
        default=C.DEFAULT_BREATHING_LOC_AMP_MM, min=0.0, soft_max=1000.0,
    )
    breathing_rot_amp_deg: FloatProperty(
        name="Rotation (°)",
        description="How much the breath tilts the camera through the arms, in degrees",
        default=C.DEFAULT_BREATHING_ROT_AMP_DEG, min=0.0, soft_max=30.0,
    )
    breathing_rate_rpm: FloatProperty(
        name="Breaths per Minute",
        description="Breathing rate. About 12-20 at rest, higher after effort",
        default=C.DEFAULT_BREATHING_RATE_RPM, min=4.0, soft_max=30.0,
    )

    # --- Energy variation (capacity modulation) ----------------------------
    capacity_enabled: BoolProperty(
        name="Energy Variation",
        description="Makes the whole motion grow and calm down over time, so it never feels like a loop",
        default=True,
    )
    capacity_variability: FloatProperty(
        name="Amount",
        description="How much the energy changes. 0 = constant, 1 = from still to double",
        default=C.DEFAULT_CAPACITY_VARIABILITY, min=0.0, max=1.0,
        subtype="FACTOR",
    )
    capacity_period_s: FloatProperty(
        name="Cycle (s)",
        description="Rough time, in seconds, between calm and energetic moments",
        default=C.DEFAULT_CAPACITY_PERIOD_S, min=2.0, soft_max=120.0,
    )

    # --- Axis variation (per-channel envelope) -----------------------------
    envelope_enabled: BoolProperty(
        name="Axis Variation",
        description="Lets each direction calm down and wake up on its own, so the shake is never the same on every axis",
        default=True,
    )
    envelope_min_factor: FloatProperty(
        name="Calmest Level",
        description="How quiet an axis can get, as a share of its full amount. 0 = it can stop completely, 1 = always full",
        default=C.DEFAULT_ENVELOPE_MIN_FACTOR, min=0.0, max=1.0,
        subtype="FACTOR",
    )
    envelope_period_s: FloatProperty(
        name="Cycle (s)",
        description="Rough time, in seconds, for an axis to go from calm to full and back",
        default=C.DEFAULT_ENVELOPE_PERIOD_S, min=1.0, soft_max=60.0,
    )

    # --- MIDI sync (optional) ----------------------------------------------
    midi_enabled: BoolProperty(
        name="Music Sync (MIDI)",
        description="React to the kick drum of a MIDI file: a small punch on every hit and, optionally, a focus pulse",
        default=False,
    )
    midi_path: StringProperty(
        name="MIDI File",
        description="A .mid file with the drum part. Kick notes are 35 and 36 (General MIDI), on any channel",
        subtype="FILE_PATH",
        default="",
    )
    midi_start_frame: IntProperty(
        name="MIDI Starts at Frame",
        description="Frame where the beginning of the MIDI file plays. Use the frame where the song starts in your timeline (new Blender scenes start at frame 1)",
        default=1,
    )
    kick_impulse_loc_mm: FloatProperty(
        name="Kick Punch (mm)",
        description="How far each kick pushes the camera towards what it sees, in millimetres",
        default=C.DEFAULT_KICK_IMPULSE_LOC_MM, min=0.0, soft_max=500.0,
    )
    kick_impulse_decay_ms: FloatProperty(
        name="Punch Release (ms)",
        description="How long each punch takes to settle, in milliseconds",
        default=C.DEFAULT_KICK_IMPULSE_DECAY_MS, min=10.0, soft_max=1000.0,
    )
    kick_fstop_drop: FloatProperty(
        name="Aperture Pulse (f-stops)",
        description="How far the f-stop drops on each kick (lower f-stop = more blur). Needs Depth of Field on the camera",
        default=C.DEFAULT_KICK_FSTOP_DROP, min=0.0, soft_max=4.0,
    )
    kick_focus_defocus_m: FloatProperty(
        name="Focus Pulse (m)",
        description="How far the focus shifts on each kick, in metres. Needs Depth of Field on the camera",
        default=C.DEFAULT_KICK_FOCUS_DEFOCUS_M, min=0.0, soft_max=0.5,
    )

    # --- Presets ------------------------------------------------------------
    active_preset: EnumProperty(
        name="Preset",
        description="Saved settings. Pick one and press Apply",
        items=_preset_items_callback,
    )

    # --- Conversion to the pure algorithm ----------------------------------

    def frame_range(self, scene) -> tuple[int, int]:
        if self.use_scene_range:
            return scene.frame_start, scene.frame_end
        return self.frame_start, self.frame_end

    def micro_shake_cfg(self):
        from . import noise_layers as nl
        if not self.micro_shake_enabled:
            return None
        return nl.MicroShakeConfig(
            loc_amp_m=self.strength * self.micro_shake_loc_amp_mm / 1000.0,
            rot_amp_rad=self.strength * math.radians(self.micro_shake_rot_amp_deg),
            freq_hz=self.micro_shake_freq_hz,
        )

    def drift_cfg(self):
        from . import noise_layers as nl
        if not self.drift_enabled:
            return None
        return nl.DriftConfig(
            loc_amp_m=self.strength * self.drift_loc_amp_mm / 1000.0,
            rot_amp_rad=self.strength * math.radians(self.drift_rot_amp_deg),
            freq_hz=self.drift_freq_hz,
        )

    def breathing_cfg(self):
        from . import noise_layers as nl
        if not self.breathing_enabled:
            return None
        return nl.BreathingConfig(
            loc_amp_m=self.strength * self.breathing_loc_amp_mm / 1000.0,
            rate_rpm=self.breathing_rate_rpm,
            rot_amp_rad=self.strength * math.radians(self.breathing_rot_amp_deg),
        )

    def capacity_cfg(self):
        from . import noise_layers as nl
        if not self.capacity_enabled:
            return None
        return nl.CapacityConfig(
            variability=self.capacity_variability,
            period_s=self.capacity_period_s,
        )

    def envelope_cfg(self):
        from . import noise_layers as nl
        if not self.envelope_enabled:
            return None
        return nl.EnvelopeConfig(
            min_factor=self.envelope_min_factor,
            period_s=self.envelope_period_s,
        )

    def impulse_cfg(self, use_fstop: bool = True, use_focus: bool = True):
        from . import midi_impulse as mi
        return mi.ImpulseConfig(
            loc_amp_m=self.strength * self.kick_impulse_loc_mm / 1000.0,
            fstop_drop=self.kick_fstop_drop if use_fstop else 0.0,
            focus_defocus_m=self.kick_focus_defocus_m if use_focus else 0.0,
            decay_ms=self.kick_impulse_decay_ms,
        )


CLASSES = (CameraHumanizerSettings,)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.camera_humanizer = PointerProperty(type=CameraHumanizerSettings)


def unregister():
    if hasattr(bpy.types.Scene, "camera_humanizer"):
        del bpy.types.Scene.camera_humanizer
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
