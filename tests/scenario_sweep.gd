extends SceneTree

## Scenario and era balance sweep. Plays every scenario from the main menu (the `cfg` dicts are copied from
## MainMenu._historical_scenarios() / _original_scenarios(); keep them in sync) with each BalanceBot strategy for
## its pathogen over several seeds, then each era x pathogen on one difficulty.
##
##   godot --headless --path . --script res://tests/scenario_sweep.gd -- [mode=all|scen|era|gene] [seeds=8]
##         [scen=0,3,12] [era=e1919] [strat=virus_chaos] [diff=standard] [arch=virus] [gene=adp_stealth] [fixseed=1]
##         [cfg_diff=apex] [cfg_origin=jpn] [cfg_mods=none|a,b] [set=path=value;path=value]  (what-ifs; see _apply_overrides)
## (mode=all runs scen then era; mode=gene runs each pathogen with each starting gene, one at a time.)
##
## Prints one "ROW {json}" line per campaign (for external aggregation when the sweep is sharded across processes)
## and summary tables at the end. Seed 0 of each scenario is the scenario's own fixed seed.

const STRATS_BY_ARCH := {
	"bacteria": ["bacteria_stealth", "bacteria_resonance"],
	"virus": ["virus_chaos", "virus_controlled"],
	"fungus": ["fungus_dormant", "fungus_fortress"],   # strat=fungus_quiet runs a local careful line (see _act_fungus_quiet)
	"parasite": ["parasite_puppet"],
	"prion": ["prion_slowburn"],
	"revenant": ["revenant_rise"],
}
const ERA_ORIGINS := ["egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg"]
const MAX_DAY := 2200

var sdata: SimData
var fix_seed: bool = false


