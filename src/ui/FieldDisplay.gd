extends Control
## The margins and z-order of the atlas panes are owned here. The filters
## have a safe area and the last receipt can never cover the return control.
signal command(action:String,value:Variant)
const Header:=preload("res://src/ui/MapMast.gd")
const Gauges:=preload("res://src/ui/FieldGauges.gd")
const Tray:=preload("res://src/ui/AtlasTray.gd")
const Notices:=preload("res://src/ui/DispatchNotices.gd")
const Guide:=preload("res://src/ui/FirstSteps.gd")
const Dashboard:=preload("res://src/ui/MapDashboard.gd")
const Timebook:=preload("res://src/core/Orders.gd")
const Wire:=preload("res://src/ui/CampaignWire.gd")
var map_view:WorldMapView
var globe_view:GlobeView
var engine:SimEngine
var orders:Timebook
var wire:Wire
var mast:Header
var gauges:Gauges
var tray:Tray
var notices:Notices
var country:CountryInspector
var tutor:Guide
var _tint:Dashboard.TensionVignette
var _day:=-1
var _blocked:=false
var _dirty:=true
var _last:=[]
var _frame:Tween
var _table:=""
var _cover:=false
var _tape:Control
var _region:=""


func _ready() -> void:
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_tint=Dashboard.TensionVignette.new()
	add_child(_tint)
	_tint.mouse_filter=MOUSE_FILTER_IGNORE
	_tint.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	gauges=Gauges.new()
	add_child(gauges)
	mast=Header.new()
	add_child(mast)
	tray=Tray.new()
	add_child(tray)
	for item in [gauges,mast,tray]:
		item.command.connect(command.emit)
	notices=Notices.new()
	add_child(notices)
	notices.read_history.connect(command.emit.bind("notices",null))
	country=CountryInspector.new()
	country.set_anchors_preset(PRESET_TOP_RIGHT)
	country.grow_horizontal=GROW_DIRECTION_BEGIN
	country.offset_left=-399
	country.offset_right=-14
	country.offset_top=76
	country.offset_bottom=656
	country.focus_requested.connect(_centre)
	country.action.connect(command.emit)
	country.closed.connect(command.emit.bind("deselect",null))
	add_child(country)
	country._skyline._window.visibility_changed.connect(_street_mode)
	mast.attach(self)
	resized.connect(_fit)


func bind(view:WorldMapView,globe:GlobeView,sim:SimEngine,clock:Timebook,press:Wire,restore:Dictionary) -> void:
	map_view=view
	globe_view=globe
	wire=press
	orders=clock
	engine=sim
	notices.bind(sim.state,restore.get("notices",[]))
	wire.headline.connect(mast.headline)
	wire.pause_requested.connect(command.emit.bind("speed",0))
	wire.order_changed.connect(invalidate)
	wire.flash.connect(mast.flash.trigger)
	wire.warning.connect(notices.push)
	wire.disrupt.connect(gauges.response.trigger_disrupt)
	if sim.state.is_tutorial:
		tutor=Guide.new()
		tutor.stowed=bool(restore.get("tutorial_hidden",false))
		tutor.position_index=clampi(int(restore.get("tutorial_step",1))-1,0,Guide.STEPS.size()-1)
		add_child(tutor)
	tray.set_services(Tray.Civic.enabled(sim.state))
	tray.minimized=bool(restore.get("folded",false))
	restore_view(restore)
	_fit()


## At large type sizes the street can cover the lower half of the
## navigation strip. Keep those keys out of keyboard travel as well.
func _street_mode() -> void:
	if not is_inside_tree() or not is_instance_valid(tray):return
	var expanded:=country._skyline._window.is_visible_in_tree()
	if expanded and tray.layers.visible:tray.dismiss()
	tray.visible=not expanded
	if is_instance_valid(tutor):tutor.visible=not expanded and not tutor.stowed


func _centre(id:String) -> void:
	command.emit("centre",id)


func restore_view(values:Dictionary) -> void:
	var rid:=str(values.get("selected_region_id",""))
	if engine.state.regions.has(rid):
		country.show_region(rid,engine.state)
		map_view.selected_region_id=rid
	layers(int(values.get("map_mode",0)),str(values.get("lens","normal")))
	if values.get("globe",false):
		globe_view.set_active(true)
		tray.refresh_map(map_view.map_mode,map_view.lens,globe_view.active)
	if rid!="" and engine.state.regions.has(rid):
		map_view.focus_region(rid,2.4)
	map_view.refresh_gpu_state()


func snapshot() -> Dictionary:
	return {"selected_region_id":map_view.selected_region_id,
		"map_mode":map_view.map_mode,"lens":map_view.lens,"globe":globe_view.active,
		"folded":tray.minimized,"notices":notices.history.duplicate(true),
		"tutorial_step":tutor.position_index+1 if tutor else 1,
		"tutorial_hidden":tutor.stowed if tutor else false}


func invalidate() -> void:
	_dirty=true


func layers(id:int,detail:String) -> void:
	map_view.set_map_mode(clampi(id,0,3))
	map_view.set_lens("normal" if detail=="services" and not Tray.Civic.enabled(engine.state) else detail)
	tray.refresh_map(map_view.map_mode,map_view.lens,globe_view.active)


