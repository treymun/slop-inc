class_name WorldMapView
extends Control

## High-performance interactive World Map Renderer for Clade Zero.
## Renders 4096x2048 Earth relief via GPU shader + animated district hotspots,
## curved international arrival arcs, interactive collectible bubbles, and zoom-aware labels.

signal region_selected(region_id: String)
signal region_hovered(region_id: String)
signal collectible_clicked(collectible_id: int, screen_pos: Vector2)

const MAP_ASPECT: float = 2.0 # 4096 x 2048
const MIN_ZOOM: float = 1.0
const MAX_ZOOM: float = 5.4

var sim_data: SimData
var sim_state: SimState = null
var playback_snapshot: Dictionary = {} # Non-empty when inspecting historical playback

var map_mode: int = 0 # 0=Active, 1=Historical Reach, 2=Response
var origin_selection_mode: bool = false
var selected_region_id: String = ""
var hovered_region_id: String = ""

# Smooth camera state (center in normalized map UV [0..1, 0..1])
var cam_center: Vector2 = Vector2(0.51, 0.44)
var target_cam_center: Vector2 = Vector2(0.51, 0.44)
var zoom: float = 1.06
var target_zoom: float = 1.06

var _dragging: bool = false
var _drag_moved: bool = false
var _drag_start: Vector2 = Vector2.ZERO
var _drag_last: Vector2 = Vector2.ZERO
var _time_sec: float = 0.0

# GPU map resources
var _map_rect: ColorRect
var _shader_mat: ShaderMaterial
var _state_img: Image
var _state_tex: ImageTexture
var _hit_img: Image
var _hit_w: int = 0
var _hit_h: int = 0

# Ephemeral visual FX (arrival shockwaves, floating +MP popups, region arrival flashes)
var _region_flash: Dictionary = {} # region_id -> float 0..1
var _shockwaves: Array = [] # {uv: Vector2, color: Color, age: float, duration: float}
var _float_texts: Array = [] # {uv: Vector2, text: String, color: Color, age: float, duration: float}


func _ready() -> void:
	sim_data = SimData.get_shared()
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_setup_gpu_map()
	_load_hit_map()
	set_process(true)


func _setup_gpu_map() -> void:
	_map_rect = ColorRect.new()
	_map_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map_rect.show_behind_parent = true
	add_child(_map_rect)

	var shader: Shader = load("res://assets/shaders/world_map.gdshader")
	_shader_mat = ShaderMaterial.new()
	_shader_mat.shader = shader
	_shader_mat.set_shader_parameter("base_tex", load("res://assets/map/world_base.png"))
	_shader_mat.set_shader_parameter("region_id_tex", load("res://assets/map/world_region_id.png"))
	_shader_mat.set_shader_parameter("border_mask_tex", load("res://assets/map/world_border_mask.png"))

	_state_img = Image.create(64, 2, false, Image.FORMAT_RGBAF)
	_state_img.fill(Color(0, 0, 0, 0))
	_state_tex = ImageTexture.create_from_image(_state_img)
	_shader_mat.set_shader_parameter("state_tex", _state_tex)
	_map_rect.material = _shader_mat


func _load_hit_map() -> void:
	var tex: Texture2D = load("res://assets/map/world_hit_id.png")
	if tex != null:
		_hit_img = tex.get_image()
		if _hit_img != null:
			_hit_w = _hit_img.get_width()
			_hit_h = _hit_img.get_height()


func bind_state(state_ref: SimState) -> void:
	sim_state = state_ref
	playback_snapshot = {}
	refresh_gpu_state()


func set_playback_snapshot(snap: Dictionary) -> void:
	playback_snapshot = snap
	refresh_gpu_state()


func set_map_mode(mode_idx: int) -> void:
	map_mode = clampi(mode_idx, 0, 2)
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("map_mode", map_mode)
	queue_redraw()


