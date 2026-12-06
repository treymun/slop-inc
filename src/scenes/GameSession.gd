extends Control

## Main Interactive Gameplay Session for Slop Inc (Plague Inc: Evolved PC-inspired HUD).
## Features a full-bleed world map, prominent bottom-center INFECTED / DEAD / HEALTHY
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
var _origin_kicker: Label
var _origin_sub: Label
var _origin_qp_hdr: Control
var _origin_qp: HFlowContainer
var _origin_vbox: VBoxContainer
var _origin_preview: Label
var _origin_filter: String = "ALL"
var _origin_filter_btns: Dictionary = {}
var _btn_launch_origin: Button

# In-Game HUD references
var _hud_layer: Control
var _news_key: String = ""
var _evolve_rim: Control = null
var _ability_rim: Control = null
var _ability_timer_bar: _AbilityTimerBar = null
var _breaking_fx: _BreakingBarFx = null
var _lens_legend: _LensLegend = null
var _tension_vignette: _TensionVignette = null
var _pause_sub: Label
var _pause_figs: Dictionary = {}
var _last_arrival_id: String = ""
var _news_tag: Label
var _news_badge: Control = null      # era badge before the headline: TELEGRAM / SNN / live dot
var _news_text: NewsTicker
var _date_lbl: Label
var _speed_btns: Array[Button] = []
var _mode_btns: Array[Button] = []
var globe_view: GlobeView
var _btn_globe: Button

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
var _bar_cure: _CureBar

var _toast_box: VBoxContainer
# The notice on screen (repeats merge into it with a count) and the history behind the Notices chip / N key
var _toast_card: Control = null
var _toast_title: String = ""
var _toast_title_lbl: Label = null
var _toast_body_lbl: Label = null
var _toast_count: int = 1
var _toast_tw: Tween = null
var _toast_hist: Array = []       # {title, body, accent, date, count}, oldest first
var _notice_chip: Button = null
var _notice_panel: PanelContainer = null
var _notice_list: VBoxContainer = null
const NOTICE_HIST_MAX: int = 30
var _origin_portrait: TextureRect
var _origin_portrait_ok: bool = false
var _tutorial_pips: Array[ColorRect] = []
var _news_btn: Button
var _news_peek: _NewsPeek
var _date_month: String = ""
var _photo_mode: bool = false
var _event_tapes: EventTapeFeed   # found tapes of the campaign's big moments, under the news ticker
var _dead_frac_seen: float = 0.0
var _history: Array = []          # real events of the era: [{id, dn, title, text, headline}] (data/events/history_tapes.json)
var _history_loaded: bool = false
var _history_day: int = -1
var _history_hold_ms: int = 0   # until when a real-event headline holds the ticker against routine filler
const HISTORY_HOLD_MS: int = 10000
var _top_bar: Control
var _top_bar_box: HBoxContainer
var _date_clip: Control
var _btn_menu: Button
var _era_intro: EraIntro = null
var _console: Control
var _cure_section: Control
var _console_w: float = -1.0
var _photo_hint: Label = null
var _hud_idle_nodes: Array = []   # secondary chrome that fades back while the mouse is away from the bars
var _hud_idle_t: float = 0.0
var _pause_modal: Control
var _options_modal: OptionsModal

# Guided tutorial overlay
var _tutorial_panel: PanelContainer
var _tutorial_title: Label
var _tutorial_body: Label
var _tutorial_step: int = 0
var _tutorial_start_mp: int = 0
var _tutorial_hidden: bool = false


func _ready() -> void:
	sim_data = SimData.get_shared()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	engine = SimEngine.new(sim_data)
	var is_new_campaign: bool = GameState.pending_loaded_state == null
	# Switch the world to the campaign's era before the map reads airports, routes and populations
	if GameState.pending_loaded_state != null:
		sim_data.apply_era(GameState.pending_loaded_state.era_id)
	else:
		sim_data.apply_era(str(GameState.pending_campaign_config.get("era", sim_data.default_era_id())))
	AudioManager.set_gramophone(str(sim_data.era.get("music", "")) == "gramophone")
	theme = ThemeFactory.get_theme()   # after the era switch (resuming a 1919 save from a modern menu)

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

	if engine != null and engine.state.research_deployed:
		AudioManager.play_music("endgame_crisis")
	else:
		AudioManager.play_music("gameplay_tension")
	set_process(true)
	# A new campaign opens with its era's title card (an intertitle, an SNN lower third or a phone notification)
	if is_new_campaign and not engine.state.is_tutorial and not bool(GameState.pending_campaign_config.get("is_tutorial", false)) \
			and DisplayServer.get_name() != "headless" and bool(GameState.settings.get("era_intro", true)) and not GameState.suppress_era_intro:
		_era_intro = EraIntro.new()
		add_child(_era_intro)


func _build_world_and_ui() -> void:
	map_view = WorldMapView.new()
	map_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map_view.region_selected.connect(_on_map_region_selected)
	map_view.cinematic_changed.connect(_on_cinematic_changed)
	map_view.token_arrived.connect(_on_token_arrived)
	map_view.collectible_clicked.connect(_on_map_collectible_clicked)
	add_child(map_view)

	globe_view = GlobeView.new()
	globe_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(globe_view)
	globe_view.setup(map_view)
	map_view.globe = globe_view

	_hud_layer = Control.new()
	_hud_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hud_layer)

	_tension_vignette = _TensionVignette.new()
	_tension_vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tension_vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud_layer.add_child(_tension_vignette)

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
	country_inspector.grow_horizontal = Control.GROW_DIRECTION_BEGIN # never slide off the right edge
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

	# Above the HUD (cinematics dim the HUD, not the tape), under the Evolve screen, World screen and menus
	_event_tapes = EventTapeFeed.new()
	add_child(_event_tapes)

	evolution_screen = EvolutionScreen.new()
	evolution_screen.state_changed.connect(func():
		_handle_sim_events(engine.last_events)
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
	var tb_sb := ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_HAIRLINE, 0, 1, 16, 6)
	tb_sb.set_corner_radius_all(0)   # flush with the top of the screen: square, with a hairline underneath
	tb_sb.set_border_width_all(0)
	tb_sb.border_width_bottom = 1
	tb_sb.border_color = Color(0.76, 0.84, 0.94, 0.16) if ThemeFactory.skin == "modern" else (Color(ThemeFactory.COL_TEXT, 0.08) if ThemeFactory.skin != "e1919" else Color(ThemeFactory.COL_BORDER_BRIGHT, 0.5))
	tb_sb.shadow_size = 10
	tb_sb.shadow_offset = Vector2(0, 2)
	top_bar.add_theme_stylebox_override("panel", tb_sb)
	_hud_layer.add_child(top_bar)
	_top_bar = top_bar

	_breaking_fx = _BreakingBarFx.new()
	_breaking_fx.anchor_left = 0.0
	_breaking_fx.anchor_right = 1.0
	_breaking_fx.anchor_top = 0.0
	_breaking_fx.anchor_bottom = 0.0
	_breaking_fx.offset_left = 0
	_breaking_fx.offset_right = 0
	_breaking_fx.offset_top = 0
	_breaking_fx.offset_bottom = 48
	_breaking_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud_layer.add_child(_breaking_fx)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	top_bar.add_child(h)
	_top_bar_box = h

	# News Ticker Button with live pulsing status pip
	var news_btn := Button.new()
	_news_btn = news_btn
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
	_news_badge = _make_era_badge()
	nh.add_child(_news_badge)
	_news_tag = Label.new()
	_news_tag.text = "NEWS"
	_news_tag.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_news_tag.add_theme_font_size_override("font_size", 13)
	_news_tag.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	nh.add_child(_news_tag)
	# The headline animates in the era's manner: telegraph tape (1919), chyron wipe and crawl (2019),
	# notification slide (modern). See NewsTicker.
	_news_text = NewsTicker.new()
	_news_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_news_text.mode = ThemeFactory.skin
	_news_text.font = ThemeFactory.font_body()
	_news_text.font_size = 13
	_news_text.color = ThemeFactory.COL_TEXT
	_news_text.accent = ThemeFactory.COL_CRIMSON
	if EraStyle.get_b("telegram"):
		_news_text.mode = "e1919"
		_news_text.font = ThemeFactory.font_mono()
		_news_text.font_size = 12
	# tag and ticker share one centre line, whatever the fonts' metrics
	_news_tag.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_news_text.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_news_text.custom_minimum_size.y = maxf(22.0, _news_text.font.get_height(_news_text.font_size) + 2.0)
	nh.add_child(_news_text)
	if _news_text.mode != "e1919":
		_news_text.align_to = _news_tag
	_news_text.set_headline("No news yet.")
	news_btn.add_child(nh)
	h.add_child(news_btn)
	h.add_child(ThemeFactory.make_divider(true))

	# Map mode buttons
	var mode_h := HBoxContainer.new()
	mode_h.add_theme_constant_override("separation", 3)
	for m_info in [[0, "INFECTION"], [3, "SPREAD"], [1, "REACH"], [2, "CURE"]]:
		var b := Button.new()
		b.text = str(m_info[1])
		b.custom_minimum_size = Vector2(64, 26)
		b.add_theme_font_size_override("font_size", 10)
		var midx: int = int(m_info[0])
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_set_map_mode(midx)
		)
		_mode_btns.append(b)
		mode_h.add_child(b)
	_btn_globe = Button.new()
	_btn_globe.text = "GLOBE"
	_btn_globe.icon = _hud_icon("globe")
	_btn_globe.custom_minimum_size = Vector2(60, 26)
	_btn_globe.tooltip_text = "Switch between the flat map and a 3D globe.  [G]"
	ThemeFactory.style_ghost_button(_btn_globe, 10)
	_btn_globe.pressed.connect(_toggle_globe)
	h.add_child(mode_h)
	h.add_child(_btn_globe)
	# The data lenses get a key, hung just under their buttons (Infection reads by itself)
	_lens_legend = _LensLegend.new()
	_lens_legend.follow = mode_h
	_lens_legend.visible = false
	_hud_layer.add_child(_lens_legend)
	_news_peek = _NewsPeek.new()
	_news_peek.anchor_btn = _news_btn
	_hud_layer.add_child(_news_peek)
	_news_btn.mouse_entered.connect(func(): _news_peek.hovering = bool(GameState.settings.get("news_peek", true)))
	_news_btn.mouse_exited.connect(func(): _news_peek.hovering = false)
	_news_btn.pressed.connect(func(): _news_peek.hovering = false)
	_hud_idle_nodes.append(mode_h)
	_hud_idle_nodes.append(_btn_globe)
	h.add_child(ThemeFactory.make_divider(true))

	# Date & Day (wrapped in a clipping container so calendar flips stay inside the top bar)
	_date_clip = Control.new()
	_date_clip.clip_contents = true
	_date_clip.custom_minimum_size = Vector2(204, 36)
	_date_clip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_date_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_date_lbl = Label.new()
	_date_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_date_lbl.offset_right = -6.0
	_date_lbl.text = "MAR 14, 2028"
	_date_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_date_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_date_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_date_lbl.add_theme_font_size_override("font_size", 12)
	_date_clip.add_child(_date_lbl)
	h.add_child(_date_clip)

	# Speed buttons
	var spd_h := HBoxContainer.new()
	spd_h.add_theme_constant_override("separation", 3)
	var spd_labels := ["", "", "", "5×", "10×"]
	var spd_icons := ["pause", "play", "fast", "", ""]
	for i in range(spd_labels.size()):
		var sb := Button.new()
		sb.text = spd_labels[i]
		if spd_icons[i] != "":
			sb.icon = _hud_icon(spd_icons[i])
			sb.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
			sb.expand_icon = false
		sb.tooltip_text = ["Pause  [Space]", "Normal speed  [1]", "Fast  [2]", "Faster  [3]", "Fastest  [4]"][i]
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
	btn_menu.icon = _hud_icon("menu")
	btn_menu.custom_minimum_size = Vector2(64, 28)
	ThemeFactory.style_ghost_button(btn_menu, 12)
	btn_menu.pressed.connect(_toggle_pause_modal)
	h.add_child(btn_menu)
	_btn_menu = btn_menu


func _build_bottom_hud() -> void:
	# One console along the bottom: EVOLVE | the outbreak in numbers | the Cure. A single sheet with sections
	# divided by hairlines, rather than a row of separate boxes.
	var console := PanelContainer.new()
	console.anchor_left = 0.0
	console.anchor_right = 1.0
	console.anchor_top = 1.0
	console.anchor_bottom = 1.0
	console.offset_left = 12
	console.offset_right = -12
	console.offset_top = -110
	console.offset_bottom = -10
	console.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cs := ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 7, 7)
	console.add_theme_stylebox_override("panel", cs)
	ThemeFactory.decorate_panel(console)
	_hud_layer.add_child(console)
	_console = console
	var dock := HBoxContainer.new()
	dock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dock.add_theme_constant_override("separation", 0)
	console.add_child(dock)

	# --- 1. LEFT: RED DISEASE / EVOLVE BLOCK + ABILITY + SWEEP ---
	var left_h := HBoxContainer.new()
	left_h.add_theme_constant_override("separation", 10)
	dock.add_child(left_h)

	_btn_evolve = Button.new()
	_btn_evolve.text = "EVOLVE  [Q]\n14 DNA"
	_btn_evolve.custom_minimum_size = Vector2(186, 86)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_CRIMSON, 17)
	_btn_evolve.icon = load("res://assets/icons/node_dna.png")
	_btn_evolve.expand_icon = true
	_btn_evolve.add_theme_constant_override("icon_max_width", 24)
	_btn_evolve.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_btn_evolve.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	_btn_evolve.pressed.connect(func():
		if not _in_origin_pick: evolution_screen.open(engine)
	)
	left_h.add_child(_btn_evolve)

	# The special ability and Grab All: quiet text actions in their own colours, not more slabs
	var util_v := VBoxContainer.new()
	util_v.add_theme_constant_override("separation", 4)
	util_v.alignment = BoxContainer.ALIGNMENT_CENTER
	_btn_ability = Button.new()
	_btn_ability.text = "ABILITY"
	_btn_ability.custom_minimum_size = Vector2(150, 38)
	_btn_ability.alignment = HORIZONTAL_ALIGNMENT_LEFT
	ThemeFactory.style_ghost_button(_btn_ability, 11)
	var vi: Color = ThemeFactory.COL_VIOLET
	_btn_ability.add_theme_color_override("font_color", vi.lightened(0.15))
	_btn_ability.add_theme_color_override("font_hover_color", vi.lightened(0.35))
	_btn_ability.icon = _dot_icon(vi)
	_btn_ability.pressed.connect(_on_active_ability_pressed)
	util_v.add_child(_btn_ability)

	_btn_collect_all = Button.new()
	_btn_collect_all.text = "GRAB ALL"
	_btn_collect_all.custom_minimum_size = Vector2(150, 38)
	_btn_collect_all.alignment = HORIZONTAL_ALIGNMENT_LEFT
	ThemeFactory.style_ghost_button(_btn_collect_all, 11)
	var am := ThemeFactory.COL_AMBER
	_btn_collect_all.add_theme_color_override("font_color", am)
	_btn_collect_all.add_theme_color_override("font_hover_color", am.lightened(0.25))
	_btn_collect_all.icon = _dot_icon(am)
	_btn_collect_all.visible = false
	_btn_collect_all.pressed.connect(_on_collect_all_pressed)
	util_v.add_child(_btn_collect_all)
	left_h.add_child(util_v)
	dock.add_child(_console_divider())

	# --- 2. CENTER: HUGE CRYSTAL-CLEAR INFECTED / DEAD / HEALTHY CONSOLE! ---
	var center_p := PanelContainer.new()
	center_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center_p.add_theme_stylebox_override("panel", _console_section_style(18, 4))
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
	_scope_title.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	r_top.add_child(_scope_title)

	_scope_sub = Label.new()
	_scope_sub.text = "1 OF %d COUNTRIES" % sim_data.regions.size()
	_scope_sub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scope_sub.clip_text = true
	_scope_sub.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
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
	_lbl_infected_big.text = "1 INFECTED"
	_lbl_infected_big.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_infected_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_infected_big.add_theme_font_size_override("font_size", 24)
	_lbl_infected_big.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	r_nums.add_child(_lbl_infected_big)
	_attach_odometer(_lbl_infected_big)

	_lbl_dead_big = Label.new()
	_lbl_dead_big.text = "0 DEAD"
	_lbl_dead_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_dead_big.add_theme_font_size_override("font_size", 21)
	_lbl_dead_big.size_flags_vertical = Control.SIZE_SHRINK_END
	_lbl_dead_big.add_theme_color_override("font_color", Color(0.72, 0.76, 0.80))
	r_nums.add_child(_lbl_dead_big)
	_attach_odometer(_lbl_dead_big)

	_lbl_healthy_big = Label.new()
	_lbl_healthy_big.text = "HEALTHY: 7.44B"
	_lbl_healthy_big.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_healthy_big.add_theme_font_size_override("font_size", 13)
	_lbl_healthy_big.size_flags_vertical = Control.SIZE_SHRINK_END
	# the least important number gives way first on a narrow screen (large Interface Size)
	_lbl_healthy_big.clip_text = true
	_lbl_healthy_big.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_lbl_healthy_big.size_flags_horizontal = Control.SIZE_SHRINK_END
	_lbl_healthy_big.custom_minimum_size = Vector2(122, 0)
	_lbl_healthy_big.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	r_nums.add_child(_lbl_healthy_big)
	cv.add_child(r_nums)

	# Row 3: Full-width tactile 4-segment population bar (Red Infected | Dark Dead | Blue Cured | Grey Healthy)
	_pop_bar = _HudPopBar.new()
	_pop_bar.custom_minimum_size = Vector2(0, 6)
	cv.add_child(_pop_bar)

	# --- 3. RIGHT: BLUE WORLD / CURE PROGRESS BLOCK ---
	dock.add_child(_console_divider())
	var cure_p := PanelContainer.new()
	cure_p.custom_minimum_size = Vector2(270, 0)
	_cure_section = cure_p
	cure_p.add_theme_stylebox_override("panel", _console_section_style(16, 4))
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
	_lbl_cure_pct.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	cr1.add_child(_lbl_cure_pct)

	_btn_cure_panel = Button.new()
	_btn_cure_panel.text = "WORLD [TAB]"
	ThemeFactory.style_ghost_button(_btn_cure_panel, 11)
	_btn_cure_panel.pressed.connect(func():
		if not _in_origin_pick: stats_overlay.open(engine.state)
	)
	cr1.add_child(_btn_cure_panel)
	rv.add_child(cr1)

	_lbl_cure_sub = Label.new()
	_lbl_cure_sub.text = "Nobody has noticed yet"
	_lbl_cure_sub.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_cure_sub.add_theme_font_size_override("font_size", 11)
	_lbl_cure_sub.add_theme_color_override("font_color", Color(0.70, 0.88, 0.98))
	rv.add_child(_lbl_cure_sub)

	_bar_cure = _CureBar.new()
	_bar_cure.custom_minimum_size = Vector2(0, 6)
	rv.add_child(_bar_cure)
	_hud_idle_nodes.append_array([_scope_sub, _btn_inspect_scope, _btn_world_scope, _lbl_healthy_big, _btn_cure_panel])


