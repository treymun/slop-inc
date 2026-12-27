extends Control

## Handcrafted Campaign Configuration screen for Slop Inc.
## Features machined dark-field backdrop, framed 3D specimen viewports with instant visual trait bars,
## threat-graded Difficulty selector, emoji-free Genetic Modifiers with live preview bar, and Strain Designation.

var sim_data: SimData
var selected_archetype: String = "bacteria"
var selected_difficulty: String = "standard"
var selected_era: String = "modern"
var selected_modifiers: Dictionary = {"catalyst": "", "vector": "", "adaptation": ""}

var _arch_cards: Dictionary = {}
var _era_tiles: Dictionary = {}
var _backdrop: ColorRect = null
var _diff_buttons: Dictionary = {}
var _diff_desc: Label
var _diff_stats: Label
var _mod_buttons: Dictionary = {}
var _mod_preview_title: Label
var _mod_preview_desc: Label
var _name_edit: LineEdit
var _seed_edit: LineEdit
var _feat_stage: _SpecimenStage
var _feat_name: Label
var _feat_mech: Label
var _feat_desc: Label
var _feat_bars: Array = []
var _feat_ab_rule: ColorRect
var _feat_ab_title: Label
var _feat_ab_desc: Label
var _feat_ab_meta: Label
var _feat_how_rule: ColorRect
var _feat_how_title: Label
var _feat_how_desc: Label
var _feat_how_meta: Label
var _feat_strip: _StrengthStrip
# Layout pieces that narrow on small windows / large Interface Size (see _fit_layout)
var _lay: Dictionary = {}

const RANDOM_NAMES: Array[String] = [
	"Helix-7", "Strata-Nine", "Noctis Clade", "Aether-04", "Vespera", "Cinder Vector",
	"Chitin Prime", "Solstice-X", "Pale Horizon", "Marrow Drift", "Kestrel Strain", "Echo-12"
]


func _ready() -> void:
	sim_data = SimData.get_shared()
	AudioManager.play_music("menu_ambient")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var last_era: String = str(GameState.career.get("last_era", sim_data.default_era_id()))
	if not (sim_data.balance.get("eras", {}) as Dictionary).has(last_era):
		last_era = sim_data.default_era_id()
	selected_era = last_era
	var cfg: Dictionary = GameState.pending_campaign_config
	var returning: bool = cfg.erase("return_from_map")
	if returning:
		selected_era = str(cfg.get("era",last_era))
		selected_archetype = str(cfg.get("archetype_id",selected_archetype))
		selected_difficulty = str(cfg.get("difficulty_id",selected_difficulty))
		for slot in selected_modifiers:
			for item in sim_data.modifiers_by_slot[slot]:
				if item.id in cfg.get("modifier_ids",[]): selected_modifiers[slot] = item.id
	_rebuild(false)
	if returning:
		_name_edit.text = str(cfg.get("strain_name",_name_edit.text))
		_seed_edit.text = str(cfg.get("seed",_seed_edit.text))
	get_viewport().size_changed.connect(_fit_layout)


