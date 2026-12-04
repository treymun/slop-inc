extends Node

## Manual check: vehicles at several zoom levels, open world (day ~30).
## Args (after --): <out dir> [era=<id>] [hud]

func _ready() -> void:
	GameState.suppress_era_intro = true
	GameState.reset_settings_to_defaults()
	GameState.settings["event_tapes"] = false
	GameState.settings["cinematics"] = false
	var out_dir: String = OS.get_user_data_dir()
	var era: String = "modern"
	var hud: bool = false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		elif a == "hud":
			hud = true
		else:
			out_dir = a
	GameState.career["last_era"] = era
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "standard", "seed": 99, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("ita")
	gs._hud_layer.visible = hud
	GameState.settings["show_hover_tooltip"] = false
	for _t in range(120):
		gs.engine.step_tick()
	gs.map_view.refresh_gpu_state()
	var n_air: int = 0
	var n_sea: int = 0
	var n_car: int = 0
	for tr in gs.map_view._ambient_traffic:
		if str(tr["mode"]) == "air": n_air += 1
		else: n_sea += 1
		n_car += (tr["phases"] as Array).size()
	print("routes air=%d sea=%d carriers=%d speed=%.2f" % [n_air, n_sea, n_car, gs.map_view.world_speed])
	var shots := [[Vector2(0.50, 0.42), 1.0, "veh_world.png"], [Vector2(0.535, 0.30), 2.4, "veh_mid.png"],
		[Vector2(0.78, 0.40), 2.4, "veh_asia.png"], [Vector2(0.30, 0.30), 2.4, "veh_atlantic.png"],
		[Vector2(0.545, 0.315), 4.0, "veh_close.png"], [Vector2(0.50, 0.25), 6.5, "veh_closest.png"]]
	for sh in shots:
		gs.map_view.target_cam_center = sh[0]
		gs.map_view.target_zoom = sh[1]
		await get_tree().create_timer(3.0).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join(sh[2]))
		print("Captured: ", sh[2])
	get_tree().quit()
