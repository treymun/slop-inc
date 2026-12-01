extends Control

## Atmospheric Open-Globe Main Menu for CLADE ZERO.
## Full-bleed live 182-country Earth with active arterial outbreak & flight radar,
## editorial left-accented typographic command rail (zero stacked grey HTML boxes),
## handcrafted modals for Scenarios, Genetic Modifiers, Career Stats, Credits, and tabbed Options.

var _bg_map: WorldMapView
var _demo_engine: SimEngine
var _modal_layer: Control
var _modal_title: Label
var _modal_sub: Label
var _modal_content: VBoxContainer
var _options_modal: OptionsModal
var _btn_continue: Button
var _continue_card: PanelContainer
var _continue_info: Label
var _drift_t: float = 0.0


func _ready() -> void:
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_ui()
	AudioManager.play_music("menu_ambient")
	set_process(true)


func _build_ui() -> void:
	# 1. Full-bleed live animated 182-country Earth with ambient vascular outbreak preview!
	_bg_map = WorldMapView.new()
	_bg_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bg_map.zoom = 1.24
	_bg_map.target_zoom = 1.24
	_bg_map.cam_center = Vector2(0.56, 0.42)
	_bg_map.target_cam_center = Vector2(0.56, 0.42)
	add_child(_bg_map)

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

	# Silky-smooth GPU left-side gradient scrim (rich obsidian falloff, zero banding)
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.25, 0.50, 1.0])
	grad.colors = PackedColorArray([
		Color(0.032, 0.038, 0.048, 0.94),
		Color(0.032, 0.038, 0.048, 0.72),
		Color(0.032, 0.038, 0.048, 0.0),
		Color(0.032, 0.038, 0.048, 0.0),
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

	# --- LEFT EDITORIAL COMMAND RAIL ---
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 56)
	m.add_theme_constant_override("margin_right", 44)
	m.add_theme_constant_override("margin_top", 50)
	m.add_theme_constant_override("margin_bottom", 34)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(m)

	var hbox := HBoxContainer.new()
	hbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(hbox)

	var left_v := VBoxContainer.new()
	left_v.custom_minimum_size = Vector2(318, 0)
	left_v.add_theme_constant_override("separation", 6)
	hbox.add_child(left_v)

	# Handcrafted Brand Lockup: Custom Vector Bio-Mark + CLADE ZERO Typography
	var brand_h := HBoxContainer.new()
	brand_h.add_theme_constant_override("separation", 14)
	var emblem := _CladeEmblem.new()
	emblem.custom_minimum_size = Vector2(46, 46)
	emblem.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	brand_h.add_child(emblem)

	var brand_v := VBoxContainer.new()
	brand_v.add_theme_constant_override("separation", -4)
	var title_h := HBoxContainer.new()
	title_h.add_theme_constant_override("separation", 8)
	var t1 := Label.new()
	t1.text = "CLADE"
	t1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t1.add_theme_font_size_override("font_size", 46)
	t1.add_theme_color_override("font_color", Color.WHITE)
	var t2 := Label.new()
	t2.text = "ZERO"
	t2.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t2.add_theme_font_size_override("font_size", 46)
	t2.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	title_h.add_child(t1)
	title_h.add_child(t2)
	brand_v.add_child(title_h)

	var sub := Label.new()
	sub.text = "GLOBAL OUTBREAK STRATEGY"
	sub.add_theme_font_override("font", ThemeFactory.font_mono())
	sub.add_theme_font_size_override("font_size", 11)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	brand_v.add_child(sub)
	brand_h.add_child(brand_v)
	left_v.add_child(brand_h)

	var rule := ColorRect.new()
	rule.custom_minimum_size = Vector2(280, 1)
	rule.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	rule.color = Color(0.85, 0.16, 0.18, 0.55)
	left_v.add_child(rule)

	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 22)
	left_v.add_child(gap)

	# Primary Action CTA
	var btn_new := Button.new()
	btn_new.text = "NEW CAMPAIGN"
	btn_new.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn_new.custom_minimum_size = Vector2(290, 48)
	ThemeFactory.style_accent_button(btn_new, ThemeFactory.COL_CRIMSON, 19)
	btn_new.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		GameState.pending_loaded_state = null
		get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn")
	)
	left_v.add_child(btn_new)

	# Compact Resume Card (cleanly tucked right under New Campaign when an autosave exists)
	_continue_card = PanelContainer.new()
	_continue_card.custom_minimum_size = Vector2(290, 0)
	_continue_card.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(0, 0))
	var cont_v := VBoxContainer.new()
	cont_v.add_theme_constant_override("separation", 0)
	_btn_continue = Button.new()
	_btn_continue.text = "RESUME CAMPAIGN"
	_btn_continue.custom_minimum_size = Vector2(290, 36)
	ThemeFactory.style_nav_item(_btn_continue, ThemeFactory.COL_CYAN, 15)
	_btn_continue.pressed.connect(_on_continue_pressed)
	cont_v.add_child(_btn_continue)
	_continue_info = Label.new()
	_continue_info.add_theme_font_override("font", ThemeFactory.font_mono())
	_continue_info.add_theme_font_size_override("font_size", 11)
	_continue_info.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	var ci_m := MarginContainer.new()
	ci_m.add_theme_constant_override("margin_left", 14)
	ci_m.add_theme_constant_override("margin_bottom", 7)
	ci_m.add_child(_continue_info)
	cont_v.add_child(ci_m)
	_continue_card.add_child(cont_v)
	left_v.add_child(_continue_card)
	_refresh_continue_state()

	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 8)
	left_v.add_child(gap2)

	# Editorial Borderless Navigation Entries (left accent indicator on hover!)
	for nav in [
		["SCENARIOS", ThemeFactory.COL_AMBER, _show_scenarios_modal],
		["TUTORIAL", ThemeFactory.COL_CYAN, _on_tutorial_pressed],
		["GENETIC MODIFIERS", ThemeFactory.COL_EMERALD, _show_unlocks_modal],
		["CAREER STATISTICS", ThemeFactory.COL_TEXT, _show_stats_modal],
		["OPTIONS", ThemeFactory.COL_CYAN, _show_options_modal],
		["CREDITS", ThemeFactory.COL_TEXT_MUTED, _show_credits_modal],
	]:
		var b := Button.new()
		b.text = str(nav[0])
		b.custom_minimum_size = Vector2(290, 36)
		ThemeFactory.style_nav_item(b, nav[1], 15)
		b.pressed.connect(nav[2])
		left_v.add_child(b)

	var sp_bot := Control.new()
	sp_bot.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_child(sp_bot)

	var btn_exit := Button.new()
	btn_exit.text = "QUIT TO DESKTOP"
	btn_exit.custom_minimum_size = Vector2(220, 34)
	ThemeFactory.style_nav_item(btn_exit, ThemeFactory.COL_CRIMSON, 14)
	btn_exit.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	btn_exit.pressed.connect(func(): get_tree().quit())
	left_v.add_child(btn_exit)

	# Right side stays OPEN to showcase the living Earth map + restrained career telemetry bar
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
	stamp.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.055, 0.064, 0.078, 0.88), ThemeFactory.COL_BORDER, 2, 1, 16, 8))
	var c := GameState.career
	var st_lbl := Label.new()
	st_lbl.text = "182 COUNTRIES   |   VICTORIES %d   |   BEST SCORE %s   |   MODIFIERS %d/12   |   v4.0" % [
		int(c.get("victories", 0)),
		FormatUtil.format_commas(float(c.get("best_score", 0))),
		(c.get("unlocked_modifiers", []) as Array).size(),
	]
	st_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	st_lbl.add_theme_font_size_override("font_size", 11)
	st_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	stamp.add_child(st_lbl)
	stamp_h.add_child(stamp)
	right_sp.add_child(stamp_h)

	# --- SHARED MODAL & DEDICATED OPTIONS MODAL ---
	_build_modal()
	_options_modal = OptionsModal.new()
	add_child(_options_modal)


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
	dim.color = Color(0.015, 0.018, 0.024, 0.80)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.add_child(ctr)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(860, 580)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	ctr.add_child(card)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	card.add_child(v)

	var top_p := PanelContainer.new()
	top_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.066, 0.074, 0.090, 1.0), Color(0, 0, 0, 0), 0, 0, 24, 16))
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 1)
	_modal_title = Label.new()
	_modal_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_modal_title.add_theme_font_size_override("font_size", 26)
	tv.add_child(_modal_title)
	_modal_sub = Label.new()
	_modal_sub.add_theme_font_override("font", ThemeFactory.font_mono())
	_modal_sub.add_theme_font_size_override("font_size", 11)
	_modal_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_modal_sub)
	hdr.add_child(tv)

	var bx := Button.new()
	bx.text = "CLOSE"
	bx.custom_minimum_size = Vector2(96, 34)
	bx.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(bx, 12)
	bx.pressed.connect(func():
		AudioManager.play_sfx("ui_close")
		_modal_layer.visible = false
	)
	hdr.add_child(bx)
	top_p.add_child(hdr)
	v.add_child(top_p)
	v.add_child(ThemeFactory.make_divider(false))

	var body_m := MarginContainer.new()
	body_m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body_m.add_theme_constant_override("margin_left", 24)
	body_m.add_theme_constant_override("margin_right", 24)
	body_m.add_theme_constant_override("margin_top", 18)
	body_m.add_theme_constant_override("margin_bottom", 20)
	v.add_child(body_m)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_modal_content = VBoxContainer.new()
	_modal_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_modal_content.add_theme_constant_override("separation", 12)
	sc.add_child(_modal_content)
	body_m.add_child(sc)


