"""Kick-drum impulses for the optional MIDI sync.

Pure Python (no ``bpy``). From a list of kick Note-On events (time + velocity)
it evaluates, at any time ``t`` in seconds:

* ``kick_loc_impulse`` - a short push along the camera's viewing axis, in
  metres (negative local Z = towards what the camera sees).
* ``kick_fstop_drop`` - how far the f-stop drops below its base value.
* ``kick_focus_defocus`` - a focus-distance shift in metres.

Every impulse is ``A * decay(t - t_kick)`` for ``t >= t_kick``, where decay is
an exponential with time constant ``decay_ms``. Velocity scales it linearly
(0..127).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class KickEvent:
    time_s: float
    velocity: int  # 0..127


@dataclass(frozen=True)
class ImpulseConfig:
    loc_amp_m: float          # peak push along the viewing axis
    fstop_drop: float         # f-stop drop at the peak
    focus_defocus_m: float    # focus-distance shift in metres
    decay_ms: float           # exponential decay time constant


def _velocity_scale(velocity: int) -> float:
    """Linear velocity scaling: 0 -> 0.0, 127 -> 1.0."""
    return max(0.0, min(1.0, velocity / 127.0))


def _exp_decay(dt_s: float, decay_s: float) -> float:
    """Exponential decay. ``dt_s < 0`` returns 0 (impulse not started yet)."""
    if dt_s < 0.0 or decay_s <= 0.0:
        return 0.0
    return math.exp(-dt_s / decay_s)


@dataclass(frozen=True)
class _CompiledKicks:
    """Pre-processed kicks: sorted times plus per-kick velocity scales."""
    times: tuple[float, ...]
    scales: tuple[float, ...]
    decay_s: float

    def evaluate(self, t: float) -> float:
        """Sum of the impulses active at ``t``."""
        if not self.times or t < self.times[0]:
            return 0.0
        total = 0.0
        # Only look back ~6 decay constants: older kicks contribute < 0.25 %.
        window = 6.0 * self.decay_s
        for ti, si in zip(self.times, self.scales):
            if ti > t:
                break
            if t - ti > window:
                continue
            total += si * _exp_decay(t - ti, self.decay_s)
        return total


def compile_kicks(kicks: list[KickEvent], decay_ms: float) -> _CompiledKicks:
    """Sort and pre-scale the kicks for fast evaluation."""
    sorted_kicks = sorted(kicks, key=lambda k: k.time_s)
    times = tuple(k.time_s for k in sorted_kicks)
    scales = tuple(_velocity_scale(k.velocity) for k in sorted_kicks)
    return _CompiledKicks(times=times, scales=scales, decay_s=max(0.001, decay_ms / 1000.0))


# ---------------------------------------------------------------------------
# Per-channel outputs.
# ---------------------------------------------------------------------------

def kick_loc_impulse(compiled: _CompiledKicks, t: float, amp_m: float) -> float:
    """Push along the camera's local Z axis (negative = towards the subject)."""
    return -amp_m * compiled.evaluate(t)


def kick_fstop_drop(compiled: _CompiledKicks, t: float, amp_stops: float) -> float:
    """How far the f-stop drops below its base value (always >= 0)."""
    return amp_stops * compiled.evaluate(t)


def kick_focus_defocus(compiled: _CompiledKicks, t: float, amp_m: float) -> float:
    """Focus-distance shift. The sign alternates per kick so focus never drifts."""
    if not compiled.times or t < compiled.times[0]:
        return 0.0
    total = 0.0
    window = 6.0 * compiled.decay_s
    for idx, (ti, si) in enumerate(zip(compiled.times, compiled.scales)):
        if ti > t:
            break
        if t - ti > window:
            continue
        sign = 1.0 if (idx % 2 == 0) else -1.0
        total += sign * si * _exp_decay(t - ti, compiled.decay_s)
    return amp_m * total
