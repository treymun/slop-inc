extends Control

## Main Interactive Gameplay Session for CLADE ZERO.
## Connects WorldMapView, SimEngine, Perimeter HUD, EvolutionScreen, CountryInspector,
## WorldStatsOverlay, Origin Selection, Guided Tutorial, and Save/Resume.

var sim_data: SimData
var engine: SimEngine

var map_view: WorldMapView
var evolution_screen: EvolutionScreen
var country_inspector: CountryInspector
var stats_overlay: WorldStatsOverlay

# Simulation timing
var speed_index: int = 1 # 0=Paused, 1=1x, 2=2x, 3=4x, 4=8x
var _tick_accum: float = 0.0
var _display_mp: float = 0.0
var _in_origin_pick: bool = false
var _selected_origin_id: String = "egypt"
var _last_autosave_day: int = 0
var _campaign_ended_handled: bool = false

# Origin Picker UI
var _origin_panel: PanelContainer
var _origin_search: LineEdit
var _origin_list: VBoxContainer
var _origin_preview: Label
var _btn_launch_origin: Button

# In-Game HUD references
var _hud_layer: Control
var _news_tag: Label
var _news_text: Label
var _stage_lbl: Label
var _date_lbl: Label
var _speed_btns: Array[Button] = []
var _mode_btns: Array[Button] = []
var _btn_evolve: Button
var _btn_ability: Button
var _btn_collect_all: Button
var _country_bar: PanelContainer
var _country_bar_lbl: Label
var _lbl_global_aff: Label
var _lbl_global_col: Label
var _lbl_regions: Label
var _lbl_research: Label
var _bar_research: ProgressBar
var _toast_box: VBoxContainer
var _pause_modal: Control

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

	# Check whether resuming a saved campaign or starting fresh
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
				"strain_name": "Helix-7",
				"archetype_id": "bacteria",
				"difficulty_id": "standard",
				"modifier_ids": ["cat_metabolic"],
				"seed": randi_range(100000, 999999),
				"is_tutorial": false,
				"skip_origin_picker": false,
			}
			GameState.pending_campaign_config = cfg
		if bool(cfg.get("skip_origin_picker", false)):
			_launch_campaign_with_origin(str(cfg.get("starting_region_id", "egypt")))
		else:
			_enter_origin_selection()

	AudioManager.play_music("gameplay_tension")
	set_process(true)


func _build_world_and_ui() -> void:
	# 1. Full-bleed Dominant World Map
	map_view = WorldMapView.new()
	map_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map_view.region_selected.connect(_on_map_region_selected)
	map_view.collectible_clicked.connect(_on_map_collectible_clicked)
	add_child(map_view)

	# 2. HUD Overlay Layer (mouse-transparent container so map stays clickable!)
	_hud_layer = Control.new()
	_hud_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hud_layer)

	_build_top_bar()
	_build_bottom_hud()
	_build_toast_stack()
	_build_tutorial_coach()
	_build_origin_picker()

	# 3. Country Inspector Drawer (right edge, above bottom HUD)
	country_inspector = CountryInspector.new()
	country_inspector.anchor_left = 1.0
	country_inspector.anchor_right = 1.0
	country_inspector.anchor_top = 0.0
	country_inspector.anchor_bottom = 0.0
	country_inspector.offset_left = -384
	country_inspector.offset_right = -16
	country_inspector.offset_top = 78
	country_inspector.offset_bottom = 660
	country_inspector.focus_requested.connect(func(rid: String):
		map_view.selected_region_id = rid
		map_view.focus_region(rid)
		map_view.refresh_gpu_state()
		country_inspector.show_region(rid, engine.state)
		_update_selected_country_bar()
	)
	_hud_layer.add_child(country_inspector)

	# 4. Full-screen Modals
	evolution_screen = EvolutionScreen.new()
	evolution_screen.state_changed.connect(func():
		_refresh_hud()
		map_view.refresh_gpu_state()
		_advance_tutorial_check()
	)
	evolution_screen.closed.connect(func():
		_refresh_hud()
	)
	add_child(evolution_screen)

	stats_overlay = WorldStatsOverlay.new()
	stats_overlay.jump_to_region.connect(func(rid: String):
		map_view.selected_region_id = rid
		map_view.focus_region(rid)
		map_view.refresh_gpu_state()
		country_inspector.show_region(rid, engine.state)
		_update_selected_country_bar()
	)
	add_child(stats_overlay)

	_build_pause_modal()


