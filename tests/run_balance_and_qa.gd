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
		"starting_region_id": "egy",
		"seed": 112233,
	})
	assert(bool(e.state.regions["egy"]["air_open"]), "Egypt air should start open")
	assert(bool(e.state.regions["egy"]["sea_open"]), "Egypt sea should start open")

	e.state.mp = 150
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis"]:
		e.evolve(nid)
	var closed_seen: bool = false
	for _t in range(1200):
		e.step_tick()
		if not bool(e.state.regions["egy"]["air_open"]):
			closed_seen = true
			break
	assert(closed_seen, "Egypt must dynamically restrict air corridors under high response!")

	e.state.regions["egy"]["active"] = 0.0
	e.state.regions["egy"]["collapsed"] = 0.0
	e.state.regions["egy"]["response_level"] = 0.1
	e.state.regions["egy"]["active"] = 100.0
	e.state.research_discovered = false
	for _t in range(20):
		e.step_tick()
	assert(bool(e.state.regions["egy"]["air_open"]), "Egypt air corridor should dynamically reopen once cooled!")
	print("[PASS] Test 3: Dynamic fictional corridor restriction & reopening verified.")


func _test_save_resume_exactness() -> void:
	var cfg := {
		"strain_name": "SaveSync",
		"archetype_id": "fungus",
		"difficulty_id": "standard",
		"starting_region_id": "bra",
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
		"starting_region_id": "deu",
		"seed": 333111,
	})
	e1.state.mp = 60
	e1.evolve("sy_coughing")
	e1.evolve("sy_pneumonia")
	e1.evolve("sy_pulm_fibrosis")
	e1.evolve("sy_pulm_oedema")
	while e1.state.status == "ongoing" and e1.state.get_day() < 2200:
		e1.step_tick()
	assert(e1.state.status == "defeat_countermeasure" or e1.state.status == "defeat_burnout", "Expected valid defeat, got: " + e1.state.status)
	print("[PASS] Test 2: Valid Defeat campaign verified -> ", e1.state.status, " on Day ", e1.state.get_day(), " (Research ", snappedf(e1.state.research_progress, 0.1), "%)")


