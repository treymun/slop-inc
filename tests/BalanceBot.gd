class_name BalanceBot
extends RefCounted

## Shared heuristic bot used by the QA harness and the quick tuning script.

static func click_all(e: SimEngine) -> void:
	var ids: Array = []
	for c in e.state.collectibles:
		ids.append(int(c["id"]))
	for cid in ids:
		e.collect_bubble(cid)


static func click_bubbles(e: SimEngine, r: RandomNumberGenerator) -> void:
	# A attentive-but-human player: notices most bubbles within a day or two, misses some
	var ids: Array = []
	for c in e.state.collectibles:
		ids.append(int(c["id"]))
	for cid in ids:
		if r.randf() < 0.45:
			e.collect_bubble(cid)


static func act(e: SimEngine, strat: String) -> void:
	var st: SimState = e.state
	var tot_n: int = e.data.regions.size()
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
			# Plays the balance bonus: complete sets of one transmission, one quiet symptom and one ability
			# (the symptom last, so each finished set's bonus cancels its visibility), saving up for the next piece
			# instead of grabbing whatever is cheapest; then lethal symptoms plus Bacterial Resilience 3.
			# Surge once borders start closing, or to hide while killing.
			if e.can_use_active_ability()["ok"] and st.research_discovered and reached >= 15 and (reached_r < 0.97 or st.research_progress >= 30.0):
				e.use_active_ability()
			if (reached_r < 0.86 or aff_r < 0.72) and day < 340:
				_evolve_in_order(e, ["tr_air_1", "ab_bac_shell_1", "sy_nausea", "tr_water_1", "ab_drug_1", "sy_coughing", "tr_water_2", "ab_bac_shell_2", "sy_rash", "tr_air_2", "ab_cold_1", "tr_bioaerosol", "ab_drug_2"])
				return
			queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_sweating", "sy_fever", "sy_immune_supp", "ab_bac_shell_3", "sy_coma", "sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock"]
		"virus_chaos":
			if e.can_use_active_ability()["ok"] and st.drift_meter >= 55.0:
				e.use_active_ability()
			if reached_r < 0.70:
				for bad in ["sy_organ_failure", "sy_haem_shock", "sy_necrosis", "sy_internal_haem", "sy_coma"]:
					if st.owned_upgrades.has(bad) and str(st.owned_upgrades[bad].get("origin", "")) == "mutated" and e.can_devolve(bad)["ok"]:
						e.devolve(bad)
						break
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

		"parasite_puppet":
			# Puppet Hosts eases responses and leaks closed borders, so it is only worth its DNA once the
			# disease is known and countries are reacting
			if e.can_use_active_ability()["ok"] and st.research_discovered and reached >= 10 and reached_r < 0.95:
				e.use_active_ability()
			if (reached_r < 0.88 or aff_r < 0.70) and day < 360:
				queue = ["ab_par_hook_1", "tr_water_1", "tr_air_1", "ab_drug_1", "ab_par_hook_2", "tr_water_2", "tr_air_2", "ab_cold_1", "ab_par_hive", "tr_bioaerosol", "ab_drug_2", "ab_heat_1"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock", "ab_hardening_1"]
		"prion_slowburn":
			if e.can_use_active_ability()["ok"] and st.research_progress >= 20.0:
				e.use_active_ability()
			if (reached_r < 0.88 or aff_r < 0.70) and day < 380:
				queue = ["tr_water_1", "tr_air_1", "ab_pri_fold_1", "ab_drug_1", "tr_water_2", "tr_air_2", "ab_cold_1", "ab_pri_shell", "tr_bioaerosol", "ab_drug_2", "ab_pri_fold_2", "ab_heat_1"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure", "sy_insomnia", "sy_paranoia", "sy_seizures", "sy_coma", "ab_hardening_1"]

		"revenant_rise":
			# Spread by air and water first, then buy Lethality: every death is another walker. Uprising once the
			# dead are piling up (or the Cure is moving)
			if e.can_use_active_ability()["ok"] and st.global_collapsed + st.global_risen >= st.total_pop * 0.002 and (st.research_progress >= 20.0 or reached_r >= 0.6):
				e.use_active_ability()
			if (reached_r < 0.75 or aff_r < 0.45) and day < 340:
				queue = ["tr_water_1", "tr_air_1", "ab_drug_1", "ab_rev_hunger_1", "tr_water_2", "tr_air_2", "ab_cold_1", "ab_rev_rigor", "tr_bioaerosol", "ab_drug_2", "ab_heat_1"]
			else:
				queue = ["sy_coughing", "sy_pneumonia", "ab_rev_restless", "sy_necrosis", "ab_rev_hunger_2", "ab_rev_horde", "ab_rev_quickening", "sy_organ_failure",
					"ab_rev_pack", "ab_rev_embalmed", "ab_rev_unquiet_graves", "ab_rev_ghost_ships", "ab_rev_frenzy", "ab_rev_mass_graves", "ab_rev_dead_tide",
					"sy_pulm_oedema", "ab_rev_ironbone", "ab_rev_lazarus", "sy_internal_haem", "ab_hardening_1"]

	for nid in queue:
		if e.can_evolve(nid)["ok"]:
			e.evolve(nid)
			return


static func _evolve_in_order(e: SimEngine, queue: Array) -> void:
	# Strict order: save up for the next trait in the plan rather than buying a cheaper later one
	for nid in queue:
		if e.state.owned_upgrades.has(nid) or not e.is_node_revealed(nid):
			continue
		if e.can_evolve(nid)["ok"]:
			e.evolve(nid)
		return
