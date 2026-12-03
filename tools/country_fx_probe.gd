extends Node

## Manual check: a mid-pandemic world with fully infected and fully dead countries, captured at several
## zooms (two frames each, 0.4 s apart, to judge motion). Frames go to the folder given as a user arg.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var stop_day: int = int(OS.get_cmdline_user_args()[1]) if OS.get_cmdline_user_args().size() > 1 else 150
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("deu")
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["daynight"] = false
	GameState.settings["cinematics"] = false
	gs.engine.state.mp = 400
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_rodent_1", "tr_livestock_1", "tr_bird_1", "tr_insect_1", "ab_cold_1", "ab_heat_1", "ab_drug_1"]:
		gs.engine.evolve(nid)
	var lethal_done: bool = false
	while gs.engine.state.get_day() < stop_day and gs.engine.state.status == "ongoing":
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if not lethal_done and gs.engine.state.get_day() >= 110:
			lethal_done = true
			gs.engine.state.mp += 400
			for nid in ["sy_coughing", "sy_rash", "sy_nausea", "sy_vomiting", "sy_pneumonia", "sy_fever", "sy_pulm_oedema", "sy_sweating", "sy_insomnia", "sy_paranoia", "sy_necrosis", "sy_internal_haem", "sy_haem_shock", "sy_organ_failure"]:
				gs.engine.evolve(nid)
	gs.map_view.refresh_gpu_state()
	print("day ", gs.engine.state.get_day(), " dead ", int(gs.engine.state.global_collapsed / gs.engine.state.total_pop * 100.0), "% infected ", int(gs.engine.state.global_active / gs.engine.state.total_pop * 100.0), "%")
	var shots := [[Vector2(0.53, 0.26), 2.6, "fx_europe"], [Vector2(0.515, 0.245), 5.5, "fx_close"], [Vector2(0.53, 0.40), 1.05, "fx_world"]]
	for sh in shots:
		gs.map_view.target_cam_center = sh[0]
		gs.map_view.target_zoom = sh[1]
		await get_tree().create_timer(2.0).timeout
		for f in range(2):
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			img.linear_to_srgb()
			img.save_png(out_dir.path_join("%s_%d.png" % [sh[2], f]))
			await get_tree().create_timer(0.4).timeout
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["daynight"] = true
	GameState.settings["cinematics"] = true
	get_tree().quit()
