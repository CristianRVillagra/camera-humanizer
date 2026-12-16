"""End-to-end checks that run inside Blender (background mode).

    blender -b --factory-startup --python-exit-code 1 \
        -P tests/blender/blender_checks.py -- <path-to-src>

Each check builds its own objects in a fresh scene. The script exits with a
non-zero code if any check fails, so it can run in CI.
"""

from __future__ import annotations

import math
import os
import struct
import sys
import tempfile
import traceback

import bpy
from mathutils import Vector

SRC = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(
    os.path.dirname(__file__), "..", "..", "src")
sys.path.insert(0, os.path.abspath(SRC))

import camera_humanizer  # noqa: E402
from camera_humanizer import anim_compat, dof, rig  # noqa: E402

camera_humanizer.register()

RESULTS: list[tuple[str, str]] = []
TMP = tempfile.mkdtemp(prefix="camera_humanizer_checks_")


def check(fn):
    try:
        _reset()
        fn()
        RESULTS.append((fn.__name__, "ok"))
    except Exception:  # noqa: BLE001 - report every failure
        RESULTS.append((fn.__name__, traceback.format_exc()))
    return fn


# ---------------------------------------------------------------------------
# Helpers.
# ---------------------------------------------------------------------------

def _reset():
    bpy.ops.wm.read_homefile(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 50
    scene.render.fps = 24
    s = scene.camera_humanizer
    s.use_scene_range = True
    s.midi_enabled = False


def _cam(name="Cam", loc=(0, -5, 1), rot=(math.radians(80), 0, 0)):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location, obj.rotation_euler = loc, rot
    return obj


def _settings():
    return bpy.context.scene.camera_humanizer


def _world(obj, frame):
    bpy.context.scene.frame_set(frame)
    return obj.matrix_world.copy()


def _close(a, b, tol=1e-4):
    """True if two lists of 4x4 matrices match within ``tol``."""
    return all(
        abs(x - y) <= tol
        for ma, mb in zip(a, b)
        for ra, rb in zip(ma, mb)
        for x, y in zip(ra, rb)
    )


def _angle(ma, mb) -> float:
    return ma.to_quaternion().rotation_difference(mb.to_quaternion()).angle


def _generate(cam, **settings):
    s = _settings()
    s.camera = cam
    for k, v in settings.items():
        setattr(s, k, v)
    assert bpy.ops.camera_humanizer.generate() == {"FINISHED"}


def _remove():
    assert bpy.ops.camera_humanizer.remove() == {"FINISHED"}


def _midi_file(kick_times_s=(0.5, 1.0, 1.5)):
    """A format-0 MIDI file with kicks (note 36) at 120 BPM."""
    ppq = 480
    events, last = b"", 0
    for t in kick_times_s:
        tick = round(t * 2 * ppq)
        delta = tick - last
        vlq = [delta & 0x7F]
        delta >>= 7
        while delta:
            vlq.append(0x80 | (delta & 0x7F))
            delta >>= 7
        events += bytes(reversed(vlq)) + b"\x99\x24\x7F"
        last = tick
    events += b"\x00\xFF\x2F\x00"
    raw = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ppq) + b"MTrk" + struct.pack(">I", len(events)) + events
    path = os.path.join(TMP, "kicks.mid")
    with open(path, "wb") as f:
        f.write(raw)
    return path


ZERO = dict(strength=0.0)


# ---------------------------------------------------------------------------
# Rig and hierarchy.
# ---------------------------------------------------------------------------

@check
def static_camera_is_untouched_and_restored():
    cam = _cam()
    before = [_world(cam, f) for f in (1, 25, 50)]
    loc_before = tuple(cam.location)
    _generate(cam, **ZERO)
    helper = rig.find_helper(cam)
    assert helper is not None and helper.parent is None
    assert tuple(cam.location) == loc_before, "camera values must not change"
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)])
    _generate(cam, strength=1.0)
    moved = _world(cam, 25)
    assert (moved.translation - before[1].translation).length > 1e-5, "motion expected"
    assert (moved.translation - before[1].translation).length < 0.1
    _remove()
    assert cam.parent is None and not any(rig.is_helper(o) for o in bpy.data.objects)
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)])


