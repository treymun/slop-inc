class_name SimEngine
extends RefCounted

## Deterministic fixed-tick fictional outbreak simulation engine for Clade Zero.
## Completely decoupled from rendering, scene tree, and frame rate.

var data: SimData
var state: SimState
var rng: SimRng

const SYMPTOM_COMBOS: Array = [
	{"id": "combo_proj_vomit", "name": "Projectile Vomiting", "reqs": ["sy_vomiting", "sy_coughing"], "desc": "+6 Infectivity, +2 Severity", "effects": {"dispersal": 6.0, "salience": 2.0}},
	{"id": "combo_public_panic", "name": "Public Panic", "reqs": ["sy_sneezing", "sy_diarrhoea"], "desc": "+5 Infectivity, -6% Cure Speed", "effects": {"dispersal": 5.0, "research_dampen": 0.06}},
	{"id": "combo_profuse_bleed", "name": "Profuse Bleeding", "reqs": ["sy_haemophilia", "sy_skin_lesions"], "desc": "+7 Infectivity, +5 Lethality", "effects": {"dispersal": 7.0, "virulence": 5.0}},
	{"id": "combo_walking_dead", "name": "Walking Dead", "reqs": ["sy_insomnia", "sy_anaemia"], "desc": "-10% Cure Speed (lab fatigue)", "effects": {"research_dampen": 0.10}},
	{"id": "combo_zoonotic_flu", "name": "Avian-Swine Crossover", "reqs": ["tr_bird_2", "tr_livestock_2", "sy_pneumonia"], "desc": "+8 Infectivity, +35% Rural", "effects": {"dispersal": 8.0, "rural_bonus": 0.35}},
	{"id": "combo_cytokine", "name": "Cytokine Storm", "reqs": ["sy_immune_supp", "sy_organ_failure"], "desc": "+14 Lethality, -12% Cure Speed", "effects": {"virulence": 14.0, "research_dampen": 0.12}},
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
		var rid: String = str(r_def["id"])
		var pop: float = float(r_def["synthetic_pop"])
		state.total_pop += pop
		var d_count: int = (r_def["districts"] as Array).size()
		var d_heat: Array = []
		d_heat.resize(d_count)
		for i in range(d_count):
			d_heat[i] = 0.0
		state.regions[rid] = {
			"id": rid,
			"pop": pop,
			"unexposed": pop,
			"active": 0.0,
			"collapsed": 0.0,
			"recovered": 0.0,
			"confirmed_reports": 0.0,
			"peak_active": 0.0,
			"peak_reach": 0.0,
			"first_exposed_tick": -1,
			"response_level": 0.0,
			"air_open": bool(r_def["has_air_hub"]),
			"sea_open": bool(r_def["has_sea_hub"]),
			"land_open": not bool(r_def["is_island"]),
			"research_output": 0.0,
			"collapsed_announced": false,
			"recovered_announced": false,
			"surge_awarded_tier": 0,
			"entry_district": 0,
			"govt_stage": 0,
			"district_heat": d_heat,
			"history_active": [],
		}

	# Seed Patient Zero (literally 1 infected!) in starting country — authentic Plague Inc opening!
	if not state.regions.has(state.starting_region_id):
		state.starting_region_id = "egy" if state.regions.has("egy") else str(data.regions[0]["id"])
	_expose_region(state.starting_region_id, 1.0, true, "")
	var start_name: String = str(data.region_by_id[state.starting_region_id]["name"])
	_add_news("milestone", "PATIENT ZERO", _fmt_template("first_hotspot", {"region": start_name}), state.starting_region_id)

	# Spawn one immediate early orange bio-bubble on starting country
	_spawn_collectible("surge", state.starting_region_id, 3)

	_aggregate_globals()
	_record_snapshot()
	state.rng_state = rng.get_state()


func load_state(saved: SimState) -> void:
	state = saved
	rng = SimRng.new(state.initial_seed)
	rng.set_state(state.rng_state)
	recompute_stats()
	last_events.clear()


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
		"corridor_bypass": 0.0,
		"research_dampen": 0.0,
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
		"detection_mult": 1.0,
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
			s["salience"] = maxf(0.0, float(s["salience"]) - float(base_tiers) * 1.1 * amp)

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

	# Clamp reasonable gameplay bounds (0.0 Severity/Lethality preserved strictly for 0-symptom stealth!)
	s["salience"] = clampf(float(s["salience"]), 0.0, 100.0)
	s["dispersal"] = clampf(float(s["dispersal"]), 2.0, 130.0)
	s["virulence"] = clampf(float(s["virulence"]), 0.0, 130.0)
	s["resilience"] = clampf(float(s["resilience"]), 1.0, 100.0)
	s["plasticity"] = clampf(float(s["plasticity"]), 0.0, 100.0)
	s["research_dampen"] = clampf(float(s["research_dampen"]), 0.0, 0.58)
	s["recovery_dampen"] = clampf(float(s["recovery_dampen"]), 0.0, 0.72)
	s["polar_adapt"] = clampf(float(s["polar_adapt"]), 0.1, 1.35)
	s["arid_adapt"] = clampf(float(s["arid_adapt"]), 0.1, 1.35)
	s["tropical_adapt"] = clampf(float(s["tropical_adapt"]), 0.1, 1.35)
	s["infra_pierce"] = clampf(float(s["infra_pierce"]), 0.05, 1.15)
	s["devolve_refund_ratio"] = clampf(float(s["devolve_refund_ratio"]), 0.0, 0.95)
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
		return {"ok": false, "reason": "Restricted to another archetype"}
	if state.owned_upgrades.has(node_id):
		return {"ok": false, "reason": "Already evolved"}
	if state.status != "ongoing":
		return {"ok": false, "reason": "Campaign concluded"}
	if not is_node_revealed(node_id):
		return {"ok": false, "reason": "Requires prerequisite trait"}
	var cost: int = get_node_cost(node_id)
	if state.mp < cost:
		return {"ok": false, "reason": "Need %d Mutagen" % cost, "cost": cost}
	return {"ok": true, "cost": cost}


func can_devolve(node_id: String) -> Dictionary:
	if not state.owned_upgrades.has(node_id):
		return {"ok": false, "reason": "Not acquired"}
	if state.status != "ongoing":
		return {"ok": false, "reason": "Campaign concluded"}
	var node: Dictionary = data.upgrade_by_id.get(node_id, {})
	# One-shot instant-effect abilities cannot be refunded cleanly
	var eff: Dictionary = node.get("effects", {})
	if eff.has("instant_research_rollback") or eff.has("instant_spore_targets"):
		return {"ok": false, "reason": "Permanent structural event"}
	var delta: int = get_devolve_delta(node_id)
	if delta < 0 and state.mp < abs(delta):
		return {"ok": false, "reason": "Requires %d MP to suppress" % abs(delta), "delta": delta}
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
	var chk: Dictionary = can_evolve(node_id)
	if not bool(chk.get("ok", false)):
		return false
	var cost: int = int(chk["cost"])
	state.mp -= cost
	state.total_mp_spent += cost
	state.owned_upgrades[node_id] = {"origin": "purchased", "tick": state.tick, "cost_paid": cost}
	state.action_log.append({"tick": state.tick, "action": "evolve", "node_id": node_id, "cost": cost})
	recompute_stats()
	var node: Dictionary = data.upgrade_by_id[node_id]
	var eff: Dictionary = node.get("effects", {})

	# Apply instant effects
	if eff.has("instant_research_rollback"):
		var rb: float = float(eff["instant_research_rollback"])
		if not state.research_deployed and state.research_progress > 0.0:
			state.research_progress = maxf(0.0, state.research_progress - rb)
			state.research_disruptions += 1
			_add_news("research", "SEQUENCE SCRAMBLED", "%s re-encoded its genome — Countermeasure rolled back by %d%%!" % [state.strain_name, int(rb)], "")
			_emit({"type": "research_rollback", "amount": rb})

	if eff.has("instant_spore_targets"):
		var cnt: int = int(eff["instant_spore_targets"])
		var launched: int = _launch_spore_volley(cnt, bool(state.stats.get("spore_prefer_islands", 0) > 0))
		if launched > 0:
			_add_news("ability", "MYCELIAL VOLLEY", _fmt_template("spore_volley", {"count": str(launched)}), "")

	_emit({"type": "evolved", "node_id": node_id, "cost": cost, "name": node["name"]})
	_check_symptom_combo_unlocks()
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
			_add_news("combo", "SYMPTOM COMBO", "%s unlocked [%s] (%s)!" % [state.strain_name, str(cdef["name"]), str(cdef["desc"])], "")
			_emit({"type": "combo_unlocked", "id": cid, "name": str(cdef["name"]), "desc": str(cdef["desc"])})


func devolve(node_id: String) -> bool:
	var chk: Dictionary = can_devolve(node_id)
	if not bool(chk.get("ok", false)):
		return false
	var delta: int = int(chk["delta"])
	state.mp += delta
	if delta < 0:
		state.total_mp_spent += abs(delta)
	state.owned_upgrades.erase(node_id)
	state.action_log.append({"tick": state.tick, "action": "devolve", "node_id": node_id, "delta": delta})
	recompute_stats()
	_emit({"type": "devolved", "node_id": node_id, "delta": delta})
	return true


func can_use_active_ability() -> Dictionary:
	var arch: Dictionary = data.archetype_by_id.get(state.archetype_id, {})
	var cost: int = int(arch.get("active_ability_cost", 10))
	if state.status != "ongoing":
		return {"ok": false, "reason": "Campaign ended", "cost": cost}
	if state.ability_cooldown_ticks > 0:
		return {"ok": false, "reason": "Recharging (%d d)" % int(ceil(float(state.ability_cooldown_ticks) / 6.0)), "cost": cost}
	if state.mp < cost:
		return {"ok": false, "reason": "Need %d MP" % cost, "cost": cost}
	if state.archetype_id == "fungus":
		var unreached: Array = _get_unreached_regions()
		if unreached.is_empty():
			return {"ok": false, "reason": "All regions already reached", "cost": cost}
	return {"ok": true, "cost": cost}


func use_active_ability() -> bool:
	var chk: Dictionary = can_use_active_ability()
	if not bool(chk.get("ok", false)):
		return false
	var arch: Dictionary = data.archetype_by_id[state.archetype_id]
	var cost: int = int(chk["cost"])
	var cd_days: float = float(arch.get("active_ability_cooldown_days", 30)) * float(state.stats.get("ability_cooldown_mult", 1.0))
	state.mp -= cost
	state.total_mp_spent += cost
	state.ability_cooldown_ticks = max(24, int(round(cd_days * 6.0)))
	state.action_log.append({"tick": state.tick, "action": "ability", "id": arch["active_ability_id"]})

	if state.archetype_id == "bacteria":
		state.resonance_surge_ticks = 25 * 6
		recompute_stats()
		_add_news("ability", "RESONANCE SURGE", _fmt_template("resonance_surge", {}), "")
		_emit({"type": "ability_used", "id": "resonance_pulse"})
	elif state.archetype_id == "virus":
		var bonus_mp: int = clampi(8 + int(state.drift_meter / 16.0) + mini(state.mutation_count, 5), 8, 15)
		state.mp += bonus_mp
		state.total_mp_earned += bonus_mp
		state.drift_meter *= 0.25
		if not state.research_deployed and state.research_progress > 0.0:
			state.research_progress = maxf(0.0, state.research_progress - 4.5)
			state.research_disruptions += 1
		_add_news("ability", "DRIFT HARVEST", _fmt_template("drift_harvest", {"mp": str(bonus_mp)}), "")
		_emit({"type": "ability_used", "id": "stabilize_drift", "mp_gained": bonus_mp})
	elif state.archetype_id == "fungus":
		var power: int = int(state.stats.get("spore_volley_power", 2))
		var launched: int = _launch_spore_volley(power, bool(state.stats.get("spore_prefer_islands", 0) > 0))
		_add_news("ability", "SPORE VOLLEY", _fmt_template("spore_volley", {"count": str(launched)}), "")
		_emit({"type": "ability_used", "id": "spore_volley", "count": launched})

	state.rng_state = rng.get_state()
	return true


func collect_bubble(collectible_id: int) -> Dictionary:
	for i in range(state.collectibles.size()):
		var c: Dictionary = state.collectibles[i]
		if int(c["id"]) == collectible_id:
			state.collectibles.remove_at(i)
			return _grant_collectible_reward(c)
	return {}


func collect_all_bubbles() -> Dictionary:
	## Grouped collection for fast-forward accessibility & low-friction play.
	if state.collectibles.is_empty():
		return {"count": 0, "mp": 0, "disrupted": 0.0}
	var total_mp: int = 0
	var total_disrupt: float = 0.0
	var count: int = state.collectibles.size()
	var copy: Array = state.collectibles.duplicate()
	state.collectibles.clear()
	for c in copy:
		var res: Dictionary = _grant_collectible_reward(c, false)
		total_mp += int(res.get("mp", 0))
		total_disrupt += float(res.get("disrupted", 0.0))
	state.action_log.append({"tick": state.tick, "action": "collect_all", "count": count, "mp": total_mp})
	_emit({"type": "collected_group", "count": count, "mp": total_mp, "disrupted": total_disrupt})
	return {"count": count, "mp": total_mp, "disrupted": total_disrupt}


func _grant_collectible_reward(c: Dictionary, log_single: bool = true) -> Dictionary:
	var val: int = int(c.get("value", 3))
	# Plague Inc Severity risk/reward: higher Severity boosts Mutagen earned from bubbles!
	var sev_bonus: float = clampf(float(state.stats.get("salience", 0.0)) * 0.014, 0.0, 0.45)
	var mult: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + sev_bonus
	var gained_mp: int = max(1, int(round(float(val) * mult)))
	state.mp += gained_mp
	state.total_mp_earned += gained_mp
	var disrupted: float = 0.0
	if str(c.get("kind", "")) == "disruptor":
		if not state.research_deployed and state.research_progress > 0.0:
			disrupted = 2.4
			state.research_progress = maxf(0.0, state.research_progress - disrupted)
			state.research_disruptions += 1
	if log_single:
		state.action_log.append({"tick": state.tick, "action": "collect", "id": int(c["id"]), "mp": gained_mp})
		_emit({"type": "collected", "id": int(c["id"]), "kind": c["kind"], "mp": gained_mp, "disrupted": disrupted, "uv_x": c["uv_x"], "uv_y": c["uv_y"]})
	return {"mp": gained_mp, "disrupted": disrupted}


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

	_step_spontaneous_drift()

	# 2. Advance in-transit fictional arrivals
	_step_arrivals()

	# 3. Regional internal dynamics (strictly deterministic region order)
	_step_regions()

	# 4. Cross-region corridor launches
	_step_corridor_launches()

	# 5. Global aggregation, awareness, and countermeasure research
	_aggregate_globals()
	_step_research()

	# 6. Collectibles expiry & periodic surge generation
	_step_collectibles()

	# 7. World events, milestones, ambient headlines, snapshots
	_step_world_events()
	_step_milestones_and_news()
	var snap_iv: int = int(data.balance.get("snapshot_interval_ticks", 18))
	if state.tick % snap_iv == 0:
		_record_snapshot()

	# 8. Victory / Defeat evaluation
	_evaluate_outcome()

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
		if cat == "abilities":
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
	recompute_stats()

	var bonus_mp: int = int(round(float(state.stats.get("mutation_mp_bonus", 0.0))))
	if bonus_mp > 0:
		state.mp += bonus_mp
		state.total_mp_earned += bonus_mp
	var rb: float = float(state.stats.get("mutation_research_rollback", 0.0))
	if rb > 0.0 and not state.research_deployed and state.research_progress > 0.0:
		state.research_progress = maxf(0.0, state.research_progress - rb)

	_add_news("mutation", "SPONTANEOUS MUTATION", _fmt_template("mutation", {"node": chosen["name"]}), "")
	_emit({"type": "mutated", "node_id": cid, "name": chosen["name"], "bonus_mp": bonus_mp})
	_check_symptom_combo_unlocks()


func _step_arrivals() -> void:
	# Once Cure 100% has deployed globally for 3 days, cancel stray non-spore planes so cleared countries stay cured!
	if state.research_deployed and state.cure_deploy_ticks >= 18:
		state.arrivals.clear()
		return
	var remaining: Array = []
	for arr in state.arrivals:
		if state.tick >= int(arr["arrive_tick"]):
			var from_id: String = str(arr["from_id"])
			var to_id: String = str(arr["to_id"])
			var rs: Dictionary = state.regions[to_id]
			var first_time: bool = int(rs["first_exposed_tick"]) < 0
			_expose_region(to_id, 2.0 if str(arr["mode"]) == "spore" else 1.0, false, from_id)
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
			})
			if first_time:
				var r_name: String = str(to_def["name"])
				if not state.milestones_triggered.has("first_international"):
					state.milestones_triggered["first_international"] = true
					_add_news("milestone", "SPREAD ALERT", _fmt_template("first_international", {"region": r_name}), to_id)
				# Restrained high-value red infection bubbles (no 182-country spam! Max 4 active on map!)
				var is_major_or_island: bool = (int(to_def["label_tier"]) == 1 or bool(to_def["is_island"]))
				if state.regions_reached <= 8:
					_spawn_collectible("bloom", to_id, 3)
				elif is_major_or_island and rng.chance(0.32):
					_spawn_collectible("bloom", to_id, 3)
				elif rng.chance(0.08):
					_spawn_collectible("bloom", to_id, 2)
		else:
			remaining.append(arr)
	state.arrivals = remaining


