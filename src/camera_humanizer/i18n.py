"""Translation helpers.

The add-on follows Blender's interface language (Preferences > Interface >
Translation). The translated strings live in :mod:`translations`.

* ``iface_`` - interface text built at draw time.
* ``rpt_``   - report messages (status bar / info log).
* ``N_``     - marks a string for translation without translating it yet.
"""

from __future__ import annotations

import bpy

_t = bpy.app.translations

iface_ = _t.pgettext_iface
rpt_ = getattr(_t, "pgettext_rpt", _t.pgettext_tip)


def N_(text: str) -> str:
    return text
