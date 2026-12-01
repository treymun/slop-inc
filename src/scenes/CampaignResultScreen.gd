extends Control

## Post-Game Result Screen with Campaign KPI Summary, Shaded Timeline Graph,
## Modifier Unlock Banner, and Interactive Historical Map Playback.

var sim_state: SimState
var sim_data: SimData

var _playback_map: WorldMapView
var _chart: TimelineChart
var _scrub: HSlider
var _btn_play: Button
var _lbl_frame: Label
var _playing: bool = true
var _play_accum: float = 0.0
var _frame_idx: int = 0


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sim_state = GameState.last_completed_state
	if sim_state == null:
		var e := SimEngine.new(sim_data)
		e.start_new_campaign({"strain_name": "Demo", "archetype_id": "bacteria", "starting_region_id": "egy"})
		sim_state = e.state
	_build_ui()
	_set_frame(0)
	set_process(true)


func _build_ui() -> void:
	var is_win: bool = (sim_state.status == "victory")
	var accent: Color = ThemeFactory.COL_AMBER if is_win else ThemeFactory.COL_CYAN

	add_child(ThemeFactory.make_backdrop(Color(accent.r * 0.45, accent.g * 0.25, accent.b * 0.25, 0.14)))

	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 34)
	m.add_theme_constant_override("margin_right", 34)
	m.add_theme_constant_override("margin_top", 22)
	m.add_theme_constant_override("margin_bottom", 22)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	m.add_child(root)

	# --- RESTRAINED MACHINED RESULT BANNER (Zero neon outline / double-slash clichés!) ---
	var banner := PanelContainer.new()
	banner.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	root.add_child(banner)

	var b_outer := VBoxContainer.new()
	b_outer.add_theme_constant_override("separation", 0)
	banner.add_child(b_outer)

	var top_strip := ColorRect.new()
	top_strip.color = accent
	top_strip.custom_minimum_size = Vector2(0, 3)
	b_outer.add_child(top_strip)

	var bm := MarginContainer.new()
	bm.add_theme_constant_override("margin_left", 20)
	bm.add_theme_constant_override("margin_right", 22)
	bm.add_theme_constant_override("margin_top", 14)
	bm.add_theme_constant_override("margin_bottom", 14)
	b_outer.add_child(bm)

	var bh := HBoxContainer.new()
	bh.add_theme_constant_override("separation", 18)
	bm.add_child(bh)

	var art_path: String = "res://assets/art/result_victory.png" if is_win else "res://assets/art/result_defeat.png"
	if ResourceLoader.exists(art_path):
		var frame := PanelContainer.new()
		frame.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(3, 3))
		var tr := TextureRect.new()
		tr.texture = load(art_path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(86, 72)
		frame.add_child(tr)
		bh.add_child(frame)

	var bv := VBoxContainer.new()
	bv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var h1 := Label.new()
	h1.text = "VICTORY — GLOBAL DOMINANCE" if is_win else ("DEFEAT — CURE DEPLOYED" if sim_state.status == "defeat_countermeasure" else "DEFEAT — STRAIN EXTINCT")
	h1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	h1.add_theme_font_size_override("font_size", 32)
	h1.add_theme_color_override("font_color", accent)
	bv.add_child(h1)

	var diff_name: String = str(sim_data.get_difficulty(sim_state.difficulty_id).get("name", sim_state.difficulty_id)).to_upper()
	var sub := Label.new()
	sub.text = "%s (%s • %s) — %s" % [sim_state.strain_name, sim_state.archetype_id.to_upper(), diff_name, sim_state.end_reason]
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	bv.add_child(sub)
	bh.add_child(bv)

	var score_v := VBoxContainer.new()
	score_v.alignment = BoxContainer.ALIGNMENT_CENTER
	var stars_s: String = "★".repeat(sim_state.final_rating) + "☆".repeat(maxi(0, 5 - sim_state.final_rating))
	var sl := Label.new()
	sl.text = stars_s
	sl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sl.add_theme_font_size_override("font_size", 22)
	sl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	score_v.add_child(sl)
	var sc := Label.new()
	sc.text = "SCORE  %s" % FormatUtil.format_commas(float(sim_state.final_score))
	sc.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sc.add_theme_font_override("font", ThemeFactory.font_mono())
	sc.add_theme_font_size_override("font_size", 16)
	score_v.add_child(sc)
	bh.add_child(score_v)

	# Newly unlocked modifiers strip (clean recessed bar, zero neon green border!)
	if not GameState.newly_unlocked_modifiers.is_empty():
		var u_names: Array[String] = []
		for mid in GameState.newly_unlocked_modifiers:
			if sim_data.modifier_by_id.has(mid):
				u_names.append(str(sim_data.modifier_by_id[mid]["name"]))
		var up := PanelContainer.new()
		up.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(0, 0))
		var uh := HBoxContainer.new()
		uh.add_theme_constant_override("separation", 12)
		var ust := ColorRect.new()
		ust.color = ThemeFactory.COL_EMERALD
		ust.custom_minimum_size = Vector2(4, 34)
		uh.add_child(ust)
		var ul := Label.new()
		ul.text = "MODIFIERS UNLOCKED:   " + ", ".join(u_names)
		ul.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ul.add_theme_font_override("font", ThemeFactory.font_display_bold())
		ul.add_theme_font_size_override("font_size", 15)
		ul.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
		uh.add_child(ul)
		up.add_child(uh)
		root.add_child(up)

	# --- MAIN CONTENT: HISTORICAL MAP PLAYBACK (LEFT) + KPI TILES & TIMELINE (RIGHT) ---
	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 16)
	root.add_child(body)

	# Left: Interactive Historical Map Playback
	var pb_panel := PanelContainer.new()
	pb_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pb_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pb_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	body.add_child(pb_panel)

	var pbv := VBoxContainer.new()
	pbv.add_theme_constant_override("separation", 8)
	pb_panel.add_child(pbv)

	var pbh_row := HBoxContainer.new()
	pbh_row.add_theme_constant_override("separation", 6)
	var pbh := Label.new()
	pbh.text = "CAMPAIGN REPLAY"
	pbh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pbh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	pbh.add_theme_font_size_override("font_size", 17)
	pbh_row.add_child(pbh)
	for pm in [[0, "INFECTION"], [1, "REACH"], [2, "CURE"]]:
		var mb := Button.new()
		mb.text = str(pm[1])
		ThemeFactory.style_ghost_button(mb, 11)
		var midx: int = int(pm[0])
		mb.pressed.connect(func(): _playback_map.set_map_mode(midx))
		pbh_row.add_child(mb)
	pbv.add_child(pbh_row)

	_playback_map = WorldMapView.new()
	_playback_map.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_playback_map.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pbv.add_child(_playback_map)

	var ctrl_h := HBoxContainer.new()
	ctrl_h.add_theme_constant_override("separation", 12)
	_btn_play = Button.new()
	_btn_play.text = "❚❚ PAUSE"
	_btn_play.custom_minimum_size = Vector2(102, 32)
	ThemeFactory.style_accent_button(_btn_play, ThemeFactory.COL_CYAN, 13)
	_btn_play.pressed.connect(func():
		_playing = not _playing
		_btn_play.text = "❚❚ PAUSE" if _playing else "▶ PLAY"
	)
	ctrl_h.add_child(_btn_play)

	_scrub = HSlider.new()
	_scrub.min_value = 0
	_scrub.max_value = max(0, sim_state.snapshots.size() - 1)
	_scrub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scrub.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_scrub.value_changed.connect(func(v: float):
		_set_frame(int(v))
	)
	ctrl_h.add_child(_scrub)

	_lbl_frame = Label.new()
	_lbl_frame.custom_minimum_size = Vector2(180, 0)
	_lbl_frame.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lbl_frame.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_frame.add_theme_font_size_override("font_size", 11)
	_lbl_frame.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	ctrl_h.add_child(_lbl_frame)
	pbv.add_child(ctrl_h)

	# Right: Structured 2x3 KPI Grid + Shaded Chart + Milestones
	var right_v := VBoxContainer.new()
	right_v.custom_minimum_size = Vector2(468, 0)
	right_v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_v.add_theme_constant_override("separation", 12)
	body.add_child(right_v)

	var tot: float = maxf(1.0, sim_state.total_pop)
	var kgrid := GridContainer.new()
	kgrid.columns = 3
	kgrid.add_theme_constant_override("h_separation", 8)
	kgrid.add_theme_constant_override("v_separation", 8)
	for kt in [
		["DURATION", "%d DAYS" % sim_state.get_day(), ThemeFactory.COL_TEXT],
		["COUNTRIES", "%d / %d" % [sim_state.regions_reached, sim_data.regions.size()], ThemeFactory.COL_AMBER],
		["TOTAL DEAD", "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_collapsed), FormatUtil.format_pct(sim_state.global_collapsed / tot)], ThemeFactory.COL_CRIMSON_HOT],
		["FINAL CURE", "%.1f%%" % sim_state.research_progress, ThemeFactory.COL_CYAN],
		["EVOLUTIONS", "%d (%d mut)" % [sim_state.owned_upgrades.size(), sim_state.mutation_count], ThemeFactory.COL_VIOLET],
		["MUTAGEN", "%d / %d" % [sim_state.total_mp_spent, sim_state.total_mp_earned], ThemeFactory.COL_EMERALD],
	]:
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tile.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 10, 8))
		var tv := VBoxContainer.new()
		tv.add_theme_constant_override("separation", 1)
		var kl := Label.new()
		kl.text = str(kt[0])
		kl.add_theme_font_override("font", ThemeFactory.font_mono())
		kl.add_theme_font_size_override("font_size", 9)
		kl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		tv.add_child(kl)
		var vl := Label.new()
		vl.text = str(kt[1])
		vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		vl.add_theme_font_size_override("font_size", 17)
		vl.add_theme_color_override("font_color", kt[2])
		tv.add_child(vl)
		tile.add_child(tv)
		kgrid.add_child(tile)
	right_v.add_child(kgrid)

	_chart = TimelineChart.new()
	_chart.custom_minimum_size = Vector2(0, 190)
	right_v.add_child(_chart)

	var ev_p := PanelContainer.new()
	ev_p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ev_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 14, 10))
	var evv := VBoxContainer.new()
	evv.add_theme_constant_override("separation", 6)
	evv.add_child(ThemeFactory.make_section_header("CAMPAIGN MILESTONES", ThemeFactory.COL_AMBER))
	var sc_ev := ScrollContainer.new()
	sc_ev.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var list_v := VBoxContainer.new()
	list_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list_v.add_theme_constant_override("separation", 4)
	for ev in sim_state.event_log:
		if str(ev.get("kind", "")) in ["ambient", "response"]:
			continue
		var l := Label.new()
		l.text = "D%d  —  %s" % [int(ev["day"]), str(ev["text"])]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_font_size_override("font_size", 12)
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		list_v.add_child(l)
	sc_ev.add_child(list_v)
	evv.add_child(sc_ev)
	ev_p.add_child(evv)
	right_v.add_child(ev_p)

	# --- BOTTOM CONTROLS ---
	var bot := HBoxContainer.new()
	bot.add_theme_constant_override("separation", 12)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bot.add_child(sp)

	var btn_retry := Button.new()
	btn_retry.text = "NEW CAMPAIGN"
	btn_retry.custom_minimum_size = Vector2(210, 44)
	ThemeFactory.style_accent_button(btn_retry, ThemeFactory.COL_CRIMSON, 16)
	btn_retry.pressed.connect(func():
		get_tree().change_scene_to_file("res://src/scenes/CampaignSetup.tscn")
	)
	bot.add_child(btn_retry)

	var btn_menu := Button.new()
	btn_menu.text = "MAIN MENU"
	btn_menu.custom_minimum_size = Vector2(180, 44)
	ThemeFactory.style_ghost_button(btn_menu, 15)
	btn_menu.pressed.connect(func():
		get_tree().change_scene_to_file("res://src/scenes/MainMenu.tscn")
	)
	bot.add_child(btn_menu)
	root.add_child(bot)


func _set_frame(idx: int) -> void:
	if sim_state.snapshots.is_empty():
		return
	_frame_idx = clampi(idx, 0, sim_state.snapshots.size() - 1)
	var snap: Dictionary = sim_state.snapshots[_frame_idx]
	_playback_map.set_playback_snapshot(snap)
	_chart.set_data(sim_state.snapshots, _frame_idx)
	_scrub.set_value_no_signal(_frame_idx)
	_lbl_frame.text = "DAY %d  •  %d/%d  •  CURE %d%%" % [
		int(snap.get("day", 0)),
		int(snap.get("regions_reached", 0)),
		sim_data.regions.size(),
		int(round(float(snap.get("research_pct", 0.0)) * 100.0)),
	]


func _process(delta: float) -> void:
	if not _playing or sim_state.snapshots.size() <= 1:
		return
	_play_accum += delta * 14.0
	if _play_accum >= 1.0:
		_play_accum = 0.0
		var nxt: int = (_frame_idx + 1) % sim_state.snapshots.size()
		_set_frame(nxt)
