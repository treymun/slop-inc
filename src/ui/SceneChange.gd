extends CanvasLayer

## A single temporary cover owns the shader and warm textures. Discard
## the whole layer on reveal so regular play never samples the screen.
signal completed
const Marker:=preload("res://src/ui/LoadMarker.gd")
const COVER_SHADER:=preload("res://assets/shaders/scene_transition.gdshader")
var _path:=""
var _edition:=""
var _mask:ColorRect
var _card:Marker
var _mat:ShaderMaterial
var _quiet:=false
var _world:=false
var _warm:=[]
var _resources:=[]
var _atlas:=""

# Individual script groups fit between progress frames after the fade.
# The workers decode textures only. Warming script graphs on other threads
# can leave unfinished script tokens alive if a player closes the game.
const PREPARE := [
	["map/city/Approaches","Approaches and ports"],
	["map/city/Streets","Streets and squares"],
	["ui/CityWindow","Street cameras"],
	["ui/CountryInspector","Local offices"],
	["ui/FieldGauges","Instruments"],
	["ui/FieldDisplay","Map controls"],
	["ui/CivicDesk","Civic office"],
	["ui/LiveChannel","Transmission room"],
	["ui/BulletinDesk","Press desks"],
	["ui/EvolutionScreen","Study plates"],
	["ui/WorldStatsOverlay","Statistics"],
	["ui/CampaignBreak","Campaign records"],
	["ui/FieldEffects","Map effects"],
	["scenes/GameSession","Campaign clock"],
]
var _modules := []
var _covered := false
var _steps := 1


func _input(_event:InputEvent) -> void:
	if visible:get_viewport().set_input_as_handled()


func play(path:String) -> void:
	layer=91
	_path=path
	_quiet=bool(GameState.settings.reduced_motion) or bool(GameState.settings.reduce_flashing)
	_world=_path.ends_with("GameSession.tscn")
	var cfg:Dictionary=GameState.pending_campaign_config
	var st:SimState=GameState.pending_loaded_state if _world else GameState.last_completed_state
	var data:=SimData.get_shared()
	var target:=_world or _path.ends_with("CampaignResultScreen.tscn")
	_edition=ThemeFactory._skin()
	if target:_edition=st.era_id if st else str(cfg.get("era",_edition))
	if not data.balance.eras.has(_edition):_edition=data.default_era_id()
	_atlas=str(data.balance.eras[_edition].get("atlas",""))
	_mask=ColorRect.new()
	_mask.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_mask.color=Color("0b0f0f")
	add_child(_mask)
	_card=Marker.new()
	_card.hide()
	add_child(_card)
	_resources.append([_path,"Opening the file"])
	if target:
		var action:="Preparing the last edition"
		var caption:String=st.strain_name if st else str(cfg.get("strain_name",""))
		if _world:
			action="Returning to the map" if st else "Opening the atlas"
			if cfg.get("civic_observer",false):action="Observer"
			if not ResourceLoader.has_cached("res://src/scenes/GameSession.gd"):
				for item in PREPARE:
					var ref: String = "res://src/" + item[0] + ".gd"
					if not ResourceLoader.has_cached(ref): _modules.append([ref, item[1]])
		elif GameState.viewing_archive:action="Reading the archive"
		_plan()
		_card.brief(_edition,action,caption)
	else:
		_card.brief(_edition,"Opening the listening room" if _path.ends_with("MainMenu.tscn") else "Preparing a new campaign","")
	_steps = _resources.size() + _modules.size()
	var fade:=_cover()
	await _stream()
	if fade and fade.is_running():await fade.finished
	_mat=null
	_mask.material=null
	_mask.color=Color("0b1011") if _edition=="modern" else (Color("15130f") if _edition=="e1919" else Color("070f1e"))
	_mask.modulate=Color.WHITE
	if _world or _card.visible or _path.ends_with("CampaignResultScreen.tscn"):
		_card.show()
		_card.update_step(1.-1./float(_steps),_steps-1,_steps,"Opening the map" if _world else "Opening the record")
		await RenderingServer.frame_post_draw
	var resource:=ResourceLoader.load(_path)
	if not resource is PackedScene:
		_fail("This screen could not be loaded.")
		return
	if _card.visible:
		_card.update_step(1.,_steps,_steps,"Placing the map" if _world else "Opening the record")
		await RenderingServer.frame_post_draw
	var error:=get_tree().change_scene_to_packed(resource)
	if error!=OK:
		_fail("This screen could not be opened.")
		return
	await get_tree().scene_changed
	get_parent().move_child(self,-1)
	_warm.clear()
	if _card.visible and not _quiet:
		var t:=create_tween()
		t.tween_property(_card,"modulate:a",.0,.119)
		await t.finished
	_card.hide()
	if not _quiet:
		_prepare(false)
		var opening:=create_tween()
		opening.tween_method(_amount,1.,0.,.30 if _edition!="e1919" else .46)
		await opening.finished
	_end()


