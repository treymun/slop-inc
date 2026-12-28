extends ColorRect
## One keyboard and pointer boundary for destructive resets, display
## recovery and key capture. Declining a display change is always safe.
signal answered(keep:bool)
signal offered(letter:String)
const P:=preload("res://src/ui/Print.gd")
var _box:PanelContainer
var _head:Label
var body:Label
var _time:Label
var _yes:Button
var _no:Button
var _prior:WeakRef
var _counter:=0.
var capture:=false


func _ready() -> void:
	color=Color(.002,.006,.007,.835)
	mouse_filter=MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	var center:=CenterContainer.new()
	add_child(center)
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_box=P.panel(center,P.color("stock"),30,26)
	_box.custom_minimum_size.x=568
	var col:=P.col(_box,16)
	_head=P.text(col,"","head",25,P.color("type"),"",true)
	body=P.text(col,"","body",18,P.color("type"),"",true)
	_time=P.text(col,"","number",16,P.CALLOUT,"",true)
	P.rule(col,P.color("line"))
	var row:=P.row(col,9)
	P.gap(row)
	_no=P.button(row,"Cancel",_answer.bind(false),"quiet","",17)
	_yes=P.button(row,"Keep",_answer.bind(true),"main","",17)
	set_process(false)
	hide()


func ask(title:String,copy:String,go:String,back:String="Cancel",seconds:=0.) -> void:
	capture=go.is_empty()
	if not visible:
		var focus:=get_viewport().gui_get_focus_owner()
		_prior=weakref(focus) if focus else null
	_head.text=title
	body.text=copy
	_counter=seconds
	_yes.text=go
	_yes.visible=not capture
	_no.text=back
	_time.text=""
	_time.visible=seconds>0. or capture
	show()
	if seconds>0.:
		_process(0.)
		_yes.grab_focus()
	else:_no.grab_focus()
	set_process(seconds>0.)


func _process(delta:float) -> void:
	_counter-=delta
	_time.text="Reverting in %d s"%maxi(0,ceili(_counter))
	if _counter<=0.:_answer(false)


func note(copy:String) -> void:
	_time.show()
	_time.text=copy


func _answer(yes:bool) -> void:
	if not visible:return
	set_process(false)
	hide()
	capture=false
	var origin:Control=_prior.get_ref() as Control if _prior else null
	if origin and origin.is_visible_in_tree() and origin.focus_mode!=FOCUS_NONE:origin.grab_focus()
	_prior=null
	answered.emit(yes)


func _input(event:InputEvent) -> void:
	if not is_visible_in_tree():return
	if event.is_action_pressed("ui_cancel"):
		_answer(false)
		get_viewport().set_input_as_handled()
		return
	if not event is InputEventKey or not event.pressed:return
	if capture:
		get_viewport().set_input_as_handled()
		if event.echo:return
		if event.alt_pressed or event.ctrl_pressed or event.shift_pressed or event.meta_pressed:
			note("Use a single letter without modifiers.")
		elif event.keycode>=KEY_A and event.keycode<=KEY_Z:
			offered.emit(String.chr(event.keycode))
		else:note("Choose a letter A to Z or press Esc.")
	elif event.is_command_or_control_pressed() or event.alt_pressed:
		get_viewport().set_input_as_handled()

