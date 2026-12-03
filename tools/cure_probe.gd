extends Node

## Manual check: the Cure rolling out across North America (sweep edge shape). User arg: out_dir.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "brutal", "seed": 77, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("mex")
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["cinematics"] = false
	gs.engine.state.mp = 400
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "sy_coughing", "sy_rash", "sy_nausea", "sy_vomiting", "sy_fever", "sy_pneumonia"]:
		gs.engine.evolve(nid)
	var seen: bool = false
	while gs.engine.state.status == "ongoing" and gs.engine.state.get_day() < 900:
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if gs.engine.state.research_deployed:
			if not seen:
				seen = true
			elif float(gs.engine.state.regions["usa"].get("cure_cov", 0.0)) > 0.4 or gs.engine.state.tick % 60 == 0 and gs.engine.state.get_day() > 0:
				var cc: float = 0.0
				for rid in ["usa", "can", "mex"]:
					cc = maxf(cc, float(gs.engine.state.regions[rid].get("recovered", 0.0)) / maxf(1.0, float(gs.engine.state.regions[rid]["pop"])))
				if cc > 0.35:
					break
	print("day ", gs.engine.state.get_day(), " status ", gs.engine.state.status, " deployed ", gs.engine.state.research_deployed)
	gs.map_view.refresh_gpu_state()
	gs._set_speed(1)
	gs.map_view.target_cam_center = Vector2(0.24, 0.30)
	gs.map_view.target_zoom = 2.6
	await get_tree().create_timer(3.0).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out_dir.path_join("cure_na.png"))
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["cinematics"] = true
	get_tree().quit()
