class_name CountryInspector
extends PanelContainer

## Slide-in Country Information Drawer showing synthetic regional telemetry,
## corridor availability, bio-response posture, active trend sparkline, and jump links.

signal closed
signal focus_requested(region_id: String)

var sim_data: SimData
var current_region_id: String = ""

var _title: Label
var _meta: Label
var _lbl_pop: Label
var _lbl_active: Label
var _lbl_collapsed: Label
var _lbl_recovered: Label
var _lbl_reports: Label
var _lbl_response: Label
var _bar_response: ProgressBar
var _stacked_bar: _StackedPopBar
var _sparkline: _SparklineControl
var _corr_air: Label
var _corr_sea: Label
var _corr_land: Label
var _links_box: HFlowContainer
var _events_lbl: Label


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 6, 1, 16, 14))
	custom_minimum_size = Vector2(360, 0)
	_build_ui()
	visible = false


func _build_ui() -> void:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	add_child(v)

	# Header row
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 0)
	_title = Label.new()
	_title.text = "REGION"
	_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_title.add_theme_font_size_override("font_size", 22)
	tv.add_child(_title)
	_meta = Label.new()
	_meta.add_theme_font_size_override("font_size", 12)
	_meta.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_meta)
	hdr.add_child(tv)

	var btn_focus := Button.new()
	btn_focus.text = "FOCUS"
	ThemeFactory.style_ghost_button(btn_focus, 12)
	btn_focus.pressed.connect(func():
		if current_region_id != "":
			focus_requested.emit(current_region_id)
	)
	hdr.add_child(btn_focus)

	var btn_x := Button.new()
	btn_x.text = "✕"
	ThemeFactory.style_ghost_button(btn_x, 12)
	btn_x.pressed.connect(func():
		visible = false
		closed.emit()
	)
	hdr.add_child(btn_x)
	v.add_child(hdr)

	# Stacked Synthetic Population Bar
	_stacked_bar = _StackedPopBar.new()
	_stacked_bar.custom_minimum_size = Vector2(0, 14)
	v.add_child(_stacked_bar)

	# 2x2 Telemetry Grid
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 4)
	_lbl_pop = _make_stat_lbl(grid, "Population", ThemeFactory.COL_TEXT)
	_lbl_active = _make_stat_lbl(grid, "Infected", ThemeFactory.COL_CRIMSON_HOT)
	_lbl_collapsed = _make_stat_lbl(grid, "Dead", Color(0.75, 0.78, 0.82))
	_lbl_recovered = _make_stat_lbl(grid, "Cured", ThemeFactory.COL_CYAN)
	v.add_child(grid)

	_lbl_reports = Label.new()
	_lbl_reports.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_reports.add_theme_font_size_override("font_size", 11)
	_lbl_reports.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(_lbl_reports)

	# Response Posture Bar
	_lbl_response = Label.new()
	_lbl_response.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_response.add_theme_font_size_override("font_size", 11)
	_lbl_response.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	v.add_child(_lbl_response)

	_bar_response = ProgressBar.new()
	_bar_response.max_value = 100.0
	_bar_response.show_percentage = false
	_bar_response.custom_minimum_size = Vector2(0, 8)
	v.add_child(_bar_response)

	# Fictional Corridor Status Pills
	var ch := HBoxContainer.new()
	ch.add_theme_constant_override("separation", 8)
	_corr_air = _make_pill(ch, "AIR")
	_corr_sea = _make_pill(ch, "SEA")
	_corr_land = _make_pill(ch, "LAND")
	v.add_child(ch)

	# Sparkline trend
	var sl_hdr := Label.new()
	sl_hdr.text = "ACTIVE INTENSITY TREND"
	sl_hdr.add_theme_font_override("font", ThemeFactory.font_mono())
	sl_hdr.add_theme_font_size_override("font_size", 10)
	sl_hdr.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(sl_hdr)

	_sparkline = _SparklineControl.new()
	_sparkline.custom_minimum_size = Vector2(0, 56)
	v.add_child(_sparkline)

	# Corridor Quick-Links
	var lk_hdr := Label.new()
	lk_hdr.text = "CONNECTED FICTIONAL CORRIDORS"
	lk_hdr.add_theme_font_override("font", ThemeFactory.font_mono())
	lk_hdr.add_theme_font_size_override("font_size", 10)
	lk_hdr.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(lk_hdr)

	_links_box = HFlowContainer.new()
	_links_box.add_theme_constant_override("h_separation", 5)
	_links_box.add_theme_constant_override("v_separation", 4)
	v.add_child(_links_box)

	# Recent local event
	_events_lbl = Label.new()
	_events_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_events_lbl.add_theme_font_size_override("font_size", 12)
	_events_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(_events_lbl)


func _make_stat_lbl(parent: Control, prefix: String, col: Color) -> Label:
	var l := Label.new()
	l.text = prefix + ": 0"
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 12)
	l.add_theme_color_override("font_color", col)
	parent.add_child(l)
	return l


func _make_pill(parent: Control, txt: String) -> Label:
	var l := Label.new()
	l.text = txt
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 11)
	parent.add_child(l)
	return l


func show_region(region_id: String, sim_state: SimState) -> void:
	if region_id == "" or not sim_data.region_by_id.has(region_id):
		visible = false
		return
	current_region_id = region_id
	visible = true
	refresh(sim_state)


