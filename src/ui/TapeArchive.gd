class_name TapeArchive
extends Control

## The tape archive (main menu): every found-footage tape (1997) and trench film (1919) in one gallery, the
## trait tapes first, then the plague and news event tapes (ev_*) and the real events of each era (hi_*). A tape counts as found once it has played in a campaign
## (TapeMonitor.mark_seen: a trait's tape in the evolution screen, an event's on the map or in the end broadcast);
## the rest show as unlabelled static. Click a found one to play it large. Thumbnails: assets/tape_thumbs (make_thumbs.py).

signal closed

const THUMB_DIR := "res://assets/tape_thumbs/"

var _film: bool = false
var _list: VBoxContainer          # section headings and their grids (trait tapes, event tapes)
var _grids: Array = []
var _cols: int = 5
var _count: Label
var _player: TapeMonitor
var _player_box: Control
var _tabs: Array = []
var _header_buttons: Array[Control] = []
var _margin_x: float = 70.0
var _scroller: ScrollContainer
var _idle: PanelContainer
var _guide: Label
var _controls: HBoxContainer
var _previous: Button
var _stop: Button
var _next: Button
var _filter: Button
var _found: Array[String] = []
var _tiles := {}
var _now := ""
var _found_only := false
var _restore: Control

const TILE_W: float = 168.0
const GRID_GAP: float = 14.0
const BODY_GAP: float = 26.0
const PLAYER_MAX: float = 520.0
const PLAYER_MIN: float = 340.0


func _ready() -> void:
	_restore = get_viewport().gui_get_focus_owner()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(ThemeFactory.make_frosted_backdrop(Color(0.42, 0.06, 0.09, 0.10), 0.80))
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]:
		m.add_theme_constant_override("margin_" + side, int(_margin_x))
	m.add_theme_constant_override("margin_top", 44)
	m.add_theme_constant_override("margin_bottom", 40)
	add_child(m)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	m.add_child(v)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 18)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 2)
	var t := Label.new()
	t.text = "TAPE ARCHIVE"
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 34)
	tv.add_child(t)
	_count = Label.new()
	_count.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_count.add_theme_font_override("font", ThemeFactory.font_mono())
	_count.add_theme_font_size_override("font_size", 12)
	_count.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_count)
	hdr.add_child(tv)
	var tabs_h := HBoxContainer.new()
	tabs_h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for k in [[false, "CAMCORDER TAPES"], [true, "1919 FILMS"]]:
		var b := Button.new()
		b.text = str(k[1])
		b.custom_minimum_size = Vector2(130, 32)
		var f: bool = k[0]
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			if _film == f:
				return
			_film = f
			_rebuild())
		tabs_h.add_child(b)
		_tabs.append(b)
		_header_buttons.append(b)
	hdr.add_child(tabs_h)
	if GameState.career.get("story_endings", {}).has("night_shift/badge"):
		var sealed := Button.new()
		sealed.text = "2055  /  SEALED REEL"
		sealed.tooltip_text = "Mara Weiss   /   Berlin   /   March 2055"
		sealed.custom_minimum_size = Vector2(154, 34)
		sealed.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ThemeFactory.style_accent_button(sealed, ThemeFactory.COL_AMBER, 12)
		sealed.pressed.connect(func():
			_eject()
			preload("res://src/ui/StoryDirector.gd").show_reel(self))
		hdr.add_child(sealed)
		_header_buttons.append(sealed)
	var bx := Button.new()
	bx.text = "CLOSE"
	bx.custom_minimum_size = Vector2(96, 34)
	bx.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(bx, 12)
	bx.pressed.connect(close)
	hdr.add_child(bx)
	_header_buttons.append(bx)
	v.add_child(hdr)

	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 26)
	v.add_child(body)
	var sc := ScrollContainer.new()
	_scroller = sc
	sc.follow_focus = true
	sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(sc)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 10)
	sc.add_child(_list)
	# the player: a large monitor on the right
	_player_box = Control.new()
	_player_box.custom_minimum_size = Vector2(PLAYER_MAX, 0)
	body.add_child(_player_box)
	_idle = PanelContainer.new()
	_idle.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, Color(ThemeFactory.COL_BONE, 0.2), 2, 1, 24, 20))
	_player_box.add_child(_idle)
	_guide = Label.new()
	_guide.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_guide.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_guide.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_guide.add_theme_font_override("font", ThemeFactory.font_body_semi())
	_guide.add_theme_font_size_override("font_size", 17)
	_guide.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_idle.add_child(_guide)
	_player = TapeMonitor.new()
	_player.premiere = true
	_player_box.add_child(_player)
	_controls = HBoxContainer.new()
	_controls.add_theme_constant_override("separation", 6)
	_player_box.add_child(_controls)
	_previous = _control("PREV", _step.bind(-1))
	_stop = _control("PLAY", _toggle_play)
	_next = _control("NEXT", _step.bind(1))
	_filter = _control("FOUND ONLY", _toggle_filter)
	_player_box.resized.connect(_place_player)
	resized.connect(_fit_width)
	_rebuild()
	_fit_width()
	_tabs[0].grab_focus()


