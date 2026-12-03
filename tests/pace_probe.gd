extends SceneTree

## Pacing probe: when do infections and deaths pass key milestones in a bot campaign?
## godot --headless --path . --script res://tests/pace_probe.gd -- <difficulty> <runs> [strategy-prefix]

func _init() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var diff: String = args[0] if args.size() > 0 else "standard"
	var runs: int = int(args[1]) if args.size() > 1 else 3
	var only: String = args[2] if args.size() > 2 else ""
	var sdata := SimData.get_shared()
	var strategies := [["bacteria", "bacteria_stealth"], ["virus", "virus_chaos"], ["fungus", "fungus_fortress"], ["parasite", "parasite_puppet"], ["prion", "prion_slowburn"]]
	var origins := ["chn", "usa", "bra", "egy", "fra", "ind"]
	var inf_marks := [1000.0, 1.0e6, 1.0e8, 1.0e9, 4.0e9]
	var dead_marks := [1000.0, 1.0e6, 1.0e8, 1.0e9, 4.0e9]
	for sp in strategies:
		if only != "" and not str(sp[1]).begins_with(only):
			continue
		for i in range(runs):
			var e := SimEngine.new(sdata)
			var origin: String = origins[i % origins.size()]
			e.start_new_campaign({"strain_name": "P", "archetype_id": sp[0], "difficulty_id": diff, "starting_region_id": origin, "seed": 1234 + i * 77})
			var r := RandomNumberGenerator.new()
			r.seed = 9 + i
			var hit_inf: Array = []
			var hit_dead: Array = []
			var peak_daily_inf: float = 0.0
			var peak_daily_dead: float = 0.0
			var prev_inf_total: float = 0.0
			var prev_dead: float = 0.0
			var origin_half: int = -1
			while e.state.status == "ongoing" and e.state.get_day() < 2200:
				e.step_tick()
				if e.state.tick % 6 == 0:
					BalanceBot.click_bubbles(e, r)
					var st: SimState = e.state
					var ever: float = st.global_active + st.global_collapsed + st.global_recovered
					var dead: float = st.global_collapsed
					peak_daily_inf = maxf(peak_daily_inf, ever - prev_inf_total)
					peak_daily_dead = maxf(peak_daily_dead, dead - prev_dead)
					prev_inf_total = ever
					prev_dead = dead
					while hit_inf.size() < inf_marks.size() and ever >= float(inf_marks[hit_inf.size()]):
						hit_inf.append(st.get_day())
					while hit_dead.size() < dead_marks.size() and dead >= float(dead_marks[hit_dead.size()]):
						hit_dead.append(st.get_day())
					var ors: Dictionary = st.regions[origin]
					if origin_half < 0 and float(ors["active"]) + float(ors["collapsed"]) >= float(ors["pop"]) * 0.5:
						origin_half = st.get_day()
				if e.state.tick % 12 == 0:
					BalanceBot.act(e, sp[1])
			print("%-17s %s %-3s end d%4d %-22s | inf 1k/1M/100M/1B/4B d%s | dead d%s | origin 50%% d%d | peak/day inf %s dead %s" % [
				sp[1], diff, origin, e.state.get_day(), e.state.status, str(hit_inf), str(hit_dead), origin_half,
				FormatUtil.format_exact_short(peak_daily_inf), FormatUtil.format_exact_short(peak_daily_dead)])
	quit(0)