## Small white line icons for the top bar (tinted by the button's font colours via the icon colour overrides).
static var _icon_cache: Dictionary = {}


func _hud_icon(kind: String) -> Texture2D:
	if _icon_cache.has(kind):
		return _icon_cache[kind]
	var n: int = 28   # drawn at 2x, shown at 14 px
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var put := func(x: float, y: float, a: float):
		var xi: int = int(x)
		var yi: int = int(y)
		if xi >= 0 and yi >= 0 and xi < n and yi < n:
			var c: Color = img.get_pixel(xi, yi)
			img.set_pixel(xi, yi, Color(1, 1, 1, maxf(c.a, clampf(a, 0.0, 1.0))))
	# signed-distance style shapes, antialiased by coverage
	for y in range(n):
		for x in range(n):
			var px: float = float(x) + 0.5
			var py: float = float(y) + 0.5
			var cov: float = 0.0
			match kind:
				"pause":
					var inb: bool = py > 6.0 and py < 22.0 and ((px > 7.0 and px < 12.0) or (px > 16.0 and px < 21.0))
					cov = 1.0 if inb else 0.0
				"play":
					# triangle (8,6) (8,22) (22,14)
					cov = clampf((22.0 - px) - absf(py - 14.0) * 1.75 + 0.5, 0.0, 1.0) * clampf(px - 7.5, 0.0, 1.0)
				"fast":
					var c1: float = clampf((15.0 - px) - absf(py - 14.0) * 1.15 + 0.5, 0.0, 1.0) * clampf(px - 4.5, 0.0, 1.0)
					var c2: float = clampf((25.0 - px) - absf(py - 14.0) * 1.15 + 0.5, 0.0, 1.0) * clampf(px - 14.5, 0.0, 1.0)
					cov = maxf(c1, c2)
				"globe":
					var r: float = Vector2(px - 14.0, py - 14.0).length()
					var ring: float = clampf(1.6 - absf(r - 10.0), 0.0, 1.0)
					var eq: float = clampf(1.4 - absf(py - 14.0), 0.0, 1.0) * float(r < 10.5)
					var mer: float = clampf(1.4 - absf(sqrt(maxf(0.0, 100.0 - (py - 14.0) * (py - 14.0))) * 0.45 - absf(px - 14.0)), 0.0, 1.0) * float(r < 10.5)
					cov = maxf(ring, maxf(eq, mer))
				"menu":
					var rowd: float = minf(absf(py - 8.0), minf(absf(py - 14.0), absf(py - 20.0)))
					cov = clampf(1.6 - rowd, 0.0, 1.0) * float(px > 5.0 and px < 23.0)
			if cov > 0.0:
				put.call(x, y, cov)
	var tex := ImageTexture.create_from_image(img)
	tex.set_size_override(Vector2i(14, 14))
	_icon_cache[kind] = tex
	return tex


## A section of the bottom console: no box, just room.
func _console_section_style(pad_h: int, pad_v: int) -> StyleBoxEmpty:
	var sb := StyleBoxEmpty.new()
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return sb


## The hairline between the console's sections (a brass double rule in 1919, a slanted cut in 2019).
func _console_divider() -> Control:
	var d := _ConsoleDivider.new()
	d.custom_minimum_size = Vector2(9, 0)
	d.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return d


## A small coloured dot used as a button icon (the ability and Grab All actions).
func _dot_icon(c: Color) -> Texture2D:
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	for y in range(16):
		for x in range(16):
			var d: float = Vector2(x + 0.5 - 8.0, y + 0.5 - 8.0).length()
			img.set_pixel(x, y, Color(c.r, c.g, c.b, clampf(4.2 - d, 0.0, 1.0)))
	return ImageTexture.create_from_image(img)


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
	# Notices chip: sits where the notices appear, only while none is showing; opens the recent ones
	_notice_chip = Button.new()
	_notice_chip.anchor_left = 1.0
	_notice_chip.anchor_right = 1.0
	_notice_chip.offset_top = 58
	_notice_chip.offset_bottom = 82
	_notice_chip.offset_right = -14
	_notice_chip.offset_left = -134
	_notice_chip.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_notice_chip.focus_mode = Control.FOCUS_NONE
	ThemeFactory.style_ghost_button(_notice_chip, 11)
	_notice_chip.tooltip_text = "Recent notices (N)"
	_notice_chip.visible = false
	_notice_chip.modulate.a = 0.72
	_notice_chip.pressed.connect(_toggle_notice_panel)
	_hud_layer.add_child(_notice_chip)
	_notice_panel = PanelContainer.new()
	_notice_panel.anchor_left = 1.0
	_notice_panel.anchor_right = 1.0
	_notice_panel.offset_top = 86
	_notice_panel.offset_right = -14
	_notice_panel.offset_left = -380
	_notice_panel.visible = false
	_notice_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(ThemeFactory.COL_PANEL_SOLID, 0.97), Color(0.76, 0.84, 0.94, 0.20), 1, 2, 12, 10))
	var nscroll := ScrollContainer.new()
	nscroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	nscroll.custom_minimum_size = Vector2(340, 0)
	_notice_list = VBoxContainer.new()
	_notice_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_notice_list.add_theme_constant_override("separation", 8)
	nscroll.add_child(_notice_list)
	_notice_panel.add_child(nscroll)
	_hud_layer.add_child(_notice_panel)


func _toggle_notice_panel() -> void:
	if _notice_panel == null:
		return
	if _notice_panel.visible:
		_notice_panel.visible = false
		AudioManager.play_sfx("ui_close")
		return
	_fill_notice_panel()
	_notice_panel.visible = true
	ThemeFactory.pop_in(_notice_panel, 0.16)
	AudioManager.play_sfx("ui_open")


## The recent notices, newest first: date, title (with how many times it came up) and the last text.
func _fill_notice_panel() -> void:
	for ch in _notice_list.get_children():
		ch.queue_free()
	var head := Label.new()
	head.text = "RECENT NOTICES"
	head.add_theme_font_override("font", ThemeFactory.font_caps())
	head.add_theme_font_size_override("font_size", 11)
	head.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_notice_list.add_child(head)
	for i in range(_toast_hist.size() - 1, -1, -1):
		var e: Dictionary = _toast_hist[i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 9)
		var bar := ColorRect.new()
		bar.color = e["accent"]
		bar.custom_minimum_size = Vector2(3, 0)
		row.add_child(bar)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 1)
		var t := Label.new()
		var cnt: int = int(e["count"])
		t.text = "%s   %s%s" % [str(e["date"]), str(e["title"]), ("  ×%d" % cnt) if cnt > 1 else ""]
		t.add_theme_font_override("font", ThemeFactory.font_caps())
		t.add_theme_font_size_override("font_size", 11)
		t.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
		t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		t.custom_minimum_size = Vector2(300, 0)
		v.add_child(t)
		var b := Label.new()
		b.text = str(e["body"])
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(300, 0)
		b.add_theme_font_size_override("font_size", 12)
		b.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.82))
		v.add_child(b)
		row.add_child(v)
		_notice_list.add_child(row)
	# tall enough for the list, up to about half the screen
	var sc := _notice_list.get_parent() as ScrollContainer
	sc.custom_minimum_size.y = clampf(30.0 + 52.0 * float(_toast_hist.size()), 80.0, get_viewport_rect().size.y * 0.5)


func _build_tutorial_coach() -> void:
	_tutorial_panel = PanelContainer.new()
	_tutorial_panel.anchor_left = 0.0
	_tutorial_panel.anchor_right = 0.0
	_tutorial_panel.anchor_top = 0.0
	_tutorial_panel.anchor_bottom = 0.0
	_tutorial_panel.offset_left = 14
	_tutorial_panel.offset_top = 58
	_tutorial_panel.offset_right = 400
	_tutorial_panel.offset_bottom = 60   # grows to fit its content
	_tutorial_panel.add_theme_stylebox_override("panel", ThemeFactory.make_accent_card_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_CRIMSON, 14, 10))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var h := HBoxContainer.new()
	_tutorial_title = Label.new()
	_tutorial_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tutorial_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_tutorial_title.add_theme_font_size_override("font_size", 16)
	_tutorial_title.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	h.add_child(_tutorial_title)
	var skip_b := Button.new()
	skip_b.text = "HIDE"
	ThemeFactory.style_ghost_button(skip_b, 10)
	skip_b.pressed.connect(func():
		_tutorial_hidden = true
		_tutorial_panel.visible = false
	)
	h.add_child(skip_b)
	v.add_child(h)
	_tutorial_body = Label.new()
	_tutorial_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tutorial_body.add_theme_font_size_override("font_size", 13)
	v.add_child(_tutorial_body)
	# four progress pips: done, current (pulses via the card pop), still to come
	var pips := HBoxContainer.new()
	pips.add_theme_constant_override("separation", 5)
	for _k in range(4):
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(26, 3)
		pips.add_child(pip)
		_tutorial_pips.append(pip)
	v.add_child(pips)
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
	# Fixed width: a long country name wraps or shrinks instead of pushing the panel off the right edge
	_origin_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_origin_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 18, 16))
	ThemeFactory.decorate_panel(_origin_panel)
	add_child(_origin_panel)
	_origin_panel.resized.connect(func(): _fit_origin_panel.call_deferred())

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_origin_panel.add_child(v)
	_origin_vbox = v

	# Era line above the title, in the era's colour
	var era_l := Label.new()
	era_l.text = EraStyle.get_s("label", "MODERN DAY")
	era_l.add_theme_font_override("font", ThemeFactory.font_caps())
	era_l.add_theme_font_size_override("font_size", 11)
	era_l.add_theme_color_override("font_color", EraStyle.accent())
	v.add_child(era_l)
	var hdr := Label.new()
	hdr.text = "WHERE DOES IT START?"
	hdr.add_theme_font_override("font", ThemeFactory.font_display_bold())
	hdr.add_theme_font_size_override("font_size", 24)
	hdr.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	v.add_child(hdr)

	var sub := Label.new()
	sub.text = "Click a country on the map, or pick one from the list. " + EraStyle.get_s("origin_hint", "")
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_font_size_override("font_size", 12)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(sub)
	_origin_sub = sub

	# Selected Country Tactical Dossier Well
	var prev_well := PanelContainer.new()
	prev_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(12, 10))
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 3)
	# The chosen country's night-lights portrait, crossfading as the pick changes
	_origin_portrait = TextureRect.new()
	_origin_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_origin_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_origin_portrait.custom_minimum_size = Vector2(0, 120)
	_origin_portrait.clip_contents = true
	if EraStyle.is_1919():
		var sp := ShaderMaterial.new()
		sp.shader = load("res://assets/shaders/sepia_photo.gdshader")
		_origin_portrait.material = sp
	pv.add_child(_origin_portrait)
	# Continent as a small kicker, then the name, which wraps (Central African Republic, Dominican Republic)
	_origin_kicker = Label.new()
	_origin_kicker.add_theme_font_override("font", ThemeFactory.font_caps())
	_origin_kicker.add_theme_font_size_override("font_size", 10)
	_origin_kicker.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT_MUTED, 0.9))
	pv.add_child(_origin_kicker)
	_origin_title = Label.new()
	_origin_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_origin_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_origin_title.add_theme_font_size_override("font_size", 20)
	_origin_title.add_theme_constant_override("line_spacing", -3)
	_origin_title.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	pv.add_child(_origin_title)
	_origin_preview = Label.new()
	_origin_preview.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_origin_preview.add_theme_font_override("font", ThemeFactory.font_body())
	_origin_preview.add_theme_font_size_override("font_size", 13)
	_origin_preview.add_theme_color_override("font_color", Color(0.80, 0.78, 0.74))
	pv.add_child(_origin_preview)
	prev_well.add_child(pv)
	v.add_child(prev_well)

	_btn_launch_origin = Button.new()
	_btn_launch_origin.text = "INFECT PATIENT ZERO"
	_btn_launch_origin.custom_minimum_size = Vector2(0, 44)
	_btn_launch_origin.clip_text = true
	_btn_launch_origin.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	ThemeFactory.style_accent_button(_btn_launch_origin, ThemeFactory.COL_CRIMSON, 17)
	_btn_launch_origin.pressed.connect(func():
		AudioManager.play_sfx("evolve_purchase")
		_launch_campaign_with_origin(_selected_origin_id)
	)
	v.add_child(_btn_launch_origin)

	# Quick-Pick Classic Starting Hubs
	_origin_qp_hdr = ThemeFactory.make_section_header("POPULAR STARTS", ThemeFactory.COL_AMBER)
	v.add_child(_origin_qp_hdr)
	var qp := HFlowContainer.new()
	_origin_qp = qp
	qp.add_theme_constant_override("h_separation", 5)
	qp.add_theme_constant_override("v_separation", 5)
	# Popular starts per era: 1919 has the Western Front, the troopship ports and the great empires
	var quick: Array = [["egy", "Egypt"], ["chn", "China"], ["ind", "India"], ["gbr", "UK"], ["bra", "Brazil"], ["grl", "Greenland"], ["mdg", "Madagascar"]]
	if EraStyle.is_1919():
		quick = [["fra", ""], ["gbr", ""], ["usa", ""], ["ind", ""], ["rus", ""], ["egy", ""], ["grl", ""]]
	for q_item in quick:
		if not sim_data.region_by_id.has(q_item[0]): continue
		var qb := Button.new()
		qb.text = str(q_item[1]) if str(q_item[1]) != "" else str(sim_data.region_by_id[q_item[0]]["name"])
		ThemeFactory.style_ghost_button(qb, 11)
		for stn in ["normal", "hover", "pressed"]:
			var qsb := qb.get_theme_stylebox(stn) as StyleBoxFlat
			if qsb != null:
				qsb.content_margin_left = 10
				qsb.content_margin_right = 10
				qsb.content_margin_top = 4
				qsb.content_margin_bottom = 4
		var qrid: String = str(q_item[0])
		qb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_origin_region(qrid)
		)
		qp.add_child(qb)
	v.add_child(qp)

	# Search + Continent Filter Pills
	_origin_search = LineEdit.new()
	_origin_search.placeholder_text = "Search countries"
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
	btn_back.text = "← BACK TO SETUP"
	btn_back.custom_minimum_size = Vector2(0, 34)
	ThemeFactory.style_ghost_button(btn_back, 12)
	btn_back.pressed.connect(func(): GameState.goto_scene("res://src/scenes/CampaignSetup.tscn"))
	v.add_child(btn_back)
	_origin_panel.visible = false


## Keeps the whole picker on screen in short windows and at large Interface Sizes: the country list keeps at
## least five rows, and the panel sheds its extras in order (help line, smaller picture, no picture, popular
## starts) until it fits.
func _fit_origin_panel() -> void:
	if _origin_panel == null or _origin_vbox == null or not _origin_panel.is_inside_tree():
		return
	var sb: StyleBox = _origin_panel.get_theme_stylebox("panel")
	var avail: float = _origin_panel.size.y - (sb.get_minimum_size().y if sb != null else 0.0)
	if avail <= 10.0:
		return
	const LIST_MIN: float = 150.0
	# Start from the full layout, then shed until the list has its room
	_origin_sub.visible = true
	_origin_qp_hdr.visible = true
	_origin_qp.visible = true
	_origin_portrait.custom_minimum_size.y = 120.0
	_origin_portrait.visible = _origin_portrait_ok
	var k: int = 0
	while _origin_needed_height() + LIST_MIN > avail and k < 4:
		match k:
			0: _origin_sub.visible = false
			1: _origin_portrait.custom_minimum_size.y = 64.0
			2: _origin_portrait.visible = false
			3:
				_origin_qp_hdr.visible = false
				_origin_qp.visible = false
		k += 1


func _origin_needed_height() -> float:
	var sep: float = float(_origin_vbox.get_theme_constant("separation"))
	var total: float = 0.0
	var n: int = 0
	for ch in _origin_vbox.get_children():
		var c: Control = ch as Control
		if c == null or not c.visible:
			continue
		n += 1
		if c is PanelContainer and c.size_flags_vertical == Control.SIZE_EXPAND_FILL:
			continue # the list itself
		total += c.get_combined_minimum_size().y
	return total + sep * float(maxi(0, n - 1))


func _refresh_origin_filter_btns() -> void:
	for k in _origin_filter_btns.keys():
		var b: Button = _origin_filter_btns[k]
		ThemeFactory.style_choice(b, k == _origin_filter, ThemeFactory.COL_BONE, 10)


func _select_origin_region(rid: String) -> void:
	_selected_origin_id = rid
	map_view.selected_region_id = rid
	map_view.focus_region(rid, 2.3)
	map_view.refresh_gpu_state()
	_update_origin_preview()
	_populate_origin_list()


