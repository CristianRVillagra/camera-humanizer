# SPDX-FileCopyrightText: 2026 Cristián R. Villagra
# SPDX-License-Identifier: GPL-3.0-or-later
"""Camera Humanizer: natural hand-held camera motion for Blender.

Adds layered, organic motion (hand tremor, drift, breathing) to any camera
through a helper object, without touching the camera's own animation.
Optionally reacts to the kick drum of a MIDI file.
"""

# Blender modules are imported inside the functions, so the pure-Python
# parts of the package can be imported (and tested) outside Blender.


def _modules():
    from . import operators, preset_io, properties, ui
    return (properties, operators, preset_io, ui)


def register():
    import bpy
    from . import translations
    for mod in _modules():
        mod.register()
    bpy.app.translations.register(__package__, translations.build())


def unregister():
    import bpy
    bpy.app.translations.unregister(__package__)
    for mod in reversed(_modules()):
        mod.unregister()
