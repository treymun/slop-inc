class_name EvolutionScreen
extends Control

## Plague Inc: Evolved-style 4-Tab Disease & Progressive Hex Evolution Screen.
## Tabs: DISEASE (Overview + 3D Specimen) | TRANSMISSION | SYMPTOMS (Radial Honeycomb) | ABILITIES.
## Deeper traits stay hidden until you evolve along a connected path — unfurling organically!

signal closed
signal state_changed

var engine: SimEngine
var sim_data: SimData

var current_tab: String = "symptoms" # disease, transmission, symptoms, abilities, undeath (Revenant only)
const COL_UNDEATH := Color(0.66, 0.85, 0.29)
var selected_node_id: String = ""
var hovered_node_id: String = ""

var _tab_buttons: Dictionary = {}
var _mp_label: Label
var _header_sub: Label
var _header_title: Label
var _top_sp1: Control
var _top_sp2: Control
var _btn_close: Button
var _tab_opened_once: bool = false

# Content switchers
var _disease_view: Control
var _tree_view: Control
var _graph_canvas: _ProgressiveHexCanvas

# Disease Overview Tab widgets
var _ov_specimen: TextureRect
var _ov_aperture: _OverviewAperture
var _ov_title: Label
var _ov_mech: Label
var _ov_ab_title: Label
var _ov_ab_desc: Label
var _ov_ab_state: Label
var _ov_ab_rule: ColorRect
var _ov_figs: Dictionary = {}
var _ov_res: Dictionary = {}
var _ov_trait_scroll: ScrollContainer
var _ov_trait_box: Control
var _ov_chart_panel: Control
var _ov_traits_tr: GridContainer
var _ov_traits_sy: GridContainer
var _ov_traits_ab: GridContainer
var _ov_icon_cache: Dictionary = {}
var _ov_chart: TimelineChart

# Bottom Plague Inc-style Action + Infectivity/Severity/Lethality Bar
var _ins_title: Label
var _ins_badge: Label
var _ins_desc: Label
var _ins_effects: Label
var _ins_icon: Control
var _btn_evolve: Button
var _btn_devolve: Button
var _stat_bars: Dictionary = {}

# Found-footage symptom tapes (src/ui/TapeMonitor.gd) shown while a symptom hex is pointed at
var _tape: TapeMonitor
var _tape_token: int = 0


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	get_viewport().size_changed.connect(_fit_top_bar)
	visible = false


func _fit_top_bar() -> void:
	if _btn_close == null or not is_inside_tree():
		return
	var w: float = size.x if size.x > 1.0 else get_viewport_rect().size.x
	var compact: bool = w < 1140.0
	for tid in _tab_buttons.keys():
		var b: Button = _tab_buttons[tid]["btn"]
		# The Revenant's fifth tab costs every tab a little width
		var five: bool = _tab_buttons.has("undeath") and (_tab_buttons["undeath"]["btn"] as Button).visible
		var tw: int = (114 if compact else 150) - (14 if five else 0)
		b.custom_minimum_size = Vector2((96 if compact else 124) - (8 if five else 0) if tid == "disease" else tw, 36)
	_btn_close.custom_minimum_size = Vector2(104 if compact else 128, 36)
	if _top_sp1 != null:
		_top_sp1.custom_minimum_size = Vector2(4 if compact else 8, 0)
	if _top_sp2 != null:
		_top_sp2.custom_minimum_size = Vector2(4 if compact else 12, 0)


func open(sim_engine: SimEngine, initial_tab: String = "") -> void:
	engine = sim_engine
	if initial_tab != "":
		current_tab = initial_tab
	var undead: bool = str(engine.state.archetype_id) == "revenant"
	if _tab_buttons.has("undeath"):
		(_tab_buttons["undeath"]["btn"] as Button).visible = undead
	if current_tab == "undeath" and not undead:
		current_tab = "symptoms"
	_fit_top_bar()
	visible = true
	ThemeFactory.pop_in(self)
	_select_tab(current_tab)
	_refresh_all()
	if current_tab != "disease":
		_graph_canvas.cascade_in()
	AudioManager.play_sfx("ui_open")


func close() -> void:
	if _tape:
		_tape.hide_tape(true)
	visible = false
	closed.emit()
	AudioManager.play_sfx("ui_close")


func _build_ui() -> void:
	# Machined dark-field obsidian studio backdrop
	add_child(ThemeFactory.make_frosted_backdrop(Color(0.46, 0.06, 0.09, 0.14), 0.86))   # the map stays faintly behind

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 20)
	margin.add_theme_constant_override("margin_right", 20)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_bottom", 14)
	add_child(margin)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 10)
	margin.add_child(root_v)

	# --- TOP 4-TAB BAR (DISEASE | TRANSMISSION | SYMPTOMS | ABILITIES + MUTAGEN + CLOSE) ---
	# The header sits straight on the backdrop (no box): title left, tabs, DNA and the way out right
	var top_p := PanelContainer.new()
	var top_sb := StyleBoxEmpty.new()
	top_sb.content_margin_left = 6
	top_sb.content_margin_right = 2
	top_sb.content_margin_top = 2
	top_sb.content_margin_bottom = 2
	top_p.add_theme_stylebox_override("panel", top_sb)
	root_v.add_child(top_p)

	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 10)
	top_p.add_child(th)

	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 0)
	# The title block takes the spare width and gives it up first on a narrow screen (text trims with …)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.custom_minimum_size = Vector2(150, 0)
	var t_lbl := Label.new()
	t_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	t_lbl.clip_text = true
	_header_title = t_lbl
	t_lbl.text = "DISEASE"
	t_lbl.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t_lbl.add_theme_font_size_override("font_size", 28)
	tv.add_child(t_lbl)
	_header_sub = Label.new()
	_header_sub.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_header_sub.clip_text = true
	_header_sub.add_theme_font_size_override("font_size", 11)
	_header_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_header_sub)
	th.add_child(tv)

	var sp1 := Control.new()
	_top_sp1 = sp1
	sp1.custom_minimum_size = Vector2(8, 0)
	th.add_child(sp1)

	# the four tabs are one segmented control of their own
	var tabs_h := HBoxContainer.new()
	tabs_h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	th.add_child(tabs_h)
	for tab_info in [
		["disease", "DISEASE", ThemeFactory.COL_BONE],
		["transmission", "TRANSMISSION", ThemeFactory.COL_AMBER],
		["symptoms", "SYMPTOMS", ThemeFactory.COL_CRIMSON],
		["abilities", "ABILITIES", Color(0.60, 0.66, 0.70)],
		["undeath", "UNDEATH", COL_UNDEATH],
	]:
		var btn := Button.new()
		btn.text = str(tab_info[1])
		btn.custom_minimum_size = Vector2(124 if str(tab_info[0]) == "disease" else 150, 36)
		var tid: String = str(tab_info[0])
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_tab(tid)
		)
		var badge: _TabBadge = null
		if tid != "disease":
			# owned count, amber when something in that tab can be evolved right now
			badge = _TabBadge.new()
			badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
			btn.add_child(badge)
		_tab_buttons[tid] = {"btn": btn, "col": tab_info[2], "badge": badge}
		tabs_h.add_child(btn)

	var sp2 := Control.new()
	_top_sp2 = sp2
	sp2.custom_minimum_size = Vector2(12, 0)
	th.add_child(sp2)

	var mp_p := PanelContainer.new()
	var mp_sb := ThemeFactory.make_panel_style(Color(0.24, 0.11, 0.03, 0.96), ThemeFactory.COL_AMBER, 2, 1, 14, 5)
	mp_sb.shadow_size = 0
	if ThemeFactory._skin() == "modern":
		mp_sb.set_corner_radius_all(2)
		mp_sb.set_border_width_all(1)
		mp_sb.border_color = Color(ThemeFactory.COL_AMBER, 0.55)
		mp_sb.bg_color = Color(ThemeFactory.COL_AMBER.r, ThemeFactory.COL_AMBER.g, ThemeFactory.COL_AMBER.b, 0.12)
	mp_p.add_theme_stylebox_override("panel", mp_sb)
	_mp_label = Label.new()
	_mp_label.text = "14 DNA"
	_mp_label.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_mp_label.add_theme_font_size_override("font_size", 20)
	_mp_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.56))
	mp_p.add_child(_mp_label)
	th.add_child(mp_p)

	var bx := Button.new()
	_btn_close = bx
	bx.text = "✕ WORLD MAP"
	bx.custom_minimum_size = Vector2(128, 36)
	ThemeFactory.style_ghost_button(bx, 13)
	bx.pressed.connect(close)
	th.add_child(bx)

	# --- CENTER AREA: SWITCHES BETWEEN DISEASE OVERVIEW AND FULL-WIDTH PROGRESSIVE HEX WEB ---
	var mid_stack := Control.new()
	mid_stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root_v.add_child(mid_stack)

	# 1. Progressive Hex Web Canvas (100% full width — plenty of space for all 30 radial symptoms!)
	_tree_view = PanelContainer.new()
	_tree_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tree_view.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER, 2, 1, 4, 4))
	ThemeFactory.decorate_panel(_tree_view)
	mid_stack.add_child(_tree_view)

	_graph_canvas = _ProgressiveHexCanvas.new()
	_graph_canvas.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_graph_canvas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph_canvas.node_selected.connect(_on_node_selected)
	_graph_canvas.node_hovered.connect(_on_node_hovered)
	_graph_canvas.node_double_clicked.connect(_on_node_double_clicked)
	_tree_view.add_child(_graph_canvas)

	# 2. Disease Overview Tab
	_build_disease_overview(mid_stack)

	# --- BOTTOM BAR (EXACT PLAGUE INC PC LAYOUT: SELECTED TRAIT + EVOLVE LEFT | INFECTIVITY/SEVERITY/LETHALITY RIGHT) ---
	var bot_p := PanelContainer.new()
	bot_p.custom_minimum_size = Vector2(0, 126)
	bot_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 10))
	ThemeFactory.decorate_panel(bot_p)
	root_v.add_child(bot_p)

	var bh := HBoxContainer.new()
	bh.add_theme_constant_override("separation", 20)
	bot_p.add_child(bh)

	# The selected trait's icon, in a hex, so the panel reads as that trait at a glance
	_ins_icon = _HexIcon.new()
	_ins_icon.custom_minimum_size = Vector2(78, 78)
	_ins_icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bh.add_child(_ins_icon)

	# Left: Selected Trait Info + Evolve/Devolve buttons
	var ins_v := VBoxContainer.new()
	ins_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ins_v.add_theme_constant_override("separation", 4)
	bh.add_child(ins_v)

	var ih := HBoxContainer.new()
	ih.add_theme_constant_override("separation", 10)
	_ins_title = Label.new()
	_ins_title.text = "Pick a trait"
	_ins_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_ins_title.add_theme_font_size_override("font_size", 25)
	ih.add_child(_ins_title)
	_ins_badge = Label.new()
	_ins_badge.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_badge.add_theme_font_size_override("font_size", 11)
	ih.add_child(_ins_badge)
	ins_v.add_child(ih)

	_ins_desc = Label.new()
	_ins_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_desc.add_theme_font_size_override("font_size", 13)
	_ins_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	ins_v.add_child(_ins_desc)

	_ins_effects = Label.new()
	_ins_effects.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_effects.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_effects.add_theme_font_size_override("font_size", 11)
	_ins_effects.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	ins_v.add_child(_ins_effects)

	# Middle: Chunky EVOLVE & DEVOLVE buttons
	var btn_v := VBoxContainer.new()
	btn_v.custom_minimum_size = Vector2(182, 0)
	btn_v.alignment = BoxContainer.ALIGNMENT_CENTER
	btn_v.add_theme_constant_override("separation", 8)
	_btn_evolve = Button.new()
	_btn_evolve.text = "EVOLVE"
	_btn_evolve.custom_minimum_size = Vector2(182, 48)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_CRIMSON, 18)
	_btn_evolve.pressed.connect(_on_evolve_pressed)
	btn_v.add_child(_btn_evolve)

	_btn_devolve = Button.new()
	_btn_devolve.text = "REMOVE"
	_btn_devolve.custom_minimum_size = Vector2(182, 34)
	ThemeFactory.style_ghost_button(_btn_devolve, 13)
	_btn_devolve.pressed.connect(_on_devolve_pressed)
	btn_v.add_child(_btn_devolve)
	bh.add_child(btn_v)

	# Right: Iconic Stacked INFECTIVITY / SEVERITY / LETHALITY Bars!
	var bars_v := VBoxContainer.new()
	bars_v.custom_minimum_size = Vector2(360, 0)
	bars_v.alignment = BoxContainer.ALIGNMENT_CENTER
	bars_v.add_theme_constant_override("separation", 8)
	bh.add_child(bars_v)

	for s_info in [
		["dispersal", "INFECTIVITY", ThemeFactory.COL_BONE],
		["salience", "SEVERITY", ThemeFactory.COL_AMBER],
		["virulence", "LETHALITY", ThemeFactory.COL_CRIMSON],
	]:
		var key: String = str(s_info[0])
		var col: Color = s_info[2]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var nl := Label.new()
		nl.text = str(s_info[1])
		nl.custom_minimum_size = Vector2(104, 0)
		nl.add_theme_font_override("font", ThemeFactory.font_caps())
		nl.add_theme_font_size_override("font_size", 12)
		nl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
		row.add_child(nl)

		var bar := _DeltaBar.new()
		bar.bar_color = col
		bar.max_val = 130.0 if key in ["dispersal", "virulence"] else 100.0
		bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.custom_minimum_size = Vector2(150, 14)
		row.add_child(bar)

		var dl := Label.new()
		dl.custom_minimum_size = Vector2(54, 0)
		dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		dl.add_theme_font_override("font", ThemeFactory.font_mono())
		dl.add_theme_font_size_override("font_size", 12)
		row.add_child(dl)

		_stat_bars[key] = {"bar": bar, "delta_lbl": dl}
		bars_v.add_child(row)

	_tape = TapeMonitor.new()
	add_child(_tape)


