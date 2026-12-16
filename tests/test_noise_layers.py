"""Tests for the motion layers."""

from __future__ import annotations

import math

from camera_humanizer import noise_layers as nl


def _ms_cfg(loc_mm=2.0, rot_deg=0.2, freq=5.0):
    return nl.MicroShakeConfig(
        loc_amp_m=loc_mm / 1000.0,
        rot_amp_rad=math.radians(rot_deg),
        freq_hz=freq,
    )


def _drift_cfg(loc_mm=10.0, rot_deg=0.5, freq=0.2):
    return nl.DriftConfig(
        loc_amp_m=loc_mm / 1000.0,
        rot_amp_rad=math.radians(rot_deg),
        freq_hz=freq,
    )


def _breath_cfg(loc_mm=3.0, rate=15.0, rot_deg=0.0):
    return nl.BreathingConfig(
        loc_amp_m=loc_mm / 1000.0,
        rate_rpm=rate,
        rot_amp_rad=math.radians(rot_deg),
    )


def _cap_cfg(var=0.5, period=20.0):
    return nl.CapacityConfig(variability=var, period_s=period)


def _env_cfg(min_factor=0.2, period=8.0):
    return nl.EnvelopeConfig(min_factor=min_factor, period_s=period)


# ---------------------------------------------------------------------------
# Micro-shake.
# ---------------------------------------------------------------------------

def test_micro_shake_within_loc_amplitude():
    cfg = _ms_cfg(loc_mm=2.0)
    seed = 42
    samples = [
        nl.micro_shake(t * 0.01, nl.CHANNEL_LOC_X, cfg, seed)
        for t in range(5000)
    ]
    bound = cfg.loc_amp_m * 1.05
    assert max(abs(s) for s in samples) <= bound


def test_micro_shake_within_rot_amplitude():
    cfg = _ms_cfg(rot_deg=0.2)
    seed = 7
    samples = [
        nl.micro_shake(t * 0.01, nl.CHANNEL_ROT_X, cfg, seed)
        for t in range(5000)
    ]
    bound = cfg.rot_amp_rad * 1.05
    assert max(abs(s) for s in samples) <= bound


def test_micro_shake_axes_are_independent():
    cfg = _ms_cfg()
    seed = 99
    xs = [nl.micro_shake(t * 0.01, nl.CHANNEL_LOC_X, cfg, seed) for t in range(500)]
    ys = [nl.micro_shake(t * 0.01, nl.CHANNEL_LOC_Y, cfg, seed) for t in range(500)]
    assert xs != ys


def test_micro_shake_zero_freq_returns_zero():
    cfg = nl.MicroShakeConfig(loc_amp_m=0.01, rot_amp_rad=0.01, freq_hz=0.0)
    assert nl.micro_shake(1.5, nl.CHANNEL_LOC_X, cfg, 1) == 0.0


# ---------------------------------------------------------------------------
# Drift.
# ---------------------------------------------------------------------------

def test_drift_within_amplitude():
    cfg = _drift_cfg(loc_mm=10.0)
    seed = 5
    samples = [
        nl.drift(t * 0.1, nl.CHANNEL_LOC_X, cfg, seed)
        for t in range(5000)
    ]
    assert max(abs(s) for s in samples) <= cfg.loc_amp_m * 1.05


def test_drift_evolves_slowly():
    # Over 0.5 s of drift at 0.2 Hz the change never exceeds the amplitude.
    cfg = _drift_cfg(loc_mm=10.0, freq=0.2)
    seed = 11
    samples = [nl.drift(t * 0.04, nl.CHANNEL_LOC_X, cfg, seed) for t in range(500)]
    deltas = [abs(samples[i] - samples[i - 1]) for i in range(1, len(samples))]
    assert max(deltas) < cfg.loc_amp_m  # between consecutive frames at 25 Hz


# ---------------------------------------------------------------------------
# Breathing.
# ---------------------------------------------------------------------------

def test_breathing_rotation_zero_when_rot_amp_zero():
    """Without rot_amp_rad (default 0), breathing leaves rotation alone."""
    cfg = _breath_cfg(loc_mm=3.0, rot_deg=0.0)
    assert nl.breathing(1.0, nl.CHANNEL_ROT_X, cfg, 0) == 0.0
    assert nl.breathing(1.0, nl.CHANNEL_ROT_Y, cfg, 0) == 0.0
    assert nl.breathing(1.0, nl.CHANNEL_ROT_Z, cfg, 0) == 0.0


def test_breathing_rotation_active_when_rot_amp_set():
    """Con rot_amp_rad > 0, breathing transfiere a rotation ("brazos")."""
    cfg = _breath_cfg(loc_mm=3.0, rot_deg=0.5)
    seed = 0
    rot_samples = [nl.breathing(t * 0.05, nl.CHANNEL_ROT_X, cfg, seed) for t in range(2000)]
    assert max(abs(s) for s in rot_samples) > 0.0


def test_breathing_rotation_within_amplitude():
    cfg = _breath_cfg(loc_mm=0.0, rot_deg=0.5)
    bound = math.radians(0.5)
    for t in range(0, 500):
        for ch in (nl.CHANNEL_ROT_X, nl.CHANNEL_ROT_Y, nl.CHANNEL_ROT_Z):
            v = nl.breathing(t * 0.05, ch, cfg, 0)
            assert abs(v) <= bound + 1e-9


