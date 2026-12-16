"""Collect every user-facing string from the add-on's Blender modules.

Pure Python (uses ``ast``), so the translation coverage test runs without
Blender. A string is user-facing when it is:

* the ``name`` / ``description`` of a property, or ``bl_label`` /
  ``bl_description`` of a class;
* the ``text`` of a layout call;
* the argument of ``iface_``, ``rpt_``, ``N_`` or ``poll_message_set``.
"""

from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "src" / "camera_humanizer"
KEYWORDS = {"name", "description", "text"}
CALLS = {"iface_", "rpt_", "N_", "poll_message_set"}
CLASS_ATTRS = {"bl_label", "bl_description"}


def _const(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return None  # f-strings are built at runtime and never translated
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _const(node.left), _const(node.right)
        if left is not None and right is not None:
            return left + right
    return None


def collect() -> dict[str, set[str]]:
    """Return ``{string: {file names where it appears}}``."""
    found: dict[str, set[str]] = {}

    def add(value, where):
        if value and value.strip():
            found.setdefault(value, set()).add(where)

    for path in sorted(PACKAGE.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                fname = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                if fname in CALLS and node.args:
                    add(_const(node.args[0]), path.name)
                for kw in node.keywords:
                    if kw.arg in KEYWORDS:
                        add(_const(kw.value), path.name)
            elif isinstance(node, ast.ClassDef):
                for stmt in node.body:
                    if isinstance(stmt, ast.Assign):
                        for target in stmt.targets:
                            if isinstance(target, ast.Name) and target.id in CLASS_ATTRS:
                                add(_const(stmt.value), path.name)
    return found


# Strings that are names, not words: never translated.
UNTRANSLATED = {"Camera Humanizer"}


if __name__ == "__main__":
    for text in sorted(collect()):
        print(repr(text))
