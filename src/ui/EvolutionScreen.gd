class_name EvolutionScreen
extends Control

## Full-screen branching Evolution Tree interface for Clade Zero.
## Renders interconnected Transmission, Symptoms, and Abilities webs with before/after previews.

signal closed
signal state_changed

var engine: SimEngine
var sim_data: SimData

var current_category: String = "transmission"
var selected_node_id: String = ""
var hovered_node_id: String = ""

var _tab_buttons: Dictionary = {}
var _mp_label: Label
var _mechanic_label: Label
var _graph_canvas: _EvolutionGraphCanvas
var _stat_bars: Dictionary = {} # key -> {bar, val_lbl, delta_lbl}

# Inspector widgets
var _ins_title: Label
var _ins_cat: Label
var _ins_badge: Label
var _ins_desc: Label
var _ins_prereq: Label
var _ins_effects: Label
var _ins_cost: Label
var _btn_evolve: Button
var _btn_devolve: Button


func _ready() -> void:
	sim_data = SimData.get_shared()
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_ui()
	visible = false


func open(sim_engine: SimEngine, initial_category: String = "") -> void:
	engine = sim_engine
	if initial_category != "":
		current_category = initial_category
	visible = true
	_select_category(current_category)
	_refresh_all()
	AudioManager.play_sfx("ui_open")


func close() -> void:
	visible = false
	closed.emit()
	AudioManager.play_sfx("ui_close")


