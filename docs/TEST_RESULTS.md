# Clade Zero — Automated Test & Balance Verification Report (v3.0 — Authentic *Plague Inc* Pacing & Vascular Cellular Spread)

## 1. Mandatory Representative Campaign Tests (`tests/run_balance_and_qa.gd`)

| # | Test Scenario | Result | Observed Evidence |
|---|---|---|---|
| 1 | Complete Valid Victory Campaign | **PASS** | `status: victory`, **Day 346**, **180 / 182 countries**, 82.1% Global Collapse, **74.9% Cure** |
| 2 | Meaningful Defeat Campaign | **PASS** | `status: defeat_countermeasure`, **Day 220**, Cure reached **100.0%** and neutralized active clusters |
| 3 | Dynamic Fictional Corridor Availability | **PASS** | Egypt Air/Sea corridors started `OPEN` (staying open while undetected), restricted dynamically after discovery under high bio-response, and reopened once active intensity cooled |
| 4 | Mid-Campaign Save/Resume Exactness | **PASS** | Saved mid-campaign with active Cure research, pending map collectibles, and in-transit Spore arrivals via `SaveManager`; resumed engine matched uninterrupted reference **bit-for-bit** (`tick`, `rng_state`, `mp`, `regions_reached`, `global_active`, `research_progress`) |

Additional smoke verification (`tests/test_sim_smoke.gd`):
- Verified **182 countries**, **68 progressive upgrades**, **3 archetypes**, strict progressive path reveal gating, bit-exact determinism, and **true Patient Zero = `1` infected** early incubation curve:
  - Early Egypt curve (`Air 1` at Day 10): **`D0: 1 → D3: 2 → D7: 4 → D15: 10 → D30: 54 → D45: 236 → D60: 1,031`**.

## 2. 240-Campaign Headless Balance Sweep (`docs/BALANCE_DATA.json`)

Executed **240 complete headless campaigns** across 3 archetypes × 2 distinct strategic playstyles × 8 diverse starting nations (Egypt, China, United States, Brazil, France, India, Greenland, Madagascar) × 3 difficulty profiles (zero runtime errors).

### Archetype & Strategy Viability (2 Distinct Viable Approaches per Archetype)

| Archetype | Strategy | Win Rate | Avg Days | Avg Countries | Avg Final Cure | Avg Upgrades | Avg Mutations |
|---|---|---:|---:|---:|---:|---:|---:|
| **Bacteria** | Stealth Saturation | **77.5%** (31/40) | 662.0 | 175.0 / 182 | 74.0% | 29.0 | 3.0 |
| **Bacteria** | Resonance Blitz | **70.0%** (28/40) | 535.0 | 162.0 / 182 | 76.0% | 24.0 | 1.0 |
| **Virus** | Chaos Acceleration | **97.5%** (39/40) | 316.0 | 167.0 / 182 | 46.0% | 35.0 | 12.0 |
| **Virus** | Stabilized Breaker | **80.0%** (32/40) | 612.0 | 165.0 / 182 | 65.0% | 30.0 | 10.0 |
| **Fungus** | Deep Dormancy Spore | **85.0%** (34/40) | 429.0 | 180.0 / 182 | 68.0% | 29.0 | 4.0 |
| **Fungus** | Mycelial Fortress | **57.5%** (23/40) | 884.0 | 170.0 / 182 | 83.0% | 34.0 | 12.0 |

### Difficulty Curve Scaling
- **Casual**: **100.0%** (48/48)
- **Normal (`standard`)**: **88.2%** (127/144)
- **Brutal (`tactical`)**: **25.0%** (12/48)

### Global Balance Metrics
- **Average First International Arrival**: **Day 67.9**
- **Upgrade Diversity**: **67 / 68** distinct progressive evolution nodes actively utilized across campaigns

## 3. v3.0 Simulation & Vascular Spread Visual Verification (`tools/CaptureScreenshots.tscn`)
Captured and visually inspected all **15 screenshots** at 1600×900:
- `04_initial_hotspot.png`: Verified Patient Zero starts at literally **`INFECTED: 1 (<0.01%)`** rendered as a razor-sharp incandescent scarlet pinpoint inside clean silver France (overseas territory radius inflation fixed via mainland district spans).
- `01_main_menu.png` & `04b_europe_vascular_spread.png`: Verified next-gen `256×8` multi-cluster (6 urban hubs per country) Voronoi + ridged arterial capillary web shading, pure arterial blood-crimson palette, twinkling dual-scale pinpoint red vanguard dots, border-entry spread creeping organically inward across Ukraine & Sweden, airport/seaport lockdown `×` badges, and zero premature pre-Cure blue recovery.
- `07_global_wave_world.png` & `07b_europe_organic_spread.png`: Verified high-contrast charred obsidian dead cores expanding from epicenters with glowing smoldering crimson fractures beside blazing living blood-crimson fringes.
- `09_decline_recovery.png`: Verified bioluminescent cyan Cure wavefronts and cyan Cure distribution planes rescuing surviving territories while preserving scarred obsidian casualties.

## 4. Windows Export Verification
- **Windows x64 Executable (`builds/win64/CladeZero.exe`)**: Re-exported cleanly (`v3.0.0`, embedded PCK, `ExitCode=0`). Direct execution on this host remains blocked by Windows Application Control policy (`An Application Control policy has blocked this file`).
- **Exported Release Pack (`builds/win64/CladeZero.pck`)**: Re-exported (`ExitCode=0`) and verified live via signed Godot 4.7.2 runtime across **1280×720**, **1920×1080**, and **2560×1440** (all exit code `0`, Vulkan 1.4 Forward+, zero runtime errors).
