# Clade Zero — Automated Test & Balance Verification Report

## 1. Mandatory Representative Campaign Tests (`tests/run_balance_and_qa.gd`)

| # | Test Scenario | Result | Observed Evidence |
|---|---|---|---|
| 1 | Complete Valid Victory Campaign | **PASS** | `status: victory`, Day 200, 55/55 regions reached, 82.2% Global Collapse, 52.2% Countermeasure |
| 2 | Meaningful Defeat Campaign | **PASS** | `status: defeat_countermeasure`, Day 772, Countermeasure reached 100.0% and neutralized active clusters |
| 3 | Dynamic Fictional Corridor Availability | **PASS** | Egypt Air/Sea corridors started `OPEN`, restricted dynamically under high bio-response, and reopened once active intensity cooled |
| 4 | Mid-Campaign Save/Resume Exactness | **PASS** | Saved mid-campaign with active research, pending map collectibles, and in-transit Spore arrivals via `SaveManager`; resumed engine matched uninterrupted reference **bit-for-bit** (`tick`, `rng_state`, `mp`, `regions_reached`, `global_active`, `research_progress`) |

## 2. 240-Campaign Headless Balance Sweep (`docs/BALANCE_DATA.json`)

Executed **240 complete headless campaigns** across 3 archetypes × 2 distinct strategic playstyles × 8 diverse starting origins (including islands Greenland & Madagascar) × 3 difficulty profiles in **87.81 seconds** (`2.7 campaigns/sec`, zero runtime errors).

### Archetype & Strategy Viability (2 Distinct Viable Approaches per Archetype)

| Archetype | Strategy | Win Rate | Avg Days | Avg Regions | Avg Final Research | Avg Upgrades | Avg Mutations |
|---|---|---:|---:|---:|---:|---:|---:|
| **Bacteria** | Stealth Saturation | **75.0%** (30/40) | 261.0 | 55.0 / 55 | 55.0% | 24.0 | 2.0 |
| **Bacteria** | Resonance Blitz | **77.5%** (31/40) | 367.0 | 52.0 / 55 | 49.0% | 22.0 | 2.0 |
| **Virus** | Chaos Acceleration | **87.5%** (35/40) | 190.0 | 52.0 / 55 | 38.0% | 30.0 | 14.0 |
| **Virus** | Stabilized Breaker | **65.0%** (26/40) | 282.0 | 53.0 / 55 | 46.0% | 26.0 | 10.0 |
| **Fungus** | Deep Dormancy Spore | **90.0%** (36/40) | 168.0 | 55.0 / 55 | 54.0% | 23.0 | 2.0 |
| **Fungus** | Mycelial Fortress | **80.0%** (32/40) | 299.0 | 54.0 / 55 | 63.0% | 26.0 | 5.0 |

### Difficulty Curve Scaling
- **Observer (Casual)**: **100.0%** (48/48)
- **Standard**: **82.6%** (119/144)
- **Tactical**: **47.9%** (23/48)

### Global Balance Metrics
- **Average First International Arrival**: Day **55.9**
- **Upgrade Diversity**: **44 / 46** distinct nodes actively utilized across strategies
- **Balance Corrections Made Based on Initial Sweep**:
  1. Initial sweep (0–12.5% win rate) revealed pre-countermeasure background recovery was permanently immunizing 25–40% of populations, blocking collapse thresholds. Reduced pre-deployment background recovery to gentle containment while preserving dramatic Stage V recovery upon Countermeasure 100% deployment.
  2. Initial Countermeasure rate averaged 0–17% due to overpowered rollbacks. Re-calibrated base research synthesis rate, capped `research_dampen` at 58%, and toned down Virus mutation frequency (from ~25 to ~10–14 per run), achieving thrilling 38%–63% average research tension and a clean Tactical challenge curve.

## 3. Live Visual Inspection & Scaling Verification
- Captured and visually inspected **12 live Vulkan Forward+ screenshots** (`screenshots/01_main_menu.png` through `11_campaign_result_playback.png` + `verify_720p_gameplay.png`).
- **Fixes Applied After Visual Inspection**:
  1. Set `_map_rect.show_behind_parent = true` in `WorldMapView.gd` so district hotspots, curved arrival arcs, Mutagen bubbles, targeting reticle, and country labels render cleanly above the GPU map shader.
  2. Upgraded Blender 5.2 microscopy renders with organic displaced cellular membranes, Filmic High Contrast lighting, and optical bloom/vignette post-processing to eliminate early pastel washout.
  3. Increased Evolution Tree node label offset (`r + 20`) to eliminate selection halo collision.
  4. Widened bottom-center selected-country HUD bar and shortened corridor news tags (`[LOCKDOWN]`) to eliminate text clipping at both 720p and 1600×900.
  5. Verified Natural Earth ISO mapping (`SDS` South Sudan, `SAH` Western Sahara, `ALD`, `CYN`, `KAS`, `SPM`) to eliminate every landmass boundary gap.

## 4. Windows Export Verification
- **Windows x64 Executable (`builds/win64/CladeZero.exe`)**: Exported cleanly (`117,951,112 bytes`, exit code `0`, embedded PCK). Direct execution on this host was blocked by Windows Application Control policy (`An Application Control policy has blocked this file`); not falsely reported as executed.
- **Exported Release Pack (`builds/win64/CladeZero.pck`)**: Executed and verified live via signed Godot 4.7.2 runtime across **1280×720**, **1920×1080**, and **2560×1440** (all exit code `0`, Vulkan 1.4 Forward+ on RTX 5070 Ti, zero runtime errors).
