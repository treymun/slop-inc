extends Control
## A single physical location backs the portrait and enlarged view.
## It receives public fields, never advances simulation or consumes its RNG.
const Atlas:=preload("res://src/map/city/CityAtlas.gd")
const Street:=preload("res://src/map/city/StreetScene.gd")
const Streets:=preload("res://src/map/city/Streets.gd")
const Conditions:=preload("res://src/map/WorldConditions.gd")
const Approach:=preload("res://src/map/city/Approaches.gd")
const VIEW_NAMES:={
	"watch":"Lookout", "cutter":"Boat deck", "drum":"Boat deck",
	"wherry":"Rowboat", "offshore":"Offshore", "jetty":"Jetty",
	"wash":"Low steps", "boardwalk":"Boardwalk", "sandstone":"Stone pier",
	"load":"Loading dock", "barrel":"Wharf",
	"fishing":"Fishing pier", "canopy":"Landing", "bridge":"Bridge",
	"gallery":"Gallery", "belfry":"Tower", "return":"Quay road",
	"balcony":"Balcony", "steps":"Quay steps",
	"arcade":"Arcade", "window":"Ticket window", "shelter":"Shelter",
	"hall":"Waterfront", "promenade":"Promenade", "quayside":"Quayside",
	"court":"Square", "passerelle":"Footbridge", "souk":"Stalls",
	"pool":"Fountain", "arc":"Colonnade", "temple":"Porch",
	"awning":"Market", "upper":"Upper deck", "viaduct":"Overpass",
	"perron":"Upper steps", "veranda":"Veranda", "orchard":"Garden",
	"gazebo":"Pavilion", "patio":"Café", "loge":"Gallery",
	"tea":"Tea room", "souq":"Arcade", "ticket":"Ticket hall",
	"vines":"Pergola", "grain":"Stalls", "shade":"Market",
	"tribune":"Terrace", "island":"Boulevard"
}


var city: String
var thumbnail:=TextureRect.new()
var _street: Dictionary={}
var _atlas: Dictionary={}
var _data: SimData
var _scene: Street
var _port:=SubViewport.new()
var _window:=PanelContainer.new()
var _image:=TextureRect.new()
var _name:=Label.new()
var _location:=Label.new()
var _pending:=Label.new()
var _details:=Label.new()
var _report:=Label.new()
var _view:=Button.new()
var _close:=Button.new()
var _angle:=0
var _day:=0
var _dirty:=false
var _still:=false
var _delay:=.0
var _pace:=.0
var _loaded:=""
var _requested:=""
var _settings:=""
var _quality:=2
var _transition: Tween
var _job:=-1
var _job_address:=""
var _draft:Streets
var _present:=false
var _release_after:=.0


static func locality(data: SimData, rid: String) -> Dictionary:
	return Atlas.locality(data,rid)


func street_summary() -> Dictionary:
	return _street.duplicate(true)


func _init() -> void:
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	thumbnail.name="Model"
	thumbnail.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	thumbnail.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for image in [thumbnail,_image]:
		image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_COVERED
		image.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	_port.name="StreetCamera"
	_port.size=Vector2i(16,8)
	_port.own_world_3d=true
	_port.gui_disable_input=true
	_port.render_target_update_mode=SubViewport.UPDATE_DISABLED
	_window.visible=false
	_window.name="StreetWindow"
	set_process(false)
	# Give every internally owned control a parent immediately. A host
	# can discard an unopened archive card before it ever becomes ready.
	add_child(_port)
	_window.add_theme_stylebox_override("panel",ThemeFactory.make_panel_style(
		ThemeFactory.COL_PANEL_SOLID,ThemeFactory.COL_BORDER_BRIGHT,2,1,13,10))
	add_child(_window)
	var body:=VBoxContainer.new()
	body.add_theme_constant_override("separation",7)
	_window.add_child(body)
	var top:=HBoxContainer.new()
	top.add_theme_constant_override("separation",9)
	body.add_child(top)
	var names:=VBoxContainer.new()
	names.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	names.add_theme_constant_override("separation",1)
	top.add_child(names)
	_label(_location,ThemeFactory.font_caps(),11,ThemeFactory.COL_AMBER)
	_label(_name,ThemeFactory.font_display_bold(),20,ThemeFactory.COL_TEXT)
	names.add_child(_location)
	names.add_child(_name)
	for button in [_view,_close]:
		ThemeFactory.style_ghost_button(button,12)
		button.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		top.add_child(button)
	_close.text="CLOSE"
	_close.pressed.connect(_window.hide)
	_view.text="CHANGE VIEW"
	_view.tooltip_text="Move to the other camera."
	_view.pressed.connect(_switch)
	_image.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_image.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	_image.tooltip_text="Change camera"
	_image.gui_input.connect(func(event:InputEvent):
		if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
			_image.accept_event()
			_switch()
	)
	body.add_child(_image)
	_label(_pending,ThemeFactory.font_body(),15,ThemeFactory.COL_TEXT_MUTED)
	_pending.text="Reconstructing street"
	_pending.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_pending.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_pending.mouse_filter=Control.MOUSE_FILTER_IGNORE
	_image.add_child(_pending)
	_pending.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_label(_details,ThemeFactory.font_body_semi(),14,ThemeFactory.COL_TEXT)
	_label(_report,ThemeFactory.font_body(),13,ThemeFactory.COL_TEXT_MUTED)
	body.add_child(_details)
	body.add_child(_report)


