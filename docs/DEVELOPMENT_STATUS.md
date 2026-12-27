> Earlier development record. For the current Windows build see [Slop Inc 7.0](REMASTER.md).

# Clade Zero — Development Status

**Version**: 4.0.0 (Live Spatial Cellular Contagion + True Stealth + Fast Cure Sweep + Commercial PC UI & Options Overhaul)  
**Engine**: Godot 4.7.2.stable (Forward+, Typed GDScript)  
**Target Platform**: Windows x64  
**Last Updated**: 2026-11-30  

## Completed & Verified Systems

- [x] **Independent Project & Git Repository**: Created from scratch in `C:\CladeZero`.
- [x] **Live `400×200` Weighted Spatial Cellular Contagion Spread (`WorldMapView.gd` + `world_map.gdshader`)**:
  - Real-time O(N) Dial-bucketed weighted cellular propagation originating from each country's actual entry pixel (Patient Zero / arriving jet / cargo ship / border crossing), crawling organically along coastal corridors, urban hubs, and island chains sequentially.
  - Country-masked 4-tap bilinear sampling (`spread_grid_tex` + `spread_id_tex`) eliminates ocean edge dilution and cross-border neighbor bleed at full 4K resolution.
  - Layered with 4K domain-warped ridged arterial capillaries, Worley/Voronoi cellular webs, 3-scale sparkling pinpoint red case constellations, live decaying incandescent frontier glow + popping frontier case sparks, proportional charred obsidian dead fronts (`pow(dead_r, 1.15)`) with smoldering ember fractures, and bioluminescent surgical-cyan Cure sweeps.
  - Deep ocean cartographic graticule and coastal shelf bathymetry glow.
- [x] **Deep *Plague Inc* Simulation Core (`SimEngine.gd`, `SimState.gd`)**:
  - **True Zero-Symptom Stealth**: Zero starting `salience`/`virulence` across all archetypes and all 17 Transmission nodes; strains with 0 symptoms stay **100% undetected (0% Cure)** on Casual/Normal, with rare late-game routine medical checkups reserved exclusively for Brutal & Mega-Brutal.
  - **Fast Decisive Cure 100% Sweep**: Once Cure hits 100%, active spread drops to 2% and escalating blue Cure airlifts + mass vaccination sweep even 3B+ infected worlds cleanly to defeat in **~15–22 days** (never stalling on one last country).
  - **Restrained Map Bubbles + Passive DNA Flow**: Max **4** active bubbles on map (eliminated 182-country 35%/80% surge bubble spam; calm ~19-day orange bubble & ~28-day blue Cure flask cadences), balanced by authentic passive infection & death milestone Mutagen drips and Severity-scaled bubble bonuses.
  - **6 Symptom Combos**, **7-Stage Progressive Government Measures & Civil Anarchy** (displayed live in Country Inspector, cutting research output in collapsed nations), and **5 Dynamic World Events** (*Aviation Expo*, *Equatorial Heatwave*, *Arctic Polar Vortex*, *Seasonal Bird Migration*, *Global Medical Summit*).
- [x] **Commercial Obsidian-Steel PC UI & 4-Tab Options Overhaul**:
  - Machined warm-charcoal obsidian/titanium theme (`ThemeFactory.gd` + `ui_backdrop.gdshader`) with custom sliders, thin scrollbars, borderless left-accented nav items, and machined `ON`/`OFF` switch toggles (zero raw Godot `CheckButton`s or emoji/neon clichés).
  - Shared **4-Tab PC Options Modal** (`OptionsModal.gd`: `DISPLAY & VIDEO`, `AUDIO MIXER` with SFX test, `GAMEPLAY & HUD`, `KEYBINDS` + `RESET DEFAULTS`) across Main Menu & Pause Menu, persisting `display_mode`, `resolution`, `vsync`, `mute_unfocused`, `auto_pause_mutations`, `show_hover_tooltip`, `show_port_badges`, and `camera_pan_speed`.
  - Overhauled Main Menu (custom hexagonal `_CladeEmblem` lockup), Campaign Setup (framed 3D specimens + segmented visual trait bars), continent-filtered 182-country Origin Picker, Country Inspector (2×2 recessed tiles, live `NORMAL → ANARCHY` posture, shaded area curve), World Telemetry (5 KPI tiles, shaded area trajectory, horizontal Cure Leader bars, aligned 182-nation table), and Campaign Result Screen with Historical Playback.
- [x] **Automated QA, Smoke & 240-Campaign Balance Sweep**:
  - Smoke suite passes 100% including explicit unit assertions for Patient Zero = `1`, True Zero-Symptom Stealth (180 days, `0%` Cure, `MaxBubbles <= 4`), Fast Cure 100% Sweep (15 days across 3.33B infected), and Symptom Combo unlock (`combo_proj_vomit`).
  - 4/4 mandatory QA tests pass (Victory, Defeat, Dynamic Corridors, bit-exact Save/Resume with new v4.0 fields) + 240 campaigns verifying clear Casual (`100.0%`) → Normal (`92.4%`) → Brutal (`68.8%`) scaling and 65/68 distinct upgrades exercised.
- [x] **Visual QA & Windows x64 Release Export**:
  - All 16 screenshots (including `01b_options_modal.png`) captured live at 1600×900 and visually verified; `builds/win64/CladeZero.exe` & `builds/win64/CladeZero.pck` exported cleanly (`v4.0.0`, `ExitCode=0`).

## Known Environmental Limitations (Honest Report)
1. **Unsigned Executable Execution on Local Host**: `builds/win64/CladeZero.exe` exported cleanly via Godot 4.7.2 release templates, but launching the unsigned `.exe` directly on this workstation is blocked by Windows Application Control (`An Application Control policy has blocked this file`). Per security guidelines, no policy bypass was attempted. Instead, the exact exported release pack (`builds/win64/CladeZero.pck`) was verified live across 720p, 1080p, and 1440p via the signed Godot 4.7.2 runtime (`godot --main-pack`), exiting cleanly with code `0` and zero errors. To run `CladeZero.exe` directly on Application-Control-enforced systems, sign the executable with an Authenticode certificate.
2. **4K Capture Monitor Resolution**: `window/stretch/mode="canvas_items"` with `aspect="expand"` and 4K (`4096×2048`) map textures were verified visually at 1600×900 and runtime-launched at 1280×720, 1920×1080, and 2560×1440; physical native 4K screenshot capture depends on display DPI.
