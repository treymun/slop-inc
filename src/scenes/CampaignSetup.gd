extends Control

## Handcrafted Campaign Configuration screen for Clade Zero.
## Features machined dark-field backdrop, framed 3D specimen viewports with instant visual trait bars,
## threat-graded Difficulty selector, emoji-free Genetic Modifiers with live preview bar, and Strain Designation.

var sim_data: SimData
var selected_archetype: String = "bacteria"
var selected_difficulty: String = "standard"
var selected_modifiers: Dictionary = {"catalyst": "", "vector": "", "adaptation": ""}

var _arch_cards: Dictionary = {}
var _diff_buttons: Dictionary = {}
var _diff_desc: Label
var _diff_stats: Label
var _mod_buttons: Dictionary = {}
var _mod_preview_title: Label
var _mod_preview_desc: Label
var _name_edit: LineEdit
var _seed_edit: LineEdit

const RANDOM_NAMES: Array[String] = [
	"Helix-7", "Strata-Nine", "Noctis Clade", "Aether-04", "Vespera", "Cinder Vector",
	"Chitin Prime", "Solstice-X", "Pale Horizon", "Marrow Drift", "Kestrel Strain", "Echo-12"
]


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_ui()
	_select_archetype("bacteria")
	_select_difficulty("standard")


