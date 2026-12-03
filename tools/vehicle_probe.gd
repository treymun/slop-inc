extends Node

## Manual check: vehicles at three zoom levels over the Mediterranean, open world (day ~20).

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "standard", "seed": 99, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("ita")
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	for _t in range(120):
		gs.engine.step_tick()
	gs.map_view.refresh_gpu_state()
	var shots := [[Vector2(0.53, 0.40), 1.05, "veh_world.png"], [Vector2(0.535, 0.30), 2.4, "veh_mid.png"], [Vector2(0.545, 0.315), 5.5, "veh_close.png"]]
	for sh in shots:
		gs.map_view.target_cam_center = sh[0]
		gs.map_view.target_zoom = sh[1]
		await get_tree().create_timer(2.5).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join(sh[2]))
	GameState.settings["show_hover_tooltip"] = true
	get_tree().quit()