func _build_pause_modal() -> void:
	_pause_modal = Control.new()
	_pause_modal.add_to_group("kb_nav_root")
	_pause_modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.visible = false
	add_child(_pause_modal)

	# the paused world stays visible behind the card, frosted
	var dim := ThemeFactory.make_frosted_backdrop(Color(0.42, 0.06, 0.09, 0.08), 0.55)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_pause_modal.add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_modal.add_child(ctr)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(420, 0)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 24, 22))
	ThemeFactory.decorate_panel(card)
	ctr.add_child(card)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	card.add_child(v)

	var kicker := Label.new()
	kicker.text = "SIMULATION SUSPENDED"
	kicker.add_theme_font_override("font", ThemeFactory.font_mono())
	kicker.add_theme_font_size_override("font_size", 10)
	kicker.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	v.add_child(kicker)

	var title := Label.new()
	title.text = "PAUSED"
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 28)
	v.add_child(title)
	_pause_sub = Label.new()
	_pause_sub.add_theme_font_override("font", ThemeFactory.font_caps())
	_pause_sub.add_theme_font_size_override("font_size", 11)
	_pause_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(_pause_sub)
	# Where things stand, in three figures
	var figs := HBoxContainer.new()
	figs.add_theme_constant_override("separation", 12)
	for f in [["inf", "INFECTED", ThemeFactory.COL_CRIMSON_HOT], ["dead", "DEAD", Color(0.76, 0.80, 0.84)], ["cure", "CURE", ThemeFactory.COL_CYAN]]:
		var fp := PanelContainer.new()
		fp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		fp.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(2, 8))
		var fv := VBoxContainer.new()
		fv.add_theme_constant_override("separation", ThemeFactory.fig_gap())
		var fh := Label.new()
		fh.text = str(f[1])
		fh.add_theme_font_override("font", ThemeFactory.font_caps())
		fh.add_theme_font_size_override("font_size", 10)
		fh.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		fv.add_child(fh)
		var fl := Label.new()
		fl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		fl.add_theme_font_size_override("font_size", 22)
		fl.add_theme_color_override("font_color", f[2])
		fv.add_child(fl)
		fp.add_child(fv)
		figs.add_child(fp)
		_pause_figs[f[0]] = fl
	v.add_child(figs)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 4)
	v.add_child(gap)

	var b_res := Button.new()
	b_res.text = "RESUME"
	b_res.custom_minimum_size = Vector2(0, 42)
	ThemeFactory.style_accent_button(b_res, ThemeFactory.COL_CRIMSON, 16)
	b_res.pressed.connect(_toggle_pause_modal)
	v.add_child(b_res)

	var b_save := Button.new()
	b_save.text = "SAVE"
	b_save.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_save, 14)
	b_save.pressed.connect(func():
		_save_autosave()
		_push_toast("SAVED", EraStyle.get_s("saved_line", "Your campaign is saved."), ThemeFactory.COL_EMERALD)
		_toggle_pause_modal()
	)
	v.add_child(b_save)

	var b_opt := Button.new()
	b_opt.text = "OPTIONS"
	b_opt.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_opt, 14)
	b_opt.pressed.connect(func(): _options_modal.open("display"))
	v.add_child(b_opt)

	v.add_child(ThemeFactory.make_divider(false))

	var b_menu := Button.new()
	b_menu.text = "SAVE AND QUIT TO MENU"
	b_menu.custom_minimum_size = Vector2(0, 38)
	ThemeFactory.style_ghost_button(b_menu, 13)
	b_menu.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	b_menu.pressed.connect(func():
		_save_autosave()
		GameState.goto_scene("res://src/scenes/MainMenu.tscn")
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
		l_nm.text = nm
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
		if is_isl:
			var l_isl := Label.new()
			l_isl.text = "ISLAND"
			l_isl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			l_isl.custom_minimum_size = Vector2(56, 0)
			l_isl.add_theme_font_override("font", ThemeFactory.font_caps())
			l_isl.add_theme_font_size_override("font_size", 10)
			l_isl.add_theme_color_override("font_color", ThemeFactory.COL_CYAN.darkened(0.25))
			row_h.add_child(l_isl)
		row_h.add_child(l_pop)
		var n_land_o: int = (r_def["land_links"] as Array).size()
		var routes_o: int = n_land_o + (3 if bool(r_def["has_air_hub"]) else 0) + (2 if bool(r_def["has_sea_hub"]) else 0)
		var ease_o: int = 3 if routes_o >= 7 else (2 if routes_o >= 4 else 1)
		var pips := _EasePips.new()
		pips.level = ease_o
		pips.custom_minimum_size = Vector2(26, 0)
		pips.tooltip_text = ["", "Isolated: a hard start", "Some routes out: a fair start", "Well connected: an easy start"][ease_o]
		row_h.add_child(pips)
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
	if bool(r_def["has_air_hub"]): hubs.append(EraStyle.get_s("hub_air", "airport"))
	if bool(r_def["has_sea_hub"]): hubs.append(EraStyle.get_s("hub_sea", "seaport"))
	var n_land: int = (r_def["land_links"] as Array).size()
	if n_land > 0:
		# islands' "land" links are tunnels and short crossings (Channel Tunnel, La Perouse Strait)
		if bool(r_def["is_island"]):
			hubs.append("%d short crossing%s" % [n_land, "" if n_land == 1 else "s"])
		else:
			hubs.append("%d %s%s" % [n_land, EraStyle.get_s("land_word", "land border"), "" if n_land == 1 else "s"])
	var routes: int = n_land + (3 if bool(r_def["has_air_hub"]) else 0) + (2 if bool(r_def["has_sea_hub"]) else 0)
	var verdict: String = "Well connected: an easy start." if routes >= 7 else ("Some routes out: a fair start." if routes >= 4 else "Isolated: a slow, hard start.")
	var infra_p: int = int(round(float(r_def["infrastructure"]) * 100.0))
	# Wealth tiers in the era's words (1919 healthcare is scaled down, so its cut-offs are lower)
	var tiers: Array = EraStyle.get_a("tiers", ["Wealthy", "Balanced", "Developing"])
	var cuts: Array = EraStyle.get_a("tier_cut", [72, 42])
	var tier_s: String = str(tiers[0]) if infra_p >= int(cuts[0]) else (str(tiers[1]) if infra_p >= int(cuts[1]) else str(tiers[2]))
	_origin_title.text = str(r_def["name"]).to_upper()
	_origin_kicker.text = str(r_def["continent"]).to_upper()
	var port_p: String = sim_data.portrait_path(str(r_def["id"]))
	if _origin_portrait != null:
		_origin_portrait_ok = ResourceLoader.exists(port_p)
		_origin_portrait.visible = _origin_portrait_ok and _origin_portrait.custom_minimum_size.y > 0.0
		if _origin_portrait_ok:
			_origin_portrait.texture = load(port_p)
			if not bool(GameState.settings.get("reduced_motion", false)):
				_origin_portrait.modulate.a = 0.0
				_origin_portrait.create_tween().tween_property(_origin_portrait, "modulate:a", 1.0, 0.25)
	_origin_preview.text = "%s people  ·  %s  ·  %s\nWays out: %s\n%s" % [
		FormatUtil.format_pop(float(r_def["synthetic_pop"])),
		FormatUtil.climate_label(str(r_def["climate"])),
		tier_s,
		", ".join(hubs) if not hubs.is_empty() else "none",
		verdict,
	]
	_btn_launch_origin.text = "START IN %s" % str(r_def["name"]).to_upper()
	# Long names step the button's type down so the whole name fits on one line
	var bf: Font = _btn_launch_origin.get_theme_font("font")
	var bw: float = (_btn_launch_origin.size.x if _btn_launch_origin.size.x > 40.0 else 350.0) - 28.0
	var fs: int = 17
	while fs > 12 and bf != null and bf.get_string_size(_btn_launch_origin.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > bw:
		fs -= 1
	_btn_launch_origin.add_theme_font_size_override("font_size", fs)
	_fit_origin_panel.call_deferred()


func _launch_campaign_with_origin(region_id: String) -> void:
	var cfg: Dictionary = GameState.pending_campaign_config.duplicate(true)
	cfg["starting_region_id"] = region_id
	engine.start_new_campaign(cfg)
	GameState.career["campaigns_started"] = int(GameState.career.get("campaigns_started", 0)) + 1
	GameState.save_profile()
	_display_mp = float(engine.state.mp)
	_enter_live_campaign()
	map_view.focus_region(region_id, 2.2)


## The bottom console on narrow screens (small windows, large Interface Size): the side blocks narrow, the
## HEALTHY figure and the ability's DNA price drop out, and the World button shortens, so the counters and the
## Cure never run off the right edge.
func _fit_console() -> void:
	if _btn_evolve == null:
		return
	var narrow: bool = _console_w < 1440.0
	_btn_evolve.custom_minimum_size.x = 158.0 if narrow else 186.0
	_btn_evolve.add_theme_font_size_override("font_size", 15 if narrow else 17)
	_btn_ability.custom_minimum_size.x = 124.0 if narrow else 150.0
	_btn_collect_all.custom_minimum_size.x = 124.0 if narrow else 150.0
	if _cure_section != null:
		_cure_section.custom_minimum_size.x = 214.0 if narrow else 270.0
	_btn_cure_panel.text = "TAB" if narrow else "WORLD [TAB]"
	_lbl_healthy_big.visible = not narrow
	_set_counter_size(_lbl_infected_big, 21 if narrow else 24)
	_set_counter_size(_lbl_dead_big, 18 if narrow else 21)
	if engine != null and engine.state != null and not _in_origin_pick:
		_refresh_hud()


## Tells the map which strips of the screen the HUD covers, so it can pan every country into the clear part
## (the picker panel during the origin pick; the top bar, the bottom console and the country panel in play).
func _update_map_insets() -> void:
	if map_view == null:
		return
	var mv_x: float = map_view.global_position.x
	var mv_w: float = map_view.size.x
	var ins := Vector4.ZERO
	if _in_origin_pick and _origin_panel != null and _origin_panel.visible:
		ins.z = maxf(0.0, mv_x + mv_w - _origin_panel.global_position.x) + 8.0
	elif _hud_layer != null and _hud_layer.visible and not _photo_mode:
		if _top_bar != null and _top_bar.visible:
			ins.y = _top_bar.global_position.y + _top_bar.size.y - map_view.global_position.y
		if _console != null and _console.visible:
			ins.w = map_view.global_position.y + map_view.size.y - _console.global_position.y
		if country_inspector != null and country_inspector.visible:
			ins.z = maxf(0.0, mv_x + mv_w - country_inspector.global_position.x) + 8.0
	if not ins.is_equal_approx(map_view.view_insets):
		map_view.view_insets = ins


func _fit_top_bar() -> void:
	if _top_bar == null or _top_bar_box == null:
		return
	var vw: float = _console_w if _console_w > 0.0 else get_viewport_rect().size.x
	var compact: bool = vw < 1180.0
	var tight: bool = vw < 1040.0
	_top_bar_box.add_theme_constant_override("separation", 6 if tight else (8 if compact else 12))
	var sb: StyleBoxFlat = _top_bar.get_theme_stylebox("panel") as StyleBoxFlat
	if sb != null:
		var pad: int = 8 if tight else (12 if compact else 16)
		sb.content_margin_left = pad
		sb.content_margin_right = pad
	for b in _mode_btns:
		b.custom_minimum_size.x = 52.0 if tight else (58.0 if compact else 64.0)
	if _btn_globe != null:
		_btn_globe.custom_minimum_size.x = 50.0 if tight else (54.0 if compact else 60.0)
	for sb_btn in _speed_btns:
		sb_btn.custom_minimum_size.x = 28.0 if tight else (32.0 if compact else 36.0)
	if _date_clip != null:
		_date_clip.custom_minimum_size.x = 112.0 if tight else (156.0 if compact else 204.0)
	if _btn_menu != null:
		_btn_menu.custom_minimum_size.x = 54.0 if tight else 64.0


func _enter_live_campaign() -> void:
	_in_origin_pick = false
	_origin_panel.visible = false
	_hud_layer.visible = true
	map_view.origin_selection_mode = false
	map_view.bind_state(engine.state)
	var ui_st: Dictionary = GameState.pending_loaded_ui_state
	GameState.pending_loaded_ui_state = {}
	var saved_rid: String = str(ui_st.get("selected_region_id", ""))
	map_view.selected_region_id = saved_rid if (saved_rid != "" and engine.state.regions.has(saved_rid)) else ""
	map_view.refresh_gpu_state()
	_set_map_mode(int(ui_st.get("map_mode", 0)))
	_set_speed(1)
	if map_view.selected_region_id != "":
		country_inspector.show_region(map_view.selected_region_id, engine.state)
	_refresh_hud()
	if engine.state.is_tutorial:
		_tutorial_hidden = bool(ui_st.get("tutorial_hidden", false))
		_tutorial_start_mp = int(ui_st.get("tutorial_start_mp", engine.state.total_mp_earned))
		_tutorial_step = int(ui_st.get("tutorial_step", 1))
		if not _tutorial_hidden and _tutorial_step >= 1 and _tutorial_step <= 4:
			_show_tutorial_step()
		else:
			_tutorial_panel.visible = false


func _process(delta: float) -> void:
	if _news_peek != null and engine != null:
		_news_peek.tick(delta, engine.state, _in_origin_pick or _photo_mode or (evolution_screen != null and evolution_screen.visible) or (stats_overlay != null and stats_overlay.visible))
	_tick_hud_numbers(delta)
	_update_hud_idle(delta)
	if map_view != null and country_inspector != null:
		map_view.tooltip_avoid_right = (country_inspector.size.x + 28.0) if country_inspector.visible else 0.0
		if _in_origin_pick and _origin_panel != null and _origin_panel.visible:
			map_view.label_clip_right = _origin_panel.size.x + 18.0
		else:
			map_view.label_clip_right = (country_inspector.size.x + 14.0) if country_inspector.visible else 0.0
		# The country panel never runs down over the bottom HUD (large Interface Size, short windows)
		var max_bottom: float = get_viewport_rect().size.y - 126.0
		country_inspector.offset_bottom = clampf(max_bottom, 300.0, 640.0)
		if country_inspector.visible:
			country_inspector.fit_height(max_bottom - country_inspector.offset_top)
		# Notices step left of the country panel while it is open, so they never sit on top of it
		var want_r: float = -14.0 - ((country_inspector.size.x + 14.0) if country_inspector.visible else 0.0)
		if absf(_toast_box.offset_right - want_r) > 0.5:
			_toast_box.offset_right = lerpf(_toast_box.offset_right, want_r, clampf(delta * 12.0, 0.0, 1.0))
			_toast_box.offset_left = _toast_box.offset_right - 366.0
		if _notice_chip != null:
			_notice_chip.offset_right = _toast_box.offset_right
			_notice_chip.offset_left = _toast_box.offset_right - 120.0
			_notice_panel.offset_right = _toast_box.offset_right
			_notice_panel.offset_left = _toast_box.offset_right - 366.0
			var showing: bool = is_instance_valid(_toast_card) and not _toast_card.is_queued_for_deletion()
			var want_chip: bool = not _toast_hist.is_empty() and not showing and not _photo_mode
			if _notice_chip.visible != want_chip:
				_notice_chip.visible = want_chip
			if want_chip:
				var chip_s: String = "NOTICES  %d" % _toast_hist.size()
				if _notice_chip.text != chip_s:
					_notice_chip.text = chip_s
			if showing and _notice_panel.visible:
				_notice_panel.offset_top = 58.0 + _toast_card.size.y + 8.0
			elif _notice_panel.visible:
				_notice_panel.offset_top = 86.0
	_update_map_insets()
	var vw: float = get_viewport_rect().size.x
	if absf(vw - _console_w) > 0.5:
		_console_w = vw
		_fit_console()
		_fit_top_bar()
	if _tension_vignette != null:
		var show_vig: bool = not _in_origin_pick and not _photo_mode and not evolution_screen.visible and not stats_overlay.visible and bool(GameState.settings.get("screen_vignette", true))
		if _tension_vignette.visible != show_vig:
			_tension_vignette.visible = show_vig
	if _in_origin_pick or engine == null: return
	_update_event_tapes()
	if map_view != null and _tutorial_panel != null:
		map_view.tooltip_avoid_rect = Rect2(_tutorial_panel.global_position - map_view.global_position, _tutorial_panel.size) if _tutorial_panel.visible else Rect2()
	if absf(_display_mp - float(engine.state.mp)) > 0.05:
		_display_mp = lerpf(_display_mp, float(engine.state.mp), clampf(delta * 12.0, 0.0, 1.0))
		if absf(_display_mp - float(engine.state.mp)) < 0.25: _display_mp = float(engine.state.mp)
		_update_evolve_btn_label()

	var mults: Array = sim_data.balance.get("speed_multipliers", [0.0, 1.0, 2.2, 4.5, 9.0])
	var spd: float = float(mults[clampi(speed_index, 0, mults.size() - 1)])
	var halted: bool = evolution_screen.visible or stats_overlay.visible or _pause_modal.visible or _options_modal.visible or is_instance_valid(_era_intro) or engine.state.status != "ongoing"
	# Planes, ships and Cure flights move on game time: frozen while paused, faster at 2x, 5x, 10x
	map_view.world_speed = 0.0 if halted else spd
	if halted:
		return
	if spd <= 0.0: return
	_auto_collect_tick(delta, spd)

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
	map_view.tick_frac = clampf(_tick_accum, 0.0, 1.0)

	if stepped:
		map_view.refresh_gpu_state()
		_refresh_hud()
		if country_inspector.visible and engine.state.get_day() != _insp_day:
			_insp_day = engine.state.get_day()
			country_inspector.refresh(engine.state)
		_check_death_tapes()
		_check_history_tapes()
		if engine.state.get_day() >= _last_autosave_day + 35:
			_last_autosave_day = engine.state.get_day()
			_save_autosave()
		_advance_tutorial_check()


var _horde_sfx_ms: int = -100000


func _handle_sim_events(events: Array) -> void:
	for ev in events:
		var etype: String = str(ev.get("type", ""))
		match etype:
			"arrival":
				_last_arrival_id = str(ev["to_id"])
				var euv_arr: Array = ev.get("entry_uv", [])
				var euv: Vector2 = Vector2(float(euv_arr[0]), float(euv_arr[1])) if euv_arr.size() >= 2 else Vector2(-1.0, -1.0)
				map_view.trigger_arrival_fx(str(ev["to_id"]), str(ev["mode"]), str(ev.get("from_id", "")), euv)
				if bool(ev.get("first_time", false)): AudioManager.play_sfx("arrival_ping")
				# the dead arrive with a sound of their own (one at a time: a busy endgame lands dozens)
				if str(ev["mode"]) == "horde" and Time.get_ticks_msec() - _horde_sfx_ms > 5000:
					_horde_sfx_ms = Time.get_ticks_msec()
					AudioManager.play_sfx("ghost_ship" if bool(ev.get("by_sea", false)) else "horde_moan", 0.06)
			"mutated":
				AudioManager.play_sfx("mutation_shift")
				_push_toast("MUTATION", "%s mutated and gained %s." % [engine.state.strain_name, str(ev["name"])], ThemeFactory.COL_VIOLET)
				if bool(GameState.settings.get("auto_pause_mutations", false)): _set_speed(0)
			"news":
				var entry_n: Dictionary = ev.get("entry", {})
				var title_n: String = str(entry_n.get("title", ""))
				var rid_n: String = str(entry_n.get("region_id", ""))
				if title_n == "SPREAD ALERT": AudioManager.play_voice("first_international")
				elif title_n == "GLOBAL ANARCHY": AudioManager.play_voice("global_anarchy")
				_event_tape_for_news(title_n, rid_n)
				if title_n == "NAMED BY THE PRESS":
					_push_toast(EraStyle.title(title_n), EraStyle.voice(str(entry_n.get("text", ""))), ThemeFactory.COL_AMBER)
				# Cinematic moments for the turning points
				if title_n in ["SPREAD ALERT", "NATION COLLAPSED", "NATIONS COLLAPSING", "GLOBAL ANARCHY", "NO SAFE HARBOURS"]:
					_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
				elif title_n == "LOCKDOWN":
					_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				if title_n in ["NATION COLLAPSED", "NATIONS COLLAPSING"]:
					AudioManager.play_sfx("nation_fallen", 0.03)
				if title_n == "NATION COLLAPSED" and rid_n != "" and sim_data.region_by_id.has(rid_n) and int(sim_data.region_by_id[rid_n]["label_tier"]) == 1:
					map_view.play_cinematic(rid_n, "%s HAS FALLEN" % str(sim_data.region_by_id[rid_n]["name"]).to_upper(), "Its government, hospitals and labs have stopped working", ThemeFactory.COL_CRIMSON)
				elif title_n == "NO SAFE HARBOURS" and _last_arrival_id != "":
					map_view.play_cinematic(_last_arrival_id, "EVERY COUNTRY INFECTED", "%s has reached the last nation on Earth" % engine.state.strain_name, ThemeFactory.COL_CRIMSON)
			"combo_unlocked":
				AudioManager.play_sfx("evolve_purchase")
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				_push_toast("SYMPTOM COMBO", "%s  ·  %s" % [str(ev["name"]), str(ev["desc"])], ThemeFactory.COL_AMBER)
			"research_rollback":
				if map_view != null:
					map_view.trigger_cure_disrupt_fx()
				if _bar_cure != null:
					_bar_cure.trigger_disrupt()
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
			"ability_used":
				var aid: String = str(ev.get("id", ""))
				_update_fly_targets()
				if map_view != null:
					map_view.trigger_ability_fx(aid)
				var ab_col: Color = ThemeFactory.COL_AMBER
				if aid == "stabilize_drift" or aid == "puppet_hosts":
					ab_col = ThemeFactory.COL_VIOLET
				elif aid == "dormancy":
					ab_col = Color(0.48, 0.78, 1.0)
				elif aid == "spore_volley":
					ab_col = ThemeFactory.COL_EMERALD
				_trigger_breaking_flash(ab_col)
				if aid == "stabilize_drift" and not engine.state.research_deployed and engine.state.research_progress > 0.0:
					if map_view != null:
						map_view.trigger_cure_disrupt_fx()
					if _bar_cure != null:
						_bar_cure.trigger_disrupt()
			"world_event":
				# Reported cleanly in top news ticker without cluttering the map with popups!
				pass
			"discovered":
				var hot_id: String = _most_infected_region()
				if hot_id != "":
					map_view.play_cinematic(hot_id, "%s IDENTIFIED" % engine.state.strain_name.to_upper(), EraStyle.get_s("discover_cine", "Doctors in %s have named the disease. The world is watching.") % sim_data.news_name(hot_id), ThemeFactory.COL_AMBER)
				AudioManager.play_sfx("alert_alarm")
				AudioManager.play_voice("discovered")
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				_event_tapes.trigger("ev_discovered", "Disease named" if EraStyle.is_1919() else "New disease identified")
				_push_toast("DISEASE DISCOVERED", EraStyle.get_s("discover_toast", "Scientists have identified %s.") % engine.state.strain_name, ThemeFactory.COL_CRIMSON_HOT)
				if bool(GameState.settings.get("auto_pause_alerts", false)): _set_speed(0)
			"research_started":
				AudioManager.play_voice("research_started")
				_trigger_breaking_flash(ThemeFactory.COL_CYAN)
				_event_tapes.trigger("ev_research", "The hunt for a serum" if EraStyle.is_1919() else "The race for a Cure")
				# Top news ticker announces Cure mobilization cleanly; avoid double popup right after Discovery
			"research_milestone":
				var pct: int = int(ev.get("percent", 0))
				if pct == 50 or pct == 90:
					AudioManager.play_sfx("alert_alarm")
					_trigger_breaking_flash(ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON_HOT)
					var c_body: String = EraStyle.get_s("cure_half_toast", "The Cure is half finished.") if pct == 50 else EraStyle.get_s("cure_late_toast", "The Cure is %d%% done. Time is running out.") % pct
					_push_toast(EraStyle.get_s("cure_toast_title", "CURE %d%%") % pct, c_body, ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON_HOT)
				if pct == 50: AudioManager.play_voice("cure_50")
				elif pct == 90: AudioManager.play_voice("cure_90")
				elif pct == 100: AudioManager.play_voice("cure_released")
				if pct == 100:
					AudioManager.play_music("endgame_crisis")
					_trigger_breaking_flash(ThemeFactory.COL_CYAN)
					var lab_id_fx: String = _top_lab_region()
					if map_view != null:
						map_view.trigger_cure_release_fx(lab_id_fx)
				if pct == 100: _event_tapes.trigger("ev_cure", "The serum is ready" if EraStyle.is_1919() else "The Cure is out")
				if pct == 50: _event_tapes.trigger("ev_cure_half", "The serum is half made" if EraStyle.is_1919() else "The Cure is half done")
				if pct == 100:
					var lab_id: String = _top_lab_region()
					if lab_id != "":
						map_view.play_cinematic(lab_id, "THE SERUM IS READY" if EraStyle.is_1919() else "THE CURE IS OUT", "Doses are leaving labs in %s for every country" % sim_data.news_name(lab_id), ThemeFactory.COL_CYAN)
			"milestone_reward":
				AudioManager.play_sfx("collect_mp")
			"campaign_ended":
				if not _campaign_ended_handled:
					_campaign_ended_handled = true
					_on_campaign_ended()


## News headlines that have a found tape (EventTapeFeed plays each once a campaign).
func _event_tape_for_news(title_n: String, rid_n: String) -> void:
	var old: bool = EraStyle.is_1919()
	var place: String = sim_data.news_name(rid_n) if rid_n != "" and sim_data.region_by_id.has(rid_n) else ""
	match title_n:
		"SPREAD ALERT":
			_event_tapes.trigger("ev_spread", ("First case abroad  ·  " + place) if place != "" else "First case abroad")
		"LOCKDOWN":
			_event_tapes.trigger("ev_lockdown", ((place + " in quarantine") if old else (place + " shuts its borders")) if place != "" else "Borders closing")
		"ANARCHY", "GLOBAL ANARCHY":
			_event_tapes.trigger("ev_anarchy", ("Order breaks down  ·  " + place) if (place != "" and title_n == "ANARCHY") else "Order breaks down")
		"NATION COLLAPSED", "NATIONS COLLAPSING":
			_event_tapes.trigger("ev_collapse", (place + " has fallen") if place != "" else "Nations are falling")
		"WORLD MOBILISED":
			_event_tapes.trigger("ev_hospitals", "The sick fill the halls" if old else "Hospitals overwhelmed")
		"NO SAFE HARBOURS":
			_event_tapes.trigger("ev_all_infected", "Every nation has cases" if old else "Every country infected")


## The dead pile up: overflowing hospitals at 1% of the world dead, mass graves at a tenth.
func _check_death_tapes() -> void:
	var st: SimState = engine.state
	var frac: float = st.global_collapsed / maxf(1.0, st.total_pop)
	if frac <= _dead_frac_seen:
		return
	if frac > 0.0 and _dead_frac_seen <= 0.0:
		_event_tapes.trigger("ev_first_death", "The first death")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.01 and _dead_frac_seen < 0.01:
		_event_tapes.trigger("ev_hospitals", "The sick fill the halls" if EraStyle.is_1919() else "Hospitals overwhelmed")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.10 and _dead_frac_seen < 0.10:
		_event_tapes.trigger("ev_graves", "A tenth of mankind is dead" if EraStyle.is_1919() else "A tenth of the world is dead")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.50 and _dead_frac_seen < 0.50:
		_event_tapes.trigger("ev_half_dead", "Half of mankind is dead" if EraStyle.is_1919() else "Half the world is dead")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	_dead_frac_seen = frac


func _trigger_breaking_flash(col: Color) -> void:
	if _breaking_fx != null and not _in_origin_pick and not _photo_mode:
		_breaking_fx.trigger(col)


## Real events of the era on their dates (the treaty at Versailles, the Suez Canal blocked, the World Cup): the
## headline goes up in the news ticker and the event's tape plays. Checked once a game day; dates already behind
## the calendar when a campaign starts (or more than a few days behind when a save resumes) never play.
func _check_history_tapes() -> void:
	var st: SimState = engine.state
	var day: int = st.get_day()
	if day == _history_day:
		return
	_history_day = day
	if not _history_loaded:
		_history_loaded = true
		var path: String = "res://data/events/history_tapes.json"
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		if typeof(parsed) == TYPE_DICTIONARY:
			var tapes: Dictionary = (parsed as Dictionary).get("tapes", {})
			for id in tapes.keys():
				var e: Dictionary = tapes[id]
				var p: PackedStringArray = str(e.get("date", "")).split("-")
				if p.size() == 3:
					_history.append({"id": str(id), "year": int(p[0]), "month": int(p[1]), "day": int(p[2]),
						"dn": EventTapeFeed.day_number(int(p[0]), int(p[1]), int(p[2])),
						"title": str(e.get("title", "NEWS")), "text": str(e.get("text", "")), "headline": str(e.get("headline", ""))})
	if _history.is_empty():
		return
	var bal: Dictionary = sim_data.balance
	var sy: int = st.start_year if st.start_year > 0 else int(bal.get("start_year", 2028))
	var start_dn: int = EventTapeFeed.day_number(sy, int(bal.get("start_month", 3)), int(bal.get("start_day", 14)))
	var cur: int = start_dn + day
	var shift_y: int = maxi(0, sy - 2026) if st.era_id == "modern" else 0
	for h in _history:
		var hy: int = int(h.get("year", 0))
		if st.era_id == "e1919" and hy >= 1930:
			continue
		elif st.era_id == "e2019" and (hy < 2019 or hy >= 2026):
			continue
		elif st.era_id == "modern" and hy < 2026:
			continue
		var dn: int = int(h["dn"]) if shift_y == 0 else EventTapeFeed.day_number(hy + shift_y, int(h["month"]), int(h["day"]))
		if dn <= start_dn or dn > cur or cur - dn > 3:
			continue
		var seen: Dictionary = st.flavor.get("history_seen", {})
		if seen.has(h["id"]):
			continue
		seen[h["id"]] = day
		st.flavor["history_seen"] = seen
		# the ticker carries it until the next story (UI only: the sim's own news log is untouched)
		_news_tag.text = EraStyle.title(str(h["title"]))
		_news_tag.add_theme_color_override("font_color", Color(0.78, 0.75, 0.70))
		_news_text.set_headline(EraStyle.voice(str(h["text"])))
		_news_btn.tooltip_text = "%s: %s
(click for the world overview)" % [EraStyle.title(str(h["title"])), EraStyle.voice(str(h["text"]))]
		_history_hold_ms = Time.get_ticks_msec() + HISTORY_HOLD_MS
		_event_tapes.trigger(str(h["id"]), str(h["headline"]))


## Keeps the event tape out of the way: off while an overlay covers the map, under the tutorial panel if it shows.
func _update_event_tapes() -> void:
	if _event_tapes == null:
		return
	if _event_tapes.st != engine.state:
		_event_tapes.st = engine.state
		_dead_frac_seen = engine.state.global_collapsed / maxf(1.0, engine.state.total_pop)   # a resumed game doesn't replay past thresholds
	_event_tapes.blocked = evolution_screen.visible or stats_overlay.visible or _pause_modal.visible or _options_modal.visible \
		or is_instance_valid(_era_intro) or engine.state.status != "ongoing" or _photo_mode or not _hud_layer.visible
	var y: float = (_top_bar.global_position.y + _top_bar.size.y + 10.0) if _top_bar != null else 58.0
	if _tutorial_panel != null and _tutorial_panel.visible:
		y = maxf(y, _tutorial_panel.global_position.y + _tutorial_panel.size.y + 10.0)
	_event_tapes.top_y = y


func _top_lab_region() -> String:
	var best: String = ""
	var best_v: float = -1.0
	for rid in engine.state.regions.keys():
		var v: float = float(engine.state.regions[rid].get("research_output", 0.0))
		if v > best_v:
			best_v = v
			best = str(rid)
	return best


func _most_infected_region() -> String:
	var best: String = ""
	var best_v: float = 0.0
	for rid in engine.state.regions.keys():
		var v: float = float(engine.state.regions[rid]["active"])
		if v > best_v:
			best_v = v
			best = str(rid)
	return best


func _on_cinematic_changed(active: bool) -> void:
	if _photo_mode:
		return
	# Step the HUD back while the camera tells the story
	var tw := create_tween()
	tw.tween_property(_hud_layer, "modulate:a", 0.18 if active else 1.0, 0.45)


func _on_campaign_ended() -> void:
	GameState.last_completed_state = engine.state
	GameState.record_campaign_result(engine.state)
	if FileAccess.file_exists(GameState.AUTOSAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(GameState.AUTOSAVE_PATH))
	AudioManager.play_sfx("victory_stinger" if engine.state.status == "victory" else "defeat_stinger", 0.0)
	match engine.state.status:
		"victory": AudioManager.play_voice("victory")
		"defeat_countermeasure": AudioManager.play_voice("defeat_cure")
		_: AudioManager.play_voice("defeat_burnout")
	GameState.goto_scene("res://src/scenes/CampaignResultScreen.tscn")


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
	_spawn_collect_fx(engine.last_events)
	_refresh_hud()
	_advance_tutorial_check()


## Options > Auto-Collect Tokens: each token is picked up for the full amount a beat after it shows up (it never
## vanishes the instant it spawns, so the player still sees where it was). No score cost.
var _auto_seen: Dictionary = {}   # collectible id -> seconds on screen

func _auto_collect_tick(delta: float, spd: float) -> void:
	if not bool(GameState.settings.get("auto_collect", false)) or _in_origin_pick:
		if not _auto_seen.is_empty():
			_auto_seen.clear()
		return
	var st: SimState = engine.state
	if st.collectibles.is_empty():
		_auto_seen.clear()
		return
	var wait: float = 0.7 / maxf(1.0, spd * 0.5)
	var live: Dictionary = {}
	var ready: Array[int] = []
	for c in st.collectibles:
		var cid: int = int(c["id"])
		var t: float = float(_auto_seen.get(cid, 0.0)) + delta
		live[cid] = t
		if t >= wait:
			ready.append(cid)
	_auto_seen = live
	if ready.is_empty():
		return
	var fx: Array = []
	for cid in ready:
		if not engine.collect_bubble(cid).is_empty():
			fx.append_array(engine.last_events)
		_auto_seen.erase(cid)
	if not fx.is_empty():
		_spawn_collect_fx(fx)
		_refresh_hud()
		_advance_tutorial_check()


func _on_collect_all_pressed() -> void:
	var res: Dictionary = engine.collect_all_bubbles()
	if int(res.get("count", 0)) > 0:
		_spawn_collect_fx(engine.last_events)
		_refresh_hud()
		_advance_tutorial_check()


func _update_fly_targets() -> void:
	if _btn_evolve != null and is_instance_valid(_btn_evolve):
		var r: Rect2 = _btn_evolve.get_global_rect()
		map_view.fly_target_dna = r.get_center() - map_view.get_global_rect().position
	if _bar_cure != null and is_instance_valid(_bar_cure):
		var r2: Rect2 = _bar_cure.get_global_rect()
		map_view.fly_target_cure = r2.get_center() - map_view.get_global_rect().position


func _spawn_collect_fx(events: Array) -> void:
	_update_fly_targets()
	var any_cure: bool = false
	var any_dna: bool = false
	var any_disrupt: bool = false
	for ev in events:
		var et: String = str(ev.get("type", ""))
		if et == "collected_group":
			if float(ev.get("disrupted", 0.0)) > 0.0:
				any_disrupt = true
			continue
		if et != "collected":
			continue
		var is_cure: bool = str(ev["kind"]) == "disruptor"
		any_cure = any_cure or is_cure
		any_dna = any_dna or not is_cure
		var txt: String = "+%d" % int(ev["mp"])
		if float(ev.get("disrupted", 0.0)) > 0.0:
			txt += "  CURE −"
			any_disrupt = true
		map_view.spawn_float_text(Vector2(float(ev["uv_x"]), float(ev["uv_y"])), txt, ThemeFactory.COL_CYAN if is_cure else ThemeFactory.COL_AMBER, int(ev["mp"]), is_cure)
	if any_dna: AudioManager.play_sfx("pop_dna", 0.08)
	if any_cure: AudioManager.play_sfx("pop_cure", 0.05)
	if any_disrupt:
		if map_view != null:
			map_view.trigger_cure_disrupt_fx()
		if _bar_cure != null:
			_bar_cure.trigger_disrupt()


var _tick_last_ms: int = 0

## Each mote that reaches the counter ticks a little higher and nudges the button.
func _on_token_arrived(is_cure: bool, index: int) -> void:
	var now: int = Time.get_ticks_msec()
	if now - _tick_last_ms > 45:
		_tick_last_ms = now
		AudioManager.play_sfx_pitched("dna_tick", 1.0 + 0.06 * float(index) + (-0.15 if is_cure else 0.0))
	var target: Control = _bar_cure if is_cure else _btn_evolve
	if target == null or bool(GameState.settings.get("reduced_motion", false)):
		return
	target.pivot_offset = target.size * 0.5
	var tw := create_tween()
	tw.tween_property(target, "scale", Vector2.ONE * 1.05, 0.05)
	tw.tween_property(target, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	target.modulate = Color(1.25, 1.18, 1.05) if not is_cure else Color(1.05, 1.2, 1.3)
	tw.parallel().tween_property(target, "modulate", Color.WHITE, 0.25)


func _on_active_ability_pressed() -> void:
	if engine.use_active_ability():
		AudioManager.play_sfx("ability_" + engine.state.archetype_id, 0.02)
		if engine.state.archetype_id == "revenant":
			_uprising_flash()
		_handle_sim_events(engine.last_events)
		map_view.refresh_gpu_state()
		_refresh_hud()


## Revenant's Uprising: a sickly green surge closes in from the screen edges and ebbs away.
func _uprising_flash() -> void:
	if bool(GameState.settings.get("reduced_motion", false)):
		return
	var r := ColorRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform float k = 1.0;
void fragment() {
	vec2 d = UV - 0.5;
	float v = smoothstep(0.18, 0.75, length(d * vec2(1.25, 1.0)));
	float n = fract(sin(dot(floor(UV * vec2(160.0, 90.0)), vec2(12.9898, 78.233))) * 43758.5453);
	COLOR = vec4(0.40, 0.78, 0.16, v * k * (0.55 + 0.25 * n));
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	r.material = mat
	_hud_layer.add_child(r)
	_hud_layer.move_child(r, 0)
	var tw := create_tween()
	tw.tween_method(func(v: float): mat.set_shader_parameter("k", v), 0.0, 1.0, 0.18)
	tw.tween_method(func(v: float): mat.set_shader_parameter("k", v), 1.0, 0.0, 1.4).set_ease(Tween.EASE_IN)
	tw.tween_callback(r.queue_free)


## Options > Gameplay > Pause When Window Loses Focus
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and bool(GameState.settings.get("pause_unfocused", false)):
		if not _in_origin_pick and speed_index > 0 and not _speed_btns.is_empty():
			_set_speed(0)


func _set_speed(idx: int) -> void:
	speed_index = clampi(idx, 0, _speed_btns.size() - 1)
	for i in range(_speed_btns.size()):
		ThemeFactory.style_choice(_speed_btns[i], i == speed_index, ThemeFactory.COL_BONE if i == 0 else ThemeFactory.COL_CRIMSON, 11)


func _toggle_globe() -> void:
	AudioManager.play_sfx("ui_open" if not globe_view.active else "ui_close")
	globe_view.set_active(not globe_view.active)
	ThemeFactory.style_ghost_button(_btn_globe, 10)
	if globe_view.active:
		# lit like the active map lens: dark tab, bone underline, bright label
		var on := ThemeFactory.make_button_style(Color(0.16, 0.16, 0.17, 1.0), Color(0.925, 0.900, 0.855, 0.6), 0, 1)
		on.border_width_bottom = 3
		on.border_color = ThemeFactory.COL_BONE
		for st_name in ["normal", "hover", "pressed", "focus"]:
			_btn_globe.add_theme_stylebox_override(st_name, on)
		_btn_globe.add_theme_color_override("font_color", Color.WHITE)


func _set_map_mode(midx: int) -> void:
	map_view.set_map_mode(midx)
	if _lens_legend != null:
		_lens_legend.set_mode(midx)
	var order: Array[int] = [0, 3, 1, 2] # button position -> map mode
	for i in range(_mode_btns.size()):
		var m: int = order[i] if i < order.size() else i
		var mc: Color = ThemeFactory.COL_CRIMSON if m == 0 else (ThemeFactory.COL_CYAN if m == 2 else ThemeFactory.COL_AMBER)
		# the lens is a segment of one control, lit in its own colour (infection red, spread amber, cure cyan)
		ThemeFactory.style_choice(_mode_btns[i], m == midx, mc, 10)


## The big HUD numbers tick once per game day, like Plague Inc: they hold all day and jump to the new
## figures when the date turns over (a quick flash marks the jump). Changing country shows it at once.
var _hud_scope: String = "~"
var _hud_day: int = -1
var _insp_day: int = -1
var _hud_t: Vector3 = Vector3.ZERO   # infected, dead, healthy/cured targets
var _hud_d: Vector3 = Vector3.ZERO   # displayed
var _hud_pop: float = 1.0
var _hud_walk: float = 0.0   # Revenant: the walking dead in scope; once they outnumber the sick they lead the console
var _hud_cured: bool = false

func _set_hud_targets(scope: String, inf: float, dead: float, third: float, pop: float, cured: bool) -> void:
	var new_scope: bool = scope != _hud_scope
	var rose: Vector2 = Vector2(inf - _hud_t.x, dead - _hud_t.y)
	_hud_t = Vector3(inf, dead, third)
	_hud_pop = pop
	_hud_cured = cured
	_hud_scope = scope
	_hud_d = _hud_t
	_apply_hud_numbers()
	if not new_scope and not bool(GameState.settings.get("reduced_motion", false)):
		if rose.x >= 0.5:
			_flash_hud_label(_lbl_infected_big, Color(1.35, 1.12, 1.08))
		if rose.y >= 0.5:
			_flash_hud_label(_lbl_dead_big, Color(1.3, 1.25, 1.25))


## The big counters roll like an odometer when the day ticks over: the Label keeps the layout (its own text is
## drawn transparent) and an _Odometer child draws the digits, sliding each changed one up into place.
func _attach_odometer(lbl: Label) -> void:
	var od := _Odometer.new()
	od.name = "Odometer"
	od.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	od.mouse_filter = Control.MOUSE_FILTER_IGNORE
	od.font = lbl.get_theme_font("font")
	od.font_size = lbl.get_theme_font_size("font_size")
	od.color = lbl.get_theme_color("font_color")
	lbl.add_theme_color_override("font_color", Color(0, 0, 0, 0))
	lbl.add_child(od)


## Resizes a rolling counter: the label (which sets the layout) and the odometer that draws it must agree, or the
## odometer draws past the label and its last letters are clipped.
func _set_counter_size(lbl: Label, px: int) -> void:
	lbl.add_theme_font_size_override("font_size", px)
	var od := lbl.get_node_or_null("Odometer") as _Odometer
	if od != null and od.font_size != px:
		od.font_size = px
		od.fit()
		od.queue_redraw()


func _set_rolling(lbl: Label, txt: String) -> void:
	lbl.text = txt
	var od := lbl.get_node_or_null("Odometer") as _Odometer
	if od != null:
		od.roll_to(txt)


func _flash_hud_label(lbl: Label, c: Color) -> void:
	if lbl == null:
		return
	lbl.modulate = c
	create_tween().tween_property(lbl, "modulate", Color.WHITE, 0.32).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _tick_hud_numbers(delta: float) -> void:
	if _hud_d.is_equal_approx(_hud_t):
		return
	var k: float = clampf(delta * 7.0, 0.0, 1.0)
	for i in range(3):
		var a: float = log(1.0 + _hud_d[i])
		var b: float = log(1.0 + _hud_t[i])
		var v: float = exp(lerpf(a, b, k)) - 1.0
		if absf(v - _hud_t[i]) < maxf(0.5, _hud_t[i] * 0.0005):
			v = _hud_t[i]
		_hud_d[i] = v
	_apply_hud_numbers()


func _apply_hud_numbers() -> void:
	if _lbl_infected_big == null:
		return
	var walk_lead: bool = _hud_walk >= 1.0 and _hud_walk > _hud_t.x
	if walk_lead:
		_set_rolling(_lbl_infected_big, "%s WALKING DEAD  ·  %s" % [FormatUtil.format_exact_short(roundf(_hud_walk)), FormatUtil.format_pct(_hud_walk / maxf(1.0, _hud_pop))])
	else:
		_set_rolling(_lbl_infected_big, "%s INFECTED  ·  %s" % [FormatUtil.format_exact_short(roundf(_hud_d.x)), FormatUtil.format_pct(_hud_t.x / maxf(1.0, _hud_pop))])
	var od := _lbl_infected_big.get_node_or_null("Odometer") as _Odometer
	if od != null:
		var want: Color = Color(0.62, 0.86, 0.30) if walk_lead else ThemeFactory.COL_CRIMSON_HOT
		if not od.color.is_equal_approx(want):
			od.color = want
			od.queue_redraw()
	_set_rolling(_lbl_dead_big, "%s DEAD" % FormatUtil.format_exact_short(roundf(_hud_d.y)))
	_lbl_healthy_big.text = "%s %s" % [FormatUtil.format_exact_short(roundf(_hud_d.z)), "CURED" if _hud_cured else "HEALTHY"]


## Secondary HUD chrome (map-mode tabs, sub-lines, small buttons) fades back when the mouse has been away
## from the top and bottom bars for a few seconds, so the map and the big numbers carry the screen.
func _update_hud_idle(delta: float) -> void:
	if _hud_idle_nodes.is_empty():
		return
	var vp: Vector2 = get_viewport().get_visible_rect().size
	var mp: Vector2 = get_viewport().get_mouse_position()
	var near: bool = mp.y < 72.0 or mp.y > vp.y - 132.0
	_hud_idle_t = 0.0 if near else _hud_idle_t + delta
	var target: float = 0.38 if (_hud_idle_t > 4.0 and not _in_origin_pick) else 1.0
	var rate: float = 7.0 if target > 0.5 else 1.1
	for n in _hud_idle_nodes:
		if is_instance_valid(n):
			(n as CanvasItem).modulate.a = move_toward((n as CanvasItem).modulate.a, target, delta * rate)


func _refresh_hud() -> void:
	if engine == null: return
	var st: SimState = engine.state

	if not st.event_log.is_empty():
		var last_ev: Dictionary = st.event_log.back()
		var nkey: String = "%d|%s" % [int(last_ev.get("tick", 0)), str(last_ev.get("text", ""))]
		# a real event of the era stays on the ticker a few seconds before routine filler replaces it
		var held: bool = Time.get_ticks_msec() < _history_hold_ms and str(last_ev.get("kind", "")) in ["ambient", "world_event", "economy", "advert", "letter", "world"]
		if nkey != _news_key and not held:
			_news_key = nkey
			_news_tag.text = EraStyle.title(str(last_ev.get("title", "NEWS")))
			_news_text.set_headline(EraStyle.voice(str(last_ev.get("text", ""))))
			_news_btn.tooltip_text = "%s: %s\n(click for the world overview)" % [EraStyle.title(str(last_ev.get("title", "NEWS"))), EraStyle.voice(str(last_ev.get("text", "")))]
			# Tag colour follows the kind of story; the new headline fades up
			_news_tag.add_theme_color_override("font_color", NewsStyle.kind_color(str(last_ev.get("kind", ""))) if str(last_ev.get("kind", "")) != "alert" else ThemeFactory.COL_CRIMSON_HOT)
			if not bool(GameState.settings.get("reduced_motion", false)):
				_news_tag.modulate.a = 0.0
				create_tween().tween_property(_news_tag, "modulate:a", 1.0, 0.18)
	var doy: int = (72 + st.get_day()) % 365
	var season_s: String = "WINTER" if (doy <= 59 or doy >= 335) else ("SPRING" if doy <= 151 else ("SUMMER" if doy <= 243 else "AUTUMN"))
	var vw_d: float = _console_w if _console_w > 0.0 else get_viewport_rect().size.x
	var date_s: String = st.get_date_string(sim_data.balance) if vw_d < 1040.0 else ("%s  ·  %s" % [st.get_date_string(sim_data.balance), season_s])
	var month_s: String = date_s.left(3)
	if _date_month != "" and month_s != _date_month and _date_lbl.text != "":
		_flip_calendar(_date_lbl.text)
	_date_month = month_s
	_date_lbl.text = date_s

	# --- UPDATE BOTTOM-CENTER HUGE INFECTED / DEAD / HEALTHY CONSOLE (day turn + noticeable sub-day surges) ---
	var rid: String = map_view.selected_region_id
	var scope_now: String = rid if (rid != "" and st.regions.has(rid)) else ""
	var day_changed: bool = st.get_day() != _hud_day
	var hud_due: bool = day_changed or scope_now != _hud_scope
	if day_changed:
		_hud_day = st.get_day()
		map_view.take_day_snapshot()
	if rid != "" and st.regions.has(rid):
		var r_def: Dictionary = sim_data.region_by_id[rid]
		var rs: Dictionary = st.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var inf: float = float(rs["active"])
		# Revenant: the walking dead are counted with the dead (and named on the sub-line)
		var walking: float = float(rs.get("risen", 0.0))
		var dead: float = float(rs["collapsed"]) + walking
		var rec: float = float(rs["recovered"])
		var hlth: float = float(rs["unexposed"])

		_scope_title.text = str(r_def["name"]).to_upper()
		var closed: Array[String] = []
		if bool(r_def["has_air_hub"]) and not bool(rs["air_open"]): closed.append("airports")
		if bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"]): closed.append("ports")
		if not (r_def["land_links"] as Array).is_empty() and not bool(rs["land_open"]): closed.append("borders")
		var shut_s: String = ("%s closed" % ", ".join(closed)) if not closed.is_empty() else "open to travel"
		_scope_sub.text = "%s  ·  %s" % [FormatUtil.climate_label(str(r_def["climate"])).to_upper(), shut_s.to_upper()]
		_hud_walk = walking
		if walking >= 1.0:
			_scope_sub.text += ("  ·  %s INFECTED" % FormatUtil.format_exact_short(inf)) if walking > inf else ("  ·  %s WALKING DEAD" % FormatUtil.format_exact_short(walking))
		_btn_world_scope.visible = true

		var cured_mode: bool = rec > 1000.0 and st.research_deployed
		var sub_moved: bool = absf(inf - _hud_t.x) >= maxf(50.0, _hud_t.x * 0.005) or absf(dead - _hud_t.y) >= maxf(50.0, _hud_t.y * 0.005)
		if hud_due or sub_moved:
			_set_hud_targets(rid, inf, dead, rec if cured_mode else hlth + (0.0 if st.research_deployed else rec), pop, cured_mode)
			_pop_bar.set_ratios(inf / pop, dead / pop, (rec / pop) if st.research_deployed else 0.0)
	else:
		var tot: float = maxf(1.0, st.total_pop)
		_scope_title.text = "WORLD"
		var g_ratio: float = st.global_gdp / maxf(1.0, st.global_gdp_base) if st.global_gdp_base > 0.0 else 1.0
		var eco_s: String = ("  ·  ECONOMY %s" % FormatUtil.format_change(g_ratio)) if g_ratio < 0.995 else ""
		_scope_sub.text = "%d OF %d COUNTRIES  ·  %s%s" % [st.regions_reached, sim_data.regions.size(), FormatUtil.stage_label(st.global_stage), eco_s]
		_hud_walk = st.global_risen
		if st.global_risen >= 1.0:
			_scope_sub.text += ("  ·  %s INFECTED" % FormatUtil.format_exact_short(st.global_active)) if st.global_risen > st.global_active else ("  ·  %s WALKING DEAD" % FormatUtil.format_exact_short(st.global_risen))
		var dead_w: float = st.global_collapsed + st.global_risen
		_btn_world_scope.visible = false

		var cured_w: bool = st.global_recovered > 50000.0 and st.research_deployed
		var sub_moved_w: bool = absf(st.global_active - _hud_t.x) >= maxf(50.0, _hud_t.x * 0.005) or absf(dead_w - _hud_t.y) >= maxf(50.0, _hud_t.y * 0.005)
		if hud_due or sub_moved_w:
			_set_hud_targets("", st.global_active, dead_w, st.global_recovered if cured_w else st.global_unexposed + (0.0 if st.research_deployed else st.global_recovered), tot, cured_w)
			_pop_bar.set_ratios(st.global_active / tot, dead_w / tot, (st.global_recovered / tot) if st.research_deployed else 0.0)

	# Reactive screen-edge endgame tension vignette (Cure danger > 70%, mass mortality > 45%)
	if _tension_vignette != null:
		var c_lvl: float = 1.0 if st.research_deployed else smoothstep(70.0, 100.0, st.research_progress)
		var d_lvl: float = smoothstep(0.45, 0.92, st.global_collapsed / maxf(1.0, st.total_pop))
		_tension_vignette.set_levels(c_lvl, d_lvl)

	# --- UPDATE BOTTOM-RIGHT BLUE CURE PANEL ---
	var disp_cure: int = 100 if st.research_deployed else int(floor(st.research_progress))
	_lbl_cure_pct.text = "CURE %d%%" % disp_cure
	_bar_cure.value = st.research_progress
	if st.research_deployed:
		_lbl_cure_sub.text = "Released. Curing the world."
		_lbl_cure_pct.add_theme_color_override("font_color", Color(0.55, 0.92, 1.0))
	elif st.research_mobilized:
		if st.cure_eta_days > 0.0 and st.cure_eta_days < 2000.0:
			_lbl_cure_sub.text = "Ready in ~%d days" % int(ceil(st.cure_eta_days))
		else:
			_lbl_cure_sub.text = "Research has stalled"
		_lbl_cure_pct.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	elif st.research_discovered:
		_lbl_cure_sub.text = "Noticed. Labs are starting up."
	else:
		var diff_d: Dictionary = sim_data.get_difficulty(st.difficulty_id)
		var aw_max: float = float(diff_d.get("detection_salience_threshold", 10.0)) * 10.0 * float(st.stats.get("detection_mult", 1.0)) * float(sim_data.era.get("detection_mult", 1.0))
		var aw_pct: float = clampf(st.awareness / maxf(1.0, aw_max) * 100.0, 0.0, 100.0)
		_lbl_cure_sub.text = ("Unnoticed  ·  suspicion %d%%" % int(aw_pct)) if aw_pct >= 1.0 else "Nobody has noticed yet"

	_update_evolve_btn_label()

	var arch: Dictionary = sim_data.archetype_by_id[st.archetype_id]
	var ab_chk: Dictionary = engine.can_use_active_ability()
	var ab_ok: bool = bool(ab_chk["ok"])
	var buff_frac: float = 0.0
	var buff_col: Color = ThemeFactory.COL_AMBER
	var buff_txt: String = ""
	if st.resonance_surge_ticks > 0:
		buff_frac = clampf(float(st.resonance_surge_ticks) / 150.0, 0.0, 1.0)
		buff_col = ThemeFactory.COL_AMBER
		buff_txt = "SURGE ACTIVE  ·  %dD" % int(ceil(float(st.resonance_surge_ticks) / 6.0))
	elif st.puppet_ticks > 0:
		buff_frac = clampf(float(st.puppet_ticks) / 120.0, 0.0, 1.0)
		buff_col = Color(0.92, 0.36, 0.88)
		buff_txt = "PUPPETS ACTIVE  ·  %dD" % int(ceil(float(st.puppet_ticks) / 6.0))
	elif st.dormancy_ticks > 0:
		buff_frac = clampf(float(st.dormancy_ticks) / 180.0, 0.0, 1.0)
		buff_col = Color(0.48, 0.78, 1.0)
		buff_txt = "DORMANCY  ·  %dD" % int(ceil(float(st.dormancy_ticks) / 6.0))
	_btn_ability.disabled = not ab_ok
	if buff_frac > 0.0:
		_btn_ability.text = buff_txt
		_btn_ability.add_theme_color_override("font_disabled_color", buff_col.lightened(0.28))
	else:
		_btn_ability.text = "%s  ·  %d DNA" % [str(arch["active_ability_name"]).to_upper(), int(ab_chk["cost"])] if ab_ok else ("%s" % str(ab_chk["reason"]).to_upper())
		_btn_ability.remove_theme_color_override("font_disabled_color")
	if _console_w > 0.0 and _console_w < 1440.0 and ab_ok:
		_btn_ability.text = "%s  ·  %d" % [str(arch["active_ability_name"]).to_upper(), int(ab_chk["cost"])]
	if _ability_rim == null and _btn_ability != null:
		_ability_rim = _PulseRim.new()
		_ability_rim.tint = ThemeFactory.COL_VIOLET.lightened(0.25)
		_ability_rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_btn_ability.add_child(_ability_rim)
	if _ability_rim != null:
		_ability_rim.active = ab_ok
	if _ability_timer_bar == null and _btn_ability != null:
		_ability_timer_bar = _AbilityTimerBar.new()
		_ability_timer_bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_btn_ability.add_child(_ability_timer_bar)
	if _ability_timer_bar != null:
		_ability_timer_bar.set_buff(buff_frac, buff_col)

	var c_cnt: int = st.collectibles.size()
	_btn_collect_all.visible = ((c_cnt >= 2) or (c_cnt >= 1 and speed_index >= 3)) and not bool(GameState.settings.get("auto_collect", false))
	if _btn_collect_all.visible:
		_btn_collect_all.text = ("GRAB ALL %d" if _console_w > 0.0 and _console_w < 1440.0 else "GRAB ALL %d  ·  HALF DNA") % c_cnt
		_btn_collect_all.tooltip_text = "Collect every token at once for half the DNA. Sweep the pointer over them one by one for the full amount."


func _update_evolve_btn_label() -> void:
	var avail_count: int = 0
	for n in sim_data.upgrade_nodes:
		if bool(engine.can_evolve(str(n["id"]))["ok"]): avail_count += 1
	var rdy: String = "  ·  %d READY" % avail_count if avail_count > 0 else ""
	_btn_evolve.text = "EVOLVE  [Q]\n%d DNA%s" % [int(round(_display_mp)), rdy]
	if _evolve_rim == null:
		_evolve_rim = _PulseRim.new()
		_evolve_rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_btn_evolve.add_child(_evolve_rim)
	_evolve_rim.active = avail_count > 0


func _push_toast(title_s: String, body_s: String, accent: Color) -> void:
	# Each era has its own notice: a telegram slip (1919), a cable-news card with the SNN bug (2019),
	# a phone push notification (modern day)
	var style: String = EraStyle.get_s("toast_style", "cable")
	title_s = EraStyle.title(title_s)
	var body_shown: String = EraStyle.telegram(body_s) if style == "telegram" else body_s
	if title_s != "SAVED":
		var date_s: String = engine.state.get_date_string(sim_data.balance) if engine != null else ""
		if not _toast_hist.is_empty() and str(_toast_hist[-1]["title"]) == title_s and is_instance_valid(_toast_card) and _toast_title == title_s:
			_toast_hist[-1]["count"] = int(_toast_hist[-1]["count"]) + 1
			_toast_hist[-1]["body"] = body_shown
			_toast_hist[-1]["date"] = date_s
		else:
			_toast_hist.append({"title": title_s, "body": body_shown, "accent": accent, "date": date_s, "count": 1})
			if _toast_hist.size() > NOTICE_HIST_MAX:
				_toast_hist.pop_front()
		if _notice_panel != null and _notice_panel.visible:
			_fill_notice_panel()
	# The same notice again while it is still up (a run of combos, cure milestones in a row): count it on the card
	# that is showing instead of replacing it
	if is_instance_valid(_toast_card) and not _toast_card.is_queued_for_deletion() and _toast_title == title_s and title_s != "SAVED":
		_toast_count += 1
		if _toast_title_lbl != null:
			_toast_title_lbl.text = (("TELEGRAM  ·  " + title_s) if style == "telegram" else title_s) + "  ×%d" % _toast_count
		if _toast_body_lbl != null:
			_toast_body_lbl.text = body_shown
		if _toast_tw != null and _toast_tw.is_valid():
			_toast_tw.kill()
		_toast_card.modulate.a = 1.0
		_toast_tw = _toast_card.create_tween()
		_toast_tw.tween_interval(2.8)
		_toast_tw.tween_property(_toast_card, "modulate:a", 0.0, 0.35)
		_toast_tw.tween_callback(_toast_card.queue_free)
		if not bool(GameState.settings.get("reduced_motion", false)):
			_toast_card.pivot_offset = _toast_card.size * 0.5
			var bump := _toast_card.create_tween()
			bump.tween_property(_toast_card, "scale", Vector2.ONE * 1.025, 0.06)
			bump.tween_property(_toast_card, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		return
	# Keep HUD clean and unobtrusive: max 1 sleek notification banner at a time!
	for old in _toast_box.get_children():
		old.queue_free()
	_toast_count = 1
	_toast_title = title_s
	# Each era's notice has its own sound: a telegraph sounder, a news whoosh, a phone ping
	var ns: String = EraStyle.get_s("notice_sound", "")
	if ns != "" and title_s != "SAVED":
		AudioManager.play_sfx(ns, 0.02)
	var ink: Color = ThemeFactory.COL_TEXT
	if style == "telegram":
		body_s = EraStyle.telegram(body_s)
		ink = Color(0.20, 0.15, 0.10)
		accent = Color(0.42, 0.29, 0.15)
	var card := PanelContainer.new()
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if style == "telegram":
		var sbt := StyleBoxFlat.new()
		sbt.bg_color = Color(0.89, 0.85, 0.73, 0.98)
		sbt.border_color = Color(0.35, 0.25, 0.14, 0.9)
		sbt.set_border_width_all(1)
		sbt.shadow_color = Color(0, 0, 0, 0.45)
		sbt.shadow_size = 6
		card.add_theme_stylebox_override("panel", sbt)
	elif style == "push":
		var sbp := StyleBoxFlat.new()
		sbp.bg_color = Color(ThemeFactory.COL_PANEL_SOLID, 0.97)
		sbp.border_color = Color(0.76, 0.84, 0.94, 0.20)
		sbp.set_border_width_all(1)
		sbp.set_corner_radius_all(2)
		sbp.shadow_color = Color(0, 0, 0, 0.5)
		sbp.shadow_size = 10
		sbp.shadow_offset = Vector2(0, 3)
		card.add_theme_stylebox_override("panel", sbp)
	else:
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_theme_constant_override("separation", 0)
	var stripe := ColorRect.new()
	stripe.color = accent
	stripe.custom_minimum_size = Vector2(3, 0)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stripe.visible = style != "telegraph"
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
	if style == "push":
		# App line: a small icon, the app and "now"
		var app := HBoxContainer.new()
		app.mouse_filter = Control.MOUSE_FILTER_IGNORE
		app.add_theme_constant_override("separation", 6)
		var ic := Panel.new()
		ic.custom_minimum_size = Vector2(14, 14)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ics := StyleBoxFlat.new()
		ics.bg_color = ThemeFactory.COL_CRIMSON
		ics.set_corner_radius_all(4)
		ic.add_theme_stylebox_override("panel", ics)
		app.add_child(ic)
		var al := Label.new()
		al.text = "SNN  ·  now"
		al.add_theme_font_size_override("font_size", 10)
		al.add_theme_color_override("font_color", Color(0.75, 0.74, 0.72, 0.8))
		app.add_child(al)
		v.add_child(app)
	var t := Label.new()
	t.text = ("TELEGRAM  ·  " + title_s) if style == "telegram" else title_s
	t.add_theme_font_override("font", ThemeFactory.font_mono() if style == "telegram" else ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 11 if style == "telegram" else 13)
	t.add_theme_color_override("font_color", Color(0.42, 0.25, 0.12) if style == "telegram" else (ThemeFactory.COL_TEXT if style == "push" else accent))
	if style == "cable":
		# The channel bug ahead of the headline
		var th := HBoxContainer.new()
		th.mouse_filter = Control.MOUSE_FILTER_IGNORE
		th.add_theme_constant_override("separation", 7)
		th.add_child(_mini_bug("SNN", ThemeFactory.COL_CRIMSON, Color.WHITE, 0))
		th.add_child(t)
		v.add_child(th)
	else:
		v.add_child(t)
	var b := Label.new()
	b.text = body_s
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if style == "telegram":
		b.add_theme_font_override("font", ThemeFactory.font_mono())
		b.add_theme_font_size_override("font_size", 11)
	else:
		b.add_theme_font_size_override("font_size", 12)
	b.add_theme_color_override("font_color", ink)
	v.add_child(b)
	# A hairline that drains while the notice is up
	var drain := ColorRect.new()
	drain.color = Color(accent.r, accent.g, accent.b, 0.55)
	drain.custom_minimum_size = Vector2(0, 1)
	drain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(drain)
	cm.add_child(v)
	h.add_child(cm)
	card.add_child(h)
	_toast_box.add_child(card)
	card.modulate.a = 0.0
	# Tweens belong to the card, so a newer notice replacing it also stops them
	var tw := card.create_tween()
	tw.tween_property(card, "modulate:a", 1.0, 0.18)
	tw.tween_interval(2.8)
	tw.tween_property(card, "modulate:a", 0.0, 0.35)
	tw.tween_callback(card.queue_free)
	_toast_card = card
	_toast_title_lbl = t
	_toast_body_lbl = b
	_toast_tw = tw
	var dt := card.create_tween()
	dt.tween_interval(0.05)
	dt.tween_callback(func(): drain.pivot_offset = Vector2.ZERO)
	dt.tween_property(drain, "scale:x", 0.0, 3.0)


## A small filled label box (channel bug, era badge).
func _mini_bug(text: String, bg: Color, fg: Color, radius: int) -> PanelContainer:
	var pc := PanelContainer.new()
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = 5
	sb.content_margin_right = 5
	sb.content_margin_top = 0
	sb.content_margin_bottom = 0
	pc.add_theme_stylebox_override("panel", sb)
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", ThemeFactory.font_display_bold())
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", fg)
	pc.add_child(l)
	return pc


## The era badge ahead of the top-bar headline: a TELEGRAM tag (1919), the SNN bug (2019), a pulsing LIVE dot (modern).
func _make_era_badge() -> Control:
	match EraStyle.get_s("ticker_badge", "LIVE"):
		"TELEGRAM":
			var pc := PanelContainer.new()
			pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
			pc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color(0.0, 0.0, 0.0, 0.0)
			sb.border_color = Color(0.87, 0.69, 0.45, 0.8)
			sb.set_border_width_all(1)
			sb.content_margin_left = 5
			sb.content_margin_right = 5
			pc.add_theme_stylebox_override("panel", sb)
			var l := Label.new()
			l.text = "TELEGRAM"
			l.add_theme_font_override("font", ThemeFactory.font_mono())
			l.add_theme_font_size_override("font_size", 10)
			l.add_theme_color_override("font_color", Color(0.87, 0.69, 0.45))
			pc.add_child(l)
			return pc
		"SNN":
			return _mini_bug("SNN", ThemeFactory.COL_CRIMSON, Color.WHITE, 0)
		_:
			var live := HBoxContainer.new()
			live.mouse_filter = Control.MOUSE_FILTER_IGNORE
			live.add_theme_constant_override("separation", 5)
			var dot := _LiveDot.new()
			dot.custom_minimum_size = Vector2(9, 9)
			dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			live.add_child(dot)
			var l2 := Label.new()
			l2.text = "LIVE"
			l2.add_theme_font_override("font", ThemeFactory.font_caps())
			l2.add_theme_font_size_override("font_size", 11)
			l2.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
			live.add_child(l2)
			return live


func _show_tutorial_step() -> void:
	_tutorial_panel.visible = true
	if _tutorial_step >= 1 and _tutorial_step <= 4:
		ThemeFactory.pop_in(_tutorial_panel, 0.2)   # each new step lands with a small pop
		for k in range(_tutorial_pips.size()):
			var done: bool = k < _tutorial_step - 1
			var cur: bool = k == _tutorial_step - 1
			_tutorial_pips[k].color = ThemeFactory.COL_CRIMSON if cur else (Color(0.85, 0.82, 0.76, 0.75) if done else Color(1, 1, 1, 0.12))
	match _tutorial_step:
		1:
			_tutorial_title.text = "STEP 1 OF 4  ·  COLLECT DNA"
			_tutorial_body.text = "Patient Zero is infected. Move your pointer over the orange DNA tokens that pop up over countries to collect them."
		2:
			_tutorial_title.text = "STEP 2 OF 4  ·  EVOLVE"
			_tutorial_body.text = "Press the red EVOLVE button (bottom left, or Q) to spend DNA on Transmission, Symptoms and Abilities."
		3:
			_tutorial_title.text = "STEP 3 OF 4  ·  WATCH THE WORLD"
			_tutorial_body.text = "Point at a country to see its numbers, or click it and press DETAILS to see its borders, ports%s." % (" and railways" if not bool(sim_data.era.get("flights", true)) else " and airports")
		4:
			_tutorial_title.text = "STEP 4 OF 4  ·  BEAT THE CURE"
			_tutorial_body.text = "Reach every country quietly before you raise Lethality. If the blue Cure bar fills, you lose."
		_:
			_tutorial_panel.visible = false


func _advance_tutorial_check() -> void:
	if not engine.state.is_tutorial or not _tutorial_panel.visible: return
	if _tutorial_step == 1 and engine.state.total_mp_earned > _tutorial_start_mp:
		_tutorial_step = 2; _show_tutorial_step()
	elif _tutorial_step == 2 and engine.state.owned_upgrades.size() >= 1:
		_tutorial_step = 3; _show_tutorial_step()
	elif _tutorial_step == 3 and country_inspector.visible:
		_tutorial_step = 4; _show_tutorial_step()


func _toggle_pause_modal() -> void:
	if _in_origin_pick: return
	_pause_modal.visible = not _pause_modal.visible
	if _pause_modal.visible:
		ThemeFactory.pop_in(_pause_modal, 0.16)
	if _pause_modal.visible and engine != null:
		var st: SimState = engine.state
		var diff: Dictionary = sim_data.get_difficulty(st.difficulty_id)
		_pause_sub.text = "%s  ·  %s  ·  DAY %d  ·  %s  ·  %s" % [st.strain_name.to_upper(), str(st.archetype_id).to_upper(), st.get_day(), str(diff.get("name", st.difficulty_id)).to_upper(), EraStyle.get_s("pause_line", "Modern Day").to_upper()]
		var tot: float = maxf(1.0, st.total_pop)
		(_pause_figs["inf"] as Label).text = FormatUtil.format_pct(st.global_active / tot)
		(_pause_figs["dead"] as Label).text = FormatUtil.format_pct(st.global_collapsed / tot)
		(_pause_figs["cure"] as Label).text = "%d%%" % int(floor(st.research_progress))
	AudioManager.play_sfx("ui_open" if _pause_modal.visible else "ui_close")


func _save_autosave() -> void:
	if engine != null and engine.state.status == "ongoing":
		SaveManager.save_campaign(GameState.AUTOSAVE_PATH, engine.state, {
			"selected_region_id": map_view.selected_region_id,
			"map_mode": map_view.map_mode,
			"tutorial_step": _tutorial_step,
			"tutorial_hidden": _tutorial_hidden,
			"tutorial_start_mp": _tutorial_start_mp,
		})


## Tab opens and closes the World screen. Handled before the GUI, which would otherwise use Tab to move
## keyboard focus between buttons once any button had been clicked. (W stays a camera key.)
func _input(event: InputEvent) -> void:
	if _in_origin_pick or engine == null:
		return
	# In photo mode any screen key (Evolve, World, Menu) brings the interface back first
	if _photo_mode and event is InputEventKey and event.pressed and not event.echo:
		var pk: int = (event as InputEventKey).keycode
		if pk in [KEY_TAB, KEY_Q, KEY_E]:
			_set_photo_mode(false)
	if event is InputEventKey and event.pressed and not event.echo and (event as InputEventKey).keycode == KEY_TAB:
		if not _pause_modal.visible and not _options_modal.visible and not evolution_screen.visible:
			if stats_overlay.visible: stats_overlay.close()
			else: stats_overlay.open(engine.state)
			get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if _in_origin_pick or is_instance_valid(_era_intro): return
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).keycode
		var modal_open: bool = evolution_screen.visible or stats_overlay.visible or _pause_modal.visible or _options_modal.visible
		if k == KEY_ESCAPE and _photo_mode:
			_set_photo_mode(false)
		elif k == KEY_H and not modal_open:
			_set_photo_mode(not _photo_mode)
		elif k == KEY_F12 and _photo_mode:
			_save_photo()
		elif k == KEY_ESCAPE and _notice_panel != null and _notice_panel.visible and not modal_open:
			_toggle_notice_panel()
		elif k == KEY_ESCAPE:
			if _options_modal.visible: _options_modal.close()
			elif evolution_screen.visible: evolution_screen.close()
			elif stats_overlay.visible: stats_overlay.close()
			else: _toggle_pause_modal()
		elif (k == KEY_Q or k == KEY_E) and not _pause_modal.visible and not _options_modal.visible and not stats_overlay.visible:
			if evolution_screen.visible: evolution_screen.close()
			else: evolution_screen.open(engine)
		elif k == KEY_SPACE and not modal_open:
			_set_speed(0 if speed_index > 0 else 1)
		elif k == KEY_1 and not modal_open: _set_speed(1)
		elif k == KEY_2 and not modal_open: _set_speed(2)
		elif k == KEY_3 and not modal_open: _set_speed(3)
		elif k == KEY_4 and not modal_open: _set_speed(4)
		elif k == KEY_G and not modal_open:
			_toggle_globe()
		elif k == KEY_N and not modal_open and not _toast_hist.is_empty():
			_toggle_notice_panel()
		elif k == KEY_R and not modal_open:
			if globe_view != null and globe_view.active:
				globe_view.reset_camera()
			else:
				map_view.reset_camera()


## Photo mode (H): the interface fades away and leaves the map, which still pans, zooms and plays on. F12 saves a
## picture to the user folder (photos/), H or Esc brings everything back.
func _set_photo_mode(on: bool) -> void:
	if on == _photo_mode:
		return
	_photo_mode = on
	if map_view != null:
		map_view.pip_suppressed = on
	AudioManager.play_sfx("ui_open" if on else "ui_close")
	var rm: bool = bool(GameState.settings.get("reduced_motion", false))
	if on:
		if rm:
			_hud_layer.visible = false
		else:
			var tw := create_tween()
			tw.tween_property(_hud_layer, "modulate:a", 0.0, 0.25)
			tw.tween_callback(func(): if _photo_mode: _hud_layer.visible = false)
		_show_photo_hint("PHOTO MODE   ·   H  SHOW THE INTERFACE   ·   F12  SAVE A PICTURE")
	else:
		_hud_layer.visible = true
		if rm:
			_hud_layer.modulate.a = 1.0
		else:
			create_tween().tween_property(_hud_layer, "modulate:a", 1.0, 0.22)
		if _photo_hint != null:
			_photo_hint.queue_free()
			_photo_hint = null


func _show_photo_hint(text: String) -> void:
	if _photo_hint != null:
		_photo_hint.queue_free()
	var l := Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", ThemeFactory.font_caps())
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.85))
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	l.add_theme_constant_override("outline_size", 5)
	l.anchor_left = 0.0
	l.anchor_right = 1.0
	l.anchor_top = 1.0
	l.anchor_bottom = 1.0
	l.offset_top = -44
	l.offset_bottom = -20
	add_child(l)
	_photo_hint = l
	# the hint shows long enough to read, then gets out of the picture
	var tw := l.create_tween()
	tw.tween_interval(2.6)
	tw.tween_property(l, "modulate:a", 0.0, 0.8)
	tw.tween_callback(func():
		if is_instance_valid(l):
			if _photo_hint == l:
				_photo_hint = null
			l.queue_free())


func _save_photo() -> void:
	if _photo_hint != null:
		_photo_hint.visible = false
	await RenderingServer.frame_post_draw
	if not is_inside_tree():
		return
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d:
		img.linear_to_srgb()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://photos"))
	var stamp: String = Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "_")
	var path: String = "user://photos/slopinc_%s.png" % stamp
	var ok: bool = img.save_png(path) == OK
	AudioManager.play_sfx("ui_click" if ok else "ui_close")
	# a shutter blink, then say where it went
	var flash := ColorRect.new()
	flash.color = Color(1, 1, 1, 0.35)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(flash)
	flash.create_tween().tween_property(flash, "color:a", 0.0, 0.35)
	get_tree().create_timer(0.4).timeout.connect(flash.queue_free)
	if ok and GameState.web_download(path):
		_show_photo_hint("DOWNLOADED  ·  %s" % path.get_file())
		return
	_show_photo_hint(("SAVED  ·  %s" % ProjectSettings.globalize_path(path)) if ok else "COULD NOT SAVE THE PICTURE")


## A new month: the old date leaves the way a calendar would in that era. 1919 tears a page off the desk
## calendar and lets it fall, 2019 flips a split-flap board, modern slides the old date up and out.
func _flip_calendar(old_text: String) -> void:
	if bool(GameState.settings.get("reduced_motion", false)) or not _date_lbl.is_visible_in_tree():
		return
	var sk: String = ThemeFactory.skin
	# The old date is a card: in 1919 a page off the desk calendar, in 2019 a flap of the board. It is opaque,
	# so it hides the new date until it has gone; the modern one is just the text.
	var ghost := PanelContainer.new()
	ghost.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var gsb := StyleBoxFlat.new()
	if sk == "e1919":
		gsb.bg_color = ThemeFactory.COL_PANEL_SOLID.lightened(0.06)
		gsb.border_color = Color(ThemeFactory.COL_BORDER_BRIGHT, 0.55)
		gsb.border_width_top = 1
		gsb.border_width_bottom = 1
		gsb.shadow_color = Color(0, 0, 0, 0.45)
		gsb.shadow_size = 4
		gsb.shadow_offset = Vector2(0, 2)
	elif sk == "e2019":
		gsb.bg_color = Color(ThemeFactory.COL_PANEL_SOLID, 1.0)
	else:
		gsb.bg_color = Color(0, 0, 0, 0)
	ghost.add_theme_stylebox_override("panel", gsb)
	var gl := Label.new()
	gl.text = old_text
	gl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	gl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	gl.add_theme_font_override("font", ThemeFactory.font_mono())
	gl.add_theme_font_size_override("font_size", 12)
	gl.add_theme_color_override("font_color", _date_lbl.get_theme_color("font_color"))
	ghost.add_child(gl)
	var holder: Control = _date_clip if is_instance_valid(_date_clip) else _hud_layer
	holder.add_child(ghost)
	var pad := Vector2(6, 3)
	ghost.size = _date_lbl.size + pad * 2.0
	ghost.position = (_date_lbl.global_position - holder.global_position) - pad
	_date_lbl.pivot_offset = _date_lbl.size * 0.5
	var tw := ghost.create_tween()
	if sk == "e1919":
		# the torn page: hinged at its top right, it swings, drops and fades
		ghost.pivot_offset = Vector2(ghost.size.x, 0)
		tw.set_parallel(true)
		tw.tween_property(ghost, "rotation", 0.32, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_property(ghost, "position:y", ghost.position.y + 34.0, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_property(ghost, "modulate:a", 0.0, 0.5).set_delay(0.4)
	elif sk == "e2019":
		# split flap: the old card folds down, the new one folds up into place
		ghost.pivot_offset = ghost.size * 0.5
		tw.tween_property(ghost, "scale:y", 0.0, 0.11).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		_date_lbl.scale.y = 0.0
		var t2 := create_tween()
		t2.tween_interval(0.11)
		t2.tween_property(_date_lbl, "scale:y", 1.0, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		tw.set_parallel(true)
		tw.tween_property(ghost, "position:y", ghost.position.y - 14.0, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_property(ghost, "modulate:a", 0.0, 0.32)
		_date_lbl.modulate.a = 0.0
		var t3 := create_tween()
		t3.tween_property(_date_lbl, "modulate:a", 1.0, 0.3).set_delay(0.08)
	tw.chain().tween_callback(ghost.queue_free)


## Pulsing red dot for the modern-day LIVE badge.
class _LiveDot extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var t: float = 0.0 if bool(GameState.settings.get("reduced_motion", false)) else Time.get_ticks_msec() / 1000.0
		var c: Vector2 = size * 0.5
		var u: float = fposmod(t * 0.8, 1.0)
		draw_circle(c, 3.5 + 4.0 * u, Color(1.0, 0.25, 0.2, 0.35 * (1.0 - u)))
		draw_circle(c, 3.5, Color(1.0, 0.27, 0.22, 1.0))


class _HudPopBar extends Control:
	## Infected / dead / cured shares of the population. Segments ease to their new widths, dead is a
	## readable grey (not black), and faint quarter ticks give the bar a scale.
	var a_r: float = 0.0
	var d_r: float = 0.0
	var r_r: float = 0.0
	var _a: float = 0.0
	var _d: float = 0.0
	var _r: float = 0.0
	var _first: bool = true

	func _ready() -> void:
		set_process(true)

	func set_ratios(active: float, dead: float, cured: float) -> void:
		a_r = clampf(active, 0.0, 1.0)
		d_r = clampf(dead, 0.0, 1.0)
		r_r = clampf(cured, 0.0, 1.0)
		if _first or bool(GameState.settings.get("reduced_motion", false)):
			_first = false
			_a = a_r
			_d = d_r
			_r = r_r
		queue_redraw()

	func _process(delta: float) -> void:
		var k: float = clampf(delta * 6.0, 0.0, 1.0)
		var moved: bool = absf(_a - a_r) + absf(_d - d_r) + absf(_r - r_r) > 0.0005
		if moved:
			_a = lerpf(_a, a_r, k)
			_d = lerpf(_d, d_r, k)
			_r = lerpf(_r, r_r, k)
			queue_redraw()

	func _draw() -> void:
		var h: float = size.y
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.14), true)
		var x: float = 0.0
		var w_d: float = size.x * _d
		if w_d > 0.5:
			draw_rect(Rect2(x, 0, w_d, h), Color(0.52, 0.54, 0.58, 1.0), true)
			x += w_d
		var w_a: float = size.x * _a
		if a_r > 0.0:
			w_a = maxf(3.0, w_a)
			var wa: float = minf(w_a, size.x - x)
			draw_rect(Rect2(x, 0, wa, h), ThemeFactory.COL_CRIMSON_HOT, true)
			# The leading edge of the infection glows a little brighter
			draw_rect(Rect2(x + wa - minf(2.0, wa), 0, minf(2.0, wa), h), Color(1.0, 0.72, 0.55, 0.9), true)
			x += w_a
		var w_r: float = size.x * _r
		if w_r > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), h), ThemeFactory.COL_CYAN, true)
		# quarter ticks as small gaps, not lines over a boxed bar
		for q in [0.25, 0.5, 0.75]:
			var tx: float = floor(size.x * q)
			draw_rect(Rect2(tx, 0, 2.0, h), Color(ThemeFactory.COL_PANEL_SOLID, 1.0), true)


