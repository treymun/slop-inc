extends Node

## Manual check: frame cost of a heavy late game (vsync off). Times the sim step, GPU-state refresh and HUD
## refresh on their own, then whole frames in a few camera setups at 1x and 10x.
## Run: godot --path . tools/perf_probe.tscn -- <out.json> <WxH> [era] [label] [day to fast-forward to] [screenshot dir]

var gs: Node = null
var results: Dictionary = {}


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://perf.json"
	var res: PackedStringArray = (args[1] if args.size() > 1 else "1920x1080").split("x")
	var era: String = args[2] if args.size() > 2 else "modern"
	var ff_day: int = int(args[4]) if args.size() > 4 else 200
	results["label"] = args[3] if args.size() > 3 else ""
	results["res"] = "%sx%s" % [res[0], res[1]]
	results["era"] = era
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
	# fast-forward to a busy late game, timing the sim step
	var t0: int = Time.get_ticks_usec()
	var n: int = 0
	while gs.engine.state.get_day() < ff_day and gs.engine.state.status == "ongoing":
		gs._handle_sim_events(gs.engine.step_tick())
		n += 1
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if n % 100 == 0:
			print("ff tick %d day %d %.0f us/tick" % [n, gs.engine.state.get_day(), float(Time.get_ticks_usec() - t0) / float(n)])
			await get_tree().process_frame
	results["sim_step_us"] = float(Time.get_ticks_usec() - t0) / maxf(1.0, float(n))
	results["day"] = gs.engine.state.get_day()
	print("ff done: %d ticks, %.0f us/tick, status %s" % [n, results["sim_step_us"], gs.engine.state.status])
	gs.map_view.refresh_gpu_state()
	results["refresh_gpu_state_us"] = _bench(func(): gs.map_view.refresh_gpu_state(), 60)
	results["refresh_hud_us"] = _bench(func(): gs._refresh_hud(), 60)
	print("bench: gpu state %.0f us, hud %.0f us" % [results["refresh_gpu_state_us"], results["refresh_hud_us"]])
	await _settle(1.0)
	var views := [
		["world_1x", Vector2(0.5, 0.42), 1.0, 1],
		["world_10x", Vector2(0.5, 0.42), 1.0, 4],
		["europe_10x", Vector2(0.53, 0.27), 3.0, 4],
		["close_10x", Vector2(0.535, 0.245), 6.5, 4],
	]
	for v in views:
		gs.map_view.target_cam_center = v[1]
		gs.map_view.cam_center = v[1]
		gs.map_view.target_zoom = v[2]
		gs.map_view.zoom = v[2]
		gs._set_speed(int(v[3]))
		await _settle(1.0)
		results[v[0]] = await _measure(5.0)
		print(v[0], " ", results[v[0]])
		if args.size() > 5:
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			img.linear_to_srgb()
			img.save_png(args[5].path_join("perf_%s.png" % v[0]))
	gs._set_speed(0)
	var f := FileAccess.open(out, FileAccess.WRITE)
	f.store_string(JSON.stringify(results, "  "))
	f.close()
	print(JSON.stringify(results))
	get_tree().quit()


func _bench(fn: Callable, reps: int) -> float:
	var t0: int = Time.get_ticks_usec()
	for _i in range(reps):
		fn.call()
	return float(Time.get_ticks_usec() - t0) / float(reps)


func _settle(sec: float) -> void:
	var end: int = Time.get_ticks_msec() + int(sec * 1000.0)
	while Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _measure(sec: float) -> Dictionary:
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var frames: Array = []
	var proc: Array = []
	var gpu: Array = []
	var cpu_r: Array = []
	var last: int = Time.get_ticks_usec()
	var end: int = last + int(sec * 1000000.0)
	while Time.get_ticks_usec() < end:
		await get_tree().process_frame
		var now: int = Time.get_ticks_usec()
		frames.append(float(now - last) / 1000.0)
		last = now
		proc.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		cpu_r.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
	frames.sort()
	var avg: float = 0.0
	for x in frames:
		avg += x
	avg /= maxf(1.0, float(frames.size()))
	return {"frames": frames.size(), "avg_ms": snappedf(avg, 0.01), "p95_ms": snappedf(frames[int(frames.size() * 0.95)], 0.01),
		"p99_ms": snappedf(frames[int(frames.size() * 0.99)], 0.01), "process_ms": snappedf(_mean(proc), 0.01),
		"gpu_ms": snappedf(_mean(gpu), 0.01), "render_cpu_ms": snappedf(_mean(cpu_r), 0.01),
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)}


func _mean(a: Array) -> float:
	var s: float = 0.0
	for x in a:
		s += float(x)
	return s / maxf(1.0, float(a.size()))
