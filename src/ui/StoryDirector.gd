extends Control

## The saved model drives each frame. The director only pauses the map, presents a
## choice and records the player's action, without advancing the simulation clock.
signal changed
signal closed
signal focus_region(region_id: String)

const Story = preload("res://src/sim/StoryCampaign.gd")
const Reader := preload("res://src/ui/CaseReader.gd")
var _presented := 0
var _reader: Control
var _table: Control
var _engine: SimEngine
var _player: TapeMonitor
var _panel: PanelContainer
var _box: VBoxContainer
var _scroll: ScrollContainer
var _mode := ""
var _node: Dictionary = {}
var _accent := Color.WHITE
var _reel_index := 0
var _last_focus: Control
var _checkpoint_ok := true
var _first: Button
var _handling := false
var _buttons: Array[Button] = []
var _layout_queued := false
var _requested := false


func _ready() -> void:
	hide()
	add_to_group("kb_nav_root")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	z_index = 100
	add_child(ThemeFactory.make_frosted_backdrop(Color(0.06, 0.08, 0.13, 0.12), 0.83))
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_panel = PanelContainer.new()
	center.add_child(_panel)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_panel.add_child(_scroll)
	_box = VBoxContainer.new()
	_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_box.add_theme_constant_override("separation", 14)
	_scroll.add_child(_box)
	resized.connect(_resize)


func configure(engine: SimEngine) -> void:
	_engine = engine
	if _engine == null or _engine.state == null or _engine.state.is_tutorial:
		return
	if not _engine.state.has_live_story():
		return
	var map = get_parent().get("map_view")
	if map != null and map.has_signal("region_selected"):
		map.region_selected.connect(_inspect)


func _available() -> bool:
	if _engine == null or _engine.state == null or _engine.state.is_tutorial:
		return false
	if not _engine.state.has_live_story():
		return false
	var story: Variant = _engine.state.flavor.get("story")
	return story is Dictionary and story.get("history") is Array and story.get("pending") is Dictionary


func _inspect(rid: String) -> void:
	if not visible and _available() and Story.investigate(_engine, rid):
		changed.emit()


func poll() -> void:
	if visible or not _available() or _engine.state.status != "ongoing":
		return
	var node: Dictionary = Story.pending(_engine.state)
	if node.is_empty() or Story.observing(_engine.state):
		return
	if Story.Cases.File.active(_engine.state):
		if int(node.event_id) != _presented:
			_open_case(node)
		return
	_show_node(node)


func _open_case(node: Dictionary) -> void:
	var event := int(node.get("event_id", 0))
	if event != 0 and event != _presented and not Story.observing(_engine.state):
		_presented = event
		_checkpoint_ok = true
		if node.kind == "ending":
			_catalogue()
		else:
			var point := GameState.checkpoint(_engine.state, "Before " + str(node.title))
			_checkpoint_ok = bool(point.get("ok", false))
	_mode = "case"
	_last_focus = get_viewport().gui_get_focus_owner()
	_panel.get_parent().hide()
	var reader := Reader.new()
	_reader = reader
	add_child(reader)
	reader.changed.connect(changed.emit)
	reader.located.connect(focus_region.emit)
	reader.closed.connect(_case_closed)
	show()
	reader.start(_engine, _checkpoint_ok)
	AudioManager.duck_for_dialog(self)


func _case_closed() -> void:
	if is_instance_valid(_reader):
		_reader.hide()
		_reader.queue_free()
	_reader = null
	hide()
	_panel.get_parent().show()
	_mode = ""
	if is_instance_valid(_last_focus) and _last_focus.is_visible_in_tree():
		_last_focus.grab_focus()
	var next: Dictionary = Story.pending(_engine.state)
	if not next.is_empty() and int(next.get("event_id", 0)) != _presented and not Story.observing(_engine.state):
		_open_case(next)
		return
	closed.emit()


func _show_node(node: Dictionary) -> void:
	_requested = false
	_mode = str(node["kind"])
	_node = node
	if _mode != "ending":
		var result: Dictionary = GameState.checkpoint(_engine.state, "Before " + str(node["title"]))
		_checkpoint_ok = bool(result.get("ok", false))
	else:
		_catalogue()
	_render()
	if AudioManager.has_method("duck_for_dialog"):
		AudioManager.call("duck_for_dialog", self)


