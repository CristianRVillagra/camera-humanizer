"""Pure helpers: deterministic hashing, 1D Perlin noise and interpolation.

Pure Python (no ``bpy``).
"""

from __future__ import annotations

import math


# ---------------------------------------------------------------------------
# Deterministic hash, independent of PYTHONHASHSEED.
# ---------------------------------------------------------------------------

_MASK32 = 0xFFFFFFFF


def stable_hash(*values: int) -> int:
    """Deterministic 32-bit hash of one or more integers.

    A variant of Wang's integer hash. Unlike ``hash()``, it does not depend
    on the interpreter's ``PYTHONHASHSEED``.
    """
    h = 0
    for v in values:
        x = (int(v) * 2654435761) & _MASK32
        x ^= h
        x = (x * 0x85EBCA6B) & _MASK32
        x ^= x >> 16
        x = (x * 0xC2B2AE35) & _MASK32
        x ^= x >> 13
        h = x & _MASK32
    return h


def hash_to_unit(*values: int) -> float:
    """Map ``stable_hash(*values)`` to a float in [-1, 1]."""
    return (stable_hash(*values) / _MASK32) * 2.0 - 1.0


# ---------------------------------------------------------------------------
# Interpolation / smoothing.
# ---------------------------------------------------------------------------

def clamp(value: float, lo: float, hi: float) -> float:
    return lo if value < lo else hi if value > hi else value


def smoothstep(t: float) -> float:
    """Quintic smoothstep (continuous derivative at both ends)."""
    t = clamp(t, 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 1D Perlin gradient noise: deterministic, pure Python.
# ---------------------------------------------------------------------------

def perlin1d(x: float, seed: int) -> float:
    """Perlin 1D gradient noise.

    Returns a float roughly in [-1, 1] (the practical range is closer to
    [-0.7, 0.7], which is fine for camera motion).

    The value is continuous and C1 in ``x``. Every integer step of ``x``
    crosses into a new cell with a different random gradient, so the unit of
    ``x`` sets the spatial frequency.
    """
    xi = math.floor(x)
    xf = x - xi
    g0 = hash_to_unit(xi, seed)
    g1 = hash_to_unit(xi + 1, seed)
    t = smoothstep(xf)
    # Gradient · distance at each corner, blended by t.
    return lerp(g0 * xf, g1 * (xf - 1.0), t)


def perlin1d_octaves(
    x: float,
    seed: int,
    octaves: int = 1,
    persistence: float = 0.5,
    lacunarity: float = 2.0,
) -> float:
    """Fractal noise: a sum of Perlin octaves.

    Octave ``i`` runs at ``lacunarity**i`` times the base frequency with
    amplitude ``persistence**i``. The result is normalised by the sum of the
    amplitudes.
    """
    total = 0.0
    amp = 1.0
    freq = 1.0
    norm = 0.0
    for i in range(max(1, octaves)):
        total += perlin1d(x * freq, seed + i * 977) * amp
        norm += amp
        amp *= persistence
        freq *= lacunarity
    return total / norm if norm > 0.0 else 0.0


# ---------------------------------------------------------------------------
# Cubic Hermite with explicit velocities (reserved for future correction moves).
# ---------------------------------------------------------------------------

def hermite(p0: float, p1: float, v0: float, v1: float, t: float) -> float:
    """Cubic Hermite interpolation with explicit tangents (velocities)."""
    t = clamp(t, 0.0, 1.0)
    t2 = t * t
    t3 = t2 * t
    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h10 = t3 - 2.0 * t2 + t
    h01 = -2.0 * t3 + 3.0 * t2
    h11 = t3 - t2
    return h00 * p0 + h10 * v0 + h01 * p1 + h11 * v1
