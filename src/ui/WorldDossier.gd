extends Control

## A finished campaign's reading room. Headline links leave the reader on the matching
## day in the map playback. Only the explicit branch buttons can create a playable slot.
signal closed
signal jump(day: int)
signal jump_tick(tick: int)
signal watch
signal forked(result: Dictionary)

const Challenge := preload("res://src/sim/ChallengeCode.gd")
const SECTIONS := ["Front pages", "Footage", "Branch", "Compare", "News log", "Local file"]
const P := preload("res://src/ui/Print.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Inspector := preload("res://src/ui/TapeInspector.gd")
var _district: Control
var _inspector: Control
var _inspect_button: Button
var _reel_note: Label
var _reel_date: Label
var _reel_title: Label
var _reel_jump: Button
var _resume_clip := 0.0
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const PAGE_SIZE := 12
var state: SimState
var initial_tab := 0
var _press: NewsBroadcast
var _papers: Array
var _clips := []
var _tabs := []
var _items := []
var _stack: VBoxContainer
var _scroll: ScrollContainer
var _notice: Label
var _player: TapeMonitor
var _current := -1
var _comparison: VBoxContainer
var _content: Control
var _channel: Control
var _reports := []
var _city_names := {}
var _matches := []
var _log_rows: VBoxContainer
var _pagination: Label
var _older: Button
var _newer: Button
var _page := 0
var _issue := 0
var _clip_index := 0
var _prior_focus: Control


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter = Control.MOUSE_FILTER_STOP
	_press = NewsBroadcast.new()
	_papers = _press.prepare_editions(state)
	_collect_clips()
	if state.flavor.get("archive",{}).get("press_verified",false):
		_papers = state.flavor.archive.get("papers",[])
		_press._papers = _papers
	var shadow:=P.panel(self,P.color("ground",state.era_id))
	shadow.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var margin := MarginContainer.new()
	_content = margin
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 24)
	for side in ["top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 16)
	add_child(margin)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", P.style(P.color("stock",state.era_id),18,15))
	margin.add_child(panel)
	if state.era_id=="e1919" and not ThemeFactory._high_contrast():
		panel.draw.connect(func():
			var area := Rect2(Vector2.ZERO,panel.size)
			Finish.paint(panel,area,Finish.CLOTH)
			panel.draw_rect(area,Color("251f19",.9))
			panel.draw_rect(area.grow(-4),Color("c2965a",.45),false,1))
		panel.resized.connect(panel.queue_redraw)
	var root := _column(panel, 10)
	P.rule(root,P.color("key",state.era_id),3)
	var header := _row(root, 16)
	var title := _column(header, 2)
	var meta := "CAMPAIGN ARCHIVE    /    %d    /    SEED %d    /    %d DAYS" % [state.start_year, state.initial_seed, state.get_day()]
	var slot := str(state.flavor.get("archive", {}).get("id", ""))
	if slot != "":
		meta += "    /    FILE " + slot.right(5).to_upper()
	_label(title, meta, 12, EraStyle.accent(), true)
	var heading := state.strain_name
	var series := str(state.flavor.get("story", {}).get("title", ""))
	if series != "" and series != "World service":
		heading = series + "   /   " + heading
	var name_tag := _label(title, heading, 28, ThemeFactory.COL_BONE, true)
	name_tag.mouse_filter = Control.MOUSE_FILTER_PASS
	name_tag.tooltip_text = heading
	name_tag.autowrap_mode = TextServer.AUTOWRAP_OFF
	name_tag.clip_text = true
	name_tag.resized.connect(_fit_heading.bind(name_tag))
	name_tag.max_lines_visible = 1
	name_tag.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_button(header, "Watch documentary", _watch)
	_button(header, "Close", close)
	var tabs := _row(root, 4)
	for i in range(SECTIONS.size()):
		var tab := _button(tabs, SECTIONS[i], _show.bind(i))
		tab.custom_minimum_size.x = 110
		tab.tooltip_text = "%s    [%d]    /    Change section with controller bumpers" % [SECTIONS[i].capitalize(), i + 1]
		_tabs.append(tab)
	var space := Control.new()
	space.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.add_child(space)
	if not state.is_tutorial:
		var share := _button(tabs, "Copy challenge code", _copy_code)
		share.tooltip_text = "Share this world's starting setup. Enter the code under Scenarios."
	root.add_child(ThemeFactory.make_divider(false))
	_scroll = ScrollContainer.new()
	_scroll.follow_focus = true
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(_scroll)
	var inset := P.margin(_scroll,0,0,9,0)
	inset.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	inset.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_stack = _column(inset, 14)
	_stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_notice = _label(root, "", 14, ThemeFactory.COL_AMBER)
	_notice.visible = false
	_show(initial_tab)
	_tabs[initial_tab].grab_focus.call_deferred()


func _fit_heading(label: Label) -> void:
	var face := label.get_theme_font("font")
	var pts := 28
	while pts > 18 and face.get_string_size(label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, pts).x > label.size.x:
		pts -= 1
	if label.get_theme_font_size("font_size") != pts:
		label.add_theme_font_size_override("font_size", pts)


func _exit_tree() -> void:
	if is_instance_valid(_press):
		_press.free()


func _unhandled_input(event: InputEvent) -> void:
	if is_queued_for_deletion() or not is_visible_in_tree() or not _content.visible:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()
		return
	if event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_B: close()
			JOY_BUTTON_LEFT_SHOULDER: _show(posmod(_current - 1, SECTIONS.size()))
			JOY_BUTTON_RIGHT_SHOULDER: _show((_current + 1) % SECTIONS.size())
			JOY_BUTTON_Y: _watch()
			_: return
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode >= KEY_1 and event.keycode <= KEY_6:
			_show(event.keycode - KEY_1)
		elif event.keycode in [KEY_PAGEUP, KEY_PAGEDOWN]:
			var step := 1 if event.keycode == KEY_PAGEDOWN else -1
			if _current == 0 and not _papers.is_empty():
				_read_issue(posmod(_issue + step, _papers.size()))
			elif _current == 1 and not _clips.is_empty():
				_play_clip(posmod(_clip_index + step, _clips.size()))
				_items[_clip_index].grab_focus()
			elif _current == 4:
				_change_page(step)
			elif _current == 5:
				_district.page(step)
			else:
				_scroll.scroll_vertical += step * int(_scroll.size.y * 0.8)
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()


func close() -> void:
	if is_queued_for_deletion():
		return
	_stop_clip()
	closed.emit()
	queue_free()


func _watch() -> void:
	_prior_focus = get_viewport().gui_get_focus_owner()
	if _player != null:
		_resume_clip = _player.transport_time()
		_player.set_transport_paused(true)
	hide()
	watch.emit()


## Keep the reader alive behind the film so the same issue, comparison,
## scroll position, search and keyboard focus survive the screening.
func restore_after_film() -> void:
	show()
	if _player != null:
		_player.seek_transport(_resume_clip,false)
	if is_instance_valid(_prior_focus) and _prior_focus.is_visible_in_tree():
		_prior_focus.grab_focus()
	else:
		_tabs[_current].grab_focus()


func _jump(day: int) -> void:
	close()
	jump.emit(day)


func _jump_at(tick: int) -> void:
	close()
	jump_tick.emit(tick)


func _message(caption: String) -> void:
	_notice.visible = true
	_notice.text = caption


func _copy_code() -> void:
	var cfg := GameState.library.retry_config(state)
	cfg.erase("_retry")
	var code := Challenge.encode(cfg)
	if code == "" or not DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
		_message("Could not copy a code for this world.")
		return
	DisplayServer.clipboard_set(code)
	_message("Challenge copied. Paste the code in Scenarios to play this starting world.")


func _column(parent: Control, gap: int = 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", gap)
	parent.add_child(v)
	return v


func _row(parent: Control, gap: int = 10) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", gap)
	parent.add_child(line)
	return line


func _label(parent: Control, caption: String, fs: int = 16, col: Color = ThemeFactory.COL_TEXT, bold: bool = false) -> Label:
	var l := Label.new()
	l.text = caption
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_override("font", P.font("head" if bold and fs>19 else ("strong" if bold else "body"),state.era_id))
	l.add_theme_font_size_override("font_size", maxi(fs,14))
	var key := "type"
	if col == ThemeFactory.COL_TEXT_MUTED: key="muted"
	if col in [ThemeFactory.COL_CYAN,ThemeFactory.COL_AMBER,EraStyle.accent()]: key="soft"
	l.add_theme_color_override("font_color",P.color(key,state.era_id))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l


func _button(parent: Control, caption: String, act: Callable, main: bool = false) -> Button:
	var btn := P.button(parent,caption,act,"main" if main else "quiet",state.era_id)
	btn.custom_minimum_size = Vector2(96,36)
	btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return btn


func _clear(parent: Control) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()


func _show(tab: int, clip_index: int = 0) -> void:
	_stop_clip()
	_notice.visible = false
	_clear(_stack)
	_items.clear()
	_scroll.scroll_vertical = 0
	_current = tab
	for i in range(_tabs.size()):
		_section_action(_tabs[i],tab==i)
	match tab:
		0: _read_issue(0)
		1: _footage(clip_index)
		2: _chapters()
		3: _compare()
		4: _news_log()
		5:
			_district=preload("res://src/ui/DistrictBook.gd").new()
			_district.state=state
			_district.requested.connect(func(tick:int):
				close()
				jump_tick.emit(tick))
			_stack.add_child(_district)
	_tabs[tab].grab_focus()


func _section_action(tab: Button, selected: bool):
	var era := state.era_id
	P.action(tab,"chosen" if selected else "quiet",era,15)
	var normal: StyleBoxFlat = tab.get_theme_stylebox("normal")
	normal.content_margin_left=9
	normal.content_margin_right=9
	if era=="e1919":
		normal.corner_radius_top_left=5
		normal.corner_radius_top_right=5
		normal.bg_color=P.color("paper",era) if selected else P.color("raised",era)
		normal.border_color=P.color("mark" if selected else "line",era)
		normal.border_width_bottom=4
		normal.anti_aliasing=true
	else:
		normal.set_border_width_all(0)
		normal.border_width_bottom=4 if selected else 1
		normal.border_color=P.color("key" if selected else "line",era)
		if era=="modern":
			normal.bg_color=P.color("raised",era) if selected else Color.TRANSPARENT
			for k in ["font_color","font_focus_color"]:
				tab.add_theme_color_override(k,P.color("type" if selected else "soft",era))


func _read_issue(index: int) -> void:
	var restore_focus := _stack.is_ancestor_of(get_viewport().gui_get_focus_owner()) if get_viewport().gui_get_focus_owner() else false
	_issue = index
	_scroll.scroll_vertical = 0
	_clear(_stack)
	if _papers.is_empty():
		_label(_stack,"This file closed before an edition could be printed. Private records remain in the local file.",18)
		return
	var paper: Dictionary = _papers[index]
	var pagination := _row(_stack)
	for i in range(_papers.size()):
		var p: Dictionary = _papers[i]
		var btn := _button(pagination, "EDITION %02d    /    DAY %d" % [i + 1, int(p.day)], _read_issue.bind(i))
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		P.action(btn,"chosen" if i==index else "quiet",state.era_id,15)
		btn.tooltip_text = "Read edition %d    [Page Up / Page Down]" % (i + 1)
		if i == index and restore_focus:
			btn.grab_focus()
	var body := _row(_stack, 32)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var print_area := Control.new()
	print_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	print_area.size_flags_stretch_ratio = 1.35
	print_area.custom_minimum_size.y = 310
	print_area.resized.connect(print_area.queue_redraw)
	print_area.draw.connect(func(): _press.draw_edition(print_area, index))
	body.add_child(print_area)
	var copy := _column(body, 12)
	copy.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_label(copy, _press._long_date(int(paper.day)).to_upper(), 13, EraStyle.accent(), true)
	_label(copy, str(paper.head), 26, ThemeFactory.COL_BONE, true)
	if str(paper.get("choice", "")) != "":
		_label(copy, str(paper.get("report", "")), 17)
		_label(copy, "YOUR DECISION    /    " + str(paper.choice), 16, ThemeFactory.COL_AMBER, true)
		_label(copy, str(paper.effect), 16)
	else:
		_label(copy, str(paper.sub), 17)
		_label(copy, str(paper.get("body", "")), 15, ThemeFactory.COL_TEXT_MUTED)
	var tools := _row(copy)
	_button(tools, "Show on map", _jump_at.bind(Memory._tick(paper)))
	for i in range(_clips.size()):
		if _clips[i].tape == paper.get("tape", ""):
			_button(tools, "Watch footage", _show.bind(1, i))
			break


func _collect_clips() -> void:
	var entries: Array = state.flavor.get("archive", {}).get("footage", [])
	if entries.is_empty():
		entries = GameState.library.footage(state)
	var seen := {}
	for item in entries:
		var tape := str(item.tape)
		if not TapeMonitor.has_tape(tape) or (state.era_id=="e1919" and not TapeMonitor.has_film(tape)):
			continue
		var film := TapeMonitor.has_film(tape)
		var reel := TapeMonitor.film_for(tape) if film else TapeMonitor.tape_for(tape)
		if seen.has(reel):
			continue
		seen[reel] = true
		var info: Dictionary = TapeMonitor.index_entries(film).get(reel, {})
		var fallback: String = SimData.get_shared().upgrade_by_id.get(tape, {}).get("name", tape.capitalize())
		var caption := str(item.get("title",""))
		if caption.is_empty(): caption=str(info.get("label",fallback))
		_clips.append({"tape": tape, "film": film, "day": int(item.day), "tick":Memory._tick(item),
			"title":caption, "copy":str(item.get("text","")), "source":str(info.get("label","")),
			"number":int(info.get("no",0)), "medium":str(info.get("scan8",{}).get("medium",""))})


func _footage(index: int) -> void:
	if _clips.is_empty():
		_label(_stack, "This campaign ended before the first recording arrived.")
		return
	var row := _row(_stack, 32)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var scroll := ScrollContainer.new()
	scroll.follow_focus = true
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var sidebar := P.col(row,10,true)
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size.y=112
	sidebar.add_child(scroll)
	var chapters := _column(scroll, 4)
	for i in range(_clips.size()):
		var item: Dictionary = _clips[i]
		var b := _button(chapters, "DAY %03d     /     %s" % [int(item.day), str(item.title).to_upper()], _play_clip.bind(i))
		b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		b.clip_text = true
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.tooltip_text = str(item.title)
		b.custom_minimum_size.y = 44
		_items.append(b)
	P.rule(sidebar,P.color("line",state.era_id))
	_reel_date=P.text(sidebar,"","label",14,P.color("soft",state.era_id),state.era_id,true)
	_reel_title=P.text(sidebar,"","head",20,P.color("type",state.era_id),state.era_id,true)
	_reel_title.max_lines_visible=2
	_reel_title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_reel_note=P.text(sidebar,"","body",16,P.color("muted",state.era_id),state.era_id,true)
	_reel_note.max_lines_visible=3
	_reel_note.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_reel_note.mouse_filter=Control.MOUSE_FILTER_PASS
	_reel_jump=P.button(sidebar,"Show on map",func():_jump_at(_clips[_clip_index].tick),"quiet",state.era_id)
	var deck:=P.col(row,5,true)
	deck.size_flags_stretch_ratio=1.45
	var box := Control.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.custom_minimum_size.y = 260
	deck.add_child(box)
	_inspect_button=P.button(deck,"Inspect recording",_examine,"quiet",state.era_id)
	_player = TapeMonitor.new()
	_player.premiere = true
	box.add_child(_player)
	box.resized.connect(_size_clip.bind(box))
	_play_clip(index)
	scroll.ensure_control_visible.call_deferred(_items[index])


func _size_clip(box: Control) -> void:
	if not is_instance_valid(_player) or box != _player.get_parent():
		return
	var w := minf(box.size.x, (box.size.y - 70.0) * 4.0 / 3.0)
	w = clampf(w, 220.0, 820.0)
	_player.size = Vector2(w, TapeMonitor.height_for(w))
	_player.position = (box.size - _player.size) * 0.5


func _play_clip(index: int) -> void:
	_clip_index = index
	var item: Dictionary = _clips[index]
	for i in range(_items.size()):
		P.action(_items[i],"chosen" if i==index else "quiet",state.era_id,15)
	_player.stamp = _press._date_for_day(item.day)
	_player.show_tape(item.tape, item.title, 1 if item.film else 0)
	var medium := "REEL" if item.film else "TAPE"
	if item.medium in ["stream","phone","cctv"]: medium="CLIP"
	_reel_date.text="%s   %02d    /    FILED   %s" % [medium,item.number,_press._date_for_day(item.day).to_upper()]
	_reel_title.text=item.source if item.source!="" else item.title
	_reel_note.text=item.copy
	_reel_note.visible=not _reel_note.text.is_empty()
	_reel_note.tooltip_text=item.copy
	_size_clip(_player.get_parent())


func _examine() -> void:
	if not is_instance_valid(_player) or is_instance_valid(_inspector): return
	var item: Dictionary=_clips[_clip_index]
	var at:=_player.transport_time()
	_player.set_transport_paused(true)
	var film: bool=item.film
	var key:=TapeMonitor.film_for(item.tape) if film else TapeMonitor.tape_for(item.tape)
	_inspector=Inspector.new()
	add_child(_inspector)
	_inspector.closed.connect(_resume_after_inspection)
	_content.hide()
	_inspector.open_recording({"id":key,"film":film,"title":item.title,"stamp":_press._date_for_day(item.day)}, {}, {"at":at,"paused":true})


func _resume_after_inspection() -> void:
	var last: Dictionary=_inspector.last_state
	_inspector=null
	_content.show()
	if is_instance_valid(_player):
		_player.set_transport_muted(last.get("muted",false))
		_player.seek_transport(float(last.get("at",0.)),false)
		_inspect_button.grab_focus()


func _stop_clip() -> void:
	if is_instance_valid(_player):
		_player.hide_tape(true)
		_player = null


func _chapters() -> void:
	var bookmarks: Array = state.flavor.get("archive", {}).get("bookmarks", [])
	_label(_stack, "Return to a turning point", 25, ThemeFactory.COL_BONE, true)
	_label(_stack, "Start a separate campaign with the world, resources and decisions exactly as they were. This edition stays in your archive.")
	if bookmarks.is_empty():
		_label(_stack, "No checkpoints were recorded. You can still replay the same starting world.", 16, ThemeFactory.COL_TEXT_MUTED)
	var replay := _button(_stack, "Play again from the beginning", GameState.retry_world.bind(state))
	replay.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var decisions := GameState.library.decision_log(state)
	for point in bookmarks:
		_stack.add_child(ThemeFactory.make_divider(false))
		var row := _row(_stack, 16)
		var copy := _column(row, 4)
		_label(copy, "DAY %d    /    %s" % [int(point.day), _press._long_date(int(point.day)).to_upper()], 13, EraStyle.accent(), true)
		_label(copy, GameState.library.chapter_label(point), 19, ThemeFactory.COL_BONE, true)
		var prior := _prior_choice(point, decisions)
		if not prior.is_empty():
			_label(copy, _decision_text(prior), 15, ThemeFactory.COL_AMBER)
		_button(row, "Show on map", _jump_at.bind(int(point.tick)))
		_button(row, "Branch here", _fork.bind(point), true)


func _fork(point: Dictionary) -> void:
	var result := GameState.library.branch(state, point)
	if not result.ok:
		_message(result.error)
		return
	close()
	forked.emit(result)


func _comparison_head(column: Control, st: SimState, tag: String, color: Color) -> void:
	_label(column, "%s   /   %d   /   SEED %d" % [tag, st.start_year, st.initial_seed], 13, color, true)
	var verdict := "Victory" if st.status == "victory" else "Burnout"
	if st.status == "defeat_countermeasure":
		verdict = "Serum won" if st.era_id == "e1919" else "Cure won"
		if SimFlavor.unfinished_register(st): verdict = "Register closed"
	_label(column, "%s   ·   %s" % [st.strain_name, verdict], 23, ThemeFactory.COL_BONE, true)
	var story: Dictionary = st.flavor.get("story", {})
	if str(story.get("ending", "")) != "":
		_label(column, story.ending, 18, color, true)
	var countries := "1 country" if st.regions_reached == 1 else "%d countries" % st.regions_reached
	_label(column, "Day %d    /    %s    /    %s points" % [st.get_day(), countries, FormatUtil.format_commas(float(st.final_score))], 16)
	if Civic.enabled(st):
		var routes := Civic.routes(st).filter(func(x):return x.open)
		var desks := Civic.stations(st).filter(func(x):return x.on_air)
		var posts := "wire offices" if st.era_id == "e1919" else "stations"
		_label(column,"%d open routes   ·   %d %s   ·   %d receipts" % [routes.size(),desks.size(),posts,Civic.evidence(st).size()],15,color,true)
		var office := Civic.summary(st)
		_label(column,"Hall   /   %s     ·     Coast   /   %s" % [office.cases.hall.agreement,office.cases.coast.agreement],15)
	var chart := TimelineChart.new()
	chart.era = st.era_id
	chart.custom_minimum_size.y = 178
	chart.interactive = true
	chart.events = GameState.library.reports_for(st)
	column.add_child(chart)
	chart.set_data(st.snapshots)
	if st == state:
		chart.picked.connect(func(i: int): _jump_at(TimelineChart.tick(st.snapshots[i])))


## Give a first-time player the same record they will compare against.
## Offer only checkpoints in this edition.
func _first_pair(meta: Dictionary) -> void:
	var pair := _row(_stack, 22)
	var column := _column(pair, 9)
	_comparison_head(column, state, "THIS EDITION", EraStyle.accent())
	P.rule(pair, P.color("line", state.era_id), 1, true)
	var next := _column(pair, 9)
	var marks: Array = meta.get("bookmarks", [])
	_label(next, "SECOND EDITION", 14, ThemeFactory.COL_CYAN, true)
	_label(next, "What would you change?", 23, ThemeFactory.COL_BONE, true)
	_label(next, "Finish another campaign to put the two timelines side by side. The archive will mark the first choice that changed.")
	if marks.is_empty():
		_label(next, "This copy has no saved turning points. Replay the opening with the same starting world and seed.", 16, ThemeFactory.COL_TEXT_MUTED)
	else:
		_label(next, "A branch makes a new save. This edition stays here.", 16, ThemeFactory.COL_TEXT_MUTED)
		var decisions := GameState.library.decision_log(state)
		var selected := []
		var seen := {}
		# Prefer dates with a known answer to automatic checkpoints.
		for point in marks:
			var d := _prior_choice(point, decisions)
			if d.is_empty() or d.get("automatic",false): continue
			if seen.has(point.tick): continue
			seen[point.tick] = true
			selected.append(point)
		if selected.is_empty(): selected = [marks.back()]
		for idx in ([0, selected.size()-1] if selected.size()>1 else [0]):
			var point: Dictionary = selected[idx]
			P.rule(next, P.color("line", state.era_id))
			_label(next, "DAY %d     /     %s" % [point.day, _press._long_date(point.day).to_upper()], 14, ThemeFactory.COL_CYAN, true)
			_label(next, GameState.library.chapter_label(point), 18, ThemeFactory.COL_BONE, true)
			var d := _prior_choice(point, decisions)
			if not d.is_empty(): _label(next, _decision_text(d), 16)
			var fork := _button(next, "Branch from day %d" % point.day, _fork.bind(point))
			fork.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var browse := _button(next, "See replay options" if marks.is_empty() else "All turning points and replay", _show.bind(2))
	browse.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN


func _prior_choice(point: Dictionary, decisions: Array) -> Dictionary:
	if point.get("story",false):
		for entry in decisions:
			if int(entry.tick) != int(point.tick): continue
			if point.get("civic_id","") != "" and entry.get("id") != point.civic_id: continue
			if point.get("decision","") == "" or entry.get("id") == point.decision:
				return entry
	return {}


func _decision_text(entry: Dictionary) -> String:
	return ("Local decision    /    %s" if entry.get("automatic",false) else "You chose “%s”") % str(entry.choice)


func _compare() -> void:
	var meta: Dictionary = state.flavor.get("archive", {})
	var options := []
	var unrelated := []
	var preferred := 0
	for other in GameState.library.list_runs(true):
		if other.id == meta.get("id", ""):
			continue
		if other.id == meta.get("parent", "") or (str(other.get("parent", "")) != "" and other.parent == meta.get("id")):
			options.append(other)
		else:
			unrelated.append(other)
	options.append_array(unrelated)
	if options.is_empty():
		_first_pair(meta)
		return
	var row := _row(_stack, 18)
	var heading := _label(row, "COMPARE AGAINST", 14, ThemeFactory.COL_TEXT_MUTED, true)
	heading.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	heading.custom_minimum_size.x = 155
	heading.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var pick := OptionButton.new()
	pick.clip_text = true
	pick.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	pick.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pick.fit_to_longest_item = false
	pick.custom_minimum_size.y = 38
	for i in range(options.size()):
		var row_info: Dictionary = options[i]
		var source := ""
		if row_info.id == meta.get("parent", ""):
			source = "ORIGINAL   /   "
			preferred = i
		elif str(row_info.get("parent", "")) != "" and row_info.parent == meta.get("id"):
			source = "ALTERNATE   /   "
		var stamp := Time.get_datetime_string_from_unix_time(int(row_info.saved_at) + int(Time.get_time_zone_from_system().bias) * 60, true)
		var ending := str(row_info.get("ending", ""))
		if ending == "":
			ending = "Victory" if row_info.get("status") == "victory" else "Defeat"
		var entry := "%s%s   ·   DAY %d   ·   %s   ·   %s" % [source, str(row_info.get("strain_name", "Campaign")), int(row_info.get("day", 0)), ending, stamp]
		pick.add_item(entry)
		pick.set_item_tooltip(i, entry)
		pick.set_item_metadata(i, row_info.id)
	pick.item_selected.connect(func(i: int): _show_comparison(str(pick.get_item_metadata(i))))
	row.add_child(pick)
	_comparison = _column(_stack, 12)
	pick.select(preferred)
	_show_comparison(str(options[preferred].id))


func _show_comparison(id: String) -> void:
	_clear(_comparison)
	var loaded := GameState.library.open_run(id)
	if not loaded.ok:
		_label(_comparison, loaded.error, 16, ThemeFactory.COL_AMBER)
		return
	var other: SimState = loaded.sim_state
	var divergence := GameState.library.first_difference(state, other)
	var left: Dictionary = state.flavor.get("archive", {})
	var right: Dictionary = other.flavor.get("archive", {})
	var this_is_branch: bool = left.get("parent", "") == right.get("id")
	var other_is_branch: bool = right.get("parent", "") == left.get("id")
	var pair := _row(_comparison, 30)
	for i in range(2):
		var st: SimState = state if i == 0 else other
		var column := _column(pair, 9)
		var color := EraStyle.accent() if i == 0 else ThemeFactory.COL_CYAN
		var tag := "THIS EDITION" if i == 0 else "COMPARISON"
		if this_is_branch or other_is_branch:
			tag = "ALTERNATE" if (i == 0) == this_is_branch else "ORIGINAL"
			if i == 0:
				tag += "   ·   THIS EDITION"
		_comparison_head(column, st, tag, color)
		if not divergence.is_empty():
			_label(column, "FIRST DIFFERENT DECISION", 13, color, true)
			var d: Dictionary = divergence[i]
			if d.is_empty():
				_label(column, "No corresponding decision was recorded.", 16, ThemeFactory.COL_TEXT_MUTED)
			else:
				_label(column, "Day %d   /   %s" % [int(d.day), str(d.title)], 16, ThemeFactory.COL_BONE, true)
				var choice := str(d.get("choice", ""))
				if d.has("action_id"):
					choice = str(SimData.get_shared().upgrade_by_id.get(d.action_id, {}).get("name", choice))
				_label(column, choice, 19, ThemeFactory.COL_AMBER, true)
				_label(column, str(d.get("effect", "")), 16)
		else:
			var same_setup := state.initial_seed == other.initial_seed and state.era_id == other.era_id and state.starting_region_id == other.starting_region_id
			_label(column, "The recorded choices match." if same_setup else "These runs began in different worlds.", 16, ThemeFactory.COL_TEXT_MUTED)
		if Civic.enabled(st):
			var hearings:=Civic.ledger(st).filter(func(x):return x.get("moment")=="hearing")
			if not hearings.is_empty():
				var event: Dictionary=hearings.back()
				_label(column,"LAST HEARING    /    DAY %d" % event.day,14,color,true)
				_label(column,event.text,16)
		var chapters: Array = st.flavor.get("archive", {}).get("editions", [])
		for entry in chapters:
			_label(column, "Day %d   ·   %s" % [int(entry.day), str(entry.title)], 15, ThemeFactory.COL_TEXT_MUTED)
		if i == 1:
			var open := _button(column, "Open this edition", GameState.replay_run.bind(other))
			open.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN


## The map summary has room for a handful of milestones. This log keeps every
## bulletin searchable, rendering only the current page even on a multi-year run.
func _news_log() -> void:
	if _reports.is_empty():
		_reports = GameState.library.reports_for(state).filter(Memory.printable)
		_reports.reverse()
		for rid in state.regions:
			_city_names[rid]=Memory.label(state,rid,state.tick)
	var bar := _row(_stack)
	var search := LineEdit.new()
	search.placeholder_text = "Search the news by title, place or source"
	search.clear_button_enabled = true
	search.size_flags_horizontal = SIZE_EXPAND_FILL
	bar.add_child(search)
	_pagination = _label(bar, "", 14, ThemeFactory.COL_BONE, true)
	_pagination.size_flags_horizontal = SIZE_SHRINK_CENTER
	_pagination.size_flags_vertical = SIZE_SHRINK_CENTER
	_pagination.custom_minimum_size.x = 157
	_newer = _button(bar, "NEWER", _change_page.bind(-1))
	_older = _button(bar, "OLDER", _change_page.bind(1))
	_log_rows = _column(_stack, 10)
	search.text_changed.connect(_filter_reports)
	_filter_reports("")


func _filter_reports(value: String) -> void:
	var needle := value.strip_edges()
	_matches = []
	var sd := SimData.get_shared()
	for row in _reports:
		if needle != "":
			var copy := "%s %s %s %s %s %s %s %s" % [row.get("title", ""), row.get("text", ""), row.get("thread", ""),
				row.get("choice", ""), row.get("effect", ""), sd.news_name(str(row.get("region_id", ""))),
				row.get("source_id",""),_city_names.get(str(row.get("region_id","")),"")]
			if copy.findn(needle) == -1:
				continue
		_matches.append(row)
	_page = 0
	_change_page(0)


func _change_page(step: int) -> void:
	_clear(_log_rows)
	_scroll.scroll_vertical = 0
	var total := _matches.size()
	_page = clampi(_page + step, 0, maxi(0, int((total - 1) / PAGE_SIZE)))
	var start := _page * PAGE_SIZE
	var end := mini(total, start + PAGE_SIZE)
	_newer.disabled = start == 0
	_older.disabled = end == total
	_pagination.text = "%d–%d  OF  %d" % [start + 1, end, total] if total else "0 REPORTS"
	if total == 0:
		_label(_log_rows, "There are no reports in this edition." if _reports.is_empty() else "No matches. Try a shorter search or clear the field.")
	for i in range(start, end):
		var item: Dictionary = _matches[i]
		var day := int(item.get("day", 0))
		_log_rows.add_child(ThemeFactory.make_divider(false))
		var row := _row(_log_rows, 16)
		var column := _column(row, 4)
		var headline := str(item.get("title", "Dispatch"))
		_label(column, "DAY %d   /   %s   /   %s" % [day, _press._date_for_day(day), EraStyle.title(headline)], 16, ThemeFactory.COL_BONE, true)
		var copy := str(item.get("text", ""))
		if copy != "" and copy != headline:
			_label(column, copy)
		if item.get("choice", "") != "":
			_label(column, "You chose “%s”   %s" % [item.choice, item.get("effect", "")], 15, ThemeFactory.COL_AMBER)
		_button(row, "Show on map", _jump_at.bind(int(item.get("published_tick", Memory._tick(item)))))
		_button(row, "Watch reel" if EraStyle.is_1919() else "Watch news", _play_report.bind(item))


func _play_report(item: Dictionary) -> void:
	var prior := get_viewport().gui_get_focus_owner()
	if _channel == null:
		_channel = preload("res://src/ui/LiveChannel.gd").new()
		add_child(_channel)
	_channel.closed.connect(func():
		_content.show()
		if is_instance_valid(prior):
			prior.grab_focus()
		else:
			_tabs[4].grab_focus(), CONNECT_ONE_SHOT)
	_content.hide()
	_channel.open_channel(state, item)
