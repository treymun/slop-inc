> Earlier development record. For the current Windows build see [Slop Inc 8.0](REMASTER.md).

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
│   ├── map/                          # WorldMapView (precomputed 800x400 rank atlas + GPU night-earth shader + O(1) picking)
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
├── tests/                            # Headless smoke test + 4 QA tests + 320-campaign balance harness
├── docs/                             # Project docs & empirical balance JSON
└── builds/win64/                     # Native Windows x64 executable & companion release .pck
```

## 3. World Map GPU & Spatial Cellular Rendering Pipeline (v4.0)
1. `tools/build_world_atlas.py` processes Natural Earth 50m GeoJSON + Lakes with Shapely & NumPy into 4 synchronized maps:
   - `world_base.png` (4096×2048): Bathymetric coastal shelf gradients, NW hillshaded topographic relief, subtle biome-tinted dark-field slate, lake cutouts, and borders.
   - `world_region_id.png` (4096×2048): Exact pixel-to-region index (`R = idx + 1`, `0 = ocean`).
   - `world_hit_id.png` (2048×1024): 8-pixel ocean-dilated hit map for effortless clicking on small islands (Greenland, Iceland, Madagascar, Sri Lanka, Taiwan, Caribbean, New Zealand).
   - `world_border_mask.png` (4096×2048): `R=coast`, `G=border`, `B=hillshade`, `A=land`.
2. **v5 "Night Earth" spread layers (`tools/build_spread_layers.py`, run offline, ~45 s)**:
   - `world_population.png` (4096×2048 RGBA): R = population density (log scale) built from country populations, ~600 real metro areas (`tools/world_cities.py`), coast/latitude/desert shaping; G = settlement night-lights; B = anti-aliased transport network between settlements; A = smooth ocean shelf glow.
   - `spread_id.png` (800×400 L): country index + 1 per spread cell (sampled from the dilated hit map).
   - `spread_ranks.png` (800×3600 RGB): 9 stacked layers of 16-bit (R hi, G lo) **percentile arrival ranks** per country. Layers 0–7 are geodesic Dijkstra fronts seeded at each of the 8 entry districts (cheaper through dense areas, roads and coasts; archipelagos hop); layer 8 is the Cure sweep from district 0. Percentiles make coverage `c` mean "the front has passed `c` of this country's area", independent of overseas territories.
   - At runtime `WorldMapView` does **no per-cell work**: `refresh_gpu_state()` writes per-country targets (infection / dead / Cure coverage, entry layer, active share) into the 256×8 state texture, and `_advance_coverage()` eases displayed coverage toward them every frame so fronts creep smoothly between sim ticks. Case sparks are sampled on the live front from the CPU copy of the rank atlas.
3. **GPU shader (`assets/shaders/world_map.gdshader`)**:
   - Healthy land is dark graphite lit by warm settlement lights. A pixel is infected when `coverage − rank + bias > 0`, using a country-masked bilinear rank sample; bias favours dense areas and roads, and its noise amplitude and front width are scaled by the local rank gradient so fronts look identical in large and small countries.
   - Infected land gets a blood wash, lights turn red and twinkle, and a glowing front races ahead along roads. Dead zones go near-black with lights out and an ember rim. The Cure sweeps cyan from the capital. Selection and hover are outline-only.
4. `WorldMapView` renders `_map_rect` behind parent (`show_behind_parent = true`) and draws ambient white & infected red airplanes/ships, cyan-blue Cure planes, live popping frontier case sparks, border-crossing contagion sparks, airport/seaport lockdown badges, arrival shockwaves, clickable Mutagen bubbles (capped at 4), floating `+MP` text, zoom-LOD collision-checked country labels, and instant hover country Infected telemetry cards directly on top.

## 4. Save/Resume Format (`SaveManager.gd`)
- Versioned JSON (`save_version: 1`) stored in `user://saves/autosave.json`.
- Preserves full campaign configuration, `tick`, exact `rng_state`, `mp`, `owned_upgrades` (including `purchased` vs `mutated` provenance), `unlocked_combos`, `active_world_event`, `next_world_event_tick`, `cure_deploy_ticks`, active `collectibles`, in-transit `arrivals`, all 182 `regions` states (including `govt_stage`), global Cure progress & milestones, `event_log`, `action_log`, and historical `snapshots` for post-game playback.
