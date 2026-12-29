class_name SimState
extends RefCounted

## Complete serializable state of a Slop Inc campaign.
## Supports versioned JSON save/resume and historical playback snapshots.

const SAVE_SCHEMA_VERSION: int = 3

# Local statements, dispatches, station state and place changes. The engine
# maintains this separately from display history and random simulation state.
var record: Dictionary = {}
# Optional, independently versioned public services. Older worlds retain
# their original behaviour unless the host explicitly opens a civic office.
var civic: Dictionary = {}

# Campaign configuration
var campaign_id: String = ""
var strain_name: String = "Clade-01"
var archetype_id: String = "bacteria"
var difficulty_id: String = "standard"
var modifier_ids: Array[String] = []
var starting_region_id: String = ""
var initial_seed: int = 1337
var is_tutorial: bool = false
var era_id: String = "modern"   # e1919, e2019 or modern: see SimData.apply_era()
var start_year: int = 0         # 0 = the balance file's start_year (saves from before eras)

# Simulation clock & RNG
var tick: int = 0
var rng_state: int = 1

# Economy & Upgrades
var mp: int = 12
var total_mp_earned: int = 12
var total_mp_spent: int = 0
var owned_upgrades: Dictionary = {} # node_id -> {"origin": "purchased"|"mutated", "tick": int, "cost_paid": int}
var mutation_count: int = 0
var drift_meter: float = 0.0
var ability_cooldown_ticks: int = 0
var resonance_surge_ticks: int = 0
var puppet_ticks: int = 0      # Parasite: Puppet Hosts active
var dormancy_ticks: int = 0    # Prion: Dormancy active
var prion_creep: float = 0.0   # Prion: Lethality gained on its own
var uprising_ticks: int = 0    # Revenant: Uprising active (the dead rise faster, hordes march, nothing rots)
var risen_destroyed: float = 0.0 # Revenant: risen put down by armies so far (news and results)
var dead_stall_ref: float = -1.0 # Revenant endgame: living count when the dead last made real progress
var dead_stall_tick: int = 0      # ... and the tick it happened
var resonance_tiers: int = 0

# Computed current strain attributes (recomputed deterministically from archetype + modifiers + upgrades)
var stats: Dictionary = {}

# Region states keyed by region_id
var regions: Dictionary = {}

# Active collectibles on map: Array of Dictionaries
# {id, kind ("surge"|"bloom"|"disruptor"), region_id, value, uv_x, uv_y, spawn_tick, expire_tick}
var collectibles: Array = []
var next_collectible_id: int = 1

# In-transit international arrivals: Array of Dictionaries
# {id, from_id, to_id, mode ("air"|"sea"|"land"|"spore"), depart_tick, arrive_tick}
var arrivals: Array = []
var next_arrival_id: int = 1

# Global research / countermeasure clock
var research_discovered: bool = false
var research_mobilized: bool = false
var research_deployed: bool = false
var research_progress: float = 0.0 # 0.0 to 100.0
var research_rate_per_day: float = 0.0
var research_milestones_hit: Array = []
var research_top_contributors: Array = [] # Array of {region_id, share}
var research_disruptions: int = 0
var cure_deploy_ticks: int = 0
# v2 Cure model: progress = research_points / cure_requirement
var research_points: float = 0.0
var cure_requirement: float = 0.0
var cure_eta_days: float = -1.0
# v2 detection: global awareness meter (discovery when it reaches the difficulty threshold)
var awareness: float = 0.0
var awareness_rate_per_day: float = 0.0
# v2 DNA economy: fractional passive DNA bank + rolling outbreak signal for bubble spawns
var dna_bank: float = 0.0
# Economy: sum of every country's real GDP (US$) now vs. before the outbreak
var global_gdp: float = 0.0
var global_gdp_base: float = 0.0
var dna_prev_affected: float = 0.0
var dna_prev_dead: float = 0.0
var unlocked_combos: Array = []
var active_world_event: Dictionary = {} # {id, title, kind, region_id, expire_tick}
var next_world_event_tick: int = 240

# Global aggregated metrics
var total_pop: float = 0.0
var global_unexposed: float = 0.0
var global_active: float = 0.0
var global_collapsed: float = 0.0
var global_recovered: float = 0.0
var global_risen: float = 0.0   # Revenant: the walking dead (not alive, not yet at rest)
var regions_reached: int = 0
var regions_active: int = 0
var regions_collapsed: int = 0
var peak_global_active: float = 0.0
var global_stage: String = "initial_hotspot" # initial_hotspot, local_growth, international_arrival, global_wave, decline_recovery