func _build_top_bar() -> void:
	var top_bar := PanelContainer.new()
	top_bar.anchor_left = 0.0
	top_bar.anchor_right = 1.0
	top_bar.anchor_top = 0.0
	top_bar.anchor_bottom = 0.0
	top_bar.offset_left = 14
	top_bar.offset_right = -14
	top_bar.offset_top = 10
	top_bar.offset_bottom = 64
	top_bar.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER, 6, 1, 14, 6))
	_hud_layer.add_child(top_bar)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	top_bar.add_child(h)

	# News Ticker (clickable to open event history)
	var news_btn := Button.new()
	news_btn.flat = true
	news_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	news_btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	news_btn.pressed.connect(func():
		if not _in_origin_pick:
			stats_overlay.open(engine.state)
	)
	var nh := HBoxContainer.new()
	nh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	nh.add_theme_constant_override("separation", 8)
	_news_tag = Label.new()
	_news_tag.text = "WIRE"
	_news_tag.add_theme_font_override("font", ThemeFactory.font_mono())
	_news_tag.add_theme_font_size_override("font_size", 11)
	_news_tag.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	nh.add_child(_news_tag)
	_news_text = Label.new()
	_news_text.text = "Global biosurveillance grid nominal."
	_news_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_news_text.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_news_text.add_theme_font_size_override("font_size", 13)
	nh.add_child(_news_text)
	news_btn.add_child(nh)
	h.add_child(news_btn)

	# Stage Badge
	_stage_lbl = Label.new()
	_stage_lbl.text = "STAGE I • INITIAL HOTSPOT"
	_stage_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_stage_lbl.add_theme_font_size_override("font_size", 11)
	_stage_lbl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	h.add_child(_stage_lbl)

	# Map Mode Switcher
	var mode_h := HBoxContainer.new()
	mode_h.add_theme_constant_override("separation", 4)
	for m_info in [[0, "ACTIVE"], [1, "REACH"], [2, "RESPONSE"]]:
		var b := Button.new()
		b.text = str(m_info[1])
		b.custom_minimum_size = Vector2(74, 30)
		var midx: int = int(m_info[0])
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_set_map_mode(midx)
		)
		_mode_btns.append(b)
		mode_h.add_child(b)
	h.add_child(mode_h)

	# Date & Day
	_date_lbl = Label.new()
	_date_lbl.text = "MAR 14, 2028 • D0"
	_date_lbl.custom_minimum_size = Vector2(158, 0)
	_date_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_date_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_date_lbl.add_theme_font_size_override("font_size", 13)
	h.add_child(_date_lbl)

	# Speed Controls
	var spd_h := HBoxContainer.new()
	spd_h.add_theme_constant_override("separation", 3)
	var spd_labels := ["❚❚", "1×", "2×", "4×", "8×"]
	for i in range(spd_labels.size()):
		var sb := Button.new()
		sb.text = spd_labels[i]
		sb.custom_minimum_size = Vector2(36, 30)
		var idx: int = i
		sb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_set_speed(idx)
		)
		_speed_btns.append(sb)
		spd_h.add_child(sb)
	h.add_child(spd_h)

	# Menu / Pause button
	var btn_menu := Button.new()
	btn_menu.text = "MENU"
	btn_menu.custom_minimum_size = Vector2(68, 30)
	ThemeFactory.style_ghost_button(btn_menu, 12)
	btn_menu.pressed.connect(_toggle_pause_modal)
	h.add_child(btn_menu)