func _build_disease_overview(parent: Control) -> void:
	_disease_view = PanelContainer.new()
	_disease_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_disease_view.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER, 2, 1, 24, 18))
	ThemeFactory.decorate_panel(_disease_view)
	_disease_view.visible = false
	parent.add_child(_disease_view)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 28)
	_disease_view.add_child(h)

	# Left: 3D Specimen Chamber + Core Info
	var lv := VBoxContainer.new()
	lv.custom_minimum_size = Vector2(348, 0)
	lv.add_theme_constant_override("separation", 12)
	h.add_child(lv)

	var spec_p := PanelContainer.new()
	spec_p.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var spec_reticle := _OverviewAperture.new()
	_ov_aperture = spec_reticle
	spec_reticle.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	spec_reticle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	spec_p.add_child(spec_reticle)
	var spec_m := MarginContainer.new()
	spec_m.add_theme_constant_override("margin_top", 8)
	spec_m.add_theme_constant_override("margin_bottom", 24)
	spec_m.add_theme_constant_override("margin_left", 16)
	spec_m.add_theme_constant_override("margin_right", 16)
	_ov_specimen = TextureRect.new()
	var add_mat := CanvasItemMaterial.new()
	add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD   # its black studio backdrop drops away
	_ov_specimen.material = add_mat
	_ov_specimen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ov_specimen.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_ov_specimen.custom_minimum_size = Vector2(288, 228)
	spec_m.add_child(_ov_specimen)
	spec_p.add_child(spec_m)
	lv.add_child(spec_p)

	_ov_title = Label.new()
	_ov_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_ov_title.add_theme_font_size_override("font_size", 28)
	lv.add_child(_ov_title)

	_ov_mech = Label.new()
	_ov_mech.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ov_mech.add_theme_font_size_override("font_size", 13)
	_ov_mech.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lv.add_child(_ov_mech)

	# The special ability under the strain's rule: what it does and whether it can be used now (the column
	# below the specimen was empty)
	var ab_gap := Control.new()
	ab_gap.custom_minimum_size = Vector2(0, 8)
	lv.add_child(ab_gap)
	var ab_h := HBoxContainer.new()
	ab_h.add_theme_constant_override("separation", 12)
	_ov_ab_rule = ColorRect.new()
	_ov_ab_rule.custom_minimum_size = Vector2(3, 0)
	ab_h.add_child(_ov_ab_rule)
	var ab_v := VBoxContainer.new()
	ab_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ab_v.add_theme_constant_override("separation", 3)
	_ov_ab_title = Label.new()
	_ov_ab_title.add_theme_font_override("font", ThemeFactory.font_caps())
	_ov_ab_title.add_theme_font_size_override("font_size", 12)
	ab_v.add_child(_ov_ab_title)
	_ov_ab_desc = Label.new()
	_ov_ab_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ov_ab_desc.add_theme_font_override("font", ThemeFactory.font_display())
	_ov_ab_desc.add_theme_font_size_override("font_size", 15)
	ab_v.add_child(_ov_ab_desc)
	_ov_ab_state = Label.new()
	_ov_ab_state.add_theme_font_override("font", ThemeFactory.font_mono())
	_ov_ab_state.add_theme_font_size_override("font_size", 11)
	ab_v.add_child(_ov_ab_state)
	ab_h.add_child(ab_v)
	lv.add_child(ab_h)

	# Right: Spread Summary, Climate/Vector Resistances, and Active Evolved Traits Summary
	var rv := VBoxContainer.new()
	rv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rv.add_theme_constant_override("separation", 14)
	h.add_child(rv)

	# The outbreak in four figures
	var fig_row := HBoxContainer.new()
	fig_row.add_theme_constant_override("separation", 10)
	_ov_figs["inf"] = _make_ov_fig(fig_row, "INFECTED", ThemeFactory.COL_CRIMSON_HOT)
	_ov_figs["dead"] = _make_ov_fig(fig_row, "DEAD", Color(0.76, 0.80, 0.84))
	_ov_figs["reach"] = _make_ov_fig(fig_row, "COUNTRIES", ThemeFactory.COL_TEXT)
	_ov_figs["cure"] = _make_ov_fig(fig_row, "CURE", ThemeFactory.COL_CYAN)
	rv.add_child(fig_row)

	# What the disease is good at: climate, wealth and travel, each as a small gauge
	rv.add_child(ThemeFactory.make_section_header("STRENGTHS", ThemeFactory.COL_TEXT_MUTED))
	var res_row := HBoxContainer.new()
	res_row.add_theme_constant_override("separation", 8)
	for k in [["cold", "COLD"], ["heat", "HEAT"], ["rich", "RICH NATIONS"], ["air", "PLANES"], ["sea", "SHIPS"], ["land", "BORDERS"]]:
		_ov_res[k[0]] = _make_ov_gauge(res_row, str(k[1]))
	# 1919 has no passenger flights, so a planes gauge would only mislead
	(_ov_res["air"]["box"] as Control).visible = bool(sim_data.era.get("flights", true))
	rv.add_child(res_row)

	# Evolved traits, one row each with its icon. A long run of traits scrolls in place instead of pushing
	# the chart under the bottom bar (see _fit_overview).
	_ov_trait_scroll = ScrollContainer.new()
	_ov_trait_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_ov_trait_scroll.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	rv.add_child(_ov_trait_scroll)
	var tr_h := HBoxContainer.new()
	tr_h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tr_h.add_theme_constant_override("separation", 12)
	_ov_trait_scroll.add_child(tr_h)
	_ov_trait_box = tr_h
	rv.resized.connect(func(): call_deferred("_fit_overview"))
	parent.resized.connect(func(): call_deferred("_fit_overview"))

	# How the outbreak has gone so far, filling the rest of the page (clean unboxed section header + chart)
	var chart_p := PanelContainer.new()
	_ov_chart_panel = chart_p
	chart_p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	chart_p.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 6)
	cv.add_child(ThemeFactory.make_section_header("HOW IT HAS GONE", ThemeFactory.COL_CRIMSON))
	_ov_chart = TimelineChart.new()
	_ov_chart.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_ov_chart.custom_minimum_size = Vector2(0, 140)
	cv.add_child(_ov_chart)
	chart_p.add_child(cv)
	rv.add_child(chart_p)
	_ov_traits_tr = _make_trait_col(tr_h, "TRANSMISSION", ThemeFactory.COL_AMBER)
	_ov_traits_sy = _make_trait_col(tr_h, "SYMPTOMS", ThemeFactory.COL_CRIMSON_HOT)
	_ov_traits_ab = _make_trait_col(tr_h, "ABILITIES", Color(0.60, 0.66, 0.70))


func _make_ov_fig(parent: Control, hdr_s: String, col: Color) -> Label:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(2, 8))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", ThemeFactory.fig_gap())
	var h := Label.new()
	h.text = hdr_s
	h.add_theme_font_override("font", ThemeFactory.font_caps())
	h.add_theme_font_size_override("font_size", 11)
	h.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(h)
	var val := Label.new()
	val.add_theme_font_override("font", ThemeFactory.font_display_bold())
	val.add_theme_font_size_override("font_size", 26)
	val.add_theme_color_override("font_color", col)
	v.add_child(val)
	var sub := Label.new()
	sub.add_theme_font_override("font", ThemeFactory.font_mono())
	sub.add_theme_font_size_override("font_size", 10)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(sub)
	val.set_meta("sub", sub)
	p.add_child(v)
	parent.add_child(p)
	return val


func _make_ov_gauge(parent: Control, hdr_s: String) -> Dictionary:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var gsb := StyleBoxEmpty.new()   # an unboxed gauge: label and value over a thin bar
	gsb.content_margin_top = 2
	gsb.content_margin_bottom = 2
	p.add_theme_stylebox_override("panel", gsb)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	var h := HBoxContainer.new()
	var l := Label.new()
	l.text = hdr_s
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 9)
	l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	h.add_child(l)
	var val := Label.new()
	val.add_theme_font_override("font", ThemeFactory.font_display_bold())
	val.add_theme_font_size_override("font_size", 14)
	h.add_child(val)
	v.add_child(h)
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.max_value = 1.0
	bar.step = 0.0
	bar.custom_minimum_size = Vector2(0, 4)
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color(ThemeFactory.COL_BONE, 0.75)
	bar.add_theme_stylebox_override("fill", fill)
	v.add_child(bar)
	p.add_child(v)
	parent.add_child(p)
	return {"val": val, "bar": bar, "box": p}


## Gives the evolved-trait lists the room left over after everything else on the overview, keeping at least
## OV_CHART_MIN for the chart; the lists scroll when they hold more than that.
const OV_CHART_MIN: float = 152.0
const OV_TRAITS_MIN: float = 170.0   # the trait lists' header and about three rows


func _fit_overview() -> void:
	if _ov_trait_scroll == null or _ov_trait_box == null:
		return
	var rv: Control = _ov_trait_scroll.get_parent() as Control
	if rv == null or rv.size.y <= 1.0:
		return
	# The page's own height, not the column's, sets the room: an overflowing column reports its overflow.
	var mid: Control = _disease_view.get_parent() as Control
	var page_h: float = mid.size.y if mid != null else rv.size.y
	var avail: float = rv.size.y
	if mid != null and page_h > 1.0:
		var sb: StyleBox = _disease_view.get_theme_stylebox("panel")
		avail = minf(avail, page_h - (sb.get_minimum_size().y if sb != null else 0.0))
	var sep: float = float(rv.get_theme_constant("separation"))
	var others: float = 0.0
	var n: int = 0
	for c in rv.get_children():
		if c is Control and (c as Control).visible:
			n += 1
			if c != _ov_trait_scroll and c != _ov_chart_panel:
				others += (c as Control).get_combined_minimum_size().y
	var fixed: float = others + sep * float(maxi(0, n - 1))
	var want: float = _ov_trait_box.get_combined_minimum_size().y + 6.0
	# A short page (big Interface Size or a low window) gets a smaller specimen and chart, but only when the full
	# chart would leave the trait lists less than about three rows; otherwise nothing changes
	var tight: bool = avail - fixed - OV_CHART_MIN < minf(want, OV_TRAITS_MIN)
	var spec_min := Vector2(210, 140) if tight else Vector2(288, 228)
	if _ov_ab_desc != null:
		_ov_ab_desc.visible = not tight   # a short page keeps the ability's name and state, not its description
	if _ov_specimen.custom_minimum_size != spec_min:
		_ov_specimen.custom_minimum_size = spec_min
	var chart_min: float = 84.0 if tight else 140.0
	if absf(_ov_chart.custom_minimum_size.y - chart_min) > 0.5:
		_ov_chart.custom_minimum_size.y = chart_min
	var chart_room: float = maxf(110.0 if tight else OV_CHART_MIN, _ov_chart_panel.get_combined_minimum_size().y)
	var room: float = avail - fixed - chart_room
	var h: float = clampf(want, 60.0, maxf(60.0, room))
	if absf(_ov_trait_scroll.custom_minimum_size.y - h) > 0.5:
		_ov_trait_scroll.custom_minimum_size.y = h


func _make_trait_col(parent: Control, hdr_s: String, col: Color) -> GridContainer:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER, 2, 1, 12, 8))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 5)
	var hh := HBoxContainer.new()
	var h := Label.new()
	h.text = hdr_s
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_theme_font_override("font", ThemeFactory.font_caps())
	h.add_theme_font_size_override("font_size", 13)
	h.add_theme_color_override("font_color", col)
	hh.add_child(h)
	var cnt := Label.new()
	cnt.add_theme_font_override("font", ThemeFactory.font_mono())
	cnt.add_theme_font_size_override("font_size", 11)
	cnt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	hh.add_child(cnt)
	v.add_child(hh)
	v.add_child(ThemeFactory.make_divider(false))
	var rows := GridContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rows.add_theme_constant_override("h_separation", 12)
	rows.add_theme_constant_override("v_separation", 2)
	rows.set_meta("count", cnt)
	rows.set_meta("col", col)
	v.add_child(rows)
	p.add_child(v)
	parent.add_child(p)
	return rows


func _ov_icon(icon_name: String) -> Texture2D:
	if _ov_icon_cache.has(icon_name): return _ov_icon_cache[icon_name]
	var path: String = "res://assets/icons/node_%s.png" % icon_name
	var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
	_ov_icon_cache[icon_name] = tex
	return tex


func _fill_trait_col(rows: GridContainer, items: Array, empty_s: String) -> void:
	for ch in rows.get_children():
		rows.remove_child(ch)
		ch.queue_free()
	(rows.get_meta("count") as Label).text = str(items.size()) if not items.is_empty() else ""
	# a long list folds into two columns before it starts to scroll
	rows.columns = 2 if items.size() > 6 else 1
	call_deferred("_fit_overview")
	if items.is_empty():
		var e := Label.new()
		e.text = empty_s
		e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		e.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		e.add_theme_font_size_override("font_size", 12)
		e.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		rows.add_child(e)
		return
	var col: Color = rows.get_meta("col")
	for it in items:
		var r := HBoxContainer.new()
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.add_theme_constant_override("separation", 8)
		var ic := TextureRect.new()
		ic.custom_minimum_size = Vector2(22, 22)
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.texture = _ov_icon(str(it["icon"]))
		ic.custom_minimum_size = Vector2(26, 26)
		r.add_child(ic)
		var n := Label.new()
		n.text = str(it["name"])
		n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		n.clip_text = true
		n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		n.tooltip_text = str(it["name"])   # a narrow column (big Interface Size) trims long names
		n.mouse_filter = Control.MOUSE_FILTER_PASS
		n.custom_minimum_size = Vector2(60, 0)
		n.add_theme_font_size_override("font_size", 13)
		r.add_child(n)
		if bool(it["mutated"]):
			var m := Label.new()
			m.text = "MUTATED"
			m.add_theme_font_override("font", ThemeFactory.font_mono())
			m.add_theme_font_size_override("font_size", 9)
			m.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET)
			r.add_child(m)
		rows.add_child(r)


func _select_tab(tab_id: String) -> void:
	var changed: bool = tab_id != current_tab or not _tab_opened_once
	_tab_opened_once = true
	current_tab = tab_id
	if _tape:
		_tape.hide_tape(true)
	for tid in _tab_buttons.keys():
		var info: Dictionary = _tab_buttons[tid]
		var btn: Button = info["btn"]
		ThemeFactory.style_choice(btn, tid == tab_id, info["col"], 14)
		if info.get("badge") != null:
			# leave room on the right for the count
			for st_name in ["normal", "hover", "pressed", "disabled"]:
				var tsb: StyleBox = btn.get_theme_stylebox(st_name)
				if tsb is StyleBoxFlat:
					(tsb as StyleBoxFlat).content_margin_right = 34

	var is_ov: bool = (tab_id == "disease")
	_disease_view.visible = is_ov
	_tree_view.visible = not is_ov
	if visible and not bool(GameState.settings.get("reduced_motion", false)):
		var shown: Control = _disease_view if is_ov else _tree_view
		shown.modulate.a = 0.0
		create_tween().tween_property(shown, "modulate:a", 1.0, 0.18)

	if engine != null and not is_ov:
		var visible_nodes: Array = _get_revealed_nodes(tab_id)
		if selected_node_id == "" or not _list_has_id(visible_nodes, selected_node_id):
			selected_node_id = str(visible_nodes[0]["id"]) if not visible_nodes.is_empty() else ""
	_refresh_all()
	if changed and not is_ov and visible:
		_graph_canvas.cascade_in()


