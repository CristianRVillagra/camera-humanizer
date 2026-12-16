"""Tests for the kick-drum impulses."""

from __future__ import annotations

from camera_humanizer import midi_impulse as mi


def _kicks_simple():
    return [
        mi.KickEvent(time_s=1.0, velocity=127),
        mi.KickEvent(time_s=2.0, velocity=64),
        mi.KickEvent(time_s=3.0, velocity=0),
    ]


def test_compile_kicks_sorts():
    kicks = [
        mi.KickEvent(time_s=2.0, velocity=64),
        mi.KickEvent(time_s=1.0, velocity=127),
    ]
    c = mi.compile_kicks(kicks, decay_ms=200.0)
    assert c.times == (1.0, 2.0)


def test_no_impulse_before_first_kick():
    c = mi.compile_kicks(_kicks_simple(), decay_ms=200.0)
    assert mi.kick_loc_impulse(c, t=0.5, amp_m=0.002) == 0.0
    assert mi.kick_fstop_drop(c, t=0.5, amp_stops=1.0) == 0.0
    assert mi.kick_focus_defocus(c, t=0.5, amp_m=0.05) == 0.0


def test_loc_impulse_is_negative_at_kick():
    """Right at the kick, the push is close to its peak (negative sign)."""
    c = mi.compile_kicks([mi.KickEvent(time_s=1.0, velocity=127)], decay_ms=200.0)
    amp = 0.002
    v = mi.kick_loc_impulse(c, t=1.0, amp_m=amp)
    assert v < 0.0
    assert abs(v - (-amp)) < 1e-9


def test_loc_impulse_decays():
    c = mi.compile_kicks([mi.KickEvent(time_s=0.0, velocity=127)], decay_ms=100.0)
    amp = 0.002
    v0 = mi.kick_loc_impulse(c, t=0.0, amp_m=amp)
    v1 = mi.kick_loc_impulse(c, t=0.1, amp_m=amp)  # 1 vida media
    v2 = mi.kick_loc_impulse(c, t=0.5, amp_m=amp)  # 5 vidas medias
    assert abs(v0) > abs(v1) > abs(v2)
    # v1 ≈ v0 * e^-1 = v0 * 0.3679
    assert abs(abs(v1) - abs(v0) * 0.3678794) < 1e-6


def test_velocity_scales_impulse():
    full = mi.compile_kicks([mi.KickEvent(time_s=0.0, velocity=127)], decay_ms=200.0)
    half = mi.compile_kicks([mi.KickEvent(time_s=0.0, velocity=64)], decay_ms=200.0)
    amp = 0.002
    v_full = mi.kick_loc_impulse(full, t=0.0, amp_m=amp)
    v_half = mi.kick_loc_impulse(half, t=0.0, amp_m=amp)
    # 64/127 ≈ 0.504
    assert abs(v_half / v_full) - (64.0 / 127.0) < 1e-6


def test_fstop_drop_is_positive():
    c = mi.compile_kicks([mi.KickEvent(time_s=0.0, velocity=127)], decay_ms=200.0)
    v = mi.kick_fstop_drop(c, t=0.0, amp_stops=1.5)
    assert v > 0.0
    assert abs(v - 1.5) < 1e-9


def test_focus_defocus_alternates_sign():
    kicks = [
        mi.KickEvent(time_s=0.0, velocity=127),
        mi.KickEvent(time_s=10.0, velocity=127),
        mi.KickEvent(time_s=20.0, velocity=127),
    ]
    c = mi.compile_kicks(kicks, decay_ms=200.0)
    amp = 0.05
    v0 = mi.kick_focus_defocus(c, t=0.0, amp_m=amp)
    v1 = mi.kick_focus_defocus(c, t=10.0, amp_m=amp)
    v2 = mi.kick_focus_defocus(c, t=20.0, amp_m=amp)
    # idx 0 → +, idx 1 → -, idx 2 → +
    assert v0 > 0.0
    assert v1 < 0.0
    assert v2 > 0.0


def test_overlapping_kicks_sum():
    """Kicks closer than the decay time add up."""
    kicks = [
        mi.KickEvent(time_s=0.0, velocity=127),
        mi.KickEvent(time_s=0.05, velocity=127),
    ]
    c = mi.compile_kicks(kicks, decay_ms=200.0)
    amp = 0.002
    # At t=0.05 the first kick has decayed but still contributes.
    v = mi.kick_loc_impulse(c, t=0.05, amp_m=amp)
    # |v| > |amp| means overlap (tail of the first + peak of the second).
    assert abs(v) > amp


def test_empty_kicks_returns_zero():
    c = mi.compile_kicks([], decay_ms=200.0)
    assert mi.kick_loc_impulse(c, t=5.0, amp_m=0.002) == 0.0
