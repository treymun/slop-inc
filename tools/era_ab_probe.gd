extends Node

## Exact A/B of a map shader (and the globe's star layer) on one frozen frame: the same campaign state, camera
## and uniforms are rendered with the old and the live shader, back to back, and the two captures compared.
## Used to prove a change leaves an era's look untouched (modern / 2019 when tuning the 1919 grade).
## Run: AB_SHADER=<old world_map.gdshader> [AB_GLOBE_GD=<old GlobeView.gd, for its star shader>]
##   godot --path . --windowed --resolution 1600x900 tools/era_ab_probe.tscn -- <out_dir> <era> [day]
## Writes <view>_a.png / <view>_b.png when they differ, and prints one AB line per view (max channel
## difference over the raw half-float frame, and the share of pixels that differ at all).

var gs: Node = null
var out_dir: String = ""


func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir().path_join("era_ab")
	var era: String = args[1] if args.size() > 1 else "modern"
	var day: int = int(args[2]) if args.size() > 2 else 215
	DirAccess.make_dir_recursive_absolute(out_dir)
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["weather"] = true
	GameState.settings["daynight"] = true
	GameState.settings["high_contrast"] = false
	GameState.settings["reduced_motion"] = false
	GameState.settings["film_grain"] = false   # the grain animates on TIME: it would differ between the two captures
	GameState._apply_grain()
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "AB", "archetype_id": "virus", "difficulty_id": "casual",
		"seed": 4242, "skip_origin_picker": false, "era": era}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	gs._hud_layer.visible = false
	gs.engine.state.mp = 2000
	for nid in ["tr_air_1", "tr_water_1", "tr_rodent_1", "tr_livestock_1", "ab_cold_1", "tr_air_2", "tr_water_2",
			"tr_bird_1", "tr_insect_1", "ab_heat_1", "ab_drug_1", "sy_coughing", "sy_rash", "sy_nausea", "sy_vomiting",
			"sy_pneumonia", "sy_fever", "sy_pulm_oedema", "sy_sweating", "sy_insomnia", "sy_paranoia", "sy_necrosis",
			"sy_internal_haem", "sy_haem_shock", "sy_organ_failure"]:
		gs.engine.evolve(nid)
	var n: int = 0
	while gs.engine.state.get_day() < day and gs.engine.state.status == "ongoing":
		gs._handle_sim_events(gs.engine.step_tick())
		n += 1
		if n % 200 == 0:
			await get_tree().process_frame
	gs.map_view.refresh_gpu_state()
	var mat: ShaderMaterial = gs.map_view._shader_mat
	var sh_live: Shader = mat.shader
	var sh_old: Shader = sh_live
	var p: String = OS.get_environment("AB_SHADER")
	if p != "" and FileAccess.file_exists(p):
		sh_old = Shader.new()
		sh_old.code = FileAccess.get_file_as_string(p)
	else:
		print("AB: AB_SHADER not set; comparing the live shader with itself")
	var star_mat: ShaderMaterial = gs.globe_view._stars.material
	star_mat.set_shader_parameter("reduced", 1.0)   # no twinkle (TIME) while comparing
	var st_live: Shader = star_mat.shader
	var st_old: Shader = st_live
	var g: String = OS.get_environment("AB_GLOBE_GD")
	if g != "" and FileAccess.file_exists(g):
		var src: String = FileAccess.get_file_as_string(g)
		var i0: int = src.find("star_sh.code = \"\"\"")
		var i1: int = src.find("\"\"\"", i0 + 18)
		if i0 >= 0 and i1 > i0:
			st_old = Shader.new()
			st_old.code = src.substr(i0 + 18, i1 - i0 - 18)
	var views: Array = [["world", Vector2(0.5, 0.42), 1.05], ["europe", Vector2(0.530, 0.265), 2.6],
		["americas", Vector2(0.255, 0.330), 2.2], ["country", Vector2(0.505, 0.255), 4.2], ["closest", Vector2(0.5065, 0.2420), 6.5]]
	var worst: float = 0.0
	for v in views:
		gs.map_view.target_cam_center = v[1]
		gs.map_view.cam_center = v[1]
		gs.map_view.target_zoom = v[2]
		gs.map_view.zoom = v[2]
		worst = maxf(worst, await _ab(str(v[0]), mat, sh_old, sh_live, star_mat, st_old, st_live, false))
	gs._toggle_globe()
	gs.globe_view.face_uv(Vector2(0.53, 0.30), false)
	worst = maxf(worst, await _ab("globe", mat, sh_old, sh_live, star_mat, st_old, st_live, true))
	print("AB done: era ", era, " day ", gs.engine.state.get_day(), " worst ", worst)
	get_tree().quit()


func _ab(name: String, mat: ShaderMaterial, a: Shader, b: Shader, smat: ShaderMaterial, sa: Shader, sb: Shader, globe: bool) -> float:
	gs.map_view.set_process(true)
	gs.globe_view.set_process(true)
	for _f in range(30):
		await get_tree().process_frame
	# Freeze: nothing updates the uniforms, the overlays or the globe's camera from here on
	gs.map_view.set_process(false)
	gs.globe_view.set_process(false)
	for _f in range(3):
		await get_tree().process_frame
	mat.shader = a
	smat.shader = sa
	var ia: Image = await _grab()
	mat.shader = b
	smat.shader = sb
	var ib: Image = await _grab()
	var da: PackedByteArray = ia.get_data()
	var db: PackedByteArray = ib.get_data()
	var diff: float = 0.0
	var ndiff: int = 0
	var fa: Image = ia.duplicate()
	var fb: Image = ib.duplicate()
	fa.convert(Image.FORMAT_RGBAF)
	fb.convert(Image.FORMAT_RGBAF)
	var w: int = fa.get_width()
	var h: int = fa.get_height()
	if da != db:
		for y in range(0, h):
			for x in range(0, w):
				var ca: Color = fa.get_pixel(x, y)
				var cb: Color = fb.get_pixel(x, y)
				var d: float = maxf(absf(ca.r - cb.r), maxf(absf(ca.g - cb.g), absf(ca.b - cb.b)))
				if d > 0.0:
					ndiff += 1
					diff = maxf(diff, d)
	print("AB %s: max diff %.6f, differing pixels %.4f%%" % [name, diff, 100.0 * float(ndiff) / float(w * h)])
	_save(ia, name + "_a")
	_save(ib, name + "_b")
	return diff


func _grab() -> Image:
	for _f in range(3):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _save(img: Image, name: String) -> void:
	var c: Image = img.duplicate()
	c.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d:
		c.linear_to_srgb()
	c.save_png(out_dir.path_join(name + ".png"))
