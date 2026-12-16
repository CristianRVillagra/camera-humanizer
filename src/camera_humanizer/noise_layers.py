"""The motion layers that make a camera feel hand-held.

Pure Python (no ``bpy``). Every layer returns a scalar for a time ``t`` (in
seconds) and a global ``seed``. :mod:`planner` adds the layers together.

Layers:
    * micro_shake ("Hand Tremor"): small, fast shake (~5 Hz).
    * drift: slow wandering of the framing (~0.2 Hz).
    * breathing: the operator's breathing (~15 breaths per minute), a sine
      wave with a random phase per channel.
    * capacity ("Energy Variation"): a very slow multiplier (~0.05 Hz) on the
      overall amplitude. This is what keeps the motion from feeling like a loop.
    * channel envelope ("Axis Variation"): a slow multiplier per axis, so one
      axis can calm down while another keeps moving.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .utils import hash_to_unit, perlin1d, perlin1d_octaves


# ---------------------------------------------------------------------------
# Sub-seeds per layer and per axis. They keep the layers statistically
# independent: without them location.x and rotation.x would move in phase
# and the shake would look artificial.
# ---------------------------------------------------------------------------

_SUB_MICRO_SHAKE = 1001
_SUB_DRIFT = 2003
_SUB_BREATHING = 3007
_SUB_CAPACITY = 4013
_SUB_ENVELOPE = 5021

_AXIS_X = 11
_AXIS_Y = 13
_AXIS_Z = 17

CHANNEL_LOC_X = "loc_x"
CHANNEL_LOC_Y = "loc_y"
CHANNEL_LOC_Z = "loc_z"
CHANNEL_ROT_X = "rot_x"
CHANNEL_ROT_Y = "rot_y"
CHANNEL_ROT_Z = "rot_z"

CHANNEL_AXIS_SEED = {
    CHANNEL_LOC_X: _AXIS_X,
    CHANNEL_LOC_Y: _AXIS_Y,
    CHANNEL_LOC_Z: _AXIS_Z,
    CHANNEL_ROT_X: _AXIS_X * 31,
    CHANNEL_ROT_Y: _AXIS_Y * 31,
    CHANNEL_ROT_Z: _AXIS_Z * 31,
}


# ---------------------------------------------------------------------------
# Immutable per-layer settings.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MicroShakeConfig:
    loc_amp_m: float
    rot_amp_rad: float
    freq_hz: float
    octaves: int = 2


@dataclass(frozen=True)
class DriftConfig:
    loc_amp_m: float
    rot_amp_rad: float
    freq_hz: float


@dataclass(frozen=True)
class BreathingConfig:
    loc_amp_m: float
    rate_rpm: float
    rot_amp_rad: float = 0.0  # subtle transfer of the breath to the arms


@dataclass(frozen=True)
class CapacityConfig:
    variability: float  # 0..1; effective multiplier range = [1 - var, 1 + var]
    period_s: float


@dataclass(frozen=True)
class EnvelopeConfig:
    """Per-channel envelope: a slow multiplier in [min_factor, 1], independent
    for every channel. One axis can calm down while another keeps shaking,
    so the motion never feels uniform across axes.
    """
    min_factor: float  # 0..1; value at the bottom of the wave
    period_s: float


# ---------------------------------------------------------------------------
# Layer evaluation.
# ---------------------------------------------------------------------------

def _channel_amp(channel: str, loc_amp: float, rot_amp: float) -> float:
    return rot_amp if channel.startswith("rot_") else loc_amp


def micro_shake(t: float, channel: str, cfg: MicroShakeConfig, seed: int) -> float:
    """Small, fast hand tremor."""
    if cfg.freq_hz <= 0.0:
        return 0.0
    x = t * cfg.freq_hz
    axis_seed = CHANNEL_AXIS_SEED[channel]
    sub = seed ^ _SUB_MICRO_SHAKE ^ axis_seed
    n = perlin1d_octaves(x, sub, octaves=cfg.octaves, persistence=0.5, lacunarity=2.0)
    return n * _channel_amp(channel, cfg.loc_amp_m, cfg.rot_amp_rad)


def drift(t: float, channel: str, cfg: DriftConfig, seed: int) -> float:
    """Slow wandering of the framing."""
    if cfg.freq_hz <= 0.0:
        return 0.0
    x = t * cfg.freq_hz
    axis_seed = CHANNEL_AXIS_SEED[channel]
    sub = seed ^ _SUB_DRIFT ^ axis_seed
    n = perlin1d(x, sub)
    return n * _channel_amp(channel, cfg.loc_amp_m, cfg.rot_amp_rad)


def breathing(t: float, channel: str, cfg: BreathingConfig, seed: int) -> float:
    """Breathing: a sine wave at ``rate_rpm`` with a random phase per channel.

    It moves location (strong on Z, gentle on X/Y) and, optionally, rotation:
    the breath travelling into the operator's arms. Rotation channels use
    ``rot_amp_rad`` (0 disables them).
    """
    if cfg.rate_rpm <= 0.0:
        return 0.0
    freq_hz = cfg.rate_rpm / 60.0
    axis_seed = CHANNEL_AXIS_SEED[channel]
    sub = seed ^ _SUB_BREATHING ^ axis_seed
    phase = hash_to_unit(sub, 0) * math.pi  # phase in [-pi, pi]

    if channel.startswith("rot_"):
        if cfg.rot_amp_rad <= 0.0:
            return 0.0
        # The arms pass the breath on mostly as a vertical tilt (rot_x);
        # rot_y / rot_z get a smaller share.
        axis_weight = 1.0 if channel == CHANNEL_ROT_X else 0.4
        return math.sin(2.0 * math.pi * freq_hz * t + phase) * cfg.rot_amp_rad * axis_weight

    # location
    axis_weight = 1.0 if channel == CHANNEL_LOC_Z else 0.3
    return math.sin(2.0 * math.pi * freq_hz * t + phase) * cfg.loc_amp_m * axis_weight


def capacity_multiplier(t: float, cfg: CapacityConfig, seed: int) -> float:
    """Slow scalar that multiplies the overall amplitude of the other layers.

    Returns a value in [1 - variability, 1 + variability]. A variability of 0
    turns the effect off (always 1.0).
    """
    if cfg.variability <= 0.0 or cfg.period_s <= 0.0:
        return 1.0
    freq_hz = 1.0 / cfg.period_s
    x = t * freq_hz
    sub = seed ^ _SUB_CAPACITY
    n = perlin1d(x, sub)  # ~[-1, 1]
    return 1.0 + n * cfg.variability


def channel_envelope(t: float, channel: str, cfg: EnvelopeConfig, seed: int) -> float:
    """Slow per-channel multiplier in [min_factor, 1].

    Unlike ``capacity_multiplier`` (global), every axis has its own slow
    wave: sometimes X shakes hard while Y barely moves, then they swap.

    The value goes from ``min_factor`` (bottom) to ``1.0`` (top) and never
    exceeds 1. A ``min_factor`` of 1.0 or a period of 0 returns 1.0 (off).
    """
    if cfg.min_factor >= 1.0 or cfg.period_s <= 0.0:
        return 1.0
    freq_hz = 1.0 / cfg.period_s
    x = t * freq_hz
    axis_seed = CHANNEL_AXIS_SEED[channel]
    sub = seed ^ _SUB_ENVELOPE ^ axis_seed
    n = perlin1d(x, sub)  # ~[-1, 1]
    # Map [-1, 1] to [min_factor, 1].
    unit = (n + 1.0) * 0.5  # ~[0, 1]
    return cfg.min_factor + unit * (1.0 - cfg.min_factor)