class _Odometer extends Control:
	## Draws a counter's text; characters that changed roll up into place (old out the top, new in from below).
	var font: Font
	var font_size: int = 20
	var color: Color = Color.WHITE
	var _old: String = ""
	var _new: String = ""
	var _p: float = 1.0

	func _ready() -> void:
		clip_contents = true
		set_process(false)
		fit()

	## Clip to the line of text itself, not the whole label: the label is taller than its glyphs, so a digit rolling
	## a full line up or down stayed visible above and below the counter ("2.³⁶B", "19⁶M").
	func fit() -> void:
		if font == null:
			return
		var h: float = font.get_height(font_size)
		anchor_left = 0.0
		anchor_right = 1.0
		anchor_top = 0.5
		anchor_bottom = 0.5
		offset_left = 0.0
		offset_right = 0.0
		offset_top = -ceilf(h * 0.5)
		offset_bottom = ceilf(h * 0.5)

	func roll_to(txt: String) -> void:
		if txt == _new:
			return
		_old = _new
		_new = txt
		var calm: bool = bool(GameState.settings.get("reduced_motion", false))
		_p = 1.0 if (calm or _old == "" or _old.length() != _new.length()) else 0.0
		set_process(_p < 1.0)
		queue_redraw()

	func _process(delta: float) -> void:
		_p = minf(1.0, _p + delta / 0.22)
		queue_redraw()
		if _p >= 1.0:
			set_process(false)

	func _draw() -> void:
		if font == null or _new == "":
			return
		var asc: float = font.get_ascent(font_size)
		var h: float = font.get_height(font_size)
		var base_y: float = (size.y - h) * 0.5 + asc
		var e: float = 1.0 - pow(1.0 - _p, 3.0)
		for i in range(_new.length()):
			var c: String = _new[i]
			# Place each character where the whole string would put it (kerning and sub-pixel advances), so the
			# text is exactly as wide as the label sized for it; summing per-character widths ran a few px over
			# and the clip ate the last letter ("1.41B DEAC").
			var x: float = font.get_string_size(_new.left(i), HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
			if _p < 1.0 and i < _old.length() and _old[i] != c:
				var o: String = _old[i]
				draw_string(font, Vector2(x, base_y - h * e), o, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * (1.0 - e)))
				draw_string(font, Vector2(x, base_y + h * (1.0 - e)), c, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * e))
			else:
				draw_string(font, Vector2(x, base_y), c, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


class _ConsoleDivider extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var x: float = floor(size.x * 0.5) + 0.5
		var c: Color = ThemeFactory.COL_BORDER_BRIGHT
		match ThemeFactory.skin:
			"e1919":
				draw_line(Vector2(x - 1.5, 6), Vector2(x - 1.5, size.y - 6), Color(c, c.a * 0.8), 1.0)
				draw_line(Vector2(x + 1.5, 6), Vector2(x + 1.5, size.y - 6), Color(c, c.a * 0.45), 1.0)
			"e2019":
				draw_line(Vector2(x + 5, 4), Vector2(x - 5, size.y - 4), Color(1, 1, 1, 0.14), 1.5, true)
			_:
				# fades out at both ends
				var n: int = 16
				for i in range(n):
					var t0: float = float(i) / n
					var a: float = 0.13 * sin(PI * (t0 + 0.5 / n))
					draw_line(Vector2(x, 8 + (size.y - 16) * t0), Vector2(x, 8 + (size.y - 16) * (t0 + 1.0 / n)), Color(1, 1, 1, a), 1.0)


class _CureBar extends Control:
	## The Cure's progress: eases to its value, notches at the 50% and 90% warnings, an accelerating
	## cyan urgency shimmer past 75%, and red-amber interference glitches when disrupted.
	var value: float = 0.0:
		set(v):
			value = clampf(v, 0.0, 100.0)
			if _shown < 0.0 or bool(GameState.settings.get("reduced_motion", false)):
				_shown = value
			queue_redraw()
	var _shown: float = -1.0
	var _disrupt_t: float = 0.0

	func _ready() -> void:
		set_process(true)

	func trigger_disrupt() -> void:
		_disrupt_t = 0.72
		queue_redraw()

	func _process(delta: float) -> void:
		var dirty: bool = false
		if absf(_shown - value) > 0.01:
			_shown = lerpf(_shown, value, clampf(delta * 5.0, 0.0, 1.0))
			dirty = true
		if _disrupt_t > 0.0:
			_disrupt_t = maxf(0.0, _disrupt_t - delta)
			dirty = true
		if value >= 75.0 and not bool(GameState.settings.get("reduced_motion", false)):
			dirty = true
		if dirty:
			queue_redraw()

	func _draw() -> void:
		var w: float = size.x
		var h: float = size.y
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var cy: Color = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.30, 0.86, 1.0))
		draw_rect(Rect2(0, 0, w, h), Color(ThemeFactory.COL_TEXT, 0.07), true)
		var fw: float = w * maxf(_shown, 0.0) / 100.0
		if fw > 0.5:
			var urg: float = smoothstep(75.0, 100.0, value)
			var base_c: Color = Color(cy.r * 0.75, cy.g * 0.75, cy.b * 0.75).lerp(cy.lightened(0.14), urg * 0.55)
			if _disrupt_t > 0.0:
				var df: float = clampf(_disrupt_t / 0.72, 0.0, 1.0)
				base_c = base_c.lerp(Color(1.0, 0.42, 0.24), df * 0.55)
			draw_rect(Rect2(0, 0, fw, h), base_c, true)
			draw_rect(Rect2(0, 0, fw, h * 0.45), Color(1, 1, 1, 0.12 + 0.08 * urg), true)
			if value >= 75.0 and not reduced:
				var sec: float = float(Time.get_ticks_msec()) / 1000.0
				var spd: float = lerpf(0.42, 1.15, urg)
				var sw: float = lerpf(0.10, 0.16, urg) * w
				var sx: float = fposmod(sec * spd, 1.35) * fw - sw
				var x0: float = clampf(sx, 0.0, fw)
				var x1: float = clampf(sx + sw, 0.0, fw)
				if x1 > x0 + 0.5:
					draw_rect(Rect2(x0, 0, x1 - x0, h), Color(0.88, 0.99, 1.0, 0.22 + 0.20 * urg), true)
			if value < 99.9:
				var lead_w: float = minf(2.0 + 3.5 * urg, fw)
				draw_rect(Rect2(maxf(0.0, fw - lead_w), 0, lead_w, h), Color(0.85, 0.98, 1.0, 0.95), true)
		# Red-amber disruption interference bands when Cure is rolled back
		if _disrupt_t > 0.0:
			var df2: float = clampf(_disrupt_t / 0.72, 0.0, 1.0)
			var dc: Color = ThemeFactory.cb_color(Color(1.0, 0.34, 0.22), Color(1.0, 0.54, 0.18))
			draw_rect(Rect2(0, -1, w, h + 2), Color(dc.r, dc.g, dc.b, df2 * 0.65), false, 1.4)
			if not reduced:
				var sec_d: float = float(Time.get_ticks_msec()) / 1000.0
				for k in range(5):
					var gx: float = fposmod(sin(sec_d * 28.0 + float(k) * 3.7) * 0.5 + 0.5, 1.0) * maxf(fw, w * 0.35)
					var gw: float = 6.0 + 12.0 * absf(cos(float(k) * 2.1 + sec_d * 19.0))
					draw_rect(Rect2(clampf(gx, 0.0, w - 4.0), 0, minf(gw, w - gx), h), Color(1.0, 0.72, 0.28, df2 * 0.85), true)
		for m in [50.0, 90.0]:
			var mx: float = floor(w * m / 100.0) + 0.5
			var past: bool = _shown >= m
			draw_line(Vector2(mx, -2.0), Vector2(mx, h + 2.0), Color(1, 1, 1, 0.55) if past else Color(0.925, 0.900, 0.855, 0.30), 1.0)


