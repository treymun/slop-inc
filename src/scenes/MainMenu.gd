extends Control

## Atmospheric Main Menu for CLADE ZERO — Global Outbreak Strategy.

var _bg_map: WorldMapView
var _sub_panel: PanelContainer
var _sub_title: Label
var _sub_content: VBoxContainer
var _btn_continue: Button
var _continue_info: Label
var _specimen_rect: TextureRect
var _particles: _MenuParticleLayer


func _ready() -> void:
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_ui()
	AudioManager.play_music("menu_ambient")


func _build_ui() -> void:
	# 1. Atmospheric live dark-field Earth backdrop
	_bg_map = WorldMapView.new()
	_bg_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bg_map.zoom = 1.28
	_bg_map.target_zoom = 1.28
	_bg_map.cam_center = Vector2(0.52, 0.44)
	_bg_map.target_cam_center = Vector2(0.52, 0.44)
	add_child(_bg_map)

	# Atmospheric left-to-right gradient vignette so menu reads crisply while Earth glows on right
	var vig := ColorRect.new()
	vig.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vig.color = Color(0.014, 0.032, 0.050, 0.62)
	add_child(vig)

	# Subtle floating dark-field bio-particles
	_particles = _MenuParticleLayer.new()
	_particles.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_particles.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_particles)

	# Main layout margin
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 56)
	m.add_theme_constant_override("margin_right", 56)
	m.add_theme_constant_override("margin_top", 44)
	m.add_theme_constant_override("margin_bottom", 40)
	add_child(m)

	var hbox := HBoxContainer.new()
	hbox.add_theme_constant_override("separation", 40)
	m.add_child(hbox)

	# --- LEFT COLUMN: BRANDING & PRIMARY NAVIGATION ---
	var left_v := VBoxContainer.new()
	left_v.custom_minimum_size = Vector2(370, 0)
	left_v.add_theme_constant_override("separation", 10)
	hbox.add_child(left_v)

	var tag := Label.new()
	tag.text = "BIOSURVEILLANCE STRATEGY PROTOCOL // v1.0"
	tag.add_theme_font_override("font", ThemeFactory.font_mono())
	tag.add_theme_font_size_override("font_size", 11)
	tag.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	left_v.add_child(tag)

	var title := Label.new()
	title.text = "CLADE ZERO"
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 62)
	title.add_theme_color_override("font_color", Color(0.98, 0.99, 1.0))
	left_v.add_child(title)

	var sub := Label.new()
	sub.text = "Evolve a fictional clade across Earth before global research neutralizes your lineage."
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_font_size_override("font_size", 14)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	left_v.add_child(sub)

	var sep := Control.new()
	sep.custom_minimum_size = Vector2(0, 14)
	left_v.add_child(sep)

	# Primary buttons
	var btn_new := _make_menu_btn("NEW CAMPAIGN", true, ThemeFactory.COL_AMBER)
	btn_new.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		GameState.pending_loaded_state = null
		get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn")
	)
	left_v.add_child(btn_new)

	_btn_continue = _make_menu_btn("CONTINUE CAMPAIGN", false, ThemeFactory.COL_CYAN)
	_btn_continue.pressed.connect(_on_continue_pressed)
	left_v.add_child(_btn_continue)

	_continue_info = Label.new()
	_continue_info.add_theme_font_override("font", ThemeFactory.font_mono())
	_continue_info.add_theme_font_size_override("font_size", 11)
	_continue_info.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	left_v.add_child(_continue_info)
	_refresh_continue_state()

	var btn_tut := _make_menu_btn("GUIDED TUTORIAL", false)
	btn_tut.pressed.connect(_on_tutorial_pressed)
	left_v.add_child(btn_tut)

	var btn_scen := _make_menu_btn("CAMPAIGN SCENARIOS", false)
	btn_scen.pressed.connect(func(): _show_scenarios_panel())
	left_v.add_child(btn_scen)

	var btn_unl := _make_menu_btn("UNLOCKS & MODIFIERS", false)
	btn_unl.pressed.connect(func(): _show_unlocks_panel())
	left_v.add_child(btn_unl)

	var btn_stats := _make_menu_btn("CAREER STATISTICS", false)
	btn_stats.pressed.connect(func(): _show_stats_panel())
	left_v.add_child(btn_stats)

	var btn_set := _make_menu_btn("SETTINGS", false)
	btn_set.pressed.connect(func(): _show_settings_panel())
	left_v.add_child(btn_set)

	var btn_cred := _make_menu_btn("CREDITS", false)
	btn_cred.pressed.connect(func(): _show_credits_panel())
	left_v.add_child(btn_cred)

	var sp_bot := Control.new()
	sp_bot.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_child(sp_bot)

	var btn_exit := _make_menu_btn("EXIT TO DESKTOP", false, ThemeFactory.COL_CRIMSON)
	btn_exit.pressed.connect(func(): get_tree().quit())
	left_v.add_child(btn_exit)

	# --- RIGHT COLUMN: SPECIMEN SHOWCASE / ACTIVE SUB-PANEL ---
	var right_v := VBoxContainer.new()
	right_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_v.alignment = BoxContainer.ALIGNMENT_CENTER
	hbox.add_child(right_v)

	_sub_panel = PanelContainer.new()
	_sub_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sub_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_sub_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.036, 0.068, 0.100, 0.86), ThemeFactory.COL_BORDER_BRIGHT, 8, 1, 24, 22))
	right_v.add_child(_sub_panel)

	var spv := VBoxContainer.new()
	spv.add_theme_constant_override("separation", 12)
	_sub_panel.add_child(spv)

	_sub_title = Label.new()
	_sub_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_sub_title.add_theme_font_size_override("font_size", 26)
	_sub_title.add_theme_color_override("font_color", Color.WHITE)
	spv.add_child(_sub_title)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sub_content = VBoxContainer.new()
	_sub_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sub_content.add_theme_constant_override("separation", 12)
	scroll.add_child(_sub_content)
	spv.add_child(scroll)

	_show_overview_panel()


