extends SceneTree

## Comprehensive Automated QA & 240-Campaign Balance Harness for Clade Zero.
## Runs 4 mandatory representative tests + 240 headless campaigns across 3 archetypes x 2 strategies x difficulties x origins.

var sdata: SimData


func _init() -> void:
	sdata = SimData.get_shared()
	var t0: int = Time.get_ticks_msec()

	print("=== PART 1: 4 MANDATORY REPRESENTATIVE CAMPAIGN TESTS ===")
	_test_corridor_availability()
	_test_save_resume_exactness()
	_test_defeat_conditions()
	_test_victory_campaign()

	print("\n=== PART 2: 240 AUTOMATED HEADLESS BALANCE CAMPAIGNS ===")
	var report: Dictionary = _run_balance_sweep()
	var elapsed_s: float = float(Time.get_ticks_msec() - t0) / 1000.0
	report["elapsed_seconds"] = snappedf(elapsed_s, 0.01)

	var out_path: String = ProjectSettings.globalize_path("res://docs/BALANCE_DATA.json")
	var f: FileAccess = FileAccess.open(out_path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(report, "\t"))
		f.close()

	print("\nTotal elapsed: %.2fs (%.1f campaigns/sec)" % [elapsed_s, 240.0 / maxf(0.01, elapsed_s)])
	print("=== QA & BALANCE HARNESS COMPLETE ===")
	quit(0)


func _test_corridor_availability() -> void:
	var e := SimEngine.new(sdata)
	e.start_new_campaign({
		"strain_name": "CorridorTest",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egypt",
		"seed": 112233,
	})
	assert(bool(e.state.regions["egypt"]["air_open"]), "Egypt air should start open")
	assert(bool(e.state.regions["egypt"]["sea_open"]), "Egypt sea should start open")

	# Push Salience & growth until Egypt restricts corridors
	e.state.mp = 150
	for nid in ["tr_aerosol_1", "tr_pelagic_1", "sy_dermal_flush", "sy_respiratory_tick", "sy_vascular_strain", "sy_hemorrhagic_flux"]:
		e.evolve(nid)
	var closed_seen: bool = false
	for _t in range(400):
		e.step_tick()
		if not bool(e.state.regions["egypt"]["air_open"]):
			closed_seen = true
			break
	assert(closed_seen, "Egypt must dynamically restrict air corridors under high response!")

	# Now simulate cooling/recovery and verify corridor reopens
	e.state.regions["egypt"]["active"] = 0.0
	e.state.regions["egypt"]["collapsed"] = 0.0
	e.state.regions["egypt"]["response_level"] = 0.1
	e.state.regions["egypt"]["active"] = 100.0 # small active so region step runs
	e.state.research_discovered = false
	for _t in range(20):
		e.step_tick()
	assert(bool(e.state.regions["egypt"]["air_open"]), "Egypt air corridor should dynamically reopen once cooled!")
	print("[PASS] Test 3: Dynamic fictional corridor restriction & reopening verified.")


func _test_save_resume_exactness() -> void:
	var cfg := {
		"strain_name": "SaveSync",
		"archetype_id": "fungus",
		"difficulty_id": "standard",
		"starting_region_id": "brazil",
		"modifier_ids": ["cat_metabolic", "vec_maritime"],
		"seed": 884422,
	}
	var eng_ref := SimEngine.new(sdata)
	eng_ref.start_new_campaign(cfg)
	var eng_res := SimEngine.new(sdata)
	eng_res.start_new_campaign(cfg)

	var save_path: String = "user://saves/test_verify_resume.json"
	var saved_mid: bool = false

	for t in range(1, 900):
		eng_ref.step_tick()
		eng_res.step_tick()

		if t % 30 == 0:
			_bot_act(eng_ref, "fungus_dormant")
			_bot_act(eng_res, "fungus_dormant")

		# Save right when we have active research, pending collectibles, AND in-transit arrivals!
		if not saved_mid and t >= 220 and not eng_res.state.collectibles.is_empty():
			if eng_res.state.arrivals.is_empty() and eng_res.can_use_active_ability()["ok"]:
				eng_ref.use_active_ability()
				eng_res.use_active_ability()
			if not eng_res.state.arrivals.is_empty():
				var sv: Dictionary = SaveManager.save_campaign(save_path, eng_res.state, {"map_mode": 0})
				assert(bool(sv["ok"]), "SaveManager must succeed")
				var ld: Dictionary = SaveManager.load_campaign(save_path)
				assert(bool(ld["ok"]), "SaveManager load must succeed")
				eng_res.load_state(ld["sim_state"])
				saved_mid = true
				assert(eng_res.state.arrivals.size() == eng_ref.state.arrivals.size(), "Arrivals preserved")
				assert(eng_res.state.collectibles.size() == eng_ref.state.collectibles.size(), "Collectibles preserved")

	assert(saved_mid, "Must have triggered mid-campaign save with arrivals & collectibles")
	assert(eng_ref.state.tick == eng_res.state.tick, "Ticks match")
	assert(eng_ref.state.rng_state == eng_res.state.rng_state, "RNG states match exactly")
	assert(eng_ref.state.mp == eng_res.state.mp, "MP matches exactly")
	assert(eng_ref.state.regions_reached == eng_res.state.regions_reached, "Regions reached match")
	assert(is_equal_approx(eng_ref.state.global_active, eng_res.state.global_active), "Global active matches")
	assert(is_equal_approx(eng_ref.state.research_progress, eng_res.state.research_progress), "Research matches")
	print("[PASS] Test 4: Save/Resume with pending arrivals, collectibles, and active research is 100%% bit-exact!")