func _ready() -> void:
	_window.add_to_group("country_panorama")
	visibility_changed.connect(_visibility)
	thumbnail.visibility_changed.connect(_visibility)
	_window.visibility_changed.connect(_visibility)
	_visibility()


func _label(label:Label,font:Font,px:int,tint:Color) -> void:
	label.add_theme_font_override("font",font)
	label.add_theme_font_size_override("font_size",px)
	label.add_theme_color_override("font_color",tint)
	label.clip_text=true
	label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	label.size_flags_horizontal=Control.SIZE_EXPAND_FILL


func _notification(what:int) -> void:
	# A host may parent the thumbnail separately from the panorama.
	if what==NOTIFICATION_PREDELETE and is_instance_valid(thumbnail) and not thumbnail.get_parent():
		thumbnail.free()


func _visibility() -> void:
	if not is_inside_tree() or not is_instance_valid(thumbnail):return
	if not is_visible_in_tree():
		_window.hide()
	var wanted:=is_visible_in_tree() and (_window.visible or thumbnail.is_visible_in_tree())
	if not wanted:_port.render_target_update_mode=SubViewport.UPDATE_DISABLED
	_present=wanted and not _street.is_empty()
	# A glance at a full-size street must not tie up its multisampled
	# colour and depth buffers for the rest of this campaign. Give a
	# quick tab change a chance to reuse the same targets and pose.
	_release_after=.48 if not _present and _port.size.x>16 else .0
	set_process(_present or _job!=-1 or _release_after>.0)
	_dirty=true


func set_still(site:Dictionary={}) -> void:
	_still=true
	if not site.is_empty() and not _street.is_empty():
		_street.station=site
		_street.powered=not _street.vacant and bool(site.get("power",_street.powered))
		_street.open=not _street.vacant and bool(site.get("open",_street.open))
		_street.service=str(site.get("service",""))
		var where:=str(site.get("city",city))
		if where!=city:
			_street.city=where
			_address()
	_delay=.0
	_dirty=true
	_visibility()


func show_thumbnail(enabled:bool) -> void:
	thumbnail.visible=enabled
	if not enabled:_window.hide()
	_visibility()


func toggle_panorama() -> void:
	if _street.is_empty():return
	_window.visible=not _window.visible
	if _window.visible:
		_position_window()
		_window.move_to_front()
		_delay=.0
		_caption()
		_visibility()