func _make_menu_btn(text_s: String, primary: bool, accent: Color = ThemeFactory.COL_CYAN) -> Button:
	var b := Button.new()
	b.text = text_s
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(320, 44 if primary else 38)
	if primary:
		ThemeFactory.style_accent_button(b, accent, 18)
	else:
		ThemeFactory.style_ghost_button(b, 15)
	return b


func _refresh_continue_state() -> void:
	if GameState.has_continue_save():
		var sum: Dictionary = SaveManager.read_summary(GameState.AUTOSAVE_PATH)
		_btn_continue.disabled = false
		_continue_info.visible = true
		_continue_info.text = "  RESUME: %s (%s) • Day %d • %d regions • Research %.0f%%" % [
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
		"strain_name": "Tutorial Clade",
		"archetype_id": "bacteria",
		"difficulty_id": "casual",
		"modifier_ids": ["cat_metabolic"],
		"seed": 20280314,
		"is_tutorial": true,
		"skip_origin_picker": false,
	}
	get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")


func _clear_sub(title_s: String) -> void:
	AudioManager.play_sfx("ui_click")
	_sub_title.text = title_s
	for ch in _sub_content.get_children():
		ch.queue_free()


func _show_overview_panel() -> void:
	_sub_title.text = "SPECIMEN DOSSIER • ACTIVE CLADES"
	for ch in _sub_content.get_children():
		ch.queue_free()

	# Hero artwork banner (loads Blender render once generated, graceful styled fallback if not yet built)
	var hero_path: String = "res://assets/art/menu_hero.png"
	if ResourceLoader.exists(hero_path):
		var tr := TextureRect.new()
		tr.texture = load(hero_path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		tr.custom_minimum_size = Vector2(0, 230)
		_sub_content.add_child(tr)

	var sdata := SimData.get_shared()
	for arch in sdata.archetypes:
		var card := PanelContainer.new()
		var acc := Color(str(arch["accent_color"]))
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.05, 0.09, 0.13, 0.90), Color(acc.r, acc.g, acc.b, 0.65), 6, 1, 14, 12))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)

		var art_path: String = str(arch["specimen_art"])
		if ResourceLoader.exists(art_path):
			var img := TextureRect.new()
			img.texture = load(art_path)
			img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			img.custom_minimum_size = Vector2(86, 86)
			h.add_child(img)

		var tv := VBoxContainer.new()
		tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nm := Label.new()
		nm.text = "%s  //  %s" % [str(arch["name"]).to_upper(), str(arch["codename"])]
		nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nm.add_theme_font_size_override("font_size", 20)
		nm.add_theme_color_override("font_color", acc)
		tv.add_child(nm)

		var tg := Label.new()
		tg.text = str(arch["tagline"])
		tg.add_theme_font_override("font", ThemeFactory.font_mono())
		tg.add_theme_font_size_override("font_size", 11)
		tg.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
		tv.add_child(tg)

		var ds := Label.new()
		ds.text = str(arch["mechanic_desc"])
		ds.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ds.add_theme_font_size_override("font_size", 13)
		ds.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		tv.add_child(ds)
		h.add_child(tv)

		card.add_child(h)
		_sub_content.add_child(card)