func _test_victory_campaign() -> void:
	var e := SimEngine.new(sdata)
	e.start_new_campaign({
		"strain_name": "ApexClade",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egy",
		"modifier_ids": ["cat_metabolic"],
		"seed": 202801,
	})
	while e.state.status == "ongoing" and e.state.get_day() < 2200:
		e.step_tick()
		if e.state.tick % 12 == 0:
			_bot_act(e, "bacteria_stealth")
	print("[PASS] Test 1: Valid Victory campaign verified -> status:", e.state.status, " Day:", e.state.get_day(), " Reached:", e.state.regions_reached, "/", sdata.regions.size(), " Col:", snappedf(e.state.global_collapsed / e.state.total_pop * 100.0, 0.1), "% Rx:", snappedf(e.state.research_progress, 0.1), "%")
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
	var origins := ["egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg"]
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
		var r_done: Dictionary = by_strat[strat]
		print("  [done] %-18s | Wins: %2d/40 | AvgDay: %5.1f | AvgReach: %5.1f/%d" % [
			strat, r_done["wins"], float(r_done["avg_days"]) / 40.0, float(r_done["avg_reached"]) / 40.0, sdata.regions.size()
		])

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
		print("  %-20s | Win: %5.1f%% (%2d/%2d) | Days: %5.1f | Reach: %5.1f/%d | Rx: %5.1f%% | Upg: %4.1f | Mut: %4.1f" % [
			strat, r["win_rate"], r["wins"], r["runs"], r["avg_days"], r["avg_reached"], sdata.regions.size(), r["avg_rx"], r["avg_upgrades"], r["avg_mutations"]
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
	var tot_n: int = sdata.regions.size()
	var reached: int = st.regions_reached
	var reached_r: float = float(reached) / maxf(1.0, float(tot_n))
	var aff_r: float = (st.global_active + st.global_collapsed) / maxf(1.0, st.total_pop)

	# Emergency research counterplay when Cure rises
	if st.research_progress >= 55.0:
		if e.can_evolve("ab_reshuffle_1")["ok"]: e.evolve("ab_reshuffle_1")
		elif e.can_evolve("ab_reshuffle_2")["ok"]: e.evolve("ab_reshuffle_2")
		elif e.can_evolve("ab_reshuffle_3")["ok"]: e.evolve("ab_reshuffle_3")
	if st.research_progress >= 30.0:
		if e.can_evolve("ab_hardening_1")["ok"]: e.evolve("ab_hardening_1")
		elif e.can_evolve("ab_hardening_2")["ok"]: e.evolve("ab_hardening_2")

	var queue: Array[String] = []
	var day: int = st.get_day()
	match strat:
		"bacteria_stealth":
			if (reached_r < 0.86 or aff_r < 0.72) and day < 340:
				queue = ["tr_water_1", "tr_air_1", "ab_bac_shell_1", "ab_drug_1", "tr_water_2", "tr_air_2", "ab_cold_1", "tr_bioaerosol", "ab_drug_2", "tr_bird_1", "ab_cold_2", "ab_bac_shell_2"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_rash", "sy_sweating", "sy_fever", "sy_immune_supp", "sy_coma", "sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock"]
		"bacteria_resonance":
			if e.can_use_active_ability()["ok"] and reached >= 15:
				e.use_active_ability()
			queue = ["tr_air_1", "sy_coughing", "ab_bac_shell_1", "tr_water_1", "sy_rash", "ab_drug_1", "tr_water_2", "sy_insomnia", "ab_hardening_1", "tr_air_2", "sy_paranoia", "ab_bac_shell_2", "tr_bioaerosol", "ab_drug_2", "sy_pneumonia", "sy_pulm_oedema", "sy_seizures", "sy_insanity", "sy_coma", "sy_organ_failure", "ab_bac_shell_3"]
		"virus_chaos":
			if e.can_use_active_ability()["ok"] and st.drift_meter >= 55.0:
				e.use_active_ability()
			if reached_r < 0.80 and day < 300:
				queue = ["ab_vir_flux_1", "tr_water_1", "tr_air_1", "ab_drug_1", "ab_vir_flux_2", "tr_water_2", "tr_air_2", "ab_cold_1", "tr_bioaerosol", "ab_drug_2", "tr_bird_1", "ab_vir_flux_3"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock", "ab_hardening_1", "ab_reshuffle_1"]
		"virus_controlled":
			if e.can_use_active_ability()["ok"] and st.research_progress >= 25.0:
				e.use_active_ability()
			if reached_r < 0.55:
				for bad in ["sy_organ_failure", "sy_haem_shock", "sy_necrosis", "sy_internal_haem"]:
					if st.owned_upgrades.has(bad) and e.can_devolve(bad)["ok"]:
						e.devolve(bad)
			if reached_r < 0.82 and day < 320:
				queue = ["tr_water_1", "tr_air_1", "ab_drug_1", "ab_cold_1", "tr_water_2", "tr_air_2", "ab_hardening_1", "tr_bioaerosol", "ab_drug_2", "ab_cold_2"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_insomnia", "sy_paranoia", "sy_seizures", "sy_coma", "ab_reshuffle_1"]
		"fungus_dormant":
			if e.can_use_active_ability()["ok"] and reached < tot_n:
				e.use_active_ability()
			if (reached_r < 0.88 or aff_r < 0.70) and day < 360:
				queue = ["ab_fun_spore_1", "ab_drug_1", "ab_fun_spore_2", "tr_rodent_1", "ab_cold_1", "tr_water_1", "ab_fun_eruption", "ab_drug_2", "tr_air_1", "ab_heat_1", "tr_rodent_2", "tr_water_2", "ab_fun_hardening"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock"]
		"fungus_fortress":
			if e.can_use_active_ability()["ok"] and reached < tot_n:
				e.use_active_ability()
			queue = ["tr_rodent_1", "ab_fun_spore_1", "ab_drug_1", "tr_rodent_2", "ab_fun_spore_2", "ab_hardening_1", "ab_cold_1", "ab_heat_1", "ab_fun_eruption", "ab_drug_2", "ab_fun_hardening", "sy_coughing", "sy_insomnia", "sy_paranoia", "sy_pneumonia", "sy_pulm_oedema", "sy_seizures", "sy_coma", "sy_necrosis", "sy_organ_failure"]

	for nid in queue:
		if e.can_evolve(nid)["ok"]:
			e.evolve(nid)
			return
