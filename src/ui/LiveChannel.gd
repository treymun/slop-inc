extends Control

## Plays an edit of the open world's reports. This local clock controls only the
## programme, so reading the bulletin desk can keep the simulation paused.
signal closed

const Rundown := preload("res://src/ui/LiveRundown.gd")
const SetDesign := preload("res://src/ui/ChannelStage.gd")
const CANVAS := Vector2(1600, 900)

var _stage := SetDesign.new()
var _presenter := preload("res://src/audio/NewsPresenter.gd").new()
var _monitor := Picture.new()
var _spare: Picture
const Library := preload("res://src/broadcast/StudioLibrary.gd")
const Clock := preload("res://src/sim/StationClock.gd")
var _still := preload("res://src/broadcast/FieldFeed.gd").new()
var _studio := preload("res://src/broadcast/StudioFeed.gd").new()
var _sheet := preload("res://src/broadcast/ChannelGuide.gd").new()
var _library: Library
var _release_library := false
var _st: SimState
var _guide: Dictionary = {}
var _sheet_hold := false
var _voice_at := .0
var _latency := .0
var _large := false
var _last_view := ""
var _scheduled := false
var _window := Control.new()
var _strip := NewsTicker.new()
var _overlay := Control.new()
var _buttons: Dictionary = {}
var _lineup: Array = []
var _index := 0
var _cue := 0
var _duration := 0.0
var _elapsed := 0.0
var _cue_time := 0.0
var _tail_hold := 0.0
var _paused := false
var _ended := false
var _auto := true
var _cc := true
var _previous_focus: Control


## The monitor supplies era-specific film, date stamps and the player's audio
## mix. Crop its plastic case and use the broadcaster's own titles instead.
class Picture extends TapeMonitor:
	func fit_frame(width: float) -> void:
		aperture_only = true
		size = Vector2(width, width*.75)
		position = Vector2.ZERO
		_sticker.hide()

	func freeze(on: bool) -> void:
		set_transport_paused(on)

	func start(item: Dictionary) -> void:
		stamp = item.stamp
		_slate.on_air = true
		premiere = not item.interrupt and not item.returning
		show_tape(item.tape, item.title)


func _ready() -> void:
	hide()
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter = MOUSE_FILTER_STOP
	z_index = 120
	_stage.size = CANVAS
	add_child(_stage)
	add_child(_presenter)
	_window.clip_contents = true
	_monitor.with_score = false
	_overlay.size = CANVAS
	_overlay.draw.connect(_draw_overlay)
	for control in [_stage, _window, _still, _strip, _overlay]:
		control.mouse_filter = MOUSE_FILTER_IGNORE
	_stage.add_child(_studio)
	_stage.add_child(_window)
	_window.add_child(_still)
	_window.add_child(_monitor)
	_stage.add_child(_strip)
	_stage.add_child(_overlay)
	_button("prev",32,165,_previous,"Previous story   [Left]")
	_button("play",208,210,_toggle_play,"Pause or play   [Space]")
	_button("next",429,160,_next,"Next story   [Right]")
	_button("cc",611,198,_toggle_cc,"Toggle speaker captions   [C]")
	_button("auto",820,197,_toggle_auto,"Automatically advance after each story   [A]")
	_button("size",1028,221,_magnify,"Enlarge the picture   [F]")
	_button("back",1355,213,dismiss,"Return to the bulletin desk   [Escape]")
	_button("guide",1412,156,_toggle_guide,"Programme guide   [G]")
	_buttons.guide.position.y = 16
	_buttons.guide.size.y = 47
	_buttons.prev.text = "PREVIOUS"
	_buttons.back.text = "BACK   [ESC]"
	_buttons.guide.text = "GUIDE   [G]"
	_stage.add_child(_sheet)
	_sheet.cancelled.connect(_toggle_guide)
	_sheet.tuned.connect(_tune)
	resized.connect(_fit)
	_fit()


func _button(id: String, x: float, width: float, callback: Callable, hint: String) -> void:
	var b := Button.new()
	_buttons[id] = b
	b.position = Vector2(x, 827)
	b.size = Vector2(width, 54)
	b.tooltip_text = hint
	b.clip_text = true
	b.pressed.connect(callback)
	_stage.add_child(b)


func _fit() -> void:
	var ratio := minf(size.x / CANVAS.x, size.y / CANVAS.y)
	_stage.scale = Vector2.ONE * ratio
	_stage.position = (size - CANVAS * ratio) * 0.5
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("090e18"))


