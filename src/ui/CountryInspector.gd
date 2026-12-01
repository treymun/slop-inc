class_name CountryInspector
extends PanelContainer

## Tactical Country Intelligence Drawer showing population breakdown tiles,
## transit hub status badges, shaded infection curve sparkline, and connected corridor jumps.

signal closed
signal focus_requested(region_id: String)

var sim_data: SimData
var current_region_id: String = ""

var _title: Label
var _meta: Label
var _val_pop: Label
var _val_active: Label
var _val_collapsed: Label
var _val_recovered: Label
var _lbl_reports: Label
var _lbl_response: Label
var _bar_response: ProgressBar
var _stacked_bar: _StackedPopBar
var _sparkline: _SparklineControl
var _corr_air: Dictionary = {}
var _corr_sea: Dictionary = {}
var _corr_land: Dictionary = {}
var _links_box: HFlowContainer
var _events_lbl: Label


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 14))
	custom_minimum_size = Vector2(368, 0)
	_build_ui()
	visible = false


func _build_ui() -> void:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 9)
	add_child(v)

	# Header row
	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 6)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 0)
	_title = Label.new()
	_title.text = "COUNTRY"
	_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_title.add_theme_font_size_override("font_size", 24)
	tv.add_child(_title)
	_meta = Label.new()
	_meta.add_theme_font_override("font", ThemeFactory.font_mono())
	_meta.add_theme_font_size_override("font_size", 10)
	_meta.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_meta)
	hdr.add_child(tv)

	var btn_focus := Button.new()
	btn_focus.text = "CENTER"
	btn_focus.custom_minimum_size = Vector2(68, 28)
	btn_focus.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(btn_focus, 11)
	btn_focus.pressed.connect(func():
		if current_region_id != "":
			focus_requested.emit(current_region_id)
	)
	hdr.add_child(btn_focus)

	var btn_x := Button.new()
	btn_x.text = "✕"
	btn_x.custom_minimum_size = Vector2(28, 28)
	btn_x.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(btn_x, 12)
	btn_x.pressed.connect(func():
		visible = false
		closed.emit()
	)
	hdr.add_child(btn_x)
	v.add_child(hdr)

	# Stacked Population Bar
	_stacked_bar = _StackedPopBar.new()
	_stacked_bar.custom_minimum_size = Vector2(0, 12)
	v.add_child(_stacked_bar)

	# 2x2 Recessed Micro-Telemetry Tiles (Zero raw padded printf strings!)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	_val_pop = _make_stat_tile(grid, "POPULATION", ThemeFactory.COL_TEXT)
	_val_active = _make_stat_tile(grid, "INFECTED", ThemeFactory.COL_CRIMSON_HOT)
	_val_collapsed = _make_stat_tile(grid, "DEAD", Color(0.76, 0.80, 0.84))
	_val_recovered = _make_stat_tile(grid, "CURED", ThemeFactory.COL_CYAN)
	v.add_child(grid)

	_lbl_reports = Label.new()
	_lbl_reports.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_reports.add_theme_font_size_override("font_size", 11)
	_lbl_reports.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(_lbl_reports)

	# Government Alert Bar
	var resp_h := HBoxContainer.new()
	var rh_l := Label.new()
	rh_l.text = "GOVERNMENT RESPONSE"
	rh_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rh_l.add_theme_font_override("font", ThemeFactory.font_mono())
	rh_l.add_theme_font_size_override("font_size", 10)
	rh_l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	resp_h.add_child(rh_l)
	_lbl_response = Label.new()
	_lbl_response.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_response.add_theme_font_size_override("font_size", 11)
	_lbl_response.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	resp_h.add_child(_lbl_response)
	v.add_child(resp_h)

	_bar_response = ProgressBar.new()
	_bar_response.max_value = 100.0
	_bar_response.show_percentage = false
	_bar_response.custom_minimum_size = Vector2(0, 7)
	v.add_child(_bar_response)

	# Recessed Transit Hub Status Badges
	var ch := HBoxContainer.new()
	ch.add_theme_constant_override("separation", 6)
	_corr_air = _make_badge(ch, "AIR")
	_corr_sea = _make_badge(ch, "SEA")
	_corr_land = _make_badge(ch, "LAND")
	v.add_child(ch)

	# Shaded Area Infection Curve
	v.add_child(ThemeFactory.make_section_header("INFECTION CURVE", ThemeFactory.COL_CRIMSON))
	_sparkline = _SparklineControl.new()
	_sparkline.custom_minimum_size = Vector2(0, 58)
	v.add_child(_sparkline)

	# Connected Transit Routes
	v.add_child(ThemeFactory.make_section_header("TRANSIT CORRIDORS", ThemeFactory.COL_TEXT_MUTED))
	_links_box = HFlowContainer.new()
	_links_box.add_theme_constant_override("h_separation", 5)
	_links_box.add_theme_constant_override("v_separation", 5)
	v.add_child(_links_box)

	# Latest Regional Bulletin
	var ev_well := PanelContainer.new()
	ev_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(10, 7))
	_events_lbl = Label.new()
	_events_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_events_lbl.add_theme_font_size_override("font_size", 11)
	_events_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	ev_well.add_child(_events_lbl)
	v.add_child(ev_well)


func _make_stat_tile(parent: Control, label_s: String, col: Color) -> Label:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(10, 6))
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 0)
	var hl := Label.new()
	hl.text = label_s
	hl.add_theme_font_override("font", ThemeFactory.font_mono())
	hl.add_theme_font_size_override("font_size", 9)
	hl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(hl)
	var vl := Label.new()
	vl.text = "0"
	vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
	vl.add_theme_font_size_override("font_size", 18)
	vl.add_theme_color_override("font_color", col)
	tv.add_child(vl)
	p.add_child(tv)
	parent.add_child(p)
	return vl


