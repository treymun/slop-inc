class_name EvolutionScreen
extends Control

## Plague Inc: Evolved-style 4-Tab Disease & Progressive Hex Evolution Screen.
## Tabs: DISEASE (Overview + 3D Specimen) | TRANSMISSION | SYMPTOMS (Radial Honeycomb) | ABILITIES.
## Deeper traits stay hidden until you evolve along a connected path — unfurling organically!

signal closed
signal state_changed

var engine: SimEngine
var sim_data: SimData

var current_tab: String = "symptoms" # disease, transmission, symptoms, abilities
var selected_node_id: String = ""
var hovered_node_id: String = ""

var _tab_buttons: Dictionary = {}
var _mp_label: Label
var _header_sub: Label

# Content switchers
var _disease_view: Control
var _tree_view: Control
var _graph_canvas: _ProgressiveHexCanvas

# Disease Overview Tab widgets
var _ov_specimen: TextureRect
var _ov_title: Label
var _ov_mech: Label
var _ov_spread: Label
var _ov_resist: Label
var _ov_traits_tr: Label
var _ov_traits_sy: Label
var _ov_traits_ab: Label

# Bottom Plague Inc-style Action + Infectivity/Severity/Lethality Bar
var _ins_title: Label
var _ins_badge: Label
var _ins_desc: Label
var _ins_effects: Label
var _btn_evolve: Button
var _btn_devolve: Button
var _stat_bars: Dictionary = {}


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	visible = false


func open(sim_engine: SimEngine, initial_tab: String = "") -> void:
	engine = sim_engine
	if initial_tab != "":
		current_tab = initial_tab
	visible = true
	_select_tab(current_tab)
	_refresh_all()
	AudioManager.play_sfx("ui_open")


func close() -> void:
	visible = false
	closed.emit()
	AudioManager.play_sfx("ui_close")


