# Clade Zero — Plague-Parity Audit & Implementation Plan

*Audit date: 2026-12-01 · Build audited: v4.0.0 (`da5e874`) · Audit only: no game code, data or exports were changed.*

**Sources read:** `docs/AI_HANDOFF.md`, `ARCHITECTURE.md`, `TEST_RESULTS.md`, `BACKLOG.md`; all `screenshots/*.png`; `src/sim/SimEngine.gd` (research, regions, corridors, collectibles, milestones, outcome); `data/balance.json`, `archetypes.json`, `evolution_tree.json`, `starting_modifiers.json`; `tools/CaptureScreenshots.gd`; targeted reads of `GameSession.gd`, `EvolutionScreen.gd`, `WorldMapView.gd`, `world_map.gdshader`.

**About "parity":** *Plague Inc: Evolved*'s internal formulas aren't public. Throughout this doc, "parity" means matching its **observable rules and feel**: what makes you win or lose, how the Cure race plays out, how DNA flows in, how the evolution web reveals itself, the difficulty pressure, and the screen structure. It doesn't mean cloning hidden numbers. All names, text, icons, art and audio stay original.

---

## 0. Three findings to read first

1. **The trait data still uses the reference game's trait names, word for word.** The screenshots don't show this. `evolution_tree.json` names nearly every node the way *Plague Inc* does: `Air 1/2`, `Water 1/2`, `Extreme Bioaerosol`, `Bird`, `Livestock`, `Rodent`, `Extreme Zoonosis`, `Insect`, `Blood`, `Extreme Hematophagy`, `Coughing`… `Total Organ Failure`, `Drug Resistance`, `Genetic Hardening`, `Genetic Reshuffle`, `Bacterial Resilience`, `Viral Instability`, `Spore Burst`, `Spore Eruption`, `Spore Hardening`. The same names reach players on the Disease tab (`05c`), the Abilities tab (`06b` shows "Cold Resistance 1", "Drug 1", "Harden 1", "Reshuffle 1"), mutation news, and the symptom-combo names in `SimEngine.SYMPTOM_COMBOS`. Code comments also say "Authentic Plague Inc". This goes against your "original names and text" rule, and it's the cheapest high-risk item to fix.
2. **Several "live" screenshots are staged, and four are stale.** `CaptureScreenshots.gd` injects `mp = 260` twice, forces `research_progress = 100` / `research_deployed = true`, and calls `_conclude("victory", …)` directly. That's why `11_campaign_result_playback.png` shows **"VICTORY" with Final Cure 100% and only 54% dead**, an outcome the real rules can't produce. Separately, `05_evolution_transmission.png`, `06_evolution_symptoms.png`, `07_global_wave_inspector.png` and `10_response_map_mode.png` (timestamped 18:16–18:41) come from an **older build** (they show retired names like "Aerosol Suspension I" and "Dermal Flush"). The capture script no longer regenerates them. Visual QA based on these images has been overstating how things actually look.
3. **The sim lets a symptomatic plague infect 4.67B people (62.8%) by Day ~117 with Cure 0% and "Undetected"** (`04b`, `05c`, with Coughing + Rash evolved). Two symptoms against two-thirds of the planet should be detected almost immediately. Detection uses `notice_score = (sal + vir·0.85) · (0.45 + affected·2.8 + reached·2.2) + collapse·110`. With Severity ≈ 2.3, that stays under the Normal threshold of 10 no matter how many people are infected. This, plus the starved DNA economy and the 82%-dead victory rule, explains most of the "too easy / feels off" results.

---

## 1. What does NOT match *Plague Inc: Evolved*

Ranked by how much each item hurts gameplay. **P0** = breaks the core loop or rules, **P1** = noticeably wrong feel, **P2** = polish.

