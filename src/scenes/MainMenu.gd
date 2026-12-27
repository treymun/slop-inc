extends Control

## Main menu for Slop Inc.
## Full-bleed live world map with active arterial outbreak & flight radar,
## editorial left-accented typographic command rail (zero stacked grey HTML boxes),
## handcrafted modals for Scenarios, Genetic Modifiers, Career Stats, Credits, and tabbed Options.

var _bg_map: WorldMapView
var _demo_engine: SimEngine
var _archive_world: SimState
var _menu_latitude := 0.34
var _modal_layer: Control
var _modal_title: Label
var _modal_sub: Label
var _modal_content: VBoxContainer
var _options_modal: OptionsModal
var _btn_continue: Button
var _continue_card: PanelContainer
var _continue_info: Label
var _bulletin: VBoxContainer
var _globe_readout: Control = null
var _archive_caption: Label
var _bulletin_lines: Array[Label] = []
var _bulletin_items: Array[String] = []
var _bulletin_pos: int = 0
var _bulletin_t: float = 0.0
var _drift_t: float = 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Use the era, countries, bulletin and final state from the same campaign.
	# Before the first finish (or after archive removal) use the live demo.
	var sd: SimData = SimData.get_shared()
	var menu_era: String = str(GameState.career.get("last_era", sd.default_era_id()))
	_archive_world = GameState.latest_world()
	if _archive_world != null:
		if _archive_world.regions.is_empty() or not (sd.balance.get("eras", {}) as Dictionary).has(_archive_world.era_id):
			_archive_world = null
		else:
			menu_era = _archive_world.era_id
	if not (sd.balance.get("eras", {}) as Dictionary).has(menu_era):
		menu_era = sd.default_era_id()
	sd.apply_era(menu_era)
	theme = ThemeFactory.get_theme()   # after the era switch, so plain labels and buttons wear the era's skin too
	AudioManager.set_gramophone(str(sd.era.get("music", "")) == "gramophone")
	_build_ui()
	_intro()
	AudioManager.play_music("menu_ambient")
	get_viewport().size_changed.connect(func():
		if _modal_layer != null and _modal_layer.visible:
			_fit_modal())
	set_process(true)


var _left_col: VBoxContainer = null

## The menu column eases in item by item on arrival.
func _intro() -> void:
	if _left_col == null or bool(GameState.settings.get("reduced_motion", false)) or DisplayServer.get_name() == "headless":
		return
	var i: int = 0
	for ch in _left_col.get_children():
		if not (ch is CanvasItem) or not ch.visible or ch.get_class() == "Control":
			continue
		var c := ch as CanvasItem
		c.modulate.a = 0.0
		var tw := create_tween()
		tw.tween_interval(0.035 + 0.024 * float(i))
		tw.tween_property(c, "modulate:a", 1.0, 0.27).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		i += 1