func _catalogue() -> void:
	var story: Dictionary = _engine.state.flavor.story
	if story.id == "community" or not story.get("earned",true):
		return
	var records: Dictionary = GameState.career.get("story_endings", {})
	var key := str(story.id) + "/" + str(story.ending_id)
	var altered := not records.has(key)
	if story.get("edition", 0) == 8 and key == "night_shift/original":
		GameState.career["tape02"] = story.get("tape02", "key")
		altered = true
	if story.get("edition", 0) == 8 and key == "night_shift/badge":
		var cut := "Original retained."
		for receipt in story.desk_log:
			if receipt.mode == "cut":
				cut = str(receipt.reading)
		GameState.career["proof2055"] = {"cut":cut,"stamp":_engine.state.get_date_string(_engine.data.balance)}
		altered = true
	if altered:
		records[key] = str(story.ending)
		GameState.career["story_endings"] = records
		var status := GameState.save_profile()
		_checkpoint_ok = status.get("ok", false)


func _clear() -> void:
	if is_instance_valid(_player):
		_player.hide_tape(true)
		_player = null
	for child in _box.get_children():
		_box.remove_child(child)
		child.queue_free()
	_first = null
	_buttons.clear()
	_scroll.scroll_vertical = 0


func _resize() -> void:
	if visible and _mode != "case" and not _layout_queued:
		_layout_queued = true
		_reflow.call_deferred()


func _reflow() -> void:
	_layout_queued = false
	if not visible or _mode == "case" or not is_inside_tree():
		return
	var focus: int = _buttons.find(get_viewport().gui_get_focus_owner())
	var pos := _scroll.scroll_vertical
	_render()
	if focus >= 0 and focus < _buttons.size():
		_buttons[focus].grab_focus()
	_scroll.set_deferred("scroll_vertical", pos)


func _render() -> void:
	if _mode == "" or not is_inside_tree():
		return
	_clear()
	if not visible:
		_last_focus = get_viewport().gui_get_focus_owner()
		show()
	var journal := _mode == "journal"
	var is_night := _mode == "reel" or (_engine != null and str(_engine.state.flavor.get("story", {}).get("id", "")).begins_with("night_shift"))
	_accent = Color("#b9e574") if is_night else (ThemeFactory.COL_AMBER if EraStyle.is_1919() else ThemeFactory.COL_CYAN)
	var w := minf(960.0, maxf(320.0, size.x - 100.0))
	var h := minf(650.0 if journal else 510.0, maxf(220.0, size.y - 90.0))
	_scroll.custom_minimum_size = Vector2(w, h)
	_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, Color(_accent, 0.4), 2, 1, 24, 20))
	if journal:
		_build_journal()
	elif _mode == "reel":
		_build_sealed(w)
	else:
		_build_frame(w)
	if is_instance_valid(_first):
		for i in range(_buttons.size()):
			var b := _buttons[i]
			b.focus_previous = b.get_path_to(_buttons[i - 1])
			b.focus_next = b.get_path_to(_buttons[(i + 1) % _buttons.size()])
			b.focus_neighbor_top = b.focus_previous
			b.focus_neighbor_bottom = b.focus_next
			b.focus_neighbor_left = b.focus_previous
			b.focus_neighbor_right = b.focus_next
		_first.grab_focus()
		_scroll.set_deferred("scroll_vertical", 0)


func _row(parent: Control, gap: int = 12) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	parent.add_child(h)
	return h


func _column(parent: Control, gap: int = 9) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", gap)
	parent.add_child(v)
	return v


func _label(parent: Control, t: String, sz: int, color: Color, role: String = "body") -> Label:
	var l := Label.new()
	l.text = t
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color", color)
	l.add_theme_font_size_override("font_size", sz)
	var face := ThemeFactory.font_body()
	if role == "mono": face = ThemeFactory.font_mono()
	if role == "headline": face = ThemeFactory.font_display_bold()
	if role == "strong": face = ThemeFactory.font_body_semi()
	l.add_theme_font_override("font", face)
	parent.add_child(l)
	return l


