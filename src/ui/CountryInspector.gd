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
var _skyline := preload("res://src/ui/CityWindow.gd").new()
var _expand: Button
var _swap: Button
var _status := ""
var _has_lab := false
var _title_size := 26
var _columns: VBoxContainer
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
var _portrait_hud: _PortraitHud
var _lab_ribbon: PanelContainer
var _lab_ribbon_lbl: Label
var _hub_strip: _HubStatusStrip
var _last_state: SimState
var _display_flags := -1


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 14))
	ThemeFactory.decorate_panel(self)
	custom_minimum_size = Vector2(368, 0)
	_build_ui()
	visible = false


func _build_ui() -> void:
	var v := VBoxContainer.new()
	_columns = v
	v.add_theme_constant_override("separation", 9)
	add_child(v)

	# The skyline and regional satellite plate share a single header.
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
	_portrait_tex.visible = false
	_portrait.add_child(_portrait_tex)
	_portrait.add_child(_skyline.thumbnail)
	add_child(_skyline)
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
	_stamp.clip_text = true
	_stamp.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_stamp.add_theme_font_override("font", ThemeFactory.font_caps())
	_stamp.add_theme_font_size_override("font_size", 10)
	_stamp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stamp_sb := StyleBoxFlat.new()
	stamp_sb.bg_color = Color(0.03, 0.035, 0.045, 0.80)
	stamp_sb.set_border_width_all(1)
	stamp_sb.content_margin_left = 7
	stamp_sb.content_margin_right = 7
	if ThemeFactory._skin() == "modern":
		stamp_sb.set_corner_radius_all(2)
	stamp_sb.content_margin_top = 2
	stamp_sb.content_margin_bottom = 2
	_stamp.add_theme_stylebox_override("normal", stamp_sb)
	_portrait.add_child(_stamp)

	# Glowing Cure Lab contributor ribbon tucked directly below the dossier stamp
	_lab_ribbon = PanelContainer.new()
	_lab_ribbon.position = Vector2(10, 32)
	_lab_ribbon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lab_ribbon.visible = false
	var lab_sb := StyleBoxFlat.new()
	lab_sb.bg_color = Color(0.02, 0.08, 0.12, 0.88)
	lab_sb.border_color = Color(0.32, 0.86, 1.0, 0.78)
	lab_sb.set_border_width_all(1)
	if ThemeFactory._skin() == "modern":
		lab_sb.set_corner_radius_all(2)
	lab_sb.content_margin_left = 6
	lab_sb.content_margin_right = 7
	lab_sb.content_margin_top = 2
	lab_sb.content_margin_bottom = 2
	_lab_ribbon.add_theme_stylebox_override("panel", lab_sb)
	var lab_h := HBoxContainer.new()
	lab_h.add_theme_constant_override("separation", 5)
	lab_h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var lab_dot := ColorRect.new()
	lab_dot.custom_minimum_size = Vector2(6, 6)
	lab_dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	lab_dot.color = Color(0.38, 0.92, 1.0)
	lab_dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lab_h.add_child(lab_dot)
	_lab_ribbon_lbl = Label.new()
	_lab_ribbon_lbl.add_theme_font_override("font", ThemeFactory.font_caps())
	_lab_ribbon_lbl.add_theme_font_size_override("font_size", 9)
	_lab_ribbon_lbl.add_theme_color_override("font_color", Color(0.76, 0.96, 1.0))
	_lab_ribbon_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lab_h.add_child(_lab_ribbon_lbl)
	_lab_ribbon.add_child(lab_h)
	_portrait.add_child(_lab_ribbon)

	# Era-matched tactical viewfinder / archival plate corner overlay
	_portrait_hud = _PortraitHud.new()
	_portrait_hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_portrait_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait.add_child(_portrait_hud)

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
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_title.add_theme_font_size_override("font_size", 26)
	_title.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_title.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	_title.add_theme_constant_override("shadow_offset_y", 2)
	tv.add_child(_title)
	_meta = Label.new()
	_meta.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_meta.max_lines_visible = 2
	_meta.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_meta.mouse_filter = Control.MOUSE_FILTER_PASS
	_meta.add_theme_font_override("font", ThemeFactory.font_caps())
	_meta.add_theme_font_size_override("font_size", 10)
	_meta.add_theme_color_override("font_color", Color(0.86, 0.84, 0.80, 0.85))
	tv.add_child(_meta)
	_portrait.add_child(tv)

	var btns := HBoxContainer.new()
	btns.anchor_left = 1.0
	btns.anchor_right = 1.0
	btns.offset_left = -183
	btns.offset_right = -8
	btns.offset_top = 8
	btns.offset_bottom = 36
	btns.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	btns.alignment = BoxContainer.ALIGNMENT_END
	btns.add_theme_constant_override("separation", 4)
	_expand = _portrait_button("VIEW", 41)
	_expand.tooltip_text = "Expand the skyline to follow local conditions."
	_expand.pressed.connect(_skyline.toggle_panorama)
	btns.add_child(_expand)
	_swap = _portrait_button("MAP", 41)
	_swap.tooltip_text = "Show the regional map."
	_swap.pressed.connect(_swap_view)
	btns.add_child(_swap)
	var btn_focus := _portrait_button("CENTRE", 54)
	btn_focus.tooltip_text = "Centre the world on this region."
	btn_focus.pressed.connect(func():
		if current_region_id != "":
			focus_requested.emit(current_region_id)
	)
	btns.add_child(btn_focus)
	var btn_x := _portrait_button("✕", 26)
	btn_x.tooltip_text = "Close country report."
	btn_x.pressed.connect(func():
		visible = false
		closed.emit()
	)
	btns.add_child(btn_x)
	_portrait.add_child(btns)
	_portrait.resized.connect(_update_stamp)
	v.add_child(_portrait)

	# Stacked Population Bar
	_stacked_bar = _StackedPopBar.new()
	_stacked_bar.custom_minimum_size = Vector2(0, 12)
	v.add_child(_stacked_bar)

	# 3-Hub Live Tactical Strip: Airport / Seaport / Borders (or Rail in 1919)
	_hub_strip = _HubStatusStrip.new()
	_hub_strip.custom_minimum_size = Vector2(0, 26)
	v.add_child(_hub_strip)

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
	_events_lbl.max_lines_visible = 3
	_events_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_events_lbl.mouse_filter = Control.MOUSE_FILTER_PASS
	_events_lbl.add_theme_font_size_override("font_size", 11)
	_events_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	ev_well.add_child(_events_lbl)
	v.add_child(ev_well)


