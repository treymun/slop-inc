extends Control

## Main Interactive Gameplay Session for CLADE ZERO (Plague Inc: Evolved PC-inspired HUD).
## Features a full-bleed 182-country Earth map, prominent bottom-center INFECTED / DEAD / HEALTHY
## live counter console, red DISEASE evolution trigger, blue CURE / WORLD monitor, and sleek top news bar.

var sim_data: SimData
var engine: SimEngine

var map_view: WorldMapView
var evolution_screen: EvolutionScreen
var country_inspector: CountryInspector
var stats_overlay: WorldStatsOverlay

var speed_index: int = 1 # 0=Pause, 1=1x, 2=2x, 3=4x, 4=8x
var _tick_accum: float = 0.0
var _display_mp: float = 0.0
var _in_origin_pick: bool = false
var _selected_origin_id: String = "egy"
var _last_autosave_day: int = 0
var _campaign_ended_handled: bool = false

# Origin Picker UI
var _origin_panel: PanelContainer
var _origin_search: LineEdit
var _origin_list: VBoxContainer
var _origin_title: Label
var _origin_preview: Label
var _origin_filter: String = "ALL"
var _origin_filter_btns: Dictionary = {}
var _btn_launch_origin: Button

# In-Game HUD references
var _hud_layer: Control
var _news_tag: Label
var _news_text: Label
var _date_lbl: Label
var _speed_btns: Array[Button] = []
var _mode_btns: Array[Button] = []

# Bottom-Left (DISEASE / EVOLVE)
var _btn_evolve: Button
var _btn_ability: Button
var _btn_collect_all: Button

# Bottom-Center (ICONIC INFECTED / DEAD / HEALTHY CONSOLE)
var _scope_title: Label
var _scope_sub: Label
var _btn_world_scope: Button
var _btn_inspect_scope: Button
var _lbl_infected_big: Label
var _lbl_dead_big: Label
var _lbl_healthy_big: Label
var _pop_bar: _HudPopBar

# Bottom-Right (WORLD / CURE)
var _btn_cure_panel: Button
var _lbl_cure_pct: Label
var _lbl_cure_sub: Label
var _bar_cure: ProgressBar

var _toast_box: VBoxContainer
var _pause_modal: Control
var _options_modal: OptionsModal

# Guided tutorial overlay
var _tutorial_panel: PanelContainer
var _tutorial_title: Label
var _tutorial_body: Label
var _tutorial_step: int = 0


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	engine = SimEngine.new(sim_data)

	_build_world_and_ui()

	if GameState.pending_loaded_state != null:
		engine.load_state(GameState.pending_loaded_state)
		GameState.pending_loaded_state = null
		_display_mp = float(engine.state.mp)
		_last_autosave_day = engine.state.get_day()
		_enter_live_campaign()
	else:
		var cfg: Dictionary = GameState.pending_campaign_config
		if cfg.is_empty():
			cfg = {
				"strain_name": "PAX-Zero",
				"archetype_id": "bacteria",
				"difficulty_id": "standard",
				"modifier_ids": ["cat_metabolic"],
				"seed": randi_range(100000, 999999),
				"is_tutorial": false,
				"skip_origin_picker": false,
			}
			GameState.pending_campaign_config = cfg
		if bool(cfg.get("skip_origin_picker", false)):
			_launch_campaign_with_origin(str(cfg.get("starting_region_id", "egy")))
		else:
			_enter_origin_selection()

	AudioManager.play_music("gameplay_tension")
	set_process(true)


func _build_world_and_ui() -> void:
	map_view = WorldMapView.new()
	map_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map_view.region_selected.connect(_on_map_region_selected)
	map_view.collectible_clicked.connect(_on_map_collectible_clicked)
	add_child(map_view)

	_hud_layer = Control.new()
	_hud_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hud_layer)

	_build_top_bar()
	_build_bottom_hud()
	_build_toast_stack()
	_build_tutorial_coach()
	_build_origin_picker()

	country_inspector = CountryInspector.new()
	country_inspector.anchor_left = 1.0
	country_inspector.anchor_right = 1.0
	country_inspector.anchor_top = 0.0
	country_inspector.anchor_bottom = 0.0
	country_inspector.offset_left = -384
	country_inspector.offset_right = -14
	country_inspector.offset_top = 60
	country_inspector.offset_bottom = 640
	country_inspector.focus_requested.connect(func(rid: String):
		map_view.selected_region_id = rid
		map_view.focus_region(rid)
		map_view.refresh_gpu_state()
		country_inspector.show_region(rid, engine.state)
		_refresh_hud()
	)
	_hud_layer.add_child(country_inspector)

	evolution_screen = EvolutionScreen.new()
	evolution_screen.state_changed.connect(func():
		_refresh_hud()
		map_view.refresh_gpu_state()
		_advance_tutorial_check()
	)
	evolution_screen.closed.connect(func(): _refresh_hud())
	add_child(evolution_screen)

	stats_overlay = WorldStatsOverlay.new()
	stats_overlay.jump_to_region.connect(func(rid: String):
		map_view.selected_region_id = rid
		map_view.focus_region(rid)
		map_view.refresh_gpu_state()
		country_inspector.show_region(rid, engine.state)
		_refresh_hud()
	)
	add_child(stats_overlay)

	_build_pause_modal()
	_options_modal = OptionsModal.new()
	add_child(_options_modal)


