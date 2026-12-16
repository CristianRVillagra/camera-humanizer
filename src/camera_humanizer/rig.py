"""The hand-held rig: one helper Empty between the camera and its parent.

    original parent (any type, or none)
        └── <Camera>_Handheld   <- the hand-held motion is keyed here
                └── Camera      <- untouched: its keys, values and parent settings stay

The helper copies the camera's parent relationship (object, bone or vertex
parent) and rests at the identity transform, so inserting it changes nothing
in the scene. The camera keeps its own animation, constraints and parent
inverse matrix. Removing the rig puts the camera back exactly as it was.

The motion is solved per frame so it is applied in the camera's own frame
(tilt, pan and roll around the lens) even while the camera itself moves:

    D(t) = N(t) @ S(t) @ N(t)^-1

where N is the camera's local transform (without scale) and S the hand-held
offset. Then ``D @ N = N @ S``: the camera ends up exactly where it was
animated, plus the hand-held offset in its own frame.
"""

from __future__ import annotations

import bpy
from mathutils import Euler, Matrix, Vector

from . import anim_compat

ROLE_KEY = "camera_humanizer_role"
ROLE_HELPER = "handheld"
HELPER_SUFFIX = "_Handheld"

# Rigs made by earlier, unreleased builds: Tripod -> Delta -> Camera.
LEGACY_DELTA_SUFFIX = "_HandheldDelta"

TRANSFORM_PATHS = (
    "location", "rotation_euler", "rotation_quaternion", "rotation_axis_angle",
    "scale", "delta_location", "delta_rotation_euler",
    "delta_rotation_quaternion", "delta_scale",
)


# ---------------------------------------------------------------------------
# Finding / creating / removing the helper.
# ---------------------------------------------------------------------------

def is_helper(obj) -> bool:
    if obj is None or obj.type != "EMPTY":
        return False
    if obj.get(ROLE_KEY) == ROLE_HELPER:
        return True
    return obj.name.endswith(LEGACY_DELTA_SUFFIX)


def is_legacy_helper(obj) -> bool:
    return is_helper(obj) and obj.get(ROLE_KEY) != ROLE_HELPER


def find_helper(cam):
    """The helper Empty the camera hangs from, or None."""
    return cam.parent if is_helper(cam.parent) else None


def _owns(helper, cam) -> bool:
    """True if ``cam`` is the only child of ``helper``.

    Duplicating a rigged camera (Shift+D) leaves two cameras under one helper;
    such a helper is not touched on behalf of either camera.
    """
    return all(child == cam for child in helper.children)


def _copy_parenting(src, dst) -> None:
    """Give ``dst`` the same parent relationship as ``src``.

    Blender resets the parent inverse matrix whenever ``parent``,
    ``parent_type`` or ``parent_bone`` is set from Python, so ``dst``'s own
    inverse matrix is saved and put back.
    """
    inverse = dst.matrix_parent_inverse.copy()
    dst.parent = src.parent
    if src.parent is None:
        dst.parent_type = "OBJECT"
    else:
        dst.parent_type = src.parent_type
        if src.parent_type == "BONE":
            dst.parent_bone = src.parent_bone
        elif src.parent_type in {"VERTEX", "VERTEX_3"}:
            dst.parent_vertices = tuple(src.parent_vertices)
    dst.matrix_parent_inverse = inverse


def _set_parent_keep_inverse(obj, parent) -> None:
    inverse = obj.matrix_parent_inverse.copy()
    obj.parent_type = "OBJECT"
    obj.parent = parent
    obj.matrix_parent_inverse = inverse


def ensure_rig(cam):
    """Return the camera's own helper Empty, inserting one if needed."""
    current = find_helper(cam)
    if current is not None and _owns(current, cam):
        return current
    # No helper yet, or one shared with a duplicated camera: this camera gets
    # its own helper, placed in the same parent space as before.
    source = current if current is not None else cam

    helper = bpy.data.objects.new(f"{cam.name}{HELPER_SUFFIX}", None)
    helper[ROLE_KEY] = ROLE_HELPER
    helper.empty_display_type = "PLAIN_AXES"
    helper.empty_display_size = 0.1
    helper.rotation_mode = "XYZ"
    collections = cam.users_collection or (bpy.context.scene.collection,)
    for coll in collections:
        coll.objects.link(helper)

    _copy_parenting(source, helper)
    helper.matrix_parent_inverse = Matrix.Identity(4)
    helper.matrix_basis = Matrix.Identity(4)
    if current is not None:
        # Rest in the shared helper's parent space, like the helper itself.
        helper.matrix_parent_inverse = current.matrix_parent_inverse.copy()

    # The helper reproduces the old parent space, so the camera keeps its
    # transform, its parent inverse matrix, its world pose and its animation.
    _set_parent_keep_inverse(cam, helper)
    return helper