## Build the screen in the selected era's skin. Picking another era rebuilds it in that era's look
## (fonts, colours, shapes), keeping every choice made so far.
func _rebuild(animate: bool) -> void:
	var keep_name: String = _name_edit.text if _name_edit != null else ""
	var keep_seed: String = _seed_edit.text if _seed_edit != null else ""
	sim_data.apply_era(selected_era)
	AudioManager.set_gramophone(str(sim_data.era.get("music", "")) == "gramophone")
	for ch in get_children():
		remove_child(ch)
		ch.queue_free()
	_arch_cards.clear()
	_era_tiles.clear()
	_diff_buttons.clear()
	_mod_buttons.clear()
	_diff_desc = null
	theme = ThemeFactory.get_theme()
	_build_ui()
	if keep_name != "":
		_name_edit.text = keep_name
	if keep_seed != "":
		_seed_edit.text = keep_seed
	_select_archetype(selected_archetype)
	_select_era(selected_era)
	_select_difficulty(selected_difficulty)
	var mods: Dictionary = selected_modifiers.duplicate()
	selected_modifiers = {"catalyst": "", "vector": "", "adaptation": ""}
	for slot in mods.keys():
		if str(mods[slot]) != "":
			_toggle_modifier(slot, str(mods[slot]))
	if animate and not bool(GameState.settings.get("reduced_motion", false)):
		modulate = Color(1, 1, 1, 0.0)
		create_tween().tween_property(self, "modulate", Color.WHITE, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _build_ui() -> void:
	_backdrop = ThemeFactory.make_backdrop(Color(0.45, 0.06, 0.09, 0.12))
	add_child(_backdrop)

	# The page scrolls when it can't fit (large Interface Size); at 100% it fills the window exactly
	var page := ScrollContainer.new()
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	page.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	add_child(page)
	var m := MarginContainer.new()
	m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	m.add_theme_constant_override("margin_left", 40)
	m.add_theme_constant_override("margin_right", 40)
	m.add_theme_constant_override("margin_top", 16)
	m.add_theme_constant_override("margin_bottom", 14)
	page.add_child(m)
	_lay["margin"] = m

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 10)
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
	sub.text = "Pick an era and a pathogen, set the difficulty, and name your strain."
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
		GameState.goto_scene("res://src/scenes/MainMenu.tscn")
	)
	hdr.add_child(btn_back)
	# The way forward sits in the header so it is always on screen, whatever the window height
	var hgap := Control.new()
	hgap.custom_minimum_size = Vector2(10, 0)
	hdr.add_child(hgap)
	var btn_launch := Button.new()
	btn_launch.text = "SELECT STARTING COUNTRY  →"
	btn_launch.custom_minimum_size = Vector2(330, 46)
	btn_launch.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ThemeFactory.style_accent_button(btn_launch, ThemeFactory.COL_CRIMSON, 17)
	btn_launch.pressed.connect(_on_proceed_pressed)
	hdr.add_child(btn_launch)
	_lay["launch"] = btn_launch
	root.add_child(hdr)

	# --- 0. ERA STRIP: three big years on one line; the chosen one is lit and underlined in its colour ---
	var era_row := HBoxContainer.new()
	era_row.add_theme_constant_override("separation", 0)
	root.add_child(era_row)
	for eid_v in sim_data.era_order():
		var eid: String = str(eid_v)
		era_row.add_child(_build_era_tile(eid))

	# --- 1. BODY: pathogen list | the chosen pathogen, large | settings ---
	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 30)
	root.add_child(body)
	_lay["body"] = body

	# Left: the five pathogens as a list
	var list_v := VBoxContainer.new()
	list_v.custom_minimum_size = Vector2(262, 0)
	_lay["list"] = list_v
	list_v.add_theme_constant_override("separation", 4)
	body.add_child(list_v)
	list_v.add_child(ThemeFactory.make_section_header("PATHOGEN", ThemeFactory.COL_CRIMSON))
	var lgap := Control.new()
	lgap.custom_minimum_size = Vector2(0, 4)
	list_v.add_child(lgap)
	for arch in sim_data.archetypes:
		list_v.add_child(_build_arch_row(arch))

	# Middle: the chosen pathogen
	body.add_child(_build_feature())

	# Right: difficulty, name, genes
	var rv := VBoxContainer.new()
	rv.custom_minimum_size = Vector2(500, 0)
	_lay["right"] = rv
	rv.add_theme_constant_override("separation", 10)
	body.add_child(rv)

	rv.add_child(ThemeFactory.make_section_header("DIFFICULTY", ThemeFactory.COL_CRIMSON))
	var diff_row := HBoxContainer.new()
	var diff_cols := {
		"casual": Color(0.62, 0.60, 0.56),
		"standard": ThemeFactory.COL_BONE,
		"tactical": ThemeFactory.COL_AMBER,
		"apex": ThemeFactory.COL_CRIMSON,
	}
	for did in ["casual", "standard", "tactical", "apex"]:
		var dinfo: Dictionary = sim_data.get_difficulty(did)
		var b := Button.new()
		b.text = str(dinfo.get("name", did)).to_upper()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 34)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_difficulty(did)
		)
		_diff_buttons[did] = {"btn": b, "col": diff_cols[did]}
		diff_row.add_child(b)
	rv.add_child(diff_row)
	_diff_desc = Label.new()
	_diff_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_diff_desc.custom_minimum_size = Vector2(0, 34)
	_diff_desc.add_theme_font_size_override("font_size", 13)
	_diff_desc.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.86))
	rv.add_child(_diff_desc)
	_diff_stats = Label.new()
	_diff_stats.add_theme_font_override("font", ThemeFactory.font_mono())
	_diff_stats.add_theme_font_size_override("font_size", 11)
	_diff_stats.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	rv.add_child(_diff_stats)

	var gap1 := Control.new()
	gap1.custom_minimum_size = Vector2(0, 6)
	rv.add_child(gap1)
	rv.add_child(ThemeFactory.make_section_header("NAME YOUR PLAGUE", ThemeFactory.COL_TEXT_MUTED))
	var name_h := HBoxContainer.new()
	name_h.add_theme_constant_override("separation", 8)
	_name_edit = LineEdit.new()
	_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	_name_edit.placeholder_text = "Give it a name"
	_name_edit.max_length = 48
	_name_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name_edit.add_theme_font_override("font", ThemeFactory.font_display())
	_name_edit.add_theme_font_size_override("font_size", 17)
	name_h.add_child(_name_edit)
	var rnd_btn := Button.new()
	rnd_btn.text = "RANDOM"
	rnd_btn.custom_minimum_size = Vector2(90, 34)
	ThemeFactory.style_ghost_button(rnd_btn, 11)
	rnd_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		_name_edit.text = RANDOM_NAMES[randi() % RANDOM_NAMES.size()]
	)
	name_h.add_child(rnd_btn)
	var slbl := Label.new()
	slbl.text = "SEED"
	slbl.add_theme_font_override("font", ThemeFactory.font_mono())
	slbl.add_theme_font_size_override("font_size", 11)
	slbl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	slbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	name_h.add_child(slbl)
	_seed_edit = LineEdit.new()
	_seed_edit.text = str(randi_range(100000, 999999))
	_seed_edit.custom_minimum_size = Vector2(88, 0)
	_seed_edit.tooltip_text = "The same seed, settings and choices replay the same outbreak."
	_seed_edit.add_theme_font_override("font", ThemeFactory.font_mono())
	name_h.add_child(_seed_edit)
	rv.add_child(name_h)

	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 6)
	rv.add_child(gap2)
	rv.add_child(ThemeFactory.make_section_header("GENES  ·  OPTIONAL, ONE PER ROW", ThemeFactory.COL_EMERALD))
	var slot_cols := {"catalyst": ThemeFactory.COL_AMBER, "vector": ThemeFactory.COL_CRIMSON_HOT, "adaptation": ThemeFactory.COL_BONE}
	for slot in ["catalyst", "vector", "adaptation"]:
		var sh := Label.new()
		sh.text = slot.to_upper()
		sh.add_theme_font_override("font", ThemeFactory.font_mono())
		sh.add_theme_font_size_override("font_size", 10)
		sh.add_theme_color_override("font_color", Color(slot_cols[slot], 0.85))
		rv.add_child(sh)
		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 6)
		row.add_theme_constant_override("v_separation", 6)
		for mod in sim_data.modifiers_by_slot[slot]:
			var mid: String = str(mod["id"])
			var unlocked: bool = GameState.is_modifier_unlocked(mid)
			var btn := Button.new()
			btn.text = str(mod["name"]).to_upper()
			if not unlocked:
				btn.tooltip_text = "Locked. Play more campaigns to unlock this gene."
				btn.icon = _lock_icon()
				btn.expand_icon = false
			btn.disabled = not unlocked
			_style_gene_chip(btn, unlocked, false, slot_cols[slot])
			btn.custom_minimum_size = Vector2(0, 30)
			var m_ref: Dictionary = mod
			btn.mouse_entered.connect(func(): _show_modifier_preview(m_ref, unlocked))
			btn.focus_entered.connect(func(): _show_modifier_preview(m_ref, unlocked))
			btn.pressed.connect(func():
				AudioManager.play_sfx("ui_click")
				_toggle_modifier(slot, mid)
				_show_modifier_preview(m_ref, unlocked)
			)
			_mod_buttons[mid] = {"btn": btn, "slot": slot, "col": slot_cols[slot], "unlocked": unlocked}
			row.add_child(btn)
		rv.add_child(row)
	# What the gene under the pointer does
	var mp_h := HBoxContainer.new()
	mp_h.add_theme_constant_override("separation", 12)
	var mp_rule := ColorRect.new()
	mp_rule.color = Color(ThemeFactory.COL_EMERALD, 0.7)
	mp_rule.custom_minimum_size = Vector2(2, 0)
	mp_h.add_child(mp_rule)
	var mpv := VBoxContainer.new()
	mpv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mpv.add_theme_constant_override("separation", 2)
	_mod_preview_title = Label.new()
	_mod_preview_title.text = "PICK A GENE"
	_mod_preview_title.add_theme_font_override("font", ThemeFactory.font_caps())
	_mod_preview_title.add_theme_font_size_override("font_size", 12)
	_mod_preview_title.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	mpv.add_child(_mod_preview_title)
	_mod_preview_desc = Label.new()
	_mod_preview_desc.text = "Genes give your plague a head start. Hover one to see what it does. Play more campaigns to unlock the rest."
	_mod_preview_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_mod_preview_desc.add_theme_font_size_override("font_size", 12)
	_mod_preview_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	mpv.add_child(_mod_preview_desc)
	mp_h.add_child(mpv)
	var gap3 := Control.new()
	gap3.custom_minimum_size = Vector2(0, 2)
	rv.add_child(gap3)
	rv.add_child(mp_h)
	_fit_layout()