func _build_ui() -> void:
	# 1. Full-bleed live animated world map with ambient vascular outbreak preview!
	_bg_map = WorldMapView.new()
	_bg_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bg_map.zoom = 1.24
	_bg_map.target_zoom = 1.24
	_bg_map.cam_center = Vector2(0.56, 0.42)
	_bg_map.target_cam_center = Vector2(0.56, 0.42)
	_bg_map.hover_card_enabled = false
	_bg_map.label_clip_left = 440.0
	add_child(_bg_map)

	_demo_engine = SimEngine.new(SimData.get_shared())
	if _archive_world != null:
		# Read only. A cinematic globe doesn't draw tokens or step the engine.
		_demo_engine.state = _archive_world
		_bg_map.replay_lift = 0.55
	else:
		_demo_engine.start_new_campaign({
			"strain_name": "Blight-9",
			"archetype_id": "bacteria",
			"difficulty_id": "standard",
			"starting_region_id": "egy",
			"seed": 9901,
			"era": SimData.get_shared().era_id,
		})
		_demo_engine.state.mp = 140
		for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_bird_1", "ab_heat_1", "sy_coughing", "sy_rash"]:
			_demo_engine.evolve(nid)
		for _i in range(620):
			_demo_engine.step_tick()
		_demo_engine.state.collectibles.clear()
	_bg_map.bind_state(_demo_engine.state)
	# Shown through the 3D globe: it turns slowly on the right, clear of the menu column, with the night side
	# kept toward you so the outbreak glows (the flat map keeps running underneath as the globe's texture)
	var globe := GlobeView.new()
	globe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(globe)
	globe.setup(_bg_map)
	_bg_map.globe = globe
	var origin_def: Dictionary = SimData.get_shared().region_by_id.get(_demo_engine.state.starting_region_id, {})
	var origin_uv: Array = origin_def.get("uv_center", [0.57, 0.4])
	if _archive_world != null:
		_menu_latitude = clampf(deg_to_rad(GlobeView.LAT_MAX - float(origin_uv[1]) * GlobeView.LAT_SPAN), -0.86, 0.86)
	globe.set_cinematic(0.15, Vector2(float(origin_uv[0]) + 15.0 / 360.0, float(origin_uv[1])), 3.6, _menu_latitude)

	# Silky-smooth GPU left-side gradient scrim (rich obsidian falloff, zero banding)
	var ink: Color = ThemeFactory.COL_BG_DEEP
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.25, 0.37, 0.55, 1.0])
	grad.colors = PackedColorArray([
		Color(ink, 1.0),
		Color(ink, 0.985),
		Color(ink, 0.55),
		Color(ink, 0.0),
		Color(ink, 0.0),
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
	# A low fade along the bottom edge so the career strip sits on ink, not on the map
	var g2 := Gradient.new()
	g2.offsets = PackedFloat32Array([0.0, 0.78, 1.0])
	g2.colors = PackedColorArray([Color(ink, 0.0), Color(ink, 0.0), Color(ink, 0.85)])
	var gt2 := GradientTexture2D.new()
	gt2.gradient = g2
	gt2.width = 16
	gt2.height = 256
	gt2.fill_from = Vector2(0.5, 0.0)
	gt2.fill_to = Vector2(0.5, 1.0)
	var scrim_b := TextureRect.new()
	scrim_b.texture = gt2
	scrim_b.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	scrim_b.stretch_mode = TextureRect.STRETCH_SCALE
	scrim_b.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim_b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(scrim_b)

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
	_left_col = left_v
	left_v.custom_minimum_size = Vector2(318, 0)
	left_v.add_theme_constant_override("separation", 6)
	hbox.add_child(left_v)

	# Brand lockup: hex emblem + SLOP INC wordmark
	var brand_h := HBoxContainer.new()
	brand_h.add_theme_constant_override("separation", 14)
	var emblem := _CladeEmblem.new()
	emblem.custom_minimum_size = Vector2(46, 46)
	emblem.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	brand_h.add_child(emblem)

	var sk: String = ThemeFactory.skin
	var brand_v := VBoxContainer.new()
	brand_v.add_theme_constant_override("separation", -4 if sk != "e1919" else 0)
	var title_h := HBoxContainer.new()
	title_h.add_theme_constant_override("separation", 8)
	var t1 := Label.new()
	t1.text = "SLOP" if sk != "e1919" else "Slop,"
	t1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t1.add_theme_font_size_override("font_size", 46 if sk != "modern" else 44)
	t1.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	var t2 := Label.new()
	t2.text = "INC" if sk != "e1919" else "Inc."
	t2.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t2.add_theme_font_size_override("font_size", 46 if sk != "modern" else 44)
	t2.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT if sk != "e1919" else ThemeFactory.COL_AMBER)
	title_h.add_child(t1)
	title_h.add_child(t2)
	brand_v.add_child(title_h)

	var sub := Label.new()
	# 1919: a period company line; 2019: the network's slogan; modern: crisis-ops designation
	sub.text = {"e1919": "PURVEYORS OF PESTILENCE  ·  EST. MCMXIX", "e2019": "A  GLOBAL  OUTBREAK  STRATEGY"}.get(sk, "GLOBAL OUTBREAK SIMULATION  ·  CRISIS OPS")
	sub.add_theme_font_override("font", ThemeFactory.font_caps())
	sub.add_theme_font_size_override("font_size", 11)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	brand_v.add_child(sub)
	brand_h.add_child(brand_v)
	left_v.add_child(brand_h)

	var rule_h := HBoxContainer.new()
	rule_h.add_theme_constant_override("separation", 0)
	rule_h.custom_minimum_size = Vector2(290, 2)
	rule_h.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var rule_a := ColorRect.new()
	rule_a.custom_minimum_size = Vector2(54, 2)
	rule_a.color = ThemeFactory.COL_CRIMSON if sk != "e1919" else ThemeFactory.COL_AMBER
	rule_h.add_child(rule_a)
	var rule_b := ColorRect.new()
	rule_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rule_b.custom_minimum_size = Vector2(0, 1)
	rule_b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rule_b.color = ThemeFactory.COL_BORDER_BRIGHT
	rule_h.add_child(rule_b)
	left_v.add_child(rule_h)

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
		GameState.goto_scene("res://src/scenes/CampaignSetup.tscn")
	)
	left_v.add_child(btn_new)

	# Compact Resume Card (cleanly tucked right under New Campaign when an autosave exists)
	_continue_card = PanelContainer.new()
	_continue_card.custom_minimum_size = Vector2(290, 0)
	# the saved game reads as a menu entry with its details under it, marked by a thin rule, not a box
	var cc_sb := StyleBoxFlat.new()
	cc_sb.bg_color = Color(0, 0, 0, 0)
	cc_sb.border_color = Color(ThemeFactory.COL_CRIMSON, 0.6)
	cc_sb.border_width_left = 2
	cc_sb.content_margin_top = 2
	cc_sb.content_margin_bottom = 2
	_continue_card.add_theme_stylebox_override("panel", cc_sb)
	var cont_v := VBoxContainer.new()
	cont_v.add_theme_constant_override("separation", 0)
	_btn_continue = Button.new()
	_btn_continue.text = "RESUME CAMPAIGN"
	_btn_continue.custom_minimum_size = Vector2(290, 36)
	ThemeFactory.style_nav_item(_btn_continue, ThemeFactory.COL_CRIMSON, 15)
	# Inside its card the entry needs the same inset as the save details below it
	var cn := (_btn_continue.get_theme_stylebox("normal") as StyleBoxFlat).duplicate() as StyleBoxFlat
	cn.content_margin_left = 14
	cn.border_width_bottom = 0
	_btn_continue.add_theme_stylebox_override("normal", cn)
	_btn_continue.pressed.connect(_on_continue_pressed)
	cont_v.add_child(_btn_continue)
	_continue_info = Label.new()
	_continue_info.clip_text = true
	_continue_info.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_continue_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_continue_info.add_theme_font_override("font", ThemeFactory.font_mono())
	_continue_info.add_theme_font_size_override("font_size", 11)
	_continue_info.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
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
	var nav_i: int = 0
	for nav in [
		["Scenarios", ThemeFactory.COL_CRIMSON, _show_scenarios_modal],
		["Campaign library", ThemeFactory.COL_CRIMSON, _show_library],
		["Tutorial", ThemeFactory.COL_CRIMSON, _on_tutorial_pressed],
		["Genes", ThemeFactory.COL_CRIMSON, _show_unlocks_modal],
		["Career record", ThemeFactory.COL_CRIMSON, _show_stats_modal],
		["Tape archive", ThemeFactory.COL_CRIMSON, _show_tape_archive],
		["Options", ThemeFactory.COL_CRIMSON, _show_options_modal],
		["Credits", ThemeFactory.COL_CRIMSON, _show_credits_modal],
	]:
		nav_i += 1
		var b := Button.new()
		# Each era lists its menu its own way: a 1919 table of contents with roman numerals, 2019 broadcast
		# index numbers, a plain modern list with a chevron
		match sk:
			"e1919":
				b.text = "%s.   %s" % [["I", "II", "III", "IV", "V", "VI", "VII", "VIII"][nav_i - 1], str(nav[0])]
			"e2019":
				b.text = "%02d   %s" % [nav_i, str(nav[0]).to_upper()]
			_:
				b.text = "%02d  ·  %s" % [nav_i, str(nav[0]).to_upper()]
		b.custom_minimum_size = Vector2(290, 32)
		ThemeFactory.style_nav_item(b, nav[1], 15)
		if sk == "e1919":
			b.add_theme_font_override("font", ThemeFactory.font_display())
			b.add_theme_font_size_override("font_size", 18)
		b.pressed.connect(nav[2])
		left_v.add_child(b)

	var sp_bot := Control.new()
	sp_bot.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_v.add_child(sp_bot)

	# What the globe is showing: the demo outbreak's own numbers, set as three figures (the gap between the menu
	# and the wire feed was empty)
	_globe_readout = _build_globe_readout()
	left_v.add_child(_globe_readout)
	var sp_mid := Control.new()
	sp_mid.custom_minimum_size = Vector2(0, 18)
	left_v.add_child(sp_mid)
	_globe_readout.set_meta("gap", sp_mid)

	# A quiet wire feed from the outbreak running behind the menu (the SNN bulletin)
	_bulletin = VBoxContainer.new()
	_bulletin.custom_minimum_size = Vector2(300, 0)
	_bulletin.add_theme_constant_override("separation", 6)
	var bh := HBoxContainer.new()
	bh.add_theme_constant_override("separation", 8)
	var tag := Label.new()
	tag.text = " WIRE " if EraStyle.is_1919() else " SNN "
	tag.add_theme_font_override("font", ThemeFactory.font_display_bold())
	tag.add_theme_font_size_override("font_size", 11)
	tag.add_theme_color_override("font_color", Color.WHITE)
	var tag_bg := StyleBoxFlat.new()
	tag_bg.bg_color = Color(0.52, 0.38, 0.20) if EraStyle.is_1919() else ThemeFactory.COL_CRIMSON
	tag_bg.content_margin_left = 5
	tag_bg.content_margin_right = 5
	tag_bg.content_margin_top = 1
	tag_bg.content_margin_bottom = 1
	tag_bg.set_corner_radius_all(1)
	tag.add_theme_stylebox_override("normal", tag_bg)
	bh.add_child(tag)
	var bt := Label.new()
	bt.text = "TELEGRAMS FROM ABROAD" if EraStyle.is_1919() else ("WORLD BULLETIN  ·  2019" if EraStyle.era_id() == "e2019" else "WORLD BULLETIN")
	bt.add_theme_font_override("font", ThemeFactory.font_caps())
	bt.add_theme_font_size_override("font_size", 11)
	bt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	bh.add_child(bt)
	_bulletin.add_child(bh)
	for _k in range(3):
		var l := Label.new()
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(300, 0)
		l.add_theme_font_size_override("font_size", 12)
		l.add_theme_color_override("font_color", Color(0.70, 0.68, 0.64))
		if EraStyle.get_b("telegram"):
			l.add_theme_font_override("font", ThemeFactory.font_mono())
			l.add_theme_font_size_override("font_size", 11)
		_bulletin.add_child(l)
		_bulletin_lines.append(l)
	left_v.add_child(_bulletin)
	var sp_bot2 := Control.new()
	sp_bot2.custom_minimum_size = Vector2(0, 18)
	left_v.add_child(sp_bot2)
	_bulletin_items.clear()
	for ev in _demo_engine.state.event_log:
		# the story of the demo outbreak and the era's real events; not the world events, whose copy is game rules
		# ("bird-borne spread is up 55% for 35 days")
		if str(ev.get("kind", "")) in ["milestone", "collapse", "alert", "research", "economy", "response", "world", "letter"] or str(ev.get("tag", "")) in ["official", "joke"]:
			_bulletin_items.append(EraStyle.voice(str(ev.get("text", ""))))
	_rotate_bulletin()

	var btn_exit := Button.new()
	btn_exit.text = "QUIT TO DESKTOP"
	btn_exit.custom_minimum_size = Vector2(220, 34)
	ThemeFactory.style_nav_item(btn_exit, ThemeFactory.COL_CRIMSON, 14)
	btn_exit.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	btn_exit.pressed.connect(func(): get_tree().quit())
	btn_exit.visible = not OS.has_feature("web")   # a browser tab can't be quit from inside the page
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

	# When a resume slot pushes the full readout off the rail, keep the
	# origin of the globe clear without displacing any campaign controls.
	if _archive_world != null:
		_archive_caption = Label.new()
		_archive_caption.text = "%s   ·   DAY %d   ·   %s" % [
			"LAST DISPATCH" if EraStyle.is_1919() else "LAST CAMPAIGN",
			_archive_world.get_day(), _archive_world.strain_name.to_upper()]
		_archive_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_archive_caption.clip_text = true
		_archive_caption.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_archive_caption.add_theme_font_override("font", ThemeFactory.font_caps())
		_archive_caption.add_theme_font_size_override("font_size", 13)
		_archive_caption.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
		_archive_caption.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.86))
		_archive_caption.add_theme_constant_override("shadow_outline_size", 3)
		_archive_caption.visible = false
		right_sp.add_child(_archive_caption)

	var stamp_h := HBoxContainer.new()
	stamp_h.alignment = BoxContainer.ALIGNMENT_END
	stamp_h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var stamp := PanelContainer.new()
	var stamp_sb := StyleBoxFlat.new()
	stamp_sb.bg_color = Color(0, 0, 0, 0)
	stamp_sb.border_color = ThemeFactory.COL_HAIRLINE
	stamp_sb.border_width_top = 1
	stamp_sb.content_margin_top = 8
	stamp_sb.content_margin_left = 4
	stamp.add_theme_stylebox_override("panel", stamp_sb)
	var c := GameState.career
	var st_lbl := Label.new()
	st_lbl.text = "%d COUNTRIES   ·   %s   ·   BEST %s   ·   %d/%d GENES   ·   V%s" % [SimData.get_shared().regions.size(),
		("1 VICTORY" if int(c.get("victories", 0)) == 1 else "%d VICTORIES" % int(c.get("victories", 0))),
		FormatUtil.format_commas(float(c.get("best_score", 0))),
		(c.get("unlocked_modifiers", []) as Array).size(), SimData.get_shared().modifiers.size(),
		ProjectSettings.get_setting("application/config/version", ""),
	]
	st_lbl.add_theme_font_override("font", ThemeFactory.font_caps())
	st_lbl.add_theme_font_size_override("font_size", 12)
	st_lbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	stamp.add_child(st_lbl)
	stamp_h.add_child(stamp)
	right_sp.add_child(stamp_h)

	# --- SHARED MODAL & DEDICATED OPTIONS MODAL ---
	_build_modal()
	_options_modal = OptionsModal.new()
	add_child(_options_modal)