func _build_ui() -> void:
	# Translucent dark backdrop
	var bg := ColorRect.new()
	bg.color = Color(0.016, 0.034, 0.052, 0.90)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 22)
	margin.add_theme_constant_override("margin_bottom", 22)
	add_child(margin)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 14)
	margin.add_child(root_v)

	# --- TOP BAR ---
	var top_panel := PanelContainer.new()
	top_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 6, 1, 18, 10))
	root_v.add_child(top_panel)

	var top_h := HBoxContainer.new()
	top_h.add_theme_constant_override("separation", 14)
	top_panel.add_child(top_h)

	var title_v := VBoxContainer.new()
	title_v.add_theme_constant_override("separation", 0)
	var title := Label.new()
	title.text = "CLADE EVOLUTION MATRIX"
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 24)
	title.add_theme_color_override("font_color", Color.WHITE)
	title_v.add_child(title)
	_mechanic_label = Label.new()
	_mechanic_label.text = "Select interconnected branches to evolve your strain"
	_mechanic_label.add_theme_font_size_override("font_size", 12)
	_mechanic_label.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	title_v.add_child(_mechanic_label)
	top_h.add_child(title_v)

	var spacer1 := Control.new()
	spacer1.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_h.add_child(spacer1)

	# Category tabs
	for cat_info in [
		["transmission", "TRANSMISSION", ThemeFactory.COL_AMBER],
		["symptoms", "SYMPTOMS", ThemeFactory.COL_CRIMSON],
		["abilities", "ABILITIES", ThemeFactory.COL_CYAN],
	]:
		var btn := Button.new()
		btn.text = str(cat_info[1])
		btn.custom_minimum_size = Vector2(150, 40)
		var cid: String = str(cat_info[0])
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_category(cid)
		)
		_tab_buttons[cid] = {"btn": btn, "col": cat_info[2]}
		top_h.add_child(btn)

	var spacer2 := Control.new()
	spacer2.custom_minimum_size = Vector2(18, 0)
	top_h.add_child(spacer2)

	# Mutagen Point counter pill
	var mp_box := PanelContainer.new()
	mp_box.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.14, 0.09, 0.03, 0.95), ThemeFactory.COL_AMBER, 5, 2, 16, 6))
	_mp_label = Label.new()
	_mp_label.text = "14 MP"
	_mp_label.add_theme_font_override("font", ThemeFactory.font_mono())
	_mp_label.add_theme_font_size_override("font_size", 20)
	_mp_label.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	mp_box.add_child(_mp_label)
	top_h.add_child(mp_box)

	var close_btn := Button.new()
	close_btn.text = "RETURN TO MAP [ESC]"
	close_btn.custom_minimum_size = Vector2(170, 40)
	ThemeFactory.style_ghost_button(close_btn, 14)
	close_btn.pressed.connect(close)
	top_h.add_child(close_btn)

	# --- MAIN BODY: GRAPH CANVAS (LEFT) + INSPECTOR & STATS (RIGHT) ---
	var body_h := HBoxContainer.new()
	body_h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body_h.add_theme_constant_override("separation", 16)
	root_v.add_child(body_h)

	# Branching Graph Container
	var graph_panel := PanelContainer.new()
	graph_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	graph_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	graph_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0.030, 0.056, 0.084, 0.95), ThemeFactory.COL_BORDER, 6, 1, 8, 8))
	body_h.add_child(graph_panel)

	_graph_canvas = _EvolutionGraphCanvas.new()
	_graph_canvas.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_graph_canvas.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_graph_canvas.node_selected.connect(_on_node_selected)
	_graph_canvas.node_hovered.connect(_on_node_hovered)
	_graph_canvas.node_double_clicked.connect(_on_node_double_clicked)
	graph_panel.add_child(_graph_canvas)

	# Right Sidebar (Width ~ 380px)
	var side_v := VBoxContainer.new()
	side_v.custom_minimum_size = Vector2(380, 0)
	side_v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	side_v.add_theme_constant_override("separation", 12)
	body_h.add_child(side_v)

	# Trait Detail Inspector Card
	var ins_panel := PanelContainer.new()
	ins_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ins_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 6, 1, 16, 14))
	side_v.add_child(ins_panel)

	var ins_v := VBoxContainer.new()
	ins_v.add_theme_constant_override("separation", 8)
	ins_panel.add_child(ins_v)

	var ins_head := HBoxContainer.new()
	_ins_cat = Label.new()
	_ins_cat.text = "TRANSMISSION NODE"
	_ins_cat.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_cat.add_theme_font_size_override("font_size", 11)
	_ins_cat.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	ins_head.add_child(_ins_cat)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ins_head.add_child(sp)
	_ins_badge = Label.new()
	_ins_badge.text = ""
	_ins_badge.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_badge.add_theme_font_size_override("font_size", 11)
	ins_head.add_child(_ins_badge)
	ins_v.add_child(ins_head)

	_ins_title = Label.new()
	_ins_title.text = "Select a Trait Node"
	_ins_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_ins_title.add_theme_font_size_override("font_size", 24)
	_ins_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ins_v.add_child(_ins_title)

	_ins_desc = Label.new()
	_ins_desc.text = "Click any node on the branching web to inspect its fictional genetic effects, prerequisites, and before-and-after strain impact."
	_ins_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_desc.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	_ins_desc.add_theme_font_size_override("font_size", 14)
	ins_v.add_child(_ins_desc)

	_ins_prereq = Label.new()
	_ins_prereq.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_prereq.add_theme_font_size_override("font_size", 12)
	_ins_prereq.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	ins_v.add_child(_ins_prereq)

	_ins_effects = Label.new()
	_ins_effects.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ins_effects.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_effects.add_theme_font_size_override("font_size", 12)
	_ins_effects.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	ins_v.add_child(_ins_effects)

	var fill_sp := Control.new()
	fill_sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ins_v.add_child(fill_sp)

	_ins_cost = Label.new()
	_ins_cost.add_theme_font_override("font", ThemeFactory.font_mono())
	_ins_cost.add_theme_font_size_override("font_size", 14)
	_ins_cost.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	ins_v.add_child(_ins_cost)

	var act_h := HBoxContainer.new()
	act_h.add_theme_constant_override("separation", 10)
	_btn_evolve = Button.new()
	_btn_evolve.text = "EVOLVE"
	_btn_evolve.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_btn_evolve.custom_minimum_size = Vector2(0, 44)
	ThemeFactory.style_accent_button(_btn_evolve, ThemeFactory.COL_AMBER, 17)
	_btn_evolve.pressed.connect(_on_evolve_pressed)
	act_h.add_child(_btn_evolve)

	_btn_devolve = Button.new()
	_btn_devolve.text = "DEVOLVE"
	_btn_devolve.custom_minimum_size = Vector2(128, 44)
	ThemeFactory.style_ghost_button(_btn_devolve, 14)
	_btn_devolve.pressed.connect(_on_devolve_pressed)
	act_h.add_child(_btn_devolve)
	ins_v.add_child(act_h)

	# Strain Core Attributes Preview Panel
	var stat_panel := PanelContainer.new()
	stat_panel.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER, 6, 1, 16, 12))
	side_v.add_child(stat_panel)

	var sv := VBoxContainer.new()
	sv.add_theme_constant_override("separation", 7)
	stat_panel.add_child(sv)

	var sh := Label.new()
	sh.text = "STRAIN ATTRIBUTE TELEMETRY (PREVIEW)"
	sh.add_theme_font_override("font", ThemeFactory.font_display_bold())
	sh.add_theme_font_size_override("font_size", 14)
	sh.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	sv.add_child(sh)

	for s_info in [
		["dispersal", "DISPERSAL", ThemeFactory.COL_AMBER],
		["salience", "SALIENCE", Color(1.0, 0.45, 0.32)],
		["virulence", "VIRULENCE", ThemeFactory.COL_CRIMSON],
		["resilience", "RESILIENCE", ThemeFactory.COL_CYAN],
		["plasticity", "PLASTICITY", ThemeFactory.COL_VIOLET],
	]:
		var key: String = str(s_info[0])
		var row := VBoxContainer.new()
		row.add_theme_constant_override("separation", 2)
		var hdr := HBoxContainer.new()
		var nlbl := Label.new()
		nlbl.text = str(s_info[1])
		nlbl.add_theme_font_override("font", ThemeFactory.font_mono())
		nlbl.add_theme_font_size_override("font_size", 11)
		nlbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hdr.add_child(nlbl)
		var dlbl := Label.new()
		dlbl.text = ""
		dlbl.add_theme_font_override("font", ThemeFactory.font_mono())
		dlbl.add_theme_font_size_override("font_size", 11)
		hdr.add_child(dlbl)
		var vlbl := Label.new()
		vlbl.text = "0"
		vlbl.custom_minimum_size = Vector2(36, 0)
		vlbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		vlbl.add_theme_font_override("font", ThemeFactory.font_mono())
		vlbl.add_theme_font_size_override("font_size", 12)
		hdr.add_child(vlbl)
		row.add_child(hdr)

		var bar := ProgressBar.new()
		bar.max_value = 100.0
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(0, 8)
		var fbox := StyleBoxFlat.new()
		fbox.bg_color = s_info[2]
		fbox.set_corner_radius_all(2)
		bar.add_theme_stylebox_override("fill", fbox)
		row.add_child(bar)

		_stat_bars[key] = {"bar": bar, "val_lbl": vlbl, "delta_lbl": dlbl}
		sv.add_child(row)


