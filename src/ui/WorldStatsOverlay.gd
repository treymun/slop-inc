class_name WorldStatsOverlay
extends Control

## Full-screen Global Surveillance & World Matrix overlay.
## Features structured KPI tiles, gradient TimelineChart, horizontal Research Consortium share bars,
## styled event log, and a sortable table of every country.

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
var _kpi_gdp: Label
var _research_box: VBoxContainer
var _econ_box: VBoxContainer
var _region_list: VBoxContainer
var _search_edit: LineEdit
var _search_timer: Timer   # waits for a pause in typing, so the list is rebuilt once rather than per key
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
	ThemeFactory.pop_in(self)
	refresh()
	AudioManager.play_sfx("ui_open")


func close() -> void:
	visible = false
	closed.emit()
	AudioManager.play_sfx("ui_close")


func _build_ui() -> void:
	add_child(ThemeFactory.make_frosted_backdrop(Color(0.42, 0.06, 0.09, 0.10), 0.88))

	# Scrolls only when it can't fit (large Interface Size); at 100% it fills the screen exactly
	var page := ScrollContainer.new()
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	page.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	add_child(page)
	var m := MarginContainer.new()
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	m.add_theme_constant_override("margin_left", 32)
	m.add_theme_constant_override("margin_right", 32)
	m.add_theme_constant_override("margin_top", 22)
	m.add_theme_constant_override("margin_bottom", 22)
	page.add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	m.add_child(root)

	# --- HEADER ---
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 0)
	var t := Label.new()
	t.text = EraStyle.get_s("world_title", "THE WORLD")
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 28)
	tv.add_child(t)
	var sub := Label.new()
	sub.text = "EVERY COUNTRY, BY TELEGRAPH" if EraStyle.is_1919() else "EVERY COUNTRY, LIVE"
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
	_kpi_inf = _make_kpi(kpi_row, "INFECTED", ThemeFactory.COL_CRIMSON_HOT)
	_kpi_dead = _make_kpi(kpi_row, "DEAD", Color(0.76, 0.80, 0.84))
	_kpi_cure = _make_kpi(kpi_row, "CURE", ThemeFactory.COL_CYAN)
	_kpi_nations = _make_kpi(kpi_row, "COUNTRIES", ThemeFactory.COL_TEXT)
	_kpi_gdp = _make_kpi(kpi_row, "WORLD ECONOMY", ThemeFactory.COL_AMBER)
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
	ThemeFactory.decorate_panel(chart_panel)
	var cpv := VBoxContainer.new()
	cpv.add_theme_constant_override("separation", 6)
	cpv.add_child(ThemeFactory.make_section_header("OVER TIME", ThemeFactory.COL_CRIMSON))
	_chart = TimelineChart.new()
	_chart.interactive = true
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
	ThemeFactory.decorate_panel(res_panel)
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 8)
	rv.add_child(ThemeFactory.make_section_header("WHO IS BUILDING THE CURE", ThemeFactory.COL_CYAN))
	_research_box = VBoxContainer.new()
	_research_box.add_theme_constant_override("separation", 8)
	rv.add_child(_research_box)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 6)
	rv.add_child(gap)
	rv.add_child(ThemeFactory.make_section_header("BIGGEST ECONOMIES", ThemeFactory.COL_AMBER))
	_econ_box = VBoxContainer.new()
	_econ_box.add_theme_constant_override("separation", 4)
	rv.add_child(_econ_box)
	res_panel.add_child(rv)
	mid_h.add_child(res_panel)

	# Event Log History
	var ev_panel := PanelContainer.new()
	ev_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ev_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	ThemeFactory.decorate_panel(ev_panel)
	var evv := VBoxContainer.new()
	evv.add_theme_constant_override("separation", 8)
	evv.add_child(ThemeFactory.make_section_header("NEWS", ThemeFactory.COL_AMBER))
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
	ThemeFactory.decorate_panel(right_panel)
	cols.add_child(right_panel)

	var rgv := VBoxContainer.new()
	rgv.add_theme_constant_override("separation", 8)
	right_panel.add_child(rgv)

	rgv.add_child(ThemeFactory.make_section_header("COUNTRIES (%d)" % SimData.get_shared().regions.size(), ThemeFactory.COL_TEXT))

	var bar_h := HBoxContainer.new()
	bar_h.add_theme_constant_override("separation", 5)
	_search_edit = LineEdit.new()
	_search_edit.placeholder_text = "Search countries"
	_search_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_search_timer = Timer.new()
	_search_timer.one_shot = true
	_search_timer.wait_time = 0.15
	_search_timer.timeout.connect(_rebuild_region_rows)
	add_child(_search_timer)
	_search_edit.text_changed.connect(func(_s): _search_timer.start())
	_search_edit.text_submitted.connect(func(_s):
		_search_timer.stop()
		_rebuild_region_rows())
	bar_h.add_child(_search_edit)

	var sort_h := HBoxContainer.new()   # the sort options are one segmented control
	bar_h.add_child(sort_h)
	for s_btn in [["active", "INFECTED"], ["collapsed", "DEAD"], ["response", "RESPONSE"], ["name", "A-Z"]]:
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
		sort_h.add_child(b)
	rgv.add_child(bar_h)
	_refresh_sort_btns()

	# Crisp Table Column Headers
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 6)
	var th_m := MarginContainer.new()
	th_m.add_theme_constant_override("margin_left", 10)
	th_m.add_theme_constant_override("margin_right", 14)
	for col_hdr in [["COUNTRY", 136, HORIZONTAL_ALIGNMENT_LEFT], ["STATUS", 62, HORIZONTAL_ALIGNMENT_LEFT], ["INFECTED", 72, HORIZONTAL_ALIGNMENT_RIGHT], ["DEAD", 54, HORIZONTAL_ALIGNMENT_RIGHT], ["BORDERS", 68, HORIZONTAL_ALIGNMENT_RIGHT]]:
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
	p.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(2, 10))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", ThemeFactory.fig_gap())
	var h := Label.new()
	h.text = hdr_s
	h.add_theme_font_override("font", ThemeFactory.font_caps())
	h.add_theme_font_size_override("font_size", 11)
	h.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(h)
	var val := Label.new()
	val.text = "0"
	val.add_theme_font_override("font", ThemeFactory.font_display_bold())
	val.add_theme_font_size_override("font_size", 30)
	val.add_theme_color_override("font_color", col)
	v.add_child(val)
	var sp := _KpiSpark.new()
	sp.col = col
	sp.custom_minimum_size = Vector2(0, 18)
	v.add_child(sp)
	val.set_meta("spark", sp)
	p.add_child(v)
	parent.add_child(p)
	return val


