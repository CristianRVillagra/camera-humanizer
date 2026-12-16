# Translating Camera Humanizer

Camera Humanizer is available in English, Japanese, Korean and Portuguese.
All the text lives in one file:
[`src/camera_humanizer/translations.py`](../src/camera_humanizer/translations.py).

## Improving an existing translation

Every entry maps the English text to its Japanese, Korean and Portuguese
versions:

```python
"Hand Tremor": ("手ぶれ", "손떨림", "Tremor das Mãos"),
```

Edit the text you want to improve and open a pull request. Please keep:

- **Placeholders** such as `{}`, `{start}` or `{count}` exactly as they are. A
  test fails if they differ from the English text.
- **Blender's own terms.** Use the words Blender already uses in your language
  for things like *Depth of Field*, *Keyframe* or *Constraint*, so the panel
  reads naturally next to the rest of the interface.
- **Short labels.** Button and setting names have little room in the sidebar.

## Adding a language

1. Add the language to `LOCALES` with its Blender locale codes, for example
   `"es": ("es",)`. Blender lists its codes in
   *Preferences › Interface › Translation › Language*.
2. Add one more text to every entry in `MESSAGES`, in the same order as
   `LOCALES`.
3. Run `python -m pytest tests -q`. The translation tests show anything that
   is missing.

## Checking your translation in Blender

Build and install the extension (see [CONTRIBUTING.md](../CONTRIBUTING.md)),
then switch Blender's language in *Preferences › Interface › Translation*. Tick
**Interface**, **Tooltips** and **Reports**.
