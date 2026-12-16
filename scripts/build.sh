#!/usr/bin/env bash
# Build the Camera Humanizer extension package (dist/camera_humanizer-<version>.zip).
#
# Uses Blender's own extension tooling, which also validates the manifest.
# Set BLENDER to your Blender executable if it is not found automatically:
#     BLENDER=/path/to/blender ./scripts/build.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/src/camera_humanizer"
DIST="$ROOT/dist"

if [ -z "${BLENDER:-}" ]; then
    if [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
        BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
    else
        BLENDER="$(command -v blender || true)"
    fi
fi
if [ -z "$BLENDER" ]; then
    echo "Blender not found. Set the BLENDER environment variable." >&2
    exit 1
fi

find "$SRC" -name "__pycache__" -type d -prune -exec rm -rf {} +
mkdir -p "$DIST"
"$BLENDER" --factory-startup --command extension validate "$SRC"
"$BLENDER" --factory-startup --command extension build --source-dir "$SRC" --output-dir "$DIST"
