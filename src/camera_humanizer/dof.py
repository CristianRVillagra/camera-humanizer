"""Kick-synced depth-of-field pulses, written without harming the user's work.

Rules:
* Depth of Field is never switched on for the user. If it is off, the
  pulses are skipped and the panel says why.
* A focus distance or f-stop that the user already animates is left alone.
* A camera that focuses on an object ignores focus distance, so the focus
  pulse is skipped.
* The resting value of each animated setting is remembered the first time,
  so generating again never builds on top of an earlier pulse, and Remove
  puts back only the settings this add-on animated.
* A new take replaces the pulses of the previous one: a pulse it no longer
  has is cleared from the frame range.
"""

from __future__ import annotations

from . import anim_compat
from .i18n import N_
from .keyframe_writer import _clear_in_range, write_channel

STATE_KEY = "camera_humanizer_dof"
FSTOP_PATH = "dof.aperture_fstop"
FOCUS_PATH = "dof.focus_distance"


def _state(cam_data) -> dict:
    raw = cam_data.get(STATE_KEY)
    return raw.to_dict() if hasattr(raw, "to_dict") else dict(raw or {})


def _user_animates(cam_data, data_path: str, state: dict) -> bool:
    """True if the user (not this add-on) animates ``data_path``."""
    if data_path in state.get("paths", ()):
        return False
    return anim_compat.is_animated(cam_data, (data_path,))


_REST_KEY = {FSTOP_PATH: "fstop", FOCUS_PATH: "focus"}
_PROP = {FSTOP_PATH: "aperture_fstop", FOCUS_PATH: "focus_distance"}


def _live(cam_data, path: str) -> float:
    return float(getattr(cam_data.dof, _PROP[path]))


def _rest(cam_data, state: dict, path: str) -> float:
    """Resting value of ``path``: stored while we animate it, else the live one."""
    if path in state.get("paths", ()) and _REST_KEY[path] in state:
        return float(state[_REST_KEY[path]])
    return _live(cam_data, path)


def baseline(cam_data) -> tuple[float, float]:
    """Resting (f-stop, focus distance) the pulses are built on."""
    state = _state(cam_data)
    return _rest(cam_data, state, FSTOP_PATH), _rest(cam_data, state, FOCUS_PATH)


def is_editable(cam_data) -> bool:
    return cam_data.library is None and getattr(cam_data, "override_library", None) is None


def check(cam_data, want_fstop: bool, want_focus: bool) -> tuple[bool, bool, list[str]]:
    """Decide which pulses can be written. Returns (fstop, focus, reasons)."""
    reasons: list[str] = []
    if not (want_fstop or want_focus):
        return False, False, reasons
    if not is_editable(cam_data):
        reasons.append(N_("The camera's lens settings are linked from another file, so the aperture and focus pulses were skipped"))
        return False, False, reasons
    if not cam_data.dof.use_dof:
        reasons.append(N_("Depth of Field is off on this camera, so the aperture and focus pulses were skipped"))
        return False, False, reasons
    state = _state(cam_data)
    use_fstop = want_fstop
    use_focus = want_focus
    if use_fstop and _user_animates(cam_data, FSTOP_PATH, state):
        use_fstop = False
        reasons.append(N_("The camera's f-stop is already animated, so the aperture pulse was skipped"))
    if use_focus and cam_data.dof.focus_object is not None:
        use_focus = False
        reasons.append(N_("The camera focuses on an object, so the focus pulse was skipped"))
    elif use_focus and _user_animates(cam_data, FOCUS_PATH, state):
        use_focus = False
        reasons.append(N_("The camera's focus distance is already animated, so the focus pulse was skipped"))
    return use_fstop, use_focus, reasons


def _drop(cam_data, state: dict, path: str) -> None:
    """Stop animating ``path``: remove our curve and put the resting value back."""
    anim_compat.remove_fcurve(cam_data, path, 0)
    key = _REST_KEY[path]
    if key in state:
        setattr(cam_data.dof, _PROP[path], state.pop(key))
    state["paths"] = [p for p in state.get("paths", ()) if p != path]


def _release_action(cam_data) -> None:
    ad = cam_data.animation_data
    if ad is None or ad.action is None or not anim_compat.is_owned(ad.action):
        return
    action = ad.action
    if not anim_compat.all_fcurves(cam_data):
        ad.action = None
        if action.users == 0:
            import bpy
            bpy.data.actions.remove(action)


def _save(cam_data, state: dict) -> None:
    if state.get("paths"):
        cam_data[STATE_KEY] = state
    elif STATE_KEY in cam_data:
        del cam_data[STATE_KEY]


def write(cam_obj, plan, frame_start: int, frame_end: int,
          use_fstop: bool, use_focus: bool) -> None:
    """Write this take's pulses and clear the ones it no longer has.

    A pulse written by an earlier take but not by this one (Music Sync off,
    amount set to 0, no kicks found) is removed from the frame range, and
    dropped altogether when no keys are left.
    """
    cam_data = cam_obj.data
    if not is_editable(cam_data):
        return
    state = _state(cam_data)
    paths = list(state.get("paths", ()))
    wanted = {FSTOP_PATH: use_fstop, FOCUS_PATH: use_focus}
    values = {FSTOP_PATH: plan.dof_fstop, FOCUS_PATH: plan.dof_focus_distance}

    if use_fstop or use_focus:
        anim_compat.ensure_action(cam_data, f"{cam_data.name}_HandheldDOF")
    for path, want in wanted.items():
        if want:
            if path not in paths:
                state[_REST_KEY[path]] = _live(cam_data, path)
                paths.append(path)
                state["paths"] = paths
            write_channel(cam_data, path, 0, plan.frames, values[path], frame_start, frame_end)
        elif path in paths:
            fc = anim_compat.find_fcurve(cam_data, path, 0)
            if fc is not None:
                _clear_in_range(fc, frame_start, frame_end)
            if fc is None or len(fc.keyframe_points) == 0:
                _drop(cam_data, state, path)
                paths = list(state["paths"])
    state["paths"] = sorted(paths)
    _release_action(cam_data)
    _save(cam_data, state)


def remove(cam_data) -> bool:
    """Remove the pulses and restore the resting values. False if none."""
    if STATE_KEY not in cam_data:
        return False
    if not is_editable(cam_data):
        return False
    state = _state(cam_data)
    for path in list(state.get("paths", ())):
        _drop(cam_data, state, path)
    _release_action(cam_data)
    del cam_data[STATE_KEY]
    return True
