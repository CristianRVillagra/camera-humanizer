"""F-Curve access that works on every supported Blender version.

Blender 4.4 introduced *slotted actions* (F-Curves live in a channelbag that
belongs to an action slot) and Blender 5.0 removed the old ``Action.fcurves``
shortcut. These helpers hide the difference so the rest of the add-on can
simply ask for "the F-Curves of this ID".
"""

from __future__ import annotations

import bpy

# Slotted actions exist from Blender 4.4 on (Blender 4.2 / 4.3 use Action.fcurves).
SLOTTED = "action_slot" in bpy.types.AnimData.bl_rna.properties


def _get_channelbag(action, slot):
    """The channelbag holding ``slot``'s F-Curves, or None."""
    for layer in action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(slot)
            if bag is not None:
                return bag
    return None


def _ensure_channelbag(action, slot):
    """Like :func:`_get_channelbag`, creating the layer / strip / bag if needed."""
    layer = action.layers[0] if len(action.layers) else action.layers.new("Layer")
    strip = layer.strips[0] if len(layer.strips) else layer.strips.new(type="KEYFRAME")
    return strip.channelbag(slot, ensure=True)

# Custom property that marks the datablocks this add-on created.
OWNER_KEY = "camera_humanizer"


def _fcurve_collection(id_data, create: bool):
    """The F-Curve collection used by ``id_data``'s current action, or None."""
    ad = id_data.animation_data
    if ad is None or ad.action is None:
        return None
    action = ad.action
    if not SLOTTED:
        return action.fcurves
    slot = ad.action_slot
    if slot is None:
        if not create:
            return None
        slot = action.slots.new(id_data.id_type, id_data.name)
        ad.action_slot = slot
    bag = _ensure_channelbag(action, slot) if create else _get_channelbag(action, slot)
    return bag.fcurves if bag is not None else None


def ensure_action(id_data, name: str):
    """Return ``id_data``'s action, creating one owned by the add-on if needed.

    An action that already exists (for example the user's own focus
    animation on a camera) is reused, never replaced.
    """
    ad = id_data.animation_data or id_data.animation_data_create()
    if ad.action is None:
        action = bpy.data.actions.new(name=name)
        action[OWNER_KEY] = True
        ad.action = action
    _fcurve_collection(id_data, create=True)
    return ad.action


def find_fcurve(id_data, data_path: str, index: int = 0):
    fcurves = _fcurve_collection(id_data, create=False)
    if fcurves is None:
        return None
    return fcurves.find(data_path, index=index)


def ensure_fcurve(id_data, data_path: str, index: int = 0):
    fcurves = _fcurve_collection(id_data, create=True)
    fc = fcurves.find(data_path, index=index)
    if fc is None:
        fc = fcurves.new(data_path, index=index)
    return fc


def remove_fcurve(id_data, data_path: str, index: int = 0) -> bool:
    fcurves = _fcurve_collection(id_data, create=False)
    if fcurves is None:
        return False
    fc = fcurves.find(data_path, index=index)
    if fc is None:
        return False
    fcurves.remove(fc)
    return True


def all_fcurves(id_data) -> list:
    fcurves = _fcurve_collection(id_data, create=False)
    return list(fcurves) if fcurves is not None else []


def is_animated(id_data, path_prefixes: tuple[str, ...]) -> bool:
    """True if any F-Curve, driver or NLA strip drives one of the given paths."""
    ad = id_data.animation_data
    if ad is None:
        return False
    if any(fc.data_path.startswith(path_prefixes) for fc in all_fcurves(id_data)):
        return True
    if any(d.data_path.startswith(path_prefixes) for d in ad.drivers):
        return True
    return any(track.strips for track in ad.nla_tracks)


def is_owned(datablock) -> bool:
    return bool(datablock.get(OWNER_KEY, False))