func _portrait_button(label: String, width: int) -> Button:
	var button := Button.new()
	button.text = label
	button.custom_minimum_size = Vector2(width, 26)
	ThemeFactory.style_ghost_button(button, 10)
	for style in ["normal", "hover", "pressed", "focus"]:
		var active: bool = style != "normal"
		var sb := ThemeFactory.make_button_style(
			Color(0.13, 0.16, 0.21, 0.96) if active else Color(0.03, 0.035, 0.045, 0.82),
			Color(0.84, 0.90, 0.98, 0.75 if active else 0.24), 0, 1, 4, 3)
		if ThemeFactory._skin() == "modern":
			sb.set_corner_radius_all(2)
		button.add_theme_stylebox_override(style, sb)
	return button


func _swap_view() -> void:
	_portrait_tex.visible = not _portrait_tex.visible
	_skyline.show_thumbnail(not _portrait_tex.visible)
	_swap.text = "CITY" if _portrait_tex.visible else "MAP"
	_swap.tooltip_text = "Show the city skyline." if _portrait_tex.visible else "Show the regional map."
	_expand.visible = not _portrait_tex.visible
	_update_stamp()


func _update_stamp() -> void:
	_stamp.text = _status
	var width := maxf(60.0, _portrait.size.x - 198.0)
	var font := _stamp.get_theme_font("font")
	if not _portrait_tex.visible:
		var text := "%s  /  %s" % [_status, _skyline.city.to_upper()]
		if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 17.0 <= width:
			_stamp.text = text
		_expand.tooltip_text = "Open the panorama of %s." % _skyline.city
	var w := font.get_string_size(_stamp.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
	_stamp.size.x = clampf(w + 17.0, 60.0, width)
	_lab_ribbon.visible = _has_lab and _portrait.size.y >= 114.0
	var compact := _portrait.size.y < 116.0
	_meta.max_lines_visible = 1 if compact else 2
	_title.add_theme_font_size_override("font_size", mini(_title_size, 20) if compact else _title_size)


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
	sb.set_border_width_all(1)
	if ThemeFactory._skin() == "modern":
		sb.set_corner_radius_all(2)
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


func _view_settings() -> int:
	var opts := GameState.settings
	return (int(bool(opts.get("reduced_motion", false)))
		| int(bool(opts.get("reduce_flashing", false))) << 1
		| int(bool(opts.get("daynight", true))) << 2
		| int(bool(opts.get("weather", true))) << 3
		| int(bool(opts.get("high_contrast", false))) << 4)


func _process(_delta: float) -> void:
	# A paused campaign doesn't advance to the next daily refresh. Settings
	# still need to reach both the live skyline and the satellite plate.
	if is_visible_in_tree() and _last_state != null and _display_flags != _view_settings():
		refresh(_last_state)


func refresh(sim_state: SimState) -> void:
	if not visible or current_region_id == "" or sim_state == null:
		return
	var r_def: Dictionary = sim_data.region_by_id.get(current_region_id, {})
	var rs: Dictionary = sim_state.regions.get(current_region_id, {})
	if r_def.is_empty() or rs.is_empty():
		return
	_last_state = sim_state
	_display_flags = _view_settings()

	_title.text = str(r_def["name"]).to_upper()
	var f_t: Font = ThemeFactory.font_display_bold()
	var fs_t: int = 26
	var max_tw: float = maxf(200.0, custom_minimum_size.x - 56.0)
	while fs_t > 16 and f_t.get_string_size(_title.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs_t).x > max_tw:
		fs_t -= 1
	_title_size = fs_t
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
	_meta.tooltip_text = _meta.text

	var pop: float = maxf(1.0, float(rs["pop"]))
	var act: float = float(rs["active"])
	var walking: float = float(rs.get("risen", 0.0))
	var col: float = float(rs["collapsed"]) + walking   # Revenant: the walking dead are dead too
	var rec: float = float(rs["recovered"])
	_stacked_bar.set_ratios(act / pop, col / pop, rec / pop)
	_skyline.update_view(sim_data, sim_state, current_region_id, col/pop, act/pop,
		rec/pop if sim_state.research_deployed else 0.0, walking/pop)

	# Portrait: load once per country, then feed it the live state
	if _portrait_id != current_region_id:
		_portrait_id = current_region_id
		var pth: String = sim_data.portrait_path(current_region_id)
		_portrait_tex.texture = load(pth) if pth != "" else null
		_swap.visible = _portrait_tex.texture != null
		if not _swap.visible and _portrait_tex.visible:
			_swap_view()
		var mpth: String = sim_data.portrait_path(current_region_id, "_lights.png")
		var has_m: bool = mpth != ""
		_portrait_mat.set_shader_parameter("lights_tex", load(mpth) if has_m else null)
		_portrait_mat.set_shader_parameter("has_mask", 1.0 if has_m else 0.0)
	_portrait_mat.set_shader_parameter("infected", clampf(log(1.0 + act / pop * 300.0) / log(301.0), 0.0, 1.0) if act >= 1.0 else 0.0)
	_portrait_mat.set_shader_parameter("dead", col / pop)
	_portrait_mat.set_shader_parameter("cured", (rec / pop) if sim_state.research_deployed else 0.0)
	_portrait_mat.set_shader_parameter("anarchy", 1.0 if int(rs.get("govt_stage", 0)) >= 7 else 0.0)
	var steady: bool = bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing", false))
	_portrait_mat.set_shader_parameter("motion", 0.0 if steady else 1.0)
	_portrait_mat.set_shader_parameter("old_world", float(sim_data.era.get("old_world", 0.0)))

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
	_status = st_s
	_stamp.add_theme_color_override("font_color", st_c)
	(_stamp.get_theme_stylebox("normal") as StyleBoxFlat).border_color = Color(st_c.r, st_c.g, st_c.b, 0.55)
	_state_rule.color = Color(st_c.r, st_c.g, st_c.b, 0.85)
	if _portrait_hud != null:
		_portrait_hud.accent = st_c
		_portrait_hud.queue_redraw()

	# Cure Lab ribbon when inspecting a leading active Cure contributor
	var lab_rank: int = -1
	var lab_share: float = 0.0
	if sim_state.research_mobilized and col / pop < 0.88 and int(rs.get("govt_stage", 0)) < 7:
		for i_c in range(sim_state.research_top_contributors.size()):
			var ce: Dictionary = sim_state.research_top_contributors[i_c]
			if str(ce.get("region_id", "")) == current_region_id:
				lab_rank = i_c + 1
				lab_share = float(ce.get("share", 0.0))
				break
	if _lab_ribbon != null:
		_has_lab = lab_rank > 0
		if lab_rank > 0:
			var lab_word: String = "SERUM LAB" if EraStyle.is_1919() else "CURE LAB"
			_lab_ribbon_lbl.text = "%s  ·  #%d (%d%%)" % [lab_word, lab_rank, int(round(lab_share * 100.0))]
	_update_stamp()

	# 3-Hub Live Tactical Strip
	if _hub_strip != null:
		var has_air: bool = bool(r_def["has_air_hub"]) and bool(sim_data.era.get("flights", true))
		var has_sea: bool = bool(r_def["has_sea_hub"])
		var has_land: bool = not (r_def["land_links"] as Array).is_empty()
		_hub_strip.set_hubs(has_air, bool(rs["air_open"]), has_sea, bool(rs["sea_open"]), has_land, bool(rs["land_open"]), EraStyle.is_1919())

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
	if _val_collapsed.has_meta("note"):
		(_val_collapsed.get_meta("note") as Label).text = ("%s walking" % FormatUtil.format_exact_short(walking)) if walking >= 1.0 else ""

	# Government
	var g_stage: int = int(rs.get("govt_stage", 0))
	var g_col: Color = ThemeFactory.COL_TEXT_MUTED
	if g_stage >= 7: g_col = ThemeFactory.COL_CRIMSON_HOT
	elif g_stage >= 3: g_col = ThemeFactory.COL_AMBER
	elif g_stage >= 1: g_col = ThemeFactory.COL_BONE
	_set_tag(_tag_govt, EraStyle.stage_name(g_stage), g_col,
		"Government response: %d%% of its full effort." % int(round(float(rs["response_level"]) * 100.0)))

	# Cure / Response mobilization (replaces duplicate travel status, since the 3-hub strip displays open/closed ports)
	var resp_pct: int = int(round(clampf(float(rs.get("response_level", 0.0)), 0.0, 1.0) * 100.0))
	var res_out: float = float(rs.get("research_output", 0.0))
	var tr_s: String = "UNALERTED"
	var tr_col: Color = ThemeFactory.COL_TEXT_MUTED
	var tr_tip: String = "No active containment or Cure research from this country yet."
	if lab_rank > 0:
		var lw: String = "SERUM" if EraStyle.is_1919() else "CURE"
		tr_s = "%s %d%%" % [lw, int(round(lab_share * 100.0))]
		tr_col = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.84, 1.0))
		tr_tip = "Top #%d global Cure contributor (%d%% of worldwide research speed)." % [lab_rank, int(round(lab_share * 100.0))]
	elif sim_state.research_mobilized and res_out > 0.01 and col / pop < 0.88 and g_stage < 7:
		tr_s = "RESEARCH"
		tr_col = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.84, 1.0))
		tr_tip = "Contributing to the global Cure effort."
	elif resp_pct > 0:
		tr_s = "ALERT %d%%" % resp_pct
		tr_col = ThemeFactory.COL_CRIMSON_HOT if resp_pct >= 80 else (ThemeFactory.COL_AMBER if resp_pct >= 40 else ThemeFactory.COL_BONE)
		tr_tip = "National public-health response mobilization (%d%% of full emergency posture)." % resp_pct
	_set_tag(_tag_travel, tr_s, tr_col, tr_tip)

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
	_events_lbl.tooltip_text = latest




