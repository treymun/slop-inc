class_name OptionsModal
extends Control

## Options, shared by the main menu and the pause menu: display, graphics, audio, gameplay,
## accessibility and controls. Changes apply and save immediately.

signal closed

var _active_tab: String = "display"
var _tab_btns: Dictionary = {}
var _body_box: VBoxContainer
var _tab_title: Label
var _tab_sub: Label
var _win: PanelContainer


func _ready() -> void:
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	get_viewport().size_changed.connect(_fit_window)
	visible = false


func _fit_window() -> void:
	if _win == null or not is_inside_tree():
		return
	var vp: Vector2 = size if size.x > 1.0 else get_viewport_rect().size
	_win.custom_minimum_size = Vector2(minf(940.0, maxf(320.0, vp.x - 32.0)), minf(640.0, maxf(260.0, vp.y - 32.0)))


func open(initial_tab: String = "display") -> void:
	_fit_window()
	visible = true
	ThemeFactory.pop_in(self)
	AudioManager.play_sfx("ui_open")
	_select_tab(initial_tab)


func close() -> void:
	visible = false
	AudioManager.play_sfx("ui_close")
	closed.emit()


func _build_ui() -> void:
	var dim := ThemeFactory.make_frosted_backdrop(Color(0.42, 0.06, 0.09, 0.08), 0.62)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(ctr)

	var win := PanelContainer.new()
	_win = win
	win.custom_minimum_size = Vector2(940, 640)
	win.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	ThemeFactory.decorate_panel(win)
	ctr.add_child(win)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 0)
	win.add_child(root_v)

	# Top Title Strip
	var top_p := PanelContainer.new()
	top_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0, 0, 0, 0), ThemeFactory.COL_HAIRLINE, 0, 0, 24, 18))
	var top_h := HBoxContainer.new()
	var title := Label.new()
	title.text = "OPTIONS"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 24)
	top_h.add_child(title)

	var sub := Label.new()
	sub.text = "CHANGES SAVE AUTOMATICALLY"
	sub.add_theme_font_override("font", ThemeFactory.font_mono())
	sub.add_theme_font_size_override("font_size", 11)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	sub.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	top_h.add_child(sub)
	top_p.add_child(top_h)
	root_v.add_child(top_p)
	root_v.add_child(ThemeFactory.make_divider(false))

	# Middle Split: Category Sidebar (left) + Settings Body (right)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 0)
	root_v.add_child(split)

	var side_p := PanelContainer.new()
	side_p.custom_minimum_size = Vector2(196, 0)
	var side_sb := StyleBoxFlat.new()
	side_sb.bg_color = Color(0.036, 0.043, 0.056, 0.92) if ThemeFactory.skin == "modern" else ThemeFactory.COL_PANEL_WELL
	side_sb.content_margin_left = 12
	side_sb.content_margin_right = 12
	side_sb.content_margin_top = 16
	side_sb.content_margin_bottom = 16
	side_p.add_theme_stylebox_override("panel", side_sb)
	var side_v := VBoxContainer.new()
	side_v.add_theme_constant_override("separation", 6)
	for t_info in [
		["display", "DISPLAY"],
		["graphics", "GRAPHICS"],
		["audio", "AUDIO"],
		["gameplay", "GAMEPLAY"],
		["access", "ACCESSIBILITY"],
		["controls", "CONTROLS"],
	]:
		var tid: String = str(t_info[0])
		var btn := Button.new()
		btn.text = str(t_info[1])
		btn.custom_minimum_size = Vector2(0, 40)
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_tab(tid)
		)
		_tab_btns[tid] = btn
		side_v.add_child(btn)
	side_p.add_child(side_v)
	split.add_child(side_p)
	split.add_child(ThemeFactory.make_divider(true))

	# Right Content Scroll Area
	var right_m := MarginContainer.new()
	right_m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_m.add_theme_constant_override("margin_left", 24)
	right_m.add_theme_constant_override("margin_right", 24)
	right_m.add_theme_constant_override("margin_top", 18)
	right_m.add_theme_constant_override("margin_bottom", 18)
	split.add_child(right_m)

	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 12)
	right_m.add_child(rv)

	_tab_title = Label.new()
	_tab_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_tab_title.add_theme_font_size_override("font_size", 18)
	_tab_title.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	rv.add_child(_tab_title)
	_tab_sub = Label.new()
	_tab_sub.add_theme_font_size_override("font_size", 12)
	_tab_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	rv.add_child(_tab_sub)

	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body_box = VBoxContainer.new()
	_body_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body_box.add_theme_constant_override("separation", 10)
	sc.add_child(_body_box)
	rv.add_child(sc)

	# Bottom Footer Strip
	root_v.add_child(ThemeFactory.make_divider(false))
	var foot_p := PanelContainer.new()
	foot_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 0, 22, 14))
	var fh := HBoxContainer.new()
	var btn_reset := Button.new()
	btn_reset.text = "RESET DEFAULTS"
	btn_reset.custom_minimum_size = Vector2(150, 34)
	ThemeFactory.style_ghost_button(btn_reset, 12)
	btn_reset.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		GameState.reset_settings_to_defaults()
		_select_tab(_active_tab)
	)
	fh.add_child(btn_reset)

	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fh.add_child(sp)

	var btn_done := Button.new()
	btn_done.text = "DONE"
	btn_done.custom_minimum_size = Vector2(124, 36)
	ThemeFactory.style_accent_button(btn_done, ThemeFactory.COL_CRIMSON, 14)
	btn_done.pressed.connect(close)
	fh.add_child(btn_done)
	foot_p.add_child(fh)
	root_v.add_child(foot_p)


