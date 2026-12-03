class_name CountryInspector
extends PanelContainer

## Tactical Country Intelligence Drawer showing population breakdown tiles,
## plain-language status tags (government, travel, hospitals), the economy and a shaded infection curve.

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
var _portrait: Control
var _portrait_tex: TextureRect
var _portrait_mat: ShaderMaterial
var _portrait_id: String = ""
var _val_gdp: Label
var _lbl_gdp_change: Label
var _lbl_gdp_note: Label
var _stacked_bar: _StackedPopBar
var _sparkline: _SparklineControl
var _spark_hdr: Control = null
var _tag_govt: Dictionary = {}
var _tag_travel: Dictionary = {}
var _tag_hosp: Dictionary = {}
var _events_lbl: Label
var _state_rule: ColorRect
var _stamp: Label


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

	# Portrait header: rendered night view of the country, live-tinted by its state, title over it
	_portrait = Control.new()
	_portrait.custom_minimum_size = Vector2(0, 158)
	_portrait.clip_contents = true
	_portrait_tex = TextureRect.new()
	_portrait_tex.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_portrait_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_portrait_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait_mat = ShaderMaterial.new()
	_portrait_mat.shader = load("res://assets/shaders/country_portrait.gdshader")
	_portrait_tex.material = _portrait_mat
	_portrait.add_child(_portrait_tex)
	var frame := Panel.new()
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var frame_sb := StyleBoxFlat.new()
	frame_sb.bg_color = Color(0, 0, 0, 0)
	frame_sb.border_color = Color(0.925, 0.900, 0.855, 0.14)
	frame_sb.set_border_width_all(0)   # the picture bleeds to the panel edge; no box around it
	if ThemeFactory._skin() == "e1919":
		frame_sb.set_border_width_all(1)
		frame_sb.border_color = Color(ThemeFactory.COL_BORDER_BRIGHT, 0.5)
	frame.add_theme_stylebox_override("panel", frame_sb)
	_portrait.add_child(frame)
	# State rule along the bottom edge, and a dossier stamp in the top-left corner
	_state_rule = ColorRect.new()
	_state_rule.anchor_top = 1.0
	_state_rule.anchor_bottom = 1.0
	_state_rule.anchor_right = 1.0
	_state_rule.offset_top = -2
	_state_rule.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait.add_child(_state_rule)
	_stamp = Label.new()
	_stamp.position = Vector2(10, 9)
	_stamp.add_theme_font_override("font", ThemeFactory.font_caps())
	_stamp.add_theme_font_size_override("font_size", 10)
	_stamp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stamp_sb := StyleBoxFlat.new()
	stamp_sb.bg_color = Color(0.03, 0.03, 0.035, 0.70)
	stamp_sb.set_border_width_all(1 if ThemeFactory._skin() == "e1919" else 0)
	stamp_sb.content_margin_left = 6
	stamp_sb.content_margin_right = 6
	if ThemeFactory._skin() == "modern":
		stamp_sb.set_corner_radius_all(999)
		stamp_sb.content_margin_left = 9
		stamp_sb.content_margin_right = 9
	stamp_sb.content_margin_top = 2
	stamp_sb.content_margin_bottom = 2
	_stamp.add_theme_stylebox_override("normal", stamp_sb)
	_portrait.add_child(_stamp)

	var tv := VBoxContainer.new()
	tv.anchor_left = 0.0
	tv.anchor_right = 1.0
	tv.anchor_top = 1.0
	tv.anchor_bottom = 1.0
	tv.offset_left = 12
	tv.offset_right = -12
	tv.offset_top = -62
	tv.offset_bottom = -8
	tv.grow_vertical = Control.GROW_DIRECTION_BEGIN
	tv.alignment = BoxContainer.ALIGNMENT_END
	tv.add_theme_constant_override("separation", 0)
	tv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title = Label.new()
	_title.text = "COUNTRY"
	_title.clip_text = true
	_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_title.add_theme_font_size_override("font_size", 26)
	_title.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_title.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	_title.add_theme_constant_override("shadow_offset_y", 2)
	tv.add_child(_title)
	_meta = Label.new()
	_meta.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_meta.add_theme_font_override("font", ThemeFactory.font_caps())
	_meta.add_theme_font_size_override("font_size", 10)
	_meta.add_theme_color_override("font_color", Color(0.86, 0.84, 0.80, 0.85))
	tv.add_child(_meta)
	_portrait.add_child(tv)

	var btns := HBoxContainer.new()
	btns.anchor_left = 1.0
	btns.anchor_right = 1.0
	btns.offset_left = -112
	btns.offset_right = -8
	btns.offset_top = 8
	btns.offset_bottom = 36
	btns.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	btns.alignment = BoxContainer.ALIGNMENT_END
	btns.add_theme_constant_override("separation", 4)
	var btn_focus := Button.new()
	btn_focus.text = "CENTRE"
	btn_focus.custom_minimum_size = Vector2(68, 26)
	ThemeFactory.style_ghost_button(btn_focus, 10)
	btn_focus.add_theme_stylebox_override("normal", _over_photo_style())
	btn_focus.pressed.connect(func():
		if current_region_id != "":
			focus_requested.emit(current_region_id)
	)
	btns.add_child(btn_focus)
	var btn_x := Button.new()
	btn_x.text = "✕"
	btn_x.custom_minimum_size = Vector2(26, 26)
	ThemeFactory.style_ghost_button(btn_x, 11)
	btn_x.add_theme_stylebox_override("normal", _over_photo_style())
	btn_x.pressed.connect(func():
		visible = false
		closed.emit()
	)
	btns.add_child(btn_x)
	_portrait.add_child(btns)
	v.add_child(_portrait)

	# Stacked Population Bar
	_stacked_bar = _StackedPopBar.new()
	_stacked_bar.custom_minimum_size = Vector2(0, 12)
	v.add_child(_stacked_bar)

	# 2x2 Recessed Micro-Telemetry Tiles (Zero raw padded printf strings!)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 2)
	_val_pop = _make_stat_tile(grid, "POPULATION", ThemeFactory.COL_TEXT)
	_val_active = _make_stat_tile(grid, "INFECTED", ThemeFactory.COL_CRIMSON_HOT)
	_val_collapsed = _make_stat_tile(grid, "DEAD", Color(0.76, 0.80, 0.84))
	_val_recovered = _make_stat_tile(grid, "RECOVERED", ThemeFactory.COL_CYAN)
	v.add_child(grid)

	# Economy: real GDP, falling as the country sickens, closes up and dies
	var eco := PanelContainer.new()
	eco.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(0, 6))
	var eh := HBoxContainer.new()
	eh.add_theme_constant_override("separation", 8)
	var el := VBoxContainer.new()
	el.add_theme_constant_override("separation", ThemeFactory.fig_gap())
	el.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var eh_l := Label.new()
	eh_l.text = "ECONOMY"
	eh_l.add_theme_font_override("font", ThemeFactory.font_mono())
	eh_l.add_theme_font_size_override("font_size", 9)
	eh_l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	el.add_child(eh_l)
	_val_gdp = Label.new()
	_val_gdp.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_val_gdp.add_theme_font_size_override("font_size", 20)
	_val_gdp.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	el.add_child(_val_gdp)
	eh.add_child(el)
	var er := VBoxContainer.new()
	er.add_theme_constant_override("separation", 0)
	er.alignment = BoxContainer.ALIGNMENT_CENTER
	_lbl_gdp_change = Label.new()
	_lbl_gdp_change.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lbl_gdp_change.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_lbl_gdp_change.add_theme_font_size_override("font_size", 18)
	er.add_child(_lbl_gdp_change)
	_lbl_gdp_note = Label.new()
	_lbl_gdp_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lbl_gdp_note.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_gdp_note.add_theme_font_size_override("font_size", 9)
	_lbl_gdp_note.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	er.add_child(_lbl_gdp_note)
	eh.add_child(er)
	eco.add_child(eh)
	v.add_child(eco)

	# One row of plain-language status tags: what the government is doing, travel, hospitals
	var tags := HBoxContainer.new()
	tags.add_theme_constant_override("separation", 6)
	_tag_govt = _make_tag(tags)
	_tag_travel = _make_tag(tags)
	_tag_hosp = _make_tag(tags)
	v.add_child(tags)

	# Shaded Area Infection Curve
	_spark_hdr = ThemeFactory.make_section_header("INFECTED  ·  ECONOMY", ThemeFactory.COL_CRIMSON)
	v.add_child(_spark_hdr)
	_sparkline = _SparklineControl.new()
	_sparkline.custom_minimum_size = Vector2(0, 58)
	v.add_child(_sparkline)

	# Latest Regional Bulletin
	var ev_well := PanelContainer.new()
	ev_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(10, 7))
	_events_lbl = Label.new()
	_events_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_events_lbl.add_theme_font_size_override("font_size", 11)
	_events_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	ev_well.add_child(_events_lbl)
	v.add_child(ev_well)