# Dynamic world milestones & news history
var milestones_triggered: Dictionary = {}
var event_log: Array = [] # {tick, day, kind, title, text, region_id}
var action_log: Array = [] # {tick, action, payload}
var snapshots: Array = [] # Historical snapshots for timeline graphs & post-game map playback
# News flavour (SimFlavor.gd): the name the press gives the disease once it is discovered ("the Lisbon Cough"),
# and flavour bookkeeping (official's stage, jokes fired, last country standing, feat trackers...). Never read by the sim.
var press_name: String = ""
var flavor: Dictionary = {}

# Campaign outcome
var status: String = "ongoing" # ongoing, victory, defeat_countermeasure, defeat_burnout
var end_tick: int = -1
var end_reason: String = ""
var final_score: int = 0
var final_rating: int = 0 # 1..5 biohazard stars
var next_ambient_news_tick: int = 48
var last_news_index: int = -1


## Only a named scenario (including a Workshop story) opts into decisions.
## The old "world" ID is still read from saves and share codes.
static func scenario_id(id: String) -> bool:
	return id != "" and id != "world"


static func play_config(source: Dictionary) -> Dictionary:
	var cfg := source.duplicate(true)
	var story := not bool(cfg.get("is_tutorial", false)) and scenario_id(str(cfg.get("story_id", "")))
	cfg.civic = story and bool(cfg.get("civic", true))
	cfg.cases = story and bool(cfg.get("cases", true))
	if not story:
		cfg.erase("story_id")
		cfg.erase("civic_lead")
	return cfg


func in_scenario() -> bool:
	var cfg: Dictionary = flavor.get("archive", {}).get("config", {})
	return not is_tutorial and scenario_id(str(flavor.get("story", {}).get("id", cfg.get("story_id", ""))))


## Freeze the original papers in place on a live resume. Their receipts,
## timestamps, decisions, observer status and checkpoint references still
## belong to the archive. Never answer a pending request for the player.
func resume_play() -> void:
	if status != "ongoing" or in_scenario():
		return
	if flavor.has("story") or not civic.is_empty():
		flavor["desks_archived"] = true


func has_live_story() -> bool:
	return flavor.has("story") and not flavor.get("desks_archived", false)


## Shared by the atlas, street reconstruction and regional news links.
static func grid_outage(output: float, loss: float, fallen: bool) -> float:
	var stress := smoothstep(.12,.9,1.-output)
	var empty := smoothstep(.06,.92,loss)
	return maxf(empty,maxf(stress*.91,.62 if fallen else 0.))


func get_day() -> int:
	return int(tick / 6)


func date_parts(balance: Dictionary, day_override: int = -1) -> Dictionary:
	var start_y: int = start_year if start_year > 0 else int(balance.get("start_year", 2028))
	var start_m: int = int(balance.get("start_month", 3))
	var start_d: int = int(balance.get("start_day", 14))
	var days: int = get_day() if day_override < 0 else day_override
	var month_lengths: Array[int] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
	var month_names: Array[String] = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
	var y: int = start_y
	var m: int = start_m - 1
	var d: int = start_d + days
	var ml := 0
	while true:
		ml = month_lengths[m]
		if m == 1 and ((y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)):
			ml = 29
		if d <= ml:
			break
		d -= ml
		m += 1
		if m >= 12:
			m = 0
			y += 1
	return {"month": m + 1, "year": y, "day": d, "length": ml, "name": month_names[m]}


func get_date_string(balance: Dictionary, day_override: int = -1) -> String:
	var parts := date_parts(balance, day_override)
	return "%s %02d, %04d" % [parts.name, parts.day, parts.year]