func _select_tab(tid: String) -> void:
	_active_tab = tid
	for k in _tab_btns.keys():
		var b: Button = _tab_btns[k]
		if k == tid:
			ThemeFactory.style_nav_item(b, ThemeFactory.COL_CRIMSON, 14)
			var act_sb := StyleBoxFlat.new()
			act_sb.bg_color = Color(ThemeFactory.COL_CRIMSON.r, ThemeFactory.COL_CRIMSON.g, ThemeFactory.COL_CRIMSON.b, 0.16)
			act_sb.border_color = ThemeFactory.COL_CRIMSON if ThemeFactory.skin != "e1919" else ThemeFactory.COL_AMBER
			act_sb.border_width_left = 3
			act_sb.border_width_bottom = 1
			act_sb.content_margin_left = 16
			act_sb.content_margin_right = 12
			act_sb.content_margin_top = 8
			act_sb.content_margin_bottom = 8
			b.add_theme_stylebox_override("normal", act_sb)
			b.add_theme_stylebox_override("hover", act_sb)
			b.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
		else:
			ThemeFactory.style_nav_item(b, ThemeFactory.COL_CRIMSON, 14)

	for ch in _body_box.get_children():
		ch.queue_free()

	match tid:
		"display": _populate_display()
		"graphics": _populate_graphics()
		"audio": _populate_audio()
		"gameplay": _populate_gameplay()
		"access": _populate_access()
		"controls": _populate_controls()
	_tab_title.text = {"display": "DISPLAY", "graphics": "GRAPHICS", "audio": "AUDIO", "gameplay": "GAMEPLAY", "access": "ACCESSIBILITY", "controls": "CONTROLS"}.get(tid, "")
	_tab_sub.text = {
		"display": "How the game sits on your screen.",
		"graphics": "How the map looks. Lower settings run better on older graphics cards.",
		"audio": "Volume for music, effects and the announcer.",
		"gameplay": "Pauses, map information, the found tapes and how a game ends.",
		"access": "Make the game easier to see, read and follow.",
		"controls": "Keyboard and mouse.",
	}.get(tid, "")


func _populate_display() -> void:
	_add_segmented_row(
		"Window Mode",
		"A window, a borderless window the size of your screen, or true full screen.",
		"display_mode",
		[["windowed", "WINDOWED"], ["borderless", "BORDERLESS"], ["fullscreen", "FULLSCREEN"]],
		func(val: String):
			GameState.settings["display_mode"] = val
			GameState.settings["fullscreen"] = (val == "fullscreen")
			GameState.apply_settings()
			GameState.save_profile()
	)
	_add_segmented_row(
		"Window Resolution",
		"Window size when not full screen. The interface scales to fit.",
		"resolution",
		[["1280x720", "720P"], ["1600x900", "900P"], ["1920x1080", "1080P"], ["2560x1440", "1440P"]],
		func(val: String):
			GameState.apply_window_resolution(val)
			GameState.save_profile()
	)
	_add_switch_row("Vertical Sync", "Stops the picture tearing when you pan and zoom.", "vsync", ThemeFactory.COL_BONE)