func open_channel(st: SimState, first: Dictionary = {}, library: Library = null) -> void:
	if not visible:
		_previous_focus=get_viewport().gui_get_focus_owner()
	_st = st
	_latency = AudioServer.get_output_latency()
	_large = false
	_stage.framing(false)
	_library = library if library else Library.new()
	_release_library = library == null
	_library.warm(st.era_id)
	_stage.setup(st.era_id,_buttons)
	_sheet.close()
	_buttons.guide.show()
	_studio.build(st.era_id,_library)
	_still.material=_studio.lens
	if st.era_id=="e2019":
		_strip.position=Vector2(208,770)
		_strip.size=Vector2(893,35)
		_strip.mode="e2019"
		_strip.font=preload("res://src/ui/Print.gd").font("strong",st.era_id)
		_strip.font_size=20
		_strip.accent=Color("d22a45")
		_strip.color=Color.WHITE
	show()
	_fit()
	AudioManager.duck_for_dialog(self)
	var lead := GameState.library.full_report(st,first) if not first.is_empty() else {}
	_tune(-1,lead)


func _tune(tick:int, selected:Dictionary={}) -> void:
	if _sheet.visible:_leave_sheet()
	var programme := Rundown.programme(_st,selected,tick)
	_guide=programme.guide
	if not _guide.closed:
		AudioManager.transport("start" if _stage.era=="e1919" else "knob" if _stage.era=="e2019" else "switch")
	_lineup=programme.segments
	_scheduled=selected.is_empty()
	_index=-1
	_show_story(0)
	_buttons.play.grab_focus()


func _jump(delta:int) -> void:
	var next_tick := clampi(_guide.tick+delta,0,Clock.cutoff(_st))
	if next_tick!=_guide.tick or not _scheduled:_tune(next_tick)


func _toggle_guide() -> void:
	if _sheet.visible:
		_leave_sheet()
		_pause(_sheet_hold)
		if _buttons.guide.visible: _buttons.guide.grab_focus()
		else: _buttons.play.grab_focus()
		return
	_sheet_hold=_paused
	_pause(true)
	for b in _buttons.values():b.focus_mode=Control.FOCUS_NONE
	_sheet.show_day(_st,_guide)


func _leave_sheet() -> void:
	_sheet.close()
	for b in _buttons.values():b.focus_mode=Control.FOCUS_ALL


func _magnify() -> void:
	_large=not _large
	_buttons.guide.visible=not _large
	_stage.framing(_large)
	_fit_picture()
	_shoot(true)
	_refresh()


func _fit_picture() -> void:
	_window.position=_stage.screen.position
	_window.size=_stage.screen.size
	_still.size=_window.size
	_studio.position=_stage.host_rect.position
	_studio.size=_stage.host_rect.size
	if _stage.tape:
		_monitor.fit_frame(_window.size.x)
		if _spare:_spare.fit_frame(_window.size.x)
	_strip.visible=_stage.era=="e2019" and not _large
	_strip.set_process(_strip.visible and not _paused)


func dismiss() -> void:
	if not visible: return
	if _sheet.visible:_leave_sheet()
	set_process(false)
	AudioManager.receiver(false)
	if not _guide.get("closed",false):AudioManager.transport("stop" if _stage.era=="e1919" else "cut")
	_presenter.clear()
	_monitor.hide_tape(true)
	if _spare != null:_spare.hide_tape(true)
	_strip.set_process(false)
	_still.shut()
	_studio.shut()
	if _library and _release_library:_library.clear()
	_library=null
	_st=null
	hide()
	if is_instance_valid(_previous_focus) and _previous_focus.is_visible_in_tree():
		_previous_focus.grab_focus()
	closed.emit()


func _exit_tree() -> void:
	if visible:AudioManager.receiver(false)
	if _library and _release_library:_library.clear()