func focus_region(region_id: String, desired_zoom: float = -1.0) -> void:
	if not sim_data.region_by_id.has(region_id):
		return
	var r_def: Dictionary = sim_data.region_by_id[region_id]
	var c: Array = r_def["uv_center"]
	target_cam_center = Vector2(float(c[0]), float(c[1]))
	if desired_zoom > 0.0:
		target_zoom = clampf(desired_zoom, MIN_ZOOM, MAX_ZOOM)
	else:
		var b: Array = r_def["uv_bounds"]
		var span: float = maxf(float(b[2]) - float(b[0]), (float(b[3]) - float(b[1])) * 1.4)
		target_zoom = clampf(0.32 / maxf(0.05, span), 1.6, 3.8)


func reset_camera() -> void:
	target_cam_center = Vector2(0.51, 0.44)
	target_zoom = 1.06


func trigger_arrival_fx(to_id: String, mode: String) -> void:
	if not sim_data.region_by_id.has(to_id):
		return
	_region_flash[to_id] = 1.0
	var c: Array = sim_data.region_by_id[to_id]["uv_center"]
	var col: Color = ThemeFactory.COL_AMBER
	if mode == "spore":
		col = ThemeFactory.COL_EMERALD
	elif mode == "sea":
		col = Color(1.0, 0.45, 0.22)
	elif mode == "land":
		col = ThemeFactory.COL_CRIMSON
	_shockwaves.append({
		"uv": Vector2(float(c[0]), float(c[1])),
		"color": col,
		"age": 0.0,
		"duration": 1.35,
	})


func spawn_float_text(uv: Vector2, text: String, color: Color) -> void:
	_float_texts.append({
		"uv": uv,
		"text": text,
		"color": color,
		"age": 0.0,
		"duration": 1.25,
	})


func _process(delta: float) -> void:
	_time_sec += delta
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var hc: bool = bool(GameState.settings.get("high_contrast", false))

	# Keyboard camera pan (WASD / Arrows) when map has focus or gameplay is active
	if is_visible_in_tree() and get_viewport().gui_get_focus_owner() == null:
		var pan_dir := Vector2.ZERO
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): pan_dir.x -= 1.0
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): pan_dir.x += 1.0
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): pan_dir.y -= 1.0
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): pan_dir.y += 1.0
		if pan_dir != Vector2.ZERO:
			target_cam_center += pan_dir.normalized() * (0.42 / zoom) * delta

	# Smooth camera damping
	var smooth: float = 1.0 if reduced else clampf(delta * 10.5, 0.0, 1.0)
	zoom = lerpf(zoom, target_zoom, smooth)
	_clamp_camera()
	cam_center = cam_center.lerp(target_cam_center, smooth)
	_layout_map_rect()

	# Decay arrival flashes, shockwaves, float texts
	var flash_dirty: bool = false
	for rid in _region_flash.keys().duplicate():
		var v: float = float(_region_flash[rid]) - delta * 0.9
		if v <= 0.0:
			_region_flash.erase(rid)
		else:
			_region_flash[rid] = v
		flash_dirty = true

	var next_waves: Array = []
	for sw in _shockwaves:
		sw["age"] = float(sw["age"]) + delta
		if float(sw["age"]) < float(sw["duration"]):
			next_waves.append(sw)
	_shockwaves = next_waves

	var next_floats: Array = []
	for ft in _float_texts:
		ft["age"] = float(ft["age"]) + delta
		if float(ft["age"]) < float(ft["duration"]):
			next_floats.append(ft)
	_float_texts = next_floats

	if _shader_mat != null:
		_shader_mat.set_shader_parameter("time_sec", _time_sec)
		_shader_mat.set_shader_parameter("high_contrast", 1.0 if hc else 0.0)
		_shader_mat.set_shader_parameter("reduced_motion", 1.0 if reduced else 0.0)
		_shader_mat.set_shader_parameter("zoom_level", zoom)

	if flash_dirty:
		refresh_gpu_state()
	queue_redraw()


func _get_base_map_size() -> Vector2:
	# Fit 2:1 Earth comfortably across viewport width/height
	var vp: Vector2 = size
	if vp.x <= 1.0 or vp.y <= 1.0:
		return Vector2(1600.0, 800.0)
	var by_w: Vector2 = Vector2(vp.x, vp.x / MAP_ASPECT)
	var by_h: Vector2 = Vector2(vp.y * MAP_ASPECT, vp.y)
	# Choose whichever fills the screen generously
	return by_w if by_w.y >= vp.y * 0.96 else by_h