func _build_globe_readout() -> Control:
	var st: SimState = _demo_engine.state
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var hd := Label.new()
	var era_word: String = "ON THE GLOBE" if not EraStyle.is_1919() else "ON THE GLOBE, BY WIRE"
	if _archive_world != null:
		era_word = "LAST CAMPAIGN" if not EraStyle.is_1919() else "LAST DISPATCH"
	hd.text = "%s  ·  %s" % [era_word, st.strain_name.to_upper()]
	hd.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	hd.clip_text = true
	hd.add_theme_font_override("font", ThemeFactory.font_caps())
	hd.add_theme_font_size_override("font_size", 11)
	hd.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(hd)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	var dead_share: float = (st.global_collapsed + st.global_risen) / maxf(1.0, st.total_pop)
	for fig in [
		["DAY", str(st.get_day()), ThemeFactory.COL_TEXT],
		["COUNTRIES", str(st.regions_reached), ThemeFactory.COL_AMBER],
		["INFECTED", FormatUtil.format_pop(st.global_active), ThemeFactory.COL_CRIMSON_HOT],
		["DEAD", FormatUtil.format_pct(dead_share), Color(ThemeFactory.COL_TEXT, 0.75)],
	]:
		var fv := VBoxContainer.new()
		fv.add_theme_constant_override("separation", 0)
		var n := Label.new()
		n.text = str(fig[1])
		n.add_theme_font_override("font", ThemeFactory.font_display_bold())
		n.add_theme_font_size_override("font_size", 22)
		n.add_theme_color_override("font_color", fig[2])
		fv.add_child(n)
		var k := Label.new()
		k.text = str(fig[0])
		k.add_theme_font_override("font", ThemeFactory.font_caps())
		k.add_theme_font_size_override("font_size", 9)
		k.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		fv.add_child(k)
		row.add_child(fv)
	v.add_child(row)
	return v


func _rotate_bulletin() -> void:
	if _bulletin_items.is_empty():
		_bulletin.visible = false
		return
	var n: int = _bulletin_items.size()
	for k in range(_bulletin_lines.size()):
		var item: String = _bulletin_items[(n - 1 - ((_bulletin_pos + k) % n) + n) % n]
		var l: Label = _bulletin_lines[k]
		l.text = item
		l.modulate.a = 1.0 - 0.28 * float(k)
	if not bool(GameState.settings.get("reduced_motion", false)):
		var top: Label = _bulletin_lines[0]
		top.modulate.a = 0.0
		create_tween().tween_property(top, "modulate:a", 1.0, 0.6)
	_bulletin_pos += 1


func _process(delta: float) -> void:
	_fit_left_col()
	_bulletin_t += delta
	if _bulletin_t >= 6.0:
		_bulletin_t = 0.0
		_rotate_bulletin()
	if bool(GameState.settings.get("reduced_motion", false)):
		return
	_drift_t += delta
	# The background globe turns by itself (GlobeView.set_cinematic); here its tilt only breathes a little
	if _bg_map.globe != null:
		_bg_map.globe._t_pitch = _menu_latitude + sin(_drift_t * 0.05) * 0.04


## Prefer the last campaign's figures over extra bulletin rows. In the
## demo, headlines still take priority. Keep the controls visible in both.
func _fit_left_col() -> void:
	if _left_col == null or _globe_readout == null or _bulletin == null:
		return
	var avail: float = get_viewport_rect().size.y - 84.0   # the rail's top and bottom margins
	var spacing := 2 if avail < 660.0 else 6
	if _left_col.get_theme_constant("separation") != spacing:
		_left_col.add_theme_constant_override("separation", spacing)
	var sep: float = float(_left_col.get_theme_constant("separation"))
	var gap: Control = _globe_readout.get_meta("gap") as Control
	var base: float = 0.0
	var n_vis: int = 0
	for ch in _left_col.get_children():
		if ch == _globe_readout or ch == gap or ch == _bulletin or not (ch is Control) or not ch.visible:
			continue
		base += (ch as Control).get_combined_minimum_size().y
		n_vis += 1
	base += sep * float(n_vis - 1)
	var readout_h := _globe_readout.get_combined_minimum_size().y + gap.custom_minimum_size.y + sep * 2.0
	var reserved := readout_h if _archive_world != null and base + readout_h <= avail else 0.0
	var bsep: float = float(_bulletin.get_theme_constant("separation"))
	var head: float = (_bulletin.get_child(0) as Control).get_combined_minimum_size().y
	var lines: int = 0
	var bh: float = 0.0
	if not _bulletin_items.is_empty():
		var acc: float = head
		for k in range(mini(_bulletin_lines.size(), _bulletin_items.size())):
			var lh: float = _bulletin_lines[k].get_combined_minimum_size().y + bsep
			if base + reserved + acc + lh + sep > avail:
				break
			acc += lh
			lines = k + 1
		if lines > 0:
			bh = acc + sep
	var show_rd: bool = base + bh + readout_h <= avail
	if _archive_caption != null:
		_archive_caption.visible = not show_rd
	if _globe_readout.visible != show_rd:
		_globe_readout.visible = show_rd
		gap.visible = show_rd
	if _bulletin.visible != (lines > 0):
		_bulletin.visible = lines > 0
	for k in range(_bulletin_lines.size()):
		var on: bool = k < lines
		if _bulletin_lines[k].visible != on:
			_bulletin_lines[k].visible = on


## An unboxed column marked by a short stroke of its colour along the top.
func _stroke_style(col: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0)
	sb.border_color = Color(col.r, col.g, col.b, 0.75)
	sb.border_width_top = 2
	sb.content_margin_top = 10
	sb.content_margin_bottom = 6
	return sb


func _build_modal() -> void:
	_modal_layer = Control.new()
	_modal_layer.add_to_group("kb_nav_root")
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
	card.custom_minimum_size = Vector2(940, 0)
	card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	ThemeFactory.decorate_panel(card)
	ctr.add_child(card)
	_modal_card = card

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	card.add_child(v)

	var top_p := PanelContainer.new()
	var top_sb := StyleBoxEmpty.new()   # the title sits on the card itself, not in a band of its own
	top_sb.content_margin_left = 26
	top_sb.content_margin_right = 20
	top_sb.content_margin_top = 20
	top_sb.content_margin_bottom = 12
	top_p.add_theme_stylebox_override("panel", top_sb)
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 1)
	_modal_title = Label.new()
	_modal_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_modal_title.add_theme_font_size_override("font_size", 30)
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
	_modal_head = top_p

	var body_m := MarginContainer.new()
	body_m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body_m.add_theme_constant_override("margin_left", 26)
	body_m.add_theme_constant_override("margin_right", 26)
	body_m.add_theme_constant_override("margin_top", 6)
	body_m.add_theme_constant_override("margin_bottom", 20)
	v.add_child(body_m)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_modal_scroll = sc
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
	ThemeFactory.pop_in(_modal_layer)
	_fit_modal()


var _modal_scroll: ScrollContainer = null
var _modal_card: PanelContainer = null
var _modal_head: Control = null

## The modal fits its content (callers fill it right after opening), up to a comfortable height, and never
## taller than the window: at a large Interface Size the screen is only about 690 px high, and the card used to
## run off the bottom. Its list scrolls instead.
func _fit_modal() -> void:
	await get_tree().process_frame
	if _modal_scroll == null or _modal_content == null:
		return
	var h: float = _modal_content.get_combined_minimum_size().y
	var cap: float = 640.0
	if _modal_card != null and _modal_head != null and _modal_layer != null:
		var chrome: float = _modal_head.get_combined_minimum_size().y + 26.0 + _modal_card.get_theme_stylebox("panel").get_minimum_size().y
		cap = minf(cap, _modal_layer.size.y - 48.0 - chrome)
	_modal_scroll.custom_minimum_size.y = clampf(h + 4.0, 120.0, maxf(120.0, cap))


var _resume_id := ""