func _refresh_sort_btns() -> void:
	for k in _sort_btns.keys():
		var b: Button = _sort_btns[k]
		ThemeFactory.style_choice(b, k == _sort_mode, ThemeFactory.COL_BONE, 10)


func refresh() -> void:
	if sim_state == null:
		return
	var tot: float = maxf(1.0, sim_state.total_pop)
	_kpi_day.text = "DAY %d" % sim_state.get_day()
	_kpi_inf.text = "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_active), FormatUtil.format_pct(sim_state.global_active / tot)]
	_kpi_dead.text = "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_collapsed), FormatUtil.format_pct(sim_state.global_collapsed / tot)]
	_kpi_cure.text = "%.1f%%" % sim_state.research_progress
	_kpi_nations.text = "%d / %d" % [sim_state.regions_reached, sim_data.regions.size()]
	var g_ratio: float = sim_state.global_gdp / maxf(1.0, sim_state.global_gdp_base) if sim_state.global_gdp_base > 0.0 else 1.0
	_kpi_gdp.text = "%s  %s" % [FormatUtil.format_money(sim_state.global_gdp), FormatUtil.format_change(g_ratio)] if g_ratio < 0.995 else FormatUtil.format_money(sim_state.global_gdp)

	var notable: Array = []
	for ev_c in sim_state.event_log:
		if str(ev_c.get("kind", "")) in ["milestone", "collapse", "research", "alert", "outcome", "mutation", "recovery", "combo"]:
			notable.append(ev_c)
	_chart.events = notable
	_chart.set_data(sim_state.snapshots)
	for pair in [[_kpi_inf, "active_pct"], [_kpi_dead, "collapsed_pct"], [_kpi_cure, "research_pct"], [_kpi_gdp, "gdp_pct"]]:
		var sp: _KpiSpark = (pair[0] as Label).get_meta("spark")
		sp.set_series(sim_state.snapshots, str(pair[1]))
	for lb in [_kpi_day, _kpi_nations]:
		((lb as Label).get_meta("spark") as Control).modulate.a = 0.0 # keep the row heights equal

	# Research contributors with sleek ranked cyan consortium bars
	for ch in _research_box.get_children():
		ch.queue_free()
	if sim_state.research_top_contributors.is_empty():
		var l := Label.new()
		l.text = "Nobody has noticed the plague yet, so no one is working on a Cure."
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_research_box.add_child(l)
	else:
		var top_share: float = maxf(0.01, float(sim_state.research_top_contributors[0]["share"]))
		for r_idx in range(sim_state.research_top_contributors.size()):
			var item: Dictionary = sim_state.research_top_contributors[r_idx]
			var share: float = float(item["share"])
			var iv := VBoxContainer.new()
			iv.add_theme_constant_override("separation", 3)
			var ih := HBoxContainer.new()
			ih.add_theme_constant_override("separation", 6)
			var rk := Label.new()
			rk.text = "#%d" % (r_idx + 1)
			rk.custom_minimum_size = Vector2(22, 0)
			rk.add_theme_font_override("font", ThemeFactory.font_mono())
			rk.add_theme_font_size_override("font_size", 10)
			rk.add_theme_color_override("font_color", ThemeFactory.COL_CYAN if r_idx == 0 else ThemeFactory.COL_TEXT_MUTED)
			ih.add_child(rk)
			var nl := Label.new()
			nl.text = str(item["name"])
			nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			nl.clip_text = true
			nl.add_theme_font_size_override("font_size", 12)
			if r_idx == 0:
				nl.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
			ih.add_child(nl)
			var pl := Label.new()
			pl.text = "%.1f%%" % (share * 100.0)
			pl.add_theme_font_override("font", ThemeFactory.font_mono())
			pl.add_theme_font_size_override("font_size", 11)
			pl.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
			ih.add_child(pl)
			iv.add_child(ih)
			var cb := _ConsortiumBar.new()
			cb.frac = clampf(share / maxf(top_share, 0.20), 0.0, 1.0)
			cb.is_lead = (r_idx == 0)
			cb.custom_minimum_size = Vector2(0, 6)
			iv.add_child(cb)
			_research_box.add_child(iv)

	# Biggest economies today, with how far each has fallen
	for ch in _econ_box.get_children():
		ch.queue_free()
	var econ: Array = []
	for r_def in sim_data.regions:
		var rs: Dictionary = sim_state.regions.get(str(r_def["id"]), {})
		if rs.is_empty():
			continue
		var base: float = float(r_def.get("gdp_usd", 0.0))
		econ.append([base * float(rs.get("eco_idx", 1.0)), str(r_def["name"]), float(rs.get("eco_idx", 1.0))])
	econ.sort_custom(func(a, b): return float(a[0]) > float(b[0]))
	for i in range(mini(6, econ.size())):
		var eh := HBoxContainer.new()
		eh.add_theme_constant_override("separation", 8)
		var en := Label.new()
		en.text = str(econ[i][1])
		en.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		en.clip_text = true
		en.add_theme_font_size_override("font_size", 12)
		eh.add_child(en)
		var ev_l := Label.new()
		ev_l.text = FormatUtil.format_money(float(econ[i][0]))
		ev_l.add_theme_font_override("font", ThemeFactory.font_mono())
		ev_l.add_theme_font_size_override("font_size", 11)
		eh.add_child(ev_l)
		var ec := Label.new()
		var idx: float = float(econ[i][2])
		ec.text = FormatUtil.format_change(idx) if absf(idx - 1.0) >= 0.005 else "—"
		ec.custom_minimum_size = Vector2(44, 0)
		ec.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		ec.add_theme_font_override("font", ThemeFactory.font_mono())
		ec.add_theme_font_size_override("font_size", 11)
		ec.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT if idx < 0.995 else ThemeFactory.COL_TEXT_MUTED)
		eh.add_child(ec)
		_econ_box.add_child(eh)

	# Event log (newest first)
	for ch in _events_list.get_children():
		ch.queue_free()
	for ev in _folded_news(sim_state.event_log, 45):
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
		l.text = EraStyle.voice(str(ev["text"]))
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		if EraStyle.get_b("telegram"):
			l.add_theme_font_override("font", ThemeFactory.font_mono())
			l.add_theme_font_size_override("font_size", 11)
		var kind: String = str(ev.get("kind", "ambient"))
		var kc: Color = Color(0.60, 0.58, 0.54)
		if kind in ["alert", "research", "recovery"]: kc = ThemeFactory.COL_CYAN
		elif kind in ["mutation", "ability", "combo"]: kc = ThemeFactory.COL_VIOLET
		elif kind in ["milestone", "economy"]: kc = ThemeFactory.COL_AMBER
		elif kind in ["collapse", "outcome"]: kc = ThemeFactory.COL_CRIMSON_HOT
		elif kind == "response": kc = ThemeFactory.COL_BONE
		# A small coloured tick says what kind of story it is; the text stays calm and readable
		var tick := ColorRect.new()
		tick.color = kc
		tick.custom_minimum_size = Vector2(3, 12)
		tick.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		rh.add_child(tick)
		rh.move_child(tick, 0)
		var important: bool = kind in ["collapse", "milestone", "outcome", "research"]
		l.add_theme_color_override("font_color", Color(0.90, 0.88, 0.84) if important else Color(0.70, 0.68, 0.64))
		rh.add_child(l)
		_events_list.add_child(rh)

	_rebuild_region_rows()