func to_dict() -> Dictionary:
	return {
		"schema_version": SAVE_SCHEMA_VERSION,
		"record": record.duplicate(true),
		"civic": civic.duplicate(true),
		"campaign_id": campaign_id,
		"strain_name": strain_name,
		"archetype_id": archetype_id,
		"difficulty_id": difficulty_id,
		"modifier_ids": modifier_ids.duplicate(),
		"starting_region_id": starting_region_id,
		"initial_seed": initial_seed,
		"is_tutorial": is_tutorial,
		"era_id": era_id,
		"start_year": start_year,
		"tick": tick,
		"rng_state": rng_state,
		"mp": mp,
		"total_mp_earned": total_mp_earned,
		"total_mp_spent": total_mp_spent,
		"owned_upgrades": owned_upgrades.duplicate(true),
		"mutation_count": mutation_count,
		"drift_meter": drift_meter,
		"ability_cooldown_ticks": ability_cooldown_ticks,
		"resonance_surge_ticks": resonance_surge_ticks,
		"puppet_ticks": puppet_ticks,
		"dormancy_ticks": dormancy_ticks,
		"prion_creep": prion_creep,
		"uprising_ticks": uprising_ticks,
		"risen_destroyed": risen_destroyed,
		"dead_stall_ref": dead_stall_ref,
		"dead_stall_tick": dead_stall_tick,
		"resonance_tiers": resonance_tiers,
		"stats": stats.duplicate(true),
		"regions": regions.duplicate(true),
		"collectibles": collectibles.duplicate(true),
		"next_collectible_id": next_collectible_id,
		"arrivals": arrivals.duplicate(true),
		"next_arrival_id": next_arrival_id,
		"research_discovered": research_discovered,
		"research_mobilized": research_mobilized,
		"research_deployed": research_deployed,
		"research_progress": research_progress,
		"research_rate_per_day": research_rate_per_day,
		"research_milestones_hit": research_milestones_hit.duplicate(),
		"research_top_contributors": research_top_contributors.duplicate(true),
		"research_disruptions": research_disruptions,
		"cure_deploy_ticks": cure_deploy_ticks,
		"research_points": research_points,
		"cure_requirement": cure_requirement,
		"cure_eta_days": cure_eta_days,
		"awareness": awareness,
		"awareness_rate_per_day": awareness_rate_per_day,
		"dna_bank": dna_bank,
		"global_gdp": global_gdp,
		"global_gdp_base": global_gdp_base,
		"dna_prev_affected": dna_prev_affected,
		"dna_prev_dead": dna_prev_dead,
		"unlocked_combos": unlocked_combos.duplicate(),
		"active_world_event": active_world_event.duplicate(true),
		"next_world_event_tick": next_world_event_tick,
		"total_pop": total_pop,
		"global_unexposed": global_unexposed,
		"global_active": global_active,
		"global_collapsed": global_collapsed,
		"global_recovered": global_recovered,
		"global_risen": global_risen,
		"regions_reached": regions_reached,
		"regions_active": regions_active,
		"regions_collapsed": regions_collapsed,
		"peak_global_active": peak_global_active,
		"global_stage": global_stage,
		"milestones_triggered": milestones_triggered.duplicate(true),
		"event_log": event_log.duplicate(true),
		"action_log": action_log.duplicate(true),
		"snapshots": snapshots.duplicate(true),
		"press_name": press_name,
		"flavor": flavor.duplicate(true),
		"status": status,
		"end_tick": end_tick,
		"end_reason": end_reason,
		"final_score": final_score,
		"final_rating": final_rating,
		"next_ambient_news_tick": next_ambient_news_tick,
		"last_news_index": last_news_index,
	}


