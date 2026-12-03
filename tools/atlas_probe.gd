extends Node

## Manual check: an era's map of countries. Starts a quiet campaign and photographs a few areas with labels.
## Run: godot --path . tools/atlas_probe.tscn -- <out_dir> <era>

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "e1919"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Atlas", "archetype_id": "bacteria", "difficulty_id": "casual", "seed": 7, "skip_origin_picker": false, "era": era}
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	var views := {"europe": [Vector2(0.53, 0.25), 3.2], "africa": [Vector2(0.54, 0.52), 1.9], "mideast": [Vector2(0.62, 0.36), 3.0],
		"americas": [Vector2(0.28, 0.38), 1.35], "world": [Vector2(0.5, 0.42), 1.0], "europe_mid": [Vector2(0.53, 0.27), 2.0],
		"asia": [Vector2(0.75, 0.38), 1.6]}
	for k in views.keys():
		gs.map_view.target_cam_center = views[k][0]
		gs.map_view.cam_center = views[k][0]
		gs.map_view.target_zoom = views[k][1]
		gs.map_view.zoom = views[k][1]
		await get_tree().create_timer(1.2).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("atlas_%s.png" % k))
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["cinematics"] = true
	get_tree().quit()
