# CLADE ZERO — Global Outbreak Strategy

**Clade Zero** is an original dark-field global outbreak strategy game built from scratch in **Godot 4.7 (Typed GDScript)** for Windows x64, inspired by the strategic pacing, branching evolution mechanics, world map presentation, and replayability of *Plague Inc: Evolved*.

> All populations, clade mechanics, upgrade trees, international corridors, and research dynamics are 100% synthetic and fictional. Real Earth geography (derived from Public Domain Natural Earth 50m polygons) is used exclusively as the visual setting.

## Features

- **182 Real-World Individual Countries & Sculpted Relief Atlas** ([build_world_atlas.py](tools/build_world_atlas.py)): 4096×2048 sculpted silver-slate topographic relief & deep maritime blue oceans covering 182 separate real-world countries (with island-friendly click picking), powered by a custom GPU shader (`world_map.gdshader` with `256×8` multi-cluster state texture) supporting **Infection**, **Historical Reach**, and **Cure & Response** modes, High-Contrast mode, and Reduced Motion mode.
- **Next-Gen Vascular & Cellular Spread + Live Global Transit**: Each country spreads from its actual border/hub entry district across 6 staggered interior urban hubs via smooth-minimum metaballs, 2-stage domain-warped ridged arterial capillaries, Voronoi cellular networks, and dual-scale sparkling pinpoint red case dots—contrasting pure blood-crimson living fronts against charred obsidian dead cores with smoldering ember fractures, bioluminescent cyan Cure sweeps, live white/red/cyan airplanes & ships, border-crossing sparks, and port lockdown badges.
- **Authentic *Plague Inc* Pacing (Patient Zero = 1)**: Campaigns begin with literally **`1` infected person** ticking organically (`1 → 2 → 4 → 10 → 54 → 236 → 1,031`), discovery-gated border/airport shutdowns, Cure-only recovery at 100%, deep climate/wealth resistance, and tense 350–650 day global arcs.
- **Plague Inc-Inspired Tactile Command HUD**: Brushed-steel commercial strategy aesthetic, open-globe live Main Menu, 4-tab **Disease / Transmission / Symptoms / Abilities** Evolution interface with live **Infectivity / Severity / Lethality** preview bars, instant hover Infected telemetry, and a prominent bottom-center exact **`INFECTED / DEAD / HEALTHY`** console paired with the red **DISEASE [Q]** and blue **CURE / WORLD [W]** command blocks.
- **3 Mechanically Distinct Archetypes**:
  - **Bacteria (*Bacillus Rex*)**: Adaptive Resonance cross-branch synergy matrix, high devolve refunds (75%), *Bacterial Resilience 1–3*, and active *Resonance Surge*.
  - **Virus (*Virex-9*)**: Spontaneous Genetic Drift engine granting free autonomous mutations, paid trait suppression, *Viral Instability 1–3*, and active *Drift Harvest*.
  - **Fungus (*Myco-Strata*)**: Sluggish passive ocean spread, low baseline Salience, *Spore Burst / Eruption / Hardening* abilities, and repeatable active *Spore Volley* launches to seed distant countries & islands on demand.
- **Progressive Branching Evolution Matrix (68 Nodes)**: Authentic outer-to-core progressive path reveal across **Transmission** (17 nodes including combo unlocks like *Extreme Bioaerosol*, *Extreme Zoonosis*, and *Extreme Hematophagy*), **Symptoms** (30 classic radial symptoms unfurling from 6 outer mild traits toward *Necrosis*, *Haemorrhagic Shock*, *Coma*, and *Total Organ Failure*), and **Abilities** (21 shared & archetype-exclusive nodes) — deeper branches remain hidden until you evolve into their paths!
- **Deterministic Fixed-Tick Simulation & Exact Save/Resume**: Seeded 31-bit JSON-safe PRNG, versioned JSON save format, recorded player action log, and interactive **Post-Game Historical Map Playback** with multi-series timeline charts.
- **Original Production Artwork & Audio**: 3D dark-field scanning-electron microscopy renders generated in Blender 5.2, 26 custom evolution icons, 3 seamless stereo dark-field ambient OGG tracks, and 10 synthesized bio-telemetry SFX.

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
python tools/generate_node_icons.py        # 26 evolution node icons
python tools/generate_audio.py             # 3 OGG music loops + 10 WAV SFX
godot --path C:\CladeZero --resolution 1600x900 res://tools/CaptureScreenshots.tscn
```

## Controls
- **Pan Map**: Left-drag, Right-drag, Middle-drag, or Arrow keys
- **Zoom Map**: Mouse wheel (cursor-anchored) • `R` to reset camera
- **Disease / Evolution Screen**: `Q` or `E`
- **World Statistics**: `W`
- **Pause / Speed**: `Space` (toggle pause), `1`–`4` (1× / 2× / 4× / 8×)
- **Close Modal / Pause Menu**: `Esc`
