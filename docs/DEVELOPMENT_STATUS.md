# Clade Zero — Development Status

**Version**: 2.0.0 (182 Real-World Countries + Plague Inc-Inspired Visual Overhaul)  
**Engine**: Godot 4.7.2.stable (Forward+, Typed GDScript)  
**Target Platform**: Windows x64  
**Last Updated**: 2026-11-30  

## Completed & Verified Systems

- [x] **Independent Project & Git Repository**: Created from scratch in `C:\CladeZero`.
- [x] **182 Real-World Individual Countries Atlas**: Split all inhabited Earth regions into 182 individual sovereign countries & iconic territories (France, Germany, Italy, Spain, Poland, Ukraine, Sweden, Norway, Finland, UK, Ireland, Iceland, Greenland, USA, Canada, Mexico, Cuba, Brazil, Argentina, Nigeria, Egypt, South Africa, Madagascar, China, India, Japan, South Korea, Indonesia, Philippines, Australia, New Zealand, etc.) with high-contrast sculpted silver-slate relief & deep maritime oceans.
- [x] **Organic Creeping Infection Spread & Live Transit**: GPU domain-warped radial biological fronts per country (`256×4` state texture), sparkling pinpoint red case dots, blackened ash dead zones, surgical blue Cure waves, live moving white/red airplanes & ships, and non-overlapping zoom-LOD labels.
- [x] **Brushed-Steel Plague Inc-Inspired UI & Clear Infected Counters**: Eliminated neon-outline SaaS card styling; added open-globe Main Menu, beveled hexagonal Evolution Web with Infectivity/Severity/Lethality bars, instant hover country Infected counters, and huge exact comma-formatted bottom-center `INFECTED / DEAD / HEALTHY` bar.
- [x] **Deterministic Simulation Core**: Fixed-tick `SimEngine`, JSON-safe 31-bit `SimRng`, data-driven JSON configs, dynamic corridor closure & reopening, 5 distinct progression stages.
- [x] **3 Distinct Archetypes**: Bacteria (*Adaptive Resonance* + high refund + *Resonance Surge*), Virus (*Spontaneous Drift Engine* + paid suppression + *Drift Harvest*), Fungus (*Sluggish Passive Spread* + low salience + *Spore Volley* & *Mycelial Eruption*).
- [x] **Branching Evolution Matrix**: 46 interconnected nodes across Transmission (14), Symptoms (15), Abilities (17 including archetype-exclusive branches), 20 custom icons, live before/after attribute delta previews, purchase burst animations.
- [x] **World Map Visual Progression & Collectibles**: GPU shader modes (`Active`, `Historical Reach`, `Global Response`), High-Contrast & Reduced Motion accessibility options, animated Air/Sea/Land/Spore arrival arcs, Surge/Bloom/Disruptor collectibles, and fast-forward **Sweep All** grouped collection.
- [x] **Complete UI Flow**: Main Menu (with New Game, Continue, Tutorial, Scenarios, Unlocks, Career Stats, Settings, Credits, Exit), Campaign Setup, Interactive Origin Selection (map click + searchable list), In-Game HUD, Country Inspector Drawer (stacked pop bar, sparkline, corridor pills, jump links), World Statistics Modal (multi-series chart, sortable 55-region matrix, event log), Guided 4-Step Tutorial, and Dramatic Result Screen with **Interactive Historical Map Playback**.
- [x] **Original Artwork & Audio**: 7 dark-field electron microscopy 3D renders via Blender 5.2 + optical bloom polish, 20 evolution icons, 3 looping OGG ambient/tension music tracks, 10 bio-telemetry WAV SFX.
- [x] **Automated Testing & Balancing**: 4/4 mandatory representative tests passing (Victory, Defeat, Corridor Dynamics, bit-exact Save/Resume) + 240 automated headless balance campaigns verifying 2 viable strategies per archetype across difficulties.
- [x] **Windows x64 Release Export**: Built `builds/win64/CladeZero.exe` (117.9 MB) and `builds/win64/CladeZero.pck` with zero export errors.

## Known Environmental Limitations (Honest Report)
1. **Unsigned Executable Execution on Local Host**: `builds/win64/CladeZero.exe` exported cleanly via Godot 4.7.2 release templates, but launching the unsigned `.exe` directly on this workstation is blocked by Windows Application Control (`An Application Control policy has blocked this file`). Per security guidelines, no policy bypass was attempted. Instead, the exact exported release pack (`builds/win64/CladeZero.pck`) was verified live across 720p, 1080p, and 1440p via the signed Godot 4.7.2 runtime (`godot --main-pack`), exiting cleanly with code `0` and zero errors. To run `CladeZero.exe` directly on Application-Control-enforced systems, sign the executable with an Authenticode certificate.
2. **4K Capture Monitor Resolution**: `window/stretch/mode="canvas_items"` with `aspect="expand"` and 4K (`4096×2048`) map textures were verified visually at 720p and 1600×900 and runtime-launched at 1080p and 1440p; physical native 4K screenshot capture depends on display DPI.
