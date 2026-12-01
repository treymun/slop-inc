# Clade Zero — AI Continuation & Handoff Guide

This document enables another AI developer (e.g., Claude Opus or a future agent session) to immediately understand, verify, extend, and export **Clade Zero** without rebuilding from scratch.

## 1. Project Entry Points & Key Files
- **Project Root**: `C:\CladeZero\` (completely independent Git repository)
- **Godot Version**: `4.7.2.stable` (`godot` on PATH; export templates installed at `%APPDATA%\Godot\export_templates\4.7.2.stable`)
- **Autoloads** (`project.godot`):
  - `GameState` (`src/core/GameState.gd`): Persistent profile (`user://profile.json`), unlocks, career records, settings, scene handoff.
  - `AudioManager` (`src/audio/AudioManager.gd`): Music & 8-voice SFX pool (auto-silences cleanly in `--headless`).
- **Simulation Core** (`src/sim/` — zero scene dependencies):
  - `SimRng.gd`: 31-bit deterministic PRNG (JSON double-safe).
  - `SimData.gd`: Shared JSON loader (`SimData.get_shared()`).
  - `SimState.gd`: Full serializable campaign state (`to_dict()` / `from_dict()`).
  - `SimEngine.gd`: Fixed-tick stepping (`step_tick()`), `evolve()`, `devolve()`, `use_active_ability()`, `collect_bubble()`, `collect_all_bubbles()`.
- **Map & Shaders**:
  - `src/map/WorldMapView.gd`: GPU shader binding (`state_tex` 64×2 RGBAF), O(1) picking (`world_hit_id.png`), camera pan/zoom, `_draw()` overlay layer (`_map_rect.show_behind_parent = true`).
  - `assets/shaders/world_map.gdshader`: Polygon-constrained Active/Reach/Response rendering, borders, High Contrast, Reduced Motion.
- **UI & Scenes**:
  - `src/ui/ThemeFactory.gd`: Centralized dark-field theme, colors, fonts.
  - `src/ui/EvolutionScreen.gd`: Branching node graph + custom icons + before/after stat delta preview.
  - `src/ui/CountryInspector.gd`, `src/ui/WorldStatsOverlay.gd`, `src/ui/TimelineChart.gd`.
  - `src/scenes/MainMenu.gd`, `CampaignSetup.gd`, `GameSession.gd`, `CampaignResultScreen.gd`.

## 2. How to Verify Changes Quickly
1. **Fast Headless Smoke Test (~2s)**:
   `godot --headless --path C:\CladeZero --script res://tests/test_sim_smoke.gd`
2. **Full QA + 240-Campaign Balance Sweep (~88s)**:
   `godot --headless --path C:\CladeZero --script res://tests/run_balance_and_qa.gd`
3. **Live Visual Regression Screenshots (~6s, captures all 11 screens)**:
   `godot --path C:\CladeZero --resolution 1600x900 res://tools/CaptureScreenshots.tscn`
4. **Windows Release Export**:
   `godot --headless --path C:\CladeZero --export-release "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.exe`
   `godot --headless --path C:\CladeZero --export-pack "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.pck`

## 3. Important Gotchas Already Solved (Do Not Regress)
- **JSON RNG Precision**: Keep `SimRng._state` <= 31 bits (`2147483647`), because GDScript `JSON.stringify` stores numbers as IEEE-754 doubles (53-bit mantissa) which silently rounds 64-bit RNG states and breaks bit-exact save/resume!
- **Godot Control Draw Order**: `WorldMapView._map_rect` MUST retain `show_behind_parent = true` so `WorldMapView._draw()` (district hotspots, arrival arcs, collectibles, country labels) draws *above* the map shader.
- **Headless Mode**: Do not set `gui/theme/custom_font` in `project.godot`; fonts are loaded safely at runtime inside `ThemeFactory.gd` (falling back gracefully under `--headless`).
- **Pre-Deployment Recovery Balance**: Keep pre-Countermeasure background recovery minimal (`SimEngine.gd` `_step_regions`), reserving heavy recovery for `state.research_deployed == true` so victory collapse thresholds remain fair across all archetypes.