func _build_bottom_hud() -> void:
	# Bottom-Left Action Dock (Evolution + Active Ability + Grouped Collect)
	var bl_box := HBoxContainer.new()
	bl_box.anchor_left = 0.0
	bl_box.anchor_right = 0.0
	bl_box.anchor_top = 1.0
	bl_box.anchor_bottom = 1.0
	bl_box.offset_left = 16
	bl_box.offset_right = 610
	bl_box.offset_top = -90
	bl_box.offset_bottom = -14
	bl_box.add_theme_constant_override("separation", 10)
	_hud_layer.add_child(bl_box)

	_btn_evolve = Button.new()
	_btn_evolve.text = "EVOLVE CLADE\n14 MP"
	_btn_evolve.custom_minimum_size = Vector2(215, 72)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_AMBER, 17)
	_btn_evolve.pressed.connect(func():
		if not _in_origin_pick:
			evolution_screen.open(engine)
	)
	bl_box.add_child(_btn_evolve)

	_btn_ability = Button.new()
	_btn_ability.text = "ACTIVE ABILITY"
	_btn_ability.custom_minimum_size = Vector2(185, 72)
	ThemeFactory.style_accent_button(_btn_ability, ThemeFactory.COL_CYAN, 14)
	_btn_ability.pressed.connect(_on_active_ability_pressed)
	bl_box.add_child(_btn_ability)

	_btn_collect_all = Button.new()
	_btn_collect_all.text = "SWEEP ALL"
	_btn_collect_all.custom_minimum_size = Vector2(138, 72)
	ThemeFactory.style_accent_button(_btn_collect_all, ThemeFactory.COL_EMERALD, 14)
	_btn_collect_all.visible = false
	_btn_collect_all.pressed.connect(_on_collect_all_pressed)
	bl_box.add_child(_btn_collect_all)

	# Bottom-Center Selected Country Telemetry Pill
	_country_bar = PanelContainer.new()
	_country_bar.anchor_left = 0.5
	_country_bar.anchor_right = 0.5
	_country_bar.anchor_top = 1.0
	_country_bar.anchor_bottom = 1.0
	_country_bar.offset_left = -185
	_country_bar.offset_right = 280
	_country_bar.offset_top = -64
	_country_bar.offset_bottom = -14
	_country_bar.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER_BRIGHT, 6, 1, 14, 8))
	_hud_layer.add_child(_country_bar)

	var cbh := HBoxContainer.new()
	cbh.add_theme_constant_override("separation", 10)
	_country_bar_lbl = Label.new()
	_country_bar_lbl.text = "Click any country on the world map to inspect"
	_country_bar_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_country_bar_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_country_bar_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_country_bar_lbl.add_theme_font_size_override("font_size", 12)
	cbh.add_child(_country_bar_lbl)

	var btn_ins := Button.new()
	btn_ins.text = "INSPECT"
	ThemeFactory.style_ghost_button(btn_ins, 12)
	btn_ins.pressed.connect(func():
		if map_view.selected_region_id != "":
			country_inspector.show_region(map_view.selected_region_id, engine.state)
			_advance_tutorial_check()
	)
	cbh.add_child(btn_ins)
	_country_bar.add_child(cbh)

	# Bottom-Right Global Telemetry & Countermeasure Monitor
	var br_panel := PanelContainer.new()
	br_panel.anchor_left = 1.0
	br_panel.anchor_right = 1.0
	br_panel.anchor_top = 1.0
	br_panel.anchor_bottom = 1.0
	br_panel.offset_left = -430
	br_panel.offset_right = -14
	br_panel.offset_top = -104
	br_panel.offset_bottom = -14
	br_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 6, 1, 14, 10))
	_hud_layer.add_child(br_panel)

	var brv := VBoxContainer.new()
	brv.add_theme_constant_override("separation", 6)
	br_panel.add_child(brv)

	var r1 := HBoxContainer.new()
	r1.add_theme_constant_override("separation", 10)
	_lbl_global_aff = Label.new()
	_lbl_global_aff.text = "ACT 0.0%"
	_lbl_global_aff.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_global_aff.add_theme_font_size_override("font_size", 13)
	_lbl_global_aff.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	r1.add_child(_lbl_global_aff)

	_lbl_global_col = Label.new()
	_lbl_global_col.text = "COL 0.0%"
	_lbl_global_col.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_global_col.add_theme_font_size_override("font_size", 13)
	_lbl_global_col.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON)
	r1.add_child(_lbl_global_col)

	_lbl_regions = Label.new()
	_lbl_regions.text = "1/55"
	_lbl_regions.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_regions.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lbl_regions.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_regions.add_theme_font_size_override("font_size", 13)
	r1.add_child(_lbl_regions)

	var btn_stats := Button.new()
	btn_stats.text = "WORLD STATS"
	ThemeFactory.style_ghost_button(btn_stats, 11)
	btn_stats.pressed.connect(func():
		if not _in_origin_pick:
			stats_overlay.open(engine.state)
	)
	r1.add_child(btn_stats)
	brv.add_child(r1)

	_lbl_research = Label.new()
	_lbl_research.text = "COUNTERMEASURE: UNDETECTED (0.0%)"
	_lbl_research.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_research.add_theme_font_size_override("font_size", 11)
	_lbl_research.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	brv.add_child(_lbl_research)

	_bar_research = ProgressBar.new()
	_bar_research.max_value = 100.0
	_bar_research.value = 0.0
	_bar_research.show_percentage = false
	_bar_research.custom_minimum_size = Vector2(0, 12)
	brv.add_child(_bar_research)