func _select_category(cat: String) -> void:
	current_category = cat
	for cid in _tab_buttons.keys():
		var info: Dictionary = _tab_buttons[cid]
		var btn: Button = info["btn"]
		if cid == cat:
			ThemeFactory.style_accent_button(btn, info["col"], 16)
		else:
			ThemeFactory.style_ghost_button(btn, 15)

	if engine != null:
		var nodes: Array = sim_data.get_nodes_for_archetype(cat, engine.state.archetype_id)
		if selected_node_id == "" or not _list_has_id(nodes, selected_node_id):
			selected_node_id = str(nodes[0]["id"]) if not nodes.is_empty() else ""
	_refresh_all()


func _list_has_id(nodes: Array, nid: String) -> bool:
	for n in nodes:
		if str(n["id"]) == nid:
			return true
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
	if engine == null or selected_node_id == "":
		return
	if engine.evolve(selected_node_id):
		AudioManager.play_sfx("evolve_purchase")
		_graph_canvas.trigger_purchase_burst(selected_node_id)
		_refresh_all()
		state_changed.emit()


func _on_devolve_pressed() -> void:
	if engine == null or selected_node_id == "":
		return
	if engine.devolve(selected_node_id):
		AudioManager.play_sfx("ui_close")
		_refresh_all()
		state_changed.emit()