@check
def animated_camera_keeps_its_animation():
    cam = _cam()
    cam.location = (0, -5, 1)
    cam.keyframe_insert("location", frame=1)
    cam.location = (10, -5, 1)
    cam.keyframe_insert("location", frame=50)
    cam.rotation_euler = (math.radians(80), 0, math.radians(30))
    cam.keyframe_insert("rotation_euler", frame=50)
    bpy.context.scene.frame_set(25)
    before = [_world(cam, f) for f in (1, 25, 50)]
    _generate(cam, **ZERO)
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)]), "base animation changed"
    _generate(cam, strength=1.0)
    for f, b in zip((1, 25, 50), before):
        assert (_world(cam, f).translation - b.translation).length < 0.1
    _remove()
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)])


@check
def rotation_pivots_around_the_camera():
    cam = _cam()
    cam.location = (0, -5, 1)
    cam.keyframe_insert("location", frame=1)
    cam.location = (6, -2, 3)
    cam.keyframe_insert("location", frame=50)
    before = [_world(cam, f) for f in (1, 20, 50)]
    _generate(cam, micro_shake_loc_amp_mm=0, drift_loc_amp_mm=0, breathing_enabled=False,
               micro_shake_rot_amp_deg=5, drift_rot_amp_deg=10, midi_enabled=False)
    for f, b in zip((1, 20, 50), before):
        after = _world(cam, f)
        assert (after.translation - b.translation).length < 1e-4, "rotation must pivot at the lens"
    assert any(_angle(_world(cam, f), b) > 1e-3 for f, b in zip((1, 20, 50), before)), \
        "rotation shake expected"


@check
def camera_on_a_moving_object_keeps_following_it():
    car = bpy.data.objects.new("Car", bpy.data.meshes.new("CarMesh"))
    bpy.context.scene.collection.objects.link(car)
    car.keyframe_insert("location", frame=1)
    car.location = (0, 20, 0)
    car.keyframe_insert("location", frame=50)
    cam = _cam(loc=(1, 0, 2))
    cam.parent = car
    before = [_world(cam, f) for f in (1, 50)]
    _generate(cam, **ZERO)
    helper = rig.find_helper(cam)
    assert helper.parent is car
    assert _close(before, [_world(cam, f) for f in (1, 50)])
    _remove()
    assert cam.parent is car
    assert _close(before, [_world(cam, f) for f in (1, 50)])


