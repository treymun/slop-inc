class_name WorldStatsOverlay
extends Control

## Full-screen World Statistics, Historical Telemetry Charts, Research Breakdown, and Event Log modal.

signal closed
signal jump_to_region(region_id: String)

var sim_data: SimData
var sim_state: SimState

var _chart: TimelineChart
var _summary_lbl: Label
var _research_box: VBoxContainer
var _region_list: VBoxContainer
var _search_edit: LineEdit
var _events_list: VBoxContainer
var _sort_mode: String = "active"


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	visible = false


func open(state_ref: SimState) -> void:
	sim_state = state_ref
	visible = true
	refresh()
	AudioManager.play_sfx("ui_open")


func close() -> void:
	visible = false
	closed.emit()
	AudioManager.play_sfx("ui_close")


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = Color(0.015, 0.032, 0.050, 0.91)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 32)
	m.add_theme_constant_override("margin_right", 32)
	m.add_theme_constant_override("margin_top", 24)
	m.add_theme_constant_override("margin_bottom", 24)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	m.add_child(root)

	# Header
	var hdr := HBoxContainer.new()
	var t := Label.new()
	t.text = "GLOBAL SURVEILLANCE & TELEMETRY"
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 26)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(t)

	var btn_close := Button.new()
	btn_close.text = "CLOSE [ESC]"
	ThemeFactory.style_ghost_button(btn_close, 14)
	btn_close.pressed.connect(close)
	hdr.add_child(btn_close)
	root.add_child(hdr)

	_summary_lbl = Label.new()
	_summary_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_summary_lbl.add_theme_font_size_override("font_size", 14)
	_summary_lbl.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	root.add_child(_summary_lbl)

	# Main 2-column split
	var cols := HBoxContainer.new()
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_theme_constant_override("separation", 16)
	root.add_child(cols)

	# Left column: Chart + Research Contributors + Event Log
	var left_v := VBoxContainer.new()
	left_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_theme_constant_override("separation", 12)
	cols.add_child(left_v)

	var chart_panel := PanelContainer.new()
	chart_panel.custom_minimum_size = Vector2(0, 240)
	var cpv := VBoxContainer.new()
	var clbl := Label.new()
	clbl.text = "GLOBAL TRAJECTORY  •  AMBER/RED: Infected  |  CRIMSON: Dead  |  LIGHT BLUE: Cured  |  CYAN: Cure %"
	clbl.add_theme_font_override("font", ThemeFactory.font_mono())
	clbl.add_theme_font_size_override("font_size", 11)
	clbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	cpv.add_child(clbl)
	_chart = TimelineChart.new()
	_chart.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cpv.add_child(_chart)
	chart_panel.add_child(cpv)
	left_v.add_child(chart_panel)

	var mid_h := HBoxContainer.new()
	mid_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_h.add_theme_constant_override("separation", 12)
	left_v.add_child(mid_h)

	# Leading Research Contributors
	var res_panel := PanelContainer.new()
	res_panel.custom_minimum_size = Vector2(280, 0)
	var rv := VBoxContainer.new()
	var rh := Label.new()
	rh.text = "LEADING RESEARCH CONSORTIUM"
	rh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	rh.add_theme_font_size_override("font_size", 15)
	rh.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	rv.add_child(rh)
	_research_box = VBoxContainer.new()
	_research_box.add_theme_constant_override("separation", 6)
	rv.add_child(_research_box)
	res_panel.add_child(rv)
	mid_h.add_child(res_panel)

	# Event Log History
	var ev_panel := PanelContainer.new()
	ev_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var evv := VBoxContainer.new()
	var evh := Label.new()
	evh.text = "CAMPAIGN EVENT HISTORY"
	evh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	evh.add_theme_font_size_override("font_size", 15)
	evh.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	evv.add_child(evh)
	var ev_scroll := ScrollContainer.new()
	ev_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_events_list = VBoxContainer.new()
	_events_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_events_list.add_theme_constant_override("separation", 4)
	ev_scroll.add_child(_events_list)
	evv.add_child(ev_scroll)
	ev_panel.add_child(evv)
	mid_h.add_child(ev_panel)

	# Right column: Searchable & Sortable Regional Matrix
	var right_panel := PanelContainer.new()
	right_panel.custom_minimum_size = Vector2(460, 0)
	right_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_child(right_panel)

	var rgv := VBoxContainer.new()
	rgv.add_theme_constant_override("separation", 8)
	right_panel.add_child(rgv)

	var rgh := Label.new()
	rgh.text = "WORLD COUNTRIES (182 NATIONS)"
	rgh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	rgh.add_theme_font_size_override("font_size", 16)
	rgv.add_child(rgh)

	var bar_h := HBoxContainer.new()
	bar_h.add_theme_constant_override("separation", 6)
	_search_edit = LineEdit.new()
	_search_edit.placeholder_text = "Filter country..."
	_search_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_search_edit.text_changed.connect(func(_s): _rebuild_region_rows())
	bar_h.add_child(_search_edit)

	for s_btn in [["active", "Infected"], ["collapsed", "Dead"], ["response", "Cure"], ["name", "A-Z"]]:
		var b := Button.new()
		b.text = str(s_btn[1])
		ThemeFactory.style_ghost_button(b, 12)
		var mode_s: String = str(s_btn[0])
		b.pressed.connect(func():
			_sort_mode = mode_s
			_rebuild_region_rows()
		)
		bar_h.add_child(b)
	rgv.add_child(bar_h)

	var r_scroll := ScrollContainer.new()
	r_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_region_list = VBoxContainer.new()
	_region_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_region_list.add_theme_constant_override("separation", 4)
	r_scroll.add_child(_region_list)
	rgv.add_child(r_scroll)


