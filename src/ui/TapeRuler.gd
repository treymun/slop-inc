extends Control
## A real exposure scale. Ticks subdivide seconds into the native number of
## frames. The notches reflect recorded marks, never a simulated waveform.
const UI := preload("res://src/ui/TapeUI.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
var bench: Bench
var tint := UI.GOLD
var marks: Array = []
var dragging := false
var _hover := -1.0
var _last_seek := -1.0
var _pending := -1.0
# Seeking on release always applies the exact last pointer position.


func _ready() -> void:
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tooltip_text = "Drag to hold a frame. Use Left and Right to step, or Home and End to move to either end."
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)
	mouse_exited.connect(func(): _hover = -1.0; queue_redraw())
	set_process(false)


func _seek_x(x: float) -> float:
	var q := clampf((x-9.0)/maxf(1.0,size.x-18.0),0.0,1.0)
	return bench.to_time(roundi((bench.last()-bench.start)*q*bench.rate))


func _process(_dt: float) -> void:
	# Coalesce pointer motion. Theora must decode from a keyframe for each
	# seek, so issue at most one seek per redraw while scrubbing.
	if _pending >= 0.0 and _pending != _last_seek:
		bench.seek(_pending)
		_last_seek = _pending
	_pending = -1.0
	set_process(false)


func _gui_input(e: InputEvent) -> void:
	if bench == null or bench.sources.is_empty():
		return
	if e is InputEventMouseMotion:
		_hover = _seek_x(e.position.x)
		if dragging:
			_pending = _hover
			set_process(true)
		queue_redraw()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		dragging = e.pressed
		grab_focus()
		_pending = -1.0
		_last_seek = _seek_x(e.position.x)
		bench.seek(_last_seek)
		accept_event()
	elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
		bench.step_frame(1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
		accept_event()
	elif e.is_action_pressed("ui_left",true) or e.is_action_pressed("ui_right",true):
		bench.step_frame(1 if e.is_action_pressed("ui_right",true) else -1)
		accept_event()
	elif e.is_action_pressed("ui_accept"):
		bench.toggle_play()
		accept_event()


func cancel_scrub() -> void:
	_pending = -1.0
	_last_seek = -1.0
	_hover = -1.0
	dragging = false
	set_process(false)


func _draw() -> void:
	if bench == null or bench.duration() <= 0.0 or size.x < 30.0:
		return
	var left := 9.0
	var y := size.y-13.0
	var span := maxf(.001,bench.last()-bench.start)
	var width := size.x-18.0
	var x := roundf(left+clampf((bench.at-bench.start)/span,0.,1.)*width)
	draw_rect(Rect2(0,0,size.x,size.y),UI.GLASS)
	if has_focus():
		draw_rect(Rect2(Vector2.ZERO,size),UI.BONE,false,1.0)
	var per_sec := width/span
	var stride := 1 if per_sec/bench.rate >= 3.5 else (3 if per_sec > 60.0 else int(bench.rate/2.0))
	var fps := roundi(bench.rate)
	for tick in range(0,roundi(span*bench.rate)+1,stride):
		var px := roundf(left+float(tick)/bench.rate*per_sec)
		var major := tick % fps == 0
		var tick_h := 9.0 if major else 4.0
		draw_line(Vector2(px,y-tick_h),Vector2(px,y),Color(UI.SUB,.80 if major else .40),1.0)
		if major and px+22.0 < size.x and size.y >= 38 and per_sec >= 28:
			draw_string(UI.NUMBER,Vector2(px,y-11),str(tick/fps),HORIZONTAL_ALIGNMENT_LEFT,-1,11,UI.SUB)
	draw_rect(Rect2(left,y,width,4),UI.LINE)
	draw_rect(Rect2(left,y,x-left,4),tint)
	for entry in marks:
		var q := (float(entry.get("at",0))-bench.start)/span
		if q<0 or q>1:
			continue
		var p := Vector2(roundf(left+width*q),y)
		draw_colored_polygon(PackedVector2Array([p+Vector2(-5,-10),p+Vector2(5,-10),p+Vector2(0,-3)]),UI.BONE)
	if _hover >= 0.0:
		var px := left+width*(_hover-bench.start)/span
		draw_line(Vector2(px,3),Vector2(px,size.y-2.0),Color(UI.BONE,.73),1.0)
		var col := UI.BONE
		var dx := clampf(px-40.,1.,size.x-82.0)
		draw_rect(Rect2(dx,1,80,17),col)
		draw_string(UI.NUMBER,Vector2(dx+7,14),UI.stamp(_hover,bench.rate),HORIZONTAL_ALIGNMENT_LEFT,-1,12,UI.GLASS)
	draw_rect(Rect2(x-1,y-11,3,20),UI.BONE)
	draw_rect(Rect2(x-5,y+4,11,5),tint)

