extends TextureRect

## Booth 417 hosts an actual map signal. Keep the camera projection in sync
## with tools/station/control.py. The title has no access to a writer.
const P := preload("res://src/ui/Print.gd")
var carrier: SubViewport
var atlas: WorldMapView
var globe: GlobeView
var display: ShaderMaterial
var past := false
var active := true
var st: SimState
var reports: Array[String] = []
var band: Label
var transmission := 0
var since := 0.
var clock := 0.
var drift := Vector2.ZERO
var at_rest := false
var power := 1.
var accum := 0.


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	if DisplayServer.get_name() == "headless":
		set_process(false)
		return
	texture = load("res://assets/station/control.png")
	display = ShaderMaterial.new()
	display.shader = preload("res://assets/shaders/listening_room.gdshader")
	material = display
	carrier = SubViewport.new()
	carrier.name = "ReturnLine"
	carrier.size = Vector2i(768,576)
	carrier.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	carrier.gui_disable_input = true
	carrier.use_hdr_2d = false
	add_child(carrier)
	display.set_shader_parameter("receive",carrier.get_texture())
	resized.connect(_resize)
	_resize()
	configure()
	_receive.call_deferred()


func configure() -> void:
	if not display:
		return
	at_rest = bool(GameState.settings.get("reduced_motion",false))
	var quiet := at_rest or bool(GameState.settings.get("reduce_flashing",false))
	display.set_shader_parameter("running",0. if at_rest else 1.)
	display.set_shader_parameter("quiet",1. if quiet else 0.)
	display.set_shader_parameter("hdr",1. if get_viewport().use_hdr_2d else 0.)
	display.set_shader_parameter("age",1. if quiet else clampf(clock*1.42,0.,1.))


func _resize() -> void:
	if display:
		display.set_shader_parameter("sheet_size",size)


func _receive() -> void:
	if not is_inside_tree():
		return
	var data := SimData.get_shared()
	if not st:
		var tour := SimEngine.new(data)
		tour.start_new_campaign({"strain_name":"West desk", "seed":9901, "starting_region_id":"egy",
				"era":data.era_id, "archetype_id":"bacteria", "difficulty_id":"standard"})
		st = tour.state
	else:
		past = true
	atlas = WorldMapView.new()
	atlas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	atlas.hover_card_enabled = false
	atlas.label_clip_left = 0.
	atlas.replay_lift = .52
	atlas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	carrier.add_child(atlas)
	atlas.bind_state(st)
	globe = GlobeView.new()
	globe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	carrier.add_child(globe)
	globe.setup(atlas)
	atlas.globe = globe
	var point: Array = data.region_by_id.get(st.starting_region_id,{}).get("uv_center",[.58,.417])
	var lat := clampf(deg_to_rad(GlobeView.LAT_MAX - float(point[1])*GlobeView.LAT_SPAN),-.85,.85)
	globe.set_cinematic(.0, Vector2(float(point[0])+.043,float(point[1])),3.37,lat)
	if past:
		for item in st.event_log:
			if item.get("kind","") in ["milestone","collapse","alert","research","response","world","letter","civic"]:
				var words: String = item.get("title","")
				if words.length() < 5:
					words = str(item.get("text",""))
				if words.length() > 3 and words.length() < 70:
					reports.push_front(words)
		reports.push_front("%d countries   /   Day %d" % [st.regions_reached,st.get_day()])
	else:
		reports.append("BUREAU   04     /     WEST")
	var osd := Control.new()
	carrier.add_child(osd)
	osd.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var phosphor := Color("d8f5d6")
	var type := P.face("IBMPlexMono-SemiBold",0,2)
	var y := 50
	for line in ["PLAY   >" if past else "SNN    /    04",st.strain_name.to_upper() if past else ""]:
		var t := P.text(osd,line,"mono",26,phosphor)
		t.position = Vector2(56,y)
		t.size.x = 640.
		t.clip_text = true
		t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		t.add_theme_font_override("font",type)
		t.add_theme_color_override("font_shadow_color",Color.BLACK)
		t.add_theme_constant_override("shadow_offset_x",2)
		y += 34
	band = P.text(osd,"","mono",25,phosphor)
	band.position = Vector2(56,452)
	band.size = Vector2(656,76)
	band.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	band.max_lines_visible = 2
	band.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	band.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	band.add_theme_color_override("font_shadow_color",Color.BLACK)
	band.add_theme_constant_override("shadow_offset_y",2)
	band.text = reports[0]
	_switch(active)


func _switch(on: bool) -> void:
	if not globe or not is_instance_valid(globe):
		return
	carrier.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if globe.has_method("set_cinematic_paused"):
		globe.call("set_cinematic_paused", not on)
	carrier.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED


func monitor(on: bool) -> void:
	if on==active:
		return
	active = on
	_switch(on)
	if on:
		configure()


func _process(dt: float) -> void:
	if not display:
		return
	clock+=dt
	power = move_toward(power,1. if active else .41,dt*4.)
	display.set_shader_parameter("room_light",power)
	if not active:
		return
	if clock<1.37 and not at_rest and not GameState.settings.get("reduce_flashing",false):
		display.set_shader_parameter("age",clampf(clock*1.55,0.,1.))
	if not at_rest:
		drift=drift.lerp(get_local_mouse_position()/size.max(Vector2.ONE)-Vector2(.5,.5),1.-exp(-3.*dt))
		display.set_shader_parameter("lean",drift.clamp(-Vector2.ONE,Vector2.ONE))
	since+=dt
	if since>7. and reports.size()>1 and is_instance_valid(band):
		since=0.
		transmission=(transmission+1)%mini(8,reports.size())
		band.text=reports[transmission].to_upper()