func _refresh_all() -> void:
	if engine == null:
		return
	_mp_label.text = "%d MP" % engine.state.mp
	var arch: Dictionary = sim_data.archetype_by_id.get(engine.state.archetype_id, {})
	if engine.state.archetype_id == "bacteria":
		_mechanic_label.text = "BACTERIA • Adaptive Resonance Tier %d (balance all 3 branches for bonuses)" % engine.state.resonance_tiers
	elif engine.state.archetype_id == "virus":
		_mechanic_label.text = "VIRUS • Spontaneous Drift Flux: %d%% (%d mutations so far • suppression costs %d MP)" % [int(engine.state.drift_meter), engine.state.mutation_count, int(engine.state.stats.get("devolve_flat_cost", 3))]
	else:
		_mechanic_label.text = "FUNGUS • Mycelial Spore Power: %d targets/volley • Low Salience Dormancy" % int(engine.state.stats.get("spore_volley_power", 2))

	var nodes: Array = sim_data.get_nodes_for_archetype(current_category, engine.state.archetype_id)
	_graph_canvas.bind(engine, current_category, nodes, selected_node_id)
	_refresh_inspector()


func _refresh_inspector() -> void:
	if engine == null or selected_node_id == "" or not sim_data.upgrade_by_id.has(selected_node_id):
		return
	var node: Dictionary = sim_data.upgrade_by_id[selected_node_id]
	var owned: bool = engine.state.owned_upgrades.has(selected_node_id)
	var ev_chk: Dictionary = engine.can_evolve(selected_node_id)
	var dv_chk: Dictionary = engine.can_devolve(selected_node_id)

	_ins_cat.text = str(node["category"]).to_upper() + " TRAIT"
	_ins_title.text = str(node["name"])
	_ins_desc.text = str(node["desc"])

	if owned:
		var orig: String = str(engine.state.owned_upgrades[selected_node_id].get("origin", "purchased"))
		if orig == "mutated":
			_ins_badge.text = "SPONTANEOUS MUTATION"
			_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_VIOLET)
		else:
			_ins_badge.text = "ACQUIRED"
			_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	elif bool(ev_chk["ok"]):
		_ins_badge.text = "READY TO EVOLVE"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	else:
		_ins_badge.text = "LOCKED / INSUFFICIENT"
		_ins_badge.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)

	var prereqs: Array = node.get("prereqs", [])
	if prereqs.is_empty():
		_ins_prereq.text = "Prerequisites: None (Root Branch)"
	else:
		var pnames: Array[String] = []
		for pid in prereqs:
			if sim_data.upgrade_by_id.has(pid):
				pnames.append(str(sim_data.upgrade_by_id[pid]["name"]))
		_ins_prereq.text = "Requires any of: " + ", ".join(pnames)

	# Summarize special non-bar effects cleanly
	var eff: Dictionary = node.get("effects", {})
	var eff_lines: Array[String] = []
	for k in eff.keys():
		var v: float = float(eff[k])
		match str(k):
			"air_affinity": eff_lines.append("+%d%% Air Corridor Affinity" % int(v * 100))
			"sea_affinity": eff_lines.append("+%d%% Maritime Corridor Affinity" % int(v * 100))
			"land_affinity": eff_lines.append("+%d%% Overland Border Speed" % int(v * 100))
			"polar_adapt": eff_lines.append("+%d%% Polar Climate Adaptation" % int(v * 100))
			"arid_adapt": eff_lines.append("+%d%% Arid Climate Adaptation" % int(v * 100))
			"tropical_adapt": eff_lines.append("+%d%% Tropical Adaptation" % int(v * 100))
			"infra_pierce": eff_lines.append("+%d%% High-Infra Penetration" % int(v * 100))
			"corridor_bypass": eff_lines.append("+%d%% Quarantine Bypass" % int(v * 100))
			"research_dampen": eff_lines.append("-%d%% Countermeasure Pace" % int(v * 100))
			"recovery_dampen": eff_lines.append("-%d%% Local Recovery Rate" % int(v * 100))
			"instant_research_rollback": eff_lines.append("Instant -%d%% Countermeasure Rollback" % int(v))
			"instant_spore_targets": eff_lines.append("Launches %d Instant Spores" % int(v))
			"mp_bonus_mult": eff_lines.append("+%d%% Collectible MP Yield" % int(v * 100))
			"mutation_mp_bonus": eff_lines.append("+%d MP on every Mutation" % int(v))
			"mutation_research_rollback": eff_lines.append("-%d%% Research per Mutation" % int(v))
	_ins_effects.text = "\n".join(eff_lines) if not eff_lines.is_empty() else "Core clade attribute shift (see telemetry below)"

	var cost: int = engine.get_node_cost(selected_node_id)
	if owned:
		var delta: int = engine.get_devolve_delta(selected_node_id)
		if delta >= 0:
			_ins_cost.text = "Acquired • Devolving refunds +%d MP" % delta
			_btn_devolve.text = "DEVOLVE (+%d)" % delta
		else:
			_ins_cost.text = "Acquired • Suppressing costs %d MP (Virus)" % abs(delta)
			_btn_devolve.text = "SUPPRESS (-%d)" % abs(delta)
		_btn_evolve.disabled = true
		_btn_evolve.text = "ACQUIRED"
		_btn_devolve.disabled = not bool(dv_chk["ok"])
	else:
		_ins_cost.text = "Evolution Cost: %d MP  •  %s" % [cost, "Ready" if bool(ev_chk["ok"]) else str(ev_chk["reason"])]
		_btn_evolve.text = "EVOLVE (-%d MP)" % cost
		_btn_evolve.disabled = not bool(ev_chk["ok"])
		_btn_devolve.text = "DEVOLVE"
		_btn_devolve.disabled = true

	_refresh_stat_preview()


