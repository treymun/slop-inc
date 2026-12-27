extends Control
## Trait selection, graph layout and reveal effects for EvolutionScreen.
const COL_UNDEATH := Color(0.66, 0.85, 0.29)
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
var _glow_tex: GradientTexture2D = null
# Honeycomb layout: every node of the category (revealed or not) is snapped to a
# pointy-top hex cell once per category/archetype/canvas size.
var _all_nodes: Array = []
var _layout: Dictionary = {} # node_id -> Vector2 cell centre
var _layout_key: String = ""
var _cell_r: float = 34.0
var _grid_origin: Vector2 = Vector2.ZERO
var _grid_cols: int = 0
var _grid_rows: int = 0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	set_process(true)
	mouse_exited.connect(func():
		if hovered_id != "":
			hovered_id = ""
			node_hovered.emit("")
			queue_redraw()
	)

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

## Purchase: DNA motes stream from the counter into the hex (FLOW s), the hex fills with its colour, then the
## burst rings fire and a pulse ripples out along its connections.
const FLOW: float = 0.42

func trigger_purchase_burst(nid: String, from_pt: Vector2 = Vector2(-1, -1)) -> void:
	var calm: bool = bool(GameState.settings.get("reduced_motion", false))
	if calm or GameState.settings.get("reduce_flashing",false): return
	var lead: float = FLOW if from_pt.x >= 0.0 else 0.0
	_bursts.append({"id": nid, "age": -lead, "from": from_pt, "lead": lead})

func trigger_reveal_pop(nid: String) -> void:
	if GameState.settings.get("reduced_motion",false): return
	_reveal_pops[nid] = 0.0

## On opening a tab the revealed hexes pop in as a quick wave from the middle outward.
func cascade_in() -> void:
	if bool(GameState.settings.get("reduced_motion", false)):
		return
	_ensure_layout()
	if visible_nodes.is_empty():
		return
	# delay by distance from the web's own centre, normalised by its spread (robust to the canvas size)
	var ctr := Vector2.ZERO
	for n in visible_nodes:
		ctr += _node_pos(n)
	ctr /= float(visible_nodes.size())
	var far: float = 1.0
	for n in visible_nodes:
		far = maxf(far, _node_pos(n).distance_to(ctr))
	for n in visible_nodes:
		var d: float = clampf(_node_pos(n).distance_to(ctr) / far, 0.0, 1.0)
		_reveal_pops[str(n["id"])] = -0.28 * d   # negative age = still waiting its turn

func _process(delta: float) -> void:
	if not is_visible_in_tree(): return
	if not GameState.settings.get("reduced_motion",false): _t += delta
	var kept: Array = []
	for b in _bursts:
		b["age"] = float(b["age"]) + delta
		if float(b["age"]) < 1.1: kept.append(b)
	_bursts = kept
	for nid in _reveal_pops.keys().duplicate():
		var a: float = float(_reveal_pops[nid]) + delta
		if a >= 0.45: _reveal_pops.erase(nid)
		else: _reveal_pops[nid] = a
	queue_redraw()

# Free (designer) position from the normalized `pos`; only used as the snap target.
func _ideal_pos(n: Dictionary) -> Vector2:
	var p: Array = n["pos"]
	var pad := Vector2(72.0, 44.0)
	var usable := Vector2(maxf(200.0, size.x - pad.x * 2.0), maxf(160.0, size.y - pad.y * 2.0 - 20.0))
	return pad + Vector2(float(p[0]) * usable.x, float(p[1]) * usable.y)

func _cell_center(col: int, row: int) -> Vector2:
	var dx: float = _cell_r * sqrt(3.0)
	var dy: float = _cell_r * 1.5
	var odd: bool = posmod(row, 2) == 1
	return _grid_origin + Vector2(float(col) * dx + (dx * 0.5 if odd else 0.0), float(row) * dy)

func _ensure_layout() -> void:
	if engine == null: return
	var arch: String = str(engine.state.archetype_id)
	var key: String = "%s|%s|%d|%d" % [category, arch, int(size.x), int(size.y)]
	if key == _layout_key: return
	_layout_key = key
	_layout.clear()
	_all_nodes = SimData.get_shared().get_nodes_for_archetype(category, arch)

	# Cell radius ~34px on the 1600x900 canvas, scaling with the canvas.
	_cell_r = clampf(minf(size.x / 46.0, size.y / 22.0), 22.0, 44.0)
	var dx: float = _cell_r * sqrt(3.0)
	var dy: float = _cell_r * 1.5
	_grid_cols = maxi(1, int((size.x - dx * 0.5) / dx))
	_grid_rows = maxi(1, int(size.y / dy))
	_grid_origin = Vector2((size.x - (float(_grid_cols - 1) * dx + dx * 0.5)) * 0.5, (size.y - float(_grid_rows - 1) * dy) * 0.5)

	# Cells a node may occupy: hex + label + cost must stay inside the canvas and clear
	# of the progress hint along the bottom edge.
	var cells: Array = []
	var x_min: float = _cell_r * 1.4
	var x_max: float = size.x - _cell_r * 1.4
	var y_min: float = _cell_r * 1.1
	var y_max: float = size.y - 30.0 - _cell_r * 1.5
	for row in range(_grid_rows):
		for col in range(_grid_cols):
			var c: Vector2 = _cell_center(col, row)
			if c.x >= x_min and c.x <= x_max and c.y >= y_min and c.y <= y_max:
				cells.append(c)

	# Greedy, deterministic (JSON order) snap. Neighbouring cells stay empty so each
	# node's label and cost have the gap below it to themselves; if the nearest cell is
	# taken the node moves to the nearest free one.
	var min_sep: float = _cell_r * 2.2
	var placed: Array = []
	for n in _all_nodes:
		var ideal: Vector2 = _ideal_pos(n)
		var best := Vector2.INF
		var best_d: float = INF
		var fallback := Vector2.INF
		var fallback_d: float = INF
		for c in cells:
			var d2: float = ideal.distance_squared_to(c)
			if d2 >= best_d and d2 >= fallback_d: continue
			var clear: bool = true
			var free: bool = true
			for q in placed:
				var sep: float = (c as Vector2).distance_to(q)
				if sep < 1.0:
					free = false
					clear = false
					break
				if sep < min_sep: clear = false
			if clear and d2 < best_d:
				best_d = d2
				best = c
			if free and d2 < fallback_d:
				fallback_d = d2
				fallback = c
		var chosen: Vector2 = best if best_d < INF else (fallback if fallback_d < INF else ideal)
		placed.append(chosen)
		_layout[str(n["id"])] = chosen