@check
def bone_parent_is_preserved():
    arm_data = bpy.data.armatures.new("Rig")
    arm = bpy.data.objects.new("Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bone = arm_data.edit_bones.new("Head")
    bone.head, bone.tail = (0, 0, 0), (0, 0, 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    cam = _cam(loc=(0, -1, 0))
    cam.parent = arm
    cam.parent_type = "BONE"
    cam.parent_bone = "Head"
    arm.pose.bones["Head"].rotation_mode = "XYZ"
    arm.pose.bones["Head"].keyframe_insert("rotation_euler", frame=1)
    arm.pose.bones["Head"].rotation_euler = (0, 0, math.radians(90))
    arm.pose.bones["Head"].keyframe_insert("rotation_euler", frame=50)
    before = [_world(cam, f) for f in (1, 50)]
    _generate(cam, **ZERO)
    helper = rig.find_helper(cam)
    assert helper.parent is arm and helper.parent_type == "BONE" and helper.parent_bone == "Head"
    assert _close(before, [_world(cam, f) for f in (1, 50)])
    _remove()
    assert cam.parent is arm and cam.parent_type == "BONE" and cam.parent_bone == "Head"
    assert _close(before, [_world(cam, f) for f in (1, 50)])


@check
def user_empty_parent_is_preserved():
    ctrl = bpy.data.objects.new("CTRL", None)
    bpy.context.scene.collection.objects.link(ctrl)
    ctrl.keyframe_insert("rotation_euler", frame=1)
    ctrl.rotation_euler = (0, 0, math.radians(45))
    ctrl.keyframe_insert("rotation_euler", frame=50)
    cam = _cam(loc=(0, -6, 1))
    cam.parent = ctrl
    before = [_world(cam, f) for f in (1, 50)]
    _generate(cam, **ZERO)
    assert rig.find_helper(cam).parent is ctrl
    assert _close(before, [_world(cam, f) for f in (1, 50)])
    _generate(cam, strength=1.0)  # breathing with an animated parent: per-frame path
    _remove()
    assert cam.parent is ctrl
    assert _close(before, [_world(cam, f) for f in (1, 50)])


@check
def regenerate_replaces_keys_and_keeps_outside_ones():
    cam = _cam()
    _settings().use_scene_range = False
    _generate(cam, frame_start=1, frame_end=20)
    _generate(cam, frame_start=31, frame_end=40)
    _generate(cam, frame_start=1, frame_end=20, seed=7)
    helper = rig.find_helper(cam)
    for fc in anim_compat.all_fcurves(helper):
        frames = [kp.co.x for kp in fc.keyframe_points]
        assert len(frames) == 30 and len(set(frames)) == 30, frames


@check
def legacy_rig_still_works():
    cam = _cam()
    tripod = bpy.data.objects.new("Cam_Tripod", None)
    delta = bpy.data.objects.new("Cam_HandheldDelta", None)
    for o in (tripod, delta):
        bpy.context.scene.collection.objects.link(o)
    tripod.matrix_world = cam.matrix_world.copy()
    delta.parent = tripod
    world = cam.matrix_world.copy()
    cam.parent = delta
    cam.matrix_parent_inverse.identity()
    cam.matrix_basis = tripod.matrix_world.inverted() @ world
    before = _world(cam, 10)
    _generate(cam, **ZERO)
    assert rig.find_helper(cam) is delta
    assert _close([before], [_world(cam, 10)])
    _remove()
    assert cam.parent is tripod
    assert "Cam_HandheldDelta" not in bpy.data.objects
    assert _close([before], [_world(cam, 10)])


@check
def remove_keeps_unrelated_actions():
    cam = _cam()
    keep = bpy.data.actions.new("MyHandheldWalk")
    _generate(cam)
    _remove()
    assert bpy.data.actions.get("MyHandheldWalk") is keep


@check
def rotation_constraint_is_reported():
    cam = _cam()
    target = bpy.data.objects.new("Target", None)
    bpy.context.scene.collection.objects.link(target)
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    assert rig.rotation_constraints(cam) == [con.name]


# ---------------------------------------------------------------------------
# Depth of field and MIDI.
# ---------------------------------------------------------------------------

@check
def midi_kicks_push_the_camera():
    cam = _cam()
    path = _midi_file()
    _generate(cam, micro_shake_enabled=False, drift_enabled=False, breathing_enabled=False,
              midi_enabled=True, midi_path=path, kick_fstop_drop=0, kick_focus_defocus_m=0)
    helper = rig.find_helper(cam)
    z = anim_compat.find_fcurve(helper, "location", 2)
    assert z is not None
    # A kick at 0.5 s = frame 13 at 24 fps (MIDI starts at frame 1).
    rest = _world(cam, 6).translation
    hit = _world(cam, 13).translation
    assert (hit - rest).length > 1e-3, "kick punch expected"


@check
def dof_off_is_respected():
    cam = _cam()
    cam.data.dof.use_dof = False
    _generate(cam, midi_enabled=True, midi_path=_midi_file())
    assert cam.data.dof.use_dof is False
    assert anim_compat.find_fcurve(cam.data, dof.FSTOP_PATH) is None
    assert dof.STATE_KEY not in cam.data


@check
def user_focus_animation_is_kept():
    cam = _cam()
    d = cam.data
    d.dof.use_dof = True
    d.dof.aperture_fstop = 2.8
    d.dof.focus_distance = 2.0
    d.keyframe_insert("dof.focus_distance", frame=1)
    d.dof.focus_distance = 8.0
    d.keyframe_insert("dof.focus_distance", frame=50)
    _generate(cam, midi_enabled=True, midi_path=_midi_file())
    focus = anim_compat.find_fcurve(d, dof.FOCUS_PATH)
    assert round(focus.evaluate(1), 3) == 2.0 and round(focus.evaluate(50), 3) == 8.0
    fstop = anim_compat.find_fcurve(d, dof.FSTOP_PATH)
    assert fstop is not None and min(kp.co.y for kp in fstop.keyframe_points) < 2.8
    _generate(cam, midi_enabled=True, midi_path=_midi_file())  # baseline must not drift
    assert abs(max(kp.co.y for kp in anim_compat.find_fcurve(d, dof.FSTOP_PATH).keyframe_points) - 2.8) < 1e-5
    _remove()
    assert anim_compat.find_fcurve(d, dof.FSTOP_PATH) is None
    focus = anim_compat.find_fcurve(d, dof.FOCUS_PATH)
    assert focus is not None, "the user's focus animation must survive Remove"
    assert round(focus.evaluate(1), 3) == 2.0 and round(focus.evaluate(50), 3) == 8.0
    assert abs(d.dof.aperture_fstop - 2.8) < 1e-5 and d.dof.use_dof is True


@check
def bad_midi_file_warns_and_still_generates():
    cam = _cam()
    path = os.path.join(TMP, "broken.mid")
    with open(path, "wb") as f:
        f.write(b"not midi")
    _generate(cam, midi_enabled=True, midi_path=path)
    assert rig.find_helper(cam) is not None


@check
def ctrl_p_parent_with_offset_does_not_jump():
    # Ctrl+P (Object) stores a non-identity parent inverse matrix.
    dolly = bpy.data.objects.new("Dolly", None)
    bpy.context.scene.collection.objects.link(dolly)
    dolly.location = (3, 4, 0)
    dolly.rotation_euler = (0, 0, math.radians(40))
    cam = _cam()
    bpy.context.view_layer.update()
    for o in bpy.context.selected_objects:
        o.select_set(False)
    cam.select_set(True)
    dolly.select_set(True)
    bpy.context.view_layer.objects.active = dolly
    bpy.ops.object.parent_set(type="OBJECT", keep_transform=False)
    inverse = cam.matrix_parent_inverse.copy()
    assert not _close([inverse], [inverse.Identity(4)]), "test needs a parent inverse"
    before = [_world(cam, f) for f in (1, 25, 50)]
    _generate(cam, **ZERO)
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)]), "camera jumped on Generate"
    _generate(cam, strength=1.0)
    _remove()
    assert cam.parent == dolly
    assert _close([cam.matrix_parent_inverse], [inverse]), "parent inverse not restored"
    assert _close(before, [_world(cam, f) for f in (1, 25, 50)]), "camera not restored"