## Keep the report readable at high UI scales. Measure the fixed rows once,
## then give the chart any space left after the smallest usable portrait.
func fit_height(avail: float) -> void:
	if _sparkline == null:
		return
	var gap := 3 if avail < 406.0 else (5 if avail < 514.0 else 9)
	if _columns.get_theme_constant("separation") != gap:
		_columns.add_theme_constant_override("separation", gap)
	_events_lbl.max_lines_visible = 1 if avail < 405.0 else (2 if avail < 455.0 else 3)
	_stacked_bar.visible = avail >= 390.0
	var heading := _spark_hdr.get_combined_minimum_size().y + 2*gap
	var fixed := get_combined_minimum_size().y - _portrait.custom_minimum_size.y
	if _sparkline.visible:
		fixed -= _sparkline.custom_minimum_size.y + heading
	# Preserve the trend in compact layouts. The portrait keeps enough room
	# for the view controls above a two-line region name and its location.
	var chart_room := floorf(avail - fixed - heading - 116.0)
	var chart := chart_room >= 40.0
	_sparkline.custom_minimum_size.y = clampf(chart_room, 40.0, 58.0)
	var chart_h := _sparkline.custom_minimum_size.y + heading
	_sparkline.visible = chart
	_spark_hdr.visible = chart
	_portrait.custom_minimum_size.y = floorf(clampf(avail - fixed - (chart_h if chart else 0.0), 92.0, 158.0))