## Newest-first news for the log. A run of border closures (tagged "fold" by SimEngine) becomes one line,
## "Poland, Thailand and Mexico have closed their airports to slow X.", instead of a wall of near-identical rows.
static func _folded_news(entries: Array, max_rows: int) -> Array:
	var out: Array = []
	var i: int = entries.size() - 1
	while i >= 0 and out.size() < max_rows:
		var ev: Dictionary = entries[i]
		var fd: Dictionary = ev.get("fold", {})
		if fd.is_empty():
			out.append(ev)
			i -= 1
			continue
		var who: Array = []
		var j: int = i
		while j >= 0:
			var fj: Dictionary = (entries[j] as Dictionary).get("fold", {})
			if fj.is_empty() or str(fj.get("mode", "")) != str(fd.get("mode", "")):
				break
			who.append(str(fj.get("who", "")))
			j -= 1
		if who.size() < 2:
			out.append(ev)
		else:
			var names: Array = []
			for k in range(who.size()):
				var w: String = who[k]
				names.append(("the" + w.substr(3)) if w.begins_with("The ") else w)
			var shown: Array = names.slice(0, 5 if names.size() > 6 else 6)   # never "and 1 more": just name it
			var list_s: String
			if names.size() > 6:
				list_s = ", ".join(shown) + " and %d more" % (names.size() - 5)
			else:
				list_s = ", ".join(shown.slice(0, shown.size() - 1)) + " and " + str(shown.back())
			var e2: Dictionary = ev.duplicate()
			var line: String = "%s have closed their %s to slow %s." % [list_s, str(fd.get("mode", "borders")), str(fd.get("strain", ""))]
			e2["text"] = line.left(1).to_upper() + line.substr(1)
			out.append(e2)
		i = j
	return out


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
			"stage": int(rs.get("govt_stage", 0)),
			"gates": [
				0 if not bool(r_def["has_air_hub"]) else (1 if bool(rs["air_open"]) else 2),
				0 if not bool(r_def["has_sea_hub"]) else (1 if bool(rs["sea_open"]) else 2),
				0 if (r_def["land_links"] as Array).is_empty() else (1 if bool(rs.get("land_open", true)) else 2),
			],
		})

	rows.sort_custom(func(a, b):
		match _sort_mode:
			"collapsed": return float(a["col_r"]) > float(b["col_r"])
			"response": return float(a["resp"]) > float(b["resp"])
			"name": return str(a["name"]) < str(b["name"])
			_: return float(a["active_abs"]) > float(b["active_abs"])
	)

	var lab_ids: Dictionary = {}
	for lc in sim_state.research_top_contributors:
		lab_ids[str(lc.get("region_id", ""))] = true

	for r in rows:
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, 28)
		ThemeFactory.style_list_row(btn, false, ThemeFactory.COL_CRIMSON)

		var rm := MarginContainer.new()
		rm.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		rm.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rm.add_theme_constant_override("margin_left", 6)
		rm.add_theme_constant_override("margin_right", 8)

		var rh := HBoxContainer.new()
		rh.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rh.add_theme_constant_override("separation", 6)

		var l_nm := Label.new()
		l_nm.text = str(r["name"])
		l_nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l_nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		l_nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_nm.add_theme_font_size_override("font_size", 12)
		rh.add_child(l_nm)

		if lab_ids.has(str(r["id"])):
			var l_lab := Label.new()
			l_lab.text = "LAB"
			l_lab.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			l_lab.add_theme_font_override("font", ThemeFactory.font_mono())
			l_lab.add_theme_font_size_override("font_size", 8)
			l_lab.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
			var lsb := StyleBoxFlat.new()
			lsb.bg_color = Color(0.08, 0.30, 0.40, 0.45)
			lsb.content_margin_left = 4
			lsb.content_margin_right = 4
			lsb.content_margin_top = 1
			lsb.content_margin_bottom = 1
			l_lab.add_theme_stylebox_override("normal", lsb)
			rh.add_child(l_lab)

		var mini_bar := _MiniNationBar.new()
		mini_bar.a_r = float(r["active_r"])
		mini_bar.d_r = float(r["col_r"])
		mini_bar.c_r = float(r["rec_r"])
		mini_bar.custom_minimum_size = Vector2(62, 8)
		mini_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mini_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rh.add_child(mini_bar)

		var l_inf := Label.new()
		l_inf.text = FormatUtil.format_exact_short(float(r["active_abs"]))
		l_inf.custom_minimum_size = Vector2(72, 0)
		l_inf.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l_inf.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_inf.add_theme_font_override("font", ThemeFactory.font_mono())
		l_inf.add_theme_font_size_override("font_size", 11)
		l_inf.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT if float(r["active_abs"]) >= 0.5 else ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l_inf)

		var l_dead := Label.new()
		l_dead.text = FormatUtil.format_pct(float(r["col_r"]))
		l_dead.custom_minimum_size = Vector2(54, 0)
		l_dead.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l_dead.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_dead.add_theme_font_override("font", ThemeFactory.font_mono())
		l_dead.add_theme_font_size_override("font_size", 11)
		l_dead.add_theme_color_override("font_color", Color(0.75, 0.78, 0.82) if float(r["col_r"]) > 0.001 else ThemeFactory.COL_TEXT_MUTED)
		rh.add_child(l_dead)

		# Government: which ways out are shut (air, sea, land: lit and struck through when closed, faint when
		# open, absent when the country has none) over a thin bar of how hard it is responding. A whole column of
		# "SEALED" said almost nothing; this shows which doors are shut. The stage is in the tooltip.
		var g_stage: int = clampi(int(r["stage"]), 0, 7)
		var gates := _GateStrip.new()
		gates.gates = r["gates"]
		gates.resp = float(r["resp"])
		gates.anarchy = g_stage >= 7
		gates.custom_minimum_size = Vector2(68, 18)
		gates.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		gates.mouse_filter = Control.MOUSE_FILTER_PASS
		gates.tooltip_text = "%s  ·  government response %d%%" % [
			str(EraStyle.get_a("stage_short", ["CALM", "WATCH", "HYGIENE", "QUARANT.", "AIR SHUT", "PORTS", "SEALED", "ANARCHY"])[g_stage]),
			int(round(float(r["resp"]) * 100.0))]
		rh.add_child(gates)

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