func _build_toast_stack() -> void:
	_toast_box = VBoxContainer.new()
	_toast_box.anchor_left = 1.0
	_toast_box.anchor_right = 1.0
	_toast_box.anchor_top = 0.0
	_toast_box.anchor_bottom = 0.0
	_toast_box.offset_left = -390
	_toast_box.offset_right = -16
	_toast_box.offset_top = 74
	_toast_box.offset_bottom = 360
	_toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast_box.add_theme_constant_override("separation", 8)
	_hud_layer.add_child(_toast_box)


func _build_tutorial_coach() -> void:
	_tutorial_panel = PanelContainer.new()
	_tutorial_panel.anchor_left = 0.0
	_tutorial_panel.anchor_right = 0.0
	_tutorial_panel.anchor_top = 0.0
	_tutorial_panel.anchor_bottom = 0.0
	_tutorial_panel.offset_left = 16
	_tutorial_panel.offset_top = 76
	_tutorial_panel.offset_right = 410
	_tutorial_panel.offset_bottom = 225
	_tutorial_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.04, 0.11, 0.16, 0.94), ThemeFactory.COL_EMERALD, 6, 2, 14, 12))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var h := HBoxContainer.new()
	_tutorial_title = Label.new()
	_tutorial_title.text = "GUIDED BRIEFING"
	_tutorial_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tutorial_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_tutorial_title.add_theme_font_size_override("font_size", 16)
	_tutorial_title.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	h.add_child(_tutorial_title)
	var skip_b := Button.new()
	skip_b.text = "DISMISS"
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
	_origin_panel.offset_right = -16
	_origin_panel.offset_top = 18
	_origin_panel.offset_bottom = -18
	_origin_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_AMBER, 8, 2, 16, 16))
	add_child(_origin_panel)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_origin_panel.add_child(v)

	var hdr := Label.new()
	hdr.text = "SELECT STARTING ORIGIN"
	hdr.add_theme_font_override("font", ThemeFactory.font_display_bold())
	hdr.add_theme_font_size_override("font_size", 24)
	hdr.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	v.add_child(hdr)

	var sub := Label.new()
	sub.text = "Click any country or island directly on the Earth map, or search below."
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_font_size_override("font_size", 12)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(sub)

	_origin_preview = Label.new()
	_origin_preview.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_origin_preview.add_theme_font_override("font", ThemeFactory.font_mono())
	_origin_preview.add_theme_font_size_override("font_size", 12)
	_origin_preview.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	v.add_child(_origin_preview)

	_btn_launch_origin = Button.new()
	_btn_launch_origin.text = "LAUNCH OUTBREAK HERE"
	_btn_launch_origin.custom_minimum_size = Vector2(0, 46)
	ThemeFactory.style_accent_button(_btn_launch_origin, ThemeFactory.COL_AMBER, 17)
	_btn_launch_origin.pressed.connect(func():
		AudioManager.play_sfx("evolve_purchase")
		_launch_campaign_with_origin(_selected_origin_id)
	)
	v.add_child(_btn_launch_origin)

	_origin_search = LineEdit.new()
	_origin_search.placeholder_text = "Search country or island (e.g. Greenland, Japan)..."
	_origin_search.text_changed.connect(func(_s): _populate_origin_list())
	v.add_child(_origin_search)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_origin_list = VBoxContainer.new()
	_origin_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_origin_list.add_theme_constant_override("separation", 4)
	sc.add_child(_origin_list)
	v.add_child(sc)

	var btn_back := Button.new()
	btn_back.text = "← BACK TO SETUP"
	ThemeFactory.style_ghost_button(btn_back, 13)
	btn_back.pressed.connect(func(): get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn"))
	v.add_child(btn_back)
	_origin_panel.visible = false


func _build_pause_modal() -> void:
	_pause_modal = Control.new()
	_pause_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.visible = false
	add_child(_pause_modal)

	var dim := ColorRect.new()
	dim.color = Color(0.01, 0.02, 0.04, 0.78)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.add_child(ctr)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(360, 0)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 8, 2, 24, 22))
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

	var b_res := Button.new()
	b_res.text = "RESUME CAMPAIGN"
	ThemeFactory.style_accent_button(b_res, ThemeFactory.COL_AMBER, 16)
	b_res.pressed.connect(_toggle_pause_modal)
	v.add_child(b_res)

	var b_save := Button.new()
	b_save.text = "SAVE CAMPAIGN NOW"
	ThemeFactory.style_ghost_button(b_save, 14)
	b_save.pressed.connect(func():
		_save_autosave()
		_push_toast("CAMPAIGN SAVED", "Exact state, collectibles, and in-transit arrivals saved.", ThemeFactory.COL_EMERALD)
		_toggle_pause_modal()
	)
	v.add_child(b_save)

	var b_hc := CheckButton.new()
	b_hc.text = "High-Contrast Map Palette"
	b_hc.button_pressed = bool(GameState.settings.get("high_contrast", false))
	b_hc.toggled.connect(func(on: bool):
		GameState.settings["high_contrast"] = on
		GameState.save_profile()
	)
	v.add_child(b_hc)

	var b_rm := CheckButton.new()
	b_rm.text = "Reduced Motion Mode"
	b_rm.button_pressed = bool(GameState.settings.get("reduced_motion", false))
	b_rm.toggled.connect(func(on: bool):
		GameState.settings["reduced_motion"] = on
		GameState.save_profile()
	)
	v.add_child(b_rm)

	var b_menu := Button.new()
	b_menu.text = "SAVE & RETURN TO MAIN MENU"
	ThemeFactory.style_ghost_button(b_menu, 14)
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
	_selected_origin_id = "egypt"
	map_view.selected_region_id = _selected_origin_id
	map_view.refresh_gpu_state()
	_populate_origin_list()
	_update_origin_preview()