## Dark backing for the small buttons that sit on the country picture (a pill in the modern skin).
func _over_photo_style() -> StyleBoxFlat:
	var sb := ThemeFactory.make_button_style(Color(0.03, 0.03, 0.035, 0.66), Color(0.925, 0.900, 0.855, 0.22), 0, 1 if ThemeFactory.skin == "e1919" else 0)
	if ThemeFactory.skin == "modern":
		sb.set_corner_radius_all(999)
	return sb


func _make_stat_tile(parent: Control, label_s: String, col: Color) -> Label:
	# an unboxed figure: hairline above, small label, big number
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(0, 6))
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", ThemeFactory.fig_gap())
	var hr := HBoxContainer.new()
	var hl := Label.new()
	hl.text = label_s
	hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hl.add_theme_font_override("font", ThemeFactory.font_mono())
	hl.add_theme_font_size_override("font_size", 9)
	hl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	hr.add_child(hl)
	var nl := Label.new()
	nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	nl.add_theme_font_override("font", ThemeFactory.font_mono())
	nl.add_theme_font_size_override("font_size", 9)
	nl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	hr.add_child(nl)
	tv.add_child(hr)
	var vl := Label.new()
	vl.text = "0"
	vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
	vl.add_theme_font_size_override("font_size", 21)
	vl.add_theme_color_override("font_color", col)
	vl.set_meta("note", nl)
	tv.add_child(vl)
	p.add_child(tv)
	parent.add_child(p)
	return vl


