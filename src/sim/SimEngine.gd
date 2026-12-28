class_name SimEngine
extends RefCounted

## Deterministic fixed-tick fictional outbreak simulation engine for Slop Inc.
## Completely decoupled from rendering, scene tree, and frame rate.

const Record := preload("res://src/sim/CampaignRecord.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")

var data: SimData
var dna_stats: Dictionary = {} # debug-only DNA income by source (not saved); used by the tuning harness
var state: SimState
var rng: SimRng

const SYMPTOM_COMBOS: Array = [
	{"id": "combo_proj_vomit", "name": "Projectile Vomiting", "reqs": ["sy_vomiting", "sy_coughing"], "desc": "+6 Infectivity, +2 Severity", "effects": {"dispersal": 6.0, "salience": 2.0}},
	{"id": "combo_public_panic", "name": "Public Panic", "reqs": ["sy_sneezing", "sy_diarrhoea"], "desc": "+5 Infectivity, Cure research 6% slower", "effects": {"dispersal": 5.0, "research_dampen": 0.06}},
	{"id": "combo_profuse_bleed", "name": "Profuse Bleeding", "reqs": ["sy_haemophilia", "sy_skin_lesions"], "desc": "+7 Infectivity, +5 Lethality", "effects": {"dispersal": 7.0, "virulence": 5.0}},
	{"id": "combo_walking_dead", "name": "Walking Dead", "reqs": ["sy_insomnia", "sy_anaemia"], "desc": "Cure research 10% slower", "effects": {"research_dampen": 0.10}},
	{"id": "combo_zoonotic_flu", "name": "Avian-Swine Crossover", "reqs": ["tr_bird_2", "tr_livestock_2", "sy_pneumonia"], "desc": "+8 Infectivity, spreads faster in the countryside", "effects": {"dispersal": 8.0, "rural_bonus": 0.35}},
	{"id": "combo_cytokine", "name": "Cytokine Storm", "reqs": ["sy_immune_supp", "sy_organ_failure"], "desc": "+14 Lethality, Cure research 12% slower", "effects": {"virulence": 14.0, "research_dampen": 0.12}},
]

# Ephemeral events emitted on the most recent tick/action (consumed by UI/Map/Audio)
var last_events: Array = []


func _init(sim_data: SimData = null) -> void:
	data = sim_data if sim_data != null else SimData.get_shared()
	rng = SimRng.new(1)
	state = SimState.new()


func start_new_campaign(config: Dictionary) -> void:
	last_events.clear()
	state = SimState.new()
	state.campaign_id = str(config.get("campaign_id", "cmp_%d" % int(config.get("seed", 1337))))
	state.strain_name = str(config.get("strain_name", "Clade-01")).strip_edges()
	if state.strain_name == "":
		state.strain_name = "Clade-01"
	state.archetype_id = str(config.get("archetype_id", "bacteria"))
	state.difficulty_id = str(config.get("difficulty_id", "standard"))
	state.starting_region_id = str(config.get("starting_region_id", "egy"))
	state.initial_seed = int(config.get("seed", 20280314))
	state.is_tutorial = bool(config.get("is_tutorial", false))
	# Era first: it sets every country's population, healthcare and flights before anything reads them
	data.apply_era(str(config.get("era", data.default_era_id())))
	state.era_id = data.era_id
	state.start_year = data.era_start_year(state.era_id)
	state.modifier_ids.clear()
	for mid in config.get("modifier_ids", []):
		if data.modifier_by_id.has(str(mid)):
			state.modifier_ids.append(str(mid))

	rng = SimRng.new(state.initial_seed)
	state.rng_state = rng.get_state()

	var arch: Dictionary = data.archetype_by_id.get(state.archetype_id, data.archetypes[0])
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var base: Dictionary = arch.get("base_stats", {})

	recompute_stats()
	var start_mp: int = int(base.get("starting_mp", 12)) + int(diff.get("starting_mp_bonus", 0)) + int(state.stats.get("mod_starting_mp", 0))
	state.mp = max(6, start_mp)
	state.total_mp_earned = state.mp
	state.total_mp_spent = 0

	# Initialize all regions cleanly with deterministic order
	state.regions.clear()
	state.total_pop = 0.0
	for r_def in data.regions:
		state.regions[str(r_def["id"])] = _new_region_state(r_def)
		state.total_pop += float(r_def["synthetic_pop"])

	# Seed Patient Zero (literally 1 infected!) in starting country — authentic Plague Inc opening!
	if not state.regions.has(state.starting_region_id):
		state.starting_region_id = "egy" if state.regions.has("egy") else str(data.regions[0]["id"])
	_expose_region(state.starting_region_id, 1.0, true, "")
	# The first news item is who caught it first; the doctors' "cluster of odd cases" report (first_hotspot)
	# follows once there is a cluster (SimFlavor.step). No RNG: flavour picks hash the seed.
	SimFlavor.open_campaign(self, str(config.get("story_id", "")))
	SimFlavor.Stories.attach(self, config)
	Civic.start(self, config)

	# Spawn one immediate early orange bio-bubble on starting country
	_spawn_collectible("surge", state.starting_region_id, 3)

	_aggregate_globals()
	_record_snapshot()
	state.rng_state = rng.get_state()


func _new_region_state(r_def: Dictionary) -> Dictionary:
	var rid: String = str(r_def["id"])
	var pop: float = float(r_def["synthetic_pop"])
	var d_count: int = (r_def["districts"] as Array).size()
	var d_heat: Array = []
	d_heat.resize(d_count)
	for i in range(d_count):
		d_heat[i] = 0.0
	return {
		"id": rid,
		"pop": pop,
		"unexposed": pop,
		"active": 0.0,
		"collapsed": 0.0,
		"recovered": 0.0,
		"risen": 0.0,
		"confirmed_reports": 0.0,
		"peak_active": 0.0,
		"peak_reach": 0.0,
		"first_exposed_tick": -1,
		"response_level": 0.0,
		"air_open": bool(r_def["has_air_hub"]),
		"sea_open": bool(r_def["has_sea_hub"]),
		"land_open": not (r_def["land_links"] as Array).is_empty(),
		"research_output": 0.0,
		"collapsed_announced": false,
		"recovered_announced": false,
		"surge_awarded_tier": 0,
		"entry_district": 0,
		"govt_stage": 0,
		"dna_flags": 0,
		"front": 0.0,
		"pockets": [],
		"eco_idx": 1.0,
		"history_gdp": [],
		"front_rate": 0.0,
		"econ": 0.0,
		"overflow": 0.0,
		"test_rate": 0.1,
		"district_heat": d_heat,
		"history_active": [],
	}


func load_state(saved: SimState) -> void:
	state = saved
	data.apply_era(state.era_id)
	state.era_id = data.era_id
	rng = SimRng.new(state.initial_seed)
	rng.set_state(state.rng_state)
	recompute_stats()
	last_events.clear()
	# Countries removed from the game since this save was made: drop them and anything indexed by them
	var removed_any: bool = false
	for rid_old in state.regions.keys().duplicate():
		if not data.region_by_id.has(str(rid_old)):
			state.regions.erase(rid_old)
			removed_any = true
	# Countries added since (island groups that replaced their members) start untouched
	for r_def in data.regions:
		if not state.regions.has(str(r_def["id"])):
			state.regions[str(r_def["id"])] = _new_region_state(r_def)
			removed_any = true
	if removed_any:
		state.snapshots.clear() # replay rows are indexed by country order
		state.arrivals = state.arrivals.filter(func(a): return data.region_by_id.has(str(a["to_id"])) and data.region_by_id.has(str(a["from_id"])))
		state.collectibles = state.collectibles.filter(func(c): return data.region_by_id.has(str(c.get("region_id", ""))))
		state.total_pop = 0.0
		for r_def in data.regions:
			state.total_pop += float(state.regions[str(r_def["id"])]["pop"])
		_aggregate_globals()
	# v1 -> v2 migration: derive Cure points from the stored percentage
	if state.cure_requirement <= 0.0:
		state.cure_requirement = _compute_cure_requirement()
	if state.research_points <= 0.0 and state.research_progress > 0.0:
		state.research_points = state.research_progress / 100.0 * state.cure_requirement
	for rid in state.regions.keys():
		var rs0: Dictionary = state.regions[rid]
		if not rs0.has("dna_flags"):
			rs0["dna_flags"] = 0
		if not rs0.has("front"):
			rs0["front"] = 1.0 if int(rs0.get("first_exposed_tick", -1)) >= 0 else 0.0
		if not rs0.has("pockets"):
			rs0["pockets"] = [[int(rs0.get("entry_district", 0)), float(rs0["front"])]] if float(rs0["front"]) > 0.0 else []
		if not rs0.has("risen"):
			rs0["risen"] = 0.0
		if not rs0.has("front_rate"):
			rs0["front_rate"] = 0.0
		if not rs0.has("eco_idx"):
			rs0["eco_idx"] = 1.0
			rs0["history_gdp"] = []
	# Saves from before news flavour: default the press nickname (quietly, if already discovered) and its bookkeeping
	SimFlavor.migrate(self)
	Record.restore(state)


func recompute_stats() -> void:
	var arch: Dictionary = data.archetype_by_id.get(state.archetype_id, data.archetypes[0])
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var b: Dictionary = arch.get("base_stats", {})

	var s: Dictionary = {
		"dispersal": float(b.get("dispersal", 10.0)),
		"salience": float(b.get("salience", 0.0)),
		"virulence": float(b.get("virulence", 0.0)),
		"resilience": float(b.get("resilience", 8.0)),
		"plasticity": float(b.get("plasticity", 5.0)),
		"air_affinity": float(b.get("air_affinity", 1.0)),
		"sea_affinity": float(b.get("sea_affinity", 1.0)),
		"land_affinity": float(b.get("land_affinity", 1.0)),
		"polar_adapt": float(b.get("polar_adapt", 0.3)),
		"arid_adapt": float(b.get("arid_adapt", 0.3)),
		"tropical_adapt": float(b.get("tropical_adapt", 0.4)),
		"urban_bonus": 0.0,
		"rural_bonus": 0.0,
		"infra_pierce": 0.15,
		"corridor_bypass": float(b.get("corridor_bypass", 0.0)),
		"research_dampen": float(b.get("research_dampen", 0.0)),
		"recovery_dampen": 0.0,
		"burnout_shield": 0.0,
		"mp_bonus_mult": 0.0,
		"mutation_mp_bonus": 0.0,
		"mutation_research_rollback": 0.0,
		"mutation_rate_mult": float(b.get("mutation_rate_mult", 1.0)),
		"devolve_refund_ratio": float(b.get("devolve_refund_ratio", 0.65)) + float(diff.get("refund_bonus", 0.0)),
		"devolve_flat_cost": int(b.get("devolve_flat_cost", 0)),
		"cost_escalation": float(b.get("cost_escalation", 0.2)),
		"spore_volley_power": 4,
		"spore_prefer_islands": 0,
		"resonance_amp": 0.0,
		"ability_cooldown_mult": 1.0,
		"detection_mult": float(b.get("detection_mult", 1.0)),
		"prion_creep_rate": float(b.get("prion_creep_rate", 0.0)),
		# Revenant: share of the dead who get back up, how hard the risen bite (per head, against an infected
		# person's 1), how fast they rot (per day), how readily they march over borders, and how hard to put down
		"rise_rate": float(b.get("rise_rate", 0.0)),
		"bite": float(b.get("bite", 0.0)),
		"rot_rate": float(b.get("rot_rate", 0.0)),
		"horde_rate": float(b.get("horde_rate", 0.0)),
		"risen_armour": 0.0,
		"risen_alarm": 1.0,
		# Undeath tree: old graves opening (share of the dead per day), Uprising power, how hard the last
		# survivors are hunted, ghost-ship frequency, and the share of the bitten who escape infected
		"grave_rise": 0.0,
		"uprising_mult": 0.0,
		"hunt_rate": 0.0,
		"drift_rate": 0.0,
		"bite_infect": 0.0,
		"mod_starting_mp": 0,
	}

	# Apply starting modifiers
	for mid in state.modifier_ids:
		var mod: Dictionary = data.modifier_by_id.get(mid, {})
		var eff: Dictionary = mod.get("effects", {})
		for k in eff.keys():
			if k == "starting_mp":
				s["mod_starting_mp"] += int(eff[k])
			elif k == "refund_bonus":
				if state.archetype_id == "virus":
					s["devolve_flat_cost"] = max(1, int(s["devolve_flat_cost"]) - 2)
				else:
					s["devolve_refund_ratio"] = min(0.95, float(s["devolve_refund_ratio"]) + float(eff[k]))
			elif k == "ability_cooldown_mult":
				s["ability_cooldown_mult"] *= float(eff[k])
			elif k == "detection_mult":
				s["detection_mult"] *= float(eff[k])
			elif s.has(k):
				s[k] = float(s[k]) + float(eff[k])

	# Apply owned upgrades & count categories for Bacteria Adaptive Resonance
	var cat_counts: Dictionary = {"transmission": 0, "symptoms": 0, "abilities": 0}
	for nid in state.owned_upgrades.keys():
		var node: Dictionary = data.upgrade_by_id.get(nid, {})
		if node.is_empty():
			continue
		var cat: String = str(node.get("category", "abilities"))
		if cat_counts.has(cat):
			cat_counts[cat] += 1
		var eff: Dictionary = node.get("effects", {})
		for k in eff.keys():
			if k in ["instant_research_rollback", "instant_spore_targets"]:
				continue
			if s.has(k):
				s[k] = float(s[k]) + float(eff[k])

	# Bacteria unique mechanic: Adaptive Resonance Matrix
	state.resonance_tiers = 0
	if state.archetype_id == "bacteria":
		var base_tiers: int = mini(int(cat_counts["transmission"]), mini(int(cat_counts["symptoms"]), int(cat_counts["abilities"])))
		state.resonance_tiers = base_tiers
		var amp: float = 1.0 + float(s["resonance_amp"])
		if base_tiers > 0:
			s["dispersal"] += float(base_tiers) * 2.2 * amp
			s["resilience"] += float(base_tiers) * 2.5 * amp
			s["salience"] = float(s["salience"]) - float(base_tiers) * 1.1 * amp

	# Authentic Plague Inc Symptom Combo Synergies!
	for cdef in SYMPTOM_COMBOS:
		var has_all: bool = true
		for req_id in cdef["reqs"]:
			if not state.owned_upgrades.has(str(req_id)):
				has_all = false
				break
		if has_all:
			var ceff: Dictionary = cdef["effects"]
			for ck in ceff.keys():
				if s.has(ck):
					s[ck] = float(s[ck]) + float(ceff[ck])

	# Bacteria temporary active Resonance Surge
	if state.resonance_surge_ticks > 0:
		s["salience"] = maxf(0.0, float(s["salience"]) * 0.45)
		s["corridor_bypass"] += 0.25
		s["dispersal"] += 4.5

	# Parasite temporary Puppet Hosts: the infected keep moving and hide what they have
	if state.puppet_ticks > 0:
		s["corridor_bypass"] += 0.35
		s["salience"] = maxf(0.0, float(s["salience"]) * 0.6)
	# Prion: Lethality creeps up on its own; Dormancy halves spread while it lasts
	if state.archetype_id == "prion":
		s["virulence"] += state.prion_creep
		if state.dormancy_ticks > 0:
			s["dispersal"] *= 0.5

	# Revenant Uprising: the dead rise faster, hordes march and nothing rots while it lasts
	if state.archetype_id == "revenant" and state.uprising_ticks > 0:
		s["rise_rate"] += 0.30
		s["horde_rate"] *= 3.0
		s["rot_rate"] *= 0.15
		s["bite"] += 0.6

	# Clamp reasonable gameplay bounds (0.0 Severity/Lethality preserved strictly for 0-symptom stealth!)
	s["salience"] = clampf(float(s["salience"]), 0.0, 100.0)
	s["dispersal"] = clampf(float(s["dispersal"]), 2.0, 130.0)
	s["virulence"] = clampf(float(s["virulence"]), 0.0, 130.0)
	s["resilience"] = clampf(float(s["resilience"]), 1.0, 100.0)
	s["plasticity"] = clampf(float(s["plasticity"]), 0.0, 100.0)
	s["research_dampen"] = clampf(float(s["research_dampen"]), 0.0, 0.70 if state.archetype_id == "prion" else 0.58)
	s["recovery_dampen"] = clampf(float(s["recovery_dampen"]), 0.0, 0.72)
	s["polar_adapt"] = clampf(float(s["polar_adapt"]), 0.1, 1.35)
	s["arid_adapt"] = clampf(float(s["arid_adapt"]), 0.1, 1.35)
	s["tropical_adapt"] = clampf(float(s["tropical_adapt"]), 0.1, 1.35)
	s["infra_pierce"] = clampf(float(s["infra_pierce"]), 0.05, 1.15)
	s["devolve_refund_ratio"] = clampf(float(s["devolve_refund_ratio"]), 0.0, 0.95)
	s["rise_rate"] = clampf(float(s["rise_rate"]), 0.0, 0.95)
	s["rot_rate"] = clampf(float(s["rot_rate"]), 0.002, 0.2) if float(s["rise_rate"]) > 0.0 else 0.0
	s["risen_armour"] = clampf(float(s["risen_armour"]), 0.0, 0.8)
	s["risen_alarm"] = clampf(float(s["risen_alarm"]), 0.2, 2.0)
	s["grave_rise"] = clampf(float(s["grave_rise"]), 0.0, 0.01)
	s["bite_infect"] = clampf(float(s["bite_infect"]), 0.0, 0.5)
	state.stats = s


func get_node_cost(node_id: String) -> int:
	var node: Dictionary = data.upgrade_by_id.get(node_id, {})
	if node.is_empty():
		return 999
	var base_cost: int = int(node.get("cost", 10))
	var cat: String = str(node.get("category", "abilities"))
	var owned_in_cat: int = 0
	for oid in state.owned_upgrades.keys():
		var onode: Dictionary = data.upgrade_by_id.get(oid, {})
		if str(onode.get("category", "")) == cat:
			owned_in_cat += 1
	var esc: float = float(state.stats.get("cost_escalation", 0.2))
	return int(round(float(base_cost) + float(owned_in_cat) * esc * 4.0))


func get_devolve_delta(node_id: String) -> int:
	## Positive return = MP refunded. Negative return = MP cost to suppress (Virus!).
	if not state.owned_upgrades.has(node_id):
		return 0
	if state.archetype_id == "virus":
		return -int(state.stats.get("devolve_flat_cost", 3))
	var rec: Dictionary = state.owned_upgrades[node_id]
	if str(rec.get("origin", "")) == "mutated":
		return 2
	var paid: int = int(rec.get("cost_paid", 6))
	if paid <= 0:
		paid = int(data.upgrade_by_id.get(node_id, {}).get("cost", 6))
	return max(1, int(floor(float(paid) * float(state.stats.get("devolve_refund_ratio", 0.65)))))