func _expose_region(rid: String, amount: float, is_origin: bool, from_id: String = "") -> void:
	var rs: Dictionary = state.regions[rid]
	var take: float = minf(float(rs["unexposed"]), amount)
	if take <= 0.0:
		return
	rs["unexposed"] = float(rs["unexposed"]) - take
	rs["active"] = float(rs["active"]) + take
	if int(rs["first_exposed_tick"]) < 0:
		rs["first_exposed_tick"] = state.tick
		var best_di: int = 0
		var r_def: Dictionary = data.region_by_id.get(rid, {})
		var dists: Array = r_def.get("districts", [])
		if not is_origin and from_id != "" and data.region_by_id.has(from_id) and dists.size() > 1:
			var f_uv: Array = data.region_by_id[from_id]["uv_center"]
			var fu: float = float(f_uv[0])
			var fv: float = float(f_uv[1])
			var best_d2: float = 999999.0
			for di in range(dists.size()):
				var du: float = absf(float(dists[di][0]) - fu)
				if du > 0.5: du = 1.0 - du
				var dv: float = float(dists[di][1]) - fv
				var d2: float = du * du * 3.4 + dv * dv
				if d2 < best_d2:
					best_d2 = d2
					best_di = di
		rs["entry_district"] = best_di
		var dh: Array = rs["district_heat"]
		if best_di < dh.size():
			dh[best_di] = maxf(float(dh[best_di]), 0.14 if is_origin else 0.10)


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
	var lock_thresh: float = float(diff.get("lockdown_threshold", 0.62))
	var active_ev_id: String = str(state.active_world_event.get("id", ""))

	var record_hist: bool = (state.tick % 24 == 0)

	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var pop: float = float(rs["pop"])
		var active: float = float(rs["active"])
		var unexposed: float = float(rs["unexposed"])
		var collapsed: float = float(rs["collapsed"])
		var recovered: float = float(rs["recovered"])

		if active <= 0.001:
			# Still record history if needed
			if record_hist:
				_append_region_hist(rs, 0.0)
			continue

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
		var infra: float = float(r_def["infrastructure"])
		var dens: float = float(r_def["density"])
		var infra_resist: float = maxf(0.24, 1.0 - maxf(0.0, infra - infra_pierce) * 0.78)
		var env_bonus: float = 1.0 + dens * urban_b + (1.0 - dens) * rural_b
		var anarchy_penalty: float = 0.55 if int(rs.get("govt_stage", 0)) >= 7 else 1.0
		var response_damp: float = 1.0 - float(rs["response_level"]) * anarchy_penalty * (0.36 - minf(res, 60.0) * 0.0032)

		# 1. Authentic Plague Inc local transmission curve (Patient Zero = 1 -> organic discrete doubling!)
		var unexp_ratio: float = unexposed / pop
		var active_ratio: float = active / pop
		var r_day: float = (0.064 + disp * 0.0066) * clim_fit * infra_resist * env_bonus * maxf(0.32, response_damp)
		if state.research_deployed:
			# Deployed 100% Cure halts new local spread sharply so cleared populations stay cured!
			r_day *= 0.02
		var growth_rate: float = r_day / 6.0

		# Necrotic halo lets collapsed hosts contribute slight transmission
		var effective_spreaders: float = active + collapsed * burnout_shield * 0.35
		var expected_new: float = effective_spreaders * growth_rate * unexp_ratio
		# Gentle household/local cluster contact kick when tiny (<60) so 1 -> 2 -> 4 -> 9 -> 18 ticks naturally!
		if unexposed > 0.0 and active < 60.0 and not state.research_deployed:
			expected_new += (0.070 + disp * 0.0040) * maxf(0.35, clim_fit * infra_resist) * unexp_ratio
		var newly_exposed: float = expected_new
		if expected_new > 0.0 and expected_new < 35.0:
			var whole_n: float = floor(expected_new)
			newly_exposed = whole_n + (1.0 if rng.chance(expected_new - whole_n) else 0.0)
		newly_exposed = minf(unexposed, newly_exposed)

		# 2. Virulence -> Collapsed transition (calibrated for 360-540 day campaigns + discrete early deaths)
		var collapse_rate: float = 0.0
		if vir > 1.2:
			collapse_rate = pow(maxf(0.0, vir - 1.0) / 100.0, 1.35) * 0.0145 * (0.72 + 0.50 * active_ratio)
		var expected_dead: float = active * collapse_rate
		var newly_collapsed: float = expected_dead
		if expected_dead > 0.0 and expected_dead < 20.0:
			var whole_d: float = floor(expected_dead)
			newly_collapsed = whole_d + (1.0 if rng.chance(expected_dead - whole_d) else 0.0)
		newly_collapsed = minf(active, newly_collapsed)

		# 3. Deployed 100% Cure Wave — decisive ~16-22 day Plague Inc global sweep (never stalls on 1 nation!)
		var newly_recovered: float = 0.0
		if state.research_deployed:
			var cure_ramp: float = clampf(0.32 + float(state.cure_deploy_ticks) / 66.0, 0.32, 1.85)
			var recovery_rate: float = (0.028 + 0.022 * infra) * (1.0 - rec_dampen * 0.22) * cure_ramp
			# Blue Cure airlifts guarantee mass-vaccination throughput even in low-infra nations
			var mass_vax_floor: float = pop * (0.0030 + 0.0026 * infra) * cure_ramp * (1.0 - rec_dampen * 0.18)
			var raw_rec: float = maxf(active * recovery_rate, mass_vax_floor)
			newly_recovered = minf(active - newly_collapsed, raw_rec)

		unexposed -= newly_exposed
		active = active + newly_exposed - newly_collapsed - newly_recovered
		collapsed += newly_collapsed
		recovered += newly_recovered

		# Snap tiny trailing active counts ONLY under deployed Cure or full burnout (never snap Patient Zero!)
		if state.research_deployed:
			var cure_snap: float = maxf(18.0, pop * (0.0022 if state.cure_deploy_ticks >= 90 else 0.0004))
			if active < cure_snap:
				recovered += active
				active = 0.0
		elif active < 1.0 and unexposed < 1.0 and vir > 8.0:
			recovered += active
			active = 0.0

		rs["unexposed"] = maxf(0.0, unexposed)
		rs["active"] = maxf(0.0, active)
		rs["collapsed"] = maxf(0.0, collapsed)
		rs["recovered"] = maxf(0.0, recovered)

		var new_active_ratio: float = float(rs["active"]) / pop
		var reach_ratio: float = (float(rs["active"]) + float(rs["collapsed"]) + float(rs["recovered"])) / pop
		rs["peak_active"] = maxf(float(rs["peak_active"]), new_active_ratio)
		rs["peak_reach"] = maxf(float(rs["peak_reach"]), reach_ratio)

		# Confirmed reports track visible active + collapsed modulated by Salience
		var detect_frac: float = clampf(0.08 + sal * 0.018 + (0.35 if state.research_discovered else 0.0), 0.08, 1.0)
		rs["confirmed_reports"] = maxf(float(rs["confirmed_reports"]), (float(rs["active"]) + float(rs["collapsed"])) * detect_frac)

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

		# Quiet passive Mutagen drip on major Tier-1 milestones (Plague Inc DNA flow WITHOUT orange bubble clutter!)
		var tier: int = int(rs["surge_awarded_tier"])
		if tier == 0 and reach_ratio >= 0.45:
			rs["surge_awarded_tier"] = 1
			if int(r_def["label_tier"]) == 1:
				var m_mult: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + clampf(sal * 0.008, 0.0, 0.25)
				var passive_mp: int = maxi(1, int(round(1.5 * m_mult)))
				state.mp += passive_mp
				state.total_mp_earned += passive_mp
		elif tier == 1 and reach_ratio >= 0.85:
			rs["surge_awarded_tier"] = 2
			if int(r_def["label_tier"]) == 1:
				var m_mult2: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + clampf(sal * 0.008, 0.0, 0.25)
				var passive_mp2: int = maxi(1, int(round(1.0 * m_mult2)))
				state.mp += passive_mp2
				state.total_mp_earned += passive_mp2

		# Local Bio-Response escalation & dynamic corridor availability (governments only shut borders AFTER discovery!)
		var local_alarm: float = (new_active_ratio * 2.2 + (float(rs["collapsed"]) / pop) * 4.2) * (0.45 + sal * 0.032)
		var target_resp: float = 0.0
		if state.research_discovered:
			local_alarm += 0.14 * float(r_def["response_capacity"])
			target_resp = clampf(local_alarm * float(r_def["response_capacity"]), 0.0, 1.0)
		else:
			# Quiet clinic observation only while undetected — airports & seaports stay open!
			target_resp = clampf(local_alarm * 0.18, 0.0, 0.18)
		if state.research_deployed:
			target_resp = maxf(target_resp, 0.85)
		rs["response_level"] = lerpf(float(rs["response_level"]), target_resp, 0.04)

		# Dynamic corridor closure & reopening (meaningful fictional connection state!)
		var resp_now: float = float(rs["response_level"])
		var collapsed_ratio: float = float(rs["collapsed"]) / pop
		var newly_closed_modes: Array[String] = []
		var newly_open_modes: Array[String] = []
		if bool(r_def["has_air_hub"]):
			if bool(rs["air_open"]) and (resp_now >= lock_thresh or collapsed_ratio >= 0.45):
				rs["air_open"] = false
				newly_closed_modes.append("air")
			elif not bool(rs["air_open"]) and resp_now < lock_thresh * 0.55 and collapsed_ratio < 0.30 and new_active_ratio < 0.08:
				rs["air_open"] = true
				newly_open_modes.append("air")

		if bool(r_def["has_sea_hub"]):
			var sea_thresh: float = lock_thresh + 0.12
			if bool(rs["sea_open"]) and (resp_now >= sea_thresh or collapsed_ratio >= 0.58):
				rs["sea_open"] = false
				newly_closed_modes.append("maritime")
			elif not bool(rs["sea_open"]) and resp_now < sea_thresh * 0.55 and collapsed_ratio < 0.35 and new_active_ratio < 0.08:
				rs["sea_open"] = true
				newly_open_modes.append("maritime")

		if not bool(r_def["is_island"]):
			var land_thresh: float = lock_thresh + 0.18
			if bool(rs["land_open"]) and (resp_now >= land_thresh or collapsed_ratio >= 0.65):
				rs["land_open"] = false
				newly_closed_modes.append("land")
			elif not bool(rs["land_open"]) and resp_now < land_thresh * 0.55 and collapsed_ratio < 0.35 and new_active_ratio < 0.08:
				rs["land_open"] = true
				newly_open_modes.append("land")

		# 7-stage progressive Government Measures & Anarchy (Plague Inc style)
		var g_stage: int = 0
		if collapsed_ratio >= 0.55:
			g_stage = 7  # Anarchy
		elif (not bool(r_def["is_island"]) and not bool(rs["land_open"])) or (bool(r_def["has_air_hub"]) and not bool(rs["air_open"]) and bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"])):
			g_stage = 6  # Borders Sealed
		elif bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"]):
			g_stage = 5  # Ports Shut
		elif bool(r_def["has_air_hub"]) and not bool(rs["air_open"]):
			g_stage = 4  # Airports Shut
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
				_add_news("collapse", "ANARCHY", "%s has fallen into civil anarchy; research & quarantine enforcement are collapsing." % r_def["name"], rid)
			elif an_cnt == 3 and not state.milestones_triggered.has("global_anarchy"):
				state.milestones_triggered["global_anarchy"] = true
				_add_news("collapse", "GLOBAL ANARCHY", "Widespread civil collapse is sweeping major nations worldwide as public order fails.", rid)

		if not newly_closed_modes.is_empty():
			# Only headline first lockdown per major country / iconic island (prevents 182-country spam!)
			if not bool(rs.get("lockdown_announced", false)) and (int(r_def["label_tier"]) == 1 or str(r_def["code"]) in ["GRL", "ISL", "MDG", "NZL", "JPN"]):
				rs["lockdown_announced"] = true
				var modes_str: String = "/".join(newly_closed_modes)
				_add_news("response", "LOCKDOWN", _fmt_template("corridor_closed", {"region": r_def["name"], "mode": modes_str}), rid)
		if not newly_open_modes.is_empty() and int(r_def["label_tier"]) == 1:
			var modes_o: String = "/".join(newly_open_modes)
			_add_news("response", "REOPENED", _fmt_template("corridor_reopened", {"region": r_def["name"], "mode": modes_o}), rid)

		# Regional Collapse / Recovery announcements (only headline major countries to avoid 182-country ticker flood!)
		var is_major: bool = (int(r_def["label_tier"]) == 1)
		if not bool(rs["collapsed_announced"]) and collapsed_ratio >= 0.72:
			rs["collapsed_announced"] = true
			if is_major:
				_add_news("collapse", "NATION COLLAPSED", _fmt_template("region_collapsed", {"region": r_def["name"]}), rid)
		if not bool(rs["recovered_announced"]) and float(rs["active"]) <= 0.01 and float(rs["recovered"]) / pop >= 0.15:
			rs["recovered_announced"] = true
			if is_major:
				_add_news("recovery", "NATION CURED", _fmt_template("region_recovered", {"region": r_def["name"]}), rid)

		if record_hist:
			_append_region_hist(rs, new_active_ratio)


func _append_region_hist(rs: Dictionary, val: float) -> void:
	var h: Array = rs["history_active"]
	h.append(snappedf(val, 0.0001))
	if h.size() > 60:
		h.remove_at(0)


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

	# Track regions already receiving an in-transit arrival to avoid spam
	var pending_targets: Dictionary = {}
	for arr in state.arrivals:
		pending_targets[str(arr["to_id"])] = true

	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var active_ratio: float = float(rs["active"]) / float(rs["pop"])
		var active_abs: float = float(rs["active"])
		if active_ratio < 0.0006 and active_abs < 400.0:
			continue

		var emit_strength: float = clampf(pow(maxf(active_ratio, active_abs / 22_000_000.0), 0.44), 0.04, 1.0) * (0.48 + disp * 0.028)

		# Land border jumps (organic creeping border contagion across adjacent real-world countries!)
		var land_links: Array = r_def["land_links"]
		if not land_links.is_empty():
			var land_mult: float = 1.0 if bool(rs["land_open"]) else bypass * 0.44
			if land_mult > 0.01 and rng.chance(emit_strength * 0.042 * land_aff * land_mult * bird_boost):
				var target_id: String = str(rng.pick(land_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["land_open"]) or rng.chance(bypass)
				if target_open and int(trs["first_exposed_tick"]) < 0 and not pending_targets.has(target_id):
					_queue_arrival(rid, target_id, "land", 8)
					pending_targets[target_id] = true

		# Airports & Seaports require a meaningful cluster before launching international carriers
		if active_ratio < 0.0012 and active_abs < 2000.0:
			continue

		# Sea maritime corridors (red cargo ships crossing oceans!)
		var sea_links: Array = r_def["sea_links"]
		if not sea_links.is_empty():
			var sea_mult: float = 1.0 if bool(rs["sea_open"]) else bypass * 0.35
			if sea_mult > 0.01 and rng.chance(emit_strength * 0.025 * sea_aff * sea_mult * (1.28 if active_ev_id == "bird_migration" else 1.0)):
				var target_id: String = str(rng.pick(sea_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["sea_open"]) or rng.chance(bypass * 0.8)
				if target_open and not pending_targets.has(target_id):
					var is_new: bool = int(trs["first_exposed_tick"]) < 0
					if is_new or (rng.chance(0.02) and float(trs["unexposed"]) > float(trs["pop"]) * 0.35):
						_queue_arrival(rid, target_id, "sea", 24)
						pending_targets[target_id] = true

		# Air long-haul corridors (red infected airplanes flying between global hubs!)
		var air_links: Array = r_def["air_links"]
		if not air_links.is_empty():
			var air_mult: float = 1.0 if bool(rs["air_open"]) else bypass * 0.32
			var expo_boost: float = 1.95 if (active_ev_id == "aviation_expo" and rid == active_ev_rid) else 1.0
			if air_mult > 0.01 and rng.chance(emit_strength * 0.028 * air_aff * air_mult * expo_boost):
				var target_id: String = str(rng.pick(air_links))
				var trs: Dictionary = state.regions[target_id]
				var target_open: bool = bool(trs["air_open"]) or rng.chance(bypass * 0.75)
				if target_open and not pending_targets.has(target_id):
					var is_new: bool = int(trs["first_exposed_tick"]) < 0
					if is_new or (rng.chance(0.02) and float(trs["unexposed"]) > float(trs["pop"]) * 0.35):
						_queue_arrival(rid, target_id, "air", 16)
						pending_targets[target_id] = true


func _queue_arrival(from_id: String, to_id: String, mode: String, duration_ticks: int) -> void:
	var aid: int = state.next_arrival_id
	state.next_arrival_id += 1
	state.arrivals.append({
		"id": aid,
		"from_id": from_id,
		"to_id": to_id,
		"mode": mode,
		"depart_tick": state.tick,
		"arrive_tick": state.tick + duration_ticks,
	})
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
	var reached: int = 0
	var act_regions: int = 0
	var col_regions: int = 0
	for r_def in data.regions:
		var rs: Dictionary = state.regions[r_def["id"]]
		unexp += float(rs["unexposed"])
		act += float(rs["active"])
		col += float(rs["collapsed"])
		rec += float(rs["recovered"])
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
	state.regions_reached = reached
	state.regions_active = act_regions
	state.regions_collapsed = col_regions
	state.peak_global_active = maxf(state.peak_global_active, act)

	# Determine visual progression stage cleanly from actual game state
	if state.research_deployed or (state.global_recovered / maxf(1.0, state.total_pop) > 0.14 and state.global_active < state.peak_global_active * 0.65):
		state.global_stage = "decline_recovery"
	elif reached >= 24 or (act + col) / maxf(1.0, state.total_pop) >= 0.16:
		state.global_stage = "global_wave"
	elif reached >= 2 or not state.arrivals.is_empty():
		state.global_stage = "international_arrival"
	elif act >= 500.0:
		state.global_stage = "local_growth"
	else:
		state.global_stage = "initial_hotspot"


func _step_research() -> void:
	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var sal: float = float(state.stats["salience"])
	var vir: float = float(state.stats["virulence"])
	var dampen: float = float(state.stats["research_dampen"])
	var det_thresh: float = float(diff.get("detection_salience_threshold", 12.0)) * float(state.stats.get("detection_mult", 1.0))

	var affected_ratio: float = (state.global_active + state.global_collapsed) / maxf(1.0, state.total_pop)
	var collapse_ratio: float = state.global_collapsed / maxf(1.0, state.total_pop)
	var reached_r: float = float(state.regions_reached) / maxf(1.0, float(data.regions.size()))

	# TRUE ZERO-SYMPTOM STEALTH (Plague Inc style!):
	# With 0 Severity, 0 Lethality, and 0 Deaths, Casual/Normal NEVER discover the clade!
	# Only Brutal ("tactical") & Mega-Brutal ("apex") run rare late-game routine medical checkups.
	if not state.research_discovered:
		var has_visible_signs: bool = (sal > 0.05 or vir > 0.05 or state.global_collapsed >= 1.0)
		if not has_visible_signs:
			if state.difficulty_id == "tactical" and affected_ratio >= 0.65 and state.tick % 24 == 0 and rng.chance(0.16):
				state.research_discovered = true
				_add_news("alert", "ROUTINE CHECKUP", "Doctors conducting routine blood screenings discovered asymptomatic traces of %s." % state.strain_name, "")
				_emit({"type": "discovered"})
			elif state.difficulty_id == "apex" and affected_ratio >= 0.42 and state.tick % 18 == 0 and rng.chance(0.22):
				state.research_discovered = true
				_add_news("alert", "ROUTINE CHECKUP", "Mega-Brutal biosurveillance screening detected asymptomatic %s carriers." % state.strain_name, "")
				_emit({"type": "discovered"})
		else:
			var notice_score: float = (sal + vir * 0.85) * (0.45 + affected_ratio * 2.8 + reached_r * 2.2) + collapse_ratio * 110.0
			if notice_score >= det_thresh:
				state.research_discovered = true
				_add_news("alert", "DISEASE DISCOVERED", _fmt_template("detected", {}), "")
				_emit({"type": "discovered"})

	if not state.research_discovered:
		state.research_rate_per_day = 0.0
		return

	# Compute normalized per-country research contribution (scale-invariant across 182 countries + Anarchy collapse!)
	var contrib_list: Array = []
	var total_power: float = 0.0
	var max_world_power: float = 0.0
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = state.regions[rid]
		var pop: float = float(rs["pop"])
		var cap: float = float(r_def["response_capacity"]) * float(r_def["infrastructure"]) * (0.4 + 0.6 * clampf(pop / 80_000_000.0, 0.05, 2.5))
		max_world_power += cap
		var alive_frac: float = clampf(1.0 - (float(rs["collapsed"]) / pop), 0.0, 1.0)
		if alive_frac <= 0.08:
			rs["research_output"] = 0.0
			continue
		var urgency: float = 0.25 + float(rs["response_level"]) * 0.95 + collapse_ratio * 1.4
		var anarchy_mult: float = 0.22 if int(rs.get("govt_stage", 0)) >= 7 else 1.0
		var output: float = cap * alive_frac * alive_frac * urgency * anarchy_mult
		rs["research_output"] = output
		total_power += output
		contrib_list.append({"region_id": rid, "name": r_def["name"], "output": output})

	contrib_list.sort_custom(func(a, b): return float(a["output"]) > float(b["output"]))
	state.research_top_contributors.clear()
	for i in range(mini(5, contrib_list.size())):
		var item: Dictionary = contrib_list[i]
		var share: float = float(item["output"]) / maxf(0.001, total_power)
		state.research_top_contributors.append({
			"region_id": item["region_id"],
			"name": item["name"],
			"share": snappedf(share, 0.001),
		})

	var reached_frac: float = float(state.regions_reached) / maxf(1.0, float(data.regions.size()))
	var has_cure_trigger: bool = (sal >= 1.5 or vir >= 0.5 or collapse_ratio >= 0.002 or state.difficulty_id in ["tactical", "apex"])
	if not state.research_mobilized and has_cure_trigger and (sal >= det_thresh * 0.78 or collapse_ratio >= 0.012 or affected_ratio >= 0.14 or reached_frac >= 0.20):
		state.research_mobilized = true
		var leader_name: String = str(state.research_top_contributors[0]["name"]) if not state.research_top_contributors.is_empty() else "Geneva"
		_add_news("research", "CURE MOBILIZED", _fmt_template("research_started", {"leader": leader_name}), "")
		_emit({"type": "research_started"})

	if not state.research_mobilized or state.research_deployed:
		state.research_rate_per_day = 0.0
		return

	# Scale-invariant Cure progress rate (tense Plague Inc endgame race + Medical Summit world event!)
	var base_urgency: float = 0.25 if (sal <= 0.05 and vir <= 0.05 and state.global_collapsed < 1.0) else 0.65
	var urgency_mult: float = base_urgency + (sal * 0.030) + (vir * 0.026) + (collapse_ratio * 1.65) + (affected_ratio * 0.55)
	var diff_mult: float = float(diff.get("research_rate_mult", 1.0))
	var summit_mult: float = 1.22 if str(state.active_world_event.get("id", "")) == "medical_summit" else 1.0
	var capacity_ratio: float = clampf(total_power / maxf(1.0, max_world_power * 0.65), 0.22, 2.20)
	var per_day: float = 0.58 * urgency_mult * capacity_ratio * diff_mult * summit_mult * (1.0 - dampen)
	state.research_rate_per_day = per_day
	state.research_progress = clampf(state.research_progress + per_day / 6.0, 0.0, 100.0)

	# Research milestones & calm blue Disruptor bubbles
	var leader: String = str(state.research_top_contributors[0]["name"]) if not state.research_top_contributors.is_empty() else "Lead Consortium"
	for m_val in [25, 50, 75, 90, 100]:
		if state.research_progress >= float(m_val) and not state.research_milestones_hit.has(m_val):
			state.research_milestones_hit.append(m_val)
			var key: String = "research_%d" % m_val
			_add_news("research", "COUNTERMEASURE %d%%" % m_val, _fmt_template(key, {"leader": leader}), "")
			_emit({"type": "research_milestone", "percent": m_val})
			if m_val == 100:
				state.research_deployed = true
				state.cure_deploy_ticks = 0
				_emit({"type": "countermeasure_deployed"})

	# Calm blue Cure Disruptor flask cadence (~every 28 days, higher impact +3 MP & -2.4% Cure!)
	if state.tick % 168 == 0 and not state.research_top_contributors.is_empty() and rng.chance(0.58):
		var pick_idx: int = rng.range_int(0, mini(2, state.research_top_contributors.size() - 1))
		var target_rid: String = str(state.research_top_contributors[pick_idx]["region_id"])
		_spawn_collectible("disruptor", target_rid, 3)


func _step_collectibles() -> void:
	# Expire old bubbles
	var kept: Array = []
	for c in state.collectibles:
		if state.tick < int(c["expire_tick"]):
			kept.append(c)
	state.collectibles = kept

	# Calm, restrained orange DNA/Mutagen bubble cadence (first around Day 10, then every ~19 days; max 4 active!)
	var max_c: int = int(data.balance.get("collectible_max_active", 4))
	if state.collectibles.size() >= max_c:
		return

	if state.tick >= 60 and (state.tick - 60) % 114 == 0 and state.regions_active > 0:
		var active_ids: Array = []
		for r_def in data.regions:
			var rid: String = str(r_def["id"])
			if float(state.regions[rid]["active"]) >= 1.0:
				active_ids.append(rid)
		if not active_ids.is_empty() and rng.chance(0.58):
			var chosen_rid: String = str(rng.pick(active_ids))
			var val: int = rng.range_int(3, 5)
			_spawn_collectible("surge", chosen_rid, val)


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
	var candidates: Array = ["heatwave", "polar_vortex"]

	# Aviation Expo eligible if at least one major open airport hub exists
	var open_air_hubs: Array = []
	for r_def in data.regions:
		var rid: String = str(r_def["id"])
		if int(r_def["label_tier"]) == 1 and bool(r_def["has_air_hub"]) and bool(state.regions[rid]["air_open"]):
			open_air_hubs.append(r_def)
	if not open_air_hubs.is_empty():
		candidates.append("aviation_expo")

	if state.owned_upgrades.has("tr_bird_1") or state.owned_upgrades.has("tr_bird_2"):
		candidates.append("bird_migration")
	if state.research_mobilized and not state.research_deployed:
		candidates.append("medical_summit")

	var ev_id: String = str(rng.pick(candidates))
	var ev: Dictionary = {}
	if ev_id == "aviation_expo":
		var hub: Dictionary = rng.pick(open_air_hubs)
		ev = {
			"id": "aviation_expo",
			"title": "WORLD AVIATION EXPO",
			"desc": "%s hosts an international aviation expo — global flight departures surge for 35 days." % hub["name"],
			"region_id": str(hub["id"]),
			"end_tick": state.tick + 210,
		}
	elif ev_id == "heatwave":
		ev = {
			"id": "heatwave",
			"title": "EQUATORIAL HEATWAVE",
			"desc": "Record temperatures sweep arid and tropical regions — heat-adapted strains spread faster for 40 days.",
			"region_id": "",
			"end_tick": state.tick + 240,
		}
	elif ev_id == "polar_vortex":
		ev = {
			"id": "polar_vortex",
			"title": "ARCTIC POLAR VORTEX",
			"desc": "Deep polar freeze grips northern nations — cold-adapted strains accelerate for 40 days.",
			"region_id": "",
			"end_tick": state.tick + 240,
		}
	elif ev_id == "bird_migration":
		ev = {
			"id": "bird_migration",
			"title": "SEASONAL BIRD MIGRATION",
			"desc": "Massive migratory flocks cross borders & coastlines — avian transmission leaps +55% for 35 days.",
			"region_id": "",
			"end_tick": state.tick + 210,
		}
	elif ev_id == "medical_summit":
		ev = {
			"id": "medical_summit",
			"title": "GLOBAL MEDICAL SUMMIT",
			"desc": "Lead laboratories pool genomic sequencing — global Cure research accelerates +22% for 30 days.",
			"region_id": str(state.research_top_contributors[0]["region_id"]) if not state.research_top_contributors.is_empty() else "",
			"end_tick": state.tick + 180,
		}

	if not ev.is_empty():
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
	var life: int = int(data.balance.get("collectible_lifetime_ticks", 120))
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


func _step_milestones_and_news() -> void:
	var total_n: int = data.regions.size()
	var checks: Array = [
		[15, "reach_10", "CONTINENTAL SPREAD"],
		[55, "reach_25", "GLOBAL PANDEMIC"],
		[125, "reach_45", "WORLD SATURATION"],
		[total_n, "reach_all", "NO SAFE HARBORS"],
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
			state.mp += reward
			state.total_mp_earned += reward
			_emit({"type": "milestone_reward", "title": title, "mp": reward})

	# Plague Inc-style steady passive DNA/Mutagen drip as global infections & deaths scale (replaces orange bubble spam!)
	var sev_passive: float = clampf(float(state.stats.get("salience", 0.0)) * 0.010, 0.0, 0.35)
	var p_mult: float = 1.0 + float(state.stats.get("mp_bonus_mult", 0.0)) + sev_passive
	var total_aff: float = state.global_active + state.global_collapsed
	var pop_tiers: Array = [25.0, 150.0, 1000.0, 10000.0, 100000.0, 1000000.0, 10000000.0, 75000000.0, 350000000.0, 1200000000.0, 3500000000.0, 6000000000.0]
	for pi in range(pop_tiers.size()):
		var pkey: String = "pop_m_%d" % pi
		if total_aff >= float(pop_tiers[pi]) and not state.milestones_triggered.has(pkey):
			state.milestones_triggered[pkey] = true
			var base_g: float = 3.0 if pi < 5 else 4.0
			var gain: int = maxi(1, int(round(base_g * p_mult)))
			state.mp += gain
			state.total_mp_earned += gain

	var dead_tiers: Array = [10000.0, 100000.0, 1000000.0, 10000000.0, 50000000.0, 200000000.0, 600000000.0, 1500000000.0, 3000000000.0, 5000000000.0]
	for di in range(dead_tiers.size()):
		var dkey: String = "dead_m_%d" % di
		if state.global_collapsed >= float(dead_tiers[di]) and not state.milestones_triggered.has(dkey):
			state.milestones_triggered[dkey] = true
			var base_d: float = 3.0 if di < 5 else 4.0
			var dgain: int = maxi(1, int(round(base_d * p_mult)))
			state.mp += dgain
			state.total_mp_earned += dgain

	# Periodic atmospheric/ambient news headline (avoiding immediate repeats)
	if state.tick >= state.next_ambient_news_tick:
		state.next_ambient_news_tick = state.tick + rng.range_int(66, 108)
		var pool: Array = data.news_templates.get("ambient", [])
		var hum: Array = data.news_templates.get("humorous", [])
		if not hum.is_empty() and rng.chance(0.18):
			var txt: String = str(rng.pick(hum))
			_add_news("ambient", "WORLD WIRE", txt, "")
		elif not pool.is_empty():
			var idx: int = rng.range_int(0, pool.size() - 1)
			if idx == state.last_news_index:
				idx = (idx + 1) % pool.size()
			state.last_news_index = idx
			_add_news("ambient", "WORLD WIRE", str(pool[idx]), "")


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
		])
	state.snapshots.append({
		"tick": state.tick,
		"day": state.get_day(),
		"active_pct": snappedf(state.global_active / maxf(1.0, state.total_pop), 0.0005),
		"collapsed_pct": snappedf(state.global_collapsed / maxf(1.0, state.total_pop), 0.0005),
		"recovered_pct": snappedf(state.global_recovered / maxf(1.0, state.total_pop), 0.0005),
		"research_pct": snappedf(state.research_progress / 100.0, 0.001),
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
	var affected_ratio: float = (state.global_active + state.global_collapsed) / maxf(1.0, state.total_pop)
	var collapse_ratio: float = state.global_collapsed / maxf(1.0, state.total_pop)
	var v_aff: float = float(data.balance.get("victory_affected_threshold", 0.985))
	var v_col: float = float(data.balance.get("victory_collapse_threshold", 0.88))

	if collapse_ratio >= v_col and affected_ratio >= v_aff:
		_conclude("victory", "%s achieved total planetary dominance before countermeasures could neutralize the clade." % state.strain_name)
		return

	# Defeat if all active clusters are cleared (carefully allows Patient Zero == 1.0!)
	if state.global_active < 0.5 and state.arrivals.is_empty():
		if state.research_deployed:
			_conclude("defeat_countermeasure", "Global Countermeasure synthesis reached 100%% and neutralized every active cluster of %s." % state.strain_name)
		else:
			_conclude("defeat_burnout", "%s exhausted its active clusters before reaching global dominance. Reduce early Virulence or strengthen Dispersal." % state.strain_name)
		return

	# Safety timeout at 2200 days (extremely long stalemate)
	if state.get_day() >= 2200:
		_conclude("defeat_countermeasure", "Campaign reached maximum duration without achieving global climax.")


func _conclude(outcome: String, reason: String) -> void:
	state.status = outcome
	state.end_tick = state.tick
	state.end_reason = reason
	_record_snapshot()

	var diff: Dictionary = data.get_difficulty(state.difficulty_id)
	var mult: float = float(diff.get("score_mult", 1.0))
	var days: int = max(1, state.get_day())
	var collapse_ratio: float = state.global_collapsed / maxf(1.0, state.total_pop)
	if outcome == "victory":
		var speed_bonus: float = maxf(0.0, (1400.0 - float(days)) * 28.0)
		var research_bonus: float = maxf(0.0, (100.0 - state.research_progress) * 260.0)
		state.final_score = int(round((22000.0 + speed_bonus + research_bonus) * mult))
		if state.final_score >= 52000:
			state.final_rating = 5
		elif state.final_score >= 42000:
			state.final_rating = 4
		elif state.final_score >= 32000:
			state.final_rating = 3
		elif state.final_score >= 22000:
			state.final_rating = 2
		else:
			state.final_rating = 1
	else:
		state.final_score = int(round((collapse_ratio * 12000.0 + float(state.regions_reached) * 140.0) * mult))
		state.final_rating = 1 if state.regions_reached >= 20 else 0

	_add_news("outcome", "CAMPAIGN CONCLUDED", reason, "")
	_emit({"type": "campaign_ended", "status": outcome, "reason": reason, "score": state.final_score, "rating": state.final_rating})


func _fmt_template(key: String, vars: Dictionary) -> String:
	var tmpl: String = str(data.news_templates.get("milestones", {}).get(key, key))
	tmpl = tmpl.replace("{strain}", state.strain_name)
	for k in vars.keys():
		tmpl = tmpl.replace("{" + str(k) + "}", str(vars[k]))
	return tmpl


func _add_news(kind: String, title: String, text: String, region_id: String) -> void:
	var entry: Dictionary = {
		"tick": state.tick,
		"day": state.get_day(),
		"kind": kind,
		"title": title,
		"text": text,
		"region_id": region_id,
	}
	state.event_log.append(entry)
	if state.event_log.size() > 140:
		state.event_log.remove_at(0)
	_emit({"type": "news", "entry": entry})


func _emit(ev: Dictionary) -> void:
	last_events.append(ev)
