# Changelog

All notable changes to Camera Humanizer are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-17

### Changed
- The About section no longer has a Website button. It keeps the links to the
  documentation and the issue tracker, as the Blender Extensions guidelines ask.

## [1.0.0] - 2026-12-15

First public release.

### Added
- Hand-held camera motion built from five layers: Hand Tremor, Drift,
  Breathing, Energy Variation and Axis Variation.
- Non-destructive rig: a single helper Empty between the camera and its parent.
  Works with still and animated cameras, and with cameras parented to objects,
  bones, vertices or control Empties.
- **Remove Hand-Held Motion** puts the camera back exactly as it was.
- **Strength** slider to scale all the motion at once.
- Optional music sync: kick drum notes (35 and 36) in a MIDI file give a camera
  punch and optional aperture / focus pulses. The MIDI reader is built in and
  needs no extra packages.
- Depth-of-field pulses that respect the user's settings: Depth of Field is
  never switched on automatically, and an f-stop or focus distance that is
  already animated is left alone.
- Presets, stored as JSON files that can be shared.
- Interface in English, Japanese, Korean and Portuguese, following Blender's
  language setting.
- Packaged as a Blender extension (Blender 4.2 and newer).
