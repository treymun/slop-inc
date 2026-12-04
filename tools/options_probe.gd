extends Node

## Manual check of the Options window in states the screenshot run doesn't reach: changed rows (amber dot and
## reset arrow), a dimmed dependent row, search results, an armed page reset, the controls keycaps, and all of it
## at the largest interface size. Settings are restored afterwards and never saved.
## Run: godot --path . --windowed --resolution 1600x900 tools/options_probe.tscn -- <out_dir> [scale]

var out_dir: String = ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else OS.get_user_data_dir().path_join("options_probe")
	var sc: float = float(args[1]) if args.size() > 1 else 1.0
	DirAccess.make_dir_recursive_absolute(out_dir)
	var saved: Dictionary = GameState.settings.duplicate(true)
	GameState.settings["ui_scale"] = sc
	GameState.apply_settings()
	var bg := ColorRect.new()
	bg.color = Color(0.05, 0.06, 0.08)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(bg)
	var om := OptionsModal.new()
	layer.add_child(om)
	await get_tree().process_frame
	# changed rows, a dimmed dependent row
	GameState.settings["bloom"] = false
	GameState.settings["map_brightness"] = 1.15
	GameState.settings["max_fps"] = 60
	GameState.settings["show_fps"] = true
	om.open("graphics")
	await _settle()
	await _snap("opt_graphics_changed.png")
	om._select_tab("display")
	await _settle()
	await _snap("opt_display_changed.png")
	om._press_reset("page")
	await _settle()
	await _snap("opt_reset_armed.png")
	om._search.text = "fps"
	om._rebuild_body()
	await _settle()
	await _snap("opt_search_fps.png")
	om._search.text = "zoom"
	om._rebuild_body()
	await _settle()
	await _snap("opt_search_zoom.png")
	om._select_tab("controls")
	await _settle()
	await _snap("opt_controls.png")
	om._select_tab("audio")
	await _settle()
	await _snap("opt_audio.png")
	om._select_tab("gameplay")
	await _settle()
	await _snap("opt_gameplay.png")
	GameState.settings = saved
	print("OPTIONS_PROBE_DONE")
	get_tree().quit()


func _settle() -> void:
	for _f in range(8):
		await get_tree().process_frame


func _snap(filename: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	if get_viewport().use_hdr_2d:
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
	img.save_png(out_dir.path_join(filename))
	print("Captured: ", filename)