func _populate_origin_list() -> void:
	for ch in _origin_list.get_children():
		ch.queue_free()
	var q: String = _origin_search.text.strip_edges().to_lower()
	var sorted: Array = sim_data.regions.duplicate()
	sorted.sort_custom(func(a, b): return str(a["name"]) < str(b["name"]))
	for r_def in sorted:
		var nm: String = str(r_def["name"])
		if q != "" and not nm.to_lower().contains(q):
			continue
		var b := Button.new()
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var tag: String = " [Island]" if bool(r_def["is_island"]) else ""
		b.text = "%s%s  (%s)" % [nm, tag, FormatUtil.format_pop(float(r_def["synthetic_pop"]))]
		ThemeFactory.style_ghost_button(b, 12)
		var rid: String = str(r_def["id"])
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_selected_origin_id = rid
			map_view.selected_region_id = rid
			map_view.focus_region(rid, 2.2)
			map_view.refresh_gpu_state()
			_update_origin_preview()
		)
		_origin_list.add_child(b)


func _update_origin_preview() -> void:
	var r_def: Dictionary = sim_data.region_by_id.get(_selected_origin_id, {})
	if r_def.is_empty():
		return
	var hubs: Array[String] = []
	if bool(r_def["has_air_hub"]): hubs.append("Air Hub (%d)" % (r_def["air_links"] as Array).size())
	if bool(r_def["has_sea_hub"]): hubs.append("Sea Port (%d)" % (r_def["sea_links"] as Array).size())
	if not (r_def["land_links"] as Array).is_empty(): hubs.append("Land (%d)" % (r_def["land_links"] as Array).size())
	_origin_preview.text = "%s  •  %s\nSyn-Pop: %s  |  Climate: %s\nInfra: %d%%  |  Links: %s" % [
		str(r_def["name"]).to_upper(),
		str(r_def["continent"]),
		FormatUtil.format_pop(float(r_def["synthetic_pop"])),
		FormatUtil.climate_label(str(r_def["climate"])),
		int(round(float(r_def["infrastructure"]) * 100.0)),
		", ".join(hubs),
	]
	_btn_launch_origin.text = "LAUNCH IN %s" % str(r_def["name"]).to_upper()


func _launch_campaign_with_origin(region_id: String) -> void:
	var cfg: Dictionary = GameState.pending_campaign_config.duplicate(true)
	cfg["starting_region_id"] = region_id
	engine.start_new_campaign(cfg)
	GameState.career["campaigns_started"] = int(GameState.career.get("campaigns_started", 0)) + 1
	GameState.save_profile()
	_display_mp = float(engine.state.mp)
	_enter_live_campaign()
	map_view.focus_region(region_id, 2.15)


