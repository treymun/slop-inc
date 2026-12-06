extends Node

## Manual check: a Revenant game fast-forwarded until the dead walk; screenshots the map (walking-dead tint,
## horde markers) and the HUD. User args: out_dir [day=440] [origin=chn] [zoom=1.0] [look=lon,lat]

func _ready() -> void:
	GameState.suppress_era_intro = true
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	var out_dir: String = ua[0] if ua.size() > 0 else OS.get_user_data_dir()
	var stop_day: int = 440
	var origin: String = "chn"
	var zoom: float = 1.0
	var look := Vector2(-999, -999)
	var era: String = "modern"
	for a in ua:
		if a.begins_with("day="): stop_day = int(a.substr(4))
		elif a.begins_with("origin="): origin = a.substr(7)
		elif a.begins_with("zoom="): zoom = float(a.substr(5))
		elif a.begins_with("era="): era = a.substr(4)
		elif a.begins_with("look="):
			var ll: PackedStringArray = a.substr(5).split(",")
			look = Vector2(float(ll[0]), float(ll[1]))
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Lazarus", "archetype_id": "revenant", "difficulty_id": "standard", "seed": 38919, "skip_origin_picker": false, "era": era}
	GameState.settings["cinematics"] = false
	GameState.settings["symptom_tapes"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin(origin)
	gs._set_speed(0)
	var e: SimEngine = gs.engine
	var bot := RandomNumberGenerator.new()
	bot.seed = 1
	while e.state.status == "ongoing" and e.state.get_day() < stop_day:
		e.step_tick()
		if e.state.tick % 6 == 0:
			BalanceBot.click_bubbles(e, bot)
		if e.state.tick % 12 == 0:
			BalanceBot.act(e, "revenant_rise")
	gs.map_view.sim_state = e.state
	gs.map_view._last_bound_state = null   # snap the coverage instead of growing it in from nothing
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	gs.map_view.target_zoom = zoom
	if look.x > -999:
		var c := Vector2((look.x + 180.0) / 360.0, (82.5 - look.y) / 139.0)
		gs.map_view.cam_center = c
		gs.map_view.target_cam_center = c
	for _i in range(40):
		await get_tree().process_frame
	await get_tree().create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.save_png(out_dir.path_join("risen_d%d.png" % stop_day))
	print("risen %.3f dead %.3f arrivals %d" % [e.state.global_risen / e.state.total_pop, e.state.global_collapsed / e.state.total_pop, e.state.arrivals.size()])
	get_tree().quit()
