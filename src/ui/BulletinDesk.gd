extends Control

## The ticker opens the actual story. News and tape playback have different
## lifetimes, so join them on their original day, not the day the player clicks.
signal focus_region(region_id: String)
var _channel: Control
var _watch: Button
var _state: SimState
var _all: Array = []
var _rows: Array = []
var _current := 0
var _only_clips := false
var _title: Label
var _meta: Label
var _text: Label
var _location: Button
var _byline: Label
var _clips: Button
var _page: Label
var _prev: Button
var _next: Button
var _monitor: TapeMonitor
var _frame: PanelContainer
var _article: HBoxContainer
var _scroll: ScrollContainer
var _accent: Color

func _ready() -> void:
	hide()
	z_index = 90
	add_to_group("kb_nav_root")
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	_accent = EraStyle.accent().lightened(.18)
	var backdrop := ThemeFactory.make_frosted_backdrop(Color(0.08,0.10,0.16,0.42), .7)
	add_child(backdrop)
	_frame = PanelContainer.new()
	_frame.add_theme_stylebox_override("panel",ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 24, 20))
	ThemeFactory.decorate_panel(_frame)
	add_child(_frame)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation",14)
	_frame.add_child(v)
	var head := HBoxContainer.new()
	v.add_child(head)
	var names := {"e1919":"WIRE SERVICE   /   NIGHT EDITION", "e2019":"SNN   /   SPECIAL REPORT", "modern":"SNN   /   LIVE DESK"}
	_label(head,names.get(EraStyle.era_id(),"BULLETINS"),ThemeFactory.font_caps(),18,_accent)
	_watch = _button(head, "WATCH REEL" if EraStyle.is_1919() else "WATCH NEWS", _watch_news)
	_watch.tooltip_text = "Play the evening edition with stories from this campaign.   [W]"
	ThemeFactory.style_accent_button(_watch,_accent,14)
	_clips = _button(head, "FOOTAGE", _toggle_clips)
	_button(head, "CLOSE  [ESC]", dismiss)
	v.add_child(ThemeFactory.make_divider(false))
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(_scroll)
	_article = HBoxContainer.new()
	_article.size_flags_horizontal = SIZE_EXPAND_FILL
	_article.size_flags_vertical = SIZE_EXPAND_FILL
	_article.add_theme_constant_override("separation",26)
	_scroll.add_child(_article)
	_monitor = TapeMonitor.new()
	_monitor.premiere = true
	_monitor.size_flags_vertical = SIZE_SHRINK_CENTER
	_article.add_child(_monitor)
	var body := VBoxContainer.new()
	body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.size_flags_horizontal = SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation",11)
	_article.add_child(body)
	_meta = _label(body,"",ThemeFactory.font_mono(),13,_accent)
	_title = _label(body,"",ThemeFactory.font_display_bold(),32,ThemeFactory.COL_BONE,true)
	_text = _label(body,"",ThemeFactory.font_body(),19,ThemeFactory.COL_BONE,true)
	_byline = _label(body,"",ThemeFactory.font_caps(),14,ThemeFactory.COL_TEXT_MUTED,true)
	_location = _button(body,"SHOW ON MAP",_focus)
	_location.size_flags_horizontal = SIZE_SHRINK_BEGIN
	v.add_child(ThemeFactory.make_divider(false))
	var foot := HBoxContainer.new()
	v.add_child(foot)
	_prev = _button(foot,"EARLIER",func(): _select(_current-1))
	_page = _label(foot,"",ThemeFactory.font_mono(),13,ThemeFactory.COL_BONE)
	_page.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_next = _button(foot,"LATER",func(): _select(_current+1))
	resized.connect(_layout)

func _layout() -> void:
	if not is_node_ready() or not visible: return
	var s := Vector2(minf(1080,size.x-40), minf(655,size.y-40))
	_frame.size = s
	_frame.position = (size-s)*.5
	var w := clampf(minf(s.x*.49,(s.y-223.)/.75),204,475)
	_monitor.custom_minimum_size = Vector2(w, TapeMonitor.height_for(w))
	_title.add_theme_font_size_override("font_size",25 if s.x < 840 else 32)
	_text.add_theme_font_size_override("font_size",16 if s.y < 510 else 19)

func _button(parent: Control, label: String, handler: Callable) -> Button:
	var b := Button.new()
	b.text = label
	b.custom_minimum_size = Vector2(104,38)
	b.pressed.connect(handler)
	ThemeFactory.style_ghost_button(b,14)
	parent.add_child(b)
	return b

func _label(parent: Control, value: String, font: Font, pts: int, ink: Color, wrap: bool=false) -> Label:
	var l := Label.new()
	l.text = value
	l.add_theme_font_override("font",font)
	l.add_theme_font_size_override("font_size",pts)
	l.add_theme_color_override("font_color",ink)
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l