@check
def scaled_parent_keeps_millimetres():
    def peak_shift(scale):
        _reset()
        rig_root = bpy.data.objects.new("Root", None)
        bpy.context.scene.collection.objects.link(rig_root)
        rig_root.scale = (scale, scale, scale)
        cam = _cam()
        cam.parent = rig_root
        cam.location = (0, -5 / scale, 1 / scale)
        before = [_world(cam, f).translation for f in range(1, 51)]
        _generate(cam, strength=1.0, seed=7)
        after = [_world(cam, f).translation for f in range(1, 51)]
        return max((a - b).length for a, b in zip(after, before))
    unit, small = peak_shift(1.0), peak_shift(0.01)
    assert unit > 1e-5
    assert abs(small - unit) / unit < 0.05, (unit, small)


@check
def breathing_follows_gravity_under_an_animated_bone():
    arm_data = bpy.data.armatures.new("Arm")
    arm = bpy.data.objects.new("Arm", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    b = arm_data.edit_bones.new("B")
    b.head, b.tail = (0, 0, 0), (0, 0, 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    cam = _cam()
    cam.parent, cam.parent_type, cam.parent_bone = arm, "BONE", "B"
    pb = arm.pose.bones["B"]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (0, 0, 0)
    pb.keyframe_insert("rotation_euler", frame=1)
    pb.rotation_euler = (0, math.radians(90), 0)
    pb.keyframe_insert("rotation_euler", frame=50)
    helper = rig.ensure_rig(cam)
    assert rig.needs_per_frame(cam, helper, True)


@check
def duplicated_cameras_keep_their_motion():
    cam = _cam()
    _generate(cam, strength=1.0)
    helper = rig.find_helper(cam)
    # Shift+D of the camera only: the copy hangs from the same helper.
    dup = cam.copy()
    bpy.context.scene.collection.objects.link(dup)
    assert dup.parent == helper
    before = [_world(dup, f) for f in (1, 25, 50)]
    _remove()
    assert dup.parent == helper, "the copy must keep its helper"
    assert _close(before, [_world(dup, f) for f in (1, 25, 50)])
    _settings().camera = dup
    _generate(dup, strength=1.0)
    assert rig.find_helper(dup) == helper  # now its only child
    # Alt+D style: a second helper sharing the same action.
    other = _cam("Other")
    _generate(other, strength=1.0)
    other_helper = rig.find_helper(other)
    shared = helper.animation_data.action
    other_helper.animation_data.action = shared
    _settings().camera = other
    _generate(other, strength=1.0, seed=99)
    assert other_helper.animation_data.action != shared, "shared action must be copied"
    assert anim_compat.all_fcurves(helper), "the other helper keeps its motion"
    other_helper.animation_data.action = shared
    _remove()
    assert anim_compat.all_fcurves(helper), "Remove must not empty a shared action"


@check
def turning_pulses_off_clears_them():
    cam = _cam()
    d = cam.data
    d.dof.use_dof = True
    d.dof.aperture_fstop = 2.8
    d.dof.focus_distance = 5.0
    _generate(cam, midi_enabled=True, midi_path=_midi_file(), kick_fstop_drop=1.0,
              kick_focus_defocus_m=0.0)
    assert anim_compat.find_fcurve(d, dof.FSTOP_PATH) is not None
    d.dof.focus_distance = 3.2  # the user changes focus by hand
    _generate(cam, midi_enabled=False)
    assert anim_compat.find_fcurve(d, dof.FSTOP_PATH) is None, "old pulse must go"
    assert abs(d.dof.aperture_fstop - 2.8) < 1e-5
    assert abs(d.dof.focus_distance - 3.2) < 1e-5, "focus was never ours"
    assert dof.STATE_KEY not in d


@check
def damaged_preset_reports_an_error():
    from camera_humanizer import preset_io
    folder = preset_io.get_presets_dir()
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "Broken.json"), "w", encoding="utf-8") as f:
        f.write("{ not json")
    s = _settings()
    s.active_preset = "Broken"
    try:
        bpy.ops.camera_humanizer.load_preset()
    except RuntimeError as exc:  # operator errors surface as RuntimeError
        assert "damaged" in str(exc), exc
    else:
        raise AssertionError("expected an error report")
    finally:
        os.remove(os.path.join(folder, "Broken.json"))


