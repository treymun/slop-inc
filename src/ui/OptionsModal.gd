class_name OptionsModal
extends Control

## Full-featured tabbed PC Settings & Controls modal shared by Main Menu and Pause Menu.
## Zero raw Godot CheckButtons — uses machined ON/OFF switches, segmented selectors, and custom sliders.

signal closed

var _active_tab: String = "display"
var _tab_btns: Dictionary = {}
var _body_box: VBoxContainer
var _tab_title: Label


func _ready() -> void:
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	visible = false


func open(initial_tab: String = "display") -> void:
	visible = true
	AudioManager.play_sfx("ui_open")
	_select_tab(initial_tab)


func close() -> void:
	visible = false
	AudioManager.play_sfx("ui_close")
	closed.emit()


func _build_ui() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.015, 0.018, 0.024, 0.80)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(ctr)

	var win := PanelContainer.new()
	win.custom_minimum_size = Vector2(840, 560)
	win.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	ctr.add_child(win)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 0)
	win.add_child(root_v)

	# Top Title Strip
	var top_p := PanelContainer.new()
	top_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.068, 0.076, 0.092, 1.0), ThemeFactory.COL_HAIRLINE, 0, 0, 22, 14))
	var top_h := HBoxContainer.new()
	var title := Label.new()
	title.text = "OPTIONS"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 24)
	top_h.add_child(title)

	var sub := Label.new()
	sub.text = "CHANGES APPLY IMMEDIATELY"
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
	side_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.064, 0.072, 0.086, 1.0), Color(0, 0, 0, 0), 0, 0, 12, 16))
	var side_v := VBoxContainer.new()
	side_v.add_theme_constant_override("separation", 6)
	for t_info in [
		["display", "DISPLAY & VIDEO"],
		["audio", "AUDIO MIXER"],
		["gameplay", "GAMEPLAY & HUD"],
		["controls", "KEYBINDS"],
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
	_tab_title.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	rv.add_child(_tab_title)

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
	foot_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.068, 0.076, 0.092, 1.0), Color(0, 0, 0, 0), 0, 0, 20, 12))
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
			ThemeFactory.style_nav_item(b, ThemeFactory.COL_CYAN, 14)
			var act_sb := StyleBoxFlat.new()
			act_sb.bg_color = Color(0.14, 0.17, 0.21, 0.96)
			act_sb.border_color = ThemeFactory.COL_CYAN
			act_sb.border_width_left = 4
			act_sb.content_margin_left = 16
			act_sb.content_margin_right = 12
			b.add_theme_stylebox_override("normal", act_sb)
			b.add_theme_color_override("font_color", Color.WHITE)
		else:
			ThemeFactory.style_nav_item(b, ThemeFactory.COL_CYAN, 14)

	for ch in _body_box.get_children():
		ch.queue_free()

	match tid:
		"display": _populate_display()
		"audio": _populate_audio()
		"gameplay": _populate_gameplay()
		"controls": _populate_controls()


func _populate_display() -> void:
	_tab_title.text = "DISPLAY & ACCESSIBILITY"
	_add_segmented_row(
		"Window Mode",
		"Switch between windowed desktop, borderless full-screen, or exclusive full-screen.",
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
		"Applied in Windowed mode; UI scales smoothly from 720p to 4K.",
		"resolution",
		[["1280x720", "720P"], ["1600x900", "900P"], ["1920x1080", "1080P"], ["2560x1440", "1440P"]],
		func(val: String):
			GameState.apply_window_resolution(val)
			GameState.save_profile()
	)
	_add_switch_row("Vertical Sync (VSync)", "Prevents screen tearing during smooth map panning and zooming.", "vsync", ThemeFactory.COL_CYAN)
	_add_switch_row("High-Contrast Colorblind Palette", "Shifts infection hues toward vivid orange-crimson for deuteranopia/protanopia clarity.", "high_contrast", ThemeFactory.COL_AMBER)
	_add_switch_row("Reduced Motion", "Disables ambient ocean drift, bubble bobbing, and camera inertia transitions.", "reduced_motion", ThemeFactory.COL_CYAN)