func _build_ui() -> void:
	# Deep crimson-tinted dark-steel bio-screen backdrop
	var bg := ColorRect.new()
	bg.color = Color(0.048, 0.058, 0.076, 0.96)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 20)
	margin.add_theme_constant_override("margin_right", 20)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_bottom", 14)
	add_child(margin)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 10)
	margin.add_child(root_v)

	# --- TOP 4-TAB BAR (DISEASE | TRANSMISSION | SYMPTOMS | ABILITIES + MUTAGEN + CLOSE) ---
	var top_p := PanelContainer.new()
	top_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 2, 1, 14, 8))
	root_v.add_child(top_p)

	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 10)
	top_p.add_child(th)

	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 0)
	var t_lbl := Label.new()
	t_lbl.text = "DISEASE"
	t_lbl.add_theme_font_override("font", ThemeFactory.font_display_bold())
	t_lbl.add_theme_font_size_override("font_size", 24)
	tv.add_child(t_lbl)
	_header_sub = Label.new()
	_header_sub.add_theme_font_size_override("font_size", 11)
	_header_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	tv.add_child(_header_sub)
	th.add_child(tv)

	var sp1 := Control.new()
	sp1.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	th.add_child(sp1)

	for tab_info in [
		["disease", "DISEASE", Color(0.55, 0.62, 0.70)],
		["transmission", "TRANSMISSION", ThemeFactory.COL_AMBER],
		["symptoms", "SYMPTOMS", ThemeFactory.COL_CRIMSON],
		["abilities", "ABILITIES", ThemeFactory.COL_CYAN],
	]:
		var btn := Button.new()
		btn.text = str(tab_info[1])
		btn.custom_minimum_size = Vector2(138, 36)
		var tid: String = str(tab_info[0])
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_tab(tid)
		)
		_tab_buttons[tid] = {"btn": btn, "col": tab_info[2]}
		th.add_child(btn)

	var sp2 := Control.new()
	sp2.custom_minimum_size = Vector2(12, 0)
	th.add_child(sp2)

	var mp_p := PanelContainer.new()
	mp_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.24, 0.11, 0.03, 0.96), ThemeFactory.COL_AMBER, 2, 1, 14, 5))
	_mp_label = Label.new()
	_mp_label.text = "14 DNA"
	_mp_label.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_mp_label.add_theme_font_size_override("font_size", 20)
	_mp_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.56))
	mp_p.add_child(_mp_label)
	th.add_child(mp_p)

	var bx := Button.new()
	bx.text = "✕ WORLD MAP"
	bx.custom_minimum_size = Vector2(128, 36)
	ThemeFactory.style_ghost_button(bx, 13)
	bx.pressed.connect(close)
	th.add_child(bx)

	# --- CENTER AREA: SWITCHES BETWEEN DISEASE OVERVIEW AND FULL-WIDTH PROGRESSIVE HEX WEB ---
	var mid_stack := Control.new()
	mid_stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root_v.add_child(mid_stack)

	# 1. Progressive Hex Web Canvas (100% full width — plenty of space for all 30 radial symptoms!)
	_tree_view = PanelContainer.new()
	_tree_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tree_view.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.056, 0.068, 0.086, 0.98), ThemeFactory.COL_BORDER, 2, 1, 4, 4))
	mid_stack.add_child(_tree_view)

	_graph_canvas = _ProgressiveHexCanvas.new()
	_graph_canvas.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_graph_canvas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph_canvas.node_selected.connect(_on_node_selected)
	_graph_canvas.node_hovered.connect(_on_node_hovered)
	_graph_canvas.node_double_clicked.connect(_on_node_double_clicked)
	_tree_view.add_child(_graph_canvas)

	# 2. Disease Overview Tab
	_build_disease_overview(mid_stack)

	# --- BOTTOM BAR (EXACT PLAGUE INC PC LAYOUT: SELECTED TRAIT + EVOLVE LEFT | INFECTIVITY/SEVERITY/LETHALITY RIGHT) ---
	var bot_p := PanelContainer.new()
	bot_p.custom_minimum_size = Vector2(0, 126)
	bot_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 16, 10))
	root_v.add_child(bot_p)

	var bh := HBoxContainer.new()
	bh.add_theme_constant_override("separation", 20)
	bot_p.add_child(bh)

	# Left: Selected Trait Info + Evolve/Devolve buttons
	var ins_v := VBoxContainer.new()
	ins_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ins_v.add_theme_constant_override("separation", 4)
	bh.add_child(ins_v)

	var ih := HBoxContainer.new()
	ih.add_theme_constant_override("separation", 10)
	_ins_title = Label.new()
	_ins_title.text = "Select a Trait Hex"
	_ins_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_ins_title.add_theme_font_size_override("font_size", 22)
	ih.add_child(_ins_title)
	_ins_badge = Label.new()
	_ins_badge.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_badge.add_theme_font_size_override("font_size", 11)
	ih.add_child(_ins_badge)
	ins_v.add_child(ih)

	_ins_desc = Label.new()
	_ins_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_desc.add_theme_font_size_override("font_size", 13)
	_ins_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	ins_v.add_child(_ins_desc)

	_ins_effects = Label.new()
	_ins_effects.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_effects.add_theme_font_size_override("font_size", 11)
	_ins_effects.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	ins_v.add_child(_ins_effects)

	# Middle: Chunky EVOLVE & DEVOLVE buttons
	var btn_v := VBoxContainer.new()
	btn_v.custom_minimum_size = Vector2(182, 0)
	btn_v.alignment = BoxContainer.ALIGNMENT_CENTER
	btn_v.add_theme_constant_override("separation", 8)
	_btn_evolve = Button.new()
	_btn_evolve.text = "EVOLVE"
	_btn_evolve.custom_minimum_size = Vector2(182, 48)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_CRIMSON, 18)
	_btn_evolve.pressed.connect(_on_evolve_pressed)
	btn_v.add_child(_btn_evolve)

	_btn_devolve = Button.new()
	_btn_devolve.text = "DEVOLVE"
	_btn_devolve.custom_minimum_size = Vector2(182, 34)
	ThemeFactory.style_ghost_button(_btn_devolve, 13)
	_btn_devolve.pressed.connect(_on_devolve_pressed)
	btn_v.add_child(_btn_devolve)
	bh.add_child(btn_v)

	# Right: Iconic Stacked INFECTIVITY / SEVERITY / LETHALITY Bars!
	var bars_v := VBoxContainer.new()
	bars_v.custom_minimum_size = Vector2(360, 0)
	bars_v.alignment = BoxContainer.ALIGNMENT_CENTER
	bars_v.add_theme_constant_override("separation", 8)
	bh.add_child(bars_v)

	for s_info in [
		["dispersal", "INFECTIVITY", Color(0.95, 0.32, 0.44)],
		["salience", "SEVERITY", ThemeFactory.COL_AMBER],
		["virulence", "LETHALITY", ThemeFactory.COL_CRIMSON],
	]:
		var key: String = str(s_info[0])
		var col: Color = s_info[2]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var nl := Label.new()
		nl.text = str(s_info[1])
		nl.custom_minimum_size = Vector2(96, 0)
		nl.add_theme_font_override("font", ThemeFactory.font_display_bold())
		nl.add_theme_font_size_override("font_size", 14)
		row.add_child(nl)

		var bar := _DeltaBar.new()
		bar.bar_color = col
		bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.custom_minimum_size = Vector2(150, 14)
		row.add_child(bar)

		var dl := Label.new()
		dl.custom_minimum_size = Vector2(54, 0)
		dl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		dl.add_theme_font_override("font", ThemeFactory.font_mono())
		dl.add_theme_font_size_override("font_size", 12)
		row.add_child(dl)

		_stat_bars[key] = {"bar": bar, "delta_lbl": dl}
		bars_v.add_child(row)