func _refresh_stat_preview() -> void:
	if engine == null:
		return
	var target_id: String = hovered_node_id if hovered_node_id != "" else selected_node_id
	var preview: Dictionary = {}
	if target_id != "" and sim_data.upgrade_by_id.has(target_id):
		var is_owned: bool = engine.state.owned_upgrades.has(target_id)
		preview = engine.preview_node_stats(target_id, is_owned)

	for key in _stat_bars.keys():
		var w: Dictionary = _stat_bars[key]
		var cur_v: float = float(engine.state.stats.get(key, 0.0))
		(w["bar"] as ProgressBar).value = clampf(cur_v, 0.0, 100.0)
		(w["val_lbl"] as Label).text = "%d" % int(round(cur_v))
		var dlbl: Label = w["delta_lbl"]
		if not preview.is_empty():
			var after_v: float = float(preview["after"].get(key, cur_v))
			var diff_v: float = after_v - cur_v
			if absf(diff_v) >= 0.2:
				var sign_s: String = "+" if diff_v > 0.0 else ""
				dlbl.text = "%s%.1f  " % [sign_s, diff_v]
				var good_col: Color = ThemeFactory.COL_EMERALD if diff_v > 0.0 else ThemeFactory.COL_CRIMSON
				if key == "salience":
					good_col = ThemeFactory.COL_AMBER if diff_v > 0.0 else ThemeFactory.COL_EMERALD
				dlbl.add_theme_color_override("font_color", good_col)
			else:
				dlbl.text = ""
		else:
			dlbl.text = ""


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


