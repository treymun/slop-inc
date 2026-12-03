extends Node

## Manual check: every screen at other window shapes, resizing a running game (user args: out_dir, era).
## 21:9 ultrawide, 16:10, 4:3 and back to 16:9; captures HUD, evolution, the world screen and pause at each.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "modern"
	GameState.pending_loaded_state = null
	GameState.settings["cinematics"] = false
	GameState.pending_campaign_config = {"strain_name": "Aspect", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("chn")
	gs.engine.state.mp = 300
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing"]:
		gs.engine.evolve(nid)
	while gs.engine.state.get_day() < 220:
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(1)
	for sz in [Vector2i(1680, 720), Vector2i(1440, 900), Vector2i(1200, 900), Vector2i(1600, 900)]:
		get_window().size = sz
		await get_tree().create_timer(0.8).timeout
		var tag: String = "%dx%d" % [sz.x, sz.y]
		gs.country_inspector.show_region("chn", gs.engine.state)
		gs.country_inspector.visible = true
		await get_tree().create_timer(0.5).timeout
		await _snap(out_dir.path_join("hud_%s.png" % tag))
		gs.country_inspector.visible = false
		gs.evolution_screen.open(gs.engine, "symptoms")
		await get_tree().create_timer(0.8).timeout
		await _snap(out_dir.path_join("evo_%s.png" % tag))
		gs.evolution_screen.close() if gs.evolution_screen.has_method("close") else gs.evolution_screen.hide()
		gs.stats_overlay.open(gs.engine.state)
		await get_tree().create_timer(0.6).timeout
		await _snap(out_dir.path_join("world_%s.png" % tag))
		gs.stats_overlay.visible = false
		await get_tree().create_timer(0.2).timeout
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