func _build_top_bar() -> void:
	# Sleek, grounded brushed-steel top bar (Plague Inc PC-style news + date + speed!)
	var top_bar := PanelContainer.new()
	top_bar.anchor_left = 0.0
	top_bar.anchor_right = 1.0
	top_bar.anchor_top = 0.0
	top_bar.anchor_bottom = 0.0
	top_bar.offset_left = 0
	top_bar.offset_right = 0
	top_bar.offset_top = 0
	top_bar.offset_bottom = 48
	top_bar.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.062, 0.070, 0.084, 0.95), ThemeFactory.COL_BORDER, 0, 1, 16, 6))
	_hud_layer.add_child(top_bar)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	top_bar.add_child(h)

	# News Ticker Button with live pulsing status pip
	var news_btn := Button.new()
	news_btn.flat = true
	news_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	news_btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	news_btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	news_btn.pressed.connect(func():
		if not _in_origin_pick: stats_overlay.open(engine.state)
	)
	var nh := HBoxContainer.new()
	nh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	nh.add_theme_constant_override("separation", 8)
	var pip := ColorRect.new()
	pip.color = ThemeFactory.COL_CRIMSON_HOT
	pip.custom_minimum_size = Vector2(6, 6)
	pip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	nh.add_child(pip)
	_news_tag = Label.new()
	_news_tag.text = "NEWS"
	_news_tag.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_news_tag.add_theme_font_size_override("font_size", 13)
	_news_tag.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	nh.add_child(_news_tag)
	_news_text = Label.new()
	_news_text.text = "World news feed active."
	_news_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_news_text.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_news_text.add_theme_font_size_override("font_size", 13)
	nh.add_child(_news_text)
	news_btn.add_child(nh)
	h.add_child(news_btn)
	h.add_child(ThemeFactory.make_divider(true))

	# Map mode buttons
	var mode_h := HBoxContainer.new()
	mode_h.add_theme_constant_override("separation", 3)
	for m_info in [[0, "INFECTION"], [1, "REACH"], [2, "CURE"]]:
		var b := Button.new()
		b.text = str(m_info[1])
		b.custom_minimum_size = Vector2(78, 28)
		var midx: int = int(m_info[0])
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_set_map_mode(midx)
		)
		_mode_btns.append(b)
		mode_h.add_child(b)
	h.add_child(mode_h)
	h.add_child(ThemeFactory.make_divider(true))

	# Date & Day
	_date_lbl = Label.new()
	_date_lbl.text = "MAR 14, 2028"
	_date_lbl.custom_minimum_size = Vector2(114, 0)
	_date_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_date_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_date_lbl.add_theme_font_size_override("font_size", 12)
	h.add_child(_date_lbl)

	# Speed buttons
	var spd_h := HBoxContainer.new()
	spd_h.add_theme_constant_override("separation", 3)
	var spd_labels := ["❚❚", "▶", "▶▶", "5×", "10×"]
	for i in range(spd_labels.size()):
		var sb := Button.new()
		sb.text = spd_labels[i]
		sb.custom_minimum_size = Vector2(36, 28)
		var idx: int = i
		sb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_set_speed(idx)
		)
		_speed_btns.append(sb)
		spd_h.add_child(sb)
	h.add_child(spd_h)
	h.add_child(ThemeFactory.make_divider(true))

	var btn_menu := Button.new()
	btn_menu.text = "MENU"
	btn_menu.custom_minimum_size = Vector2(64, 28)
	ThemeFactory.style_ghost_button(btn_menu, 12)
	btn_menu.pressed.connect(_toggle_pause_modal)
	h.add_child(btn_menu)