func refresh(sim_state: SimState) -> void:
	if not visible or current_region_id == "" or sim_state == null:
		return
	var r_def: Dictionary = sim_data.region_by_id.get(current_region_id, {})
	var rs: Dictionary = sim_state.regions.get(current_region_id, {})
	if r_def.is_empty() or rs.is_empty():
		return

	_title.text = str(r_def["name"]).to_upper()
	var isl_tag: String = " • ISLAND" if bool(r_def["is_island"]) else ""
	_meta.text = "%s • %s • Infra %d%%%s" % [
		str(r_def["continent"]),
		FormatUtil.climate_label(str(r_def["climate"])),
		int(round(float(r_def["infrastructure"]) * 100.0)),
		isl_tag,
	]

	var pop: float = maxf(1.0, float(rs["pop"]))
	var act: float = float(rs["active"])
	var col: float = float(rs["collapsed"])
	var rec: float = float(rs["recovered"])
	_stacked_bar.set_ratios(act / pop, col / pop, rec / pop)

	_lbl_pop.text = "POP:      %s" % FormatUtil.format_pop(pop)
	_lbl_active.text = "INFECTED: %s" % FormatUtil.format_exact_short(act)
	_lbl_collapsed.text = "DEAD:     %s" % FormatUtil.format_exact_short(col)
	_lbl_recovered.text = "CURED:    %s" % FormatUtil.format_exact_short(rec)
	_lbl_reports.text = "Healthy: %s  •  Infected Share: %s" % [FormatUtil.format_exact_short(float(rs["unexposed"])), FormatUtil.format_pct(act / pop)]

	var resp: float = float(rs["response_level"]) * 100.0
	_lbl_response.text = "GOVERNMENT ALERT & RESPONSE: %d%%" % int(round(resp))
	_bar_response.value = resp

	_set_corr_lbl(_corr_air, "AIR", bool(r_def["has_air_hub"]), bool(rs["air_open"]))
	_set_corr_lbl(_corr_sea, "SEA", bool(r_def["has_sea_hub"]), bool(rs["sea_open"]))
	_set_corr_lbl(_corr_land, "LAND", not bool(r_def["is_island"]), bool(rs["land_open"]))

	_sparkline.set_values(rs.get("history_active", []))

	# Rebuild corridor buttons only if region changed
	if _links_box.get_meta("rid", "") != current_region_id:
		_links_box.set_meta("rid", current_region_id)
		for ch in _links_box.get_children():
			ch.queue_free()
		var seen: Dictionary = {}
		var all_links: Array = []
		for lid in r_def["air_links"] + r_def["sea_links"] + r_def["land_links"]:
			if not seen.has(lid):
				seen[lid] = true
				all_links.append(lid)
		for i in range(mini(8, all_links.size())):
			var lid: String = str(all_links[i])
			var b := Button.new()
			b.text = str(sim_data.region_by_id[lid]["name"])
			ThemeFactory.style_ghost_button(b, 11)
			b.pressed.connect(func(): focus_requested.emit(lid))
			_links_box.add_child(b)

	# Latest local event
	var latest: String = "No regional bulletins logged yet."
	for i in range(sim_state.event_log.size() - 1, -1, -1):
		var ev: Dictionary = sim_state.event_log[i]
		if str(ev.get("region_id", "")) == current_region_id:
			latest = "Day %d: %s" % [int(ev["day"]), str(ev["text"])]
			break
	_events_lbl.text = latest


func _set_corr_lbl(lbl: Label, tag: String, has_hub: bool, is_open: bool) -> void:
	if not has_hub:
		lbl.text = "%s: NONE" % tag
		lbl.add_theme_color_override("font_color", Color(0.42, 0.50, 0.56))
	elif is_open:
		lbl.text = "%s: OPEN" % tag
		lbl.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	else:
		lbl.text = "%s: RESTRICTED" % tag
		lbl.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON)


class _StackedPopBar extends Control:
	var a_r: float = 0.0
	var c_r: float = 0.0
	var r_r: float = 0.0

	func set_ratios(active: float, collapsed: float, recovered: float) -> void:
		a_r = clampf(active, 0.0, 1.0)
		c_r = clampf(collapsed, 0.0, 1.0)
		r_r = clampf(recovered, 0.0, 1.0)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.36, 0.42, 0.48, 0.85), true)
		var x: float = 0.0
		var w_c: float = size.x * c_r
		if w_c > 0.5:
			draw_rect(Rect2(x, 0, w_c, size.y), Color(0.08, 0.09, 0.11, 1.0), true)
			x += w_c
		var w_a: float = size.x * a_r
		if a_r > 0.0:
			draw_rect(Rect2(x, 0, maxf(2.0, w_a), size.y), ThemeFactory.COL_CRIMSON_HOT, true)
			x += w_a
		var w_r: float = size.x * r_r
		if w_r > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), size.y), ThemeFactory.COL_CYAN, true)
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_BORDER, false, 1.0)


class _SparklineControl extends Control:
	var vals: Array = []

	func set_values(arr: Array) -> void:
		vals = arr
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.06, 0.09, 0.9), true)
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_BORDER, false, 1.0)
		if vals.size() < 2:
			return
		var pts := PackedVector2Array()
		var n: int = vals.size()
		for i in range(n):
			var x: float = 4.0 + (size.x - 8.0) * (float(i) / float(n - 1))
			var v: float = clampf(float(vals[i]), 0.0, 1.0)
			var y: float = size.y - 4.0 - (size.y - 8.0) * v
			pts.append(Vector2(x, y))
		draw_polyline(pts, ThemeFactory.COL_AMBER, 2.0, true)
