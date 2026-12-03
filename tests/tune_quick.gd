extends SceneTree

## Quick balance probe: `godot --headless --script res://tests/tune_quick.gd -- <difficulty> <runs_per_strategy> [era=e1919|e2019|modern]`

func _init() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var diff: String = args[0] if args.size() > 0 else "standard"
	var runs: int = int(args[1]) if args.size() > 1 else 4
	var sdata := SimData.get_shared()
	var strategies := [["bacteria", "bacteria_stealth"], ["bacteria", "bacteria_resonance"], ["virus", "virus_chaos"], ["virus", "virus_controlled"], ["fungus", "fungus_dormant"], ["fungus", "fungus_fortress"], ["parasite", "parasite_puppet"], ["prion", "prion_slowburn"]]
	var origins := ["egy", "chn", "usa", "bra", "fra", "ind", "grl", "mdg"]
	var tot_w: int = 0
	var tot_n: int = 0
	var dna_src: Dictionary = {}
	var t0: int = Time.get_ticks_msec()
	var only: String = args[2] if args.size() > 2 and args[2] != "diag" and not args[2].begins_with("k=") and not args[2].begins_with("era=") else ""
	var era: String = sdata.default_era_id()
	for a in args:
		if a.begins_with("era="):
			era = a.substr(4)
	print("era: ", era)
	# optional "k=<value>" overrides this difficulty's cure_points_k (for tuning without editing balance.json)
	for a in args:
		if a.begins_with("k="):
			sdata.balance["difficulties"][diff]["cure_points_k"] = float(a.substr(2))
			print("cure_points_k override: ", a.substr(2))
	for sp in strategies:
		if only != "" and not str(sp[1]).begins_with(only) and not (only == "new" and str(sp[0]) in ["parasite", "prion"]):
			continue
		var w: int = 0
		var rx_l: int = 0
		var burn: int = 0
		var days: float = 0.0
		var dna: float = 0.0
		var rx: float = 0.0
		var disc: float = 0.0
		var reach: float = 0.0
		var alive_end: float = 0.0
		for i in range(runs):
			var e := SimEngine.new(sdata)
			e.start_new_campaign({"strain_name": "T", "archetype_id": sp[0], "difficulty_id": diff, "starting_region_id": origins[i % origins.size()], "seed": 5000 + i * 7919 + tot_n * 31, "modifier_ids": ["cat_metabolic"] if i % 3 == 0 else [], "era": era})
			var r := RandomNumberGenerator.new()
			r.seed = 77 + i
			var disc_day: int = -1
			while e.state.status == "ongoing" and e.state.get_day() < 2200:
				e.step_tick()
				if disc_day < 0 and e.state.research_discovered:
					disc_day = e.state.get_day()
				if e.state.tick % 6 == 0:
					BalanceBot.click_bubbles(e, r)
				if e.state.tick % 12 == 0:
					BalanceBot.act(e, sp[1])
			tot_n += 1
			days += e.state.get_day()
			dna += e.state.total_mp_earned
			rx += e.state.research_progress
			reach += e.state.regions_reached
			disc += float(disc_day)
			alive_end += e.state.global_unexposed + e.state.global_recovered
			for k in e.dna_stats.keys():
				dna_src[k] = int(dna_src.get(k, 0)) + int(e.dna_stats[k])
			if e.state.status == "defeat_burnout" and OS.get_cmdline_user_args().has("diag"):
				var rows: Array = []
				for rid in e.state.regions.keys():
					var rs: Dictionary = e.state.regions[rid]
					var alive: float = float(rs["unexposed"]) + float(rs["recovered"])
					if alive >= 1.0:
						rows.append([alive, rid, int(rs["first_exposed_tick"]), snappedf(float(rs["collapsed"]) / float(rs["pop"]), 0.001), rs["air_open"], rs["sea_open"], rs["land_open"], snappedf(float(rs["unexposed"]),1), snappedf(float(rs["recovered"]),1)])
				rows.sort_custom(func(a, b): return a[0] > b[0])
				print("   burnout survivors (", sp[1], "): ", rows.slice(0, 6))
			match e.state.status:
				"victory": w += 1
				"defeat_countermeasure": rx_l += 1
				_: burn += 1
		tot_w += w
		var n: float = float(runs)
		print("%-18s W %d/%d  Rx-loss %d  Burn %d | day %4.0f  disc %4.0f  rx %4.1f%%  reach %5.1f  DNA %4.0f  survivors %s" % [sp[1], w, runs, rx_l, burn, days / n, disc / n, rx / n, reach / n, dna / n, str(int(alive_end / n))])
	print("TOTAL %s: %d/%d wins (%.0f%%) in %.1fs" % [diff, tot_w, tot_n, 100.0 * tot_w / maxf(1, tot_n), (Time.get_ticks_msec() - t0) / 1000.0])
	var per: Dictionary = {}
	for k in dna_src.keys():
		per[k] = int(dna_src[k] / maxf(1, tot_n))
	print("DNA per campaign by source: ", per)
	quit(0)