func _open_modal(title_s: String, sub_s: String = "") -> void:
	AudioManager.play_sfx("ui_open")
	_modal_title.text = title_s
	_modal_sub.text = sub_s
	_modal_sub.visible = (sub_s != "")
	for ch in _modal_content.get_children():
		ch.queue_free()
	_modal_layer.visible = true


func _refresh_continue_state() -> void:
	if GameState.has_continue_save():
		var sum: Dictionary = SaveManager.read_summary(GameState.AUTOSAVE_PATH)
		_continue_card.visible = true
		_btn_continue.disabled = false
		_continue_info.text = "%s (%s)  •  Day %d  •  %d/182  •  Cure %.0f%%" % [
			str(sum.get("strain_name", "Clade")),
			str(sum.get("archetype_id", "bacteria")).to_upper(),
			int(sum.get("day", 0)),
			int(sum.get("regions_reached", 1)),
			float(sum.get("research_progress", 0.0)),
		]
	else:
		_continue_card.visible = false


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


func _show_options_modal() -> void:
	_options_modal.open("display")


func _show_scenarios_modal() -> void:
	_open_modal("SCENARIOS", "CURATED STARTING CONDITIONS & STRATEGIC CHALLENGES")
	var presets := [
		{
			"title": "GREENLAND ZERO",
			"tag": "BACTERIA  •  NORMAL  •  ORIGIN: GREENLAND",
			"accent": ThemeFactory.COL_AMBER,
			"desc": "Infiltrate from isolated Arctic Greenland with Cryophile Core. Breach North Atlantic shipping corridors before sea ports lock down.",
			"cfg": {"strain_name": "Borealis-X", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "grl", "modifier_ids": ["adp_cryophile"], "seed": 91011, "skip_origin_picker": true},
		},
		{
			"title": "EAST ASIAN DRIFT",
			"tag": "VIRUS  •  BRUTAL  •  ORIGIN: CHINA",
			"accent": ThemeFactory.COL_CRIMSON,
			"desc": "Unleash hyper-mutable Virex-9 across densely bordered Eurasia on Brutal difficulty. Ride spontaneous mutations before global labs seal borders.",
			"cfg": {"strain_name": "Virex-Delta", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": ["cat_metabolic"], "seed": 54321, "skip_origin_picker": true},
		},
		{
			"title": "MADAGASCAR SPORES",
			"tag": "FUNGUS  •  NORMAL  •  ORIGIN: MADAGASCAR",
			"accent": ThemeFactory.COL_EMERALD,
			"desc": "Begin dormant mycelial colonization on isolated Madagascar. Command targeted Spore Volleys to leapfrog closed sea lanes across every continent.",
			"cfg": {"strain_name": "Myco-Veil", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "mdg", "modifier_ids": ["vec_maritime"], "seed": 77889, "skip_origin_picker": true},
		},
	]
	for p in presets:
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(0, 0))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 0)
		var stripe := ColorRect.new()
		stripe.color = p["accent"]
		stripe.custom_minimum_size = Vector2(4, 0)
		h.add_child(stripe)

		var cm := MarginContainer.new()
		cm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cm.add_theme_constant_override("margin_left", 18)
		cm.add_theme_constant_override("margin_right", 18)
		cm.add_theme_constant_override("margin_top", 14)
		cm.add_theme_constant_override("margin_bottom", 14)
		var ih := HBoxContainer.new()
		ih.add_theme_constant_override("separation", 18)

		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 4)
		var l1 := Label.new()
		l1.text = str(p["title"])
		l1.add_theme_font_override("font", ThemeFactory.font_display_bold())
		l1.add_theme_font_size_override("font_size", 21)
		v.add_child(l1)
		var l_tag := Label.new()
		l_tag.text = str(p["tag"])
		l_tag.add_theme_font_override("font", ThemeFactory.font_mono())
		l_tag.add_theme_font_size_override("font_size", 11)
		l_tag.add_theme_color_override("font_color", p["accent"])
		v.add_child(l_tag)
		var l2 := Label.new()
		l2.text = str(p["desc"])
		l2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l2.add_theme_font_size_override("font_size", 13)
		l2.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		v.add_child(l2)
		ih.add_child(v)

		var btn := Button.new()
		btn.text = "DEPLOY  →"
		btn.custom_minimum_size = Vector2(138, 40)
		btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ThemeFactory.style_accent_button(btn, ThemeFactory.COL_CRIMSON, 15)
		var cfg_copy: Dictionary = p["cfg"]
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			GameState.pending_loaded_state = null
			GameState.pending_campaign_config = cfg_copy
			get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")
		)
		ih.add_child(btn)
		cm.add_child(ih)
		h.add_child(cm)
		card.add_child(h)
		_modal_content.add_child(card)