func is_node_revealed(node_id: String) -> bool:
	## Progressive fog-of-evolution rule (Plague Inc style):
	## Root nodes and owned nodes are visible; deeper nodes reveal only once their path prereq(s) are evolved!
	var node: Dictionary = data.upgrade_by_id.get(node_id, {})
	if node.is_empty():
		return false
	var only: String = str(node.get("archetype_only", ""))
	if only != "" and only != state.archetype_id:
		return false
	if state.owned_upgrades.has(node_id):
		return true
	var prereqs: Array = node.get("prereqs", [])
	if prereqs.is_empty():
		return true
	if bool(node.get("require_all_prereqs", false)):
		for p in prereqs:
			if not state.owned_upgrades.has(str(p)):
				return false
		return true
	for p in prereqs:
		if state.owned_upgrades.has(str(p)):
			return true
	return false


func can_evolve(node_id: String) -> Dictionary:
	var node: Dictionary = data.upgrade_by_id.get(node_id, {})
	if node.is_empty():
		return {"ok": false, "reason": "Unknown trait"}
	var only: String = str(node.get("archetype_only", ""))
	if only != "" and only != state.archetype_id:
		return {"ok": false, "reason": "Not available to this pathogen"}
	if state.owned_upgrades.has(node_id):
		return {"ok": false, "reason": "Already evolved"}
	if state.status != "ongoing":
		return {"ok": false, "reason": "Game over"}
	if not is_node_revealed(node_id):
		return {"ok": false, "reason": "Evolve a neighbouring trait first"}
	var cost: int = get_node_cost(node_id)
	if state.mp < cost:
		return {"ok": false, "reason": "Need %d DNA" % cost, "cost": cost}
	return {"ok": true, "cost": cost}


func can_devolve(node_id: String) -> Dictionary:
	if not state.owned_upgrades.has(node_id):
		return {"ok": false, "reason": "Not evolved yet"}
	if state.status != "ongoing":
		return {"ok": false, "reason": "Campaign concluded"}
	var node: Dictionary = data.upgrade_by_id.get(node_id, {})
	# One-shot instant-effect abilities cannot be refunded cleanly
	var eff: Dictionary = node.get("effects", {})
	if eff.has("instant_research_rollback") or eff.has("instant_spore_targets"):
		return {"ok": false, "reason": "Can't be removed"}
	# Cannot remove a prerequisite while a dependent trait relies on it
	for other_id in state.owned_upgrades.keys():
		if str(other_id) == node_id:
			continue
		var onode: Dictionary = data.upgrade_by_id.get(other_id, {})
		var prereqs: Array = onode.get("prereqs", [])
		if not prereqs.has(node_id):
			continue
		if bool(onode.get("require_all_prereqs", false)):
			return {"ok": false, "reason": "Required by %s" % str(onode.get("name", other_id))}
		var alt_count: int = 0
		for p in prereqs:
			if str(p) != node_id and state.owned_upgrades.has(str(p)):
				alt_count += 1
		if alt_count == 0:
			return {"ok": false, "reason": "Required by %s" % str(onode.get("name", other_id))}
	var delta: int = get_devolve_delta(node_id)
	if delta < 0 and state.mp < abs(delta):
		return {"ok": false, "reason": "Need %d DNA to remove" % abs(delta), "delta": delta}
	return {"ok": true, "delta": delta}


func preview_node_stats(node_id: String, removing: bool = false) -> Dictionary:
	## Computes before/after core 5 attributes cleanly without mutating live state.
	var before: Dictionary = {
		"dispersal": float(state.stats.get("dispersal", 0.0)),
		"salience": float(state.stats.get("salience", 0.0)),
		"virulence": float(state.stats.get("virulence", 0.0)),
		"resilience": float(state.stats.get("resilience", 0.0)),
		"plasticity": float(state.stats.get("plasticity", 0.0)),
	}
	var backup_owned: Dictionary = state.owned_upgrades.duplicate(true)
	var backup_stats: Dictionary = state.stats.duplicate(true)
	var backup_res: int = state.resonance_tiers
	if removing:
		state.owned_upgrades.erase(node_id)
	else:
		state.owned_upgrades[node_id] = {"origin": "preview", "tick": state.tick, "cost_paid": 0}
	recompute_stats()
	var after: Dictionary = {
		"dispersal": float(state.stats.get("dispersal", 0.0)),
		"salience": float(state.stats.get("salience", 0.0)),
		"virulence": float(state.stats.get("virulence", 0.0)),
		"resilience": float(state.stats.get("resilience", 0.0)),
		"plasticity": float(state.stats.get("plasticity", 0.0)),
	}
	state.owned_upgrades = backup_owned
	state.stats = backup_stats
	state.resonance_tiers = backup_res
	return {"before": before, "after": after}


func evolve(node_id: String) -> bool:
	last_events.clear()
	var chk: Dictionary = can_evolve(node_id)
	if not bool(chk.get("ok", false)):
		return false
	var cost: int = int(chk["cost"])
	state.mp -= cost
	state.total_mp_spent += cost
	state.owned_upgrades[node_id] = {"origin": "purchased", "tick": state.tick, "cost_paid": cost}
	Record.log_action(state, {"tick": state.tick, "action": "evolve", "node_id": node_id, "cost": cost})
	recompute_stats()
	var node: Dictionary = data.upgrade_by_id[node_id]
	var eff: Dictionary = node.get("effects", {})

	# Apply instant effects
	if eff.has("instant_research_rollback"):
		var rb: float = float(eff["instant_research_rollback"])
		if not state.research_deployed and state.research_progress > 0.0:
			_rollback_cure(rb)
			state.research_disruptions += 1
			_add_news("research", "GENOME REWRITTEN", "%s rewrote its genome. The Cure loses %d%%." % [state.strain_name, int(rb)], "")
			_emit({"type": "research_rollback", "amount": rb})

	if eff.has("instant_spore_targets"):
		var cnt: int = int(eff["instant_spore_targets"])
		var launched: int = _launch_spore_volley(cnt, bool(state.stats.get("spore_prefer_islands", 0) > 0))
		if launched > 0:
			_add_news("ability", "SPORE BURST", _fmt_template("spore_volley", {"count": "1 new country" if launched == 1 else "%d new countries" % launched}), "")

	_emit({"type": "evolved", "node_id": node_id, "cost": cost, "name": node["name"]})
	_check_symptom_combo_unlocks()
	# Late symptoms change the target the Cure was built against (at most once per symptom)
	var rb_key: String = "sym_rb_" + node_id
	if str(node.get("category", "")) == "symptoms" and state.research_progress >= 50.0 and not state.research_deployed and not state.milestones_triggered.has(rb_key):
		state.milestones_triggered[rb_key] = true
		_rollback_cure(0.8)
	state.rng_state = rng.get_state()
	return true


func _check_symptom_combo_unlocks() -> void:
	for cdef in SYMPTOM_COMBOS:
		var cid: String = str(cdef["id"])
		if state.unlocked_combos.has(cid):
			continue
		var ok: bool = true
		for req_id in cdef["reqs"]:
			if not state.owned_upgrades.has(str(req_id)):
				ok = false
				break
		if ok:
			state.unlocked_combos.append(cid)
			_add_news("combo", "SYMPTOM COMBO", "Symptoms combined into %s: %s." % [str(cdef["name"]), str(cdef["desc"])], "")
			_emit({"type": "combo_unlocked", "id": cid, "name": str(cdef["name"]), "desc": str(cdef["desc"])})


func devolve(node_id: String) -> bool:
	last_events.clear()
	var chk: Dictionary = can_devolve(node_id)
	if not bool(chk.get("ok", false)):
		return false
	var delta: int = int(chk["delta"])
	state.mp += delta
	if delta < 0:
		state.total_mp_spent += abs(delta)
	state.owned_upgrades.erase(node_id)
	Record.log_action(state, {"tick": state.tick, "action": "devolve", "node_id": node_id, "delta": delta})
	recompute_stats()
	_emit({"type": "devolved", "node_id": node_id, "delta": delta})
	return true


func can_use_active_ability() -> Dictionary:
	var arch: Dictionary = data.archetype_by_id.get(state.archetype_id, {})
	var cost: int = int(arch.get("active_ability_cost", 10))
	if state.status != "ongoing":
		return {"ok": false, "reason": "Game over", "cost": cost}
	if state.ability_cooldown_ticks > 0:
		return {"ok": false, "reason": "Ready in %d days" % int(ceil(float(state.ability_cooldown_ticks) / 6.0)), "cost": cost}
	if state.mp < cost:
		return {"ok": false, "reason": "Need %d DNA" % cost, "cost": cost}
	if state.archetype_id == "fungus":
		var unreached: Array = _get_unreached_regions()
		if unreached.is_empty():
			return {"ok": false, "reason": "Every country is already infected", "cost": cost}
	return {"ok": true, "cost": cost}


func use_active_ability() -> bool:
	last_events.clear()
	var chk: Dictionary = can_use_active_ability()
	if not bool(chk.get("ok", false)):
		return false
	var arch: Dictionary = data.archetype_by_id[state.archetype_id]
	var cost: int = int(chk["cost"])
	var cd_days: float = float(arch.get("active_ability_cooldown_days", 30)) * float(state.stats.get("ability_cooldown_mult", 1.0))
	state.mp -= cost
	state.total_mp_spent += cost
	state.ability_cooldown_ticks = max(24, int(round(cd_days * 6.0)))
	Record.log_action(state, {"tick": state.tick, "action": "ability", "id": arch["active_ability_id"]})

	if state.archetype_id == "bacteria":
		state.resonance_surge_ticks = 25 * 6
		recompute_stats()
		_add_news("ability", "RESONANCE SURGE", _fmt_template("resonance_surge", {}), "")
		_emit({"type": "ability_used", "id": "resonance_pulse"})
	elif state.archetype_id == "virus":
		var bonus_mp: int = clampi(4 + int(state.drift_meter / 25.0) + mini(state.mutation_count, 3) / 2, 4, 8)
		state.mp += bonus_mp
		state.total_mp_earned += bonus_mp
		state.drift_meter *= 0.25
		if not state.research_deployed and state.research_progress > 0.0:
			_rollback_cure(2.5)
			state.research_disruptions += 1
		_add_news("ability", "DRIFT HARVEST", _fmt_template("drift_harvest", {"mp": str(bonus_mp)}), "")
		_emit({"type": "ability_used", "id": "stabilize_drift", "mp_gained": bonus_mp})
	elif state.archetype_id == "parasite":
		state.puppet_ticks = 20 * 6
		# Hosts under control downplay it: governments in infected countries ease off for now
		for rid2 in state.regions.keys():
			var rs2: Dictionary = state.regions[rid2]
			if float(rs2["active"]) >= 1.0:
				rs2["response_level"] = float(rs2["response_level"]) * 0.7
		recompute_stats()
		_add_news("ability", "PUPPET HOSTS", "%s's hosts are acting normal. Infected travellers are slipping through checkpoints." % state.strain_name, "")
		_emit({"type": "ability_used", "id": "puppet_hosts"})
	elif state.archetype_id == "prion":
		state.dormancy_ticks = 30 * 6
		recompute_stats()
		_add_news("ability", "DORMANCY", "%s has gone quiet. Researchers have nothing new to study." % state.strain_name, "")
		_emit({"type": "ability_used", "id": "dormancy"})
	elif state.archetype_id == "fungus":
		var power: int = int(state.stats.get("spore_volley_power", 2))
		var launched: int = _launch_spore_volley(power, bool(state.stats.get("spore_prefer_islands", 0) > 0))
		_add_news("ability", "SPORE BURST", _fmt_template("spore_volley", {"count": "1 new country" if launched == 1 else "%d new countries" % launched}), "")
		_emit({"type": "ability_used", "id": "spore_volley", "count": launched})
	elif state.archetype_id == "revenant":
		var up_mult: float = 1.0 + float(state.stats.get("uprising_mult", 0.0))
		state.uprising_ticks = int(21.0 * 6.0 * (1.0 + 0.5 * (up_mult - 1.0)))
		# The freshly dead in every country get up at once
		var raised: float = 0.0
		var lead_rid: String = ""
		var lead_n: float = 0.0
		for rid3 in state.regions.keys():
			var rs3: Dictionary = state.regions[rid3]
			var dead3: float = float(rs3["collapsed"])
			if dead3 < 1.0:
				continue
			var up: float = minf(dead3 * 0.05 * up_mult, maxf(float(rs3["unexposed"]) + float(rs3["active"]), 0.0) * 0.5 * up_mult + 1.0)
			up = minf(up, dead3)
			rs3["collapsed"] = dead3 - up
			rs3["risen"] = float(rs3.get("risen", 0.0)) + up
			raised += up
			if up > lead_n:
				lead_n = up
				lead_rid = str(rid3)
		recompute_stats()
		_aggregate_globals()
		var where: String = data.news_name(lead_rid) if lead_rid != "" else "the first graveyards"
		_add_news("ability", "UPRISING", _fmt_template("uprising", {"region": where}), lead_rid)
		_emit({"type": "ability_used", "id": "uprising", "raised": raised})

	if state.flavor.has("story"):
		SimFlavor.Stories.on_ability(self)
	state.rng_state = rng.get_state()
	return true


func collect_bubble(collectible_id: int) -> Dictionary:
	last_events.clear()
	for i in range(state.collectibles.size()):
		var c: Dictionary = state.collectibles[i]
		if int(c["id"]) == collectible_id:
			state.collectibles.remove_at(i)
			return _grant_collectible_reward(c)
	return {}


func collect_all_bubbles() -> Dictionary:
	## Accessibility option: collects every bubble at once for HALF the DNA (clicking is the core loop).
	last_events.clear()
	if state.collectibles.is_empty():
		return {"count": 0, "mp": 0, "disrupted": 0.0}
	var total_mp: int = 0
	var total_disrupt: float = 0.0
	var count: int = state.collectibles.size()
	var copy: Array = state.collectibles.duplicate()
	state.collectibles.clear()
	for c in copy:
		var res: Dictionary = _grant_collectible_reward(c, false, 0.5)
		total_mp += int(res.get("mp", 0))
		total_disrupt += float(res.get("disrupted", 0.0))
	Record.log_action(state, {"tick": state.tick, "action": "collect_all", "count": count, "mp": total_mp}, false)
	_emit({"type": "collected_group", "count": count, "mp": total_mp, "disrupted": total_disrupt})
	return {"count": count, "mp": total_mp, "disrupted": total_disrupt}


func _grant_collectible_reward(c: Dictionary, log_single: bool = true, reward_mult: float = 1.0) -> Dictionary:
	var val: int = int(c.get("value", 3))
	# Plague Inc Severity risk/reward: higher Severity boosts Mutagen earned from bubbles!
	var sev_bonus: float = clampf(float(state.stats.get("salience", 0.0)) * 0.014, 0.0, 0.45)
	var mult: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + sev_bonus
	var gained_mp: int = int(floor(float(val) * mult * reward_mult + 0.5))
	if reward_mult >= 1.0:
		gained_mp = max(1, gained_mp)
	state.mp += gained_mp
	state.total_mp_earned += gained_mp
	var k_src: String = "bubble_" + str(c.get("kind", ""))
	dna_stats[k_src] = int(dna_stats.get(k_src, 0)) + gained_mp
	var disrupted: float = 0.0
	if str(c.get("kind", "")) == "disruptor":
		if not state.research_deployed and state.research_progress > 0.0:
			disrupted = 2.4
			state.research_points = maxf(0.0, state.research_points - disrupted / 100.0 * maxf(1.0, state.cure_requirement))
			state.research_progress = clampf(state.research_points / maxf(1.0, state.cure_requirement) * 100.0, 0.0, 100.0)
			state.research_disruptions += 1
	if log_single:
		Record.log_action(state, {"tick": state.tick, "action": "collect", "id": int(c["id"]), "mp": gained_mp}, false)
	_emit({"type": "collected", "id": int(c["id"]), "kind": c["kind"], "mp": gained_mp, "disrupted": disrupted, "uv_x": c["uv_x"], "uv_y": c["uv_y"]})
	return {"mp": gained_mp, "disrupted": disrupted}


func resolve_civic(order_id: String, choice_id: String, destination: String = "") -> Dictionary:
	last_events.clear()
	return Civic.resolve(self, order_id, choice_id, destination)


func step_tick() -> Array:
	last_events.clear()
	if state.status != "ongoing":
		return last_events

	state.tick += 1

	# 1. Timers & Archetype Drift
	if state.ability_cooldown_ticks > 0:
		state.ability_cooldown_ticks -= 1
	if state.resonance_surge_ticks > 0:
		state.resonance_surge_ticks -= 1
		if state.resonance_surge_ticks == 0:
			recompute_stats()
	if state.puppet_ticks > 0:
		state.puppet_ticks -= 1
		if state.puppet_ticks == 0:
			recompute_stats()
	if state.dormancy_ticks > 0:
		state.dormancy_ticks -= 1
		if state.dormancy_ticks == 0:
			recompute_stats()
	if state.uprising_ticks > 0:
		state.uprising_ticks -= 1
		if state.uprising_ticks == 0:
			recompute_stats()
	# Prion: once it has a foothold, misfolded protein slowly builds up in every host
	# (long incubation: the build-up only starts once 2% of the world carries it, so it can spread unseen first)
	if state.archetype_id == "prion" and state.tick % 6 == 0 and state.global_active >= state.total_pop * 0.02:
		var creep_day: float = float(state.stats.get("prion_creep_rate", 0.0))
		if creep_day > 0.0 and state.prion_creep < 26.0:
			state.prion_creep = minf(26.0, state.prion_creep + creep_day)
			if int(state.prion_creep) != int(state.prion_creep - creep_day):
				recompute_stats()

	_step_spontaneous_drift()

	# 2. Advance in-transit fictional arrivals
	_step_arrivals()

	# 3. Regional internal dynamics (strictly deterministic region order)
	_step_regions()

	# 4. Cross-region corridor launches (and, for the Revenant, hordes walking over land borders)
	_step_corridor_launches()
	if state.archetype_id == "revenant":
		_step_hordes()

	# 5. Global aggregation, economy, awareness, and countermeasure research
	_aggregate_globals()
	if state.tick % 6 == 0 or state.global_gdp_base <= 0.0:
		_step_economy()
	_step_research()

	# 6. Collectibles expiry & periodic surge generation
	_step_collectibles()

	# 7. World events, milestones, ambient headlines, snapshots
	_step_world_events()
	_step_milestones_and_news()
	SimFlavor.step(self)   # press nickname, health official, situational jokes (no RNG)
	var snap_iv: int = int(data.balance.get("snapshot_interval_ticks", 18))
	if state.tick % snap_iv == 0:
		_record_snapshot()

	# 8. Victory / Defeat evaluation
	_evaluate_outcome()
	if state.status == "ongoing":
		if not state.civic.is_empty():
			Civic.step(self)
		for dispatch in Record.release_due(state):
			_publish(dispatch)

	state.rng_state = rng.get_state()
	return last_events