func _switch() -> void:
	if not _scene or _loaded!=_requested or not _window.visible:return
	_angle=1-_angle
	_street.camera=_camera_name()
	_caption()
	_scene.camera_view(_angle)
	_dirty=true
	if _transition:_transition.kill()
	_image.self_modulate.a=1.
	if not bool(GameState.settings.get("reduced_motion",false)):
		_image.self_modulate.a=.69
		_transition=create_tween()
		_transition.tween_property(_image,"self_modulate:a",1.,.212).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _camera_name(next:bool=false) -> String:
	if _atlas.is_empty():return "Street"
	var side:=1-_angle if next else _angle
	var pose:=Approach.view(_atlas)
	if not pose.is_empty():
		if side==0 and VIEW_NAMES.has(pose[0]):return VIEW_NAMES[pose[0]]
		if side==1 and Approach.use_street_axis(pose):
			if _atlas.water:return "Shore road"
			if _atlas.layout=="rail":return "Tram line"
			if _atlas.layout=="market":return "Market street"
			return "Avenue"
	match _atlas.layout:
		"quay","river","canal","lake":return "Waterfront" if side==0 else "Moorings"
		"rail":return "Approach" if side==0 else ("Platform" if _atlas.architecture=="tokyo" else "Entrance")
		"market":return "Market square" if side==0 else "Arcade"
		"harbour":return "Quayside" if side==0 else "Harbour"
		_:return "Avenue" if side==0 else "Crossing"


func _position_window() -> void:
	var extent:=get_viewport_rect().size
	var anchor:=global_position
	var right:=clampf(anchor.x-24.,minf(extent.x-18.,446.),extent.x-18.)
	var w:=minf(1184.,minf(right-22.,maxf(334.,extent.y-199.)*2.043))
	var h:=minf(extent.y-54.,(w-26.)*.499+124.)
	_window.size=Vector2(w,h).round()
	var y:=clampf((extent.y-_window.size.y)*.491,18.,maxf(18.,extent.y-_window.size.y-32.))
	_window.position=(Vector2(right-_window.size.x,y)-anchor).round()


func _address() -> void:
	city=str(_street.city)
	_atlas=Atlas.locality(_data,_street.region,city)
	var previous:=_requested
	_requested="%s/%s/%s/%d"%[_atlas.era,_street.region,city,_quality]
	if previous!=_requested:
		if _job==-1:_draft=null
		if _transition:_transition.kill()
		_image.self_modulate.a=1.
		if _scene:_port.render_target_update_mode=SubViewport.UPDATE_DISABLED
		_angle=0
		var ready_here:=_scene and _loaded==_requested
		if ready_here:_scene.camera_view(_angle)
		thumbnail.texture=_port.get_texture() if ready_here else null
		_image.texture=thumbnail.texture
		_pending.visible=not ready_here
		_delay=.0 if _window.visible or _still else .027
	_street.merge(_atlas,true)
	_street.camera=_camera_name()


func _caption() -> void:
	if _street.is_empty():return
	var c:=_street
	_location.text="RECONSTRUCTION    /    DAY %d    /    %s"%[_day,c.camera.to_upper()]
	_name.text="%s   ·   %s"%[city,c.district]
	var grid:=("Dark streets" if _atlas.archive else "Blackout") if c.grid<.124 else ("Power cuts" if c.grid<.749 else ("Street lamps" if _atlas.archive else "Grid online"))
	var traffic:="Streets empty" if c.vacant else ("Little movement" if c.activity<.19 else ("Light traffic" if c.activity<.52 else "Busy streets"))
	var sky:=str(c.weather).capitalize()
	_details.text="%s   ·   %s   ·   %s   ·   %s"%[str(c.light).capitalize(),sky,grid,traffic]
	if c.station.get("press",false):
		var link:=SimEngine.RegionalPress.caption(c.era,int(c.station.reception))
		_report.text="%s   /   %s   /   %s"%[_data.region_by_id[c.region].name,str(c.season).capitalize(),link]
	elif c.station.is_empty():
		var message:="Access suspended" if c.closed else ("Emergency response" if c.emergency>.366 else "Local conditions")
		_report.text="%s   /   %s   /   %s"%[_data.region_by_id[c.region].name,str(c.season).capitalize(),message]
	else:
		var access:=str(c.station.get("access","")).capitalize()
		if not c.open:access="Closed"
		elif access.is_empty():access="Open"
		var status:="On air" if c.station.get("on_air",false) else "Off air"
		var power:="Power on" if c.powered else "No power"
		_report.text="%s   /   %s   ·   %s   ·   %s"%[c.service,access,power,status]
	for item in [_location,_name,_details,_report]:
		item.tooltip_text=item.text
	_report.add_theme_color_override("font_color",ThemeFactory.COL_TEXT if GameState.settings.get("high_contrast",false) else ThemeFactory.COL_TEXT_MUTED)
	_view.text="ANGLE" if _window.size.x<547. else "CHANGE VIEW"
	_view.tooltip_text="Switch camera   /   "+_camera_name(true)
	_image.tooltip_text=_view.tooltip_text