class _StackedPopBar extends Control:
	var a_r: float = 0.0
	var c_r: float = 0.0
	var r_r: float = 0.0
	var _a_d: float = 0.0
	var _c_d: float = 0.0
	var _r_d: float = 0.0
	var _init_set: bool = false

	func _ready() -> void:
		set_process(false)

	func set_ratios(active: float, collapsed: float, recovered: float) -> void:
		a_r = clampf(active, 0.0, 1.0)
		c_r = clampf(collapsed, 0.0, 1.0)
		r_r = clampf(recovered, 0.0, 1.0)
		if not _init_set or bool(GameState.settings.get("reduced_motion", false)):
			_init_set = true
			_a_d = a_r
			_c_d = c_r
			_r_d = r_r
			queue_redraw()
		else:
			set_process(true)

	func _process(delta: float) -> void:
		var k: float = clampf(delta * 10.0, 0.0, 1.0)
		_a_d = lerpf(_a_d, a_r, k)
		_c_d = lerpf(_c_d, c_r, k)
		_r_d = lerpf(_r_d, r_r, k)
		if absf(_a_d - a_r) < 0.002 and absf(_c_d - c_r) < 0.002 and absf(_r_d - r_r) < 0.002:
			_a_d = a_r
			_c_d = c_r
			_r_d = r_r
			set_process(false)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.12), true)
		var x: float = 0.0
		var w_c: float = minf(size.x - x, size.x * _c_d)
		if w_c > 0.5:
			draw_rect(Rect2(x, 0, w_c, size.y), Color(0.50, 0.52, 0.56, 1.0), true)
			x += w_c
		var w_a: float = size.x * _a_d
		if _a_d > 0.001 and size.x - x > 0.5:
			var w_draw: float = minf(size.x - x, maxf(2.0, w_a))
			draw_rect(Rect2(x, 0, w_draw, size.y), ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16)), true)
			x += w_draw
		var w_r: float = size.x * _r_d
		if w_r > 0.5 and size.x - x > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), size.y), ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0)), true)
		# Crisp upper specular highlight + subtle quarter notches
		draw_rect(Rect2(0, 0, size.x, size.y * 0.38), Color(1, 1, 1, 0.08), true)
		for q in [0.25, 0.5, 0.75]:
			draw_line(Vector2(floor(size.x * q) + 0.5, 0), Vector2(floor(size.x * q) + 0.5, size.y), Color(ThemeFactory.COL_PANEL_SOLID, 0.65), 1.0)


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
			var y: float = size.y - 4.0 - (size.y - 16.0) * clampf(float(econ[i]), 0.0, 1.0)
			pts.append(Vector2(x, y))
		draw_polyline(pts, ThemeFactory.COL_AMBER, 1.6, true)
		draw_circle(pts[n - 1], 2.5, ThemeFactory.COL_AMBER)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.18), true)
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.07), false, 1.0)
		# Subtle horizontal gridlines
		for i in range(1, 4):
			var gy: float = size.y * float(i) * 0.25
			var gx: float = 2.0
			while gx < size.x - 2.0:
				draw_line(Vector2(gx, floor(gy) + 0.5), Vector2(minf(gx + 3.0, size.x - 2.0), floor(gy) + 0.5), Color(0.925, 0.900, 0.855, 0.08), 1.0)
				gx += 7.0
		var f_mono: Font = ThemeFactory.font_mono()
		var cr: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
		# Inline micro legend top-left
		draw_rect(Rect2(6, 5, 7, 2.5), cr, true)
		draw_string(f_mono, Vector2(16, 10), "INF", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(cr, 0.95))
		draw_rect(Rect2(42, 5, 7, 2.5), ThemeFactory.COL_AMBER, true)
		draw_string(f_mono, Vector2(52, 10), "GDP", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_AMBER, 0.95))
		if vals.size() < 2:
			_draw_econ()
			if econ.size() < 2:
				draw_string(ThemeFactory.font_caps(), Vector2(0, 0.55*size.y + 5.0), "AWAITING DAILY REPORTS", HORIZONTAL_ALIGNMENT_CENTER, size.x, 11, ThemeFactory.COL_TEXT_MUTED)
			return
		var pts := PackedVector2Array()
		var n: int = vals.size()
		var peak_i: int = 0
		var peak_v: float = -1.0
		for i in range(n):
			var x: float = 4.0 + (size.x - 8.0) * (float(i) / float(n - 1))
			var v: float = clampf(float(vals[i]), 0.0, 1.0)
			if v > peak_v:
				peak_v = v
				peak_i = i
			var y: float = size.y - 4.0 - (size.y - 16.0) * v
			pts.append(Vector2(x, y))
		# Fill fades from the line down to the floor; a soft wide stroke under the line
		var floor_y: float = size.y - 2.0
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
		# Peak infection callout dot + compact tag when peak > 5%
		if peak_v > 0.05:
			var pp: Vector2 = pts[peak_i]
			draw_line(Vector2(pp.x, pp.y), Vector2(pp.x, floor_y), Color(cr.r, cr.g, cr.b, 0.25), 1.0)
			draw_circle(pp, 4.2, Color(cr.r, cr.g, cr.b, 0.32))
			draw_circle(pp, 2.2, Color(1.0, 0.94, 0.88))
			var ptxt: String = "PEAK %d%%" % int(round(peak_v * 100.0))
			var tw: float = f_mono.get_string_size(ptxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x + 6.0
			var tx: float = clampf(pp.x - tw * 0.5, 78.0, size.x - tw - 4.0)
			var ty: float = maxf(2.0, minf(pp.y - 13.0, size.y - 15.0))
			draw_rect(Rect2(tx, ty, tw, 11.0), Color(0.04, 0.035, 0.04, 0.84), true)
			draw_rect(Rect2(tx, ty, tw, 11.0), Color(cr.r, cr.g, cr.b, 0.55), false, 1.0)
			draw_string(f_mono, Vector2(tx + 3.0, ty + 8.5), ptxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1.0, 0.88, 0.84))


