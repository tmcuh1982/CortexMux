#!/bin/bash
# Build the optional desktop client without installing or restarting anything.
set -euo pipefail
cd "$(dirname "$0")"
app="build/CortexMux Images.app"
contents="$app/Contents"
mkdir -p "$contents/MacOS" "$contents/Resources"
plutil -lint macOS/Info.plist
cp macOS/Info.plist "$contents/"
cp macOS/Ideas.py macOS/Render.py "$contents/Resources/"
xcrun clang -fobjc-arc -framework Cocoa -framework UniformTypeIdentifiers \
    -framework ImageIO -framework CoreGraphics macOS/Images.m \
    -o "$contents/MacOS/CortexMuxImages"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
printf 'Built %s/%s\n' "$PWD" "$app"