def test_breathing_rot_x_has_larger_amplitude_than_yz():
    """The X axis (vertical tilt) gets more of the breath than Y/Z."""
    cfg = _breath_cfg(loc_mm=0.0, rot_deg=1.0)
    seed = 11
    x_max = max(abs(nl.breathing(t * 0.05, nl.CHANNEL_ROT_X, cfg, seed)) for t in range(2000))
    y_max = max(abs(nl.breathing(t * 0.05, nl.CHANNEL_ROT_Y, cfg, seed)) for t in range(2000))
    assert x_max > y_max


def test_breathing_z_has_larger_amplitude_than_xy():
    cfg = _breath_cfg(loc_mm=10.0)
    seed = 3
    z_samples = [nl.breathing(t * 0.05, nl.CHANNEL_LOC_Z, cfg, seed) for t in range(2000)]
    x_samples = [nl.breathing(t * 0.05, nl.CHANNEL_LOC_X, cfg, seed) for t in range(2000)]
    assert max(z_samples) > max(x_samples)


def test_breathing_zero_rate_returns_zero():
    cfg = nl.BreathingConfig(loc_amp_m=0.01, rate_rpm=0.0)
    assert nl.breathing(0.5, nl.CHANNEL_LOC_Z, cfg, 0) == 0.0


# ---------------------------------------------------------------------------
# Capacity modulation.
# ---------------------------------------------------------------------------

def test_capacity_returns_one_with_zero_variability():
    cfg = nl.CapacityConfig(variability=0.0, period_s=20.0)
    for t in (0.0, 1.0, 5.0, 100.0):
        assert nl.capacity_multiplier(t, cfg, 0) == 1.0


def test_capacity_stays_in_range():
    cfg = _cap_cfg(var=0.5)
    seed = 7
    samples = [nl.capacity_multiplier(t * 0.5, cfg, seed) for t in range(5000)]
    for s in samples:
        assert 1.0 - cfg.variability - 1e-9 <= s <= 1.0 + cfg.variability + 1e-9


def test_capacity_is_not_constant_with_variability():
    cfg = _cap_cfg(var=0.5)
    seed = 7
    samples = [nl.capacity_multiplier(t * 1.0, cfg, seed) for t in range(200)]
    assert max(samples) - min(samples) > 0.1


# ---------------------------------------------------------------------------
# Channel envelope (per-channel independence).
# ---------------------------------------------------------------------------

def test_envelope_returns_one_when_disabled():
    """min_factor=1.0 turns the effect off (constant multiplier of 1)."""
    cfg = nl.EnvelopeConfig(min_factor=1.0, period_s=8.0)
    for ch in (nl.CHANNEL_LOC_X, nl.CHANNEL_ROT_Y):
        for t in (0.0, 1.0, 5.0, 100.0):
            assert nl.channel_envelope(t, ch, cfg, 0) == 1.0


def test_envelope_stays_in_range():
    """The envelope always stays in [min_factor, 1]."""
    cfg = _env_cfg(min_factor=0.2)
    seed = 9
    for ch in (nl.CHANNEL_LOC_X, nl.CHANNEL_LOC_Y, nl.CHANNEL_ROT_Z):
        samples = [nl.channel_envelope(t * 0.1, ch, cfg, seed) for t in range(2000)]
        for s in samples:
            assert cfg.min_factor - 1e-9 <= s <= 1.0 + 1e-9


def test_envelope_is_not_constant():
    """With min_factor < 1 the envelope changes over time."""
    cfg = _env_cfg(min_factor=0.2)
    seed = 9
    # 5000 samples cover several full cycles
    samples = [nl.channel_envelope(t * 0.2, nl.CHANNEL_LOC_X, cfg, seed) for t in range(5000)]
    assert max(samples) - min(samples) > 0.1


def test_envelope_independent_per_channel():
    """Distintos canales tienen seeds distintos → curvas independientes."""
    cfg = _env_cfg(min_factor=0.0)
    seed = 13
    x_samples = [nl.channel_envelope(t * 0.1, nl.CHANNEL_LOC_X, cfg, seed) for t in range(500)]
    y_samples = [nl.channel_envelope(t * 0.1, nl.CHANNEL_LOC_Y, cfg, seed) for t in range(500)]
    # They must not be identical
    diffs = [abs(x - y) for x, y in zip(x_samples, y_samples)]
    assert max(diffs) > 0.1


# ---------------------------------------------------------------------------
# Determinismo cross-llamada.
# ---------------------------------------------------------------------------

def test_all_layers_deterministic_with_same_seed():
    ms = _ms_cfg()
    dr = _drift_cfg()
    br = _breath_cfg()
    ca = _cap_cfg()
    seed = 17
    run1 = []
    run2 = []
    for t_step in range(500):
        t = t_step * 0.04
        for ch in (nl.CHANNEL_LOC_X, nl.CHANNEL_LOC_Z, nl.CHANNEL_ROT_Y):
            run1.append(nl.micro_shake(t, ch, ms, seed))
            run2.append(nl.micro_shake(t, ch, ms, seed))
            run1.append(nl.drift(t, ch, dr, seed))
            run2.append(nl.drift(t, ch, dr, seed))
            run1.append(nl.breathing(t, ch, br, seed))
            run2.append(nl.breathing(t, ch, br, seed))
        run1.append(nl.capacity_multiplier(t, ca, seed))
        run2.append(nl.capacity_multiplier(t, ca, seed))
    assert run1 == run2