func _refresh_continue_state() -> void:
	if GameState.has_meta("return_world"):
		var return_id := str(GameState.get_meta("return_world"))
		GameState.remove_meta("return_world")
		_show_library.call_deferred(true, return_id)
	var rows := GameState.library.list_runs(false)
	_continue_card.visible = not rows.is_empty()
	if rows.is_empty():
		return
	# Tutorial saves remain accessible without displacing an ongoing campaign.
	var item: Dictionary = rows[0]
	for candidate in rows:
		if not candidate.get("tutorial", false):
			item = candidate
			break
	_resume_id = item.id
	_btn_continue.text = "RESUME TUTORIAL" if item.get("tutorial", false) else "RESUME CAMPAIGN"
	_continue_info.text = "%s\nDay %d  ·  %s  ·  Cure %d%%" % [
		_world_title(item), int(item.get("day", 0)), _country_count(int(item.get("regions_reached", 1))),
		int(item.get("research_progress", 0.0))]
	_btn_continue.tooltip_text = _continue_info.text


func _country_count(n: int) -> String:
	return "1 country" if n == 1 else "%d countries" % n


func _on_continue_pressed() -> void:
	_open_world(_resume_id)


func _world_title(row: Dictionary) -> String:
	var source := str(row.get("story", ""))
	if source.is_empty() or source in ["World", "World service"]:
		source = str(row.get("archetype_id", "campaign")).capitalize()
	if row.get("tutorial", false):
		source = "Tutorial"
	var caption := str(row.get("strain_name", "Campaign"))
	return "%s  ·  %s" % [caption, source]


func _shelf_label(parent: Control, caption: String, col: Color, font_size: int, heavy: bool = false) -> Label:
	var label := Label.new()
	label.text = caption
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_override("font", ThemeFactory.font_display_bold() if heavy else ThemeFactory.font_body())
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", col)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(label)
	return label


func _shelf_button(parent: Control, caption: String, action: Callable, main: bool = false) -> Button:
	var btn := Button.new()
	btn.text = caption
	btn.custom_minimum_size = Vector2(148, 36)
	btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if main:
		ThemeFactory.style_accent_button(btn, ThemeFactory.COL_CRIMSON, 13)
	else:
		ThemeFactory.style_ghost_button(btn, 13)
	btn.pressed.connect(action)
	parent.add_child(btn)
	return btn


func _show_library(completed: bool = false, focus_id: String = "") -> void:
	var active := GameState.library.list_runs(false)
	var finished := GameState.library.list_runs(true)
	_open_modal("CAMPAIGN LIBRARY", "EVERY WORLD HAS ITS OWN SAVE  ·  REPLAY A FINISHED WORLD TO EXPLORE OTHER ENDINGS")
	_modal_scroll.scroll_vertical = 0
	_modal_scroll.follow_focus = true
	var tabs := HBoxContainer.new()
	_modal_content.add_child(tabs)
	var running := _shelf_button(tabs, "IN PROGRESS  ·  %d" % active.size(), _show_library.bind(false))
	var archived := _shelf_button(tabs, "FINISHED  ·  %d" % finished.size(), _show_library.bind(true))
	var focus: Button = archived if completed else running
	ThemeFactory.style_choice(running, not completed, ThemeFactory.COL_BONE, 12)
	ThemeFactory.style_choice(archived, completed, ThemeFactory.COL_BONE, 12)
	var space := Control.new()
	space.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.add_child(space)
	_shelf_button(tabs, "ENTER A CODE", _show_scenarios_modal.bind("community"))
	var rows := finished if completed else active
	if rows.is_empty():
		_shelf_label(_modal_content, "Finished worlds appear here with their newspapers, tapes and timelines." if completed else "Start a campaign to see its save here. The tutorial keeps a separate slot.", ThemeFactory.COL_TEXT_MUTED, 16)
	for item in rows:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 18)
		var left := VBoxContainer.new()
		left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(left)
		var era := str(int(item.get("start_year", 0))) if int(item.get("start_year", 0)) > 0 else "Today"
		var saved := int(item.get("saved_at", 0)) + int(Time.get_time_zone_from_system().bias) * 60
		var stamp := Time.get_datetime_string_from_unix_time(saved, true)
		var info := "%s    /    DAY %d    /    %s    /    %s    /    FILE %s" % [era, int(item.get("day", 0)), _country_count(int(item.get("regions_reached", 0))).to_upper(), stamp, str(item.id).right(5).to_upper()]
		_shelf_label(left, info, ThemeFactory.COL_TEXT_MUTED, 12)
		_shelf_label(left, _world_title(item), ThemeFactory.COL_BONE, 19, true)
		var line := str(item.get("ending", ""))
		if completed:
			if line.is_empty():
				line = "Victory" if item.status == "victory" else "Defeat"
			line += "   ·   %s points" % FormatUtil.format_commas(float(item.get("score", 0)))
		else:
			line = "Cure %d%%" % int(item.get("research_progress", 0))
		if str(item.get("parent", "")) != "":
			line += "   ·   " + ("Replayed from the beginning" if str(item.get("branch_label", "")) == "" else "Branched on day %d" % int(item.branch_day))
			line += "   ·   From file " + str(item.parent).right(5).to_upper()
		if item.get("recovered", false):
			line += "   ·   Previous working copy"
		_shelf_label(left, line, ThemeFactory.COL_AMBER if item.get("recovered", false) else EraStyle.accent().lerp(ThemeFactory.COL_BONE, 0.35), 14)
		var action := _shelf_button(row, "REPLAY" if completed else "RECAP", _open_world.bind(str(item.id)))
		action.tooltip_text = _world_title(item) + "\n" + line
		if item.id == focus_id:
			focus = action
			ThemeFactory.style_accent_button(action, ThemeFactory.COL_CRIMSON, 13)
		_modal_content.add_child(ThemeFactory.make_divider(false))
		_modal_content.add_child(row)
	focus.grab_focus.call_deferred()
	if focus_id != "":
		_restore_shelf_position(focus)


func _restore_shelf_position(button: Button) -> void:
	# The card and its wrapping rows settle over two separate layout passes.
	await get_tree().process_frame
	await get_tree().process_frame
	if is_instance_valid(button) and button.is_visible_in_tree() and button.has_focus():
		_modal_scroll.ensure_control_visible(button.get_parent())


func _open_world(id: String) -> void:
	var result := GameState.library.open_run(id)
	if not result.ok:
		_open_modal("CANNOT OPEN THIS WORLD")
		_shelf_label(_modal_content, result.error, ThemeFactory.COL_AMBER, 16)
		_shelf_button(_modal_content, "BACK TO LIBRARY", _show_library).grab_focus.call_deferred()
		return
	var st: SimState = result.sim_state
	if st.status != "ongoing":
		GameState.replay_run(st)
		return
	_open_modal("WHEN YOU LEFT", "DAY %d  ·  %s  ·  CURE %d%%  ·  %d DNA AVAILABLE" % [st.get_day(), _country_count(st.regions_reached).to_upper(), int(st.research_progress), st.mp])
	_modal_scroll.scroll_vertical = 0
	_modal_scroll.follow_focus = true
	_shelf_label(_modal_content, _world_title(result.summary), ThemeFactory.COL_BONE, 23, true)
	var details := "%d    /    %s    /    FILE %s" % [st.start_year, st.difficulty_id.capitalize(), id.right(5).to_upper()]
	if str(result.summary.get("parent", "")) != "":
		details += "    /    " + ("Same starting world" if str(result.summary.get("branch_label", "")) == "" else str(result.summary.branch_label))
	_shelf_label(_modal_content, details, ThemeFactory.COL_TEXT_MUTED, 14)
	if result.get("recovered", false):
		_shelf_label(_modal_content, "The latest save could not be read. This is the previous working copy.", ThemeFactory.COL_AMBER, 15)
	for event in GameState.library.recap(st):
		var block := VBoxContainer.new()
		_modal_content.add_child(block)
		_shelf_label(block, "DAY %d   /   %s" % [int(event.get("day", 0)), str(event.get("title", "Dispatch")).to_upper()], EraStyle.accent(), 14, true)
		_shelf_label(block, str(event.get("text", "")), ThemeFactory.COL_TEXT, 16)
		if not str(event.get("choice", "")).is_empty():
			_shelf_label(block, "Your decision — " + str(event.choice), ThemeFactory.COL_AMBER, 14)
	var pending: Dictionary = st.flavor.get("story", {}).get("pending", {})
	if pending.get("kind") in ["decision", "world"]:
		_shelf_label(_modal_content, "AWAITING YOUR DECISION   /   " + str(pending.get("title", "")).to_upper(), ThemeFactory.COL_AMBER, 15, true)
		_shelf_label(_modal_content, str(pending.get("text", "")), ThemeFactory.COL_TEXT, 16)
	_modal_content.add_child(ThemeFactory.make_divider(false))
	var actions := HBoxContainer.new()
	_modal_content.add_child(actions)
	var resume := _shelf_button(actions, "RESUME  →", GameState.continue_run.bind(result), true)
	_shelf_button(actions, "ALL CAMPAIGNS", _show_library.bind(false, id))
	resume.grab_focus.call_deferred()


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
	GameState.goto_scene("res://src/scenes/GameSession.tscn")


func _show_options_modal() -> void:
	_options_modal.open("display")