class _PortraitHud extends Control:
	## Era-matched viewfinder corner brackets (modern/2019) or archival photo mounts (1919).
	var accent: Color = Color(0.85, 0.22, 0.20)

	func _draw() -> void:
		if size.x < 40.0 or size.y < 40.0:
			return
		var sk: String = ThemeFactory._skin()
		var arm: float = 10.0
		var pad: float = 5.0
		if sk == "e1919":
			var br := Color(ThemeFactory.COL_BORDER_BRIGHT.r, ThemeFactory.COL_BORDER_BRIGHT.g, ThemeFactory.COL_BORDER_BRIGHT.b, 0.55)
			draw_rect(Rect2(pad, pad, size.x - pad * 2.0, size.y - pad * 2.0), Color(br, 0.28), false, 1.0)
			for cn in [
				[Vector2(pad, pad), Vector2(1, 0), Vector2(0, 1)],
				[Vector2(size.x - pad, pad), Vector2(-1, 0), Vector2(0, 1)],
				[Vector2(pad, size.y - pad), Vector2(1, 0), Vector2(0, -1)],
				[Vector2(size.x - pad, size.y - pad), Vector2(-1, 0), Vector2(0, -1)],
			]:
				draw_line(cn[0], cn[0] + cn[1] * arm, br, 1.6)
				draw_line(cn[0], cn[0] + cn[2] * arm, br, 1.6)
		else:
			var tc := Color(accent.r, accent.g, accent.b, 0.45)
			for cn in [
				[Vector2(pad, pad), Vector2(1, 0), Vector2(0, 1)],
				[Vector2(size.x - pad, pad), Vector2(-1, 0), Vector2(0, 1)],
				[Vector2(pad, size.y - pad), Vector2(1, 0), Vector2(0, -1)],
				[Vector2(size.x - pad, size.y - pad), Vector2(-1, 0), Vector2(0, -1)],
			]:
				draw_line(cn[0], cn[0] + cn[1] * arm, tc, 1.4)
				draw_line(cn[0], cn[0] + cn[2] * arm, tc, 1.4)


