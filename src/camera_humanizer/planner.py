"""Builds the animation plan: one sample per keyframe for every channel.

Pure Python (no ``bpy``). It adds up the layers from :mod:`noise_layers`,
optionally the kick impulses from :mod:`midi_impulse`, and returns an
:class:`AnimationPlan`. :mod:`keyframe_writer` (Blender side) turns the plan
into F-Curves.

All location / rotation values are expressed in the camera's own local frame
(X = right, Y = up, Z = backwards, the axis opposite to where it looks).
Breathing location is the exception: it is reported separately in world
coordinates so it always follows gravity, see :class:`AnimationPlan`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from . import constants as C
from . import midi_impulse as mi
from . import noise_layers as nl


# ---------------------------------------------------------------------------
# Settings and result.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PlannerConfig:
    fps: float
    frame_start: int
    frame_end: int                  # inclusive
    frame_step: int = 1
    seed: int = 0
    micro_shake: Optional[nl.MicroShakeConfig] = None
    drift: Optional[nl.DriftConfig] = None
    breathing: Optional[nl.BreathingConfig] = None
    capacity: Optional[nl.CapacityConfig] = None
    envelope: Optional[nl.EnvelopeConfig] = None
    # Optional MIDI sync.
    midi_enabled: bool = False
    kicks: tuple[mi.KickEvent, ...] = ()
    impulse: Optional[mi.ImpulseConfig] = None
    # Frame at which the MIDI file's time 0 happens.
    midi_start_frame: int = 0
    # Depth-of-field base values (what the camera already uses). The plan
    # returns ABSOLUTE values for focus distance and f-stop, built on top of
    # these, so the user's own settings are the resting point.
    dof_baseline_fstop: float = 2.8
    dof_baseline_focus_distance_m: float = 5.0


@dataclass
class AnimationPlan:
    """Planner output: parallel lists per channel, one entry per keyframe.

    ``loc_x/y/z`` hold every layer except breathing location, which is
    reported in ``breath_world_x/y/z`` in WORLD coordinates. The writer turns
    that vector into the camera's local frame before adding it, so the
    operator's breathing always moves along the real vertical (gravity), even
    when the camera points up or down.

    Breathing rotation (the breath travelling into the arms) is included in
    ``rot_x/y/z``, because the camera's own frame is a good stand-in for the
    operator's body.
    """
    frames: list[int] = field(default_factory=list)
    loc_x: list[float] = field(default_factory=list)
    loc_y: list[float] = field(default_factory=list)
    loc_z: list[float] = field(default_factory=list)
    rot_x: list[float] = field(default_factory=list)
    rot_y: list[float] = field(default_factory=list)
    rot_z: list[float] = field(default_factory=list)
    # Breathing location in WORLD coordinates (Z = up).
    breath_world_x: list[float] = field(default_factory=list)
    breath_world_y: list[float] = field(default_factory=list)
    breath_world_z: list[float] = field(default_factory=list)
    # Depth of field (only filled when MIDI sync has kicks). Absolute values.
    dof_fstop: list[float] = field(default_factory=list)
    dof_focus_distance: list[float] = field(default_factory=list)
    has_dof: bool = False

    def __len__(self) -> int:
        return len(self.frames)


# ---------------------------------------------------------------------------
# Plan.
# ---------------------------------------------------------------------------

def _channel_value(t: float, channel: str, cfg: PlannerConfig, capacity_mul: float,
                   include_breath: bool = True) -> float:
    """Sum of the layers for one channel at time ``t``.

    Multiplication order: ``(layers) * envelope[channel] * capacity``. The
    envelope is per channel; capacity is global.

    With ``include_breath=False`` breathing is left out: location channels
    report breathing separately in world coordinates (see
    :func:`_breath_world_value`).
    """
    val = 0.0
    if cfg.micro_shake is not None:
        val += nl.micro_shake(t, channel, cfg.micro_shake, cfg.seed)
    if cfg.drift is not None:
        val += nl.drift(t, channel, cfg.drift, cfg.seed)
    if include_breath and cfg.breathing is not None:
        val += nl.breathing(t, channel, cfg.breathing, cfg.seed)
    envelope_mul = (
        nl.channel_envelope(t, channel, cfg.envelope, cfg.seed)
        if cfg.envelope is not None
        else 1.0
    )
    return val * envelope_mul * capacity_mul


def _breath_world_value(t: float, channel: str, cfg: PlannerConfig,
                        capacity_mul: float) -> float:
    """Breathing only, for one location channel.

    The axis weights inside ``nl.breathing`` (Z = 1.0, X/Y = 0.3) are read as
    WORLD axes: world Z is gravity.
    """
    if cfg.breathing is None:
        return 0.0
    val = nl.breathing(t, channel, cfg.breathing, cfg.seed)
    envelope_mul = (
        nl.channel_envelope(t, channel, cfg.envelope, cfg.seed)
        if cfg.envelope is not None
        else 1.0
    )
    return val * envelope_mul * capacity_mul


def build_plan(cfg: PlannerConfig) -> AnimationPlan:
    """Build the full plan for ``[frame_start, frame_end]``."""
    if cfg.fps <= 0.0:
        raise ValueError("fps must be > 0")
    if cfg.frame_end < cfg.frame_start:
        raise ValueError("frame_end < frame_start")
    if cfg.frame_step < 1:
        raise ValueError("frame_step must be >= 1")

    plan = AnimationPlan()

    # The seed is anchored to frame_start: the "human" clock starts at 0 when
    # the range starts. Moving the range shifts the performance without
    # changing it. t_local is computed with a single division to avoid the
    # rounding error of subtracting two large floats.

    compiled_kicks: Optional[mi._CompiledKicks] = None
    if cfg.midi_enabled and cfg.impulse is not None and cfg.kicks:
        compiled_kicks = mi.compile_kicks(list(cfg.kicks), cfg.impulse.decay_ms)
        plan.has_dof = True

    frame = cfg.frame_start
    while frame <= cfg.frame_end:
        # Range-local time (layers) and MIDI time (kicks).
        t_local = (frame - cfg.frame_start) / cfg.fps
        t_midi = (frame - cfg.midi_start_frame) / cfg.fps

        capacity_mul = (
            nl.capacity_multiplier(t_local, cfg.capacity, cfg.seed)
            if cfg.capacity is not None
            else 1.0
        )

        loc_z_extra = 0.0
        if compiled_kicks is not None and cfg.impulse is not None:
            loc_z_extra = mi.kick_loc_impulse(compiled_kicks, t_midi, cfg.impulse.loc_amp_m)

        plan.frames.append(frame)
        # Location: every layer except breathing.
        plan.loc_x.append(_channel_value(t_local, nl.CHANNEL_LOC_X, cfg, capacity_mul,
                                         include_breath=False))
        plan.loc_y.append(_channel_value(t_local, nl.CHANNEL_LOC_Y, cfg, capacity_mul,
                                         include_breath=False))
        plan.loc_z.append(
            _channel_value(t_local, nl.CHANNEL_LOC_Z, cfg, capacity_mul,
                           include_breath=False) + loc_z_extra
        )
        # Breathing location, in WORLD coordinates.
        plan.breath_world_x.append(_breath_world_value(
            t_local, nl.CHANNEL_LOC_X, cfg, capacity_mul))
        plan.breath_world_y.append(_breath_world_value(
            t_local, nl.CHANNEL_LOC_Y, cfg, capacity_mul))
        plan.breath_world_z.append(_breath_world_value(
            t_local, nl.CHANNEL_LOC_Z, cfg, capacity_mul))
        # Rotation, breathing included.
        plan.rot_x.append(_channel_value(t_local, nl.CHANNEL_ROT_X, cfg, capacity_mul))
        plan.rot_y.append(_channel_value(t_local, nl.CHANNEL_ROT_Y, cfg, capacity_mul))
        plan.rot_z.append(_channel_value(t_local, nl.CHANNEL_ROT_Z, cfg, capacity_mul))

        if compiled_kicks is not None and cfg.impulse is not None:
            plan.dof_fstop.append(
                max(C.MIN_FSTOP, cfg.dof_baseline_fstop - mi.kick_fstop_drop(
                    compiled_kicks, t_midi, cfg.impulse.fstop_drop
                ))
            )
            plan.dof_focus_distance.append(
                cfg.dof_baseline_focus_distance_m
                + mi.kick_focus_defocus(compiled_kicks, t_midi, cfg.impulse.focus_defocus_m)
            )

        frame += cfg.frame_step

    return plan