func projection() -> void:
	globe_view.transition_to(not globe_view.active)
	tray.refresh_map(map_view.map_mode,map_view.lens,globe_view.active)


func _fit() -> void:
	if not is_instance_valid(country):return
	country.offset_bottom=clampf(size.y-114.,340.,758.)
	country.offset_left=-(406 if size.x<1480 else 436)
	if country.visible:country.fit_height(size.y-114.-country.offset_top)
	if map_view:insets()


func insets() -> void:
	var w:float=(country.size.x+20.) if country.visible and visible and not _cover else 0.
	map_view.label_exclusions.clear()
	map_view.tooltip_avoid_right=w
	map_view.label_clip_right=w
	notices.push_aside(w)
	var rect:=Rect2()
	if is_visible_in_tree() and not _cover:
		for widget in [tray.tools,tray._legend,tray.guide,tray.layers,tray.drawer,tray.collapse,notices.button,notices._banner,tutor,mast.peek,_tape]:
			if is_instance_valid(widget) and widget.is_visible_in_tree() and widget.size.x>0:
				var footprint:Rect2=widget.get_global_rect().grow(5.)
				footprint.position-=map_view.global_position
				map_view.label_exclusions.append(footprint)
		if tutor and tutor.visible:
			rect=tutor.get_global_rect()
		elif tray.drawer.is_visible_in_tree():
			rect=tray.drawer.get_global_rect()
	map_view.tooltip_avoid_rect=rect
	var inset:=Vector4(0.,Header.HEIGHT,w,Gauges.HEIGHT) if visible and not _cover else Vector4.ZERO
	if not inset.is_equal_approx(map_view.view_insets):map_view.view_insets=inset


func refresh(speed:int,changed:=false) -> void:
	var state:=engine.state
	var rid:=map_view.selected_region_id
	var new_day:=state.get_day()!=_day
	if new_day:
		_day=state.get_day()
		map_view.take_day_snapshot()
	if changed or new_day or _dirty or rid!=_region:
		tray.select_view(state,rid,orders.observer,true)
		if country.visible:country.refresh(state)
		_region=rid
		_table=""
	_dirty=false
	_tint.set_levels(1. if state.research_deployed else smoothstep(70.,100.,state.research_progress),smoothstep(.45,.92,state.global_collapsed/maxf(1.,state.total_pop)))
	gauges.refresh(engine,rid,orders.observer)
	update_clock(speed,_blocked)
	insets()


func update_clock(speed:int,held:bool) -> void:
	var state:=engine.state
	# Decisions and receipts can move the next stop without moving the clock.
	# Re-query when the desk returns control or a seek has just been cancelled.
	var props:=[state.tick,speed,held,orders.stop_at,state.record.get("events",[]).size()]
	if props==_last and _table!="":return
	var refresh_target:=_table=="" or _last.is_empty() or int(_last[0]/6)!=state.get_day() or props.slice(1)!=_last.slice(1)
	if refresh_target:
		var target:=orders.next_date()
		_table=str(target.reason)+"    /    "+str(target.date)
	_last=props
	mast.time(state,engine.data,speed,orders.stop_at>=0,held,orders.preview() if orders.stop_at>=0 else _table,orders.observer)


func frame(delta:float,speed:int,held:bool,photo:bool,tapes:EventTapeFeed) -> void:
	_blocked=held
	_cover=photo
	notices.blocked=held
	_tint.visible=not photo and GameState.settings.get("screen_vignette",true)
	mast.frame(delta,engine.state,held or photo)
	var y:=tray.ceiling()
	var limit:=size.y-112.
	if tutor and tutor.visible:limit=tutor.position.y
	elif tray.drawer.is_visible_in_tree():limit=tray.drawer.position.y
	var need:=TapeMonitor.height_for(tapes._tape_width())+54.
	tapes.blocked=held or photo or tray.layers.visible or limit-y<need
	tapes.top_y=y
	_tape=tapes._box if tapes.is_playing() else null
	insets()
	update_clock(speed,held)
	if not held and not photo:wire.publish()


func cinematic(active:bool) -> void:
	if _cover or GameState.settings.get("reduced_motion",false):return
	if _frame:_frame.kill()
	_frame=create_tween()
	_frame.tween_property(self,"modulate:a",.20 if active else 1.,.44)


func country_select(rid:String,focus:bool) -> void:
	var st:=engine.state
	var valid:=st.regions.has(rid)
	map_view.selected_region_id=rid if valid else ""
	if valid:
		country.show_region(rid,st)
		teach(2)
	else:country.hide()
	_fit()
	if focus and valid:map_view.focus_region(rid,2.8)
	map_view.refresh_gpu_state()


func teach(index:int) -> void:
	if is_instance_valid(tutor) and not tutor.stowed and tutor.position_index==index:tutor.advance()


func sync_shortcuts() -> void:
	mast.sync_shortcuts()
	tray.sync_shortcuts()
	tray.refresh_map(map_view.map_mode,map_view.lens,globe_view.active)
	notices.sync_shortcuts()
	if is_instance_valid(tutor):tutor.refresh()
	invalidate()