func _get_revealed_nodes(cat: String) -> Array:
	var out: Array = []
	for n in sim_data.get_nodes_for_archetype(cat, engine.state.archetype_id):
		if engine.is_node_revealed(str(n["id"])):
			out.append(n)
	return out


func _list_has_id(nodes: Array, nid: String) -> bool:
	for n in nodes:
		if str(n["id"]) == nid: return true
	return false


func _on_node_selected(nid: String) -> void:
	selected_node_id = nid
	AudioManager.play_sfx("ui_click")
	_refresh_inspector()
	_graph_canvas.selected_id = nid
	_graph_canvas.queue_redraw()


func _on_node_hovered(nid: String) -> void:
	hovered_node_id = nid
	_refresh_stat_preview()
	_update_tape(nid)


## Plays the symptom's found-footage tape on the little CRT, on the side of the web away from the hex.
func _update_tape(nid: String) -> void:
	if _tape == null:
		return
	_tape_token += 1
	var want: bool = nid != "" and current_tab in ["symptoms", "transmission", "abilities", "undeath"] and bool(GameState.settings.get("symptom_tapes", true)) 		and TapeMonitor.has_tape(nid) and sim_data.upgrade_by_id.has(nid)
	_tape_zoom(1.0)
	if not want:
		# a short grace period so sliding between neighbouring hexes doesn't blink the monitor
		var tok: int = _tape_token
		get_tree().create_timer(0.16).timeout.connect(func():
			if tok == _tape_token:
				_tape.hide_tape()
		)
		return
	var n: Dictionary = sim_data.upgrade_by_id[nid]
	var area: Rect2 = _tree_view.get_global_rect()
	var w: float = clampf(area.size.x * 0.27, 300.0, 430.0)
	var h: float = TapeMonitor.height_for(w)
	var on_right: bool = _graph_canvas._node_pos(n).x < _graph_canvas.size.x * 0.5
	var x: float = area.end.x - w - 22.0 if on_right else area.position.x + 22.0
	var pos := Vector2(x, area.position.y + 34.0) - get_global_rect().position
	_tape.size = Vector2(w, h)
	# it grows from its outer top corner, toward the middle of the screen
	_tape.pivot_offset = Vector2(w, 0.0) if on_right else Vector2.ZERO
	if _tape.visible and _tape.position.distance_to(pos) > 4.0 and not bool(GameState.settings.get("reduced_motion", false)):
		create_tween().tween_property(_tape, "position", pos, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	else:
		_tape.position = pos
	_tape.show_tape(nid, str(n.get("name", nid)))
	# linger on a trait for a second and the tape grows so the footage is actually watchable
	var tok2: int = _tape_token
	get_tree().create_timer(1.0).timeout.connect(func():
		if tok2 == _tape_token and _tape.visible:
			var area2: Rect2 = _tree_view.get_global_rect()
			var max_w: float = (area2.size.x - 44.0) / maxf(1.0, _tape.size.x)
			var max_h: float = (area2.size.y - 44.0) / maxf(1.0, _tape.size.y)
			_tape_zoom(clampf(minf(area2.size.x * 0.40 / maxf(1.0, _tape.size.x), minf(max_w, max_h)), 1.0, 1.65))
	)


var _tape_zoom_tw: Tween = null


func _tape_zoom(target: float) -> void:
	if _tape == null or is_equal_approx(_tape.scale.x, target):
		return
	if _tape_zoom_tw:
		_tape_zoom_tw.kill()
	if bool(GameState.settings.get("reduced_motion", false)) or target < _tape.scale.x and target <= 1.0 and not _tape.visible:
		_tape.scale = Vector2.ONE * target
		return
	_tape_zoom_tw = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tape_zoom_tw.tween_property(_tape, "scale", Vector2.ONE * target, 0.32 if target > 1.0 else 0.14)


func _on_node_double_clicked(nid: String) -> void:
	selected_node_id = nid
	if engine != null and engine.can_evolve(nid)["ok"]:
		_on_evolve_pressed()


var _mp_shown: int = -1

## The DNA counter rolls to its new value; spending flashes it, gaining warms it.
func _set_dna_display(mp: int) -> void:
	if _mp_shown < 0 or not visible or bool(GameState.settings.get("reduced_motion", false)):
		_mp_shown = mp
		_mp_label.text = "%d DNA" % mp
		return
	if mp == _mp_shown:
		return
	var from: int = _mp_shown
	_mp_shown = mp
	var spent: bool = mp < from
	var t := create_tween()
	t.tween_method(func(v: float): _mp_label.text = "%d DNA" % int(round(v)), float(from), float(mp), 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_mp_label.pivot_offset = _mp_label.size * 0.5
	var f := create_tween()
	f.tween_property(_mp_label, "scale", Vector2.ONE * (0.90 if spent else 1.10), 0.07)
	f.tween_property(_mp_label, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_mp_label.modulate = Color(1.0, 0.70, 0.55) if spent else Color(1.2, 1.15, 0.9)
	f.parallel().tween_property(_mp_label, "modulate", Color.WHITE, 0.4)


func _on_evolve_pressed() -> void:
	if engine == null: return
	if current_tab == "disease":
		AudioManager.play_sfx("ui_click")
		_select_tab("symptoms")
		return
	if selected_node_id == "": return
	var before_rev: Dictionary = {}
	for n in _get_revealed_nodes(current_tab):
		before_rev[str(n["id"])] = true

	if engine.evolve(selected_node_id):
		AudioManager.play_sfx("evolve_purchase")
		# DNA visibly leaves the counter and flows into the hex before it bursts
		var from_pt: Vector2 = _mp_label.get_global_rect().get_center() - _graph_canvas.get_global_rect().position
		_graph_canvas.trigger_purchase_burst(selected_node_id, from_pt)
		# Trigger pop-in reveal animation for every newly uncovered child hex!
		for n in _get_revealed_nodes(current_tab):
			var nid: String = str(n["id"])
			if not before_rev.has(nid):
				_graph_canvas.trigger_reveal_pop(nid)
		_refresh_all()
		state_changed.emit()


func _on_devolve_pressed() -> void:
	if engine == null or selected_node_id == "": return
	if engine.devolve(selected_node_id):
		if not _list_has_id(_get_revealed_nodes(current_tab), selected_node_id):
			selected_node_id = ""
		AudioManager.play_sfx("ui_close")
		_refresh_all()
		state_changed.emit()


func _refresh_all() -> void:
	if engine == null: return
	var st: SimState = engine.state
	_set_dna_display(st.mp)
	if _header_title != null:
		_header_title.text = st.strain_name.to_upper()
	_refresh_tab_badges()
	# The strain's name is the title above; this line is its type and what its type is doing right now
	if st.archetype_id == "bacteria":
		_header_sub.text = "Bacteria  ·  %s  ·  Removing a trait refunds most of its DNA" % ("No balanced trait sets yet" if st.resonance_tiers <= 0 else ("%d balanced trait set%s" % [st.resonance_tiers, "" if st.resonance_tiers == 1 else "s"]))
	elif st.archetype_id == "virus":
		_header_sub.text = "Virus  ·  Next mutation %d%%  ·  %d mutation%s so far  ·  Removing costs %d DNA" % [int(st.drift_meter), st.mutation_count, "" if st.mutation_count == 1 else "s", int(st.stats.get("devolve_flat_cost", 3))]
	elif st.archetype_id == "parasite":
		_header_sub.text = "Parasite  ·  Borders leak %d%% more  ·  %s" % [int(round(float(st.stats.get("corridor_bypass", 0.0)) * 100.0)), ("Puppet Hosts active" if st.puppet_ticks > 0 else "Hosts hide their symptoms")]
	elif st.archetype_id == "prion":
		_header_sub.text = "Prion  ·  Lethality +%.1f on its own so far  ·  %s" % [st.prion_creep, ("Dormant: the Cure is stalled" if st.dormancy_ticks > 0 else "Cure research %d%% slower" % int(round(float(st.stats.get("research_dampen", 0.0)) * 100.0)))]
	elif st.archetype_id == "revenant":
		var walking: float = st.global_risen
		_header_sub.text = "Revenant  ·  %d%% of the dead get back up  ·  %s" % [int(round(float(st.stats.get("rise_rate", 0.0)) * 100.0)), ("Uprising: the graves are open" if st.uprising_ticks > 0 else ("%s walking dead" % FormatUtil.format_pop(walking) if walking >= 1.0 else "No walking dead yet"))]
	else:
		_header_sub.text = "Fungus  ·  Spore Burst hits %d countries" % int(st.stats.get("spore_volley_power", 4))
	_header_sub.text = EraStyle.get_s("evo_line", "Modern day") + "  ·  " + _header_sub.text

	if current_tab == "disease":
		_refresh_disease_overview()
		# The lists may have grown, and the page was last fitted while hidden: fit again now it shows
		call_deferred("_fit_overview")
	else:
		var all_cat: Array = sim_data.get_nodes_for_archetype(current_tab, st.archetype_id)
		var rev_cat: Array = _get_revealed_nodes(current_tab)
		_graph_canvas.bind(engine, current_tab, rev_cat, all_cat.size(), selected_node_id)
	_refresh_inspector()


func _refresh_tab_badges() -> void:
	var st: SimState = engine.state
	for tid in _tab_buttons.keys():
		var badge: _TabBadge = _tab_buttons[tid].get("badge")
		if badge == null:
			continue
		var owned_n: int = 0
		var ready: bool = false
		for n in sim_data.get_nodes_for_archetype(tid, st.archetype_id):
			var nid: String = str(n["id"])
			if st.owned_upgrades.has(nid):
				owned_n += 1
		for n in _get_revealed_nodes(tid):
			if not st.owned_upgrades.has(str(n["id"])) and bool(engine.can_evolve(str(n["id"]))["ok"]):
				ready = true
				break
		badge.set_state(owned_n, ready, _tab_buttons[tid]["col"])


func _refresh_disease_overview() -> void:
	var st: SimState = engine.state
	if _ov_chart != null:
		_ov_chart.set_data(st.snapshots)
	var arch: Dictionary = sim_data.archetype_by_id[st.archetype_id]
	var art_path: String = str(arch["specimen_art"])
	if ResourceLoader.exists(art_path):
		_ov_specimen.texture = load(art_path)
	_ov_title.text = "%s  ·  %s" % [st.strain_name.to_upper(), str(arch["name"]).to_upper()]
	_ov_mech.text = "%s: %s" % [str(arch["mechanic_title"]), str(arch["mechanic_desc"])]
	if _ov_ab_title != null:
		var acc := Color(str(arch.get("accent_color", "#ff9e2c")))
		_ov_ab_rule.color = acc
		_ov_ab_title.text = "SPECIAL ABILITY  ·  " + str(arch.get("active_ability_name", "")).to_upper()
		_ov_ab_title.add_theme_color_override("font_color", acc)
		_ov_ab_desc.text = str(arch.get("active_ability_desc", ""))
		var use: Dictionary = engine.can_use_active_ability()
		if bool(use.get("ok", false)):
			_ov_ab_state.text = "READY  ·  %d DNA  ·  USE IT FROM THE MAP" % int(use.get("cost", 0))
			_ov_ab_state.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
		else:
			_ov_ab_state.text = "%s  ·  %d DNA" % [str(use.get("reason", "")).to_upper(), int(use.get("cost", 0))]
			_ov_ab_state.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	var tot: float = maxf(1.0, st.total_pop)
	_ov_figs["inf"].text = FormatUtil.format_exact_short(st.global_active)
	(_ov_figs["inf"].get_meta("sub") as Label).text = "%s of the world" % FormatUtil.format_pct(st.global_active / tot)
	_ov_figs["dead"].text = FormatUtil.format_exact_short(st.global_collapsed + st.global_risen)
	(_ov_figs["dead"].get_meta("sub") as Label).text = ("%s of the world" % FormatUtil.format_pct((st.global_collapsed + st.global_risen) / tot)) + (("  ·  %s walking" % FormatUtil.format_exact_short(st.global_risen)) if st.global_risen >= 1.0 else "")
	_ov_figs["reach"].text = "%d" % st.regions_reached
	(_ov_figs["reach"].get_meta("sub") as Label).text = "of %d reached" % sim_data.regions.size()
	_ov_figs["cure"].text = "%d%%" % int(floor(st.research_progress))
	(_ov_figs["cure"].get_meta("sub") as Label).text = "deployed" if st.research_deployed else ("in progress" if st.research_discovered else "not started")

	var gauges: Array = [
		["cold", float(st.stats["polar_adapt"]), 1.0, true],
		["heat", float(st.stats["arid_adapt"]), 1.0, true],
		["rich", float(st.stats["infra_pierce"]), 1.0, true],
		["air", float(st.stats["air_affinity"]), 3.0, false],
		["sea", float(st.stats["sea_affinity"]), 3.0, false],
		["land", float(st.stats["land_affinity"]), 3.0, false],
	]
	for g in gauges:
		var gd: Dictionary = _ov_res[g[0]]
		var v: float = float(g[1])
		(gd["val"] as Label).text = ("%d%%" % int(round(v * 100.0))) if bool(g[3]) else ("×%.1f" % v)
		var bar: ProgressBar = gd["bar"]
		bar.value = clampf(v / float(g[2]), 0.0, 1.0)
		var strong: bool = bar.value >= 0.5
		(gd["val"] as Label).add_theme_color_override("font_color", ThemeFactory.COL_BONE if strong else ThemeFactory.COL_TEXT_MUTED)

	var tr_l: Array = []
	var sy_l: Array = []
	var ab_l: Array = []
	for nid in st.owned_upgrades.keys():
		var nd: Dictionary = sim_data.upgrade_by_id.get(nid, {})
		if nd.is_empty(): continue
		var it: Dictionary = {"name": str(nd["name"]), "icon": str(nd.get("icon", "")), "mutated": str(st.owned_upgrades[nid].get("origin", "")) == "mutated"}
		match str(nd["category"]):
			"transmission": tr_l.append(it)
			"symptoms": sy_l.append(it)
			_: ab_l.append(it)
	if _ov_aperture != null:
		var tk: Array = []
		var groups: Array = [[tr_l, Color(1.0, 0.76, 0.30)], [sy_l, Color(0.95, 0.30, 0.28)], [ab_l, Color(0.62, 0.88, 1.0)]]
		for g in groups:
			if not (g[0] as Array).is_empty() and not tk.is_empty():
				tk.append(null)
			for it2 in g[0]:
				tk.append(ThemeFactory.COL_VIOLET if bool(it2["mutated"]) else g[1])
		var mixv := Vector3(maxf(0.0, float(st.stats.get("dispersal", 0.0))), maxf(0.0, float(st.stats.get("salience", 0.0))) * 1.6,
			maxf(0.0, float(st.stats.get("virulence", 0.0))) * 1.6)
		_ov_aperture.set_state(st.global_active / tot, mixv, st.archetype_id, tk, st.strain_name.hash())
		var leth: float = clampf(mixv.z / maxf(1.0, mixv.x + mixv.y + mixv.z), 0.0, 1.0)
		_ov_specimen.self_modulate = Color(1.0, 1.0 - 0.30 * leth, 1.0 - 0.36 * leth)
	_fill_trait_col(_ov_traits_tr, tr_l, "None yet. Transmission spreads the disease further.")
	_fill_trait_col(_ov_traits_sy, sy_l, "None yet. Symptoms make it deadlier, and get it noticed.")
	_fill_trait_col(_ov_traits_ab, ab_l, "None yet. Abilities beat cold, heat, drugs and the Cure.")


func _refresh_inspector() -> void:
	if engine == null: return
	if current_tab == "disease" or selected_node_id == "" or not sim_data.upgrade_by_id.has(selected_node_id):
		_ins_title.text = engine.state.strain_name.to_upper()
		_ins_icon.set_icon(load("res://assets/icons/node_dna.png"), ThemeFactory.COL_CRIMSON, true)
		_ins_badge.text = "OVERVIEW"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_ins_desc.text = "Open Transmission, Symptoms or Abilities to evolve new traits."
		var n_tr: int = engine.state.owned_upgrades.size()
		var n_mu: int = engine.state.mutation_count
		_ins_effects.text = "%d trait%s evolved  ·  %d mutation%s on its own" % [n_tr, "" if n_tr == 1 else "s", n_mu, "" if n_mu == 1 else "s"]
		_btn_evolve.disabled = false
		_btn_evolve.text = "OPEN SYMPTOMS →"
		_btn_devolve.disabled = true
		_btn_devolve.text = "REMOVE"
		_btn_devolve.visible = false   # nothing to remove on the overview
		_refresh_stat_preview()
		return

	var node: Dictionary = sim_data.upgrade_by_id[selected_node_id]
	var owned: bool = engine.state.owned_upgrades.has(selected_node_id)
	_btn_devolve.visible = owned   # only an evolved trait can be removed
	var ev_chk: Dictionary = engine.can_evolve(selected_node_id)
	var dv_chk: Dictionary = engine.can_devolve(selected_node_id)

	_ins_title.text = str(node["name"])
	_ins_desc.text = EraStyle.era_desc(str(node["desc"]))
	# 1919 has no passenger flights: say so on traits whose text promises planes
	if not bool(sim_data.era.get("flights", true)) and float((node.get("effects", {}) as Dictionary).get("air_affinity", 0.0)) > 0.0:
		_ins_desc.text += "  In 1919 there are no passenger flights, so only its other effects help."
	var cat_c: Color = ThemeFactory.COL_AMBER
	if str(node["category"]) == "symptoms": cat_c = ThemeFactory.COL_CRIMSON
	elif str(node["category"]) == "abilities": cat_c = Color(0.60, 0.66, 0.70)
	elif str(node["category"]) == "undeath": cat_c = COL_UNDEATH
	var icon_path: String = "res://assets/icons/node_%s.png" % str(node.get("icon", "dna"))
	_ins_icon.set_icon(load(icon_path) if ResourceLoader.exists(icon_path) else null, cat_c, owned)

	if owned:
		var orig: String = str(engine.state.owned_upgrades[selected_node_id].get("origin", "purchased"))
		_ins_badge.text = "MUTATED" if orig == "mutated" else "EVOLVED"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET if orig == "mutated" else ThemeFactory.COL_EMERALD)
	elif bool(ev_chk["ok"]):
		_ins_badge.text = "AVAILABLE"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	else:
		_ins_badge.text = str(ev_chk["reason"]).to_upper()
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)

	var eff: Dictionary = node.get("effects", {})
	var tags: Array[String] = []
	var rd_cap: float = 0.70 if engine.state.archetype_id == "prion" else 0.58
	var rd_at_cap: bool = (not owned) and float(engine.state.stats.get("research_dampen", 0.0)) >= rd_cap - 0.001
	for k in eff.keys():
		var v: float = float(eff[k])
		if absf(v) < 0.001:
			continue
		match str(k):
			"dispersal": tags.append("%s%.1f Infectivity" % ["+" if v > 0 else "−", absf(v)])
			"salience": tags.append("%s%.1f Severity" % ["+" if v > 0 else "−", absf(v)])
			"severity", "virulence": tags.append("%s%.1f Lethality" % ["+" if v > 0 else "−", absf(v)])
			"resilience": tags.append("+%d Toughness" % int(round(v)))
			"air_affinity": tags.append(("+%d%% by plane (no flights yet)" if not bool(sim_data.era.get("flights", true)) else "+%d%% by plane") % int(v * 100))
			"sea_affinity": tags.append("+%d%% by ship" % int(v * 100))
			"land_affinity": tags.append("+%d%% over land" % int(v * 100))
			"polar_adapt": tags.append("+%d%% in cold countries" % int(v * 100))
			"arid_adapt": tags.append("+%d%% in hot countries" % int(v * 100))
			"tropical_adapt": tags.append("+%d%% in humid countries" % int(v * 100))
			"infra_pierce": tags.append("+%d%% in rich countries" % int(v * 100))
			"corridor_bypass": tags.append("+%d%% through closed borders" % int(v * 100))
			"research_dampen": tags.append(("Cure %d%% slower (at cap)" if rd_at_cap else "Cure %d%% slower") % int(round(v * 100.0)))
			"instant_research_rollback": tags.append("Cure −%d%% right away" % int(v))
			"instant_spore_targets": tags.append("Infects %d countries" % int(v))
			"plasticity": tags.append("+%d mutation chance" % int(v))
			"urban_bonus": tags.append("+%d%% in cities" % int(round(v * 100.0)))
			"rural_bonus": tags.append("+%d%% in rural areas" % int(round(v * 100.0)))
			"mp_bonus_mult": tags.append("+%d%% DNA earned" % int(round(v * 100.0)))
			"recovery_dampen": tags.append("Recovery %d%% slower" % int(round(v * 100.0)))
			"burnout_shield": tags.append("%d%% less dead-host drag" % int(round(v * 100.0)))
			"detection_mult": tags.append("+%d%% harder to detect" % int(round(v * 100.0)))
			"mutation_mp_bonus": tags.append("+%d DNA on mutation" % int(round(v)))
			"mutation_research_rollback": tags.append("Cure −%.1f%% on mutation" % v)
			"prion_creep_rate": tags.append("+%.2f Prion lethality creep" % v)
			"resonance_amp": tags.append("Amplifies Adaptive Resonance")
			"spore_prefer_islands": tags.append("Targets islands first")
			"spore_volley_power": tags.append("+%d Spore Burst targets" % int(round(v)))
			"bite": tags.append("%s%.2f Bite" % ["+" if v > 0 else "−", absf(v)])
			"rise_rate": tags.append("+%d%% of the dead rise" % int(round(v * 100.0)))
			"rot_rate": tags.append(("Risen rot %d%% slower" if v < 0 else "Risen rot %d%% faster") % int(round(absf(v) / 0.022 * 100.0)))
			"horde_rate": tags.append("+%d%% hordes" % int(round(v * 100.0)))
			"risen_armour": tags.append(("Risen %d%% harder to kill" if v > 0 else "Risen %d%% easier to kill") % int(round(absf(v) * 100.0)))
			"risen_alarm": tags.append(("Risen cause %d%% less panic" if v < 0 else "Risen cause %d%% more panic") % int(round(absf(v) * 100.0)))
			"grave_rise": tags.append("Old graves open (%.2f%% of the dead a day)" % (v * 100.0))
			"uprising_mult": tags.append("Uprising +%d%% stronger" % int(round(v * 100.0)))
			"hunt_rate": tags.append("Survivors found %d%% faster" % int(round(v * 100.0)))
			"drift_rate": tags.append("+%d%% ghost ships" % int(round(v * 100.0)))
			"bite_infect": tags.append("%d%% of the bitten escape infected" % int(round(v * 100.0)))
	_ins_effects.text = "  ·  ".join(tags) if not tags.is_empty() else "Special trait"

	var cost: int = engine.get_node_cost(selected_node_id)
	# An owned trait's button reads as a quiet emerald "done" state, not a greyed-out failure
	var em: Color = ThemeFactory.COL_EMERALD
	if owned:
		_btn_evolve.add_theme_stylebox_override("disabled", ThemeFactory.make_button_style(Color(em.r * 0.12, em.g * 0.16, em.b * 0.12, 0.95), Color(em.r, em.g, em.b, 0.55)))
		_btn_evolve.add_theme_color_override("font_disabled_color", em.lightened(0.15))
	else:
		_btn_evolve.remove_theme_stylebox_override("disabled")
		_btn_evolve.remove_theme_color_override("font_disabled_color")
		ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_CRIMSON, 18)
	if owned:
		var delta: int = engine.get_devolve_delta(selected_node_id)
		_btn_evolve.disabled = true
		_btn_evolve.text = "✓  EVOLVED"
		var dv_ok: bool = bool(dv_chk["ok"])
		_btn_devolve.disabled = not dv_ok
		if dv_ok:
			_btn_devolve.text = ("REMOVE  ·  +%d DNA" % delta) if delta >= 0 else ("REMOVE  ·  COSTS %d DNA" % abs(delta))
			_btn_devolve.tooltip_text = ""
		else:
			var dv_reason: String = str(dv_chk.get("reason", ""))
			_btn_devolve.text = "REQUIRED" if dv_reason.to_lower().find("require") != -1 else "CAN'T REMOVE"
			_btn_devolve.tooltip_text = dv_reason
	else:
		_btn_evolve.text = "EVOLVE  ·  %d DNA" % cost
		_btn_evolve.disabled = not bool(ev_chk["ok"])
		_btn_devolve.text = "REMOVE"
		_btn_devolve.disabled = true
		_btn_devolve.tooltip_text = ""

	_refresh_stat_preview()