func _show_unlocks_modal() -> void:
	var sdata := SimData.get_shared()
	var unlocked_cnt: int = (GameState.career.get("unlocked_modifiers", []) as Array).size()
	_open_modal("GENETIC MODIFIERS", "%d OF %d MODIFIERS UNLOCKED  •  EQUIP UP TO 1 PER SLOT IN CAMPAIGN SETUP" % [unlocked_cnt, sdata.modifiers.size()])

	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 14)
	_modal_content.add_child(cols)

	var slot_meta := [
		["catalyst", "CATALYST", ThemeFactory.COL_AMBER],
		["vector", "VECTOR", ThemeFactory.COL_CRIMSON_HOT],
		["adaptation", "ADAPTATION", ThemeFactory.COL_CYAN],
	]
	for sm in slot_meta:
		var slot_id: String = str(sm[0])
		var col_v := VBoxContainer.new()
		col_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col_v.add_theme_constant_override("separation", 8)
		col_v.add_child(ThemeFactory.make_section_header(str(sm[1]), sm[2]))
		for mod in sdata.modifiers_by_slot.get(slot_id, []):
			var unl: bool = GameState.is_modifier_unlocked(str(mod["id"]))
			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(12, 10))
			var v := VBoxContainer.new()
			v.add_theme_constant_override("separation", 4)
			var h := HBoxContainer.new()
			var nm := Label.new()
			nm.text = str(mod["name"])
			nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
			nm.add_theme_font_size_override("font_size", 16)
			nm.add_theme_color_override("font_color", ThemeFactory.COL_TEXT if unl else ThemeFactory.COL_TEXT_MUTED)
			h.add_child(nm)
			var st := Label.new()
			st.text = "UNLOCKED" if unl else "LOCKED"
			st.add_theme_font_override("font", ThemeFactory.font_mono())
			st.add_theme_font_size_override("font_size", 10)
			st.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if unl else ThemeFactory.COL_TEXT_MUTED)
			h.add_child(st)
			v.add_child(h)
			var d := Label.new()
			d.text = str(mod["desc"]) if unl else ("Unlock: " + str(mod["unlock_label"]))
			d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			d.add_theme_font_size_override("font_size", 12)
			d.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			v.add_child(d)
			card.add_child(v)
			col_v.add_child(card)
		cols.add_child(col_v)