func update_view(data:SimData,state:SimState,rid:String,_loss:float,_active:float,_cured:float,_risen:float) -> void:
	var fields:=Conditions.sample(data,state,rid)
	if fields.is_empty():return
	var preset:=str(GameState.settings.get("street_detail","auto"))
	if preset not in ["low","medium","high"]:
		preset=str(GameState.settings.get("graphics_quality","high"))
	var level:=0 if preset=="low" else (1 if preset=="medium" else 2)
	var options:=str([level,GameState.settings.get("high_contrast"),GameState.settings.get("reduced_motion"),
		GameState.settings.get("reduce_flashing"),GameState.settings.get("bloom"),GameState.settings.get("bloom_strength")])
	if not _street.is_empty() and _settings==options and _requested==_loaded:
		var same:=true
		for k in fields:
			if fields[k]!=_street.get(k):
				same=false
				break
		if same:return
	_settings=options
	_quality=level
	_data=data
	_street=fields
	_day=state.get_day()
	_address()
	if _window.visible:_caption()
	_visibility()


func _exit_tree() -> void:
	if _transition:
		_transition.kill()
		_transition=null
	_image.self_modulate.a=1.
	_port.render_target_update_mode=SubViewport.UPDATE_DISABLED
	if _job!=-1:
		WorkerThreadPool.wait_for_task_completion(_job)
		_job=-1
	_job_address=""
	_draft=null
	_present=false
	set_process(false)


func _prepare() -> void:
	if _scene:
		_port.remove_child(_scene)
		_scene.free()
	_scene=Street.new()
	_port.add_child(_scene)
	_scene.build(_atlas,_quality,_street,_draft)
	_draft=null
	_scene.camera_view(_angle)
	_loaded=_requested


func _process(delta:float) -> void:
	# The worker only writes value arrays in a private Streets instance.
	# Scene tree access, textures and final GPU uploads stay on this thread.
	if _job!=-1:
		if WorkerThreadPool.is_task_completed(_job):
			WorkerThreadPool.wait_for_task_completion(_job)
			_job=-1
		elif _requested!=_loaded or not _present:return
	# A result can also be waiting for the short thumbnail delay when
	# another city is selected. Never attach the previous site's geometry.
	if _job==-1 and (_job_address!=_requested or not _present):_draft=null
	if not _present:
		_release_after-=delta
		if _release_after>.0:return
		if _port.size.x>16:
			_port.size=Vector2i(16,8)
			_port.msaa_3d=Viewport.MSAA_DISABLED
			thumbnail.texture=null
			_image.texture=null
		set_process(false)
		return
	if _window.visible:_position_window()
	if _delay>.0:
		_delay-=delta
		if _delay>.0:return
	if _loaded!=_requested:
		if not _draft:
			_draft=Streets.new()
			_job_address=_requested
			_job=WorkerThreadPool.add_task(_draft.compose.bind(_atlas.duplicate(),_quality>0),false,"Local scenery")
			return
		_prepare()
	var fps:=((16. if _quality==0 else 30.) if _window.visible else (8. if _quality==0 else 13.))
	_pace+=delta
	var motion:=not _still and not bool(GameState.settings.get("reduced_motion",false))
	if not _dirty and (_pace<1./fps or not motion):return
	var pixels:=([768,1068,1504][_quality] if _window.visible else (896 if _still else [344,432,512][_quality])) as int
	var resolution:=Vector2i(pixels,pixels/2)
	if _port.size!=resolution:
		_port.size=resolution
		_port.msaa_3d=Viewport.MSAA_2X if _quality==2 and (_window.visible or _still) else Viewport.MSAA_DISABLED
	if _dirty:_scene.refresh(_street)
	_scene.animate(minf(.163,_pace) if motion else .0)
	_port.render_target_update_mode=SubViewport.UPDATE_ONCE
	if not thumbnail.texture:thumbnail.texture=_port.get_texture()
	if not _image.texture:_image.texture=_port.get_texture()
	_pending.hide()
	_pace=.0
	_dirty=false
	if _still:set_process(false)