func _build_bottom_hud() -> void:
	# Unified bottom command dock (Plague Inc: Evolved iconic 3-part bottom bar: DISEASE | INFECTED CONSOLE | CURE)
	var dock := HBoxContainer.new()
	dock.anchor_left = 0.0
	dock.anchor_right = 1.0
	dock.anchor_top = 1.0
	dock.anchor_bottom = 1.0
	dock.offset_left = 14
	dock.offset_right = -14
	dock.offset_top = -98
	dock.offset_bottom = -10
	dock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dock.add_theme_constant_override("separation", 12)
	_hud_layer.add_child(dock)

	# --- 1. LEFT: RED DISEASE / EVOLVE BLOCK + ABILITY + SWEEP ---
	var left_h := HBoxContainer.new()
	left_h.add_theme_constant_override("separation", 8)
	dock.add_child(left_h)

	_btn_evolve = Button.new()
	_btn_evolve.text = "DISEASE [E]\n14 MUTAGEN"
	_btn_evolve.custom_minimum_size = Vector2(188, 84)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_CRIMSON, 17)
	_btn_evolve.pressed.connect(func():
		if not _in_origin_pick: evolution_screen.open(engine)
	)
	left_h.add_child(_btn_evolve)

	var util_v := VBoxContainer.new()
	util_v.add_theme_constant_override("separation", 6)
	_btn_ability = Button.new()
	_btn_ability.text = "ABILITY"
	_btn_ability.custom_minimum_size = Vector2(146, 39)
	ThemeFactory.style_ghost_button(_btn_ability, 12)
	_btn_ability.pressed.connect(_on_active_ability_pressed)
	util_v.add_child(_btn_ability)

	_btn_collect_all = Button.new()
	_btn_collect_all.text = "POP ALL"
	_btn_collect_all.custom_minimum_size = Vector2(146, 39)
	ThemeFactory.style_accent_button(_btn_collect_all, ThemeFactory.COL_AMBER, 13)
	_btn_collect_all.visible = false
	_btn_collect_all.pressed.connect(_on_collect_all_pressed)
	util_v.add_child(_btn_collect_all)
	left_h.add_child(util_v)

	# --- 2. CENTER: HUGE CRYSTAL-CLEAR INFECTED / DEAD / HEALTHY CONSOLE! ---
	var center_p := PanelContainer.new()
	center_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.072, 0.090, 0.115, 0.96), ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 8))
	dock.add_child(center_p)

	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 4)
	center_p.add_child(cv)

	# Row 1: Scope (WORLD or Country Name) + Countries Infected + Quick buttons
	var r_top := HBoxContainer.new()
	r_top.add_theme_constant_override("separation", 8)
	_scope_title = Label.new()
	_scope_title.text = "WORLD"
	_scope_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_scope_title.add_theme_font_size_override("font_size", 18)
	_scope_title.add_theme_color_override("font_color", Color.WHITE)
	r_top.add_child(_scope_title)

	_scope_sub = Label.new()
	_scope_sub.text = "1 / 182 COUNTRIES INFECTED"
	_scope_sub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scope_sub.add_theme_font_override("font", ThemeFactory.font_mono())
	_scope_sub.add_theme_font_size_override("font_size", 11)
	_scope_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	r_top.add_child(_scope_sub)

	_btn_world_scope = Button.new()
	_btn_world_scope.text = "WORLD"
	_btn_world_scope.visible = false
	ThemeFactory.style_ghost_button(_btn_world_scope, 11)
	_btn_world_scope.pressed.connect(func():
		map_view.selected_region_id = ""
		map_view.refresh_gpu_state()
		country_inspector.visible = false
		_refresh_hud()
	)
	r_top.add_child(_btn_world_scope)

	_btn_inspect_scope = Button.new()
	_btn_inspect_scope.text = "DETAILS"
	ThemeFactory.style_ghost_button(_btn_inspect_scope, 11)
	_btn_inspect_scope.pressed.connect(func():
		if map_view.selected_region_id != "":
			country_inspector.show_region(map_view.selected_region_id, engine.state)
			_advance_tutorial_check()
		else:
			stats_overlay.open(engine.state)
	)
	r_top.add_child(_btn_inspect_scope)
	cv.add_child(r_top)

	# Row 2: BIG UNMISTAKABLE INFECTED / DEAD / HEALTHY LIVE COUNTERS!
	var r_nums := HBoxContainer.new()
	r_nums.add_theme_constant_override("separation", 18)

	_lbl_infected_big = Label.new()
	_lbl_infected_big.text = "INFECTED: 1 (<0.01%)"
	_lbl_infected_big.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_infected_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_infected_big.add_theme_font_size_override("font_size", 16)
	_lbl_infected_big.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	r_nums.add_child(_lbl_infected_big)

	_lbl_dead_big = Label.new()
	_lbl_dead_big.text = "DEAD: 0"
	_lbl_dead_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_dead_big.add_theme_font_size_override("font_size", 14)
	_lbl_dead_big.add_theme_color_override("font_color", Color(0.72, 0.76, 0.80))
	r_nums.add_child(_lbl_dead_big)

	_lbl_healthy_big = Label.new()
	_lbl_healthy_big.text = "HEALTHY: 7.44B"
	_lbl_healthy_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_healthy_big.add_theme_font_size_override("font_size", 13)
	_lbl_healthy_big.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	r_nums.add_child(_lbl_healthy_big)
	cv.add_child(r_nums)

	# Row 3: Full-width tactile 4-segment population bar (Red Infected | Dark Dead | Blue Cured | Grey Healthy)
	_pop_bar = _HudPopBar.new()
	_pop_bar.custom_minimum_size = Vector2(0, 12)
	cv.add_child(_pop_bar)

	# --- 3. RIGHT: BLUE WORLD / CURE PROGRESS BLOCK ---
	var cure_p := PanelContainer.new()
	cure_p.custom_minimum_size = Vector2(260, 84)
	cure_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.065, 0.135, 0.210, 0.96), ThemeFactory.COL_CYAN, 2, 1, 14, 8))
	dock.add_child(cure_p)

	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 4)
	cure_p.add_child(rv)

	var cr1 := HBoxContainer.new()
	_lbl_cure_pct = Label.new()
	_lbl_cure_pct.text = "CURE 0%"
	_lbl_cure_pct.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_cure_pct.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_lbl_cure_pct.add_theme_font_size_override("font_size", 22)
	_lbl_cure_pct.add_theme_color_override("font_color", Color.WHITE)
	cr1.add_child(_lbl_cure_pct)

	_btn_cure_panel = Button.new()
	_btn_cure_panel.text = "WORLD [W]"
	ThemeFactory.style_accent_button(_btn_cure_panel, ThemeFactory.COL_CYAN, 12)
	_btn_cure_panel.pressed.connect(func():
		if not _in_origin_pick: stats_overlay.open(engine.state)
	)
	cr1.add_child(_btn_cure_panel)
	rv.add_child(cr1)

	_lbl_cure_sub = Label.new()
	_lbl_cure_sub.text = "Undetected"
	_lbl_cure_sub.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_cure_sub.add_theme_font_size_override("font_size", 11)
	_lbl_cure_sub.add_theme_color_override("font_color", Color(0.70, 0.88, 0.98))
	rv.add_child(_lbl_cure_sub)

	_bar_cure = ProgressBar.new()
	_bar_cure.max_value = 100.0
	_bar_cure.value = 0.0
	_bar_cure.show_percentage = false
	_bar_cure.custom_minimum_size = Vector2(0, 12)
	rv.add_child(_bar_cure)


func _build_toast_stack() -> void:
	_toast_box = VBoxContainer.new()
	_toast_box.anchor_left = 1.0
	_toast_box.anchor_right = 1.0
	_toast_box.anchor_top = 0.0
	_toast_box.anchor_bottom = 0.0
	_toast_box.offset_left = -380
	_toast_box.offset_right = -14
	_toast_box.offset_top = 58
	_toast_box.offset_bottom = 340
	_toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast_box.add_theme_constant_override("separation", 6)
	_hud_layer.add_child(_toast_box)


func _build_tutorial_coach() -> void:
	_tutorial_panel = PanelContainer.new()
	_tutorial_panel.anchor_left = 0.0
	_tutorial_panel.anchor_right = 0.0
	_tutorial_panel.anchor_top = 0.0
	_tutorial_panel.anchor_bottom = 0.0
	_tutorial_panel.offset_left = 14
	_tutorial_panel.offset_top = 58
	_tutorial_panel.offset_right = 400
	_tutorial_panel.offset_bottom = 198
	_tutorial_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_EMERALD, 2, 1, 14, 10))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var h := HBoxContainer.new()
	_tutorial_title = Label.new()
	_tutorial_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tutorial_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_tutorial_title.add_theme_font_size_override("font_size", 16)
	_tutorial_title.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	h.add_child(_tutorial_title)
	var skip_b := Button.new()
	skip_b.text = "HIDE"
	ThemeFactory.style_ghost_button(skip_b, 10)
	skip_b.pressed.connect(func(): _tutorial_panel.visible = false)
	h.add_child(skip_b)
	v.add_child(h)
	_tutorial_body = Label.new()
	_tutorial_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tutorial_body.add_theme_font_size_override("font_size", 13)
	v.add_child(_tutorial_body)
	_tutorial_panel.add_child(v)
	_tutorial_panel.visible = false
	_hud_layer.add_child(_tutorial_panel)