func _populate_audio() -> void:
	_add_slider_row("Master Volume", "Everything at once.", "master_volume", 0.0, 1.0, 0.05)
	_add_slider_row("Music", "The soundtrack in menus and during a campaign.", "music_volume", 0.0, 1.0, 0.05)
	_add_slider_row("Sound Effects", "Token pickups, evolving, mutations and Cure warnings.", "sfx_volume", 0.0, 1.0, 0.05)
	_add_switch_row("Mute in Background", "Goes quiet when you switch to another window.", "mute_unfocused", ThemeFactory.COL_BONE)
	_add_switch_row("Tape Sound", "The sound on the found tapes: in the Evolve screen, on the map and in the end-of-game broadcast.", "tape_sound", ThemeFactory.COL_CRIMSON)
	_add_switch_row("Ambience", "A quiet sound of the era under the map: telegraphs in 1919, a newsroom in 2019, the city today.", "ambience", ThemeFactory.COL_BONE)

	var test_h := HBoxContainer.new()
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	test_h.add_child(sp)
	var b_test := Button.new()
	b_test.text = "PLAY A TEST SOUND"
	b_test.custom_minimum_size = Vector2(210, 34)
	ThemeFactory.style_ghost_button(b_test, 12)
	b_test.pressed.connect(func(): AudioManager.play_sfx("evolve_purchase"))
	test_h.add_child(b_test)
	_body_box.add_child(test_h)


func _add_section(title_s: String) -> void:
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 4)
	_body_box.add_child(gap)
	_body_box.add_child(ThemeFactory.make_section_header(title_s, ThemeFactory.COL_TEXT_MUTED))


const QUALITY := {
	"low": {"bloom": false, "weather": false, "film_grain": false, "cinematics": true, "traffic": "light", "daynight": false},
	"medium": {"bloom": true, "weather": false, "film_grain": true, "cinematics": true, "traffic": "light", "daynight": true},
	"high": {"bloom": true, "weather": true, "film_grain": true, "cinematics": true, "traffic": "full", "daynight": true},
}


func _current_quality() -> String:
	for q in ["high", "medium", "low"]:
		var ok: bool = true
		for k in (QUALITY[q] as Dictionary).keys():
			if GameState.settings.get(k, QUALITY["high"][k]) != QUALITY[q][k]: # settings older saves lack count as the default
				ok = false
				break
		if ok:
			return q
	return "custom"


func _populate_graphics() -> void:
	GameState.settings["graphics_quality"] = _current_quality()
	_add_segmented_row("Quality", "Sets everything below at once. Change any of them and this shows Custom.", "graphics_quality",
		[["low", "LOW"], ["medium", "MEDIUM"], ["high", "HIGH"], ["custom", "CUSTOM"]],
		func(val: String):
			if QUALITY.has(val):
				for k in (QUALITY[val] as Dictionary).keys():
					GameState.settings[k] = QUALITY[val][k]
			GameState.settings["graphics_quality"] = val
			GameState.apply_settings()
			GameState.save_profile()
			_select_tab.call_deferred("graphics")
	)
	_add_section("LIGHT AND WEATHER")
	_add_switch_row("Bloom", "City lights and outbreak fronts glow.", "bloom", ThemeFactory.COL_BONE)
	_add_switch_row("Day and Night", "Sunlight sweeps across the map as time passes. Off keeps the map at night.", "daynight", ThemeFactory.COL_BONE)
	_add_switch_row("Weather", "Seasonal clouds, cyclones and snow cover.", "weather", ThemeFactory.COL_BONE)
	_add_switch_row("Film Grain", "A fine grain over the whole screen, like printed film.", "film_grain", ThemeFactory.COL_BONE)
	_add_section("MAP ACTIVITY")
	_add_segmented_row("Background Traffic", "Planes and ships going about their business. Infected and Cure flights always show.", "traffic",
		[["full", "FULL"], ["light", "LIGHT"], ["off", "OFF"]],
		func(val: String):
			GameState.settings["traffic"] = val
			GameState.save_profile()
			_select_tab.call_deferred("graphics")
	)
	_add_switch_row("Event Cam", "A small live inset shows turning points, like a nation falling. Click it to fly there.", "cinematics", ThemeFactory.COL_BONE)


