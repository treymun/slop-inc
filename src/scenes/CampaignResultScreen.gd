extends Control

## Post-Game Result Screen with Campaign KPI Summary, Shaded Timeline Graph,
## Modifier Unlock Banner, and Interactive Historical Map Playback.

var sim_state: SimState
var sim_data: SimData

var _playback_map: WorldMapView
var _replay_hud: _ReplayHudOverlay = null
var _chart: TimelineChart
var _scrub: HSlider
var _btn_play: Button
var _lbl_frame: Label
var _playing: bool = true
var _scrub_resume: int = -1   # while the pointer reads the chart: 1 = resume playing after, 0 = stay paused
var _play_accum: float = 0.0
var _frame_idx: int = 0
var _btn_card: Button
var _lbl_card: Label
var _card_path: String = ""
# Short windows (large Interface Size): smaller verdict, chart and margins, and the event list folds away, so
# the buttons at the bottom always stay on screen
var _compact: bool = false
var _archive_open := false
var _broadcast_active := false
var _content: Control
var _taking_card := false
const Dossier := preload("res://src/ui/WorldDossier.gd")


func _ready() -> void:
	sim_data = SimData.get_shared()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sim_state = GameState.last_completed_state
	if sim_state == null:
		var e := SimEngine.new(sim_data)
		e.start_new_campaign({"strain_name": "Demo", "archetype_id": "bacteria", "starting_region_id": "egy"})
		sim_state = e.state
	sim_data.apply_era(sim_state.era_id)
	theme = ThemeFactory.get_theme()
	AudioManager.set_gramophone(str(sim_data.era.get("music", "")) == "gramophone")
	if NewsBroadcast.wanted() and not GameState.viewing_archive:
		_play_documentary(true)
		return
	_build_ui()
	_set_frame(0)
	set_process(true)


func _play_documentary(first: bool = false, return_to: Control = null) -> void:
	if _broadcast_active or _taking_card:
		return
	_broadcast_active = true
	var saved_focus := get_viewport().gui_get_focus_owner()
	if _content:
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
	set_process(false)
	var nb := NewsBroadcast.new()
	nb.setup(sim_state)
	add_child(nb)
	nb.finished.connect(func():
		if first:
			_build_ui()
			_set_frame(0)
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED
		set_process(true)
		move_child(nb, -1)
		nb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		nb.focus_mode = Control.FOCUS_NONE
		nb.set_process_input(false)
		if bool(GameState.settings.get("reduced_motion", false)):
			nb.queue_free()
		else:
			var tw := create_tween()
			tw.tween_property(nb, "modulate:a", 0.0, 0.35)
			tw.tween_callback(nb.queue_free)
		_broadcast_active = false
		if is_instance_valid(return_to):
			set_process(false)
			_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
			return_to.restore_after_film()
		elif is_instance_valid(saved_focus) and saved_focus.is_visible_in_tree():
			saved_focus.grab_focus()
		else:
			_btn_play.grab_focus()
	, CONNECT_ONE_SHOT)


func _open_dossier(tab: int = 0) -> void:
	if _archive_open or _broadcast_active or _taking_card:
		return
	var saved_focus := get_viewport().gui_get_focus_owner()
	_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
	_archive_open = true
	set_process(false)
	var archive := Dossier.new()
	archive.state = sim_state
	archive.initial_tab = tab
	archive.closed.connect(func():
		_archive_open = false
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED
		if is_instance_valid(saved_focus) and saved_focus.is_visible_in_tree():
			saved_focus.grab_focus()
		else:
			_btn_play.grab_focus()
		set_process(true))
	archive.watch.connect(_play_documentary.bind(false, archive))
	archive.jump.connect(_jump_to_day)
	archive.forked.connect(func(result: Dictionary):
		GameState.career["campaigns_started"] = int(GameState.career.get("campaigns_started", 0)) + 1
		GameState.save_profile()
		GameState.continue_run(result))
	add_child(archive)
	ThemeFactory.pop_in(archive)


func _result_button(parent: Control, caption: String, fn: Callable, primary: bool = false) -> Button:
	var b := Button.new()
	b.text = caption
	b.custom_minimum_size = Vector2(114, 44)
	if primary:
		ThemeFactory.style_accent_button(b, ThemeFactory.COL_CRIMSON, 14)
	else:
		ThemeFactory.style_ghost_button(b, 14)
	b.pressed.connect(fn)
	parent.add_child(b)
	return b