func _build_origin_picker() -> void:
	_origin_panel = PanelContainer.new()
	_origin_panel.anchor_left = 1.0
	_origin_panel.anchor_right = 1.0
	_origin_panel.anchor_top = 0.0
	_origin_panel.anchor_bottom = 1.0
	_origin_panel.offset_left = -396
	_origin_panel.offset_right = -14
	_origin_panel.offset_top = 14
	_origin_panel.offset_bottom = -14
	_origin_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 18, 16))
	add_child(_origin_panel)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_origin_panel.add_child(v)

	var hdr := Label.new()
	hdr.text = "SELECT STARTING COUNTRY"
	hdr.add_theme_font_override("font", ThemeFactory.font_display_bold())
	hdr.add_theme_font_size_override("font_size", 24)
	hdr.add_theme_color_override("font_color", Color.WHITE)
	v.add_child(hdr)

	var sub := Label.new()
	sub.text = "Click any nation on the globe to place Patient Zero, or pick from the directory below."
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_font_size_override("font_size", 12)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(sub)

	# Selected Country Tactical Dossier Well
	var prev_well := PanelContainer.new()
	prev_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(12, 10))
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 3)
	_origin_title = Label.new()
	_origin_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_origin_title.add_theme_font_size_override("font_size", 20)
	_origin_title.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	pv.add_child(_origin_title)
	_origin_preview = Label.new()
	_origin_preview.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_origin_preview.add_theme_font_override("font", ThemeFactory.font_mono())
	_origin_preview.add_theme_font_size_override("font_size", 11)
	_origin_preview.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	pv.add_child(_origin_preview)
	prev_well.add_child(pv)
	v.add_child(prev_well)

	_btn_launch_origin = Button.new()
	_btn_launch_origin.text = "INFECT PATIENT ZERO"
	_btn_launch_origin.custom_minimum_size = Vector2(0, 44)
	ThemeFactory.style_accent_button(_btn_launch_origin, ThemeFactory.COL_CRIMSON, 17)
	_btn_launch_origin.pressed.connect(func():
		AudioManager.play_sfx("evolve_purchase")
		_launch_campaign_with_origin(_selected_origin_id)
	)
	v.add_child(_btn_launch_origin)

	# Quick-Pick Classic Starting Hubs
	v.add_child(ThemeFactory.make_section_header("POPULAR ORIGINS", ThemeFactory.COL_AMBER))
	var qp := HFlowContainer.new()
	qp.add_theme_constant_override("h_separation", 5)
	qp.add_theme_constant_override("v_separation", 5)
	for q_item in [["egy", "Egypt"], ["chn", "China"], ["ind", "India"], ["gbr", "UK"], ["bra", "Brazil"], ["grl", "Greenland"], ["mdg", "Madagascar"]]:
		if not sim_data.region_by_id.has(q_item[0]): continue
		var qb := Button.new()
		qb.text = str(q_item[1])
		ThemeFactory.style_ghost_button(qb, 11)
		var qrid: String = str(q_item[0])
		qb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_origin_region(qrid)
		)
		qp.add_child(qb)
	v.add_child(qp)

	# Search + Continent Filter Pills
	_origin_search = LineEdit.new()
	_origin_search.placeholder_text = "Filter 182 countries..."
	_origin_search.text_changed.connect(func(_s): _populate_origin_list())
	v.add_child(_origin_search)

	var filt_h := HBoxContainer.new()
	filt_h.add_theme_constant_override("separation", 4)
	for f_id in ["ALL", "EUR", "ASIA", "AFR", "AMER", "ISL"]:
		var fb := Button.new()
		fb.text = f_id
		fb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fb.custom_minimum_size = Vector2(0, 26)
		var fc: String = f_id
		fb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_origin_filter = fc
			_refresh_origin_filter_btns()
			_populate_origin_list()
		)
		_origin_filter_btns[f_id] = fb
		filt_h.add_child(fb)
	v.add_child(filt_h)
	_refresh_origin_filter_btns()

	var list_well := PanelContainer.new()
	list_well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(4, 4))
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_origin_list = VBoxContainer.new()
	_origin_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_origin_list.add_theme_constant_override("separation", 1)
	sc.add_child(_origin_list)
	list_well.add_child(sc)
	v.add_child(list_well)

	var btn_back := Button.new()
	btn_back.text = "← BACK TO CONFIGURATION"
	btn_back.custom_minimum_size = Vector2(0, 34)
	ThemeFactory.style_ghost_button(btn_back, 12)
	btn_back.pressed.connect(func(): get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn"))
	v.add_child(btn_back)
	_origin_panel.visible = false


func _refresh_origin_filter_btns() -> void:
	for k in _origin_filter_btns.keys():
		var b: Button = _origin_filter_btns[k]
		if k == _origin_filter:
			ThemeFactory.style_accent_button(b, ThemeFactory.COL_CYAN, 11)
		else:
			ThemeFactory.style_ghost_button(b, 10)


func _select_origin_region(rid: String) -> void:
	_selected_origin_id = rid
	map_view.selected_region_id = rid
	map_view.focus_region(rid, 2.3)
	map_view.refresh_gpu_state()
	_update_origin_preview()
	_populate_origin_list()


func _build_pause_modal() -> void:
	_pause_modal = Control.new()
	_pause_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.visible = false
	add_child(_pause_modal)

	var dim := ColorRect.new()
	dim.color = Color(0.015, 0.018, 0.024, 0.78)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.add_child(ctr)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(360, 0)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 24, 22))
	ctr.add_child(card)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	card.add_child(v)

	var title := Label.new()
	title.text = "CAMPAIGN PAUSED"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 26)
	v.add_child(title)
	v.add_child(ThemeFactory.make_divider(false))

	var b_res := Button.new()
	b_res.text = "RESUME CAMPAIGN"
	b_res.custom_minimum_size = Vector2(0, 42)
	ThemeFactory.style_accent_button(b_res, ThemeFactory.COL_CRIMSON, 16)
	b_res.pressed.connect(_toggle_pause_modal)
	v.add_child(b_res)

	var b_save := Button.new()
	b_save.text = "SAVE PROGRESS"
	b_save.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_save, 14)
	b_save.pressed.connect(func():
		_save_autosave()
		_push_toast("SAVED", "Exact game state, planes in transit, and Cure progress saved.", ThemeFactory.COL_EMERALD)
		_toggle_pause_modal()
	)
	v.add_child(b_save)

	var b_opt := Button.new()
	b_opt.text = "OPTIONS & CONTROLS"
	b_opt.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_opt, 14)
	b_opt.pressed.connect(func(): _options_modal.open("display"))
	v.add_child(b_opt)

	v.add_child(ThemeFactory.make_divider(false))

	var b_menu := Button.new()
	b_menu.text = "SAVE & EXIT TO MAIN MENU"
	b_menu.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_menu, 13)
	b_menu.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	b_menu.pressed.connect(func():
		_save_autosave()
		get_tree().change_scene_to_file("res://src/scenes/MainMenu.tscn")
	)
	v.add_child(b_menu)


