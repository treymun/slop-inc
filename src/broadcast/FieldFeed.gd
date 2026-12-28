extends TextureRect
## A city model, labelled as such. Reconstruct the public location in the
## light and weather of the filing. No private conditions, unlocked material
## or later state can bleed forward into an earlier edition.
const Atlas := preload("res://src/map/city/CityAtlas.gd")
const Conditions := preload("res://src/map/WorldConditions.gd")
const Anchors := preload("res://src/map/city/CityAnchors.gd")
const Street := preload("res://src/map/city/StreetScene.gd")
const Draft := preload("res://src/map/city/Streets.gd")
var city := ""
var district := ""
var available := false
var _draft: Draft
var _job := -1
var _view: SubViewport
var _scene: Street
var _address: Dictionary = {}
var _conditions: Dictionary = {}
var _key := ""
var _angle := 0
var _detail := 2
var _time := -.5
var _calm := false
var _frame := -1


func _ready() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	mouse_filter = MOUSE_FILTER_IGNORE
	set_process(false)
	hide()


func set_report(era: String, filing: Dictionary) -> void:
	var atlas := SimData.get_shared()
	var region := str(filing.region_id)
	if not atlas.region_by_id.has(region) or atlas.era_id != era:
		shut()
		return
	var signal_data: Dictionary = filing.signal
	var locality := ""
	if signal_data.get("region_id") == region and signal_data.get("city") == filing.city:
		locality = filing.city
	var tick := int(filing.published_tick)
	var key := "%s/%s/%s/%d" % [era, region, locality, tick]
	_time = -.5
	if _key == key: return
	shut()
	_key = key
	var state := SimState.new()
	state.tick = tick
	state.era_id = era
	state.regions[region] = {"pop":1}
	_conditions = Conditions.sample(atlas,state,region)
	_address = Atlas.locality(atlas,region,locality)
	city = _address.city
	district = _address.district
	if city != _conditions.city:
		var r: Dictionary = atlas.region_by_id[region]
		var uv := Anchors.at(city,r.uv_center)
		_conditions.uv = uv
		_conditions.merge(Conditions.sky(uv,tick/6.,r.climate),true)
	_conditions.merge(_address,true)
	# Scale illustration only. Keep off-duty scenery off the screen when
	# all that survives is text. Never infer present-day staff or traffic.
	_conditions.activity = .0
	_conditions.air = false
	_conditions.land = false
	_conditions.sea = false
	_conditions.station = {}
	_conditions.vacant = true
	_conditions.open = false
	_conditions.powered = false
	_angle = 1 if (absi(hash(key)) % 4 == 1) else 0
	var level := str(GameState.settings.get("street_detail","auto"))
	if level == "auto": level = str(GameState.settings.get("graphics_quality","high"))
	_detail = {"high":2,"medium":1,"low":0}.get(level,2)
	_calm = bool(GameState.settings.get("reduced_motion",false))
	_draft = Draft.new()
	_job = WorkerThreadPool.add_task(_draft.compose.bind(_address.duplicate(true),_detail>0),false,"Edition street")
	set_process(true)


func _process(_delta: float) -> void:
	if _job >= 0:
		if not WorkerThreadPool.is_task_completed(_job): return
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
		_view = SubViewport.new()
		_view.own_world_3d = true
		_view.gui_disable_input = true
		var width := int([740,1060,1416][_detail])
		_view.size = Vector2i(width,width/2)
		_view.msaa_3d = Viewport.MSAA_2X if _detail==2 else Viewport.MSAA_DISABLED
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE
		add_child(_view)
		_scene = Street.new()
		_view.add_child(_scene)
		_scene.build(_address,_detail,_conditions,_draft)
		_scene.camera_view(_angle)
		_draft = null
		_frame = Engine.get_process_frames()
		return
	if not _view or Engine.get_process_frames() <= _frame: return
	texture = _view.get_texture()
	available = true
	set_process(false)


func expose(seconds: float) -> void:
	if not _scene or not available or not visible or _calm: return
	if seconds-_time < (.078 if _detail==0 else .044) and seconds>=_time: return
	_scene.animate(clampf(seconds-_time,0.,.124))
	_time = seconds
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func _exit_tree() -> void:
	_stop_work()


func _stop_work() -> void:
	set_process(false)
	if _job >= 0:
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
	_draft = null


func shut() -> void:
	_stop_work()
	if _view:
		texture = null
		_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_view.free()
		_view = null
		_scene = null
	hide()
	available = false
	city = ""
	district = ""
	_key = ""
	_address = {}
	_conditions = {}
