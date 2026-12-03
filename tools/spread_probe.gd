extends Node

## Manual check: a time-lapse of an outbreak crossing land borders in central Europe (fresh rim,
## settled core, border-entry layers). Writes frames to the scratchpad folder passed as a user arg.

var out_dir: String = ""

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "casual", "seed": 777, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("deu")
	gs.engine.state.mp = 200
	for nid in ["tr_air_1", "tr_water_1", "tr_rodent_1", "tr_livestock_1", "tr_bird_1", "tr_insect_1", "ab_cold_1"]:
		gs.engine.evolve(nid)
	gs.map_view.target_cam_center = Vector2(0.535, 0.245)
	gs.map_view.target_zoom = 3.4
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["daynight"] = false
	var frame: int = 0
	for day_mark in [74, 80, 86, 92, 98, 106]:
		while gs.engine.state.get_day() < day_mark:
			gs.engine.step_tick()
			gs.map_view.refresh_gpu_state()
			if gs.engine.state.tick % 30 == 0:
				gs.engine.collect_all_bubbles()
		for _i in range(40):
			await get_tree().process_frame
		await _snap("spread_%d.png" % frame)
		frame += 1
	var tagged: Array = []
	for rid in gs.engine.state.regions.keys():
		var pf: Dictionary = gs.engine.state.regions[rid].get("pocket_from", {})
		if not pf.is_empty():
			tagged.append("%s<-%s" % [rid, str(pf.values())])
	print("land-crossing outbreaks: ", tagged.size(), " ", tagged.slice(0, 12))
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["daynight"] = true
	get_tree().quit()


func _snap(fn: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out_dir.path_join(fn))
