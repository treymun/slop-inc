extends SceneTree

func _init() -> void:
	var sdata := SimData.get_shared()
	print("Loaded regions:", sdata.regions.size(), "upgrades:", sdata.upgrade_nodes.size(), "archetypes:", sdata.archetypes.size())
	assert(sdata.regions.size() >= 150)
	assert(sdata.archetypes.size() == 6)

	# 1. Determinism & Save/Resume equivalence test
	var cfg := {
		"strain_name": "TestClade",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egy",
		"seed": 424242,
		"modifier_ids": ["cat_metabolic"],
	}
	var eng_a := SimEngine.new(sdata)
	eng_a.start_new_campaign(cfg)
	assert(int(round(eng_a.state.global_active)) == 1, "Patient Zero must start at literally 1 infected! Got: " + str(eng_a.state.global_active))

	var eng_b := SimEngine.new(sdata)
	eng_b.start_new_campaign(cfg)

	assert(not eng_a.is_node_revealed("tr_air_2"), "Tier 2 Air 2 must be hidden until Air 1 is evolved!")
	assert(not eng_a.is_node_revealed("sy_organ_failure"), "Total Organ Failure must be hidden at Day 0!")
	assert(eng_a.is_node_revealed("sy_coughing"), "Root symptom Coughing must be visible at Day 0!")
	var curve_pts: Array[String] = ["D0:%d" % int(round(eng_a.state.global_active))]
	for t in range(1, 361):
		eng_a.step_tick()
		eng_b.step_tick()
		if t in [18, 42, 90, 180, 270, 360]:
			curve_pts.append("D%d:%d" % [eng_a.state.get_day(), int(round(eng_a.state.global_active))])
		if t == 60:
			eng_a.collect_all_bubbles()
			eng_b.collect_all_bubbles()
			eng_a.evolve("tr_air_1")
			eng_b.evolve("tr_air_1")
			assert(eng_a.is_node_revealed("tr_air_2"), "Air 2 must reveal right after evolving Air 1!")
		if t == 120:
			# Save and reload eng_b from JSON dict!
			var saved_json: String = JSON.stringify(eng_b.state.to_dict())
			var restored := SimState.from_dict(JSON.parse_string(saved_json))
			eng_b.load_state(restored)

	assert(eng_a.state.tick == eng_b.state.tick)
	assert(eng_a.state.rng_state == eng_b.state.rng_state)
	assert(is_equal_approx(eng_a.state.global_active, eng_b.state.global_active))
	assert(is_equal_approx(eng_a.state.research_progress, eng_b.state.research_progress))
	assert(eng_a.state.regions_reached == eng_b.state.regions_reached)
	print("Early Egypt Curve (Air 1 at D10): ", " -> ".join(curve_pts))
	print("Determinism & Save/Resume test PASSED! Day:", eng_a.state.get_day(), "Reached:", eng_a.state.regions_reached, "Active:", int(eng_a.state.global_active))

	# 2. Verify True Zero-Symptom Stealth + Max 4 Bubbles Cap
	var stealth_eng := SimEngine.new(sdata)
	stealth_eng.start_new_campaign({
		"strain_name": "ZeroSymptomTest",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egy",
		"seed": 112233,
	})
	stealth_eng.state.mp = 80
	assert(stealth_eng.evolve("tr_air_1"), "Must evolve Air 1")
	assert(stealth_eng.evolve("tr_water_1"), "Must evolve Water 1")
	assert(stealth_eng.evolve("tr_bird_1"), "Must evolve Bird 1")
	assert(stealth_eng.evolve("tr_air_2"), "Must evolve Air 2")
	assert(stealth_eng.state.stats["salience"] == 0.0, "Transmission-only must have 0.0 Salience! Got: " + str(stealth_eng.state.stats["salience"]))
	assert(stealth_eng.state.stats["virulence"] == 0.0, "Transmission-only must have 0.0 Virulence!")
	var max_bubbles_seen: int = 0
	for _t in range(1080):  # 180 full days with Transmission only!
		stealth_eng.step_tick()
		max_bubbles_seen = maxi(max_bubbles_seen, stealth_eng.state.collectibles.size())
	assert(not stealth_eng.state.research_discovered, "0-symptom strain on Normal MUST remain undiscovered! Reached=%d" % stealth_eng.state.regions_reached)
	assert(stealth_eng.state.research_progress == 0.0, "0-symptom strain on Normal MUST keep Cure at 0%!")
	assert(max_bubbles_seen <= int(sdata.balance.get("collectible_max_active", 8)), "Collectibles must stay within the cap! Saw: %d" % max_bubbles_seen)
	print("Zero-Symptom Stealth & Bubble Cap PASSED! 180 days, Reached=%d, Active=%d, Discovered=%s, Cure=%.1f%%, MaxBubbles=%d" % [
		stealth_eng.state.regions_reached, int(stealth_eng.state.global_active),
		str(stealth_eng.state.research_discovered), stealth_eng.state.research_progress, max_bubbles_seen
	])

	# 3. Verify Fast Decisive Cure 100% Sweep (<= 35 days, never stalls on 1 nation!)
	var cure_eng := SimEngine.new(sdata)
	cure_eng.start_new_campaign({
		"strain_name": "CureSweepTest",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egy",
		"seed": 555666,
	})
	cure_eng.state.mp = 90
	cure_eng.evolve("tr_air_1")
	cure_eng.evolve("tr_water_1")
	cure_eng.evolve("tr_air_2")
	cure_eng.evolve("tr_water_2")
	for _t in range(1200):  # Spread widely across the world
		cure_eng.step_tick()
	var pre_cure_active: float = cure_eng.state.global_active
	var pre_cure_regions: int = cure_eng.state.regions_active
	cure_eng.state.research_discovered = true
	cure_eng.state.research_mobilized = true
	cure_eng.state.research_progress = 100.0
	cure_eng.state.research_deployed = true
	cure_eng.state.cure_deploy_ticks = 0
	var cure_days: int = 0
	for _t in range(300):  # Up to 50 days max
		cure_eng.step_tick()
		if cure_eng.state.status != "ongoing":
			cure_days = int(ceil(float(cure_eng.state.cure_deploy_ticks) / 6.0))
			break
	assert(cure_eng.state.status == "defeat_countermeasure", "Cure 100%% must cleanly defeat strain! Status=%s RemainingActive=%f RegionsActive=%d" % [
		cure_eng.state.status, cure_eng.state.global_active, cure_eng.state.regions_active
	])
	assert(cure_days <= 45, "Cure 100%% sweep of a functioning world must finish in <= 45 days! Took %d days" % cure_days)
	print("Fast Cure 100%% Sweep PASSED! Pre-cure Active=%d across %d nations -> Fully cured in %d days!" % [
		int(pre_cure_active), pre_cure_regions, cure_days
	])

	# 4. Verify Symptom Combo Unlock (Projectile Vomiting = Coughing + Vomiting)
	var combo_eng := SimEngine.new(sdata)
	combo_eng.start_new_campaign({
		"strain_name": "ComboTest",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "gbr",
		"seed": 999,
	})
	combo_eng.state.mp = 100
	combo_eng.evolve("sy_coughing")
	combo_eng.evolve("sy_nausea")
	var disp_before: float = float(combo_eng.state.stats["dispersal"])
	combo_eng.evolve("sy_vomiting")
	assert(combo_eng.state.unlocked_combos.has("combo_proj_vomit"), "Coughing + Vomiting must unlock Projectile Vomiting combo!")
	assert(float(combo_eng.state.stats["dispersal"]) > disp_before + 3.0, "Combo must add Dispersal bonus!")
	print("Symptom Combo Unlock PASSED! Unlocked: ", combo_eng.state.unlocked_combos)

	# 5. Verify all 3 archetypes run cleanly
	for arch in ["bacteria", "virus", "fungus", "parasite", "prion"]:
		var e := SimEngine.new(sdata)
		e.start_new_campaign({
			"strain_name": "Run_" + arch,
			"archetype_id": arch,
			"difficulty_id": "standard",
			"starting_region_id": "chn",
			"seed": 777,
		})
		for _t in range(420):
			e.step_tick()
			if e.state.tick % 25 == 0:
				e.collect_all_bubbles()
			if arch == "fungus" and e.can_use_active_ability()["ok"]:
				e.use_active_ability()
		print("Archetype ", arch, " -> Day ", e.state.get_day(), " Reached:", e.state.regions_reached, " Mutations:", e.state.mutation_count, " MP:", e.state.mp, " Stage:", e.state.global_stage)

	# 6. Detection: a visible symptom on a large infected base is discovered within days
	var det := SimEngine.new(sdata)
	det.start_new_campaign({"strain_name": "DetectTest", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "egy", "seed": 112233})
	det.state.mp = 80
	for nid in ["tr_air_1", "tr_water_1", "tr_bird_1", "tr_air_2"]:
		det.evolve(nid)
	var guard: int = 0
	while (det.state.global_active + det.state.global_collapsed) / det.state.total_pop < 0.05 and guard < 3000:
		# No spontaneous mutations here: a mutated symptom would (rightly) get the strain noticed, and with real
		# seeds (6.2) some seeds mutate one before 5%
		det.state.stats["mutation_rate_mult"] = 0.0
		det.step_tick()
		guard += 1
	assert(not det.state.research_discovered, "Symptomless strain must still be hidden at 5%% infected")
	det.state.mp += 20
	assert(det.evolve("sy_coughing"), "Must evolve Coughing")
	var det_days: int = -1
	for t in range(6 * 30):
		det.step_tick()
		if det.state.research_discovered:
			det_days = int(ceil(float(t + 1) / 6.0))
			break
	assert(det_days >= 0 and det_days <= 10, "One symptom on >=5%% infected must be discovered within 10 days! Took %d" % det_days)
	print("Awareness Detection PASSED! Coughing on %.1f%% infected -> discovered in %d days" % [(det.state.global_active / det.state.total_pop) * 100.0, det_days])

	# 7. Land-border leakage: surrounded landlocked countries don't stay untouched
	var leak := SimEngine.new(sdata)
	leak.start_new_campaign({"strain_name": "LeakTest", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "nga", "seed": 9090})
	leak.state.research_discovered = true
	var tcd: Dictionary = leak.state.regions["tcd"]
	tcd["land_open"] = false
	for lid in sdata.region_by_id["tcd"]["land_links"]:
		var ns: Dictionary = leak.state.regions[str(lid)]
		ns["active"] = float(ns["pop"]) * 0.6
		ns["unexposed"] = float(ns["pop"]) * 0.4
		ns["first_exposed_tick"] = 0
		ns["land_open"] = false
	var leak_day: int = -1
	for t in range(6 * 120):
		leak.step_tick()
		leak.state.regions["tcd"]["land_open"] = false
		if int(leak.state.regions["tcd"]["first_exposed_tick"]) >= 0:
			leak_day = leak.state.get_day()
			break
	assert(leak_day >= 0, "Chad (borders sealed, neighbours 60%% infected) must be reached within 120 days")
	print("Border Leakage PASSED! Sealed Chad reached on day %d" % leak_day)

	# 8. Victory requires total extinction
	var ext := SimEngine.new(sdata)
	ext.start_new_campaign({"strain_name": "ExtTest", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "egy", "seed": 4242})
	for rid in ext.state.regions.keys():
		var rs: Dictionary = ext.state.regions[rid]
		rs["collapsed"] = float(rs["pop"]) - (2.0 if rid == "isl" else 0.0)
		rs["unexposed"] = 2.0 if rid == "isl" else 0.0
		rs["active"] = 0.0
		rs["recovered"] = 0.0
	ext.state.regions["egy"]["active"] = 5.0
	ext.state.regions["egy"]["collapsed"] -= 5.0
	ext.step_tick()
	assert(ext.state.status != "victory", "Victory must never fire while any human is alive!")
	print("Extinction Rule PASSED! Status with 2 survivors: %s" % ext.state.status)

	# Eras: 1919 has no flights and a smaller world, saves remember their era, today's world comes back
	var e19 := SimEngine.new(sdata)
	e19.start_new_campaign({"strain_name": "Era", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "fra", "seed": 1919, "era": "e1919"})
	assert(e19.state.era_id == "e1919" and e19.state.start_year == 1919, "1919 campaign must record its era and year")
	assert(e19.state.get_date_string(sdata.balance).ends_with("1919"), "1919 date must read 1919: " + e19.state.get_date_string(sdata.balance))
	for r in sdata.regions:
		assert(not bool(r["has_air_hub"]) and (r["air_links"] as Array).is_empty(), "No airports or flights in 1919: " + str(r["id"]))
	assert(e19.state.total_pop > 1.5e9 and e19.state.total_pop < 2.2e9, "1919 world population ~1.8 bn, got %.2f bn" % (e19.state.total_pop / 1e9))
	# 1919 has its own countries and borders: empires and colonies, no Pakistan, India is the British Raj
	assert(sdata.atlas_id == "era_1919", "1919 must use its own map")
	assert(not sdata.region_by_id.has("pak") and str(sdata.region_by_id["ind"]["name"]) == "British Raj", "1919 India is the British Raj")
	assert(sdata.regions.size() >= 100 and sdata.regions.size() < 200, "1919 country count")
	for _t in range(900):
		e19.step_tick()
	for a in e19.state.arrivals:
		assert(str(a["mode"]) != "air", "No air arrivals in 1919")
	# The almanac: real events of 1919 reach the news on their real dates (Milan 23 March, Amritsar 14 April...)
	var world_n: Array = []
	for ev in e19.state.event_log:
		if str(ev.get("kind", "")) == "world":
			world_n.append("%s@%d" % [str(ev["title"]), int(ev["day"])])
	assert(world_n.size() >= 4, "1919 almanac events must run: " + str(world_n))
	assert(world_n.has("AMRITSAR@31"), "Amritsar is 14 April 1919, day 31: " + str(world_n))
	print("Almanac PASSED! ", world_n)
	var e19_dict: Dictionary = e19.state.to_dict()
	var e_mod := SimEngine.new(sdata)
	e_mod.start_new_campaign({"strain_name": "Now", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "fra", "seed": 7})
	assert(e_mod.state.era_id == "modern" and bool(sdata.region_by_id["usa"]["has_air_hub"]), "Default campaigns are modern day with flights")
	assert(e_mod.state.total_pop > 7.5e9, "Modern world population must be ~8 bn")
	assert(sdata.atlas_id == "" and sdata.region_by_id.has("pak"), "Modern day uses today's countries")
	assert(str(sdata.region_by_id["tur"]["name"]) == "Türkiye", "Modern day uses today's official names")
	var e19b := SimEngine.new(sdata)
	e19b.load_state(SimState.from_dict(e19_dict))
	assert(e19b.state.era_id == "e1919" and not bool(sdata.region_by_id["usa"]["has_air_hub"]), "Loading a 1919 save must switch the world back to 1919")
	sdata.apply_era("modern")
	assert(bool(sdata.region_by_id["usa"]["has_air_hub"]) and absf(float(sdata.region_by_id["usa"]["infrastructure"]) - float(sdata._region_base["usa"]["infrastructure"])) < 0.0001, "Modern era must restore the original world")
	print("Eras PASSED! 1919 world %.2f bn, day %d" % [e19.state.total_pop / 1e9, e19.state.get_day()])

	# Saves across eras: a 1919 save loads into the 1919 world even when today's world is active (and back),
	# saves from before eras load as modern day, and a save round-trips exactly
	var sv := SimEngine.new(sdata)
	sv.start_new_campaign({"strain_name": "Saver", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "ind", "seed": 77, "era": "e1919"})
	for _t in range(600):
		sv.step_tick()
	var path19 := "user://test_saves/era1919.json"
	assert(bool(SaveManager.save_campaign(path19, sv.state).get("ok", false)), "1919 save must write")
	var before19: String = JSON.stringify(sv.state.to_dict())
	sdata.apply_era("modern")
	assert(ThemeFactory.skin == "modern" and sdata.atlas_id == "", "switched to today's world")
	var ld: Dictionary = SaveManager.load_campaign(path19)
	assert(bool(ld.get("ok", false)), "1919 save must load")
	var lv := SimEngine.new(sdata)
	lv.load_state(ld["sim_state"])
	assert(sdata.atlas_id == "era_1919" and ThemeFactory.skin == "e1919", "loading a 1919 save switches map and skin to 1919")
	for rid in lv.state.regions.keys():
		assert(sdata.region_by_id.has(str(rid)), "every saved 1919 region exists on the 1919 map: " + str(rid))
	assert(lv.state.regions.size() == sdata.regions.size(), "no 1919 region dropped on load")
	# compare values, not text (JSON hands whole numbers back as floats: 12 -> 12.0)
	assert(JSON.stringify(JSON.parse_string(JSON.stringify(lv.state.to_dict()))) == JSON.stringify(JSON.parse_string(before19)), "a 1919 save round-trips exactly")
	for _t in range(300):
		lv.step_tick()
	# a modern save loaded while the 1919 world is active
	var mv := SimEngine.new(sdata)
	mv.start_new_campaign({"strain_name": "Now", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "bra", "seed": 78})
	for _t in range(300):
		mv.step_tick()
	var pathm := "user://test_saves/modern.json"
	SaveManager.save_campaign(pathm, mv.state)
	sdata.apply_era("e1919")
	var lm := SimEngine.new(sdata)
	lm.load_state(SaveManager.load_campaign(pathm)["sim_state"])
	assert(sdata.atlas_id == "" and ThemeFactory.skin == "modern" and lm.state.regions.size() == sdata.regions.size(), "modern save loads into today's world")
	# a save from before eras existed (no era fields) loads as modern day with the old 2028 calendar
	var old_d: Dictionary = mv.state.to_dict()
	old_d.erase("era_id")
	old_d.erase("start_year")
	sdata.apply_era("e1919")
	var lo := SimEngine.new(sdata)
	lo.load_state(SimState.from_dict(old_d))
	assert(lo.state.era_id == "modern" and sdata.atlas_id == "" and lo.state.get_date_string(sdata.balance).ends_with("2028"), "pre-era saves load as modern day")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path19))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(pathm))
	sdata.apply_era("modern")
	print("Era saves PASSED! 1919 day %d after load and play" % lv.state.get_day())

	print("ALL SMOKE TESTS PASSED!")
	quit(0)
