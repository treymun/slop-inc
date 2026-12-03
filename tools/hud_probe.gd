extends Node

## Manual check: the in-game HUD at a given day (user args: out_dir, day). Also fires one event-cam inset.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := PackedStringArray()
	var era: String = "modern"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4) # any position: era=e1919 | e2019 | modern
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var stop_day: int = int(args[1]) if args.size() > 1 else 120
	if args.size() > 3:
		get_tree().root.content_scale_factor = float(args[3])
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("chn")
	GameState.settings["show_hover_tooltip"] = false
	gs.engine.state.mp = 300
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing", "sy_nausea"]:
		gs.engine.evolve(nid)
	while gs.engine.state.get_day() < stop_day and gs.engine.state.status == "ongoing":
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(1)
	await get_tree().create_timer(2.0).timeout
	await _snap(out_dir.path_join("hud_%d.png" % stop_day))
	if args.size() > 2 and args[2] == "stats":
		gs.stats_overlay.open(gs.engine.state)
		await get_tree().create_timer(0.8).timeout
		await _snap(out_dir.path_join("stats.png"))
	if args.size() > 2 and (args[2] == "pipins" or args[2] == "full"):
		gs.country_inspector.show_region("chn", gs.engine.state)
		await get_tree().create_timer(0.3).timeout
	if args.size() > 2 and args[2] == "full":
		# era check: a notice, the country panel and the event cam together
		gs._push_toast("LOCKDOWN", "France has closed its ports. Ships are being turned away.", ThemeFactory.COL_AMBER)
		gs.map_view._cine_last = -999.0
		GameState.settings["cinematics"] = true
		gs.map_view.play_cinematic("ind", "INDIA HAS FALLEN", "Its government, hospitals and labs have stopped working", ThemeFactory.COL_CRIMSON)
		await get_tree().create_timer(1.8).timeout
		await _snap(out_dir.path_join("full.png"))
	if args.size() > 2 and args[2].begins_with("pip"):
		gs.map_view._cine_last = -999.0
		GameState.settings["cinematics"] = true
		gs.map_view.play_cinematic("ind", "INDIA HAS FALLEN", "Its government, hospitals and labs have stopped working", ThemeFactory.COL_CRIMSON)
		print("pip: cine=", GameState.settings.get("cinematics"), " vis=", gs.map_view._pip.visible, " ev=", gs.map_view._pip_ev.keys(), " globe=", gs.map_view.globe_active)
		for k in range(3):
			await get_tree().create_timer(1.6).timeout
			await _snap(out_dir.path_join("pip_%d.png" % k))
			print("pip t=", gs.map_view._pip_ev.get("t", -1), " pos=", gs.map_view._pip.position, " size=", gs.map_view._pip.size, " vis=", gs.map_view._pip.is_visible_in_tree())
	GameState.settings["show_hover_tooltip"] = true
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
