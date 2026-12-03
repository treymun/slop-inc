extends Node

## Manual check: the purchase animation (DNA flows from the counter into the hex, fill, ripple, burst).
## User args: out_dir, [era].

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "modern"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 31, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs.engine.state.mp = 300
	for nid in ["sy_nausea", "sy_coughing"]:
		gs.engine.evolve(nid)
	gs.evolution_screen.open(gs.engine, "symptoms")
	await get_tree().create_timer(1.2).timeout
	var ev = gs.evolution_screen
	ev.selected_node_id = "sy_pneumonia" if gs.engine.can_evolve("sy_pneumonia")["ok"] else "sy_vomiting"
	ev._refresh_inspector()
	ev._on_evolve_pressed()
	var t0: int = Time.get_ticks_msec()
	for mark in [0.12, 0.30, 0.50, 0.70, 0.95]:
		while Time.get_ticks_msec() - t0 < int(mark * 1000.0):
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("evo_fx_%03d.png" % int(mark * 100)))
	get_tree().quit()