func _show_scenarios_panel() -> void:
	_clear_sub("CURATED CAMPAIGN SCENARIOS")
	var presets := [
		{
			"title": "ARCTIC AWAKENING",
			"desc": "Launch a resilient Bacteria clade from Greenland with Cryophile Core. Crack maritime bottlenecks before northern hubs lock down.",
			"cfg": {"strain_name": "Borealis-X", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "greenland", "modifier_ids": ["adp_cryophile"], "seed": 91011, "skip_origin_picker": true},
		},
		{
			"title": "HYPER-DRIFT CATALYST",
			"desc": "Deploy Virex-9 into dense East Asia on Tactical difficulty. Ride chaotic spontaneous mutations and harvest Drift surges.",
			"cfg": {"strain_name": "Virex-Delta", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "china", "modifier_ids": ["cat_metabolic"], "seed": 54321, "skip_origin_picker": true},
		},
		{
			"title": "ARCHIPELAGO SPORES",
			"desc": "Begin a stealth Fungus campaign in Madagascar. Use deliberate Spore Volleys to bypass ocean barriers worldwide.",
			"cfg": {"strain_name": "Myco-Veil", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "madagascar", "modifier_ids": ["vec_maritime"], "seed": 77889, "skip_origin_picker": true},
		},
	]
	for p in presets:
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER, 6, 1, 16, 14))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 6)
		var l1 := Label.new()
		l1.text = str(p["title"])
		l1.add_theme_font_override("font", ThemeFactory.font_display_bold())
		l1.add_theme_font_size_override("font_size", 20)
		l1.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		v.add_child(l1)
		var l2 := Label.new()
		l2.text = str(p["desc"])
		l2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(l2)
		var btn := Button.new()
		btn.text = "LAUNCH SCENARIO"
		btn.custom_minimum_size = Vector2(200, 36)
		ThemeFactory.style_accent_button(btn, ThemeFactory.COL_AMBER, 15)
		var cfg_copy: Dictionary = p["cfg"]
		btn.pressed.connect(func():
			GameState.pending_loaded_state = null
			GameState.pending_campaign_config = cfg_copy
			get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")
		)
		v.add_child(btn)
		card.add_child(v)
		_sub_content.add_child(card)


func _show_unlocks_panel() -> void:
	_clear_sub("UNLOCKS & STARTING MODIFIERS")
	var sdata := SimData.get_shared()
	for mod in sdata.modifiers:
		var unlocked: bool = GameState.is_modifier_unlocked(str(mod["id"]))
		var card := PanelContainer.new()
		var col: Color = ThemeFactory.COL_EMERALD if unlocked else Color(0.28, 0.36, 0.42)
		card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.05, 0.09, 0.13, 0.88), col, 5, 1, 14, 10))
		var v := VBoxContainer.new()
		var h := HBoxContainer.new()
		var nm := Label.new()
		nm.text = "[%s] %s" % [str(mod["slot"]).to_upper(), str(mod["name"])]
		nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nm.add_theme_font_size_override("font_size", 17)
		nm.add_theme_color_override("font_color", Color.WHITE if unlocked else ThemeFactory.COL_TEXT_MUTED)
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
		d.text = "%s\nUnlock condition: %s" % [str(mod["desc"]), str(mod["unlock_label"])]
		d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		d.add_theme_font_size_override("font_size", 12)
		d.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		v.add_child(d)
		card.add_child(v)
		_sub_content.add_child(card)


