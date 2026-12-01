# Clade Zero — AI Continuation & Handoff Guide

This document enables another AI developer (e.g., Claude Opus or a future agent session) to immediately understand, verify, extend, and export **Clade Zero** without rebuilding from scratch.

## 1. Project Entry Points & Key Files
- **Project Root**: `C:\CladeZero\` (completely independent Git repository)
- **Godot Version**: `4.7.2.stable` (`godot` on PATH; export templates installed at `%APPDATA%\Godot\export_templates\4.7.2.stable`)
- **Autoloads** (`project.godot`):
  - `GameState` (`src/core/GameState.gd`): Persistent profile (`user://profile.json`), unlocks, career records, expanded PC settings (`display_mode`, `resolution`, `vsync`, `mute_unfocused`, `auto_pause_mutations`, `show_hover_tooltip`, `show_port_badges`, `camera_pan_speed`), scene handoff.
  - `AudioManager` (`src/audio/AudioManager.gd`): Music & 8-voice SFX pool with `mute_unfocused` window-focus handling (auto-silences cleanly in `--headless`).
- **Simulation Core** (`src/sim/` — zero scene dependencies):
  - `SimRng.gd`: 31-bit deterministic PRNG (JSON double-safe).
  - `SimData.gd`: Shared JSON loader (`SimData.get_shared()` — 182 countries, 68 progressive upgrades, 3 archetypes, 12 modifiers).
  - `SimState.gd`: Full serializable campaign state (`to_dict()` / `from_dict()`), including `cure_deploy_ticks`, `unlocked_combos`, `active_world_event`, `next_world_event_tick`, and per-region `govt_stage`.
  - `SimEngine.gd`: Fixed-tick stepping (`step_tick()`), True Zero-Symptom Stealth, decisive ~15-day Cure 100% sweep, 6 Symptom Combos (`SYMPTOM_COMBOS`), 7-stage Government Measures & Anarchy, 5 dynamic World Events (`_step_world_events()`), restrained bubble cap (`<= 4`), `is_node_revealed()`, `evolve()`, `devolve()`, `use_active_ability()`, `collect_bubble()`, `collect_all_bubbles()`.
- **Map & Shaders**:
  - `src/map/WorldMapView.gd`: Live `400×200` weighted spatial cellular contagion engine (`_spread_img`/`_spread_tex` + `_spread_id_tex`, O(N) Dial-bucketed Dijkstra per country from exact entry pixel, `_hot_cells` flash decay, popping `_case_sparks`), `state_tex` (`256×8` RGBAF), O(1) picking (`world_hit_id.png`), camera pan/zoom, `_draw()` overlay layer (`_map_rect.show_behind_parent = true`).
  - `assets/shaders/world_map.gdshader`: Country-masked 4-tap spatial grid sampling, 4K domain-warped ridged arterial capillaries + Worley/Voronoi cellular webs, 3-scale sparkling pinpoint red case dots, proportional charred obsidian dead cores with ember fractures, surgical-cyan Cure wavefronts, ocean cartographic graticule.
  - `assets/shaders/ui_backdrop.gdshader`: Machined warm-charcoal obsidian studio vignette + subtle micro-grid + anti-banding matte grain.
- **UI & Scenes**:
  - `src/ui/ThemeFactory.gd`: Warm-charcoal obsidian & titanium theme, custom sliders/scrollbars, machined `ON`/`OFF` switch toggles (`make_switch_button()`), borderless nav items (`style_nav_item()`), list rows (`style_list_row()`), recessed wells (`make_well_style()`).
  - `src/ui/OptionsModal.gd`: Shared 4-tab PC Options modal (`DISPLAY & VIDEO`, `AUDIO MIXER`, `GAMEPLAY & HUD`, `KEYBINDS` + `RESET DEFAULTS`) used by both `MainMenu` and `GameSession` pause menu.
  - `src/ui/EvolutionScreen.gd`, `CountryInspector.gd`, `WorldStatsOverlay.gd`, `TimelineChart.gd`.
  - `src/scenes/MainMenu.gd`, `CampaignSetup.gd`, `GameSession.gd`, `CampaignResultScreen.gd`.

## 2. How to Verify Changes Quickly
1. **Fast Headless Smoke Test (~2s)**:
   `godot --headless --path C:\CladeZero --script res://tests/test_sim_smoke.gd`
2. **Full QA + 240-Campaign Balance Sweep (~250–320s across 182 countries)**:
   `godot --headless --path C:\CladeZero --script res://tests/run_balance_and_qa.gd`
3. **Live Visual Regression Screenshots (~11s, captures all 16 screens)**:
   `godot --path C:\CladeZero --windowed --resolution 1600x900 res://tools/CaptureScreenshots.tscn`
4. **Windows Release Export**:
   `godot --headless --path C:\CladeZero --export-release "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.exe`
   `godot --headless --path C:\CladeZero --export-pack "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.pck`

## 3. Important Gotchas Already Solved (Do Not Regress)
- **Godot Class Cache on New Scripts**: Whenever adding a new `class_name` script (like `OptionsModal`), run `godot --headless --path C:\CladeZero --import` so `.godot/global_script_class_cache.cfg` registers it before launching scenes.
- **JSON RNG Precision**: Keep `SimRng._state` <= 31 bits (`2147483647`), because GDScript `JSON.stringify` stores numbers as IEEE-754 doubles (53-bit mantissa) which silently rounds 64-bit RNG states and breaks bit-exact save/resume!
- **Godot Control Draw Order**: `WorldMapView._map_rect` MUST retain `show_behind_parent = true` so `WorldMapView._draw()` draws *above* the map shader.
- **Headless Mode**: Do not set `gui/theme/custom_font` in `project.godot`; fonts are loaded safely at runtime inside `ThemeFactory.gd` (falling back gracefully under `--headless`).
- **Godot Packed Array Types**: GDScript 4 provides `PackedInt32Array` and `PackedByteArray` (NOT `PackedInt16Array`).
- **No Modulo Grid Aliasing on Map FX**: Use `_hash_cell_2d(cx + salt, cy)` rather than `cell % N == 0` when sampling cellular frontier sparks so sparks scatter organically instead of aligning in vertical columns.
