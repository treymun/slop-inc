extends Control

## Campaign Setup screen: Archetype selection with Blender art, Difficulty profiles,
## Unlockable Starting Modifiers, and Strain Naming before entering Origin Selection.

var sim_data: SimData
var selected_archetype: String = "bacteria"
var selected_difficulty: String = "standard"
var selected_modifiers: Dictionary = {"catalyst": "", "vector": "", "adaptation": ""}

var _arch_cards: Dictionary = {}
var _diff_buttons: Dictionary = {}
var _diff_desc: Label
var _mod_buttons: Dictionary = {}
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
	var bg := ColorRect.new()
	bg.color = ThemeFactory.COL_BG_DEEP
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.add_theme_constant_override("margin_left", 38)
	m.add_theme_constant_override("margin_right", 38)
	m.add_theme_constant_override("margin_top", 26)
	m.add_theme_constant_override("margin_bottom", 26)
	add_child(m)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 16)
	m.add_child(root)

	# Header
	var hdr := HBoxContainer.new()
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var t := Label.new()
	t.text = "CAMPAIGN CONFIGURATION"
	t.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t.add_theme_font_size_override("font_size", 32)
	tv.add_child(t)
	var sub := Label.new()
	sub.text = "Select your outbreak archetype, protocol difficulty, optional modifiers, and strain designation."
	sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(sub)
	hdr.add_child(tv)

	var btn_back := Button.new()
	btn_back.text = "← MAIN MENU"
	btn_back.custom_minimum_size = Vector2(150, 40)
	ThemeFactory.style_ghost_button(btn_back, 14)
	btn_back.pressed.connect(func():
		AudioManager.play_sfx("ui_close")
		get_tree().change_scene_to_file("res://src/scenes/MainMenu.tscn")
	)
	hdr.add_child(btn_back)
	root.add_child(hdr)

	# 1. ARCHETYPE CARDS ROW
	var arch_row := HBoxContainer.new()
	arch_row.add_theme_constant_override("separation", 16)
	root.add_child(arch_row)

	for arch in sim_data.archetypes:
		var aid: String = str(arch["id"])
		var acc := Color(str(arch["accent_color"]))
		var card := PanelContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var cv := VBoxContainer.new()
		cv.add_theme_constant_override("separation", 8)
		card.add_child(cv)

		var top_h := HBoxContainer.new()
		top_h.add_theme_constant_override("separation", 12)
		var art_path: String = str(arch["specimen_art"])
		if ResourceLoader.exists(art_path):
			var tr := TextureRect.new()
			tr.texture = load(art_path)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.custom_minimum_size = Vector2(92, 92)
			top_h.add_child(tr)

		var nt := VBoxContainer.new()
		nt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nm := Label.new()
		nm.text = str(arch["name"]).to_upper()
		nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nm.add_theme_font_size_override("font_size", 24)
		nm.add_theme_color_override("font_color", acc)
		nt.add_child(nm)
		var cn := Label.new()
		cn.text = str(arch["codename"]) + "  •  " + str(arch["mechanic_title"])
		cn.add_theme_font_override("font", ThemeFactory.font_mono())
		cn.add_theme_font_size_override("font_size", 11)
		nt.add_child(cn)
		var desc := Label.new()
		desc.text = str(arch["description"])
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.add_theme_font_size_override("font_size", 12)
		desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		nt.add_child(desc)
		top_h.add_child(nt)
		cv.add_child(top_h)

		var mech := Label.new()
		mech.text = "ACTIVE ABILITY: %s — %s" % [str(arch["active_ability_name"]), str(arch["active_ability_desc"])]
		mech.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		mech.add_theme_font_size_override("font_size", 12)
		mech.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
		cv.add_child(mech)

		var sel_btn := Button.new()
		sel_btn.text = "SELECT " + str(arch["name"]).to_upper()
		sel_btn.custom_minimum_size = Vector2(0, 36)
		sel_btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_archetype(aid)
		)
		cv.add_child(sel_btn)

		_arch_cards[aid] = {"card": card, "btn": sel_btn, "acc": acc}
		arch_row.add_child(card)

	# 2. MIDDLE ROW: DIFFICULTY + STRAIN NAME (LEFT) | STARTING MODIFIERS (RIGHT)
	var mid_h := HBoxContainer.new()
	mid_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_h.add_theme_constant_override("separation", 16)
	root.add_child(mid_h)

	# Left: Difficulty & Designation
	var left_p := PanelContainer.new()
	left_p.custom_minimum_size = Vector2(500, 0)
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 12)
	left_p.add_child(lv)
	mid_h.add_child(left_p)

	var dh := Label.new()
	dh.text = "PROTOCOL DIFFICULTY"
	dh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	dh.add_theme_font_size_override("font_size", 18)
	lv.add_child(dh)

	var diff_row := HBoxContainer.new()
	diff_row.add_theme_constant_override("separation", 8)
	for did in ["casual", "standard", "tactical", "apex"]:
		var dinfo: Dictionary = sim_data.get_difficulty(did)
		var b := Button.new()
		b.text = str(dinfo.get("name", did)).to_upper()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 38)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_difficulty(did)
		)
		_diff_buttons[did] = b
		diff_row.add_child(b)
	lv.add_child(diff_row)

	_diff_desc = Label.new()
	_diff_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_diff_desc.add_theme_font_size_override("font_size", 13)
	_diff_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lv.add_child(_diff_desc)

	var nh := Label.new()
	nh.text = "STRAIN DESIGNATION & SEED"
	nh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	nh.add_theme_font_size_override("font_size", 18)
	lv.add_child(nh)

	var name_h := HBoxContainer.new()
	name_h.add_theme_constant_override("separation", 8)
	_name_edit = LineEdit.new()
	_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	_name_edit.placeholder_text = "Enter fictional strain name..."
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_h.add_child(_name_edit)

	var rnd_btn := Button.new()
	rnd_btn.text = "RANDOMIZE"
	ThemeFactory.style_ghost_button(rnd_btn, 13)
	rnd_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	)
	name_h.add_child(rnd_btn)
	lv.add_child(name_h)

	var seed_h := HBoxContainer.new()
	var slbl := Label.new()
	slbl.text = "Deterministic Seed:"
	slbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	seed_h.add_child(slbl)
	_seed_edit = LineEdit.new()
	_seed_edit.text = str(randi_range(100000, 999999))
	_seed_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	seed_h.add_child(_seed_edit)
	lv.add_child(seed_h)

	# Right: Optional Starting Modifiers (3 slots)
	var right_p := PanelContainer.new()
	right_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 10)
	right_p.add_child(rv)
	mid_h.add_child(right_p)

	var mh := Label.new()
	mh.text = "OPTIONAL STARTING MODIFIERS (UP TO 1 PER SLOT)"
	mh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	mh.add_theme_font_size_override("font_size", 18)
	rv.add_child(mh)

	var mod_scroll := ScrollContainer.new()
	mod_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var mod_v := VBoxContainer.new()
	mod_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mod_v.add_theme_constant_override("separation", 10)
	mod_scroll.add_child(mod_v)
	rv.add_child(mod_scroll)

	for slot in ["catalyst", "vector", "adaptation"]:
		var sh := Label.new()
		sh.text = slot.to_upper() + " SLOT"
		sh.add_theme_font_override("font", ThemeFactory.font_mono())
		sh.add_theme_font_size_override("font_size", 11)
		sh.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
		mod_v.add_child(sh)

		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 8)
		row.add_theme_constant_override("v_separation", 6)
		for mod in sim_data.modifiers_by_slot[slot]:
			var mid: String = str(mod["id"])
			var unlocked: bool = GameState.is_modifier_unlocked(mid)
			var btn := Button.new()
			btn.text = str(mod["name"]) if unlocked else ("🔒 " + str(mod["name"]))
			btn.tooltip_text = str(mod["desc"]) if unlocked else ("LOCKED — " + str(mod["unlock_label"]))
			btn.disabled = not unlocked
			ThemeFactory.style_ghost_button(btn, 13)
			btn.pressed.connect(func():
				AudioManager.play_sfx("ui_click")
				_toggle_modifier(slot, mid)
			)
			_mod_buttons[mid] = {"btn": btn, "slot": slot}
			row.add_child(btn)
		mod_v.add_child(row)

	# 3. BOTTOM CTA BAR
	var bot_h := HBoxContainer.new()
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bot_h.add_child(sp)

	var btn_launch := Button.new()
	btn_launch.text = "CHOOSE STARTING COUNTRY  →"
	btn_launch.custom_minimum_size = Vector2(360, 48)
	ThemeFactory.style_accent_button(btn_launch, ThemeFactory.COL_CRIMSON, 18)
	btn_launch.pressed.connect(_on_proceed_pressed)
	bot_h.add_child(btn_launch)
	root.add_child(bot_h)