class _ConsortiumBar extends Control:
	## Sleek glowing cyan Cure consortium contribution bar with subtle specular highlight.
	var frac: float = 0.0
	var is_lead: bool = false

	func _draw() -> void:
		var cy: Color = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.86, 1.0))
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.08), true)
		var fw: float = maxf(2.0, size.x * clampf(frac, 0.0, 1.0))
		draw_rect(Rect2(0, 0, fw, size.y), Color(cy.r, cy.g, cy.b, 0.90 if is_lead else 0.62), true)
		draw_rect(Rect2(0, 0, fw, size.y * 0.42), Color(1, 1, 1, 0.16 if is_lead else 0.10), true)
		draw_rect(Rect2(maxf(0.0, fw - 2.0), 0, minf(2.0, fw), size.y), Color(0.88, 0.99, 1.0, 0.95 if is_lead else 0.65), true)


class _GateStrip extends Control:
	var gates: Array = [0, 0, 0]   # air, sea, land: 0 none, 1 open, 2 shut
	var resp: float = 0.0
	var anarchy: bool = false

	func _draw() -> void:
		var shut_c: Color = ThemeFactory.COL_AMBER
		var open_c: Color = Color(ThemeFactory.COL_TEXT, 0.22)
		var x: float = size.x - 3.0 * 20.0
		for i in range(3):
			var st: int = int(gates[i])
			var c := Vector2(x + 10.0 + float(i) * 20.0, 7.0)
			if st == 0:
				draw_line(c + Vector2(-2, 0), c + Vector2(2, 0), Color(ThemeFactory.COL_TEXT, 0.12), 1.0)
				continue
			var col: Color = (ThemeFactory.COL_CRIMSON_HOT if anarchy else shut_c) if st == 2 else open_c
			match i:
				0:   # a plane, seen from above
					draw_line(c + Vector2(0, -5), c + Vector2(0, 5), col, 1.4, true)
					draw_line(c + Vector2(-5, 0.5), c + Vector2(5, 0.5), col, 1.4, true)
					draw_line(c + Vector2(-2.5, 4.5), c + Vector2(2.5, 4.5), col, 1.2, true)
				1:   # an anchor
					draw_line(c + Vector2(0, -5), c + Vector2(0, 4), col, 1.3, true)
					draw_line(c + Vector2(-2.5, -2.5), c + Vector2(2.5, -2.5), col, 1.2, true)
					draw_arc(c + Vector2(0, 0.5), 4.0, PI * 0.15, PI * 0.85, 8, col, 1.3, true)
				2:   # a barrier
					draw_line(c + Vector2(-5, -2), c + Vector2(5, -2), col, 1.3, true)
					draw_line(c + Vector2(-5, 2), c + Vector2(5, 2), col, 1.3, true)
					draw_line(c + Vector2(-3, -5), c + Vector2(-3, 5), col, 1.2, true)
					draw_line(c + Vector2(3, -5), c + Vector2(3, 5), col, 1.2, true)
			if st == 2:
				draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), Color(1.0, 0.30, 0.22, 0.95), 1.4, true)
		# how hard the government is responding
		var by: float = size.y - 2.0
		draw_rect(Rect2(Vector2(x + 2.0, by), Vector2(56.0, 2.0)), Color(ThemeFactory.COL_TEXT, 0.10), true)
		var rc: Color = ThemeFactory.COL_CRIMSON_HOT if anarchy else ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.86, 1.0))
		draw_rect(Rect2(Vector2(x + 2.0, by), Vector2(56.0 * clampf(resp, 0.0, 1.0), 2.0)), rc, true)