func _step_spontaneous_drift() -> void:
	var plast: float = float(state.stats.get("plasticity", 0.0))
	var mult: float = float(state.stats.get("mutation_rate_mult", 1.0))
	if plast <= 0.0 or mult <= 0.0:
		return
	# Gain drift proportionally to plasticity & global active presence (calibrated for 400-600 day arcs)
	var active_boost: float = 0.55 + 0.90 * clampf(float(state.regions_active) / 30.0, 0.0, 1.0)
	state.drift_meter += (plast * mult * 0.017) * active_boost
	if state.drift_meter >= 100.0:
		state.drift_meter -= 100.0
		_trigger_spontaneous_mutation()


func _trigger_spontaneous_mutation() -> void:
	# Candidate nodes: unowned symptoms (preferred 75%) or unowned transmission (25%) whose prereqs are met
	var candidates: Array = []
	for node in data.upgrade_nodes:
		var nid: String = str(node["id"])
		var cat: String = str(node["category"])
		if cat == "abilities" or cat == "undeath":
			continue
		if state.owned_upgrades.has(nid):
			continue
		if not is_node_revealed(nid):
			continue
		candidates.append(node)
		# Bias Virus slightly toward symptoms for dramatic volatility
		if cat == "symptoms":
			candidates.append(node)

	if candidates.is_empty():
		return
	var chosen: Dictionary = rng.pick(candidates)
	var cid: String = str(chosen["id"])
	state.owned_upgrades[cid] = {"origin": "mutated", "tick": state.tick, "cost_paid": 0}
	state.mutation_count += 1
	if state.research_mobilized and not state.research_deployed:
		_rollback_cure(0.5)
	recompute_stats()

	var bonus_mp: int = int(round(float(state.stats.get("mutation_mp_bonus", 0.0))))
	if bonus_mp > 0:
		state.mp += bonus_mp
		state.total_mp_earned += bonus_mp
	var rb: float = float(state.stats.get("mutation_research_rollback", 0.0))
	if rb > 0.0 and not state.research_deployed and state.research_progress > 0.0:
		_rollback_cure(rb)

	_add_news("mutation", "SPONTANEOUS MUTATION", _fmt_template("mutation", {"node": chosen["name"]}), "")
	_emit({"type": "mutated", "node_id": cid, "name": chosen["name"], "bonus_mp": bonus_mp})
	_check_symptom_combo_unlocks()


func _step_arrivals() -> void:
	# Once Cure 100% has deployed globally for 3 days, cancel stray non-spore planes so cleared countries stay cured!
	if state.research_deployed and state.cure_deploy_ticks >= 18:
		state.arrivals = state.arrivals.filter(func(a): return str(a.get("mode", "")) in ["spore", "horde"])
	var remaining: Array = []
	for arr in state.arrivals:
		if state.tick >= int(arr["arrive_tick"]):
			var from_id: String = str(arr["from_id"])
			var to_id: String = str(arr["to_id"])
			var rs: Dictionary = state.regions[to_id]
			var first_time: bool = int(rs["first_exposed_tick"]) < 0
			_expose_region(to_id, 2.0 if str(arr["mode"]) == "spore" else 1.0, false, from_id, str(arr["mode"]))
			if str(arr["mode"]) == "horde":
				# A horde shambles over the border: the walking dead arrive along with the people they bit on the way
				rs["risen"] = float(rs.get("risen", 0.0)) + float(arr.get("risen", 2.0))
				if first_time or not bool(rs.get("horde_announced", false)):
					_horde_news(from_id, to_id, bool(arr.get("by_sea", false)))
			var e_idx: int = int(rs.get("entry_district", 0))
			var to_def: Dictionary = data.region_by_id[to_id]
			var dists: Array = to_def.get("districts", [])
			var e_uv: Array = to_def["uv_center"]
			if e_idx >= 0 and e_idx < dists.size():
				e_uv = [dists[e_idx][0], dists[e_idx][1]]
			_emit({
				"type": "arrival",
				"from_id": from_id,
				"to_id": to_id,
				"mode": arr["mode"],
				"first_time": first_time,
				"entry_uv": e_uv,
				"by_sea": bool(arr.get("by_sea", false)),
			})
			if first_time:
				var r_name: String = data.news_name(to_id)
				if not state.milestones_triggered.has("first_international"):
					state.milestones_triggered["first_international"] = true
					_add_news("milestone", "SPREAD ALERT", _fmt_template("first_international", {"region": r_name}), to_id)
				# Red infection bubble on newly infected countries (short-lived: attention is the cost)
				var is_major_or_island: bool = (int(to_def["label_tier"]) == 1 or bool(to_def["is_island"]))
				var big: bool = float(to_def["synthetic_pop"]) * _pop_norm() >= 25_000_000.0
				if state.regions_reached <= 10 or (is_major_or_island and rng.chance(0.6)) or rng.chance(0.30):
					_spawn_collectible("bloom", to_id, 2 if big else 1)
		else:
			remaining.append(arr)
	state.arrivals = remaining


func _expose_region(rid: String, amount: float, is_origin: bool, from_id: String = "", mode: String = "") -> void:
	var rs: Dictionary = state.regions[rid]
	var take: float = minf(float(rs["unexposed"]), amount)
	if take <= 0.0:
		return
	rs["unexposed"] = float(rs["unexposed"]) - take
	rs["active"] = float(rs["active"]) + take
	var best_di: int = _pick_entry_district(rid, from_id, is_origin)
	if int(rs["first_exposed_tick"]) >= 0:
		# A later arrival lands in its own city: it either feeds that outbreak or starts a new one there
		var n_before: int = (rs.get("pockets", []) as Array).size()
		_bump_pocket(rs, best_di, 0.015, true)
		if (rs["pockets"] as Array).size() > n_before:
			_tag_pocket_origin(rs, best_di, from_id, mode)
	else:
		rs["first_exposed_tick"] = state.tick
		rs["pockets"] = [[best_di, 0.012]]
		rs["front"] = 0.012
		rs["entry_district"] = best_di
		rs["pocket_from"] = {}
		_tag_pocket_origin(rs, best_di, from_id, mode)
		var dh: Array = rs["district_heat"]
		if best_di < dh.size():
			dh[best_di] = maxf(float(dh[best_di]), 0.14 if is_origin else 0.10)


## Cosmetic only: remembers which neighbour an outbreak crossed a land border from, so the map can draw
## it flowing in from that border. The simulation never reads this.
func _tag_pocket_origin(rs: Dictionary, layer: int, from_id: String, mode: String) -> void:
	if mode != "land" or from_id == "":
		return
	var pf: Dictionary = rs.get("pocket_from", {})
	pf[str(layer)] = from_id
	rs["pocket_from"] = pf


func _pick_entry_district(rid: String, from_id: String, is_origin: bool) -> int:
	var r_def: Dictionary = data.region_by_id.get(rid, {})
	var dists: Array = r_def.get("districts", [])
	if is_origin or from_id == "" or not data.region_by_id.has(from_id) or dists.size() <= 1:
		return 0
	var f_uv: Array = data.region_by_id[from_id]["uv_center"]
	var fu: float = float(f_uv[0])
	var fv: float = float(f_uv[1])
	var best_d2: float = 999999.0
	var best_di: int = 0
	for di in range(mini(8, dists.size())):
		var du: float = absf(float(dists[di][0]) - fu)
		if du > 0.5: du = 1.0 - du
		var dv: float = float(dists[di][1]) - fv
		var d2: float = du * du * 3.4 + dv * dv
		if d2 < best_d2:
			best_d2 = d2
			best_di = di
	return best_di


## Grow the outbreak around district `layer`, or start a new one there (max 3 per country).
func _bump_pocket(rs: Dictionary, layer: int, amt: float, allow_new: bool) -> void:
	var pk: Array = rs.get("pockets", [])
	for p in pk:
		if int(p[0]) == layer:
			p[1] = minf(1.0, float(p[1]) + amt)
			_sync_front(rs)
			return
	if allow_new and pk.size() < 3:
		pk.append([layer, 0.012])
		if pk.size() > 1:
			_emit({"type": "new_outbreak", "region_id": str(rs["id"]), "layer": layer})
	elif not pk.is_empty():
		pk[pk.size() - 1][1] = minf(1.0, float(pk[pk.size() - 1][1]) + amt)
	rs["pockets"] = pk
	_sync_front(rs)


## rs.front = share of land inside any outbreak (union of the pockets' areas).
func _sync_front(rs: Dictionary) -> void:
	var outside: float = 1.0
	for p in rs.get("pockets", []):
		outside *= 1.0 - clampf(float(p[1]), 0.0, 1.0)
	rs["front"] = 1.0 - outside


func _union_reach(rid: String, rs: Dictionary) -> float:
	var outside: float = 1.0
	for p in rs.get("pockets", []):
		outside *= 1.0 - data.pop_reached(rid, clampi(int(p[0]), 0, 7), float(p[1]))
	return 1.0 - outside