### 1A. Win / lose rules
| # | Pri | Current behavior (file) | Target behavior |
|---|---|---|---|
| 1 | P0 | Victory when ≥82% of the population is dead **and** ≥96% affected (`balance.json`, `_evaluate_outcome`). Up to 18% of humanity can survive and you still win. | **Win only at total extinction**: every living human dead (healthy + infected = 0, allowing a 0.5-person rounding floor). Survivors in sealed holdouts mean the game continues. |
| 2 | P0 | Losing the race to the Cure works (all active cleared after deployment), but **healthy survivors with no infected left** isn't a distinct loss. If infected = 0 before the Cure, the game reports "burnout". | Keep two loss states and label them clearly: **Cure deployed and every infected person cured**, and **plague died out** (no infected left, healthy humans remain). Both should show plain-language advice on the result screen. |
| 3 | P1 | A 2,200-day safety timeout counts as a defeat. | Fine as a guard, but it should never trigger in normal play. Add a bot assertion that no sweep campaign hits it. |
| 4 | P1 | Score = flat 22,000 + speed + (100 − Cure)·260. | Score from **days to win, Cure % left, and difficulty**, with star ratings tuned per difficulty, so a narrow Brutal win can't outscore a clean Normal one by accident. |

### 1B. Cure, detection & government response
| # | Pri | Current | Target |
|---|---|---|---|
| 5 | P0 | **Detection bug** (see §0.3). Symptoms are scaled by a bounded multiplier, so a huge infected base with low Severity is never noticed. | Detection is an **awareness meter** that accumulates per country: `Δawareness ∝ Severity × f(infected in country) + deaths term`, where `f` is log-scaled so large populations notice even mild symptoms. Discovery happens when global awareness crosses the difficulty threshold. A truly 0-Severity, 0-Lethality plague can stay hidden (that's a real strategy), but **the first visible symptom on a large infected base should trigger discovery within days, not never**. |
| 6 | P0 | **No Cure requirement.** Progress is `0.58 × urgency × capacity × diff`, clamped. The Cure gets no harder as the plague grows more complex. | **Cure requirement scales with plague complexity**: `requirement = base(difficulty) × (1 + Σ trait complexity)`, so every evolved trait (symptoms especially) makes the Cure harder. **Daily research = Σ per-country funding × alive fraction × priority × (0 if collapsed / in anarchy)**. Priority rises with Severity, Lethality, deaths and countries infected. This gives the core tension: lethal plagues get noticed and funded harder, but complex plagues are harder to cure. |
| 7 | P0 | Cure jumps from 46% to 100% in 6 days in `09`. That's forced by the capture script, but the sim also has no visible "Days to Cure" estimate, so the player can't plan the endgame. | A projected **"Cure in ~N days"** on the HUD and Cure screen, from the rolling 7-day research rate against the remaining requirement. |
| 8 | P1 | Countries in anarchy still keep 22% research output (`anarchy_mult`). Countries at ≤8% alive stop. | Collapse should **cut funding steeply and contagiously**. Major research nations dying off is the player's main lever against the Cure. |
| 9 | P1 | Governments only shut borders **after discovery**. Before discovery, response is capped at 0.18. | Correct in spirit. But **islands and high-response nations (Greenland/Madagascar/NZ/Iceland-type) should close ports proactively** after discovery on Normal+, and on Brutal+ even on heavy rumors. That's the classic "Madagascar closed" pressure, and it's currently weak. |
| 10 | P1 | Seven government stages exist (`govt_stage`) but are derived from corridor state. They have **no mechanical effect** on spread beyond `response_level`. | Each stage should do something a player can see. Hygiene drives and quarantines cut local infectivity, closures stop transit, and martial-law / collapse stages reduce Cure funding. Show the active measures in the Country Inspector. |
| 11 | P1 | Cure deployment sweeps with a "mass-vax floor" (≥0.3–0.56% of population per tick), so cure removes infected regardless of infrastructure. | After the Cure deploys, **delivery should be paced by surviving infrastructure**. A collapsed nation gets cured slowly or not at all, so a heavily lethal player can still win the race after the Cure deploys. That's a core endgame comeback in the reference game. |
| 12 | P2 | Blue "disruptor" bubbles subtract a flat 2.4% Cure. | Keep, but tie them to **research hubs**: they spawn from top contributors, and popping one is the player's way of slowing research. Also show them on the Cure screen. |

### 1C. Transmission & spread
| # | Pri | Current | Target |
|---|---|---|---|
| 13 | P0 | **Landlocked holdouts never get infected.** Land spread to a closed border needs `rng.chance(bypass)`, and base `corridor_bypass` is 0. Land jumps only fire for *first* exposure. Chad, Zambia, Nepal and others stay grey on Day 173 while every neighbor is dying. | Closed land borders **leak** at a small rate proportional to neighbor saturation × land affinity (much less than open, but never zero). Livestock/Bird/Insect-equivalent traits raise the leak. Re-seeding after a local burnout is allowed. |
| 14 | P1 | Severity barely affects spread. It mainly drives detection plus a small DNA bonus. Infectivity comes from symptoms and transmissions alike. | Keep the three player-facing axes distinct: **Infectivity** (transmissions plus some symptoms), **Severity** (visibility, DNA bonus, more medical attention), **Lethality** (deaths, Cure priority). Severity should give a modest boost to spread in poor and dense nations. |
| 15 | P1 | Climate and wealth resistance exist (`clim_fit`, `infra_resist`), but the "wealthy, cold countries are hard" pressure is soft. | Rich and cold nations should visibly stall without the matching resistance traits. That's how the reference game forces build choices. Tune against the bot sweep. |
| 16 | P2 | Sea/air routes are per-country link lists. Ships and planes only fire for first exposure (plus 2% re-seed). | Fine, but add re-seeding into partly infected countries at low weight. Then closing an airport matters even after first contact. |

### 1D. DNA economy (Mutagen)
| # | Pri | Current | Target |
|---|---|---|---|
| 17 | P0 | **DNA comes in a trickle.** It's mostly one-shot milestone tiers (12 infection tiers, 10 death tiers, 4 reach tiers), "surge" bubbles every ~19 days at 58% odds (3–5 DNA), and "bloom" bubbles on new countries (always for the first 8, then 8–32% odds). Because the capture script injects 520 DNA, the screenshots hide how starved real play is. | A steady flow like the reference game. **Red bubbles on each newly infected country** (always, with a short life). **Orange DNA bubbles** spawning in proportion to new infections and deaths in a rolling window. **Blue Cure bubbles** from research hubs. Plus **passive DNA** for population thresholds per country (first infected, 25%, 50%, all infected, first death, all dead). Target ~150–250 DNA earned across a 300-day Normal campaign. Calibrate against node costs (§1E). |
| 18 | P1 | The **"POP ALL" button** gathers every bubble at once (`collect_all_bubbles`), and the bots use it every 45 ticks. | Clicking bubbles is the core attention loop. Remove "Pop All" from normal play. Offer **auto-collect only as an accessibility option that halves the reward** (or only at Casual), and make the bots click single bubbles with a realistic delay. |
| 19 | P1 | Bubble cap = 4 at once. | Raise it, and expire bubbles faster (~6–8 days at 1×). Missing bubbles should be the player's cost of not paying attention. |
| 20 | P2 | Evolution cost escalation: `base + owned_in_category × escalation × 4`. | Keep the per-category escalation. Add **devolve-cost escalation** (each devolve costs more) and make devolving the **only** refund path for non-Bacteria types. |

### 1E. Evolution web & screens
| # | Pri | Current | Target |
|---|---|---|---|
| 21 | P0 | **Trait names, descriptions and combo names copy the reference game** (§0.1). | A full original naming pass: new names, short labels, descriptions, combo names, news lines. Medical words that are ordinary vocabulary (e.g. "fever") can stay as **effect descriptions** but not as a mirrored node list. Rename internal ids too (`sy_pulm_oedema` → original), with save migration. |
| 22 | P0 | **Free-floating graph, not a hex web.** Nodes sit at arbitrary `pos`, and prereqs are drawn as curves. Early Symptoms (`05_evolution_symptoms_early`) leaves six roots floating in empty space. | A **fixed honeycomb** (axial hex coordinates per tab). **Adjacency = unlock**: evolving a cell reveals its neighbors. Locked cells show as faint ghost outlines, so the whole web shape is visible from turn 1 while details stay hidden. Same rule on all three tabs. |
| 23 | P1 | The tree has 68 nodes: 17 transmission, 31 symptoms, 20 abilities. Abilities are linear 1→2 pairs with no hex structure (`06b`). | Fill out the abilities web (cold/heat/drug/Cure-resistance/hardening clusters joined at their edges), plus type-specific cells that slot into the same grid. |
| 24 | P1 | The Disease tab (`05c`) is mostly bullet lists, and the bars overflow (Infectivity shows `105` on an unnormalized bar). | A **Disease screen**: specimen, three normalized headline bars (Infectivity / Severity / Lethality), a resistance and climate panel in plain words, an active-traits icon strip, and a mini global graph. |
| 25 | P1 | **No dedicated Cure screen.** Cure info is split between the HUD and "Cure Lab Leaders" on World Telemetry. The leader bars are scaled wrong: 2.3% renders as a full bar (`08`). | A **Cure screen**: Cure %, requirement, rate, days-to-Cure, global priority, top-funding countries (bars scaled to the 100% share), and a list of government actions taken. |
| 26 | P1 | World Telemetry has a redundant "ALERT 100%" column, and Cured vs Cure % lines are the same cyan. | World screen columns: Status (Healthy / Infected / Collapsed / Anarchy / Researching / Sealed), infected, dead, healthy. Plus distinct line colors and filters (continent, closed, untouched). |
| 27 | P2 | The Disease button shows a "19 NEW" badge, meaning affordable traits. That's ambiguous. | Say **"19 affordable"**, or show a pulsing pip only for newly revealed cells. |
| 28 | P2 | The devolve preview shows a red `-5.5` that reads like an error. | Label it **"If devolved: −5.5 Infectivity"**. |

### 1F. Plague types, genes & difficulty
| # | Pri | Current | Target |
|---|---|---|---|
| 29 | P1 | **3 plague types** (Bacteria/Virus/Fungus), each with an *active* ability (Resonance Surge / Drift Harvest / Spore Volley) that the reference types don't have. | Type identities should match the reference: **Bacteria** = tough generalist with innate environmental resilience. **Virus** = fast random symptom mutation that the player must manage (devolve), and gets harder to cure as it mutates. **Fungus** = weak long-range spread that relies on burst abilities to seed far countries. Our active abilities can stay as the "beyond" layer if balanced, but each type must play correctly without them. |
| 30 | P1 | Additional types are missing. | Original equivalents of the expansion types, in order of design value: **parasite-like** (very low visibility, cure-hard), **prion-like** (slow onset, neural traits, hard to detect), **engineered nano-like** (detected at start, Cure starts immediately, kill-switch pressure), **bio-weapon-like** (lethality you must hold back). Original names and mechanic twists. |
| 31 | P1 | **3 gene slots** (Catalyst / Vector / Adaptation, 4 options each, unlocked by wins). | **5 slots** covering the same design space: DNA-gain, travel, evolution-cost, mutation, environment. Original names, unlocked by winning with each type at each difficulty. |
| 32 | P0 | **Difficulty is far too easy.** Bot win rates: Casual 100%, Normal 92.4%, Brutal 68.8%. Both Virus strategies win 100%. Mega-Brutal isn't swept at all. | Targets for a **competent heuristic bot** (not a perfect one): Casual ≈95%, Normal ≈65–75%, Brutal ≈35–50%, Mega-Brutal ≈15–25%. Each type should have ≥2 viable strategies in the 50–80% band on Normal. The fixes to rules 1/5/6/13/17/18 do most of this; numeric tuning finishes it. |
| 33 | P1 | The bot sweep collects bubbles in bulk, ignores Mega-Brutal, and doesn't exercise devolve against Virus drift. | Upgrade the bot: single bubble clicks with delay, devolve unwanted mutations, a stealth-then-lethality strategy and a fast-lethal strategy. Sweep all 4 difficulties. |

### 1G. Visual / map bugs (confirmed in current screenshots)
| # | Pri | Issue | Fix direction |
|---|---|---|---|
| 34 | P1 | **Dead vs infected contrast**: dead = dark garnet/maroon (`c_garnet 0.19,0.009,0.028`), too close to infected crimson (`07`, `07b`). | Dead becomes a desaturated near-black charcoal with no red channel bias. Infected stays vivid red. Healthy keeps the map's natural tone. |
| 35 | P1 | **Selected country washes to flat mauve** (France in `07b`). | Selection = crisp animated outline plus a subtle lift, with no interior fill. |
| 36 | P1 | **Off-screen bubble**: a bubble is half cut off at the left edge in `07` and `09`. `_draw_collectibles` uses raw `uv_to_screen` with no wrap or clamp. | Wrap the U coordinate to the visible copy, and clamp to safe margins (with an edge arrow if outside the view). |
| 37 | P1 | **Alaska / NW Canada straight-edge artifact** in `07`/`09` (sharp rectangle near x≈0–40px). | Check antimeridian wrap in `_build_country_rank` and the shader's 4-tap sample at `x = 0/399`. Sample with wrapped U. |
| 38 | P2 | Closed-port `×` markers on almost every labelled country at world zoom (`07`). | Show them only at zoom ≥ country level, or only for countries where the status just changed. |
| 39 | P2 | Cure planes draw as disconnected dashes (`09`). | Continuous animated arcs with a fading trail. |
| 40 | P2 | Fully infected countries flatten to uniform red. | Keep interior texture and dot contrast at saturation, and modulate by live/dead ratio. |
| 41 | P2 | Main-menu Resume card clips "Cure 46%" at the right edge (`01`). | Ellipsize or wrap the line. |
| 42 | P2 | Country Inspector response bar stays blue at ANARCHY (`07b`). | Color the bar by stage. Crimson for anarchy. |

---

## 2. What would make Clade Zero MORE enticing than *Plague Inc*

Each item builds on something we already have that the reference game doesn't: **182 real countries, a live 400×200 cellular spread grid, and a modern PC presentation**. Each also has to stay **out of the way of the core loop** (evolve → click bubbles → race the Cure).

**Tier 1: high appeal, low clutter (do these after parity)**
1. **Geopolitical blocs.** Real-world-inspired regional alliances (original names) pool research, coordinate border closures, and share an alert level. Collapsing a bloc's anchor nation splits the bloc. This adds strategic targeting ("hit the research core") with no extra buttons. It all shows on the Cure and World screens.
2. **"Why isn't X infected?" explainer.** Hovering a grey country shows the actual blockers in plain language ("Ports sealed Day 88 · Cold climate −60% · No land neighbors infected"). This turns frustration into a plan. It falls straight out of the sim factors.
3. **Live outbreak frontiers you can read.** The cellular grid already shows real spread fronts. Add a **frontier speed overlay** (arrows or heat showing where the front is advancing fastest) as a map mode. It uses data only we have.
4. **Interactive world dilemmas** (already in the backlog). Every ~40–60 days, a 2-choice event: e.g., "a summit offers to share samples — sabotage (Cure −X, awareness +Y) or lie low". Each costs one click and gives meaningful risk/reward.
5. **Daily seeded challenge + local leaderboard.** The sim is already deterministic and save-exact. A daily seed with a fixed start country, type and genes, scored and shareable as a short code. Very cheap to build on the existing determinism.
6. **Full campaign replay with scrubbing and map modes.** The result screen already has playback. Add scrubbing, per-country timelines, and "key moment" markers (discovery, first anarchy, Cure 50%). Makes it great for sharing and for learning.

**Tier 2: depth for veterans**
7. **Hub-targeted Cure bubbles.** Cure (blue) bubbles appear at actual research hubs. Popping one costs attention but rolls back that hub's output, which turns the Cure race into active play.
8. **Per-country cultural/health traits** from real data (healthcare spending, urbanization, age structure, climate zones), used visibly in the inspector. 182 countries become 182 distinct puzzles.
9. **Mutation choice moments** (Virus-equivalent type): when a random mutation fires, choose 1 of 2 offered cells (each with a downside) instead of always getting a random one. It adds agency where the reference game is purely random.
10. **Scenario editor / mod loader** (already in the backlog), exposing the existing JSON data. Gives the game long-tail lifespan.

**Tier 3: presentation**
11. **Adaptive music** that crossfades with Cure % and stage (already in the backlog).
12. **Photo mode** (hide UI, slow time, free camera) for the cellular map. It's our best-looking asset.
13. **Achievements** tied to clever play (win without closing any airport, win with ≤3 symptoms, …).

**Deliberately not recommended:** real-time multiplayer, base building, unit control. Each of these would break the single-focus loop.

---

## 3. Ordered implementation plan

Each phase ends with the full verification gate: `test_sim_smoke.gd`, `run_balance_and_qa.gd` (sweep), **honest** screenshot capture plus visual inspection of every changed screen, then Windows x64 `.exe` + `.pck` export, verified via `--main-pack` at 720p/1080p/1440p.

### Phase 0 — Honest tooling (small, unblocks everything)
- Split `CaptureScreenshots.gd` into **`organic` captures** (a real seeded campaign plus a bot that clicks bubbles, with no injected DNA or forced Cure/victory) and clearly labelled `staged_*` captures for UI-only shots.
- Regenerate or delete the 4 stale images (`05_evolution_transmission`, `06_evolution_symptoms`, `07_global_wave_inspector`, `10_response_map_mode`).
- Add **Mega-Brutal** to the sweep. Add bot single-click bubble collection and Virus devolve handling.
- **Accept when:** every screenshot comes from the current build, and the sweep reports all 4 difficulties.

### Phase 1 — Originality pass (P0, cheap, legal hygiene)
- New original names, short labels and descriptions for all 68 nodes, the 6 symptom combos, archetype codenames where needed, and news templates. Rename internal ids (with save-version bump and id migration table). Remove "Plague Inc" from code comments and player-facing text.
- **Accept when:** grepping the repo for the reference game's trait-name list returns nothing in `data/`, `src/` or `UI`, and old saves load.

### Phase 2 — Core rules (P0 sim correctness)
1. Victory = total extinction. Two distinct loss states. Rework the score.
2. Awareness-meter detection (§1B-5).
3. Cure requirement + per-country funding + priority + days-to-Cure projection (§1B-6/7/8). Infrastructure-paced Cure delivery (§1B-11).
4. Land-border leakage plus partial re-seeding (§1C-13/16).
5. DNA economy: red bubbles on new countries, orange bubbles by infection/death rate, blue bubbles at hubs, per-country passive DNA thresholds, faster expiry, higher cap. "Pop All" becomes a half-reward accessibility option (§1D).
- **Accept when:** new smoke tests pass. (a) A 1-symptom plague with ≥5% world infected is discovered within ≤10 days on Normal. (b) A 0/0 plague stays hidden but can't win. (c) Every surrounded landlocked country is infected by the time its neighbors are ≥90% saturated. (d) Victory never fires with any human alive. (e) Organic DNA earned on Normal is 150–250 over the campaign.

### Phase 3 — Balance pass (P0 difficulty)
- Tune difficulty multipliers, detection thresholds, proactive island closures (§1B-9), government-stage effects (§1B-10), climate/wealth resistance (§1C-15) and type identities (§1F-29) against the upgraded sweep.
- **Accept when:** win rates sit inside the §1F-32 bands, every type has ≥2 strategies at 50–80% on Normal, the average first international arrival is ~Day 20–40 (vs 62.6 now), and the timeout never triggers.

### Phase 4 — Screens (P1)
- Hex-grid evolution web with adjacency unlock and ghost outlines on all 3 tabs, plus distinct icons for all nodes (`generate_node_icons.py`).
- Disease screen redesign. New dedicated **Cure screen**. World screen columns, status and filters. Fix the HUD badge and devolve-preview wording.
- **Accept when:** a screenshot of every tab and screen has been inspected, nothing overflows at 1280×720, and bars are normalized.

### Phase 5 — Map visual bugs (P1/P2)
- Dead-colour contrast, outline-only selection, bubble wrap/clamp, antimeridian fix, `×` LOD, Cure arcs, saturation texture, Resume card, inspector bar colour. Profile `refresh_gpu_state()` at 10× speed late-game.
- **Accept when:** before/after screenshots of `07`/`07b`/`09` show each fix, and 10× speed late-game holds ≥60 FPS at 1080p.

### Phase 6 — Content expansion (P1)
- 5 gene slots (rebuild the 12 modifiers into the 5-slot structure and add new ones). The first two new plague types (parasite-like, prion-like), then the engineered and bio-weapon-like types. Unlock progression by type × difficulty wins.

### Phase 7 — Beyond the reference game (§2, in tier order)
- Blocs → "why not infected" explainer → frontier overlay → dilemmas → daily seed → replay scrubbing → then Tier 2/3 items as appetite allows.

**Suggested first session after your go-ahead:** Phases 0 + 1 + 2 together. Phases 0 and 1 are small, and they make the Phase 2 verification trustworthy. Phase 3 should follow straight away, because Phase 2 will deliberately make the game much harder before tuning.

---

### Decisions I made without you (please confirm or override)
- I put the **originality rename** ahead of the rule fixes. It's cheap and it's an IP risk. It also means changing internal ids with a save migration.
- I'd recommend making **"Pop All" a half-reward accessibility option** rather than removing it outright.
- I'd **keep the three active abilities** as our "beyond" layer, but rebalance them so each type plays correctly without them.
- Win-rate target bands (§1F-32) are my proposal, measured with a competent heuristic bot.
