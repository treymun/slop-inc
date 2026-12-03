extends Node

## Manual check: city-light bloom on bright coasts and dense regions (Lisbon, New York, Tokyo, the Po valley).
## Run: godot --path . tools/bloom_probe.tscn -- <out_dir> <tag> [bloom|nobloom] [era]

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var tag: String = args[1] if args.size() > 1 else "a"
	GameState.settings["bloom"] = not (args.size() > 2 and args[2] == "nobloom")
	GameState._apply_bloom()
	if args.size() > 2 and args[2] == "gainonly":
		# the shader's bloom-on light gain without the glow pass: separates shader clipping from glow spill
		GameState._world_env.environment.glow_enabled = false
	var era: String = args[3] if args.size() > 3 else "modern"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Bloom", "archetype_id": "bacteria", "difficulty_id": "casual", "seed": 7, "skip_origin_picker": false, "era": era}
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["daynight"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("prt")
	gs._set_speed(0)
	gs._hud_layer.visible = false
	var views := {"lisbon": [-8.9, 39.6, 5.5], "nyc": [-74.0, 40.7, 5.5], "tokyo": [139.7, 35.6, 5.5], "europe": [4.0, 46.0, 2.6]}
	for k in views.keys():
		var c := Vector2((float(views[k][0]) + 180.0) / 360.0, (82.5 - float(views[k][1])) / 139.0)
		gs.map_view.target_cam_center = c
		gs.map_view.cam_center = c
		gs.map_view.target_zoom = views[k][2]
		gs.map_view.zoom = views[k][2]
		await get_tree().create_timer(1.2).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("bloom_%s_%s.png" % [tag, k]))
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["cinematics"] = true
	GameState.settings["daynight"] = true
	get_tree().quit()