func _show_stats_modal() -> void:
	_open_modal("CAREER STATISTICS", "LIFETIME CAMPAIGN TELEMETRY & ARCHETYPE MASTERY")
	var c: Dictionary = GameState.career
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	var kpis := [
		["VICTORIES", str(int(c.get("victories", 0))), ThemeFactory.COL_EMERALD],
		["HIGHEST SCORE", FormatUtil.format_commas(float(c.get("best_score", 0))), ThemeFactory.COL_AMBER],
		["COUNTRIES PEAK", "%d / 182" % int(c.get("max_regions_reached", 0)), ThemeFactory.COL_CRIMSON_HOT],
		["CAMPAIGNS PLAYED", str(int(c.get("campaigns_completed", 0))), ThemeFactory.COL_TEXT],
		["MUTAGEN HARVESTED", FormatUtil.format_commas(float(c.get("total_mp_collected", 0))), ThemeFactory.COL_CYAN],
		["MODIFIERS", "%d / 12" % (c.get("unlocked_modifiers", []) as Array).size(), ThemeFactory.COL_EMERALD],
	]
	for k in kpis:
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tile.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(16, 12))
		var tv := VBoxContainer.new()
		tv.add_theme_constant_override("separation", 2)
		var kl := Label.new()
		kl.text = str(k[0])
		kl.add_theme_font_override("font", ThemeFactory.font_mono())
		kl.add_theme_font_size_override("font_size", 10)
		kl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		tv.add_child(kl)
		var vl := Label.new()
		vl.text = str(k[1])
		vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		vl.add_theme_font_size_override("font_size", 28)
		vl.add_theme_color_override("font_color", k[2])
		tv.add_child(vl)
		tile.add_child(tv)
		grid.add_child(tile)
	_modal_content.add_child(grid)

	_modal_content.add_child(ThemeFactory.make_section_header("ARCHETYPE RECORD", ThemeFactory.COL_CRIMSON))
	var va: Dictionary = c.get("victories_by_archetype", {})
	var ah := HBoxContainer.new()
	ah.add_theme_constant_override("separation", 12)
	for a_info in [["bacteria", "BACTERIA", ThemeFactory.COL_AMBER], ["virus", "VIRUS", ThemeFactory.COL_CRIMSON_HOT], ["fungus", "FUNGUS", ThemeFactory.COL_EMERALD]]:
		var p := PanelContainer.new()
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		p.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(14, 10))
		var pv := VBoxContainer.new()
		var nl := Label.new()
		nl.text = str(a_info[1])
		nl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nl.add_theme_font_size_override("font_size", 16)
		nl.add_theme_color_override("font_color", a_info[2])
		pv.add_child(nl)
		var wl := Label.new()
		wl.text = "%d Victories" % int(va.get(a_info[0], 0))
		wl.add_theme_font_override("font", ThemeFactory.font_mono())
		wl.add_theme_font_size_override("font_size", 12)
		wl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		pv.add_child(wl)
		p.add_child(pv)
		ah.add_child(p)
	_modal_content.add_child(ah)


