extends SceneTree
## Profile the live map, both street views and playback. Use a clean
## Windows profile as described in docs/REMASTER.md. Displayed frame
## rates include the effect of vsync and cannot identify GPU time alone.
var gs
var dest:=OS.get_environment("SLOP_INSPECT_DIR")
var pass_name:=OS.get_environment("SLOP_INSPECT_PASS")
var graphics:=DisplayServer.get_name()!="headless"
var ui:=float(OS.get_environment("SLOP_INSPECT_SCALE"))
var errors:=0
var start:=Time.get_ticks_msec()

func _initialize():
	var profile:=OS.get_environment("APPDATA").replace("\\","/").trim_suffix("/")
	if not graphics or OS.get_environment("SLOP_FIXTURE")!="1" or not profile.get_file().begins_with("SlopFixture-") or not OS.get_user_data_dir().replace("\\","/").begins_with(profile+"/"):
		printerr("Use a disposable SlopFixture- profile on Windows with an active renderer.")
		quit(9)
		return
	if ui<=0.:ui=1.
	probe.call_deferred()
	create_timer(75.0 if graphics else 22.0).timeout.connect(func():quit(94))

func frames(n:int=2):
	for i in n:
		await process_frame

func until_idle(d:=.22):
	await frames(2)
	if graphics:
		await create_timer(d).timeout
		await RenderingServer.frame_post_draw

func snap(id:String,owner=null,d:=.26):
	await until_idle(d)
	if graphics:
		var image:=root.get_texture().get_image()
		image.convert(Image.FORMAT_RGBA8)
		if root.use_hdr_2d: image.linear_to_srgb()
		image.save_jpg(dest.path_join(id+".jpg"),.963)
	if not owner: owner=root
	var interaction:=0
	var cutoff=[]
	for child in owner.find_children("*","Control",true,false):
		if not child.is_visible_in_tree(): continue
		if child is BaseButton and not child.disabled: interaction+=1
		if child is Label and child.autowrap_mode==0 and child.clip_text and child.size.x>0 and child.get_viewport()==root:
			var printed=child.get_theme_font("font").get_string_size(child.text,HORIZONTAL_ALIGNMENT_LEFT,-1,child.get_theme_font_size("font_size")).x
			if printed>child.size.x+7.:
				cutoff.append(child.text.left(25))
	print("SEE ",id," ui=",owner.size," keys=",interaction," ellipsis=",cutoff.slice(0,5)," ms=",Time.get_ticks_msec()-start)

func press(key):
	for on in [true,false]:
		var e=InputEventKey.new()
		e.keycode=key
		e.pressed=on
		root.push_input(e)
		await process_frame

func mount(path:String):
	var scene=load(path).instantiate()
	root.add_child(scene)
	current_scene=scene
	return scene

func boot():
	gs=root.get_node("GameState")
	gs.settings.ui_scale=ui
	root.content_scale_factor=ui
	await frames(2)
	print("Window ",root.size," factor=",root.content_scale_factor," HDR=",root.use_hdr_2d)

func check(ok,subject):
	if not ok:
		print("FAILED ",subject)
		errors+=1

func finish():
	if is_instance_valid(current_scene):
		current_scene.queue_free()
	await frames(5)
	print("FINISH errors=",errors)
	if graphics and errors==0 and gs and gs.has_method("request_quit"):
		gs.request_quit()
	else:quit(0 if errors==0 else 3)


func pace(subject: String, duration: float, action: Callable = Callable()):
	var mark := Time.get_ticks_usec()
	if action.is_valid(): action.call()
	var times := PackedFloat64Array()
	var step := mark
	var finish_at := mark + int(duration * 1000000.0)
	while step < finish_at:
		await process_frame
		await RenderingServer.frame_post_draw
		var read := Time.get_ticks_usec()
		times.append((read-step)*.001)
		step = read
	var elapsed := (step-mark)*.000001
	times.sort()
	var over := 0
	for gap in times:
		if gap > 33.34: over += 1
	print("HANDOFF %s  %.1ffps  %d frames  median %.1f  95%% %.1f  max %.1f  >33 %d  tex %d MiB" % [
		subject, times.size()/elapsed, times.size(), times[times.size()/2], times[int(times.size()*.95)],
		times[-1], over, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)/1048576])
	if capture:
		await snap(pass_name+subject, current_scene, .05)


var capture := false


func probe():
	await boot()
	var era := OS.get_environment("SLOP_EDIT")
	if era.is_empty():era="modern"
	var preset := "low" if "low" in pass_name else ("medium" if "med" in pass_name else "high")
	capture = not dest.is_empty() and "snap" in pass_name
	var settings: Dictionary = load("res://src/ui/Preferences.gd").QUALITY[preset]
	gs.settings.graphics_quality = preset
	gs.settings.merge(settings, true)
	gs.apply_changes(settings.keys())
	gs.pending_campaign_config = {"starting_region_id":"fra","era":era,"strain_name":"Icehouse","archetype_id":"virus",
		"seed":924215,"story_id":"world","difficulty_id":"standard","skip_origin_picker":true}
	gs.suppress_era_intro = true
	var main = mount("res://src/scenes/GameSession.tscn")
	main._set_speed(0)
	await until_idle(.7)
	print("HANDOFF ", RenderingServer.get_video_adapter_name(), " ", preset, " ", root.size)
	var map = main.map_view
	var sample = main.sim_data.region_by_id["fra"].uv_center
	var where = Vector2(float(sample[0]),float(sample[1]))
	check(map.pick_region_at_uv(where)=="fra", "France picked")
	check(map.pick_region_at_uv(Vector2(1.,.25))=="", "uv limit")
	map.reset_camera()
	main._set_speed(1)
	await pace("world", 2.1)
	main._set_speed(0)
	await pace("city", 2.4, map.focus_region.bind("fra",7.1))
	main._set_speed(0)
	check(main.engine.state.tick>0,"live clock")
	await pace("inspect", 1.65, main._on_map_region_selected.bind("fra"))
	var city = main.country_inspector._skyline
	check(city._loaded==city._requested and city._loaded!="", "street available")
	await pace("street", 2., city.toggle_panorama)
	check(main._panorama(), "street opened")
	await pace("reverse", 1.9, city._switch)
	city.toggle_panorama()
	main._clear_country()
	await until_idle(.7)
	check(city._port.size.x==16 and not city.thumbnail.texture,"disabled street targets released")
	main._on_map_region_selected("fra")
	await until_idle(.35)
	check(city._port.size.x>16 and city._loaded==city._requested and city.thumbnail.texture,"same country reopened")
	main._clear_country()
	await until_idle(.61)
	await pace("projection", 1.26, main._command.bind("globe"))
	check(main.globe_view.active, "globe active")
	check(not main._modal(),"globe unobscured")
	main.globe_view.face_uv(Vector2(.31,.29))
	await pace("globe", 2.3)
	check(not main._modal(),"globe measured")
	main._set_speed(0)
	await pace("evolution", 1.9, main._command.bind("evolution"))
	check(main._up(main.evolution_screen),"evolution visible")
	await press(KEY_ESCAPE)
	await until_idle(.21)
	await pace("desk", 1.58, main._command.bind("bulletin"))
	check(main._up(main._desk), "news visible")
	await pace("tune", 1.36, main._desk._watch_news)
	check(main._up(main._desk._channel), "broadcast open")
	await pace("broadcast", 3.5)
	await press(KEY_ESCAPE)
	await press(KEY_ESCAPE)
	await until_idle(.42)
	await pace("return", 1.1)
	await finish()

