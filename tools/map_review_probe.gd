extends Node

## Manual check: the whole map as a player sees it, in one era, through a campaign. Captures every lens
## (Infection, Spread, Reach, Cure), four zoom levels (world, continent, country, closest), day and night,
## weather on/off, Colourblind Colours and the globe, at four moments: early spread, mid game, late game with
## mass death, and the Cure rolling out. The HUD is hidden (the map draws its own labels and vehicles).
## Run: godot --path . --windowed --resolution 1600x900 tools/map_review_probe.tscn -- <out_dir> <era> [phases] [shimmer]
##   phases: comma list of early,mid,late,dead,cure (default all). "shimmer" also saves frame pairs half a pixel
##   one pixel apart with time frozen (Reduced Motion); compare B(x) with A(x+1) to see aliasing that shimmers in motion.

var gs: Node = null
var out_dir: String = ""
var era: String = "modern"
var phases: PackedStringArray = PackedStringArray(["early", "mid", "late", "dead", "cure"])
var shimmer: bool = false

const EUROPE := Vector2(0.530, 0.265)
const PARIS := Vector2(0.5065, 0.2420)
const FRANCE := Vector2(0.505, 0.255)
const ASIA := Vector2(0.760, 0.360)
const AMERICAS := Vector2(0.255, 0.330)
const AFRICA := Vector2(0.545, 0.520)
const LON_EUROPE: float = 0.17


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir().path_join("map_review")
	era = args[1] if args.size() > 1 else "modern"
	if args.size() > 2 and args[2] != "all":
		phases = args[2].split(",")
	shimmer = args.has("shimmer")
	# "web": draw as the browser build does (run with --rendering-method gl_compatibility too): no 2D HDR
	if args.has("web"):
		get_tree().root.use_hdr_2d = false
		RenderingServer.global_shader_parameter_set("hdr_2d", 0.0)
	DirAccess.make_dir_recursive_absolute(out_dir)
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["weather"] = true
	GameState.settings["daynight"] = true
	GameState.settings["high_contrast"] = false
	GameState.settings["reduced_motion"] = false
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Review", "archetype_id": "virus", "difficulty_id": "casual",
		"seed": 4242, "skip_origin_picker": false, "era": era}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	if gs.get("engine") == null and not gs.has_method("_launch_campaign_with_origin"):
		print("MAP_REVIEW failed: GameSession did not load")
		get_tree().quit(1)
		return
	gs._launch_campaign_with_origin("fra")
	if gs.engine == null:
		print("MAP_REVIEW failed: no engine (a script failed to compile?)")
		get_tree().quit(1)
		return
	gs._set_speed(0)
	gs._hud_layer.visible = false
	# REVIEW_SHADER=<path>: render with another map shader (e.g. an older version) for a before/after pair
	var alt_sh: String = OS.get_environment("REVIEW_SHADER")
	if alt_sh != "" and FileAccess.file_exists(alt_sh):
		var sh := Shader.new()
		sh.code = FileAccess.get_file_as_string(alt_sh)
		gs.map_view._shader_mat.shader = sh
		print("MAP_REVIEW: map shader from ", alt_sh)
	gs.engine.state.mp = 400
	for nid in ["tr_air_1", "tr_water_1", "tr_rodent_1", "tr_livestock_1", "ab_cold_1"]:
		gs.engine.evolve(nid)
	await _run_to(28)
	if phases.has("early"):
		await _shot("early_world", Vector2(0.5, 0.42), 1.05)
		await _shot("early_europe", EUROPE, 2.6)
		await _shot("early_country", FRANCE, 4.2)
		await _shot("early_closest", PARIS, 6.5)
		await _shot("early_closest_day", PARIS, 6.5, 0, {"sun": LON_EUROPE})
		await _shot("early_world_night", Vector2(0.45, 0.45), 1.05, 0, {"sun": PI})
		await _shot("early_world_flat", Vector2(0.45, 0.45), 1.05, 0, {"daynight": false, "weather": false})
	gs.engine.state.mp += 400
	for nid in ["tr_air_2", "tr_water_2", "tr_bird_1", "tr_insect_1", "ab_heat_1", "ab_drug_1", "sy_coughing", "sy_rash"]:
		gs.engine.evolve(nid)
	await _run_to(150)
	if phases.has("mid"):
		for m in [[0, "inf"], [3, "spread"], [1, "reach"], [2, "cure"]]:
			await _shot("mid_world_%s" % m[1], Vector2(0.5, 0.42), 1.05, m[0])
			await _shot("mid_europe_%s" % m[1], EUROPE, 2.6, m[0])
		await _shot("mid_asia", ASIA, 2.2)
		await _shot("mid_americas", AMERICAS, 2.2)
		await _shot("mid_africa", AFRICA, 2.4)
		await _shot("mid_country", FRANCE, 4.2)
		await _shot("mid_closest", PARIS, 6.5)
		await _shot("mid_europe_day", EUROPE, 2.6, 0, {"sun": LON_EUROPE})
		await _shot("mid_europe_night", EUROPE, 2.6, 0, {"sun": LON_EUROPE + PI})
		await _shot("mid_world_noweather", Vector2(0.5, 0.42), 1.05, 0, {"weather": false})
		await _shot("mid_world_nodaynight", Vector2(0.5, 0.42), 1.05, 0, {"daynight": false})
		await _shot("mid_world_hc", Vector2(0.5, 0.42), 1.05, 0, {"hc": true})
		await _shot("mid_europe_hc", EUROPE, 2.6, 0, {"hc": true})
		await _shot("mid_europe_spread_hc", EUROPE, 2.6, 3, {"hc": true})
		await _shot("mid_europe_reach_hc", EUROPE, 2.6, 1, {"hc": true})
		for m in [[3, "spread"], [1, "reach"], [2, "cure"]]:
			await _shot("mid_europe_%s_by" % m[1], EUROPE, 2.6, m[0], {"cb": "by"})
		await _globe("mid_globe_europe", Vector2(0.53, 0.30))
		await _globe("mid_globe_dateline", Vector2(0.995, 0.38))
	if shimmer:
		await _shimmer("mid_shimmer_world", Vector2(0.5, 0.42), 1.05)
		await _shimmer("mid_shimmer_europe", EUROPE, 2.6)
		await _shimmer("mid_shimmer_country", FRANCE, 4.2)
		await _shimmer("mid_shimmer_closest", PARIS, 6.5)
	if not (phases.has("late") or phases.has("dead") or phases.has("cure")):
		print("MAP_REVIEW done: day ", gs.engine.state.get_day(), " ", gs.engine.state.status)
		get_tree().quit()
		return
	gs.engine.state.mp += 800
	for nid in ["sy_nausea", "sy_vomiting", "sy_pneumonia", "sy_fever", "sy_pulm_oedema", "sy_sweating", "sy_insomnia",
			"sy_paranoia", "sy_necrosis", "sy_internal_haem", "sy_haem_shock", "sy_organ_failure"]:
		gs.engine.evolve(nid)
	await _run_to(215)
	if phases.has("late"):
		for m in [[0, "inf"], [3, "spread"], [1, "reach"], [2, "cure"]]:
			await _shot("late_world_%s" % m[1], Vector2(0.5, 0.42), 1.05, m[0])
		await _shot("late_europe", EUROPE, 2.6)
		await _shot("late_asia", ASIA, 2.2)
		await _shot("late_country", FRANCE, 4.2)
		await _shot("late_closest", PARIS, 6.5)
		await _shot("late_europe_hc", EUROPE, 2.6, 0, {"hc": true})
		await _globe("late_globe", Vector2(0.62, 0.34))
	await _run_to(300)
	if phases.has("dead"):
		await _shot("dead_world", Vector2(0.5, 0.42), 1.05)
		await _shot("dead_europe", EUROPE, 2.6)
		await _shot("dead_europe_day", EUROPE, 2.6, 0, {"sun": LON_EUROPE})
		await _shot("dead_country", FRANCE, 4.2)
		await _shot("dead_closest", PARIS, 6.5)
		await _shot("dead_world_reach", Vector2(0.5, 0.42), 1.05, 1)
		await _globe("dead_globe", Vector2(0.53, 0.30))
	if phases.has("cure"):
		var s = gs.engine.state
		s.research_discovered = true
		s.research_mobilized = true
		s.research_progress = 100.0
		s.research_points = s.cure_requirement
		s.research_deployed = true
		s.cure_deploy_ticks = 0
		for _t in range(40):
			gs._handle_sim_events(gs.engine.step_tick())
		gs.map_view.refresh_gpu_state()
		await _shot("cure_world", Vector2(0.5, 0.42), 1.05)
		await _shot("cure_world_curelens", Vector2(0.5, 0.42), 1.05, 2)
		await _shot("cure_americas", AMERICAS, 2.2)
		await _shot("cure_europe", EUROPE, 2.6)
		await _shot("cure_country", FRANCE, 4.2)
		await _shot("cure_europe_hc", EUROPE, 2.6, 0, {"hc": true})
	print("MAP_REVIEW done: day ", gs.engine.state.get_day(), " ", gs.engine.state.status)
	get_tree().quit()