func _build_disease_overview(parent: Control) -> void:
	_disease_view = PanelContainer.new()
	_disease_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_disease_view.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.062, 0.076, 0.096, 0.98), ThemeFactory.COL_BORDER, 2, 1, 24, 20))
	_disease_view.visible = false
	parent.add_child(_disease_view)

	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 28)
	_disease_view.add_child(h)

	# Left: 3D Specimen Chamber + Core Info
	var lv := VBoxContainer.new()
	lv.custom_minimum_size = Vector2(360, 0)
	lv.add_theme_constant_override("separation", 12)
	h.add_child(lv)

	var spec_p := PanelContainer.new()
	spec_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.03, 0.04, 0.06, 0.98), ThemeFactory.COL_BORDER_BRIGHT, 3, 1, 8, 8))
	_ov_specimen = TextureRect.new()
	_ov_specimen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ov_specimen.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_ov_specimen.custom_minimum_size = Vector2(320, 260)
	spec_p.add_child(_ov_specimen)
	lv.add_child(spec_p)

	_ov_title = Label.new()
	_ov_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_ov_title.add_theme_font_size_override("font_size", 28)
	lv.add_child(_ov_title)

	_ov_mech = Label.new()
	_ov_mech.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ov_mech.add_theme_font_size_override("font_size", 13)
	_ov_mech.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lv.add_child(_ov_mech)

	# Right: Spread Summary, Climate/Vector Resistances, and Active Evolved Traits Summary
	var rv := VBoxContainer.new()
	rv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rv.add_theme_constant_override("separation", 14)
	h.add_child(rv)

	var sp_p := PanelContainer.new()
	sp_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER, 2, 1, 16, 12))
	var spv := VBoxContainer.new()
	spv.add_theme_constant_override("separation", 6)
	var sph := Label.new()
	sph.text = "CURRENT OUTBREAK STATUS & ADAPTATIONS"
	sph.add_theme_font_override("font", ThemeFactory.font_display_bold())
	sph.add_theme_font_size_override("font_size", 17)
	spv.add_child(sph)
	_ov_spread = Label.new()
	_ov_spread.add_theme_font_override("font", ThemeFactory.font_mono())
	_ov_spread.add_theme_font_size_override("font_size", 13)
	_ov_spread.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	spv.add_child(_ov_spread)
	_ov_resist = Label.new()
	_ov_resist.add_theme_font_override("font", ThemeFactory.font_mono())
	_ov_resist.add_theme_font_size_override("font_size", 12)
	_ov_resist.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	spv.add_child(_ov_resist)
	sp_p.add_child(spv)
	rv.add_child(sp_p)

	# Active Traits 3-Column Summary
	var tr_h := HBoxContainer.new()
	tr_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tr_h.add_theme_constant_override("separation", 12)
	rv.add_child(tr_h)

	_ov_traits_tr = _make_trait_col(tr_h, "TRANSMISSION", ThemeFactory.COL_AMBER)
	_ov_traits_sy = _make_trait_col(tr_h, "SYMPTOMS", ThemeFactory.COL_CRIMSON_HOT)
	_ov_traits_ab = _make_trait_col(tr_h, "ABILITIES", ThemeFactory.COL_CYAN)


func _make_trait_col(parent: Control, hdr_s: String, col: Color) -> Label:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_ALT, ThemeFactory.COL_BORDER, 2, 1, 12, 10))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	var h := Label.new()
	h.text = hdr_s
	h.add_theme_font_override("font", ThemeFactory.font_display_bold())
	h.add_theme_font_size_override("font_size", 15)
	h.add_theme_color_override("font_color", col)
	v.add_child(h)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var l := Label.new()
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_font_size_override("font_size", 13)
	sc.add_child(l)
	v.add_child(sc)
	p.add_child(v)
	parent.add_child(p)
	return l


func _select_tab(tab_id: String) -> void:
	current_tab = tab_id
	for tid in _tab_buttons.keys():
		var info: Dictionary = _tab_buttons[tid]
		var btn: Button = info["btn"]
		if tid == tab_id:
			ThemeFactory.style_accent_button(btn, info["col"], 15)
		else:
			ThemeFactory.style_ghost_button(btn, 14)

	var is_ov: bool = (tab_id == "disease")
	_disease_view.visible = is_ov
	_tree_view.visible = not is_ov

	if engine != null and not is_ov:
		var visible_nodes: Array = _get_revealed_nodes(tab_id)
		if selected_node_id == "" or not _list_has_id(visible_nodes, selected_node_id):
			selected_node_id = str(visible_nodes[0]["id"]) if not visible_nodes.is_empty() else ""
	_refresh_all()