func _id(event: Dictionary) -> String:
	return "%d|%s|%s|%s|%s" % [int(event.get("tick",int(event.get("day",0))*6)),event.get("title",""),event.get("region_id",""),event.get("text",""),event.get("id","")]

func open_report(state: SimState, selected: Dictionary = {}) -> void:
	_state = state
	selected = GameState.library.full_report(state,selected)
	var entries := {}
	# The library merges the rolling feed, permanent reports, story and footage in tick order.
	for entry in GameState.library.reports_for(state):
		entries[_id(entry)] = entry
	if not selected.is_empty(): entries[_id(selected)] = selected
	for clip in state.flavor.get("footage",{}).values():
		entries[_id(clip)] = clip
	_all = entries.values()
	if _all.is_empty(): return
	_only_clips = false
	_clips.visible = not state.flavor.get("footage",{}).is_empty()
	show()
	_layout()
	_filter(selected)
	ThemeFactory.pop_in(_frame,.18)
	AudioManager.play_sfx("desk_open")

func _watch_news() -> void:
	if _rows.is_empty(): return
	_monitor.hide_tape(true)
	if _channel == null:
		_channel = preload("res://src/ui/LiveChannel.gd").new()
		add_child(_channel)
		_channel.closed.connect(_desk_return)
	_frame.hide()
	_channel.open_channel(_state,_rows[_current])

func _desk_return() -> void:
	if not visible: return
	_frame.show()
	_layout()
	_select(_current)
	_watch.grab_focus()

func _toggle_clips() -> void:
	_only_clips = not _only_clips
	_filter(_rows[_current])

func _filter(target: Dictionary) -> void:
	_clips.text = "ALL REPORTS" if _only_clips else ("NEWSREELS" if EraStyle.is_1919() else "FOOTAGE")
	_rows = _all.filter(func(item): return item.has("tape") and item.tape != "") if _only_clips else _all
	var pos := _rows.size()-1
	for i in _rows.size():
		if _id(_rows[i]) == _id(target):
			pos = i
			break
	_select(pos)

func _select(index: int) -> void:
	if index < 0 or index >= _rows.size(): return
	_current = index
	var entry: Dictionary = _rows[index]
	var day := int(entry.get("day",0))
	var tag := str(entry.get("kind","news"))
	var date := NewsStyle.date_label(_state,SimData.get_shared().balance,day)
	_meta.text = "%s    /    DAY %d    /    %s" % [date,day,tag.replace("_"," ").to_upper()]
	_title.text = EraStyle.title(str(entry.get("title","NEWS"))).to_upper()
	_text.text = str(entry.get("text",entry.get("body","")))
	if not str(entry.get("choice","")).is_empty():
		_text.text += "\n\n" + str(entry.choice)
		if not str(entry.get("effect","")).is_empty(): _text.text += "   /   " + str(entry.effect)
	_text.visible = _text.text.to_upper() != _title.text
	var from := str({"e1919":"E. Hart   /   Overseas desk", "e2019":"Nina Park   /   World Report", "modern":"Jo Ellis   /   SNN Live"}.get(_state.era_id,"World service"))
	_byline.text = str(entry.get("thread","PERSONAL CORRESPONDENCE" if tag == "letter" else from)).to_upper()
	_prev.disabled = index==0
	_next.disabled = index==_rows.size()-1
	_page.text = "%d   /   %d" % [index+1,_rows.size()]
	var rid := str(entry.get("region_id",""))
	_location.visible = _state.regions.has(rid)
	if _location.visible:
		_location.text = "LOCATE   /   " + SimData.get_shared().news_name(rid).to_upper()
		_location.clip_text = true
		_location.size_flags_horizontal = SIZE_EXPAND_FILL
	_monitor.hide_tape(true)
	var tape := str(entry.get("tape",""))
	_monitor.visible = tape!="" and TapeMonitor.has_tape(tape)
	if _monitor.visible:
		_monitor.stamp = str(entry.get("stamp",""))
		_monitor.show_tape(tape,_title.text)
	_scroll.scroll_vertical = 0

func _focus() -> void:
	var rid := str(_rows[_current].get("region_id",""))
	dismiss()
	focus_region.emit(rid)

func dismiss() -> void:
	_monitor.hide_tape(true)
	hide()
	AudioManager.play_sfx("ui_close")

func _input(ev: InputEvent) -> void:
	if _channel != null and _channel.visible: return
	if not visible or not ev is InputEventKey or not ev.pressed or ev.echo: return
	if ev.keycode==GameState.map_code("B"):
		dismiss()
		get_viewport().set_input_as_handled()
		return
	match ev.keycode:
		KEY_ESCAPE: dismiss()
		KEY_W: _watch_news()
		KEY_LEFT: _select(_current-1)
		KEY_RIGHT: _select(_current+1)
		_: return
	get_viewport().set_input_as_handled()