func _make_tag(parent: Control) -> Dictionary:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var sb := ThemeFactory.make_well_style(6, 4)
	if ThemeFactory.skin == "modern":
		sb.set_corner_radius_all(999)
	p.add_theme_stylebox_override("panel", sb)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 5)
	var dot := ColorRect.new()
	dot.custom_minimum_size = Vector2(6, 6)
	dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(dot)
	var l := Label.new()
	l.add_theme_font_override("font", ThemeFactory.font_caps())
	l.add_theme_font_size_override("font_size", 10)
	h.add_child(l)
	p.add_child(h)
	parent.add_child(p)
	return {"dot": dot, "lbl": l, "sb": sb, "panel": p}


func _set_tag(t: Dictionary, text: String, col: Color, tip: String) -> void:
	var lbl: Label = t["lbl"]
	if lbl.text == text and t.get("col", Color.BLACK) == col:
		return
	t["col"] = col
	lbl.text = text
	lbl.add_theme_color_override("font_color", col)
	(t["dot"] as ColorRect).color = col
	var sb: StyleBoxFlat = t["sb"]
	sb.bg_color = Color(col.r, col.g, col.b, 0.11)   # the chip takes a tint of its state colour
	sb.border_color = Color(col.r, col.g, col.b, 0.35)
	(t["panel"] as Control).tooltip_text = tip


func show_region(region_id: String, sim_state: SimState) -> void:
	if region_id == "" or not sim_data.region_by_id.has(region_id):
		visible = false
		return
	current_region_id = region_id
	if not visible:
		visible = true
		ThemeFactory.slide_in(self)
	refresh(sim_state)


