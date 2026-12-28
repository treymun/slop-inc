extends Control

## One tape transport. Enlarging the bay moves the active aperture rather
## than opening a second decoder or starting a previously viewed reel over.
const P:=preload("res://src/ui/Print.gd")
var bay:Control
var cover:ColorRect
var player:TapeMonitor
var tag:Label
var still:TextureRect
var slate:Label
var large:=false
var _top:HBoxContainer
var _bottom:HBoxContainer
var _toggle:Button
var _sound:Button
var _key:Button
var _position:Label
var _selected:=""
var _hover:=""
var _active:=""
var _title:=""
var _can_play:=false
var _delay:Timer
var _paused:=false
var _mute:=false
var _compact:=false
var _field:Label


func install(slot:Control,narrow:bool) -> void:
	_compact=narrow
	bay=slot
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var ground:=ColorRect.new()
	ground.color=Color("040709")
	ground.mouse_filter=MOUSE_FILTER_IGNORE
	bay.add_child(ground)
	ground.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	still=TextureRect.new()
	still.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	still.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	still.mouse_filter=MOUSE_FILTER_IGNORE
	bay.add_child(still)
	slate=P.text(bay,"","label",13,P.color("muted"),"",true)
	slate.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	slate.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	slate.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	cover=ColorRect.new()
	cover.color=Color(.003,.006,.009,.971)
	add_child(cover)
	cover.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	cover.hide()
	_top=P.row(cover,21)
	tag=P.text(_top,"","head",26,P.color("type"))
	P.gap(_top)
	P.button(_top,"Return to board",collapse,"quiet","",16)
	_bottom=P.row(cover,13)
	_toggle=P.button(_bottom,"Pause",pause_play)
	_sound=P.button(_bottom,"Mute",mute)
	_position=P.text(_bottom,"","number",15,P.color("soft"))
	P.gap(_bottom)
	P.text(_bottom,"SPACE   Pause       ESC   Close","number",14,P.color("muted"))
	player=TapeMonitor.new()
	player.aperture_only=true
	player.with_score=false
	add_child(player)
	_key=P.button(self,"",expand,"link")
	_key.add_theme_stylebox_override("hover",P.style(Color(0,0,0,0),0,0,P.color("type"),1))
	_key.add_theme_stylebox_override("pressed",P.style(Color(0,0,0,.096),0,0,P.color("soft"),1))
	_key.tooltip_text="Space   Open the selected recording"
	_key.hide()
	_field=P.text(self,"","number",12,Color.WHITE)
	_field.add_theme_stylebox_override("normal",P.style(Color(.04,.04,.04,.86),6,2))
	_field.clip_text=true
	_field.visible=false
	_delay=Timer.new()
	_delay.one_shot=true
	_delay.timeout.connect(_play)
	add_child(_delay)
	bay.resized.connect(fit)
	bay.item_rect_changed.connect(fit)
	resized.connect(fit)
	set_process(false)
	fit.call_deferred()


func fit() -> void:
	if not is_inside_tree() or not is_instance_valid(bay):return
	var where:=bay.global_position-global_position
	var room:=bay.size
	if room.y<2.:return
	_key.position=where
	_key.size=room
	_field.position=where+Vector2(4,room.y-27)
	_field.size=Vector2(room.x-8,23.)
	if large:
		var width:=minf(size.x*.95,(size.y-132.)*4./3.)
		_top.size=Vector2(width,47)
		_bottom.size=Vector2(width,42)
		_top.position=Vector2((size.x-width)*.5,12.)
		_bottom.position=Vector2(_top.position.x,size.y-56.)
		where=_top.position+Vector2(0.,53.)
		room=Vector2(width,width*.75)
	var w:=minf(room.x,room.y*4./3.)
	var extent:=Vector2(w,.75*w).round()
	player.size=extent
	player.position=(where+(room-extent)*.5).round()
	if not large:
		still.size=extent
		still.position=((room-extent)*.5).round()


func select(id:String,play:bool) -> void:
	if id==_selected and _hover=="" and _active==id and player.visible:return
	_selected=id
	_hover=""
	_preview(id,play)


func inspect(id:String) -> void:
	if large or id==_hover:return
	_hover=id
	var next:=id if id!="" else _selected
	if next!=_active:_preview(next,id!="")
	_field.visible=id!="" and id!=_selected and _can_play


func _preview(id:String,now:bool) -> void:
	_delay.stop()
	_active=id
	_field.hide()
	_can_play=false
	player.hide_tape(true)
	_key.hide()
	still.texture=null
	var archive:Dictionary=SimData.get_shared().upgrade_by_id
	if not archive.has(id) or not bool(GameState.settings.get("symptom_tapes",true)):
		slate.text="Preview off in settings"
		return
	_title=str(archive[id].name)
	_can_play=TapeMonitor.has_tape(id) and DisplayServer.get_name()!="headless"
	if not _can_play:
		slate.text="No recording on file"
		return
	var film:=TapeMonitor.has_film(id)
	var ref:=TapeMonitor.film_for(id) if film else TapeMonitor.tape_for(id)
	var path:="res://assets/tape_thumbs/%s/%s.jpg"%["film" if film else "vhs",ref]
	var art:Texture2D=load(path) if ResourceLoader.exists(path) else null
	still.texture=art
	still.visible=art!=null
	slate.text="" if art else "Play recording"
	_key.accessibility_name="Play "+_title
	_key.show()
	_field.text="Preview    "+_title
	_field.visible=_hover!="" and _hover!=_selected
	fit()
	fit.call_deferred()
	if now and not bool(GameState.settings.get("reduced_motion",false)):
		_delay.start(.206)


func _play() -> void:
	if not _can_play or not is_visible_in_tree():return
	fit()
	still.hide()
	slate.text=""
	player.show_tape(_active,_title)
	player.set_transport_muted(_mute)
	player.set_transport_paused(false)
	_paused=false


func expand() -> void:
	if not _can_play or large:return
	_delay.stop()
	large=true
	_field.hide()
	_key.hide()
	cover.show()
	tag.text=_title
	fit()
	if not player.visible:_play()
	_toggle.text="Resume" if _paused else "Pause"
	_sound.text="Unmute" if _mute else "Mute"
	_toggle.grab_focus()
	set_process(true)


func _process(_delta:float) -> void:
	_position.text="%.1f s"%player.transport_time()


func mute() -> void:
	_mute=not _mute
	_sound.text="Unmute" if _mute else "Mute"
	player.set_transport_muted(_mute)


func pause_play() -> void:
	_paused=not _paused
	_toggle.text="Resume" if _paused else "Pause"
	player.set_transport_paused(_paused)


func collapse() -> void:
	if not large:return
	large=false
	cover.hide()
	_key.visible=_can_play
	set_process(false)
	if _active!=_selected:
		_hover=""
		_preview(_selected,false)
	fit()


func stop() -> void:
	collapse()
	_delay.stop()
	_selected=""
	_active=""
	_hover=""
	_can_play=false
	_field.hide()
	_key.hide()
	player.hide_tape(true)
	still.texture=null

