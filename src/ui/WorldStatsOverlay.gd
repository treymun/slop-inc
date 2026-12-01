class_name WorldStatsOverlay
extends Control

## Full-screen Global Surveillance & World Matrix overlay.
## Features structured KPI tiles, gradient TimelineChart, horizontal Research Consortium share bars,
## styled event log, and an aligned 182-country interactive table (zero printf-padded buttons!).

signal closed
signal jump_to_region(region_id: String)

var sim_data: SimData
var sim_state: SimState

var _chart: TimelineChart
var _kpi_day: Label
var _kpi_inf: Label
var _kpi_dead: Label
var _kpi_cure: Label
var _kpi_nations: Label
var _research_box: VBoxContainer
var _region_list: VBoxContainer
var _search_edit: LineEdit
var _events_list: VBoxContainer
var _sort_mode: String = "active"
var _sort_btns: Dictionary = {}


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
	add_child(ThemeFactory.make_backdrop(Color(0.10, 0.30, 0.48, 0.14)))

	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 32)
	m.add_theme_constant_override("margin_right", 32)
	m.add_theme_constant_override("margin_top", 22)
	m.add_theme_constant_override("margin_bottom", 22)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	m.add_child(root)

	# --- HEADER ---
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 0)
	var t := Label.new()
	t.text = "WORLD TELEMETRY"
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 28)
	tv.add_child(t)
	var sub := Label.new()
	sub.text = "LIVE GLOBAL SURVEILLANCE ACROSS 182 COUNTRIES"
	sub.add_theme_font_override("font", ThemeFactory.font_mono())
	sub.add_theme_font_size_override("font_size", 10)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(sub)
	hdr.add_child(tv)

	var btn_close := Button.new()
	btn_close.text = "✕ WORLD MAP"
	btn_close.custom_minimum_size = Vector2(138, 36)
	btn_close.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(btn_close, 13)
	btn_close.pressed.connect(close)
	hdr.add_child(btn_close)
	root.add_child(hdr)

	# --- 5 STRUCTURED KPI TILES ---
	var kpi_row := HBoxContainer.new()
	kpi_row.add_theme_constant_override("separation", 10)
	_kpi_day = _make_kpi(kpi_row, "ELAPSED", ThemeFactory.COL_TEXT)
	_kpi_inf = _make_kpi(kpi_row, "ACTIVE INFECTED", ThemeFactory.COL_CRIMSON_HOT)
	_kpi_dead = _make_kpi(kpi_row, "TOTAL DEAD", Color(0.76, 0.80, 0.84))
	_kpi_cure = _make_kpi(kpi_row, "GLOBAL CURE", ThemeFactory.COL_CYAN)
	_kpi_nations = _make_kpi(kpi_row, "COUNTRIES INFECTED", ThemeFactory.COL_AMBER)
	root.add_child(kpi_row)

	# --- MAIN 2-COLUMN SPLIT ---
	var cols := HBoxContainer.new()
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_theme_constant_override("separation", 16)
	root.add_child(cols)

	# Left column: Chart + Research Consortium + Event Log
	var left_v := VBoxContainer.new()
	left_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_theme_constant_override("separation", 12)
	cols.add_child(left_v)

	var chart_panel := PanelContainer.new()
	chart_panel.custom_minimum_size = Vector2(0, 232)
	chart_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 14, 12))
	var cpv := VBoxContainer.new()
	cpv.add_theme_constant_override("separation", 6)
	cpv.add_child(ThemeFactory.make_section_header("GLOBAL OUTBREAK TRAJECTORY", ThemeFactory.COL_CRIMSON))
	_chart = TimelineChart.new()
	_chart.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cpv.add_child(_chart)
	chart_panel.add_child(cpv)
	left_v.add_child(chart_panel)

	var mid_h := HBoxContainer.new()
	mid_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_h.add_theme_constant_override("separation", 12)
	left_v.add_child(mid_h)

	# Leading Research Contributors (with clean horizontal bars!)
	var res_panel := PanelContainer.new()
	res_panel.custom_minimum_size = Vector2(290, 0)
	res_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 8)
	rv.add_child(ThemeFactory.make_section_header("CURE LAB LEADERS", ThemeFactory.COL_CYAN))
	_research_box = VBoxContainer.new()
	_research_box.add_theme_constant_override("separation", 8)
	rv.add_child(_research_box)
	res_panel.add_child(rv)
	mid_h.add_child(res_panel)

	# Event Log History
	var ev_panel := PanelContainer.new()
	ev_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ev_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	var evv := VBoxContainer.new()
	evv.add_theme_constant_override("separation", 8)
	evv.add_child(ThemeFactory.make_section_header("CAMPAIGN LOG", ThemeFactory.COL_AMBER))
	var ev_scroll := ScrollContainer.new()
	ev_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_events_list = VBoxContainer.new()
	_events_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_events_list.add_theme_constant_override("separation", 5)
	ev_scroll.add_child(_events_list)
	evv.add_child(ev_scroll)
	ev_panel.add_child(evv)
	mid_h.add_child(ev_panel)

	# Right column: Clean Multi-Column Country Table
	var right_panel := PanelContainer.new()
	right_panel.custom_minimum_size = Vector2(510, 0)
	right_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	cols.add_child(right_panel)

	var rgv := VBoxContainer.new()
	rgv.add_theme_constant_override("separation", 8)
	right_panel.add_child(rgv)

	rgv.add_child(ThemeFactory.make_section_header("NATION DIRECTORY (182)", ThemeFactory.COL_TEXT))

	var bar_h := HBoxContainer.new()
	bar_h.add_theme_constant_override("separation", 5)
	_search_edit = LineEdit.new()
	_search_edit.placeholder_text = "Filter country..."
	_search_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_search_edit.text_changed.connect(func(_s): _rebuild_region_rows())
	bar_h.add_child(_search_edit)

	for s_btn in [["active", "INFECTED"], ["collapsed", "DEAD"], ["response", "ALERT"], ["name", "A-Z"]]:
		var b := Button.new()
		b.text = str(s_btn[1])
		b.custom_minimum_size = Vector2(0, 30)
		var mode_s: String = str(s_btn[0])
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_sort_mode = mode_s
			_refresh_sort_btns()
			_rebuild_region_rows()
		)
		_sort_btns[mode_s] = b
		bar_h.add_child(b)
	rgv.add_child(bar_h)
	_refresh_sort_btns()

	# Crisp Table Column Headers
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 8)
	var th_m := MarginContainer.new()
	th_m.add_theme_constant_override("margin_left", 10)
	th_m.add_theme_constant_override("margin_right", 14)
	for col_hdr in [["COUNTRY", 164, HORIZONTAL_ALIGNMENT_LEFT], ["STATUS", 70, HORIZONTAL_ALIGNMENT_LEFT], ["INFECTED", 82, HORIZONTAL_ALIGNMENT_RIGHT], ["DEAD", 62, HORIZONTAL_ALIGNMENT_RIGHT], ["ALERT", 52, HORIZONTAL_ALIGNMENT_RIGHT]]:
		var l := Label.new()
		l.text = str(col_hdr[0])
		l.custom_minimum_size = Vector2(int(col_hdr[1]), 0)
		if col_hdr[0] == "COUNTRY":
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.horizontal_alignment = col_hdr[2]
		l.add_theme_font_override("font", ThemeFactory.font_mono())
		l.add_theme_font_size_override("font_size", 10)
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		th.add_child(l)
	th_m.add_child(th)
	rgv.add_child(th_m)
	rgv.add_child(ThemeFactory.make_divider(false))

	var list_well := PanelContainer.new()
	list_well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(4, 4))
	var r_scroll := ScrollContainer.new()
	r_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_region_list = VBoxContainer.new()
	_region_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_region_list.add_theme_constant_override("separation", 1)
	r_scroll.add_child(_region_list)
	list_well.add_child(r_scroll)
	rgv.add_child(list_well)