func _button(parent: Control, caption: String, fn: Callable, primary := false) -> Button:
	var btn := Button.new()
	btn.text = caption
	btn.custom_minimum_size = Vector2(0, 42 if primary else 34)
	if primary:
		ThemeFactory.style_accent_button(btn, _accent, 16)
	else:
		ThemeFactory.style_ghost_button(btn, 13)
	btn.pressed.connect(fn)
	parent.add_child(btn)
	_buttons.append(btn)
	if _first == null:
		_first = btn
	return btn


func _build_frame(w: float) -> void:
	var reel := _mode == "reel"
	var s: Dictionary = {} if reel else _engine.state.flavor.story
	var title := str(s.get("title", "Sealed reel    /    2055"))
	var place := "ARCHIVE" if reel else _engine.state.get_date_string(_engine.data.balance)
	var chapter := ""
	if _mode == "decision":
		chapter = "CHOICE %02d" % (int(s.visits) + 1)
	elif _mode == "world":
		chapter = "TRANSMISSION INTERRUPTED"
		title = "World service"
	elif _mode == "ending":
		chapter = "FINAL FRAME"
	elif reel:
		chapter = "CUT %02d / 03" % (_reel_index + 1)
	var top := _row(_box)
	_label(top, title.to_upper() + "    /    " + chapter, 14, _accent, "mono")
	_label(top, place, 13, ThemeFactory.COL_BONE, "mono").horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_box.add_child(ThemeFactory.make_divider())
	var split: Control = _row(_box, 24) if w >= 720.0 else _column(_box)
	var media_w := minf(418.0, w * 0.43) if w >= 720.0 else minf(w - 32.0, 330.0)
	var left := _column(split, 10)
	left.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	left.custom_minimum_size.x = media_w
	var tape := str(_node.get("tape", ""))
	var can_play := _show_tape(left, media_w, tape)
	_label(left, str(_node.get("stamp", "")).to_upper(), 12, _accent, "mono")
	if not reel:
		var info := _engine.data.news_name(str(_node["region_id"]))
		_label(left, str(_node["thread"]) + "   /   " + info, 16, ThemeFactory.COL_TEXT, "strong")
	var right := _column(split, 10)
	_label(right, str(_node["title"]), 36, ThemeFactory.COL_BONE, "headline")
	_label(right, str(_node["text"]), 19, ThemeFactory.COL_TEXT)
	right.add_child(ThemeFactory.make_divider())
	if _mode in ["decision", "world"]:
		var choices: Array = _node["choices"]
		for i in range(choices.size()):
			var option: Dictionary = choices[i]
			var btn := _button(right, str(option["label"]).to_upper(), _pick.bind(i), true)
			btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
			btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			btn.tooltip_text = str(option["label"]) + "   ·   " + str(option["detail"])
			_label(right, str(option["detail"]), 15, ThemeFactory.COL_BONE)
		if not _checkpoint_ok:
			_label(right, "Chapter could not be saved. You can still make this choice.", 14, ThemeFactory.COL_AMBER)
	elif reel:
		_button(right, "NEXT CUT" if _reel_index < 2 else "RETURN TO ARCHIVE", _next_cut, true)
	else:
		_label(right, str(_node.get("effect", "")), 17, _accent, "strong")
		var lead: Dictionary = Story.clue(_engine.state)
		if not lead.is_empty():
			_label(right, GameState.map_hints("MAP CLUE 1 / 2    ·    FIND THE COUNTRY    ·    JOURNAL  [{J}]"), 12, ThemeFactory.COL_AMBER, "mono")
			_label(right, str(lead.clue), 16, ThemeFactory.COL_BONE)
		_button(right, "CONTINUE CAMPAIGN", _close, true)
		_button(right, "SHOW STORY ORIGIN", _locate.bind(str(_node.region_id)))
	if can_play:
		_button(left, "PLAY FOOTAGE" if not _requested else "SHOW STILL", _toggle_video)
	if not reel:
		_box.add_child(ThemeFactory.make_divider())
		var footer := GameState.map_hints("MAP PAUSED    /    JOURNAL  [{J}]")
		if _mode in ["decision", "world"]:
			footer += "    /    TAB TO SELECT    ·    ENTER TO CHOOSE"
			if _checkpoint_ok:
				footer += "    /    CHECKPOINT SAVED"
		if _mode == "ending" and s.id != "community":
			var other: Array[String] = []
			var records: Dictionary = GameState.career.get("story_endings", {})
			for key in records:
				if str(key).begins_with(str(s.id) + "/") and records[key] != s.ending:
					other.append(str(records[key]))
			footer = "EDITIONS FOUND    %d / 4" % (other.size() + 1)
			if not other.is_empty():
				footer += "    ·    ALSO SEEN    " + "    /    ".join(other).to_upper()
		_label(_box, footer, 12, ThemeFactory.COL_TEXT_MUTED, "mono")


