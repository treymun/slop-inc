extends Node

## Manual check: closed ports (ships queue offshore behind a boom) and infected carriers (big, haloed, red trails).
## Frames go to the folder given as the first user arg.

var gs: Node
var drive_speed: float = 0.0

func _ready() -> void:
	GameState.suppress_era_intro = true
	process_priority = 100   # runs after GameSession, so the forced vehicle speed below wins
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("gbr")
	gs._hud_layer.visible = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["cinematics"] = false
	for _i in range(60):
		gs.engine.step_tick()
	gs._set_speed(0)
	for rid in ["nld", "bel", "deu", "fra", "dnk"]:
		gs.engine.state.regions[rid]["sea_open"] = false
	var tk: int = gs.engine.state.tick
	gs.engine.state.arrivals.append({"id": 9001, "from_id": "gbr", "to_id": "isl", "mode": "sea", "depart_tick": tk - 40, "arrive_tick": tk + 60})
	gs.engine.state.arrivals.append({"id": 9002, "from_id": "gbr", "to_id": "esp", "mode": "air", "depart_tick": tk - 30, "arrive_tick": tk + 50})
	gs.engine.state.arrivals.append({"id": 9003, "from_id": "gbr", "to_id": "usa", "mode": "air", "depart_tick": tk - 30, "arrive_tick": tk + 90})
	gs.map_view.refresh_gpu_state()
	gs.set_process(false)   # GameSession would zero the vehicle speed while paused
	drive_speed = 4.0
	gs.map_view.world_speed = drive_speed
	var shots := [[gs.map_view._port_uv("nld"), 9.0, "veh_port"], [Vector2(0.47, 0.20), 3.0, "veh_ship"], [Vector2(0.50, 0.25), 2.8, "veh_mid"], [Vector2(0.48, 0.33), 1.3, "veh_far"]]
	await get_tree().create_timer(12.0).timeout
	for sh in shots:
		gs.map_view.target_cam_center = sh[0]
		gs.map_view.target_zoom = sh[1]
		await get_tree().create_timer(2.5).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("%s.png" % sh[2]))
	GameState.settings["show_hover_tooltip"] = true
	GameState.settings["cinematics"] = true
	get_tree().quit()


func _process(_delta: float) -> void:
	if gs != null and drive_speed > 0.0:
		gs.map_view.world_speed = drive_speed
