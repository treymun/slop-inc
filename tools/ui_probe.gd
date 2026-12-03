extends Node

## Manual check: toasts, the country hover card and the tutorial coach over a mid-game map. User args: out_dir, [era].

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": (OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "modern")}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("bra")
	gs.engine.state.mp = 200
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing"]:
		gs.engine.evolve(nid)
	while gs.engine.state.get_day() < 140:
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(0)
	gs.map_view.target_cam_center = Vector2(0.33, 0.62)
	gs.map_view.target_zoom = 2.4
	gs._push_toast("DISEASE DISCOVERED", "Scientists have identified Probe.", ThemeFactory.COL_CRIMSON_HOT)
	gs._push_toast("SYMPTOM COMBO", "Lung Rot — coughing and pneumonia feed each other.", ThemeFactory.COL_AMBER)
	GameState.settings["show_hover_tooltip"] = true
	await get_tree().create_timer(1.2).timeout
	gs.map_view.hovered_region_id = "bra"

	await get_tree().create_timer(0.4).timeout
	await _snap(out_dir.path_join("ui_toasts.png"))
	gs.country_inspector.show_region("bra", gs.engine.state)
	gs._push_toast("LOCKDOWN", "Brazil has closed its %s to slow Probe." % ("ports" if EraStyle.is_1919() else "airports"), ThemeFactory.COL_AMBER)
	await get_tree().create_timer(0.8).timeout
	await _snap(out_dir.path_join("ui_toast_inspector.png"))
	gs.country_inspector.visible = false
	gs._tutorial_step = 2
	gs._show_tutorial_step()
	await get_tree().create_timer(0.8).timeout
	await _snap(out_dir.path_join("ui_tutorial.png"))
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