func _plan() -> void:
	# The launch contract is the same as WorldMapView._setup_gpu_map.
	if RenderingServer.get_current_rendering_method()=="gl_compatibility":return
	for id in ["world_base","world_border_mask"]:
		_image(id+".png","Coasts and boundaries",true)
	_image("atlas_grid.res","Mapping districts",true)
	_image("boundaries.res","Tracing borders",true)
	_image("world_terrain.png","Terrain")
	_image("world_population.png","Settlement lights")
	_image("world_habitat.res","Land cover")
	_image("world_bathy.png","Sea floor")
	if GameState.settings.map_detail:
		_image("world_relief_hd.png","Mountain relief")
		_image("world_rivers_hd.png","River systems")
		_image("world_detail.png","Roads and settlements")


func _image(file:String,caption:String,dated:=false) -> void:
	var root_path:="res://assets/map/"
	var ref:=root_path+file
	if dated and _atlas!="":
		var past:=root_path+_atlas+"/"+file
		if ResourceLoader.exists(past):ref=past
	if ResourceLoader.exists(ref):_resources.append([ref,caption])


func _stream() -> void:
	var pending:={}
	var next:=1
	var count:=0
	var since:=Time.get_ticks_msec()
	while next<_resources.size() or not pending.is_empty() or not _modules.is_empty():
		# Limit the number of large decoding / VRAM staging buffers alive
		# together, particularly on handhelds with shared video memory.
		while pending.size()<2 and next<_resources.size():
			var file:String=_resources[next][0]
			if ResourceLoader.load_threaded_request(file)==OK:pending[file]=_resources[next][1]
			else:
				var fallback:=ResourceLoader.load(file)
				if fallback:_warm.append(fallback)
				count+=1
			next+=1
		var partial:=.0
		var step:=""
		for file:String in pending.keys():
			var progress:=[]
			var state:=ResourceLoader.load_threaded_get_status(file,progress)
			if state==ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				if step=="":step=pending[file]
				if not progress.is_empty():partial+=float(progress[0])
				continue
			if state==ResourceLoader.THREAD_LOAD_LOADED or state==ResourceLoader.THREAD_LOAD_FAILED:
				var piece:=ResourceLoader.load_threaded_get(file)
				if piece:_warm.append(piece)
			pending.erase(file)
			count+=1
		if _covered and not _modules.is_empty():
			var before := Time.get_ticks_msec()
			while not _modules.is_empty():
				var module: Array = _modules.pop_front()
				var script := ResourceLoader.load(module[0])
				if script: _warm.append(script)
				step = module[1]
				count += 1
				if Time.get_ticks_msec()-before >= 10: break
		if _covered and Time.get_ticks_msec()-since>300:
			_card.show()
			_card.update_step((count+partial)/float(_steps),count,_steps,step)
		if not pending.is_empty() or not _modules.is_empty():await get_tree().process_frame


func _cover() -> Tween:
	if _quiet:
		_covered=true
		return null
	_prepare(true)
	var fade:=create_tween()
	fade.tween_method(_amount,.0,1.,.32 if _edition=="e1919" else .236)
	fade.finished.connect(func(): _covered=true)
	return fade


func _prepare(leaving:bool) -> void:
	var mode:=2 if _edition=="e1919" else (1 if _edition=="e2019" else 0)
	_mat=ShaderMaterial.new()
	_mat.shader=COVER_SHADER
	_mat.set_shader_parameter("mode",mode)
	_mat.set_shader_parameter("ink",Color("15130f") if mode==2 else (Color("070f1e") if mode==1 else Color("0b1011")))
	_mat.set_shader_parameter("edge_col",ThemeFactory.COL_CRIMSON)
	var sz:=get_viewport().get_visible_rect().size
	_mat.set_shader_parameter("aspect",Vector2(sz.x/maxf(1.,sz.y),1.))
	_mat.set_shader_parameter("leaving",leaving)
	_mat.set_shader_parameter("progress",.0 if leaving else 1.)
	_mask.material=_mat


func _amount(t:float) -> void:
	if _mat:_mat.set_shader_parameter("progress",t)


func _fail(message:String) -> void:
	var alert:=AcceptDialog.new()
	alert.title="Slop Inc"
	alert.dialog_text=message+" Please check that all game files are installed."
	alert.confirmed.connect(alert.queue_free)
	alert.canceled.connect(alert.queue_free)
	get_tree().root.add_child(alert)
	alert.popup_centered()
	_end()


func _end() -> void:
	hide()
	completed.emit()
	queue_free()