func _get_map_draw_rect() -> Rect2:
	var base: Vector2 = _get_base_map_size()
	var scaled: Vector2 = base * zoom
	var top_left: Vector2 = (size * 0.5) - (cam_center * scaled)
	return Rect2(top_left, scaled)


func _layout_map_rect() -> void:
	if _map_rect == null:
		return
	var r: Rect2 = _get_map_draw_rect()
	_map_rect.position = r.position
	_map_rect.size = r.size


func _clamp_camera() -> void:
	var base: Vector2 = _get_base_map_size()
	var scaled: Vector2 = base * target_zoom
	var half_u: float = minf(0.5, (size.x * 0.5) / maxf(1.0, scaled.x))
	var half_v: float = minf(0.5, (size.y * 0.5) / maxf(1.0, scaled.y))
	target_cam_center.x = clampf(target_cam_center.x, half_u, 1.0 - half_u)
	target_cam_center.y = clampf(target_cam_center.y, half_v, 1.0 - half_v)


func uv_to_screen(uv: Vector2) -> Vector2:
	var r: Rect2 = _get_map_draw_rect()
	return r.position + Vector2(uv.x * r.size.x, uv.y * r.size.y)


func screen_to_uv(pos: Vector2) -> Vector2:
	var r: Rect2 = _get_map_draw_rect()
	return Vector2(
		(pos.x - r.position.x) / maxf(1.0, r.size.x),
		(pos.y - r.position.y) / maxf(1.0, r.size.y)
	)


func pick_region_at_screen(pos: Vector2) -> String:
	if _hit_img == null or _hit_w <= 0:
		return ""
	var uv: Vector2 = screen_to_uv(pos)
	if uv.x < 0.0 or uv.x >= 1.0 or uv.y < 0.0 or uv.y >= 1.0:
		return ""
	var px: int = clampi(int(uv.x * float(_hit_w)), 0, _hit_w - 1)
	var py: int = clampi(int(uv.y * float(_hit_h)), 0, _hit_h - 1)
	var rid_int: int = int(round(_hit_img.get_pixel(px, py).r * 255.0))
	if rid_int <= 0 or rid_int > sim_data.regions.size():
		return ""
	return str(sim_data.region_by_index[rid_int - 1]["id"])


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			_zoom_at_point(mb.position, 1.18)
			accept_event()
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			_zoom_at_point(mb.position, 1.0 / 1.18)
			accept_event()
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				# Check collectibles first (generous clickable radius!)
				if not origin_selection_mode and playback_snapshot.is_empty() and sim_state != null:
					var hit_cid: int = _pick_collectible(mb.position)
					if hit_cid > 0:
						collectible_clicked.emit(hit_cid, mb.position)
						accept_event()
						return
				_dragging = true
				_drag_moved = false
				_drag_start = mb.position
				_drag_last = mb.position
			else:
				if _dragging and not _drag_moved:
					var rid: String = pick_region_at_screen(mb.position)
					selected_region_id = rid
					refresh_gpu_state()
					region_selected.emit(rid)
				_dragging = false
		elif mb.button_index == MOUSE_BUTTON_RIGHT or mb.button_index == MOUSE_BUTTON_MIDDLE:
			_dragging = mb.pressed
			_drag_moved = true
			_drag_last = mb.position

	elif event is InputEventMouseMotion:
		var mm: InputEventMouseMotion = event as InputEventMouseMotion
		if _dragging:
			var delta_px: Vector2 = mm.position - _drag_last
			_drag_last = mm.position
			if mm.position.distance_to(_drag_start) > 6.0:
				_drag_moved = true
			if _drag_moved:
				var scaled: Vector2 = _get_base_map_size() * zoom
				target_cam_center -= Vector2(delta_px.x / maxf(1.0, scaled.x), delta_px.y / maxf(1.0, scaled.y))
				_clamp_camera()
		else:
			var hov: String = pick_region_at_screen(mm.position)
			if hov != hovered_region_id:
				hovered_region_id = hov
				refresh_gpu_state()
				region_hovered.emit(hov)
			# Cursor hint over collectibles
			if not origin_selection_mode and playback_snapshot.is_empty() and _pick_collectible(mm.position) > 0:
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
			elif hov != "":
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
			else:
				mouse_default_cursor_shape = Control.CURSOR_ARROW