func _node_pos(n: Dictionary) -> Vector2:
	_ensure_layout()
	var nid: String = str(n["id"])
	if _layout.has(nid): return _layout[nid]
	return _ideal_pos(n)

func _node_radius() -> float:
	return _cell_r * 0.86

func _pick_node(pos: Vector2) -> String:
	_ensure_layout()
	var hit_r: float = _node_radius() + 6.0
	for n in visible_nodes:
		if _node_pos(n).distance_to(pos) <= hit_r:
			return str(n["id"])
	return ""

## Keyboard movement favours a nearby node along the indicated axis.
func neighbor(direction: Vector2) -> String:
	if visible_nodes.is_empty(): return ""
	if not engine.data.upgrade_by_id.has(selected_id): return str(visible_nodes[0].id)
	_ensure_layout()
	var here := _node_pos(engine.data.upgrade_by_id[selected_id])
	var best := INF
	var result := ""
	for n in visible_nodes:
		var offset := _node_pos(n)-here
		var advance := offset.dot(direction)
		if advance < 1.: continue
		var cost := offset.length()+2.3*absf(offset.cross(direction))
		if cost < best:
			best = cost
			result = n.id
	return result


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
	elif category == "abilities": cat_col = Color(0.60, 0.66, 0.70)
	elif category == "undeath": cat_col = COL_UNDEATH

	_ensure_layout()
	var node_r: float = _node_radius()

	# Atmosphere: the web sits in a lit specimen dish. A soft glow in the category colour pools
	# around what has evolved, slow motes drift through it, a faint scan line sweeps down, and
	# the category name is watermarked into the floor.
	var reduced_bg: bool = bool(GameState.settings.get("reduced_motion", false))
	var glow_c: Vector2 = size * 0.5
	var owned_pts: Array = []
	for n_o in visible_nodes:
		if engine.state.owned_upgrades.has(str(n_o["id"])):
			owned_pts.append(_node_pos(n_o))
	if not owned_pts.is_empty():
		var acc := Vector2.ZERO
		for q in owned_pts:
			acc += q
		glow_c = glow_c.lerp(acc / float(owned_pts.size()), 0.65)
	var glow_r: float = minf(size.x, size.y) * (0.55 + 0.04 * float(mini(owned_pts.size(), 8)))
	var breathe: float = 1.0 if reduced_bg else (0.9 + 0.1 * sin(_t * 0.6))
	if _glow_tex == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		g.add_point(0.35, Color(1, 1, 1, 0.45))
		_glow_tex = GradientTexture2D.new()
		_glow_tex.gradient = g
		_glow_tex.fill = GradientTexture2D.FILL_RADIAL
		_glow_tex.fill_from = Vector2(0.5, 0.5)
		_glow_tex.fill_to = Vector2(1.0, 0.5)
		_glow_tex.width = 256
		_glow_tex.height = 256
	draw_texture_rect(_glow_tex, Rect2(glow_c - Vector2(glow_r, glow_r), Vector2(glow_r, glow_r) * 2.0), false,
		Color(cat_col.r, cat_col.g, cat_col.b, 0.16 * breathe))
	var f_wm: Font = ThemeFactory.font_display_bold()
	var wm: String = {"transmission": "TRANSMISSION", "symptoms": "SYMPTOMS", "abilities": "ABILITIES", "undeath": "UNDEATH"}.get(category, "")
	var wm_size: int = int(clampf(size.y * 0.2, 60.0, 170.0))
	var wm_w: float = f_wm.get_string_size(wm, HORIZONTAL_ALIGNMENT_LEFT, -1, wm_size).x
	draw_string(f_wm, Vector2(size.x - wm_w - 26.0, size.y - 34.0), wm, HORIZONTAL_ALIGNMENT_LEFT, -1, wm_size,
		Color(cat_col.r, cat_col.g, cat_col.b, 0.017))
	var sk: String = ThemeFactory._skin()
	if sk == "e1919":
		# 1919: a page from a pathologist's casebook. Ruled lines, a margin rule, brass specimen arcs
		var ink := ThemeFactory.COL_BORDER_BRIGHT
		var ry: float = 28.0
		while ry < size.y:
			draw_line(Vector2(0, ry), Vector2(size.x, ry), Color(ink, 0.06), 1.0)
			ry += 28.0
		draw_line(Vector2(54, 0), Vector2(54, size.y), Color(0.62, 0.20, 0.14, 0.20), 1.0)
		draw_line(Vector2(57, 0), Vector2(57, size.y), Color(0.62, 0.20, 0.14, 0.12), 1.0)
		var br_r: float = minf(size.x, size.y) * 0.42
		draw_arc(glow_c, br_r, 0.0, TAU, 72, Color(ink, 0.09), 1.0, true)
		draw_arc(glow_c, br_r * 0.68, 0.0, TAU, 56, Color(ink, 0.06), 1.0, true)
		for tk in range(12):
			var ta: float = float(tk) * TAU / 12.0
			var dv := Vector2(cos(ta), sin(ta))
			draw_line(glow_c + dv * (br_r - 5.0), glow_c + dv * (br_r + 5.0), Color(ink, 0.11), 1.0, true)
		for cx in [18.0, size.x - 18.0]:
			for cy in [18.0, size.y - 18.0]:
				draw_line(Vector2(cx - 7.0, cy), Vector2(cx + 7.0, cy), Color(ink, 0.18), 1.0)
				draw_line(Vector2(cx, cy - 7.0), Vector2(cx, cy + 7.0), Color(ink, 0.18), 1.0)
	elif sk == "e2019":
		# 2019: a newsroom video wall: fine horizontal scan lines, corner broadcast safe brackets
		var sly: float = 0.0
		while sly < size.y:
			draw_line(Vector2(0, sly), Vector2(size.x, sly), Color(0.4, 0.55, 0.9, 0.025), 1.0)
			sly += 4.0
		var bc_c := Color(0.45, 0.65, 1.0, 0.14)
		var m_in: float = 16.0
		var arm: float = 18.0
		draw_line(Vector2(m_in, m_in), Vector2(m_in + arm, m_in), bc_c, 1.4)
		draw_line(Vector2(m_in, m_in), Vector2(m_in, m_in + arm), bc_c, 1.4)
		draw_line(Vector2(size.x - m_in, m_in), Vector2(size.x - m_in - arm, m_in), bc_c, 1.4)
		draw_line(Vector2(size.x - m_in, m_in), Vector2(size.x - m_in, m_in + arm), bc_c, 1.4)
		draw_line(Vector2(m_in, size.y - m_in), Vector2(m_in + arm, size.y - m_in), bc_c, 1.4)
		draw_line(Vector2(m_in, size.y - m_in), Vector2(m_in, size.y - m_in - arm), bc_c, 1.4)
		draw_line(Vector2(size.x - m_in, size.y - m_in), Vector2(size.x - m_in - arm, size.y - m_in), bc_c, 1.4)
		draw_line(Vector2(size.x - m_in, size.y - m_in), Vector2(size.x - m_in, size.y - m_in - arm), bc_c, 1.4)
	else:
		# Modern: lit bio-specimen dish concentric optical refraction rings
		var dish_r: float = minf(size.x, size.y) * 0.44
		draw_arc(glow_c, dish_r, 0.0, TAU, 80, Color(cat_col.r, cat_col.g, cat_col.b, 0.055 * breathe), 1.2, true)
		draw_arc(glow_c, dish_r * 0.68, 0.0, TAU, 64, Color(cat_col.r, cat_col.g, cat_col.b, 0.042 * breathe), 1.0, true)
		draw_arc(glow_c, dish_r * 0.36, 0.0, TAU, 48, Color(1.0, 1.0, 1.0, 0.025 * breathe), 1.0, true)
		var rot_d: float = 0.0 if reduced_bg else (_t * 0.06)
		for tk in range(6):
			var a0: float = rot_d + float(tk) * (TAU / 6.0)
			draw_arc(glow_c, dish_r + 6.0, a0, a0 + 0.16, 8, Color(cat_col.r, cat_col.g, cat_col.b, 0.10), 1.4, true)
	for k in range(38 if sk == "modern" else 0):
		var sx: float = fposmod(float(k) * 0.6180339 + 0.13, 1.0)
		var sy: float = fposmod(float(k) * 0.3819660 + 0.71, 1.0)
		var spd: float = 0.006 + 0.010 * fposmod(float(k) * 0.4142, 1.0)
		var mt: float = 0.0 if reduced_bg else _t
		var mx: float = fposmod(sx + mt * spd * 0.35, 1.0) * size.x
		var my: float = fposmod(sy - mt * spd, 1.0) * size.y
		var mr: float = 0.8 + 1.6 * fposmod(float(k) * 0.7071, 1.0)
		var tw: float = 0.5 + 0.5 * sin(mt * (0.8 + fposmod(float(k) * 0.37, 1.0)) + float(k))
		draw_circle(Vector2(mx, my), mr, Color(cat_col.r, cat_col.g, cat_col.b, 0.05 + 0.10 * tw))
	if not reduced_bg and sk == "e2019":
		var sy2: float = fposmod(_t * 0.07, 1.25) * size.y - size.y * 0.1
		var band: float = 26.0
		var c0 := Color(cat_col.r, cat_col.g, cat_col.b, 0.0)
		var c1 := Color(cat_col.r, cat_col.g, cat_col.b, 0.012)
		draw_polygon(PackedVector2Array([Vector2(0, sy2 - band), Vector2(size.x, sy2 - band), Vector2(size.x, sy2), Vector2(0, sy2)]),
			PackedColorArray([c0, c0, c1, c1]))
		draw_line(Vector2(0, sy2), Vector2(size.x, sy2), Color(cat_col.r, cat_col.g, cat_col.b, 0.022), 1.0)

	# Background honeycomb only around the tree, fading out with distance, so the web sits in
	# a pool of structure instead of a wall-to-wall grid.
	var anchors: Array = []
	for n0 in _all_nodes:
		anchors.append(_node_pos(n0))
	var reach: float = _cell_r * 6.0
	for row in range(-1, _grid_rows + 1):
		for col in range(-1, _grid_cols + 1):
			var cc: Vector2 = _cell_center(col, row)
			var dmin: float = 99999.0
			for ap in anchors:
				dmin = minf(dmin, cc.distance_to(ap))
			var near: float = clampf(1.0 - dmin / reach, 0.0, 1.0)
			var a: float = 0.012 + 0.030 * near * near * (3.0 - 2.0 * near)
			if a > 0.004:
				if sk == "modern":
					draw_circle(cc, 1.4, Color(1, 1, 1, a * 3.2))   # a quiet dot grid, not a honeycomb wall
				elif sk == "e2019":
					_draw_hex(cc, _cell_r - 2.0, Color(0, 0, 0, 0), Color(0.45, 0.62, 1.0, a * 1.4), 1.0)
				else:
					_draw_hex(cc, _cell_r - 2.0, Color(0, 0, 0, 0), Color(ThemeFactory.COL_BORDER_BRIGHT, a * 2.2), 1.0)

	var by_id: Dictionary = {}
	for n in visible_nodes: by_id[str(n["id"])] = n

	# Ghost cells: unrevealed traits show only as faint outlines, so the shape of the
	# tree is readable from turn 1 while names, icons and costs stay hidden.
	var ghost_c := Color(0.925, 0.900, 0.855, 0.10)
	var f_q: Font = ThemeFactory.font_display_bold()
	for n in _all_nodes:
		if by_id.has(str(n["id"])): continue
		var gp: Vector2 = _node_pos(n)
		var near_owned: bool = false
		for pid in n.get("prereqs", []):
			if by_id.has(str(pid)):
				near_owned = true
				# a faint dotted thread toward the trait this one grows from
				var gp0: Vector2 = _node_pos(by_id[str(pid)])
				var gd: Vector2 = gp - gp0
				var gl: float = gd.length()
				var steps: int = int(gl / 9.0)
				for k in range(2, steps - 1):
					draw_circle(gp0 + gd * (float(k) / float(steps)), 1.1, Color(cat_col.r, cat_col.g, cat_col.b, 0.28))
		if near_owned:
			var qa: float = 0.30 + 0.12 * sin(_t * 1.6 + float(abs(str(n["id"]).hash() % 31)))
			_draw_hex(gp, node_r, Color(cat_col.r, cat_col.g, cat_col.b, 0.035), Color(cat_col.r, cat_col.g, cat_col.b, 0.30), 1.2)
			draw_string(f_q, gp + Vector2(-20, node_r * 0.32), "?", HORIZONTAL_ALIGNMENT_CENTER, 40, int(node_r * 0.95), Color(0.925, 0.900, 0.855, qa))
		else:
			_draw_hex(gp, node_r, Color(0.925, 0.900, 0.855, 0.015), ghost_c, 1.2)


	# 1. Draw glowing synaptic connections ONLY between revealed nodes!
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var bead_col: Color = Color(1.0, 0.88, 0.56) if category == "transmission" else (Color(1.0, 0.72, 0.72) if category == "symptoms" else (Color(0.80, 1.0, 0.55) if category == "undeath" else Color(0.76, 0.94, 1.0)))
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
			for s in range(17):
				var u: float = float(s) / 16.0
				pts.append(p1.lerp(ctrl, u).lerp(ctrl.lerp(p2, u), u))

			if owned_src and owned_dst:
				var vessel_b: float = 0.5 if reduced else (0.5 + 0.5 * sin(_t * 1.9 + float(abs(nid.hash() % 41)) * 0.23))
				draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.16 + 0.08 * vessel_b), 7.2 + 1.6 * vessel_b, true)
				draw_polyline(pts, cat_col.lightened(0.08), 2.3, true)
				# Staggered traveling bio-signal beads with fading comet tails
				if not reduced:
					var seed_off: float = float(abs((nid + str(pid)).hash() % 97)) / 97.0
					for bi in range(3):
						var ph: float = fposmod(_t * 0.42 + seed_off + float(bi) / 3.0, 1.0)
						# 3-step fading comet tail behind the bead
						for tk in range(3, 0, -1):
							var tu: float = ph - float(tk) * 0.042
							if tu < 0.0: continue
							var tp: Vector2 = p1.lerp(ctrl, tu).lerp(ctrl.lerp(p2, tu), tu)
							var ta: float = (1.0 - float(tk) / 4.0) * 0.42
							draw_circle(tp, 2.2 - float(tk) * 0.35, Color(bead_col.r, bead_col.g, bead_col.b, ta))
						var pp: Vector2 = p1.lerp(ctrl, ph).lerp(ctrl.lerp(p2, ph), ph)
						draw_circle(pp, 4.4, Color(bead_col.r, bead_col.g, bead_col.b, 0.24))
						draw_circle(pp, 2.0, Color(1.0, 0.98, 0.92, 0.95))
			else:
				var can_buy_end: bool = (owned_src and not owned_dst and bool(engine.can_evolve(nid)["ok"])) \
					or (owned_dst and not owned_src and bool(engine.can_evolve(str(pid))["ok"]))
				if can_buy_end:
					draw_polyline(pts, Color(cat_col.r, cat_col.g, cat_col.b, 0.22), 3.6, true)
					# Marching guide beads flowing toward the affordable hex
					var from_p: Vector2 = p1 if owned_src else p2
					var to_p: Vector2 = p2 if owned_src else p1
					var m_off: float = 0.0 if reduced else fposmod(_t * 0.55, 1.0)
					for k in range(6):
						var mu: float = fposmod((float(k) + m_off) / 6.0, 1.0)
						var mp: Vector2 = from_p.lerp(ctrl, mu).lerp(ctrl.lerp(to_p, mu), mu)
						var ma: float = (0.35 + 0.50 * sin(mu * PI))
						draw_circle(mp, 2.3, Color(cat_col.lightened(0.25).r, cat_col.lightened(0.25).g, cat_col.lightened(0.25).b, ma))
				else:
					for s in range(0, 16, 2):
						draw_line(pts[s], pts[s + 1], Color(cat_col.r, cat_col.g, cat_col.b, 0.42), 1.5, true)

	# 1b. Golden Symptom Combo Bridges (unlocked glowing arcs + faint dotted hint arcs for 1/2 synergies)
	var combo_pills: Array = []
	if category == "symptoms":
		var gold_c: Color = Color(0.86, 0.64, 0.22) if sk == "e1919" else Color(1.0, 0.78, 0.24)
		var gold_hi: Color = Color(0.98, 0.88, 0.54) if sk == "e1919" else Color(1.0, 0.96, 0.74)
		for cdef in SimEngine.SYMPTOM_COMBOS:
			var reqs: Array = cdef.get("reqs", [])
			var in_tab: Array = []
			for rq in reqs:
				var rqs: String = str(rq)
				if by_id.has(rqs):
					in_tab.append(rqs)
			if in_tab.size() != 2 or reqs.size() != 2:
				continue
			var r0: String = str(in_tab[0])
			var r1: String = str(in_tab[1])
			var o0: bool = engine.state.owned_upgrades.has(r0)
			var o1: bool = engine.state.owned_upgrades.has(r1)
			if not o0 and not o1:
				continue
			var cp1: Vector2 = _node_pos(by_id[r0])
			var cp2: Vector2 = _node_pos(by_id[r1])
			var cmid: Vector2 = (cp1 + cp2) * 0.5
			var cdir: Vector2 = cp2 - cp1
			var cdist: float = cdir.length()
			if cdist < 4.0:
				continue
			var cperp: Vector2 = cdir.orthogonal().normalized()
			# Arch outward away from web centre so golden bridges sweep gracefully around the tree
			if (cmid + cperp * 24.0).distance_to(glow_c) < (cmid - cperp * 24.0).distance_to(glow_c):
				cperp = -cperp
			var arch_h: float = clampf(cdist * 0.26, 26.0, 68.0)
			var cctrl: Vector2 = cmid + cperp * arch_h
			var cid: String = str(cdef["id"])
			var unlocked: bool = engine.state.unlocked_combos.has(cid) or (o0 and o1)
			if unlocked:
				var cpts := PackedVector2Array()
				for s in range(25):
					var u: float = float(s) / 24.0
					cpts.append(cp1.lerp(cctrl, u).lerp(cctrl.lerp(cp2, u), u))
				var g_pulse: float = 0.5 if reduced else (0.5 + 0.5 * sin(_t * 2.4 + float(abs(cid.hash() % 23))))
				draw_polyline(cpts, Color(gold_c.r, gold_c.g, gold_c.b, 0.16 + 0.08 * g_pulse), 9.0, true)
				draw_polyline(cpts, Color(gold_c.r, gold_c.g, gold_c.b, 0.78), 2.8, true)
				draw_polyline(cpts, Color(gold_hi.r, gold_hi.g, gold_hi.b, 0.88), 1.2, true)
				if not reduced:
					var s_off: float = float(abs(cid.hash() % 53)) / 53.0
					for bi in range(2):
						var u_f: float = fposmod(_t * 0.36 + s_off + float(bi) * 0.5, 1.0)
						var u_val: float = u_f if bi == 0 else (1.0 - u_f)
						var gp_s: Vector2 = cp1.lerp(cctrl, u_val).lerp(cctrl.lerp(cp2, u_val), u_val)
						draw_circle(gp_s, 5.2, Color(gold_c.r, gold_c.g, gold_c.b, 0.28))
						draw_circle(gp_s, 2.2, Color(1.0, 0.98, 0.86, 0.96))
				var apex: Vector2 = cp1.lerp(cctrl, 0.5).lerp(cctrl.lerp(cp2, 0.5), 0.5)
				combo_pills.append({"name": str(cdef["name"]).to_upper(), "pos": apex, "perp": cperp, "p1": cp1, "ctrl": cctrl, "p2": cp2})
			else:
				# Half-unlocked synergy hint: subtle dotted golden arc teasing the latent combo
				var dots: int = maxi(8, int(cdist / 12.0))
				var hint_a: float = 0.22 if reduced else (0.16 + 0.12 * (0.5 + 0.5 * sin(_t * 2.1 + float(abs(cid.hash() % 19)))))
				for dk in range(1, dots):
					var du: float = float(dk) / float(dots)
					var dp: Vector2 = cp1.lerp(cctrl, du).lerp(cctrl.lerp(cp2, du), du)
					draw_circle(dp, 1.45, Color(gold_c.r, gold_c.g, gold_c.b, hint_a * sin(du * PI)))

	# 2. Purchase: DNA flow, fill, ripple along the links, burst rings
	for b in _bursts:
		if not by_id.has(b["id"]): continue
		var bp: Vector2 = _node_pos(by_id[b["id"]])
		var age: float = float(b["age"])
		var amber := Color(1.0, 0.72, 0.28)
		if age < 0.0:
			# motes of DNA arc from the counter to the hex, the last ones arriving as it fills
			var from_v: Vector2 = b["from"]
			var lead: float = float(b["lead"])
			var ctrl: Vector2 = (from_v + bp) * 0.5 + Vector2(0, -120)
			for k in range(9):
				var u: float = clampf((age + lead) / lead * 1.25 - float(k) * 0.035, 0.0, 1.0)
				if u <= 0.0 or u >= 1.0:
					continue
				var e: float = u * u * (3.0 - 2.0 * u)
				var q: Vector2 = from_v.lerp(ctrl, e).lerp(ctrl.lerp(bp, e), e)
				draw_circle(q, 6.0, Color(amber, 0.18))
				draw_circle(q, 2.6, Color(1.0, 0.92, 0.70, 0.95))
			# the hex fills from the bottom as the DNA arrives
			var fill: float = clampf((age + lead) / lead, 0.0, 1.0)
			if fill > 0.35:
				_draw_hex(bp, node_r * (0.35 + 0.65 * (fill - 0.35) / 0.65), Color(cat_col.r, cat_col.g, cat_col.b, 0.55), Color(0, 0, 0, 0), 0.0)
			continue
		# ripple: a bright pulse runs out along every link to and from this trait, following the same curve the
		# link is drawn on, and each trait it reaches that can now be bought lights up as the pulse arrives
		if age < 0.95:
			var rp: float = clampf(age / 0.6, 0.0, 1.0)
			var bid: String = str(b["id"])
			for n2 in visible_nodes:
				var nid2: String = str(n2["id"])
				var out_link: bool = bid in n2.get("prereqs", [])        # this trait leads on to n2
				var in_link: bool = nid2 in (by_id[bid] as Dictionary).get("prereqs", [])
				if not out_link and not in_link:
					continue
				var src_id: String = bid if out_link else nid2
				var dst_id: String = nid2 if out_link else bid
				var ps: Vector2 = _node_pos(by_id[src_id])
				var pd: Vector2 = _node_pos(by_id[dst_id])
				var bend2: float = 10.0 if ((dst_id.hash() + src_id.hash()) % 2 == 0) else -10.0
				var ctrl2: Vector2 = (ps + pd) * 0.5 + (pd - ps).orthogonal().normalized() * bend2
				var e2: float = 1.0 - pow(1.0 - rp, 2.0)
				if rp < 1.0:
					var seg := PackedVector2Array()
					for k in range(7):
						var uk: float = clampf(e2 - 0.22 * (1.0 - float(k) / 6.0), 0.0, 1.0)
						var uu: float = uk if out_link else 1.0 - uk
						seg.append(ps.lerp(ctrl2, uu).lerp(ctrl2.lerp(pd, uu), uu))
					draw_polyline(seg, Color(1.0, 0.95, 0.85, 0.7 * (1.0 - rp)), 3.0, true)
					draw_circle(seg[6], 4.0 * (1.0 - rp) + 1.5, Color(1.0, 0.97, 0.9, 0.9 * (1.0 - rp)))
				# arrival: a trait this purchase just opened up flashes a ring
				if out_link and age > 0.45 and not engine.state.owned_upgrades.has(nid2) and bool(engine.can_evolve(nid2)["ok"]):
					var fa: float = clampf((age - 0.45) / 0.5, 0.0, 1.0)
					var fe: float = 1.0 - pow(1.0 - fa, 2.0)
					_draw_hex(pd, node_r * lerpf(1.0, 1.55, fe), Color(0, 0, 0, 0), Color(1.0, 0.92, 0.70, 0.85 * (1.0 - fa)), 2.4)
					if fa < 0.3:
						_draw_hex(pd, node_r * 0.98, Color(1.0, 0.95, 0.82, 0.22 * (1.0 - fa / 0.3)), Color(0, 0, 0, 0), 0.0)
		if age >= 0.72:
			continue
		var frac: float = age / 0.72
		_draw_hex(bp, lerpf(node_r * 1.2, node_r * 2.96, frac), Color(0, 0, 0, 0), Color(cat_col.r, cat_col.g, cat_col.b, 1.0 - frac), 3.0)
		# Sparks fly out along the six hex directions and between them
		var ef: float = 1.0 - pow(1.0 - frac, 2.0)
		for k in range(12):
			var ang: float = PI / 6.0 + float(k) * (TAU / 12.0)
			var dirv := Vector2(cos(ang), sin(ang))
			var r0: float = node_r * (1.1 + 1.6 * ef) * (1.0 if k % 2 == 0 else 0.8)
			var r1: float = r0 + node_r * 0.45 * (1.0 - frac)
			draw_line(bp + dirv * r0, bp + dirv * r1, Color(1.0, 0.95, 0.85, 0.9 * (1.0 - frac)), 2.0, true)
		if frac < 0.25:
			_draw_hex(bp, node_r * 1.05, Color(1.0, 0.97, 0.9, 0.35 * (1.0 - frac / 0.25)), Color(0, 0, 0, 0), 0.0)

	# 3. Draw the revealed hex nodes (unrevealed ones are the ghost cells above)
	var f_lbl: Font = ThemeFactory.font_caps()
	var f_mono: Font = ThemeFactory.font_mono()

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
			if float(_reveal_pops[nid]) < 0.0:
				continue   # not its turn yet in the opening wave

		var r: float = (node_r + 2.0 if (is_sel or is_hov) else node_r) * pop_scale
		var fill_c := Color(0.070, 0.070, 0.075, 0.98)
		var rim_c := Color(0.925, 0.900, 0.855, 0.18)
		var rim_w: float = 1.4
		if owned:
			var bc: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
			fill_c = bc.darkened(0.18)
			rim_c = bc.lightened(0.30)
			rim_w = 1.6
		elif can_buy:
			var pa: float = 0.85 if reduced else (0.55 + 0.45 * (sin(_t * 3.5) * 0.5 + 0.5))
			rim_c = Color(cat_col.r, cat_col.g, cat_col.b, pa)
			rim_w = 2.0
		_draw_hex(pos + Vector2(0, 3), r, Color(0, 0, 0, 0.45), Color(0, 0, 0, 0), 0.0)
		if owned:
			# Evolved traits glow softly, like a lit cell
			var gc: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
			_draw_hex(pos, r + 7.0, Color(gc.r, gc.g, gc.b, 0.07), Color(0, 0, 0, 0), 0.0)
			_draw_hex(pos, r + 3.5, Color(gc.r, gc.g, gc.b, 0.10), Color(0, 0, 0, 0), 0.0)
			# Arterial lub-dub double-beat heartbeat aura on lethal Tier-3 symptoms
			var vir: float = float((n.get("effects", {}) as Dictionary).get("virulence", 0.0))
			if category == "symptoms" and vir >= 8.0:
				var cyc: float = fposmod(_t * 1.15 + float(abs(nid.hash() % 29)) * 0.11, 1.0)
				var beat1: float = exp(-pow((cyc - 0.14) / 0.055, 2.0))
				var beat2: float = 0.72 * exp(-pow((cyc - 0.31) / 0.065, 2.0))
				var hb: float = 0.52 if reduced else clampf(beat1 + beat2, 0.0, 1.0)
				var art_c: Color = ThemeFactory.cb_color(Color(1.0, 0.22, 0.24), Color(1.0, 0.46, 0.18))
				_draw_hex(pos, r + 8.5 + hb * 7.5, Color(art_c.r, art_c.g, art_c.b, 0.05 + hb * 0.14), Color(0, 0, 0, 0), 0.0)
				_draw_hex(pos, r + 4.2 + hb * 3.8, Color(0, 0, 0, 0), Color(art_c.r, art_c.g, art_c.b, 0.28 + hb * 0.54), 1.6)
		_draw_hex(pos, r, fill_c, rim_c, rim_w)
		if owned:
			# Lit cell: a lighter upper face and a darker lower face give the hex some depth
			var bc2: Color = ThemeFactory.COL_VIOLET if mutated else cat_col
			_draw_hex_half(pos, r - 2.0, Color(bc2.lightened(0.22).r, bc2.lightened(0.22).g, bc2.lightened(0.22).b, 0.55), true)
			_draw_hex_half(pos, r - 2.0, Color(0, 0, 0, 0.18), false)
			_draw_hex(pos, r - 4.0, Color(0, 0, 0, 0), Color(1, 1, 1, 0.20), 1.0)
		elif can_buy:
			# Affordable: a faint inner fill so it reads as "ready"
			_draw_hex(pos, r - 3.0, Color(cat_col.r, cat_col.g, cat_col.b, 0.10), Color(0, 0, 0, 0), 0.0)
		if is_sel:
			_draw_hex(pos, r + 5.0, Color(0, 0, 0, 0), ThemeFactory.COL_BONE, 1.4)
		elif is_hov:
			_draw_hex(pos, r + 5.0, Color(0, 0, 0, 0), Color(0.925, 0.900, 0.855, 0.35), 1.0)

		var icon_tex: Texture2D = _get_icon(str(n.get("icon", "dna")))
		var tint_col: Color = Color(1.0, 0.98, 0.95) if (owned or can_buy or is_sel) else Color(0.60, 0.58, 0.54, 0.70)
		if icon_tex != null:
			var isz: float = r * 1.22
			if owned:
				# A soft dark drop shadow keeps the white glyph crisp on the red fill
				draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5) + Vector2(1.5, 2.0), Vector2(isz, isz)), false, Color(0, 0, 0, 0.35))
			draw_texture_rect(icon_tex, Rect2(pos - Vector2(isz * 0.5, isz * 0.5), Vector2(isz, isz)), false, tint_col)

		var short_txt: String = str(n.get("short", n["name"])).to_upper()
		var fs := 12 if size.x >= 1400 else 11
		var lw: float = f_lbl.get_string_size(short_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var sub_s: String = "MUTATED" if mutated else ("" if owned else "%d DNA" % engine.get_node_cost(nid))
		var plate_h: float = 17.0 if sub_s == "" else 30.0
		var plate_w: float = maxf(lw, 40.0 if sub_s != "" else 0.0) + 12.0
		draw_rect(Rect2(pos.x - plate_w * 0.5, pos.y + r + 5.0, plate_w, plate_h), Color(0.03, 0.035, 0.045, 0.72))
		if owned:
			draw_rect(Rect2(pos.x - plate_w * 0.5, pos.y + r + 5.0, plate_w, 1.5), Color(ThemeFactory.COL_VIOLET if mutated else cat_col, 0.9))
		draw_string(f_lbl, pos + Vector2(-60, r + 18), short_txt, HORIZONTAL_ALIGNMENT_CENTER, 120, fs, ThemeFactory.COL_BONE if (owned or can_buy or is_sel) else ThemeFactory.COL_TEXT_MUTED)
		if mutated:
			draw_string(f_mono, pos + Vector2(-34, r + 31), "MUTATED", HORIZONTAL_ALIGNMENT_CENTER, 68, 11, ThemeFactory.COL_VIOLET)
		elif not owned:
			draw_string(f_mono, pos + Vector2(-30, r + 31), sub_s, HORIZONTAL_ALIGNMENT_CENTER, 60, 11, ThemeFactory.COL_AMBER if can_buy else ThemeFactory.COL_TEXT_MUTED)

	# 4. Golden Symptom Combo name pills placed cleanly away from hex nodes & plates
	if not combo_pills.is_empty():
		var pill_bg: Color = Color(0.14, 0.10, 0.05, 0.94) if sk == "e1919" else Color(0.05, 0.04, 0.02, 0.90)
		var pill_bd: Color = Color(0.84, 0.62, 0.22, 0.92) if sk == "e1919" else Color(1.0, 0.80, 0.26, 0.92)
		var pill_tx: Color = Color(0.98, 0.88, 0.56, 0.98) if sk == "e1919" else Color(1.0, 0.94, 0.68, 0.98)
		var placed_pills: Array[Rect2] = []
		for cp in combo_pills:
			var cname: String = str(cp["name"])
			var tw_c: float = f_lbl.get_string_size(cname, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
			var pw_c: float = tw_c + 22.0
			var ph_c: float = 17.0
			var base_p: Vector2 = cp["pos"] as Vector2
			var cperp: Vector2 = cp["perp"] as Vector2
			var bp1: Vector2 = cp["p1"] as Vector2
			var bctrl: Vector2 = cp["ctrl"] as Vector2
			var bp2: Vector2 = cp["p2"] as Vector2
			var chosen_p: Vector2 = base_p
			var anchor_p: Vector2 = base_p
			var best_score: float = INF
			for u_cand in [0.50, 0.36, 0.64, 0.28, 0.72]:
				var arc_pt: Vector2 = bp1.lerp(bctrl, u_cand).lerp(bctrl.lerp(bp2, u_cand), u_cand)
				for off_p in [0.0, 18.0, -18.0, 34.0, -34.0, 52.0, -52.0]:
					var cand: Vector2 = arc_pt + cperp * off_p
					cand.x = clampf(cand.x, pw_c * 0.5 + 10.0, size.x - pw_c * 0.5 - 10.0)
					cand.y = clampf(cand.y, ph_c * 0.5 + 10.0, size.y - ph_c * 0.5 - 30.0)
					var crect := Rect2(cand.x - pw_c * 0.5, cand.y - ph_c * 0.5, pw_c, ph_c)
					var pen: float = absf(u_cand - 0.5) * 28.0 + absf(off_p) * 0.6
					for vn in visible_nodes:
						var np: Vector2 = _node_pos(vn)
						var vtxt: String = str(vn.get("short", vn["name"])).to_upper()
						var hw_n: float = maxf(node_r + 6.0, f_lbl.get_string_size(vtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x * 0.5 + 10.0)
						var nbox := Rect2(np.x - hw_n, np.y - node_r - 3.0, hw_n * 2.0, node_r * 2.0 + 36.0)
						var inter: Rect2 = crect.intersection(nbox)
						if inter.has_area():
							pen += 10000.0 + inter.get_area() * 4.0
					for pr in placed_pills:
						var inter2: Rect2 = crect.intersection(pr.grow(4.0))
						if inter2.has_area():
							pen += 10000.0 + inter2.get_area() * 4.0
					if pen < best_score:
						best_score = pen
						chosen_p = cand
						anchor_p = arc_pt
			var pbox := Rect2(chosen_p.x - pw_c * 0.5, chosen_p.y - ph_c * 0.5, pw_c, ph_c)
			placed_pills.append(pbox)
			# Tiny connector dot if the pill nudged away from the arc
			if chosen_p.distance_to(anchor_p) > 8.0:
				draw_line(anchor_p, chosen_p, Color(pill_bd.r, pill_bd.g, pill_bd.b, 0.42), 1.0, true)
				draw_circle(anchor_p, 2.0, pill_bd)
			draw_rect(Rect2(pbox.position + Vector2(1.0, 2.0), pbox.size), Color(0, 0, 0, 0.55), true)
			draw_rect(pbox, pill_bg, true)
			draw_rect(pbox, pill_bd, false, 1.2)
			# Miniature golden diamond star on the left of the combo pill
			var dc := Vector2(pbox.position.x + 8.0, chosen_p.y)
			var diam := PackedVector2Array([dc + Vector2(0, -3.5), dc + Vector2(3.5, 0), dc + Vector2(0, 3.5), dc + Vector2(-3.5, 0)])
			draw_colored_polygon(diam, pill_bd)
			draw_string(f_lbl, Vector2(pbox.position.x + 15.0, chosen_p.y + 3.5), cname, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, pill_tx)

	# Subtle progressive discovery indicator in bottom-right corner
	var noun: String = {"transmission": "transmission", "symptoms": "symptom", "abilities": "ability", "undeath": "undeath"}.get(category, category)
	var hint_s: String = "%d of %d %s traits   ·   Arrows to select   ·   Enter to evolve   ·   Shift + Enter to remove   ·   Tab to switch" % [visible_nodes.size(), total_cat_count, noun]
	draw_string(ThemeFactory.font_body(), Vector2(18.0, size.y - 14.0), hint_s, HORIZONTAL_ALIGNMENT_LEFT, size.x - 28.0, 14, Color(0.78, 0.76, 0.72, 0.9))

func _draw_hex_half(center: Vector2, rad: float, fill_c: Color, upper: bool) -> void:
	# Upper or lower half of a pointy-top hex (split along the horizontal through the centre)
	var pts := PackedVector2Array()
	var angs: Array = [-PI / 6.0, -PI / 2.0, -5.0 * PI / 6.0] if upper else [PI / 6.0, PI / 2.0, 5.0 * PI / 6.0]
	pts.append(center + Vector2(rad * cos(PI / 6.0), 0.0))
	for a in angs:
		pts.append(center + Vector2(cos(a), sin(a)) * rad)
	pts.append(center - Vector2(rad * cos(PI / 6.0), 0.0))
	draw_colored_polygon(pts, fill_c)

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