func refresh(sim_state: SimState) -> void:
	if not visible or current_region_id == "" or sim_state == null:
		return
	var r_def: Dictionary = sim_data.region_by_id.get(current_region_id, {})
	var rs: Dictionary = sim_state.regions.get(current_region_id, {})
	if r_def.is_empty() or rs.is_empty():
		return

	_title.text = str(r_def["name"]).to_upper()
	var f_t: Font = ThemeFactory.font_display_bold()
	var fs_t: int = 26
	var max_tw: float = maxf(200.0, custom_minimum_size.x - 56.0)
	while fs_t > 16 and f_t.get_string_size(_title.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs_t).x > max_tw:
		fs_t -= 1
	_title.add_theme_font_size_override("font_size", fs_t)
	var isl_tag: String = "  ·  ISLAND" if bool(r_def["is_island"]) else ""
	var infra_pct: int = int(round(float(r_def["infrastructure"]) * 100.0))
	var tiers: Array = EraStyle.get_a("tiers", ["Wealthy", "Balanced", "Developing"])
	var cuts: Array = EraStyle.get_a("tier_cut", [72, 42])
	var tier_s: String = (str(tiers[0]) if infra_pct >= int(cuts[0]) else (str(tiers[1]) if infra_pct >= int(cuts[1]) else str(tiers[2]))).to_upper()
	var bloc: Dictionary = SimData.get_shared().bloc_of.get(current_region_id, {})
	var bloc_s: String = ("  ·  " + str(bloc["name"]).to_upper()) if not bloc.is_empty() else ""
	_meta.text = "%s  ·  %s  ·  %s%s%s" % [
		str(r_def["continent"]).to_upper(),
		FormatUtil.climate_label(str(r_def["climate"])).to_upper(),
		tier_s,
		isl_tag,
		bloc_s,
	]
	if r_def.has("member_names"):
		# Island groups and folded micro-states: say which countries are inside
		_meta.text = "%s  ·  %s" % [str(r_def["continent"]).to_upper(), ", ".join(PackedStringArray(r_def["member_names"])).to_upper()]

	var pop: float = maxf(1.0, float(rs["pop"]))
	var act: float = float(rs["active"])
	var col: float = float(rs["collapsed"])
	var rec: float = float(rs["recovered"])
	_stacked_bar.set_ratios(act / pop, col / pop, rec / pop)

	# Portrait: load once per country, then feed it the live state
	if _portrait_id != current_region_id:
		_portrait_id = current_region_id
		var pth: String = sim_data.portrait_path(current_region_id)
		_portrait_tex.texture = load(pth) if pth != "" else null
		var mpth: String = sim_data.portrait_path(current_region_id, "_lights.png")
		var has_m: bool = mpth != ""
		_portrait_mat.set_shader_parameter("lights_tex", load(mpth) if has_m else null)
		_portrait_mat.set_shader_parameter("has_mask", 1.0 if has_m else 0.0)
	_portrait_mat.set_shader_parameter("infected", clampf(log(1.0 + act / pop * 300.0) / log(301.0), 0.0, 1.0) if act >= 1.0 else 0.0)
	_portrait_mat.set_shader_parameter("dead", col / pop)
	_portrait_mat.set_shader_parameter("cured", (rec / pop) if sim_state.research_deployed else 0.0)
	_portrait_mat.set_shader_parameter("anarchy", 1.0 if int(rs.get("govt_stage", 0)) >= 7 else 0.0)
	_portrait_mat.set_shader_parameter("motion", 0.0 if bool(GameState.settings.get("reduced_motion", false)) else 1.0)

	# Dossier stamp and state rule
	var st_s: String = "NO CASES"
	var st_c: Color = Color(0.70, 0.68, 0.64)
	if col / pop > 0.5:
		st_s = "FALLEN"
		st_c = Color(0.62, 0.65, 0.70)
	elif sim_state.research_deployed and rec > act and rec > 0.0:
		st_s = "RECOVERING"
		st_c = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0))
	elif act >= 1.0:
		st_s = "OUTBREAK"
		st_c = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
	_stamp.text = st_s
	_stamp.add_theme_color_override("font_color", st_c)
	(_stamp.get_theme_stylebox("normal") as StyleBoxFlat).border_color = Color(st_c.r, st_c.g, st_c.b, 0.55)
	_state_rule.color = Color(st_c.r, st_c.g, st_c.b, 0.85)

	# Economy
	var base_gdp: float = float(r_def.get("gdp_usd", 0.0))
	var eco_idx: float = float(rs.get("eco_idx", 1.0))
	_val_gdp.text = FormatUtil.format_money(base_gdp * eco_idx)
	_lbl_gdp_change.text = FormatUtil.format_change(eco_idx)
	var ch_col: Color = ThemeFactory.COL_TEXT_MUTED
	if eco_idx < 0.995: ch_col = ThemeFactory.COL_CRIMSON_HOT
	elif eco_idx > 1.005: ch_col = ThemeFactory.COL_EMERALD
	_lbl_gdp_change.add_theme_color_override("font_color", ch_col)
	_lbl_gdp_note.text = "of %s GDP (%d)" % [FormatUtil.format_money(base_gdp), int(r_def.get("gdp_year", 2024))]

	_val_pop.text = FormatUtil.format_pop(pop)
	_val_active.text = FormatUtil.format_exact_short(act)
	_val_collapsed.text = FormatUtil.format_exact_short(col)
	_val_recovered.text = FormatUtil.format_exact_short(rec)
	# Reported cases: a quiet note on the infected tile, only once testing lags behind reality
	var reported: float = float(rs.get("confirmed_reports", act))
	var note: Label = _val_active.get_meta("note")
	note.text = ("%s known" % FormatUtil.format_exact_short(reported)) if act >= 1.0 and reported < act * 0.9 else ""

	# Government
	var g_stage: int = int(rs.get("govt_stage", 0))
	var g_col: Color = ThemeFactory.COL_TEXT_MUTED
	if g_stage >= 7: g_col = ThemeFactory.COL_CRIMSON_HOT
	elif g_stage >= 3: g_col = ThemeFactory.COL_AMBER
	elif g_stage >= 1: g_col = ThemeFactory.COL_BONE
	_set_tag(_tag_govt, EraStyle.stage_name(g_stage), g_col,
		"Government response: %d%% of its full effort." % int(round(float(rs["response_level"]) * 100.0)))

	# Travel: what is closed, in one phrase
	var shut: Array[String] = []
	if bool(r_def["has_air_hub"]) and not bool(rs["air_open"]): shut.append("AIR")
	if bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"]): shut.append("SEA")
	if not bool(r_def["is_island"]) and not bool(rs["land_open"]): shut.append("RAIL" if EraStyle.is_1919() else "LAND")
	var possible: int = int(bool(r_def["has_air_hub"])) + int(bool(r_def["has_sea_hub"])) + int(not bool(r_def["is_island"]))
	var tr_s: String = "OPEN BORDERS"
	var tr_col: Color = ThemeFactory.COL_EMERALD
	if shut.size() > 0 and shut.size() >= possible:
		tr_s = "SEALED"
		tr_col = ThemeFactory.COL_CRIMSON_HOT
	elif shut.size() > 0:
		tr_s = " + ".join(shut) + " SHUT"
		tr_col = ThemeFactory.COL_AMBER
	_set_tag(_tag_travel, tr_s, tr_col, ("Ports and rail borders (no flights in 1919)." if EraStyle.is_1919() else "Airports, ports and land borders.") + " Closed routes stop the disease crossing.")

	# Hospitals
	var overflow: float = float(rs.get("overflow", 0.0))
	var h_s: String = "HOSPITALS OK"
	var h_col: Color = ThemeFactory.COL_TEXT_MUTED
	if overflow >= 1.0:
		h_s = "OVERWHELMED"
		h_col = ThemeFactory.COL_CRIMSON_HOT
	elif overflow > 0.0:
		h_s = "HOSPITALS FULL"
		h_col = ThemeFactory.COL_AMBER
	_set_tag(_tag_hosp, h_s, h_col, "When hospitals run out of beds, more of the sick die.")

	_sparkline.set_values(rs.get("history_active", []))
	_sparkline.set_econ(rs.get("history_gdp", []))

	var latest: String = "Nothing reported from here yet."
	for i in range(sim_state.event_log.size() - 1, -1, -1):
		var ev: Dictionary = sim_state.event_log[i]
		if str(ev.get("region_id", "")) == current_region_id:
			latest = "Day %d  ·  %s" % [int(ev["day"]), str(ev["text"])]
			break
	_events_lbl.text = latest