func _get_revealed_nodes(cat: String) -> Array:
	var out: Array = []
	for n in sim_data.get_nodes_for_archetype(cat, engine.state.archetype_id):
		if engine.is_node_revealed(str(n["id"])):
			out.append(n)
	return out


func _list_has_id(nodes: Array, nid: String) -> bool:
	for n in nodes:
		if str(n["id"]) == nid: return true
	return false


func _on_node_selected(nid: String) -> void:
	selected_node_id = nid
	AudioManager.play_sfx("ui_click")
	_refresh_inspector()
	_graph_canvas.selected_id = nid
	_graph_canvas.queue_redraw()


func _on_node_hovered(nid: String) -> void:
	hovered_node_id = nid
	_refresh_stat_preview()


func _on_node_double_clicked(nid: String) -> void:
	selected_node_id = nid
	if engine != null and engine.can_evolve(nid)["ok"]:
		_on_evolve_pressed()


func _on_evolve_pressed() -> void:
	if engine == null: return
	if current_tab == "disease":
		AudioManager.play_sfx("ui_click")
		_select_tab("symptoms")
		return
	if selected_node_id == "": return
	var before_rev: Dictionary = {}
	for n in _get_revealed_nodes(current_tab):
		before_rev[str(n["id"])] = true

	if engine.evolve(selected_node_id):
		AudioManager.play_sfx("evolve_purchase")
		_graph_canvas.trigger_purchase_burst(selected_node_id)
		# Trigger pop-in reveal animation for every newly uncovered child hex!
		for n in _get_revealed_nodes(current_tab):
			var nid: String = str(n["id"])
			if not before_rev.has(nid):
				_graph_canvas.trigger_reveal_pop(nid)
		_refresh_all()
		state_changed.emit()


func _on_devolve_pressed() -> void:
	if engine == null or selected_node_id == "": return
	if engine.devolve(selected_node_id):
		AudioManager.play_sfx("ui_close")
		_refresh_all()
		state_changed.emit()


func _refresh_all() -> void:
	if engine == null: return
	var st: SimState = engine.state
	_mp_label.text = "%d MUTAGEN" % st.mp
	if st.archetype_id == "bacteria":
		_header_sub.text = "%s (Bacteria)  •  Adaptive Resonance Tier %d  •  75%% Devolve Refund" % [st.strain_name, st.resonance_tiers]
	elif st.archetype_id == "virus":
		_header_sub.text = "%s (Virus)  •  Drift Flux %d%% (%d mutations)  •  Suppress costs %d" % [st.strain_name, int(st.drift_meter), st.mutation_count, int(st.stats.get("devolve_flat_cost", 3))]
	else:
		_header_sub.text = "%s (Fungus)  •  Spore Burst: %d countries  •  Low Severity Dormancy" % [st.strain_name, int(st.stats.get("spore_volley_power", 4))]

	if current_tab == "disease":
		_refresh_disease_overview()
	else:
		var all_cat: Array = sim_data.get_nodes_for_archetype(current_tab, st.archetype_id)
		var rev_cat: Array = _get_revealed_nodes(current_tab)
		_graph_canvas.bind(engine, current_tab, rev_cat, all_cat.size(), selected_node_id)
	_refresh_inspector()


func _refresh_disease_overview() -> void:
	var st: SimState = engine.state
	var arch: Dictionary = sim_data.archetype_by_id[st.archetype_id]
	var art_path: String = str(arch["specimen_art"])
	if ResourceLoader.exists(art_path):
		_ov_specimen.texture = load(art_path)
	_ov_title.text = "%s  —  %s" % [st.strain_name.to_upper(), str(arch["name"]).to_upper()]
	_ov_mech.text = "%s: %s" % [str(arch["mechanic_title"]), str(arch["mechanic_desc"])]
	var tot: float = maxf(1.0, st.total_pop)
	_ov_spread.text = "INFECTED: %s (%s)   •   DEAD: %s   •   COUNTRIES: %d / %d   •   CURE: %.1f%%" % [
		FormatUtil.format_commas(st.global_active),
		FormatUtil.format_pct(st.global_active / tot),
		FormatUtil.format_exact_short(st.global_collapsed),
		st.regions_reached,
		sim_data.regions.size(),
		st.research_progress,
	]
	_ov_resist.text = "Cold %d%%  |  Heat %d%%  |  Wealthy %d%%  |  Air %.1fx  |  Sea %.1fx  |  Land %.1fx" % [
		int(float(st.stats["polar_adapt"]) * 100.0),
		int(float(st.stats["arid_adapt"]) * 100.0),
		int(float(st.stats["infra_pierce"]) * 100.0),
		float(st.stats["air_affinity"]),
		float(st.stats["sea_affinity"]),
		float(st.stats["land_affinity"]),
	]

	var tr_l: Array[String] = []
	var sy_l: Array[String] = []
	var ab_l: Array[String] = []
	for nid in st.owned_upgrades.keys():
		var nd: Dictionary = sim_data.upgrade_by_id.get(nid, {})
		if nd.is_empty(): continue
		var tag: String = " [Mutated]" if str(st.owned_upgrades[nid].get("origin", "")) == "mutated" else ""
		var line: String = "• %s%s" % [str(nd["name"]), tag]
		match str(nd["category"]):
			"transmission": tr_l.append(line)
			"symptoms": sy_l.append(line)
			_: ab_l.append(line)
	_ov_traits_tr.text = "\n".join(tr_l) if not tr_l.is_empty() else "No transmission vectors evolved yet."
	_ov_traits_sy.text = "\n".join(sy_l) if not sy_l.is_empty() else "No symptoms evolved yet."
	_ov_traits_ab.text = "\n".join(ab_l) if not ab_l.is_empty() else "No abilities evolved yet."