func _show_scenarios_modal(tab: String = "original") -> void:
	_open_modal("SCENARIOS", "CHOOSE A STORY, EXPLORE HISTORY OR SHARE YOUR OWN CHALLENGE")
	_modal_scroll.follow_focus = true
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 12)
	var tab_btns: Dictionary = {}
	for t in [["original", "ORIGINAL STORIES"], ["historical", "HISTORICAL OUTBREAKS"], ["community", "CREATE & SHARE"]]:
		var tb := Button.new()
		tb.text = str(t[1])
		tb.custom_minimum_size = Vector2(0, 32)
		var tid: String = str(t[0])
		tb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			for k in tab_btns.keys():
				ThemeFactory.style_choice(tab_btns[k], k == tid, ThemeFactory.COL_CRIMSON, 11)
			_fill_scenarios(list, tid)
			_modal_scroll.scroll_vertical = 0
			_fit_modal()
		)
		tab_btns[tid] = tb
		tabs.add_child(tb)
	for k in tab_btns.keys():
		ThemeFactory.style_choice(tab_btns[k], k == tab, ThemeFactory.COL_CRIMSON, 11)
	_modal_content.add_child(tabs)
	_modal_content.add_child(list)
	_fill_scenarios(list, tab)
	_modal_scroll.scroll_vertical = 0
	if tab_btns.has(tab):
		tab_btns[tab].grab_focus()


func _fill_scenarios(list: VBoxContainer, tab: String) -> void:
	var workshop: Control
	for ch in list.get_children():
		if ch.get_script() == preload("res://src/ui/ScenarioWorkshop.gd"):
			workshop = ch
			workshop.visible = tab == "community"
			continue
		list.remove_child(ch)
		ch.queue_free()
	if tab == "community":
		if workshop == null:
			list.add_child(preload("res://src/ui/ScenarioWorkshop.gd").new())
		return
	var presets: Array = _historical_scenarios() if tab == "historical" else _original_scenarios()
	for p in presets:
		_add_scenario_card(list, p)