## Short windows / large Interface Size: shrink the portrait first, then fold away the chart so the panel fits.
func fit_height(avail: float) -> void:
	if _sparkline == null:
		return
	if _portrait != null:
		_portrait.custom_minimum_size.y = 158.0
	_sparkline.visible = true
	_spark_hdr.visible = true
	if get_combined_minimum_size().y > avail and _portrait != null:
		_portrait.custom_minimum_size.y = 112.0
	if get_combined_minimum_size().y > avail:
		_sparkline.visible = false
		_spark_hdr.visible = false
	if get_combined_minimum_size().y > avail and _portrait != null:
		_portrait.custom_minimum_size.y = 92.0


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
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.12), true)
		var x: float = 0.0
		var w_c: float = minf(size.x - x, size.x * c_r)
		if w_c > 0.5:
			draw_rect(Rect2(x, 0, w_c, size.y), Color(0.50, 0.52, 0.55, 1.0), true)
			x += w_c
		var w_a: float = size.x * a_r
		if a_r > 0.0 and size.x - x > 0.5:
			var w_draw: float = minf(size.x - x, maxf(2.0, w_a))
			draw_rect(Rect2(x, 0, w_draw, size.y), ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16)), true)
			x += w_draw
		var w_r: float = size.x * r_r
		if w_r > 0.5 and size.x - x > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), size.y), ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0)), true)


