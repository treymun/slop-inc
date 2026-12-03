extends Node

## GPU-only A/B of the map shader, robust to a busy machine: one process, one paused simulation, and the two
## shaders swapped back and forth (A B B A ...) at each camera view, so load drift hits both alike. Reports the
## viewport's measured GPU time (median of the per-rep means). The whole-frame perf_probe numbers swing with CPU
## load (the 10x runs are mostly simulation); this isolates what a map shader change costs.
## Run: PERF_SHADER=<old world_map.gdshader> [PERF_SHADER_B=<other file instead of the live shader>]
##   godot --path . tools/map_gpu_ab_probe.tscn -- <out.json> <WxH> [era] [day] [reps]

var gs: Node = null


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://map_gpu_ab.json"
	var res: PackedStringArray = (args[1] if args.size() > 1 else "1920x1080").split("x")
	var era: String = args[2] if args.size() > 2 else "modern"
	var ff_day: int = int(args[3]) if args.size() > 3 else 150
	var reps: int = int(args[4]) if args.size() > 4 else 6
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	DisplayServer.window_set_size(Vector2i(int(res[0]), int(res[1])))
	GameState.settings["cinematics"] = false
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Perf", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("chn")
	gs._set_speed(0)
	gs.engine.state.mp = 400
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_rodent_1", "tr_livestock_1", "tr_bird_1", "tr_insect_1", "ab_cold_1", "ab_heat_1", "ab_drug_1"]:
		gs.engine.evolve(nid)
	var n: int = 0
	while gs.engine.state.get_day() < ff_day and gs.engine.state.status == "ongoing":
		gs._handle_sim_events(gs.engine.step_tick())
		n += 1
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if n % 200 == 0:
			await get_tree().process_frame
	gs.map_view.refresh_gpu_state()
	gs._set_speed(0)
	var mat: ShaderMaterial = gs.map_view._shader_mat
	var sh_new: Shader = mat.shader
	var pb: String = OS.get_environment("PERF_SHADER_B") # optional: time this file instead of the live shader
	if pb != "" and FileAccess.file_exists(pb):
		sh_new = Shader.new()
		sh_new.code = FileAccess.get_file_as_string(pb)
	var sh_old: Shader = sh_new
	var p: String = OS.get_environment("PERF_SHADER")
	if p != "" and FileAccess.file_exists(p):
		sh_old = Shader.new()
		sh_old.code = FileAccess.get_file_as_string(p)
	else:
		print("map gpu A/B: PERF_SHADER not set; comparing the shader with itself")
	# compile both once before timing
	for sh in [sh_old, sh_new]:
		mat.shader = sh
		await _settle(0.6)
	var views := [
		["world", Vector2(0.5, 0.42), 1.0],
		["europe", Vector2(0.53, 0.27), 3.0],
		["country", Vector2(0.535, 0.25), 4.5],
		["closest", Vector2(0.535, 0.245), 6.5],
	]
	var results: Dictionary = {"era": era, "res": "%sx%s" % [res[0], res[1]], "day": gs.engine.state.get_day(), "reps": reps}
	for v in views:
		gs.map_view.target_cam_center = v[1]
		gs.map_view.cam_center = v[1]
		gs.map_view.target_zoom = v[2]
		gs.map_view.zoom = v[2]
		await _settle(0.8)
		var a_ms: Array = []
		var b_ms: Array = []
		for r in range(reps):
			var order: Array = [sh_old, sh_new] if r % 2 == 0 else [sh_new, sh_old]
			for sh in order:
				mat.shader = sh
				await _settle(0.35)
				var g: float = await _gpu(0.8)
				if sh == sh_old:
					a_ms.append(g)
				else:
					b_ms.append(g)
		var a: float = _median(a_ms)
		var b: float = _median(b_ms)
		# Contention from other programs only adds time, so the fastest rep is the steadier estimate on a busy machine
		var a_min: float = a_ms.min()
		var b_min: float = b_ms.min()
		results[v[0]] = {"old_gpu_ms": snappedf(a, 0.001), "new_gpu_ms": snappedf(b, 0.001), "delta_ms": snappedf(b - a, 0.001),
			"old_min_ms": snappedf(a_min, 0.001), "new_min_ms": snappedf(b_min, 0.001), "delta_min_ms": snappedf(b_min - a_min, 0.001),
			"old_all": a_ms.map(func(x): return snappedf(x, 0.01)), "new_all": b_ms.map(func(x): return snappedf(x, 0.01))}
		print("%-8s median old %.3f new %.3f (%+.3f) | min old %.3f new %.3f (%+.3f) ms" % [v[0], a, b, b - a, a_min, b_min, b_min - a_min])
	mat.shader = sh_new
	var f := FileAccess.open(out, FileAccess.WRITE)
	f.store_string(JSON.stringify(results, "  "))
	f.close()
	get_tree().quit()


func _settle(sec: float) -> void:
	var end: int = Time.get_ticks_msec() + int(sec * 1000.0)
	while Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _gpu(sec: float) -> float:
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var xs: Array = []
	var end: int = Time.get_ticks_usec() + int(sec * 1000000.0)
	while Time.get_ticks_usec() < end:
		await get_tree().process_frame
		xs.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
	return _median(xs)


func _median(a: Array) -> float:
	if a.is_empty():
		return 0.0
	var s: Array = a.duplicate()
	s.sort()
	return float(s[s.size() / 2])
