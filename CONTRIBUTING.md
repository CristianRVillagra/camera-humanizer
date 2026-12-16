# Contributing

Thanks for helping improve Camera Humanizer! Bug reports, translations and pull
requests are all welcome.

## Reporting a problem

[Open an issue](https://github.com/CristianRVillagra/camera-humanizer/issues) and include:

- your Blender version and operating system,
- the Camera Humanizer version (shown in the **About** section of the panel),
- the steps to reproduce the problem and what you expected to happen.

A small `.blend` file that shows the problem helps a lot.

## Project layout

```
src/camera_humanizer/      the extension (this folder is what gets packaged)
├── blender_manifest.toml  extension metadata
├── about.py               name, version, credits and links
├── constants.py           default values
├── utils.py               deterministic hash and Perlin noise
├── noise_layers.py        the motion layers
├── midi_file.py           built-in MIDI file reader
├── midi_impulse.py        kick-drum impulses
├── planner.py             combines layers into per-frame samples
├── presets.py             preset files (JSON)
├── translations.py        Japanese, Korean and Portuguese text
│   (the modules above are pure Python and do not import bpy)
├── anim_compat.py         F-Curve access across Blender versions
├── rig.py                 helper object and per-frame solve
├── dof.py                 depth-of-field pulses
├── keyframe_writer.py     writes F-Curves
├── properties.py          settings stored on the scene
├── operators.py           Generate / Remove / Use Scene Camera
├── preset_io.py           preset operators and folder
├── ui.py                  sidebar panels
└── i18n.py                translation helpers
tests/                     pytest suite (no Blender needed)
tests/blender/             end-to-end checks that run inside Blender
scripts/build.sh           builds the extension zip
```

## Running the tests

The algorithm, MIDI reader, presets and translations are tested with pytest,
without Blender:

```bash
python -m pip install pytest
python -m pytest tests -q
```

The end-to-end checks run inside Blender in background mode:

```bash
blender -b --factory-startup --python-exit-code 1 \
    -P tests/blender/blender_checks.py -- "$PWD/src"
```

GitHub Actions runs both on every push, on several Blender versions.

## Building the extension

```bash
./scripts/build.sh            # or: BLENDER=/path/to/blender ./scripts/build.sh
```

The zip is written to `dist/`. The script validates the manifest with Blender's
own tooling first.

## Guidelines

- Keep the pure modules free of `bpy` (a test checks this).
- Keep the motion deterministic: the same seed and settings must give the same
  result.
- Never modify the camera itself; key the helper object instead.
- Every user-facing string needs a translation in `translations.py`.
  `tests/test_translations.py` lists any that are missing.
- Release versions are set in both `blender_manifest.toml` and `about.py`
  (a test checks they match).

By contributing, you agree that your contribution is licensed under the
GPL-3.0-or-later license of this project.
