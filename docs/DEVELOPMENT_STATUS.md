# Clade Zero — Development Status

**Version**: 3.0.0 (Authentic *Plague Inc* Pacing + Next-Gen Multi-Cluster Vascular Cellular Spread)  
**Engine**: Godot 4.7.2.stable (Forward+, Typed GDScript)  
**Target Platform**: Windows x64  
**Last Updated**: 2026-11-30  

## Completed & Verified Systems

- [x] **Independent Project & Git Repository**: Created from scratch in `C:\CladeZero`.
- [x] **Authentic *Plague Inc* Simulation Core & Patient Zero = 1**:
  - Campaigns start with literally **`1` infected person** (Patient Zero) and newly infected countries via air/sea/border start at **`1`** case (`2` for Spore Burst).
  - Discrete deterministic stochastic early transmission produces organic integer ramp-ups (`1 → 2 → 4 → 10 → 54 → 236 → 1,031` over Months 1–2), ~Day 68 average first international spread, and authentic ~350–650 day campaign arcs at comfortable `0.50 days/sec` 1× speed (up to 10× fast-forward).
  - Deep country environmental & medical resistance (wealthy countries strongly resist until *Drug Resistance 1–2*, cold polar countries until *Cold Resistance 1–2*, hot arid countries until *Heat Resistance 1–2*).
  - **Discovery-gated lockdowns & Cure-only recovery**: Governments never close airports/seaports/borders while undetected, and zero "Cured" cases exist until global Cure hits 100% and deploys.
  - Global infected population milestone Mutagen drips keep the slow-burn early opening engaging and reactive.
- [x] **Next-Gen Multi-Cluster Vascular & Cellular Map Spread (`256×8` RGBAF GPU Shader)**:
  - Each of the 182 real-world countries tracks its actual **border/hub entry district** plus **5 staggered secondary urban hubs** packed into a `256×8` GPU state texture (with mainland district-span radii immune to overseas-territory inflation like French Guiana).
  - Smooth-minimum (`smin`) metaball merging + 2-stage domain-warped **ridged capillary filaments** + **Worley/Voronoi cellular networks** + dual-scale **sparkling pinpoint red case dots** over sculpted silver topographic relief.
  - Pure arterial blood-crimson living infection contrasting sharply against **charred obsidian dead cores with smoldering crimson fractures** and **bioluminescent surgical-cyan Cure wavefronts**.
  - Live ambient white airplanes/ships, red infected airplanes/ships, emerald Fungus spores, cyan Cure research & distribution planes, border-crossing contagion spark bridges, and crisp red airport/seaport lockdown `×` badges.
- [x] **Plague Inc-Style 4-Tab Progressive Evolution Interface (68 Nodes)**:
  - Top 4 tabs: **`DISEASE` | `TRANSMISSION` | `SYMPTOMS` | `ABILITIES`** with progressive path reveal (only 6 outer mild symptoms visible at start; deeper nodes and glowing curved veins unfurl dynamically as paths evolve).
  - 26 custom evolution icons, explicit stat tags, `EVOLVE`/`DEVOLVE` buttons, and stacked live-preview **`INFECTIVITY` / `SEVERITY` / `LETHALITY`** delta bars.
- [x] **3 Distinct Archetypes & Complete UI Flow**: Bacteria (*Adaptive Resonance*), Virus (*Spontaneous Drift Engine*), Fungus (*Spore Volley & Eruption*); open-globe Main Menu, brushed-steel Campaign Setup (`Casual / Normal / Brutal / Mega-Brutal`), 182-country Origin Picker, Country Inspector, World Statistics, Guided Tutorial, Save/Resume, and Result Screen with **Interactive Historical Map Playback**.
- [x] **Original Artwork & Audio**: 7 Blender 5.2 dark-field microscopy renders, 26 custom icons, 3 seamless OGG music loops, 10 WAV bio-telemetry SFX.
- [x] **Automated QA & 240-Campaign Balance Sweep**: 4/4 mandatory tests passing (Victory, Defeat, Dynamic Corridors, bit-exact Save/Resume) + 240 campaigns verifying 67/68 distinct upgrades exercised and clear Casual (100%) / Normal (88.2%) / Brutal (25.0%) challenge scaling.
- [x] **Windows x64 Release Export**: Built `builds/win64/CladeZero.exe` and `builds/win64/CladeZero.pck` with zero export errors; verified release `.pck` across 720p, 1080p, and 1440p (`ExitCode=0`).

## Known Environmental Limitations (Honest Report)
1. **Unsigned Executable Execution on Local Host**: `builds/win64/CladeZero.exe` exported cleanly via Godot 4.7.2 release templates, but launching the unsigned `.exe` directly on this workstation is blocked by Windows Application Control (`An Application Control policy has blocked this file`). Per security guidelines, no policy bypass was attempted. Instead, the exact exported release pack (`builds/win64/CladeZero.pck`) was verified live across 720p, 1080p, and 1440p via the signed Godot 4.7.2 runtime (`godot --main-pack`), exiting cleanly with code `0` and zero errors. To run `CladeZero.exe` directly on Application-Control-enforced systems, sign the executable with an Authenticode certificate.
2. **4K Capture Monitor Resolution**: `window/stretch/mode="canvas_items"` with `aspect="expand"` and 4K (`4096×2048`) map textures were verified visually at 1600×900 and runtime-launched at 1280×720, 1920×1080, and 2560×1440; physical native 4K screenshot capture depends on display DPI.
