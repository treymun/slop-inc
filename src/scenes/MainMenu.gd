extends Control

## Atmospheric Open-Globe Main Menu for CLADE ZERO (Plague Inc: Evolved PC inspired).
## Live Earth backdrop with active crimson outbreak radar pulses, compact tactical navigation rail,
## and clean slide-in modal drawers for Settings, Scenarios, Unlocks, Stats, and Credits.

var _bg_map: WorldMapView
var _demo_engine: SimEngine
var _modal_layer: Control
var _modal_title: Label
var _modal_content: VBoxContainer
var _btn_continue: Button
var _continue_info: Label
var _drift_t: float = 0.0


func _ready() -> void:
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_ui()
	AudioManager.play_music("menu_ambient")
	set_process(true)


func _build_ui() -> void:
	# 1. Full-bleed live animated 182-country Earth with ambient outbreak preview!
	_bg_map = WorldMapView.new()
	_bg_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bg_map.zoom = 1.24
	_bg_map.target_zoom = 1.24
	_bg_map.cam_center = Vector2(0.56, 0.42)
	_bg_map.target_cam_center = Vector2(0.56, 0.42)
	add_child(_bg_map)

	# Seed a subtle atmospheric background outbreak on the menu globe so red veins & planes move live!
	_demo_engine = SimEngine.new(SimData.get_shared())
	_demo_engine.start_new_campaign({
		"strain_name": "Preview",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"starting_region_id": "egy",
		"seed": 9901,
	})
	_demo_engine.state.mp = 140
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_bird_1", "ab_heat_1", "sy_coughing", "sy_rash"]:
		_demo_engine.evolve(nid)
	for _i in range(620):
		_demo_engine.step_tick()
	_demo_engine.state.collectibles.clear()
	_bg_map.bind_state(_demo_engine.state)

	# Silky-smooth GPU left-side gradient scrim (zero banding!)
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.26, 0.52, 1.0])
	grad.colors = PackedColorArray([
		Color(0.035, 0.052, 0.075, 0.92),
		Color(0.035, 0.052, 0.075, 0.68),
		Color(0.035, 0.052, 0.075, 0.0),
		Color(0.035, 0.052, 0.075, 0.0),
	])
	var gtex := GradientTexture2D.new()
	gtex.gradient = grad
	gtex.width = 256
	gtex.height = 16
	gtex.fill_from = Vector2(0.0, 0.5)
	gtex.fill_to = Vector2(1.0, 0.5)
	var scrim := TextureRect.new()
	scrim.texture = gtex
	scrim.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	scrim.stretch_mode = TextureRect.STRETCH_SCALE
	scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(scrim)

	# --- LEFT TACTICAL NAVIGATION RAIL ---
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 52)
	m.add_theme_constant_override("margin_right", 44)
	m.add_theme_constant_override("margin_top", 46)
	m.add_theme_constant_override("margin_bottom", 34)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(m)

	var hbox := HBoxContainer.new()
	hbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(hbox)

	var left_v := VBoxContainer.new()
	left_v.custom_minimum_size = Vector2(315, 0)
	left_v.add_theme_constant_override("separation", 8)
	hbox.add_child(left_v)

	# Iconic Crimson Accent Bar + Title Lockup
	var bar := ColorRect.new()
	bar.custom_minimum_size = Vector2(56, 4)
	bar.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	bar.color = ThemeFactory.COL_CRIMSON
	left_v.add_child(bar)

	var title_h := HBoxContainer.new()
	title_h.add_theme_constant_override("separation", 10)
	var t1 := Label.new()
	t1.text = "CLADE"
	t1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t1.add_theme_font_size_override("font_size", 58)
	t1.add_theme_color_override("font_color", Color.WHITE)
	title_h.add_child(t1)
	var t2 := Label.new()
	t2.text = "ZERO"
	t2.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t2.add_theme_font_size_override("font_size", 58)
	t2.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	title_h.add_child(t2)
	left_v.add_child(title_h)

	var sub := Label.new()
	sub.text = "182 Real-World Countries • Global Outbreak Strategy"
	sub.add_theme_font_override("font", ThemeFactory.font_body_semi())
	sub.add_theme_font_size_override("font_size", 14)
	sub.add_theme_color_override("font_color", Color(0.76, 0.82, 0.88))
	left_v.add_child(sub)

	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 18)
	left_v.add_child(gap)

	var btn_new := _make_btn("MAIN GAME", true, ThemeFactory.COL_CRIMSON)
	btn_new.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		GameState.pending_loaded_state = null
		get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn")
	)
	left_v.add_child(btn_new)

	_btn_continue = _make_btn("CONTINUE", false, ThemeFactory.COL_CYAN)
	_btn_continue.pressed.connect(_on_continue_pressed)
	left_v.add_child(_btn_continue)

	_continue_info = Label.new()
	_continue_info.add_theme_font_override("font", ThemeFactory.font_mono())
	_continue_info.add_theme_font_size_override("font_size", 11)
	_continue_info.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	left_v.add_child(_continue_info)
	_refresh_continue_state()

	var btn_tut := _make_btn("TUTORIAL", false)
	btn_tut.pressed.connect(_on_tutorial_pressed)
	left_v.add_child(btn_tut)

	var btn_scen := _make_btn("SCENARIOS", false)
	btn_scen.pressed.connect(_show_scenarios_modal)
	left_v.add_child(btn_scen)

	var btn_unl := _make_btn("GENETIC MODIFIERS", false)
	btn_unl.pressed.connect(_show_unlocks_modal)
	left_v.add_child(btn_unl)

	var btn_stats := _make_btn("STATISTICS", false)
	btn_stats.pressed.connect(_show_stats_modal)
	left_v.add_child(btn_stats)

	var btn_set := _make_btn("OPTIONS", false)
	btn_set.pressed.connect(_show_settings_modal)
	left_v.add_child(btn_set)

	var btn_cred := _make_btn("CREDITS", false)
	btn_cred.pressed.connect(_show_credits_modal)
	left_v.add_child(btn_cred)

	var sp_bot := Control.new()
	sp_bot.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_child(sp_bot)

	var btn_exit := _make_btn("EXIT GAME", false)
	btn_exit.pressed.connect(func(): get_tree().quit())
	left_v.add_child(btn_exit)

	# Right side stays OPEN to showcase the living Earth map + compact bottom-right career stamp
	var right_sp := VBoxContainer.new()
	right_sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hbox.add_child(right_sp)

	var r_top := Control.new()
	r_top.size_flags_vertical = Control.SIZE_EXPAND_FILL
	r_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right_sp.add_child(r_top)

	var stamp_h := HBoxContainer.new()
	stamp_h.alignment = BoxContainer.ALIGNMENT_END
	stamp_h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stamp := PanelContainer.new()
	stamp.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.07, 0.09, 0.12, 0.86), ThemeFactory.COL_BORDER, 2, 1, 14, 8))
	var c := GameState.career
	var st_lbl := Label.new()
	st_lbl.text = "VICTORIES: %d   •   BEST SCORE: %d   •   MODIFIERS: %d/12   •   v3.0" % [
		int(c.get("victories", 0)),
		int(c.get("best_score", 0)),
		(c.get("unlocked_modifiers", []) as Array).size(),
	]
	st_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	st_lbl.add_theme_font_size_override("font_size", 11)
	st_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	stamp.add_child(st_lbl)
	stamp_h.add_child(stamp)
	right_sp.add_child(stamp_h)

	# --- MODAL DRAWER (hidden until user clicks Scenarios / Unlocks / Stats / Options / Credits) ---
	_build_modal()