## Narrow windows (or a large Interface Size): the columns, the specimen and the big name shrink so the page
## fits across without a sideways scroll. At 1600 px wide nothing changes.
func _fit_layout() -> void:
	if _lay.is_empty() or not is_inside_tree():
		return
	var vw: float = get_viewport_rect().size.x
	var narrow: bool = vw < 1500.0
	var m = _lay.get("margin")
	if is_instance_valid(m):
		for side in ["margin_left", "margin_right"]:
			m.add_theme_constant_override(side, 24 if narrow else 40)
	if is_instance_valid(_lay.get("list")):
		(_lay["list"] as Control).custom_minimum_size.x = 210.0 if narrow else 262.0
	if is_instance_valid(_lay.get("right")):
		(_lay["right"] as Control).custom_minimum_size.x = 380.0 if narrow else 500.0
	if is_instance_valid(_lay.get("body")):
		(_lay["body"] as Control).add_theme_constant_override("separation", 18 if narrow else 30)
	if is_instance_valid(_lay.get("feat_top")):
		(_lay["feat_top"] as Control).add_theme_constant_override("separation", 14 if narrow else 26)
	if _feat_stage != null:
		_feat_stage.custom_minimum_size = Vector2(220, 220) if narrow else Vector2(302, 302)
	if _feat_name != null:
		_feat_name.add_theme_font_size_override("font_size", 40 if narrow else 52)
	for eid in _era_tiles:
		var info: Dictionary = _era_tiles[eid]
		var short_tags := {"e1919":"Steamships and telegrams","e2019":"Air travel at its peak","modern":"Fast labs, divided public"}
		var short_stats := {"e1919":"NO FLIGHTS   ·   1.8 BN","e2019":"SLOW RESPONSE   ·   7.7 BN","modern":"FAST RESEARCH   ·   8.3 BN"}
		var e: Dictionary = sim_data.get_era(eid)
		info.year.add_theme_font_size_override("font_size", 39 if narrow else 46)
		info.tagline.text = short_tags.get(eid,e.tagline) if narrow else e.tagline
		info.chips.text = short_stats.get(eid,info.full_chips) if narrow else info.full_chips
	var bl = _lay.get("launch")
	if is_instance_valid(bl):
		bl.custom_minimum_size.x = 250.0 if narrow else 330.0
		bl.text = "CHOOSE A COUNTRY  →" if narrow else "SELECT STARTING COUNTRY  →"


## The middle of the page: the chosen pathogen, large, on a glow of its own colour.
func _build_feature() -> Control:
	var fv := VBoxContainer.new()
	fv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fv.add_theme_constant_override("separation", 9)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 26)
	fv.add_child(top)
	_lay["feat_top"] = top
	_feat_stage = _SpecimenStage.new()
	_feat_stage.custom_minimum_size = Vector2(302, 302)
	top.add_child(_feat_stage)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 6)
	top.add_child(tv)
	_feat_mech = Label.new()
	_feat_mech.add_theme_font_override("font", ThemeFactory.font_caps())
	_feat_mech.add_theme_font_size_override("font_size", 12)
	tv.add_child(_feat_mech)
	_feat_name = Label.new()
	_feat_name.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_feat_name.add_theme_font_size_override("font_size", 52)
	tv.add_child(_feat_name)
	_feat_desc = Label.new()
	_feat_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_feat_desc.add_theme_font_size_override("font_size", 15)
	_feat_desc.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.82))
	tv.add_child(_feat_desc)
	var bars := GridContainer.new()
	bars.columns = 2
	bars.add_theme_constant_override("h_separation", 14)
	bars.add_theme_constant_override("v_separation", 8)
	var bgap := Control.new()
	bgap.custom_minimum_size = Vector2(0, 6)
	tv.add_child(bgap)
	tv.add_child(bars)
	_feat_bars.clear()
	for k in ["SPREAD", "MUTATION", "TOUGHNESS"]:
		var l := Label.new()
		l.text = k
		l.custom_minimum_size = Vector2(92, 0)
		l.add_theme_font_override("font", ThemeFactory.font_caps())
		l.add_theme_font_size_override("font_size", 11)
		l.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		bars.add_child(l)
		var mb := _MiniTraitBar.new()
		mb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mb.custom_minimum_size = Vector2(0, 12)
		mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bars.add_child(mb)
		_feat_bars.append(mb)

	# Two pull quotes side by side, halfway down the space left over: the special ability, and how the
	# pathogen's own rule plays (with its numbers), so the middle of the page isn't an empty gap
	var mid_fill := Control.new()
	mid_fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_fill.size_flags_stretch_ratio = 0.45
	fv.add_child(mid_fill)
	var quotes := HBoxContainer.new()
	quotes.add_theme_constant_override("separation", 28)
	var mkq := func() -> Array:
		var qh := HBoxContainer.new()
		qh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		qh.add_theme_constant_override("separation", 14)
		var rule := ColorRect.new()
		rule.custom_minimum_size = Vector2(3, 0)
		qh.add_child(rule)
		var qv := VBoxContainer.new()
		qv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		qv.add_theme_constant_override("separation", 4)
		var tl := Label.new()
		tl.add_theme_font_override("font", ThemeFactory.font_caps())
		tl.add_theme_font_size_override("font_size", 12)
		qv.add_child(tl)
		var dl := Label.new()
		dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		qv.add_child(dl)
		var ml := Label.new()
		ml.add_theme_font_override("font", ThemeFactory.font_mono())
		ml.add_theme_font_size_override("font_size", 11)
		ml.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		qv.add_child(ml)
		qh.add_child(qv)
		quotes.add_child(qh)
		return [rule, tl, dl, ml]
	var qa: Array = mkq.call()
	_feat_ab_rule = qa[0]
	_feat_ab_title = qa[1]
	_feat_ab_desc = qa[2]
	_feat_ab_meta = qa[3]
	_feat_ab_desc.add_theme_font_override("font", ThemeFactory.font_display())
	_feat_ab_desc.add_theme_font_size_override("font_size", 17)
	var qb: Array = mkq.call()
	_feat_how_rule = qb[0]
	_feat_how_title = qb[1]
	_feat_how_desc = qb[2]
	_feat_how_meta = qb[3]
	_feat_how_desc.add_theme_font_size_override("font_size", 14)
	_feat_how_desc.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.82))
	fv.add_child(quotes)
	# What the pathogen starts out good at: climate and routes, the same gauges as the Disease page
	var strip_gap := Control.new()
	strip_gap.custom_minimum_size = Vector2(0, 4)
	fv.add_child(strip_gap)
	fv.add_child(ThemeFactory.make_section_header("STARTING STRENGTHS", ThemeFactory.COL_TEXT_MUTED))
	_feat_strip = _StrengthStrip.new()
	_feat_strip.custom_minimum_size = Vector2(0, 28)
	fv.add_child(_feat_strip)

	# A three-line primer for first-time players anchored inside a structured footer rail
	var fill := Control.new()
	fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
	fv.add_child(fill)
	var primer_well := PanelContainer.new()
	primer_well.add_theme_stylebox_override("panel", ThemeFactory.make_well_style(16, 12))
	var primer_v := VBoxContainer.new()
	primer_v.add_theme_constant_override("separation", 8)
	primer_v.add_child(ThemeFactory.make_section_header("HOW TO WIN", ThemeFactory.COL_TEXT_MUTED))
	var steps := HBoxContainer.new()
	steps.add_theme_constant_override("separation", 18)
	for st in [
		["01", "Spread quietly.", "Evolve Transmission first. Symptoms get your plague noticed."],
		["02", "Reach every country.", "Islands and rich nations close up fast once the world is alarmed."],
		["03", "Kill everyone before the Cure.", "Lethality wins, but mass deaths alarm the world."],
	]:
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.add_theme_constant_override("separation", 3)
		var hd_h := HBoxContainer.new()
		hd_h.add_theme_constant_override("separation", 6)
		var num := Label.new()
		num.text = st[0]
		num.add_theme_font_override("font", ThemeFactory.font_mono())
		num.add_theme_font_size_override("font_size", 12)
		num.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
		hd_h.add_child(num)
		var hd := Label.new()
		hd.text = st[1]
		hd.add_theme_font_override("font", ThemeFactory.font_body_semi())
		hd.add_theme_font_size_override("font_size", 13)
		hd_h.add_child(hd)
		col.add_child(hd_h)
		var tx := Label.new()
		tx.text = st[2]
		tx.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		tx.add_theme_font_size_override("font_size", 12)
		tx.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		col.add_child(tx)
		steps.add_child(col)
	primer_v.add_child(steps)
	primer_well.add_child(primer_v)
	fv.add_child(primer_well)
	return fv


