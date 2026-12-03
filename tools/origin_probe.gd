extends Node

## Origin picker check (user args: out_dir era=<id> scale=<ui_scale>): selects every country in turn and reports
## any pick that pushes the panel past the window, then saves the worst case and a far-east pan.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := PackedStringArray()
	var era: String = "modern"
	var ui_scale: float = 1.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		elif a.begins_with("scale="):
			ui_scale = float(a.substr(6))
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	GameState.career["last_era"] = era
	GameState.settings["ui_scale"] = ui_scale
	get_tree().root.content_scale_factor = ui_scale
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	await get_tree().create_timer(1.5).timeout
	var vp: Vector2 = gs.get_viewport_rect().size
	print("viewport ", vp)
	var worst_id: String = ""
	var worst_over: float = -1e9
	var bad: Array = []
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		gs._select_origin_region(rid)
		await get_tree().process_frame
		await get_tree().process_frame
		var r: Rect2 = gs._origin_panel.get_global_rect()
		var over: float = maxf(r.end.x - vp.x, r.end.y - vp.y)
		if over > worst_over:
			worst_over = over
			worst_id = rid
		if r.end.x > vp.x + 0.5 or r.end.y > vp.y + 0.5:
			bad.append("%s w=%.0f h=%.0f end=(%.0f,%.0f)" % [rid, r.size.x, r.size.y, r.end.x, r.end.y])
	print("panel overflow picks: ", bad.size())
	for b in bad.slice(0, 30):
		print("  ", b)
	print("worst ", worst_id, " over ", worst_over)
	gs._select_origin_region(worst_id)
	await get_tree().create_timer(1.2).timeout
	await _snap(out_dir.path_join("origin_worst_%s.png" % era))
	gs._select_origin_region("jpn")
	await get_tree().create_timer(1.5).timeout
	await _snap(out_dir.path_join("origin_japan_%s.png" % era))
	# drag the map as far left as it goes
	gs.map_view.target_zoom = 1.05
	gs.map_view.target_cam_center = Vector2(1.0, 0.44)
	gs.map_view._clamp_camera()
	await get_tree().create_timer(1.5).timeout
	await _snap(out_dir.path_join("origin_east_%s.png" % era))
	# in play: the country panel open on New Zealand, panned as far south-east as it goes
	gs._launch_campaign_with_origin("jpn")
	await get_tree().create_timer(1.0).timeout
	gs._set_speed(0)
	gs.map_view.selected_region_id = "nzl"
	gs.country_inspector.visible = true
	gs.country_inspector.show_region("nzl", gs.engine.state)
	await get_tree().create_timer(0.3).timeout
	gs.map_view.target_zoom = 1.6
	gs.map_view.target_cam_center = Vector2(1.0, 0.9)
	await get_tree().create_timer(1.5).timeout
	await _snap(out_dir.path_join("play_east_%s.png" % era))
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
	print("saved ", path)