func _process(delta: float) -> void:
	if bool(GameState.settings.get("reduced_motion", false)):
		return
	_drift_t += delta
	_bg_map.target_cam_center = Vector2(0.55 + sin(_drift_t * 0.08) * 0.06, 0.42 + cos(_drift_t * 0.06) * 0.025)


func _build_modal() -> void:
	_modal_layer = Control.new()
	_modal_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.visible = false
	add_child(_modal_layer)

	var dim := ColorRect.new()
	dim.color = Color(0.02, 0.03, 0.05, 0.72)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.add_child(ctr)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(760, 560)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 3, 1, 24, 20))
	ctr.add_child(card)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	card.add_child(v)

	var hdr := HBoxContainer.new()
	_modal_title = Label.new()
	_modal_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_modal_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_modal_title.add_theme_font_size_override("font_size", 28)
	hdr.add_child(_modal_title)

	var bx := Button.new()
	bx.text = "CLOSE"
	ThemeFactory.style_ghost_button(bx, 13)
	bx.pressed.connect(func():
		AudioManager.play_sfx("ui_close")
		_modal_layer.visible = false
	)
	hdr.add_child(bx)
	v.add_child(hdr)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_modal_content = VBoxContainer.new()
	_modal_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_modal_content.add_theme_constant_override("separation", 10)
	sc.add_child(_modal_content)
	v.add_child(sc)


