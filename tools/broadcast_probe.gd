extends Node

## Manual check: the end-of-game news broadcast. Plays a whole campaign in the sim to its real end (a lethal build, so
## the world dies as in a won game), hands it to the results screen and captures frames through the broadcast.
## User args: out_dir, era=<id>, status=<victory|defeat_countermeasure> (forces the ending), lift=<0..1> (override
## the map's replay_lift to compare), mild (a non-lethal build instead).

func _ready() -> void:
	var args := PackedStringArray()
	var era: String = "modern"
	var want: String = ""
	var lift: float = -1.0
	var lethal: bool = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		elif a.begins_with("status="):
			want = a.substr(7)
		elif a.begins_with("lift="):
			lift = float(a.substr(5))
		elif a == "mild":
			lethal = false
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	GameState.career["last_era"] = era
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "casual", "starting_region_id": "chn", "seed": 77, "era": era})
	var order: Array = ["tr_air_1", "tr_water_1", "tr_air_2", "tr_water_2", "tr_bird_1", "tr_rodent_1", "ab_cold_1", "ab_heat_1", "ab_drug_1", "ab_cold_2", "ab_heat_2", "ab_drug_2", "ab_hardening_1", "ab_hardening_2", "sy_coughing", "sy_sneezing", "sy_fever", "sy_pneumonia", "sy_insomnia", "sy_paranoia", "sy_immune_supp", "sy_systemic_inf", "sy_internal_haem", "sy_organ_failure", "sy_haem_shock", "sy_coma", "sy_necrosis"]
	if not lethal:
		order = order.slice(0, 16)
	var ticks: int = 0
	while e.state.status == "ongoing" and ticks < 20000:
		e.step_tick()
		ticks += 1
		if e.state.tick % 20 == 0:
			e.collect_all_bubbles()
			e.state.mp = maxi(e.state.mp, 400)
			for nid in order:
				e.evolve(nid)
	print("ended: ", e.state.status, " day ", e.state.get_day(), " snaps ", e.state.snapshots.size())
	if want != "":
		e.state.status = want
	GameState.settings["end_broadcast"] = true
	GameState.settings["symptom_tapes"] = true
	GameState.last_completed_state = e.state
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	if lift >= 0.0:
		await get_tree().process_frame
		for c in scr.get_children():
			if c is NewsBroadcast:
				(c as NewsBroadcast)._map.replay_lift = lift
	var times: Array = [2.4, 4.5, 6.5, 8.2, 9.4, 12.0, 15.2, 18.5]
	var t0: float = Time.get_ticks_msec() / 1000.0
	for k in range(times.size()):
		var wait: float = float(times[k]) - (Time.get_ticks_msec() / 1000.0 - t0)
		if wait > 0.0:
			await get_tree().create_timer(wait).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("nb_%s_%02d.png" % [era, k]))
	get_tree().quit()