func _scenarios() -> Array:
	# [title, cfg] in menu order: historical tab, then original tab
	return [
		["THE SPANISH FLU", {"strain_name": "H1N1-1918", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "usa", "modifier_ids": [], "seed": 19180304, "skip_origin_picker": true, "era": "e1919"}],
		["TYPHUS IN THE EAST", {"strain_name": "Rickettsia", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "rus", "modifier_ids": ["vec_frontier", "adp_cryophile"], "seed": 19181107, "skip_origin_picker": true, "era": "e1919"}],
		["CHOLERA ON THE GANGES", {"strain_name": "Vibrio-VI", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "ind", "modifier_ids": ["vec_maritime"], "seed": 18990601, "skip_origin_picker": true, "era": "e1919"}],
		["THE MANCHURIAN PLAGUE", {"strain_name": "Pestis-21", "archetype_id": "bacteria", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": ["adp_cryophile"], "seed": 19201020, "skip_origin_picker": true, "era": "e1919"}],
		["SLEEPING SICKNESS", {"strain_name": "Trypanosoma", "archetype_id": "parasite", "difficulty_id": "standard", "starting_region_id": "cod", "modifier_ids": [], "seed": 19010815, "skip_origin_picker": true, "era": "e1919"}],
		["NOVEL CORONAVIRUS", {"strain_name": "nCoV-2019", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "chn", "modifier_ids": ["adp_stealth"], "seed": 20191231, "skip_origin_picker": true, "era": "e2019"}],
		["EBOLA IN KIVU", {"strain_name": "Zaire-Kivu", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "cod", "modifier_ids": [], "seed": 20180801, "skip_origin_picker": true, "era": "e2019"}],
		["CANDIDA AURIS", {"strain_name": "C. auris", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "ind", "modifier_ids": ["adp_shield"], "seed": 20190704, "skip_origin_picker": true, "era": "e2019"}],
		["BIRD FLU IN THE HERDS", {"strain_name": "H5N1", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "usa", "modifier_ids": [], "seed": 20240325, "skip_origin_picker": true}],
		["MPOX CLADE IB", {"strain_name": "Mpox-Ib", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "cod", "modifier_ids": ["vec_frontier"], "seed": 20230915, "skip_origin_picker": true}],
		["GREENLAND ZERO", {"strain_name": "Borealis-X", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "grl", "modifier_ids": ["adp_cryophile"], "seed": 91011, "skip_origin_picker": true}],
		["EAST ASIAN DRIFT", {"strain_name": "Virex-Delta", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": [], "seed": 54321, "skip_origin_picker": true}],
		["MADAGASCAR SPORES", {"strain_name": "Myco-Veil", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "mdg", "modifier_ids": ["vec_maritime"], "seed": 77889, "skip_origin_picker": true}],
		["SILENT PASSENGERS", {"strain_name": "Vermis-Pax", "archetype_id": "parasite", "difficulty_id": "standard", "starting_region_id": "bra", "modifier_ids": [], "seed": 31337, "skip_origin_picker": true}],
		["LAYOVER", {"strain_name": "Transit-19", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "gul", "modifier_ids": [], "seed": 20191201, "skip_origin_picker": true, "era": "e2019"}],
		["HOMEWARD BOUND", {"strain_name": "Armistice-19", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "fra", "modifier_ids": ["vec_maritime"], "seed": 19190311, "skip_origin_picker": true, "era": "e1919"}],
		["THE SLOW FOLD", {"strain_name": "Fold-Zero", "archetype_id": "prion", "difficulty_id": "tactical", "starting_region_id": "gbr", "modifier_ids": [], "seed": 27182, "skip_origin_picker": true}],
		["NIGHT SHIFT", {"strain_name": "Lazarus-0", "archetype_id": "revenant", "difficulty_id": "standard", "starting_region_id": "deu", "modifier_ids": [], "seed": 66613, "skip_origin_picker": true}],
	]


func _init() -> void:
	sdata = SimData.get_shared()
	var args: Dictionary = {}
	for a in OS.get_cmdline_user_args():
		var kv: PackedStringArray = str(a).split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	var mode: String = str(args.get("mode", "all"))
	fix_seed = str(args.get("fixseed", "0")) == "1"
	var seeds: int = int(args.get("seeds", "8"))
	var t0: int = Time.get_ticks_msec()
	if args.has("set"):
		_apply_overrides(str(args["set"]))

	if mode == "all" or mode == "scen":
		var pick: Array = []
		if args.has("scen"):
			for s in str(args["scen"]).split(","):
				pick.append(int(s))
		var rows: Array = []
		var scs: Array = _scenarios()
		for i in range(scs.size()):
			if not pick.is_empty() and not pick.has(i):
				continue
			var title: String = scs[i][0]
			var cfg: Dictionary = scs[i][1]
			for strat in _strats_for(str(cfg["archetype_id"]), args):
				if args.has("strat") and str(args["strat"]) != strat:
					continue
				for k in range(seeds):
					var c: Dictionary = cfg.duplicate(true)
					if k > 0:
						c["seed"] = int(cfg["seed"]) + k * 7919
					if args.has("cfg_diff"):
						c["difficulty_id"] = str(args["cfg_diff"])
					if args.has("cfg_origin"):
						c["starting_region_id"] = str(args["cfg_origin"])
					if args.has("cfg_mods"):
						c["modifier_ids"] = [] if str(args["cfg_mods"]) in ["", "none"] else Array(str(args["cfg_mods"]).split(","))
					var row: Dictionary = _play(c, strat, k)
					row["group"] = title
					rows.append(row)
					print("ROW ", JSON.stringify(row))
		_summarise("SCENARIOS (best strategy per scenario first)", rows)

	if mode == "all" or mode == "era":
		var diff: String = str(args.get("diff", "standard"))
		var rows: Array = []
		for era in sdata.era_order():
			if args.has("era") and str(args["era"]) != str(era):
				continue
			for arch in STRATS_BY_ARCH.keys():
				for strat in _strats_for(arch, args):
					if args.has("strat") and str(args["strat"]) != strat:
						continue
					for k in range(seeds):
						var c: Dictionary = {
							"strain_name": "Era_%d" % k, "archetype_id": arch, "difficulty_id": diff,
							"starting_region_id": ERA_ORIGINS[k % ERA_ORIGINS.size()],
							"modifier_ids": ["cat_metabolic"] if k % 3 == 0 else [],
							"seed": 31000 + k * 7919, "era": era,
						}
						var row: Dictionary = _play(c, strat, k)
						row["group"] = "%s %s" % [era, arch]
						rows.append(row)
						print("ROW ", JSON.stringify(row))
		_summarise("ERA x PATHOGEN on " + diff, rows)

	if mode == "gene":
		# Each pathogen with each starting gene (one at a time) and with none, on one era and difficulty.
		# Uses the first strategy listed for the pathogen unless strat= is given.
		var diff_g: String = str(args.get("diff", "standard"))
		var era_g: String = str(args.get("era", sdata.default_era_id()))
		var rows: Array = []
		var genes: Array = [""]
		for m in sdata.modifiers:
			genes.append(str(m["id"]))
		for arch in STRATS_BY_ARCH.keys():
			if args.has("arch") and str(args["arch"]) != arch:
				continue
			var strat_g: String = str(args.get("strat", STRATS_BY_ARCH[arch][0]))
			for gid in genes:
				if args.has("gene") and str(args["gene"]) != gid:
					continue
				for k in range(seeds):
					var c: Dictionary = {
						"strain_name": "Gene_%d" % k, "archetype_id": arch, "difficulty_id": diff_g,
						"starting_region_id": ERA_ORIGINS[k % ERA_ORIGINS.size()],
						"modifier_ids": [gid] if gid != "" else [],
						"seed": 47000 + k * 7919, "era": era_g,
					}
					var row: Dictionary = _play(c, strat_g, k)
					row["group"] = "%s %s" % [arch, gid if gid != "" else "(none)"]
					rows.append(row)
					print("ROW ", JSON.stringify(row))
		_summarise("PATHOGEN x GENE on %s %s" % [era_g, diff_g], rows)

	print("Elapsed %.1fs" % (float(Time.get_ticks_msec() - t0) / 1000.0))
	quit(0)


## What-if tuning without editing data files: set=arch.fungus.research_dampen=0.16;node.ab_fun_eruption.instant_spore_targets=8
## Paths: arch.<id>.<base_stat>, node.<id>.<effect>, mod.<id>.<effect>, diff.<id>.<key>, era.<id>.<key>, bal.<key>
## (era keys read at era switch, such as infra_scale, only apply to eras other than the default).
func _apply_overrides(spec: String) -> void:
	for item in spec.split(";", false):
		var kv: PackedStringArray = item.split("=", true, 1)
		var parts: PackedStringArray = kv[0].split(".")
		var val: float = float(kv[1])
		var target: Dictionary = {}
		var key: String = parts[parts.size() - 1]
		match parts[0]:
			"arch": target = sdata.archetype_by_id[parts[1]]["base_stats"]
			"node": target = sdata.upgrade_by_id[parts[1]]["effects"]
			"mod": target = sdata.modifier_by_id[parts[1]]["effects"]
			"diff": target = sdata.balance["difficulties"][parts[1]]
			"era": target = sdata.balance["eras"][parts[1]]
			"bal": target = sdata.balance
		print("override %s: %s -> %s" % [kv[0], str(target.get(key, "(unset)")), str(val)])
		target[key] = val


func _play(cfg: Dictionary, strat: String, k: int) -> Dictionary:
	var e := SimEngine.new(sdata)
	e.start_new_campaign(cfg)
	if fix_seed:
		# Before 6.2 SimRng.new(seed) ignored its seed (its _init called the global seed()), so every campaign
		# shared one random stream. fixseed=1 re-seeded here; since the fix it changes nothing.
		e.rng.seed(int(cfg["seed"]))
		e.state.rng_state = e.rng.get_state()
	var st: SimState = e.state
	var start_mp: int = st.mp
	var origin: String = str(cfg.get("starting_region_id", ""))
	var bot := RandomNumberGenerator.new()
	bot.seed = int(cfg["seed"])
	var disc_day: int = -1
	var intl_day: int = -1
	var all_day: int = -1
	var deploy_day: int = -1
	var peak_rx: float = 0.0
	var n_regions: int = sdata.regions.size()
	var bad_num: bool = false
	while st.status == "ongoing" and st.get_day() < MAX_DAY:
		e.step_tick()
		st = e.state
		if disc_day < 0 and st.research_discovered:
			disc_day = st.get_day()
		if intl_day < 0 and st.regions_reached >= 2:
			intl_day = st.get_day()
		if all_day < 0 and st.regions_reached >= n_regions:
			all_day = st.get_day()
		if deploy_day < 0 and st.research_deployed:
			deploy_day = st.get_day()
		peak_rx = maxf(peak_rx, st.research_progress)
		if st.tick % 6 == 0:
			if is_nan(st.global_active) or is_nan(st.research_progress) or st.global_active < -1.0:
				bad_num = true
			BalanceBot.click_bubbles(e, bot)
		if st.tick % 12 == 0:
			if strat == "fungus_quiet":
				_act_fungus_quiet(e)
			else:
				BalanceBot.act(e, strat)
	var ors: Dictionary = st.regions.get(st.starting_region_id, {})
	return {
		"strat": strat, "k": k, "seed": int(cfg["seed"]), "era": st.era_id, "diff": st.difficulty_id,
		"arch": st.archetype_id, "origin": origin, "origin_used": st.starting_region_id,
		"origin_ok": st.starting_region_id == origin and sdata.region_by_id.has(origin),
		"mods_req": (cfg.get("modifier_ids", []) as Array).size(), "mods_ok": st.modifier_ids.size(),
		"status": st.status, "timeout": st.get_day() >= MAX_DAY, "day": st.get_day(),
		"reached": st.regions_reached, "n_regions": n_regions,
		"rx": snappedf(st.research_progress, 0.1), "peak_rx": snappedf(peak_rx, 0.1),
		"disc": disc_day, "intl": intl_day, "all": all_day, "deploy": deploy_day,
		"dead": snappedf(st.global_collapsed / maxf(1.0, st.total_pop), 0.001),
		"surv": int(st.global_unexposed + st.global_recovered),
		"dna": st.total_mp_earned, "upg": st.owned_upgrades.size(), "mut": st.mutation_count,
		"origin_pop": int(float(ors.get("pop", 0.0))), "bad_num": bad_num,
		"start_mp": start_mp, "fixseed": fix_seed,
	}


## The strategies to run for a pathogen: its BalanceBot lines, or just strat= when that names one of its lines
## (including local ones such as fungus_quiet).
func _strats_for(arch: String, args: Dictionary) -> Array:
	if args.has("strat"):
		var s: String = str(args["strat"])
		return [s] if s.begins_with(arch + "_") else []
	return STRATS_BY_ARCH[arch]


## A careful Fungus player: Spore Burst on cooldown, Cure resistance early, no symptoms until the world is
## covered (BalanceBot's fortress line buys cheap symptoms whenever it can't afford the next ability).
func _act_fungus_quiet(e: SimEngine) -> void:
	var st: SimState = e.state
	var tot_n: int = e.data.regions.size()
	var reached_r: float = float(st.regions_reached) / maxf(1.0, float(tot_n))
	var aff_r: float = (st.global_active + st.global_collapsed) / maxf(1.0, st.total_pop)
	if e.can_use_active_ability()["ok"] and st.regions_reached < tot_n:
		e.use_active_ability()
	if st.research_progress >= 55.0:
		for nid in ["ab_reshuffle_1", "ab_reshuffle_2", "ab_reshuffle_3"]:
			if e.can_evolve(nid)["ok"]:
				e.evolve(nid)
				break
	var queue: Array = []
	if (reached_r < 0.88 or aff_r < 0.70) and st.get_day() < 380:
		queue = ["ab_fun_spore_1", "ab_hardening_1", "ab_drug_1", "ab_fun_spore_2", "tr_rodent_1", "ab_cold_1", "ab_fun_eruption",
			"ab_hardening_2", "tr_water_1", "ab_drug_2", "ab_heat_1", "ab_fun_hardening", "tr_rodent_2", "tr_air_1", "tr_water_2"]
	else:
		queue = ["ab_hardening_1", "ab_hardening_2", "sy_coughing", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_organ_failure",
			"sy_anaemia", "sy_haemophilia", "sy_internal_haem", "sy_haem_shock"]
	for nid in queue:
		if e.can_evolve(nid)["ok"]:
			e.evolve(nid)
			return


func _median(a: Array) -> float:
	if a.is_empty():
		return -1.0
	var b: Array = a.duplicate()
	b.sort()
	var n: int = b.size()
	return float(b[n / 2]) if n % 2 == 1 else (float(b[n / 2 - 1]) + float(b[n / 2])) * 0.5


func _summarise(title: String, rows: Array) -> void:
	# Group by (group, strategy)
	var groups: Dictionary = {}
	var order: Array = []
	for r in rows:
		var key: String = "%s|%s" % [r["group"], r["strat"]]
		if not groups.has(key):
			groups[key] = []
			order.append(key)
		groups[key].append(r)
	print("\n=== %s ===" % title)
	print("%-24s %-19s %3s %5s %3s %3s %3s %3s | %5s %5s %5s | %5s %4s %4s %4s | %s" % [
		"group", "strategy", "n", "win%", "W", "Cur", "Brn", "TO", "dMed", "dMin", "dMax", "reach", "disc", "intl", "rx", "flags"])
	for key in order:
		var g: Array = groups[key]
		var w: int = 0
		var cu: int = 0
		var bu: int = 0
		var to: int = 0
		var days: Array = []
		var reach: Array = []
		var disc: Array = []
		var intl: Array = []
		var rx: Array = []
		var flags: Dictionary = {}
		for r in g:
			if r["timeout"]:
				to += 1
			elif r["status"] == "victory":
				w += 1
			elif r["status"] == "defeat_countermeasure":
				cu += 1
			else:
				bu += 1
			days.append(int(r["day"]))
			reach.append(int(r["reached"]))
			if int(r["disc"]) >= 0:
				disc.append(int(r["disc"]))
			if int(r["intl"]) >= 0:
				intl.append(int(r["intl"]))
			rx.append(float(r["rx"]))
			if not r["origin_ok"]:
				flags["ORIGIN_FALLBACK"] = true
			if int(r["mods_ok"]) != int(r["mods_req"]):
				flags["GENE_DROPPED"] = true
			if r["bad_num"]:
				flags["NAN"] = true
			if int(r["day"]) < 120:
				flags["FAST_END"] = true
			if int(r["reached"]) <= 1:
				flags["NEVER_ESCAPED"] = true
		var gk: PackedStringArray = key.split("|")
		print("%-24s %-19s %3d %5.0f %3d %3d %3d %3d | %5.0f %5.0f %5.0f | %5.0f %4.0f %4.0f %4.0f | %s" % [
			gk[0].substr(0, 24), gk[1], g.size(), 100.0 * w / maxf(1.0, g.size()), w, cu, bu, to,
			_median(days), days.min(), days.max(), _median(reach), _median(disc), _median(intl), _median(rx),
			", ".join(PackedStringArray(flags.keys()))])