func _run_to(day: int) -> void:
	var n: int = 0
	while gs.engine.state.get_day() < day and gs.engine.state.status == "ongoing":
		gs._handle_sim_events(gs.engine.step_tick())
		n += 1
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
		if n % 200 == 0:
			await get_tree().process_frame
	gs.map_view.refresh_gpu_state()
	var st = gs.engine.state
	print("day %d: infected %.0f%% dead %.0f%%" % [st.get_day(), st.global_active / st.total_pop * 100.0, st.global_collapsed / st.total_pop * 100.0])


func _apply(opts: Dictionary) -> void:
	GameState.settings["weather"] = bool(opts.get("weather", true))
	GameState.settings["daynight"] = bool(opts.get("daynight", true))
	GameState.settings["high_contrast"] = bool(opts.get("hc", false))
	GameState.settings["cb_mode"] = str(opts.get("cb", "rg" if bool(opts.get("hc", false)) else "off"))
	GameState.settings["high_contrast"] = GameState.settings["cb_mode"] != "off"
	GameState.settings["reduced_motion"] = bool(opts.get("reduced", false))
	gs.map_view.sun_lon_override = float(opts.get("sun", NAN))


func _shot(name: String, center: Vector2, z: float, mode: int = 0, opts: Dictionary = {}) -> void:
	_apply(opts)
	gs._set_map_mode(mode)
	gs.map_view.target_cam_center = center
	gs.map_view.target_zoom = z
	gs.map_view.cam_center = center
	gs.map_view.zoom = z
	for _f in range(24):
		await get_tree().process_frame
	await _save(name)
	_apply({})