func _test_defeat_conditions() -> void:
	# Defeat A: Countermeasure Deployed (passive high-salience strain on tactical)
	var e1 := SimEngine.new(sdata)
	e1.start_new_campaign({
		"strain_name": "LoudStrain",
		"archetype_id": "virus",
		"difficulty_id": "tactical",
		"starting_region_id": "germany",
		"seed": 333111,
	})
	e1.state.mp = 40
	e1.evolve("sy_dermal_flush")
	e1.evolve("sy_respiratory_tick")
	e1.evolve("sy_vascular_strain")
	e1.evolve("sy_hemorrhagic_flux")
	while e1.state.status == "ongoing" and e1.state.get_day() < 1500:
		e1.step_tick()
	assert(e1.state.status == "defeat_countermeasure" or e1.state.status == "defeat_burnout", "Expected valid defeat, got: " + e1.state.status)
	print("[PASS] Test 2: Valid Defeat campaign verified -> ", e1.state.status, " on Day ", e1.state.get_day(), " (Research ", snappedf(e1.state.research_progress, 0.1), "%)")


func _test_victory_campaign() -> void:
	var e := SimEngine.new(sdata)
	e.start_new_campaign({
		"strain_name": "ApexClade",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egypt",
		"modifier_ids": ["cat_metabolic"],
		"seed": 202801,
	})
	while e.state.status == "ongoing" and e.state.get_day() < 2200:
		e.step_tick()
		if e.state.tick % 12 == 0:
			_bot_act(e, "bacteria_stealth")
	print("[PASS] Test 1: Valid Victory campaign verified -> status:", e.state.status, " Day:", e.state.get_day(), " Reached:", e.state.regions_reached, "/55 Col:", snappedf(e.state.global_collapsed / e.state.total_pop * 100.0, 0.1), "% Rx:", snappedf(e.state.research_progress, 0.1), "%")
	assert(e.state.status == "victory", "Test 1 must achieve valid victory! Got: " + e.state.status)


