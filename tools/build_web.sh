#!/usr/bin/env bash
# Build the web version into builds/web/ (serve that folder over HTTP to play; no special headers needed).
#   tools/build_web.sh [path-to-godot]
# The tapes are left out of the .pck and fetched by the game when they first play (TapeMonitor._play_web),
# so they are copied next to index.html. Run tools/make_web_maps.py first if the map art changed.
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${1:-${GODOT:-godot}}"
OUT=builds/web
rm -rf "$OUT"
mkdir -p "$OUT/tapes" "$OUT/tapes_1919"
"$GODOT" --headless --path . --import
"$GODOT" --headless --path . --export-release "Web" "$OUT/index.html"
cp assets/tapes/*.ogv "$OUT/tapes/"
cp assets/tapes_1919/*.ogv "$OUT/tapes_1919/"
ls -la "$OUT"