static func from_dict(d: Dictionary) -> SimState:
	var s := SimState.new()
	s.record = (d.get("record", {}) as Dictionary).duplicate(true)
	s.civic = (d.get("civic", {}) as Dictionary).duplicate(true)
	s.campaign_id = str(d.get("campaign_id", ""))
	s.strain_name = str(d.get("strain_name", "Clade-01"))
	s.archetype_id = str(d.get("archetype_id", "bacteria"))
	s.difficulty_id = str(d.get("difficulty_id", "standard"))
	s.modifier_ids.clear()
	for m in d.get("modifier_ids", []):
		s.modifier_ids.append(str(m))
	s.starting_region_id = str(d.get("starting_region_id", ""))
	s.initial_seed = int(d.get("initial_seed", 1337))
	s.is_tutorial = bool(d.get("is_tutorial", false))
	s.era_id = str(d.get("era_id", "modern"))
	s.start_year = int(d.get("start_year", 0))
	s.tick = int(d.get("tick", 0))
	s.rng_state = int(d.get("rng_state", 1))
	s.mp = int(d.get("mp", 12))
	s.total_mp_earned = int(d.get("total_mp_earned", 12))
	s.total_mp_spent = int(d.get("total_mp_spent", 0))
	s.owned_upgrades = (d.get("owned_upgrades", {}) as Dictionary).duplicate(true)
	s.mutation_count = int(d.get("mutation_count", 0))
	s.drift_meter = float(d.get("drift_meter", 0.0))
	s.ability_cooldown_ticks = int(d.get("ability_cooldown_ticks", 0))
	s.resonance_surge_ticks = int(d.get("resonance_surge_ticks", 0))
	s.puppet_ticks = int(d.get("puppet_ticks", 0))
	s.dormancy_ticks = int(d.get("dormancy_ticks", 0))
	s.prion_creep = float(d.get("prion_creep", 0.0))
	s.uprising_ticks = int(d.get("uprising_ticks", 0))
	s.risen_destroyed = float(d.get("risen_destroyed", 0.0))
	s.dead_stall_ref = float(d.get("dead_stall_ref", -1.0))
	s.dead_stall_tick = int(d.get("dead_stall_tick", 0))
	s.resonance_tiers = int(d.get("resonance_tiers", 0))
	s.stats = (d.get("stats", {}) as Dictionary).duplicate(true)
	s.regions = (d.get("regions", {}) as Dictionary).duplicate(true)
	s.collectibles = (d.get("collectibles", []) as Array).duplicate(true)
	s.next_collectible_id = int(d.get("next_collectible_id", 1))
	s.arrivals = (d.get("arrivals", []) as Array).duplicate(true)
	s.next_arrival_id = int(d.get("next_arrival_id", 1))
	s.research_discovered = bool(d.get("research_discovered", false))
	s.research_mobilized = bool(d.get("research_mobilized", false))
	s.research_deployed = bool(d.get("research_deployed", false))
	s.research_progress = float(d.get("research_progress", 0.0))
	s.research_rate_per_day = float(d.get("research_rate_per_day", 0.0))
	s.research_milestones_hit = (d.get("research_milestones_hit", []) as Array).duplicate()
	s.research_top_contributors = (d.get("research_top_contributors", []) as Array).duplicate(true)
	s.research_disruptions = int(d.get("research_disruptions", 0))
	s.cure_deploy_ticks = int(d.get("cure_deploy_ticks", 0))
	s.research_points = float(d.get("research_points", 0.0))
	s.cure_requirement = float(d.get("cure_requirement", 0.0))
	s.cure_eta_days = float(d.get("cure_eta_days", -1.0))
	s.awareness = float(d.get("awareness", 0.0))
	s.awareness_rate_per_day = float(d.get("awareness_rate_per_day", 0.0))
	s.dna_bank = float(d.get("dna_bank", 0.0))
	s.global_gdp = float(d.get("global_gdp", 0.0))
	s.global_gdp_base = float(d.get("global_gdp_base", 0.0))
	s.dna_prev_affected = float(d.get("dna_prev_affected", 0.0))
	s.dna_prev_dead = float(d.get("dna_prev_dead", 0.0))
	s.unlocked_combos = (d.get("unlocked_combos", []) as Array).duplicate()
	s.active_world_event = (d.get("active_world_event", {}) as Dictionary).duplicate(true)
	s.next_world_event_tick = int(d.get("next_world_event_tick", 240))
	s.total_pop = float(d.get("total_pop", 0.0))
	s.global_unexposed = float(d.get("global_unexposed", 0.0))
	s.global_active = float(d.get("global_active", 0.0))
	s.global_collapsed = float(d.get("global_collapsed", 0.0))
	s.global_recovered = float(d.get("global_recovered", 0.0))
	s.global_risen = float(d.get("global_risen", 0.0))
	s.regions_reached = int(d.get("regions_reached", 0))
	s.regions_active = int(d.get("regions_active", 0))
	s.regions_collapsed = int(d.get("regions_collapsed", 0))
	s.peak_global_active = float(d.get("peak_global_active", 0.0))
	s.global_stage = str(d.get("global_stage", "initial_hotspot"))
	s.milestones_triggered = (d.get("milestones_triggered", {}) as Dictionary).duplicate(true)
	s.event_log = (d.get("event_log", []) as Array).duplicate(true)
	s.action_log = (d.get("action_log", []) as Array).duplicate(true)
	s.snapshots = (d.get("snapshots", []) as Array).duplicate(true)
	s.press_name = str(d.get("press_name", ""))
	s.flavor = (d.get("flavor", {}) as Dictionary).duplicate(true) if typeof(d.get("flavor", {})) == TYPE_DICTIONARY else {}
	s.status =str(d.get("status", "ongoing"))
	s.end_tick = int(d.get("end_tick", -1))
	s.end_reason = str(d.get("end_reason", ""))
	s.final_score = int(d.get("final_score", 0))
	s.final_rating = int(d.get("final_rating", 0))
	s.next_ambient_news_tick = int(d.get("next_ambient_news_tick", 48))
	s.last_news_index = int(d.get("last_news_index", -1))
	return s