func _refresh_inspector() -> void:
	if engine == null: return
	if current_tab == "disease" or selected_node_id == "" or not sim_data.upgrade_by_id.has(selected_node_id):
		_ins_title.text = engine.state.strain_name.to_upper()
		_ins_badge.text = "OVERVIEW"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		_ins_desc.text = "Switch to Transmission, Symptoms, or Abilities to evolve traits and uncover deeper hexagonal paths."
		_ins_effects.text = "Evolved Traits: %d  •  Spontaneous Mutations: %d" % [engine.state.owned_upgrades.size(), engine.state.mutation_count]
		_btn_evolve.disabled = false
		_btn_evolve.text = "OPEN SYMPTOMS →"
		_btn_devolve.disabled = true
		_btn_devolve.text = "DEVOLVE"
		_refresh_stat_preview()
		return

	var node: Dictionary = sim_data.upgrade_by_id[selected_node_id]
	var owned: bool = engine.state.owned_upgrades.has(selected_node_id)
	var ev_chk: Dictionary = engine.can_evolve(selected_node_id)
	var dv_chk: Dictionary = engine.can_devolve(selected_node_id)

	_ins_title.text = str(node["name"])
	_ins_desc.text = str(node["desc"])

	if owned:
		var orig: String = str(engine.state.owned_upgrades[selected_node_id].get("origin", "purchased"))
		_ins_badge.text = "MUTATED" if orig == "mutated" else "EVOLVED"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET if orig == "mutated" else ThemeFactory.COL_EMERALD)
	elif bool(ev_chk["ok"]):
		_ins_badge.text = "AVAILABLE"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	else:
		_ins_badge.text = str(ev_chk["reason"]).to_upper()
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)

	var eff: Dictionary = node.get("effects", {})
	var tags: Array[String] = []
	for k in eff.keys():
		var v: float = float(eff[k])
		match str(k):
			"dispersal": tags.append("%s%.1f Infectivity" % ["+" if v > 0 else "", v])
			"salience": tags.append("%s%.1f Severity" % ["+" if v > 0 else "", v])
			"severity": tags.append("%s%.1f Lethality" % ["+" if v > 0 else "", v])
			"resilience": tags.append("+%d Resilience" % int(round(v)))
			"air_affinity": tags.append("+%d%% Air" % int(v * 100))
			"sea_affinity": tags.append("+%d%% Sea" % int(v * 100))
			"land_affinity": tags.append("+%d%% Land" % int(v * 100))
			"polar_adapt": tags.append("+%d%% Cold" % int(v * 100))
			"arid_adapt": tags.append("+%d%% Heat" % int(v * 100))
			"tropical_adapt": tags.append("+%d%% Humid" % int(v * 100))
			"infra_pierce": tags.append("+%d%% Wealthy" % int(v * 100))
			"corridor_bypass": tags.append("+%d%% Border Bypass" % int(v * 100))
			"research_dampen": tags.append("-%d%% Cure Speed" % int(v * 100))
			"instant_research_rollback": tags.append("-%d%% Instant Cure!" % int(v))
			"instant_spore_targets": tags.append("Infects %d Countries!" % int(v))
			"plasticity": tags.append("+%d Mutation" % int(v))
	_ins_effects.text = "  •  ".join(tags) if not tags.is_empty() else "Special genetic adaptation"

	var cost: int = engine.get_node_cost(selected_node_id)
	if owned:
		var delta: int = engine.get_devolve_delta(selected_node_id)
		_btn_evolve.disabled = true
		_btn_evolve.text = "EVOLVED"
		_btn_devolve.text = ("DEVOLVE (+%d)" % delta) if delta >= 0 else ("SUPPRESS (-%d)" % abs(delta))
		_btn_devolve.disabled = not bool(dv_chk["ok"])
	else:
		_btn_evolve.text = "EVOLVE  (%d)" % cost
		_btn_evolve.disabled = not bool(ev_chk["ok"])
		_btn_devolve.text = "DEVOLVE"
		_btn_devolve.disabled = true

	_refresh_stat_preview()


