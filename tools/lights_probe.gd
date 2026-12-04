extends Node

## Manual check: city lights going out one by one in a dying country, and coming back behind the Cure.
## Picks the most populous country that is part-way through dying (or being cured), zooms in, runs the game
## at normal speed and saves a short sequence of frames.
## Run: godot --path . tools/lights_probe.tscn -- <out_dir> <dying|cure> [tag] [shader path (to render an old
## copy of world_map.gdshader for comparison)] [hc] [reduced]

var gs: Node = null


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var mode: String = args[1] if args.size() > 1 else "dying"
	var tag: String = args[2] if args.size() > 2 else "a"
	var shader_path: String = args[3] if args.size() > 3 else ""
	GameState.settings["high_contrast"] = args.has("hc")
	GameState.settings["cb_mode"] = "rg" if args.has("hc") else "off"
	GameState.settings["reduced_motion"] = args.has("reduced")
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["daynight"] = false
	GameState.settings["cinematics"] = false
	GameState.pending_loaded_state = null
	if mode == "cure":
		GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "brutal", "seed": 77, "skip_origin_picker": false}
	else:
		GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	if shader_path != "" and shader_path != "-" and FileAccess.file_exists(shader_path):
		var sh := Shader.new()
		sh.code = FileAccess.get_file_as_string(shader_path)
		gs.map_view._shader_mat.shader = sh
		print("using shader ", shader_path)
	gs._launch_campaign_with_origin("mex" if mode == "cure" else "deu")
	gs._hud_layer.visible = false
	gs.engine.state.mp = 400
	var target: String = ""
	if mode == "cure":
		for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "sy_coughing", "sy_rash", "sy_nausea", "sy_vomiting", "sy_fever", "sy_pneumonia"]:
			gs.engine.evolve(nid)
		while gs.engine.state.status == "ongoing" and gs.engine.state.get_day() < 900:
			gs.engine.step_tick()
			if gs.engine.state.tick % 30 == 0:
				gs.engine.collect_all_bubbles()
			if gs.engine.state.research_deployed and gs.engine.state.tick % 6 == 0:
				var rs: Dictionary = gs.engine.state.regions["usa"]
				if float(rs["recovered"]) / maxf(1.0, float(rs["pop"])) > 0.04:
					break
		target = "usa"
	else:
		for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_rodent_1", "tr_livestock_1", "tr_bird_1", "tr_insect_1", "ab_cold_1", "ab_heat_1", "ab_drug_1"]:
			gs.engine.evolve(nid)
		var lethal_done: bool = false
		while gs.engine.state.status == "ongoing" and gs.engine.state.get_day() < 400:
			gs.engine.step_tick()
			if gs.engine.state.tick % 30 == 0:
				gs.engine.collect_all_bubbles()
			if not lethal_done and gs.engine.state.get_day() >= 110:
				lethal_done = true
				gs.engine.state.mp += 400
				for nid in ["sy_coughing", "sy_rash", "sy_nausea", "sy_vomiting", "sy_pneumonia", "sy_fever", "sy_pulm_oedema", "sy_sweating", "sy_insomnia", "sy_paranoia", "sy_necrosis", "sy_internal_haem", "sy_haem_shock", "sy_organ_failure"]:
					gs.engine.evolve(nid)
			if gs.engine.state.tick % 6 == 0 and gs.engine.state.get_day() >= 120:
				var best: float = 0.0
				for rid in ["fra", "pol", "esp", "ita", "gbr", "ukr", "tur"]:
					var rs2: Dictionary = gs.engine.state.regions.get(rid, {})
					if rs2.is_empty():
						continue
					var dr: float = float(rs2["collapsed"]) / maxf(1.0, float(rs2["pop"]))
					if dr > 0.18 and dr < 0.45 and float(rs2["pop"]) > best:
						best = float(rs2["pop"])
						target = rid
				if target != "":
					break
	if target == "":
		target = "fra"
	var rsd: Dictionary = gs.engine.state.regions[target]
	print("day %d target %s dead %.2f active %.2f rec %.2f" % [gs.engine.state.get_day(), target, float(rsd["collapsed"]) / float(rsd["pop"]), float(rsd["active"]) / float(rsd["pop"]), float(rsd["recovered"]) / float(rsd["pop"])])
	var c: Array = gs.sim_data.region_by_id[target]["uv_center"]
	gs.map_view.refresh_gpu_state()
	gs.map_view.target_cam_center = Vector2(float(c[0]), float(c[1]))
	gs.map_view.cam_center = gs.map_view.target_cam_center
	gs.map_view.target_zoom = 2.2 if mode == "cure" else 3.4
	gs.map_view.zoom = gs.map_view.target_zoom
	gs._set_speed(0)
	for _k in range(3):
		await get_tree().create_timer(1.0).timeout
		gs.map_view.target_cam_center = Vector2(float(c[0]), float(c[1]))
		gs.map_view.target_zoom = 2.2 if mode == "cure" else 3.4
	await _snap(out_dir.path_join("%s_%s_00.png" % [mode, tag]))
	# A quick pair 0.15 s apart shows the flicker; then normal speed for a few seconds of front movement
	await get_tree().create_timer(0.15).timeout
	await _snap(out_dir.path_join("%s_%s_00b.png" % [mode, tag]))
	gs._set_speed(1)
	for k in range(1, 6):
		await get_tree().create_timer(1.6).timeout
		await _snap(out_dir.path_join("%s_%s_%02d.png" % [mode, tag, k]))
	rsd = gs.engine.state.regions[target]
	print("end day %d dead %.2f rec %.2f" % [gs.engine.state.get_day(), float(rsd["collapsed"]) / float(rsd["pop"]), float(rsd["recovered"]) / float(rsd["pop"])])
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["daynight"] = true
	GameState.settings["cinematics"] = true
	GameState.settings["high_contrast"] = false
	GameState.settings["reduced_motion"] = false
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