class _PulseRim extends Control:
	## A slow breathing outline + periodic diagonal light sheen on actionable HUD buttons.
	var tint: Color = Color(1.0, 0.55, 0.45)
	var _outer: StyleBoxFlat = null
	var _inner: StyleBoxFlat = null
	var _base_ref: StyleBox = null
	var active: bool = false:
		set(v):
			active = v
			visible = v
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)
	func _process(_d: float) -> void:
		if active:
			queue_redraw()
	func _draw() -> void:
		if bool(GameState.settings.get("reduced_motion", false)):
			return
		var sec: float = float(Time.get_ticks_msec()) / 1000.0
		var ph: float = 0.5 + 0.5 * sin(sec * 2.4)
		var g: float = 2.0 + ph * 4.0
		var c := Color(tint.r, tint.g, tint.b, 0.12 + 0.24 * ph)
		var tl: Color = tint.lightened(0.32)
		var c2 := Color(tl.r, tl.g, tl.b, 0.10 + 0.14 * ph)
		# Trace the button's own shape (rounded in modern, slanted in 2019, square in 1919), not a plain box
		var btn := get_parent() as Control
		var base: StyleBoxFlat = btn.get_theme_stylebox("normal") as StyleBoxFlat if btn != null else null
		if ThemeFactory.skin == "modern":
			# Modern draws no outlines: the ready button breathes as a soft glow in its own shape, with a lit left edge
			if base != null:
				if _outer == null or _base_ref != base:
					_base_ref = base
					_outer = base.duplicate() as StyleBoxFlat
					_outer.shadow_size = 0
					_outer.set_border_width_all(0)
				_outer.draw_center = true
				_outer.bg_color = Color(tint.r, tint.g, tint.b, 0.05 + 0.09 * ph)
				_outer.shadow_color = Color(tint.r, tint.g, tint.b, 0.10 + 0.14 * ph)
				_outer.shadow_size = int(4.0 + 6.0 * ph)
				draw_style_box(_outer, Rect2(Vector2.ZERO, size))
			draw_rect(Rect2(0.0, 3.0, 3.0, size.y - 6.0), Color(tl.r, tl.g, tl.b, 0.55 + 0.40 * ph))
		elif base == null:
			draw_rect(Rect2(Vector2(-g, -g), size + Vector2(g, g) * 2.0), c, false, 1.5)
			draw_rect(Rect2(Vector2(-g * 0.4, -g * 0.4), size + Vector2(g, g) * 0.8), c2, false, 1.0)
		else:
			if _outer == null or _base_ref != base:
				_base_ref = base
				_outer = base.duplicate() as StyleBoxFlat
				_outer.draw_center = false
				_outer.shadow_size = 0
				_inner = _outer.duplicate() as StyleBoxFlat
			for pair in [[_outer, g, 2, c], [_inner, g * 0.4, 1, c2]]:
				var sb: StyleBoxFlat = pair[0]
				var grow: float = pair[1]
				sb.set_border_width_all(int(pair[2]))
				sb.border_color = pair[3]
				sb.set_expand_margin_all(grow)
				sb.corner_radius_top_left = base.corner_radius_top_left + int(round(grow)) if base.corner_radius_top_left > 0 else 0
				sb.corner_radius_top_right = base.corner_radius_top_right + int(round(grow)) if base.corner_radius_top_right > 0 else 0
				sb.corner_radius_bottom_left = base.corner_radius_bottom_left + int(round(grow)) if base.corner_radius_bottom_left > 0 else 0
				sb.corner_radius_bottom_right = base.corner_radius_bottom_right + int(round(grow)) if base.corner_radius_bottom_right > 0 else 0
				draw_style_box(sb, Rect2(Vector2.ZERO, size))
		# Subtle diagonal sheen sweeping across the button face every ~2.8s
		var cyc: float = fposmod(sec + float(get_instance_id() % 13) * 0.21, 2.8)
		if cyc < 0.62 and size.x > 16.0 and size.y > 12.0:
			var sf: float = cyc / 0.62
			var slant: float = minf(size.y * 0.42, 22.0)
			var bw: float = clampf(size.x * 0.18, 16.0, 32.0)
			var cx: float = lerpf(-bw - slant, size.x + bw, sf)
			var x_tl: float = clampf(cx, 2.0, size.x - 2.0)
			var x_tr: float = clampf(cx + bw, 2.0, size.x - 2.0)
			var x_br: float = clampf(cx + bw - slant, 2.0, size.x - 2.0)
			var x_bl: float = clampf(cx - slant, 2.0, size.x - 2.0)
			if x_tr > x_tl + 1.0 or x_br > x_bl + 1.0:
				var sa: float = sin(sf * PI) * 0.16
				var poly := PackedVector2Array([
					Vector2(x_tl, 2.0), Vector2(x_tr, 2.0),
					Vector2(x_br, size.y - 2.0), Vector2(x_bl, size.y - 2.0),
				])
				draw_colored_polygon(poly, Color(1.0, 0.98, 0.95, sa))