func _original_scenarios() -> Array:
	var starts: Array = [
		{
			"title": "GREENLAND ZERO",
			"tag": "MODERN DAY  ·  BACTERIA  ·  NORMAL  ·  ORIGIN: GREENLAND",
			"accent": ThemeFactory.COL_AMBER,
			"desc": "Start on the ice with cold-hardy bacteria. Greenland has one way out by sea, so you need to reach the North Atlantic before its port closes.",
			"cfg": {"strain_name": "Borealis-X", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "grl", "modifier_ids": ["adp_cryophile"], "seed": 91011, "skip_origin_picker": true},
		},
		{
			"title": "EAST ASIAN DRIFT",
			"tag": "MODERN DAY  ·  VIRUS  ·  BRUTAL  ·  ORIGIN: CHINA",
			"accent": ThemeFactory.COL_CRIMSON,
			"desc": "A fast-mutating virus in the most crowded corner of the world, on Brutal. Its free mutations will get it noticed early, so spread before the labs catch up.",
			"cfg": {"strain_name": "Virex-Delta", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": [], "seed": 54321, "skip_origin_picker": true},
		},
		{
			"title": "MADAGASCAR SPORES",
			"tag": "MODERN DAY  ·  FUNGUS  ·  NORMAL  ·  ORIGIN: MADAGASCAR",
			"accent": ThemeFactory.COL_EMERALD,
			"desc": "A slow fungus on an island far from everywhere. Ships will not carry it far, so use Spore Burst to jump to other continents.",
			"cfg": {"strain_name": "Myco-Veil", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "mdg", "modifier_ids": ["vec_maritime"], "seed": 77889, "skip_origin_picker": true},
		},
		{
			"title": "SILENT PASSENGERS",
			"tag": "MODERN DAY  ·  PARASITE  ·  NORMAL  ·  ORIGIN: BRAZIL",
			"accent": Color("#c46cf0"),
			"desc": "A parasite in the busiest hub of South America. Its hosts keep flying long after the airports close, so use Puppet Hosts to slip through the lockdowns.",
			"cfg": {"strain_name": "Vermis-Pax", "archetype_id": "parasite", "difficulty_id": "standard", "starting_region_id": "bra", "modifier_ids": [], "seed": 31337, "skip_origin_picker": true},
		},
		{
			"title": "LAYOVER",
			"tag": "2019  ·  BACTERIA  ·  NORMAL  ·  ORIGIN: GULF STATES",
			"accent": EraStyle.accent_of("e2019"),
			"desc": "The busiest transfer hubs on Earth are packed for the holidays and nobody has a pandemic plan. Get onto the long-haul flights while the world is still looking the other way.",
			"cfg": {"strain_name": "Transit-19", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "gul", "modifier_ids": [], "seed": 20191201, "skip_origin_picker": true, "era": "e2019"},
		},
		{
			"title": "HOMEWARD BOUND",
			"tag": "1919  ·  VIRUS  ·  NORMAL  ·  ORIGIN: FRANCE",
			"accent": EraStyle.accent_of("e1919"),
			"desc": "The war is over and millions of soldiers are sailing home from France. There are no passenger flights in 1919, so ride the troopships to every continent before the ports close.",
			"cfg": {"strain_name": "Armistice-19", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "fra", "modifier_ids": ["vec_maritime"], "seed": 19190311, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "THE SLOW FOLD",
			"tag": "MODERN DAY  ·  PRION  ·  BRUTAL  ·  ORIGIN: UNITED KINGDOM",
			"accent": Color("#8fa8ff"),
			"desc": "A prion on an island nation with fast doctors. Spread quietly to every continent before its Lethality wakes up, and save Dormancy for when the Cure starts to move.",
			"cfg": {"strain_name": "Fold-Zero", "archetype_id": "prion", "difficulty_id": "tactical", "starting_region_id": "gbr", "modifier_ids": [], "seed": 27182, "skip_origin_picker": true},
		},
		{
			"title": "NIGHT SHIFT",
			"tag": "MODERN DAY  ·  REVENANT  ·  NORMAL  ·  ORIGIN: GERMANY",
			"accent": Color("#a8d84a"),
			"desc": "Berlin nurse Mara Weiss finds herself on a tape recorded four years before she was born. Every screen is a door. Choose which ones to open before dawn.",
			"cfg": {"strain_name": "Lazarus-0", "archetype_id": "revenant", "difficulty_id": "standard", "starting_region_id": "deu", "modifier_ids": [], "seed": 66613, "skip_origin_picker": true},
		},
	]
	var records: Dictionary = GameState.career.get("story_endings", {})
	var scripts: Dictionary = SimFlavor.Stories.book().campaigns
	starts.push_front(starts.pop_back())
	if records.has("night_shift/original"):
		var alt: Dictionary = starts[0].duplicate(true)
		alt.title = "NIGHT SHIFT · TAPE 02"
		alt.cfg.story_id = "night_shift_alt"
		alt.desc = "This time Mara never posts the first tape. Someone is knocking at her door."
		starts.insert(1, alt)
	for p in starts:
		var id := str(p.cfg.get("story_id", str(p.title).to_lower().replace(" ", "_")))
		p.cfg.story_id = id
		var found := 0
		for item in records:
			if str(item).begins_with(id + "/"):
				found += 1
		var intro: Dictionary = scripts[id].nodes.start
		p.story_banner = "%s    /    %d OF 4 ENDINGS" % [str(scripts[id].thread).to_upper(), found]
		p.tape = intro.tape
		if not id.begins_with("night_shift"):
			p.desc = str(intro.text)
	return starts


## Real outbreaks, each in the era it belongs to. "history" is what happened (kept to well-sourced figures);
## "desc" is how to play it.
func _historical_scenarios() -> Array:
	var c19: Color = EraStyle.accent_of("e1919")
	var c20: Color = EraStyle.accent_of("e2019")
	return [
		{
			"title": "THE SPANISH FLU", "years": "1918–20",
			"tag": "1919  ·  VIRUS  ·  NORMAL  ·  ORIGIN: UNITED STATES",
			"accent": c19,
			"history": "Influenza. One of the first recorded outbreaks was at Camp Funston, an army camp in Kansas, in March 1918. It went on to infect about a third of the world and killed an estimated 17 to 50 million people, possibly more.",
			"desc": "The last wave is breaking as the troops come home. Ride the crowded troopships before the ports learn to close, and keep it mild until every continent has it.",
			"cfg": {"strain_name": "H1N1-1918", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "usa", "modifier_ids": [], "seed": 19180304, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "TYPHUS IN THE EAST", "years": "1918–22",
			"tag": "1919  ·  BACTERIA  ·  NORMAL  ·  ORIGIN: SOVIET RUSSIA",
			"accent": c19,
			"history": "Epidemic typhus, carried by body lice. Civil war, famine and refugee trains spread it across Russia and Poland: tens of millions fell ill and around three million died.",
			"desc": "Cold, hungry, crowded and at war. Railways and land borders are your roads, and the cold suits you; the open sea does not.",
			"cfg": {"strain_name": "Rickettsia", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "rus", "modifier_ids": ["vec_frontier", "adp_cryophile"], "seed": 19181107, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "CHOLERA ON THE GANGES", "years": "1899–1923",
			"tag": "1919  ·  BACTERIA  ·  NORMAL  ·  ORIGIN: BRITISH RAJ",
			"accent": c19,
			"history": "The sixth cholera pandemic spread from the Ganges delta along rivers, pilgrim roads and shipping lanes. In India alone it killed more than 800,000 people.",
			"desc": "A waterborne killer in the most crowded colony on Earth. Water transmission pays off fast here, and the steamship ports lead to the rest of the empire.",
			"cfg": {"strain_name": "Vibrio-VI", "archetype_id": "bacteria", "difficulty_id": "standard", "starting_region_id": "ind", "modifier_ids": ["vec_maritime"], "seed": 18990601, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "THE MANCHURIAN PLAGUE", "years": "1910–21",
			"tag": "1919  ·  BACTERIA  ·  BRUTAL  ·  ORIGIN: REPUBLIC OF CHINA",
			"accent": c19,
			"history": "Pneumonic plague, first caught by marmot trappers and carried along the Manchurian railways. Dr Wu Lien-teh's gauze masks and quarantines held the 1920–21 outbreak to about 9,300 deaths.",
			"desc": "The plague that taught the world to wear masks. The doctors here know how to fight it, so it is Brutal: reach the railways before the quarantines go up.",
			"cfg": {"strain_name": "Pestis-21", "archetype_id": "bacteria", "difficulty_id": "tactical", "starting_region_id": "chn", "modifier_ids": ["adp_cryophile"], "seed": 19201020, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "SLEEPING SICKNESS", "years": "1896–1920s",
			"tag": "1919  ·  PARASITE  ·  NORMAL  ·  ORIGIN: BELGIAN CONGO",
			"accent": c19,
			"history": "African trypanosomiasis, caused by a parasite carried by the tsetse fly. Epidemics around Lake Victoria and the Congo basin killed hundreds of thousands of people in the early 1900s.",
			"desc": "Slow, quiet and deep in the interior, with few ships out. Build insect transmission and let Puppet Hosts carry it past the closed borders.",
			"cfg": {"strain_name": "Trypanosoma", "archetype_id": "parasite", "difficulty_id": "standard", "starting_region_id": "cod", "modifier_ids": [], "seed": 19010815, "skip_origin_picker": true, "era": "e1919"},
		},
		{
			"title": "NOVEL CORONAVIRUS", "years": "2019–23",
			"tag": "2019  ·  VIRUS  ·  NORMAL  ·  ORIGIN: CHINA",
			"accent": c20,
			"history": "A new coronavirus was reported in Wuhan, a city of eleven million, weeks before the Lunar New Year travel rush, the biggest yearly migration on Earth. The WHO has counted about seven million reported deaths.",
			"desc": "Most people who catch it will barely feel ill, and that is the point. Stay mild and ride the holiday crowds and the busiest skies ever before anyone takes it seriously. The gentlest of the historical outbreaks: a good first one.",
			"cfg": {"strain_name": "nCoV-2019", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "chn", "modifier_ids": ["adp_stealth"], "seed": 20191231, "skip_origin_picker": true, "era": "e2019"},
		},
		{
			"title": "EBOLA IN KIVU", "years": "2018–20",
			"tag": "2019  ·  VIRUS  ·  BRUTAL  ·  ORIGIN: DR CONGO",
			"accent": c20,
			"history": "The second-largest Ebola outbreak on record, in a war zone in eastern DR Congo. A new vaccine helped end it after about 3,500 cases and 2,300 deaths.",
			"desc": "A volatile virus in eastern DR Congo. Build lethal symptoms fast once you break out, or keep Lethality down until it crosses borders.",
			"cfg": {"strain_name": "Zaire-Kivu", "archetype_id": "virus", "difficulty_id": "tactical", "starting_region_id": "cod", "modifier_ids": [], "seed": 20180801, "skip_origin_picker": true, "era": "e2019"},
		},
		{
			"title": "CANDIDA AURIS", "years": "2009 on",
			"tag": "2019  ·  FUNGUS  ·  NORMAL  ·  ORIGIN: INDIA",
			"accent": c20,
			"history": "A drug-resistant yeast that appeared on three continents at almost the same time and spreads through hospitals. In 2019 the US CDC listed it as an urgent threat.",
			"desc": "Drugs barely touch it and it lasts for weeks on hospital surfaces. Spread through the sick and the places that treat them, and let the Cure struggle.",
			"cfg": {"strain_name": "C. auris", "archetype_id": "fungus", "difficulty_id": "standard", "starting_region_id": "ind", "modifier_ids": ["adp_shield"], "seed": 20190704, "skip_origin_picker": true, "era": "e2019"},
		},
		{
			"title": "BIRD FLU IN THE HERDS", "years": "2024 on",
			"tag": "MODERN DAY  ·  VIRUS  ·  NORMAL  ·  ORIGIN: UNITED STATES",
			"accent": ThemeFactory.COL_CRIMSON,
			"history": "H5N1 bird flu jumped from wild birds into American dairy cattle and infected some farm workers. It has not yet learned to spread well from person to person. This is the version where it does.",
			"desc": "Start on American farms: build bird and livestock transmission, then make the jump to people before the biggest labs on Earth finish a vaccine.",
			"cfg": {"strain_name": "H5N1", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "usa", "modifier_ids": [], "seed": 20240325, "skip_origin_picker": true},
		},
		{
			"title": "MPOX CLADE IB", "years": "2023 on",
			"tag": "MODERN DAY  ·  VIRUS  ·  NORMAL  ·  ORIGIN: DR CONGO",
			"accent": ThemeFactory.COL_AMBER,
			"history": "A new strain of mpox spread from eastern DR Congo to its neighbours, and in August 2024 the WHO declared it a global health emergency. It lifted the emergency in September 2025.",
			"desc": "Slow and spread by close contact, in a region with few flights out. Build land transmission and reach East Africa's airports before the vaccines arrive.",
			"cfg": {"strain_name": "Mpox-Ib", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "cod", "modifier_ids": ["vec_frontier"], "seed": 20230915, "skip_origin_picker": true},
		},
	]


func _add_scenario_card(parent: Control, p: Dictionary) -> void:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", ThemeFactory.make_row_style(0, 4))   # a ruled row, not a box
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 0)
	var stripe := ColorRect.new()
	stripe.color = p["accent"]
	stripe.custom_minimum_size = Vector2(2, 0)
	h.add_child(stripe)

	var cm := MarginContainer.new()
	cm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cm.add_theme_constant_override("margin_left", 18)
	cm.add_theme_constant_override("margin_right", 18)
	cm.add_theme_constant_override("margin_top", 14)
	cm.add_theme_constant_override("margin_bottom", 14)
	var ih := HBoxContainer.new()
	ih.add_theme_constant_override("separation", 18)

	# The starting country's night-lights portrait, framed in the scenario's colour
	var rid_p: String = str((p["cfg"] as Dictionary).get("starting_region_id", ""))
	var is_1919_scen: bool = str((p["cfg"] as Dictionary).get("era", "")) == "e1919"
	var port_path: String = "res://assets/art/countries/era_1919/%s.jpg" % rid_p
	if not is_1919_scen or not ResourceLoader.exists(port_path):
		port_path = "res://assets/art/countries/%s.jpg" % rid_p
	if p.has("tape"):
		port_path = "res://assets/tape_thumbs/%s/%s.jpg" % ["film" if is_1919_scen else "vhs", p.tape]
	if ResourceLoader.exists(port_path):
		var fr := PanelContainer.new()
		var fs := StyleBoxFlat.new()
		fs.bg_color = Color(0.02, 0.02, 0.025)
		fs.border_color = Color((p["accent"] as Color).r, (p["accent"] as Color).g, (p["accent"] as Color).b, 0.7)
		fs.set_border_width_all(1)
		fs.set_content_margin_all(2)
		fr.add_theme_stylebox_override("panel", fs)
		fr.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var tr := TextureRect.new()
		tr.texture = load(port_path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		tr.custom_minimum_size = Vector2(132, 74)
		if str((p["cfg"] as Dictionary).get("era", "")) == "e1919":
			var sp := ShaderMaterial.new()
			sp.shader = load("res://assets/shaders/sepia_photo.gdshader")
			tr.material = sp # 1919 scenarios: an old photograph
		fr.add_child(tr)
		ih.add_child(fr)

	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 4)
	var l1 := Label.new()
	l1.text = str(p["title"])
	l1.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	l1.add_theme_font_size_override("font_size", 21)
	v.add_child(l1)
	if p.has("story_banner"):
		var credit := Label.new()
		credit.text = p.story_banner
		credit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		credit.add_theme_font_override("font", ThemeFactory.font_mono())
		credit.add_theme_font_size_override("font_size", 12)
		credit.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
		v.add_child(credit)
	var l_tag := Label.new()
	l_tag.text = str(p["tag"])
	l_tag.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l_tag.add_theme_font_override("font", ThemeFactory.font_mono())
	l_tag.add_theme_font_size_override("font_size", 11)
	l_tag.add_theme_color_override("font_color", p["accent"])
	v.add_child(l_tag)
	var l2 := Label.new()
	l2.text = str(p["desc"])
	l2.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l2.add_theme_font_size_override("font_size", 14)
	l2.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	v.add_child(l2)
	if p.has("history"):
		# What really happened, set apart from the play hint: a year in the era's type, then the facts
		var hh := HBoxContainer.new()
		hh.add_theme_constant_override("separation", 10)
		var yr := Label.new()
		yr.text = str(p.get("years", ""))
		yr.add_theme_font_override("font", ThemeFactory.font_mono())
		yr.add_theme_font_size_override("font_size", 11)
		yr.add_theme_color_override("font_color", Color(p["accent"] as Color, 0.9))
		yr.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		hh.add_child(yr)
		var hl := Label.new()
		hl.text = str(p["history"])
		hl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hl.add_theme_font_override("font", ThemeFactory.font_body())
		hl.add_theme_font_size_override("font_size", 12)
		hl.add_theme_color_override("font_color", Color(ThemeFactory.COL_BONE, 0.72))
		hh.add_child(hl)
		v.add_child(hh)
	ih.add_child(v)

	var btn := Button.new()
	btn.text = "PLAY STORY" if p.has("story_banner") else "DEPLOY  →"
	btn.custom_minimum_size = Vector2(138, 40)
	btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_accent_button(btn, ThemeFactory.COL_CRIMSON, 15)
	var cfg_copy: Dictionary = p["cfg"]
	btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		GameState.pending_loaded_state = null
		GameState.pending_campaign_config = cfg_copy
		GameState.career["last_era"] = str(cfg_copy.get("era", SimData.get_shared().default_era_id()))
		GameState.goto_scene("res://src/scenes/GameSession.tscn")
	)
	ih.add_child(btn)
	cm.add_child(ih)
	h.add_child(cm)
	card.add_child(h)
	parent.add_child(card)


func _show_unlocks_modal() -> void:
	var sdata := SimData.get_shared()
	var unlocked_cnt: int = (GameState.career.get("unlocked_modifiers", []) as Array).size()
	_open_modal("GENES", "%d OF %d GENES UNLOCKED  ·  PICK ONE OF EACH KIND WHEN YOU SET UP A CAMPAIGN" % [unlocked_cnt, sdata.modifiers.size()])

	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 14)
	_modal_content.add_child(cols)

	var slot_meta := [
		["catalyst", "CATALYST", ThemeFactory.COL_AMBER],
		["vector", "VECTOR", ThemeFactory.COL_CRIMSON_HOT],
		["adaptation", "ADAPTATION", ThemeFactory.COL_BONE],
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
			var cst: StyleBoxFlat = ThemeFactory.make_row_style(2, 9)   # a ruled list under each slot
			card.add_theme_stylebox_override("panel", cst)
			if not unl:
				card.modulate = Color(1, 1, 1, 0.62)
			var v := VBoxContainer.new()
			v.add_theme_constant_override("separation", 4)
			var h := HBoxContainer.new()
			var nm := Label.new()
			nm.text = str(mod["name"])
			nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
			nm.add_theme_font_size_override("font_size", 16)
			nm.add_theme_color_override("font_color", (sm[2] as Color).lerp(ThemeFactory.COL_TEXT, 0.25) if unl else ThemeFactory.COL_TEXT_MUTED)
			h.add_child(nm)
			var st := Label.new()
			st.text = "UNLOCKED" if unl else "LOCKED"
			st.add_theme_font_override("font", ThemeFactory.font_mono())
			st.add_theme_font_size_override("font_size", 10)
			st.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if unl else ThemeFactory.COL_TEXT_MUTED)
			h.add_child(st)
			v.add_child(h)
			var d := Label.new()
			d.text = str(mod["desc"]) if unl else ("To unlock: " + str(mod["unlock_label"]).to_lower().left(1) + str(mod["unlock_label"]).substr(1))
			d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			d.add_theme_font_size_override("font_size", 12)
			d.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			v.add_child(d)
			card.add_child(v)
			col_v.add_child(card)
		cols.add_child(col_v)


func _show_stats_modal() -> void:
	_open_modal("CAREER RECORD", "EVERY CAMPAIGN YOU HAVE PLAYED")
	var c: Dictionary = GameState.career
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 28)
	grid.add_theme_constant_override("v_separation", 10)
	var max_c: int = maxi(156, SimData.get_shared().regions.size())
	var kpis := [
		["VICTORIES", str(int(c.get("victories", 0))), ThemeFactory.COL_EMERALD],
		["HIGHEST SCORE", FormatUtil.format_commas(float(c.get("best_score", 0))), ThemeFactory.COL_AMBER],
		["MOST COUNTRIES REACHED", "%d / %d" % [mini(int(c.get("max_regions_reached", 0)), max_c), max_c], ThemeFactory.COL_CRIMSON_HOT],
		["CAMPAIGNS PLAYED", str(int(c.get("campaigns_completed", 0))), ThemeFactory.COL_TEXT],
		["DNA COLLECTED", FormatUtil.format_commas(float(c.get("total_mp_collected", 0))), ThemeFactory.COL_AMBER],
		["GENES", "%d / 12" % (c.get("unlocked_modifiers", []) as Array).size(), ThemeFactory.COL_EMERALD],
	]
	for k in kpis:
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tile.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(0, 10))
		var tv := VBoxContainer.new()
		tv.add_theme_constant_override("separation", 2 + ThemeFactory.fig_gap())
		var kl := Label.new()
		kl.text = str(k[0])
		kl.add_theme_font_override("font", ThemeFactory.font_mono())
		kl.add_theme_font_size_override("font_size", 10)
		kl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		tv.add_child(kl)
		var vl := Label.new()
		vl.text = str(k[1])
		vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		vl.add_theme_font_size_override("font_size", 34)
		vl.add_theme_color_override("font_color", k[2])
		tv.add_child(vl)
		tile.add_child(tv)
		grid.add_child(tile)
	_modal_content.add_child(grid)

	_modal_content.add_child(ThemeFactory.make_section_header("BY PATHOGEN", ThemeFactory.COL_CRIMSON))
	var va: Dictionary = c.get("victories_by_archetype", {})
	var ah := HBoxContainer.new()
	ah.add_theme_constant_override("separation", 24)
	for a_info in [["bacteria", "BACTERIA", ThemeFactory.COL_AMBER], ["virus", "VIRUS", ThemeFactory.COL_CRIMSON_HOT], ["fungus", "FUNGUS", ThemeFactory.COL_EMERALD], ["parasite", "PARASITE", Color("#c46cf0")], ["prion", "PRION", Color("#8fa8ff")], ["revenant", "REVENANT", Color("#a8d84a")]]:
		var p := PanelContainer.new()
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		p.add_theme_stylebox_override("panel", _stroke_style(a_info[2]))
		var pv := VBoxContainer.new()
		var nl := Label.new()
		nl.text = str(a_info[1])
		nl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nl.add_theme_font_size_override("font_size", 16)
		nl.add_theme_color_override("font_color", a_info[2])
		pv.add_child(nl)
		var wl := Label.new()
		var wins_a: int = int(va.get(a_info[0], 0))
		wl.text = "1 victory" if wins_a == 1 else ("%d victories" % wins_a if wins_a > 0 else "No victories yet")
		wl.add_theme_font_override("font", ThemeFactory.font_mono())
		wl.add_theme_font_size_override("font_size", 12)
		wl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		pv.add_child(wl)
		p.add_child(pv)
		ah.add_child(p)
	_modal_content.add_child(ah)

	# By era: each start date has its own colour and a one-line reminder of what it was like
	_modal_content.add_child(ThemeFactory.make_section_header("BY ERA", ThemeFactory.COL_BONE))
	var ve: Dictionary = c.get("victories_by_era", {})
	var pe: Dictionary = c.get("played_by_era", {})
	var eh := HBoxContainer.new()
	eh.add_theme_constant_override("separation", 24)
	for e_info in [["e1919", "1919", EraStyle.accent_of("e1919"), "After the Great War"], ["e2019", "2019", EraStyle.accent_of("e2019"), "Before the Pandemic"], ["modern", "MODERN DAY", EraStyle.accent_of("modern"), "Fast labs, tired people"]]:
		var ep := PanelContainer.new()
		ep.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ep.add_theme_stylebox_override("panel", _stroke_style(e_info[2]))
		var ev := VBoxContainer.new()
		var en := Label.new()
		en.text = str(e_info[1])
		en.add_theme_font_override("font", ThemeFactory.font_display_bold())
		en.add_theme_font_size_override("font_size", 18)
		en.add_theme_color_override("font_color", e_info[2])
		ev.add_child(en)
		var et := Label.new()
		et.text = str(e_info[3])
		et.add_theme_font_size_override("font_size", 11)
		et.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		ev.add_child(et)
		var ew := Label.new()
		var w_e: int = int(ve.get(e_info[0], 0))
		var p_e: int = int(pe.get(e_info[0], 0))
		ew.text = ("%d of %d won" % [w_e, p_e]) if p_e > 0 else "Not played yet"
		ew.add_theme_font_override("font", ThemeFactory.font_mono())
		ew.add_theme_font_size_override("font_size", 12)
		ew.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
		ev.add_child(ew)
		ep.add_child(ev)
		eh.add_child(ep)
	_modal_content.add_child(eh)

	# Titles: every feat, earned ones lit with their count, the rest as quiet hints
	var feats: Array = GameState.career_feats()
	if not feats.is_empty():
		var n_got: int = 0
		for f in feats:
			if int(f.get("count", 0)) > 0:
				n_got += 1
		_modal_content.add_child(ThemeFactory.make_section_header("TITLES  ·  %d OF %d EARNED" % [n_got, feats.size()], ThemeFactory.COL_AMBER))
		var fg := GridContainer.new()
		fg.columns = 2
		fg.add_theme_constant_override("h_separation", 28)
		fg.add_theme_constant_override("v_separation", 2)
		for f in feats:
			var got: bool = int(f.get("count", 0)) > 0
			var row := PanelContainer.new()
			row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_theme_stylebox_override("panel", ThemeFactory.make_row_style(0, 7))
			var rv := VBoxContainer.new()
			rv.add_theme_constant_override("separation", 1)
			var th := HBoxContainer.new()
			var tl := Label.new()
			tl.text = str(f.get("title", "")).to_upper()
			tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			tl.add_theme_font_override("font", ThemeFactory.font_caps())
			tl.add_theme_font_size_override("font_size", 13)
			tl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER if got else Color(ThemeFactory.COL_TEXT_MUTED, 0.75))
			th.add_child(tl)
			var era_tag: String = str(f.get("era", ""))
			var cl := Label.new()
			cl.text = (("×%d" % int(f["count"])) if got else "") + (("   " + {"e1919": "1919", "e2019": "2019", "modern": "TODAY"}.get(era_tag, "")) if era_tag != "" else "")
			cl.add_theme_font_override("font", ThemeFactory.font_mono())
			cl.add_theme_font_size_override("font_size", 11)
			cl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT if got else ThemeFactory.COL_TEXT_MUTED)
			th.add_child(cl)
			rv.add_child(th)
			var dl := Label.new()
			dl.text = str(f.get("desc", ""))
			dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			dl.add_theme_font_size_override("font_size", 12)
			dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED if got else Color(ThemeFactory.COL_TEXT_MUTED, 0.6))
			rv.add_child(dl)
			row.add_child(rv)
			fg.add_child(row)
		_modal_content.add_child(fg)