func _build_ui() -> void:
	add_child(ThemeFactory.make_backdrop(Color(0.45, 0.06, 0.09, 0.12)))

	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 40)
	m.add_theme_constant_override("margin_right", 40)
	m.add_theme_constant_override("margin_top", 26)
	m.add_theme_constant_override("margin_bottom", 26)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 16)
	m.add_child(root)

	# --- HEADER ---
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 2)
	var t := Label.new()
	t.text = "NEW CAMPAIGN"
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 32)
	tv.add_child(t)
	var sub := Label.new()
	sub.text = "Select pathogen archetype, difficulty protocol, optional genetic modifiers, and strain designation."
	sub.add_theme_font_size_override("font_size", 13)
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(sub)
	hdr.add_child(tv)

	var btn_back := Button.new()
	btn_back.text = "← MAIN MENU"
	btn_back.custom_minimum_size = Vector2(144, 38)
	btn_back.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_ghost_button(btn_back, 13)
	btn_back.pressed.connect(func():
		AudioManager.play_sfx("ui_close")
		get_tree().change_scene_to_file("res://src/scenes/MainMenu.tscn")
	)
	hdr.add_child(btn_back)
	root.add_child(hdr)

	# --- 1. ARCHETYPE CARDS ROW ---
	var arch_row := HBoxContainer.new()
	arch_row.add_theme_constant_override("separation", 16)
	root.add_child(arch_row)

	var ratings := {
		"bacteria": [["SPREAD", 0.68], ["MUTATION", 0.32], ["RESILIENCE", 0.78]],
		"virus":    [["SPREAD", 0.85], ["MUTATION", 0.96], ["RESILIENCE", 0.48]],
		"fungus":   [["SPREAD", 0.36], ["MUTATION", 0.45], ["RESILIENCE", 0.92]],
	}

	for arch in sim_data.archetypes:
		var aid: String = str(arch["id"])
		var acc := Color(str(arch["accent_color"]))
		var card := PanelContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL

		var outer_v := VBoxContainer.new()
		outer_v.add_theme_constant_override("separation", 0)
		card.add_child(outer_v)

		# Top machined accent stripe (lights up cleanly on selected archetype!)
		var top_bar := ColorRect.new()
		top_bar.custom_minimum_size = Vector2(0, 3)
		top_bar.color = Color(0.20, 0.23, 0.27, 0.60)
		outer_v.add_child(top_bar)

		var cm := MarginContainer.new()
		cm.add_theme_constant_override("margin_left", 16)
		cm.add_theme_constant_override("margin_right", 16)
		cm.add_theme_constant_override("margin_top", 14)
		cm.add_theme_constant_override("margin_bottom", 14)
		outer_v.add_child(cm)

		var cv := VBoxContainer.new()
		cv.add_theme_constant_override("separation", 10)
		cm.add_child(cv)

		# Top: Framed 3D Specimen Viewport + Name/Bars
		var top_h := HBoxContainer.new()
		top_h.add_theme_constant_override("separation", 14)
		var art_frame := PanelContainer.new()
		art_frame.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(4, 4))
		var art_path: String = str(arch["specimen_art"])
		if ResourceLoader.exists(art_path):
			var tr := TextureRect.new()
			tr.texture = load(art_path)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.custom_minimum_size = Vector2(98, 98)
			art_frame.add_child(tr)
		top_h.add_child(art_frame)

		var nt := VBoxContainer.new()
		nt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nt.add_theme_constant_override("separation", 4)
		var nm := Label.new()
		nm.text = str(arch["name"]).to_upper()
		nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nm.add_theme_font_size_override("font_size", 24)
		nm.add_theme_color_override("font_color", acc)
		nt.add_child(nm)

		var cn := Label.new()
		cn.text = str(arch["mechanic_title"]).to_upper()
		cn.add_theme_font_override("font", ThemeFactory.font_mono())
		cn.add_theme_font_size_override("font_size", 10)
		cn.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		nt.add_child(cn)

		# 3 Visual Mini Stat Bars for instant archetype differentiation
		var r_list: Array = ratings.get(aid, [])
		for r_item in r_list:
			var rh := HBoxContainer.new()
			rh.add_theme_constant_override("separation", 8)
			var rl := Label.new()
			rl.text = str(r_item[0])
			rl.custom_minimum_size = Vector2(72, 0)
			rl.add_theme_font_override("font", ThemeFactory.font_mono())
			rl.add_theme_font_size_override("font_size", 10)
			rl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			rh.add_child(rl)
			var mb := _MiniTraitBar.new()
			mb.val = float(r_item[1])
			mb.bar_col = acc
			mb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			mb.custom_minimum_size = Vector2(0, 8)
			mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			rh.add_child(mb)
			nt.add_child(rh)

		top_h.add_child(nt)
		cv.add_child(top_h)

		var desc := Label.new()
		desc.text = str(arch["description"])
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.custom_minimum_size = Vector2(0, 56)
		desc.add_theme_font_size_override("font_size", 12)
		desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		cv.add_child(desc)

		# Active Ability recessed well
		var ab_well := PanelContainer.new()
		ab_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(10, 7))
		var ab_l := Label.new()
		ab_l.text = "ACTIVE: %s — %s" % [str(arch["active_ability_name"]), str(arch["active_ability_desc"])]
		ab_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ab_l.add_theme_font_size_override("font_size", 11)
		ab_l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
		ab_well.add_child(ab_l)
		cv.add_child(ab_well)

		var sel_btn := Button.new()
		sel_btn.text = "SELECT " + str(arch["name"]).to_upper()
		sel_btn.custom_minimum_size = Vector2(0, 36)
		sel_btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_archetype(aid)
		)
		cv.add_child(sel_btn)

		_arch_cards[aid] = {"card": card, "top_bar": top_bar, "btn": sel_btn, "acc": acc}
		arch_row.add_child(card)

	# --- 2. MIDDLE ROW: DIFFICULTY & STRAIN (LEFT) | GENETIC MODIFIERS (RIGHT) ---
	var mid_h := HBoxContainer.new()
	mid_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_h.add_theme_constant_override("separation", 16)
	root.add_child(mid_h)

	# Left: Difficulty & Designation
	var left_p := PanelContainer.new()
	left_p.custom_minimum_size = Vector2(510, 0)
	left_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 18, 16))
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 12)
	left_p.add_child(lv)
	mid_h.add_child(left_p)

	lv.add_child(ThemeFactory.make_section_header("DIFFICULTY PROTOCOL", ThemeFactory.COL_CRIMSON))

	var diff_row := HBoxContainer.new()
	diff_row.add_theme_constant_override("separation", 6)
	var diff_cols := {
		"casual": ThemeFactory.COL_EMERALD,
		"standard": ThemeFactory.COL_CYAN,
		"tactical": ThemeFactory.COL_AMBER,
		"apex": ThemeFactory.COL_CRIMSON,
	}
	for did in ["casual", "standard", "tactical", "apex"]:
		var dinfo: Dictionary = sim_data.get_difficulty(did)
		var b := Button.new()
		b.text = str(dinfo.get("name", did)).to_upper()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 36)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_difficulty(did)
		)
		_diff_buttons[did] = {"btn": b, "col": diff_cols[did]}
		diff_row.add_child(b)
	lv.add_child(diff_row)

	var diff_well := PanelContainer.new()
	diff_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(12, 10))
	var dwv := VBoxContainer.new()
	dwv.add_theme_constant_override("separation", 6)
	_diff_desc = Label.new()
	_diff_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_diff_desc.add_theme_font_size_override("font_size", 12)
	_diff_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	dwv.add_child(_diff_desc)
	_diff_stats = Label.new()
	_diff_stats.add_theme_font_override("font", ThemeFactory.font_mono())
	_diff_stats.add_theme_font_size_override("font_size", 11)
	_diff_stats.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	dwv.add_child(_diff_stats)
	diff_well.add_child(dwv)
	lv.add_child(diff_well)

	lv.add_child(ThemeFactory.make_section_header("STRAIN DESIGNATION", ThemeFactory.COL_TEXT_MUTED))

	var name_h := HBoxContainer.new()
	name_h.add_theme_constant_override("separation", 8)
	_name_edit = LineEdit.new()
	_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	_name_edit.placeholder_text = "Enter outbreak name..."
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_h.add_child(_name_edit)

	var rnd_btn := Button.new()
	rnd_btn.text = "RANDOM"
	rnd_btn.custom_minimum_size = Vector2(96, 34)
	ThemeFactory.style_ghost_button(rnd_btn, 12)
	rnd_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	)
	name_h.add_child(rnd_btn)
	lv.add_child(name_h)

	var seed_h := HBoxContainer.new()
	seed_h.add_theme_constant_override("separation", 10)
	var slbl := Label.new()
	slbl.text = "CAMPAIGN SEED"
	slbl.add_theme_font_override("font", ThemeFactory.font_mono())
	slbl.add_theme_font_size_override("font_size", 11)
	slbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	seed_h.add_child(slbl)
	_seed_edit = LineEdit.new()
	_seed_edit.text = str(randi_range(100000, 999999))
	_seed_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_seed_edit.add_theme_font_override("font", ThemeFactory.font_mono())
	seed_h.add_child(_seed_edit)
	lv.add_child(seed_h)

	# Right: Genetic Modifiers (Zero Emojis + Live Hover/Selection Effect Preview!)
	var right_p := PanelContainer.new()
	right_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 18, 16))
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 10)
	right_p.add_child(rv)
	mid_h.add_child(right_p)

	rv.add_child(ThemeFactory.make_section_header("GENETIC MODIFIERS (UP TO 1 PER SLOT)", ThemeFactory.COL_EMERALD))

	var mod_scroll := ScrollContainer.new()
	mod_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var mod_v := VBoxContainer.new()
	mod_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mod_v.add_theme_constant_override("separation", 10)
	mod_scroll.add_child(mod_v)
	rv.add_child(mod_scroll)

	var slot_cols := {"catalyst": ThemeFactory.COL_AMBER, "vector": ThemeFactory.COL_CRIMSON_HOT, "adaptation": ThemeFactory.COL_CYAN}
	for slot in ["catalyst", "vector", "adaptation"]:
		var sh := Label.new()
		sh.text = slot.to_upper() + " SLOT"
		sh.add_theme_font_override("font", ThemeFactory.font_mono())
		sh.add_theme_font_size_override("font_size", 10)
		sh.add_theme_color_override("font_color", slot_cols[slot])
		mod_v.add_child(sh)

		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 8)
		row.add_theme_constant_override("v_separation", 6)
		for mod in sim_data.modifiers_by_slot[slot]:
			var mid: String = str(mod["id"])
			var unlocked: bool = GameState.is_modifier_unlocked(mid)
			var btn := Button.new()
			btn.text = str(mod["name"]) if unlocked else (str(mod["name"]) + "  [LOCKED]")
			btn.disabled = not unlocked
			ThemeFactory.style_ghost_button(btn, 12)
			var m_ref: Dictionary = mod
			btn.mouse_entered.connect(func(): _show_modifier_preview(m_ref, unlocked))
			btn.pressed.connect(func():
				AudioManager.play_sfx("ui_click")
				_toggle_modifier(slot, mid)
				_show_modifier_preview(m_ref, unlocked)
			)
			_mod_buttons[mid] = {"btn": btn, "slot": slot, "col": slot_cols[slot]}
			row.add_child(btn)
		mod_v.add_child(row)

	# Live Modifier Inspection Footer
	var mp_well := PanelContainer.new()
	mp_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(12, 8))
	var mpv := VBoxContainer.new()
	mpv.add_theme_constant_override("separation", 2)
	_mod_preview_title = Label.new()
	_mod_preview_title.text = "HOVER OR SELECT A MODIFIER"
	_mod_preview_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_mod_preview_title.add_theme_font_size_override("font_size", 14)
	_mod_preview_title.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	mpv.add_child(_mod_preview_title)
	_mod_preview_desc = Label.new()
	_mod_preview_desc.text = "Equip up to three optional genetic modifiers to tailor Mutagen economy, transit vectors, or environmental resilience."
	_mod_preview_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_mod_preview_desc.add_theme_font_size_override("font_size", 12)
	_mod_preview_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	mpv.add_child(_mod_preview_desc)
	mp_well.add_child(mpv)
	rv.add_child(mp_well)

	# --- 3. BOTTOM CTA BAR ---
	var bot_h := HBoxContainer.new()
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bot_h.add_child(sp)

	var btn_launch := Button.new()
	btn_launch.text = "SELECT STARTING COUNTRY  →"
	btn_launch.custom_minimum_size = Vector2(340, 48)
	ThemeFactory.style_accent_button(btn_launch, ThemeFactory.COL_CRIMSON, 18)
	btn_launch.pressed.connect(_on_proceed_pressed)
	bot_h.add_child(btn_launch)
	root.add_child(bot_h)


