# CLADE ZERO — Global Outbreak Strategy

**Clade Zero** is an original dark-field global outbreak strategy game built from scratch in **Godot 4.7 (Typed GDScript)** for Windows x64, inspired by the strategic pacing, branching evolution mechanics, world map presentation, and replayability of *Plague Inc: Evolved*.

> All populations, clade mechanics, upgrade trees, international corridors, and research dynamics are 100% synthetic and fictional. Real Earth geography (derived from Public Domain Natural Earth 50m polygons) is used exclusively as the visual setting.

## Features (v4.0)

- **182 Real-World Individual Countries & 4K Sculpted Relief Atlas** ([build_world_atlas.py](tools/build_world_atlas.py)): 4096×2048 sculpted silver-slate topographic relief & deep bathymetric oceans with subtle cartographic graticule covering 182 separate real-world countries (with island-friendly click picking), supporting **Infection**, **Historical Reach**, and **Cure & Response** modes, High-Contrast mode, and Reduced Motion mode.
- **Live `400×200` Weighted Spatial Cellular Contagion Spread (`world_map.gdshader` + `WorldMapView.gd`)**: Every infected nation propagates via an O(N) weighted cellular flood-fill originating right at its exact border/airport/Patient Zero entry pixel—creeping organically along coastlines, urban corridors, and across archipelagos (jumping islands sequentially!) with country-masked 4-tap border-clean GPU sampling, 4K domain-warped ridged arterial capillaries, Voronoi cellular networks, 3-scale crisp sparkling pinpoint red case constellations, live incandescent frontier glow & popping case sparks, charred obsidian dead cores with smoldering fractures, and sweeping bioluminescent cyan Cure fronts.
- **Deep *Plague Inc* Simulation Mechanics**:
  - **Patient Zero = `1` infected** ticking organically (`1 → 2 → 4 → 11 → 64 → 273 → 1,191`), ~Day 63 average first international spread, and authentic 230–350 day global arcs.
  - **True Zero-Symptom Stealth**: Transmission-only strains produce **0.0 Severity & 0.0 Lethality** and stay **100% undetectable (0% Cure)** on Casual & Normal (only Brutal & Mega-Brutal perform late-game routine medical checkups).
  - **Decisive Cure 100% Sweep**: Once global Cure reaches 100%, blue Cure airlifts & mass vaccination sweep every infected country cleanly in **~15–22 days**—never stalling on a single stubborn nation.
  - **6 Symptom Combos** (*Projectile Vomiting*, *OOPS*, *Public Defecation*, *Profuse Bleeding*, *Walking Dead*, *Bloody Cough*), **7-Stage Progressive Government Measures & Civil Anarchy**, **5 Dynamic World Events** (*World Aviation Expo*, *Equatorial Heatwave*, *Arctic Polar Vortex*, *Seasonal Bird Migration*, *Global Medical Summit*), **Severity-scaled Mutagen risk/reward**, and **calm restrained map bubbles** (max 4 active on map, financed by authentic passive infection & death Mutagen milestones).
- **Handcrafted Obsidian-Steel Commercial PC UI & 4-Tab Options Modal**:
  - Custom hexagonal `CLADE ZERO` emblem lockup, borderless left-accented Main Menu navigation rail over live world spread, framed 3D specimen cards with visual trait bars in Campaign Setup, continent-filtered 182-country Origin Picker, recessed Country Telemetry Drawer with live 7-stage government posture (`NORMAL` → `ANARCHY`), area-shaded outbreak trajectory charts, and aligned 182-nation World Telemetry matrix.
  - Full **4-Tab PC Options Modal** (`DISPLAY & VIDEO`, `AUDIO MIXER` with SFX preview, `GAMEPLAY & HUD`, `KEYBINDS` + `RESET DEFAULTS`) accessible from both Main Menu and Pause Menu, with Windowed/Borderless/Fullscreen, 720p/900p/1080p/1440p, VSync, Mute on Unfocus, Camera Pan Speed, Auto-Pause toggles, and custom machined `ON`/`OFF` switches.
- **3 Mechanically Distinct Archetypes & 68-Node Progressive Evolution Matrix**: Bacteria (*Adaptive Resonance*), Virus (*Spontaneous Drift Engine*), and Fungus (*Spore Volley & Eruption*) across 4 tabs (**Disease / Transmission / Symptoms / Abilities**) with outer-to-core progressive path reveal and live **Infectivity / Severity / Lethality** preview bars.
- **Deterministic Fixed-Tick Simulation & Exact Save/Resume**: Seeded 31-bit JSON-safe PRNG, versioned JSON save format, recorded player action log, and interactive **Post-Game Historical Map Playback**.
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
godot --path C:\CladeZero --windowed --resolution 1600x900 res://tools/CaptureScreenshots.tscn
```

## Controls
- **Pan Map**: Left-drag, Right-drag, Middle-drag, or `WASD` / Arrow keys
- **Zoom Map**: Mouse wheel (cursor-anchored) • `R` to reset camera
- **Disease / Evolution Screen**: `Q` or `E`
- **World Telemetry**: `W`
- **Pause / Speed**: `Space` (toggle pause), `1`–`4` (`1×` / `2.5×` / `5×` / `10×`)
- **Close Modal / Pause Menu**: `Esc`