func _refresh_stat_preview() -> void:
	if engine == null: return
	var target_id: String = hovered_node_id if hovered_node_id != "" else (selected_node_id if current_tab != "disease" else "")
	var preview: Dictionary = {}
	if target_id != "" and sim_data.upgrade_by_id.has(target_id):
		preview = engine.preview_node_stats(target_id, engine.state.owned_upgrades.has(target_id))

	for key in _stat_bars.keys():
		var w: Dictionary = _stat_bars[key]
		var cur_v: float = float(engine.state.stats.get(key, 0.0))
		var after_v: float = float(preview["after"].get(key, cur_v)) if not preview.is_empty() else cur_v
		(w["bar"] as _DeltaBar).set_vals(cur_v, after_v)
		var diff_v: float = after_v - cur_v
		var dl: Label = w["delta_lbl"]
		var is_devolve_preview: bool = target_id != "" and engine.state.owned_upgrades.has(target_id)
		if absf(diff_v) >= 0.2 and is_devolve_preview:
			# Owned trait: show what devolving would do, in a neutral colour so it never reads as an error
			dl.text = "%s%.1f" % ["+" if diff_v > 0.0 else "−", absf(diff_v)]
			dl.tooltip_text = "If removed: %s%.1f" % ["+" if diff_v > 0.0 else "−", absf(diff_v)]
			dl.add_theme_color_override("font_color", Color(0.62, 0.70, 0.80))
		elif absf(diff_v) >= 0.2:
			dl.text = "%s%.1f" % ["+" if diff_v > 0.0 else "−", absf(diff_v)]
			if key == "salience":
				dl.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if diff_v < 0.0 else ThemeFactory.COL_AMBER)
			else:
				dl.add_theme_color_override("font_color", Color(1.0, 0.86, 0.45) if diff_v > 0.0 else Color(0.92, 0.46, 0.44))
		else:
			dl.text = "%d" % int(round(cur_v))
			dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)


func _unhandled_input(event: InputEvent) -> void:
	if not visible: return
	if event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and event.pressed and not event.echo:
		var kc: int = (event as InputEventKey).keycode
		if kc == KEY_Q or kc == KEY_E:
			close()
			get_viewport().set_input_as_handled()


class _DeltaBar extends Control:
	var bar_color: Color = ThemeFactory.COL_CRIMSON
	var cur_val: float = 0.0
	var next_val: float = 0.0
	var max_val: float = 100.0

	func set_vals(c: float, n: float) -> void:
		var mv: float = maxf(1.0, max_val)
		cur_val = clampf(c, 0.0, mv)
		next_val = clampf(n, 0.0, mv)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.07), true)
		var mv: float = maxf(1.0, max_val)
		var c_w: float = size.x * (cur_val / mv)
		var n_w: float = size.x * (next_val / mv)
		if n_w > c_w:
			# Positive preview extension in bright translucent glow!
			draw_rect(Rect2(0, 0, n_w, size.y), Color(bar_color.r, bar_color.g, bar_color.b, 0.42), true)
			draw_rect(Rect2(0, 0, c_w, size.y), bar_color, true)
		else:
			draw_rect(Rect2(0, 0, c_w, size.y), Color(bar_color.r, bar_color.g, bar_color.b, 0.35), true)
			draw_rect(Rect2(0, 0, n_w, size.y), bar_color, true)