func _select_archetype(aid: String) -> void:
	selected_archetype = aid
	for k in _arch_cards.keys():
		var info: Dictionary = _arch_cards[k]
		var card: PanelContainer = info["card"]
		var btn: Button = info["btn"]
		var acc: Color = info["acc"]
		if k == aid:
			var sb := ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 14)
			sb.border_width_top = 4
			sb.border_color = acc
			card.add_theme_stylebox_override("panel", sb)
			ThemeFactory.style_accent_button(btn, acc, 15)
			btn.text = "✓ SELECTED"
		else:
			card.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL, ThemeFactory.COL_BORDER, 2, 1, 16, 14))
			ThemeFactory.style_ghost_button(btn, 14)
			btn.text = "SELECT " + str(sim_data.archetype_by_id[k]["name"]).to_upper()


func _select_difficulty(did: String) -> void:
	selected_difficulty = did
	for k in _diff_buttons.keys():
		var b: Button = _diff_buttons[k]
		if k == did:
			ThemeFactory.style_accent_button(b, ThemeFactory.COL_CYAN, 14)
		else:
			ThemeFactory.style_ghost_button(b, 13)
	var dinfo: Dictionary = sim_data.get_difficulty(did)
	_diff_desc.text = "%s — %s" % [str(dinfo.get("subtitle", "")), str(dinfo.get("description", ""))]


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
			ThemeFactory.style_accent_button(btn, ThemeFactory.COL_EMERALD, 13)
		else:
			ThemeFactory.style_ghost_button(btn, 13)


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