func _refresh_stat_preview() -> void:
	if engine == null: return
	var target_id: String = hovered_node_id if hovered_node_id != "" else (selected_node_id if current_tab != "disease" else "")
	var preview: Dictionary = {}
	if target_id != "" and sim_data.upgrade_by_id.has(target_id):
		preview = engine.preview_node_stats(target_id, engine.state.owned_upgrades.has(target_id))

	for key in _stat_bars.keys():
		var w: Dictionary = _stat_bars[key]
		var cur_v: float = float(engine.state.stats.get(key, 0.0))
		var after_v: float = float(preview["after"].get(key, cur_v)) if not preview.is_empty() else cur_v
		(w["bar"] as _DeltaBar).set_vals(cur_v, after_v)
		var diff_v: float = after_v - cur_v
		var dl: Label = w["delta_lbl"]
		if absf(diff_v) >= 0.2:
			dl.text = "%s%.1f" % ["+" if diff_v > 0.0 else "", diff_v]
			if key == "salience":
				dl.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD if diff_v < 0.0 else ThemeFactory.COL_AMBER)
			else:
				dl.add_theme_color_override("font_color", Color(1.0, 0.86, 0.45) if diff_v > 0.0 else Color(0.92, 0.46, 0.44))
		else:
			dl.text = "%d" % int(round(cur_v))
			dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)


func _unhandled_input(event: InputEvent) -> void:
	if not visible: return
	if event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and event.pressed and not event.echo:
		var kc: int = (event as InputEventKey).keycode
		if kc == KEY_Q or kc == KEY_E:
			close()
			get_viewport().set_input_as_handled()


class _DeltaBar extends Control:
	var bar_color: Color = ThemeFactory.COL_CRIMSON
	var cur_val: float = 0.0
	var next_val: float = 0.0

	func set_vals(c: float, n: float) -> void:
		cur_val = clampf(c, 0.0, 100.0)
		next_val = clampf(n, 0.0, 100.0)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.065, 0.085, 1.0), true)
		var c_w: float = size.x * (cur_val / 100.0)
		var n_w: float = size.x * (next_val / 100.0)
		if n_w > c_w:
			# Positive preview extension in bright translucent glow!
			draw_rect(Rect2(0, 0, n_w, size.y), Color(bar_color.r, bar_color.g, bar_color.b, 0.42), true)
			draw_rect(Rect2(0, 0, c_w, size.y), bar_color, true)
		else:
			draw_rect(Rect2(0, 0, c_w, size.y), Color(bar_color.r, bar_color.g, bar_color.b, 0.35), true)
			draw_rect(Rect2(0, 0, n_w, size.y), bar_color, true)
		draw_rect(Rect2(Vector2.ZERO, size), ThemeFactory.COL_BORDER, false, 1.0)