func _zoom_at_point(screen_pt: Vector2, factor: float) -> void:
	var uv_before: Vector2 = screen_to_uv(screen_pt)
	target_zoom = clampf(target_zoom * factor, MIN_ZOOM, MAX_ZOOM)
	# Keep cursor anchored on the same map location
	var base: Vector2 = _get_base_map_size()
	var new_scaled: Vector2 = base * target_zoom
	var offset_from_center: Vector2 = screen_pt - (size * 0.5)
	target_cam_center = uv_before - Vector2(offset_from_center.x / maxf(1.0, new_scaled.x), offset_from_center.y / maxf(1.0, new_scaled.y))
	_clamp_camera()


func _pick_collectible(screen_pt: Vector2) -> int:
	if sim_state == null:
		return -1
	var best_id: int = -1
	var best_dist: float = 28.0
	for c in sim_state.collectibles:
		var pos: Vector2 = uv_to_screen(Vector2(float(c["uv_x"]), float(c["uv_y"])))
		var d: float = pos.distance_to(screen_pt)
		if d < best_dist:
			best_dist = d
			best_id = int(c["id"])
	return best_id


func refresh_gpu_state() -> void:
	if _state_img == null or _state_tex == null:
		return
	var use_snap: bool = not playback_snapshot.is_empty()
	var snap_regs: Array = playback_snapshot.get("regions", []) if use_snap else []

	for idx in range(sim_data.regions.size()):
		var r_def: Dictionary = sim_data.region_by_index[idx]
		var rid: String = str(r_def["id"])
		var active_r: float = 0.0
		var col_r: float = 0.0
		var rec_r: float = 0.0
		var peak_r: float = 0.0
		var resp: float = 0.0

		if use_snap and idx < snap_regs.size():
			var row: Array = snap_regs[idx]
			active_r = float(row[0])
			col_r = float(row[1])
			rec_r = float(row[2])
			resp = float(row[3])
			peak_r = maxf(active_r + col_r + rec_r, 0.0)
		elif sim_state != null and sim_state.regions.has(rid):
			var rs: Dictionary = sim_state.regions[rid]
			var pop: float = maxf(1.0, float(rs["pop"]))
			active_r = float(rs["active"]) / pop
			col_r = float(rs["collapsed"]) / pop
			rec_r = float(rs["recovered"]) / pop
			peak_r = float(rs["peak_reach"])
			resp = float(rs["response_level"])

		# Logarithmic visual intensity so even Initial Hotspot (0.001% active) glows unmistakably
		var intensity: float = 0.0
		if active_r > 0.0000001:
			intensity = clampf(log(1.0 + active_r * 900.0) / log(901.0), 0.14, 1.0)

		var sel_hov: float = 0.0
		if rid == selected_region_id:
			sel_hov = 1.0
		elif rid == hovered_region_id:
			sel_hov = 0.5
		var flash: float = float(_region_flash.get(rid, 0.0))

		_state_img.set_pixel(idx, 0, Color(active_r, col_r, rec_r, peak_r))
		_state_img.set_pixel(idx, 1, Color(resp, sel_hov, flash, intensity))

	_state_tex.update(_state_img)


