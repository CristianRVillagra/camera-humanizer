"""Default values and fixed numbers used by Camera Humanizer.

Pure Python (no ``bpy``): importable and testable outside Blender.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# MIDI
# ---------------------------------------------------------------------------

# General MIDI drum map: 35 = Acoustic Bass Drum, 36 = Bass Drum 1.
KICK_NOTE_ACOUSTIC = 35
KICK_NOTE_STANDARD = 36
KICK_NOTES = frozenset({KICK_NOTE_ACOUSTIC, KICK_NOTE_STANDARD})

# ---------------------------------------------------------------------------
# Motion layers: conservative defaults.
# Distances are shown to the user in millimetres and rotations in degrees;
# they are converted to metres / radians before reaching the algorithm.
# ---------------------------------------------------------------------------

# Overall strength: one multiplier applied to every layer amplitude.
DEFAULT_STRENGTH = 1.0

# Hand tremor: small, fast shake (~5 Hz).
DEFAULT_MICRO_SHAKE_LOC_AMP_MM = 1.5
DEFAULT_MICRO_SHAKE_ROT_AMP_DEG = 0.15
DEFAULT_MICRO_SHAKE_FREQ_HZ = 5.0

# Drift: slow wandering of the framing (~0.2 Hz).
DEFAULT_DRIFT_LOC_AMP_MM = 8.0
DEFAULT_DRIFT_ROT_AMP_DEG = 0.5
DEFAULT_DRIFT_FREQ_HZ = 0.2

# Breathing: the operator's breathing cycle.
DEFAULT_BREATHING_LOC_AMP_MM = 3.0
DEFAULT_BREATHING_ROT_AMP_DEG = 0.1  # subtle transfer of the breath to the arms
DEFAULT_BREATHING_RATE_RPM = 15.0  # breaths per minute

# Energy variation: slow multiplier on the overall amplitude (breaks the loop
# feeling). Effective multiplier range: [1 - variability, 1 + variability].
DEFAULT_CAPACITY_VARIABILITY = 0.5  # 0..1
DEFAULT_CAPACITY_PERIOD_S = 20.0

# Axis variation: every axis gets its own slow envelope between
# [min_factor, 1]. Unlike the energy variation (global), this one is per axis,
# so one axis can calm down while another keeps shaking.
DEFAULT_ENVELOPE_MIN_FACTOR = 0.2
DEFAULT_ENVELOPE_PERIOD_S = 8.0

# ---------------------------------------------------------------------------
# MIDI sync (optional).
# ---------------------------------------------------------------------------

# Kick punch: short push along the camera's viewing axis, exponential decay.
DEFAULT_KICK_IMPULSE_LOC_MM = 2.0
DEFAULT_KICK_IMPULSE_DECAY_MS = 200.0

# Depth of field on every kick (both optional, independent amounts).
# f-stop: how much the f-stop drops at the peak (lower = more blur).
DEFAULT_KICK_FSTOP_DROP = 0.5
# Focus distance: small focus shift in metres.
DEFAULT_KICK_FOCUS_DEFOCUS_M = 0.05

# Lowest f-stop the kick modulation is allowed to reach.
MIN_FSTOP = 0.5

# ---------------------------------------------------------------------------
# Sampling.
# ---------------------------------------------------------------------------

DEFAULT_FRAME_STEP = 1  # one keyframe per frame
DEFAULT_FPS = 24.0  # fallback when the scene does not expose fps yet
