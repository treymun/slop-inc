extends Node

## Manual check: the map hover card's infection curve (rising, and falling once the Cure is out).
## Plays a campaign day by day (the map records one point per game day, as in a real game), then hovers a
## country with a rising curve and saves the card, then fast-forwards (the history rebuilds from snapshots).
## Run: godot --path . tools/spark_probe.tscn -- <out_dir> [era] [day]

var gs: Node = null


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "modern"
	var stop_day: int = int(args[2]) if args.size() > 2 else 90
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = true
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("chn")
	gs.engine.state.mp = 300
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing", "sy_nausea"]:
		gs.engine.evolve(nid)
	var last_day: int = -1
	while gs.engine.state.get_day() < stop_day and gs.engine.state.status == "ongoing":
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if gs.engine.state.get_day() != last_day:
			last_day = gs.engine.state.get_day()
			gs.map_view.take_day_snapshot()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(0)
	await _hover_and_snap(out_dir.path_join("spark_%s_rising.png" % era), true)
	await _hover_and_snap(out_dir.path_join("spark_%s_steady.png" % era), false)
	get_tree().quit()


## Hovers the tier-1 country on screen whose last week rose the most (or changed the least), saves a crop.
func _hover_and_snap(path: String, rising: bool) -> void:
	var mv: WorldMapView = gs.map_view
	var best: String = ""
	var best_score: float = -1e18
	for r_def in gs.sim_data.regions:
		if int(r_def["label_tier"]) != 1:
			continue
		var h: PackedFloat32Array = mv._hist.get(str(r_def["id"]), PackedFloat32Array())
		if h.size() < 10 or h[h.size() - 1] < 1000.0:
			continue
		var chg: float = (h[h.size() - 1] - h[h.size() - 8]) / maxf(h[h.size() - 8], 1.0)
		var score: float = chg if rising else -absf(chg)
		if score > best_score:
			best_score = score
			best = str(r_def["id"])
	if best == "":
		print("no country to hover")
		return
	var cc: Array = gs.sim_data.region_by_id[best]["uv_center"]
	mv.target_cam_center = Vector2(float(cc[0]) + 0.04, float(cc[1]))
	mv.target_zoom = 2.0
	await get_tree().create_timer(1.0).timeout
	mv._mouse_pos = mv.uv_to_screen(Vector2(float(cc[0]), float(cc[1])))
	mv.hovered_region_id = best
	mv._hover_since = mv._time_sec - 1.0
	var hh: PackedFloat32Array = mv._hist[best]
	print("hover %s: %d days, last %.0f, week ago %.0f" % [best, hh.size(), hh[hh.size() - 1], hh[hh.size() - 8]])
	for _f in range(6):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	var p: Vector2 = mv._mouse_pos
	var crop := Rect2i(Vector2i(clampi(int(p.x) - 320, 0, img.get_width() - 640), clampi(int(p.y) - 260, 0, img.get_height() - 360)), Vector2i(640, 360))
	img.get_region(crop).save_png(path)
	img.save_png(path.replace(".png", "_full.png"))
