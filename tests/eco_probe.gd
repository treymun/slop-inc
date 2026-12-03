extends SceneTree

## Traces the world and a few national economies through one bot campaign (manual check, not part of the suite).

func _init() -> void:
	var sdata := SimData.get_shared()
	var e := SimEngine.new(sdata)
	e.start_new_campaign({"strain_name": "Eco", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "egy", "seed": 202801})
	var r := RandomNumberGenerator.new()
	r.seed = 1
	var last_print: int = -100
	while e.state.status == "ongoing" and e.state.get_day() < 900:
		e.step_tick()
		if e.state.tick % 6 == 0:
			BalanceBot.click_bubbles(e, r)
		if e.state.tick % 12 == 0:
			BalanceBot.act(e, "bacteria_stealth")
		if e.state.get_day() - last_print >= 60 and e.state.tick % 6 == 0:
			last_print = e.state.get_day()
			var g: float = e.state.global_gdp / maxf(1.0, e.state.global_gdp_base)
			var line: String = "day %d  world $%.1fT (%.0f%%)  inf %.0f%%  dead %.0f%%" % [e.state.get_day(), e.state.global_gdp / 1e12, g * 100.0, e.state.global_active / e.state.total_pop * 100.0, e.state.global_collapsed / e.state.total_pop * 100.0]
			for cid in ["usa", "chn", "deu", "egy", "ind"]:
				line += "  %s %.0f%%" % [cid.to_upper(), float(e.state.regions[cid]["eco_idx"]) * 100.0]
			print(line, "  vir=", snappedf(float(e.state.stats["virulence"]), 0.1), " sal=", snappedf(float(e.state.stats["salience"]), 0.1), " cure=", snappedf(e.state.research_progress, 0.1), " deployed=", e.state.research_deployed)
			if false:
				for rid in e.state.regions.keys():
					var rs: Dictionary = e.state.regions[rid]
					var alive: float = float(rs["unexposed"]) + float(rs["active"]) + float(rs["recovered"])
					if alive >= 1.0:
						print("   survivor ", rid, " unexp=", snappedf(float(rs["unexposed"]), 0.1), " act=", snappedf(float(rs["active"]), 0.1), " rec=", snappedf(float(rs["recovered"]), 0.1), " front=", rs.get("front"), " first=", rs["first_exposed_tick"])
	print("end ", e.state.status, " day ", e.state.get_day())
	quit(0)