func _control(caption: String, fn: Callable) -> Button:
	var b := Button.new()
	b.text = caption
	ThemeFactory.style_ghost_button(b, 11)
	b.custom_minimum_size.y = 36
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(fn)
	_controls.add_child(b)
	return b


## Five columns and a 520 px player need about 1580 px; a small window or a large Interface Size has less. Drop
## columns first (the grid scrolls), keeping the player at least PLAYER_MIN wide, then give the player what is left.
func _fit_width() -> void:
	if _list == null or _player_box == null:
		return
	var avail: float = size.x - _margin_x * 2.0
	if avail <= 0.0:
		return
	var scroll_w: float = 12.0
	var cols: int = clampi(int(floor((avail - BODY_GAP - PLAYER_MIN - scroll_w + GRID_GAP) / (TILE_W + GRID_GAP))), 1, 5)
	var grid_w: float = float(cols) * TILE_W + float(cols - 1) * GRID_GAP + scroll_w
	var player_w: float = clampf(avail - BODY_GAP - grid_w, 240.0, PLAYER_MAX)
	if _cols != cols:
		_cols = cols
		for g in _grids:
			(g as GridContainer).columns = cols
	if not is_equal_approx(_player_box.custom_minimum_size.x, player_w):
		_player_box.custom_minimum_size.x = player_w


func _place_player() -> void:
	var width := _player_box.size.x
	var w := minf(width, maxf(180.0, (_player_box.size.y - TapeMonitor.height_for(0.0) - 66.0) / 0.75))
	_player.size = Vector2(w, TapeMonitor.height_for(w))
	_player.position = Vector2((width - w) * 0.5, 12)
	_idle.size = _player.size
	_idle.position = _player.position
	_controls.size = Vector2(width, 36)
	_controls.position = Vector2(0, _player.position.y + _player.size.y + 12)


func close() -> void:
	AudioManager.play_sfx("ui_close")
	_player.hide_tape(true)
	closed.emit()
	if is_instance_valid(_restore) and _restore.is_visible_in_tree():
		_restore.grab_focus()
	queue_free()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_page_down") or event.is_action_pressed("ui_page_up"):
		var page := int(_scroller.size.y * 0.85)
		_scroller.scroll_vertical += page if event.is_action_pressed("ui_page_down") else -page
		get_viewport().set_input_as_handled()


func _toggle_filter() -> void:
	AudioManager.play_sfx("ui_click")
	_found_only = not _found_only
	_rebuild(true)


func _toggle_play() -> void:
	if _now == "":
		_step(1)
	else:
		_eject()


func _eject() -> void:
	_player.hide_tape(true)
	_idle.show()
	if _tiles.has(_now):
		_tiles[_now].caption.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	_now = ""
	_stop.text = "PLAY"


func _step(direction: int) -> void:
	if _found.is_empty():
		return
	var i := _found.find(_now)
	if i < 0:
		i = -1 if direction > 0 else 0
	_play(_found[posmod(i + direction, _found.size())])


func _play(id: String) -> void:
	if not _tiles.has(id):
		return
	AudioManager.play_sfx("ui_click")
	if _tiles.has(_now):
		_tiles[_now].caption.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	_now = id
	_tiles[id].caption.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	_idle.hide()
	_stop.text = "STOP"
	_scroller.ensure_control_visible(_tiles[id].tile)
	_player.show_tape(id, _tiles[id].title, 1 if _film else 0)


