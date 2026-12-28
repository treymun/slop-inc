extends Control
## A programme is a snapshot of the recovered titles in the current
## catalogue view. Changing the position never changes a case or a clue.
signal closed

const UI := preload("res://src/ui/TapeUI.gd")
const Stock := preload("res://src/ui/ArchiveFinish.gd")
const Switch := preload("res://src/ui/ArchiveKey.gd")
const Notes := preload("res://src/ui/TapeNotes.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
const Inspector := preload("res://src/ui/TapeInspector.gd")
const Slip := preload("res://src/ui/ScreeningSlip.gd")
var bench := Bench.new()
var order: Array[Dictionary]=[]
var index := -1
var _programme := Slip.new()
var _lengths: Array[float]=[]
var _total := 0.
var _subtitle: Label
var _keys: Array[Button]=[]
var _hold: Button
var _previous: Button
var _next: Button
var _cc: Button
var _mute: Button
var _picture: Button
var _inspect: Button
var _prior: Control
var _inspector: Control
var _rail: Control
var _captioned := true
var _failed := false
var _closing := false
var _dark := false
var _finished := false
var _film := false
var _tint := UI.BONE
var _aperture := Rect2()
var _last_clock := -1
var _between := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter=MOUSE_FILTER_STOP
	texture_repeat=TEXTURE_REPEAT_ENABLED
	add_child(bench)
	bench.enlarge(true)
	bench.changed.connect(_changed)
	bench.ticked.connect(_tick)
	bench.reached_end.connect(_advance)
	bench.muted_changed.connect(func(on): Notes.set_pref("muted",on))
	add_child(_programme)
	_programme.selected.connect(_show_index)
	_programme.hold_at.connect(_hold_at)
	_rail=Control.new()
	_rail.mouse_filter=MOUSE_FILTER_IGNORE
	_rail.draw.connect(_measure)
	add_child(_rail)
	_subtitle=UI.label(self,"",19,UI.BODY)
	_subtitle.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_subtitle.max_lines_visible=2
	_previous=_key("Previous",_skip.bind(-1),"Previous entry    [")
	_hold=_key("Pause",_toggle,"Pause or resume    Space")
	_next=_key("Next",_skip.bind(1),"Next entry    ]")
	_mute=_key("Mute",bench.toggle_mute,"Sound    M")
	_cc=_key("CC",_captions,"Captions    C")
	_inspect=_key("Inspect",_examine,"Hold and inspect this recording    F")
	_picture=_key("Picture",_lights,"Toggle the programme notes    H")
	_key("Close",dismiss,"Return to the shelf    Esc")
	resized.connect(_fit)
	_fit()


func _key(caption: String, action: Callable, hint: String) -> Button:
	var b:Button=Switch.build(self,caption,action,hint,16)
	_keys.append(b)
	return b


func screen(rows: Array[Dictionary], restore: Control) -> bool:
	_prior=restore
	var visited:={}
	for item in rows:
		var key:=Bench.archive_key(item)
		if visited.has(key) or not Notes.seen(item):continue
		visited[key]=true
		var entry:=Bench.describe(item)
		order.append(entry)
		_lengths.append(_total)
		_total+=float(entry.seconds)
	if order.is_empty():
		dismiss()
		return false
	_captioned=bool(Notes.get_pref("cc",true))
	_show_index(0)
	_hold.grab_focus()
	return true


func _show_index(i: int) -> void:
	if _closing or i<0 or i>=order.size():return
	index=i
	var row:=order[i]
	_film=bool(row.film)
	_tint=UI.accent(str(row.medium))
	_finished=false
	_between=false
	_last_clock=-1
	_previous.disabled=i==0
	_next.disabled=i+1==order.size()
	_failed=false
	var options:={"muted":Notes.get_pref("muted",false),"premiere":true,"loop":false}
	_failed=not bench.load_sources(row,{},options)
	_programme.set_page(order,index,_total)
	_last_clock=-1
	_fit()
	_changed()
	if _previous.has_focus() and _previous.disabled or _next.has_focus() and _next.disabled:
		_hold.grab_focus()


func _hold_at(frame: int) -> void:
	if _failed:return
	_between=false
	bench.seek(bench.to_time(frame),true)


func _skip(direction: int) -> void:
	var target:=index+direction
	if target>=0 and target<order.size():
		_show_index(target)


func _toggle() -> void:
	if _finished:
		_show_index(0)
	elif _failed:
		_show_index(index)
	else:
		bench.toggle_play()


func _changed() -> void:
	if index<0 or _closing:return
	if _finished and not bench.ended:
		_finished=false
	_hold.text="Replay all" if _finished else ("Retry" if _failed else ("Play" if bench.paused else "Pause"))
	_picture.text="Notes" if _dark else "Picture"
	_mute.text="Unmute" if bench.muted else "Mute"
	_inspect.disabled=_failed
	_mute.disabled=_failed
	_cc.disabled=_failed or order[index].captions.is_empty()
	_previous.face(_film)
	_next.face(_film)
	_hold.face(_film,true)
	_mute.face(_film,bench.muted)
	_cc.face(_film,_captioned and not _cc.disabled)
	_cc.accessibility_name="Captions on" if _captioned else "Captions off"
	_inspect.face(_film)
	_picture.face(_film,_dark)
	_keys.back().face(_film)
	for key:Button in [_hold,_picture,_mute]:
		key.accessibility_name=key.text
	_tick(bench.at)
	var nav:Array=[]
	nav.append_array(_keys)
	if not _dark:nav.append_array(_programme.shortcuts())
	UI.tab_cycle(nav)


func _tick(at: float) -> void:
	if _closing or index<0:return
	var caption:=""
	if _failed:
		caption="Recording unavailable. Choose Next to skip it." if not _next.disabled else "Recording unavailable."
	elif _finished:
		caption="End of programme"
	elif _captioned and not bench.decks[0].intertitle_active():
		caption=Bench.caption_at(order[index],at)
	if _subtitle.text!=caption:_subtitle.text=caption
	var elapsed:=_total if _finished else _lengths[index]+at
	var clock:=roundi(elapsed) if _finished else floori(elapsed)
	if _last_clock!=clock:
		_programme.set_time(elapsed)
		_last_clock=clock
	_rail.queue_redraw()


func _advance() -> void:
	if _closing:return
	if index<order.size()-1:
		_between=true
		_changeover.call_deferred(index)
	else:
		_finished=true
		_changed()
		_hold.grab_focus()


func _changeover(prior: int) -> void:
	if _closing or not _between or index!=prior or not bench.ended:return
	_show_index(index+1)


func _captions() -> void:
	if _cc.disabled:return
	_captioned=not _captioned
	Notes.set_pref("cc",_captioned)
	_changed()


func _examine() -> void:
	if _failed or is_instance_valid(_inspector) or index<0:return
	_between=false
	bench.pause()
	_inspector=Inspector.new()
	add_child(_inspector)
	_inspector.closed.connect(_restore)
	var current:=order[index]
	_inspector.open_recording(current,{},{"at":bench.at,"paused":true,"case_id":str(current.case_id)})


func _restore() -> void:
	var state:Dictionary=_inspector.last_state
	_inspector=null
	if _closing:return
	if bench.muted!=bool(state.muted):bench.toggle_mute()
	_captioned=bool(Notes.get_pref("cc",true))
	bench.seek(float(state.at),bool(state.paused))
	_inspect.grab_focus()


func _lights() -> void:
	_dark=not _dark
	_programme.visible=not _dark
	_picture.grab_focus()
	_fit()
	_changed()


func _fit() -> void:
	if not is_node_ready() or _keys.is_empty():return
	var w:=size.x
	var h:=size.y
	var edge:=floorf(clampf(w*.021,15.,42.))
	var gap:=floorf(clampf(w*.024,16.,60.))
	var keys_h:=42. if h>=745. else 36.
	var bottom:=h-clampf(h*.022,11.,24.)-keys_h
	var width:=roundf(clampf(w*.277,283.,494.))
	var px:=clampf(h*.024,16.,23.)
	_subtitle.add_theme_font_size_override("font_size",roundi(px))
	var foot:=bottom-px*2.22-17.
	var avail:=w-edge*2.-(0. if _dark else width+gap)
	var ww:=floorf(minf(avail,(foot-edge)/.75)/4.)*4.
	var hh:=ww*.75
	var xx:=roundf(edge+(avail-ww)*.5)
	var yy:=roundf(edge+(foot-edge-hh)*.5)
	_aperture=Rect2(xx,yy,ww,hh)
	UI.position(bench,xx,yy,ww,hh)
	UI.position(_programme,w-edge-width,edge,width,bottom-edge-15.)
	var row_y:=minf(foot,yy+hh+7.)
	UI.position(_rail,xx,row_y+4.,ww,6.)
	UI.position(_subtitle,edge,row_y+10.,avail,px*2.25+1.)
	var spans:=[1.15,1.22,.87,1.01,.59,1.03,1.08,.88]
	var unit:=minf(146.,(w-edge*2.-60.)/7.83)
	var x:=roundf((w-unit*7.83-60.)*.5)
	for i in _keys.size():
		if i in [3,7]:x+=9.
		var b:Button=_keys[i]
		b.point=14 if unit<113. else 16
		var bw:=unit*float(spans[i])
		UI.position(b,x,bottom,bw,keys_h)
		x+=bw+6.
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("060708") if _dark else Color("0c1013"))
	if _aperture.size.x<1.:return
	if not _dark:
		var r:=_aperture.grow(8.)
		Stock.paint(self,r,Stock.WOOD if _film else Stock.STEEL)
		Stock.bevel(self,r,Color(_tint,.41),Color.BLACK)
		Stock.bevel(self,r.grow(-5.),Color.BLACK,Color(_tint,.33),2.)
		draw_rect(_aperture,Color.BLACK)
	else:
		draw_rect(_aperture,Color("020202"))
	if _failed:
		var at:=Vector2(_aperture.position.x,_aperture.get_center().y)
		draw_string(UI.NUMBER,at,"NO SIGNAL",HORIZONTAL_ALIGNMENT_CENTER,_aperture.size.x,18,UI.FOOT)