func _make_kpi(parent: Control, hdr_s: String, col: Color) -> Label:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 14, 10))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	var h := Label.new()
	h.text = hdr_s
	h.add_theme_font_override("font", ThemeFactory.font_mono())
	h.add_theme_font_size_override("font_size", 10)
	h.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(h)
	var val := Label.new()
	val.text = "0"
	val.add_theme_font_override("font", ThemeFactory.font_display_bold())
	val.add_theme_font_size_override("font_size", 24)
	val.add_theme_color_override("font_color", col)
	v.add_child(val)
	p.add_child(v)
	parent.add_child(p)
	return val


func _refresh_sort_btns() -> void:
	for k in _sort_btns.keys():
		var b: Button = _sort_btns[k]
		if k == _sort_mode:
			ThemeFactory.style_accent_button(b, ThemeFactory.COL_CYAN, 11)
		else:
			ThemeFactory.style_ghost_button(b, 10)


func refresh() -> void:
	if sim_state == null:
		return
	var tot: float = maxf(1.0, sim_state.total_pop)
	_kpi_day.text = "DAY %d" % sim_state.get_day()
	_kpi_inf.text = "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_active), FormatUtil.format_pct(sim_state.global_active / tot)]
	_kpi_dead.text = "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_collapsed), FormatUtil.format_pct(sim_state.global_collapsed / tot)]
	_kpi_cure.text = "%.1f%%" % sim_state.research_progress
	_kpi_nations.text = "%d / %d" % [sim_state.regions_reached, sim_data.regions.size()]

	_chart.set_data(sim_state.snapshots)

	# Research contributors with clean share bars
	for ch in _research_box.get_children():
		ch.queue_free()
	if sim_state.research_top_contributors.is_empty():
		var l := Label.new()
		l.text = "Pathogen undetected. Global Cure labs have not mobilized."
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_research_box.add_child(l)
	else:
		var top_share: float = maxf(0.01, float(sim_state.research_top_contributors[0]["share"]))
		for item in sim_state.research_top_contributors:
			var share: float = float(item["share"])
			var iv := VBoxContainer.new()
			iv.add_theme_constant_override("separation", 3)
			var ih := HBoxContainer.new()
			var nl := Label.new()
			nl.text = str(item["name"])
			nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			nl.add_theme_font_size_override("font_size", 12)
			ih.add_child(nl)
			var pl := Label.new()
			pl.text = "%.1f%%" % (share * 100.0)
			pl.add_theme_font_override("font", ThemeFactory.font_mono())
			pl.add_theme_font_size_override("font_size", 11)
			pl.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
			ih.add_child(pl)
			iv.add_child(ih)
			var pb := ProgressBar.new()
			pb.max_value = top_share * 100.0
			pb.value = share * 100.0
			pb.show_percentage = false
			pb.custom_minimum_size = Vector2(0, 5)
			iv.add_child(pb)
			_research_box.add_child(iv)

	# Event log (newest first)
	for ch in _events_list.get_children():
		ch.queue_free()
	for i in range(sim_state.event_log.size() - 1, maxi(-1, sim_state.event_log.size() - 45), -1):
		var ev: Dictionary = sim_state.event_log[i]
		var rh := HBoxContainer.new()
		rh.add_theme_constant_override("separation", 8)
		var dl := Label.new()
		dl.text = "D%d" % int(ev["day"])
		dl.custom_minimum_size = Vector2(40, 0)
		dl.add_theme_font_override("font", ThemeFactory.font_mono())
		dl.add_theme_font_size_override("font_size", 11)
		dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(dl)
		var l := Label.new()
		l.text = str(ev["text"])
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		var kind: String = str(ev.get("kind", "ambient"))
		if kind in ["alert", "research"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
		elif kind in ["mutation", "ability", "combo"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET)
		elif kind in ["milestone", "collapse"]:
			l.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		else:
			l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l)
		_events_list.add_child(rh)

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
			"rec_r": float(rs["recovered"]) / pop,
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
		btn.custom_minimum_size = Vector2(0, 28)
		ThemeFactory.style_list_row(btn, false, ThemeFactory.COL_CRIMSON)

		var rm := MarginContainer.new()
		rm.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		rm.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rm.add_theme_constant_override("margin_left", 8)
		rm.add_theme_constant_override("margin_right", 8)

		var rh := HBoxContainer.new()
		rh.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rh.add_theme_constant_override("separation", 8)

		var l_nm := Label.new()
		l_nm.text = str(r["name"])
		l_nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l_nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		l_nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_nm.add_theme_font_size_override("font_size", 12)
		rh.add_child(l_nm)

		var mini_bar := _MiniNationBar.new()
		mini_bar.a_r = float(r["active_r"])
		mini_bar.d_r = float(r["col_r"])
		mini_bar.c_r = float(r["rec_r"])
		mini_bar.custom_minimum_size = Vector2(70, 8)
		mini_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mini_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rh.add_child(mini_bar)

		var l_inf := Label.new()
		l_inf.text = FormatUtil.format_exact_short(float(r["active_abs"]))
		l_inf.custom_minimum_size = Vector2(82, 0)
		l_inf.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l_inf.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_inf.add_theme_font_override("font", ThemeFactory.font_mono())
		l_inf.add_theme_font_size_override("font_size", 11)
		l_inf.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT if float(r["active_abs"]) >= 0.5 else ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l_inf)

		var l_dead := Label.new()
		l_dead.text = FormatUtil.format_pct(float(r["col_r"]))
		l_dead.custom_minimum_size = Vector2(62, 0)
		l_dead.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l_dead.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_dead.add_theme_font_override("font", ThemeFactory.font_mono())
		l_dead.add_theme_font_size_override("font_size", 11)
		l_dead.add_theme_color_override("font_color", Color(0.75, 0.78, 0.82) if float(r["col_r"]) > 0.001 else ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l_dead)

		var l_resp := Label.new()
		l_resp.text = "%d%%" % int(round(float(r["resp"]) * 100.0))
		l_resp.custom_minimum_size = Vector2(50, 0)
		l_resp.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l_resp.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_resp.add_theme_font_override("font", ThemeFactory.font_mono())
		l_resp.add_theme_font_size_override("font_size", 11)
		l_resp.add_theme_color_override("font_color", ThemeFactory.COL_CYAN if float(r["resp"]) > 0.2 else ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l_resp)

		rm.add_child(rh)
		btn.add_child(rm)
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


class _MiniNationBar extends Control:
	var a_r: float = 0.0
	var d_r: float = 0.0
	var c_r: float = 0.0

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.24, 0.27, 0.31, 0.85), true)
		var x: float = 0.0
		var wd: float = size.x * clampf(d_r, 0.0, 1.0)
		if wd > 0.5:
			draw_rect(Rect2(x, 0, wd, size.y), Color(0.05, 0.06, 0.07, 1.0), true)
			x += wd
		var wa: float = size.x * clampf(a_r, 0.0, 1.0)
		if a_r > 0.0:
			wa = maxf(2.0, wa)
			draw_rect(Rect2(x, 0, minf(wa, size.x - x), size.y), ThemeFactory.COL_CRIMSON_HOT, true)
			x += wa
		var wc: float = size.x * clampf(c_r, 0.0, 1.0)
		if wc > 0.5:
			draw_rect(Rect2(x, 0, minf(wc, size.x - x), size.y), ThemeFactory.COL_CYAN, true)
