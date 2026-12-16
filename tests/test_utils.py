"""Tests for :mod:`camera_humanizer.utils`."""

from __future__ import annotations

import math

from camera_humanizer.utils import (
    clamp,
    hash_to_unit,
    hermite,
    lerp,
    perlin1d,
    perlin1d_octaves,
    smoothstep,
    stable_hash,
)


# ---------------------------------------------------------------------------
# Hash determinista.
# ---------------------------------------------------------------------------

def test_stable_hash_is_deterministic_across_calls():
    assert stable_hash(1, 2, 3) == stable_hash(1, 2, 3)


def test_stable_hash_is_sensitive_to_order():
    assert stable_hash(1, 2) != stable_hash(2, 1)


def test_hash_to_unit_in_range():
    for i in range(1000):
        v = hash_to_unit(i, 42)
        assert -1.0 <= v <= 1.0


# ---------------------------------------------------------------------------
# Smoothstep / clamp / lerp.
# ---------------------------------------------------------------------------

def test_smoothstep_endpoints():
    assert smoothstep(0.0) == 0.0
    assert smoothstep(1.0) == 1.0
    assert math.isclose(smoothstep(0.5), 0.5)


def test_smoothstep_clamps():
    assert smoothstep(-1.0) == 0.0
    assert smoothstep(2.0) == 1.0


def test_clamp():
    assert clamp(5, 0, 10) == 5
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10


def test_lerp():
    assert lerp(0.0, 10.0, 0.0) == 0.0
    assert lerp(0.0, 10.0, 1.0) == 10.0
    assert lerp(0.0, 10.0, 0.5) == 5.0


# ---------------------------------------------------------------------------
# Perlin 1D.
# ---------------------------------------------------------------------------

def test_perlin1d_is_zero_at_integers():
    # At every node xf=0, so gradient * xf = 0 and gradient * (xf-1) weighted by
    # smoothstep(0)=0. Result: exactly zero.
    for i in range(-5, 6):
        assert perlin1d(float(i), seed=7) == 0.0


def test_perlin1d_is_continuous_across_cells():
    # Values just left and right of a node must meet.
    eps = 1e-6
    seed = 123
    for i in range(-3, 4):
        left = perlin1d(i - eps, seed)
        right = perlin1d(i + eps, seed)
        assert abs(left - right) < 1e-4


def test_perlin1d_range_is_bounded():
    seed = 999
    samples = [perlin1d(x * 0.013, seed) for x in range(20000)]
    # In theory the range is bounded by 0.5 (max gradient · distance · smoothing).
    assert max(samples) <= 0.6
    assert min(samples) >= -0.6


def test_perlin1d_is_deterministic_with_same_seed():
    a = [perlin1d(x * 0.1, seed=42) for x in range(100)]
    b = [perlin1d(x * 0.1, seed=42) for x in range(100)]
    assert a == b


def test_perlin1d_differs_across_seeds():
    a = [perlin1d(x * 0.1, seed=42) for x in range(100)]
    b = [perlin1d(x * 0.1, seed=43) for x in range(100)]
    assert a != b


def test_perlin1d_octaves_bounded():
    seed = 7
    samples = [perlin1d_octaves(x * 0.01, seed, octaves=4) for x in range(5000)]
    assert max(samples) <= 1.0
    assert min(samples) >= -1.0


# ---------------------------------------------------------------------------
# Hermite.
# ---------------------------------------------------------------------------

def test_hermite_endpoints_and_tangents():
    assert hermite(0.0, 1.0, 0.0, 0.0, 0.0) == 0.0
    assert hermite(0.0, 1.0, 0.0, 0.0, 1.0) == 1.0