func _measure() -> void:
	if index<0 or order.is_empty():return
	var w:=_rail.size.x
	var count:=maxf(1.,order.size())
	var gap:=minf(3.,w/count*.17)
	var stride:=(w+gap)/count
	for i in order.size():
		var c:=Color("384148") if i>=index else Color(_tint,.58)
		var x:=stride*i
		_rail.draw_rect(Rect2(x,1,stride-gap,3),c)
		if i==index:
			var portion:=1. if _finished else clampf(bench.at/maxf(bench.length,.001),0.,1.)
			_rail.draw_rect(Rect2(x,0,maxf(2.,(stride-gap)*portion),5),_tint)


func _input(e: InputEvent) -> void:
	if _closing or not UI.topmost(self):return
	if e.is_action_pressed("ui_cancel"):
		if _dark:_lights()
		else:dismiss()
	elif e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and not e.alt_pressed:
		match e.keycode:
			KEY_SPACE:_toggle()
			KEY_BRACKETLEFT:_skip(-1)
			KEY_BRACKETRIGHT:_skip(1)
			KEY_H:_lights()
			KEY_M:
				if not _failed:bench.toggle_mute()
			KEY_C:_captions()
			KEY_F:_examine()
			KEY_COMMA:bench.step_frame(-1)
			KEY_PERIOD:bench.step_frame(1)
			_:return
	else:return
	get_viewport().set_input_as_handled()


func dismiss() -> void:
	if _closing:return
	_closing=true
	bench.clear()
	hide()
	if is_instance_valid(_prior) and _prior.is_visible_in_tree():_prior.grab_focus()
	closed.emit()
	queue_free()