func _show_tape_archive() -> void:
	AudioManager.play_sfx("ui_open")
	var a := TapeArchive.new()
	add_child(a)


func _show_credits_modal() -> void:
	var runtime := Engine.get_version_info()
	_open_modal("CREDITS", "SLOP INC V%s  ·  MADE WITH GODOT %d.%d" % [ProjectSettings.get_setting("application/config/version", ""), runtime.major, runtime.minor])
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 16)
	var left_p := PanelContainer.new()
	left_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_p.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(0, 12))
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 8)
	lv.add_child(ThemeFactory.make_section_header("MAP DATA", ThemeFactory.COL_TEXT_MUTED))
	var lt := Label.new()
	lt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lt.add_theme_font_size_override("font_size", 13)
	lt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lt.text = "Real-world boundaries for %d countries and territories are derived from Natural Earth 50m vector data (Public Domain / CC0).\n\nEconomic figures are World Bank GDP data (CC BY 4.0), with estimates where no data is published. Night lights and relief are from NASA. The 1919 map's countries and borders come from the historical-basemaps project (A. Ourednik, GPL-3.0). The disease, its traits and the Cure are fictional." % SimData.get_shared().regions.size()
	lv.add_child(lt)
	left_p.add_child(lv)
	cols.add_child(left_p)

	var right_p := PanelContainer.new()
	right_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_p.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(0, 12))
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 8)
	rv.add_child(ThemeFactory.make_section_header("ART, SOUND AND TYPE", ThemeFactory.COL_AMBER))
	var rt := Label.new()
	rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rt.add_theme_font_size_override("font_size", 13)
	rt.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	rt.text = "Pathogen and result art: built and rendered procedurally in Blender (Cycles) by the game's own tools.\n\nFound tapes: patients and their movements made with Meshy, filmed in Blender (Eevee) and aged into VHS or 1919 film by the game's own tools.\n\nMusic, the tapes' score, sound effects and announcer voice made with ElevenLabs. SNN, The Slop Gazette and their newspapers are fictional. Historical populations for 1919 are rough estimates for the borders of the time.\n\nFonts: Barlow, IBM Plex Mono, Old Standard TT, Oswald and Inter (SIL Open Font License 1.1); Special Elite (Apache License 2.0)."
	rv.add_child(rt)
	right_p.add_child(rv)
	cols.add_child(right_p)
	_modal_content.add_child(cols)


