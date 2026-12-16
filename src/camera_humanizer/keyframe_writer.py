"""Writes sampled values into F-Curves, fast and without touching other keys."""

from __future__ import annotations

from . import anim_compat


def _clear_in_range(fc, frame_start: int, frame_end: int) -> None:
    """Delete the keyframes of ``fc`` inside ``[frame_start, frame_end]``.

    Walks backwards by index and re-reads the keyframe each time: removing a
    keyframe can reallocate the array, so references collected in advance
    would become invalid ("Keyframe not in F-Curve").
    """
    i = len(fc.keyframe_points) - 1
    while i >= 0:
        kp = fc.keyframe_points[i]
        if frame_start <= kp.co.x <= frame_end:
            fc.keyframe_points.remove(kp, fast=True)
        i -= 1
    fc.update()


def write_channel(
    id_data, data_path: str, index: int,
    frames: list[int], values: list[float],
    clear_start: int, clear_end: int,
) -> None:
    """Write ``frames/values`` into one F-Curve of ``id_data``.

    Keys inside ``[clear_start, clear_end]`` are removed first, so generating
    twice never leaves stale keys behind (even with a keyframe step > 1).
    Keys outside that range are kept.
    """
    fc = anim_compat.ensure_fcurve(id_data, data_path, index)
    _clear_in_range(fc, clear_start, clear_end)
    n = len(frames)
    if n == 0:
        return
    start = len(fc.keyframe_points)
    fc.keyframe_points.add(n)
    flat: list[float] = []
    for f, v in zip(frames, values):
        flat.append(float(f))
        flat.append(float(v))
    if start == 0:
        fc.keyframe_points.foreach_set("co", flat)
    else:
        for i in range(n):
            fc.keyframe_points[start + i].co = (flat[2 * i], flat[2 * i + 1])
    for kp in fc.keyframe_points[start:]:
        kp.interpolation = "BEZIER"
        kp.handle_left_type = "AUTO_CLAMPED"
        kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()