func _draw() -> void:
	if sim_data == null:
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var t: float = 0.0 if reduced else _time_sec
	var use_snap: bool = not playback_snapshot.is_empty()

	# 1. District-level warm glowing clusters & initial hotspot pulsing rings
	if sim_state != null and not use_snap and map_mode == 0:
		_draw_district_hotspots(t)

	# 2. Animated International Arrival Arcs (Air / Sea / Land / Spore)
	if sim_state != null and not use_snap:
		_draw_arrival_arcs(t)

	# 3. Arrival shockwaves
	for sw in _shockwaves:
		var p: float = float(sw["age"]) / float(sw["duration"])
		var pos: Vector2 = uv_to_screen(sw["uv"])
		var col: Color = sw["color"]
		var rad: float = lerpf(6.0, 44.0 * clampf(zoom * 0.6, 0.8, 1.6), p)
		draw_arc(pos, rad, 0.0, TAU, 32, Color(col.r, col.g, col.b, (1.0 - p) * 0.85), 2.4, true)
		draw_arc(pos, rad * 0.62, 0.0, TAU, 24, Color(1.0, 0.95, 0.8, (1.0 - p) * 0.55), 1.4, true)

	# 4. Origin Selection targeting reticle
	if origin_selection_mode and selected_region_id != "" and sim_data.region_by_id.has(selected_region_id):
		var c: Array = sim_data.region_by_id[selected_region_id]["uv_center"]
		var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
		var pulse_r: float = 18.0 + sin(t * 4.0) * 3.5
		draw_arc(pos, pulse_r, 0.0, TAU, 36, ThemeFactory.COL_AMBER, 2.2, true)
		draw_arc(pos, pulse_r + 8.0, t * 0.8, t * 0.8 + PI * 1.4, 28, ThemeFactory.COL_CYAN, 1.6, true)
		draw_circle(pos, 4.5, ThemeFactory.COL_AMBER)

	# 5. Context-sensitive country labels
	_draw_country_labels()

	# 6. Interactive Collectible Map Bubbles (drawn on top of labels for crisp clickability)
	if sim_state != null and not origin_selection_mode and not use_snap:
		_draw_collectibles(t)

	# 7. Floating "+MP" feedback texts
	var f_bold: Font = ThemeFactory.font_display_bold()
	for ft in _float_texts:
		var p: float = float(ft["age"]) / float(ft["duration"])
		var pos: Vector2 = uv_to_screen(ft["uv"]) + Vector2(0.0, -24.0 - p * 34.0)
		var col: Color = ft["color"]
		col.a = 1.0 - pow(p, 1.6)
		var txt: String = str(ft["text"])
		draw_string(f_bold, pos + Vector2(-18, 1), txt, HORIZONTAL_ALIGNMENT_CENTER, 48, 18, Color(0, 0, 0, col.a * 0.8))
		draw_string(f_bold, pos + Vector2(-18, 0), txt, HORIZONTAL_ALIGNMENT_CENTER, 48, 18, col)


func _draw_district_hotspots(t: float) -> void:
	for r_def in sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if rs.is_empty():
			continue
		var active: float = float(rs["active"])
		if active <= 1.0:
			continue
		var districts: Array = r_def["districts"]
		var dh: Array = rs["district_heat"]
		var is_origin: bool = (rid == sim_state.starting_region_id)

		# At world zoom, show primary epicenter + top active districts; at higher zoom, show all active districts
		var max_show: int = districts.size() if zoom >= 1.85 else mini(3, districts.size())
		for i in range(mini(max_show, dh.size())):
			var heat: float = float(dh[i])
			if heat < 0.04:
				continue
			var d: Array = districts[i]
			var pos: Vector2 = uv_to_screen(Vector2(float(d[0]), float(d[1])))
			if pos.x < -30 or pos.x > size.x + 30 or pos.y < -30 or pos.y > size.y + 30:
				continue
			var pulse: float = 1.0 + 0.16 * sin(t * 3.4 + float(i) * 1.1 + float(r_def["index"]))
			var base_r: float = (4.0 + heat * 6.5) * clampf(zoom * 0.55, 0.72, 1.55)
			var core_col: Color = ThemeFactory.COL_AMBER.lerp(ThemeFactory.COL_CRIMSON, clampf(heat * 1.15, 0.0, 1.0))
			# Soft outer thermal halo
			draw_circle(pos, base_r * 1.75 * pulse, Color(core_col.r, core_col.g, core_col.b, 0.16 * heat))
			# Crisp inner bio-node
			draw_circle(pos, base_r * 0.58, Color(1.0, 0.85, 0.45, 0.72 * heat))
			# Origin radar ring in Opening / Local Growth stage so Initial Hotspot is unmistakable!
			if is_origin and i == 0 and sim_state.regions_reached <= 6:
				var ring_p: float = fmod(t * 0.55, 1.0)
				draw_arc(pos, lerpf(8.0, 32.0, ring_p), 0.0, TAU, 28, Color(1.0, 0.68, 0.22, (1.0 - ring_p) * 0.72), 1.8, true)