## Hold the original reel during a flash. The second deck only decodes while
## the first is paused, then hands the picture back on the exact held frame.
func _picture_for(index: int) -> void:
	var item: Dictionary = _lineup[index]
	var advancing := index > 0 and index == _index + 1
	if advancing and item.interrupt and _monitor.visible:
		if _spare == null:
			_spare = Picture.new()
			_spare.with_score = false
			_window.add_child(_spare)
		_spare.fit_frame(_window.size.x)
		_monitor.freeze(true)
		_monitor.hide()
		var first := _monitor
		_monitor = _spare
		_spare = first
	elif advancing and item.returning and _spare != null and _spare._showing:
		_monitor.hide_tape(true)
		var second := _monitor
		_monitor = _spare
		_spare = second
		_still.hide()
		_monitor.show()
		return
	elif _spare != null:
		_spare.hide_tape(true)
	_monitor.hide_tape(true)
	_still.visible = item.tape == ""
	if item.tape!="":
		_monitor.allow_discovery = TapeMonitor.can_collect(_st)
		_monitor.start(item)


func _show_story(index: int) -> void:
	var item: Dictionary = _lineup[index]
	_stage.present(item,index,_lineup,_guide)
	_fit_picture()
	if item.tape=="" and item.region_id!="":
		_still.set_report(_stage.era,item)
	else:
		_still.shut()
	_picture_for(index)
	_index=index
	_studio.display(item,_guide,index)
	_voice_at=.0
	_cue = 0
	_elapsed = 0.0
	_cue_time = 0.0
	_tail_hold = 0.0
	_ended = false
	_duration = _presenter.time_item(_stage.era, item)
	if _stage.era=="e2019":
		_strip.set_headline(_headlines())
	if item.urgent and not item.archive and (_index == 0 or item.interrupt):
		AudioManager.play_sfx("news_paper" if _stage.era == "e1919" else "news_sting")
	_pause(false)
	_presenter.enter(_stage.era, item)
	if _monitor.visible and not item.get("cut", false):
		# A short bulletin can accompany a longer eyewitness recording.
		# Let the tape reach its last beat, including a held return after
		# breaking news. Keep this timing local to the current playthrough.
		var cut: float = float(_monitor._scan.get("duration", 0.0)) - _monitor._t
		_tail_hold = maxf(0.0, cut + _monitor._slate_left - _duration)
		_duration += _tail_hold
	_shoot(true)
	_refresh()


func _shoot(force:=false) -> void:
	var item: Dictionary = _lineup[_index]
	var card: Dictionary = item.cues[_cue]
	var editorial := str(card.role)
	var location := editorial in ["caption","notice","answer","choice","effect","context"]
	var on_site := location and _still.available and not _stage.tape
	_window.visible = _stage.tape or on_site
	_studio.visible=not on_site and (not _stage.tape or not _large)
	var speaker := str(card.get("speaker",""))
	var take := str(card.get("voice_group",""))
	var active := _presenter.current!="" and _presenter.current==take
	var reading: bool = speaker=="" or speaker!=item.host
	var time := maxf(.0,_elapsed-_voice_at)
	if active and _presenter.playing and not _presenter.stream_paused:
		time = maxf(.0,_presenter.get_playback_position()+AudioServer.get_time_since_last_mix()-_latency)
	if on_site:
		_studio.project(_elapsed)
		_still.expose(_elapsed)
	else:
		_studio.expose(_elapsed,take if not reading else "",time,reading,force)
	_stage.cue(card,_still.city if on_site else "",active)


func _headlines() -> String:
	var lines := PackedStringArray()
	# Keep the crawl on the edition's clock, so a future flash can't spoil itself.
	for i in range(_index, -1, -1):
		var segment: Dictionary = _lineup[i]
		if segment.returning or segment.day > _lineup[_index].day:
			continue
		lines.append("%s    /    %s" % [segment.stamp, segment.title.to_upper()])
		if lines.size() >= 6:
			break
	if lines.size() == 1:
		var detail := str(_lineup[_index].body).replace("\n", " ")
		if not detail.is_empty() and detail != _lineup[_index].title:
			lines.append(detail)
	return "      •      ".join(lines)


func _pause(on: bool) -> void:
	_paused = on
	var quality:=_stage._signal if _index>=0 else 1.
	AudioManager.receiver(true,not on and not _guide.get("closed",false),_stage.era=="e1919",quality)
	_presenter.stream_paused = on
	# In Godot a paused stream reports playing=false. Suspend its completion
	# check with it, or it would discard the held line on the next frame.
	_presenter.set_process(not on and _presenter.playing)
	_monitor.freeze(on)
	_strip.set_process(_strip.visible and not on)
	set_process(not on)
	_refresh()


func _previous() -> void:
	_show_story(maxi(0, _index - 1))


func _next() -> void:
	_show_story((_index + 1) % _lineup.size())