func _make_badge(parent: Control, tag: String) -> Dictionary:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(6, 5))
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 5)
	var dot := ColorRect.new()
	dot.custom_minimum_size = Vector2(6, 6)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(dot)
	var l := Label.new()
	l.text = tag
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 10)
	h.add_child(l)
	p.add_child(h)
	parent.add_child(p)
	return {"dot": dot, "lbl": l}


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
	var isl_tag: String = "  •  ISLAND" if bool(r_def["is_island"]) else ""
	var infra_pct: int = int(round(float(r_def["infrastructure"]) * 100.0))
	var tier_s: String = "WEALTHY" if infra_pct >= 72 else ("DEVELOPING" if infra_pct >= 42 else "RURAL")
	_meta.text = "%s  •  %s  •  %s (%d%%)%s" % [
		str(r_def["continent"]).to_upper(),
		FormatUtil.climate_label(str(r_def["climate"])).to_upper(),
		tier_s,
		infra_pct,
		isl_tag,
	]

	var pop: float = maxf(1.0, float(rs["pop"]))
	var act: float = float(rs["active"])
	var col: float = float(rs["collapsed"])
	var rec: float = float(rs["recovered"])
	_stacked_bar.set_ratios(act / pop, col / pop, rec / pop)

	_val_pop.text = FormatUtil.format_pop(pop)
	_val_active.text = FormatUtil.format_exact_short(act)
	_val_collapsed.text = FormatUtil.format_exact_short(col)
	_val_recovered.text = FormatUtil.format_exact_short(rec)
	_lbl_reports.text = "Healthy: %s   •   Infected Share: %s" % [FormatUtil.format_exact_short(float(rs["unexposed"])), FormatUtil.format_pct(act / pop)]

	var resp: float = float(rs["response_level"]) * 100.0
	var g_stage: int = int(rs.get("govt_stage", 0))
	var stage_names: Array[String] = ["NORMAL", "HEALTH WATCH", "HYGIENE DRIVE", "QUARANTINES", "AIRPORTS SHUT", "PORTS SHUT", "BORDERS SEALED", "ANARCHY"]
	var g_label: String = stage_names[clampi(g_stage, 0, stage_names.size() - 1)]
	_lbl_response.text = "%s  (%d%%)" % [g_label, int(round(resp))]
	if g_stage >= 7:
		_lbl_response.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	elif g_stage >= 4:
		_lbl_response.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	else:
		_lbl_response.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	_bar_response.value = resp

	_set_badge(_corr_air, "AIR", bool(r_def["has_air_hub"]), bool(rs["air_open"]))
	_set_badge(_corr_sea, "SEA", bool(r_def["has_sea_hub"]), bool(rs["sea_open"]))
	_set_badge(_corr_land, "LAND", not bool(r_def["is_island"]), bool(rs["land_open"]))

	_sparkline.set_values(rs.get("history_active", []))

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

	var latest: String = "No local bulletins logged yet."
	for i in range(sim_state.event_log.size() - 1, -1, -1):
		var ev: Dictionary = sim_state.event_log[i]
		if str(ev.get("region_id", "")) == current_region_id:
			latest = "Day %d — %s" % [int(ev["day"]), str(ev["text"])]
			break
	_events_lbl.text = latest


func _set_badge(b: Dictionary, tag: String, has_hub: bool, is_open: bool) -> void:
	var dot: ColorRect = b["dot"]
	var lbl: Label = b["lbl"]
	if not has_hub:
		lbl.text = "%s N/A" % tag
		dot.color = Color(0.32, 0.36, 0.42)
		lbl.add_theme_color_override("font_color", Color(0.45, 0.49, 0.55))
	elif is_open:
		lbl.text = "%s OPEN" % tag
		dot.color = ThemeFactory.COL_EMERALD
		lbl.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	else:
		lbl.text = "%s SHUT" % tag
		dot.color = ThemeFactory.COL_CRIMSON_HOT
		lbl.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)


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
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.30, 0.34, 0.39, 0.90), true)
		var x: float = 0.0
		var w_c: float = size.x * c_r
		if w_c > 0.5:
			draw_rect(Rect2(x, 0, w_c, size.y), Color(0.06, 0.07, 0.09, 1.0), true)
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
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_PANEL_WELL, true)
		# Subtle horizontal gridlines
		for i in range(1, 4):
			var gy: float = size.y * float(i) * 0.25
			draw_line(Vector2(2, gy), Vector2(size.x - 2, gy), Color(0.22, 0.25, 0.30, 0.28), 1.0)
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_BORDER, false, 1.0)
		if vals.size() < 2:
			return
		var pts := PackedVector2Array()
		var poly := PackedVector2Array()
		var n: int = vals.size()
		for i in range(n):
			var x: float = 4.0 + (size.x - 8.0) * (float(i) / float(n - 1))
			var v: float = clampf(float(vals[i]), 0.0, 1.0)
			var y: float = size.y - 4.0 - (size.y - 10.0) * v
			pts.append(Vector2(x, y))
		poly.append(Vector2(pts[0].x, size.y - 2.0))
		for pt in pts:
			poly.append(pt)
		poly.append(Vector2(pts[pts.size() - 1].x, size.y - 2.0))
		draw_colored_polygon(poly, Color(0.92, 0.18, 0.18, 0.20))
		draw_polyline(pts, ThemeFactory.COL_CRIMSON_HOT, 2.0, true)
		draw_circle(pts[pts.size() - 1], 3.2, Color.WHITE)
