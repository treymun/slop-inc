extends Node

## Manual check: the globe view mid-game. User arg: out png path.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "user://globe.png"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("ind")
	GameState.settings["show_hover_tooltip"] = false
	gs.engine.state.mp = 200
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing"]:
		gs.engine.evolve(nid)
	while gs.engine.state.get_day() < 160:
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._toggle_globe()
	await get_tree().create_timer(2.5).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	GameState.settings["show_hover_tooltip"] = true
	get_tree().quit()