func _enter_origin_selection() -> void:
	_in_origin_pick = true
	_hud_layer.visible = false
	_origin_panel.visible = true
	map_view.origin_selection_mode = true
	_selected_origin_id = "egy" if sim_data.region_by_id.has("egy") else str(sim_data.regions[0]["id"])
	map_view.selected_region_id = _selected_origin_id
	map_view.refresh_gpu_state()
	_populate_origin_list()
	_update_origin_preview()


func _populate_origin_list() -> void:
	for ch in _origin_list.get_children(): ch.queue_free()
	var q: String = _origin_search.text.strip_edges().to_lower()
	var sorted: Array = sim_data.regions.duplicate()
	sorted.sort_custom(func(a, b): return str(a["name"]) < str(b["name"]))
	for r_def in sorted:
		var nm: String = str(r_def["name"])
		if q != "" and not nm.to_lower().contains(q): continue
		var cont: String = str(r_def["continent"]).to_lower()
		var is_isl: bool = bool(r_def["is_island"])
		if _origin_filter == "EUR" and not cont.contains("europe"): continue
		elif _origin_filter == "ASIA" and not (cont.contains("asia") or cont.contains("oceania")): continue
		elif _origin_filter == "AFR" and not cont.contains("africa"): continue
		elif _origin_filter == "AMER" and not cont.contains("america"): continue
		elif _origin_filter == "ISL" and not is_isl: continue

		var rid: String = str(r_def["id"])
		var b := Button.new()
		b.custom_minimum_size = Vector2(0, 28)
		ThemeFactory.style_list_row(b, rid == _selected_origin_id, ThemeFactory.COL_CRIMSON)
		var row_h := HBoxContainer.new()
		row_h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		row_h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var rm := MarginContainer.new()
		rm.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		rm.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rm.add_theme_constant_override("margin_left", 10)
		rm.add_theme_constant_override("margin_right", 10)
		var l_nm := Label.new()
		l_nm.text = nm + ("  [ISLAND]" if is_isl else "")
		l_nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l_nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_nm.add_theme_font_size_override("font_size", 12)
		var l_pop := Label.new()
		l_pop.text = FormatUtil.format_pop(float(r_def["synthetic_pop"]))
		l_pop.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l_pop.add_theme_font_override("font", ThemeFactory.font_mono())
		l_pop.add_theme_font_size_override("font_size", 11)
		l_pop.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		row_h.add_child(l_nm)
		row_h.add_child(l_pop)
		rm.add_child(row_h)
		b.add_child(rm)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_origin_region(rid)
		)
		_origin_list.add_child(b)


func _update_origin_preview() -> void:
	var r_def: Dictionary = sim_data.region_by_id.get(_selected_origin_id, {})
	if r_def.is_empty(): return
	var hubs: Array[String] = []
	if bool(r_def["has_air_hub"]): hubs.append("Airport")
	if bool(r_def["has_sea_hub"]): hubs.append("Seaport")
	if not (r_def["land_links"] as Array).is_empty(): hubs.append("%d Land Borders" % (r_def["land_links"] as Array).size())
	var infra_p: int = int(round(float(r_def["infrastructure"]) * 100.0))
	var tier_s: String = "Wealthy" if infra_p >= 72 else ("Balanced" if infra_p >= 42 else "Developing")
	_origin_title.text = "%s  —  %s" % [str(r_def["name"]).to_upper(), str(r_def["continent"]).to_upper()]
	_origin_preview.text = "Pop: %s  •  %s  •  %s (%d%%)\nHubs: %s" % [
		FormatUtil.format_pop(float(r_def["synthetic_pop"])),
		FormatUtil.climate_label(str(r_def["climate"])),
		tier_s,
		infra_p,
		", ".join(hubs),
	]
	_btn_launch_origin.text = "START IN %s" % str(r_def["name"]).to_upper()


func _launch_campaign_with_origin(region_id: String) -> void:
	var cfg: Dictionary = GameState.pending_campaign_config.duplicate(true)
	cfg["starting_region_id"] = region_id
	engine.start_new_campaign(cfg)
	GameState.career["campaigns_started"] = int(GameState.career.get("campaigns_started", 0)) + 1
	GameState.save_profile()
	_display_mp = float(engine.state.mp)
	_enter_live_campaign()
	map_view.focus_region(region_id, 2.2)


func _enter_live_campaign() -> void:
	_in_origin_pick = false
	_origin_panel.visible = false
	_hud_layer.visible = true
	map_view.origin_selection_mode = false
	map_view.bind_state(engine.state)
	map_view.selected_region_id = "" # Default to clear WORLD infected counter!
	map_view.refresh_gpu_state()
	_set_map_mode(0)
	_set_speed(1)
	_refresh_hud()
	if engine.state.is_tutorial:
		_tutorial_step = 1
		_show_tutorial_step()