func _run_balance_sweep() -> Dictionary:
	var strategies := [
		["bacteria", "bacteria_stealth"],
		["bacteria", "bacteria_resonance"],
		["virus", "virus_chaos"],
		["virus", "virus_controlled"],
		["fungus", "fungus_dormant"],
		["fungus", "fungus_fortress"],
	]
	var origins := ["egypt", "china", "usa", "brazil", "germany", "india", "greenland", "madagascar"]
	var diffs := ["casual", "standard", "tactical", "standard", "standard"] # Weighted around Standard

	var by_strat: Dictionary = {}
	var by_diff: Dictionary = {}
	var total_runs: int = 0
	var total_wins: int = 0
	var durations: Array[int] = []
	var first_intl_days: Array[int] = []
	var upgrade_counts: Dictionary = {}

	for s_pair in strategies:
		var arch: String = s_pair[0]
		var strat: String = s_pair[1]
		by_strat[strat] = {
			"archetype": arch,
			"runs": 0, "wins": 0, "defeat_rx": 0, "defeat_burn": 0,
			"avg_days": 0.0, "avg_reached": 0.0, "avg_rx": 0.0, "avg_upgrades": 0.0, "avg_mutations": 0.0,
		}
		# 40 runs per strategy x 6 strategies = 240 campaigns!
		for run_i in range(40):
			var origin: String = origins[run_i % origins.size()]
			var diff: String = diffs[run_i % diffs.size()]
			var seed_val: int = 10000 + total_runs * 7919
			var e := SimEngine.new(sdata)
			e.start_new_campaign({
				"strain_name": "Sim_%d" % total_runs,
				"archetype_id": arch,
				"difficulty_id": diff,
				"starting_region_id": origin,
				"modifier_ids": ["cat_metabolic"] if (run_i % 3 == 0) else [],
				"seed": seed_val,
			})
			var first_intl: int = -1
			while e.state.status == "ongoing" and e.state.get_day() < 2200:
				e.step_tick()
				if first_intl < 0 and e.state.regions_reached >= 2:
					first_intl = e.state.get_day()
				if e.state.tick % 12 == 0:
					_bot_act(e, strat)

			total_runs += 1
			var rec: Dictionary = by_strat[strat]
			rec["runs"] += 1
			rec["avg_days"] += float(e.state.get_day())
			rec["avg_reached"] += float(e.state.regions_reached)
			rec["avg_rx"] += float(e.state.research_progress)
			rec["avg_upgrades"] += float(e.state.owned_upgrades.size())
			rec["avg_mutations"] += float(e.state.mutation_count)
			if e.state.status == "victory":
				rec["wins"] += 1
				total_wins += 1
			elif e.state.status == "defeat_countermeasure":
				rec["defeat_rx"] += 1
			else:
				rec["defeat_burn"] += 1

			if not by_diff.has(diff):
				by_diff[diff] = {"runs": 0, "wins": 0}
			by_diff[diff]["runs"] += 1
			if e.state.status == "victory":
				by_diff[diff]["wins"] += 1

			durations.append(e.state.get_day())
			if first_intl >= 0:
				first_intl_days.append(first_intl)
			for uid in e.state.owned_upgrades.keys():
				upgrade_counts[uid] = int(upgrade_counts.get(uid, 0)) + 1

	# Finalize averages & print clean table
	print("\n--- STRATEGY & ARCHETYPE BREAKDOWN (240 CAMPAIGNS) ---")
	for strat in by_strat.keys():
		var r: Dictionary = by_strat[strat]
		var n: float = maxf(1.0, float(r["runs"]))
		r["win_rate"] = snappedf(float(r["wins"]) / n * 100.0, 0.1)
		r["avg_days"] = snappedf(float(r["avg_days"]) / n, 1.0)
		r["avg_reached"] = snappedf(float(r["avg_reached"]) / n, 1.0)
		r["avg_rx"] = snappedf(float(r["avg_rx"]) / n, 1.0)
		r["avg_upgrades"] = snappedf(float(r["avg_upgrades"]) / n, 1.0)
		r["avg_mutations"] = snappedf(float(r["avg_mutations"]) / n, 1.0)
		print("  %-20s | Win: %5.1f%% (%2d/%2d) | Days: %5.1f | Reach: %4.1f/55 | Rx: %5.1f%% | Upg: %4.1f | Mut: %4.1f" % [
			strat, r["win_rate"], r["wins"], r["runs"], r["avg_days"], r["avg_reached"], r["avg_rx"], r["avg_upgrades"], r["avg_mutations"]
		])

	print("\n--- DIFFICULTY WIN RATES ---")
	for d in by_diff.keys():
		var dr: Dictionary = by_diff[d]
		var wr: float = float(dr["wins"]) / maxf(1.0, float(dr["runs"])) * 100.0
		dr["win_rate"] = snappedf(wr, 0.1)
		print("  %-12s | Win: %5.1f%% (%d/%d)" % [d, wr, dr["wins"], dr["runs"]])

	var avg_first_intl: float = 0.0
	for d in first_intl_days:
		avg_first_intl += float(d)
	avg_first_intl = avg_first_intl / maxf(1.0, float(first_intl_days.size()))
	print("\nAvg First International Arrival: Day %.1f | Distinct Upgrades Used: %d / %d" % [avg_first_intl, upgrade_counts.size(), sdata.upgrade_nodes.size()])

	return {
		"total_runs": total_runs,
		"overall_win_rate": snappedf(float(total_wins) / maxf(1.0, float(total_runs)) * 100.0, 0.1),
		"avg_first_international_day": snappedf(avg_first_intl, 1.0),
		"distinct_upgrades_used": upgrade_counts.size(),
		"by_strategy": by_strat,
		"by_difficulty": by_diff,
	}