func _toggle_video() -> void:
	_requested = not _requested
	_reflow()


func _show_tape(parent: Control, w: float, tape: String) -> bool:
	var play := bool(GameState.settings.get("event_tapes", true)) or _mode == "reel"
	var opt_in := _mode != "reel" and (bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing", false)))
	var available := TapeMonitor.has_tape(tape)
	if play and available and (_requested or not opt_in):
		_player = TapeMonitor.new()
		_player.custom_minimum_size = Vector2(w, TapeMonitor.height_for(w))
		_player.with_score = false
		parent.add_child(_player)
		_player.stamp = "MAR 14, 2055" if _mode == "reel" else _engine.state.get_date_string(_engine.data.balance)
		_player.allow_discovery = _mode != "reel" and TapeMonitor.can_collect(_engine.state)
		_player.show_tape(tape, str(_node["title"]), 0 if _mode == "reel" else -1)
	else:
		var img := TextureRect.new()
		img.custom_minimum_size = Vector2(w, w * 0.75)
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		var film := TapeMonitor.has_film(tape)
		var key := "film" if film else "vhs"
		var asset := TapeMonitor.film_for(tape) if film else TapeMonitor.tape_for(tape)
		var path := "res://assets/tape_thumbs/%s/%s.jpg" % [key, asset]
		if ResourceLoader.exists(path):
			img.texture = load(path)
			if play and available and _mode != "reel":
				TapeMonitor.file_copy(_engine.state,{"film":film,"id":asset})
		parent.add_child(img)
	return play and available and opt_in


func _pick(index: int) -> void:
	if _handling or _mode not in ["decision", "world"]:
		return
	_handling = true
	_engine.last_events.clear()
	if Story.decide(_engine, index):
		AudioManager.play_sfx("story_choice")
		changed.emit()
		var next: Dictionary = Story.pending(_engine.state)
		if next.is_empty():
			_close()
		else:
			_show_node(next)
	_handling = false


func _locate(rid: String) -> void:
	_close()
	focus_region.emit(rid)
	_inspect(rid)


func _close() -> void:
	var was_reel := _mode == "reel"
	if _mode == "ending":
		Story.acknowledge(_engine.state)
		_engine.last_events.clear()
		changed.emit()
	_mode = ""
	hide()
	_clear()
	if is_instance_valid(_last_focus) and _last_focus.is_visible_in_tree():
		_last_focus.grab_focus()
	closed.emit()
	if was_reel:
		queue_free()


func _input(event: InputEvent) -> void:
	if not visible or _mode == "case" or is_instance_valid(_table):
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if _mode not in ["decision", "world"]:
			_close()
		return
	if not (event is InputEventKey) or not event.pressed:
		return
	if event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN, KEY_HOME, KEY_END]:
		get_viewport().set_input_as_handled()
		var step := roundi(_scroll.size.y * 0.8)
		match event.keycode:
			KEY_PAGEUP: _scroll.scroll_vertical -= step
			KEY_PAGEDOWN: _scroll.scroll_vertical += step
			KEY_HOME: _scroll.scroll_vertical = 0
			KEY_END: _scroll.scroll_vertical = ceili(_scroll.get_v_scroll_bar().max_value)
		return
	if event.echo:
		return
	if event.keycode == KEY_ESCAPE or (_mode == "journal" and event.keycode == GameState.map_code("J")):
		get_viewport().set_input_as_handled()
		if _mode not in ["decision", "world"]:
			_close()


func open_journal() -> void:
	if not _available() or visible:
		return
	if Story.Cases.File.active(_engine.state):
		_open_case(Story.pending(_engine.state))
		return
	_mode = "journal"
	_render()


func _toggle_watch() -> void:
	var s: Dictionary = _engine.state.flavor.story
	s["watch"] = not bool(s["watch"])
	_engine.last_events.clear()
	changed.emit()
	_render()