func _show_modifier_preview(mod: Dictionary, unlocked: bool) -> void:
	_mod_preview_title.text = "%s  •  %s SLOT" % [str(mod["name"]).to_upper(), str(mod["slot"]).to_upper()]
	_mod_preview_title.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if unlocked else ThemeFactory.COL_AMBER)
	_mod_preview_desc.text = str(mod["desc"]) if unlocked else ("Locked — " + str(mod["unlock_label"]))


func _select_archetype(aid: String) -> void:
	selected_archetype = aid
	for k in _arch_cards.keys():
		var info: Dictionary = _arch_cards[k]
		var card: PanelContainer = info["card"]
		var top_bar: ColorRect = info["top_bar"]
		var btn: Button = info["btn"]
		var acc: Color = info["acc"]
		if k == aid:
			card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
			top_bar.color = acc
			ThemeFactory.style_accent_button(btn, acc, 14)
			btn.text = "ACTIVE ARCHETYPE"
		else:
			card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER, 2, 1, 0, 0))
			top_bar.color = Color(0.18, 0.21, 0.25, 0.55)
			ThemeFactory.style_ghost_button(btn, 13)
			btn.text = "SELECT " + str(sim_data.archetype_by_id[k]["name"]).to_upper()


func _select_difficulty(did: String) -> void:
	selected_difficulty = did
	for k in _diff_buttons.keys():
		var info: Dictionary = _diff_buttons[k]
		var b: Button = info["btn"]
		if k == did:
			ThemeFactory.style_accent_button(b, info["col"], 13)
		else:
			ThemeFactory.style_ghost_button(b, 12)
	var dinfo: Dictionary = sim_data.get_difficulty(did)
	_diff_desc.text = "%s — %s" % [str(dinfo.get("subtitle", "")), str(dinfo.get("description", ""))]
	_diff_stats.text = "Cure Speed %.0f%%   •   Starting Bonus +%d MP   •   Score %.2f×" % [
		float(dinfo.get("research_rate_mult", 1.0)) * 100.0,
		int(dinfo.get("starting_mp_bonus", 0)),
		float(dinfo.get("score_mult", 1.0)),
	]