func _show_credits_modal() -> void:
	_open_modal("CREDITS & LICENSES", "CLADE ZERO v4.0  •  BUILT IN GODOT 4.7")
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 16)
	var left_p := PanelContainer.new()
	left_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_p.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(16, 14))
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 8)
	lv.add_child(ThemeFactory.make_section_header("SIMULATION & GEOGRAPHY", ThemeFactory.COL_CYAN))
	var lt := Label.new()
	lt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lt.add_theme_font_size_override("font_size", 13)
	lt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lt.text = "Real-world boundaries for 182 sovereign countries and territories are derived from Natural Earth 50m vector data (Public Domain / CC0).\n\nAll populations, outbreak mechanics, upgrade trees, transit routes, and Cure dynamics are completely synthetic and fictional."
	lv.add_child(lt)
	left_p.add_child(lv)
	cols.add_child(left_p)

	var right_p := PanelContainer.new()
	right_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_p.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(16, 14))
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 8)
	rv.add_child(ThemeFactory.make_section_header("ARTWORK, AUDIO & TYPOGRAPHY", ThemeFactory.COL_AMBER))
	var rt := Label.new()
	rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rt.add_theme_font_size_override("font_size", 13)
	rt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	rt.text = "3D dark-field scanning electron microscopy renders produced in Blender 5.2 Cycles.\n\nOriginal dark-field ambient soundtrack and synthesized bio-telemetry SFX.\n\nFonts: Rajdhani, Barlow, and IBM Plex Mono (SIL Open Font License 1.1)."
	rv.add_child(rt)
	right_p.add_child(rv)
	cols.add_child(right_p)
	_modal_content.add_child(cols)


func _unhandled_input(event: InputEvent) -> void:
	if _modal_layer.visible and event.is_action_pressed("ui_cancel"):
		_modal_layer.visible = false
		get_viewport().set_input_as_handled()


class _CladeEmblem extends Control:
	## Crisp custom-drawn hexagonal bio-reticle emblem for the Clade Zero title lockup.
	func _draw() -> void:
		var c := size * 0.5
		var r: float = minf(size.x, size.y) * 0.45
		var pts := PackedVector2Array()
		for i in range(6):
			var a: float = -PI * 0.5 + float(i) * (TAU / 6.0)
			pts.append(c + Vector2(cos(a), sin(a)) * r)
		draw_colored_polygon(pts, Color(0.11, 0.03, 0.04, 0.92))
		var closed := pts.duplicate()
		closed.append(pts[0])
		draw_polyline(closed, ThemeFactory.COL_CRIMSON, 2.0, true)
		# Three radial clade lobes inside hex
		for i in range(3):
			var a: float = -PI * 0.5 + float(i) * (TAU / 3.0)
			var p := c + Vector2(cos(a), sin(a)) * (r * 0.44)
			draw_line(c, p, Color(0.95, 0.25, 0.22, 0.78), 1.8, true)
			draw_circle(p, r * 0.17, ThemeFactory.COL_CRIMSON_HOT)
		draw_circle(c, r * 0.19, Color(0.06, 0.07, 0.09, 1.0))
		draw_arc(c, r * 0.19, 0.0, TAU, 18, Color.WHITE, 1.5, true)