func _build_journal() -> void:
	var st := _engine.state
	var s: Dictionary = st.flavor.get("story", {})
	var top := _row(_box)
	_label(top, "Journal  /  " + str(s.get("title", "Training")), 29, ThemeFactory.COL_BONE, "headline")
	_button(top, GameState.map_hints("CLOSE    [{J}]"), _close)
	_box.add_child(ThemeFactory.make_divider())
	if s.is_empty():
		_label(_box, "Open Scenarios from the main menu to play a story.", 18, ThemeFactory.COL_TEXT)
		return
	var person: Dictionary = Story.contact(st)
	var source := _row(_box)
	var details := _column(source, 3)
	_label(details, str(person.name) + "    /    " + str(person.subject), 20, ThemeFactory.COL_BONE, "strong")
	var watching := bool(s.watch)
	_label(details, "Letters appear on the news wire and here." if watching else "News wire muted. Letters still go into your journal.", 15, ThemeFactory.COL_TEXT_MUTED)
	_button(source, "UNFOLLOW" if watching else "FOLLOW", _toggle_watch)
	_button(source, "ON MAP", _locate.bind(str(person.region_id)))
	if s.next != "":
		_label(_box, "NEXT EDITION   /   DAY %d" % int(s.due), 14, _accent, "mono")
	if s.get("permanent", false):
		_label(_box, "CAMERA 04   /   BERLIN    ·    +9 WALKERS PER UPRISING", 14, _accent, "mono")
	var lead: Dictionary = Story.clue(st)
	if not lead.is_empty():
		var header := _row(_box)
		var hint := _column(header, 5)
		_label(hint, "MAP CLUE %d / 2    ·    SELECT A COUNTRY    ·    +4 DNA ON COMPLETION" % (int(s.trail_index) + 1), 13, ThemeFactory.COL_AMBER, "mono")
		_label(hint, str(lead.clue), 17, ThemeFactory.COL_BONE)
		_button(header, "REVEAL & COLLECT", _locate.bind(str(lead.region_id)))
	elif s.has("trail"):
		_label(_box, "CASE CLOSED    /    BOTH CLUES RECOVERED    ·    +4 DNA", 14, ThemeFactory.COL_EMERALD, "mono")
	for c in s.contracts:
		var n := mini(Story.progress(st, c), int(c.target))
		_label(_box, "%s    ·    %d / %d    ·    DAY %d DEADLINE    ·    +%d DNA" % [str(c.goal).to_upper(), n, int(c.target), int(c.start) + int(c.days), int(c.reward)], 14, ThemeFactory.COL_AMBER, "mono")
	var entries: Array = s.history
	if entries.is_empty():
		_label(_box, "No dispatches yet. The first letter arrives tomorrow.", 16, ThemeFactory.COL_TEXT_MUTED)
	for i in range(entries.size() - 1, -1, -1):
		var item: Dictionary = entries[i]
		_box.add_child(ThemeFactory.make_divider())
		var row := _row(_box, 20)
		var info := _column(row, 5)
		var rid := str(item.region_id)
		_label(info, "DAY %03d    /    %s    /    %s" % [int(item.day), str(item.thread).to_upper(), _engine.data.news_name(rid).to_upper()], 13, _accent, "mono")
		_label(info, str(item.title), 21, ThemeFactory.COL_BONE, "strong")
		_label(info, str(item.text), 17, ThemeFactory.COL_TEXT)
		if item.choice != "":
			_label(info, str(item.choice) + "    ·    " + str(item.effect), 16, ThemeFactory.COL_AMBER, "strong")
		elif item.kind == "ending":
			_label(info, str(item.effect), 16, ThemeFactory.COL_AMBER, "strong")
		_button(row, "ON MAP", _locate.bind(rid)).size_flags_vertical = Control.SIZE_SHRINK_CENTER


static func show_reel(parent: Control) -> void:
	if not GameState.career.get("story_endings", {}).has("night_shift/badge"):
		return
	var viewer = load("res://src/ui/StoryDirector.gd").new()
	parent.add_child(viewer)
	viewer._mode = "reel"
	viewer._play_cut()