func _enter_live_campaign() -> void:
	_in_origin_pick = false
	_origin_panel.visible = false
	_hud_layer.visible = true
	map_view.origin_selection_mode = false
	map_view.bind_state(engine.state)
	map_view.selected_region_id = engine.state.starting_region_id
	map_view.refresh_gpu_state()
	_set_map_mode(0)
	_set_speed(1)
	_refresh_hud()
	if engine.state.is_tutorial:
		_tutorial_step = 1
		_show_tutorial_step()


func _process(delta: float) -> void:
	if _in_origin_pick or engine == null:
		return

	# Smoothly animate MP display counter toward actual MP
	if absf(_display_mp - float(engine.state.mp)) > 0.05:
		_display_mp = lerpf(_display_mp, float(engine.state.mp), clampf(delta * 12.0, 0.0, 1.0))
		if absf(_display_mp - float(engine.state.mp)) < 0.25:
			_display_mp = float(engine.state.mp)
		_update_evolve_btn_label()

	# Pause simulation while modal menus are open
	if evolution_screen.visible or stats_overlay.visible or _pause_modal.visible or engine.state.status != "ongoing":
		return

	var mults: Array = sim_data.balance.get("speed_multipliers", [0.0, 1.0, 2.2, 4.5, 9.0])
	var spd: float = float(mults[clampi(speed_index, 0, mults.size() - 1)])
	if spd <= 0.0:
		return

	var tps: float = float(sim_data.balance.get("base_ticks_per_second", 4.2)) * spd
	_tick_accum += delta * tps
	var max_steps: int = 8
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
				map_view.trigger_arrival_fx(str(ev["to_id"]), str(ev["mode"]))
				if bool(ev.get("first_time", false)):
					AudioManager.play_sfx("arrival_ping")
			"mutated":
				AudioManager.play_sfx("mutation_shift")
				_push_toast("SPONTANEOUS MUTATION", "%s mutated into [%s]!" % [engine.state.strain_name, str(ev["name"])], ThemeFactory.COL_VIOLET)
			"discovered":
				AudioManager.play_sfx("alert_alarm")
				_push_toast("GLOBAL ALERT", "Bio-surveillance networks have classified %s!" % engine.state.strain_name, ThemeFactory.COL_CRIMSON)
				if bool(GameState.settings.get("auto_pause_alerts", false)):
					_set_speed(0)
			"research_started":
				AudioManager.play_sfx("alert_alarm")
				_push_toast("RESEARCH MOBILIZED", "Countermeasure laboratories have begun synthesis.", ThemeFactory.COL_CYAN)
			"research_milestone":
				var pct: int = int(ev.get("percent", 0))
				AudioManager.play_sfx("alert_alarm")
				_push_toast("COUNTERMEASURE %d%%" % pct, "Global countermeasure synthesis reached %d%%!" % pct, ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON)
				if pct == 100:
					AudioManager.play_music("endgame_crisis")
			"milestone_reward":
				AudioManager.play_sfx("collect_mp")
				_push_toast(str(ev["title"]), "+%d Mutagen Points awarded!" % int(ev["mp"]), ThemeFactory.COL_AMBER)
			"campaign_ended":
				if not _campaign_ended_handled:
					_campaign_ended_handled = true
					_on_campaign_ended()


func _on_campaign_ended() -> void:
	GameState.last_completed_state = engine.state
	GameState.record_campaign_result(engine.state)
	# Remove autosave since campaign concluded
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
	if rid != "":
		AudioManager.play_sfx("ui_click")
		_update_selected_country_bar()
		if country_inspector.visible:
			country_inspector.show_region(rid, engine.state)
	else:
		_update_selected_country_bar()


func _on_map_collectible_clicked(cid: int, _screen_pos: Vector2) -> void:
	var res: Dictionary = engine.collect_bubble(cid)
	if res.is_empty():
		return
	AudioManager.play_sfx("collect_mp")
	for ev in engine.last_events:
		if str(ev.get("type", "")) == "collected":
			var txt: String = "+%d MP" % int(ev["mp"])
			if float(ev.get("disrupted", 0.0)) > 0.0:
				txt += " / -Rx"
			map_view.spawn_float_text(Vector2(float(ev["uv_x"]), float(ev["uv_y"])), txt, ThemeFactory.COL_CYAN if str(ev["kind"]) == "disruptor" else ThemeFactory.COL_AMBER)
	_refresh_hud()
	_advance_tutorial_check()