func _toggle_modifier(slot: String, mid: String) -> void:
	if selected_modifiers[slot] == mid:
		selected_modifiers[slot] = ""
	else:
		selected_modifiers[slot] = mid
	for k in _mod_buttons.keys():
		var info: Dictionary = _mod_buttons[k]
		var btn: Button = info["btn"]
		if btn.disabled:
			continue
		if selected_modifiers[info["slot"]] == k:
			ThemeFactory.style_accent_button(btn, info["col"], 12)
		else:
			ThemeFactory.style_ghost_button(btn, 12)


func _on_proceed_pressed() -> void:
	AudioManager.play_sfx("ui_open")
	var mods: Array[String] = []
	for s in ["catalyst", "vector", "adaptation"]:
		if selected_modifiers[s] != "":
			mods.append(selected_modifiers[s])
	var seed_val: int = int(_seed_edit.text) if _seed_edit.text.is_valid_int() else randi_range(10000, 9999999)
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {
		"strain_name": _name_edit.text.strip_edges(),
		"archetype_id": selected_archetype,
		"difficulty_id": selected_difficulty,
		"modifier_ids": mods,
		"seed": seed_val,
		"is_tutorial": false,
		"skip_origin_picker": false,
	}
	get_tree().change_scene_to_file("res://src/scenes/GameSession.tscn")


class _MiniTraitBar extends Control:
	var val: float = 0.5
	var bar_col: Color = ThemeFactory.COL_AMBER

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.06, 0.075, 1.0), true)
		var w: float = size.x * clampf(val, 0.0, 1.0)
		draw_rect(Rect2(0, 0, w, size.y), bar_col, true)
		# Crisp tactical tick notches at 25%, 50%, 75%
		for i in range(1, 4):
			var tx: float = size.x * float(i) * 0.25
			draw_line(Vector2(tx, 0), Vector2(tx, size.y), Color(0.04, 0.05, 0.06, 0.75), 1.0)
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.22, 0.25, 0.30, 0.70), false, 1.0)