func _show_stats_panel() -> void:
	_clear_sub("CAREER TELEMETRY & RECORDS")
	var c: Dictionary = GameState.career
	var lines := [
		"Campaigns Completed:     %d" % int(c.get("campaigns_completed", 0)),
		"Total Victories:         %d" % int(c.get("victories", 0)),
		"Total Defeats:           %d" % int(c.get("defeats", 0)),
		"Highest Campaign Score:  %d" % int(c.get("best_score", 0)),
		"Max Regions Reached:     %d / 55" % int(c.get("max_regions_reached", 0)),
		"Total Mutagen Collected: %d MP" % int(c.get("total_mp_collected", 0)),
		"Modifiers Unlocked:      %d / 12" % (c.get("unlocked_modifiers", []) as Array).size(),
		"Tutorial Completed:      %s" % ("YES" if bool(c.get("tutorial_completed", false)) else "NO"),
	]
	for ln in lines:
		var l := Label.new()
		l.text = ln
		l.add_theme_font_override("font", ThemeFactory.font_mono())
		l.add_theme_font_size_override("font_size", 15)
		_sub_content.add_child(l)


func _show_settings_panel() -> void:
	_clear_sub("SYSTEM & ACCESSIBILITY SETTINGS")
	_add_slider("Master Volume", "master_volume")
	_add_slider("Music Volume", "music_volume")
	_add_slider("SFX Volume", "sfx_volume")
	_add_toggle("Fullscreen Window", "fullscreen")
	_add_toggle("Reduced Motion (calms map pulses & camera inertia)", "reduced_motion")
	_add_toggle("High-Contrast Map Palette (boosted border & colorblind clarity)", "high_contrast")
	_add_toggle("Auto-Pause on Major Global Alerts", "auto_pause_alerts")


func _add_slider(label_s: String, key: String) -> void:
	var h := HBoxContainer.new()
	var l := Label.new()
	l.text = label_s
	l.custom_minimum_size = Vector2(220, 0)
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
	_sub_content.add_child(h)


func _add_toggle(label_s: String, key: String) -> void:
	var cb := CheckButton.new()
	cb.text = label_s
	cb.button_pressed = bool(GameState.settings.get(key, false))
	cb.toggled.connect(func(on: bool):
		GameState.settings[key] = on
		GameState.apply_settings()
		GameState.save_profile()
	)
	_sub_content.add_child(cb)


func _show_credits_panel() -> void:
	_clear_sub("CREDITS & DATA LICENSING")
	var txt := Label.new()
	txt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	txt.text = """CLADE ZERO — Global Outbreak Strategy
An original dark-field strategy game built from scratch in Godot 4 with Typed GDScript.

GEOGRAPHIC BASE DATA
• Real Earth coastline and administrative boundary polygons derived from Natural Earth 50m (Public Domain / CC0).
• All populations, disease clades, upgrade trees, corridors, and response rules are 100% synthetic and fictional.

ARTWORK & AUDIO
• Original 3D microscopic clade specimens and campaign artwork rendered with Blender 5.2.
• Original bathymetric & topographic relief atlas synthesized via procedural cartographic pipeline.
• Original ambient soundtrack and bio-telemetry SFX synthesized for Clade Zero.

TYPOGRAPHY (SIL Open Font License 1.1)
• Rajdhani, Barlow, and IBM Plex Mono."""
	_sub_content.add_child(txt)


class _MenuParticleLayer extends Control:
	var _pts: Array = []
	var _t: float = 0.0

	func _ready() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = 2028
		for i in range(42):
			_pts.append({
				"x": rng.randf(),
				"y": rng.randf(),
				"r": rng.randf_range(1.4, 3.8),
				"vx": rng.randf_range(-0.008, 0.012),
				"vy": rng.randf_range(-0.014, -0.003),
				"amber": rng.randf() < 0.35,
			})
		set_process(true)

	func _process(delta: float) -> void:
		if bool(GameState.settings.get("reduced_motion", false)):
			return
		_t += delta
		for p in _pts:
			p["x"] = fposmod(float(p["x"]) + float(p["vx"]) * delta, 1.0)
			p["y"] = fposmod(float(p["y"]) + float(p["vy"]) * delta, 1.0)
		queue_redraw()

	func _draw() -> void:
		for p in _pts:
			var pos := Vector2(float(p["x"]) * size.x, float(p["y"]) * size.y)
			var col: Color = ThemeFactory.COL_AMBER if bool(p["amber"]) else ThemeFactory.COL_CYAN
			var r: float = float(p["r"])
			draw_circle(pos, r * 2.4, Color(col.r, col.g, col.b, 0.08))
			draw_circle(pos, r, Color(col.r, col.g, col.b, 0.32))