func _populate_audio() -> void:
	_tab_title.text = "AUDIO MIXER"
	_add_slider_row("Master Volume", "Overall output gain for music and interface bio-telemetry SFX.", "master_volume", 0.0, 1.0, 0.05)
	_add_slider_row("Ambient Soundtrack", "Dark-field atmospheric score intensity during menu and campaign play.", "music_volume", 0.0, 1.0, 0.05)
	_add_slider_row("Sound Effects", "Bubble pops, evolution unlocks, mutation alerts, and Cure warnings.", "sfx_volume", 0.0, 1.0, 0.05)
	_add_switch_row("Mute When Unfocused", "Silences audio automatically whenever the Clade Zero window loses focus.", "mute_unfocused", ThemeFactory.COL_CYAN)

	var test_h := HBoxContainer.new()
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	test_h.add_child(sp)
	var b_test := Button.new()
	b_test.text = "TEST BIO-TELEMETRY SFX"
	b_test.custom_minimum_size = Vector2(210, 34)
	ThemeFactory.style_ghost_button(b_test, 12)
	b_test.pressed.connect(func(): AudioManager.play_sfx("evolve_purchase"))
	test_h.add_child(b_test)
	_body_box.add_child(test_h)


func _populate_gameplay() -> void:
	_tab_title.text = "GAMEPLAY & MAP TELEMETRY"
	_add_switch_row("Auto-Pause on Global Alerts", "Automatically pauses simulation time when the pathogen is discovered.", "auto_pause_alerts", ThemeFactory.COL_AMBER)
	_add_switch_row("Auto-Pause on Mutations", "Pauses time immediately whenever a spontaneous mutation activates.", "auto_pause_mutations", ThemeFactory.COL_VIOLET)
	_add_switch_row("Hover Country Telemetry", "Shows instant Infected, Dead, and Healthy counts while hovering nations.", "show_hover_tooltip", ThemeFactory.COL_CYAN)
	_add_switch_row("Port Lockdown Badges", "Displays crisp red lockdown indicators when major airports or seaports shut.", "show_port_badges", ThemeFactory.COL_CRIMSON)
	_add_slider_row("Keyboard Pan Speed", "Camera speed when navigating the world map with arrow keys.", "camera_pan_speed", 0.5, 1.8, 0.1)


func _populate_controls() -> void:
	_tab_title.text = "KEYBOARD & MOUSE CONTROLS"
	var binds := [
		["Q  /  E", "Open or close the Disease & Evolution screen"],
		["W", "Open Global Surveillance & Country Matrix"],
		["SPACE", "Pause or resume simulation time"],
		["1  /  2  /  3  /  4", "Set simulation speed (1×, 2.5×, 5×, 10×)"],
		["SCROLL WHEEL", "Cursor-anchored map zoom (1× to 6.5×)"],
		["DRAG  /  ARROWS", "Pan across the 182-country world map"],
		["R", "Reset map camera to global view"],
		["CLICK BUBBLE", "Collect Mutagen points or disrupt Cure labs"],
		["ESC", "Close active overlay or open Pause menu"],
	]
	for b in binds:
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(14, 8))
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
	panel.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(14, 10))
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
	)
	h.add_child(btn)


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
	vl.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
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
		if val == cur:
			ThemeFactory.style_accent_button(b, ThemeFactory.COL_CYAN, 12)
		else:
			ThemeFactory.style_ghost_button(b, 11)
		btns[val] = b
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			for bk in btns.keys():
				if bk == val: ThemeFactory.style_accent_button(btns[bk], ThemeFactory.COL_CYAN, 12)
				else: ThemeFactory.style_ghost_button(btns[bk], 11)
			on_pick.call(val)
		)
		seg_h.add_child(b)
	h.add_child(seg_h)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