## One pathogen in the list: thumbnail, name, what it does. The chosen one is marked with a bar of its colour.
func _build_arch_row(arch: Dictionary) -> Control:
	var aid: String = str(arch["id"])
	var acc := Color(str(arch["accent_color"]))
	var row := PanelContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_STOP
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	row.focus_mode = Control.FOCUS_ALL
	row.focus_entered.connect(func(): row.self_modulate = Color(1.45,1.45,1.7))
	row.focus_exited.connect(func(): row.self_modulate = Color.WHITE)
	row.gui_input.connect(func(ev: InputEvent):
		var activate: bool = ev.is_action_pressed("ui_accept") or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT)
		if activate and selected_archetype != aid:
			row.accept_event()
			AudioManager.play_sfx("specimen_open")
			_select_archetype(aid)
	)
	row.mouse_entered.connect(func():
		if selected_archetype != aid:
			row.add_theme_stylebox_override("panel", _row_style(acc, false, true)))
	row.mouse_exited.connect(func():
		row.add_theme_stylebox_override("panel", _row_style(acc, selected_archetype == aid, false)))
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_theme_constant_override("separation", 12)
	row.add_child(h)
	var art_path: String = str(arch["specimen_art"])
	var tr := TextureRect.new()
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(52, 52)
	if ResourceLoader.exists(art_path):
		tr.texture = load(art_path)
	h.add_child(tr)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_theme_constant_override("separation", 1)
	h.add_child(v)
	var nm := Label.new()
	nm.text = str(arch["name"]).to_upper()
	nm.add_theme_font_override("font", ThemeFactory.font_display_bold())
	nm.add_theme_font_size_override("font_size", 19)
	v.add_child(nm)
	var cn := Label.new()
	cn.text = str(arch["mechanic_title"])
	cn.add_theme_font_size_override("font_size", 12)
	cn.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(cn)
	_arch_cards[aid] = {"card": row, "acc": acc, "name": nm, "art": tr}
	return row


func _row_style(acc: Color, on: bool, hover: bool) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.content_margin_left = 14
	sb.content_margin_right = 10
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	sb.bg_color = Color(acc.r, acc.g, acc.b, 0.10) if on else (Color(0.76, 0.84, 0.94, 0.05) if hover else Color(0, 0, 0, 0))
	sb.border_color = acc if on else ThemeFactory.COL_HAIRLINE
	sb.border_width_left = 3 if on else 0
	sb.border_width_bottom = 1
	if ThemeFactory.skin == "modern":
		sb.set_corner_radius_all(2)
		sb.corner_detail = 2
	elif ThemeFactory.skin == "e2019":
		sb.skew = Vector2(0.08, 0) if on else Vector2.ZERO
	return sb


func _era_col(eid: String) -> Color:
	return EraStyle.accent_of(eid)