func _process(delta: float) -> void:
	if _in_origin_pick or engine == null: return
	if absf(_display_mp - float(engine.state.mp)) > 0.05:
		_display_mp = lerpf(_display_mp, float(engine.state.mp), clampf(delta * 12.0, 0.0, 1.0))
		if absf(_display_mp - float(engine.state.mp)) < 0.25: _display_mp = float(engine.state.mp)
		_update_evolve_btn_label()

	if evolution_screen.visible or stats_overlay.visible or _pause_modal.visible or _options_modal.visible or engine.state.status != "ongoing":
		return

	var mults: Array = sim_data.balance.get("speed_multipliers", [0.0, 1.0, 2.2, 4.5, 9.0])
	var spd: float = float(mults[clampi(speed_index, 0, mults.size() - 1)])
	if spd <= 0.0: return

	var tps: float = float(sim_data.balance.get("base_ticks_per_second", 4.2)) * spd
	_tick_accum += delta * tps
	var max_steps: int = 12
	var stepped: bool = false
	while _tick_accum >= 1.0 and max_steps > 0 and engine.state.status == "ongoing":
		_tick_accum -= 1.0
		max_steps -= 1
		var events: Array = engine.step_tick()
		_handle_sim_events(events)
		stepped = true

	if stepped:
		map_view.refresh_gpu_state()
		_refresh_hud()
		if country_inspector.visible:
			country_inspector.refresh(engine.state)
		if engine.state.get_day() >= _last_autosave_day + 35:
			_last_autosave_day = engine.state.get_day()
			_save_autosave()
		_advance_tutorial_check()


func _handle_sim_events(events: Array) -> void:
	for ev in events:
		var etype: String = str(ev.get("type", ""))
		match etype:
			"arrival":
				var euv_arr: Array = ev.get("entry_uv", [])
				var euv: Vector2 = Vector2(float(euv_arr[0]), float(euv_arr[1])) if euv_arr.size() >= 2 else Vector2(-1.0, -1.0)
				map_view.trigger_arrival_fx(str(ev["to_id"]), str(ev["mode"]), str(ev.get("from_id", "")), euv)
				if bool(ev.get("first_time", false)): AudioManager.play_sfx("arrival_ping")
			"mutated":
				AudioManager.play_sfx("mutation_shift")
				_push_toast("MUTATION", "%s mutated %s" % [engine.state.strain_name, str(ev["name"])], ThemeFactory.COL_VIOLET)
				if bool(GameState.settings.get("auto_pause_mutations", false)): _set_speed(0)
			"combo_unlocked":
				AudioManager.play_sfx("evolve_purchase")
				_push_toast("SYMPTOM COMBO", "%s — %s" % [str(ev["name"]), str(ev["desc"])], ThemeFactory.COL_AMBER)
			"world_event":
				# Reported cleanly in top news ticker without cluttering the map with popups!
				pass
			"discovered":
				AudioManager.play_sfx("alert_alarm")
				_push_toast("DISEASE DISCOVERED", "Scientists have identified %s." % engine.state.strain_name, ThemeFactory.COL_CRIMSON_HOT)
				if bool(GameState.settings.get("auto_pause_alerts", false)): _set_speed(0)
			"research_started":
				AudioManager.play_sfx("alert_alarm")
				# Top news ticker announces Cure mobilization cleanly; avoid double popup right after Discovery
			"research_milestone":
				var pct: int = int(ev.get("percent", 0))
				if pct == 50 or pct >= 90:
					AudioManager.play_sfx("alert_alarm")
					_push_toast("CURE %d%%" % pct, "Global Cure reached %d%%!" % pct, ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON_HOT)
				if pct == 100: AudioManager.play_music("endgame_crisis")
			"milestone_reward":
				AudioManager.play_sfx("collect_mp")
			"campaign_ended":
				if not _campaign_ended_handled:
					_campaign_ended_handled = true
					_on_campaign_ended()


func _on_campaign_ended() -> void:
	GameState.last_completed_state = engine.state
	GameState.record_campaign_result(engine.state)
	if FileAccess.file_exists(GameState.AUTOSAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(GameState.AUTOSAVE_PATH))
	AudioManager.play_sfx("victory_stinger" if engine.state.status == "victory" else "defeat_stinger", 0.0)
	get_tree().change_scene_to_file("res://src/scenes/CampaignResultScreen.tscn")


func _on_map_region_selected(rid: String) -> void:
	if _in_origin_pick:
		if rid != "":
			AudioManager.play_sfx("ui_click")
			_selected_origin_id = rid
			_update_origin_preview()
		return
	AudioManager.play_sfx("ui_click")
	if rid != "" and country_inspector.visible:
		country_inspector.show_region(rid, engine.state)
	_refresh_hud()


func _on_map_collectible_clicked(cid: int, _screen_pos: Vector2) -> void:
	var res: Dictionary = engine.collect_bubble(cid)
	if res.is_empty(): return
	AudioManager.play_sfx("collect_mp")
	for ev in engine.last_events:
		if str(ev.get("type", "")) == "collected":
			var txt: String = "+%d" % int(ev["mp"])
			if float(ev.get("disrupted", 0.0)) > 0.0: txt += " CURE-"
			map_view.spawn_float_text(Vector2(float(ev["uv_x"]), float(ev["uv_y"])), txt, ThemeFactory.COL_CYAN if str(ev["kind"]) == "disruptor" else ThemeFactory.COL_AMBER)
	_refresh_hud()
	_advance_tutorial_check()


func _on_collect_all_pressed() -> void:
	var res: Dictionary = engine.collect_all_bubbles()
	if int(res.get("count", 0)) > 0:
		AudioManager.play_sfx("collect_mp")
		_refresh_hud()
		_advance_tutorial_check()