func _populate_gameplay() -> void:
	_add_section("TIME")
	_add_switch_row("Pause When Discovered", "Stops the clock when doctors identify your disease.", "auto_pause_alerts", ThemeFactory.COL_AMBER)
	_add_switch_row("Pause on Mutations", "Stops the clock whenever your disease mutates on its own.", "auto_pause_mutations", ThemeFactory.COL_VIOLET)
	_add_section("TOKENS")
	_add_switch_row("Auto-Collect Tokens", "DNA and Cure tokens are picked up for you a moment after they appear, for the full amount. Nothing is taken off your score.", "auto_collect", ThemeFactory.COL_AMBER)
	_add_row_warning("Chasing tokens is a big part of how the game feels. With this on, a campaign can play itself and feel flat. Try it with this off first.")
	_add_section("MAP")
	_add_switch_row("Country Info on Hover", "Shows a small card with a country's numbers when you point at it.", "show_hover_tooltip", ThemeFactory.COL_BONE)
	_add_switch_row("Ports and Airports", "Marks each country's ports and airports when zoomed in, struck through when closed.", "show_port_badges", ThemeFactory.COL_BONE)
	_add_slider_row("Keyboard Pan Speed", "How fast WASD and the arrow keys move the map.", "camera_pan_speed", 0.5, 1.8, 0.1)
	_add_section("FOUND TAPES")
	_add_switch_row("Trait Tapes", "Pointing at a symptom, transmission or ability in the Evolve screen plays an old tape about it.", "symptom_tapes", ThemeFactory.COL_CRIMSON)
	_add_switch_row("Event Tapes", "The big moments of a game (the first case abroad, the first lockdown, a riot, the Cure) play a short tape in the corner of the map. Click one to switch it off.", "event_tapes", ThemeFactory.COL_CRIMSON)
	_add_section("ENDING")
	_add_switch_row("News Broadcast", "Each game ends with a short special report in its era's style (newsreel, TV or live stream): a replay, front pages and one last tape. Click to skip it.", "end_broadcast", ThemeFactory.COL_CRIMSON)
	_add_switch_row("Era Title Card", "A new campaign opens with its era's title card: a 1919 intertitle, a 2019 news lower third or a phone notification today.", "era_intro", ThemeFactory.COL_BONE)
	_add_section("VOICE")
	_add_switch_row("Announcer", "A news announcer calls out big moments, like the disease being discovered or the Cure being released.", "announcer", ThemeFactory.COL_BONE)


func _populate_access() -> void:
	_add_switch_row("Colourblind Mode", "Healthy towns glow paper-white instead of warm yellow and the infection is a pure red, so the two stay apart with red-green colour blindness.", "high_contrast", ThemeFactory.COL_AMBER)
	_add_switch_row("Reduced Motion", "Turns off drifting, bobbing, camera easing and cinematic moments.", "reduced_motion", ThemeFactory.COL_BONE)
	_add_slider_row("Interface Size", "Makes every menu and panel bigger or smaller.", "ui_scale", 0.8, 1.3, 0.05)


func _populate_controls() -> void:
	var binds := [
		["Q  /  E", "Open or close the Evolve screen"],
		["TAB", "Open the World screen: every country, the news and the economy"],
		["G", "Switch between the flat map and the globe"],
		["SPACE", "Pause or resume"],
		["1  /  2  /  3  /  4", "Game speed: 1×, 2.5×, 5× and 10×"],
		["SCROLL WHEEL", "Zoom towards the cursor"],
		["DRAG  /  WASD  /  ARROWS", "Move around the map"],
		["R", "Zoom back out to the whole world"],
		["H", "Photo mode: hide the interface (F12 saves a picture)"],
		["POINT AT A TOKEN", "Collect DNA, or set the Cure back: just move the pointer over it"],
		["ESC", "Close what is open, or pause"],
	]
	for b in binds:
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", ThemeFactory.make_row_style(4, 9))
		var h := HBoxContainer.new()
		var kl := Label.new()
		kl.text = str(b[0])
		kl.custom_minimum_size = Vector2(180, 0)
		kl.add_theme_font_override("font", ThemeFactory.font_mono())
		kl.add_theme_font_size_override("font_size", 12)
		kl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		h.add_child(kl)
		var dl := Label.new()
		dl.text = str(b[1])
		dl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dl.add_theme_font_size_override("font_size", 13)
		h.add_child(dl)
		row.add_child(h)
		_body_box.add_child(row)