func _build_era_tile(eid: String) -> Control:
	var e: Dictionary = sim_data.get_era(eid)
	var acc: Color = _era_col(eid)
	var tile := PanelContainer.new()
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.clip_contents = true
	tile.mouse_filter = Control.MOUSE_FILTER_STOP
	tile.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tile.tooltip_text = str(e.get("description", ""))
	tile.focus_mode = Control.FOCUS_ALL
	tile.focus_entered.connect(func(): tile.self_modulate = Color(1.45,1.45,1.7))
	tile.focus_exited.connect(func(): tile.self_modulate = Color.WHITE)
	tile.gui_input.connect(func(ev: InputEvent):
		var activate: bool = ev.is_action_pressed("ui_accept") or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT)
		if activate and selected_era != eid:
			tile.accept_event()
			AudioManager.play_sfx("ui_click")
			selected_era = eid
			_rebuild.call_deferred(true)
			_focus_era.call_deferred()
	)
	tile.mouse_entered.connect(func(): tile.create_tween().tween_property(tile, "self_modulate", Color(1.10, 1.10, 1.10), 0.12))
	tile.mouse_exited.connect(func(): tile.create_tween().tween_property(tile, "self_modulate", Color.WHITE, 0.18))

	# Faint moving picture of how the era travels: steamers and smoke, packed flight paths, orbits and links
	var art := _EraArt.new()
	art.kind = eid
	art.col = acc
	tile.add_child(art)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 16)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tile.add_child(h)
	var yr := Label.new()
	yr.text = str(sim_data.era_start_year(eid))
	yr.add_theme_font_override("font", ThemeFactory.font_display_bold())
	yr.add_theme_font_size_override("font_size", 46)
	yr.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(yr)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_theme_constant_override("separation", 2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	var tt := Label.new()
	tt.text = str(e.get("title", eid))
	tt.add_theme_font_override("font", ThemeFactory.font_caps())
	tt.add_theme_font_size_override("font_size", 14)
	v.add_child(tt)
	var tg := Label.new()
	tg.text = str(e.get("tagline", ""))
	tg.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	tg.add_theme_font_size_override("font_size", 12)
	tg.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	v.add_child(tg)
	var chips: Array = []
	for c in e.get("chips", []):
		chips.append(str(c).to_upper())
	var cl := Label.new()
	cl.text = "   ·   ".join(chips)
	cl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	cl.add_theme_font_override("font", ThemeFactory.font_mono())
	cl.add_theme_font_size_override("font_size", 10)
	v.add_child(cl)

	for lbl in [tt, tg, cl]:
		(lbl as Label).add_theme_color_override("font_outline_color", Color(ThemeFactory.COL_BG_DEEP, 0.92))
		(lbl as Label).add_theme_constant_override("outline_size", 6)
	_era_tiles[eid] = {"tile": tile, "art": art, "year": yr, "title": tt, "tagline": tg, "chips": cl, "full_chips": cl.text, "acc": acc}
	return tile


func _focus_era() -> void:
	if _era_tiles.has(selected_era):
		_era_tiles[selected_era]["tile"].grab_focus()


func _era_style(acc: Color, on: bool) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.content_margin_left = 18
	sb.content_margin_right = 16
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	var sk: String = ThemeFactory.skin
	if sk == "modern":
		sb.bg_color = Color(acc.r, acc.g, acc.b, 0.11) if on else Color(0.036, 0.043, 0.056, 0.55)
		sb.border_color = acc if on else Color(0.76, 0.84, 0.94, 0.13)
		sb.set_border_width_all(1)
		sb.border_width_bottom = 3 if on else 1
		sb.set_corner_radius_all(2)
		sb.corner_detail = 3
	else:
		sb.bg_color = Color(acc.r, acc.g, acc.b, 0.08) if on else Color(0, 0, 0, 0.12)
		sb.border_color = acc if on else Color(ThemeFactory.COL_TEXT, 0.12)
		sb.border_width_top = 1
		sb.border_width_right = 1
		sb.border_width_bottom = 3 if on else 1
	return sb


func _select_era(eid: String) -> void:
	selected_era = eid
	for k in _era_tiles.keys():
		var info: Dictionary = _era_tiles[k]
		var tile: PanelContainer = info["tile"]
		var acc: Color = info["acc"]
		var on: bool = k == eid
		tile.add_theme_stylebox_override("panel", _era_style(acc, on))
		(info["year"] as Label).add_theme_color_override("font_color", acc if on else Color(ThemeFactory.COL_TEXT, 0.32))
		(info["title"] as Label).add_theme_color_override("font_color", ThemeFactory.COL_TEXT if on else Color(ThemeFactory.COL_TEXT, 0.55))
		(info["chips"] as Label).add_theme_color_override("font_color", acc.lerp(ThemeFactory.COL_TEXT, 0.35) if on else Color(ThemeFactory.COL_TEXT_MUTED, 0.6))
		(info["art"] as _EraArt).strength = 1.0 if on else 0.35
	# The screen's backdrop glow takes the era's colour
	if _backdrop != null and _backdrop.material is ShaderMaterial:
		var ec: Color = _era_col(eid)
		var target := Color(ec.r * 0.5, ec.g * 0.35, ec.b * 0.3, 0.13)
		var mat: ShaderMaterial = _backdrop.material
		_backdrop.create_tween().tween_method(func(c: Color): mat.set_shader_parameter("accent_glow", c), mat.get_shader_parameter("accent_glow"), target, 0.4)
	if _diff_desc != null:
		_select_difficulty(selected_difficulty)


func _show_modifier_preview(mod: Dictionary, unlocked: bool) -> void:
	_mod_preview_title.text = "%s  ·  %s" % [str(mod["name"]).to_upper(), str(mod["slot"]).to_upper()]
	_mod_preview_title.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if unlocked else ThemeFactory.COL_AMBER)
	_mod_preview_desc.text = str(mod["desc"]) if unlocked else ("Locked  ·  " + str(mod["unlock_label"]))


const RATINGS := {
	"bacteria": [0.68, 0.32, 0.78],
	"virus":    [0.85, 0.96, 0.48],
	"fungus":   [0.36, 0.45, 0.92],
	"parasite": [0.55, 0.36, 0.70],
	"prion":    [0.30, 0.18, 0.96],
	"revenant": [0.62, 0.40, 0.74],
}


func _select_archetype(aid: String) -> void:
	var changed: bool = aid != selected_archetype
	selected_archetype = aid
	for k in _arch_cards.keys():
		var info: Dictionary = _arch_cards[k]
		var on: bool = k == aid
		(info["card"] as PanelContainer).add_theme_stylebox_override("panel", _row_style(info["acc"], on, false))
		(info["name"] as Label).add_theme_color_override("font_color", info["acc"] if on else Color(ThemeFactory.COL_TEXT, 0.78))
		(info["art"] as TextureRect).modulate = Color.WHITE if on else Color(1, 1, 1, 0.55)
	var arch: Dictionary = sim_data.archetype_by_id.get(aid, {})
	if arch.is_empty() or _feat_name == null:
		return
	var acc := Color(str(arch["accent_color"]))
	_feat_name.text = str(arch["name"]).to_upper()
	_feat_name.add_theme_color_override("font_color", acc)
	_feat_mech.text = str(arch["mechanic_title"]).to_upper()
	_feat_mech.add_theme_color_override("font_color", acc.lerp(ThemeFactory.COL_TEXT, 0.4))
	_feat_desc.text = str(arch["description"])
	var r: Array = RATINGS.get(aid, [0.5, 0.5, 0.5])
	for i in range(_feat_bars.size()):
		var mb: _MiniTraitBar = _feat_bars[i]
		mb.bar_col = acc
		mb.val = float(r[i]) if i < r.size() else 0.5
		mb.queue_redraw()
	_feat_ab_rule.color = acc
	_feat_ab_title.text = "SPECIAL ABILITY  ·  " + str(arch["active_ability_name"]).to_upper()
	_feat_ab_title.add_theme_color_override("font_color", acc)
	_feat_ab_desc.text = str(arch["active_ability_desc"])
	_feat_ab_meta.text = "%d DNA  ·  READY AGAIN AFTER %d DAYS" % [int(arch.get("active_ability_cost", 0)), int(arch.get("active_ability_cooldown_days", 0))]
	_feat_how_rule.color = Color(acc, 0.45)
	_feat_how_title.text = "HOW IT PLAYS  ·  " + str(arch["mechanic_title"]).to_upper()
	_feat_how_title.add_theme_color_override("font_color", acc.lerp(ThemeFactory.COL_TEXT, 0.35))
	_feat_how_desc.text = str(arch.get("mechanic_desc", ""))
	var bs: Dictionary = arch.get("base_stats", {})
	_feat_how_meta.text = "%s  ·  STARTS WITH %d DNA" % [str(arch.get("codename", "")).to_upper(), int(bs.get("starting_mp", 0))]
	if _feat_strip != null:
		_feat_strip.set_stats(bs, acc)
	var art_path: String = str(arch["specimen_art"])
	_feat_stage.set_specimen(load(art_path) if ResourceLoader.exists(art_path) else null, acc, changed)


func _select_difficulty(did: String) -> void:
	selected_difficulty = did
	for k in _diff_buttons.keys():
		var info: Dictionary = _diff_buttons[k]
		var b: Button = info["btn"]
		ThemeFactory.style_choice(b, k == did, info["col"], 12)
	var dinfo: Dictionary = sim_data.get_difficulty(did)
	_diff_desc.text = "%s. %s" % [str(dinfo.get("subtitle", "")), str(dinfo.get("description", ""))]
	var era: Dictionary = sim_data.get_era(selected_era)
	_diff_stats.text = "Cure speed %.0f%%   ·   +%d starting DNA   ·   score ×%.2f" % [
		float(dinfo.get("research_rate_mult", 1.0)) * float(era.get("research_rate_mult", 1.0)) * 100.0,
		int(dinfo.get("starting_mp_bonus", 0)),
		float(dinfo.get("score_mult", 1.0)) * float(era.get("score_mult", 1.0)),
	]