class _BreakingBarFx extends Control:
	## Era-specific breaking-news light sweep over the top bar on major campaign milestones.
	var _t: float = 1.0
	var _dur: float = 1.15
	var _col: Color = Color(1.0, 0.3, 0.25)

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		clip_contents = true
		set_process(false)

	func trigger(col: Color) -> void:
		_col = col
		_t = 0.0
		_dur = 0.85 if bool(GameState.settings.get("reduced_motion", false)) else 1.20
		set_process(true)
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta / maxf(0.01, _dur)
		if _t >= 1.0:
			_t = 1.0
			set_process(false)
		queue_redraw()

	func _draw() -> void:
		if _t >= 1.0 or size.x < 10.0:
			return
		var w: float = size.x
		var h: float = size.y
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var fade: float = 1.0 - smoothstep(0.35, 1.0, _t)
		var sk: String = ThemeFactory._skin()
		if reduced:
			draw_rect(Rect2(0, 0, w, h), Color(_col.r, _col.g, _col.b, 0.11 * fade), true)
			draw_rect(Rect2(0, h - 2.0, w, 2.0), Color(_col.r, _col.g, _col.b, 0.78 * fade), true)
			return
		var ef: float = 1.0 - pow(1.0 - _t, 2.2)
		if sk == "e1919":
			# Telegraph bar double-rule ink/brass highlight stamp
			var wc: Color = Color(0.84, 0.60, 0.24) if _col.b < 0.6 else Color(0.35, 0.70, 0.66)
			draw_rect(Rect2(0, 0, w, h), Color(wc.r, wc.g, wc.b, 0.13 * fade), true)
			var rw: float = w * clampf(ef * 1.45, 0.0, 1.0)
			draw_rect(Rect2(0, 1.0, rw, 1.5), Color(wc.r, wc.g, wc.b, 0.72 * fade), true)
			draw_rect(Rect2(0, h - 3.5, rw, 1.5), Color(wc.r, wc.g, wc.b, 0.85 * fade), true)
			draw_rect(Rect2(0, h - 1.5, rw, 1.0), Color(_col.r, _col.g, _col.b, 0.65 * fade), true)
		elif sk == "e2019":
			# Broadcast cable-news angled breaking slash + chyron underline
			var bw: float = clampf(w * 0.20, 140.0, 280.0)
			var cx: float = lerpf(-bw - 30.0, w + 40.0, ef)
			var sl: float = 22.0
			var poly := PackedVector2Array([
				Vector2(cx, 0), Vector2(cx + bw, 0),
				Vector2(cx + bw - sl, h), Vector2(cx - sl, h),
			])
			draw_colored_polygon(poly, Color(_col.r, _col.g, _col.b, 0.22 * fade))
			draw_line(Vector2(cx + bw, 0), Vector2(cx + bw - sl, h), Color(1.0, 0.96, 0.92, 0.65 * fade), 2.2, true)
			draw_rect(Rect2(0, h - 2.5, w * clampf(ef * 1.35, 0.0, 1.0), 2.5), Color(_col.r, _col.g, _col.b, 0.88 * fade), true)
		else:
			# Modern sleek luminous sweep bloom + glowing bottom rail
			var bw2: float = clampf(w * 0.28, 200.0, 380.0)
			var cx2: float = lerpf(-bw2, w + bw2 * 0.2, ef)
			var c0 := Color(_col.r, _col.g, _col.b, 0.0)
			var c1 := Color(_col.r, _col.g, _col.b, 0.22 * fade)
			var c2 := Color(1.0, 0.97, 0.94, 0.16 * fade)
			var mid_x: float = cx2 + bw2 * 0.68
			draw_polygon(PackedVector2Array([Vector2(cx2, 0), Vector2(mid_x, 0), Vector2(mid_x, h), Vector2(cx2, h)]),
				PackedColorArray([c0, c1, c1, c0]))
			draw_polygon(PackedVector2Array([Vector2(mid_x, 0), Vector2(cx2 + bw2, 0), Vector2(cx2 + bw2, h), Vector2(mid_x, h)]),
				PackedColorArray([c2, c0, c0, c2]))
			draw_rect(Rect2(0, h - 2.0, w, 2.0), Color(_col.r, _col.g, _col.b, 0.85 * fade), true)