class _ProgressiveHexCanvas extends Control:
	signal node_selected(node_id: String)
	signal node_hovered(node_id: String)
	signal node_double_clicked(node_id: String)

	var engine: SimEngine
	var category: String = "symptoms"
	var visible_nodes: Array = []
	var total_cat_count: int = 0
	var selected_id: String = ""
	var hovered_id: String = ""
	var _t: float = 0.0
	var _bursts: Array = []
	var _reveal_pops: Dictionary = {} # node_id -> float age 0..0.45
	var _icon_cache: Dictionary = {}
	var _glow_tex: GradientTexture2D = null
	# Honeycomb layout: every node of the category (revealed or not) is snapped to a
	# pointy-top hex cell once per category/archetype/canvas size.
	var _all_nodes: Array = []
	var _layout: Dictionary = {} # node_id -> Vector2 cell centre
	var _layout_key: String = ""
	var _cell_r: float = 34.0
	var _grid_origin: Vector2 = Vector2.ZERO
	var _grid_cols: int = 0
	var _grid_rows: int = 0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		clip_contents = true
		set_process(true)
		mouse_exited.connect(func():
			if hovered_id != "":
				hovered_id = ""
				node_hovered.emit("")
				queue_redraw()
		)

	func _get_icon(icon_name: String) -> Texture2D:
		if _icon_cache.has(icon_name): return _icon_cache[icon_name]
		var path: String = "res://assets/icons/node_%s.png" % icon_name
		var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
		_icon_cache[icon_name] = tex
		return tex

	func bind(sim_engine: SimEngine, cat: String, rev_nodes: Array, total_cnt: int, sel_id: String) -> void:
		engine = sim_engine
		category = cat
		visible_nodes = rev_nodes
		total_cat_count = total_cnt
		selected_id = sel_id
		queue_redraw()

	## Purchase: DNA motes stream from the counter into the hex (FLOW s), the hex fills with its colour, then the
	## burst rings fire and a pulse ripples out along its connections.
	const FLOW: float = 0.42

	func trigger_purchase_burst(nid: String, from_pt: Vector2 = Vector2(-1, -1)) -> void:
		var calm: bool = bool(GameState.settings.get("reduced_motion", false))
		var lead: float = FLOW if (from_pt.x >= 0.0 and not calm) else 0.0
		_bursts.append({"id": nid, "age": -lead, "from": from_pt, "lead": lead})

	func trigger_reveal_pop(nid: String) -> void:
		_reveal_pops[nid] = 0.0

	## On opening a tab the revealed hexes pop in as a quick wave from the middle outward.
	func cascade_in() -> void:
		if bool(GameState.settings.get("reduced_motion", false)):
			return
		_ensure_layout()
		if visible_nodes.is_empty():
			return
		# delay by distance from the web's own centre, normalised by its spread (robust to the canvas size)
		var ctr := Vector2.ZERO
		for n in visible_nodes:
			ctr += _node_pos(n)
		ctr /= float(visible_nodes.size())
		var far: float = 1.0
		for n in visible_nodes:
			far = maxf(far, _node_pos(n).distance_to(ctr))
		for n in visible_nodes:
			var d: float = clampf(_node_pos(n).distance_to(ctr) / far, 0.0, 1.0)
			_reveal_pops[str(n["id"])] = -0.28 * d   # negative age = still waiting its turn

	func _process(delta: float) -> void:
		_t += delta
		var kept: Array = []
		for b in _bursts:
			b["age"] = float(b["age"]) + delta
			if float(b["age"]) < 1.1: kept.append(b)
		_bursts = kept
		for nid in _reveal_pops.keys().duplicate():
			var a: float = float(_reveal_pops[nid]) + delta
			if a >= 0.45: _reveal_pops.erase(nid)
			else: _reveal_pops[nid] = a
		queue_redraw()

	# Free (designer) position from the normalized `pos`; only used as the snap target.
	func _ideal_pos(n: Dictionary) -> Vector2:
		var p: Array = n["pos"]
		var pad := Vector2(72.0, 44.0)
		var usable := Vector2(maxf(200.0, size.x - pad.x * 2.0), maxf(160.0, size.y - pad.y * 2.0 - 20.0))
		return pad + Vector2(float(p[0]) * usable.x, float(p[1]) * usable.y)

	func _cell_center(col: int, row: int) -> Vector2:
		var dx: float = _cell_r * sqrt(3.0)
		var dy: float = _cell_r * 1.5
		var odd: bool = posmod(row, 2) == 1
		return _grid_origin + Vector2(float(col) * dx + (dx * 0.5 if odd else 0.0), float(row) * dy)

	func _ensure_layout() -> void:
		if engine == null: return
		var arch: String = str(engine.state.archetype_id)
		var key: String = "%s|%s|%d|%d" % [category, arch, int(size.x), int(size.y)]
		if key == _layout_key: return
		_layout_key = key
		_layout.clear()
		_all_nodes = SimData.get_shared().get_nodes_for_archetype(category, arch)

		# Cell radius ~34px on the 1600x900 canvas, scaling with the canvas.
		_cell_r = clampf(minf(size.x / 46.0, size.y / 22.0), 22.0, 44.0)
		var dx: float = _cell_r * sqrt(3.0)
		var dy: float = _cell_r * 1.5
		_grid_cols = maxi(1, int((size.x - dx * 0.5) / dx))
		_grid_rows = maxi(1, int(size.y / dy))
		_grid_origin = Vector2((size.x - (float(_grid_cols - 1) * dx + dx * 0.5)) * 0.5, (size.y - float(_grid_rows - 1) * dy) * 0.5)

		# Cells a node may occupy: hex + label + cost must stay inside the canvas and clear
		# of the progress hint along the bottom edge.
		var cells: Array = []
		var x_min: float = _cell_r * 1.4
		var x_max: float = size.x - _cell_r * 1.4
		var y_min: float = _cell_r * 1.1
		var y_max: float = size.y - 30.0 - _cell_r * 1.5
		for row in range(_grid_rows):
			for col in range(_grid_cols):
				var c: Vector2 = _cell_center(col, row)
				if c.x >= x_min and c.x <= x_max and c.y >= y_min and c.y <= y_max:
					cells.append(c)

		# Greedy, deterministic (JSON order) snap. Neighbouring cells stay empty so each
		# node's label and cost have the gap below it to themselves; if the nearest cell is
		# taken the node moves to the nearest free one.
		var min_sep: float = _cell_r * 2.2
		var placed: Array = []
		for n in _all_nodes:
			var ideal: Vector2 = _ideal_pos(n)
			var best := Vector2.INF
			var best_d: float = INF
			var fallback := Vector2.INF
			var fallback_d: float = INF
			for c in cells:
				var d2: float = ideal.distance_squared_to(c)
				if d2 >= best_d and d2 >= fallback_d: continue
				var clear: bool = true
				var free: bool = true
				for q in placed:
					var sep: float = (c as Vector2).distance_to(q)
					if sep < 1.0:
						free = false
						clear = false
						break
					if sep < min_sep: clear = false
				if clear and d2 < best_d:
					best_d = d2
					best = c
				if free and d2 < fallback_d:
					fallback_d = d2
					fallback = c
			var chosen: Vector2 = best if best_d < INF else (fallback if fallback_d < INF else ideal)
			placed.append(chosen)
			_layout[str(n["id"])] = chosen

	func _node_pos(n: Dictionary) -> Vector2:
		_ensure_layout()
		var nid: String = str(n["id"])
		if _layout.has(nid): return _layout[nid]
		return _ideal_pos(n)

	func _node_radius() -> float:
		return _cell_r * 0.86

	func _pick_node(pos: Vector2) -> String:
		_ensure_layout()
		var hit_r: float = _node_radius() + 6.0
		for n in visible_nodes:
			if _node_pos(n).distance_to(pos) <= hit_r:
				return str(n["id"])
		return ""

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseMotion:
			var hov: String = _pick_node((event as InputEventMouseMotion).position)
			if hov != hovered_id:
				hovered_id = hov
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if hov != "" else Control.CURSOR_ARROW
				node_hovered.emit(hov)
				queue_redraw()
		elif event is InputEventMouseButton:
			var mb: InputEventMouseButton = event as InputEventMouseButton
			if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
				var hit: String = _pick_node(mb.position)
				if hit != "":
					if mb.double_click: node_double_clicked.emit(hit)
					else:
						selected_id = hit
						node_selected.emit(hit)
						queue_redraw()

	func _draw() -> void:
		if engine == null: return
		var cat_col: Color = ThemeFactory.COL_AMBER
		if category == "symptoms": cat_col = ThemeFactory.COL_CRIMSON
		elif category == "abilities": cat_col = Color(0.60, 0.66, 0.70)
		elif category == "undeath": cat_col = COL_UNDEATH

		_ensure_layout()
		var node_r: float = _node_radius()

		# Atmosphere: the web sits in a lit specimen dish. A soft glow in the category colour pools
		# around what has evolved, slow motes drift through it, a faint scan line sweeps down, and
		# the category name is watermarked into the floor.
		var reduced_bg: bool = bool(GameState.settings.get("reduced_motion", false))
		var glow_c: Vector2 = size * 0.5
		var owned_pts: Array = []
		for n_o in visible_nodes:
			if engine.state.owned_upgrades.has(str(n_o["id"])):
				owned_pts.append(_node_pos(n_o))
		if not owned_pts.is_empty():
			var acc := Vector2.ZERO
			for q in owned_pts:
				acc += q
			glow_c = glow_c.lerp(acc / float(owned_pts.size()), 0.65)
		var glow_r: float = minf(size.x, size.y) * (0.55 + 0.04 * float(mini(owned_pts.size(), 8)))
		var breathe: float = 1.0 if reduced_bg else (0.9 + 0.1 * sin(_t * 0.6))
		if _glow_tex == null:
			var g := Gradient.new()
			g.set_color(0, Color(1, 1, 1, 1))
			g.set_color(1, Color(1, 1, 1, 0))
			g.add_point(0.35, Color(1, 1, 1, 0.45))
			_glow_tex = GradientTexture2D.new()
			_glow_tex.gradient = g
			_glow_tex.fill = GradientTexture2D.FILL_RADIAL
			_glow_tex.fill_from = Vector2(0.5, 0.5)
			_glow_tex.fill_to = Vector2(1.0, 0.5)
			_glow_tex.width = 256
			_glow_tex.height = 256
		draw_texture_rect(_glow_tex, Rect2(glow_c - Vector2(glow_r, glow_r), Vector2(glow_r, glow_r) * 2.0), false,
			Color(cat_col.r, cat_col.g, cat_col.b, 0.16 * breathe))
		var f_wm: Font = ThemeFactory.font_display_bold()
		var wm: String = {"transmission": "TRANSMISSION", "symptoms": "SYMPTOMS", "abilities": "ABILITIES", "undeath": "UNDEATH"}.get(category, "")
		var wm_size: int = int(clampf(size.y * 0.2, 60.0, 170.0))
		var wm_w: float = f_wm.get_string_size(wm, HORIZONTAL_ALIGNMENT_LEFT, -1, wm_size).x
		draw_string(f_wm, Vector2(size.x - wm_w - 26.0, size.y - 34.0), wm, HORIZONTAL_ALIGNMENT_LEFT, -1, wm_size,
			Color(cat_col.r, cat_col.g, cat_col.b, 0.017))
		var sk: String = ThemeFactory._skin()
		if sk == "e1919":
			# 1919: a page from a pathologist's casebook. Ruled lines, a margin rule, brass specimen arcs
			var ink := ThemeFactory.COL_BORDER_BRIGHT
			var ry: float = 28.0
			while ry < size.y:
				draw_line(Vector2(0, ry), Vector2(size.x, ry), Color(ink, 0.06), 1.0)
				ry += 28.0
			draw_line(Vector2(54, 0), Vector2(54, size.y), Color(0.62, 0.20, 0.14, 0.20), 1.0)
			draw_line(Vector2(57, 0), Vector2(57, size.y), Color(0.62, 0.20, 0.14, 0.12), 1.0)
			var br_r: float = minf(size.x, size.y) * 0.42
			draw_arc(glow_c, br_r, 0.0, TAU, 72, Color(ink, 0.09), 1.0, true)
			draw_arc(glow_c, br_r * 0.68, 0.0, TAU, 56, Color(ink, 0.06), 1.0, true)
			for tk in range(12):
				var ta: float = float(tk) * TAU / 12.0
				var dv := Vector2(cos(ta), sin(ta))
				draw_line(glow_c + dv * (br_r - 5.0), glow_c + dv * (br_r + 5.0), Color(ink, 0.11), 1.0, true)
			for cx in [18.0, size.x - 18.0]:
				for cy in [18.0, size.y - 18.0]:
					draw_line(Vector2(cx - 7.0, cy), Vector2(cx + 7.0, cy), Color(ink, 0.18), 1.0)
					draw_line(Vector2(cx, cy - 7.0), Vector2(cx, cy + 7.0), Color(ink, 0.18), 1.0)
		elif sk == "e2019":
			# 2019: a newsroom video wall: fine horizontal scan lines, corner broadcast safe brackets
			var sly: float = 0.0
			while sly < size.y:
				draw_line(Vector2(0, sly), Vector2(size.x, sly), Color(0.4, 0.55, 0.9, 0.025), 1.0)
				sly += 4.0
			var bc_c := Color(0.45, 0.65, 1.0, 0.14)
			var m_in: float = 16.0
			var arm: float = 18.0
			draw_line(Vector2(m_in, m_in), Vector2(m_in + arm, m_in), bc_c, 1.4)
			draw_line(Vector2(m_in, m_in), Vector2(m_in, m_in + arm), bc_c, 1.4)
			draw_line(Vector2(size.x - m_in, m_in), Vector2(size.x - m_in - arm, m_in), bc_c, 1.4)
			draw_line(Vector2(size.x - m_in, m_in), Vector2(size.x - m_in, m_in + arm), bc_c, 1.4)
			draw_line(Vector2(m_in, size.y - m_in), Vector2(m_in + arm, size.y - m_in), bc_c, 1.4)
			draw_line(Vector2(m_in, size.y - m_in), Vector2(m_in, size.y - m_in - arm), bc_c, 1.4)
			draw_line(Vector2(size.x - m_in, size.y - m_in), Vector2(size.x - m_in - arm, size.y - m_in), bc_c, 1.4)
			draw_line(Vector2(size.x - m_in, size.y - m_in), Vector2(size.x - m_in, size.y - m_in - arm), bc_c, 1.4)
		else:
			# Modern: lit bio-specimen dish concentric optical refraction rings
			var dish_r: float = minf(size.x, size.y) * 0.44
			draw_arc(glow_c, dish_r, 0.0, TAU, 80, Color(cat_col.r, cat_col.g, cat_col.b, 0.055 * breathe), 1.2, true)
			draw_arc(glow_c, dish_r * 0.68, 0.0, TAU, 64, Color(cat_col.r, cat_col.g, cat_col.b, 0.042 * breathe), 1.0, true)
			draw_arc(glow_c, dish_r * 0.36, 0.0, TAU, 48, Color(1.0, 1.0, 1.0, 0.025 * breathe), 1.0, true)
			var rot_d: float = 0.0 if reduced_bg else (_t * 0.06)
			for tk in range(6):
				var a0: float = rot_d + float(tk) * (TAU / 6.0)
				draw_arc(glow_c, dish_r + 6.0, a0, a0 + 0.16, 8, Color(cat_col.r, cat_col.g, cat_col.b, 0.10), 1.4, true)
		for k in range(38 if sk == "modern" else 0):
			var sx: float = fposmod(float(k) * 0.6180339 + 0.13, 1.0)
			var sy: float = fposmod(float(k) * 0.3819660 + 0.71, 1.0)
			var spd: float = 0.006 + 0.010 * fposmod(float(k) * 0.4142, 1.0)
			var mt: float = 0.0 if reduced_bg else _t
			var mx: float = fposmod(sx + mt * spd * 0.35, 1.0) * size.x
			var my: float = fposmod(sy - mt * spd, 1.0) * size.y
			var mr: float = 0.8 + 1.6 * fposmod(float(k) * 0.7071, 1.0)
			var tw: float = 0.5 + 0.5 * sin(mt * (0.8 + fposmod(float(k) * 0.37, 1.0)) + float(k))
			draw_circle(Vector2(mx, my), mr, Color(cat_col.r, cat_col.g, cat_col.b, 0.05 + 0.10 * tw))
		if not reduced_bg and sk == "e2019":
			var sy2: float = fposmod(_t * 0.07, 1.25) * size.y - size.y * 0.1
			var band: float = 26.0
			var c0 := Color(cat_col.r, cat_col.g, cat_col.b, 0.0)
			var c1 := Color(cat_col.r, cat_col.g, cat_col.b, 0.012)
			draw_polygon(PackedVector2Array([Vector2(0, sy2 - band), Vector2(size.x, sy2 - band), Vector2(size.x, sy2), Vector2(0, sy2)]),
				PackedColorArray([c0, c0, c1, c1]))
			draw_line(Vector2(0, sy2), Vector2(size.x, sy2), Color(cat_col.r, cat_col.g, cat_col.b, 0.022), 1.0)

		# Background honeycomb only around the tree, fading out with distance, so the web sits in
		# a pool of structure instead of a wall-to-wall grid.
		var anchors: Array = []
		for n0 in _all_nodes:
			anchors.append(_node_pos(n0))
		var reach: float = _cell_r * 6.0
		for row in range(-1, _grid_rows + 1):
			for col in range(-1, _grid_cols + 1):
				var cc: Vector2 = _cell_center(col, row)
				var dmin: float = 99999.0
				for ap in anchors:
					dmin = minf(dmin, cc.distance_to(ap))
				var near: float = clampf(1.0 - dmin / reach, 0.0, 1.0)
				var a: float = 0.012 + 0.030 * near * near * (3.0 - 2.0 * near)
				if a > 0.004:
					if sk == "modern":
						draw_circle(cc, 1.4, Color(1, 1, 1, a * 3.2))   # a quiet dot grid, not a honeycomb wall
					elif sk == "e2019":
						_draw_hex(cc, _cell_r - 2.0, Color(0, 0, 0, 0), Color(0.45, 0.62, 1.0, a * 1.4), 1.0)
					else:
						_draw_hex(cc, _cell_r - 2.0, Color(0, 0, 0, 0), Color(ThemeFactory.COL_BORDER_BRIGHT, a * 2.2), 1.0)

		var by_id: Dictionary = {}
		for n in visible_nodes: by_id[str(n["id"])] = n

		# Ghost cells: unrevealed traits show only as faint outlines, so the shape of the
		# tree is readable from turn 1 while names, icons and costs stay hidden.
		var ghost_c := Color(0.925, 0.900, 0.855, 0.10)
		var f_q: Font = ThemeFactory.font_display_bold()
		for n in _all_nodes:
			if by_id.has(str(n["id"])): continue
			var gp: Vector2 = _node_pos(n)
			var near_owned: bool = false
			for pid in n.get("prereqs", []):
				if by_id.has(str(pid)):
					near_owned = true
					# a faint dotted thread toward the trait this one grows from
					var gp0: Vector2 = _node_pos(by_id[str(pid)])
					var gd: Vector2 = gp - gp0
					var gl: float = gd.length()
					var steps: int = int(gl / 9.0)
					for k in range(2, steps - 1):
						draw_circle(gp0 + gd * (float(k) / float(steps)), 1.1, Color(cat_col.r, cat_col.g, cat_col.b, 0.28))
			if near_owned:
				var qa: float = 0.30 + 0.12 * sin(_t * 1.6 + float(abs(str(n["id"]).hash() % 31)))
				_draw_hex(gp, node_r, Color(cat_col.r, cat_col.g, cat_col.b, 0.035), Color(cat_col.r, cat_col.g, cat_col.b, 0.30), 1.2)
				draw_string(f_q, gp + Vector2(-20, node_r * 0.32), "?", HORIZONTAL_ALIGNMENT_CENTER, 40, int(node_r * 0.95), Color(0.925, 0.900, 0.855, qa))
			else:
				_draw_hex(gp, node_r, Color(0.925, 0.900, 0.855, 0.015), ghost_c, 1.2)


		# 1. Draw glowing synaptic connections ONLY between revealed nodes!
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var bead_col: Color = Color(1.0, 0.88, 0.56) if category == "transmission" else (Color(1.0, 0.72, 0.72) if category == "symptoms" else (Color(0.80, 1.0, 0.55) if category == "undeath" else Color(0.76, 0.94, 1.0)))
		for n in visible_nodes:
			var nid: String = str(n["id"])
			var p2: Vector2 = _node_pos(n)
			var owned_dst: bool = engine.state.owned_upgrades.has(nid)
			for pid in n.get("prereqs", []):
				if not by_id.has(str(pid)): continue
				var owned_src: bool = engine.state.owned_upgrades.has(str(pid))
				if not owned_src and not owned_dst: continue
				var p1: Vector2 = _node_pos(by_id[str(pid)])
				var mid: Vector2 = (p1 + p2) * 0.5
				var perp: Vector2 = (p2 - p1).orthogonal().normalized()
				var bend: float = 10.0 if ((nid.hash() + str(pid).hash()) % 2 == 0) else -10.0
				var ctrl: Vector2 = mid + perp * bend
				var pts := PackedVector2Array()
				for s in range(17):
					var u: float = float(s) / 16.0
					pts.append(p1.lerp(ctrl, u).lerp(ctrl.lerp(p2, u), u))

				if owned_src and owned_dst:
					var vessel_b: float = 0.5 if reduced else (0.5 + 0.5 * sin(_t * 1.9 + float(abs(nid.hash() % 41)) * 0.23))
					draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.16 + 0.08 * vessel_b), 7.2 + 1.6 * vessel_b, true)
					draw_polyline(pts, cat_col.lightened(0.08), 2.3, true)
					# Staggered traveling bio-signal beads with fading comet tails
					if not reduced:
						var seed_off: float = float(abs((nid + str(pid)).hash() % 97)) / 97.0
						for bi in range(3):
							var ph: float = fposmod(_t * 0.42 + seed_off + float(bi) / 3.0, 1.0)
							# 3-step fading comet tail behind the bead
							for tk in range(3, 0, -1):
								var tu: float = ph - float(tk) * 0.042
								if tu < 0.0: continue
								var tp: Vector2 = p1.lerp(ctrl, tu).lerp(ctrl.lerp(p2, tu), tu)
								var ta: float = (1.0 - float(tk) / 4.0) * 0.42
								draw_circle(tp, 2.2 - float(tk) * 0.35, Color(bead_col.r, bead_col.g, bead_col.b, ta))
							var pp: Vector2 = p1.lerp(ctrl, ph).lerp(ctrl.lerp(p2, ph), ph)
							draw_circle(pp, 4.4, Color(bead_col.r, bead_col.g, bead_col.b, 0.24))
							draw_circle(pp, 2.0, Color(1.0, 0.98, 0.92, 0.95))
				else:
					var can_buy_end: bool = (owned_src and not owned_dst and bool(engine.can_evolve(nid)["ok"])) \
						or (owned_dst and not owned_src and bool(engine.can_evolve(str(pid))["ok"]))
					if can_buy_end:
						draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.22), 3.6, true)
						# Marching guide beads flowing toward the affordable hex
						var from_p: Vector2 = p1 if owned_src else p2
						var to_p: Vector2 = p2 if owned_src else p1
						var m_off: float = 0.0 if reduced else fposmod(_t * 0.55, 1.0)
						for k in range(6):
							var mu: float = fposmod((float(k) + m_off) / 6.0, 1.0)
							var mp: Vector2 = from_p.lerp(ctrl, mu).lerp(ctrl.lerp(to_p, mu), mu)
							var ma: float = (0.35 + 0.50 * sin(mu * PI))
							draw_circle(mp, 2.3, Color(cat_col.lightened(0.25).r, cat_col.lightened(0.25).g, cat_col.lightened(0.25).b, ma))
					else:
						for s in range(0, 16, 2):
							draw_line(pts[s], pts[s + 1], Color(cat_col.r, cat_col.g, cat_col.b, 0.42), 1.5, true)

		# 1b. Golden Symptom Combo Bridges (unlocked glowing arcs + faint dotted hint arcs for 1/2 synergies)
		var combo_pills: Array = []
		if category == "symptoms":
			var gold_c: Color = Color(0.86, 0.64, 0.22) if sk == "e1919" else Color(1.0, 0.78, 0.24)
			var gold_hi: Color = Color(0.98, 0.88, 0.54) if sk == "e1919" else Color(1.0, 0.96, 0.74)
			for cdef in SimEngine.SYMPTOM_COMBOS:
				var reqs: Array = cdef.get("reqs", [])
				var in_tab: Array = []
				for rq in reqs:
					var rqs: String = str(rq)
					if by_id.has(rqs):
						in_tab.append(rqs)
				if in_tab.size() != 2 or reqs.size() != 2:
					continue
				var r0: String = str(in_tab[0])
				var r1: String = str(in_tab[1])
				var o0: bool = engine.state.owned_upgrades.has(r0)
				var o1: bool = engine.state.owned_upgrades.has(r1)
				if not o0 and not o1:
					continue
				var cp1: Vector2 = _node_pos(by_id[r0])
				var cp2: Vector2 = _node_pos(by_id[r1])
				var cmid: Vector2 = (cp1 + cp2) * 0.5
				var cdir: Vector2 = cp2 - cp1
				var cdist: float = cdir.length()
				if cdist < 4.0:
					continue
				var cperp: Vector2 = cdir.orthogonal().normalized()
				# Arch outward away from web centre so golden bridges sweep gracefully around the tree
				if (cmid + cperp * 24.0).distance_to(glow_c) < (cmid - cperp * 24.0).distance_to(glow_c):
					cperp = -cperp
				var arch_h: float = clampf(cdist * 0.26, 26.0, 68.0)
				var cctrl: Vector2 = cmid + cperp * arch_h
				var cid: String = str(cdef["id"])
				var unlocked: bool = engine.state.unlocked_combos.has(cid) or (o0 and o1)
				if unlocked:
					var cpts := PackedVector2Array()
					for s in range(25):
						var u: float = float(s) / 24.0
						cpts.append(cp1.lerp(cctrl, u).lerp(cctrl.lerp(cp2, u), u))
					var g_pulse: float = 0.5 if reduced else (0.5 + 0.5 * sin(_t * 2.4 + float(abs(cid.hash() % 23))))
					draw_polyline(cpts, Color(gold_c.r, gold_c.g, gold_c.b, 0.16 + 0.08 * g_pulse), 9.0, true)
					draw_polyline(cpts, Color(gold_c.r, gold_c.g, gold_c.b, 0.78), 2.8, true)
					draw_polyline(cpts, Color(gold_hi.r, gold_hi.g, gold_hi.b, 0.88), 1.2, true)
					if not reduced:
						var s_off: float = float(abs(cid.hash() % 53)) / 53.0
						for bi in range(2):
							var u_f: float = fposmod(_t * 0.36 + s_off + float(bi) * 0.5, 1.0)
							var u_val: float = u_f if bi == 0 else (1.0 - u_f)
							var gp_s: Vector2 = cp1.lerp(cctrl, u_val).lerp(cctrl.lerp(cp2, u_val), u_val)
							draw_circle(gp_s, 5.2, Color(gold_c.r, gold_c.g, gold_c.b, 0.28))
							draw_circle(gp_s, 2.2, Color(1.0, 0.98, 0.86, 0.96))
					var apex: Vector2 = cp1.lerp(cctrl, 0.5).lerp(cctrl.lerp(cp2, 0.5), 0.5)
					combo_pills.append({"name": str(cdef["name"]).to_upper(), "pos": apex, "perp": cperp, "p1": cp1, "ctrl": cctrl, "p2": cp2})
				else:
					# Half-unlocked synergy hint: subtle dotted golden arc teasing the latent combo
					var dots: int = maxi(8, int(cdist / 12.0))
					var hint_a: float = 0.22 if reduced else (0.16 + 0.12 * (0.5 + 0.5 * sin(_t * 2.1 + float(abs(cid.hash() % 19)))))
					for dk in range(1, dots):
						var du: float = float(dk) / float(dots)
						var dp: Vector2 = cp1.lerp(cctrl, du).lerp(cctrl.lerp(cp2, du), du)
						draw_circle(dp, 1.45, Color(gold_c.r, gold_c.g, gold_c.b, hint_a * sin(du * PI)))

		# 2. Purchase: DNA flow, fill, ripple along the links, burst rings
		for b in _bursts:
			if not by_id.has(b["id"]): continue
			var bp: Vector2 = _node_pos(by_id[b["id"]])
			var age: float = float(b["age"])
			var amber := Color(1.0, 0.72, 0.28)
			if age < 0.0:
				# motes of DNA arc from the counter to the hex, the last ones arriving as it fills
				var from_v: Vector2 = b["from"]
				var lead: float = float(b["lead"])
				var ctrl: Vector2 = (from_v + bp) * 0.5 + Vector2(0, -120)
				for k in range(9):
					var u: float = clampf((age + lead) / lead * 1.25 - float(k) * 0.035, 0.0, 1.0)
					if u <= 0.0 or u >= 1.0:
						continue
					var e: float = u * u * (3.0 - 2.0 * u)
					var q: Vector2 = from_v.lerp(ctrl, e).lerp(ctrl.lerp(bp, e), e)
					draw_circle(q, 6.0, Color(amber, 0.18))
					draw_circle(q, 2.6, Color(1.0, 0.92, 0.70, 0.95))
				# the hex fills from the bottom as the DNA arrives
				var fill: float = clampf((age + lead) / lead, 0.0, 1.0)
				if fill > 0.35:
					_draw_hex(bp, node_r * (0.35 + 0.65 * (fill - 0.35) / 0.65), Color(cat_col.r, cat_col.g, cat_col.b, 0.55), Color(0, 0, 0, 0), 0.0)
				continue
			# ripple: a bright pulse runs out along every link to and from this trait, following the same curve the
			# link is drawn on, and each trait it reaches that can now be bought lights up as the pulse arrives
			if age < 0.95:
				var rp: float = clampf(age / 0.6, 0.0, 1.0)
				var bid: String = str(b["id"])
				for n2 in visible_nodes:
					var nid2: String = str(n2["id"])
					var out_link: bool = bid in n2.get("prereqs", [])        # this trait leads on to n2
					var in_link: bool = nid2 in (by_id[bid] as Dictionary).get("prereqs", [])
					if not out_link and not in_link:
						continue
					var src_id: String = bid if out_link else nid2
					var dst_id: String = nid2 if out_link else bid
					var ps: Vector2 = _node_pos(by_id[src_id])
					var pd: Vector2 = _node_pos(by_id[dst_id])
					var bend2: float = 10.0 if ((dst_id.hash() + src_id.hash()) % 2 == 0) else -10.0
					var ctrl2: Vector2 = (ps + pd) * 0.5 + (pd - ps).orthogonal().normalized() * bend2
					var e2: float = 1.0 - pow(1.0 - rp, 2.0)
					if rp < 1.0:
						var seg := PackedVector2Array()
						for k in range(7):
							var uk: float = clampf(e2 - 0.22 * (1.0 - float(k) / 6.0), 0.0, 1.0)
							var uu: float = uk if out_link else 1.0 - uk
							seg.append(ps.lerp(ctrl2, uu).lerp(ctrl2.lerp(pd, uu), uu))
						draw_polyline(seg, Color(1.0, 0.95, 0.85, 0.7 * (1.0 - rp)), 3.0, true)
						draw_circle(seg[6], 4.0 * (1.0 - rp) + 1.5, Color(1.0, 0.97, 0.9, 0.9 * (1.0 - rp)))
					# arrival: a trait this purchase just opened up flashes a ring
					if out_link and age > 0.45 and not engine.state.owned_upgrades.has(nid2) and bool(engine.can_evolve(nid2)["ok"]):
						var fa: float = clampf((age - 0.45) / 0.5, 0.0, 1.0)
						var fe: float = 1.0 - pow(1.0 - fa, 2.0)
						_draw_hex(pd, node_r * lerpf(1.0, 1.55, fe), Color(0, 0, 0, 0), Color(1.0, 0.92, 0.70, 0.85 * (1.0 - fa)), 2.4)
						if fa < 0.3:
							_draw_hex(pd, node_r * 0.98, Color(1.0, 0.95, 0.82, 0.22 * (1.0 - fa / 0.3)), Color(0, 0, 0, 0), 0.0)
			if age >= 0.72:
				continue
			var frac: float = age / 0.72
			_draw_hex(bp, lerpf(node_r * 1.2, node_r * 2.96, frac), Color(0, 0, 0, 0), Color(cat_col.r, cat_col.g, cat_col.b, 1.0 - frac), 3.0)
			# Sparks fly out along the six hex directions and between them
			var ef: float = 1.0 - pow(1.0 - frac, 2.0)
			for k in range(12):
				var ang: float = PI / 6.0 + float(k) * (TAU / 12.0)
				var dirv := Vector2(cos(ang), sin(ang))
				var r0: float = node_r * (1.1 + 1.6 * ef) * (1.0 if k % 2 == 0 else 0.8)
				var r1: float = r0 + node_r * 0.45 * (1.0 - frac)
				draw_line(bp + dirv * r0, bp + dirv * r1, Color(1.0, 0.95, 0.85, 0.9 * (1.0 - frac)), 2.0, true)
			if frac < 0.25:
				_draw_hex(bp, node_r * 1.05, Color(1.0, 0.97, 0.9, 0.35 * (1.0 - frac / 0.25)), Color(0, 0, 0, 0), 0.0)

		# 3. Draw the revealed hex nodes (unrevealed ones are the ghost cells above)
		var f_lbl: Font = ThemeFactory.font_caps()
		var f_mono: Font = ThemeFactory.font_mono()

		for n in visible_nodes:
			var nid: String = str(n["id"])
			var pos: Vector2 = _node_pos(n)
			var owned: bool = engine.state.owned_upgrades.has(nid)
			var mutated: bool = owned and str(engine.state.owned_upgrades[nid].get("origin", "")) == "mutated"
			var can_buy: bool = bool(engine.can_evolve(nid)["ok"])
			var is_sel: bool = (nid == selected_id)
			var is_hov: bool = (nid == hovered_id)

			var pop_scale: float = 1.0
			if _reveal_pops.has(nid):
				var pf: float = clampf(float(_reveal_pops[nid]) / 0.45, 0.0, 1.0)
				pop_scale = lerpf(0.35, 1.0, 1.0 - pow(1.0 - pf, 3.0))
				if float(_reveal_pops[nid]) < 0.0:
					continue   # not its turn yet in the opening wave

			var r: float = (node_r + 2.0 if (is_sel or is_hov) else node_r) * pop_scale
			var fill_c := Color(0.070, 0.070, 0.075, 0.98)
			var rim_c := Color(0.925, 0.900, 0.855, 0.18)
			var rim_w: float = 1.4
			if owned:
				var bc: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
				fill_c = bc.darkened(0.18)
				rim_c = bc.lightened(0.30)
				rim_w = 1.6
			elif can_buy:
				var pa: float = 0.85 if reduced else (0.55 + 0.45 * (sin(_t * 3.5) * 0.5 + 0.5))
				rim_c = Color(cat_col.r, cat_col.g, cat_col.b, pa)
				rim_w = 2.0
			_draw_hex(pos + Vector2(0, 3), r, Color(0, 0, 0, 0.45), Color(0, 0, 0, 0), 0.0)
			if owned:
				# Evolved traits glow softly, like a lit cell
				var gc: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
				_draw_hex(pos, r + 7.0, Color(gc.r, gc.g, gc.b, 0.07), Color(0, 0, 0, 0), 0.0)
				_draw_hex(pos, r + 3.5, Color(gc.r, gc.g, gc.b, 0.10), Color(0, 0, 0, 0), 0.0)
				# Arterial lub-dub double-beat heartbeat aura on lethal Tier-3 symptoms
				var vir: float = float((n.get("effects", {}) as Dictionary).get("virulence", 0.0))
				if category == "symptoms" and vir >= 8.0:
					var cyc: float = fposmod(_t * 1.15 + float(abs(nid.hash() % 29)) * 0.11, 1.0)
					var beat1: float = exp(-pow((cyc - 0.14) / 0.055, 2.0))
					var beat2: float = 0.72 * exp(-pow((cyc - 0.31) / 0.065, 2.0))
					var hb: float = 0.52 if reduced else clampf(beat1 + beat2, 0.0, 1.0)
					var art_c: Color = ThemeFactory.cb_color(Color(1.0, 0.22, 0.24), Color(1.0, 0.46, 0.18))
					_draw_hex(pos, r + 8.5 + hb * 7.5, Color(art_c.r, art_c.g, art_c.b, 0.05 + hb * 0.14), Color(0, 0, 0, 0), 0.0)
					_draw_hex(pos, r + 4.2 + hb * 3.8, Color(0, 0, 0, 0), Color(art_c.r, art_c.g, art_c.b, 0.28 + hb * 0.54), 1.6)
			_draw_hex(pos, r, fill_c, rim_c, rim_w)
			if owned:
				# Lit cell: a lighter upper face and a darker lower face give the hex some depth
				var bc2: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
				_draw_hex_half(pos, r - 2.0, Color(bc2.lightened(0.22).r, bc2.lightened(0.22).g, bc2.lightened(0.22).b, 0.55), true)
				_draw_hex_half(pos, r - 2.0, Color(0, 0, 0, 0.18), false)
				_draw_hex(pos, r - 4.0, Color(0, 0, 0, 0), Color(1, 1, 1, 0.20), 1.0)
			elif can_buy:
				# Affordable: a faint inner fill so it reads as "ready"
				_draw_hex(pos, r - 3.0, Color(cat_col.r, cat_col.g, cat_col.b, 0.10), Color(0, 0, 0, 0), 0.0)
			if is_sel:
				_draw_hex(pos, r + 5.0, Color(0, 0, 0, 0), ThemeFactory.COL_BONE, 1.4)
			elif is_hov:
				_draw_hex(pos, r + 5.0, Color(0, 0, 0, 0), Color(0.925, 0.900, 0.855, 0.35), 1.0)

			var icon_tex: Texture2D = _get_icon(str(n.get("icon", "dna")))
			var tint_col: Color = Color(1.0, 0.98, 0.95) if (owned or can_buy or is_sel) else Color(0.60, 0.58, 0.54, 0.70)
			if icon_tex != null:
				var isz: float = r * 1.22
				if owned:
					# A soft dark drop shadow keeps the white glyph crisp on the red fill
					draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5) + Vector2(1.5, 2.0), Vector2(isz, isz)), false, Color(0, 0, 0, 0.35))
				draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5), Vector2(isz, isz)), false, tint_col)

			var short_txt: String = str(n.get("short", n["name"])).to_upper()
			var lw: float = f_lbl.get_string_size(short_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
			var sub_s: String = "MUTATED" if mutated else ("" if owned else "%d DNA" % engine.get_node_cost(nid))
			var plate_h: float = 14.0 if sub_s == "" else 25.0
			var plate_w: float = maxf(lw, 40.0 if sub_s != "" else 0.0) + 12.0
			draw_rect(Rect2(pos.x - plate_w * 0.5, pos.y + r + 5.0, plate_w, plate_h), Color(0.03, 0.035, 0.045, 0.72))
			if owned:
				draw_rect(Rect2(pos.x - plate_w * 0.5, pos.y + r + 5.0, plate_w, 1.5), Color(ThemeFactory.COL_VIOLET if mutated else cat_col, 0.9))
			draw_string(f_lbl, pos + Vector2(-60, r + 16), short_txt, HORIZONTAL_ALIGNMENT_CENTER, 120, 10, ThemeFactory.COL_BONE if (owned or can_buy or is_sel) else ThemeFactory.COL_TEXT_MUTED)
			if mutated:
				draw_string(f_mono, pos + Vector2(-34, r + 27), "MUTATED", HORIZONTAL_ALIGNMENT_CENTER, 68, 9, ThemeFactory.COL_VIOLET)
			elif not owned:
				draw_string(f_mono, pos + Vector2(-30, r + 27), sub_s, HORIZONTAL_ALIGNMENT_CENTER, 60, 9, ThemeFactory.COL_AMBER if can_buy else ThemeFactory.COL_TEXT_MUTED)

		# 4. Golden Symptom Combo name pills placed cleanly away from hex nodes & plates
		if not combo_pills.is_empty():
			var pill_bg: Color = Color(0.14, 0.10, 0.05, 0.94) if sk == "e1919" else Color(0.05, 0.04, 0.02, 0.90)
			var pill_bd: Color = Color(0.84, 0.62, 0.22, 0.92) if sk == "e1919" else Color(1.0, 0.80, 0.26, 0.92)
			var pill_tx: Color = Color(0.98, 0.88, 0.56, 0.98) if sk == "e1919" else Color(1.0, 0.94, 0.68, 0.98)
			var placed_pills: Array[Rect2] = []
			for cp in combo_pills:
				var cname: String = str(cp["name"])
				var tw_c: float = f_lbl.get_string_size(cname, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
				var pw_c: float = tw_c + 22.0
				var ph_c: float = 17.0
				var base_p: Vector2 = cp["pos"] as Vector2
				var cperp: Vector2 = cp["perp"] as Vector2
				var bp1: Vector2 = cp["p1"] as Vector2
				var bctrl: Vector2 = cp["ctrl"] as Vector2
				var bp2: Vector2 = cp["p2"] as Vector2
				var chosen_p: Vector2 = base_p
				var anchor_p: Vector2 = base_p
				var best_score: float = INF
				for u_cand in [0.50, 0.36, 0.64, 0.28, 0.72]:
					var arc_pt: Vector2 = bp1.lerp(bctrl, u_cand).lerp(bctrl.lerp(bp2, u_cand), u_cand)
					for off_p in [0.0, 18.0, -18.0, 34.0, -34.0, 52.0, -52.0]:
						var cand: Vector2 = arc_pt + cperp * off_p
						cand.x = clampf(cand.x, pw_c * 0.5 + 10.0, size.x - pw_c * 0.5 - 10.0)
						cand.y = clampf(cand.y, ph_c * 0.5 + 10.0, size.y - ph_c * 0.5 - 30.0)
						var crect := Rect2(cand.x - pw_c * 0.5, cand.y - ph_c * 0.5, pw_c, ph_c)
						var pen: float = absf(u_cand - 0.5) * 28.0 + absf(off_p) * 0.6
						for vn in visible_nodes:
							var np: Vector2 = _node_pos(vn)
							var vtxt: String = str(vn.get("short", vn["name"])).to_upper()
							var hw_n: float = maxf(node_r + 6.0, f_lbl.get_string_size(vtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x * 0.5 + 10.0)
							var nbox := Rect2(np.x - hw_n, np.y - node_r - 3.0, hw_n * 2.0, node_r * 2.0 + 36.0)
							var inter: Rect2 = crect.intersection(nbox)
							if inter.has_area():
								pen += 10000.0 + inter.get_area() * 4.0
						for pr in placed_pills:
							var inter2: Rect2 = crect.intersection(pr.grow(4.0))
							if inter2.has_area():
								pen += 10000.0 + inter2.get_area() * 4.0
						if pen < best_score:
							best_score = pen
							chosen_p = cand
							anchor_p = arc_pt
				var pbox := Rect2(chosen_p.x - pw_c * 0.5, chosen_p.y - ph_c * 0.5, pw_c, ph_c)
				placed_pills.append(pbox)
				# Tiny connector dot if the pill nudged away from the arc
				if chosen_p.distance_to(anchor_p) > 8.0:
					draw_line(anchor_p, chosen_p, Color(pill_bd.r, pill_bd.g, pill_bd.b, 0.42), 1.0, true)
					draw_circle(anchor_p, 2.0, pill_bd)
				draw_rect(Rect2(pbox.position + Vector2(1.0, 2.0), pbox.size), Color(0, 0, 0, 0.55), true)
				draw_rect(pbox, pill_bg, true)
				draw_rect(pbox, pill_bd, false, 1.2)
				# Miniature golden diamond star on the left of the combo pill
				var dc := Vector2(pbox.position.x + 8.0, chosen_p.y)
				var diam := PackedVector2Array([dc + Vector2(0, -3.5), dc + Vector2(3.5, 0), dc + Vector2(0, 3.5), dc + Vector2(-3.5, 0)])
				draw_colored_polygon(diam, pill_bd)
				draw_string(f_lbl, Vector2(pbox.position.x + 15.0, chosen_p.y + 3.5), cname, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, pill_tx)

		# Subtle progressive discovery indicator in bottom-right corner
		var noun: String = {"transmission": "transmission", "symptoms": "symptom", "abilities": "ability", "undeath": "undeath"}.get(category, category)
		var hint_s: String = "%d of %d %s traits found. Evolving one reveals its neighbours." % [visible_nodes.size(), total_cat_count, noun]
		draw_string(ThemeFactory.font_body(), Vector2(18.0, size.y - 14.0), hint_s, HORIZONTAL_ALIGNMENT_LEFT, size.x - 28.0, 12, Color(0.60, 0.58, 0.54, 0.75))

	func _draw_hex_half(center: Vector2, rad: float, fill_c: Color, upper: bool) -> void:
		# Upper or lower half of a pointy-top hex (split along the horizontal through the centre)
		var pts := PackedVector2Array()
		var angs: Array = [-PI / 6.0, -PI / 2.0, -5.0 * PI / 6.0] if upper else [PI / 6.0, PI / 2.0, 5.0 * PI / 6.0]
		pts.append(center + Vector2(rad * cos(PI / 6.0), 0.0))
		for a in angs:
			pts.append(center + Vector2(cos(a), sin(a)) * rad)
		pts.append(center - Vector2(rad * cos(PI / 6.0), 0.0))
		draw_colored_polygon(pts, fill_c)

	func _draw_hex(center: Vector2, rad: float, fill_c: Color, border_c: Color, w: float) -> void:
		var pts := PackedVector2Array()
		for i in range(6):
			var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
			pts.append(center + Vector2(cos(ang), sin(ang)) * rad)
		if fill_c.a > 0.001:
			draw_colored_polygon(pts, fill_c)
		if w > 0.0 and border_c.a > 0.001:
			pts.append(pts[0])
			draw_polyline(pts, border_c, w, true)


## Small count chip on a tab's corner: traits evolved in that tab, amber with a dot when one is ready to evolve.
class _TabBadge extends Control:
	var count: int = 0
	var is_ready: bool = false
	var col: Color = Color.WHITE
	var _t: float = 0.0

	func _ready() -> void:
		set_process(true)

	func set_state(n: int, r: bool, c: Color) -> void:
		count = n
		is_ready = r
		col = c
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta
		if is_ready:
			queue_redraw()

	func _draw() -> void:
		var parent_c: Control = get_parent() as Control
		if parent_c == null:
			return
		if count <= 0:
			# nothing evolved here yet: just a pulsing amber dot when something can be bought
			if is_ready:
				var dc := Vector2(parent_c.size.x - 12.0, parent_c.size.y * 0.5)
				var pa: float = 0.5 + 0.5 * sin(_t * 4.0)
				draw_circle(dc, 7.0 + 3.0 * pa, Color(1.0, 0.75, 0.3, 0.18 * (1.0 - pa)))
				draw_circle(dc, 5.0, Color(0.95, 0.66, 0.2))
				draw_circle(dc, 5.0, Color(1.0, 0.85, 0.5), false, 1.0)
			return
		var txt: String = str(count)
		var f: Font = ThemeFactory.font_mono()
		var w: float = maxf(18.0, f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 10.0)
		# inside the tab at its right end, vertically centred (it used to hang off the top edge)
		var r := Rect2(Vector2(parent_c.size.x - w - 6.0, (parent_c.size.y - 16.0) * 0.5), Vector2(w, 16.0))
		var bg: Color = ThemeFactory.COL_AMBER if is_ready else Color(0.05, 0.06, 0.08, 0.96)
		var fg: Color = Color(0.07, 0.06, 0.04) if is_ready else Color(col.r, col.g, col.b, 0.95)
		draw_rect(r, bg)
		draw_rect(r, Color(col.r, col.g, col.b, 0.85) if not is_ready else Color(1.0, 0.88, 0.55), false, 1.0)
		draw_string(f, Vector2(r.position.x, r.position.y + 12.0), txt, HORIZONTAL_ALIGNMENT_CENTER, w, 10, fg)
		if is_ready and not bool(GameState.settings.get("reduced_motion", false)):
			var a: float = 0.5 + 0.5 * sin(_t * 4.0)
			draw_rect(r.grow(2.0 + 2.0 * a), Color(1.0, 0.75, 0.3, 0.35 * (1.0 - a)), false, 1.5)


class _HexIcon extends Control:
	var tex: Texture2D = null
	var col: Color = Color.WHITE
	var filled: bool = false
	func set_icon(t: Texture2D, c: Color, owned: bool) -> void:
		tex = t
		col = c
		filled = owned
		queue_redraw()
	func _draw() -> void:
		var ctr: Vector2 = size * 0.5
		var r: float = minf(size.x, size.y) * 0.48
		var pts := PackedVector2Array()
		for i in range(6):
			var a: float = PI / 6.0 + float(i) * TAU / 6.0
			pts.append(ctr + Vector2(cos(a), sin(a)) * r)
		draw_colored_polygon(pts, col.darkened(0.18) if filled else Color(0.07, 0.07, 0.075))
		var ring := pts.duplicate()
		ring.append(pts[0])
		draw_polyline(ring, col.lightened(0.25) if filled else Color(col.r, col.g, col.b, 0.8), 1.6, true)
		if tex != null:
			var isz: float = r * 1.15
			draw_texture_rect(tex, Rect2(ctr - Vector2(isz, isz) * 0.5, Vector2(isz, isz)), false, Color(1.0, 0.98, 0.95))


## Dark-field microscope reticle framing the 3D specimen on the Disease Overview tab.
class _OverviewAperture extends Control:
	## A live microscope field behind the specimen: the colony thickens as the world gets sicker, the stain follows
	## the strain's build (pale when it spreads quietly, amber with severity, red with lethality) and a ring of ticks
	## inside the rim records every trait evolved, coloured by tree (violet for ones it mutated on its own).
	var share: float = 0.0           # fraction of the world infected
	var mix := Vector3(1.0, 0.0, 0.0) # infectivity, severity, lethality
	var arch: String = "bacteria"
	var ticks: Array = []            # Array of Color, in tree order, with null for a gap between trees
	var seed_i: int = 1
	var _t: float = 0.0
	var _redraw_acc: float = 0.0

	func set_state(p_share: float, p_mix: Vector3, p_arch: String, p_ticks: Array, p_seed: int) -> void:
		share = clampf(p_share, 0.0, 1.0)
		mix = p_mix
		arch = p_arch
		ticks = p_ticks
		seed_i = p_seed
		queue_redraw()

	func _ready() -> void:
		set_process(true)

	func _process(delta: float) -> void:
		if not is_visible_in_tree() or bool(GameState.settings.get("reduced_motion", false)):
			return
		_t += delta
		_redraw_acc += delta
		if _redraw_acc >= 1.0 / 30.0:
			_redraw_acc = 0.0
			queue_redraw()

	func stain() -> Color:
		var tot: float = maxf(0.001, mix.x + mix.y + mix.z)
		var w := mix / tot
		var pale := Color(0.70, 0.78, 0.86) if ThemeFactory.skin != "e1919" else Color(0.80, 0.74, 0.60)
		var c: Color = pale * w.x + Color(0.95, 0.64, 0.22) * w.y + Color(0.88, 0.16, 0.16) * w.z
		return Color(c.r, c.g, c.b, 1.0)

	static func _h(i: int, k: int, sd: int) -> float:
		var x: int = (i * 73856093) ^ (k * 19349663) ^ (sd * 83492791)
		x = (x ^ (x >> 13)) * 1274126177
		return float((x ^ (x >> 16)) & 0xFFFF) / 65535.0

	func _draw() -> void:
		if size.x < 40.0 or size.y < 40.0:
			return
		var c := Vector2(size.x * 0.5, (size.y - 16.0) * 0.5)
		var rad: float = minf(size.x * 0.45, (size.y - 22.0) * 0.47)
		var sk: String = ThemeFactory.skin
		var well_col: Color = Color(0.042, 0.034, 0.025, 0.90) if sk == "e1919" else Color(0.022, 0.028, 0.038, 0.92)
		var rim_col: Color = Color(ThemeFactory.COL_BORDER_BRIGHT, 0.45) if sk == "e1919" else Color(0.76, 0.84, 0.96, 0.20)
		var st_col: Color = stain()
		draw_circle(c, rad, well_col)
		# a faint wash of stain, stronger the sicker the world is
		draw_circle(c, rad * 0.98, Color(st_col, 0.035 + 0.07 * sqrt(share)))
		# the colony: a few drifting cells at first, a crowded field by the end
		var n: int = clampi(6 + int(sqrt(share) * 90.0), 6, 96)
		var cell_r: float = clampf(rad * 0.036, 2.6, 5.2)
		for i in range(n):
			var a0: float = _h(i, 1, seed_i) * TAU
			# the field around the specimen: cells keep to the outer ring of the well, clear of the specimen itself
			var r0: float = lerpf(rad * 0.60, rad * 0.86 - cell_r * 1.5, sqrt(_h(i, 2, seed_i)))
			var sp: float = 0.10 + 0.22 * _h(i, 3, seed_i)
			var p := c + Vector2(cos(a0), sin(a0)) * r0 + Vector2(sin(_t * sp + a0 * 3.0), cos(_t * sp * 0.8 + a0)) * (cell_r * 0.9)
			var rot: float = _h(i, 4, seed_i) * TAU + _t * 0.05 * (1.0 if i % 2 == 0 else -1.0)
			var depth: float = 0.45 + 0.55 * _h(i, 5, seed_i)   # out-of-focus cells are fainter
			_draw_cell(p, rot, cell_r, Color(st_col, 0.14 + 0.26 * depth), depth)
		draw_arc(c, rad, 0.0, TAU, 64, rim_col, 1.2, true)
		draw_arc(c, rad * 0.72, 0.0, TAU, 48, Color(rim_col, rim_col.a * 0.42), 1.0, true)
		for k in range(4):
			var a: float = float(k) * (TAU / 4.0)
			var dir := Vector2(cos(a), sin(a))
			draw_line(c + dir * (rad * 1.0), c + dir * (rad * 1.07), Color(rim_col, rim_col.a * 1.3), 1.2, true)
		# trait ring: one tick per trait, clockwise from the top
		var slots: int = maxi(64, ticks.size())
		var step: float = TAU / float(slots)
		for k in range(ticks.size()):
			if ticks[k] == null:
				continue
			var a: float = -PI * 0.5 + step * float(k)
			var dir := Vector2(cos(a), sin(a))
			draw_line(c + dir * (rad * 0.905), c + dir * (rad * 0.975), ticks[k], 2.0, true)
		var mf: Font = ThemeFactory.font_mono()
		var cap_y: float = minf(size.y - 2.0, c.y + rad + 15.0)
		var n_tr: int = 0
		for tk in ticks:
			if tk != null:
				n_tr += 1
		var cap: String = "SPECIMEN  ·  LIVE" if n_tr == 0 else "SPECIMEN  ·  LIVE  ·  %d TRAITS" % n_tr
		draw_string(mf, Vector2(0.0, cap_y), cap, HORIZONTAL_ALIGNMENT_CENTER, size.x, 9, Color(ThemeFactory.COL_TEXT_MUTED, 0.72))

	func _draw_cell(p: Vector2, rot: float, r: float, col: Color, depth: float) -> void:
		draw_set_transform(p, rot, Vector2.ONE)
		match arch:
			"bacteria":
				var pts := PackedVector2Array()
				for q in range(14):
					var a: float = float(q) / 14.0 * TAU
					pts.append(Vector2(cos(a) * r * 1.9, sin(a) * r * 0.75))
				draw_colored_polygon(pts, col)
			"virus":
				draw_circle(Vector2.ZERO, r * 0.85, col)
				for q in range(8):
					var a: float = float(q) / 8.0 * TAU
					var d := Vector2(cos(a), sin(a))
					draw_line(d * r * 0.85, d * r * 1.35, Color(col, col.a * 0.9), 1.0, true)
			"fungus":
				for q in range(3):
					draw_circle(Vector2(float(q - 1) * r * 1.1, 0.0), r * (0.62 - 0.08 * absf(float(q - 1))), col)
			"parasite":
				var pts2 := PackedVector2Array()
				for q in range(9):
					var x: float = (float(q) / 8.0 - 0.5) * r * 3.4
					pts2.append(Vector2(x, sin(float(q) * 0.9) * r * 0.45))
				draw_polyline(pts2, col, maxf(1.5, r * 0.5), true)
			_:
				var pts3 := PackedVector2Array()
				for q in range(7):
					var a: float = float(q) / 7.0 * TAU
					pts3.append(Vector2(cos(a), sin(a)) * r * (0.6 + 0.35 * float((q * 5) % 3) / 2.0))
				draw_colored_polygon(pts3, col)
		if depth > 0.7:
			draw_circle(Vector2.ZERO, r * 0.22, Color(col.lightened(0.4), col.a * 0.8))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