func _play_cut() -> void:
	var receipt: Dictionary = GameState.career.get("proof2055", {})
	var outgoing := str(receipt.get("cut", "The old edition has no surviving edit sheet."))
	var cuts := [
		{"title":"Before the cameras", "stamp":"05:58", "source":"Berlin   /   Ward B",
			"text":"A runner collects the night rota from a security guard. Two lines, one number. On the back is a drawing of a folding chair and the word THURSDAY.", "note":"The brass key is on the wall. A second copy will carry it out of the room.", "at":0.60},
		{"title":"Good morning, Berlin", "stamp":"06:00", "source":"Vienna   /   Return line",
			"text":"Mara Weiss takes her seat at the news desk. The producer asks her to hide the badge. She lifts her hand instead. ‘I need her to know it’s me.’", "note":"Your outgoing copy    /    " + outgoing, "at":9.52},
		{"title":"The missing minute", "stamp":"06:06", "source":"Berlin   /   Talkback",
			"text":"There is a long pause while the presenter listens. She turns to the empty chair beside her. ‘Put the kettle on, love.’\n\nThe desk microphone picks up two knocks. The producer stops the clock.", "note":"Inside the sleeve    /    Over at the ward, a woman walks against the rewind. She’s carrying the rest of this story.", "at":8.05}
	]
	_node = cuts[_reel_index]
	_render()


func _build_sealed(w: float) -> void:
	var print_kit := preload("res://src/ui/Print.gd")
	var heading := _row(_box)
	_label(heading, "SEALED REEL    /    14 MARCH 2055", 16, print_kit.VERDIGRIS, "mono")
	_label(heading, "PROOF    %02d / 03" % (_reel_index+1), 14, print_kit.PORCELAIN, "mono").horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var dock: Control = _row(_box,18) if w >= 720 else _column(_box)
	var strip := _column(dock,10)
	var sources: Dictionary = Story.Cases.File.source("night_shift").documents
	var id := str(sources["inventory" if _reel_index == 0 else "relay"].tape)
	var still := TextureRect.new()
	still.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	still.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var path := "res://assets/tape_thumbs/vhs/%s.jpg" % id
	if ResourceLoader.exists(path):
		still.texture = load(path)
	still.custom_minimum_size = Vector2(0,minf(263,w*.33))
	strip.add_child(still)
	_label(strip, "REFERENCE IMAGE    /    15 MAY 1997",13,print_kit.VERDIGRIS,"mono")
	var can_compare := true
	for key in ["inventory", "relay"]:
		if not preload("res://src/ui/TapeBench.gd").valid({"id":sources[key].tape}):
			can_compare = false
	if can_compare:
		_button(strip,"Compare source recordings",_compare_sealed)
	var tray := print_kit.panel(dock,print_kit.PORCELAIN,18,16)
	tray.size_flags_horizontal = SIZE_EXPAND_FILL
	var sheet := _column(tray,12)
	print_kit.text(sheet,_node.stamp + "    /    " + _node.source,"number",14,print_kit.RUBY,"modern",true)
	print_kit.rule(sheet,print_kit.RUBY)
	print_kit.text(sheet,_node.title,"title",27,print_kit.INK,"modern",true)
	print_kit.text(sheet,_node.text,"body",17,print_kit.INK,"modern",true)
	print_kit.text(sheet,_node.note,"strong",15,print_kit.RUBY,"modern",true)
	_first = _button(_box, "TURN THE PAGE" if _reel_index < 2 else "RETURN TO ARCHIVE", _next_cut, true)


func _compare_sealed() -> void:
	if is_instance_valid(_table):
		return
	var records: Dictionary = Story.Cases.File.source("night_shift").documents
	var sources := []
	for id in ["inventory", "relay"]:
		var page: Dictionary = records[id]
		sources.append({"id":page.tape, "source":page.source, "title":page.title, "captions":page.captions})
	var deck := preload("res://src/ui/TapeInspector.gd").new()
	_table = deck
	add_child(deck)
	deck.closed.connect(func(): _table = null)
	deck.open_recording(sources[0], sources[1], {
		"title":"2055 proof   /   Source comparison", "paused":true, "split":true, "at":float(_node.at)
	})
func _next_cut() -> void:
	_reel_index += 1
	if _reel_index >= 3:
		_close()
	else:
		_play_cut()