def remove_rig(cam) -> bool:
    """Take the camera off its helper, giving it back its original parent.

    The helper is deleted only if this camera was its only child. Returns
    False if the camera has no rig.
    """
    helper = find_helper(cam)
    if helper is None:
        return False

    if not _owns(helper, cam):
        # Shared with a duplicated camera: leave the helper and its motion
        # for the other camera, just unhook this one.
        _copy_parenting(helper, cam)
        return True

    reset_helper(helper)

    if is_legacy_helper(helper):
        # Legacy rig: Tripod -> Delta -> Camera. Only the Delta is removed;
        # the camera keeps its pose under the Tripod.
        world = cam.matrix_world.copy()
        cam.parent = helper.parent
        cam.matrix_parent_inverse = Matrix.Identity(4)
        cam.matrix_basis = (
            helper.parent.matrix_world.inverted_safe() @ world
            if helper.parent is not None else world
        )
    else:
        _copy_parenting(helper, cam)

    action = helper.animation_data.action if helper.animation_data else None
    bpy.data.objects.remove(helper)
    if action is not None and action.users == 0 and anim_compat.is_owned(action):
        bpy.data.actions.remove(action)
    return True


def reset_helper(helper) -> None:
    """Remove the helper's motion and put it back at rest.

    An action shared with another helper (Alt+D duplicate) is only unlinked,
    so the other camera keeps its motion.
    """
    ad = helper.animation_data
    if ad is not None and ad.action is not None:
        if ad.action.users > 1:
            ad.action = None
        else:
            for fc in anim_compat.all_fcurves(helper):
                anim_compat.remove_fcurve(helper, fc.data_path, fc.array_index)
    helper.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# Solving the per-frame helper transform.
# ---------------------------------------------------------------------------

def _without_scale(m: Matrix) -> Matrix:
    loc, rot, _scale = m.decompose()
    return Matrix.LocRotScale(loc, rot, None)


def _parent_space(helper) -> Matrix:
    """World matrix of the space the helper lives in (its parent's space)."""
    return helper.matrix_world @ (helper.matrix_parent_inverse @ helper.matrix_basis).inverted_safe()


def _has_scale(m: Matrix) -> bool:
    return any(abs(v - 1.0) > 1e-6 for v in m.to_scale())


def needs_per_frame(cam, helper, breathing: bool) -> bool:
    """True when the solve has to be repeated on every frame.

    That is when the camera itself moves, or when it hangs from a parent and
    the result depends on the parent's pose (breathing follows world gravity,
    and a scaled parent changes how millimetres map to the helper).
    """
    if anim_compat.is_animated(cam, TRANSFORM_PATHS):
        return True
    if helper.parent is None:
        return False
    return breathing or _has_scale(_parent_space(helper))


def solve_helper_motion(scene, cam, helper, plan, progress=None):
    """Turn the plan into the helper's location / rotation keys.

    The hand-held offset S is defined in the camera's own frame, in world
    units. With P the helper's parent space and W the camera's world frame
    (without scale), the helper transform is ``D = P^-1 @ W @ S @ W^-1 @ P``,
    so the camera ends up at ``W @ S`` whatever its parents are.

    Returns ``(loc_x, loc_y, loc_z, rot_x, rot_y, rot_z)`` lists, one value per
    plan frame.
    """
    breathing = any(plan.breath_world_x) or any(plan.breath_world_y) or any(plan.breath_world_z)
    per_frame = needs_per_frame(cam, helper, breathing)

    out = ([], [], [], [], [], [])
    prev_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    original_frame = scene.frame_current
    original_subframe = scene.frame_subframe

    def sample():
        p = _parent_space(helper)
        w = _without_scale(p @ cam.matrix_parent_inverse @ cam.matrix_basis)
        left = p.inverted_safe() @ w          # P^-1 @ W
        right = w.inverted_safe() @ p         # W^-1 @ P
        to_cam = w.to_3x3().inverted_safe()   # world -> camera axes
        return left, right, to_cam

    if not per_frame:
        left, right, to_cam = sample()

    try:
        total = len(plan.frames)
        for i, frame in enumerate(plan.frames):
            if per_frame:
                scene.frame_set(frame)
                left, right, to_cam = sample()
                if progress is not None:
                    progress(i, total)
            breath_local = to_cam @ Vector((
                plan.breath_world_x[i], plan.breath_world_y[i], plan.breath_world_z[i]
            ))
            offset = Matrix.LocRotScale(
                Vector((plan.loc_x[i], plan.loc_y[i], plan.loc_z[i])) + breath_local,
                Euler((plan.rot_x[i], plan.rot_y[i], plan.rot_z[i]), "XYZ"),
                None,
            )
            d = left @ offset @ right
            loc = d.to_translation()
            euler = d.to_euler("XYZ", prev_euler)
            prev_euler = euler
            for k, v in enumerate((loc.x, loc.y, loc.z, euler.x, euler.y, euler.z)):
                out[k].append(v)
    finally:
        if per_frame:
            scene.frame_set(original_frame, subframe=original_subframe)
    return out


# ---------------------------------------------------------------------------
# Diagnostics shown in the panel.
# ---------------------------------------------------------------------------

def rotation_constraints(cam) -> list[str]:
    """Names of enabled camera constraints that override its rotation."""
    kinds = {"TRACK_TO", "DAMPED_TRACK", "LOCKED_TRACK", "COPY_ROTATION",
             "COPY_TRANSFORMS", "CHILD_OF", "CAMERA_SOLVER", "OBJECT_SOLVER"}
    return [c.name for c in cam.constraints if c.enabled and c.type in kinds]
