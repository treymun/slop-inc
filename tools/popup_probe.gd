extends Node

## Manual check: frames of a DNA token popping and its motes flying to the Evolve button.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "standard", "seed": 31, "skip_origin_picker": false}
	GameState.settings["cinematics"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	gs.map_view.target_cam_center = Vector2(0.51, 0.30)
	gs.map_view.target_zoom = 2.2
	await get_tree().create_timer(1.0).timeout
	if gs.engine.state.collectibles.is_empty():
		print("no token")
		get_tree().quit()
		return
	var c: Dictionary = gs.engine.state.collectibles[0]
	gs._on_map_collectible_clicked(int(c["id"]), Vector2.ZERO)
	for t in [0.06, 0.30, 0.55]:
		await get_tree().create_timer(t if t == 0.06 else 0.24).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("pop_%d.png" % int(t * 100)))
	GameState.settings["cinematics"] = true
	get_tree().quit()