func _draw_arrival_arcs(t: float) -> void:
	for arr in sim_state.arrivals:
		var from_def: Dictionary = sim_data.region_by_id.get(arr["from_id"], {})
		var to_def: Dictionary = sim_data.region_by_id.get(arr["to_id"], {})
		if from_def.is_empty() or to_def.is_empty():
			continue
		var p0: Vector2 = uv_to_screen(Vector2(float(from_def["uv_center"][0]), float(from_def["uv_center"][1])))
		var p2: Vector2 = uv_to_screen(Vector2(float(to_def["uv_center"][0]), float(to_def["uv_center"][1])))
		var dist: float = p0.distance_to(p2)
		if dist < 4.0:
			continue
		var mid: Vector2 = (p0 + p2) * 0.5
		var lift: float = clampf(dist * 0.24, 14.0, 110.0)
		var p1: Vector2 = mid + Vector2(0.0, -lift)

		var mode: String = str(arr["mode"])
		var col: Color = ThemeFactory.COL_AMBER
		if mode == "sea":
			col = Color(1.0, 0.44, 0.20)
		elif mode == "land":
			col = ThemeFactory.COL_CRIMSON
		elif mode == "spore":
			col = ThemeFactory.COL_EMERALD

		var dep: float = float(arr["depart_tick"])
		var arv: float = float(arr["arrive_tick"])
		var prog: float = clampf((float(sim_state.tick) - dep) / maxf(1.0, arv - dep), 0.0, 1.0)

		# Draw subtle dotted/translucent full trajectory + glowing active head trail
		var pts := PackedVector2Array()
		var steps: int = 18
		for s in range(steps + 1):
			var u: float = float(s) / float(steps)
			var q: Vector2 = p0.lerp(p1, u).lerp(p1.lerp(p2, u), u)
			pts.append(q)
		draw_polyline(pts, Color(col.r, col.g, col.b, 0.24), 1.4, true)

		# Bright trailing segment behind moving marker
		var head_pts := PackedVector2Array()
		var tail_start: float = maxf(0.0, prog - 0.34)
		for s in range(11):
			var u: float = lerpf(tail_start, prog, float(s) / 10.0)
			var q: Vector2 = p0.lerp(p1, u).lerp(p1.lerp(p2, u), u)
			head_pts.append(q)
		if head_pts.size() >= 2:
			draw_polyline(head_pts, Color(col.r, col.g, col.b, 0.88), 2.5, true)

		# Animated directional chevron / spore orb at current progress
		var head: Vector2 = p0.lerp(p1, prog).lerp(p1.lerp(p2, prog), prog)
		var prev_u: float = maxf(0.0, prog - 0.04)
		var prev_pt: Vector2 = p0.lerp(p1, prev_u).lerp(p1.lerp(p2, prev_u), prev_u)
		var dir: Vector2 = (head - prev_pt).normalized()
		if dir == Vector2.ZERO:
			dir = Vector2.RIGHT
		var perp: Vector2 = Vector2(-dir.y, dir.x)

		if mode == "spore":
			var r_sp: float = 4.2 + sin(t * 8.0) * 0.8
			draw_circle(head, r_sp * 1.9, Color(col.r, col.g, col.b, 0.28))
			draw_circle(head, r_sp, Color(0.8, 1.0, 0.9, 0.95))
		else:
			var tri := PackedVector2Array([
				head + dir * 7.5,
				head - dir * 5.0 + perp * 4.5,
				head - dir * 2.5,
				head - dir * 5.0 - perp * 4.5,
			])
			draw_colored_polygon(tri, Color(1.0, 0.94, 0.78, 0.96))
			draw_circle(head, 9.0, Color(col.r, col.g, col.b, 0.26))


