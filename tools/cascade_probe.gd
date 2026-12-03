extends Node

## Manual check: the evolution web's opening wave (frames every 0.1 s). User arg: out_dir.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "standard", "seed": 31, "skip_origin_picker": false}
	GameState.settings["symptom_tapes"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	gs.engine.state.mp = 600
	for nid in ["sy_coughing", "sy_nausea", "sy_pneumonia", "sy_vomiting", "sy_rash"]:
		gs.engine.evolve(nid)
	await get_tree().create_timer(0.3).timeout
	gs.evolution_screen.open(gs.engine, "symptoms")
	for k in range(5):
		await get_tree().create_timer(0.08).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("cas_%d.png" % k))
	GameState.settings["symptom_tapes"] = true
	get_tree().quit()