## Gene chips are shapes, not outlined boxes: an available gene is a soft filled chip, the chosen one fills with
## its row's colour and carries a bar down its left side, and a locked gene is only dim words behind a padlock.
func _style_gene_chip(btn: Button, unlocked: bool, selected: bool, col: Color) -> void:
	btn.add_theme_font_override("font", ThemeFactory.font_caps())
	btn.add_theme_font_size_override("font_size", 11)
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if unlocked else Control.CURSOR_ARROW
	var sk: String = ThemeFactory.skin
	var base: Color = Color(0.76, 0.84, 0.94) if sk == "modern" else (Color(0.62, 0.72, 0.95) if sk == "e2019" else Color(ThemeFactory.COL_AMBER))
	var mk := func(bg: Color, bar: Color, bar_w: int) -> StyleBoxFlat:
		var sb := StyleBoxFlat.new()
		sb.bg_color = bg
		sb.border_color = bar
		sb.border_width_left = bar_w
		sb.content_margin_left = 10
		sb.content_margin_right = 10
		sb.content_margin_top = 5
		sb.content_margin_bottom = 5
		if sk == "e2019":
			sb.skew = Vector2(0.10, 0)
		elif sk == "modern":
			sb.set_corner_radius_all(2)
		return sb
	if not unlocked:
		var sd: StyleBoxFlat = mk.call(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0)
		sd.content_margin_left = 2
		btn.add_theme_stylebox_override("disabled", sd)
		btn.add_theme_stylebox_override("normal", sd)
		btn.add_theme_color_override("font_disabled_color", Color(ThemeFactory.COL_TEXT_MUTED, 0.46))
		btn.add_theme_color_override("icon_disabled_color", Color(ThemeFactory.COL_TEXT_MUTED, 0.46))
		btn.add_theme_constant_override("h_separation", 6)
		return
	var sn: StyleBoxFlat = mk.call(
		Color(col.r, col.g, col.b, 0.26) if selected else Color(base, 0.075),
		col, 3 if selected else 0)
	var sh: StyleBoxFlat = mk.call(
		Color(col.r, col.g, col.b, 0.34) if selected else Color(col.r, col.g, col.b, 0.14),
		col.lightened(0.20), 3)
	btn.add_theme_stylebox_override("normal", sn)
	btn.add_theme_stylebox_override("hover", sh)
	btn.add_theme_stylebox_override("pressed", sh)
	btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	btn.add_theme_color_override("font_color", ThemeFactory.COL_BONE if selected else Color(ThemeFactory.COL_TEXT, 0.82))
	btn.add_theme_color_override("font_hover_color", ThemeFactory.COL_BONE)
	btn.add_theme_color_override("font_pressed_color", ThemeFactory.COL_BONE)


static var _lock_tex: Texture2D = null

## A small padlock, drawn once (shown at 12 px, drawn at 2x).
static func _lock_icon() -> Texture2D:
	if _lock_tex != null:
		return _lock_tex
	var n: int = 24
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in range(n):
		for x in range(n):
			var px := Vector2(float(x) + 0.5, float(y) + 0.5)
			var a: float = 0.0
			# body: a rounded block
			var bx: float = maxf(absf(px.x - 12.0) - 7.0, 0.0)
			var by: float = maxf(absf(px.y - 16.0) - 5.0, 0.0)
			a = maxf(a, clampf(2.0 - Vector2(bx, by).length() * 1.6 - 0.6, 0.0, 1.0) if Vector2(bx, by).length() < 1.4 else 0.0)
			if absf(px.x - 12.0) <= 7.0 and absf(px.y - 16.0) <= 5.0:
				a = 1.0
			# shackle: an arch above the body
			if px.y < 12.0:
				var d: float = absf(px.distance_to(Vector2(12.0, 10.0)) - 4.6)
				if px.y <= 10.0 or absf(px.x - 12.0) > 3.0:
					a = maxf(a, clampf(1.6 - d, 0.0, 1.0))
			# keyhole
			if px.distance_to(Vector2(12.0, 15.5)) < 1.5 or (absf(px.x - 12.0) < 0.7 and px.y > 15.5 and px.y < 18.5):
				a = 0.0
			if a > 0.0:
				img.set_pixel(x, y, Color(1, 1, 1, a))
	img.resize(12, 12, Image.INTERPOLATE_LANCZOS)
	_lock_tex = ImageTexture.create_from_image(img)
	return _lock_tex


func _toggle_modifier(slot: String, mid: String) -> void:
	if selected_modifiers[slot] == mid:
		selected_modifiers[slot] = ""
	else:
		selected_modifiers[slot] = mid
	for k in _mod_buttons.keys():
		var info: Dictionary = _mod_buttons[k]
		var btn: Button = info["btn"]
		if not bool(info.get("unlocked", not btn.disabled)):
			continue
		_style_gene_chip(btn, true, selected_modifiers[info["slot"]] == k, info["col"])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		AudioManager.play_sfx("ui_close")
		GameState.goto_scene("res://src/scenes/MainMenu.tscn")
	elif event is InputEventKey and event.pressed and not event.echo and event.ctrl_pressed and event.keycode==KEY_ENTER:
		get_viewport().set_input_as_handled()
		_on_proceed_pressed()


func _on_proceed_pressed() -> void:
	AudioManager.play_sfx("ui_open")
	var mods: Array[String] = []
	for s in ["catalyst", "vector", "adaptation"]:
		if selected_modifiers[s] != "":
			mods.append(selected_modifiers[s])
	if _name_edit.text.strip_edges().is_empty():
		_name_edit.text = RANDOM_NAMES.pick_random()
	var seed_val: int = int(_seed_edit.text) if _seed_edit.text.is_valid_int() else randi_range(10000, 9999999)
	GameState.pending_loaded_state = null
	GameState.career["last_era"] = selected_era
	GameState.save_profile()
	GameState.pending_campaign_config = {
		"era": selected_era,
		"strain_name": _name_edit.text.strip_edges(),
		"archetype_id": selected_archetype,
		"difficulty_id": selected_difficulty,
		"modifier_ids": mods,
		"seed": seed_val,
		"is_tutorial": false,
		"skip_origin_picker": false,
	}
	GameState.goto_scene("res://src/scenes/GameSession.tscn")