func _draw_collectibles(t: float) -> void:
	var f_bold: Font = ThemeFactory.font_display_bold()
	for c in sim_state.collectibles:
		var uv := Vector2(float(c["uv_x"]), float(c["uv_y"]))
		var pos: Vector2 = uv_to_screen(uv)
		if pos.x < -30 or pos.x > size.x + 30 or pos.y < -30 or pos.y > size.y + 30:
			continue
		var kind: String = str(c["kind"])
		var col: Color = ThemeFactory.COL_AMBER
		var glyph: String = "+"
		if kind == "bloom":
			col = ThemeFactory.COL_CRIMSON
			glyph = "!"
		elif kind == "disruptor":
			col = ThemeFactory.COL_CYAN
			glyph = "Rx"

		var life_left: float = float(int(c["expire_tick"]) - sim_state.tick) / maxf(1.0, float(int(c["expire_tick"]) - int(c["spawn_tick"])))
		var bob: float = sin(t * 3.8 + float(int(c["id"])) * 1.3) * 3.5
		var p: Vector2 = pos + Vector2(0.0, bob)
		var pulse_r: float = 16.0 + sin(t * 5.0 + float(int(c["id"]))) * 2.0

		# Outer expanding pulse ring
		var ring_a: float = 0.25 + 0.35 * clampf(life_left, 0.15, 1.0)
		draw_circle(p, pulse_r + 6.5, Color(col.r, col.g, col.b, 0.18))
		draw_circle(p, pulse_r, Color(0.04, 0.08, 0.12, 0.92))
		# Expiry progress arc around rim!
		draw_arc(p, pulse_r, -PI * 0.5, -PI * 0.5 + TAU * clampf(life_left, 0.0, 1.0), 28, col, 2.8, true)
		draw_arc(p, pulse_r - 3.5, 0.0, TAU, 24, Color(col.r, col.g, col.b, ring_a), 1.1, true)

		var val_str: String = "%s%d" % [glyph, int(c["value"])] if kind != "disruptor" else "Rx"
		draw_string(f_bold, p + Vector2(-18, 5), val_str, HORIZONTAL_ALIGNMENT_CENTER, 36, 13, Color(1.0, 0.98, 0.94))


func _draw_country_labels() -> void:
	var f_lbl: Font = ThemeFactory.font_body_semi()
	for r_def in sim_data.regions:
		var rid: String = str(r_def["id"])
		var tier: int = int(r_def["label_tier"])
		var is_sel: bool = (rid == selected_region_id)
		var is_hov: bool = (rid == hovered_region_id)
		if not is_sel and not is_hov:
			if tier == 2 and zoom < 1.55:
				continue
			if tier >= 3 and zoom < 2.25:
				continue
		var c: Array = r_def["uv_center"]
		var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
		if pos.x < 10 or pos.x > size.x - 10 or pos.y < 10 or pos.y > size.y - 10:
			continue

		var label_txt: String = str(r_def["name"]).to_upper()
		var fsize: int = 12 if (is_sel or is_hov) else (11 if tier == 1 else 10)
		var tsize: Vector2 = f_lbl.get_string_size(label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize)
		var draw_pos: Vector2 = pos + Vector2(-tsize.x * 0.5, 16.0)

		if is_sel or is_hov:
			var pad := Vector2(7.0, 3.0)
			var pill := Rect2(draw_pos - Vector2(pad.x, tsize.y + 1.0), tsize + pad * 2.0 + Vector2(0, 3.0))
			var border_c: Color = ThemeFactory.COL_CYAN if is_sel else ThemeFactory.COL_AMBER
			draw_rect(pill, Color(0.03, 0.06, 0.10, 0.88), true)
			draw_rect(pill, border_c, false, 1.2)
			draw_string(f_lbl, draw_pos, label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color.WHITE)
		else:
			var alpha: float = clampf(0.52 + (zoom - 1.0) * 0.18, 0.52, 0.86)
			draw_string(f_lbl, draw_pos + Vector2(1, 1), label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color(0.0, 0.0, 0.0, alpha * 0.85))
			draw_string(f_lbl, draw_pos, label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color(0.76, 0.86, 0.92, alpha))
