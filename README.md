# Camera Humanizer

<img src="docs/images/cover.png" alt="Camera Humanizer" width="320" align="right">

**Natural hand-held camera motion for Blender, optionally synced to the kick drum of a MIDI file.**

Camera Humanizer makes a Blender camera feel like it is held by a real person instead of a tripod or a robot. It layers several kinds of organic motion: a small hand tremor, a slow drift of the framing, and the operator's breathing. Their energy rises and falls over time, so the result never feels like a repeating loop.

It works on top of whatever your camera already does. Your camera's keyframes, parent, constraints and settings stay exactly as they are, and one click takes everything back off.

- **Non-destructive.** The motion is keyed on a small helper object. The camera itself is never modified.
- **Works with any camera setup**: still cameras, animated cameras, cameras parented to a moving object, a bone or a control Empty.
- **Organic, not random.** Smooth noise at different speeds, breathing that always follows gravity, and slow variation in energy and per axis.
- **Repeatable.** The same seed and settings always give the same take. Change the seed to get another one.
- **Music sync (optional).** Reads the kick drum (notes 35 and 36) from a MIDI file. Every hit gives a small camera punch and, if you want, an aperture or focus pulse.
- **Presets** you can reuse across projects.
- **Available in English, Japanese, Korean and Portuguese.** It follows Blender's interface language.
- **No extra installs.** It is pure Python and needs nothing besides Blender.

---

## Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [Quick start](#quick-start)
- [The panel](#the-panel)
- [Music sync (MIDI)](#music-sync-midi)
- [Presets](#presets)
- [Languages](#languages)
- [How it works](#how-it-works)
- [Tips](#tips)
- [Troubleshooting](#troubleshooting)
- [Credits](#credits)
- [License](#license)

---

## Requirements

- Blender **4.2 or newer** (4.2 LTS, 4.5 LTS and the 5.x series).
- Windows, macOS or Linux.

## Installation

### From Blender Extensions (recommended)

Camera Humanizer is on the official [Blender Extensions](https://extensions.blender.org/add-ons/camera-humanizer/) platform, so you can install it from inside Blender:

1. Open **Edit › Preferences › Get Extensions**.
2. If asked, click **Allow Online Access**.
3. Search for **Camera Humanizer** and click **Install**.

### From a file

1. Download `camera_humanizer-<version>.zip` from [Releases](https://github.com/CristianRVillagra/camera-humanizer/releases/latest). Do not unzip it.
2. In Blender, open **Edit › Preferences › Get Extensions**.
3. Click the **⌄** menu in the top-right corner and choose **Install from Disk…**.
4. Select the zip file.

You can also drag the zip file onto the Blender window.

### Updating

If you installed it from Blender Extensions, Blender lets you know when there is an update in **Get Extensions**. If you installed it from a file, install the new zip the same way. Either way, your presets are kept.

### Uninstalling

Open **Edit › Preferences › Add-ons**, find **Camera Humanizer**, and choose **Uninstall** from its **⌄** menu. Before you uninstall, run **Remove Hand-Held Motion** on your cameras if you want them back without the helper objects. The motion that is already keyed keeps playing even without the extension.

Uninstalling also deletes your saved presets. To keep them, first click the folder icon in **Presets** and copy the `.json` files somewhere safe; to restore them later, copy them back into that folder.

## Quick start

1. In the 3D Viewport, press **N** to open the sidebar and click the **Humanizer** tab.
2. Choose your **Camera**. The button next to it picks the active camera, or the scene camera.
3. Click **Generate Hand-Held Motion**.
4. Play the animation.

Too much or too little motion? Move the **Strength** slider and click **Generate** again. Each new take replaces the previous one. To get a different take with the same feel, change the **Seed** under **Advanced**.

To undo everything, click **Remove Hand-Held Motion**. The camera goes back exactly to how it was.

## The panel

The panel lives in **3D Viewport › Sidebar (N) › Humanizer**. The top section covers the basics. Below it are the sections Presets, Hand Tremor, Drift, Breathing, Energy Variation, Axis Variation, Music Sync (MIDI), Advanced and About. They start collapsed. The motion sections and Music Sync have an on/off switch in their header.

### Main settings

| Setting | What it does |
| --- | --- |
| **Camera** | The camera that gets the hand-held motion. |
| **Use Scene Range** | When on, the scene's frame range is animated. Turn it off to set **Start** and **End** yourself. |
| **Strength** | Scales every movement at once: 1 uses the amounts below as they are, 2 doubles them and 0.5 halves them. Depth-of-field pulses are not affected. |
| **Generate Hand-Held Motion** | Creates the motion. Generating again replaces the previous take in the same frame range and keeps keys outside it. |
| **Remove Hand-Held Motion** | Removes the motion and the helper object. The camera's position, parent and depth of field go back exactly to how they were. |

Below the buttons, a status box tells you whether the camera has hand-held motion. It also warns you about anything that would hide part of the effect (see [Troubleshooting](#troubleshooting)).

### Hand Tremor

The small, fast shake of the hands holding the camera.

| Setting | Default | Meaning |
| --- | --- | --- |
| Position (mm) | 1.5 | How far the camera moves. |
| Rotation (°) | 0.15 | How far the camera turns. |
| Speed (Hz) | 5 | Movements per second. |

### Drift

The slow wandering of the framing, like an operator who can't hold perfectly still.

| Setting | Default | Meaning |
| --- | --- | --- |
| Position (mm) | 8 | How far the camera moves. |
| Rotation (°) | 0.5 | How far the camera turns. |
| Speed (Hz) | 0.2 | Movements per second. |

### Breathing

The operator's breathing: a gentle rise and fall that always follows gravity, even when the camera points up or down.

| Setting | Default | Meaning |
| --- | --- | --- |
| Position (mm) | 3 | How far the camera rises and falls. |
| Rotation (°) | 0.1 | How much the breath tilts the camera through the arms. |
| Breaths per Minute | 15 | About 12–20 at rest, more after effort. |

### Energy Variation

Makes the whole motion grow and calm down over time, so it never feels like a loop.

| Setting | Default | Meaning |
| --- | --- | --- |
| Amount | 0.5 | 0 = constant energy, 1 = from still to double. |
| Cycle (s) | 20 | Rough time between calm and energetic moments. |

### Axis Variation

Lets each direction calm down and wake up on its own, so the shake is never the same on every axis.

| Setting | Default | Meaning |
| --- | --- | --- |
| Calmest Level | 0.2 | How quiet an axis can get: 0 = it can stop completely, 1 = always at full amount. |
| Cycle (s) | 8 | Rough time for an axis to go from calm to full and back. |

### Advanced

| Setting | Default | Meaning |
| --- | --- | --- |
| Seed | 42 | Change it for a different take. The same seed and settings always give the same motion. |
| Keyframe Step | 1 | Insert a keyframe every N frames. Keep 1 when Hand Tremor is on: higher values make lighter files but smooth out the fast shake. |

### About

Shows the version and credits, with links to this documentation and the issue tracker.

## Music sync (MIDI)

Turn on **Music Sync (MIDI)** to make the camera react to a drum part:

1. Choose a **MIDI File** (`.mid`) that contains the drums.
2. Set **MIDI Starts at Frame** to the frame where the song starts in your timeline. The default is 1, the first frame of a new Blender scene, so a song placed at the start of the timeline needs no change.
3. Click **Generate Hand-Held Motion**.

Camera Humanizer reacts to **kick drum notes 35 and 36** (the General MIDI drum map) on any channel. Louder hits (higher velocity) give stronger reactions.

| Setting | Default | Meaning |
| --- | --- | --- |
| Kick Punch (mm) | 2 | How far each kick pushes the camera towards what it sees. |
| Punch Release (ms) | 200 | How long each punch takes to settle. |
| Aperture Pulse (f-stops) | 0.5 | How far the f-stop drops on each kick (lower f-stop = more blur). Set it to 0 and generate again to turn the pulse off. |
| Focus Pulse (m) | 0.05 | How far the focus shifts on each kick. Set it to 0 and generate again to turn the pulse off. |

The aperture and focus pulses need **Depth of Field** turned on in the camera's properties. Camera Humanizer never turns it on for you. For the same reason, it leaves alone any f-stop or focus distance you have already animated, and it skips the focus pulse when the camera focuses on an object. When a pulse is skipped, a message in the status bar says why.

The MIDI reader is built in. It understands every standard MIDI file (formats 0, 1 and 2), including tempo changes.

## Presets

Presets store the Strength, the motion and Music Sync settings and the Seed. They do not store the camera, the frame range, the Keyframe Step, the MIDI file or MIDI Starts at Frame, so they work in any project.

- **Save** (**+**): give your current settings a name.
- **Apply**: load the preset selected in the list.
- **Delete** (**−**): delete the selected preset.
- **Folder** icon: open the folder that holds your preset files, to back them up or share them. Each preset is a small JSON file.

## Languages

Camera Humanizer is available in **English, Japanese (日本語), Korean (한국어) and Portuguese (Português)**. It always uses Blender's interface language:

1. Open **Edit › Preferences › Interface › Translation**.
2. Choose a **Language**.
3. Make sure **Tooltips**, **Interface** and **Reports** are ticked under *Translate*. Reports translates the messages in the status bar.

The Portuguese translation is written in Brazilian Portuguese and is used for both *Português (Brasil)* and *Português (Portugal)*. Other languages show English.

## How it works

### The helper object

When you click **Generate**, Camera Humanizer places one helper Empty, named `<Camera>_Handheld`, between the camera and its parent:

```
original parent (if any)
  └── <Camera>_Handheld    ← the hand-held motion is keyed here
        └── Camera         ← untouched
```

The helper copies the camera's parent relationship (object, bone or vertex parent) and rests at zero, so adding it changes nothing in your scene. The camera keeps its own keyframes, values, constraints and parent settings.

The motion is computed for every frame in the camera's own frame of reference. Tilt, pan and roll pivot around the lens, even while the camera itself is moving. **Remove Hand-Held Motion** deletes the helper and gives the camera its original parent back.

### The layers

Every layer uses smooth, deterministic noise driven by the seed. Each layer and each axis gets an independent variation of the seed, so no two channels move in step.

- **Hand Tremor** and **Drift** use layered Perlin noise at fast (≈5 Hz) and slow (≈0.2 Hz) speeds.
- **Breathing** is a sine wave at the breathing rate with a random phase per axis. Its position part is applied along the world's vertical (gravity), and its rotation part as a gentle tilt.
- **Energy Variation** is a very slow noise that scales all layers together.
- **Axis Variation** is a slow noise per axis that scales each one on its own.

The random "clock" starts at the first frame of the range. Moving the range shifts the take in time without changing it.

### Depth of field

When aperture or focus pulses are written, Camera Humanizer remembers the camera's original f-stop and focus distance. It uses them as the resting point every time you generate, and restores them on **Remove**.

## Tips

- **Distant or wide shots** usually need more motion: raise **Strength**, or raise **Drift**'s position amount.
- **Close-ups** look best with less tremor rotation. Small angles are very visible on long lenses.
- **Try several takes**: change the **Seed**, generate, and keep the one you like.
- **Lighter files**: with Hand Tremor on, keep **Keyframe Step** at 1. A step of 2 is fine when only Drift and Breathing are on, and halves the number of keys.
- **Several cameras**: choose each camera in turn and click **Generate**. Each one gets its own helper and its own take.

## Troubleshooting

**The rotation shake doesn't show.**
The camera has a constraint that controls its rotation, such as *Track To* or *Damped Track*. The status box names it. The position shake still works. To get the rotation shake too, aim with a parent Empty instead of a constraint on the camera.

**The aperture / focus pulses don't show.**
Turn on **Depth of Field** in the camera properties, then generate again. If the camera focuses on an object, use **Focus Distance** instead for the focus pulse. If the f-stop or focus distance is already animated, that pulse is skipped on purpose to protect your animation.

**"No kick drum notes (35 or 36) were found in the MIDI file."**
The kick in your MIDI file uses another note number. Most drum plugins export General MIDI kicks as 36. Remap the kick to 36 in your DAW and export again.

**The camera moves too much or too little.**
Use **Strength** for a quick overall change, or fine-tune each layer.

**Generating takes a while.**
When the camera or its parents are animated, the motion is computed frame by frame. That is slower in heavy scenes; the mouse cursor shows the progress.

**Where are my presets?**
Click the folder icon in the **Presets** section.

To report a problem, please [open an issue](https://github.com/CristianRVillagra/camera-humanizer/issues). Include your Blender version and the steps to reproduce it.

## Credits

Created by **Cristián R. Villagra** · [cristianvillagra.com](https://cristianvillagra.com)

Camera Humanizer was made for the drum-loop videos of the **Free Music Resources** channel, and is now shared for everyone to use.

Camera Humanizer is free. If it helps your work, you can leave a tip on [Gumroad](https://cristianrvillagra.gumroad.com/l/camera-humanizer) or [Ko-fi](https://ko-fi.com/s/70c0684769).

## License

Camera Humanizer is free software, released under the [GNU General Public License v3.0 or later](LICENSE).

Copyright © 2026 Cristián R. Villagra.