class _EvolutionGraphCanvas extends Control:
	signal node_selected(node_id: String)
	signal node_hovered(node_id: String)
	signal node_double_clicked(node_id: String)

	var engine: SimEngine
	var category: String = "transmission"
	var nodes: Array = []
	var selected_id: String = ""
	var hovered_id: String = ""
	var _t: float = 0.0
	var _bursts: Array = [] # {id, age}
	var _icon_cache: Dictionary = {}

	func _get_icon(icon_name: String) -> Texture2D:
		if _icon_cache.has(icon_name):
			return _icon_cache[icon_name]
		var path: String = "res://assets/icons/node_%s.png" % icon_name
		var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
		_icon_cache[icon_name] = tex
		return tex

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		set_process(true)

	func bind(sim_engine: SimEngine, cat: String, node_list: Array, sel_id: String) -> void:
		engine = sim_engine
		category = cat
		nodes = node_list
		selected_id = sel_id
		queue_redraw()

	func trigger_purchase_burst(nid: String) -> void:
		_bursts.append({"id": nid, "age": 0.0})

	func _process(delta: float) -> void:
		_t += delta
		var kept: Array = []
		for b in _bursts:
			b["age"] = float(b["age"]) + delta
			if float(b["age"]) < 0.75:
				kept.append(b)
		_bursts = kept
		queue_redraw()

	func _node_pos(n: Dictionary) -> Vector2:
		var p: Array = n["pos"]
		var pad := Vector2(54.0, 48.0)
		var usable := Vector2(maxf(120.0, size.x - pad.x * 2.0), maxf(120.0, size.y - pad.y * 2.0))
		return pad + Vector2(float(p[0]) * usable.x, float(p[1]) * usable.y)

	func _pick_node(pos: Vector2) -> String:
		for n in nodes:
			if _node_pos(n).distance_to(pos) <= 34.0:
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
					if mb.double_click:
						node_double_clicked.emit(hit)
					else:
						selected_id = hit
						node_selected.emit(hit)
						queue_redraw()

	func _draw() -> void:
		if engine == null:
			return
		# Subtle hex-grid scientific background lines
		var grid_col := Color(0.14, 0.24, 0.32, 0.16)
		var step: float = 48.0
		var gx: float = 0.0
		while gx < size.x:
			draw_line(Vector2(gx, 0), Vector2(gx, size.y), grid_col, 1.0)
			gx += step
		var gy: float = 0.0
		while gy < size.y:
			draw_line(Vector2(0, gy), Vector2(size.x, gy), grid_col, 1.0)
			gy += step

		var cat_col: Color = ThemeFactory.COL_AMBER
		if category == "symptoms":
			cat_col = ThemeFactory.COL_CRIMSON
		elif category == "abilities":
			cat_col = ThemeFactory.COL_CYAN

		var by_id: Dictionary = {}
		for n in nodes:
			by_id[str(n["id"])] = n

		# 1. Draw glowing prerequisite connector edges
		for n in nodes:
			var nid: String = str(n["id"])
			var p2: Vector2 = _node_pos(n)
			var owned_dst: bool = engine.state.owned_upgrades.has(nid)
			for pid in n.get("prereqs", []):
				if not by_id.has(str(pid)):
					continue
				var p1: Vector2 = _node_pos(by_id[str(pid)])
				var owned_src: bool = engine.state.owned_upgrades.has(str(pid))
				var lcol: Color = Color(0.20, 0.30, 0.38, 0.45)
				var lw: float = 2.0
				if owned_src and owned_dst:
					lcol = cat_col
					lw = 3.2
				elif owned_src:
					lcol = Color(cat_col.r, cat_col.g, cat_col.b, 0.65)
					lw = 2.4
				draw_line(p1, p2, lcol, lw, true)
				# Animated energy pulse bead traveling along unlocked/active edge
				if owned_src and not bool(GameState.settings.get("reduced_motion", false)):
					var u: float = fmod(_t * 0.45 + float(nid.hash() % 100) * 0.01, 1.0)
					draw_circle(p1.lerp(p2, u), 3.0, Color(1.0, 0.95, 0.85, 0.8))

		# 2. Draw purchase burst shockwaves
		for b in _bursts:
			if not by_id.has(b["id"]):
				continue
			var bp: Vector2 = _node_pos(by_id[b["id"]])
			var frac: float = float(b["age"]) / 0.75
			draw_arc(bp, lerpf(28.0, 74.0, frac), 0.0, TAU, 36, Color(cat_col.r, cat_col.g, cat_col.b, 1.0 - frac), 3.0, true)

		# 3. Draw interconnected branching nodes
		var f_lbl: Font = ThemeFactory.font_display_bold()
		var f_mono: Font = ThemeFactory.font_mono()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))

		for n in nodes:
			var nid: String = str(n["id"])
			var pos: Vector2 = _node_pos(n)
			var owned: bool = engine.state.owned_upgrades.has(nid)
			var mutated: bool = owned and str(engine.state.owned_upgrades[nid].get("origin", "")) == "mutated"
			var can_buy: bool = bool(engine.can_evolve(nid)["ok"])
			var is_sel: bool = (nid == selected_id)
			var is_hov: bool = (nid == hovered_id)
			var only_arch: String = str(n.get("archetype_only", ""))

			var r: float = 28.0 if (is_sel or is_hov) else 25.0
			var fill_c: Color = Color(0.055, 0.095, 0.135, 0.96)
			var ring_c: Color = Color(0.24, 0.34, 0.42, 0.85)

			if owned:
				var base_c: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
				fill_c = Color(base_c.r * 0.32, base_c.g * 0.32, base_c.b * 0.32, 0.98)
				ring_c = base_c
				draw_circle(pos, r + 6.0, Color(base_c.r, base_c.g, base_c.b, 0.22))
			elif can_buy:
				fill_c = Color(0.08, 0.14, 0.19, 0.96)
				ring_c = cat_col.lightened(0.15)
				var pulse_a: float = 0.22 if reduced else (0.14 + 0.16 * (sin(_t * 3.6) * 0.5 + 0.5))
				draw_circle(pos, r + 7.0, Color(cat_col.r, cat_col.g, cat_col.b, pulse_a))

			# Draw hexagon frame for Abilities / Archetype specials, circle for Transmission/Symptoms
			if category == "abilities" or only_arch != "":
				_draw_hex(pos, r, fill_c, ring_c, 2.6 if (owned or is_sel) else 1.8)
			else:
				draw_circle(pos, r, fill_c)
				draw_arc(pos, r, 0.0, TAU, 32, ring_c, 2.6 if (owned or is_sel) else 1.8, true)

			if is_sel:
				draw_arc(pos, r + 5.0, 0.0, TAU, 32, Color.WHITE, 1.8, true)

			# Crisp custom vector-style icon centered inside the node!
			var icon_tex: Texture2D = _get_icon(str(n.get("icon", "dna")))
			var tint_col: Color = Color.WHITE if (owned or can_buy or is_sel) else Color(0.55, 0.66, 0.74, 0.78)
			if icon_tex != null:
				var isz: float = r * 1.15
				draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5), Vector2(isz, isz)), false, tint_col)

			# Short node label + cost/status badge cleanly below node (clear of selection halo)
			var short_txt: String = str(n.get("short", n["name"]))
			var txt_col: Color = Color.WHITE if (owned or can_buy or is_sel) else ThemeFactory.COL_TEXT_MUTED
			draw_string(f_lbl, pos + Vector2(-44, r + 20), short_txt, HORIZONTAL_ALIGNMENT_CENTER, 88, 12, txt_col)

			var cost_txt: String = ""
			var badge_c: Color = ThemeFactory.COL_TEXT_MUTED
			if mutated:
				cost_txt = "MUTATED"
				badge_c = ThemeFactory.COL_VIOLET
			elif owned:
				cost_txt = "OWNED"
				badge_c = ThemeFactory.COL_EMERALD
			else:
				cost_txt = "%d MP" % engine.get_node_cost(nid)
				badge_c = ThemeFactory.COL_AMBER if can_buy else ThemeFactory.COL_TEXT_MUTED
			draw_string(f_mono, pos + Vector2(-38, r + 32), cost_txt, HORIZONTAL_ALIGNMENT_CENTER, 76, 10, badge_c)

	func _draw_hex(center: Vector2, rad: float, fill_c: Color, border_c: Color, w: float) -> void:
		var pts := PackedVector2Array()
		for i in range(6):
			var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
			pts.append(center + Vector2(cos(ang), sin(ang)) * rad)
		draw_colored_polygon(pts, fill_c)
		pts.append(pts[0])
		draw_polyline(pts, border_c, w, true)