class _MiniNationBar extends Control:
	var a_r: float = 0.0
	var d_r: float = 0.0
	var c_r: float = 0.0

	func _draw() -> void:
		# Healthy base track
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.22, 0.23, 0.24, 0.62), true)
		var x: float = 0.0
		var wd: float = size.x * clampf(d_r, 0.0, 1.0)
		if wd > 0.5:
			# Crisp obsidian-slate dead bar so 99% fallen countries read unmistakably on dark rows
			draw_rect(Rect2(x, 0, wd, size.y), Color(0.50, 0.54, 0.60, 0.95), true)
			x += wd
		var wa: float = size.x * clampf(a_r, 0.0, 1.0)
		if a_r > 0.0 and size.x - x > 0.5:
			wa = maxf(2.0, wa)
			draw_rect(Rect2(x, 0, minf(wa, size.x - x), size.y), ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16)), true)
			x += wa
		var wc: float = size.x * clampf(c_r, 0.0, 1.0)
		if wc > 0.5 and size.x - x > 0.5:
			draw_rect(Rect2(x, 0, minf(wc, size.x - x), size.y), ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.86, 1.0)), true)
		draw_rect(Rect2(0, 0, size.x, size.y * 0.38), Color(1, 1, 1, 0.07), true)


class _KpiSpark extends Control:
	## A small trend line under a headline figure: the whole campaign so far, with the latest point marked.
	var col: Color = Color.WHITE
	var vals: PackedFloat32Array = PackedFloat32Array()

	func set_series(snaps: Array, key: String) -> void:
		vals.resize(0)
		var step: int = maxi(1, snaps.size() / 90)
		for i in range(0, snaps.size(), step):
			vals.append(clampf(float(snaps[i].get(key, 0.0)), 0.0, 1.0))
		if not snaps.is_empty():
			vals.append(clampf(float(snaps[snaps.size() - 1].get(key, 0.0)), 0.0, 1.0))
		queue_redraw()

	func _draw() -> void:
		var n: int = vals.size()
		var h: float = size.y - 3.0
		var w: float = size.x * 0.9
		draw_line(Vector2(0, size.y - 0.5), Vector2(w, size.y - 0.5), Color(0.925, 0.900, 0.855, 0.08), 1.0)
		if n < 2:
			return
		var top: float = 0.0001
		for v in vals:
			top = maxf(top, v)
		var pts := PackedVector2Array()
		for i in range(n):
			pts.append(Vector2(w * float(i) / float(n - 1), 1.5 + h * (1.0 - vals[i] / top)))
		var poly := PackedVector2Array([Vector2(0, size.y)])
		poly.append_array(pts)
		poly.append(Vector2(w, size.y))
		draw_colored_polygon(poly, Color(col.r, col.g, col.b, 0.10))
		draw_polyline(pts, Color(col.r, col.g, col.b, 0.85), 1.3, true)
		draw_circle(pts[n - 1], 2.2, col)