func _make_row_shell(title_s: String, desc_s: String) -> HBoxContainer:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", ThemeFactory.make_row_style(4, 12))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 16)
	var lv := VBoxContainer.new()
	lv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lv.add_theme_constant_override("separation", 2)
	var tl := Label.new()
	tl.text = title_s
	tl.add_theme_font_override("font", ThemeFactory.font_body_semi())
	tl.add_theme_font_size_override("font_size", 14)
	lv.add_child(tl)
	var dl := Label.new()
	dl.text = desc_s
	dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dl.add_theme_font_size_override("font_size", 12)
	dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lv.add_child(dl)
	h.add_child(lv)
	panel.add_child(h)
	_body_box.add_child(panel)
	return h


func _add_switch_row(title_s: String, desc_s: String, key: String, accent: Color) -> void:
	var h: HBoxContainer = _make_row_shell(title_s, desc_s)
	var cur: bool = bool(GameState.settings.get(key, false))
	var btn: Button = ThemeFactory.make_switch_button(cur, "ON", "OFF", accent)
	btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		var nv: bool = not bool(GameState.settings.get(key, false))
		GameState.settings[key] = nv
		ThemeFactory.update_switch_button(btn, nv, "ON", "OFF", accent)
		GameState.apply_settings()
		GameState.save_profile()
		if _active_tab == "graphics":
			_select_tab.call_deferred("graphics")
	)
	h.add_child(btn)


## A caution line tucked under the row above it (the last row added to the body).
func _add_row_warning(text_s: String) -> void:
	var last: Control = _body_box.get_child(_body_box.get_child_count() - 1) as Control
	var lv: VBoxContainer = last.get_child(0).get_child(0) as VBoxContainer
	var wl := Label.new()
	wl.text = "⚠  " + text_s
	wl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	wl.add_theme_font_size_override("font_size", 12)
	wl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	lv.add_child(wl)


func _add_slider_row(title_s: String, desc_s: String, key: String, min_v: float, max_v: float, step_v: float) -> void:
	var h: HBoxContainer = _make_row_shell(title_s, desc_s)
	var ctrl_h := HBoxContainer.new()
	ctrl_h.custom_minimum_size = Vector2(220, 0)
	ctrl_h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ctrl_h.add_theme_constant_override("separation", 10)
	var sl := HSlider.new()
	sl.min_value = min_v
	sl.max_value = max_v
	sl.step = step_v
	sl.value = float(GameState.settings.get(key, 0.8))
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var vl := Label.new()
	vl.text = "%d%%" % int(round(sl.value * 100.0))
	vl.custom_minimum_size = Vector2(46, 0)
	vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vl.add_theme_font_override("font", ThemeFactory.font_mono())
	vl.add_theme_font_size_override("font_size", 12)
	vl.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	sl.value_changed.connect(func(v: float):
		GameState.settings[key] = v
		vl.text = "%d%%" % int(round(v * 100.0))
		GameState.apply_settings()
		GameState.save_profile()
	)
	ctrl_h.add_child(sl)
	ctrl_h.add_child(vl)
	h.add_child(ctrl_h)


func _add_segmented_row(title_s: String, desc_s: String, key: String, choices: Array, on_pick: Callable) -> void:
	var h: HBoxContainer = _make_row_shell(title_s, desc_s)
	var seg_h := HBoxContainer.new()
	seg_h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	seg_h.add_theme_constant_override("separation", 4)
	var btns: Dictionary = {}
	var cur: String = str(GameState.settings.get(key, choices[0][0]))
	for ch in choices:
		var val: String = str(ch[0])
		var lbl: String = str(ch[1])
		var b := Button.new()
		b.text = lbl
		b.custom_minimum_size = Vector2(0, 30)
		btns[val] = b
		ThemeFactory.style_choice(b, val == cur, ThemeFactory.COL_BONE, 11)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			for bk in btns.keys():
				ThemeFactory.style_choice(btns[bk], bk == val, ThemeFactory.COL_BONE, 11)
			on_pick.call(val)
		)
		seg_h.add_child(b)
	for bk in btns.keys():   # again now the row is complete, so its ends round off
		ThemeFactory.style_choice(btns[bk], bk == cur, ThemeFactory.COL_BONE, 11)
	h.add_child(seg_h)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
