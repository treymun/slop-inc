> Earlier development record. For the current Windows build see [Slop Inc 8.0](REMASTER.md).

# v6.2 Test Results (2026-12-03): seeded RNG, Mega-Brutal Cure

- `SimRng` now seeds itself, so these are the first numbers where each campaign plays its own random sequence.
  The sweep now spreads every difficulty over all eight origins (before, Mega-Brutal only ever started in five easy ones).
- `tests/test_sim_smoke.gd`: ALL PASSED. `tests/run_balance_and_qa.gd`: 4/4 QA PASSED (Test 1 victory day 665, 156/156).
- Sweep (320 campaigns): Casual 100%, Normal 77.5% (65-75), Brutal 42.5% (35-50), Mega-Brutal 32.5% (15-25, 40 games);
  0 timeouts; 71/74 traits used.
- Per strategy: Bacteria stealth 72.5%, resonance 47.5%, Virus chaos 52.5%, controlled 87.5%, Fungus dormant 37.5%,
  fortress 75.0%, Parasite 80.0%, Prion 75.0%.
- Controlled difficulty check (`scenario_sweep.gd mode=era era=modern seeds=16`, 8 strategies, every origin twice,
  same seeds; 128 games each): Brutal 46%; Mega-Brutal 33% at `cure_points_k` 2.35, 20% at 2.6 (shipped), 16% at 2.8.
- Soak (`tools/soak_probe`): whole campaigns in every era and pathogen through the broadcast and results, every
  scenario and the tutorial: 0 errors.
- Captures: all three eras, 39 screens each, endings are real victories (days 334, 348, 372).
- Export: `builds/win64/SlopInc.exe` boots and runs 600 frames with no errors.

---

# v5.7 Test Results (2026-12-01): five pathogen types

- New types Parasite and Prion (see AI_HANDOFF A1b14). Sweep is now 8 strategies x 40 = 320 campaigns.
- `tests/test_sim_smoke.gd`: ALL PASSED. `tests/run_balance_and_qa.gd`: 4/4 QA PASSED.
- Difficulty: Casual 100%, Normal 73.8% (65-75), Brutal 46.3% (35-50), Mega-Brutal 25.0% (15-25); 0 timeouts; 71/74 traits used.
- Per strategy: Bacteria stealth 40.0%, resonance 32.5%, Virus chaos 95.0%, controlled 85.0%, Fungus dormant 50.0%, fortress 62.5%, Parasite 60.0% (avg 617 days), Prion 87.5% (avg 652 days). Prion is the strongest bot line and both new types run long; candidates for the next tuning pass.

---

# v5.6 Test Results (2026-12-01)

- Slower deaths (lethality `(0.15/6)*(vir/100)^1.8`, overflow x0.20), 1600x800 spread grid, vehicles v2, 3D trait icons, pop-up effects.
- `cure_points_k`: casual 1.7, standard 3.5, tactical 3.75, apex 4.2.
- `tests/run_balance_and_qa.gd`: 4/4 QA PASSED (Test 1 victory day 527, 156/156; Test 2 Cure defeat day 123). Sweep: Casual 100%, Normal 69.2%, Brutal 46.7%, Mega-Brutal 16.7%; 0 timeouts.

---

# v5.5 Test Results (2026-12-01)

- Changes covered: real World Bank populations (world 8.12B), no natural recovery before the Cure, death curve 0.45 -> 0.30, overflow multiplier 0.45 -> 0.30, base transmission ~12% slower; `cure_points_k` standard 4.85, tactical (Brutal) 4.2 (casual 1.7, apex 4.6 unchanged). Higher `cure_points_k` = faster Cure.
- `tests/test_sim_smoke.gd`: ALL PASSED.
- `tests/run_balance_and_qa.gd`: 4/4 QA tests PASSED (Test 1 victory day 452, 156/156, Cure 28.1%; Test 2 Cure defeat day 112).
- 240-campaign sweep: Casual 100.0%, Normal 66.7% (65-75), Brutal 45.0% (35-50), Mega-Brutal 20.0% (15-25); 0 timeouts; 65/68 traits used.
- Per strategy: Bacteria stealth 52.5%, resonance 32.5%, Virus chaos 82.5%, controlled 77.5%, Fungus dormant 47.5%, fortress 65.0%.
- `tools/pause_probe.tscn`: vehicle clock +0.00 s per real second while paused, +1.01 s at 1x, +10.26 s at 10x.

---

# v5.3 Test Results (2026-12-01)

- Map: 156 regions (10 tiny/uninhabited countries removed, 23 small countries folded into 7 island/micro-state groups).
- `tests/test_sim_smoke.gd`: ALL PASSED (determinism + save/resume, stealth, Cure sweep, combo unlock, archetypes, awareness detection, sealed-border leakage, extinction rule).
- `tests/run_balance_and_qa.gd`: 4/4 QA tests PASSED (Test 1 victory on day 410, 156/156 reached, Cure 16.1%; Test 2 Cure defeat on day 113; corridor closing/reopening; bit-exact save/resume).
- 240-campaign sweep (all targets met): Casual 96.7% (target ~95%), Normal 67.5% (65-75%), Brutal 43.3% (35-50%), Mega-Brutal 23.3% (15-25%); 0 timeouts; 65/68 traits used.
- Per strategy: Bacteria stealth 60.0%, Bacteria resonance 52.5%, Virus chaos 75.0%, Virus controlled 72.5%, Fungus dormant 12.5%, Fungus fortress 85.0%. The bot's dormant-Fungus line is weak (35/40 losses to the Cure); Fungus played defensively is strong.
- Export: `builds/win64/CladeZero.exe` + `.pck` rebuilt; a 600-frame run at 1920x1080 logged no script or shader errors.
- Screenshots recaptured and inspected, including the new island group panel (`07f_island_group.png`) and the day-0 pin-point outbreak.

---

# v5.0 Test Results (2026-12-01)

- `tests/test_sim_smoke.gd`: ALL PASSED (determinism + save/resume, zero-symptom stealth, Cure sweep 23 days, combo unlock, archetypes, **awareness detection 7 days**, **sealed-border leakage day 8**, **extinction rule**).
- `tests/run_balance_and_qa.gd`: 4/4 QA tests PASSED (victory campaign won on day 498 at total extinction); 240-campaign sweep: Casual 93.3%, Normal 66.7%, Brutal 40.0%, Mega-Brutal 23.3%, 0 timeouts.
- Screenshots: all 16 recaptured from the v5 build and inspected (`tools/CaptureScreenshots.tscn`; DNA/Cure are still staged for UI coverage).
- Export: `builds/win64/CladeZero.exe` + `.pck` (Windows x64); `--main-pack` run at 1920x1080 shows no script or shader errors.

---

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
