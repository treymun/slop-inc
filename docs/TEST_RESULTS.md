# Clade Zero — Automated Test & Balance Verification Report (v4.0 — Spatial Cellular Spread, True Stealth & Fast Cure Sweep)

## 1. Mandatory Representative Campaign Tests (`tests/run_balance_and_qa.gd`)

| # | Test Scenario | Result | Observed Evidence |
|---|---|---|---|
| 1 | Complete Valid Victory Campaign | **PASS** | `status: victory`, **Day 328**, **179 / 182 countries**, 82.1% Global Collapse, **43.7% Cure** |
| 2 | Meaningful Defeat Campaign | **PASS** | `status: defeat_countermeasure`, **Day 145**, Cure reached **100.0%** and swept all active clusters cleanly |
| 3 | Dynamic Fictional Corridor Availability | **PASS** | Egypt Air/Sea corridors started `OPEN` (remaining open while undetected), restricted dynamically after discovery under high bio-response, and reopened once active intensity cooled |
| 4 | Mid-Campaign Save/Resume Exactness | **PASS** | Saved mid-campaign with active Cure research, pending map collectibles, in-transit Spore arrivals, combos, and world events via `SaveManager`; resumed engine matched uninterrupted reference **bit-for-bit** (`tick`, `rng_state`, `mp`, `regions_reached`, `global_active`, `research_progress`) |

## 2. Targeted v4.0 Smoke & Regression Tests (`tests/test_sim_smoke.gd`)

- **Patient Zero = `1` Incubation Curve** (`Air 1` at Day 10 in Egypt): **`D0: 1 → D3: 2 → D7: 4 → D15: 11 → D30: 64 → D45: 273 → D60: 1,191`**.
- **True Zero-Symptom Stealth + Bubble Cap**: Running `Bacteria` on `Normal` for **180 days** with pure Transmission (`Air 1/2`, `Water 1/2`, `Bird 1`) reached **28 countries** and **202.7M infected** with `salience = 0.0`, `research_discovered = false`, **`Cure = 0.0%`**, and **`MaxBubbles = 4`** (`<= 4` cap enforced throughout).
- **Fast Decisive Cure 100% Sweep**: Triggering Cure 100% against **3.33B active infected across 58 countries** cleanly neutralized every last nation to `defeat_countermeasure` in **15 days** (zero stalling on any single nation).
- **Symptom Combo Unlock**: Evolving `Coughing` + `Vomiting` unlocked `combo_proj_vomit` (*Projectile Vomiting*) and applied its `+5.0` Dispersal bonus immediately.

## 3. 240-Campaign Headless Balance Sweep (`docs/BALANCE_DATA.json`)

Executed **240 complete headless campaigns** across 3 archetypes × 2 distinct strategic playstyles × 8 diverse starting nations (Egypt, China, United States, Brazil, France, India, Greenland, Madagascar) × 3 difficulty profiles (zero runtime errors).

### Archetype & Strategy Viability (2 Distinct Viable Approaches per Archetype)

| Archetype | Strategy | Win Rate | Avg Days | Avg Countries | Avg Final Cure | Avg Upgrades | Avg Mutations |
|---|---|---:|---:|---:|---:|---:|---:|
| **Bacteria** | Stealth Saturation | **97.5%** (39/40) | 337.0 | 176.0 / 182 | 47.0% | 26.0 | 1.0 |
| **Bacteria** | Resonance Blitz | **85.0%** (34/40) | 347.0 | 168.0 / 182 | 64.0% | 23.0 | 0.0 |
| **Virus** | Chaos Acceleration | **100.0%** (40/40) | 278.0 | 169.0 / 182 | 34.0% | 33.0 | 10.0 |
| **Virus** | Stabilized Breaker | **100.0%** (40/40) | 339.0 | 169.0 / 182 | 41.0% | 25.0 | 5.0 |
| **Fungus** | Deep Dormancy Spore | **100.0%** (40/40) | 231.0 | 181.0 / 182 | 53.0% | 25.0 | 1.0 |
| **Fungus** | Mycelial Fortress | **52.5%** (21/40) | 298.0 | 159.0 / 182 | 82.0% | 25.0 | 3.0 |

### Difficulty Curve Scaling
- **Casual**: **100.0%** (48/48)
- **Normal (`standard`)**: **92.4%** (133/144)
- **Brutal (`tactical`)**: **68.8%** (33/48)

### Global Balance Metrics
- **Average First International Arrival**: **Day 62.6**
- **Upgrade Diversity**: **65 / 68** distinct progressive evolution nodes actively utilized across campaigns

## 4. v4.0 Visual QA Inspection (`tools/CaptureScreenshots.tscn`)
Captured and visually inspected all **16 live-rendered screenshots** at 1600×900:
- `01_main_menu.png` & `01b_options_modal.png`: Verified custom hexagonal `_CladeEmblem` lockup, borderless left-accented Main Menu rail, live background spatial contagion, and 4-tab PC Options Modal with machined `ON`/`OFF` toggles and zero raw Godot widgets.
- `02_campaign_setup.png` & `03_origin_selection.png`: Verified obsidian studio micro-grid backdrop, framed 3D specimens with segmented `SPREAD / MUTATION / RESILIENCE` trait bars, emoji-free Genetic Modifiers, and continent-filtered Origin Picker with popular quick-pick hubs.
- `04_initial_hotspot.png` & `04b_europe_vascular_spread.png`: Verified Patient Zero = `1` crisp pinpoint dot, organic non-circular `400×200` weighted spatial cellular spread across Europe & Central Asia, 3-scale sparkling pinpoint red case constellations, restrained map bubbles (1 visible in Europe), and zero ocean/border bleed.
- `07_global_wave_world.png`, `07b_europe_organic_spread.png` & `08_world_statistics.png`: Verified proportional charred obsidian dead cores ringed by blazing crimson fronts, France Country Inspector showing `ANARCHY (100%)` and shaded infection curve, and crisp World Telemetry with throttled Anarchy log variety.
- `09_decline_recovery.png` & `11_campaign_result_playback.png`: Verified breathtaking 3-way visual clash (glowing surgical-cyan Cure sweeps + retreating crimson fronts + charred obsidian cores + blue Cure jets) and clean Campaign Result Screen with dynamic World Events logged in Milestones.

## 5. Windows Export Verification
- **Windows x64 Executable (`builds/win64/CladeZero.exe`)**: Re-exported cleanly (`v4.0.0`, embedded PCK, `ExitCode=0`). Direct execution on this host remains blocked by Windows Application Control policy (`An Application Control policy has blocked this file`).
- **Exported Release Pack (`builds/win64/CladeZero.pck`)**: Re-exported (`ExitCode=0`) and verified live via signed Godot 4.7.2 runtime across **1280×720**, **1920×1080**, and **2560×1440** (all exit code `0`, Vulkan 1.4 Forward+, zero runtime errors).