func _on_collect_all_pressed() -> void:
	var res: Dictionary = engine.collect_all_bubbles()
	if int(res.get("count", 0)) > 0:
		AudioManager.play_sfx("collect_mp")
		_push_toast("GROUPED SWEEP", "Collected %d nodes for +%d MP!" % [int(res["count"]), int(res["mp"])], ThemeFactory.COL_EMERALD)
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
			ThemeFactory.style_accent_button(_speed_btns[i], ThemeFactory.COL_AMBER if i > 0 else ThemeFactory.COL_CRIMSON, 13)
		else:
			ThemeFactory.style_ghost_button(_speed_btns[i], 12)


func _set_map_mode(midx: int) -> void:
	map_view.set_map_mode(midx)
	for i in range(_mode_btns.size()):
		if i == midx:
			ThemeFactory.style_accent_button(_mode_btns[i], ThemeFactory.COL_CYAN, 11)
		else:
			ThemeFactory.style_ghost_button(_mode_btns[i], 11)


func _refresh_hud() -> void:
	if engine == null:
		return
	var st: SimState = engine.state
	var tot: float = maxf(1.0, st.total_pop)

	# Latest news headline
	if not st.event_log.is_empty():
		var last_ev: Dictionary = st.event_log.back()
		_news_tag.text = "[%s]" % str(last_ev.get("title", "WIRE"))
		_news_text.text = str(last_ev.get("text", ""))

	_stage_lbl.text = FormatUtil.stage_label(st.global_stage)
	_stage_lbl.add_theme_color_override("font_color", FormatUtil.stage_color(st.global_stage))
	_date_lbl.text = "%s • D%d" % [st.get_date_string(sim_data.balance), st.get_day()]

	_lbl_global_aff.text = "ACT %s" % FormatUtil.format_pct(st.global_active / tot)
	_lbl_global_col.text = "COL %s" % FormatUtil.format_pct(st.global_collapsed / tot)
	_lbl_regions.text = "%d/%d REG" % [st.regions_reached, sim_data.regions.size()]

	if st.research_deployed:
		_lbl_research.text = "COUNTERMEASURE DEPLOYED (100%)"
		_lbl_research.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON)
	elif st.research_mobilized:
		_lbl_research.text = "COUNTERMEASURE: %.1f%% (+%.2f%%/day)" % [st.research_progress, st.research_rate_per_day]
		_lbl_research.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON if st.research_progress >= 70.0 else ThemeFactory.COL_CYAN)
	elif st.research_discovered:
		_lbl_research.text = "STRAIN DETECTED • LABS MOBILIZING"
		_lbl_research.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	else:
		_lbl_research.text = "COUNTERMEASURE: UNDETECTED (0.0%)"
		_lbl_research.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_bar_research.value = st.research_progress

	_update_evolve_btn_label()

	# Active Ability button
	var arch: Dictionary = sim_data.archetype_by_id[st.archetype_id]
	var ab_chk: Dictionary = engine.can_use_active_ability()
	_btn_ability.disabled = not bool(ab_chk["ok"])
	if bool(ab_chk["ok"]):
		_btn_ability.text = "%s\n(-%d MP)" % [str(arch["active_ability_name"]).to_upper(), int(ab_chk["cost"])]
	else:
		_btn_ability.text = "%s\n%s" % [str(arch["active_ability_name"]).to_upper(), str(ab_chk["reason"])]

	# Grouped Collect button (visible when 2+ bubbles exist, or 1+ at fast-forward!)
	var c_cnt: int = st.collectibles.size()
	_btn_collect_all.visible = (c_cnt >= 2) or (c_cnt >= 1 and speed_index >= 3)
	if _btn_collect_all.visible:
		_btn_collect_all.text = "SWEEP ALL\n(%d NODES)" % c_cnt

	_update_selected_country_bar()


func _update_evolve_btn_label() -> void:
	var avail_count: int = 0
	for n in sim_data.upgrade_nodes:
		if bool(engine.can_evolve(str(n["id"]))["ok"]):
			avail_count += 1
	var suffix: String = " • %d READY" % avail_count if avail_count > 0 else ""
	_btn_evolve.text = "EVOLVE CLADE [E]\n%d MP%s" % [int(round(_display_mp)), suffix]


