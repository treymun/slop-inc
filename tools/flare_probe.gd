extends Node

## Manual check: a bright coastal city (Lisbon) as the infection front crosses it, with bloom on.
## It should flare warm and settle, never blow out into a white disc with a country-sized halo.
## User args: out_dir, origin country id (default "esp"), era (default "modern"), "bloom"/"nobloom", frame count.

var out_dir: String = ""

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var origin: String = args[1] if args.size() > 1 else "esp"
	var era: String = args[2] if args.size() > 2 else "modern"
	GameState.settings["bloom"] = not (args.size() > 3 and args[3] == "nobloom")
	GameState._apply_bloom()
	var max_frames: int = int(args[4]) if args.size() > 4 else 12
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "casual", "seed": 777, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin(origin)
	gs.engine.state.mp = 200
	for nid in ["tr_air_1", "tr_water_1", "tr_rodent_1", "tr_livestock_1", "ab_cold_1"]:
		gs.engine.evolve(nid)
	gs.map_view.target_cam_center = Vector2((-9.14 + 180.0) / 360.0, (82.5 - 38.9) / 139.0)
	gs.map_view.target_zoom = 5.0
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["daynight"] = false
	var frame: int = 0
	var prt: Dictionary = gs.engine.state.regions.get("prt", {})
	var last_snap_day: int = -100
	while gs.engine.state.get_day() < 700 and frame < max_frames:
		gs.engine.step_tick()
		gs.map_view.refresh_gpu_state()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		var inf: float = float(prt.get("active", 0.0))
		var day: int = gs.engine.state.get_day()
		if inf > 30000.0 and day - last_snap_day >= 3:
			last_snap_day = day
			gs.map_view.target_cam_center = Vector2((-9.14 + 180.0) / 360.0, (82.5 - 38.9) / 139.0)
			gs.map_view.target_zoom = 6.5
			for _i in range(40):
				await get_tree().process_frame
			await _snap("flare_%s_%d.png" % [era, frame])
			print("frame %d day %d prt infected %.0f" % [frame, day, inf])
			frame += 1
	get_tree().quit()


func _snap(fn: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out_dir.path_join(fn))
