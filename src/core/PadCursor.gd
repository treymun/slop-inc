extends CanvasLayer
## A local pointing device for handhelds. Never warp the Windows cursor or
## feed fake OS input to other applications. The d-pad returns to focus
## navigation. A deliberately high threshold rejects idle analogue drift.
const DEAD:=.28
const START:=.48
const FONT:=preload("res://src/ui/Print.gd")
var surface:Control
var cursor:=Vector2.ZERO
var active:=false
var _held:=0
var _owner:=-1
var _axis:=Vector2.ZERO
var _ready_for_input:=true
var _injecting:=false
var _repeat:=0
var _wait:=0.
var _hint_time:=0.
var _ring:=0.


func _ready() -> void:
	layer=106
	surface=Control.new()
	surface.name="GamepadPointer"
	surface.mouse_filter=Control.MOUSE_FILTER_IGNORE
	surface.focus_mode=Control.FOCUS_NONE
	surface.hide()
	add_child(surface)
	surface.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	surface.draw.connect(_draw)
	surface.resized.connect(_anchor)
	get_tree().scene_changed.connect(_scene_changed)
	Input.joy_connection_changed.connect(_device)
	set_process(false)
	_anchor()


func _anchor() -> void:
	if not active:cursor=surface.size*.5
	else:cursor=cursor.min(surface.size-Vector2.ONE).max(Vector2.ONE)
	surface.queue_redraw()


func _scene_changed() -> void:
	_sleep(true)
	# Receive pointer buttons before native shortcuts in the new page.
	get_parent().move_child(self,-1)


func _notification(what:int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
		_ready_for_input=false
		_sleep(true)
	elif what==NOTIFICATION_APPLICATION_FOCUS_IN:
		_ready_for_input=true


func _device(device:int,connected:bool) -> void:
	if not connected and device==_owner:_sleep(true)


func _wake(device:int) -> void:
	active=true
	_owner=device
	_hint_time=3.65
	surface.show()
	set_process(true)
	_motion(Vector2.ZERO)


func _sleep(cancel:=false) -> void:
	if not active:return
	active=false
	if _held!=0:
		var prior:=cursor
		if cancel:cursor=Vector2(-3200,-3200)
		_click(_held,false)
		cursor=prior
	_owner=-1
	_axis=Vector2.ZERO
	_repeat=0
	surface.hide()
	set_process(false)


func _send(event:InputEvent) -> void:
	if not is_inside_tree():return
	_injecting=true
	get_viewport().push_input(event,true)
	_injecting=false


func _motion(delta:Vector2) -> void:
	var motion:=InputEventMouseMotion.new()
	motion.position=cursor
	motion.global_position=cursor
	motion.relative=delta
	motion.button_mask=_mask()
	_send(motion)


func _mask() -> int:
	if _held==MOUSE_BUTTON_LEFT:return MOUSE_BUTTON_MASK_LEFT
	if _held==MOUSE_BUTTON_RIGHT:return MOUSE_BUTTON_MASK_RIGHT
	return 0


func _click(which:int,down:bool) -> void:
	var button:=InputEventMouseButton.new()
	button.position=cursor
	button.global_position=cursor
	button.pressed=down
	button.button_index=which
	if which in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT]:
		_held=which if down else 0
		_ring=.15 if down else 0.
		# A button press maps to a single press. Deliberately reserve
		# double-click (which can buy a trait) for a physical mouse.
	button.button_mask=_mask()
	_send(button)
	surface.queue_redraw()


func _wheel() -> void:
	if _repeat==0:return
	var which:=_repeat
	_click(which,true)
	_click(which,false)


func _input(e:InputEvent) -> void:
	if _injecting or not _ready_for_input:return
	if active and (e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length()>1.5)):
		_sleep(true)
		return
	if not GameState.settings.get("pad_cursor",true) or GameState._fading or get_tree().paused:
		_sleep(true)
		return
	if (active and e.device!=_owner) or not (e is InputEventJoypadMotion or e is InputEventJoypadButton):return
	if e is InputEventJoypadMotion:
		if e.axis==JOY_AXIS_RIGHT_X:_axis.x=e.axis_value
		elif e.axis==JOY_AXIS_RIGHT_Y:_axis.y=e.axis_value
		else:return
		if not active and _axis.length()>=START:_wake(e.device)
		if active:get_viewport().set_input_as_handled()
		return
	if not active:return
	var i:int=e.button_index
	match i:
		JOY_BUTTON_A,JOY_BUTTON_X:
			var which:=MOUSE_BUTTON_LEFT if i==JOY_BUTTON_A else MOUSE_BUTTON_RIGHT
			if (e.pressed and _held==0) or (not e.pressed and _held==which):
				_click(which,e.pressed)
		JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER:
			var which:=MOUSE_BUTTON_WHEEL_DOWN if i==JOY_BUTTON_LEFT_SHOULDER else MOUSE_BUTTON_WHEEL_UP
			if e.pressed:
				_repeat=which
				_wait=.36
				_wheel()
			elif _repeat==which:_repeat=0
		JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_DPAD_RIGHT,JOY_BUTTON_BACK,JOY_BUTTON_B,JOY_BUTTON_START:
			if e.pressed:_sleep(true)
			if i!=JOY_BUTTON_BACK:return
		_:return
	get_viewport().set_input_as_handled()


func _process(delta:float) -> void:
	if not GameState.settings.get("pad_cursor",true) or GameState._fading:
		_sleep(true)
		return
	if _hint_time>0. or _ring>0.:
		_hint_time-=delta
		_ring-=delta
		surface.queue_redraw()
	if _repeat!=0:
		_wait-=delta
		if _wait<=0.:
			_wheel()
			_wait=.109
	var amount:=clampf((_axis.length()-DEAD)/(1.-DEAD),0.,1.)
	if amount<=0.:return
	var speed:=clampf(float(GameState.settings.get("cursor_speed",1.)),.45,2.)
	var shift:=_axis.normalized()*speed*amount*amount*surface.size.y*1.08*minf(delta,.048)
	var last:=cursor
	cursor=(cursor+shift).min(surface.size-Vector2.ONE).max(Vector2.ONE)
	if last!=cursor:
		_motion(cursor-last)
		surface.queue_redraw()


func _draw() -> void:
	var p:=cursor
	var ink:=Color("f5f2de")
	var paper:=Color("09100f")
	var r:=9. if _held else 12.
	for w in [4.76,1.86]:
		var col:=paper if w>2. else ink
		surface.draw_arc(p,r,0.,TAU,48,col,w,true)
		for i in 4:
			var v:=Vector2.RIGHT.rotated(i*PI*.5)
			surface.draw_line(p+v*(r+3.),p+v*(r+8.),col,w,true)
	surface.draw_circle(p,3.,paper)
	surface.draw_circle(p,1.67,ink)
	if _hint_time<=0:return
	var words:="A  Select or drag     X  Right click     LB / RB  Scroll     View  Exit pointer"
	var f:=FONT.font("strong")
	var width:=ceilf(f.get_string_size(words,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x)+34.
	var strip:=Rect2((surface.size.x-width)*.5,20. if cursor.y>surface.size.y*.65 else surface.size.y-64.,width,42.)
	surface.draw_rect(strip,Color(paper,.97))
	surface.draw_rect(strip,Color(ink,.5),false,1.)
	surface.draw_string(f,strip.position+Vector2(17,26),words,HORIZONTAL_ALIGNMENT_LEFT,-1,15,ink)

