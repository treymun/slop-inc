extends Node

## Manual check: the end-of-game news broadcast. Plays a quick campaign headlessly in the sim, hands it to the
## results screen and captures frames through the broadcast. User args: out_dir, status (victory|defeat_countermeasure), era.

func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var want: String = args[1] if args.size() > 1 else "victory"
	var era: String = args[2] if args.size() > 2 else "modern" # e1919: the newsreel version
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "starting_region_id": "chn", "seed": 99, "era": era})
	e.state.mp = 200
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "sy_coughing", "sy_nausea", "sy_vomiting", "ab_cold_1", "ab_heat_1"]:
		e.evolve(nid)
	var lethal: bool = false
	while e.state.status == "ongoing" and e.state.get_day() < 900:
		e.step_tick()
		if e.state.tick % 30 == 0:
			e.collect_all_bubbles()
		if not lethal and e.state.get_day() >= 160:
			lethal = true
			e.state.mp += 500
			for nid in ["sy_pneumonia", "sy_fever", "sy_pulm_oedema", "sy_necrosis", "sy_internal_haem", "sy_haem_shock", "sy_organ_failure"]:
				e.evolve(nid)
	print("ended day ", e.state.get_day(), " status ", e.state.status)
	e.state.status = want   # force the ending under test
	GameState.settings["end_broadcast"] = true
	GameState.settings["symptom_tapes"] = true
	GameState.last_completed_state = e.state
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	var times: Array = [0.6, 9.6, 14.0, 18.0, 22.3, 22.9, 23.6]
	var t0: float = Time.get_ticks_msec() / 1000.0
	for k in range(times.size()):
		var wait: float = float(times[k]) - (Time.get_ticks_msec() / 1000.0 - t0)
		if wait > 0.0:
			await get_tree().create_timer(wait).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("nb_%02d.png" % k))
	for c in scr.get_children():
		print("child ", c.name, " ", c.get_class(), " vis=", (c as CanvasItem).visible if c is CanvasItem else true)
	get_tree().quit()
