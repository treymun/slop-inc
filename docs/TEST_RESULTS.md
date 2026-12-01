# Clade Zero — Automated Test & Balance Verification Report (v2.0 — 182 Real Countries)

## 1. Mandatory Representative Campaign Tests (`tests/run_balance_and_qa.gd`)

| # | Test Scenario | Result | Observed Evidence |
|---|---|---|---|
| 1 | Complete Valid Victory Campaign | **PASS** | `status: victory`, Day 165, **178 / 182 countries**, 82.3% Global Collapse, 54.0% Cure |
| 2 | Meaningful Defeat Campaign | **PASS** | `status: defeat_countermeasure`, Day 1232, Cure reached 100.0% and neutralized active clusters |
| 3 | Dynamic Fictional Corridor Availability | **PASS** | Egypt Air/Sea corridors started `OPEN`, restricted dynamically under high bio-response, and reopened once active intensity cooled |
| 4 | Mid-Campaign Save/Resume Exactness | **PASS** | Saved mid-campaign with active Cure research, pending map collectibles, and in-transit Spore arrivals via `SaveManager`; resumed engine matched uninterrupted reference **bit-for-bit** (`tick`, `rng_state`, `mp`, `regions_reached`, `global_active`, `research_progress`) |

## 2. 240-Campaign Headless Balance Sweep Across 182 Real-World Countries (`docs/BALANCE_DATA.json`)

Executed **240 complete headless campaigns** across 3 archetypes × 2 distinct strategic playstyles × 8 diverse starting nations (Egypt, China, United States, Brazil, France, India, Greenland, Madagascar) × 3 difficulty profiles in **227.84 seconds** (zero runtime errors).

### Archetype & Strategy Viability (2 Distinct Viable Approaches per Archetype)

| Archetype | Strategy | Win Rate | Avg Days | Avg Countries | Avg Final Cure | Avg Upgrades | Avg Mutations |
|---|---|---:|---:|---:|---:|---:|---:|
| **Bacteria** | Stealth Saturation | **77.5%** (31/40) | 225.0 | 180.0 / 182 | 49.0% | 24.0 | 2.0 |
| **Bacteria** | Resonance Blitz | **100.0%** (40/40) | 212.0 | 170.0 / 182 | 36.0% | 20.0 | 0.0 |
| **Virus** | Chaos Acceleration | **100.0%** (40/40) | 135.0 | 175.0 / 182 | 26.0% | 26.0 | 11.0 |
| **Virus** | Stabilized Breaker | **92.5%** (37/40) | 199.0 | 175.0 / 182 | 38.0% | 23.0 | 7.0 |
| **Fungus** | Deep Dormancy Spore | **82.5%** (33/40) | 173.0 | 180.0 / 182 | 54.0% | 25.0 | 3.0 |
| **Fungus** | Mycelial Fortress | **62.5%** (25/40) | 384.0 | 173.0 / 182 | 71.0% | 29.0 | 8.0 |

### Difficulty Curve Scaling
- **Observer (Casual)**: **100.0%** (48/48)
- **Standard**: **89.6%** (129/144)
- **Tactical**: **60.4%** (29/48)

### Global Balance Metrics
- **Average First International Arrival**: Day **51.0**
- **Upgrade Diversity**: **44 / 46** distinct nodes actively utilized across strategies

## 3. v2.0 Visual & UX Overhaul Verification
- Upgraded from 55 grouped regions to **182 real-world individual countries** using Natural Earth 50m polygons and `256×4` GPU state textures.
- Overhauled world map cartography to high-contrast sculpted silver-slate terrain + deep maritime slate-blue oceans, paired with domain-warped creeping crimson outbreak fronts, sparkling pinpoint red case dots, blackened charcoal-ash dead fronts, surgical blue Cure waves, and live moving white/red airplanes & ships.
- Redesigned UI to a matte brushed-steel commercial strategy aesthetic (removing neon-outline SaaS card styling), added the Plague Inc-inspired open-globe Main Menu, beveled hexagonal Evolution Web with Infectivity/Severity/Lethality bars, instant hover country Infected counters, and huge bottom-center `INFECTED: X,XXX,XXX` console.
- Visually inspected all v2 screenshots across 720p and 1600×900; fixed left-scrim gradient stop, Balkan Tier-3 label collision via bounding-box rejection, Patient Zero tight spread start, and 182-country lockdown headline throttling.

## 4. Windows Export Verification
- **Windows x64 Executable (`builds/win64/CladeZero.exe`)**: Re-exported cleanly with v2.0 182-country build (embedded PCK). Direct execution on this host remains blocked by Windows Application Control policy (`An Application Control policy has blocked this file`).
- **Exported Release Pack (`builds/win64/CladeZero.pck`)**: Re-exported and verified live via signed Godot 4.7.2 runtime across **1280×720**, **1920×1080**, and **2560×1440** (all exit code `0`, Vulkan 1.4 Forward+, zero runtime errors).
