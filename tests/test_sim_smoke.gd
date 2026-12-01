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

	# 2. Verify all 3 archetypes run cleanly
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