# ---------------------------------------------------------------------------
# Presets and translations.
# ---------------------------------------------------------------------------

@check
def presets_roundtrip():
    s = _settings()
    s.strength = 1.7
    assert bpy.ops.camera_humanizer.save_preset(new_name="手ぶれ Test") == {"FINISHED"}
    s.strength = 0.2
    s.active_preset = "手ぶれ Test"
    assert bpy.ops.camera_humanizer.load_preset() == {"FINISHED"}
    assert abs(s.strength - 1.7) < 1e-6
    assert bpy.ops.camera_humanizer.delete_preset() == {"FINISHED"}


@check
def translations_follow_blender_language():
    prefs = bpy.context.preferences.view
    prefs.use_translate_interface = True
    prefs.use_translate_tooltips = True
    expected = {"ja_JP": "手ぶれ", "ko_KR": "손떨림", "pt_BR": "Tremor das Mãos"}
    try:
        for locale, text in expected.items():
            prefs.language = locale
            got = bpy.app.translations.pgettext_iface("Hand Tremor")
            assert got == text, (locale, got)
    finally:
        prefs.language = "en_US"


@check
def unregister_and_register_again():
    camera_humanizer.unregister()
    assert not hasattr(bpy.types.Scene, "camera_humanizer")
    camera_humanizer.register()
    assert hasattr(bpy.types.Scene, "camera_humanizer")


# ---------------------------------------------------------------------------

failed = [(name, err) for name, err in RESULTS if err != "ok"]
print(f"\nBlender {bpy.app.version_string}: {len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
for name, err in RESULTS:
    print(f"  {'PASS' if err == 'ok' else 'FAIL'}  {name}")
for name, err in failed:
    print(f"\n--- {name} ---\n{err}")
sys.exit(1 if failed else 0)
