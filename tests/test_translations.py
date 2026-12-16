"""Every user-facing string has a Japanese, Korean and Portuguese translation."""

from __future__ import annotations

import string

from camera_humanizer import translations

from .i18n_strings import UNTRANSLATED, collect


def _fields(text: str) -> list[str]:
    return sorted(f for _, f, _, _ in string.Formatter().parse(text) if f is not None)


def test_every_ui_string_is_translated():
    missing = sorted(s for s in collect() if s not in translations.MESSAGES and s not in UNTRANSLATED)
    assert not missing, "Add these strings to translations.MESSAGES:\n  " + "\n  ".join(missing)


def test_no_stale_translations():
    used = collect()
    stale = sorted(s for s in translations.MESSAGES if s not in used)
    assert not stale, "No longer used, remove from translations.MESSAGES:\n  " + "\n  ".join(stale)


def test_translations_are_complete_and_keep_placeholders():
    for english, texts in translations.MESSAGES.items():
        assert len(texts) == len(translations.LOCALES), english
        for text in texts:
            assert text.strip(), f"Empty translation for {english!r}"
            assert _fields(text) == _fields(english), f"Placeholders differ in {text!r}"


def test_build_covers_every_locale_and_context():
    table = translations.build()
    assert set(table) == {"ja_JP", "ko_KR", "pt_BR", "pt_PT"}
    for locale, entries in table.items():
        own = len(translations.OWN_CONTEXT)
        assert len(entries) == 2 * (len(translations.MESSAGES) - own) + own, locale
        assert entries[(translations.CONTEXT, "About")]
        assert ("*", "About") not in entries, "Blender's own 'About' would win"
        assert entries[("*", "Hand Tremor")]
        assert entries[("Operator", "Generate Hand-Held Motion")]
