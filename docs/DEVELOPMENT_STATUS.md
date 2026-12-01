# Clade Zero — Development Status

**Version**: 2.1.0 (182 Real-World Countries + Plague Inc-Style Progressive Evolution Trees)  
**Engine**: Godot 4.7.2.stable (Forward+, Typed GDScript)  
**Target Platform**: Windows x64  
**Last Updated**: 2026-11-30  

## Completed & Verified Systems

- [x] **Independent Project & Git Repository**: Created from scratch in `C:\CladeZero`.
- [x] **182 Real-World Individual Countries Atlas**: Split all inhabited Earth regions into 182 individual sovereign countries & iconic territories (France, Germany, Italy, Spain, Poland, Ukraine, Sweden, Norway, Finland, UK, Ireland, Iceland, Greenland, USA, Canada, Mexico, Cuba, Brazil, Argentina, Nigeria, Egypt, South Africa, Madagascar, China, India, Japan, South Korea, Indonesia, Philippines, Australia, New Zealand, etc.) with high-contrast sculpted silver-slate relief & deep maritime oceans.
- [x] **Organic Creeping Infection Spread & Live Global Transit**: GPU domain-warped radial biological fronts per country (`256×4` state texture), sparkling pinpoint red case dots, blackened ash dead zones, surgical blue Cure waves, live moving ambient white airplanes/ships, vivid red infected planes/ships, cyan-blue Cure research & distribution planes with dashed cyan arcs, and non-overlapping zoom-LOD labels.
- [x] **Plague Inc-Style 4-Tab Progressive Evolution Interface (68 Nodes)**:
  - Top 4 tabs: **`DISEASE` | `TRANSMISSION` | `SYMPTOMS` | `ABILITIES`** + live Mutagen readout + `✕ WORLD MAP` (`Q`/`E`/`Esc`).
  - **Progressive Path Reveal (`SimEngine.is_node_revealed`)**: Only entry-tier traits appear initially (e.g., 6 outer mild Symptoms: *Nausea, Coughing, Rash, Insomnia, Cysts, Anaemia*); evolving traits dynamically unfurls deeper hexagonal nodes and glowing curved biological veins inward toward lethal core symptoms (*Necrosis, Haemorrhagic Shock, Coma, Total Organ Failure*) and combo Transmission unlocks (*Extreme Bioaerosol, Extreme Zoonosis, Extreme Hematophagy*).
  - Full-width recessed dark honeycomb canvas, pop-in reveal animations, explicit stat effect readouts, and stacked live-preview **INFECTIVITY / SEVERITY / LETHALITY** delta bars.
- [x] **Brushed-Steel Plague Inc-Inspired UI & Clear Infected Counters**: Open-globe Main Menu, brushed-steel Campaign Setup with `Casual / Normal / Brutal / Mega-Brutal` difficulties, instant hover country Infected telemetry cards, and huge exact comma-formatted bottom-center `INFECTED / DEAD / HEALTHY` console paired with red `DISEASE [Q]` and blue `CURE / WORLD [W]` controls.
- [x] **Deterministic Simulation Core**: Fixed-tick `SimEngine`, JSON-safe 31-bit `SimRng`, data-driven JSON configs, dynamic corridor closure & reopening, 5 distinct progression stages.
- [x] **3 Distinct Archetypes**: Bacteria (*Adaptive Resonance* + 75% devolve refund + *Bacterial Resilience 1–3* + *Resonance Surge*), Virus (*Spontaneous Drift Engine* + paid suppression + *Viral Instability 1–3* + *Drift Harvest*), Fungus (*Sluggish Passive Spread* + low salience + *Spore Burst / Eruption / Hardening* + *Spore Volley*).
- [x] **Complete UI Flow**: Main Menu (Main Game, Continue, Tutorial, Scenarios, Genetic Modifiers, Statistics, Options, Credits, Exit), Campaign Setup, Interactive Origin Selection (map click + searchable 182-country list), In-Game HUD, Country Inspector Drawer, World Statistics Modal (multi-series chart, sortable 182-country matrix, event log), Guided 4-Step Tutorial, and Dramatic Result Screen with **Interactive Historical Map Playback**.
- [x] **Original Artwork & Audio**: 7 dark-field electron microscopy 3D renders via Blender 5.2 + optical bloom polish, 26 custom evolution icons, 3 looping OGG ambient/tension music tracks, 10 bio-telemetry WAV SFX.
- [x] **Automated Testing & Balancing**: 4/4 mandatory representative tests passing (Victory, Defeat, Corridor Dynamics, bit-exact Save/Resume) + 240 automated headless balance campaigns verifying 65/68 distinct upgrades exercised and 2 viable strategies per archetype across difficulties.
- [x] **Windows x64 Release Export**: Built `builds/win64/CladeZero.exe` (118.6 MB) and `builds/win64/CladeZero.pck` (9.3 MB) with zero export errors.

## Known Environmental Limitations (Honest Report)
1. **Unsigned Executable Execution on Local Host**: `builds/win64/CladeZero.exe` exported cleanly via Godot 4.7.2 release templates, but launching the unsigned `.exe` directly on this workstation is blocked by Windows Application Control (`An Application Control policy has blocked this file`). Per security guidelines, no policy bypass was attempted. Instead, the exact exported release pack (`builds/win64/CladeZero.pck`) was verified live across 720p, 1080p, and 1440p via the signed Godot 4.7.2 runtime (`godot --main-pack`), exiting cleanly with code `0` and zero errors. To run `CladeZero.exe` directly on Application-Control-enforced systems, sign the executable with an Authenticode certificate.
2. **4K Capture Monitor Resolution**: `window/stretch/mode="canvas_items"` with `aspect="expand"` and 4K (`4096×2048`) map textures were verified visually at 1600×900 and runtime-launched at 1280×720, 1920×1080, and 2560×1440; physical native 4K screenshot capture depends on display DPI.