func _build_ui() -> void:
	var is_win: bool = (sim_state.status == "victory")
	var accent: Color = ThemeFactory.COL_AMBER if is_win else ThemeFactory.COL_CYAN
	_compact = get_viewport_rect().size.y < 840.0

	add_child(ThemeFactory.make_backdrop(Color(accent.r * 0.45, accent.g * 0.25, accent.b * 0.25, 0.14)))

	var m := MarginContainer.new()
	_content = m
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 34)
	m.add_theme_constant_override("margin_right", 34)
	m.add_theme_constant_override("margin_top", 12 if _compact else 22)
	m.add_theme_constant_override("margin_bottom", 12 if _compact else 22)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 8 if _compact else 14)
	m.add_child(root)

	# --- RESTRAINED MACHINED RESULT BANNER (Zero neon outline / double-slash clichés!) ---
	# The verdict is a headline on the page, not a framed box: a glow of its colour behind the art and a rule under it
	var banner := PanelContainer.new()
	var ban_sb := StyleBoxFlat.new()
	ban_sb.bg_color = Color(0, 0, 0, 0)
	ban_sb.border_color = Color(accent.r, accent.g, accent.b, 0.45)
	ban_sb.border_width_bottom = 1
	banner.add_theme_stylebox_override("panel", ban_sb)
	root.add_child(banner)

	var b_outer := VBoxContainer.new()
	b_outer.add_theme_constant_override("separation", 0)
	banner.add_child(b_outer)

	var bm := MarginContainer.new()
	bm.add_theme_constant_override("margin_left", 4)
	bm.add_theme_constant_override("margin_right", 6)
	bm.add_theme_constant_override("margin_top", 2)
	bm.add_theme_constant_override("margin_bottom", 14)
	b_outer.add_child(bm)

	var bh := HBoxContainer.new()
	bh.add_theme_constant_override("separation", 18)
	bm.add_child(bh)

	var art_path: String = "res://assets/art/result_victory.png" if is_win else "res://assets/art/result_defeat.png"
	if ResourceLoader.exists(art_path):
		var frame := PanelContainer.new()
		frame.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
		var spot := _VerdictSpotlight.new()
		spot.col = accent
		spot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		frame.add_child(spot)
		var tr := TextureRect.new()
		tr.texture = load(art_path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(110, 78) if _compact else Vector2(150, 106)
		var add_mat := CanvasItemMaterial.new()   # the art's black backdrop drops away
		add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		tr.material = add_mat
		frame.add_child(tr)
		bh.add_child(frame)

	var bv := VBoxContainer.new()
	bv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var h1 := Label.new()
	h1.text = "VICTORY  ·  TOTAL EXTINCTION" if is_win else ("DEFEAT  ·  THE CURE WON" if sim_state.status == "defeat_countermeasure" else "DEFEAT  ·  PLAGUE BURNED OUT")
	h1.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h1.add_theme_font_override("font", ThemeFactory.font_display_bold())
	h1.add_theme_font_size_override("font_size", 30 if _compact else 40)
	h1.add_theme_color_override("font_color", accent)
	bv.add_child(h1)
	# The verdict lands like a stamp: a beat of stillness, then it settles in from slightly larger
	if not bool(GameState.settings.get("reduced_motion", false)) and DisplayServer.get_name() != "headless":
		h1.modulate.a = 0.0
		var st_tw := create_tween()
		st_tw.tween_interval(0.15)
		st_tw.tween_callback(func():
			h1.pivot_offset = Vector2(0.0, h1.size.y * 0.5)
			h1.scale = Vector2.ONE * 1.12)
		st_tw.tween_property(h1, "modulate:a", 1.0, 0.12)
		st_tw.parallel().tween_property(h1, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	var diff_name: String = str(sim_data.get_difficulty(sim_state.difficulty_id).get("name", sim_state.difficulty_id)).to_upper()
	var sub := Label.new()
	sub.text = "%s  ·  %s  ·  %s.  %s" % [sim_state.strain_name, sim_state.archetype_id.to_upper(), diff_name, sim_state.end_reason]
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	bv.add_child(sub)
	# The era it was played in, in the era's colour
	var era_l := Label.new()
	era_l.text = EraStyle.get_s("result_line", "Modern day").to_upper()
	if GameState.viewing_archive:
		era_l.text = "ARCHIVE   /   " + era_l.text
	var ending := str(sim_state.flavor.get("story", {}).get("ending", ""))
	if ending != "":
		era_l.text += "   ·   " + ending.to_upper()
	era_l.clip_text = true
	era_l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	era_l.custom_minimum_size.y = 16
	# and the name the press gave it
	if sim_state.press_name != "":
		era_l.text += "   ·   KNOWN AS %s" % sim_state.press_name.to_upper()
	era_l.add_theme_font_override("font", ThemeFactory.font_caps())
	era_l.add_theme_font_size_override("font_size", 11)
	era_l.add_theme_color_override("font_color", EraStyle.accent())
	era_l.tooltip_text = era_l.text
	era_l.mouse_filter = Control.MOUSE_FILTER_PASS
	bv.add_child(era_l)
	# Epilogue after an extinction: who died last
	if is_win:
		var lh := Label.new()
		lh.text = str(SimFlavor.last_human(sim_state, sim_data).get("line", ""))
		lh.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		lh.add_theme_font_override("font", ThemeFactory.font_body())
		lh.add_theme_font_size_override("font_size", 15)
		lh.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
		bv.add_child(lh)
	_add_epilogue(bv)
	bh.add_child(bv)

	var score_v := VBoxContainer.new()
	score_v.alignment = BoxContainer.ALIGNMENT_CENTER
	# Rating: five hex pips, lit for each biohazard level reached
	var sl := _RatingPips.new()
	sl.custom_minimum_size = Vector2(170, 30)
	sl.size_flags_horizontal = Control.SIZE_SHRINK_END
	sl.lit = int(sim_state.final_rating)
	score_v.add_child(sl)
	var sc := Label.new()
	sc.text = "SCORE  %s" % FormatUtil.format_commas(float(sim_state.final_score))
	sc.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sc.add_theme_font_override("font", ThemeFactory.font_mono())
	sc.add_theme_font_size_override("font_size", 16)
	score_v.add_child(sc)
	bh.add_child(score_v)
	# Payoff: the score counts up and the stars land one by one
	if not bool(GameState.settings.get("reduced_motion", false)) and DisplayServer.get_name() != "headless":
		var final_score: float = float(sim_state.final_score)
		var rating: int = int(sim_state.final_rating)
		sl.lit = 0
		sc.text = "SCORE  0"
		var tw := create_tween()
		tw.tween_interval(0.35)
		tw.tween_method(func(v: float): sc.text = "SCORE  %s" % FormatUtil.format_commas(roundf(v)), 0.0, final_score, 1.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		for i in range(rating):
			var n: int = i + 1
			tw.tween_callback(func():
				sl.light(n)
				AudioManager.play_sfx("collect_mp")
			)
			tw.tween_interval(0.16)

	# Newly unlocked modifiers strip (clean recessed bar, zero neon green border!)
	if not GameState.newly_unlocked_modifiers.is_empty():
		var u_names: Array[String] = []
		for mid in GameState.newly_unlocked_modifiers:
			if sim_data.modifier_by_id.has(mid):
				u_names.append(str(sim_data.modifier_by_id[mid]["name"]))
		var up := PanelContainer.new()
		up.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
		var uh := HBoxContainer.new()
		uh.add_theme_constant_override("separation", 12)
		var ust := ColorRect.new()
		ust.color = ThemeFactory.COL_EMERALD
		ust.custom_minimum_size = Vector2(4, 34)
		uh.add_child(ust)
		var ul := Label.new()
		ul.text = "NEW GENES UNLOCKED   " + ", ".join(u_names)
		ul.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ul.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ul.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ul.add_theme_font_override("font", ThemeFactory.font_display_bold())
		ul.add_theme_font_size_override("font_size", 15)
		ul.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
		uh.add_child(ul)
		up.add_child(uh)
		root.add_child(up)
		# The reward lands a beat after the verdict: the strip slides open and a light sweeps across it
		if not bool(GameState.settings.get("reduced_motion", false)) and DisplayServer.get_name() != "headless":
			up.modulate.a = 0.0
			# a light bar drawn over the strip (a plain Control child: containers would stretch it)
			var sweep := Control.new()
			sweep.mouse_filter = Control.MOUSE_FILTER_IGNORE
			sweep.top_level = true
			sweep.z_index = 5
			add_child(sweep)
			sweep.set_meta("u", -0.2)
			sweep.draw.connect(func():
				var r: Rect2 = up.get_global_rect()
				var u: float = float(sweep.get_meta("u"))
				var x: float = r.position.x + r.size.x * u
				var c0 := Color(ThemeFactory.COL_EMERALD, 0.0)
				var c1 := Color(ThemeFactory.COL_EMERALD, 0.30)
				sweep.draw_polygon(PackedVector2Array([Vector2(x - 70, r.position.y), Vector2(x, r.position.y), Vector2(x, r.end.y), Vector2(x - 70, r.end.y)]), PackedColorArray([c0, c1, c1, c0]))
				sweep.draw_polygon(PackedVector2Array([Vector2(x, r.position.y), Vector2(x + 30, r.position.y), Vector2(x + 30, r.end.y), Vector2(x, r.end.y)]), PackedColorArray([c1, c0, c0, c1]))
			)
			sweep.size = get_viewport_rect().size
			var ut := create_tween()
			ut.tween_interval(1.9)
			ut.tween_property(up, "modulate:a", 1.0, 0.25)
			ut.tween_callback(func(): AudioManager.play_sfx("collect_mp"))
			ut.tween_method(func(v: float):
				sweep.set_meta("u", v)
				sweep.queue_redraw(), -0.1, 1.15, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
			ut.tween_callback(sweep.queue_free)

	# Titles earned this campaign, each with its one-line reason (SimFlavor.feats; counted in GameState.career)
	var feats: Array = SimFlavor.feats(sim_state, sim_data)
	if not feats.is_empty():
		var fh := HBoxContainer.new()
		fh.add_theme_constant_override("separation", 14)
		var fst := ColorRect.new()
		fst.color = ThemeFactory.COL_AMBER
		fst.custom_minimum_size = Vector2(4, 0)
		fh.add_child(fst)
		var fhl := Label.new()
		fhl.text = "TITLES EARNED"
		fhl.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		fhl.add_theme_font_override("font", ThemeFactory.font_caps())
		fhl.add_theme_font_size_override("font_size", 12)
		fhl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		fh.add_child(fhl)
		var flow := HFlowContainer.new()
		flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		flow.add_theme_constant_override("h_separation", 30)
		flow.add_theme_constant_override("v_separation", 4)
		for ft in feats:
			var one := HBoxContainer.new()
			one.add_theme_constant_override("separation", 8)
			var tl := Label.new()
			tl.text = str(ft.get("title", "")).to_upper()
			tl.add_theme_font_override("font", ThemeFactory.font_display_bold())
			tl.add_theme_font_size_override("font_size", 14)
			tl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
			one.add_child(tl)
			var dl2 := Label.new()
			dl2.text = str(ft.get("desc", ""))
			dl2.add_theme_font_size_override("font_size", 13)
			dl2.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			one.add_child(dl2)
			flow.add_child(one)
		fh.add_child(flow)
		root.add_child(fh)
		if not bool(GameState.settings.get("reduced_motion", false)) and DisplayServer.get_name() != "headless":
			fh.modulate.a = 0.0
			var ftw := create_tween()
			ftw.tween_interval(1.5)
			ftw.tween_property(fh, "modulate:a", 1.0, 0.35)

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
	ThemeFactory.decorate_panel(pb_panel)
	body.add_child(pb_panel)

	var pbv := VBoxContainer.new()
	pbv.add_theme_constant_override("separation", 8)
	pb_panel.add_child(pbv)

	var pbh_row := HBoxContainer.new()
	pbh_row.add_theme_constant_override("separation", 6)
	var pbh := Label.new()
	pbh.text = "REPLAY"
	pbh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pbh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	pbh.add_theme_font_size_override("font_size", 17)
	pbh_row.add_child(pbh)
	# the lens is one segmented control, and shows which one is on
	var lens_h := HBoxContainer.new()
	pbh_row.add_child(lens_h)
	var lens_btns: Array = []
	var lens_cols: Array = [ThemeFactory.COL_CRIMSON, ThemeFactory.COL_AMBER, ThemeFactory.COL_CYAN]
	for pm in [[0, "INFECTION"], [1, "REACH"], [2, "CURE"]]:
		var mb := Button.new()
		mb.text = str(pm[1])
		mb.custom_minimum_size = Vector2(0, 28)
		var midx: int = int(pm[0])
		lens_h.add_child(mb)
		lens_btns.append(mb)
		mb.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_playback_map.set_map_mode(midx)
			for k in range(lens_btns.size()):
				ThemeFactory.style_choice(lens_btns[k], k == midx, lens_cols[k], 10)
		)
	for k in range(lens_btns.size()):
		ThemeFactory.style_choice(lens_btns[k], k == 0, lens_cols[k], 10)
	pbv.add_child(pbh_row)

	_playback_map = WorldMapView.new()
	_playback_map.replay_lift = 1.0 # a won game ends with the world dead: keep it readable
	_playback_map.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_playback_map.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pbv.add_child(_playback_map)
	_replay_hud = _ReplayHudOverlay.new()
	_replay_hud.map_view = _playback_map
	if sim_data.region_by_id.has(sim_state.starting_region_id):
		var sr_o: Dictionary = sim_data.region_by_id[sim_state.starting_region_id]
		_replay_hud.origin_uv = Vector2(float(sr_o["uv_center"][0]), float(sr_o["uv_center"][1]))
		_replay_hud.origin_name = str(sr_o["name"]).to_upper()
	_replay_hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_replay_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_playback_map.add_child(_replay_hud)

	var ctrl_h := HBoxContainer.new()
	ctrl_h.add_theme_constant_override("separation", 12)
	_btn_play = Button.new()
	_btn_play.text = "❚❚ PAUSE"
	_btn_play.custom_minimum_size = Vector2(102, 32)
	ThemeFactory.style_accent_button(_btn_play, ThemeFactory.COL_BONE, 13)
	_btn_play.pressed.connect(_toggle_play)
	_btn_play.tooltip_text = "Play or pause the replay   [Space]"
	_btn_play.disabled = sim_state.snapshots.size() < 2
	if _btn_play.disabled:
		_btn_play.text = "STILL"
		_playing = false
	ctrl_h.add_child(_btn_play)

	_scrub = HSlider.new()
	_scrub.min_value = 0
	_scrub.max_value = max(0, sim_state.snapshots.size() - 1)
	_scrub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scrub.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_scrub.value_changed.connect(func(v: float):
		_stop_replay()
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
	var anim_kpi: bool = not bool(GameState.settings.get("reduced_motion", false)) and DisplayServer.get_name() != "headless"
	var kpi_specs: Array = [
		["DURATION", "%d DAYS" % sim_state.get_day(), ThemeFactory.COL_TEXT, "day"],
		["COUNTRIES", "%d / %d" % [sim_state.regions_reached, sim_data.regions.size()], ThemeFactory.COL_TEXT, "nations"],
		["TOTAL DEAD", "%s (%s)" % [FormatUtil.format_exact_short(sim_state.global_collapsed), FormatUtil.format_pct(sim_state.global_collapsed / tot)], ThemeFactory.COL_CRIMSON_HOT, "dead"],
		["FINAL CURE", "%.1f%%" % sim_state.research_progress, ThemeFactory.COL_CYAN, "cure"],
		["TRAITS", "%d  (%d mutated)" % [sim_state.owned_upgrades.size(), sim_state.mutation_count], ThemeFactory.COL_TEXT, "traits"],
		["DNA SPENT", "%d of %d" % [sim_state.total_mp_spent, sim_state.total_mp_earned], ThemeFactory.COL_AMBER, "dna"],
	]
	for ki in range(kpi_specs.size()):
		var kt: Array = kpi_specs[ki]
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tile.add_theme_stylebox_override("panel", ThemeFactory.make_figure_style(2, 8))
		var tv := VBoxContainer.new()
		tv.add_theme_constant_override("separation", 1 + ThemeFactory.fig_gap())
		var kl := Label.new()
		kl.text = str(kt[0])
		kl.add_theme_font_override("font", ThemeFactory.font_caps())
		kl.add_theme_font_size_override("font_size", 10)
		kl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		tv.add_child(kl)
		var vl := Label.new()
		vl.text = str(kt[1])
		vl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		vl.add_theme_font_size_override("font_size", 20)
		vl.add_theme_color_override("font_color", kt[2])
		tv.add_child(vl)
		tile.add_child(tv)
		kgrid.add_child(tile)
		if anim_kpi:
			var kkind: String = str(kt[3])
			var d_final: float = float(sim_state.get_day())
			var r_final: float = float(sim_state.regions_reached)
			var r_tot: int = sim_data.regions.size()
			var dead_final: float = sim_state.global_collapsed
			var cure_final: float = sim_state.research_progress
			var tr_final: float = float(sim_state.owned_upgrades.size())
			var mut_cnt: int = sim_state.mutation_count
			var sp_final: float = float(sim_state.total_mp_spent)
			var earn_cnt: int = sim_state.total_mp_earned
			var ktw := create_tween()
			ktw.tween_interval(0.18 + float(ki) * 0.07)
			ktw.tween_method(func(f: float):
				match kkind:
					"day": vl.text = "%d DAYS" % int(round(d_final * f))
					"nations": vl.text = "%d / %d" % [int(round(r_final * f)), r_tot]
					"dead":
						var dv: float = dead_final * f
						vl.text = "%s (%s)" % [FormatUtil.format_exact_short(dv), FormatUtil.format_pct(dv / tot)]
					"cure": vl.text = "%.1f%%" % (cure_final * f)
					"traits": vl.text = "%d  (%d mutated)" % [int(round(tr_final * f)), int(round(float(mut_cnt) * f))]
					"dna": vl.text = "%d of %d" % [int(round(sp_final * f)), earn_cnt]
			, 0.0, 1.0, 0.72).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	right_v.add_child(kgrid)

	_chart = TimelineChart.new()
	_chart.custom_minimum_size = Vector2(0, 120 if _compact else 190)
	if _compact:
		_chart.size_flags_vertical = Control.SIZE_EXPAND_FILL # takes the room the folded event list leaves
	# Point at the chart to read a day: the replay jumps there while you look, a click keeps it there
	_chart.interactive = true
	_chart.tooltip_text = ""
	var notable: Array = []
	var reports := GameState.library.reports_for(sim_state)
	for ev in reports:
		if str(ev.get("kind", "")) in ["decision", "ending", "milestone", "collapse", "research", "alert", "outcome", "mutation", "recovery", "combo"] or str(ev.get("tag", "")) in ["official", "scientist", "letter", "joke"]:
			notable.append(ev)
	_chart.events = notable
	_chart.scrubbed.connect(func(i: int):
		if _scrub_resume < 0:
			_scrub_resume = 1 if _playing else 0
		_playing = false
		_set_frame(i))
	_chart.scrub_released.connect(func():
		if _scrub_resume == 1:
			_playing = true
		_scrub_resume = -1)
	_chart.picked.connect(func(i: int):
		_scrub_resume = 0
		_playing = false
		_btn_play.text = "▶ PLAY"
		AudioManager.play_sfx("ui_click")
		_set_frame(i))
	right_v.add_child(_chart)

	var ev_p := PanelContainer.new()
	ev_p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ev_p.visible = not _compact
	ev_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 14, 10))
	ThemeFactory.decorate_panel(ev_p)
	var evv := VBoxContainer.new()
	evv.add_theme_constant_override("separation", 6)
	evv.add_child(ThemeFactory.make_section_header("HOW IT HAPPENED", ThemeFactory.COL_AMBER))
	var sc_ev := ScrollContainer.new()
	sc_ev.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var list_v := VBoxContainer.new()
	list_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list_v.add_theme_constant_override("separation", 4)
	var eco_seen: int = 0
	for ev in reports:
		var kind: String = str(ev.get("kind", ""))
		# the health official's arc and the situational jokes belong in the story; other filler does not
		if kind in ["ambient", "response", "world_event", "world", "advert"] and not (str(ev.get("tag", "")) in ["official", "joke"]) and not ev.has("tape"):
			continue
		if kind == "economy" and str(ev.get("region_id", "")) != "":
			eco_seen += 1
			if eco_seen > 2:
				continue # one or two national recessions tell the story; the rest are noise here
		var entry: Dictionary = ev
		if str(ev.get("choice", "")) != "":
			entry = ev.duplicate()
			entry["text"] = "“%s”   %s" % [str(ev.choice), str(ev.get("effect", ""))]
		var row: HBoxContainer = NewsStyle.build_row(entry, sim_state, sim_data.balance)
		var dl: Label = row.get_child(1) as Label
		# click a line to jump the replay to that day
		var ev_day: int = int(ev["day"])
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		row.tooltip_text = "Show day %d in the replay" % ev_day
		row.mouse_entered.connect(func(): dl.add_theme_color_override("font_color", ThemeFactory.COL_BONE))
		row.mouse_exited.connect(func(): dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED))
		row.gui_input.connect(func(e: InputEvent):
			if e is InputEventMouseButton and (e as InputEventMouseButton).pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
				_jump_to_day(ev_day)
		)
		list_v.add_child(row)
	sc_ev.add_child(list_v)
	evv.add_child(sc_ev)
	ev_p.add_child(evv)
	right_v.add_child(ev_p)

	# --- BOTTOM CONTROLS ---
	var bot := HBoxContainer.new()
	bot.add_theme_constant_override("separation", 8)
	if GameState.archive_error != "":
		var failed := HBoxContainer.new()
		var note := Label.new()
		note.text = "ARCHIVE NOT SAVED   /   " + GameState.archive_error
		note.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		failed.add_child(note)
		_result_button(failed, "RETRY SAVE", func():
			if GameState.archive_run(sim_state):
				failed.queue_free()
			else:
				note.text = "ARCHIVE NOT SAVED   /   " + GameState.archive_error)
		root.add_child(failed)
	# Shareable outbreak card: one designed PNG of this campaign in user://cards/
	_btn_card = Button.new()
	_btn_card.text = "SAVE CARD"
	_btn_card.custom_minimum_size = Vector2(114, 44)
	_btn_card.tooltip_text = "Save a picture of this outbreak to share"
	ThemeFactory.style_ghost_button(_btn_card, 15)
	_btn_card.pressed.connect(_save_card)
	bot.add_child(_btn_card)
	# where the card went: the path, trimmed to the space there is (full path in the tooltip); click opens the folder
	_lbl_card = Label.new()
	_lbl_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_card.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_lbl_card.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_lbl_card.mouse_filter = Control.MOUSE_FILTER_STOP
	_lbl_card.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_lbl_card.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_card.add_theme_font_size_override("font_size", 11)
	_lbl_card.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_lbl_card.gui_input.connect(func(ev: InputEvent):
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and _card_path != "":
			if not GameState.web_download(_card_path):
				OS.shell_open(ProjectSettings.globalize_path(_card_path.get_base_dir())))
	bot.add_child(_lbl_card)

	_result_button(bot, "FILM", _play_documentary).tooltip_text = "Watch this campaign’s documentary   [F]"
	_result_button(bot, "PAPERS & TAPES", _open_dossier).tooltip_text = "Read this world's editions, replay footage or copy its challenge code.   [P]"
	_result_button(bot, "COMPARE", _open_dossier.bind(3))
	if not sim_state.flavor.get("archive", {}).get("bookmarks", []).is_empty():
		_result_button(bot, "BRANCH", _open_dossier.bind(2)).tooltip_text = "Return to a turning point in a separate slot."
	_result_button(bot, "RETRY WORLD", GameState.retry_world.bind(sim_state), true).tooltip_text = "Same seed, era, starting country and choices still ahead."
	_result_button(bot, "NEW CAMPAIGN", GameState.goto_scene.bind("res://src/scenes/CampaignSetup.tscn"))
	_result_button(bot, "LIBRARY" if GameState.viewing_archive else "MAIN MENU", _leave_results)
	root.add_child(bot)
	_btn_play.grab_focus.call_deferred()


func _leave_results() -> void:
	if GameState.viewing_archive:
		GameState.set_meta("return_world", sim_state.flavor.get("archive", {}).get("id", ""))
	GameState.goto_scene("res://src/scenes/MainMenu.tscn")


func _stop_replay() -> void:
	_scrub_resume = -1
	_playing = false
	_btn_play.text = "STILL" if _btn_play.disabled else "▶ PLAY"


func _toggle_play() -> void:
	if _btn_play.disabled or _taking_card:
		return
	_playing = not _playing
	_scrub_resume = -1
	_btn_play.text = "❚❚ PAUSE" if _playing else "▶ PLAY"


func _input(event: InputEvent) -> void:
	if _archive_open or _broadcast_active or not is_visible_in_tree():
		return
	if _taking_card:
		if event is InputEventMouseButton or event is InputEventKey or event is InputEventJoypadButton:
			get_viewport().set_input_as_handled()
		return
	var viewport := get_viewport()
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_SPACE: _toggle_play()
			KEY_F: _play_documentary()
			KEY_P: _open_dossier()
			KEY_ESCAPE: _leave_results()
			KEY_HOME, KEY_END:
				_stop_replay()
				_set_frame(0 if event.keycode == KEY_HOME else sim_state.snapshots.size() - 1)
			_: return
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_START: _toggle_play()
			JOY_BUTTON_X: _open_dossier()
			JOY_BUTTON_Y: _play_documentary()
			JOY_BUTTON_B: _leave_results()
			JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER:
				_stop_replay()
				_set_frame(_frame_idx + (1 if event.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1))
			_: return
	else:
		return
	viewport.set_input_as_handled()


## The history-book epilogue: a short excerpt from a history of this outbreak written years later, set off by a
## rule in the era's colour, and its citation (SimFlavor.epilogue: pure, no RNG). Self-contained.
func _add_epilogue(parent: Control) -> void:
	var ep: Dictionary = SimFlavor.epilogue(sim_state, sim_data)
	if str(ep.get("text", "")) == "":
		return
	var quote := PanelContainer.new()
	var q_sb := StyleBoxFlat.new()
	q_sb.bg_color = Color(0, 0, 0, 0)
	q_sb.border_color = Color(EraStyle.accent(), 0.55)
	q_sb.border_width_left = 2
	q_sb.content_margin_left = 12
	q_sb.content_margin_top = 4
	q_sb.content_margin_bottom = 2
	quote.add_theme_stylebox_override("panel", q_sb)
	var qv := VBoxContainer.new()
	qv.add_theme_constant_override("separation", 3)
	quote.add_child(qv)
	var ex := Label.new()
	ex.text = str(ep["text"])
	ex.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ex.add_theme_font_override("font", ThemeFactory.font_body())
	ex.add_theme_font_size_override("font_size", 12 if _compact else 14)
	ex.add_theme_color_override("font_color", Color(ThemeFactory.COL_BONE, 0.88))
	qv.add_child(ex)
	var cite := Label.new()
	cite.text = str(ep.get("cite", ""))
	cite.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cite.add_theme_font_override("font", ThemeFactory.font_caps())
	cite.add_theme_font_size_override("font_size", 10)
	cite.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	qv.add_child(cite)
	cite.visible = not _compact
	parent.add_child(quote)


## "How it happened": a clicked line pauses the replay on the first frame of its day.
func _jump_to_day(day: int) -> void:
	if sim_state.snapshots.is_empty():
		return
	var best: int = sim_state.snapshots.size() - 1
	for i in range(sim_state.snapshots.size()):
		if int(sim_state.snapshots[i].get("day", 0)) >= day:
			best = i
			break
	_stop_replay()
	AudioManager.play_sfx("ui_click")
	_set_frame(best)


func _set_frame(idx: int) -> void:
	if sim_state.snapshots.is_empty():
		return
	_frame_idx = clampi(idx, 0, sim_state.snapshots.size() - 1)
	var snap: Dictionary = sim_state.snapshots[_frame_idx]
	_playback_map.set_playback_snapshot(snap)
	if _replay_hud != null:
		_replay_hud.set_snapshot(snap)
	_chart.set_data(sim_state.snapshots, _frame_idx)
	_scrub.set_value_no_signal(_frame_idx)
	_lbl_frame.text = "DAY %d  ·  %d/%d  ·  CURE %d%%" % [
		int(snap.get("day", 0)),
		int(snap.get("regions_reached", 0)),
		sim_data.regions.size(),
		int(round(float(snap.get("research_pct", 0.0)) * 100.0)),
	]


func _process(delta: float) -> void:
	if not _playing or _taking_card or sim_state.snapshots.size() <= 1:
		return
	# Leave short runs on screen long enough to read, even with just two samples.
	_play_accum += delta * clampf(float(sim_state.snapshots.size()) / 24.0, 0.6, 30.0)
	if _play_accum >= 1.0:
		var nxt: int = (_frame_idx + int(_play_accum)) % sim_state.snapshots.size()
		_play_accum = fmod(_play_accum, 1.0)
		_set_frame(nxt)


## SAVE CARD: show the final frame of the replay, let the map's fronts settle, grab that part of the screen
## and hand it to OutbreakCard, which lays out the shareable PNG in user://cards/.
func _save_card() -> void:
	if _btn_card == null or _btn_card.disabled:
		return
	AudioManager.play_sfx("ui_click")
	_lbl_card.text = ""
	_btn_card.disabled = true
	_btn_card.text = "SAVING…"
	_taking_card = true
	var old_frame := _frame_idx
	_chart.interactive = false
	var was_playing: bool = _playing
	_playing = false
	_btn_play.text = "▶ PLAY"
	_set_frame(sim_state.snapshots.size() - 1)
	# no hover or selection outline on the picture
	var old_filter: Control.MouseFilter = _playback_map.mouse_filter
	var old_sel: String = _playback_map.selected_region_id
	_playback_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_playback_map.hovered_region_id = ""
	_playback_map.selected_region_id = ""
	if _replay_hud != null:
		_replay_hud.visible = false
	_playback_map.refresh_gpu_state()
	await get_tree().create_timer(1.4).timeout   # displayed coverage eases toward the frame (~1 s)
	if not is_inside_tree():
		return
	await RenderingServer.frame_post_draw
	if not is_inside_tree():
		return
	var vp: Viewport = get_viewport()
	var shot: Image = vp.get_texture().get_image()
	if _replay_hud != null:
		_replay_hud.visible = true
	_playback_map.mouse_filter = old_filter
	_playback_map.selected_region_id = old_sel
	_playback_map.refresh_gpu_state()
	var xf: Transform2D = vp.get_final_transform() * _playback_map.get_global_transform_with_canvas()
	var r := Rect2(xf.origin, _playback_map.size * xf.get_scale()).intersection(Rect2(Vector2.ZERO, Vector2(shot.get_size())))
	var map_img: Image = null
	if r.size.x > 16.0 and r.size.y > 16.0:
		# keep the card's 16:9 window: trim the map's long side around its centre
		var want: float = 16.0 / 9.0
		if r.size.x / r.size.y > want:
			var nw: float = r.size.y * want
			r = Rect2(r.position.x + (r.size.x - nw) * 0.5, r.position.y, nw, r.size.y)
		else:
			var nh: float = r.size.x / want
			r = Rect2(r.position.x, r.position.y + (r.size.y - nh) * 0.5, r.size.x, nh)
		map_img = shot.get_region(Rect2i(r))
	var linear: bool = bool(ProjectSettings.get_setting("rendering/viewport/hdr_2d", false))
	_card_path = await OutbreakCard.save(self, sim_state, map_img, linear)
	if not is_inside_tree():
		return
	_btn_card.disabled = false
	_btn_card.text = "SAVE CARD"
	_taking_card = false
	_chart.interactive = true
	_set_frame(old_frame)
	_playing = was_playing
	_btn_play.text = "STILL" if _btn_play.disabled else ("❚❚ PAUSE" if _playing else "▶ PLAY")
	if _card_path != "":
		AudioManager.play_sfx("collect_mp")
		# file name first, then the folder, so a narrow window trims the folder rather than the name
		var full: String = ProjectSettings.globalize_path(_card_path)
		if GameState.web_download(_card_path):
			_lbl_card.text = "Downloaded %s" % full.get_file()
			_lbl_card.tooltip_text = "Click to download it again"
		else:
			_lbl_card.text = "Saved %s  to  %s" % [full.get_file(), full.get_base_dir()]
			_lbl_card.tooltip_text = full + "\n(click to open the folder)"
	else:
		_lbl_card.text = "Could not save the card."
		_lbl_card.tooltip_text = ""


## Five hexagonal pips with a biohazard trefoil, lit amber up to the rating; a newly lit pip flashes and settles.
class _RatingPips extends Control:
	var lit: int = 0:
		set(v):
			lit = v
			queue_redraw()
	var _pop: Dictionary = {}   # pip index -> age

	func light(n: int) -> void:
		lit = n
		_pop[n - 1] = 0.0
		set_process(true)

	func _process(delta: float) -> void:
		for k in _pop.keys().duplicate():
			_pop[k] = float(_pop[k]) + delta
			if float(_pop[k]) > 0.45:
				_pop.erase(k)
		if _pop.is_empty():
			set_process(false)
		queue_redraw()

	func _hex(c: Vector2, r: float) -> PackedVector2Array:
		var pts := PackedVector2Array()
		for i in range(6):
			var a: float = PI / 6.0 + float(i) * TAU / 6.0
			pts.append(c + Vector2(cos(a), sin(a)) * r)
		return pts

	func _draw() -> void:
		var r: float = minf(size.y * 0.48, size.x / 11.0)
		var step: float = r * 2.05
		var x0: float = size.x - step * 5.0 + step * 0.5
		var amber: Color = ThemeFactory.COL_AMBER
		for i in range(5):
			var c := Vector2(x0 + step * float(i), size.y * 0.5)
			var on: bool = i < lit
			var k: float = 1.0
			if _pop.has(i):
				var u: float = clampf(float(_pop[i]) / 0.45, 0.0, 1.0)
				k = 1.0 + 0.35 * (1.0 - u) * (1.0 - u)
				var ring := _hex(c, r * (1.0 + 0.9 * u))
				ring.append(ring[0])
				draw_polyline(ring, Color(amber, 0.7 * (1.0 - u)), 1.5, true)
			var pts := _hex(c, r * k)
			draw_colored_polygon(pts, Color(amber.r * 0.35, amber.g * 0.25, amber.b * 0.12, 1.0) if on else Color(0.08, 0.08, 0.085))
			var rim := pts.duplicate()
			rim.append(pts[0])
			draw_polyline(rim, amber if on else Color(amber, 0.28), 1.5, true)
			# trefoil: three blades round a hub
			var ic: Color = Color(1.0, 0.86, 0.55) if on else Color(amber, 0.22)
			for b in range(3):
				var a: float = -PI / 2.0 + float(b) * TAU / 3.0
				draw_circle(c + Vector2(cos(a), sin(a)) * r * 0.36 * k, r * 0.24 * k, ic)
			draw_circle(c, r * 0.17 * k, Color(0.08, 0.06, 0.03) if on else Color(0.08, 0.08, 0.085))
			draw_circle(c, r * 0.09 * k, ic)


class _VerdictSpotlight extends Control:
	## Soft breathing radial spotlight halo behind the victory/defeat emblem.
	var col: Color = Color(1.0, 0.72, 0.25)
	var _t: float = 0.0
	var _tex: GradientTexture2D = null

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(not bool(GameState.settings.get("reduced_motion", false)))

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		if _tex == null:
			var g := Gradient.new()
			g.set_color(0, Color(1, 1, 1, 1.0))
			g.set_color(1, Color(1, 1, 1, 0.0))
			g.add_point(0.45, Color(1, 1, 1, 0.32))
			_tex = GradientTexture2D.new()
			_tex.gradient = g
			_tex.fill = GradientTexture2D.FILL_RADIAL
			_tex.fill_from = Vector2(0.5, 0.5)
			_tex.fill_to = Vector2(1.0, 0.5)
			_tex.width = 128
			_tex.height = 128
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var pulse: float = 0.78 if reduced else (0.72 + 0.28 * (0.5 + 0.5 * sin(_t * 1.8)))
		var rx: float = size.x * 0.50
		var ry: float = size.y * 0.50
		var c: Vector2 = size * 0.5
		draw_texture_rect(_tex, Rect2(c - Vector2(rx, ry), Vector2(rx * 2.0, ry * 2.0)), false, Color(col.r, col.g, col.b, 0.30 * pulse))


class _ReplayHudOverlay extends Control:
	## Documentary overlay on the Results playback map: Origin Zero pin + live bottom-left replay readout.
	var map_view: WorldMapView = null
	var origin_uv: Vector2 = Vector2(-1.0, -1.0)
	var origin_name: String = ""
	var _day: int = 0
	var _inf_pct: float = 0.0
	var _dead_pct: float = 0.0
	var _cure_pct: float = 0.0
	var _t: float = 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func set_snapshot(snap: Dictionary) -> void:
		_day = int(snap.get("day", 0))
		_inf_pct = clampf(float(snap.get("active_pct", 0.0)) * 100.0, 0.0, 100.0)
		_dead_pct = clampf(float(snap.get("collapsed_pct", 0.0)) * 100.0, 0.0, 100.0)
		_cure_pct = clampf(float(snap.get("research_pct", 0.0)) * 100.0, 0.0, 100.0)
		queue_redraw()

	func _process(delta: float) -> void:
		if not bool(GameState.settings.get("reduced_motion", false)):
			_t += delta
			queue_redraw()

	func _draw() -> void:
		if map_view == null or size.x < 120.0:
			return
		var f_mono: Font = ThemeFactory.font_mono()
		var f_caps: Font = ThemeFactory.font_caps()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		# 1. Pulsing Origin Zero reticle pinned on Patient Zero's starting country
		if origin_uv.x >= 0.0:
			var op: Vector2 = map_view.uv_to_screen(origin_uv)
			if op.x > 16.0 and op.x < size.x - 16.0 and op.y > 16.0 and op.y < size.y - 36.0:
				var cr: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.22))
				var ring_f: float = 0.45 if reduced else fposmod(_t * 0.55, 1.0)
				draw_arc(op, lerpf(6.0, 22.0, ring_f), 0.0, TAU, 28, Color(cr.r, cr.g, cr.b, (1.0 - ring_f) * 0.78), 1.5, true)
				draw_arc(op, 7.0, 0.0, TAU, 20, Color(cr.r, cr.g, cr.b, 0.88), 1.3, true)
				draw_line(op + Vector2(-10.0, 0), op + Vector2(-4.0, 0), cr, 1.2)
				draw_line(op + Vector2(4.0, 0), op + Vector2(10.0, 0), cr, 1.2)
				draw_line(op + Vector2(0, -10.0), op + Vector2(0, -4.0), cr, 1.2)
				draw_line(op + Vector2(0, 4.0), op + Vector2(0, 10.0), cr, 1.2)
				draw_circle(op, 2.2, Color(1.0, 0.96, 0.82))
				var otxt: String = "ORIGIN  ·  %s" % origin_name if origin_name != "" else "ORIGIN ZERO"
				var otw: float = f_caps.get_string_size(otxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x + 10.0
				var obox := Rect2(clampf(op.x - otw * 0.5, 8.0, size.x - otw - 8.0), maxf(8.0, op.y - 26.0), otw, 13.0)
				# country names on the map step around the reticle and this tag (same coordinates: this layer covers the map)
				var want: Array[Rect2] = [obox.grow(2.0), Rect2(op - Vector2(12, 12), Vector2(24, 24))]
				if map_view.extra_marker_rects != want:
					map_view.extra_marker_rects = want
					map_view.queue_redraw()
				draw_rect(obox, Color(0.04, 0.04, 0.05, 0.86), true)
				draw_rect(Rect2(obox.position, Vector2(2.0, obox.size.y)), cr, true)
				draw_string(f_caps, Vector2(obox.position.x + 5.0, obox.position.y + 9.5), otxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, cr.lightened(0.25))
		# 2. Translucent documentary telemetry pill in the bottom-left corner of the replay map
		var parts: Array = [
			["DAY %d" % _day, ThemeFactory.COL_BONE],
			["INF %d%%" % int(round(_inf_pct)), ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))],
			["DEAD %d%%" % int(round(_dead_pct)), Color(0.76, 0.80, 0.86)],
			["CURE %d%%" % int(round(_cure_pct)), ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.86, 1.0))],
		]
		var total_w: float = 16.0
		for pr in parts:
			total_w += f_mono.get_string_size(str(pr[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 14.0
		var pill := Rect2(10.0, size.y - 30.0, total_w, 20.0)
		draw_rect(pill, Color(0.03, 0.035, 0.045, 0.84), true)
		draw_rect(pill, Color(ThemeFactory.COL_TEXT, 0.16), false, 1.0)
		var cx: float = pill.position.x + 10.0
		for pi in range(parts.size()):
			var s_p: String = str(parts[pi][0])
			var c_p: Color = parts[pi][1]
			draw_string(f_mono, Vector2(cx, pill.position.y + 13.5), s_p, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, c_p)
			cx += f_mono.get_string_size(s_p, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 14.0
			if pi < parts.size() - 1:
				draw_line(Vector2(cx - 7.0, pill.position.y + 4.5), Vector2(cx - 7.0, pill.end.y - 4.5), Color(ThemeFactory.COL_TEXT, 0.18), 1.0)