func _update_selected_country_bar() -> void:
	var rid: String = map_view.selected_region_id
	if rid == "" or not engine.state.regions.has(rid):
		_country_bar_lbl.text = "Click any country on the map to inspect telemetry"
		return
	var r_def: Dictionary = sim_data.region_by_id[rid]
	var rs: Dictionary = engine.state.regions[rid]
	_country_bar_lbl.text = "%s  •  ACT %s  •  COL %s  •  RSP %d%%" % [
		str(r_def["name"]).to_upper(),
		FormatUtil.format_pop(float(rs["active"])),
		FormatUtil.format_pop(float(rs["collapsed"])),
		int(round(float(rs["response_level"]) * 100.0)),
	]


func _push_toast(title_s: String, body_s: String, accent: Color) -> void:
	var card := PanelContainer.new()
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.04, 0.08, 0.12, 0.94), accent, 5, 2, 12, 8))
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var t := Label.new()
	t.text = title_s
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 14)
	t.add_theme_color_override("font_color", accent)
	v.add_child(t)
	var b := Label.new()
	b.text = body_s
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.add_theme_font_size_override("font_size", 12)
	v.add_child(b)
	card.add_child(v)
	_toast_box.add_child(card)

	var tw := create_tween()
	tw.tween_interval(4.2)
	tw.tween_property(card, "modulate:a", 0.0, 0.5)
	tw.tween_callback(card.queue_free)


func _show_tutorial_step() -> void:
	_tutorial_panel.visible = true
	match _tutorial_step:
		1:
			_tutorial_title.text = "TUTORIAL 1/4 • COLLECT MUTAGEN POINTS"
			_tutorial_body.text = "Your Initial Hotspot is pulsing on the map! Click the glowing amber Mutagen Node on your starting country to harvest MP."
		2:
			_tutorial_title.text = "TUTORIAL 2/4 • BRANCHING EVOLUTION"
			_tutorial_body.text = "Click [EVOLVE CLADE] (bottom-left or press E) and purchase your first Transmission or Ability trait to expand across borders."
		3:
			_tutorial_title.text = "TUTORIAL 3/4 • INSPECT TELEMETRY"
			_tutorial_body.text = "Click [INSPECT] on the bottom bar to view your region's synthetic breakdown, open corridors, and bio-response posture."
		4:
			_tutorial_title.text = "TUTORIAL 4/4 • RACE THE COUNTERMEASURE"
			_tutorial_body.text = "Spread globally while keeping Salience manageable, then escalate Virulence before Global Countermeasure hits 100%. Use 2×/4× speed anytime!"
		_:
			_tutorial_panel.visible = false


func _advance_tutorial_check() -> void:
	if not engine.state.is_tutorial or not _tutorial_panel.visible:
		return
	if _tutorial_step == 1 and engine.state.total_mp_earned > 20:
		_tutorial_step = 2
		_show_tutorial_step()
	elif _tutorial_step == 2 and engine.state.owned_upgrades.size() >= 1:
		_tutorial_step = 3
		_show_tutorial_step()
	elif _tutorial_step == 3 and country_inspector.visible:
		_tutorial_step = 4
		_show_tutorial_step()


func _toggle_pause_modal() -> void:
	if _in_origin_pick:
		return
	_pause_modal.visible = not _pause_modal.visible
	AudioManager.play_sfx("ui_open" if _pause_modal.visible else "ui_close")


func _save_autosave() -> void:
	if engine != null and engine.state.status == "ongoing":
		SaveManager.save_campaign(GameState.AUTOSAVE_PATH, engine.state, {
			"selected_region_id": map_view.selected_region_id,
			"map_mode": map_view.map_mode,
		})


func _unhandled_input(event: InputEvent) -> void:
	if _in_origin_pick:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).keycode
		if k == KEY_ESCAPE:
			if evolution_screen.visible:
				evolution_screen.close()
			elif stats_overlay.visible:
				stats_overlay.close()
			else:
				_toggle_pause_modal()
		elif k == KEY_E and not _pause_modal.visible and not stats_overlay.visible:
			if evolution_screen.visible:
				evolution_screen.close()
			else:
				evolution_screen.open(engine)
		elif k == KEY_SPACE and not evolution_screen.visible and not stats_overlay.visible and not _pause_modal.visible:
			_set_speed(0 if speed_index > 0 else 1)
		elif k == KEY_1: _set_speed(1)
		elif k == KEY_2: _set_speed(2)
		elif k == KEY_3: _set_speed(3)
		elif k == KEY_4: _set_speed(4)
		elif k == KEY_R and not evolution_screen.visible:
			map_view.reset_camera()