class _HubStatusStrip extends Control:
	## 3 crisp inline hub badges (AIRPORT | SEAPORT | BORDERS/RAIL) with open/slashed-red glyphs.
	var _has_air: bool = true
	var _air_open: bool = true
	var _has_sea: bool = true
	var _sea_open: bool = true
	var _has_land: bool = true
	var _land_open: bool = true
	var _old: bool = false

	func set_hubs(h_air: bool, a_op: bool, h_sea: bool, s_op: bool, h_land: bool, l_op: bool, is_old: bool) -> void:
		_has_air = h_air
		_air_open = a_op
		_has_sea = h_sea
		_sea_open = s_op
		_has_land = h_land
		_land_open = l_op
		_old = is_old
		queue_redraw()

	func _draw() -> void:
		if size.x < 90.0:
			return
		var f_caps: Font = ThemeFactory.font_caps()
		var gap: float = 6.0
		var cell_w: float = (size.x - gap * 2.0) / 3.0
		var items: Array = [
			["air", "NO AIR" if _old else "AIRPORT", _has_air, _air_open],
			["sea", "SEAPORT", _has_sea, _sea_open],
			["land", "RAIL" if _old else "BORDERS", _has_land, _land_open],
		]
		var col_ok: Color = ThemeFactory.cb_color(ThemeFactory.COL_EMERALD, Color(0.32, 0.86, 0.62))
		var col_shut: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
		var col_na := Color(ThemeFactory.COL_TEXT_MUTED.r, ThemeFactory.COL_TEXT_MUTED.g, ThemeFactory.COL_TEXT_MUTED.b, 0.55)
		for i in range(3):
			var it: Array = items[i]
			var kind: String = str(it[0])
			var lbl: String = str(it[1])
			var has_h: bool = bool(it[2])
			var is_open: bool = bool(it[3])
			var rx: float = float(i) * (cell_w + gap)
			var r := Rect2(rx, 0.0, cell_w, size.y)
			var col: Color = col_na if not has_h else (col_ok if is_open else col_shut)
			draw_rect(r, Color(col.r, col.g, col.b, 0.06 if not has_h else (0.10 if is_open else 0.16)), true)
			draw_rect(r, Color(col.r, col.g, col.b, 0.22 if not has_h else (0.42 if is_open else 0.68)), false, 1.0)
			# Crisp vector glyph on the left of each hub badge
			var ic := Vector2(rx + 14.0, size.y * 0.5)
			var g: float = 6.0
			if kind == "air":
				draw_line(ic + Vector2(-g, 0), ic + Vector2(g, 0), col, 1.5, true)
				draw_line(ic + Vector2(-1.0, -g * 0.9), ic + Vector2(-2.0, g * 0.9), col, 1.5, true)
				draw_line(ic + Vector2(-g * 0.8, -g * 0.45), ic + Vector2(-g * 0.8, g * 0.45), col, 1.2, true)
			elif kind == "sea":
				draw_line(ic + Vector2(0, -g * 0.85), ic + Vector2(0, g * 0.72), col, 1.4, true)
				draw_line(ic + Vector2(-g * 0.45, -g * 0.4), ic + Vector2(g * 0.45, -g * 0.4), col, 1.3, true)
				draw_arc(ic + Vector2(0, g * 0.08), g * 0.68, PI * 0.15, PI * 0.85, 10, col, 1.3, true)
			else:
				draw_line(ic + Vector2(-g * 0.75, -g * 0.35), ic + Vector2(g * 0.75, -g * 0.35), col, 1.4, true)
				draw_line(ic + Vector2(-g * 0.75, g * 0.35), ic + Vector2(g * 0.75, g * 0.35), col, 1.4, true)
				draw_line(ic + Vector2(-g * 0.35, -g * 0.7), ic + Vector2(-g * 0.35, g * 0.7), col, 1.2, true)
				draw_line(ic + Vector2(g * 0.35, -g * 0.7), ic + Vector2(g * 0.35, g * 0.7), col, 1.2, true)
			if has_h and not is_open:
				draw_line(ic + Vector2(-g * 0.95, g * 0.85), ic + Vector2(g * 0.95, -g * 0.85), col_shut, 1.8, true)
			var status_s: String = "N/A" if not has_h else ("OPEN" if is_open else "SHUT")
			if kind == "land" and not has_h:
				status_s = "ISLAND"
			draw_string(f_caps, Vector2(rx + 25.0, size.y * 0.5 - 1.0), lbl, HORIZONTAL_ALIGNMENT_LEFT, int(cell_w - 28.0), 9, Color(ThemeFactory.COL_TEXT, 0.82 if has_h else 0.45))
			draw_string(f_caps, Vector2(rx + 25.0, size.y * 0.5 + 9.0), status_s, HORIZONTAL_ALIGNMENT_LEFT, int(cell_w - 28.0), 9, col)