class _TensionVignette extends Control:
	## Subtle breathing screen-edge endgame warning glow: surgical cyan (>70% Cure) and arterial
	## crimson (>45% dead), leaving the central world map 100% clear.
	var _cure_t: float = 0.0
	var _dead_t: float = 0.0
	var _cure_v: float = 0.0
	var _dead_v: float = 0.0
	var _t: float = 0.0
	var _rad_tex: GradientTexture2D = null
	var _edge_tex_l: GradientTexture2D = null
	var _edge_tex_r: GradientTexture2D = null

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func set_levels(cure_lvl: float, dead_lvl: float) -> void:
		_cure_t = clampf(cure_lvl, 0.0, 1.0)
		_dead_t = clampf(dead_lvl, 0.0, 1.0)
		if bool(GameState.settings.get("reduced_motion", false)):
			_cure_v = _cure_t
			_dead_v = _dead_t
		queue_redraw()

	func _ensure_textures() -> void:
		if _rad_tex == null:
			var g := Gradient.new()
			g.set_color(0, Color(1, 1, 1, 0.0))
			g.set_color(1, Color(1, 1, 1, 1.0))
			g.add_point(0.64, Color(1, 1, 1, 0.0))
			g.add_point(0.86, Color(1, 1, 1, 0.24))
			_rad_tex = GradientTexture2D.new()
			_rad_tex.gradient = g
			_rad_tex.fill = GradientTexture2D.FILL_RADIAL
			_rad_tex.fill_from = Vector2(0.5, 0.5)
			_rad_tex.fill_to = Vector2(1.0, 1.0)
			_rad_tex.width = 256
			_rad_tex.height = 256
		if _edge_tex_l == null:
			var g2 := Gradient.new()
			g2.set_color(0, Color(1, 1, 1, 1.0))
			g2.set_color(1, Color(1, 1, 1, 0.0))
			g2.add_point(0.35, Color(1, 1, 1, 0.20))
			_edge_tex_l = GradientTexture2D.new()
			_edge_tex_l.gradient = g2
			_edge_tex_l.fill = GradientTexture2D.FILL_LINEAR
			_edge_tex_l.fill_from = Vector2(0.0, 0.5)
			_edge_tex_l.fill_to = Vector2(1.0, 0.5)
			_edge_tex_l.width = 128
			_edge_tex_l.height = 8
			_edge_tex_r = GradientTexture2D.new()
			_edge_tex_r.gradient = g2
			_edge_tex_r.fill = GradientTexture2D.FILL_LINEAR
			_edge_tex_r.fill_from = Vector2(1.0, 0.5)
			_edge_tex_r.fill_to = Vector2(0.0, 0.5)
			_edge_tex_r.width = 128
			_edge_tex_r.height = 8

	func _process(delta: float) -> void:
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var k: float = clampf(delta * 3.5, 0.0, 1.0)
		var dirty: bool = false
		if absf(_cure_v - _cure_t) > 0.002:
			_cure_v = _cure_t if reduced else lerpf(_cure_v, _cure_t, k)
			dirty = true
		if absf(_dead_v - _dead_t) > 0.002:
			_dead_v = _dead_t if reduced else lerpf(_dead_v, _dead_t, k)
			dirty = true
		if (_cure_v > 0.01 or _dead_v > 0.01) and not reduced:
			_t += delta
			dirty = true
		if dirty and visible:
			queue_redraw()

	func _draw() -> void:
		if _cure_v <= 0.01 and _dead_v <= 0.01:
			return
		_ensure_textures()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var is_old: bool = EraStyle.is_1919()
		var cy: Color = ThemeFactory.cb_color(Color(0.32, 0.66, 0.62) if is_old else Color(0.24, 0.84, 1.0), Color(0.28, 0.86, 1.0))
		var cr: Color = ThemeFactory.cb_color(Color(0.76, 0.14, 0.12) if is_old else Color(0.92, 0.14, 0.16), Color(0.95, 0.34, 0.14))
		var rect := Rect2(Vector2.ZERO, size)
		var edge_w: float = clampf(size.x * 0.045, 36.0, 74.0)
		if _dead_v > 0.01:
			var db: float = 0.75 if reduced else (0.62 + 0.38 * (0.5 + 0.5 * sin(_t * 1.65)))
			var da: float = _dead_v * 0.10 * db
			draw_texture_rect(_rad_tex, rect, false, Color(cr.r, cr.g, cr.b, da))
			draw_texture_rect(_edge_tex_l, Rect2(0, 0, edge_w, size.y), false, Color(cr.r, cr.g, cr.b, da * 0.85))
		if _cure_v > 0.01:
			var cb: float = 0.75 if reduced else (0.58 + 0.42 * (0.5 + 0.5 * sin(_t * (2.2 + 2.4 * _cure_v))))
			var ca: float = _cure_v * 0.11 * cb
			draw_texture_rect(_rad_tex, rect, false, Color(cy.r, cy.g, cy.b, ca))
			draw_texture_rect(_edge_tex_r, Rect2(size.x - edge_w, 0, edge_w, size.y), false, Color(cy.r, cy.g, cy.b, ca * 0.90))
			# Crisp glowing hairline along top & bottom HUD rails so Cure alarm reads sharply without washing out the ocean
			draw_rect(Rect2(0, 48.0, size.x, 1.5), Color(cy.r, cy.g, cy.b, clampf(ca * 3.4, 0.0, 0.48)), true)
			draw_rect(Rect2(0, size.y - 112.0, size.x, 1.5), Color(cy.r, cy.g, cy.b, clampf(ca * 3.4, 0.0, 0.48)), true)


