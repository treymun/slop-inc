extends Control
## Tactile transport shared by the archive monitor and inspection table.
const UI := preload("res://src/ui/TapeUI.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
const Ruler := preload("res://src/ui/TapeRuler.gd")
signal mark_requested
signal replay_requested
signal inspect_requested
signal source_requested

var compact := false
var bench: Bench
var scale_bar: Ruler
var keys := {}
var _clock: Label
var _extent: Label
var _frame: Label
var _accent := UI.GOLD
var _layout_code := ""


func bind(player: Bench, small := false) -> void:
	bench = player
	compact = small
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clock = UI.label(self,"",15 if small else 17,UI.NUMBER)
	_extent = UI.label(self,"",13,UI.NUMBER,UI.SUB)
	_frame = UI.label(self,"",12 if small else 14,UI.NUMBER,UI.SUB)
	_frame.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	scale_bar = Ruler.new()
	scale_bar.bench = player
	add_child(scale_bar)
	_key("back", "Previous frame    ,", player.step_frame.bind(-1))
	if not small:
		_key("rewind", "Back one second    J", player.jump.bind(-1.))
	_key("play", "Pause or resume    Space", player.toggle_play)
	if not small:
		_key("forward", "Forward one second    L", player.jump.bind(1.))
	_key("next", "Next frame    .", player.step_frame.bind(1))
	_key("loop", "Repeat recording    R", player.toggle_loop)
	_key("sound", "Mute or restore local audio    M", player.toggle_mute)
	if small:
		_key("open", "Open the inspection table    F", inspect_requested.emit)
	else:
		_key("pin", "Mark this frame    B", mark_requested.emit)
		_key("replay", "Replay from the selected mark    P", replay_requested.emit)
	player.changed.connect(refresh)
	player.ticked.connect(_tick)
	resized.connect(_fit)
	refresh()


func _key(id: String, hint: String, action: Callable) -> void:
	var b := _Key.new()
	b.name = id.capitalize()
	b.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	b.symbol = id
	b.tooltip_text = hint
	b.clip_text = true
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.focus_mode = Control.FOCUS_ALL
	b.pressed.connect(action)
	add_child(b)
	keys[id]=b
	UI.style(b)


func _fit() -> void:
	if _clock == null or size.x<50:
		return
	var clock_w := 80.0 if compact else 102.0
	var y := 23.0
	UI.position(_clock,4.,0.,clock_w,22.)
	UI.position(_extent,clock_w+3.,0.,111.,22.)
	UI.position(_frame,clock_w+100.,0.,size.x-clock_w-104.,22.)
	var h := 34.0 if compact else 40.0
	UI.position(scale_bar,0.,y,size.x,size.y-h-y-5.)
	var gap := 4 if compact else 6
	var remain := size.x-float(gap*(keys.size()-1))
	var x := 0.0
	var widths: Array = [0.77,1.18,0.77,1.,1.10,1.30] if compact else [.88,.9,1.14,.9,.88,1.,1.06,1.06,1.08]
	var units := 0.0
	for width in widths:
		units += float(width)
	var i := 0
	for id in keys:
		var w := remain*float(widths[i])/units
		UI.position(keys[id],x,size.y-h,w,h)
		x+=w+gap
		i+=1


func set_marks(data: Array) -> void:
	scale_bar.marks = data
	scale_bar.queue_redraw()


func _tick(_at: float) -> void:
	var fps := bench.rate
	_clock.text = UI.stamp(bench.at,fps)
	_extent.text = "/ " + UI.stamp(bench.length,fps)
	var k := bench.frame_index()+1
	var frames := maxi(1,roundi(bench.duration()*fps))
	_frame.text = ("F %03d  /  %d FPS" % [k,int(fps)]) if compact else ("FRAME %03d OF %03d    /    %d FPS" % [k,frames,int(fps)])
	scale_bar.queue_redraw()


func refresh() -> void:
	if not is_inside_tree() or bench.sources.is_empty():
		return
	_accent = UI.accent(bench.sources[bench.active].medium)
	_clock.add_theme_color_override("font_color",_accent)
	scale_bar.tint = _accent
	_tick(bench.at)
	var key := "%s,%s,%s,%s,%s" % [_accent,bench.ended,bench.paused,bench.muted,bench.looped]
	if _layout_code == key:
		return
	_layout_code = key
	var labels := {
		"back":"Frame", "rewind":"1 s", "play":"Restart" if bench.ended else ("Play" if bench.paused else "Pause"),
		"next":"Frame", "forward":"1 s", "loop":"Loop on" if bench.looped else "Loop",
		"sound":"Muted" if bench.muted else "Sound", "open":"Inspect", "pin":"Mark", "replay":"Replay"
	}
	for id in keys:
		var b: _Key = keys[id]
		b.caption = labels[id]
		b.film = bool(bench.sources[bench.active].film)
		b.symbol = ("play" if bench.paused else "pause") if id == "play" else ("muted" if id == "sound" and bench.muted else id)
		b.lit = id == "play" or (id == "loop" and bench.looped) or (id == "sound" and bench.muted)
		b.accessibility_name = b.tooltip_text.get_slice("    ",0) + ", " + b.caption
		UI.style(b,b.lit,_accent)
		b.queue_redraw()


func focus_list() -> Array:
	return [scale_bar] + keys.values()


func shortcut(event: InputEvent) -> bool:
	if bench == null or bench.sources.is_empty():
		return false
	if event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_LEFT_SHOULDER: bench.step_frame(-1)
			JOY_BUTTON_RIGHT_SHOULDER: bench.step_frame(1)
			JOY_BUTTON_X:
				if compact: inspect_requested.emit()
				else: source_requested.emit()
			JOY_BUTTON_Y:
				if compact: return false
				mark_requested.emit()
			JOY_BUTTON_START: bench.toggle_play()
			_: return false
		return true
	if not event is InputEventKey or not event.pressed or event.alt_pressed or event.ctrl_pressed or event.meta_pressed:
		return false
	if event.echo and not event.keycode in [KEY_COMMA,KEY_PERIOD,KEY_LEFT,KEY_RIGHT,KEY_J,KEY_L]:
		return false
	match event.keycode:
		KEY_SPACE, KEY_K: bench.toggle_play()
		KEY_M: bench.toggle_mute()
		KEY_R: bench.toggle_loop()
		KEY_J: bench.jump(-1.)
		KEY_L: bench.jump(1.)
		KEY_HOME: bench.seek(bench.start)
		KEY_END: bench.seek(bench.last())
		KEY_COMMA: bench.step_frame(-1)
		KEY_PERIOD: bench.step_frame(1)
		KEY_LEFT, KEY_RIGHT:
			if compact and not scale_bar.has_focus():
				return false
			var side := -1 if event.keycode == KEY_LEFT else 1
			if scale_bar.has_focus() or event.shift_pressed: bench.step_frame(side)
			else: bench.jump(float(side))
		KEY_B:
			if compact: return false
			mark_requested.emit()
		KEY_P:
			if compact: return false
			replay_requested.emit()
		KEY_X:
			if compact: return false
			source_requested.emit()
		KEY_F:
			if not compact: return false
			inspect_requested.emit()
		_:
			return false
	return true


class _Key extends Button:
	var symbol := ""
	var caption := ""
	var lit := false
	var film := false

	func _draw() -> void:
		var font:Font = UI.STOCK if film else UI.BODY
		var point := 14 if size.y >= 38 or film else 13
		var colour := Finish.cap(self,film,lit,is_pressed(),is_hovered(),has_focus(),disabled)
		var caption_w := font.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,point).x
		var words := caption_w+35.0 <= size.x
		var base := Vector2(roundf(size.x*.5),roundf(size.y*.5)-1.0)
		if is_pressed(): base.y += 1.0
		if words:
			base.x = roundf((size.x-caption_w-7.)*.5)
			draw_string(font,base+Vector2(14,5),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,point,colour)
		draw_set_transform(base)
		if symbol in ["back","next","play","forward","rewind"]:
			var d := -1 if symbol in ["back","rewind"] else 1
			if symbol in ["next","back"]:
				draw_line(Vector2(d*6,-7),Vector2(d*6,7),colour,2)
			if symbol in ["forward","rewind"]:
				for x in [-7,0]:
					draw_colored_polygon(PackedVector2Array([Vector2(d*x,-6),Vector2(d*x,6),Vector2(d*(x+7),0)]),colour)
			else:
				draw_colored_polygon(PackedVector2Array([Vector2(-5*d,-7),Vector2(-5*d,7),Vector2(4*d,0)]),colour)
		elif symbol=="pause":
			for x in [-6,2]: draw_rect(Rect2(x,-6,4,12),colour)
		elif symbol in ["loop","replay"]:
			draw_arc(Vector2.ZERO,6.,-1.7,3.85,24,colour,1.8,true)
			draw_colored_polygon(PackedVector2Array([Vector2(-5,-6),Vector2(1,-10),Vector2(1,-2)]),colour)
		elif symbol in ["sound","muted"]:
			draw_colored_polygon(PackedVector2Array([Vector2(-8,-3),Vector2(-5,-3),Vector2(0,-7),Vector2(0,7),Vector2(-5,3),Vector2(-8,3)]),colour)
			if symbol=="muted":
				for d in [-1,1]: draw_line(Vector2(3,3*d),Vector2(8,-3*d),colour,1.7,true)
			else:
				for radius in [6,10]: draw_arc(Vector2(-3,0),radius,-.69,.69,12,colour,1.5,true)
		elif symbol=="pin":
			draw_colored_polygon(PackedVector2Array([Vector2(-5,-7),Vector2(5,-7),Vector2(5,7),Vector2(0,3),Vector2(-5,7)]),colour)
		elif symbol=="open":
			for dx in [-1,1]:
				for dy in [-1,1]:
					draw_line(Vector2(3*dx,6*dy),Vector2(7*dx,6*dy),colour,2)
					draw_line(Vector2(6*dx,6*dy),Vector2(6*dx,2*dy),colour,2)
		draw_set_transform(Vector2.ZERO)

