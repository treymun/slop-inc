# CLADE ZERO — Global Outbreak Strategy

**Clade Zero** is an original dark-field global outbreak strategy game built from scratch in **Godot 4.7 (Typed GDScript)** for Windows x64, inspired by the strategic pacing, branching evolution mechanics, world map presentation, and replayability of *Plague Inc: Evolved*.

> All populations, clade mechanics, upgrade trees, international corridors, and research dynamics are 100% synthetic and fictional. Real Earth geography (derived from Public Domain Natural Earth 50m polygons) is used exclusively as the visual setting.

## Features

- **182 Real-World Individual Countries & Sculpted Relief Atlas** ([build_world_atlas.py](tools/build_world_atlas.py)): 4096×2048 sculpted silver-slate topographic relief & deep maritime blue oceans covering 182 separate real-world countries (with island-friendly click picking), powered by a custom GPU shader (`world_map.gdshader` with `256×4` state texture) supporting **Infection**, **Historical Reach**, and **Cure & Response** modes, High-Contrast mode, and Reduced Motion mode.
- **Organic Creeping Spread & Live Global Transit**: Domain-warped arterial crimson fronts visibly crawl outward from each country's epicenter alongside sparkling pinpoint red case dots, blackened ash dead fronts, surgical blue Cure sweeps, live moving ambient white airplanes/ships, and vivid red infected planes/ships crossing oceans.
- **Plague Inc-Inspired Tactile Command HUD**: Brushed-steel commercial strategy aesthetic, open-globe live Main Menu, beveled hexagonal Evolution Web with **Infectivity / Severity / Lethality** bars, instant hover Infected telemetry, and a prominent bottom-center exact **`INFECTED / DEAD / HEALTHY`** console paired with the red **DISEASE** and blue **CURE** command blocks.
- **3 Mechanically Distinct Archetypes**:
  - **Bacteria (*Bacillus Rex*)**: Adaptive Resonance cross-branch synergy matrix, high devolve refunds (75%), and active *Resonance Surge*.
  - **Virus (*Virex-9*)**: Spontaneous Genetic Drift engine granting free autonomous mutations, paid trait suppression, and active *Drift Harvest*.
  - **Fungus (*Myco-Strata*)**: Sluggish passive ocean spread, low baseline Salience, and repeatable active *Spore Volley* launches to seed distant countries & islands on demand.
- **Branching Evolution Matrix**: 46 interconnected nodes across Transmission, Symptoms, and Abilities with custom iconography, prerequisite links, spontaneous mutation badges, and live before/after attribute previews.
- **Deterministic Fixed-Tick Simulation & Exact Save/Resume**: Seeded 31-bit JSON-safe PRNG, versioned JSON save format, recorded player action log, and interactive **Post-Game Historical Map Playback** with multi-series timeline charts.
- **Original Production Artwork & Audio**: 3D dark-field scanning-electron microscopy renders generated in Blender 5.2, 20 custom evolution icons, 3 seamless stereo dark-field ambient OGG tracks, and 10 synthesized bio-telemetry SFX.

## Quick Start & Commands

### Launch in Godot 4
```powershell
godot --path C:\CladeZero
```

### Run Exported Release Pack (via Godot Runtime)
```powershell
godot --main-pack C:\CladeZero\builds\win64\CladeZero.pck
```

### Run Standalone Native Windows x64 Executable
```powershell
C:\CladeZero\builds\win64\CladeZero.exe
```
*(Note: On Windows machines with strict Smart App Control / WDAC enabled, unsigned locally-compiled executables may require code signing or running via the `--main-pack` command above.)*

### Build / Export Windows x64
```powershell
godot --headless --path C:\CladeZero --export-release "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.exe
godot --headless --path C:\CladeZero --export-pack "Windows Desktop" C:\CladeZero\builds\win64\CladeZero.pck
```

### Run Automated Tests & 240-Campaign Balance Sweep
```powershell
godot --headless --path C:\CladeZero --script res://tests/test_sim_smoke.gd
godot --headless --path C:\CladeZero --script res://tests/run_balance_and_qa.gd
```

### Regenerate Production Assets
```powershell
python tools/build_world_atlas.py          # Regenerates 4K Earth atlas & world_regions.json
blender --background --python tools/render_blender_art.py
python tools/polish_art.py                 # Optical bloom & dark-field vignette
python tools/generate_node_icons.py        # 20 evolution node icons
python tools/generate_audio.py             # 3 OGG music loops + 10 WAV SFX
godot --path C:\CladeZero --resolution 1600x900 res://tools/CaptureScreenshots.tscn
```

## Controls
- **Pan Map**: Left-drag, Right-drag, Middle-drag, or `W A S D` / Arrow keys
- **Zoom Map**: Mouse wheel (cursor-anchored) • `R` to reset camera
- **Evolution Screen**: `E`
- **Pause / Speed**: `Space` (toggle pause), `1`–`4` (1× / 2× / 4× / 8×)
- **Close Modal / Pause Menu**: `Esc`
