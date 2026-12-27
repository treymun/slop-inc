extends Node

## Run at 1600x900: godot --path . tools/skyline_probe.tscn -- output_folder modern
## Captures the district renderer, regional plate toggle, world map and globe.

var out_dir: String
var era: String


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if not args.is_empty() else OS.get_user_data_dir()
	era = args[1] if args.size()>1 else "modern"
	var data := SimData.get_shared()
	data.apply_era(era)
	GameState.settings["reduced_motion"] = true
	GameState.settings["daynight"] = true
	GameState.settings["weather"] = true
	var engine := SimEngine.new(data)
	engine.start_new_campaign({"archetype_id":"virus", "difficulty_id":"casual", "era":era,
		"starting_region_id":"fra", "seed":407, "strain_name":"Review"})
	var state: SimState = engine.state
	var sheet := Control.new()
	add_child(sheet)
	var ids := ["fra","deu","gbr","gul","chn","usa","jpn","can","aus","tur","mys","rus","grl","bra","ind","nga"]
	for i in ids.size():
		var rid: String = ids[i]
		if not state.regions.has(rid):
			continue
		var clip := Control.new()
		clip.position = Vector2((i%4)*400+9,floori(i/4.0)*224+12)
		clip.size = Vector2(374,182)
		clip.clip_contents = true
		sheet.add_child(clip)
		var inspector := CountryInspector.new()
		inspector.size = Vector2(370,580)
		clip.add_child(inspector)
		state.tick = 3*i
		inspector.show_region(rid,state)
	await _capture("contact")
	sheet.queue_free()
	await get_tree().process_frame
	state.tick = 90
	var mv := WorldMapView.new()
	mv.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(mv)
	mv.bind_state(state)
	mv.sun_lon_override = -PI*0.51
	var report := CountryInspector.new()
	report.position = Vector2(1216,74)
	report.size = Vector2(370,580)
	add_child(report)
	report.show_region("fra",state)
	GameState.settings["reduced_motion"] = false
	await _capture("map")
	GameState.settings["reduced_motion"] = true
	report._skyline.toggle_panorama()
	for rid in ["fra","gbr","usa","jpn","chn","grl","gul","rus","aus","bra"]:
		if state.regions.has(rid):
			report.show_region(rid,state)
			await _capture(rid)
	var rs: Dictionary = state.regions["fra"]
	rs["eco_idx"] = 0.25
	rs["collapsed"] = float(rs.pop)*0.61
	rs["govt_stage"] = 7
	report.show_region("fra",state)
	await _capture("fallen")
	report._swap_view()
	await _capture("plate")
	report._swap_view()
	var globe := GlobeView.new()
	globe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(globe)
	move_child(report,-1)
	globe.setup(mv)
	mv.globe = globe
	globe.set_active(true)
	globe.face_uv(Vector2(0.51,0.25),false)
	await _capture("globe")
	print("Skyline captures complete for ",era)
	get_tree().quit()


func _capture(label: String) -> void:
	for _frame in 5:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d:
		img.linear_to_srgb()
	img.save_png(out_dir.path_join("sky_%s_%s.png" % [era,label]))