class _ProgressiveHexCanvas extends Control:
	signal node_selected(node_id: String)
	signal node_hovered(node_id: String)
	signal node_double_clicked(node_id: String)

	var engine: SimEngine
	var category: String = "symptoms"
	var visible_nodes: Array = []
	var total_cat_count: int = 0
	var selected_id: String = ""
	var hovered_id: String = ""
	var _t: float = 0.0
	var _bursts: Array = []
	var _reveal_pops: Dictionary = {} # node_id -> float age 0..0.45
	var _icon_cache: Dictionary = {}

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		set_process(true)

	func _get_icon(icon_name: String) -> Texture2D:
		if _icon_cache.has(icon_name): return _icon_cache[icon_name]
		var path: String = "res://assets/icons/node_%s.png" % icon_name
		var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
		_icon_cache[icon_name] = tex
		return tex

	func bind(sim_engine: SimEngine, cat: String, rev_nodes: Array, total_cnt: int, sel_id: String) -> void:
		engine = sim_engine
		category = cat
		visible_nodes = rev_nodes
		total_cat_count = total_cnt
		selected_id = sel_id
		queue_redraw()

	func trigger_purchase_burst(nid: String) -> void:
		_bursts.append({"id": nid, "age": 0.0})

	func trigger_reveal_pop(nid: String) -> void:
		_reveal_pops[nid] = 0.0

	func _process(delta: float) -> void:
		_t += delta
		var kept: Array = []
		for b in _bursts:
			b["age"] = float(b["age"]) + delta
			if float(b["age"]) < 0.72: kept.append(b)
		_bursts = kept
		for nid in _reveal_pops.keys().duplicate():
			var a: float = float(_reveal_pops[nid]) + delta
			if a >= 0.45: _reveal_pops.erase(nid)
			else: _reveal_pops[nid] = a
		queue_redraw()

	func _node_pos(n: Dictionary) -> Vector2:
		var p: Array = n["pos"]
		var pad := Vector2(72.0, 44.0)
		var usable := Vector2(maxf(200.0, size.x - pad.x * 2.0), maxf(160.0, size.y - pad.y * 2.0 - 20.0))
		return pad + Vector2(float(p[0]) * usable.x, float(p[1]) * usable.y)

	func _pick_node(pos: Vector2) -> String:
		for n in visible_nodes:
			if _node_pos(n).distance_to(pos) <= 32.0:
				return str(n["id"])
		return ""

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseMotion:
			var hov: String = _pick_node((event as InputEventMouseMotion).position)
			if hov != hovered_id:
				hovered_id = hov
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if hov != "" else Control.CURSOR_ARROW
				node_hovered.emit(hov)
				queue_redraw()
		elif event is InputEventMouseButton:
			var mb: InputEventMouseButton = event as InputEventMouseButton
			if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
				var hit: String = _pick_node(mb.position)
				if hit != "":
					if mb.double_click: node_double_clicked.emit(hit)
					else:
						selected_id = hit
						node_selected.emit(hit)
						queue_redraw()

	func _draw() -> void:
		if engine == null: return
		var cat_col: Color = ThemeFactory.COL_AMBER
		if category == "symptoms": cat_col = ThemeFactory.COL_CRIMSON
		elif category == "abilities": cat_col = ThemeFactory.COL_CYAN

		# Subtle Plague Inc-style recessed dark background honeycomb mesh!
		var hex_r: float = 34.0
		var dx: float = hex_r * 1.732
		var dy: float = hex_r * 1.5
		var cols_n: int = int(size.x / dx) + 2
		var rows_n: int = int(size.y / dy) + 2
		var mesh_c := Color(cat_col.r * 0.25 + 0.10, cat_col.g * 0.25 + 0.13, cat_col.b * 0.25 + 0.16, 0.12)
		for row in range(rows_n):
			for col in range(cols_n):
				var cx: float = float(col) * dx + (dx * 0.5 if row % 2 == 1 else 0.0)
				var cy: float = float(row) * dy
				_draw_hex(Vector2(cx, cy), hex_r - 2.0, Color(0, 0, 0, 0), mesh_c, 1.0)

		var by_id: Dictionary = {}
		for n in visible_nodes: by_id[str(n["id"])] = n

		# Subtle central chamber emblem for Transmission / Symptoms
		var center_pt := size * 0.5
		draw_circle(center_pt, size.y * 0.42, Color(cat_col.r, cat_col.g, cat_col.b, 0.032))
		if category == "symptoms":
			draw_arc(center_pt, size.y * 0.22, 0.0, TAU, 48, Color(cat_col.r, cat_col.g, cat_col.b, 0.10), 1.2, true)
			var core_revealed: bool = by_id.has("sy_organ_failure") or by_id.has("sy_necrosis") or by_id.has("sy_coma") or by_id.has("sy_haem_shock")
			if not core_revealed:
				draw_string(ThemeFactory.font_mono(), center_pt + Vector2(-58, 4), "LETHAL CORE", HORIZONTAL_ALIGNMENT_CENTER, 116, 10, Color(cat_col.r, cat_col.g, cat_col.b, 0.24))

		# 1. Draw glowing synaptic connections ONLY between revealed nodes!
		for n in visible_nodes:
			var nid: String = str(n["id"])
			var p2: Vector2 = _node_pos(n)
			var owned_dst: bool = engine.state.owned_upgrades.has(nid)
			for pid in n.get("prereqs", []):
				if not by_id.has(str(pid)): continue
				var owned_src: bool = engine.state.owned_upgrades.has(str(pid))
				if not owned_src and not owned_dst: continue
				var p1: Vector2 = _node_pos(by_id[str(pid)])
				var mid: Vector2 = (p1 + p2) * 0.5
				var perp: Vector2 = (p2 - p1).orthogonal().normalized()
				var bend: float = 10.0 if ((nid.hash() + str(pid).hash()) % 2 == 0) else -10.0
				var ctrl: Vector2 = mid + perp * bend
				var pts := PackedVector2Array()
				for s in range(13):
					var u: float = float(s) / 12.0
					pts.append(p1.lerp(ctrl, u).lerp(ctrl.lerp(p2, u), u))

				if owned_src and owned_dst:
					draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.26), 9.0, true)
					draw_polyline(pts, cat_col, 3.8, true)
				else:
					draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.62), 2.4, true)

		# 2. Purchase burst rings
		for b in _bursts:
			if not by_id.has(b["id"]): continue
			var bp: Vector2 = _node_pos(by_id[b["id"]])
			var frac: float = float(b["age"]) / 0.72
			_draw_hex(bp, lerpf(30.0, 74.0, frac), Color(0, 0, 0, 0), Color(cat_col.r, cat_col.g, cat_col.b, 1.0 - frac), 3.0)

		# 3. Draw ONLY Revealed Hex Nodes (deep unrevealed branches stay hidden until unlocked!)
		var f_lbl: Font = ThemeFactory.font_display_bold()
		var f_mono: Font = ThemeFactory.font_mono()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))

		for n in visible_nodes:
			var nid: String = str(n["id"])
			var pos: Vector2 = _node_pos(n)
			var owned: bool = engine.state.owned_upgrades.has(nid)
			var mutated: bool = owned and str(engine.state.owned_upgrades[nid].get("origin", "")) == "mutated"
			var can_buy: bool = bool(engine.can_evolve(nid)["ok"])
			var is_sel: bool = (nid == selected_id)
			var is_hov: bool = (nid == hovered_id)

			var pop_scale: float = 1.0
			if _reveal_pops.has(nid):
				var pf: float = clampf(float(_reveal_pops[nid]) / 0.45, 0.0, 1.0)
				pop_scale = lerpf(0.35, 1.0, 1.0 - pow(1.0 - pf, 3.0))

			var r: float = (28.0 if (is_sel or is_hov) else 25.0) * pop_scale
			var fill_c := Color(0.115, 0.140, 0.175, 0.98)
			var rim_c := Color(0.32, 0.38, 0.45, 0.92)

			if owned:
				var bc: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
				fill_c = Color(bc.r * 0.78, bc.g * 0.78, bc.b * 0.78, 0.98)
				rim_c = bc.lightened(0.34)
				_draw_hex(pos, r + 5.5, Color(bc.r, bc.g, bc.b, 0.24), Color(0, 0, 0, 0), 0.0)
			elif can_buy:
				fill_c = Color(0.16, 0.19, 0.24, 0.98)
				rim_c = cat_col.lightened(0.16)
				var pa: float = 0.20 if reduced else (0.12 + 0.14 * (sin(_t * 3.5) * 0.5 + 0.5))
				_draw_hex(pos, r + 6.0, Color(cat_col.r, cat_col.g, cat_col.b, pa), Color(0, 0, 0, 0), 0.0)

			_draw_hex(pos + Vector2(0, 3), r, Color(0, 0, 0, 0.48), Color(0, 0, 0, 0), 0.0)
			_draw_hex(pos, r, fill_c, rim_c, 2.6 if (owned or is_sel) else 1.8)
			if is_sel:
				_draw_hex(pos, r + 4.8, Color(0, 0, 0, 0), Color.WHITE, 1.8)

			var icon_tex: Texture2D = _get_icon(str(n.get("icon", "dna")))
			var tint_col: Color = Color.WHITE if (owned or can_buy or is_sel) else Color(0.58, 0.66, 0.74, 0.78)
			if icon_tex != null:
				var isz: float = r * 1.10
				draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5), Vector2(isz, isz)), false, tint_col)

			var short_txt: String = str(n.get("short", n["name"]))
			draw_string(f_lbl, pos + Vector2(-46, r + 15), short_txt, HORIZONTAL_ALIGNMENT_CENTER, 92, 11, Color.WHITE if (owned or can_buy or is_sel) else ThemeFactory.COL_TEXT_MUTED)

			if mutated:
				draw_string(f_mono, pos + Vector2(-34, r + 26), "MUTATED", HORIZONTAL_ALIGNMENT_CENTER, 68, 9, ThemeFactory.COL_VIOLET)
			elif not owned:
				var cost_s: String = "%d" % engine.get_node_cost(nid)
				draw_string(f_mono, pos + Vector2(-30, r + 26), cost_s, HORIZONTAL_ALIGNMENT_CENTER, 60, 10, ThemeFactory.COL_AMBER if can_buy else ThemeFactory.COL_TEXT_MUTED)

		# Subtle progressive discovery indicator in bottom-right corner
		var hint_s: String = "%d / %d %s REVEALED  •  EVOLVE TRAITS TO UNLOCK DEEPER PATHS" % [visible_nodes.size(), total_cat_count, category.to_upper()]
		draw_string(f_mono, Vector2(14.0, size.y - 10.0), hint_s, HORIZONTAL_ALIGNMENT_LEFT, size.x - 28.0, 11, Color(0.62, 0.70, 0.78, 0.72))

	func _draw_hex(center: Vector2, rad: float, fill_c: Color, border_c: Color, w: float) -> void:
		var pts := PackedVector2Array()
		for i in range(6):
			var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
			pts.append(center + Vector2(cos(ang), sin(ang)) * rad)
		if fill_c.a > 0.001:
			draw_colored_polygon(pts, fill_c)
		if w > 0.0 and border_c.a > 0.001:
			pts.append(pts[0])
			draw_polyline(pts, border_c, w, true)