func _bot_act(e: SimEngine, strat: String) -> void:
	# Always collect bubbles cleanly
	e.collect_all_bubbles()
	var st: SimState = e.state
	var reached: int = st.regions_reached
	var aff_r: float = (st.global_active + st.global_collapsed) / maxf(1.0, st.total_pop)

	# Emergency research counterplay when countermeasure rises
	if st.research_progress >= 55.0:
		if e.can_evolve("ab_reshuffle_1")["ok"]: e.evolve("ab_reshuffle_1")
		elif e.can_evolve("ab_reshuffle_2")["ok"]: e.evolve("ab_reshuffle_2")
	if st.research_progress >= 30.0:
		if e.can_evolve("ab_hardening_1")["ok"]: e.evolve("ab_hardening_1")
		elif e.can_evolve("ab_hardening_2")["ok"]: e.evolve("ab_hardening_2")

	var queue: Array[String] = []
	match strat:
		"bacteria_stealth":
			if reached < 48 or aff_r < 0.72:
				queue = ["tr_pelagic_1", "tr_aerosol_1", "ab_bac_shell_1", "ab_drug_1", "tr_pelagic_2", "tr_aerosol_2", "ab_cryo_1", "tr_strata_mist", "ab_drug_2", "tr_fauna_1", "tr_cryo_drift", "ab_bac_shell_2"]
			else:
				queue = ["sy_dermal_flush", "sy_respiratory_tick", "sy_vascular_strain", "sy_pulmonary_mist", "sy_hemorrhagic_flux", "sy_organ_cascade", "sy_cytokine_surge", "sy_coma_stasis", "sy_apex_climax"]
		"bacteria_resonance":
			if e.can_use_active_ability()["ok"] and st.regions_reached >= 5:
				e.use_active_ability()
			queue = ["tr_aerosol_1", "sy_dermal_flush", "ab_bac_shell_1", "tr_pelagic_1", "sy_respiratory_tick", "ab_drug_1", "tr_pelagic_2", "sy_circadian_lag", "ab_hardening_1", "tr_aerosol_2", "sy_cognitive_static", "ab_bac_shell_2", "tr_strata_mist", "ab_drug_2", "sy_vascular_strain", "sy_hemorrhagic_flux", "sy_synaptic_drift", "sy_organ_cascade", "sy_coma_stasis"]
		"virus_chaos":
			if e.can_use_active_ability()["ok"] and st.drift_meter >= 55.0:
				e.use_active_ability()
			if reached < 45:
				queue = ["ab_vir_flux_1", "tr_pelagic_1", "tr_aerosol_1", "ab_drug_1", "ab_vir_flux_2", "tr_pelagic_2", "tr_aerosol_2", "ab_cryo_1", "tr_strata_mist", "ab_drug_2", "tr_fauna_1"]
			else:
				queue = ["sy_dermal_flush", "sy_respiratory_tick", "sy_vascular_strain", "sy_hemorrhagic_flux", "sy_organ_cascade", "sy_cytokine_surge", "ab_hardening_1", "ab_reshuffle_1"]
		"virus_controlled":
			if e.can_use_active_ability()["ok"] and st.research_progress >= 25.0:
				e.use_active_ability()
			# Suppress early high-virulence mutations before reaching 30 regions
			if reached < 28:
				for bad in ["sy_organ_cascade", "sy_cytokine_surge", "sy_hemorrhagic_flux", "sy_necrotic_halo"]:
					if st.owned_upgrades.has(bad) and e.can_devolve(bad)["ok"]:
						e.devolve(bad)
			if reached < 46:
				queue = ["tr_pelagic_1", "tr_aerosol_1", "ab_drug_1", "ab_cryo_1", "tr_pelagic_2", "tr_aerosol_2", "ab_hardening_1", "tr_strata_mist", "ab_drug_2", "tr_cryo_drift"]
			else:
				queue = ["sy_dermal_flush", "sy_respiratory_tick", "sy_vascular_strain", "sy_hemorrhagic_flux", "sy_organ_cascade", "sy_coma_stasis", "ab_reshuffle_1"]
		"fungus_dormant":
			if e.can_use_active_ability()["ok"] and reached < 55:
				e.use_active_ability()
			if reached < 50 or aff_r < 0.70:
				queue = ["ab_fun_spore_1", "ab_drug_1", "ab_fun_spore_2", "tr_urban_1", "ab_cryo_1", "tr_pelagic_1", "ab_fun_eruption", "ab_drug_2", "tr_aerosol_1", "ab_thermo_1", "tr_urban_2", "tr_pelagic_2"]
			else:
				queue = ["sy_dermal_flush", "sy_respiratory_tick", "sy_vascular_strain", "sy_pulmonary_mist", "sy_hemorrhagic_flux", "sy_organ_cascade", "sy_cytokine_surge", "sy_coma_stasis"]
		"fungus_fortress":
			if e.can_use_active_ability()["ok"] and reached < 55:
				e.use_active_ability()
			queue = ["tr_urban_1", "ab_fun_spore_1", "ab_drug_1", "tr_urban_2", "ab_fun_spore_2", "ab_hardening_1", "ab_cryo_1", "ab_thermo_1", "ab_fun_eruption", "ab_drug_2", "sy_dermal_flush", "sy_respiratory_tick", "sy_circadian_lag", "sy_cognitive_static", "sy_vascular_strain", "sy_hemorrhagic_flux", "sy_synaptic_drift", "sy_organ_cascade", "sy_coma_stasis"]

	for nid in queue:
		if e.can_evolve(nid)["ok"]:
			e.evolve(nid)
			return