func _on_active_ability_pressed() -> void:
	if engine.use_active_ability():
		AudioManager.play_sfx("evolve_purchase")
		_handle_sim_events(engine.last_events)
		map_view.refresh_gpu_state()
		_refresh_hud()


func _set_speed(idx: int) -> void:
	speed_index = clampi(idx, 0, _speed_btns.size() - 1)
	for i in range(_speed_btns.size()):
		if i == speed_index:
			ThemeFactory.style_accent_button(_speed_btns[i], ThemeFactory.COL_CRIMSON if i == 0 else ThemeFactory.COL_AMBER, 12)
		else:
			ThemeFactory.style_ghost_button(_speed_btns[i], 11)


func _set_map_mode(midx: int) -> void:
	map_view.set_map_mode(midx)
	for i in range(_mode_btns.size()):
		if i == midx:
			ThemeFactory.style_accent_button(_mode_btns[i], ThemeFactory.COL_CRIMSON if i == 0 else ThemeFactory.COL_CYAN, 11)
		else:
			ThemeFactory.style_ghost_button(_mode_btns[i], 11)


func _refresh_hud() -> void:
	if engine == null: return
	var st: SimState = engine.state

	if not st.event_log.is_empty():
		var last_ev: Dictionary = st.event_log.back()
		_news_tag.text = str(last_ev.get("title", "NEWS"))
		_news_text.text = str(last_ev.get("text", ""))
	_date_lbl.text = "%s" % st.get_date_string(sim_data.balance)

	# --- UPDATE BOTTOM-CENTER HUGE INFECTED / DEAD / HEALTHY CONSOLE ---
	var rid: String = map_view.selected_region_id
	if rid != "" and st.regions.has(rid):
		var r_def: Dictionary = sim_data.region_by_id[rid]
		var rs: Dictionary = st.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var inf: float = float(rs["active"])
		var dead: float = float(rs["collapsed"])
		var rec: float = float(rs["recovered"])
		var hlth: float = float(rs["unexposed"])

		_scope_title.text = str(r_def["name"]).to_upper()
		var air_s: String = "AIR ON" if bool(rs["air_open"]) else ("AIR SHUT" if bool(r_def["has_air_hub"]) else "NO AIR")
		var sea_s: String = "SEA ON" if bool(rs["sea_open"]) else ("SEA SHUT" if bool(r_def["has_sea_hub"]) else "LANDLOCKED")
		_scope_sub.text = "%s  •  %s  •  %s" % [FormatUtil.climate_label(str(r_def["climate"])), air_s, sea_s]
		_btn_world_scope.visible = true

		_lbl_infected_big.text = "INFECTED: %s (%s)" % [FormatUtil.format_commas(inf), FormatUtil.format_pct(inf / pop)]
		_lbl_dead_big.text = "DEAD: %s" % FormatUtil.format_exact_short(dead)
		_lbl_healthy_big.text = ("CURED: %s" % FormatUtil.format_exact_short(rec)) if rec > 1000.0 else ("HEALTHY: %s" % FormatUtil.format_exact_short(hlth))
		_pop_bar.set_ratios(inf / pop, dead / pop, rec / pop)
	else:
		var tot: float = maxf(1.0, st.total_pop)
		_scope_title.text = "WORLD"
		_scope_sub.text = "%d / %d COUNTRIES INFECTED  •  %s" % [st.regions_reached, sim_data.regions.size(), FormatUtil.stage_label(st.global_stage)]
		_btn_world_scope.visible = false

		_lbl_infected_big.text = "INFECTED: %s (%s)" % [FormatUtil.format_commas(st.global_active), FormatUtil.format_pct(st.global_active / tot)]
		_lbl_dead_big.text = "DEAD: %s" % FormatUtil.format_exact_short(st.global_collapsed)
		_lbl_healthy_big.text = ("CURED: %s" % FormatUtil.format_exact_short(st.global_recovered)) if st.global_recovered > 50000.0 else ("HEALTHY: %s" % FormatUtil.format_pop(st.global_unexposed))
		_pop_bar.set_ratios(st.global_active / tot, st.global_collapsed / tot, st.global_recovered / tot)

	# --- UPDATE BOTTOM-RIGHT BLUE CURE PANEL ---
	_lbl_cure_pct.text = "CURE %d%%" % int(round(st.research_progress))
	_bar_cure.value = st.research_progress
	if st.research_deployed:
		_lbl_cure_sub.text = "DEPLOYED — CURING WORLD"
		_lbl_cure_pct.add_theme_color_override("font_color", Color(0.55, 0.92, 1.0))
	elif st.research_mobilized:
		_lbl_cure_sub.text = "Researching +%.1f%% / day" % st.research_rate_per_day
		_lbl_cure_pct.add_theme_color_override("font_color", Color.WHITE)
	elif st.research_discovered:
		_lbl_cure_sub.text = "Disease noticed • Mobilizing"
	else:
		_lbl_cure_sub.text = "Undetected"

	_update_evolve_btn_label()

	var arch: Dictionary = sim_data.archetype_by_id[st.archetype_id]
	var ab_chk: Dictionary = engine.can_use_active_ability()
	_btn_ability.disabled = not bool(ab_chk["ok"])
	_btn_ability.text = "%s (-%d)" % [str(arch["active_ability_name"]).to_upper(), int(ab_chk["cost"])] if bool(ab_chk["ok"]) else ("%s" % str(ab_chk["reason"]))

	var c_cnt: int = st.collectibles.size()
	_btn_collect_all.visible = (c_cnt >= 2) or (c_cnt >= 1 and speed_index >= 3)
	if _btn_collect_all.visible:
		_btn_collect_all.text = "POP ALL (%d)" % c_cnt


func _update_evolve_btn_label() -> void:
	var avail_count: int = 0
	for n in sim_data.upgrade_nodes:
		if bool(engine.can_evolve(str(n["id"]))["ok"]): avail_count += 1
	var rdy: String = "  •  %d NEW" % avail_count if avail_count > 0 else ""
	_btn_evolve.text = "DISEASE [Q]\n%d MUTAGEN%s" % [int(round(_display_mp)), rdy]