func _step_regions() -> void:
	if state.research_deployed:
		state.cure_deploy_ticks += 1
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var disp: float = float(state.stats["dispersal"])
	var sal: float = float(state.stats["salience"])
	var vir: float = float(state.stats["virulence"])
	var res: float = float(state.stats["resilience"])
	var infra_pierce: float = float(state.stats["infra_pierce"])
	var urban_b: float = float(state.stats["urban_bonus"])
	var rural_b: float = float(state.stats["rural_bonus"])
	var rec_dampen: float = float(state.stats["recovery_dampen"])
	var burnout_shield: float = float(state.stats["burnout_shield"])
	var lock_thresh: float = float(diff.get("lockdown_threshold", 0.62)) + float(data.era.get("lockdown_add", 0.0))
	var era_spread: float = float(data.era.get("spread_mult", 1.0)) # 1919: people move about less
	var active_ev_id: String = str(state.active_world_event.get("id", ""))
	# Era crowd events (a victory parade, a cup final, a stadium tour...): local spread is a little faster in
	# the host country (everywhere when the event has no host) while they run
	var crowd_spread: float = float(state.active_world_event.get("spread", 1.0)) if active_ev_id == "crowd" else 1.0
	var crowd_rid: String = str(state.active_world_event.get("region_id", ""))

	var record_hist: bool = (state.tick % 24 == 0)
	var global_dead_r: float = state.global_collapsed / maxf(1.0, state.total_pop)
	var global_act_r: float = state.global_active / maxf(1.0, state.total_pop)
	# Revenant: the dead who get back up, their bite, and how fast they fall apart or are put down
	var rise_rate: float = float(state.stats.get("rise_rate", 0.0))
	var bite: float = float(state.stats.get("bite", 0.0))
	var rot_rate: float = float(state.stats.get("rot_rate", 0.0))
	var risen_armour: float = float(state.stats.get("risen_armour", 0.0))
	var risen_alarm: float = float(state.stats.get("risen_alarm", 1.0))
	var grave_rise: float = float(state.stats.get("grave_rise", 0.0))
	var hunt_rate: float = float(state.stats.get("hunt_rate", 0.0))
	var bite_infect: float = float(state.stats.get("bite_infect", 0.0))

	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var pop: float = float(rs["pop"])
		var active: float = float(rs["active"])
		var unexposed: float = float(rs["unexposed"])
		var collapsed: float = float(rs["collapsed"])
		var recovered: float = float(rs["recovered"])
		var risen: float = float(rs.get("risen", 0.0))
		var infra: float = float(r_def["infrastructure"])
		var comply: float = _compliance_now(rid, r_def)
		var has_land: bool = not (r_def["land_links"] as Array).is_empty()

		if active <= 0.001:
			# Survivors in a collapsed country keep catching it from carriers among the dead
			# Carriers among the dead find the last survivors; much faster once the world is mostly dead
			var endgame: bool = state.global_collapsed > state.total_pop * 0.9
			if not state.research_deployed and _is_dormant_eligible(rs) and rng.chance(0.30 if endgame else 0.04):
				var take_u: float = minf(unexposed, 1.0)
				var take_r: float = 1.0 - take_u
				rs["unexposed"] = maxf(0.0, unexposed - take_u)
				rs["recovered"] = maxf(0.0, recovered - take_r)
				rs["active"] = active + 1.0
				active = float(rs["active"])
				# The carrier turns up at the edge, among people who can still catch it
				var pk_d: Array = rs.get("pockets", [])
				if pk_d.is_empty():
					rs["pockets"] = [[int(rs.get("entry_district", 0)), 0.06]]
					_sync_front(rs)
				else:
					_bump_pocket(rs, int(pk_d[pk_d.size() - 1][0]), 0.06, false)

		if active > 0.001 or risen > 0.001:
			# Climate suitability factor (meaningful Plague Inc environmental resistance + dynamic world weather!)
			var climate: String = str(r_def["climate"])
			var clim_fit: float = 1.0
			if climate == "polar":
				clim_fit = clampf(0.22 + float(state.stats["polar_adapt"]) * 0.88, 0.20, 1.25)
				if active_ev_id == "polar_vortex":
					clim_fit *= 1.24 if float(state.stats["polar_adapt"]) >= 0.35 else 0.82
			elif climate == "arid":
				clim_fit = clampf(0.28 + float(state.stats["arid_adapt"]) * 0.84, 0.25, 1.25)
				if active_ev_id == "heatwave":
					clim_fit *= 1.22 if float(state.stats["arid_adapt"]) >= 0.35 else 0.85
			elif climate == "tropical":
				clim_fit = clampf(0.45 + float(state.stats["tropical_adapt"]) * 0.72, 0.38, 1.25)
				if active_ev_id == "heatwave":
					clim_fit *= 1.18 if float(state.stats["tropical_adapt"]) >= 0.35 else 0.92
			elif climate == "maritime":
				clim_fit = clampf(0.54 + float(state.stats["sea_affinity"]) * 0.35, 0.45, 1.25)
			elif climate == "temperate" and active_ev_id == "polar_vortex":
				clim_fit *= 1.12 if float(state.stats["polar_adapt"]) >= 0.35 else 0.94

			# Wealthy medical resistance & urban/rural density bonus
			var dens: float = float(r_def["density"])
			var infra_resist: float = maxf(0.24, 1.0 - maxf(0.0, infra - infra_pierce) * 0.78)
			var env_bonus: float = 1.0 + dens * urban_b + (1.0 - dens) * rural_b
			var anarchy_penalty: float = 0.55 if int(rs.get("govt_stage", 0)) >= 7 else 1.0
			var response_damp: float = 1.0 - float(rs["response_level"]) * anarchy_penalty * (0.36 - minf(res, 60.0) * 0.0032) * (0.45 + 0.55 * comply)

			# 1. Authentic Plague Inc local transmission curve (Patient Zero = 1 -> organic discrete doubling!)
			var active_ratio: float = active / pop
			# v5.8 pacing: longer campaigns; daily counts climb steadily instead of in huge leaps
			var r_day: float = (0.036 + disp * 0.0037) * clim_fit * infra_resist * env_bonus * maxf(0.32, response_damp) * era_spread
			r_day *= _season_mult(float(r_def["uv_center"][1]))
			if crowd_spread != 1.0 and (crowd_rid == "" or crowd_rid == rid):
				r_day *= crowd_spread
			var collapsed_now_r: float = collapsed / pop
			# Society-wide chaos: collapsed nations can no longer enforce Cure programmes or quarantine
			var chaos: float = clampf(collapsed_now_r * 1.6 + risen / pop * 2.5 + (0.35 if int(rs.get("govt_stage", 0)) >= 7 else 0.0), 0.0, 1.0)
			if state.research_deployed:
				# The deployed Cure halts new spread where societies still function; chaos lets it keep burning
				r_day *= lerpf(0.03, 0.55, chaos)
			var growth_rate: float = r_day / 6.0

			# Necrotic halo lets collapsed hosts contribute slight transmission
			var effective_spreaders: float = active + collapsed * burnout_shield * 0.35 + risen * bite * 0.5
			# District front: only people inside the front can be infected; the front advances as its
			# interior saturates. Quarantines stall it mid-country, anarchy speeds it up.
			if (rs.get("pockets", []) as Array).is_empty():
				rs["pockets"] = [[int(rs.get("entry_district", 0)), maxf(0.012, float(rs.get("front", 0.012)))]]
				_sync_front(rs)
			# A society that's mostly dead has no safe districts left
			if collapsed > pop * 0.9 and float(rs.get("front", 0.0)) < 1.0:
				for p_e in rs["pockets"]:
					p_e[1] = 1.0
				_sync_front(rs)
			var front: float = float(rs.get("front", 1.0))
			var reach_frac: float = _union_reach(rid, rs)
			var s_reach: float = maxf(0.0, unexposed - (1.0 - reach_frac) * pop)
			# Mixing happens inside the front: the susceptible share is relative to the people the front holds
			var unexp_eff: float = s_reach / maxf(1.0, reach_frac * pop)
			if front < 1.0:
				var sat: float = 1.0 - s_reach / maxf(1.0, reach_frac * pop)
				var g_stage_now: int = int(rs.get("govt_stage", 0))
				var q_mult: float = 1.0
				if g_stage_now >= 7: q_mult = 1.25
				elif g_stage_now >= 6: q_mult = lerpf(1.0, 0.45, comply)
				elif g_stage_now >= 3: q_mult = lerpf(1.0, 0.60, comply)
				if state.research_deployed: q_mult *= 0.2
				var f_speed: float = (0.019 + disp * 0.0008) * maxf(0.35, clim_fit * infra_resist) * q_mult * era_spread
				var step_f: float = f_speed / 6.0 * (0.10 + clampf(sat, 0.0, 1.0))
				for p in rs["pockets"]:
					p[1] = minf(1.0, float(p[1]) + step_f)
				_sync_front(rs)
				front = float(rs["front"])
				rs["front_rate"] = lerpf(float(rs.get("front_rate", 0.0)), step_f * 6.0, 0.15)
			else:
				rs["front_rate"] = lerpf(float(rs.get("front_rate", 0.0)), 0.0, 0.15)
			# Sub-linear susceptible term: the last healthy pockets still get reached (no herd-immunity stall)
			var expected_new: float = effective_spreaders * growth_rate * pow(unexp_eff, 0.55)
			# Gentle household/local cluster contact kick when tiny (<60) so 1 -> 2 -> 4 -> 9 -> 18 ticks naturally!
			if unexposed > 0.0 and active < 60.0 and not state.research_deployed:
				expected_new += (0.070 + disp * 0.0040) * maxf(0.35, clim_fit * infra_resist) * unexp_eff
			var newly_exposed: float = expected_new
			if expected_new > 0.0 and expected_new < 35.0:
				var whole_n: float = floor(expected_new)
				newly_exposed = whole_n + (1.0 if rng.chance(expected_new - whole_n) else 0.0)
			# Endgame stragglers: once a society is overwhelmed, the last healthy holdouts are reached quickly
			if not state.research_deployed and front >= 0.98 and (active + risen) >= 1.0 and unexposed > 0.0 and unexposed < pop * 0.05 and (active + collapsed + risen) > pop * 0.5:
				newly_exposed = maxf(newly_exposed, maxf(1.0, ceil(unexposed * 0.03)))
			newly_exposed = minf(unexposed, newly_exposed)

			# 2. Virulence -> Collapsed transition (calibrated for 360-540 day campaigns + discrete early deaths)
			var collapse_rate: float = 0.0
			if vir > 1.2:
				collapse_rate = (0.036 / 6.0) * pow(minf(vir, 130.0) / 100.0, 1.8) * (0.85 + 0.30 * active_ratio)
			var beds: float = maxf(0.0, pop - collapsed) * (0.0015 + 0.006 * infra)
			var severe: float = active * clampf(0.02 + (sal + vir) * 0.004, 0.02, 0.6)
			var overflow: float = clampf(severe / maxf(1.0, beds) - 1.0, 0.0, 3.0)
			rs["overflow"] = overflow
			collapse_rate *= 1.0 + 0.20 * overflow
			if vir > 6.0 and collapsed > pop * 0.95:
				collapse_rate = maxf(collapse_rate, (0.16 / 6.0) * clampf(vir / 30.0, 0.3, 1.0))
			var expected_dead: float = active * collapse_rate
			var newly_collapsed: float = expected_dead
			if expected_dead > 0.0 and expected_dead < 20.0:
				var whole_d: float = floor(expected_dead)
				newly_collapsed = whole_d + (1.0 if rng.chance(expected_dead - whole_d) else 0.0)
			newly_collapsed = minf(active, newly_collapsed)

			# Revenant: some of the dead get back up. The risen bite (above), rot on their own (faster in heat, slower in
			# the cold) and are put down by armies where a government still functions; both leave them truly dead.
			var newly_risen: float = 0.0
			var risen_lost: float = 0.0
			if rise_rate > 0.0:
				newly_risen = newly_collapsed * rise_rate
				newly_collapsed -= newly_risen
				if risen > 0.0:
					var rot_mult: float = 1.0
					match climate:
						"polar": rot_mult = 0.45
						"temperate": rot_mult = 0.85
						"arid": rot_mult = 1.25
						"tropical": rot_mult = 1.45
					var army_day: float = 0.0
					if int(rs.get("govt_stage", 0)) < 7:
						# Armies are tougher on harder difficulties (the same scale as how hard the Cure is pushed out)
						var army_k: float = float(diff.get("local_recovery_mult", 1.0))
						army_day = (0.003 + 0.040 * infra * float(rs["response_level"])) * army_k * (1.0 - chaos * 0.85) * (1.0 - risen_armour)
						if state.research_deployed:
							# A world no longer fighting the disease turns on the dead, and gets better at it every month
							var drill: float = clampf(float(state.cure_deploy_ticks) / (6.0 * 150.0), 0.0, 5.0)   # no stalemates: the living keep getting better at it
							army_day += (0.008 + 0.03 * infra * drill) * army_k * (1.0 - chaos) * (1.0 - risen_armour)
					# Odds: a few walkers in an orderly country are put down fast; a sea of them swamps the soldiers
					var liv_a: float = maxf(0.0, unexposed) + maxf(0.0, recovered)
					army_day *= clampf(sqrt(liv_a / maxf(1.0, risen * 15.0)), 0.4, 1.5)
					var rot_day: float = rot_rate * rot_mult
					if maxf(0.0, unexposed) + maxf(0.0, recovered) + maxf(0.0, active) < 1.0:
						rot_day = maxf(rot_day * 6.0, 0.08)   # nothing left to eat: the dead wander off and fall apart within weeks
					risen_lost = risen * (rot_day + army_day) / 6.0
					# A handful of stragglers among millions of armed, ready people are hunted down outright
					if army_day > 0.0 and risen * _pop_norm() < 40.0 and liv_a > risen * 2000.0 and rng.chance(0.05) 							and state.global_unexposed + state.global_recovered > state.total_pop * 0.05:
						risen_lost = risen
					state.risen_destroyed += minf(risen, risen * army_day / 6.0 + (risen_lost - risen * (rot_day + army_day) / 6.0))
					if risen - risen_lost < 0.5:
						risen_lost = risen

			# 3. Deployed Cure: delivery is paced by surviving infrastructure.
			var newly_recovered: float = 0.0
			if state.research_deployed:
				var loc_mult: float = float(diff.get("local_recovery_mult", 1.0))
				var cure_ramp: float = clampf(0.30 + float(state.cure_deploy_ticks) / 72.0, 0.30, 1.8)
				var alive_frac_r: float = clampf(1.0 - collapsed_now_r, 0.0, 1.0)
				var delivery: float = (0.25 + 0.75 * infra) * pow(alive_frac_r, 1.6) * (1.0 - chaos * 0.85)
				var recovery_rate: float = (0.030 + 0.030 * infra) * (1.0 - rec_dampen * 0.22) * cure_ramp * delivery * loc_mult
				var mass_vax_floor: float = pop * (0.0026 + 0.0024 * infra) * cure_ramp * (1.0 - rec_dampen * 0.18) * delivery * loc_mult
				var raw_rec: float = maxf(active * recovery_rate, mass_vax_floor)
				newly_recovered = minf(active - newly_collapsed, raw_rec)

			# No natural recovery: until the Cure is out, the infected stay sick until they die
			unexposed -= newly_exposed
			active = active + newly_exposed - newly_collapsed - newly_risen - newly_recovered
			collapsed += newly_collapsed + risen_lost
			risen = risen + newly_risen - risen_lost
			recovered += newly_recovered
			if not state.research_deployed and recovered > 0.0:
				var wane_day: float = (1.0 / 150.0) if vir < 6.0 else lerpf(1.0 / 20.0, 1.0 / 2.0, clampf((vir - 6.0) / 40.0, 0.0, 1.0))
				var wane: float = recovered * wane_day / 6.0
				if recovered - wane < 1.0:
					wane = recovered
				recovered -= wane
				unexposed += wane

			# Revenant: the risen kill the living outright (the Cure heals the infected; it can't stop a bite to the throat).
			# Anyone alive can be caught, the cured included; the last survivors are found more slowly. Of the mauled,
			# the same share gets back up.
			# Unquiet Graves: the old dead claw out wherever there are still living to hunt
			# (only the recent dead: once the Cure has been out a few months the graves are burned or sealed)
			if grave_rise > 0.0 and collapsed >= 1.0 and maxf(0.0, unexposed) + maxf(0.0, recovered) >= pop * 0.01 					and not (state.research_deployed and state.cure_deploy_ticks > 6 * 120):
				var g_up: float = minf(collapsed, collapsed * grave_rise / 6.0)
				if g_up < 1.0:
					g_up = 1.0 if rng.chance(g_up) else 0.0
				collapsed -= g_up
				risen += g_up
			if rise_rate > 0.0 and risen > 0.0:
				var liv: float = maxf(0.0, unexposed) + maxf(0.0, recovered) + maxf(0.0, active)
				if liv > 0.0:
					var maul_day: float = 0.11 * bite * pow(clampf(liv / pop, 0.0, 1.0), 0.55) * (1.0 - 0.45 * float(rs["response_level"]) * (1.0 - chaos))
					var mauled: float = minf(liv, risen * maul_day / 6.0)
					# Last holdouts: once a country is mostly dead, the survivors are hunted down within weeks
					if liv < pop * 0.10 and (collapsed + risen) > pop * 0.5 and risen >= 1.0:
						mauled = maxf(mauled, minf(liv, maxf(0.5, liv * 0.035 * (1.0 + hunt_rate) * clampf(risen / maxf(1.0, liv), 0.5, 1.5))))
					if mauled > 0.0 and mauled < 6.0:
						var whole_m: float = floor(mauled)
						mauled = minf(liv, whole_m + (1.0 if rng.chance(mauled - whole_m) else 0.0))
					if mauled > 0.0:
						var fu: float = maxf(0.0, unexposed) / liv
						var fr: float = maxf(0.0, recovered) / liv
						unexposed -= mauled * fu
						recovered -= mauled * fr
						active -= mauled * (1.0 - fu - fr)
						# Infectious Bite: some of the healthy who are bitten get away, carrying it
						var escaped: float = mauled * (fu + fr) * bite_infect
						active += escaped
						var killed_m: float = mauled - escaped
						# Bitten to death, most come back: a bite carries far more of it than a cough
						var bite_rise: float = clampf(rise_rate + 0.35, 0.0, 0.95)
						risen += killed_m * bite_rise
						collapsed += killed_m * (1.0 - bite_rise)

			# Snap tiny trailing active counts ONLY under deployed Cure or full burnout (never snap Patient Zero!)
			if state.research_deployed:
				var cure_snap: float = maxf(18.0, pop * (0.0022 if state.cure_deploy_ticks >= 90 else 0.0004)) * (1.0 - chaos)
				if active < cure_snap:
					recovered += active
					active = 0.0
			elif active < 1.0 and unexposed < 1.0 and vir > 8.0:
				collapsed += active
				active = 0.0

			if unexposed > 0.0 and unexposed < 0.5:
				if active > 0.0:
					active += unexposed
					unexposed = 0.0
				elif collapsed > 0.0:
					collapsed += unexposed
					unexposed = 0.0
			rs["unexposed"] = maxf(0.0, unexposed)
			rs["active"] = maxf(0.0, active)
			rs["collapsed"] = maxf(0.0, collapsed)
			rs["recovered"] = maxf(0.0, recovered)
			rs["risen"] = maxf(0.0, risen)

			# Passive DNA for per-country thresholds, weighted by population so many small countries don't flood the economy
			_award_country_dna(rs, r_def, sal)
		else:
			rs["overflow"] = 0.0
			rs["front_rate"] = lerpf(float(rs.get("front_rate", 0.0)), 0.0, 0.15)

		var new_active_ratio: float = float(rs["active"]) / pop
		var risen_r: float = float(rs.get("risen", 0.0)) / pop
		var reach_ratio: float = (float(rs["active"]) + float(rs["collapsed"]) + float(rs["recovered"])) / pop + risen_r
		rs["peak_active"] = maxf(float(rs["peak_active"]), new_active_ratio)
		rs["peak_reach"] = maxf(float(rs["peak_reach"]), reach_ratio)

		# Confirmed reports track visible active + collapsed modulated by Salience
		var detect_frac: float = clampf(0.08 + sal * 0.018 + (0.35 if state.research_discovered else 0.0), 0.08, 1.0)
		var test_rate: float = clampf(0.06 + 0.6 * infra * (0.35 + 0.65 * float(rs["response_level"])) + (0.2 if state.research_discovered else 0.0), 0.04, 0.95)
		rs["test_rate"] = test_rate
		rs["confirmed_reports"] = float(rs["active"]) * test_rate + float(rs["collapsed"]) * (0.5 + 0.5 * test_rate)

		# Update district-level heat strictly radiating from District 0 outward inside real polygon
		var dh: Array = rs["district_heat"]
		var d_len: int = dh.size()
		var target_clusters: float = clampf(log(1.0 + reach_ratio * 240.0) / log(241.0), 0.0, 1.0) * float(d_len)
		for di in range(d_len):
			var dist_target: float = 0.0
			if float(di) < target_clusters:
				var local_share: float = clampf(target_clusters - float(di), 0.0, 1.0)
				var live_scale: float = clampf(log(1.0 + new_active_ratio * 85.0) / log(86.0), 0.0, 1.0)
				dist_target = local_share * maxf(live_scale, 0.14 if new_active_ratio > 0.000001 else 0.0)
			dh[di] = lerpf(float(dh[di]), dist_target, 0.15)

		# Local Bio-Response escalation & dynamic corridor availability (governments only shut borders AFTER discovery!)
		var local_alarm: float = (new_active_ratio * 2.2 + (float(rs["collapsed"]) / pop) * 4.2) * (0.45 + sal * 0.032)
		# The dead walking in the street are impossible to miss
		local_alarm += clampf(risen_r * 60.0, 0.0, 1.2) * risen_alarm
		var target_resp: float = 0.0
		if state.research_discovered:
			local_alarm += 0.14 * float(r_def["response_capacity"])
			local_alarm += global_dead_r * 1.8 + global_act_r * 0.25 * clampf((sal + vir) / 30.0, 0.0, 1.5)
			var nb_max: float = 0.0
			for lid in r_def["land_links"]:
				var ns: Dictionary = state.regions[str(lid)]
				nb_max = maxf(nb_max, float(ns["active"]) / float(ns["pop"]))
			local_alarm += 0.6 * nb_max
			var bloc: Dictionary = data.bloc_of.get(rid, {})
			if not bloc.is_empty() and _bloc_intact(bloc):
				var lead_id: String = str(bloc["lead"])
				var lead_def: Dictionary = data.region_by_id.get(lead_id, {})
				var lead_rs: Dictionary = state.regions[lead_id]
				var lead_closed: bool = (bool(lead_def.get("has_air_hub", false)) and not bool(lead_rs["air_open"])) or (not bool(lead_def.get("has_air_hub", false)) and bool(lead_def.get("has_sea_hub", false)) and not bool(lead_rs["sea_open"]))
				if lead_closed:
					local_alarm += 0.10
			target_resp = clampf(local_alarm * float(r_def["response_capacity"]), 0.0, 1.0)
		else:
			# Quiet clinic observation only while undetected — airports & seaports stay open!
			target_resp = clampf(local_alarm * 0.18, 0.0, 0.18)
		if state.research_deployed:
			target_resp = maxf(target_resp, 0.85)
		rs["response_level"] = lerpf(float(rs["response_level"]), target_resp, 0.04)

		# Dynamic corridor closure & reopening (meaningful fictional connection state!)
		var resp_now: float = float(rs["response_level"])
		var collapsed_ratio: float = float(rs["collapsed"]) / pop + risen_r
		var newly_closed_modes: Array[String] = []
		var newly_open_modes: Array[String] = []
		if bool(r_def["has_air_hub"]):
			if bool(rs["air_open"]) and (resp_now >= lock_thresh or collapsed_ratio >= 0.45):
				rs["air_open"] = false
				newly_closed_modes.append("airports")
			elif not bool(rs["air_open"]) and resp_now < lock_thresh * 0.55 and collapsed_ratio < 0.30 and new_active_ratio < 0.08:
				rs["air_open"] = true
				newly_open_modes.append("airports")

		if bool(r_def["has_sea_hub"]):
			var sea_thresh: float = lock_thresh + 0.12
			if bool(rs["sea_open"]) and (resp_now >= sea_thresh or collapsed_ratio >= 0.58):
				rs["sea_open"] = false
				newly_closed_modes.append("ports")
			elif not bool(rs["sea_open"]) and resp_now < sea_thresh * 0.55 and collapsed_ratio < 0.35 and new_active_ratio < 0.08:
				rs["sea_open"] = true
				newly_open_modes.append("ports")

		if has_land:
			var land_thresh: float = lock_thresh + 0.18
			if bool(rs["land_open"]) and (resp_now >= land_thresh or collapsed_ratio >= 0.65):
				rs["land_open"] = false
				newly_closed_modes.append("borders")
			elif not bool(rs["land_open"]) and resp_now < land_thresh * 0.55 and collapsed_ratio < 0.35 and new_active_ratio < 0.08:
				rs["land_open"] = true
				newly_open_modes.append("borders")

		# Economic pressure: long closures push governments to reopen while things look calm
		var any_closed: bool = (bool(r_def["has_air_hub"]) and not bool(rs["air_open"])) or (bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"])) or (has_land and not bool(rs["land_open"]))
		rs["econ"] = float(rs.get("econ", 0.0)) + (1.0 / 6.0 if any_closed else -2.0 / 6.0)
		rs["econ"] = maxf(0.0, float(rs["econ"]))
		if any_closed and not state.research_deployed and float(rs["econ"]) > 45.0 + 90.0 * comply and new_active_ratio < 0.12 and collapsed_ratio < 0.25:
			rs["air_open"] = bool(r_def["has_air_hub"])
			rs["sea_open"] = bool(r_def["has_sea_hub"])
			rs["land_open"] = has_land
			rs["econ"] = 0.0
			rs["response_level"] = float(rs["response_level"]) * 0.55
			if int(r_def["label_tier"]) == 1:
				_add_news("response", "REOPENING", _fmt_template("reopening", {"region": data.news_name(rid)}), rid)

		# Seven-stage government measures, ending in anarchy
		var has_air: bool = bool(r_def["has_air_hub"])
		var has_sea: bool = bool(r_def["has_sea_hub"])
		var all_hubs_shut: bool = (has_air or has_sea or has_land) and (not has_air or not bool(rs["air_open"])) and (not has_sea or not bool(rs["sea_open"])) and (not has_land or not bool(rs["land_open"]))
		var g_stage: int = 0
		if collapsed_ratio >= 0.55:
			g_stage = 7  # Anarchy
		elif (has_land and not bool(rs["land_open"])) or all_hubs_shut:
			g_stage = 6  # Borders Sealed
		elif has_sea and not bool(rs["sea_open"]):
			g_stage = 5  # Ports Shut
		elif (has_air and not bool(rs["air_open"])) or (not bool(data.era.get("flights", true)) and resp_now >= 0.56):
			g_stage = 4  # Airports Shut (1919: Theatres Shut)
		elif resp_now >= 0.44:
			g_stage = 3  # Quarantines
		elif resp_now >= 0.26:
			g_stage = 2  # Hygiene Drive
		elif resp_now >= 0.12 or (state.research_discovered and reach_ratio > 0.005):
			g_stage = 1  # Health Watch
		var prev_stage: int = int(rs.get("govt_stage", 0))
		rs["govt_stage"] = g_stage
		if g_stage == 7 and prev_stage < 7 and int(r_def["label_tier"]) == 1:
			var an_cnt: int = int(state.milestones_triggered.get("anarchy_news_count", 0))
			if an_cnt < 3:
				state.milestones_triggered["anarchy_news_count"] = an_cnt + 1
				_add_news("collapse", "ANARCHY", _fmt_template("anarchy_late" if state.research_deployed else "anarchy", {"region": data.news_name(rid)}), rid)
			elif an_cnt == 3 and not state.milestones_triggered.has("global_anarchy"):
				state.milestones_triggered["global_anarchy"] = true
				_add_news("collapse", "GLOBAL ANARCHY", _fmt_template("global_anarchy", {}), rid)

		if not newly_closed_modes.is_empty() and not bool(rs.get("lockdown_announced", false)):
			# Only headline the first closure per major country / iconic island (prevents headline spam). Some
			# countries with a personality close in character instead (SimFlavor.border_line: a hash, no RNG);
			# those lines are their own entry, so the World screen's folding of plain closures is untouched.
			var modes_str: String = " and ".join(newly_closed_modes) if newly_closed_modes.size() < 3 else "%s, %s and %s" % [newly_closed_modes[0], newly_closed_modes[1], newly_closed_modes[2]]
			var quip: String = SimFlavor.border_line(self, rid, modes_str)
			if quip != "" or int(r_def["label_tier"]) == 1 or str(r_def["code"]) in ["GRL", "ISL", "MDG", "NZL", "JPN"]:
				rs["lockdown_announced"] = true
				if quip != "":
					_add_news("response", "LOCKDOWN", quip, rid)
					state.event_log.back()["tag"] = "border"
				else:
					_add_news("response", "LOCKDOWN", _fmt_template("corridor_closed", {"region": data.news_name(rid), "mode": modes_str}), rid)
					# lets news logs fold a run of these into one line ("A, B and C have closed their airports ...")
					state.event_log.back()["fold"] = {"who": data.news_name(rid), "mode": modes_str, "strain": state.strain_name}
		if not newly_open_modes.is_empty() and int(r_def["label_tier"]) == 1:
			var modes_o: String = " and ".join(newly_open_modes) if newly_open_modes.size() < 3 else "%s, %s and %s" % [newly_open_modes[0], newly_open_modes[1], newly_open_modes[2]]
			_add_news("response", "REOPENED", _fmt_template("corridor_reopened", {"region": data.news_name(rid), "mode": modes_o}), rid)

		# Regional Collapse / Recovery announcements (only headline major countries to avoid flooding the news)
		var is_major: bool = (int(r_def["label_tier"]) == 1)
		if not bool(rs["collapsed_announced"]) and collapsed_ratio >= 0.72:
			rs["collapsed_announced"] = true
			if is_major:
				var col_cnt: int = int(state.milestones_triggered.get("collapse_news_count", 0))
				state.milestones_triggered["collapse_news_count"] = col_cnt + 1
				if col_cnt < 4:
					# once the Cure is out, a fallen country's labs no longer matter: its people can't be reached
					_add_news("collapse", "NATION COLLAPSED", _fmt_template("region_collapsed_late" if state.research_deployed else "region_collapsed", {"region": data.news_name(rid)}), rid)
				else:
					# Later collapses are grouped into one line per day (see _flush_collapse_news)
					var pend: Array = state.milestones_triggered.get("collapse_pending", [])
					pend.append(rid)
					state.milestones_triggered["collapse_pending"] = pend
		if not bool(rs["recovered_announced"]) and float(rs["active"]) <= 0.01 and float(rs["recovered"]) / pop >= 0.15:
			rs["recovered_announced"] = true
			if is_major:
				# the first few are headlined one by one; the rest are grouped like collapses (_flush_collapse_news)
				var rec_cnt: int = int(state.milestones_triggered.get("recovered_news_count", 0))
				state.milestones_triggered["recovered_news_count"] = rec_cnt + 1
				if rec_cnt < 4:
					_add_news("recovery", "NATION CURED", _fmt_template("region_recovered", {"region": data.news_name(rid)}), rid)
				else:
					var rpend: Array = state.milestones_triggered.get("recovered_pending", [])
					if rpend.is_empty():
						state.milestones_triggered["recovered_pending_tick"] = state.tick
					rpend.append(rid)
					state.milestones_triggered["recovered_pending"] = rpend

		if record_hist:
			_append_region_hist(rs, new_active_ratio)


func _append_region_hist(rs: Dictionary, val: float) -> void:
	var h: Array = rs["history_active"]
	h.append(snappedf(val, 0.00000000001))
	if h.size() > 60:
		h.remove_at(0)


const DNA_FLAG_INF25: int = 1
const DNA_FLAG_INF50: int = 2
const DNA_FLAG_INF_ALL: int = 4
const DNA_FLAG_FIRST_DEATH: int = 8
const DNA_FLAG_ALL_DEAD: int = 16


func _award_country_dna(rs: Dictionary, r_def: Dictionary, sal: float) -> void:
	var pop: float = float(rs["pop"])
	var flags: int = int(rs.get("dna_flags", 0))
	var affected: float = (float(rs["active"]) + float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop
	var dead_r: float = (float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop
	var weight: float = clampf(pop * _pop_norm() / 50_000_000.0, 0.12, 1.5)
	var gain: float = 0.0
	if flags & DNA_FLAG_INF25 == 0 and affected >= 0.25:
		flags |= DNA_FLAG_INF25
		gain += 0.10
	if flags & DNA_FLAG_INF50 == 0 and affected >= 0.50:
		flags |= DNA_FLAG_INF50
		gain += 0.10
	if flags & DNA_FLAG_INF_ALL == 0 and affected >= 0.99:
		flags |= DNA_FLAG_INF_ALL
		gain += 0.16
	if flags & DNA_FLAG_FIRST_DEATH == 0 and float(rs["collapsed"]) >= 1.0:
		flags |= DNA_FLAG_FIRST_DEATH
		gain += 0.12
	if flags & DNA_FLAG_ALL_DEAD == 0 and dead_r >= 0.99:
		flags |= DNA_FLAG_ALL_DEAD
		gain += 0.20
	if gain <= 0.0:
		return
	rs["dna_flags"] = flags
	var mult: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + clampf(sal * 0.008, 0.0, 0.25)
	state.dna_bank += gain * weight * mult
	if state.dna_bank >= 1.0:
		var whole: int = int(floor(state.dna_bank))
		state.dna_bank -= float(whole)
		dna_stats["passive"] = int(dna_stats.get("passive", 0)) + whole
		state.mp += whole
		state.total_mp_earned += whole


func _step_corridor_launches() -> void:
	# Check international & cross-border launches once per day (authentic Plague Inc cadence!)
	if state.tick % 6 != 0 or state.research_deployed:
		return

	var disp: float = float(state.stats["dispersal"])
	var air_aff: float = float(state.stats["air_affinity"])
	var sea_aff: float = float(state.stats["sea_affinity"])
	var land_aff: float = float(state.stats["land_affinity"])
	var bypass: float = float(state.stats["corridor_bypass"])
	var active_ev_id: String = str(state.active_world_event.get("id", ""))
	var active_ev_rid: String = str(state.active_world_event.get("region_id", ""))
	var bird_boost: float = 1.55 if active_ev_id == "bird_migration" else 1.0
	# Era crowd events: visitors going home carry it out of the host country a little more often
	var crowd_emit: float = float(state.active_world_event.get("emit", 1.0)) if active_ev_id == "crowd" else 1.0
	# Era: how often each kind of carrier sails or flies, and how long the trip takes
	var era_air: float = float(data.era.get("air_rate_mult", 1.0))
	var era_sea: float = float(data.era.get("sea_rate_mult", 1.0))
	var era_land: float = float(data.era.get("land_rate_mult", 1.0))
	var sea_ticks: int = int(data.era.get("sea_ticks", 24))
	var land_ticks: int = int(data.era.get("land_ticks", 8))

	# Track regions already receiving an in-transit arrival to avoid spam
	var pending_targets: Dictionary = {}
	for arr in state.arrivals:
		pending_targets[str(arr["to_id"])] = true

	var pn: float = _pop_norm()
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var active_ratio: float = float(rs["active"]) / float(rs["pop"])
		var active_abs: float = float(rs["active"]) * pn
		if active_ratio < 0.0006 and active_abs < 400.0:
			continue

		var emit_strength: float = clampf(pow(maxf(active_ratio, active_abs / 22_000_000.0), 0.44), 0.04, 1.0) * (0.48 + disp * 0.028)
		if crowd_emit != 1.0 and (active_ev_rid == "" or rid == active_ev_rid):
			emit_strength *= crowd_emit

		# Land border jumps (organic creeping border contagion across adjacent real-world countries!)
		var land_links: Array = r_def["land_links"]
		if not land_links.is_empty():
			# Closed borders leak: much less than open, never zero, and worse the more saturated the source is
			var src_sat: float = clampf((float(rs["active"]) + float(rs["collapsed"]) * 0.35) / float(rs["pop"]), 0.0, 1.0)
			var land_mult: float = 1.0 if bool(rs["land_open"]) else (0.10 + 0.30 * src_sat + bypass * 0.44)
			if rng.chance(emit_strength * 0.042 * land_aff * land_mult * bird_boost * era_land):
				var target_id: String = str(rng.pick(land_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["land_open"]) or rng.chance(0.18 + 0.40 * src_sat + bypass)
				if target_open and _can_seed(trs) and not pending_targets.has(target_id):
					_queue_arrival(rid, target_id, "land", land_ticks)
					pending_targets[target_id] = true

		# Airports & Seaports require a meaningful cluster before launching international carriers (and collapse stops outbound transit)
		if (active_ratio < 0.0012 and active_abs < 2000.0) or int(rs.get("govt_stage", 0)) >= 7 or float(rs["collapsed"]) / float(rs["pop"]) >= 0.72:
			continue

		# Sea maritime corridors (red cargo ships crossing oceans!)
		var sea_links: Array = r_def["sea_links"]
		if not sea_links.is_empty():
			var sea_mult: float = 1.0 if bool(rs["sea_open"]) else 0.06 + bypass * 0.35
			var troop_boost: float = 1.95 if (active_ev_id == "troopships" and rid == active_ev_rid) else 1.0
			if sea_mult > 0.01 and rng.chance(emit_strength * 0.025 * sea_aff * sea_mult * era_sea * troop_boost * (1.28 if active_ev_id == "bird_migration" else 1.0)):
				var target_id: String = str(rng.pick(sea_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["sea_open"]) or rng.chance(0.12 + bypass * 0.8)
				if target_open and not pending_targets.has(target_id):
					var is_new: bool = int(trs["first_exposed_tick"]) < 0
					if is_new or (rng.chance(0.06) and _can_seed(trs)):
						_queue_arrival(rid, target_id, "sea", sea_ticks)
						pending_targets[target_id] = true

		# Air long-haul corridors (red infected airplanes flying between global hubs!)
		var air_links: Array = r_def["air_links"]
		if not air_links.is_empty():
			var air_mult: float = 1.0 if bool(rs["air_open"]) else 0.06 + bypass * 0.32
			var expo_boost: float = 1.95 if (active_ev_id == "aviation_expo" and rid == active_ev_rid) else 1.0
			if active_ev_id == "holiday_rush":
				expo_boost *= 1.45
			if air_mult > 0.01 and rng.chance(emit_strength * 0.028 * air_aff * air_mult * expo_boost * era_air):
				var target_id: String = str(rng.pick(air_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["air_open"]) or rng.chance(0.12 + bypass * 0.75)
				if target_open and not pending_targets.has(target_id):
					var is_new: bool = int(trs["first_exposed_tick"]) < 0
					if is_new or (rng.chance(0.06) and _can_seed(trs)):
						_queue_arrival(rid, target_id, "air", 16)
						pending_targets[target_id] = true


	_step_border_pressure(pending_targets, land_aff, bypass)
	_step_stray_carriers(pending_targets)


# A country is (re)seedable if it was never reached, or the local outbreak burned out / is tiny
# while a meaningful healthy population remains.
func _can_seed(trs: Dictionary) -> bool:
	if int(trs["first_exposed_tick"]) < 0:
		return true
	var pop: float = float(trs["pop"])
	return float(trs["active"]) < maxf(1.0, pop * 0.0002) and float(trs["unexposed"]) >= maxf(1.0, pop * 0.0005)


# Surrounded holdouts: neighbours' saturation presses on every land border daily, closed or not.
func _step_border_pressure(pending_targets: Dictionary, land_aff: float, bypass: float) -> void:
	for r_def in data.regions:
		var links: Array = r_def["land_links"]
		if links.is_empty():
			continue
		var rid: String = str(r_def["id"])
		if pending_targets.has(rid):
			continue
		var rs: Dictionary = state.regions[rid]
		if not _can_seed(rs):
			continue
		var press: float = 0.0
		var best_src: String = ""
		var best_v: float = 0.0
		for lid in links:
			var ns: Dictionary = state.regions[str(lid)]
			var v: float = clampf(float(ns["active"]) / float(ns["pop"]), 0.0, 1.0)
			press += v
			if v > best_v:
				best_v = v
				best_src = str(lid)
		press /= float(links.size())
		if press < 0.02 or best_src == "":
			continue
		var closed_mult: float = 1.0 if bool(rs["land_open"]) else 0.5 + bypass
		if rng.chance(clampf(pow(press, 0.8) * 0.12 * land_aff * closed_mult, 0.0, 0.35)):
			_queue_arrival(best_src, rid, "land", int(data.era.get("land_ticks", 8)))
			pending_targets[rid] = true


# Once the world is heavily infected, stray carriers (refugees, smugglers, migrating animals) eventually
# reach even remote territories whose ports are sealed.
func _step_stray_carriers(pending_targets: Dictionary) -> void:
	var aff: float = (state.global_active + state.global_collapsed) / maxf(1.0, state.total_pop)
	if aff < 0.25 or state.global_active < 1.0:
		return
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		if pending_targets.has(rid) or int(state.regions[rid]["first_exposed_tick"]) >= 0:
			continue
		if not rng.chance(0.03 * aff):
			continue
		var src: String = ""
		for lid in r_def["sea_links"] + r_def["air_links"] + r_def["land_links"]:
			if float(state.regions[str(lid)]["active"]) >= 1.0:
				src = str(lid)
				break
		if src == "":
			for r2 in data.regions:
				if float(state.regions[str(r2["id"])]["active"]) >= 100.0:
					src = str(r2["id"])
					break
		if src != "":
			var mode: String = "sea"
			if (r_def["land_links"] as Array).has(src) or not bool(r_def["has_sea_hub"]) or not bool(data.region_by_id[src]["has_sea_hub"]):
				mode = "land"
			elif bool(data.era.get("flights", true)) and (r_def["air_links"] as Array).has(src):
				mode = "air"
			_queue_arrival(src, rid, mode, int(data.era.get("stray_ticks", 30)))
			pending_targets[rid] = true


# Revenant: once a country has enough walking dead, hordes drift over its land borders toward the living. Closed
# borders slow them but don't stop them; a strong army on the far side turns many back. Daily, and they keep
# walking after the Cure is out (the Cure heals the bitten, not the dead).
func _step_hordes() -> void:
	if state.tick % 6 != 0:
		return
	var horde_rate: float = float(state.stats.get("horde_rate", 0.0))
	if horde_rate <= 0.0:
		return
	var pn: float = _pop_norm()
	var pending: Dictionary = {}
	for arr in state.arrivals:
		if str(arr.get("mode", "")) == "horde":
			pending[str(arr["from_id"]) + ">" + str(arr["to_id"])] = true
	var march_ticks: int = int(data.era.get("land_ticks", 8)) * 3
	var drift_ticks: int = int(data.era.get("sea_ticks", 24)) * 2
	# Last harbours: once almost no one is left alive, ghost ships find the islands and enclaves the dead never
	# reached (otherwise a world of the dead would lose to a few untouched islands)
	var living_w: float = state.global_unexposed + state.global_recovered + state.global_active
	if state.global_risen * pn >= 200.0 and living_w < state.total_pop * 0.05:
		var drift_k: float = 1.0 + float(state.stats.get("drift_rate", 0.0))
		for r_def2 in data.regions:
			var tid: String = str(r_def2["id"])
			var trs2: Dictionary = state.regions[tid]
			var t_liv: float = float(trs2["unexposed"]) + float(trs2["recovered"])
			if t_liv * pn < 50.0 or float(trs2.get("risen", 0.0)) >= 1.0 or not rng.chance(0.03 * drift_k):
				continue
			var src2: String = ""
			for lid in r_def2["sea_links"] + r_def2["land_links"]:
				if float(state.regions[str(lid)].get("risen", 0.0)) >= 2.0:
					src2 = str(lid)
					break
			if src2 == "":
				var best_r: float = 0.0
				for rid_s in state.regions.keys():
					var rv: float = float(state.regions[rid_s].get("risen", 0.0))
					if rv > best_r:
						best_r = rv
						src2 = str(rid_s)
			if src2 == "" or pending.has(src2 + ">" + tid):
				continue
			var srs2: Dictionary = state.regions[src2]
			var n2: float = clampf(float(srs2["risen"]) * 0.05, 2.0, maxf(2.0, float(trs2["pop"]) * 0.003))
			srs2["risen"] = maxf(0.0, float(srs2["risen"]) - n2)
			_queue_arrival(src2, tid, "horde", drift_ticks, {"risen": n2, "by_sea": true})
			pending[src2 + ">" + tid] = true
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var risen: float = float(rs.get("risen", 0.0))
		if risen * pn < 1500.0:
			continue
		var r_ratio: float = clampf(risen / float(rs["pop"]), 0.0, 1.0)
		# Ghost ships: a freighter whose crew turned drifts into a foreign harbour. Rare, but it is how the dead
		# reach islands that sealed themselves off.
		var sea_links: Array = r_def["sea_links"]
		if not sea_links.is_empty() and risen * pn >= 2000.0 and rng.chance(clampf(pow(r_ratio, 0.5) * 0.05 * horde_rate * (1.0 + float(state.stats.get("drift_rate", 0.0))), 0.0, 0.2)):
			# Drawn to ports still lit up: prefer harbours the dead haven't reached yet
			var fresh: Array = sea_links.filter(func(l): return float(state.regions[str(l)].get("risen", 0.0)) < 1.0 					and float(state.regions[str(l)]["unexposed"]) + float(state.regions[str(l)]["recovered"]) >= 1.0)
			var s_target: String = str(rng.pick(fresh if not fresh.is_empty() else sea_links))
			var srs: Dictionary = state.regions[s_target]
			var s_living: float = float(srs["unexposed"]) + float(srs["recovered"])
			if not pending.has(rid + ">" + s_target) and s_living * pn >= 50.0 and float(srs.get("risen", 0.0)) < s_living 					and rng.chance(0.25 if not bool(srs["sea_open"]) else 0.6):
				var sn: float = clampf(risen * 0.0005, 2.0, maxf(2.0, float(srs["pop"]) * 0.00005))
				rs["risen"] = maxf(0.0, float(rs["risen"]) - sn)
				risen = float(rs["risen"])
				_queue_arrival(rid, s_target, "horde", drift_ticks, {"risen": sn, "by_sea": true})
				pending[rid + ">" + s_target] = true
		var links: Array = r_def["land_links"]
		if links.is_empty():
			continue
		if not rng.chance(clampf(pow(r_ratio, 0.5) * 0.45 * horde_rate, 0.0, 0.7)):
			continue
		var target_id: String = str(rng.pick(links))
		if pending.has(rid + ">" + target_id):
			continue
		var trs: Dictionary = state.regions[target_id]
		var t_def: Dictionary = data.region_by_id[target_id]
		var t_living: float = float(trs["unexposed"]) + float(trs["recovered"])
		# Hordes drift toward the living: skip countries already emptied or already overrun
		if t_living * pn < 50.0 or float(trs.get("risen", 0.0)) > t_living * 3.0:
			continue
		# Walls and soldiers: a sealed, well-defended border turns most hordes back
		var defence: float = 0.0
		if not bool(trs["land_open"]):
			defence += 0.35
		if int(trs.get("govt_stage", 0)) < 7:
			defence += 0.40 * float(t_def["infrastructure"]) * float(trs["response_level"])
		if not rng.chance(clampf(1.0 - defence + 0.15 * (horde_rate - 1.0) + 0.3 * r_ratio, 0.08, 1.0)):
			continue
		var n: float = clampf(risen * 0.004, 2.0, maxf(2.0, float(trs["pop"]) * 0.0004))
		rs["risen"] = maxf(0.0, risen - n)
		_queue_arrival(rid, target_id, "horde", march_ticks, {"risen": n})
		pending[rid + ">" + target_id] = true


func _horde_news(from_id: String, to_id: String, by_sea: bool = false) -> void:
	var trs: Dictionary = state.regions[to_id]
	trs["horde_announced"] = true
	var t_def: Dictionary = data.region_by_id[to_id]
	var cnt: int = int(state.milestones_triggered.get("horde_news_count", 0))
	if cnt >= 4 and int(t_def["label_tier"]) != 1:
		return
	if cnt >= 8:
		return
	state.milestones_triggered["horde_news_count"] = cnt + 1
	if by_sea:
		_add_news("collapse", "GHOST SHIP", _fmt_template("ghost_ship", {"region": data.news_name(to_id), "from": data.news_name(from_id)}), to_id)
	else:
		_add_news("collapse", "HORDE AT THE BORDER", _fmt_template("horde_crossing", {"region": data.news_name(to_id), "from": data.news_name(from_id)}), to_id)


## Head counts are measured against today's world: in a 1.8 billion world each person counts ~4.5x.
func _pop_norm() -> float:
	return data.ref_world_pop / maxf(1.0, state.total_pop) if state.total_pop > 0.0 else 1.0


func _queue_arrival(from_id: String, to_id: String, mode: String, duration_ticks: int, extra: Dictionary = {}) -> void:
	var aid: int = state.next_arrival_id
	state.next_arrival_id += 1
	var a: Dictionary = {
		"id": aid,
		"from_id": from_id,
		"to_id": to_id,
		"mode": mode,
		"depart_tick": state.tick,
		"arrive_tick": state.tick + duration_ticks,
	}
	a.merge(extra)
	state.arrivals.append(a)
	_emit({"type": "departure", "from_id": from_id, "to_id": to_id, "mode": mode})


func _launch_spore_volley(count: int, prefer_islands: bool) -> int:
	var unreached: Array = _get_unreached_regions()
	if unreached.is_empty():
		return 0
	var sources: Array = []
	for rid in state.regions.keys():
		if float(state.regions[rid]["active"]) >= 1.0:
			sources.append(rid)
	if sources.is_empty():
		sources.append(state.starting_region_id)

	var islands: Array = []
	var mainland: Array = []
	for rid in unreached:
		if bool(data.region_by_id[rid]["is_island"]):
			islands.append(rid)
		else:
			mainland.append(rid)

	var launched: int = 0
	for _i in range(count):
		var target: String = ""
		if prefer_islands and not islands.is_empty():
			var idx: int = rng.range_int(0, islands.size() - 1)
			target = str(islands[idx])
			islands.remove_at(idx)
		elif not islands.is_empty() and not mainland.is_empty():
			if rng.chance(0.45):
				var idx: int = rng.range_int(0, islands.size() - 1)
				target = str(islands[idx])
				islands.remove_at(idx)
			else:
				var idx2: int = rng.range_int(0, mainland.size() - 1)
				target = str(mainland[idx2])
				mainland.remove_at(idx2)
		elif not islands.is_empty():
			var idx3: int = rng.range_int(0, islands.size() - 1)
			target = str(islands[idx3])
			islands.remove_at(idx3)
		elif not mainland.is_empty():
			var idx4: int = rng.range_int(0, mainland.size() - 1)
			target = str(mainland[idx4])
			mainland.remove_at(idx4)
		else:
			break
		var src: String = str(rng.pick(sources))
		_queue_arrival(src, target, "spore", 16)
		launched += 1
	return launched


func _get_unreached_regions() -> Array:
	var pending: Dictionary = {}
	for arr in state.arrivals:
		pending[str(arr["to_id"])] = true
	var out: Array = []
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		if int(state.regions[rid]["first_exposed_tick"]) < 0 and not pending.has(rid):
			out.append(rid)
	return out


func _aggregate_globals() -> void:
	var unexp: float = 0.0
	var act: float = 0.0
	var col: float = 0.0
	var rec: float = 0.0
	var ris: float = 0.0
	var reached: int = 0
	var act_regions: int = 0
	var col_regions: int = 0
	for r_def in data.regions:
		var rs: Dictionary = state.regions[r_def["id"]]
		unexp += float(rs["unexposed"])
		act += float(rs["active"])
		col += float(rs["collapsed"])
		rec += float(rs["recovered"])
		ris += float(rs.get("risen", 0.0))
		if int(rs["first_exposed_tick"]) >= 0:
			reached += 1
		if float(rs["active"]) >= 0.5:
			act_regions += 1
		if float(rs["collapsed"]) / float(rs["pop"]) >= 0.72:
			col_regions += 1

	state.global_unexposed = unexp
	state.global_active = act
	state.global_collapsed = col
	state.global_recovered = rec
	state.global_risen = ris
	state.regions_reached = reached
	state.regions_active = act_regions
	state.regions_collapsed = col_regions
	state.peak_global_active = maxf(state.peak_global_active, act)

	# Determine visual progression stage cleanly from actual game state
	if state.research_deployed:
		state.global_stage = "decline_recovery"
	elif reached >= 24 or (act + col) / maxf(1.0, state.total_pop) >= 0.16:
		state.global_stage = "global_wave"
	elif reached >= 2 or not state.arrivals.is_empty():
		state.global_stage = "international_arrival"
	elif act >= 500.0:
		state.global_stage = "local_growth"
	else:
		state.global_stage = "initial_hotspot"


## Plain-language reasons a country isn't (or is barely) infected. Static so the map can call it with the shared state.
static func explain_blockers(d: SimData, st: SimState, rid: String) -> Array:
	var out: Array = []
	var r_def: Dictionary = d.region_by_id.get(rid, {})
	var rs: Dictionary = st.regions.get(rid, {})
	if r_def.is_empty() or rs.is_empty():
		return out
	var s: Dictionary = st.stats
	var pn: float = d.ref_world_pop / maxf(1.0, st.total_pop)
	var reached: bool = int(rs["first_exposed_tick"]) >= 0
	if not reached:
		var any_land: bool = false
		for lid in r_def["land_links"]:
			if float(st.regions[str(lid)]["active"]) >= 1.0:
				any_land = true
				break
		var any_air: bool = false
		for lid in r_def["air_links"]:
			if float(st.regions[str(lid)]["active"]) * pn >= 2000.0:
				any_air = true
				break
		var any_sea: bool = false
		for lid in r_def["sea_links"]:
			if float(st.regions[str(lid)]["active"]) * pn >= 2000.0:
				any_sea = true
				break
		if bool(r_def["has_air_hub"]) and not bool(rs["air_open"]): out.append("Airports closed")
		if bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"]): out.append("Ports closed")
		if not (r_def["land_links"] as Array).is_empty() and not bool(rs["land_open"]): out.append("Borders closed")
		if (r_def["land_links"] as Array).is_empty() and not any_air and not any_sea:
			out.append("Island with no infected ships yet" if not bool(d.era.get("flights", true)) else "Island with no infected flights or ships yet")
		elif not any_land and not any_air and not any_sea:
			out.append("No infected neighbours or routes yet")
	var clim: String = str(r_def["climate"])
	var fit: float = 1.0
	var clim_lbl: String = ""
	if clim == "polar":
		fit = clampf(0.22 + float(s.get("polar_adapt", 0.3)) * 0.88, 0.2, 1.25)
		clim_lbl = "Cold climate"
	elif clim == "arid":
		fit = clampf(0.28 + float(s.get("arid_adapt", 0.3)) * 0.84, 0.25, 1.25)
		clim_lbl = "Hot, dry climate"
	elif clim == "tropical":
		fit = clampf(0.45 + float(s.get("tropical_adapt", 0.4)) * 0.72, 0.38, 1.25)
		clim_lbl = "Humid climate"
	elif clim == "maritime":
		fit = clampf(0.54 + float(s.get("sea_affinity", 1.0)) * 0.35, 0.45, 1.25)
		clim_lbl = "Maritime climate"
	if clim_lbl != "" and fit < 0.85:
		out.append("%s: spreads %d%% slower" % [clim_lbl, int(round((1.0 - fit) * 100.0))])
	var infra: float = float(r_def["infrastructure"])
	var res: float = maxf(0.24, 1.0 - maxf(0.0, infra - float(s.get("infra_pierce", 0.15))) * 0.78)
	if res < 0.8:
		out.append("Good healthcare: spreads %d%% slower" % int(round((1.0 - res) * 100.0)))
	if reached and float(rs.get("front", 1.0)) < 0.98:
		var g: int = int(rs.get("govt_stage", 0))
		if g >= 3 and g < 7:
			out.append("Quarantine is holding the outbreak back")
	return out


func _day_of_year() -> int:
	return (72 + state.get_day()) % 365 # campaign starts on 14 March


## Seasonal transmission: winter peaks in each hemisphere (about +/-20%), weak swing in the tropics.
func _season_mult(uv_v: float) -> float:
	var lat: float = 82.5 - uv_v * 139.0
	var doy: float = float(_day_of_year())
	var amp: float = 0.20 * clampf((absf(lat) - 12.0) / 25.0, 0.15, 1.0)
	var peak: float = 15.0 if lat >= 0.0 else 196.0
	return 1.0 + amp * cos(TAU * (doy - peak) / 365.0)


## How well a country follows its own rules: base compliance minus misinformation that grows after discovery.
func _compliance_now(rid: String, r_def: Dictionary) -> float:
	var h1: float = float(abs(hash(rid + "comply")) % 1000) / 1000.0
	var h2: float = float(abs(hash(rid + "rumour")) % 1000) / 1000.0
	var base: float = clampf(0.30 + 0.45 * float(r_def["response_capacity"]) + 0.25 * h1, 0.30, 0.95)
	# Modern day: people are tired of rules, so misinformation bites harder; a viral conspiracy makes it worse
	var misinfo: float = (0.10 + 0.35 * h2) * float(data.era.get("fatigue_mult", 1.0))
	if str(state.active_world_event.get("id", "")) == "viral_conspiracy":
		misinfo += 0.30
	var since: float = 0.0
	if state.milestones_triggered.has("discovered_tick"):
		since = float(state.tick - int(state.milestones_triggered["discovered_tick"])) / 6.0
	return clampf(base * (1.0 - misinfo * clampf(since / 120.0, 0.0, 1.0)), 0.15, 0.95)


## A bloc holds together while its lead country functions; once the lead collapses it splits for good.
func _bloc_intact(bloc: Dictionary) -> bool:
	var key: String = "bloc_split_" + str(bloc["id"])
	if state.milestones_triggered.has(key):
		return false
	var lead_id: String = str(bloc["lead"])
	var lrs: Dictionary = state.regions.get(lead_id, {})
	if lrs.is_empty():
		return false
	var alive: float = 1.0 - float(lrs["collapsed"]) / maxf(1.0, float(lrs["pop"]))
	if alive < 0.5 or int(lrs.get("govt_stage", 0)) >= 7:
		state.milestones_triggered[key] = true
		# the first break-up is headlined; later ones are grouped into one line (_flush_collapse_news)
		if not state.milestones_triggered.has("bloc_news"):
			state.milestones_triggered["bloc_news"] = true
			_add_news("collapse", "ALLIANCE SPLIT", _fmt_template("bloc_split", {"bloc": "the " + str(bloc["name"]), "region": data.news_name(lead_id)}), lead_id)
		else:
			var bpend: Array = state.milestones_triggered.get("bloc_pending", [])
			bpend.append([str(bloc["name"]), lead_id])
			state.milestones_triggered["bloc_pending"] = bpend
		return false
	return true


# Sets the Cure back by a percentage of the current requirement (abilities, mutations, Cure bubbles).
func _rollback_cure(pct: float) -> void:
	var req: float = maxf(1.0, state.cure_requirement if state.cure_requirement > 0.0 else _compute_cure_requirement())
	state.research_points = maxf(0.0, state.research_points - pct / 100.0 * req)
	state.research_progress = clampf(state.research_points / req * 100.0, 0.0, 100.0)


func _compute_cure_requirement() -> float:
	## Cure requirement grows with plague complexity: every evolved trait (symptoms most) makes it harder.
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var complexity: float = 0.0
	for nid in state.owned_upgrades.keys():
		var node: Dictionary = data.upgrade_by_id.get(nid, {})
		if node.is_empty():
			continue
		# Free mutations count for less than traits the player chose
		var w: float = 0.4 if str(state.owned_upgrades[nid].get("origin", "")) == "mutated" else 1.0
		match str(node.get("category", "abilities")):
			"symptoms": complexity += 0.075 * w
			"transmission": complexity += 0.045 * w
			"undeath": complexity += 0.02 * w   # the dead are studied less than the sick
			_: complexity += 0.035 * w
	return float(diff.get("cure_requirement_base", 100.0)) * (1.0 + minf(complexity, 1.5))


func _step_research() -> void:
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var sal: float = float(state.stats["salience"])
	var vir: float = float(state.stats["virulence"])
	var dampen: float = float(state.stats["research_dampen"])
	var aw_thresh: float = float(diff.get("detection_salience_threshold", 10.0)) * 10.0 * float(state.stats.get("detection_mult", 1.0)) * float(data.era.get("detection_mult", 1.0))

	var affected_ratio: float = (state.global_active + state.global_collapsed) / maxf(1.0, state.total_pop)
	var collapse_ratio: float = (state.global_collapsed + state.global_risen) / maxf(1.0, state.total_pop)
	var reached_r: float = float(state.regions_reached) / maxf(1.0, float(data.regions.size()))
	state.cure_requirement = _compute_cure_requirement()

	# --- Detection: global awareness meter fed by every country's doctors ---
	# Visible symptoms on a large infected base are noticed within days; a truly symptomless,
	# harmless plague can stay hidden (it just can't win, because nobody dies).
	if not state.research_discovered:
		var has_visible_signs: bool = (sal > 0.05 or vir > 0.05 or state.global_collapsed >= 1.0)
		var gain_day: float = 0.0
		if has_visible_signs:
			var vis: float = sal + vir * 0.8
			var log_ref: float = log(3.0e7)
			var pn_d: float = _pop_norm()
			for r_def in data.regions:
				var rs: Dictionary = state.regions[str(r_def["id"])]
				if float(rs["active"]) < 1.0 and float(rs["collapsed"]) < 1.0 and float(rs.get("risen", 0.0)) < 1.0:
					continue
				var act: float = float(rs["active"]) * pn_d
				var dead: float = float(rs["collapsed"]) * pn_d
				var walking: float = float(rs.get("risen", 0.0)) * pn_d
				var watch: float = (0.35 + 0.65 * float(r_def["response_capacity"])) * (0.62 + 0.38 * float(rs.get("test_rate", 0.3)))
				if walking >= 1.0:
					gain_day += watch * clampf(log(1.0 + walking) / log(1000.0), 0.0, 1.5) * 7.0
				var f: float = clampf(log(1.0 + act) / log_ref, 0.0, 1.25)
				gain_day += watch * vis * pow(f, 1.5) * 1.05
				if dead >= 1.0:
					gain_day += watch * clampf(log(1.0 + dead) / log(10000.0), 0.0, 1.5) * 4.0
		elif state.difficulty_id in ["tactical", "apex"] and affected_ratio >= (0.65 if state.difficulty_id == "tactical" else 0.42):
			# Routine blood screenings eventually find even silent carriers on Brutal+
			gain_day = aw_thresh * (0.010 if state.difficulty_id == "tactical" else 0.02)
		state.awareness_rate_per_day = gain_day
		state.awareness = minf(aw_thresh, state.awareness + gain_day / 6.0)
		if state.awareness >= aw_thresh and gain_day > 0.0:
			state.research_discovered = true
			state.milestones_triggered["discovered_tick"] = state.tick
			if has_visible_signs:
				_add_news("alert", "DISEASE DISCOVERED", _fmt_template("detected", {}), "")
			else:
				if float(data.era.get("old_world", 0.0)) > 0.5:
					_add_news("alert", "ARMY MEDICAL BOARD", "Army doctors examining demobilised men have found %s in soldiers who show no symptoms." % state.strain_name, "")
				else:
					_add_news("alert", "ROUTINE CHECKUP", "A routine blood screening turned up traces of %s in people with no symptoms." % state.strain_name, "")
			SimFlavor.on_discovered(self)   # the press picks a nickname; its headline follows in a few days
			_emit({"type": "discovered"})

	if not state.research_discovered:
		state.research_rate_per_day = 0.0
		state.cure_eta_days = -1.0
		return

	# --- Funding: each country's labs, scaled by survivors, response and order ---
	# World mobilisation: as the world's death toll climbs, even countries with no cases of their own fund
	# the Cure harder. Every lab's engagement floor rises from 30% to cure_mobilise_cap by the time
	# cure_mobilise_dead of humanity has died, so a slow plague can't keep the Cure underfunded just by
	# killing in a few countries while the rest of the world hasn't noticed it yet.
	# A difficulty may set its own cure_mobilise_cap / cure_mobilise_dead; otherwise the global keys apply.
	var mob_dead: float = float(diff.get("cure_mobilise_dead", data.balance.get("cure_mobilise_dead", 0.0)))
	var mob_cap: float = maxf(0.30, float(diff.get("cure_mobilise_cap", data.balance.get("cure_mobilise_cap", 0.30))))
	var mob_t: float = clampf(collapse_ratio / mob_dead, 0.0, 1.0) if mob_dead > 0.0 else 0.0
	var engage_floor: float = lerpf(0.30, mob_cap, mob_t)
	var contrib_list: Array = []
	var total_power: float = 0.0
	var max_world_power: float = 0.0
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var pop: float = float(rs["pop"])
		var cap: float = float(r_def["response_capacity"]) * float(r_def["infrastructure"]) * (0.4 + 0.6 * clampf(pop / 80_000_000.0, 0.05, 2.5))
		max_world_power += cap
		var alive_frac: float = clampf(1.0 - ((float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop), 0.0, 1.0)
		if alive_frac <= 0.15 or int(rs.get("govt_stage", 0)) >= 7:
			rs["research_output"] = 0.0
			continue
		var engaged: float = maxf(0.30 + 0.70 * float(rs["response_level"]), engage_floor)
		var output: float = cap * pow(alive_frac, 2.2) * engaged
		output *= 0.75 + 0.25 * float(rs.get("eco_idx", 1.0))
		var bloc_r: Dictionary = data.bloc_of.get(rid, {})
		if not bloc_r.is_empty():
			output *= 1.12 if _bloc_intact(bloc_r) else 0.85
		rs["research_output"] = output
		total_power += output
		contrib_list.append({"region_id": rid, "name": r_def["name"], "output": output})

	contrib_list.sort_custom(func(a, b): return float(a["output"]) > float(b["output"]))
	state.research_top_contributors.clear()
	for i in range(mini(5, contrib_list.size())):
		var item: Dictionary = contrib_list[i]
		state.research_top_contributors.append({
			"region_id": item["region_id"],
			"name": item["name"],
			"share": snappedf(float(item["output"]) / maxf(0.001, total_power), 0.001),
		})

	if not state.research_mobilized:
		state.research_mobilized = true
		var leader_fallback: String = "Europe" if float(data.era.get("old_world", 0.0)) > 0.5 else "the World Health Organization"
		var leader_name: String = data.news_name(str(state.research_top_contributors[0]["region_id"])) if not state.research_top_contributors.is_empty() else leader_fallback
		_add_news("research", "CURE MOBILIZED", _fmt_template("research_started", {"leader": leader_name}), "")
		if not state.flavor.is_empty() and not state.research_top_contributors.is_empty():
			state.flavor["sci_rid"] = str(state.research_top_contributors[0]["region_id"])   # the Cure scientist works where this headline says
		_emit({"type": "research_started"})
	if mob_cap > 0.30 and mob_t >= 1.0 and not state.research_deployed and not state.milestones_triggered.has("world_mobilised"):
		state.milestones_triggered["world_mobilised"] = state.tick
		_add_news("research", "WORLD MOBILISED", _fmt_template("world_mobilised", {}), "")

	if state.research_deployed:
		state.research_rate_per_day = 0.0
		state.cure_eta_days = 0.0
		return

	# --- Priority: lethal, visible, widespread plagues get funded harder ---
	var priority: float = clampf(0.35 + sal * 0.010 + vir * 0.020 + collapse_ratio * 2.4 + affected_ratio * 0.45 + reached_r * 0.25, 0.25, 3.2)
	var diff_mult: float = float(diff.get("research_rate_mult", 1.0)) * float(data.era.get("research_rate_mult", 1.0))
	var summit_mult: float = 1.22 if str(state.active_world_event.get("id", "")) == "medical_summit" else 1.0
	var funding_ratio: float = total_power / maxf(1.0, max_world_power)
	var points_day: float = funding_ratio * priority * diff_mult * summit_mult * (1.0 - dampen) * float(diff.get("cure_points_k", 2.6))
	if state.dormancy_ticks > 0:
		points_day = 0.0 # Prion Dormancy: nothing new to study
	state.research_points = minf(state.cure_requirement, state.research_points + points_day / 6.0)
	state.research_progress = clampf(state.research_points / maxf(1.0, state.cure_requirement) * 100.0, 0.0, 100.0)
	state.research_rate_per_day = points_day / maxf(1.0, state.cure_requirement) * 100.0
	var remaining: float = maxf(0.0, state.cure_requirement - state.research_points)
	state.cure_eta_days = remaining / points_day if points_day > 0.0001 else -1.0

	# Research milestones & deployment
	var leader: String = data.news_name(str(state.research_top_contributors[0]["region_id"])) if not state.research_top_contributors.is_empty() else "the leading labs"
	for m_val in [25, 50, 75, 90, 100]:
		if state.research_progress >= float(m_val) - 0.0001 and not state.research_milestones_hit.has(m_val):
			state.research_milestones_hit.append(m_val)
			var key: String = "research_%d" % m_val
			_add_news("research", "CURE %d%%" % m_val, _fmt_template(key, {"leader": leader}), "")
			_emit({"type": "research_milestone", "percent": m_val})
			if m_val == 100:
				state.research_deployed = true
				state.research_progress = 100.0
				state.cure_deploy_ticks = 0
				state.cure_eta_days = 0.0
				_emit({"type": "countermeasure_deployed"})

	# Blue Cure bubbles spawn at the top research hubs: popping one sets that research back
	if state.tick % 72 == 0 and not state.research_top_contributors.is_empty() and rng.chance(0.65):
		var pick_idx: int = rng.range_int(0, mini(2, state.research_top_contributors.size() - 1))
		_spawn_collectible("disruptor", str(state.research_top_contributors[pick_idx]["region_id"]), 1)


func _step_collectibles() -> void:
	# Expire old bubbles
	var kept: Array = []
	for c in state.collectibles:
		if state.tick < int(c["expire_tick"]):
			kept.append(c)
	state.collectibles = kept

	# Orange DNA bubbles spawn in proportion to the outbreak's daily growth in infections and deaths
	if state.tick % 6 != 0:
		return
	var aff_now: float = state.global_active + state.global_collapsed
	var d_aff: float = maxf(0.0, aff_now - state.dna_prev_affected) * _pop_norm()
	var d_dead: float = maxf(0.0, state.global_collapsed - state.dna_prev_dead) * _pop_norm()
	state.dna_prev_affected = aff_now
	state.dna_prev_dead = state.global_collapsed
	if state.regions_active <= 0 or state.research_deployed:
		return
	var chance: float = 0.01 + 0.065 * clampf(log(1.0 + d_aff) / log(1.0e8), 0.0, 1.0) + 0.04 * clampf(log(1.0 + d_dead) / log(1.0e7), 0.0, 1.0)
	if rng.chance(clampf(chance, 0.0, 0.11)):
		var active_ids: Array = []
		for r_def in data.regions:
			var rid: String = str(r_def["id"])
			if float(state.regions[rid]["active"]) >= 1.0:
				active_ids.append(rid)
		if not active_ids.is_empty():
			_spawn_collectible("surge", str(rng.pick(active_ids)), rng.range_int(2, 3))


func _step_world_events() -> void:
	# Expire active global event when duration elapses
	if not state.active_world_event.is_empty():
		if state.tick >= int(state.active_world_event.get("end_tick", 0)):
			state.active_world_event = {}
		return

	if state.research_deployed or state.get_day() < 30:
		return
	if state.tick < state.next_world_event_tick:
		return

	state.next_world_event_tick = state.tick + rng.range_int(280, 460)
	var doy: int = _day_of_year()
	var candidates: Array = []
	if doy >= 152 and doy <= 243:
		candidates.append("heatwave")
	elif doy <= 59 or doy >= 335:
		candidates.append("polar_vortex")

	# Aviation Expo eligible if at least one major open airport hub exists
	var open_air_hubs: Array = []
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		if int(r_def["label_tier"]) == 1 and bool(r_def["has_air_hub"]) and bool(state.regions[rid]["air_open"]):
			open_air_hubs.append(r_def)
	if not open_air_hubs.is_empty():
		candidates.append("aviation_expo")
	var era_events: Array = data.era.get("events", [])
	if "holiday_rush" in era_events and not open_air_hubs.is_empty():
		candidates.append("holiday_rush")
	if "viral_conspiracy" in era_events and state.research_discovered:
		candidates.append("viral_conspiracy")
	var troop_ports: Array = []
	if "troopships" in era_events:
		for r_def in data.regions:
			var rid2: String = str(r_def["id"])
			# The nations with armies overseas to bring home in 1919
			if rid2 in ["gbr", "fra", "usa", "can", "aus", "nzl", "ind", "ita", "zaf", "bel", "prt"] and bool(r_def["has_sea_hub"]) and bool(state.regions[rid2]["sea_open"]) and not (r_def["sea_links"] as Array).is_empty():
				troop_ports.append(r_def)
		if not troop_ports.is_empty():
			candidates.append("troopships")

	if state.owned_upgrades.has("tr_bird_1") or state.owned_upgrades.has("tr_bird_2"):
		candidates.append("bird_migration")
	if state.research_mobilized and not state.research_deployed:
		candidates.append("medical_summit")
	# Era crowd events (data/events/flavor_text.json): one candidate at most, its host chosen by hash, not RNG
	var crowd: Dictionary = SimFlavor.crowd_event(self)
	if not crowd.is_empty():
		candidates.append("crowd")

	if candidates.is_empty():
		return
	var ev_id: String = str(rng.pick(candidates))
	var ev: Dictionary = {}
	if ev_id == "crowd":
		ev = crowd
		SimFlavor.crowd_started(self, crowd)
	elif ev_id == "holiday_rush":
		ev = {
			"id": "holiday_rush",
			"title": "HOLIDAY RUSH",
			"desc": "Record crowds are flying home for the holidays. Flights everywhere are packed for 25 days.",
			"region_id": "",
			"end_tick": state.tick + 150,
		}
	elif ev_id == "viral_conspiracy":
		ev = {
			"id": "viral_conspiracy",
			"title": "VIRAL CONSPIRACY",
			"desc": "A video calling %s a hoax has been watched a billion times. People everywhere ignore the rules for 30 days." % state.strain_name,
			"region_id": "",
			"end_tick": state.tick + 180,
		}
	elif ev_id == "troopships":
		var port: Dictionary = rng.pick(troop_ports)
		ev = {
			"id": "troopships",
			"title": "TROOPSHIPS HOME",
			"desc": "%s is bringing its soldiers home. Ships out of its ports are packed for 35 days." % data.news_name(str(port["id"])),
			"region_id": str(port["id"]),
			"end_tick": state.tick + 210,
		}
	elif ev_id == "aviation_expo":
		var hub: Dictionary = rng.pick(open_air_hubs)
		ev = {
			"id": "aviation_expo",
			"title": "AIR SHOW",
			"desc": "%s is hosting a huge air show. Flights out of it are packed for 35 days." % data.news_name(str(hub["id"])),
			"region_id": str(hub["id"]),
			"end_tick": state.tick + 210,
		}
	elif ev_id == "heatwave":
		ev = {
			"id": "heatwave",
			"title": "HEATWAVE",
			"desc": "Record heat across hot countries. Heat-resistant plagues spread faster there for 40 days.",
			"region_id": "",
			"end_tick": state.tick + 240,
		}
	elif ev_id == "polar_vortex":
		ev = {
			"id": "polar_vortex",
			"title": "DEEP FREEZE",
			"desc": "A brutal cold snap hits the north. Cold-resistant plagues spread faster there for 40 days.",
			"region_id": "",
			"end_tick": state.tick + 240,
		}
	elif ev_id == "bird_migration":
		ev = {
			"id": "bird_migration",
			"title": "BIRD MIGRATION",
			"desc": "Huge flocks are crossing borders. Bird-borne spread is up 55% for 35 days.",
			"region_id": "",
			"end_tick": state.tick + 210,
		}
	elif ev_id == "medical_summit":
		ev = {
			"id": "medical_summit",
			"title": "MEDICAL SUMMIT",
			"desc": "The top labs are sharing their data. Cure research is 22% faster for 30 days.",
			"region_id": str(state.research_top_contributors[0]["region_id"]) if not state.research_top_contributors.is_empty() else "",
			"end_tick": state.tick + 180,
		}

	if not ev.is_empty():
		if ev_id != "crowd":
			ev["desc"] = SimFlavor.world_event_text(self, ev)   # the era's wording, varied each time (text only)
		state.active_world_event = ev
		_add_news("world_event", str(ev["title"]), str(ev["desc"]), str(ev["region_id"]))
		_emit({"type": "world_event", "event": ev})


func _spawn_collectible(kind: String, region_id: String, value: int) -> void:
	var max_c: int = int(data.balance.get("collectible_max_active", 4))
	if state.collectibles.size() >= max_c:
		return
	var r_def: Dictionary = data.region_by_id.get(region_id, {})
	if r_def.is_empty():
		return
	var districts: Array = r_def.get("districts", [])
	var uv: Array = r_def["uv_center"]
	if not districts.is_empty():
		var d_idx: int = rng.range_int(0, mini(3, districts.size() - 1))
		uv = [districts[d_idx][0], districts[d_idx][1]]
	var cid: int = state.next_collectible_id
	state.next_collectible_id += 1
	var lifetimes: Dictionary = data.balance.get("collectible_lifetimes", {})
	var life: int = int(lifetimes.get(kind, data.balance.get("collectible_lifetime_ticks", 48)))
	var item: Dictionary = {
		"id": cid,
		"kind": kind,
		"region_id": region_id,
		"value": value,
		"uv_x": float(uv[0]),
		"uv_y": float(uv[1]),
		"spawn_tick": state.tick,
		"expire_tick": state.tick + life,
	}
	state.collectibles.append(item)
	_emit({"type": "collectible_spawned", "item": item})


func _flush_collapse_news() -> void:
	# Alliances that broke up since the last flush (the first one was headlined on its own)
	var bpend: Array = state.milestones_triggered.get("bloc_pending", [])
	if not bpend.is_empty():
		state.milestones_triggered["bloc_pending"] = []
		if bpend.size() == 1:
			_add_news("collapse", "ALLIANCE SPLIT", _fmt_template("bloc_split", {"bloc": "the " + str(bpend[0][0]), "region": data.news_name(str(bpend[0][1]))}), str(bpend[0][1]))
		else:
			var bnames: PackedStringArray = []
			for b in bpend:
				bnames.append("the " + str(b[0]))
			_add_news("collapse", "ALLIANCE SPLIT", _fmt_template("bloc_split_more", {"n": SimFlavor._num_word(bnames.size()), "list": _name_list(bnames)}), str(bpend[0][1]))
	# Countries the Cure has cleared, after the first few (headlined one by one): gathered for up to a week, so a
	# run of good news reads as a few lines, not one every other day
	var rpend: Array = state.milestones_triggered.get("recovered_pending", [])
	if rpend.size() >= 4 or (not rpend.is_empty() and state.tick - int(state.milestones_triggered.get("recovered_pending_tick", 0)) >= 42):
		state.milestones_triggered["recovered_pending"] = []
		var rnames: PackedStringArray = []
		for rid in rpend:
			rnames.append(data.news_name(str(rid)))
		if rnames.size() == 1:
			_add_news("recovery", "NATION CURED", _fmt_template("recovered_more_one", {"region": rnames[0]}), str(rpend[0]))
		else:
			_add_news("recovery", "NATIONS CURED", _fmt_template("recovered_more", {"n": SimFlavor._num_word(rnames.size()), "list": _name_list(rnames)}), str(rpend[0]))
	var pend: Array = state.milestones_triggered.get("collapse_pending", [])
	if pend.is_empty():
		return
	state.milestones_triggered["collapse_pending"] = []
	var names: PackedStringArray = []
	for rid in pend:
		names.append(data.news_name(str(rid)))
	if names.size() == 1:
		_add_news("collapse", "NATION COLLAPSED", _fmt_template("collapse_more_one", {"region": names[0]}), str(pend[0]))
		return
	_add_news("collapse", "NATIONS COLLAPSING", _fmt_template("collapse_more", {"n": SimFlavor._num_word(names.size()), "list": _name_list(names)}), str(pend[0]))


## "A", "A and B", "A, B and C", "A, B, C and one other", "A, B, C and four others" (news lists name three at most).
func _name_list(names: PackedStringArray) -> String:
	if names.size() <= 3:
		if names.size() <= 1:
			return names[0] if names.size() == 1 else ""
		return ", ".join(names.slice(0, names.size() - 1)) + " and " + names[names.size() - 1]
	var rest: int = names.size() - 3
	return ", ".join(names.slice(0, 3)) + (" and one other" if rest == 1 else " and %s others" % SimFlavor._num_word(rest))


func _step_milestones_and_news() -> void:
	if state.tick % 12 == 11:
		_flush_collapse_news()  # every two days, so late-game collapses read as one line
	var total_n: int = data.regions.size()
	var checks: Array = [
		[15, "reach_10", "CONTINENTAL SPREAD"],
		[55, "reach_25", "GLOBAL PANDEMIC"],
		[125, "reach_45", "WORLD SATURATION"],
		[total_n, "reach_all", "NO SAFE HARBOURS"],
	]
	for chk in checks:
		var req: int = int(chk[0])
		var key: String = str(chk[1])
		var title: String = str(chk[2])
		if state.regions_reached >= req and not state.milestones_triggered.has(key):
			state.milestones_triggered[key] = true
			_add_news("milestone", title, _fmt_template(key, {}), "")
			# Milestone MP reward!
			var reward: int = 6 if req < 45 else (8 if req < 100 else 10)
			dna_stats["milestone"] = int(dna_stats.get("milestone", 0)) + reward
			state.mp += reward
			state.total_mp_earned += reward
			_emit({"type": "milestone_reward", "title": title, "mp": reward})

	if state.archetype_id == "revenant" and state.tick % 6 == 3:
		_step_risen_news()

	# Early-game DNA drip for the first few hundred cases (before bubbles take over the economy)
	var total_aff: float = state.global_active + state.global_collapsed
	var early_tiers: Array = [25.0, 250.0, 2500.0]
	for pi in range(early_tiers.size()):
		var pkey: String = "pop_m_%d" % pi
		if total_aff >= float(early_tiers[pi]) and not state.milestones_triggered.has(pkey):
			state.milestones_triggered[pkey] = true
			state.mp += 2
			state.total_mp_earned += 2

	# Periodic atmospheric/ambient news headline (avoiding immediate repeats)
	if state.tick >= state.next_ambient_news_tick:
		state.next_ambient_news_tick = state.tick + rng.range_int(66, 108)
		var suffix: String = str(data.era.get("news_pool", ""))
		var nt: Dictionary = data.news_templates
		var pool: Array = nt.get("ambient" + suffix, nt.get("ambient", []))
		var hum: Array = nt.get("humorous" + suffix, nt.get("humorous", []))
		var phase: String = _ambient_phase()
		if phase != "":
			# once the world knows, everyday life is the outbreak, and the filler follows how bad it has got
			# (crisis, grim, end, or cure once it is out). Text only: the RNG draws below are the same.
			pool = nt.get("ambient_" + phase + suffix, nt.get("ambient_crisis" + suffix, nt.get("ambient_crisis", pool)))
			var hum_p: Array = nt.get("humorous_" + phase + suffix, nt.get("humorous_crisis" + suffix, []))
			if not hum_p.is_empty():
				hum = hum_p
		if not hum.is_empty() and rng.chance(0.18):
			var txt: String = str(rng.pick(hum))
			_add_news("ambient", "NEWS", _fresh_line(hum, txt), "")
		elif not pool.is_empty():
			var idx: int = rng.range_int(0, pool.size() - 1)
			if idx == state.last_news_index:
				idx = (idx + 1) % pool.size()
			state.last_news_index = idx
			_add_news("ambient", "NEWS", _fresh_line(pool, str(pool[idx])), "")


## The picked line, or the next one in its pool that hasn't run in the recent news: filler headlines never
## repeat within the last ~12 stories. No extra RNG draws, so runs stay deterministic.
## Revenant headlines: the first body to get up, the risen passing a million, the dead outnumbering the living
## somewhere, and armies clearing streets. Once a day; no RNG (the country with the most risen is named).
func _step_risen_news() -> void:
	var pn: float = _pop_norm()
	var most_rid: String = ""
	var most_r: float = 0.0
	var most_share_rid: String = ""
	var most_share: float = 0.0
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var rz: float = float(rs.get("risen", 0.0))
		if rz > most_r:
			most_r = rz
			most_rid = rid
		var living: float = float(rs["unexposed"]) + float(rs["active"]) + float(rs["recovered"])
		if int(r_def["label_tier"]) == 1 and rz * pn > 1.0e6 and rz > living and rz / float(rs["pop"]) > most_share:
			most_share = rz / float(rs["pop"])
			most_share_rid = rid
	if most_rid == "":
		return
	if not state.milestones_triggered.has("first_risen") and state.global_risen >= 1.0:
		state.milestones_triggered["first_risen"] = state.tick
		_add_news("alert", "THE DEAD ARE WALKING", _fmt_template("first_risen", {"region": data.news_name(most_rid)}), most_rid)
		_emit({"type": "first_risen", "region_id": most_rid})
	if not state.milestones_triggered.has("risen_million") and state.global_risen * pn >= 1.0e6:
		state.milestones_triggered["risen_million"] = state.tick
		_add_news("collapse", "A MILLION WALKING DEAD", _fmt_template("risen_million", {}), "")
	if most_share_rid != "" and not state.milestones_triggered.has("risen_many"):
		state.milestones_triggered["risen_many"] = state.tick
		_add_news("collapse", "THE DEAD OUTNUMBER THE LIVING", _fmt_template("risen_many", {"region": data.news_name(most_share_rid)}), most_share_rid)
	# Armies fight back: one headline the first time a big, organised country is clearing its risen
	if not state.milestones_triggered.has("risen_purge") and state.risen_destroyed * pn >= 2.0e5:
		var best: String = ""
		var best_v: float = 0.0
		for r_def2 in data.regions:
			var rs2: Dictionary = state.regions[str(r_def2["id"])]
			var v: float = float(rs2.get("risen", 0.0)) * float(r_def2["infrastructure"]) * float(rs2["response_level"])
			if int(r_def2["label_tier"]) == 1 and int(rs2.get("govt_stage", 0)) < 7 and v > best_v:
				best_v = v
				best = str(r_def2["id"])
		if best != "":
			state.milestones_triggered["risen_purge"] = state.tick
			_add_news("response", "STREETS CLEARED", _fmt_template("risen_purge", {"region": data.news_name(best)}), best)


func _fresh_line(pool: Array, picked: String) -> String:
	var recent: Dictionary = {}
	for i in range(state.event_log.size() - 1, maxi(-1, state.event_log.size() - 40), -1):
		var ev: Dictionary = state.event_log[i]
		if str(ev.get("kind", "")) == "ambient":
			recent[str(ev.get("text", ""))] = true
			if recent.size() >= 12:
				break
	if not recent.has(picked) or pool.size() <= 1:
		return picked
	var start: int = maxi(0, pool.find(picked))
	for k in range(1, pool.size()):
		var cand: String = str(pool[(start + k) % pool.size()])
		if not recent.has(cand):
			return cand
	return picked


## Which filler pool fits the world right now: "" before the disease is known, then crisis, grim (a tenth of
## humanity dead), end (most of it), or cure (the Cure is out and most people are still alive).
func _ambient_phase() -> String:
	if not state.research_discovered:
		return ""
	var dead: float = state.global_collapsed / maxf(1.0, state.total_pop)
	if state.research_deployed and dead < 0.6:
		return "cure"
	if dead >= 0.85:
		return "end"
	if dead >= 0.10:
		return "grim"
	return "crisis"


## Daily economy update. Each country's GDP is its real figure times an index that falls with deaths,
## sick workers, overwhelmed hospitals, closures, trade partners' losses, world-wide fear and anarchy.
## Economies fall quickly and recover slowly.
func _step_economy() -> void:
	var tot_pop: float = maxf(1.0, state.total_pop)
	var world_dead: float = (state.global_collapsed + state.global_risen) / tot_pop
	var world_sick: float = state.global_active / tot_pop
	var fear: float = 0.0
	if state.research_discovered:
		fear = clampf(world_dead * 2.5 + world_sick * 0.6, 0.0, 1.0) * (0.3 if state.research_deployed else 1.0)
	var sev: float = float(state.stats.get("salience", 0.0)) + float(state.stats.get("virulence", 0.0))
	var absent_k: float = clampf(0.20 + sev * 0.010, 0.20, 0.85)
	var gdp: float = 0.0
	var base_sum: float = 0.0
	var record: bool = state.tick % 24 == 0
	var prev_idx: Dictionary = {}
	for r_def in data.regions:
		prev_idx[str(r_def["id"])] = float(state.regions[str(r_def["id"])].get("eco_idx", 1.0))
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var alive: float = clampf(1.0 - (float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop, 0.0, 1.0)
		var absent: float = float(rs["active"]) / pop * absent_k
		var work: float = clampf(alive - absent, 0.0, 1.0)
		var g: int = int(rs.get("govt_stage", 0))
		var hit: float = 0.0
		if g >= 2: hit += 0.02
		if g >= 3: hit += 0.06
		if bool(r_def["has_air_hub"]) and not bool(rs["air_open"]): hit += 0.04
		if bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"]): hit += 0.06
		if not (r_def["land_links"] as Array).is_empty() and not bool(rs["land_open"]): hit += 0.03
		hit += 0.03 * minf(float(rs.get("overflow", 0.0)), 2.0)
		hit += 0.08 * fear
		var partners: float = 0.0
		var n_p: int = 0
		for lid in r_def["air_links"] + r_def["sea_links"] + r_def["land_links"]:
			partners += float(prev_idx.get(str(lid), 1.0))
			n_p += 1
		var trade: float = 0.80 + 0.20 * (partners / float(n_p) if n_p > 0 else 1.0)
		var target: float = pow(work, 1.05) * clampf(1.0 - hit, 0.0, 1.0) * trade
		if g >= 7:
			target *= 0.45
		var idx: float = float(rs.get("eco_idx", 1.0))
		idx += (target - idx) * (0.10 if target < idx else 0.025)
		idx = clampf(idx, 0.0, 1.05)
		rs["eco_idx"] = idx
		var base_v: float = float(r_def.get("gdp_usd", 0.0))
		gdp += base_v * idx
		base_sum += base_v
		if record:
			var h: Array = rs.get("history_gdp", [])
			h.append(snappedf(idx, 0.001))
			if h.size() > 60:
				h.remove_at(0)
			rs["history_gdp"] = h
		# Headline when a major economy halves
		if int(r_def["label_tier"]) == 1 and idx < 0.5 and not state.milestones_triggered.has("eco_half_" + rid):
			state.milestones_triggered["eco_half_" + rid] = true
			var cnt: int = int(state.milestones_triggered.get("eco_half_count", 0))
			state.milestones_triggered["eco_half_count"] = cnt + 1
			if cnt < 4:
				_add_news("economy", "ECONOMY", _fmt_template("eco_half", {"region": data.news_name(rid)}), rid)
	state.global_gdp = gdp
	state.global_gdp_base = base_sum
	var drop: float = 1.0 - gdp / maxf(1.0, base_sum)
	for m in [[0.10, "World markets are falling. The global economy is down 10%."], [0.25, "The global economy has lost a quarter of its value."], [0.50, "Half the world's economy has been wiped out."], [0.75, "World trade has all but stopped."]]:
		var key: String = "eco_world_%d" % int(float(m[0]) * 100.0)
		if drop >= float(m[0]) and not state.milestones_triggered.has(key):
			state.milestones_triggered[key] = true
			# each era words the slump its own way (milestones*.eco_world_N); the line above is the fallback
			var eco_t: String = _fmt_template(key, {})
			_add_news("economy", "ECONOMY", str(m[1]) if eco_t == key else eco_t, "")


func _pocket_row(rs: Dictionary) -> Array:
	var out: Array = []
	var pk: Array = rs.get("pockets", [])
	for i in range(3):
		if i < pk.size():
			out.append(int(pk[i][0]))
			out.append(snappedf(float(pk[i][1]), 0.001))
		else:
			out.append(-1)
			out.append(0.0)
	return out


func _record_snapshot() -> void:
	var r_compact: Array = []
	for r_def in data.regions:
		var rs: Dictionary = state.regions[r_def["id"]]
		var pop: float = float(rs["pop"])
		r_compact.append([
			snappedf(float(rs["active"]) / pop, 0.001),
			snappedf(float(rs["collapsed"]) / pop, 0.001),
			snappedf(float(rs["recovered"]) / pop, 0.001),
			snappedf(float(rs["response_level"]), 0.01),
			snappedf(float(rs.get("front", 0.0)), 0.001),
		] + _pocket_row(rs) + [snappedf(float(rs.get("risen", 0.0)) / pop, 0.001)])
	state.snapshots.append({
		"tick": state.tick,
		"day": state.get_day(),
		"active_pct": snappedf(state.global_active / maxf(1.0, state.total_pop), 0.0005),
		"collapsed_pct": snappedf(state.global_collapsed / maxf(1.0, state.total_pop), 0.0005),
		"recovered_pct": snappedf(state.global_recovered / maxf(1.0, state.total_pop), 0.0005),
		"risen_pct": snappedf(state.global_risen / maxf(1.0, state.total_pop), 0.0005),
		"research_pct": snappedf(state.research_progress / 100.0, 0.001),
		"gdp_pct": snappedf(state.global_gdp / maxf(1.0, state.global_gdp_base), 0.001) if state.global_gdp_base > 0.0 else 1.0,
		"regions_reached": state.regions_reached,
		"regions": r_compact,
	})
	# Cap snapshots cleanly while preserving full campaign arc
	if state.snapshots.size() > 260:
		var thinned: Array = []
		for i in range(0, state.snapshots.size(), 2):
			thinned.append(state.snapshots[i])
		if thinned.back() != state.snapshots.back():
			thinned.append(state.snapshots.back())
		state.snapshots = thinned


func _evaluate_outcome() -> void:
	# Victory only at total extinction: every living human (healthy, infected or cured) is dead.
	var alive: float = 0.0
	var most_rid: String = ""
	var most_alive: float = 0.0
	for rid in state.regions.keys():
		var rs: Dictionary = state.regions[rid]
		var a_r: float = float(rs["unexposed"]) + float(rs["active"]) + float(rs["recovered"])
		if a_r >= 1.0:
			alive += a_r
			if a_r > most_alive:
				most_alive = a_r
				most_rid = str(rid)
	# Flavour only: the country with the most people left, so the epilogue can name the last to fall
	if most_rid != "" and not state.flavor.is_empty():
		state.flavor["last_alive"] = most_rid
	if alive < 1.0 and state.global_collapsed > 0.0:
		# Fractions of a person can linger across the countries; count them dead so the results say 100%,
		# not 99%, next to "Total extinction"
		for rid in state.regions.keys():
			var rs: Dictionary = state.regions[rid]
			rs["collapsed"] = float(rs["pop"])
			rs["unexposed"] = 0.0
			rs["active"] = 0.0
			rs["recovered"] = 0.0
			rs["risen"] = 0.0
		_aggregate_globals()
		_conclude("victory", _fmt_template("end_victory", {}))
		return

	# Revenant: once the Cure is out, a war with the dead that stops going anywhere for 300 days is over: the
	# survivors have walled themselves in and burn the last walkers (no years-long trickle of stragglers)
	if state.research_deployed and state.global_risen >= 0.5:
		var living_now: float = state.global_unexposed + state.global_recovered + state.global_active
		if state.dead_stall_ref < 0.0 or living_now < state.dead_stall_ref - state.total_pop * 0.003:
			state.dead_stall_ref = living_now
			state.dead_stall_tick = state.tick
		elif state.tick - state.dead_stall_tick > 6 * 300:
			for rid_c in state.regions.keys():
				var rs_c: Dictionary = state.regions[rid_c]
				rs_c["collapsed"] = float(rs_c["collapsed"]) + float(rs_c.get("risen", 0.0))
				rs_c["risen"] = 0.0
			state.arrivals = state.arrivals.filter(func(a): return str(a.get("mode", "")) != "horde")
			_aggregate_globals()

	if state.global_active < 0.5 and state.global_risen < 0.5 and state.arrivals.is_empty() and (state.research_deployed or not _has_dormant_survivors()):
		if state.research_deployed:
			_conclude("defeat_countermeasure", _fmt_template("end_cure", {}))
		else:
			_conclude("defeat_burnout", _fmt_template("end_burnout", {"survivors": _short_count(state.global_unexposed + state.global_recovered)}))
		return

	# Safety timeout (should never trigger in normal play; the balance sweep asserts on it)
	if state.get_day() >= 2200:
		_conclude("defeat_countermeasure", _fmt_template("end_timeout", {}))


# Survivors inside heavily collapsed countries will still be reached by dormant carriers (see _step_regions),
# so the plague hasn't truly burned out while any such country remains.
func _has_dormant_survivors() -> bool:
	for r_def in data.regions:
		if _is_dormant_eligible(state.regions[str(r_def["id"])]):
			return true
	return false


# Survivors who can still catch the plague from lingering carriers: inside a heavily collapsed country,
# or anywhere already reached once most of the world is dead.
func _is_dormant_eligible(rs: Dictionary) -> bool:
	var reachable: float = float(rs["unexposed"]) + (0.0 if state.research_deployed else float(rs["recovered"]))
	if reachable < 1.0:
		return false
	if float(rs["collapsed"]) > float(rs["pop"]) * 0.3:
		return true
	return int(rs["first_exposed_tick"]) >= 0 and state.global_collapsed > state.total_pop * 0.5


func _short_count(v: float) -> String:
	if v >= 1.0e9: return "%.2fB" % (v / 1.0e9)
	if v >= 1.0e6: return "%.1fM" % (v / 1.0e6)
	if v >= 1.0e3: return "%.1fK" % (v / 1.0e3)
	return "%d" % int(round(v))


func _conclude(outcome: String, reason: String) -> void:
	state.status = outcome
	state.end_tick = state.tick
	state.end_reason = reason
	_record_snapshot()

	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var mult: float = float(diff.get("score_mult", 1.0)) * float(data.era.get("score_mult", 1.0))
	var days: int = max(1, state.get_day())
	var collapse_ratio: float = state.global_collapsed / maxf(1.0, state.total_pop)
	if outcome == "victory":
		# Score: faster wins and more Cure left undone score higher; difficulty multiplies everything
		var speed_bonus: float = maxf(0.0, (900.0 - float(days)) * 32.0)
		var cure_bonus: float = maxf(0.0, (100.0 - state.research_progress) * 180.0)
		state.final_score = int(round((20000.0 + speed_bonus + cure_bonus) * mult))
		var raw: float = 20000.0 + speed_bonus + cure_bonus
		if raw >= 46000.0:
			state.final_rating = 5
		elif raw >= 39000.0:
			state.final_rating = 4
		elif raw >= 32000.0:
			state.final_rating = 3
		elif raw >= 26000.0:
			state.final_rating = 2
		else:
			state.final_rating = 1
	else:
		state.final_score = int(round((collapse_ratio * 12000.0 + float(state.regions_reached) * 140.0) * mult))
		state.final_rating = 0

	SimFlavor.on_conclude(self, outcome)   # names the last human after an extinction
	if Civic.enabled(state):
		Record.append(state,{"kind":"outcome","title":"GAME OVER","text":reason,"source_id":"Result","visibility":"private"})
	else:
		_add_news("outcome", "GAME OVER", reason, "")
	Civic.conclude(self)
	Record.close(state)
	_emit({"type": "campaign_ended", "status": outcome, "reason": reason, "score": state.final_score, "rating": state.final_rating})


func _fmt_template(key: String, vars: Dictionary) -> String:
	# Each era words its big moments its own way (milestones_1919 / _2019 / _modern), falling back to the shared text
	var era_t: Dictionary = data.news_templates.get("milestones" + str(data.era.get("milestone_pool", "")), {})
	var raw: Variant = era_t.get(key, data.news_templates.get("milestones", {}).get(key, key))
	# A pathogen can word a moment its own way (end_cure_revenant...), in the era's pool or the shared one
	var own_key: String = key + "_" + state.archetype_id
	if era_t.has(own_key) or data.news_templates.get("milestones", {}).has(own_key):
		raw = era_t.get(own_key, data.news_templates.get("milestones", {}).get(own_key))
	if typeof(raw) == TYPE_ARRAY:
		# a list of wordings: pick one by hash (SimFlavor.roll), never the simulation RNG
		raw = SimFlavor.pick(raw, state, "tmpl|%s|%d|%s" % [key, state.tick, str(vars.get("region", ""))])
	var tmpl: String = str(raw)
	tmpl = tmpl.replace("{strain}", state.strain_name)
	for k in vars.keys():
		tmpl = tmpl.replace("{" + str(k) + "}", str(vars[k]))
	return tmpl


## Use this for new authored reports. The record holds the literal statement.
## A delayed filing reaches the ticker only on its publication tick.
func post_report(statement: Dictionary) -> int:
	var id := Record.append(state, statement)
	var entry := Record.get_event(state, id)
	if not entry.is_empty():
		_publish(entry)
	return id


func _add_news(kind: String, title: String, text: String, region_id: String, source_event: int = 0) -> void:
	# Once the press has named the disease, some headlines use the nickname instead of the strain name
	text = SimFlavor.press_text(self, kind, title, text)
	if text.length() > 0:
		text = text.left(1).to_upper() + text.substr(1)   # "the United Kingdom has..." -> "The United Kingdom has..."
	var entry: Dictionary = {
		"tick": state.tick,
		"day": state.get_day(),
		"kind": kind,
		"title": title,
		"text": text,
		"region_id": region_id,
	}
	Record.bind_wire(state, entry, source_event)
	_publish(entry)


func _publish(entry: Dictionary) -> void:
	state.event_log.append(entry)
	if state.event_log.size() > 140:
		state.event_log.remove_at(0)
	_emit({"type": "news", "entry": entry})


func _emit(ev: Dictionary) -> void:
	last_events.append(ev)