func _open_modal(title_s: String) -> void:
	AudioManager.play_sfx("ui_open")
	_modal_title.text = title_s
	for ch in _modal_content.get_children():
		ch.queue_free()
	_modal_layer.visible = true


func _make_btn(text_s: String, primary: bool, accent: Color = ThemeFactory.COL_CRIMSON) -> Button:
	var b := Button.new()
	b.text = text_s
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(280, 46 if primary else 36)
	if primary:
		ThemeFactory.style_accent_button(b, accent, 19)
	else:
		ThemeFactory.style_ghost_button(b, 14)
	return b


func _refresh_continue_state() -> void:
	if GameState.has_continue_save():
		var sum: Dictionary = SaveManager.read_summary(GameState.AUTOSAVE_PATH)
		_btn_continue.disabled = false
		_continue_info.visible = true
		_continue_info.text = "  %s (%s) • Day %d • %d countries • Cure %.0f%%" % [
			str(sum.get("strain_name", "Clade")),
			str(sum.get("archetype_id", "bacteria")).to_upper(),
			int(sum.get("day", 0)),
			int(sum.get("regions_reached", 1)),
			float(sum.get("research_progress", 0.0)),
		]
	else:
		_btn_continue.disabled = true
		_continue_info.visible = false


func _on_continue_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	var res: Dictionary = SaveManager.load_campaign(GameState.AUTOSAVE_PATH)
	if bool(res.get("ok", false)):
		GameState.pending_loaded_state = res["sim_state"]
		get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")


func _on_tutorial_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {
		"strain_name": "PAX-Zero",
		"archetype_id": "bacteria",
		"difficulty_id": "casual",
		"modifier_ids": ["cat_metabolic"],
		"seed": 20280314,
		"is_tutorial": true,
		"skip_origin_picker": false,
	}
	get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")


func _show_scenarios_modal() -> void:
	_open_modal("SCENARIOS")
	var presets := [
		{
			"title": "GREENLAND ZERO",
			"desc": "Start in isolated Greenland with Bacteria + Cryophile Core. Break out across the North Atlantic before sea ports seal shut.",
			"cfg": {"strain_name": "Borealis-X", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "grl", "modifier_ids": ["adp_cryophile"], "seed": 91011, "skip_origin_picker": true},
		},
		{
			"title": "EAST ASIAN DRIFT",
			"desc": "Deploy Virus (Virex-9) in China on Tactical difficulty. Manage explosive spontaneous mutations across densely bordered Eurasia.",
			"cfg": {"strain_name": "Virex-Delta", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": ["cat_metabolic"], "seed": 54321, "skip_origin_picker": true},
		},
		{
			"title": "MADAGASCAR SPORES",
			"desc": "Begin a dormant Fungus outbreak in Madagascar. Command targeted Spore Volleys to leapfrog closed sea lanes worldwide.",
			"cfg": {"strain_name": "Myco-Veil", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "mdg", "modifier_ids": ["vec_maritime"], "seed": 77889, "skip_origin_picker": true},
		},
	]
	for p in presets:
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 6)
		var l1 := Label.new()
		l1.text = str(p["title"])
		l1.add_theme_font_override("font", ThemeFactory.font_display_bold())
		l1.add_theme_font_size_override("font_size", 20)
		l1.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
		v.add_child(l1)
		var l2 := Label.new()
		l2.text = str(p["desc"])
		l2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(l2)
		var btn := Button.new()
		btn.text = "LAUNCH SCENARIO"
		btn.custom_minimum_size = Vector2(180, 36)
		ThemeFactory.style_accent_button(btn, ThemeFactory.COL_CRIMSON, 15)
		var cfg_copy: Dictionary = p["cfg"]
		btn.pressed.connect(func():
			GameState.pending_loaded_state = null
			GameState.pending_campaign_config = cfg_copy
			get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")
		)
		v.add_child(btn)
		card.add_child(v)
		_modal_content.add_child(card)


func _show_unlocks_modal() -> void:
	_open_modal("GENETIC MODIFIERS & UNLOCKS")
	var sdata := SimData.get_shared()
	for mod in sdata.modifiers:
		var unlocked: bool = GameState.is_modifier_unlocked(str(mod["id"]))
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_EMERALD if unlocked else ThemeFactory.COL_BORDER, 2, 1, 14, 10))
		var v := VBoxContainer.new()
		var h := HBoxContainer.new()
		var nm := Label.new()
		nm.text = "[%s]  %s" % [str(mod["slot"]).to_upper(), str(mod["name"])]
		nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nm.add_theme_font_size_override("font_size", 17)
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(nm)
		var st := Label.new()
		st.text = "UNLOCKED" if unlocked else "LOCKED"
		st.add_theme_font_override("font", ThemeFactory.font_mono())
		st.add_theme_font_size_override("font_size", 11)
		st.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if unlocked else ThemeFactory.COL_AMBER)
		h.add_child(st)
		v.add_child(h)
		var d := Label.new()
		d.text = "%s  •  Requirement: %s" % [str(mod["desc"]), str(mod["unlock_label"])]
		d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		d.add_theme_font_size_override("font_size", 12)
		d.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		v.add_child(d)
		card.add_child(v)
		_modal_content.add_child(card)