func _unhandled_input(event: InputEvent) -> void:
	if _modal_layer.visible and event.is_action_pressed("ui_cancel"):
		AudioManager.play_sfx("ui_close")
		_modal_layer.visible = false
		get_viewport().set_input_as_handled()


class _CladeEmblem extends Control:
	## The brand mark, per era: a 1919 brass seal, a 2019 channel bug, a modern app icon, the clade hex inside.
	func _draw() -> void:
		var c := size * 0.5
		var r: float = minf(size.x, size.y) * 0.45
		match ThemeFactory.skin:
			"e1919":
				# A struck brass seal: milled rim, inner ring, the three-lobed clade engraved in the middle
				var brass := Color(0.80, 0.63, 0.34)
				draw_circle(c, r * 1.05, Color(0.16, 0.12, 0.08))
				for k in range(36):
					var a: float = TAU * float(k) / 36.0
					draw_line(c + Vector2.from_angle(a) * r * 0.93, c + Vector2.from_angle(a) * r * 1.04, Color(brass, 0.8), 1.2, true)
				draw_arc(c, r * 0.80, 0.0, TAU, 48, brass, 1.4, true)
				for i in range(3):
					var a2: float = -PI * 0.5 + float(i) * (TAU / 3.0)
					var p2 := c + Vector2.from_angle(a2) * (r * 0.38)
					draw_line(c, p2, Color(brass, 0.9), 1.6, true)
					draw_arc(p2, r * 0.16, 0.0, TAU, 16, brass, 1.4, true)
				draw_arc(c, r * 0.14, 0.0, TAU, 14, brass, 1.4, true)
				return
			"e2019":
				# A broadcast bug: a red square with a white clade mark
				draw_rect(Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0), Color(0.80, 0.08, 0.10))
				draw_rect(Rect2(c - Vector2(r, r), Vector2(r * 2.0, 2.0)), Color(1, 1, 1, 0.35))
				for i in range(3):
					var a3: float = -PI * 0.5 + float(i) * (TAU / 3.0)
					var p3 := c + Vector2.from_angle(a3) * (r * 0.45)
					draw_line(c, p3, Color.WHITE, 2.0, true)
					draw_circle(p3, r * 0.18, Color.WHITE)
				draw_circle(c, r * 0.16, Color(0.80, 0.08, 0.10))
				draw_arc(c, r * 0.16, 0.0, TAU, 14, Color.WHITE, 1.6, true)
				return
			"modern":
				# The house mark: a flat crimson blob that has started to melt, three drips of uneven length,
				# with the clade cut out of it. No gloss, no tile: a logo, not an app icon.
				var red := Color(0.90, 0.24, 0.21)
				var bg := Color(0.035, 0.035, 0.045)
				var bc := c + Vector2(0.0, -r * 0.16)
				var br: float = r * 0.74
				draw_circle(bc, br, red, true, -1.0, true)
				# drips: x offset, length below the blob's centre, width
				for d in [[-0.44, 0.78, 0.12], [0.08, 1.12, 0.16], [0.48, 0.58, 0.10]]:
					var dx: float = float(d[0]) * r
					var w: float = float(d[2]) * r
					var top_y: float = bc.y + sqrt(maxf(0.0, br * br - dx * dx)) - w * 1.4
					var tip_y: float = bc.y + float(d[1]) * r
					draw_rect(Rect2(Vector2(bc.x + dx - w, top_y), Vector2(w * 2.0, tip_y - top_y)), red)
					draw_circle(Vector2(bc.x + dx, tip_y), w, red, true, -1.0, true)
					# a soft neck where the drip leaves the blob
					draw_circle(Vector2(bc.x + dx, top_y + w * 0.2), w * 1.25, red, true, -1.0, true)
				# the clade, cut out
				for i in range(3):
					var a4: float = -PI * 0.5 + float(i) * (TAU / 3.0)
					var p4 := bc + Vector2.from_angle(a4) * (br * 0.46)
					draw_line(bc, p4, bg, maxf(2.0, r * 0.07), true)
					draw_circle(p4, br * 0.17, bg, true, -1.0, true)
				draw_circle(bc, br * 0.15, bg, true, -1.0, true)
				return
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
