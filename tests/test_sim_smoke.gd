extends SceneTree

func _init() -> void:
	var sdata := SimData.get_shared()
	print("Loaded regions:", sdata.regions.size(), "upgrades:", sdata.upgrade_nodes.size(), "archetypes:", sdata.archetypes.size())
	assert(sdata.regions.size() >= 175)
	assert(sdata.archetypes.size() == 3)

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
	assert(max_bubbles_seen <= 4, "Collectibles must stay <= 4! Saw: %d" % max_bubbles_seen)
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
	assert(cure_days <= 32, "Cure 100%% sweep must finish in <= 32 days! Took %d days" % cure_days)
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
	for arch in ["bacteria", "virus", "fungus"]:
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

	print("ALL SMOKE TESTS PASSED!")
	quit(0)