func _toggle_play() -> void:
	if _ended:
		_next()
	else:
		_pause(not _paused)


func _toggle_cc() -> void:
	_cc = not _cc
	_refresh()


func _toggle_auto() -> void:
	_auto = not _auto
	if _auto and _ended and _index < _lineup.size() - 1:
		_next()
	else:
		_refresh()


func _refresh() -> void:
	var last := _index == _lineup.size() - 1
	_buttons.size.text = "REDUCE   [F]" if _large else "ENLARGE   [F]"
	_buttons.prev.disabled = _index == 0
	_buttons.play.text = ("PLAY" if _paused else "PAUSE") + "   [SPACE]"
	if _ended:
		_buttons.play.text = "REPLAY" if last else "CONTINUE"
	_buttons.next.text = "RESTART" if last else "SKIP"
	_buttons.cc.text = "CC   %s   [C]" % ("ON" if _cc else "OFF")
	_buttons.auto.text = "AUTO   %s   [A]" % ("ON" if _auto else "OFF")
	_stage.update_clock(_elapsed, _duration, _paused, _ended)
	_overlay.queue_redraw()


func _process(delta: float) -> void:
	if _paused or not visible:
		return
	var item: Dictionary = _lineup[_index]
	_elapsed = minf(_elapsed + delta, _duration)
	_cue_time += delta
	while true:
		var length := float(item.cues[_cue].duration)
		if _cue + 1 == item.cues.size():
			length += _tail_hold
		if _cue_time < length:
			break
		_cue_time -= length
		if _cue + 1 == item.cues.size():
			if _auto and _index < _lineup.size() - 1:
				_next()
			else:
				_ended = true
				_pause(true)
			return
		_cue += 1
		if item.cues[_cue].get("part",0)==0: _voice_at=_elapsed-_cue_time
		_presenter.enter(_stage.era, item, _cue)
	_shoot()
	_stage.update_clock(_elapsed, _duration, false, false)
	_overlay.queue_redraw()


func _draw_overlay() -> void:
	if _lineup.is_empty():
		return
	var item: Dictionary = _lineup[_index]
	_stage.paint_overlay(_overlay, _elapsed, _duration, item.cues[_cue].text if _presenter.show_line(item.cues[_cue], _cc) else "")


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if _sheet.visible:
		if event is InputEventKey and event.pressed and not event.echo:
			match event.keycode:
				KEY_G, KEY_ESCAPE, KEY_B: _toggle_guide()
				KEY_PAGEUP: _sheet._step(-1)
				KEY_PAGEDOWN: _sheet._step(1)
				KEY_BRACKETLEFT: _jump(-1)
				KEY_BRACKETRIGHT: _jump(1)
				KEY_HOME, KEY_0: _tune(-1)
				KEY_A, KEY_C, KEY_F: pass
				_: return
		elif event is InputEventJoypadButton and event.pressed:
			match event.button_index:
				JOY_BUTTON_B, JOY_BUTTON_BACK: _toggle_guide()
				JOY_BUTTON_LEFT_SHOULDER: _sheet._step(-1)
				JOY_BUTTON_RIGHT_SHOULDER: _sheet._step(1)
				_: return
		else: return
		get_viewport().set_input_as_handled()
		return
	if event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_B: dismiss()
			JOY_BUTTON_BACK: _toggle_guide()
			JOY_BUTTON_RIGHT_STICK: _magnify()
			JOY_BUTTON_START: _toggle_play()
			JOY_BUTTON_LEFT_SHOULDER: _previous()
			JOY_BUTTON_RIGHT_SHOULDER: _next()
			JOY_BUTTON_X: _toggle_cc()
			JOY_BUTTON_Y: _toggle_auto()
			_: return
		get_viewport().set_input_as_handled()
		return
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	match event.keycode:
		KEY_ESCAPE, KEY_B: dismiss()
		KEY_SPACE: _toggle_play()
		KEY_LEFT: _previous()
		KEY_RIGHT: _next()
		KEY_G: _toggle_guide()
		KEY_F: _magnify()
		KEY_BRACKETLEFT: _jump(-1)
		KEY_BRACKETRIGHT: _jump(1)
		KEY_HOME, KEY_0: _tune(-1)
		KEY_C: _toggle_cc()
		KEY_A: _toggle_auto()
		_: return
	get_viewport().set_input_as_handled()