class _SparklineControl extends Control:
	var vals: Array = []
	var econ: Array = []

	func set_values(arr: Array) -> void:
		vals = arr
		queue_redraw()

	func set_econ(arr: Array) -> void:
		econ = arr
		queue_redraw()

	func _draw_econ() -> void:
		if econ.size() < 2:
			return
		var pts := PackedVector2Array()
		var n: int = econ.size()
		for i in range(n):
			var x: float = 4.0 + (size.x - 8.0) * (float(i) / float(n - 1))
			var y: float = size.y - 4.0 - (size.y - 10.0) * clampf(float(econ[i]), 0.0, 1.0)
			pts.append(Vector2(x, y))
		draw_polyline(pts, ThemeFactory.COL_AMBER, 1.6, true)
		draw_circle(pts[n - 1], 2.5, ThemeFactory.COL_AMBER)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.16), true)
		# Subtle horizontal gridlines
		for i in range(1, 4):
			var gy: float = size.y * float(i) * 0.25
			var gx: float = 2.0
			while gx < size.x - 2.0:
				draw_line(Vector2(gx, floor(gy) + 0.5), Vector2(minf(gx + 3.0, size.x - 2.0), floor(gy) + 0.5), Color(0.925, 0.900, 0.855, 0.08), 1.0)
				gx += 7.0
		if vals.size() < 2:
			_draw_econ()
			return
		var pts := PackedVector2Array()
		var poly := PackedVector2Array()
		var n: int = vals.size()
		for i in range(n):
			var x: float = 4.0 + (size.x - 8.0) * (float(i) / float(n - 1))
			var v: float = clampf(float(vals[i]), 0.0, 1.0)
			var y: float = size.y - 4.0 - (size.y - 10.0) * v
			pts.append(Vector2(x, y))
		# Fill fades from the line down to the floor; a soft wide stroke under the line
		var floor_y: float = size.y - 2.0
		var cr := ThemeFactory.COL_CRIMSON_HOT
		for i in range(n - 1):
			var q := PackedVector2Array([pts[i], pts[i + 1], Vector2(pts[i + 1].x, floor_y), Vector2(pts[i].x, floor_y)])
			var tc := Color(cr.r, cr.g, cr.b, 0.30)
			var bc := Color(cr.r, cr.g, cr.b, 0.02)
			draw_polygon(q, PackedColorArray([tc, tc, bc, bc]))
		draw_polyline(pts, Color(cr.r, cr.g, cr.b, 0.18), 5.0, true)
		draw_polyline(pts, cr, 1.8, true)
		draw_circle(pts[n - 1], 4.5, Color(cr.r, cr.g, cr.b, 0.25))
		draw_circle(pts[n - 1], 2.6, Color(1.0, 0.92, 0.88))
		_draw_econ()