class _AbilityTimerBar extends Control:
	## Luminous countdown progress rail & active-buff border drawn on the HUD ability button while active.
	var _frac: float = 0.0
	var _col: Color = Color(1.0, 0.72, 0.24)
	var _t: float = 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(false)
		visible = false

	func set_buff(frac: float, col: Color) -> void:
		_frac = clampf(frac, 0.0, 1.0)
		_col = col
		var on: bool = _frac > 0.001
		visible = on
		set_process(on and not bool(GameState.settings.get("reduced_motion", false)))
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		if _frac <= 0.001 or size.x < 12.0:
			return
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var pulse: float = 0.65 if reduced else (0.55 + 0.45 * (0.5 + 0.5 * sin(_t * 4.2)))
		# Soft background wash + pulsing perimeter border + crisp draining countdown rail along bottom edge
		draw_rect(Rect2(1, 1, size.x - 2.0, size.y - 2.0), Color(_col.r, _col.g, _col.b, 0.11 * pulse), true)
		draw_rect(Rect2(0.5, 0.5, size.x - 1.0, size.y - 1.0), Color(_col.r, _col.g, _col.b, 0.42 + 0.34 * pulse), false, 1.3)
		var bar_w: float = maxf(2.0, (size.x - 8.0) * _frac)
		draw_rect(Rect2(4.0, size.y - 4.0, size.x - 8.0, 2.5), Color(_col.r, _col.g, _col.b, 0.18), true)
		draw_rect(Rect2(4.0, size.y - 4.0, bar_w, 2.5), Color(_col.lightened(0.20), 0.94), true)


class _EasePips extends Control:
	## 1-3 small bars: how connected a starting country is.
	var level: int = 1
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var cy: float = size.y * 0.5
		for i in range(3):
			var on: bool = i < level
			var c: Color = Color(0.47, 0.76, 0.54, 0.9) if level == 3 else (Color(0.90, 0.64, 0.25, 0.9) if level == 2 else Color(1.0, 0.34, 0.26, 0.9))
			draw_rect(Rect2(4.0 + float(i) * 7.0, cy - 4.0, 4.0, 8.0), c if on else Color(0.925, 0.900, 0.855, 0.12), true)


## A small key under the map-lens buttons: what the Spread, Reach and Cure colours mean. No box: a soft dark
## plate, the lens's own colour ramp as a row of ticks, and the two ends named.
class _LensLegend extends Control:
	var follow: Control = null
	var mode: int = 0
	const KEYS := {
		3: ["SPREAD", "HOW FAST EACH FRONT MOVES", "HOLDING", "RACING",
			[Color(0.43, 0.25, 0.35), Color(0.95, 0.62, 0.20), Color(1.0, 0.36, 0.12)]],
		1: ["REACH", "SHARE OF EACH COUNTRY EVER INFECTED", "TOUCHED", "SWEPT",
			[Color(0.55, 0.40, 0.19), Color(0.90, 0.52, 0.17), Color(0.72, 0.13, 0.15)]],
		2: ["CURE", "HOW HARD EACH GOVERNMENT FIGHTS BACK", "NOTHING YET", "ALL-OUT",
			[Color(0.20, 0.30, 0.37), Color(0.13, 0.49, 0.60), Color(0.24, 0.70, 0.80)]],
	}
	# The same ramps in the colour-blind palettes (world_map.gdshader's cb_mode)
	const CB_RAMPS := {
		"rg": {3: [Color(0.24, 0.30, 0.50), Color(0.92, 0.80, 0.25), Color(1.0, 0.96, 0.62)],
			1: [Color(0.22, 0.30, 0.52), Color(0.16, 0.58, 0.62), Color(0.92, 0.86, 0.32)]},
		"by": {3: [Color(0.34, 0.34, 0.37), Color(0.95, 0.42, 0.50), Color(1.0, 0.20, 0.30)],
			1: [Color(0.45, 0.32, 0.36), Color(0.85, 0.35, 0.40), Color(0.78, 0.10, 0.16)],
			2: [Color(0.22, 0.24, 0.28), Color(0.50, 0.55, 0.62), Color(0.90, 0.92, 0.96)]},
	}
	var _cb_seen: String = ""

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size = Vector2(250, 46)

	func set_mode(m: int) -> void:
		mode = m
		visible = KEYS.has(m)
		queue_redraw()

	func _process(_dt: float) -> void:
		if not visible or follow == null or not is_instance_valid(follow):
			return
		var want: Vector2 = Vector2(follow.global_position.x, follow.global_position.y + follow.size.y + 16.0)
		if not want.is_equal_approx(global_position):
			global_position = want
		modulate.a = follow.modulate.a   # idles away with the buttons it explains
		var cbm: String = str(GameState.settings.get("cb_mode", "off"))
		if cbm != _cb_seen:
			_cb_seen = cbm
			queue_redraw()

	func _draw() -> void:
		if not KEYS.has(mode):
			return
		var k: Array = KEYS[mode]
		var f_caps: Font = ThemeFactory.font_caps()
		var f_mono: Font = ThemeFactory.font_mono()
		var w: float = maxf(follow.size.x if follow != null and is_instance_valid(follow) else 250.0, 230.0)
		var tw: float = f_caps.get_string_size(str(k[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
		var sub_w: float = f_caps.get_string_size(str(k[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
		w = maxf(w, tw + sub_w + 8.0)
		size = Vector2(w, 46.0)
		# a soft dark plate, no outline
		draw_rect(Rect2(Vector2(-8, -6), Vector2(w + 16, 56)), Color(ThemeFactory.COL_BG_DEEP, 0.74), true)
		var ramp: Array = k[4]
		var cb_r: Dictionary = CB_RAMPS.get(str(GameState.settings.get("cb_mode", "off")), {})
		if cb_r.has(mode):
			ramp = cb_r[mode]
		var acc: Color = ramp[2]
		draw_string(f_caps, Vector2(0, 9), str(k[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, acc.lightened(0.25))
		draw_string(f_caps, Vector2(tw + 8.0, 9), str(k[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT_MUTED, 0.95))
		var n: int = 18
		var gap: float = 2.0
		var seg: float = (w - gap * float(n - 1)) / float(n)
		for i in range(n):
			var f: float = float(i) / float(n - 1)
			var c: Color = (ramp[0] as Color).lerp(ramp[1], clampf(f * 2.0, 0.0, 1.0)) if f < 0.5 else (ramp[1] as Color).lerp(ramp[2], (f - 0.5) * 2.0)
			draw_rect(Rect2(Vector2(float(i) * (seg + gap), 17.0), Vector2(seg, 6.0)), c, true)
		draw_string(f_mono, Vector2(0, 38), str(k[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT_MUTED, 0.9))
		var ew: float = f_mono.get_string_size(str(k[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
		draw_string(f_mono, Vector2(w - ew, 38), str(k[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT, 0.9))


class _NewsPeek extends PanelContainer:
	## Rest the pointer on the headline and the last few reports drop down under the bar (click still opens the
	## World screen with the full feed). Read-only: it never takes the mouse.
	var anchor_btn: Control = null
	var hovering: bool = false
	var _held: float = 0.0
	var _list: VBoxContainer
	var _shown_n: int = -1

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		visible = false
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.035, 0.040, 0.050, 0.94) if ThemeFactory.skin != "e1919" else Color(0.07, 0.055, 0.04, 0.95)
		sb.set_corner_radius_all(4 if ThemeFactory.skin == "modern" else 0)
		sb.shadow_color = Color(0, 0, 0, 0.45)
		sb.shadow_size = 14
		sb.content_margin_left = 14
		sb.content_margin_right = 14
		sb.content_margin_top = 10
		sb.content_margin_bottom = 12
		if ThemeFactory.skin != "modern":
			sb.border_width_top = 2
			sb.border_color = Color(ThemeFactory.COL_CRIMSON, 0.8)
		add_theme_stylebox_override("panel", sb)
		var v := VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 6)
		var hd := Label.new()
		hd.text = "LATEST  ·  CLICK FOR THE WORLD SCREEN"
		hd.add_theme_font_override("font", ThemeFactory.font_caps())
		hd.add_theme_font_size_override("font_size", 10)
		hd.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		v.add_child(hd)
		_list = VBoxContainer.new()
		_list.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_list.add_theme_constant_override("separation", 5)
		v.add_child(_list)
		add_child(v)

	func tick(delta: float, st: SimState, blocked: bool) -> void:
		if blocked or not hovering or st == null:
			_held = 0.0
			if visible:
				visible = false
			return
		_held += delta
		if _held < 0.35:
			return
		if not visible or _shown_n != st.event_log.size():
			_fill(st)
		if anchor_btn != null:
			var r: Rect2 = anchor_btn.get_global_rect()
			var w: float = clampf(r.size.x, 380.0, 560.0)
			custom_minimum_size.x = w
			size = Vector2(w, 0)
			global_position = Vector2(r.position.x, r.end.y + 6.0)
		visible = true

	func _fill(st: SimState) -> void:
		_shown_n = st.event_log.size()
		for c in _list.get_children():
			c.queue_free()
		var picked: Array = []
		for i in range(st.event_log.size() - 1, -1, -1):
			var ev: Dictionary = st.event_log[i]
			var kind: String = str(ev.get("kind", ""))
			if kind == "ambient" and not (str(ev.get("tag", "")) in ["official", "joke"]):
				continue
			picked.append(ev)
			if picked.size() >= 6:
				break
		if picked.is_empty():
			var none := Label.new()
			none.text = "No news yet."
			none.add_theme_font_size_override("font_size", 12)
			none.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			_list.add_child(none)
			return
		var bal: Dictionary = SimData.get_shared().balance
		for k in range(picked.size()):
			_list.add_child(NewsStyle.build_row(picked[k], st, bal, 0.16 * float(k), true))