func refresh() -> void:
	if sim_state == null:
		return
	var tot: float = maxf(1.0, sim_state.total_pop)
	_summary_lbl.text = "DAY %d  •  INFECTED: %s (%s)  •  DEAD: %s (%s)  •  HEALTHY: %s  •  CURE: %.1f%%  •  COUNTRIES: %d/%d" % [
		sim_state.get_day(),
		FormatUtil.format_commas(sim_state.global_active),
		FormatUtil.format_pct(sim_state.global_active / tot),
		FormatUtil.format_exact_short(sim_state.global_collapsed),
		FormatUtil.format_pct(sim_state.global_collapsed / tot),
		FormatUtil.format_pop(sim_state.global_unexposed),
		sim_state.research_progress,
		sim_state.regions_reached,
		sim_data.regions.size(),
	]

	_chart.set_data(sim_state.snapshots)

	# Research contributors
	for ch in _research_box.get_children():
		ch.queue_free()
	if sim_state.research_top_contributors.is_empty():
		var l := Label.new()
		l.text = "Strain undetected. Global research labs have not mobilized yet."
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_research_box.add_child(l)
	else:
		for item in sim_state.research_top_contributors:
			var l := Label.new()
			l.text = "%-18s  %4.1f%% share" % [str(item["name"]), float(item["share"]) * 100.0]
			l.add_theme_font_override("font", ThemeFactory.font_mono())
			l.add_theme_font_size_override("font_size", 12)
			_research_box.add_child(l)

	# Event log (newest first)
	for ch in _events_list.get_children():
		ch.queue_free()
	for i in range(sim_state.event_log.size() - 1, maxi(-1, sim_state.event_log.size() - 45), -1):
		var ev: Dictionary = sim_state.event_log[i]
		var l := Label.new()
		l.text = "[D%d] %s" % [int(ev["day"]), str(ev["text"])]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		var kind: String = str(ev.get("kind", "ambient"))
		if kind in ["alert", "research"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
		elif kind in ["mutation", "ability"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET)
		elif kind in ["milestone", "collapse"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		else:
			l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_events_list.add_child(l)

	_rebuild_region_rows()


func _rebuild_region_rows() -> void:
	if sim_state == null:
		return
	for ch in _region_list.get_children():
		ch.queue_free()
	var q: String = _search_edit.text.strip_edges().to_lower()
	var rows: Array = []
	for r_def in sim_data.regions:
		var name_s: String = str(r_def["name"])
		if q != "" and not name_s.to_lower().contains(q):
			continue
		var rs: Dictionary = sim_state.regions[r_def["id"]]
		var pop: float = maxf(1.0, float(rs["pop"]))
		rows.append({
			"id": r_def["id"],
			"name": name_s,
			"active_r": float(rs["active"]) / pop,
			"active_abs": float(rs["active"]),
			"col_r": float(rs["collapsed"]) / pop,
			"resp": float(rs["response_level"]),
		})

	rows.sort_custom(func(a, b):
		match _sort_mode:
			"collapsed": return float(a["col_r"]) > float(b["col_r"])
			"response": return float(a["resp"]) > float(b["resp"])
			"name": return str(a["name"]) < str(b["name"])
			_: return float(a["active_abs"]) > float(b["active_abs"])
	)

	for r in rows:
		var btn := Button.new()
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.text = "%-19s  INF %7s  DEAD %5s  CURE %3d%%" % [
			str(r["name"]).left(19),
			FormatUtil.format_exact_short(float(r["active_abs"])),
			FormatUtil.format_pct(float(r["col_r"])),
			int(round(float(r["resp"]) * 100.0)),
		]
		btn.add_theme_font_override("font", ThemeFactory.font_mono())
		btn.add_theme_font_size_override("font_size", 11)
		var rid: String = str(r["id"])
		btn.pressed.connect(func():
			close()
			jump_to_region.emit(rid)
		)
		_region_list.add_child(btn)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
