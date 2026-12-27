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
var _still := TextureRect.new()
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
		size = Vector2(width + 2.0 * PAD, height_for(width + 2.0 * PAD))
		position = -_screen_rect().position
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
	_still.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_still.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_monitor.with_score = false
	_overlay.size = CANVAS
	_overlay.draw.connect(_draw_overlay)
	for control in [_stage, _window, _still, _strip, _overlay]:
		control.mouse_filter = MOUSE_FILTER_IGNORE
	_stage.add_child(_window)
	_window.add_child(_still)
	_window.add_child(_monitor)
	_stage.add_child(_strip)
	_stage.add_child(_overlay)
	_button("prev", 40, 185, _previous, "Previous story   [Left]")
	_button("play", 237, 210, _toggle_play, "Pause or play   [Space]")
	_button("next", 459, 176, _next, "Skip to the next story   [Right]")
	_button("cc", 680, 205, _toggle_cc, "Toggle speaker captions   [C]")
	_button("auto", 897, 206, _toggle_auto, "Automatically advance after each story   [A]")
	_button("back", 1330, 230, dismiss, "Return to the bulletin desk   [Escape]")
	_buttons.prev.text = "PREVIOUS"
	_buttons.back.text = "BACK   [ESC]"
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


func open_channel(st: SimState, first: Dictionary = {}) -> void:
	if not visible:
		_previous_focus = get_viewport().gui_get_focus_owner()
	_lineup = Rundown.build(st, GameState.library.reports_for(st), GameState.library.full_report(st, first))
	_stage.setup(st.era_id, _buttons)
	_window.position = _stage.screen.position
	_window.size = _stage.screen.size
	_still.size = _window.size
	_monitor.fit_frame(_window.size.x)
	_strip.visible = st.era_id == "e2019"
	if _strip.visible:
		_strip.position = Vector2(237, 742)
		_strip.size = Vector2(1310, 48)
		_strip.mode = "e2019"
		_strip.font = ThemeFactory.font_body_semi()
		_strip.font_size = 26
		_strip.accent = Color("d22a45")
		_strip.color = Color.WHITE
	show()
	_fit()
	AudioManager.duck_for_dialog(self)
	_show_story(0)
	_buttons.play.grab_focus()


func dismiss() -> void:
	if not visible:
		return
	set_process(false)
	_presenter.stop()
	_monitor.hide_tape(true)
	if _spare != null:
		_spare.hide_tape(true)
	_strip.set_process(false)
	hide()
	if is_instance_valid(_previous_focus) and _previous_focus.is_visible_in_tree():
		_previous_focus.grab_focus()
	closed.emit()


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
	if _still.visible:
		_still.texture = _illustration(item)
	else:
		_monitor.start(item)


func _show_story(index: int) -> void:
	_picture_for(index)
	_index = index
	var item: Dictionary = _lineup[index]
	_cue = 0
	_elapsed = 0.0
	_cue_time = 0.0
	_tail_hold = 0.0
	_duration = 0.0
	_ended = false
	for cue in item.cues:
		_duration += float(cue.duration)
	_stage.present(item, _index, _lineup)
	if _strip.visible:
		_strip.set_headline(_headlines())
	if item.urgent and not item.archive and (_index == 0 or item.interrupt):
		AudioManager.play_sfx("news_paper" if _stage.era == "e1919" else "news_sting")
	_pause(false)
	_presenter.start(_stage.era, item)
	if _presenter.playing:
		# Keep a spoken line on screen until the actor has finished reading it.
		var lead: Dictionary = item.cues[0]
		var length := maxf(lead.duration, _presenter.stream.get_length() + 0.12)
		_duration += length - lead.duration
		lead.duration = length
	if _monitor.visible and not item.get("cut", false):
		# A short bulletin can accompany a longer eyewitness recording.
		# Let the tape reach its last beat, including a held return after
		# breaking news. Keep this timing local to the current playthrough.
		var cut: float = float(_monitor._scan.get("duration", 0.0)) - _monitor._t
		_tail_hold = maxf(0.0, cut + _monitor._slate_left - _duration)
		_duration += _tail_hold
	_refresh()


func _illustration(item: Dictionary) -> Texture2D:
	var sd := SimData.get_shared()
	var path := ""
	if sd.region_by_id.has(item.region_id):
		path = sd.portrait_path(item.region_id)
	if path == "":
		var photo := ""
		match item.kind:
			"research": photo = "lab"
			"recovery": photo = "cure"
			"collapse": photo = "chaos"
		if photo != "":
			path = "res://assets/news/photo_%s%s.png" % [photo, "_1919" if _stage.era == "e1919" else ""]
		else:
			path = sd.atlas_path("res://assets/map/world_base.png")
	return load(path) as Texture2D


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
	_stage.update_clock(_elapsed, _duration, false, false)
	_overlay.queue_redraw()


func _draw_overlay() -> void:
	if _lineup.is_empty():
		return
	var item: Dictionary = _lineup[_index]
	_stage.paint_overlay(_overlay, _elapsed, _duration, item.cues[_cue].text if _cc else "")


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_B: dismiss()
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
		KEY_C: _toggle_cc()
		KEY_A: _toggle_auto()
		_: return
	get_viewport().set_input_as_handled()