func _show_stats_modal() -> void:
	_open_modal("CAREER STATISTICS")
	var c: Dictionary = GameState.career
	for ln in [
		"Campaigns Completed:     %d" % int(c.get("campaigns_completed", 0)),
		"Victories / Defeats:     %d / %d" % [int(c.get("victories", 0)), int(c.get("defeats", 0))],
		"Highest Score:           %d" % int(c.get("best_score", 0)),
		"Most Countries Reached:  %d / 182" % int(c.get("max_regions_reached", 0)),
		"Total Mutagen Earned:    %d" % int(c.get("total_mp_collected", 0)),
		"Modifiers Unlocked:      %d / 12" % (c.get("unlocked_modifiers", []) as Array).size(),
	]:
		var l := Label.new()
		l.text = ln
		l.add_theme_font_override("font", ThemeFactory.font_mono())
		l.add_theme_font_size_override("font_size", 15)
		_modal_content.add_child(l)


func _show_settings_modal() -> void:
	_open_modal("OPTIONS & ACCESSIBILITY")
	_add_slider("Master Volume", "master_volume")
	_add_slider("Music Volume", "music_volume")
	_add_slider("Sound Effects Volume", "sfx_volume")
	_add_toggle("Fullscreen Display", "fullscreen")
	_add_toggle("Reduced Motion", "reduced_motion")
	_add_toggle("High-Contrast Colorblind Palette", "high_contrast")
	_add_toggle("Auto-Pause on Major Global Alerts", "auto_pause_alerts")


func _add_slider(label_s: String, key: String) -> void:
	var h := HBoxContainer.new()
	var l := Label.new()
	l.text = label_s
	l.custom_minimum_size = Vector2(210, 0)
	h.add_child(l)
	var sl := HSlider.new()
	sl.min_value = 0.0
	sl.max_value = 1.0
	sl.step = 0.05
	sl.value = float(GameState.settings.get(key, 0.8))
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var vl := Label.new()
	vl.text = "%d%%" % int(round(sl.value * 100.0))
	vl.custom_minimum_size = Vector2(54, 0)
	vl.add_theme_font_override("font", ThemeFactory.font_mono())
	sl.value_changed.connect(func(v: float):
		GameState.settings[key] = v
		vl.text = "%d%%" % int(round(v * 100.0))
		GameState.apply_settings()
		GameState.save_profile()
	)
	h.add_child(sl)
	h.add_child(vl)
	_modal_content.add_child(h)


func _add_toggle(label_s: String, key: String) -> void:
	var cb := CheckButton.new()
	cb.text = label_s
	cb.button_pressed = bool(GameState.settings.get(key, false))
	cb.toggled.connect(func(on: bool):
		GameState.settings[key] = on
		GameState.apply_settings()
		GameState.save_profile()
	)
	_modal_content.add_child(cb)


func _show_credits_modal() -> void:
	_open_modal("CREDITS & DATA LICENSING")
	var txt := Label.new()
	txt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	txt.text = """CLADE ZERO — Global Outbreak Strategy
Built from scratch in Godot 4.7 with Typed GDScript.

GEOGRAPHIC DATA
• Real-world borders for 182 sovereign countries and territories derived from Natural Earth 50m (Public Domain / CC0).
• Populations, clades, evolution mechanics, international transit routes, and Cure rules are 100% synthetic and fictional.

ARTWORK & AUDIO
• Original 3D microscopic clade specimen art rendered with Blender 5.2 Cycles.
• Original ambient soundtrack and bio-telemetry SFX synthesized for Clade Zero.
• Fonts: Rajdhani, Barlow, and IBM Plex Mono (SIL Open Font License 1.1)."""
	_modal_content.add_child(txt)


func _unhandled_input(event: InputEvent) -> void:
	if _modal_layer.visible and event.is_action_pressed("ui_cancel"):
		_modal_layer.visible = false
		get_viewport().set_input_as_handled()