class _MiniTraitBar extends Control:
	var val: float = 0.5
	var bar_col: Color = ThemeFactory.COL_AMBER

	func _draw() -> void:
		# Ten ticks, filled up to the rating: reads at a glance and isn't another plain bar
		var n: int = 10
		var gap: float = 3.0
		var w: float = (size.x - gap * float(n - 1)) / float(n)
		var h: float = minf(size.y, 6.0)
		var y: float = (size.y - h) * 0.5
		var lit: float = clampf(val, 0.0, 1.0) * float(n)
		for i in range(n):
			var f: float = clampf(lit - float(i), 0.0, 1.0)
			var r := Rect2(float(i) * (w + gap), y, w, h)
			draw_rect(r, Color(ThemeFactory.COL_TEXT, 0.09), true)
			if f > 0.0:
				draw_rect(Rect2(r.position, Vector2(r.size.x * f, r.size.y)), bar_col, true)


## Dark-field electron microscope / bio-containment optical stage framing the active pathogen specimen.
class _SpecimenStage extends Control:
	var _tex: Texture2D = null
	var _col: Color = Color.WHITE
	var _t: float = 0.0
	var _pop: float = 1.0
	var _img: TextureRect = null

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		_img = preload("res://src/ui/SpecimenViewer.gd").new()
		add_child(_img)
		if _tex: _img.display(_tex)
		set_process(true)

	func set_specimen(tex: Texture2D, col: Color, animate: bool) -> void:
		_tex = tex
		if _img: _img.display(tex)
		_col = col
		_pop = 0.0 if animate and not bool(GameState.settings.get("reduced_motion", false)) else 1.0
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta
		_pop = minf(1.0, _pop + delta * 3.5)
		if is_visible_in_tree():
			queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var rad: float = minf(size.x, size.y) * 0.48
		var calm: bool = bool(GameState.settings.get("reduced_motion", false))
		var sk: String = ThemeFactory.skin
		# Optical dark-field aperture well (crisp dark glass disc so additive specimen reads sharply, zero muddy glow blob)
		var well_col: Color = Color(0.042, 0.034, 0.025, 0.94) if sk == "e1919" else (Color(0.022, 0.032, 0.054, 0.92) if sk == "e2019" else Color(0.024, 0.029, 0.040, 0.94))
		draw_circle(c, rad * 0.94, well_col)
		# Subtle inner concentric microscope reticle rings
		var rim_col: Color = Color(ThemeFactory.COL_BORDER_BRIGHT, 0.55) if sk == "e1919" else Color(0.76, 0.84, 0.96, 0.22)
		draw_arc(c, rad * 0.94, 0.0, TAU, 72, rim_col, 1.4, true)
		draw_arc(c, rad * 0.89, 0.0, TAU, 64, Color(rim_col, rim_col.a * 0.45), 1.0, true)
		draw_arc(c, rad * 0.64, 0.0, TAU, 56, Color(rim_col, rim_col.a * 0.35), 1.0, true)
		# Crisp pathogen-coloured calibration arcs along the aperture perimeter
		var rot: float = 0.0 if calm else _t * 0.14
		var acc_rim := Color(_col.r, _col.g, _col.b, 0.58)
		draw_arc(c, rad * 0.94, rot - 0.36, rot + 0.36, 20, acc_rim, 2.2, true)
		draw_arc(c, rad * 0.94, rot + PI - 0.36, rot + PI + 0.36, 20, acc_rim, 2.2, true)
		# Cardinal crosshair reticle ticks + 45-degree micro-ticks
		for k in range(12):
			var a: float = float(k) * (TAU / 12.0)
			var major: bool = (k % 3) == 0
			var dir := Vector2(cos(a), sin(a))
			var r0: float = rad * (0.86 if major else 0.90)
			var r1: float = rad * (0.99 if major else 0.94)
			draw_line(c + dir * r0, c + dir * r1, Color(rim_col, rim_col.a * (1.3 if major else 0.7)), 1.2 if major else 1.0, true)
		# Quiet dark-field optical scale caption along bottom edge of aperture
		var mf: Font = ThemeFactory.font_mono()
		var cap: String = "DRAG TO TURN" if sk == "e1919" or rad < 135 else "3D   /   DRAG TO TURN"
		draw_string(mf, Vector2(0.0, c.y + rad * 0.81), cap, HORIZONTAL_ALIGNMENT_CENTER, size.x, 11, Color(0.82,0.86,0.90,0.86))
		# Tight grounding shadow under specimen
		var sh := PackedVector2Array()
		for k in range(24):
			var a: float = TAU * float(k) / 24.0
			sh.append(c + Vector2(cos(a) * rad * 0.48, rad * 0.60 + sin(a) * rad * 0.07))
		draw_colored_polygon(sh, Color(0, 0, 0, 0.42))
		# Additive 3D pathogen specimen centered in the optical chamber
		if _img != null:
			var e: float = 1.0 - pow(1.0 - _pop, 3.0)
			var s: float = rad * 1.56 * (0.92 + 0.08 * e)
			var bob: float = 0.0 if calm else sin(_t * 0.9) * 2.5
			_img.size = Vector2(s, s)
			_img.position = c - Vector2(s, s) * 0.5 + Vector2(0, bob - 5.0 * (1.0 - e))
			_img.modulate = Color(1, 1, 1, e)