func _rebuild(keep_playing := false) -> void:
	if not keep_playing:
		_eject()
	_tiles.clear()
	_found.clear()
	_scroller.scroll_vertical = 0
	for i in range(_tabs.size()):
		ThemeFactory.style_choice(_tabs[i], (i == 1) == _film, ThemeFactory.COL_BONE, 11)
	for ch in _list.get_children():
		_list.remove_child(ch)
		ch.queue_free()
	_grids.clear()
	var idx: Dictionary = TapeMonitor.index_entries(_film)
	var seen: Dictionary = GameState.career.get("tapes_seen", {})
	var ids: Array = idx.keys()
	var prefix := "film:" if _film else "tape:"
	if not ids.any(func(id): return seen.has(prefix + str(id))):
		_found_only = false
	ids.sort_custom(func(a, b): return int(idx[a].get("no", 0)) < int(idx[b].get("no", 0)))
	var found: int = 0
	var sections: Array = [["TRAITS", ids.filter(func(i): return not (str(i).begins_with("ev_") or str(i).begins_with("hi_")))],
		["EVENTS", ids.filter(func(i): return str(i).begins_with("ev_"))],
		["HISTORY", ids.filter(func(i): return str(i).begins_with("hi_"))]]
	for sec in sections:
		var sec_ids: Array = sec[1]
		if sec_ids.is_empty():
			continue
		var sec_found: int = 0
		var g := GridContainer.new()
		g.columns = _cols
		g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_theme_constant_override("h_separation", 14)
		g.add_theme_constant_override("v_separation", 16)
		for id in sec_ids:
			var got: bool = seen.has(prefix + str(id))
			if got:
				sec_found += 1
				_found.append(str(id))
			elif _found_only:
				continue
			g.add_child(_tile(str(id), idx[id], got))
		found += sec_found
		if g.get_child_count() == 0:
			g.free()
			continue
		var h := Label.new()
		h.text = "%s  ·  %d OF %d" % [str(sec[0]), sec_found, sec_ids.size()]
		h.add_theme_font_override("font", ThemeFactory.font_mono())
		h.add_theme_font_size_override("font_size", 11)
		h.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		if not _grids.is_empty():
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(0, 8)
			_list.add_child(gap)
		_list.add_child(h)
		_list.add_child(g)
		_grids.append(g)
	_count.text = "%d OF %d FOUND    /    %s" % [found, ids.size(), "RECOVERED ONLY" if _found_only else "FULL CATALOGUE"]
	_guide.text = "Choose a recovered %s or press Play to start with the first." % ("film" if _film else "tape")
	if found == 0:
		_guide.text = ("No 1919 films yet.\n\nStart Homeward Bound" if _film else "No tapes yet.\n\nStart Night Shift") + " or open Evolve and preview a trait. Watch for new footage when news breaks."
	_previous.disabled = found < 2
	_next.disabled = found < 2
	_stop.disabled = found == 0
	_filter.disabled = found == 0
	_filter.text = "SHOW ALL" if _found_only else "FOUND ONLY"
	# Reach the playback controls without first tabbing through every film.
	var order: Array[Control] = _header_buttons.duplicate()
	for button in [_previous, _stop, _next, _filter]:
		if not button.disabled:
			order.append(button)
	for id in _found:
		order.append(_tiles[id].button)
	for i in range(order.size()):
		var link := order[i]
		link.focus_next = link.get_path_to(order[(i + 1) % order.size()])
		link.focus_previous = link.get_path_to(order[i - 1])
	if _tiles.has(_now):
		_tiles[_now].caption.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		_scroller.ensure_control_visible.call_deferred(_tiles[_now].tile)


func _tile(id: String, info: Dictionary, got: bool) -> Control:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	var b := TextureButton.new()
	b.custom_minimum_size = Vector2(168, 126)
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_COVERED
	var path: String = THUMB_DIR + ("film/" if _film else "vhs/") + id + ".jpg"
	# Symptom tapes carry no label of their own: use the trait's name ("Internal Haemorrhaging", not "internal haem")
	var trait_name: String = str((SimData.get_shared().upgrade_by_id.get(id, {}) as Dictionary).get("name", id.trim_prefix("sy_").replace("_", " ")))
	var name_s: String = str(info.get("label", trait_name))
	if got:
		b.texture_normal = load(path) if ResourceLoader.exists(path) else _static_tex()
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		b.tooltip_text = name_s
		b.pressed.connect(_play.bind(id))
		b.mouse_entered.connect(func(): b.modulate = Color(1.12, 1.12, 1.12))
		b.mouse_exited.connect(func(): b.modulate = Color.WHITE)
	else:
		b.texture_normal = _static_tex()
		b.disabled = true
		b.focus_mode = Control.FOCUS_NONE
	v.add_child(b)
	var l := Label.new()
	var no: int = int(info.get("no", 0))
	l.text = ("%s %02d  ·  %s" % ["REEL" if _film else "TAPE", no, name_s.to_upper()]) if got else ("%s %02d  ·  NOT FOUND" % ["REEL" if _film else "TAPE", no])
	# Long names ("TOTAL ORGAN FAILURE") take a second line rather than an ellipsis
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.max_lines_visible = 2
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.custom_minimum_size = Vector2(168, 0)
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 10)
	l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT if got else Color(ThemeFactory.COL_TEXT_MUTED, 0.7))
	v.add_child(l)
	if got:
		_tiles[id] = {"tile": v, "title": name_s, "caption": l, "button": b}
	return v


static var _static: Texture2D = null


func _static_tex() -> Texture2D:
	if _static == null:
		var img := Image.create(80, 60, false, Image.FORMAT_RGB8)
		var r := RandomNumberGenerator.new()
		r.seed = 97
		for y in range(60):
			var band: float = 0.08 if r.randf() < 0.15 else 0.0
			for x in range(80):
				var g: float = r.randf() * 0.22 + band
				img.set_pixel(x, y, Color(g, g, g * 1.05))
		_static = ImageTexture.create_from_image(img)
	return _static
