# Slop Inc.

A global outbreak strategy game for Windows, made in Godot 4.7. You design a plague, pick where it starts, and try to
reach every person on Earth before the world finishes a Cure. It is a homage to *Plague Inc.*, with slower, longer
campaigns and its own world, writing and art.

## What's in it

- **Three starting eras**, each with its own world, rules and look:
  - **1919**, after the Great War: steamships and railways, no flights, telegrams for news and a sepia map.
  - **2019**, before the pandemic: the busiest skies ever and rolling-news chyrons.
  - **Modern day**: fast labs, tired people and a news feed.
- **Five pathogens**: bacteria, virus, fungus, parasite and prion, each with its own special ability.
- **Evolution**: transmission, symptom and ability trees, symptom combos and genes.
- **Difficulties**: four, from Casual to Mega-Brutal.
- **The world**: 156 countries on a live night-earth map or a 3D globe. You can watch borders, ports and airports
  close, and cities go dark.
- **Found footage**: every trait has a tape. Modern and 2019 tapes are camcorder VHS; 1919 traits get trench films.
  You can watch them all again in the Tape Archive.
- **Flavour**:
  - A press nickname for your plague, a health official who gets it wrong, and a Cure scientist.
  - Period adverts, letters home and in-character border closures.
  - An end-of-game news broadcast and a history-book epilogue.
- **Other**:
  - Scenarios, career titles and a results screen with a replay.
  - Photo mode: press H to hide the interface, then F12 to save a picture.

## Running it

Open the folder in Godot 4.7 and press Play, or run:

```
godot --path .
```

Controls are listed in Options > Controls.

## Building

```
godot --headless --path . --export-release "Windows Desktop" builds/win64/SlopInc.exe
```

The preset embeds the game data in the exe.

## Tests and tools

- Smoke tests: `godot --headless --path . --script res://tests/test_sim_smoke.gd`
- Every screen in one era: `godot --path . res://tools/CaptureScreenshots.tscn -- era=<e1919|e2019|modern>`
- Found-footage tapes: Blender scenes and VHS/film passes in `tools/tapes/`.
- Trailer: `tools/trailer/`.

`docs/AI_HANDOFF.md` is the running design and engineering log, `docs/ARCHITECTURE.md` explains the map renderer and
simulation, and `docs/ASSET_CREDITS.md` lists data, font and asset sources.

## Notes

- The simulation is deterministic, and saves resume exactly.
- Populations, the disease, its traits and the Cure are fictional. Country borders come from Natural Earth (public
  domain). Night lights and relief come from NASA.
