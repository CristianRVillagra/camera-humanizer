"""Tests for :mod:`camera_humanizer.planner`."""

from __future__ import annotations

import math

import pytest

from camera_humanizer import midi_impulse as mi
from camera_humanizer import noise_layers as nl
from camera_humanizer import planner as p


def _base_cfg(**over):
    base = dict(
        fps=24.0,
        frame_start=1,
        frame_end=120,
        seed=42,
        micro_shake=nl.MicroShakeConfig(
            loc_amp_m=0.002, rot_amp_rad=math.radians(0.2), freq_hz=5.0,
        ),
        drift=nl.DriftConfig(
            loc_amp_m=0.01, rot_amp_rad=math.radians(0.5), freq_hz=0.2,
        ),
        breathing=nl.BreathingConfig(loc_amp_m=0.003, rate_rpm=15.0),
        capacity=nl.CapacityConfig(variability=0.3, period_s=20.0),
    )
    base.update(over)
    return p.PlannerConfig(**base)


def test_plan_length_matches_range():
    cfg = _base_cfg(frame_start=1, frame_end=120, frame_step=1)
    plan = p.build_plan(cfg)
    assert len(plan) == 120
    assert plan.frames[0] == 1
    assert plan.frames[-1] == 120


def test_plan_respects_frame_step():
    cfg = _base_cfg(frame_start=1, frame_end=10, frame_step=2)
    plan = p.build_plan(cfg)
    assert plan.frames == [1, 3, 5, 7, 9]


def test_plan_is_deterministic_same_seed():
    plan_a = p.build_plan(_base_cfg(seed=42))
    plan_b = p.build_plan(_base_cfg(seed=42))
    assert plan_a.loc_x == plan_b.loc_x
    assert plan_a.rot_z == plan_b.rot_z


def test_plan_differs_with_different_seed():
    plan_a = p.build_plan(_base_cfg(seed=42))
    plan_b = p.build_plan(_base_cfg(seed=43))
    assert plan_a.loc_x != plan_b.loc_x


def test_plan_seed_anchored_to_frame_start():
    """Moving the range shifts the performance without changing it."""
    plan_a = p.build_plan(_base_cfg(frame_start=1, frame_end=50))
    plan_b = p.build_plan(_base_cfg(frame_start=100, frame_end=149))
    # Same samples (except the frame numbers).
    assert plan_a.loc_x == plan_b.loc_x
    assert plan_a.rot_y == plan_b.rot_y
    assert plan_a.frames != plan_b.frames


def test_plan_without_midi_has_no_dof():
    plan = p.build_plan(_base_cfg())
    assert plan.has_dof is False
    assert plan.dof_fstop == []
    assert plan.dof_focus_distance == []


def test_plan_with_midi_emits_dof():
    kicks = (
        mi.KickEvent(time_s=1.0, velocity=127),
        mi.KickEvent(time_s=2.0, velocity=100),
    )
    cfg = _base_cfg(
        midi_enabled=True,
        kicks=kicks,
        impulse=mi.ImpulseConfig(
            loc_amp_m=0.002,
            fstop_drop=0.5,
            focus_defocus_m=0.05,
            decay_ms=200.0,
        ),
        dof_baseline_fstop=2.8,
        dof_baseline_focus_distance_m=5.0,
    )
    plan = p.build_plan(cfg)
    assert plan.has_dof is True
    assert len(plan.dof_fstop) == len(plan)
    # The f-stop never goes below the 0.5 floor.
    assert min(plan.dof_fstop) >= 0.5
    # Focus distance moves around its base value.
    assert abs(sum(plan.dof_focus_distance) / len(plan) - 5.0) < 0.1


def test_plan_validates_fps():
    with pytest.raises(ValueError):
        p.build_plan(_base_cfg(fps=0.0))


def test_plan_validates_range():
    with pytest.raises(ValueError):
        p.build_plan(_base_cfg(frame_start=100, frame_end=50))


def test_plan_with_no_layers_returns_zeros():
    cfg = p.PlannerConfig(
        fps=24.0, frame_start=1, frame_end=10, seed=0,
        micro_shake=None, drift=None, breathing=None, capacity=None,
    )
    plan = p.build_plan(cfg)
    assert all(v == 0.0 for v in plan.loc_x)
    assert all(v == 0.0 for v in plan.rot_x)


# ---------------------------------------------------------------------------
# World-aligned breathing
# ---------------------------------------------------------------------------

def test_breath_world_arrays_populated_when_breathing_enabled():
    """With breathing on, plan.breath_world_x/y/z are filled."""
    cfg = _base_cfg(frame_start=1, frame_end=60)
    plan = p.build_plan(cfg)
    assert len(plan.breath_world_x) == 60
    assert len(plan.breath_world_y) == 60
    assert len(plan.breath_world_z) == 60
    # Strong Z (axis_weight=1.0): must not be all zeros
    assert max(abs(v) for v in plan.breath_world_z) > 0.0


def test_breath_world_empty_when_breathing_disabled():
    """Without breathing the lists exist but are all zeros."""
    cfg = _base_cfg(breathing=None)
    plan = p.build_plan(cfg)
    assert all(v == 0.0 for v in plan.breath_world_x)
    assert all(v == 0.0 for v in plan.breath_world_y)
    assert all(v == 0.0 for v in plan.breath_world_z)


def test_loc_excludes_breathing_contribution():
    """loc_x/y/z do NOT include breathing (it is reported in breath_world)."""
    # Strong breathing vs no breathing: loc must be equal
    cfg_with_breath = _base_cfg(
        breathing=nl.BreathingConfig(loc_amp_m=0.020, rate_rpm=15.0)
    )
    cfg_no_breath = _base_cfg(breathing=None)

    plan_with = p.build_plan(cfg_with_breath)
    plan_no = p.build_plan(cfg_no_breath)

    # loc_x/y/z must be identical (breathing does not contribute)
    for i in range(len(plan_with)):
        assert plan_with.loc_x[i] == pytest.approx(plan_no.loc_x[i], abs=1e-12)
        assert plan_with.loc_y[i] == pytest.approx(plan_no.loc_y[i], abs=1e-12)
        assert plan_with.loc_z[i] == pytest.approx(plan_no.loc_z[i], abs=1e-12)

    # But breath_world_z must differ (strong breathing vs none)
    assert any(abs(plan_with.breath_world_z[i]) > 1e-6 for i in range(len(plan_with)))
    assert all(plan_no.breath_world_z[i] == 0.0 for i in range(len(plan_no)))


def test_rot_still_includes_breathing():
    """Rotation still includes breathing rotation (the arms)."""
    cfg_with = _base_cfg(
        breathing=nl.BreathingConfig(
            loc_amp_m=0.0,
            rate_rpm=15.0,
            rot_amp_rad=math.radians(1.0),
        )
    )
    cfg_no = _base_cfg(
        breathing=nl.BreathingConfig(loc_amp_m=0.0, rate_rpm=15.0, rot_amp_rad=0.0)
    )
    plan_with = p.build_plan(cfg_with)
    plan_no = p.build_plan(cfg_no)

    max_diff = max(
        abs(plan_with.rot_x[i] - plan_no.rot_x[i])
        for i in range(len(plan_with))
    )
    assert max_diff > 0.0