## Faint animated motif behind an era tile, fading in from the right so the year stays clean.
## 1919: dashed sea lanes with steamers trailing smoke. 2019: a sky packed with flight arcs.
## Modern day: fewer arcs, satellites on orbits and a mesh of linked nodes.
class _EraArt extends Control:
	var kind: String = "modern"
	var col: Color = Color.WHITE
	var strength: float = 0.5:
		set(v):
			strength = v
			queue_redraw()
	var _routes: Array = []
	var _nodes: Array = []

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var r := RandomNumberGenerator.new()
		r.seed = hash(kind)
		var n: int = {"e1919": 3, "e2019": 9, "modern": 5}.get(kind, 4)
		for i in range(n):
			var a := Vector2(r.randf_range(0.30, 0.62), r.randf_range(0.15, 0.95))
			var b := Vector2(r.randf_range(0.70, 1.05), r.randf_range(0.05, 0.90))
			_routes.append({"a": a, "b": b, "lift": r.randf_range(0.10, 0.32) * (0.35 if kind == "e1919" else 1.0), "ph": r.randf(), "spd": r.randf_range(0.6, 1.2)})
		for i in range(14):
			_nodes.append(Vector2(r.randf_range(0.45, 1.0), r.randf_range(0.08, 0.92)))
		set_process(true)

	func _process(_dt: float) -> void:
		if is_visible_in_tree() and not bool(GameState.settings.get("reduced_motion", false)):
			queue_redraw()

	# The art lives in the tile's right half and fades out towards the text; the labels carry a dark knock-out
	# outline (like map labels), so where a line does pass behind a word it stops short of the letters.
	func _fade(p: Vector2) -> float:
		# (the era's one-line pitch runs to ~85% of the tile, so the art only comes up past the text's end)
		return smoothstep(0.70, 0.97, p.x / maxf(1.0, size.x))

	func _bez(rt: Dictionary, t: float) -> Vector2:
		var a: Vector2 = (rt["a"] as Vector2) * size
		var b: Vector2 = (rt["b"] as Vector2) * size
		var mid: Vector2 = (a + b) * 0.5 - Vector2(0, size.y * float(rt["lift"]))
		return a.lerp(mid, t).lerp(mid.lerp(b, t), t)

	func _draw() -> void:
		if size.x < 10.0:
			return
		var t: float = 0.0 if bool(GameState.settings.get("reduced_motion", false)) else Time.get_ticks_msec() / 1000.0
		var k: float = strength
		if kind == "modern":
			# A mesh of linked nodes with a pulse travelling between them
			for i in range(_nodes.size()):
				var p: Vector2 = (_nodes[i] as Vector2) * size
				for j in range(i + 1, _nodes.size()):
					var q: Vector2 = (_nodes[j] as Vector2) * size
					if p.distance_to(q) < size.y * 0.75:
						draw_line(p, q, Color(col.r, col.g, col.b, 0.07 * k * _fade(p.lerp(q, 0.5))), 1.0, true)
				var pulse: float = 0.5 + 0.5 * sin(t * 1.6 + float(i) * 1.7)
				draw_circle(p, 1.6 + pulse, Color(col.r, col.g, col.b, (0.10 + 0.20 * pulse) * k * _fade(p)))
			# Two orbits with a satellite each
			var c := Vector2(size.x * 0.86, size.y * 0.55)
			for o in range(2):
				var rx: float = size.y * (0.95 + 0.45 * float(o))
				var ry: float = size.y * (0.28 + 0.10 * float(o))
				var rot: float = -0.35 + 0.55 * float(o)
				var prev: Vector2 = c + Vector2(rx, 0.0).rotated(rot)
				for s in range(1, 49):
					var ang: float = TAU * float(s) / 48.0
					var cur: Vector2 = c + Vector2(cos(ang) * rx, sin(ang) * ry).rotated(rot)
					draw_line(prev, cur, Color(col.r, col.g, col.b, 0.10 * k * _fade(prev.lerp(cur, 0.5))), 1.0, true)
					prev = cur
				var sa: float = t * (0.35 - 0.12 * float(o)) + float(o) * 2.1
				var sp: Vector2 = c + Vector2(cos(sa) * rx, sin(sa) * ry).rotated(rot)
				draw_circle(sp, 2.4, Color(col.r, col.g, col.b, 0.55 * k * _fade(sp)))
		for rt in _routes:
			var pts := PackedVector2Array()
			for s in range(25):
				pts.append(_bez(rt, float(s) / 24.0))
			if kind == "e1919":
				# Dashed shipping lane
				for s in range(0, 24, 2):
					var m: Vector2 = pts[s].lerp(pts[s + 1], 0.5)
					draw_line(pts[s], pts[s + 1], Color(col.r, col.g, col.b, 0.16 * k * _fade(m)), 1.0, true)
			else:
				for s in range(24):
					var m2: Vector2 = pts[s].lerp(pts[s + 1], 0.5)
					draw_line(pts[s], pts[s + 1], Color(col.r, col.g, col.b, 0.08 * k * _fade(m2)), 1.0, true)
			var prog: float = fposmod(float(rt["ph"]) + t * (0.018 if kind == "e1919" else 0.07) * float(rt["spd"]), 1.0)
			var head: Vector2 = _bez(rt, prog)
			var ahead: Vector2 = _bez(rt, minf(1.0, prog + 0.01))
			var dir: Vector2 = (ahead - head).normalized() if ahead.distance_to(head) > 0.01 else Vector2.RIGHT
			var a: float = k * _fade(head) * smoothstep(0.0, 0.08, prog) * (1.0 - smoothstep(0.92, 1.0, prog))
			if kind == "e1919":
				# Steamer: slim hull and a funnel, smoke drifting up and back
				var p := Vector2(-dir.y, dir.x)
				var hull := PackedVector2Array([head + dir * 7.0, head + p * 2.2 + dir * 2.0, head + p * 2.2 - dir * 6.0, head - p * 2.2 - dir * 6.0, head - p * 2.2 + dir * 2.0])
				draw_colored_polygon(hull, Color(col.r, col.g, col.b, 0.75 * a))
				# A thin smoke trail: small puffs that drift back along the wake and rise a little
				for puff in range(7):
					var f: float = fposmod(t * 0.45 + float(puff) / 7.0, 1.0)
					var pp: Vector2 = head - dir * (2.0 + f * 20.0) + Vector2(0, -1.5 - f * 5.0)
					draw_circle(pp, 0.9 + f * 2.2, Color(col.r * 0.9, col.g * 0.85, col.b * 0.8, 0.26 * a * (1.0 - f)))
			else:
				var tail: Vector2 = _bez(rt, maxf(0.0, prog - 0.06))
				draw_line(tail, head, Color(col.r, col.g, col.b, 0.45 * a), 1.4, true)
				draw_circle(head, 2.2, Color(col.r, col.g, col.b, 0.85 * a))


class _StrengthStrip extends Control:
	## STARTING STRENGTHS: six thin gauges (cold, heat, tropics, then air, sea and land routes), under the era's header.
	var cells: Array = []   # [label, value text, fill 0..1]
	var acc := Color(1.0, 0.62, 0.17)

	func set_stats(bs: Dictionary, p_acc: Color) -> void:
		acc = p_acc
		cells = []
		for c in [["COLD", "polar_adapt"], ["HEAT", "arid_adapt"], ["TROPICS", "tropical_adapt"]]:
			var v: float = float(bs.get(c[1], 0.0))
			cells.append([c[0], "%d%%" % int(round(v * 100.0)), clampf(v, 0.0, 1.0)])
		for c in [["AIR", "air_affinity"], ["SEA", "sea_affinity"], ["LAND", "land_affinity"]]:
			var v2: float = float(bs.get(c[1], 1.0))
			cells.append([c[0], "×%.2f" % v2 if absf(v2 * 10.0 - round(v2 * 10.0)) > 0.01 else "×%.1f" % v2, clampf(v2 / 3.0, 0.0, 1.0)])
		queue_redraw()

	func _draw() -> void:
		if cells.is_empty() or size.x < 120.0:
			return
		var mf: Font = ThemeFactory.font_mono()
		var gap: float = 14.0
		var n: int = cells.size()
		var cw: float = (size.x - gap * float(n - 1)) / float(n)
		for i in range(n):
			var x: float = float(i) * (cw + gap)
			var c: Array = cells[i]
			var y: float = 14.0
			draw_string(mf, Vector2(x, y), str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, cw, 10, ThemeFactory.COL_TEXT_MUTED)
			draw_string(mf, Vector2(x, y), str(c[1]), HORIZONTAL_ALIGNMENT_RIGHT, cw, 11, ThemeFactory.COL_BONE)
			var bar_y: float = y + 7.0
			draw_rect(Rect2(x, bar_y, cw, 3.0), Color(ThemeFactory.COL_TEXT_MUTED, 0.22))
			draw_rect(Rect2(x, bar_y, cw * float(c[2]), 3.0), Color(acc, 0.9) if i < 3 else Color(ThemeFactory.COL_BONE, 0.85))