func _globe(name: String, facing: Vector2) -> void:
	gs._set_map_mode(0)
	gs._toggle_globe()
	gs.globe_view.face_uv(facing, false)
	for _f in range(40):
		await get_tree().process_frame
	await _save(name)
	gs._toggle_globe()
	for _f in range(6):
		await get_tree().process_frame


## Two frames one pixel apart with time frozen: B(x) should equal A(x + 1); whatever differs shimmers while panning.
func _shimmer(name: String, center: Vector2, z: float) -> void:
	_apply({"reduced": true})
	_clear_fx()
	gs._set_map_mode(0)
	gs.map_view.target_cam_center = center
	gs.map_view.cam_center = center
	gs.map_view.target_zoom = z
	gs.map_view.zoom = z
	for _f in range(12):
		await get_tree().process_frame
	var a: Image = await _grab(name + "_a")
	var r: Rect2 = gs.map_view._get_map_draw_rect()
	var c2: Vector2 = center + Vector2(1.0 / r.size.x, 0.0)   # exactly one screen pixel: a stable image just slides
	gs.map_view.target_cam_center = c2
	gs.map_view.cam_center = c2
	_clear_fx()
	for _f in range(8):
		await get_tree().process_frame
	var b: Image = await _grab(name + "_b")
	a.save_png(out_dir.path_join(name + "_a.png"))
	b.save_png(out_dir.path_join(name + "_b.png"))
	print("SHIMMER pair ", name)
	_apply({})


## Transient effects (arrival rings, sparks, pulses) age in real time and would swamp the comparison.
func _clear_fx() -> void:
	var mv = gs.map_view
	mv._shockwaves.clear()
	mv._border_sparks.clear()
	mv._case_sparks.clear()
	mv._city_pulses.clear()
	mv._float_texts.clear()
	mv._region_flash.clear()


## raw_name: also write the frame as it was rendered (half floats, linear) to <raw_name>.rawh, with a
## "w h format" header line, for measurements the 8-bit PNG (quantised in linear, then converted) would blur.
func _grab(raw_name: String = "") -> Image:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	if raw_name != "":
		var f := FileAccess.open(out_dir.path_join(raw_name + ".rawh"), FileAccess.WRITE)
		f.store_line("%d %d %d" % [img.get_width(), img.get_height(), img.get_format()])
		f.store_buffer(img.get_data())
		f.close()
	img.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d:
		img.linear_to_srgb()
	return img


func _save(name: String) -> void:
	var img: Image = await _grab()
	img.save_png(out_dir.path_join(name + ".png"))
	print("SHOT ", name)
