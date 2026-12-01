# Clade Zero — Software Architecture

## 1. Design Principles
- **Strict Layer Separation**: `src/sim/` has zero references to `Node`, `Control`, rendering, audio, or frame deltas. Any campaign can run headlessly at 1000× speed or inside the live GPU client with bit-for-bit identical outcomes.
- **Data-Driven Content**: Regions, archetypes, upgrades, starting modifiers, news templates, and balance parameters live in versioned JSON under `data/`.
- **Deterministic Fixed-Tick Core**: `SimEngine.step_tick()` advances exactly 4 fictional hours (`6 ticks = 1 day`) in a fixed region iteration order using `SimRng` (31-bit Park-Miller/Lehmer MCG with Weyl output mixing, fitting cleanly inside IEEE-754 double precision so JSON serialization never loses RNG precision).

## 2. Directory Layout
```
C:\CladeZero\
├── data/
│   ├── balance.json                  # Tick cadence, difficulties (Casual/Normal/Brutal/Mega-Brutal), victory rules, bubble cap (4)
│   ├── geo/world_regions.json        # 182 real-world countries, centroids, climate/infra stats, fictional corridors
│   ├── archetypes/archetypes.json    # Bacteria, Virus, Fungus rules & zero-salience stealth baselines
│   ├── upgrades/evolution_tree.json  # 68 progressive Transmission/Symptoms/Abilities nodes (schema v2)
│   ├── modifiers/starting_modifiers.json # 12 unlockable modifiers across 3 slots
│   └── events/news_templates.json    # Dynamic headlines, milestones, ambient & humorous wire
├── src/
│   ├── sim/                          # Pure deterministic simulation (SimRng, SimData, SimState, SimEngine)
│   ├── core/                         # GameState (Autoload profile/unlocks/expanded settings), SaveManager
│   ├── audio/                        # AudioManager (Autoload music & SFX bus controller + mute_unfocused)
│   ├── map/                          # WorldMapView (400x200 live spatial cellular grid + GPU shader + O(1) picking)
│   ├── ui/                           # ThemeFactory, OptionsModal (4-tab PC settings), FormatUtil, EvolutionScreen,
│   │                                 # CountryInspector (7-stage govt posture), WorldStatsOverlay, TimelineChart
│   └── scenes/                       # MainMenu, CampaignSetup, GameSession, CampaignResultScreen
├── assets/
│   ├── map/                          # 4096x2048 world_base, world_region_id, world_border_mask, 2K world_hit_id
│   ├── shaders/                      # world_map.gdshader (spatial cellular 4-tap + 4K capillaries), ui_backdrop.gdshader
│   ├── art/                          # Blender 5.2 dark-field electron microscopy renders
│   ├── icons/                        # App icon + 26 supersampled evolution node icons
│   ├── audio/                        # 3 seamless OGG music loops + 10 WAV SFX
│   └── fonts/                        # Bundled SIL OFL fonts (Rajdhani, Barlow, IBM Plex Mono)
├── tools/                            # Atlas builder, Blender renderer, art polish, audio synth, screenshot QA
├── tests/                            # Headless smoke test + 4 QA tests + 240-campaign balance harness
├── docs/                             # Project docs & empirical balance JSON
└── builds/win64/                     # Native Windows x64 executable & companion release .pck
```

## 3. World Map GPU & Spatial Cellular Rendering Pipeline (v4.0)
1. `tools/build_world_atlas.py` processes Natural Earth 50m GeoJSON + Lakes with Shapely & NumPy into 4 synchronized maps:
   - `world_base.png` (4096×2048): Bathymetric coastal shelf gradients, NW hillshaded topographic relief, subtle biome-tinted dark-field slate, lake cutouts, and borders.
   - `world_region_id.png` (4096×2048): Exact pixel-to-region index (`R = idx + 1`, `0 = ocean`).
   - `world_hit_id.png` (2048×1024): 8-pixel ocean-dilated hit map for effortless clicking on small islands (Greenland, Iceland, Madagascar, Sri Lanka, Taiwan, Caribbean, New Zealand).
   - `world_border_mask.png` (4096×2048): `R=coast`, `G=border`, `B=hillshade`, `A=land`.
2. **Live `400×200` Weighted Spatial Cellular Contagion Grid (`WorldMapView.gd`)**:
   - On startup, `_init_spatial_grid()` maps `_hit_img` into 80,000 spatial cells (`_spread_id_tex` `R8`), precomputes 2-octave anisotropic corridor permeability `_grid_perm` and coastline flags `_grid_coast`, and groups cells per country.
   - When a country is first exposed (at its exact `entry_district` pixel), `_build_country_rank()` runs an O(N) 128-slot Dial-bucketed weighted Dijkstra flood-fill across its land cells (favoring coastlines and interior urban hubs, and hopping disconnected archipelagos sequentially with maritime delay). A separate reverse-corridor rank drives surgical cyan Cure sweeps.
   - Each simulation update writes changed country cells into `_spread_img` (`400×200 RGBA8`: `R=infected_heat`, `G=dead_heat`, `B=cured_heat`, `A=live_frontier_flash`), igniting incandescent frontier edges and popping scarlet/cyan `_case_sparks` on newly colonized cells. `_process(delta)` decays only active `_hot_cells` for locked 60+ FPS performance.
3. **4K Border-Clean GPU Shader (`assets/shaders/world_map.gdshader`)**:
   - Performs a country-masked 4-tap bilinear sample across `spread_grid_tex` + `spread_id_tex` (guaranteeing zero ocean dilution and zero cross-border bleed), refined at 4K with domain-warped ridged arterial capillaries, Worley/Voronoi cellular networks, 3-scale crisp sparkling pinpoint case dots, charred obsidian dead zones with smoldering fractures, surgical-cyan Cure wavefronts, and subtle ocean cartographic graticule lines.
4. `WorldMapView` renders `_map_rect` behind parent (`show_behind_parent = true`) and draws ambient white & infected red airplanes/ships, cyan-blue Cure planes, live popping frontier case sparks, border-crossing contagion sparks, airport/seaport lockdown badges, arrival shockwaves, clickable Mutagen bubbles (capped at 4), floating `+MP` text, zoom-LOD collision-checked country labels, and instant hover country Infected telemetry cards directly on top.

## 4. Save/Resume Format (`SaveManager.gd`)
- Versioned JSON (`save_version: 1`) stored in `user://saves/autosave.json`.
- Preserves full campaign configuration, `tick`, exact `rng_state`, `mp`, `owned_upgrades` (including `purchased` vs `mutated` provenance), `unlocked_combos`, `active_world_event`, `next_world_event_tick`, `cure_deploy_ticks`, active `collectibles`, in-transit `arrivals`, all 182 `regions` states (including `govt_stage`), global Cure progress & milestones, `event_log`, `action_log`, and historical `snapshots` for post-game playback.
