#!/bin/sh
# Record trailer v3 plates at a native 1920x1080 base. Godot's movie writer captures the 2D base size, so an
# override.cfg raises it for the run and is removed afterwards (it must never ship).
# Usage: GODOT=<path to godot> sh tools/trailer/record3.sh <appdata_dir> plate [plate ...]
set -e
cd "$(dirname "$0")/../.."
G="${GODOT:-godot}"   # path to the Godot 4.7 console binary
APPDIR="$1"; shift
printf '[display]\nwindow/size/viewport_width=1920\nwindow/size/viewport_height=1080\n' > override.cfg
trap 'rm -f override.cfg' EXIT
for p in "$@"; do
	rm -rf "art_src/trailer/v3/$p"; mkdir -p "art_src/trailer/v3/$p"
	APPDATA="$APPDIR" timeout 900 "$G" --path . res://tools/trailer/trailer3.tscn --write-movie "art_src/trailer/v3/$p/f.png" --fixed-fps 30 --resolution 1920x1080 -- "$p" "$(pwd -W)/art_src/trailer/v3/$p/stats.json" 2>&1 | grep -E "SCRIPT ERROR|ERROR: .*\.gd|frames at" | sed "s/^/$p: /"
done
