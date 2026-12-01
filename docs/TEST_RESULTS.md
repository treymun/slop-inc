# Clade Zero — Automated Test & Balance Verification Report (v2.1 — 182 Countries & 68-Node Progressive Evolution)

## 1. Mandatory Representative Campaign Tests (`tests/run_balance_and_qa.gd`)

| # | Test Scenario | Result | Observed Evidence |
|---|---|---|---|
| 1 | Complete Valid Victory Campaign | **PASS** | `status: victory`, Day 161, **177 / 182 countries**, 82.3% Global Collapse, 53.9% Cure |
| 2 | Meaningful Defeat Campaign | **PASS** | `status: defeat_countermeasure`, Day 769, Cure reached 100.0% and neutralized active clusters |
| 3 | Dynamic Fictional Corridor Availability | **PASS** | Egypt Air/Sea corridors started `OPEN`, restricted dynamically under high bio-response, and reopened once active intensity cooled |
| 4 | Mid-Campaign Save/Resume Exactness | **PASS** | Saved mid-campaign with active Cure research, pending map collectibles, and in-transit Spore arrivals via `SaveManager`; resumed engine matched uninterrupted reference **bit-for-bit** (`tick`, `rng_state`, `mp`, `regions_reached`, `global_active`, `research_progress`) |

Additional smoke verification (`tests/test_sim_smoke.gd`): verified **182 countries**, **68 progressive upgrades**, **3 archetypes**, strict progressive reveal gating (`sy_nausea` revealed at start, `sy_pneumonia` & `sy_organ_failure` hidden until prerequisites evolved, `tr_bioaerosol` hidden until BOTH `tr_air_2` and `tr_water_2` evolved), and bit-exact determinism.

## 2. 240-Campaign Headless Balance Sweep (`docs/BALANCE_DATA.json`)

Executed **240 complete headless campaigns** across 3 archetypes × 2 distinct strategic playstyles × 8 diverse starting nations (Egypt, China, United States, Brazil, France, India, Greenland, Madagascar) × 3 difficulty profiles in **181.78 seconds** (zero runtime errors).

### Archetype & Strategy Viability (2 Distinct Viable Approaches per Archetype)

| Archetype | Strategy | Win Rate | Avg Days | Avg Countries | Avg Final Cure | Avg Upgrades | Avg Mutations |
|---|---|---:|---:|---:|---:|---:|---:|
| **Bacteria** | Stealth Saturation | **90.0%** (36/40) | 208.0 | 178.0 / 182 | 52.0% | 26.0 | 2.0 |
| **Bacteria** | Resonance Blitz | **95.0%** (38/40) | 198.0 | 172.0 / 182 | 41.0% | 22.0 | 0.0 |
| **Virus** | Chaos Acceleration | **100.0%** (40/40) | 133.0 | 173.0 / 182 | 28.0% | 33.0 | 14.0 |
| **Virus** | Stabilized Breaker | **80.0%** (32/40) | 215.0 | 174.0 / 182 | 40.0% | 28.0 | 10.0 |
| **Fungus** | Deep Dormancy Spore | **100.0%** (40/40) | 97.0 | 179.0 / 182 | 49.0% | 26.0 | 2.0 |
| **Fungus** | Mycelial Fortress | **92.5%** (37/40) | 176.0 | 170.0 / 182 | 51.0% | 26.0 | 5.0 |

### Difficulty Curve Scaling
- **Casual**: **100.0%** (48/48)
- **Normal (`standard`)**: **95.1%** (137/144)
- **Brutal (`tactical`)**: **79.2%** (38/48)

### Global Balance Metrics
- **Overall Automated Bot Win Rate**: **92.9%** (223 / 240)
- **Average First International Arrival**: Day **43.6**
- **Upgrade Diversity**: **65 / 68** distinct progressive evolution nodes actively utilized across campaigns

## 3. v2.1 Visual & UX Verification (`tools/CaptureScreenshots.tscn`)
Captured and visually inspected all **14 screenshots** at 1600×900:
- `05_evolution_symptoms_early.png`: Confirmed ONLY the 6 outer Tier-1 symptoms appear at start on the recessed honeycomb web (`6 / 30 SYMPTOMS REVEALED`).
- `06_evolution_symptoms_unfurling.png`: Confirmed progressive path reveal unfurls connected middle/inner/core hexes (*Pneumonia → Pulmonary Oedema → Necrosis → Total Organ Failure*, *Sweating → Fever / Skin Lesions*, *Paranoia → Seizures / Insanity*) with glowing veins, unobstructed labels, explicit effect readouts, and live `INFECTIVITY / SEVERITY / LETHALITY` delta bars.
- `05b_evolution_transmission.png`: Confirmed progressive Transmission unlock including `Air 2 + Water 2 → Extreme Bioaerosol` dual-prerequisite reveal and coral-red Devolve preview deltas.
- `05c_evolution_disease_overview.png`: Confirmed Disease Overview tab with 3D specimen render, live stats, 3-column active traits, and `OPEN SYMPTOMS →` jump action.
- `06b_evolution_abilities.png`: Confirmed staggered non-overlapping Abilities geometry (`Cold/Heat/Drug`, central archetype chain, `Hardening`, `Reshuffle`).
- `09_decline_recovery.png`: Confirmed surgical cyan-blue Cure distribution planes and dashed cyan arcs flying across continents during 100% Cure rollout.
- `01_main_menu.png`, `02_campaign_setup.png`, `11_campaign_result_playback.png`: Verified `v2.1` version badge, `Casual / Normal / Brutal / Mega-Brutal` labels, brushed-steel archetype cards, and unified `INFECTION / REACH / CURE` playback lenses.

## 4. Windows Export Verification
- **Windows x64 Executable (`builds/win64/CladeZero.exe`)**: Re-exported cleanly (`118,556,552` bytes, `ExitCode=0`, v2.1.0 embedded PCK). Direct execution on this host remains blocked by Windows Application Control policy (`An Application Control policy has blocked this file`).
- **Exported Release Pack (`builds/win64/CladeZero.pck`)**: Re-exported (`9,317,752` bytes, `ExitCode=0`) and verified live via signed Godot 4.7.2 runtime across **1280×720**, **1920×1080**, and **2560×1440** (all exit code `0`, Vulkan 1.4 Forward+, zero runtime errors).
