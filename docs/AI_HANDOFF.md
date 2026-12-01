# Clade Zero — AI Continuation & Handoff Guide (Prepared for Claude)

This handoff gives you everything needed to inspect, audit, improve, test, and re-export **Clade Zero** (`C:\CladeZero`) immediately without rebuilding from scratch.

---

## 1. Current Creative Direction (Updated User Goal)
- **Target**: Match ***Plague Inc: Evolved*** as closely as possible in gameplay mechanics, pacing, difficulty curves, Cure dynamics, win/lose rules, DNA/Mutagen economy, hex-grid evolution structure, and screen organization — **while using our own original art, icons, audio, text, and title** (no copied proprietary assets).
- **Differentiator & Next Step**: Retain our **182 real-world individual countries** (replacing *Plague Inc*'s ~58 merged regions) and **live `400×200` spatial cellular contagion spread**, then push *beyond* *Plague Inc* with sharper modern UI, deeper geopolitical/country dynamics, richer visual feedback, and more enticing strategic depth.

---

## 2. Project Snapshot & Entry Points
- **Repository Root**: `C:\CladeZero\` (independent Git repo on `master`, latest build `v4.0.0`)
- **Engine**: Godot `4.7.2.stable` (`godot` on PATH; export templates at `%APPDATA%\Godot\export_templates\4.7.2.stable`)
- **Autoloads** (`project.godot`):
  - `GameState` (`src/core/GameState.gd`): Profile (`user://profile.json`), unlocks, career stats, PC settings (`display_mode`, `resolution`, `vsync`, `mute_unfocused`, `auto_pause_mutations`, `show_hover_tooltip`, `show_port_badges`, `camera_pan_speed`), scene handoff.
  - `AudioManager` (`src/audio/AudioManager.gd`): 3 OGG music tracks + 10 WAV SFX (`mute_unfocused`, silent in `--headless`).
- **Pure Simulation Layer** (`src/sim/` — zero `Node`/rendering dependencies):
  - `SimRng.gd`: 31-bit JSON-safe deterministic PRNG.
  - `SimData.gd`: Loads all JSON under `data/` (`182` countries, `68` upgrades, `3` archetypes, `12` modifiers, `4` difficulties).
  - `SimState.gd`: Full serializable state (`to_dict()` / `from_dict()`).
  - `SimEngine.gd`: Fixed-tick simulation (`6 ticks = 1 day`), Patient Zero = `1`, 0-symptom stealth, 15-day Cure 100% sweep, 6 Symptom Combos, 7-stage Government Measures & Anarchy, 5 World Events, max 4 active bubbles.
- **Map & Shaders**:
  - `src/map/WorldMapView.gd`: `400×200` Dial-bucketed weighted cellular propagation (`_spread_img`/`_spread_tex` + `_spread_id_tex`), `256×8` RGBAF `state_tex`, O(1) picking (`world_hit_id.png`), `_draw()` overlays (`_map_rect.show_behind_parent = true`).
  - `assets/shaders/world_map.gdshader`: Country-masked 4-tap bilinear spatial sampling, 4K arterial capillaries + Voronoi webs, 3-scale red case dots, obsidian dead zones, surgical-cyan Cure sweeps, ocean graticule.
  - `assets/shaders/ui_backdrop.gdshader`: Warm-charcoal obsidian studio backdrop with micro-grid and grain.
- **UI & Scenes**:
  - `src/ui/ThemeFactory.gd`: Obsidian/titanium theme, custom sliders/scrollbars, machined `ON`/`OFF` switch toggles.
  - `src/ui/OptionsModal.gd`: 4-tab PC Options (`DISPLAY & VIDEO`, `AUDIO MIXER`, `GAMEPLAY & HUD`, `KEYBINDS` + `RESET DEFAULTS`).
  - `src/ui/EvolutionScreen.gd`: 4-tab (`DISEASE`, `TRANSMISSION`, `SYMPTOMS`, `ABILITIES`) progressive reveal UI.
  - `src/ui/CountryInspector.gd`, `src/ui/WorldStatsOverlay.gd`, `src/ui/TimelineChart.gd`, `src/ui/FormatUtil.gd`.
  - `src/scenes/MainMenu.gd`, `CampaignSetup.gd`, `GameSession.gd`, `CampaignResultScreen.gd`.
- **Visual Reference**: All 16 live-rendered v4.0 screenshots are already saved in `C:\CladeZero\screenshots\` (`01_main_menu.png` through `11_campaign_result_playback.png`, including `01b_options_modal.png`).

---

## 3. Known Gaps vs. *Plague Inc: Evolved* & Concrete Issues to Investigate First

### A. Core Simulation & *Plague Inc* Parity Gaps
1. **Victory Condition**: Currently triggers at `82%` dead + `96%` infected (`data/balance.json`). *Plague Inc* requires **100% human extinction** (every person dead, zero healthy/infected survivors).
2. **Difficulty Is Too Easy**: Latest 240-campaign bot sweep (`docs/BALANCE_DATA.json`) shows Casual `100%`, Normal `92.4%`, Brutal `68.8%`, and both Virus bot strategies at `100%`. *Plague Inc*'s Normal is genuinely contested and Brutal/Mega-Brutal are punishing.
3. **Zero-Symptom Stealth Balance**: Pure Transmission builds stay undetected at `0%` Cure indefinitely on Normal (e.g., 4.67B infected / 63% of Earth at Day 116 with 0% Cure). Needs careful tuning so symptomless play is viable early/mid game without becoming a risk-free automatic win on Normal+.
4. **Cure Research Model**: Currently uses a simplified `capacity_ratio * urgency_mult` formula. Moving closer to *Plague Inc*'s global research requirement + priority escalation + per-country healthcare/funding budget + Genetic Hardening/Reshuffle impact will tighten difficulty and endgame tension.
5. **Surrounded Uninfected Holdouts**: Landlocked nations (e.g., Chad, Angola, Zambia, Nepal) can stay grey/uninfected at Day 173 while every neighbor is dying. Closed land borders should still allow rare realistic spillover leakage when adjacent countries are heavily saturated.
6. **Starting Genes & Plague Types**: Currently `3` modifier slots and `3` archetypes (`Bacteria`, `Virus`, `Fungus`). *Plague Inc* has **5 gene slots** and expands to **Parasite, Prion, Nano-Virus, and Bio-Weapon**.
7. **Terminology / Currency Consistency**: Uses `Mutagen` / `Salience` / `Virulence` internally — some internal terms (`Salience`, `Cold 135% | Air 2.9x`) leak into player-facing logs and the Disease overview tab. Align player-facing language cleanly (e.g., `DNA` or consistent clean naming, `Severity`, `Lethality`, plain-language resistances).

### B. Visual & Map Bugs Spotted in v4.0 Screenshots
1. **Alaska / NW Canada Rectangular Artifact**: Visible in `07_global_wave_world.png` and `09_decline_recovery.png` — sharp straight edges over Alaska/NW Canada, likely from UV/date-line wrapping (`x = 0 / 399`) or cellular rank discontinuity across the antimeridian in `WorldMapView._build_country_rank()` / `world_map.gdshader`.
2. **Off-Screen Clamped Bubbles**: A clickable bubble is half cut off at the left viewport edge in `07_global_wave_world.png` and `09_decline_recovery.png`. Clamp bubble screen/UV spawn positions or keep them within safe viewport margins.
3. **Dead vs. Infected Color Contrast**: Charred dead countries (`dark maroon`) sit too close in hue to deep crimson infected countries; *Plague Inc* uses unmistakable stark black/dark-charcoal for dead areas vs vivid red for living infection.
4. **Selected Country Fill Washout**: Selecting a country (see France in `07b_europe_organic_spread.png`) washes its interior into flat mauve, obscuring its infection state. Switch selection highlight to a crisp border outline only.
5. **Closed-Port `×` Clutter & Cure Arcs**: Red `×` markers appear on too many nations at world zoom (gate tighter by zoom LOD); blue Cure flight paths read as sparse disconnected dashes across oceans instead of cohesive animated arcs.
6. **100%-Infected Texture Contrast**: Fully infected countries flatten visually compared to mid-spread countries; preserve stronger interior vascular/dot texture contrast at high saturation.

### C. UI, Evolution Screen & Performance Polish
1. **Unique Evolution Node Icons**: Several symptoms reuse identical icons (e.g., Coughing/Sneezing/Pneumonia/Fibrosis/Oedema all share lungs; Rash/Cysts share one). Generate distinct custom icons for all 68 nodes (`tools/generate_node_icons.py`).
2. **Fixed Hex-Grid Structure & Locked Ghost Outlines**: Early `Symptoms` (`05_evolution_symptoms_early.png`) leaves Nausea/Anaemia/Cysts floating in large empty space. Adding faint locked hex outlines & subtle grid structure makes the progressive tree feel cohesive like *Plague Inc*'s hex web. Also replace abbreviated `"Organ Fail"` with `"Total Organ Failure"`.
3. **Disease Overview Tab & Devolve Preview**: `05c_evolution_disease_overview.png` is mostly empty bullet lists — enrich it with trait icon badges, resistance meters, and a compact global status graph. Fix devolved stat preview (`-5.5` in red on already-evolved nodes looks like an error rather than a clear `"On Devolve: -5.5"` hint).
4. **Dedicated Cure / World Screen Polish**:
   - Fix Main Menu Resume card text overflow (`Cure 100%` clips right edge in `01_main_menu.png`).
   - Fix Cure Lab Leaders bar scaling when major powers are in Anarchy (in `08_world_statistics.png`, `2.3%` renders as a nearly full bar for Montenegro/Tonga).
   - Differentiate `Cured` vs `Cure %` line colors in `TimelineChart.gd` (currently nearly identical cyan-blue) and replace the redundant `100%` Alert column with meaningful status (`Anarchy`, `Shut`, `Researching`, etc.).
   - Match Country Inspector response bar fill color to `ANARCHY` (crimson when in Anarchy, not blue).
   - Clarify or remove ambiguous `"19 NEW"` badge on the `DISEASE [Q]` HUD button.
5. **10× Speed Frame-Rate Profiling**: Profile `WorldMapView.refresh_gpu_state()` at 10× speed late-game when many countries update `_spread_img` (`400×200`) simultaneously.

---

## 4. Verification & Build Commands
1. **Re-scan class cache after adding new `class_name` scripts**:
   `godot --headless --path C:\CladeZero --import`
2. **Fast Headless Smoke Tests (~2s)**:
   `godot --headless --path C:\CladeZero --script res://tests/test_sim_smoke.gd`
3. **4 Mandatory QA Tests + 240-Campaign Balance Sweep (~250–320s)**:
   `godot --headless --path C:\CladeZero --script res://tests/run_balance_and_qa.gd`
4. **Capture All 16 Live Screenshots (~11s)**:
   `godot --path C:\CladeZero --windowed --resolution 1600x900 res://tools/CaptureScreenshots.tscn`
5. **Export Windows x64 Release Builds**:
   `godot --headless --path C:\CladeZero --export-release "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.exe`
   `godot --headless --path C:\CladeZero --export-pack "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.pck`
6. **Verify Exported Release Pack Across Resolutions** *(Note: local Windows Application Control blocks direct execution of unsigned `.exe`; always verify via signed Godot runtime `--main-pack` and report honestly)*:
   `godot --main-pack C:\CladeZero\builds\win64\CladeZero.pck --windowed --resolution 1920x1080 --quit-after 30`

---

## 5. Critical Engineering Gotchas (Do Not Regress)
- **JSON RNG Precision**: Keep `SimRng._state <= 2147483647` (31-bit) so `JSON.stringify` IEEE-754 double serialization never breaks bit-exact Save/Resume.
- **Godot Draw Order**: `WorldMapView._map_rect.show_behind_parent = true` is required so `_draw()` overlays render above the GPU map shader.
- **Headless Fonts**: Never set `gui/theme/custom_font` in `project.godot`; fonts load safely at runtime in `ThemeFactory.gd`.
- **GDScript 4 Array Types**: Use `PackedInt32Array` / `PackedByteArray` (not `PackedInt16Array`).
- **Avoid Modulo Grid Aliasing**: Use `_hash_cell_2d()` rather than `cell % N == 0` for map particle sampling so sparks never align into vertical columns.
