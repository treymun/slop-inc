# Clade Zero — Software Architecture

## 1. Design Principles
- **Strict Layer Separation**: `src/sim/` has zero references to `Node`, `Control`, rendering, audio, or frame deltas. Any campaign can run headlessly at 1000× speed or inside the live GPU client with bit-for-bit identical outcomes.
- **Data-Driven Content**: Regions, archetypes, upgrades, starting modifiers, news templates, and balance parameters live in versioned JSON under `data/`.
- **Deterministic Fixed-Tick Core**: `SimEngine.step_tick()` advances exactly 4 fictional hours (`6 ticks = 1 day`) in a fixed region iteration order using `SimRng` (31-bit Park-Miller/Lehmer MCG with Weyl output mixing, fitting cleanly inside IEEE-754 double precision so JSON serialization never loses RNG precision).

## 2. Directory Layout
```
C:\CladeZero\
├── data/
│   ├── balance.json                  # Tick cadence, difficulties (Casual/Normal/Brutal/Mega-Brutal), victory rules
│   ├── geo/world_regions.json        # 182 real-world countries, centroids, climate/infra stats, fictional corridors
│   ├── archetypes/archetypes.json    # Bacteria, Virus, Fungus rules & base stats
│   ├── upgrades/evolution_tree.json  # 68 progressive Transmission/Symptoms/Abilities nodes (schema v2)
│   ├── modifiers/starting_modifiers.json # 12 unlockable modifiers across 3 slots
│   └── events/news_templates.json    # Dynamic headlines, milestones, ambient & humorous wire
├── src/
│   ├── sim/                          # Pure deterministic simulation (SimRng, SimData, SimState, SimEngine)
│   ├── core/                         # GameState (Autoload profile/unlocks/settings), SaveManager
│   ├── audio/                        # AudioManager (Autoload music & SFX bus controller)
│   ├── map/                          # WorldMapView (GPU shader + overlay renderer + O(1) picking)
│   ├── ui/                           # ThemeFactory, FormatUtil, EvolutionScreen (4-tab progressive hex web),
│   │                                 # CountryInspector, WorldStatsOverlay, TimelineChart
│   └── scenes/                       # MainMenu, CampaignSetup, GameSession, CampaignResultScreen
├── assets/
│   ├── map/                          # 4096x2048 world_base, world_region_id, world_border_mask, 2K world_hit_id
│   ├── shaders/world_map.gdshader    # GPU organic creeping fronts, pinpoint dots, ash dead zones, Cure sweeps
│   ├── art/                          # Blender 5.2 dark-field electron microscopy renders
│   ├── icons/                        # App icon + 26 supersampled evolution node icons
│   ├── audio/                        # 3 seamless OGG music loops + 10 WAV SFX
│   └── fonts/                        # Bundled SIL OFL fonts (Rajdhani, Barlow, IBM Plex Mono)
├── tools/                            # Atlas builder, Blender renderer, art polish, audio synth, screenshot QA
├── tests/                            # Headless smoke test + 4 QA tests + 240-campaign balance harness
├── docs/                             # Project docs & empirical balance JSON
└── builds/win64/                     # Native Windows x64 executable & companion release .pck
```

## 3. World Map GPU Rendering Pipeline
1. `tools/build_world_atlas.py` processes Natural Earth 50m GeoJSON + Lakes with Shapely & NumPy into 4 synchronized maps:
   - `world_base.png` (4096×2048): Bathymetric coastal shelf gradients, NW hillshaded topographic relief, subtle biome-tinted dark-field slate, lake cutouts, graticule, and borders.
   - `world_region_id.png` (4096×2048): Exact pixel-to-region index (`R = idx + 1`, `0 = ocean`).
   - `world_hit_id.png` (2048×1024): 8-pixel ocean-dilated hit map for effortless clicking on small islands (Greenland, Iceland, Madagascar, Sri Lanka, Taiwan, Caribbean, New Zealand).
   - `world_border_mask.png` (4096×2048): `R=coast`, `G=border`, `B=hillshade`, `A=land`.
2. Each simulation update packs all 182 countries into a `256×8 RGBAF ImageTexture` (`state_tex`):
   - Row 0: `(active_ratio, dead_ratio, recovered_ratio, peak_reach)`
   - Row 1: `(response_level, select_hover, arrival_flash, primary_seed_radius)`
   - Row 2: `(entry_seed0.u, entry_seed0.v, mainland_district_radius, dead_front)`
   - Row 3: `(dot_density, cure_front, log_active, is_origin)`
   - Rows 4–7: Staggered interior urban outbreak hubs `seed1..seed5` (`u, v, radius`) + `alive_share`, enabling smooth-minimum multi-cluster merging, ridged arterial capillaries, and Worley/Voronoi cellular webs directly inside each country's polygon.
3. `WorldMapView` renders `_map_rect` behind parent (`show_behind_parent = true`) and draws ambient white & infected red airplanes/ships, cyan-blue Cure research & distribution planes, border-crossing contagion sparks, airport/seaport lockdown badges, arrival shockwaves, clickable Mutagen bubbles, floating `+MP` text, zoom-LOD collision-checked country labels, and instant hover country Infected telemetry cards directly on top.

## 4. Save/Resume Format (`SaveManager.gd`)
- Versioned JSON (`save_version: 1`) stored in `user://saves/autosave.json`.
- Preserves full campaign configuration, `tick`, exact `rng_state`, `mp`, `owned_upgrades` (including `purchased` vs `mutated` provenance), active `collectibles`, in-transit `arrivals`, all 182 `regions` states, global Cure progress & milestones, `event_log`, `action_log`, and historical `snapshots` for post-game playback.
