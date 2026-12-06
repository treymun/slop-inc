extends SceneTree

## Day-by-day trace of one bot campaign (balance work on a single pathogen):
##   godot --headless --path . --script res://tests/rev_trace.gd -- [arch=revenant] [strat=revenant_rise]
##         [origin=chn] [seed=38919] [diff=standard] [every=20]

func _init() -> void:
	var args: Dictionary = {}
	for a in OS.get_cmdline_user_args():
		var kv: PackedStringArray = a.split("=", true, 1)
		if kv.size() == 2:
			args[kv[0]] = kv[1]
	var sdata := SimData.get_shared()
	var e := SimEngine.new(sdata)
	var arch: String = str(args.get("arch", "revenant"))
	var strat: String = str(args.get("strat", "revenant_rise"))
	e.start_new_campaign({"strain_name": "Trace", "archetype_id": arch, "difficulty_id": str(args.get("diff", "standard")),
		"starting_region_id": str(args.get("origin", "chn")), "modifier_ids": [], "seed": int(args.get("seed", 38919)),
		"era": str(args.get("era", "modern"))})
	var every: int = int(args.get("every", 20))
	var bot := RandomNumberGenerator.new()
	bot.seed = 1
	var st: SimState = e.state
	while st.status == "ongoing" and st.get_day() < int(args.get("until", 2200)):
		e.step_tick()
		st = e.state
		if st.tick % 6 == 0:
			BalanceBot.click_bubbles(e, bot)
		if st.tick % 12 == 0:
			BalanceBot.act(e, strat)
		if args.has("watch") and st.tick % (6 * every) == 0:
			var wr: Dictionary = st.regions[str(args["watch"])]
			print("   watch u %.0f a %.0f r %.0f c %.0f risen %.2f govt %d resp %.2f first %d" % [float(wr["unexposed"]), float(wr["active"]), float(wr["recovered"]), float(wr["collapsed"]), float(wr.get("risen", 0.0)), int(wr.get("govt_stage", 0)), float(wr["response_level"]), int(wr["first_exposed_tick"])])
		if st.tick % (6 * every) == 0:
			var tp: float = maxf(1.0, st.total_pop)
			print("d%4d reach %3d  act %5.1f%%  dead %5.1f%%  risen %5.2f%%  rec %4.1f%%  cure %5.1f%%  disc %s  inf %.1f  leth %.1f  sev %.1f  dna %d  upg %d  killed %.2f%%" % [
				st.get_day(), st.regions_reached, st.global_active / tp * 100.0, st.global_collapsed / tp * 100.0,
				st.global_risen / tp * 100.0, st.global_recovered / tp * 100.0, st.research_progress,
				"Y" if st.research_discovered else "n", float(st.stats["dispersal"]), float(st.stats["virulence"]),
				float(st.stats["salience"]), st.mp, st.owned_upgrades.size(), st.risen_destroyed / tp * 100.0])
	var rows: Array = []
	for rid in st.regions.keys():
		var rs: Dictionary = st.regions[rid]
		var liv: float = float(rs["unexposed"]) + float(rs["recovered"]) + float(rs["active"])
		if liv >= 1.0 or float(rs.get("risen", 0.0)) >= 1.0:
			rows.append([liv, rid, float(rs.get("risen", 0.0)), int(rs.get("govt_stage", 0)), float(rs["pop"])])
	rows.sort_custom(func(a, b): return a[0] > b[0])
	for r in rows.slice(0, 12):
		print("  left %s living %.0f risen %.1f govt %d pop %.0f" % [r[1], r[0], r[2], r[3], r[4]])
	print("globals active %.3f risen %.3f arrivals %d" % [st.global_active, st.global_risen, st.arrivals.size()])
	for rid in st.regions.keys():
		var rr: Dictionary = st.regions[rid]
		if float(rr.get("risen", 0.0)) > 0.0 or float(rr["active"]) > 0.0:
			print("  nz %s risen %.4f active %.4f" % [rid, float(rr.get("risen", 0.0)), float(rr["active"])])
	print("END ", st.status, " day ", st.get_day(), " owned ", st.owned_upgrades.keys())
	quit()