func _push_toast(title_s: String, body_s: String, accent: Color) -> void:
	# Keep HUD clean and unobtrusive: max 1 sleek notification banner at a time!
	for old in _toast_box.get_children():
		old.queue_free()
	var card := PanelContainer.new()
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_theme_constant_override("separation", 0)
	var stripe := ColorRect.new()
	stripe.color = accent
	stripe.custom_minimum_size = Vector2(3, 0)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(stripe)
	var cm := MarginContainer.new()
	cm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cm.add_theme_constant_override("margin_left", 12)
	cm.add_theme_constant_override("margin_right", 12)
	cm.add_theme_constant_override("margin_top", 8)
	cm.add_theme_constant_override("margin_bottom", 8)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 1)
	var t := Label.new()
	t.text = title_s
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 13)
	t.add_theme_color_override("font_color", accent)
	v.add_child(t)
	var b := Label.new()
	b.text = body_s
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.add_theme_font_size_override("font_size", 12)
	b.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	v.add_child(b)
	cm.add_child(v)
	h.add_child(cm)
	card.add_child(h)
	_toast_box.add_child(card)
	var tw := create_tween()
	tw.tween_interval(2.8)
	tw.tween_property(card, "modulate:a", 0.0, 0.35)
	tw.tween_callback(card.queue_free)


func _show_tutorial_step() -> void:
	_tutorial_panel.visible = true
	match _tutorial_step:
		1:
			_tutorial_title.text = "STEP 1/4 • POP BIO-BUBBLES"
			_tutorial_body.text = "Patient Zero is infected! Click glowing orange bio-bubbles on the map to earn Mutagen Points."
		2:
			_tutorial_title.text = "STEP 2/4 • EVOLVE TRAITS"
			_tutorial_body.text = "Click the red [DISEASE] button (bottom-left or press E) to evolve Transmission, Symptoms, or Abilities."
		3:
			_tutorial_title.text = "STEP 3/4 • TRACK INFECTED COUNTS"
			_tutorial_body.text = "Hover any of the 182 countries to see live Infected counts, or click a country and hit [DETAILS] to view its borders & ports."
		4:
			_tutorial_title.text = "STEP 4/4 • BEAT THE CURE"
			_tutorial_body.text = "Spread across all 182 nations quietly before escalating Lethality — don't let the blue Cure bar hit 100%!"
		_:
			_tutorial_panel.visible = false


func _advance_tutorial_check() -> void:
	if not engine.state.is_tutorial or not _tutorial_panel.visible: return
	if _tutorial_step == 1 and engine.state.total_mp_earned > 20:
		_tutorial_step = 2; _show_tutorial_step()
	elif _tutorial_step == 2 and engine.state.owned_upgrades.size() >= 1:
		_tutorial_step = 3; _show_tutorial_step()
	elif _tutorial_step == 3 and country_inspector.visible:
		_tutorial_step = 4; _show_tutorial_step()


func _toggle_pause_modal() -> void:
	if _in_origin_pick: return
	_pause_modal.visible = not _pause_modal.visible
	AudioManager.play_sfx("ui_open" if _pause_modal.visible else "ui_close")


func _save_autosave() -> void:
	if engine != null and engine.state.status == "ongoing":
		SaveManager.save_campaign(GameState.AUTOSAVE_PATH, engine.state, {
			"selected_region_id": map_view.selected_region_id,
			"map_mode": map_view.map_mode,
		})


func _unhandled_input(event: InputEvent) -> void:
	if _in_origin_pick: return
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).keycode
		if k == KEY_ESCAPE:
			if _options_modal.visible: _options_modal.close()
			elif evolution_screen.visible: evolution_screen.close()
			elif stats_overlay.visible: stats_overlay.close()
			else: _toggle_pause_modal()
		elif (k == KEY_Q or k == KEY_E) and not _pause_modal.visible and not _options_modal.visible and not stats_overlay.visible:
			if evolution_screen.visible: evolution_screen.close()
			else: evolution_screen.open(engine)
		elif k == KEY_W and not _pause_modal.visible and not _options_modal.visible and not evolution_screen.visible:
			if stats_overlay.visible: stats_overlay.close()
			else: stats_overlay.open(engine.state)
		elif k == KEY_SPACE and not evolution_screen.visible and not stats_overlay.visible and not _pause_modal.visible and not _options_modal.visible:
			_set_speed(0 if speed_index > 0 else 1)
		elif k == KEY_1: _set_speed(1)
		elif k == KEY_2: _set_speed(2)
		elif k == KEY_3: _set_speed(3)
		elif k == KEY_4: _set_speed(4)
		elif k == KEY_R and not evolution_screen.visible:
			map_view.reset_camera()


class _HudPopBar extends Control:
	var a_r: float = 0.0
	var d_r: float = 0.0
	var r_r: float = 0.0

	func set_ratios(active: float, dead: float, cured: float) -> void:
		a_r = clampf(active, 0.0, 1.0)
		d_r = clampf(dead, 0.0, 1.0)
		r_r = clampf(cured, 0.0, 1.0)
		queue_redraw()

	func _draw() -> void:
		# Healthy base in crisp pale steel-grey
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.36, 0.42, 0.48, 0.85), true)
		var x: float = 0.0
		# Dead in stark dark charcoal-black
		var w_d: float = size.x * d_r
		if w_d > 0.5:
			draw_rect(Rect2(x, 0, w_d, size.y), Color(0.08, 0.09, 0.11, 1.0), true)
			x += w_d
		# Infected in vivid scarlet-crimson (minimum 3px sliver whenever >0 so early cases are visible!)
		var w_a: float = size.x * a_r
		if a_r > 0.0:
			w_a = maxf(3.0, w_a)
			draw_rect(Rect2(x, 0, minf(w_a, size.x - x), size.y), ThemeFactory.COL_CRIMSON_HOT, true)
			x += w_a
		# Cured in surgical medical blue
		var w_r: float = size.x * r_r
		if w_r > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), size.y), ThemeFactory.COL_CYAN, true)
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_BORDER, false, 1.0)
