extends Node

## Manual check: the main menu's background globe in an era. Saves two frames 6 s apart (the turn) and
## prints the average frame time (vsync off).
## Run: godot --path . tools/menu_globe_probe.tscn -- <out_dir> <e1919|e2019|modern> [reduced] [tex]

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "modern"
	var reduced: bool = args.has("reduced")
	GameState.settings["reduced_motion"] = reduced
	GameState.settings["daynight"] = not args.has("nodaynight")
	GameState.career["last_era"] = era
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var scr: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(2.5).timeout
	var tag: String = era + ("_reduced" if reduced else "")
	var mv: WorldMapView = scr.get("_bg_map")
	if args.has("flat"):   # cost comparison: the old flat background map
		mv.globe.set_active(false)
		mv.globe.cinematic = false
		mv.sun_lon_override = NAN
		tag += "_flat"
		await get_tree().create_timer(1.0).timeout
	if args.has("noshell"):   # hide the 3D cloud shell, to tell its clouds from the map's own
		mv.globe._clouds.layers = 0   # (visible is reset every frame from the weather setting)
		tag += "_noshell"
		await get_tree().create_timer(0.3).timeout
	print("sun_lon %.3f override %.3f yaw %.3f daynight %s" % [mv._sun_lon, mv.sun_lon_override, mv.globe._yaw, str(GameState.settings.get("daynight"))])
	await _snap(out_dir.path_join("menu_%s_a.png" % tag))
	if args.has("tex"):   # the flat map the globe wraps, as it was drawn this frame
		var ti: Image = mv.globe._map_vp.get_texture().get_image()
		ti.convert(Image.FORMAT_RGBA8)
		ti.linear_to_srgb()
		ti.save_png(out_dir.path_join("menu_%s_tex.png" % tag))
	var t0: int = Time.get_ticks_usec()
	var n: int = 0
	var end: int = t0 + 6000000
	while Time.get_ticks_usec() < end:
		await get_tree().process_frame
		n += 1
	print("menu %s: %.2f ms/frame over %d frames" % [tag, float(Time.get_ticks_usec() - t0) / 1000.0 / float(maxi(1, n)), n])
	await _snap(out_dir.path_join("menu_%s_b.png" % tag))
	GameState.settings["reduced_motion"] = false
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
