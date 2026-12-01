class_name WorldMapView
extends Control

## High-performance Plague Inc-inspired Real-World Map Renderer for Clade Zero.
## Supports 182 individual countries, organic creeping capillary spread via GPU shader,
## live ambient + infected red airplanes & ships, orange/blue bio-bubbles, and instant hover counters.

signal region_selected(region_id: String)
signal region_hovered(region_id: String)
signal collectible_clicked(collectible_id: int, screen_pos: Vector2)

const MAP_ASPECT: float = 2.0
const MIN_ZOOM: float = 1.0
const MAX_ZOOM: float = 6.5
const SPREAD_W: int = 400
const SPREAD_H: int = 200
const SPREAD_TOTAL: int = 80000

var sim_data: SimData
var sim_state: SimState = null
var _last_bound_state: SimState = null
var _was_snap_mode: bool = false
var playback_snapshot: Dictionary = {}

var map_mode: int = 0
var origin_selection_mode: bool = false
var selected_region_id: String = ""
var hovered_region_id: String = ""
var _mouse_pos: Vector2 = Vector2.ZERO

# Smooth camera state
var cam_center: Vector2 = Vector2(0.51, 0.44)
var target_cam_center: Vector2 = Vector2(0.51, 0.44)
var zoom: float = 1.05
var target_zoom: float = 1.05

var _dragging: bool = false
var _drag_moved: bool = false
var _drag_start: Vector2 = Vector2.ZERO
var _drag_last: Vector2 = Vector2.ZERO
var _time_sec: float = 0.0

# GPU map resources (256x8 RGBAF summary + 400x200 live spatial cellular contagion grid!)
var _map_rect: ColorRect
var _shader_mat: ShaderMaterial
var _state_img: Image
var _state_tex: ImageTexture
var _spread_img: Image
var _spread_tex: ImageTexture
var _spread_id_img: Image
var _spread_id_tex: ImageTexture
var _hit_img: Image
var _hit_w: int = 0
var _hit_h: int = 0

# Live 400x200 weighted spatial cellular contagion buffers
var _grid_rid: PackedInt32Array
var _grid_perm: PackedFloat32Array
var _grid_coast: PackedByteArray
var _grid_inf: PackedFloat32Array
var _grid_dead: PackedFloat32Array
var _grid_cure: PackedFloat32Array
var _grid_flash: PackedFloat32Array
var _scratch_local: PackedInt32Array
var _hot_cells: Dictionary = {}
var _country_cells: Array = []
var _country_inf_rank: Array = []
var _country_cure_rank: Array = []
var _country_entry_built: PackedInt32Array
var _country_last_cov: Array[Vector3] = []

# Ephemeral visual FX + ambient live planes & ships
var _region_flash: Dictionary = {}
var _shockwaves: Array = []
var _border_sparks: Array = [] # {from_uv: Vector2, to_uv: Vector2, age: float, duration: float}
var _case_sparks: Array = []   # {uv: Vector2, age: float, dur: float, is_cure: bool}
var _pop_particles: Array = [] # {pos: Vector2, vel: Vector2, col: Color, age: float, dur: float}
var _float_texts: Array = []
var _ambient_traffic: Array = [] # {from_uv, to_uv, mode, phase, speed, from_id, to_id}


func _ready() -> void:
	sim_data = SimData.get_shared()
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_setup_gpu_map()
	_load_hit_map()
	_init_spatial_grid()
	_init_ambient_traffic()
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

	_state_img = Image.create(256, 8, false, Image.FORMAT_RGBAF)
	_state_img.fill(Color(0, 0, 0, 0))
	_state_tex = ImageTexture.create_from_image(_state_img)
	_shader_mat.set_shader_parameter("state_tex", _state_tex)

	_spread_img = Image.create(SPREAD_W, SPREAD_H, false, Image.FORMAT_RGBA8)
	_spread_img.fill(Color(0, 0, 0, 0))
	_spread_tex = ImageTexture.create_from_image(_spread_img)
	_shader_mat.set_shader_parameter("spread_grid_tex", _spread_tex)

	_spread_id_img = Image.create(SPREAD_W, SPREAD_H, false, Image.FORMAT_R8)
	_spread_id_img.fill(Color(0, 0, 0, 1))
	_spread_id_tex = ImageTexture.create_from_image(_spread_id_img)
	_shader_mat.set_shader_parameter("spread_id_tex", _spread_id_tex)

	_map_rect.material = _shader_mat


func _load_hit_map() -> void:
	var tex: Texture2D = load("res://assets/map/world_hit_id.png")
	if tex != null:
		_hit_img = tex.get_image()
		if _hit_img != null:
			_hit_w = _hit_img.get_width()
			_hit_h = _hit_img.get_height()


func _hash_cell_2d(ix: int, iy: int) -> float:
	var n: int = (ix * 374761393 + iy * 668265263) ^ (ix * 1274126177)
	n = (n ^ (n >> 13)) * 1274126177
	return float((n ^ (n >> 16)) & 0x7fff) / 32767.0


func _sample_perm_noise(u: float, v: float) -> float:
	var sx: float = u * 46.0
	var sy: float = v * 23.0
	var x0: int = int(floor(sx))
	var y0: int = int(floor(sy))
	var fx: float = sx - float(x0)
	var fy: float = sy - float(y0)
	fx = fx * fx * (3.0 - 2.0 * fx)
	fy = fy * fy * (3.0 - 2.0 * fy)
	var n00: float = _hash_cell_2d(x0, y0)
	var n10: float = _hash_cell_2d(x0 + 1, y0)
	var n01: float = _hash_cell_2d(x0, y0 + 1)
	var n11: float = _hash_cell_2d(x0 + 1, y0 + 1)
	var o1: float = lerpf(lerpf(n00, n10, fx), lerpf(n01, n11, fx), fy)

	var sx2: float = u * 112.0 + 17.3
	var sy2: float = v * 56.0 + 9.1
	var x2: int = int(floor(sx2))
	var y2: int = int(floor(sy2))
	var fx2: float = sx2 - float(x2)
	var fy2: float = sy2 - float(y2)
	var m00: float = _hash_cell_2d(x2, y2)
	var m10: float = _hash_cell_2d(x2 + 1, y2)
	var m01: float = _hash_cell_2d(x2, y2 + 1)
	var m11: float = _hash_cell_2d(x2 + 1, y2 + 1)
	var o2: float = lerpf(lerpf(m00, m10, fx2), lerpf(m01, m11, fx2), fy2)

	# Strong anisotropic ridge contrast produces realistic branching urban/coastal tendrils!
	var ridge: float = absf(o1 * 2.0 - 1.0)
	return clampf(0.28 + ridge * 1.18 + o2 * 0.42, 0.26, 1.88)


func _init_spatial_grid() -> void:
	var n_reg: int = sim_data.regions.size()
	_grid_rid = PackedInt32Array()
	_grid_rid.resize(SPREAD_TOTAL)
	_grid_rid.fill(-1)

	_grid_perm = PackedFloat32Array()
	_grid_perm.resize(SPREAD_TOTAL)

	_grid_coast = PackedByteArray()
	_grid_coast.resize(SPREAD_TOTAL)
	_grid_coast.fill(0)

	_grid_inf = PackedFloat32Array()
	_grid_inf.resize(SPREAD_TOTAL)
	_grid_dead = PackedFloat32Array()
	_grid_dead.resize(SPREAD_TOTAL)
	_grid_cure = PackedFloat32Array()
	_grid_cure.resize(SPREAD_TOTAL)
	_grid_flash = PackedFloat32Array()
	_grid_flash.resize(SPREAD_TOTAL)

	_scratch_local = PackedInt32Array()
	_scratch_local.resize(SPREAD_TOTAL)
	_scratch_local.fill(-1)

	_country_cells.clear()
	_country_inf_rank.clear()
	_country_cure_rank.clear()
	_country_last_cov.clear()
	_country_entry_built = PackedInt32Array()
	_country_entry_built.resize(n_reg)
	_country_entry_built.fill(-1)

	var temp_lists: Array = []
	for _i in range(n_reg):
		temp_lists.append([])
		_country_inf_rank.append(PackedFloat32Array())
		_country_cure_rank.append(PackedFloat32Array())
		_country_last_cov.append(Vector3(-1.0, -1.0, -1.0))

	if _hit_img != null and _hit_w > 0 and _hit_h > 0:
		var offsets: Array[Vector2] = [
			Vector2(0.5, 0.5),
			Vector2(0.25, 0.25),
			Vector2(0.75, 0.25),
			Vector2(0.25, 0.75),
			Vector2(0.75, 0.75),
		]
		for y in range(SPREAD_H):
			for x in range(SPREAD_W):
				var cell: int = y * SPREAD_W + x
				var u_c: float = (float(x) + 0.5) / float(SPREAD_W)
				var v_c: float = (float(y) + 0.5) / float(SPREAD_H)
				_grid_perm[cell] = _sample_perm_noise(u_c, v_c)

				var found_rid: int = 0
				for off in offsets:
					var px: int = clampi(int(((float(x) + off.x) / float(SPREAD_W)) * float(_hit_w)), 0, _hit_w - 1)
					var py: int = clampi(int(((float(y) + off.y) / float(SPREAD_H)) * float(_hit_h)), 0, _hit_h - 1)
					var r_int: int = int(round(_hit_img.get_pixel(px, py).r * 255.0))
					if r_int > 0 and r_int <= n_reg:
						found_rid = r_int
						break
				if found_rid > 0:
					var c_idx: int = found_rid - 1
					_grid_rid[cell] = c_idx
					(temp_lists[c_idx] as Array).append(cell)
					_spread_id_img.set_pixel(x, y, Color(float(found_rid) / 255.0, 0.0, 0.0, 1.0))

		# Mark coastal cells (adjacent to ocean -> slightly faster port/coastal diffusion!)
		for y in range(SPREAD_H):
			for x in range(SPREAD_W):
				var cell: int = y * SPREAD_W + x
				if _grid_rid[cell] < 0: continue
				var xl: int = (x - 1 + SPREAD_W) % SPREAD_W
				var xr: int = (x + 1) % SPREAD_W
				var yu: int = maxi(0, y - 1)
				var yd: int = mini(SPREAD_H - 1, y + 1)
				if _grid_rid[y * SPREAD_W + xl] < 0 or _grid_rid[y * SPREAD_W + xr] < 0 or _grid_rid[yu * SPREAD_W + x] < 0 or _grid_rid[yd * SPREAD_W + x] < 0:
					_grid_coast[cell] = 1

	for i in range(n_reg):
		_country_cells.append(PackedInt32Array(temp_lists[i]))

	_spread_id_tex.update(_spread_id_img)


func _reset_spatial_grid() -> void:
	_grid_inf.fill(0.0)
	_grid_dead.fill(0.0)
	_grid_cure.fill(0.0)
	_grid_flash.fill(0.0)
	_hot_cells.clear()
	_case_sparks.clear()
	for i in range(_country_last_cov.size()):
		_country_last_cov[i] = Vector3(-1.0, -1.0, -1.0)
	_country_entry_built.fill(-1)
	if _spread_img != null and _spread_tex != null:
		_spread_img.fill(Color(0, 0, 0, 0))
		_spread_tex.update(_spread_img)


func _build_country_rank(idx: int, seed_uv: Vector2, r_def: Dictionary, is_cure: bool) -> PackedFloat32Array:
	var cells: PackedInt32Array = _country_cells[idx]
	var n: int = cells.size()
	var ranks := PackedFloat32Array()
	if n == 0:
		return ranks
	ranks.resize(n)
	if n == 1:
		ranks[0] = 0.0
		return ranks

	# Populate O(1) cell -> local lookup in reusable scratch buffer
	var seed_x: float = seed_uv.x * float(SPREAD_W) - 0.5
	var seed_y: float = seed_uv.y * float(SPREAD_H) - 0.5
	var start_li: int = 0
	var best_d2: float = 1e18

	# Gather interior urban hubs so contagion naturally races along city corridors before remote backwaters!
	var hubs: Array[Vector2] = []
	for d_arr in r_def.get("districts", []):
		hubs.append(Vector2(float(d_arr[0]) * float(SPREAD_W) - 0.5, float(d_arr[1]) * float(SPREAD_H) - 0.5))

	var dist := PackedInt32Array()
	dist.resize(n)
	dist.fill(9999999)

	for li in range(n):
		var c: int = cells[li]
		_scratch_local[c] = li
		var cx: float = float(c % SPREAD_W)
		var cy: float = float(c / SPREAD_W)
		var dx: float = absf(cx - seed_x)
		if dx > float(SPREAD_W) * 0.5: dx = float(SPREAD_W) - dx
		var dy: float = cy - seed_y
		var d2: float = dx * dx + dy * dy
		if d2 < best_d2:
			best_d2 = d2
			start_li = li

	# Fast O(N) Dial's 128-slot ring bucket Dijkstra for organic multi-tendril cellular propagation!
	const RING_SZ: int = 128
	const RING_MASK: int = 127
	var buckets: Array = []
	buckets.resize(RING_SZ)
	for b in range(RING_SZ):
		buckets[b] = []

	dist[start_li] = 0
	(buckets[0] as Array).append(start_li)
	var cur_cost: int = 0
	var visited_count: int = 0
	var max_cost: int = 1

	var dxs: Array[int] = [-1, 1, 0, 0, -1, 1, -1, 1]
	var dys: Array[int] = [0, 0, -1, 1, -1, -1, 1, 1]
	var dws: Array[float] = [1.0, 1.0, 1.0, 1.0, 1.414, 1.414, 1.414, 1.414]

	while visited_count < n:
		var found_any: bool = false
		for _step in range(RING_SZ):
			var b_arr: Array = buckets[cur_cost & RING_MASK]
			if not b_arr.is_empty():
				found_any = true
				break
			cur_cost += 1

		if not found_any:
			# Disconnected archipelago/exclave (e.g. Japan islands, Indonesia, Alaska/Hawaii):
			# Jump across strait to closest unvisited cell with realistic maritime hop delay!
			var jump_li: int = -1
			var jump_d2: float = 1e18
			for li in range(n):
				if dist[li] < 9999999: continue
				var c: int = cells[li]
				var dx: float = absf(float(c % SPREAD_W) - seed_x)
				if dx > float(SPREAD_W) * 0.5: dx = float(SPREAD_W) - dx
				var dy: float = float(c / SPREAD_W) - seed_y
				var d2: float = dx * dx + dy * dy
				if d2 < jump_d2:
					jump_d2 = d2
					jump_li = li
			if jump_li < 0:
				break
			var hop_cost: int = max_cost + 18
			cur_cost = hop_cost
			dist[jump_li] = hop_cost
			(buckets[hop_cost & RING_MASK] as Array).append(jump_li)

		var q: Array = buckets[cur_cost & RING_MASK]
		while not q.is_empty():
			var u_li: int = int(q.pop_back())
			if dist[u_li] != cur_cost:
				continue
			visited_count += 1
			if cur_cost > max_cost:
				max_cost = cur_cost

			var uc: int = cells[u_li]
			var ux: int = uc % SPREAD_W
			var uy: int = uc / SPREAD_W

			for k in range(8):
				var nx: int = (ux + dxs[k] + SPREAD_W) % SPREAD_W
				var ny: int = uy + dys[k]
				if ny < 0 or ny >= SPREAD_H: continue
				var nc: int = ny * SPREAD_W + nx
				var v_li: int = _scratch_local[nc]
				if v_li < 0: continue

				var perm: float = _grid_perm[nc]
				if is_cure:
					perm = 2.15 - perm # Distinct reverse-corridor sweep for blue Cure wave!
				var w_f: float = dws[k] * perm * 6.5
				if _grid_coast[nc] == 1:
					w_f *= 0.68 # Coastal shipping & dense shoreline corridors advance faster!
				for hpt in hubs:
					if absf(float(nx) - hpt.x) + absf(float(ny) - hpt.y) < 3.5:
						w_f *= 0.60
						break

				var step_c: int = clampi(int(round(w_f)), 1, 28)
				var nd: int = cur_cost + step_c
				if nd < dist[v_li]:
					dist[v_li] = nd
					(buckets[nd & RING_MASK] as Array).append(v_li)
		cur_cost += 1

	# Normalize ranks into [0.0, 1.0] and cleanly reset scratch buffer!
	var inv_max: float = 1.0 / maxf(1.0, float(max_cost))
	for li in range(n):
		var c: int = cells[li]
		_scratch_local[c] = -1
		if li == start_li:
			ranks[li] = 0.0
		else:
			var jitter: float = (_hash_cell_2d(c % SPREAD_W, c / SPREAD_W) - 0.5) * 0.025
			ranks[li] = clampf(float(dist[li]) * inv_max + jitter, 0.004, 1.0)
	return ranks


func _init_ambient_traffic() -> void:
	_ambient_traffic.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = 918273
	# Gather crisp long-haul air & sea pairs so world feels alive with tiny moving planes & ships
	var air_pairs: Array = []
	var sea_pairs: Array = []
	for r_def in sim_data.regions:
		var fid: String = str(r_def["id"])
		var fu := Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
		if bool(r_def["has_air_hub"]) and (r_def["air_links"] as Array).size() >= 3:
			for tid in r_def["air_links"]:
				if fid < str(tid) and sim_data.region_by_id.has(tid):
					var tu := Vector2(float(sim_data.region_by_id[tid]["uv_center"][0]), float(sim_data.region_by_id[tid]["uv_center"][1]))
					if fu.distance_to(tu) > 0.08 and fu.distance_to(tu) < 0.46:
						air_pairs.append([fid, str(tid), fu, tu])
		for tid in r_def["sea_links"]:
			if fid < str(tid) and sim_data.region_by_id.has(tid):
				var tu := Vector2(float(sim_data.region_by_id[tid]["uv_center"][0]), float(sim_data.region_by_id[tid]["uv_center"][1]))
				if fu.distance_to(tu) > 0.05 and fu.distance_to(tu) < 0.36:
					sea_pairs.append([fid, str(tid), fu, tu])

	for i in range(mini(20, air_pairs.size())):
		var p: Array = air_pairs[rng.randi() % air_pairs.size()]
		_ambient_traffic.append({
			"from_id": p[0], "to_id": p[1], "from_uv": p[2], "to_uv": p[3],
			"mode": "air", "phase": rng.randf(), "speed": rng.randf_range(0.055, 0.095),
		})
	for i in range(mini(14, sea_pairs.size())):
		var p: Array = sea_pairs[rng.randi() % sea_pairs.size()]
		_ambient_traffic.append({
			"from_id": p[0], "to_id": p[1], "from_uv": p[2], "to_uv": p[3],
			"mode": "sea", "phase": rng.randf(), "speed": rng.randf_range(0.028, 0.050),
		})


func bind_state(state_ref: SimState) -> void:
	sim_state = state_ref
	playback_snapshot = {}
	_last_bound_state = state_ref
	_was_snap_mode = false
	_reset_spatial_grid()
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
		target_zoom = clampf(0.28 / maxf(0.035, span), 1.8, 4.4)


func reset_camera() -> void:
	target_cam_center = Vector2(0.51, 0.44)
	target_zoom = 1.05


func trigger_arrival_fx(to_id: String, mode: String, from_id: String = "", entry_uv: Vector2 = Vector2(-1.0, -1.0)) -> void:
	if not sim_data.region_by_id.has(to_id):
		return
	_region_flash[to_id] = 1.0
	var c: Array = sim_data.region_by_id[to_id]["uv_center"]
	var dst_uv: Vector2 = entry_uv if entry_uv.x >= 0.0 else Vector2(float(c[0]), float(c[1]))
	var col: Color = ThemeFactory.COL_CRIMSON
	if mode == "spore":
		col = ThemeFactory.COL_EMERALD
	elif mode == "sea":
		col = Color(1.0, 0.36, 0.16)
	_shockwaves.append({
		"uv": dst_uv,
		"color": col,
		"age": 0.0,
		"duration": 1.60,
	})
	if mode == "land" and from_id != "" and sim_data.region_by_id.has(from_id):
		var fc: Array = sim_data.region_by_id[from_id]["uv_center"]
		_border_sparks.append({
			"from_uv": Vector2(float(fc[0]), float(fc[1])),
			"to_uv": dst_uv,
			"age": 0.0,
			"duration": 1.35,
		})


func spawn_float_text(uv: Vector2, text: String, color: Color) -> void:
	_float_texts.append({"uv": uv, "text": text, "color": color, "age": 0.0, "duration": 1.30})
	# Juicy bubble pop particle burst!
	var center: Vector2 = uv_to_screen(uv)
	for i in range(10):
		var ang: float = float(i) * (TAU / 10.0) + randf_range(-0.2, 0.2)
		var spd: float = randf_range(42.0, 95.0)
		_pop_particles.append({
			"pos": center,
			"vel": Vector2(cos(ang), sin(ang)) * spd,
			"col": color,
			"age": 0.0,
			"dur": 0.48,
		})


func _process(delta: float) -> void:
	_time_sec += delta
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var hc: bool = bool(GameState.settings.get("high_contrast", false))

	if is_visible_in_tree() and get_viewport().gui_get_focus_owner() == null:
		var pan_dir := Vector2.ZERO
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): pan_dir.x -= 1.0
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): pan_dir.x += 1.0
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): pan_dir.y -= 1.0
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): pan_dir.y += 1.0
		if pan_dir != Vector2.ZERO:
			var pan_mult: float = clampf(float(GameState.settings.get("camera_pan_speed", 1.0)), 0.4, 2.0)
			target_cam_center += pan_dir.normalized() * (0.44 * pan_mult / zoom) * delta

	var smooth: float = 1.0 if reduced else clampf(delta * 10.5, 0.0, 1.0)
	zoom = lerpf(zoom, target_zoom, smooth)
	_clamp_camera()
	cam_center = cam_center.lerp(target_cam_center, smooth)
	_layout_map_rect()

	# Advance ambient planes & ships
	if not reduced:
		for tr in _ambient_traffic:
			tr["phase"] = fposmod(float(tr["phase"]) + float(tr["speed"]) * delta, 1.0)

	var flash_dirty: bool = false
	for rid in _region_flash.keys().duplicate():
		var v: float = float(_region_flash[rid]) - delta * 0.85
		if v <= 0.0: _region_flash.erase(rid)
		else: _region_flash[rid] = v
		flash_dirty = true

	var next_waves: Array = []
	for sw in _shockwaves:
		sw["age"] = float(sw["age"]) + delta
		if float(sw["age"]) < float(sw["duration"]): next_waves.append(sw)
	_shockwaves = next_waves

	var next_sparks: Array = []
	for bs in _border_sparks:
		bs["age"] = float(bs["age"]) + delta
		if float(bs["age"]) < float(bs["duration"]): next_sparks.append(bs)
	_border_sparks = next_sparks

	var next_case_sparks: Array = []
	for cs in _case_sparks:
		cs["age"] = float(cs["age"]) + delta
		if float(cs["age"]) < float(cs["dur"]): next_case_sparks.append(cs)
	_case_sparks = next_case_sparks

	# Smooth decay of live incandescent cellular frontier flashes (only touches active frontier cells!)
	if not _hot_cells.is_empty() and _spread_img != null and _spread_tex != null:
		var decay: float = delta * (1.8 if reduced else 0.72)
		var to_erase: Array = []
		for cell_k in _hot_cells.keys():
			var cell: int = int(cell_k)
			var fv: float = maxf(0.0, _grid_flash[cell] - decay)
			_grid_flash[cell] = fv
			var cx: int = cell % SPREAD_W
			var cy: int = cell / SPREAD_W
			_spread_img.set_pixel(cx, cy, Color(_grid_inf[cell], _grid_dead[cell], _grid_cure[cell], fv))
			if fv <= 0.008:
				to_erase.append(cell_k)
		for ek in to_erase:
			_hot_cells.erase(ek)
		_spread_tex.update(_spread_img)

	var next_parts: Array = []
	for pt in _pop_particles:
		pt["age"] = float(pt["age"]) + delta
		pt["pos"] = (pt["pos"] as Vector2) + (pt["vel"] as Vector2) * delta
		pt["vel"] = (pt["vel"] as Vector2) * (1.0 - delta * 3.5)
		if float(pt["age"]) < float(pt["dur"]): next_parts.append(pt)
	_pop_particles = next_parts

	var next_floats: Array = []
	for ft in _float_texts:
		ft["age"] = float(ft["age"]) + delta
		if float(ft["age"]) < float(ft["duration"]): next_floats.append(ft)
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
	var vp: Vector2 = size
	if vp.x <= 1.0 or vp.y <= 1.0:
		return Vector2(1600.0, 800.0)
	var by_w: Vector2 = Vector2(vp.x, vp.x / MAP_ASPECT)
	var by_h: Vector2 = Vector2(vp.y * MAP_ASPECT, vp.y)
	return by_w if by_w.y >= vp.y * 0.96 else by_h


func _get_map_draw_rect() -> Rect2:
	var base: Vector2 = _get_base_map_size()
	var scaled: Vector2 = base * zoom
	var top_left: Vector2 = (size * 0.5) - (cam_center * scaled)
	return Rect2(top_left, scaled)


func _layout_map_rect() -> void:
	if _map_rect == null: return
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
			_zoom_at_point(mb.position, 1.20)
			accept_event()
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			_zoom_at_point(mb.position, 1.0 / 1.20)
			accept_event()
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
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
		_mouse_pos = mm.position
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
			if not origin_selection_mode and playback_snapshot.is_empty() and _pick_collectible(mm.position) > 0:
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
			elif hov != "":
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
			else:
				mouse_default_cursor_shape = Control.CURSOR_ARROW


func _zoom_at_point(screen_pt: Vector2, factor: float) -> void:
	var uv_before: Vector2 = screen_to_uv(screen_pt)
	target_zoom = clampf(target_zoom * factor, MIN_ZOOM, MAX_ZOOM)
	var base: Vector2 = _get_base_map_size()
	var new_scaled: Vector2 = base * target_zoom
	var offset_from_center: Vector2 = screen_pt - (size * 0.5)
	target_cam_center = uv_before - Vector2(offset_from_center.x / maxf(1.0, new_scaled.x), offset_from_center.y / maxf(1.0, new_scaled.y))
	_clamp_camera()


func _pick_collectible(screen_pt: Vector2) -> int:
	if sim_state == null:
		return -1
	var best_id: int = -1
	var best_dist: float = 30.0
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

	var suppress_sparks: bool = use_snap
	if sim_state != _last_bound_state or use_snap != _was_snap_mode:
		_last_bound_state = sim_state
		_was_snap_mode = use_snap
		_reset_spatial_grid()
		suppress_sparks = true

	var spread_dirty: bool = false
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))

	for idx in range(sim_data.regions.size()):
		var r_def: Dictionary = sim_data.region_by_index[idx]
		var rid: String = str(r_def["id"])
		var active_r: float = 0.0
		var active_abs: float = 0.0
		var dead_r: float = 0.0
		var rec_r: float = 0.0
		var peak_r: float = 0.0
		var resp: float = 0.0
		var pop: float = maxf(1.0, float(r_def["synthetic_pop"]))
		var entry_di: int = 0

		if use_snap and idx < snap_regs.size():
			var row: Array = snap_regs[idx]
			active_r = float(row[0])
			active_abs = active_r * pop
			dead_r = float(row[1])
			rec_r = float(row[2])
			resp = float(row[3])
			peak_r = maxf(active_r + dead_r + rec_r, 0.0)
		elif sim_state != null and sim_state.regions.has(rid):
			var rs: Dictionary = sim_state.regions[rid]
			pop = maxf(1.0, float(rs["pop"]))
			active_abs = float(rs["active"])
			active_r = active_abs / pop
			dead_r = float(rs["collapsed"]) / pop
			rec_r = float(rs["recovered"]) / pop
			peak_r = float(rs["peak_reach"])
			resp = float(rs["response_level"])
			entry_di = int(rs.get("entry_district", 0))

		var affected_r: float = clampf(active_r + dead_r, 0.0, 1.0)
		var has_cases: bool = (active_abs >= 0.5 or dead_r > 0.0001)
		var log_act: float = 0.0
		if active_abs >= 0.5:
			log_act = clampf(log(1.0 + active_abs) / log(1.0 + pop), 0.04, 1.0)
		elif dead_r > 0.0001:
			log_act = 0.08

		var r0: float = 0.0
		if has_cases:
			if active_abs < 450.0 and dead_r < 0.0001:
				r0 = clampf(0.045 + (active_abs / 450.0) * 0.075, 0.045, 0.12)
			else:
				r0 = clampf(0.11 + pow(affected_r, 0.37) * 1.48, 0.11, 1.62)

		var dead_front: float = 0.0
		if dead_r > 0.002:
			dead_front = clampf(0.03 + pow(dead_r, 0.78) * 1.28, 0.03, 1.55)

		var cure_front: float = 0.0
		if rec_r > 0.002:
			cure_front = clampf(0.06 + pow(rec_r, 0.44) * 1.52, 0.06, 1.62)

		var dot_density: float = 0.0
		if active_abs >= 0.5:
			dot_density = clampf(log(1.0 + active_r * 520.0) / log(521.0) * 0.84 + clampf(log(1.0 + active_abs) / 14.5, 0.0, 0.28), 0.16, 1.0)

		var sel_hov: float = 0.0
		if rid == selected_region_id: sel_hov = 1.0
		elif rid == hovered_region_id: sel_hov = 0.5
		var flash: float = float(_region_flash.get(rid, 0.0))

		var dists: Array = r_def.get("districts", [])
		var fallback_c: Array = r_def["uv_center"]
		var seed0 := Vector2(float(fallback_c[0]), float(fallback_c[1]))
		var cap_uv := seed0
		if not dists.is_empty():
			var clamped_e: int = clampi(entry_di, 0, dists.size() - 1)
			seed0 = Vector2(float(dists[clamped_e][0]), float(dists[clamped_e][1]))
			cap_uv = Vector2(float(dists[0][0]), float(dists[0][1]))

		var is_orig: float = 1.0 if (sim_state != null and rid == sim_state.starting_region_id) else 0.0

		_state_img.set_pixel(idx, 0, Color(active_r, dead_r, rec_r, peak_r))
		_state_img.set_pixel(idx, 1, Color(resp, sel_hov, flash, r0))
		_state_img.set_pixel(idx, 2, Color(seed0.x, seed0.y, 0.05, dead_front))
		_state_img.set_pixel(idx, 3, Color(dot_density, cure_front, log_act, is_orig))

		# === LIVE 400x200 WEIGHTED SPATIAL CELLULAR CONTAGION UPDATE ===
		var inf_cov: float = 0.0
		if has_cases:
			if active_abs < 500.0 and dead_r < 0.0001:
				inf_cov = clampf(0.015 + (active_abs / 500.0) * 0.035, 0.015, 0.05)
			else:
				inf_cov = clampf(0.04 + pow(affected_r, 0.44) * 0.96, 0.04, 1.0)
		var dead_cov: float = 0.0 if dead_r <= 0.001 else clampf(pow(dead_r, 1.15) * 0.96, 0.01, 0.98)
		var cure_cov: float = 0.0 if rec_r <= 0.002 else clampf(0.05 + pow(rec_r, 0.42) * 0.95, 0.05, 1.0)

		var prev_cov: Vector3 = _country_last_cov[idx]
		var cov_delta: float = absf(inf_cov - prev_cov.x) + absf(dead_cov - prev_cov.y) + absf(cure_cov - prev_cov.z)
		if cov_delta > 0.0018 and _spread_img != null:
			_country_last_cov[idx] = Vector3(inf_cov, dead_cov, cure_cov)
			var cells: PackedInt32Array = _country_cells[idx]
			var cn: int = cells.size()
			if cn > 0:
				var need_inf: bool = (inf_cov > 0.001 or dead_cov > 0.001)
				if need_inf and (_country_entry_built[idx] != entry_di or (_country_inf_rank[idx] as PackedFloat32Array).is_empty()):
					_country_inf_rank[idx] = _build_country_rank(idx, seed0, r_def, false)
					_country_entry_built[idx] = entry_di
				if cure_cov > 0.001 and (_country_cure_rank[idx] as PackedFloat32Array).is_empty():
					_country_cure_rank[idx] = _build_country_rank(idx, cap_uv, r_def, true)

				var inf_ranks: PackedFloat32Array = _country_inf_rank[idx]
				var cure_ranks: PackedFloat32Array = _country_cure_rank[idx]
				var has_inf_r: bool = (inf_ranks.size() == cn)
				var has_cure_r: bool = (cure_ranks.size() == cn)
				var allow_fx: bool = (not suppress_sparks and not reduced and prev_cov.x >= 0.0)
				var sparks_added_here: int = 0
				var tick_salt: int = sim_state.tick if sim_state != null else 0

				for li in range(cn):
					var cell: int = cells[li]
					var old_inf: float = _grid_inf[cell]
					var old_cure: float = _grid_cure[cell]
					var ir: float = inf_ranks[li] if has_inf_r else 0.0
					var cr: float = (1.0 - cure_ranks[li]) if has_cure_r else (1.0 - ir)

					var new_inf: float = 0.0
					if inf_cov > 0.001:
						new_inf = clampf((inf_cov - ir + 0.12) / 0.22, 0.0, 1.0)
						if ir <= 0.001:
							new_inf = maxf(new_inf, 0.24 if active_abs < 500.0 else 0.72)

					var new_dead: float = 0.0
					if dead_cov > 0.001:
						new_dead = clampf((dead_cov - ir + 0.08) / 0.17, 0.0, 1.0)

					var new_cure: float = 0.0
					if cure_cov > 0.001:
						new_cure = clampf((cure_cov - cr + 0.12) / 0.21, 0.0, 1.0)

					var fv: float = _grid_flash[cell]
					if allow_fx:
						var cx: int = cell % SPREAD_W
						var cy: int = cell / SPREAD_W
						if old_inf < 0.14 and new_inf >= 0.14 and new_inf < 0.78:
							fv = 1.0
							_hot_cells[cell] = true
							if sparks_added_here < 2 and _case_sparks.size() < 42 and _hash_cell_2d(cx + tick_salt, cy + idx) < 0.08:
								sparks_added_here += 1
								_case_sparks.append({
									"uv": Vector2((float(cx) + 0.5) / float(SPREAD_W), (float(cy) + 0.5) / float(SPREAD_H)),
									"age": 0.0, "dur": 0.52, "is_cure": false,
								})
						elif old_cure < 0.16 and new_cure >= 0.16 and new_cure < 0.78:
							fv = 1.0
							_hot_cells[cell] = true
							if sparks_added_here < 2 and _case_sparks.size() < 42 and _hash_cell_2d(cx + tick_salt, cy + idx * 7) < 0.06:
								sparks_added_here += 1
								_case_sparks.append({
									"uv": Vector2((float(cx) + 0.5) / float(SPREAD_W), (float(cy) + 0.5) / float(SPREAD_H)),
									"age": 0.0, "dur": 0.55, "is_cure": true,
								})
					elif use_snap or prev_cov.x < 0.0:
						# Subtle crisp frontier highlight right at the active advancing rim on jump/snapshot!
						if new_inf > 0.12 and new_inf < 0.56 and dead_cov < 0.85 and cure_cov < 0.45:
							fv = 0.45 * (1.0 - absf(new_inf - 0.34) / 0.24)
						elif new_cure > 0.14 and new_cure < 0.56:
							fv = 0.48 * (1.0 - absf(new_cure - 0.35) / 0.24)
						else:
							fv = 0.0

					_grid_inf[cell] = new_inf
					_grid_dead[cell] = new_dead
					_grid_cure[cell] = new_cure
					_grid_flash[cell] = fv
					_spread_img.set_pixel(cell % SPREAD_W, cell / SPREAD_W, Color(new_inf, new_dead, new_cure, fv))
				spread_dirty = true

	_state_tex.update(_state_img)
	if spread_dirty and _spread_tex != null:
		_spread_tex.update(_spread_img)


func _draw() -> void:
	if sim_data == null:
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var t: float = 0.0 if reduced else _time_sec
	var use_snap: bool = not playback_snapshot.is_empty()

	# 1. Subtle ambient global white airplanes & cargo ships (disabled when ports closed!)
	if not use_snap and not origin_selection_mode and sim_state != null:
		_draw_ambient_traffic()

	# 2. High-detail pinpoint outbreak epicenters, live frontier case sparks, hub markers & border arcs
	if sim_state != null and not use_snap and map_mode == 0:
		if bool(GameState.settings.get("show_port_badges", true)):
			_draw_hub_status_markers()
		_draw_outbreak_epicenters(t)
		_draw_case_sparks()
		_draw_border_sparks()

	# 3. Vivid Crimson Infected Airplanes, Red Cargo Ships, Emerald Spores & Cyan Cure Planes!
	if sim_state != null and not use_snap:
		_draw_infected_transits(t)
		_draw_cure_planes(t)

	# 4. Arrival Shockwaves
	for sw in _shockwaves:
		var p: float = float(sw["age"]) / float(sw["duration"])
		var pos: Vector2 = uv_to_screen(sw["uv"])
		var col: Color = sw["color"]
		var rad: float = lerpf(5.0, 42.0 * clampf(zoom * 0.55, 0.8, 1.5), p)
		draw_arc(pos, rad, 0.0, TAU, 32, Color(col.r, col.g, col.b, (1.0 - p) * 0.90), 2.4, true)
		draw_arc(pos, rad * 0.55, 0.0, TAU, 24, Color(1.0, 0.92, 0.80, (1.0 - p) * 0.65), 1.4, true)

	# 5. Origin Selection Reticle
	if origin_selection_mode and selected_region_id != "" and sim_data.region_by_id.has(selected_region_id):
		var c: Array = sim_data.region_by_id[selected_region_id]["uv_center"]
		var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
		var pr: float = 17.0 + sin(t * 4.5) * 3.0
		draw_arc(pos, pr, 0.0, TAU, 36, ThemeFactory.COL_CRIMSON, 2.4, true)
		draw_arc(pos, pr + 7.0, t * 1.0, t * 1.0 + PI * 1.35, 28, Color.WHITE, 1.5, true)
		draw_circle(pos, 4.5, ThemeFactory.COL_CRIMSON)

	# 6. Zoom-LOD Country Labels
	_draw_country_labels()

	# 7. Tactile Bio-Bubbles (Orange First-Arrival, Amber Mutagen, Blue Cure Flasks)
	if sim_state != null and not origin_selection_mode and not use_snap:
		_draw_collectibles(t)

	# 8. Pop particles & floating "+3" numbers
	for pt in _pop_particles:
		var a: float = 1.0 - (float(pt["age"]) / float(pt["dur"]))
		var c: Color = pt["col"]
		draw_circle(pt["pos"], 3.2 * a, Color(c.r, c.g, c.b, a))

	var f_bold: Font = ThemeFactory.font_display_bold()
	for ft in _float_texts:
		var p: float = float(ft["age"]) / float(ft["duration"])
		var pos: Vector2 = uv_to_screen(ft["uv"]) + Vector2(0.0, -22.0 - p * 36.0)
		var col: Color = ft["color"]
		col.a = 1.0 - pow(p, 1.5)
		draw_string(f_bold, pos + Vector2(-22, 1), str(ft["text"]), HORIZONTAL_ALIGNMENT_CENTER, 48, 19, Color(0, 0, 0, col.a * 0.85))
		draw_string(f_bold, pos + Vector2(-22, 0), str(ft["text"]), HORIZONTAL_ALIGNMENT_CENTER, 48, 19, col)

	# 9. Floating Hover Country Telemetry Card (shows exact Infected count instantaneously!)
	if bool(GameState.settings.get("show_hover_tooltip", true)) and sim_state != null and not use_snap and not origin_selection_mode and hovered_region_id != "" and not _dragging:
		_draw_hover_tooltip()


func _draw_ambient_traffic() -> void:
	for tr in _ambient_traffic:
		var frs: Dictionary = sim_state.regions.get(tr["from_id"], {})
		var trs: Dictionary = sim_state.regions.get(tr["to_id"], {})
		if frs.is_empty() or trs.is_empty():
			continue
		var is_air: bool = (str(tr["mode"]) == "air")
		if is_air and (not bool(frs["air_open"]) or not bool(trs["air_open"])):
			continue
		if not is_air and (not bool(frs["sea_open"]) or not bool(trs["sea_open"])):
			continue
		var p0: Vector2 = uv_to_screen(tr["from_uv"])
		var p2: Vector2 = uv_to_screen(tr["to_uv"])
		var mid: Vector2 = (p0 + p2) * 0.5 + Vector2(0.0, -clampf(p0.distance_to(p2) * 0.18, 10.0, 75.0))
		var u: float = float(tr["phase"])
		var pos: Vector2 = p0.lerp(mid, u).lerp(mid.lerp(p2, u), u)
		var u_prev: float = maxf(0.0, u - 0.03)
		var prev: Vector2 = p0.lerp(mid, u_prev).lerp(mid.lerp(p2, u_prev), u_prev)
		var dir: Vector2 = (pos - prev).normalized()
		if dir == Vector2.ZERO: dir = Vector2.RIGHT
		if is_air:
			_draw_airplane_icon(pos, dir, Color(0.86, 0.92, 0.98, 0.58), 5.2)
		else:
			_draw_ship_icon(pos, dir, Color(0.68, 0.84, 0.94, 0.48), 4.6)


func _draw_hub_status_markers() -> void:
	# Subtle airport / seaport closure indicators (crisp crimson lockdown badges when major ports shut!)
	for r_def in sim_data.regions:
		var tier: int = int(r_def["label_tier"])
		if tier > 1 and zoom < 1.85:
			continue
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if rs.is_empty(): continue
		var air_shut: bool = bool(r_def["has_air_hub"]) and not bool(rs["air_open"])
		var sea_shut: bool = bool(r_def["has_sea_hub"]) and not bool(rs["sea_open"])
		if not air_shut and not sea_shut:
			continue
		var c: Array = r_def["uv_center"]
		var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1]))) + Vector2(0.0, 12.0)
		if pos.x < 10 or pos.x > size.x - 10 or pos.y < 52 or pos.y > size.y - 100:
			continue
		var r: float = 3.8 if tier == 1 else 3.0
		draw_circle(pos, r + 1.2, Color(0.06, 0.08, 0.11, 0.85))
		draw_circle(pos, r, Color(0.92, 0.18, 0.18, 0.88))
		draw_line(pos + Vector2(-r * 0.55, -r * 0.55), pos + Vector2(r * 0.55, r * 0.55), Color.WHITE, 1.1, true)
		draw_line(pos + Vector2(r * 0.55, -r * 0.55), pos + Vector2(-r * 0.55, r * 0.55), Color.WHITE, 1.1, true)


func _draw_case_sparks() -> void:
	for cs in _case_sparks:
		var p: float = clampf(float(cs["age"]) / maxf(0.01, float(cs["dur"])), 0.0, 1.0)
		var pos: Vector2 = uv_to_screen(cs["uv"])
		if pos.x < -10 or pos.x > size.x + 10 or pos.y < -10 or pos.y > size.y + 10:
			continue
		var a: float = (1.0 - p) * (1.0 - p)
		var is_cure: bool = bool(cs["is_cure"])
		var core_col: Color = Color(0.58, 0.98, 1.0, a * 0.92) if is_cure else Color(1.0, 0.28, 0.22, a * 0.94)
		var ring_col: Color = Color(0.22, 0.84, 1.0, a * 0.55) if is_cure else Color(1.0, 0.14, 0.16, a * 0.58)
		draw_arc(pos, lerpf(2.0, 7.5, p), 0.0, TAU, 14, ring_col, 1.1, true)
		draw_circle(pos, lerpf(2.2, 0.9, p), core_col)


func _draw_border_sparks() -> void:
	for bs in _border_sparks:
		var p: float = clampf(float(bs["age"]) / float(bs["duration"]), 0.0, 1.0)
		var a: float = 1.0 - p
		var p0: Vector2 = uv_to_screen(bs["from_uv"])
		var p2: Vector2 = uv_to_screen(bs["to_uv"])
		if p0.distance_to(p2) > size.x * 0.45:
			continue
		var mid: Vector2 = (p0 + p2) * 0.5 + Vector2(0.0, -clampf(p0.distance_to(p2) * 0.14, 4.0, 26.0))
		var pts := PackedVector2Array()
		for s in range(9):
			var u: float = float(s) / 8.0
			pts.append(p0.lerp(mid, u).lerp(mid.lerp(p2, u), u))
		draw_polyline(pts, Color(1.0, 0.24, 0.14, a * 0.72), 2.2, true)
		var head: Vector2 = p0.lerp(mid, p).lerp(mid.lerp(p2, p), p)
		draw_circle(head, 4.2 * a + 1.5, Color(1.0, 0.45, 0.20, a * 0.95))


func _draw_outbreak_epicenters(t: float) -> void:
	for r_def in sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if rs.is_empty(): continue
		var active: float = float(rs["active"])
		if active < 0.5: continue
		var dists: Array = r_def.get("districts", [])
		var e_di: int = int(rs.get("entry_district", 0))
		var c: Array = r_def["uv_center"]
		if not dists.is_empty() and e_di >= 0 and e_di < dists.size():
			c = [dists[e_di][0], dists[e_di][1]]
		var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
		if pos.x < -30 or pos.x > size.x + 30 or pos.y < -30 or pos.y > size.y + 30:
			continue
		var is_orig: bool = (rid == sim_state.starting_region_id)
		var active_r: float = active / maxf(1.0, float(rs["pop"]))

		# Crisp red bio-epicenter beacon right on Patient Zero (=1!) & early border hotspots (fades when Cure dominates!)
		var rec_r: float = float(rs["recovered"]) / maxf(1.0, float(rs["pop"]))
		if is_orig and sim_state.regions_reached <= 14 and rec_r < 0.25:
			var rp: float = fmod(t * 0.62, 1.0)
			draw_arc(pos, lerpf(5.0, 26.0, rp), 0.0, TAU, 28, Color(1.0, 0.18, 0.16, (1.0 - rp) * 0.88), 2.0, true)
			draw_circle(pos, 6.5, Color(1.0, 0.15, 0.14, 0.30))
			draw_circle(pos, 3.6, Color(1.0, 0.30, 0.20, 0.98))
		elif active_r < 0.06 and rec_r < 0.15:
			draw_circle(pos, 5.2, Color(1.0, 0.14, 0.14, 0.30))
			draw_circle(pos, 2.6, Color(1.0, 0.28, 0.20, 0.92))


func _draw_infected_transits(t: float) -> void:
	for arr in sim_state.arrivals:
		var from_def: Dictionary = sim_data.region_by_id.get(arr["from_id"], {})
		var to_def: Dictionary = sim_data.region_by_id.get(arr["to_id"], {})
		if from_def.is_empty() or to_def.is_empty(): continue
		var p0: Vector2 = uv_to_screen(Vector2(float(from_def["uv_center"][0]), float(from_def["uv_center"][1])))
		var p2: Vector2 = uv_to_screen(Vector2(float(to_def["uv_center"][0]), float(to_def["uv_center"][1])))
		var dist: float = p0.distance_to(p2)
		if dist < 3.0: continue
		var mode: String = str(arr["mode"])
		var lift: float = clampf(dist * (0.24 if mode != "land" else 0.08), 8.0, 115.0)
		var p1: Vector2 = (p0 + p2) * 0.5 + Vector2(0.0, -lift)

		var col: Color = Color(1.0, 0.16, 0.18, 1.0)
		if mode == "sea": col = Color(1.0, 0.34, 0.14, 1.0)
		elif mode == "spore": col = Color(0.24, 0.95, 0.56, 1.0)

		var dep: float = float(arr["depart_tick"])
		var arv: float = float(arr["arrive_tick"])
		var prog: float = clampf((float(sim_state.tick) - dep) / maxf(1.0, arv - dep), 0.0, 1.0)

		# Crisp Plague Inc-style curved dashed red route line!
		var segs: int = 16
		for s in range(0, segs, 2):
			var u1: float = float(s) / float(segs)
			var u2: float = float(s + 1) / float(segs)
			var q1: Vector2 = p0.lerp(p1, u1).lerp(p1.lerp(p2, u1), u1)
			var q2: Vector2 = p0.lerp(p1, u2).lerp(p1.lerp(p2, u2), u2)
			draw_line(q1, q2, Color(col.r, col.g, col.b, 0.52), 1.6, true)

		# Glowing trail behind the infected carrier
		var tail_pts := PackedVector2Array()
		var tail_start: float = maxf(0.0, prog - 0.30)
		for s in range(9):
			var u: float = lerpf(tail_start, prog, float(s) / 8.0)
			tail_pts.append(p0.lerp(p1, u).lerp(p1.lerp(p2, u), u))
		if tail_pts.size() >= 2:
			draw_polyline(tail_pts, Color(col.r, col.g, col.b, 0.95), 2.4, true)

		var head: Vector2 = p0.lerp(p1, prog).lerp(p1.lerp(p2, prog), prog)
		var prev_u: float = maxf(0.0, prog - 0.04)
		var prev_pt: Vector2 = p0.lerp(p1, prev_u).lerp(p1.lerp(p2, prev_u), prev_u)
		var dir: Vector2 = (head - prev_pt).normalized()
		if dir == Vector2.ZERO: dir = Vector2.RIGHT

		# Vivid red infected Airplane / Cargo Ship / Spore icon!
		draw_circle(head, 9.5, Color(col.r, col.g, col.b, 0.28))
		if mode == "air":
			_draw_airplane_icon(head, dir, Color(1.0, 0.22, 0.22, 1.0), 8.2)
		elif mode == "sea":
			_draw_ship_icon(head, dir, Color(1.0, 0.36, 0.16, 1.0), 7.5)
		elif mode == "spore":
			draw_circle(head, 4.5 + sin(t * 9.0) * 0.9, Color(0.6, 1.0, 0.78, 0.98))
		else:
			draw_circle(head, 3.8, Color(1.0, 0.22, 0.22, 1.0))


func _draw_cure_planes(t: float) -> void:
	if not sim_state.research_mobilized or sim_state.research_top_contributors.is_empty():
		return
	var lead_id: String = str(sim_state.research_top_contributors[0]["region_id"])
	if not sim_data.region_by_id.has(lead_id): return
	var p_lead: Vector2 = uv_to_screen(Vector2(float(sim_data.region_by_id[lead_id]["uv_center"][0]), float(sim_data.region_by_id[lead_id]["uv_center"][1])))
	var count: int = 8 if sim_state.research_deployed else mini(3, sim_state.research_top_contributors.size())
	var targets: Array = ["usa", "gbr", "deu", "jpn", "chn", "bra", "aus", "zaf", "ind", "fra"]
	for i in range(count):
		var tid: String = str(sim_state.research_top_contributors[i]["region_id"]) if (not sim_state.research_deployed and i < sim_state.research_top_contributors.size()) else targets[i % targets.size()]
		if tid == lead_id or not sim_data.region_by_id.has(tid): continue
		var p_dst: Vector2 = uv_to_screen(Vector2(float(sim_data.region_by_id[tid]["uv_center"][0]), float(sim_data.region_by_id[tid]["uv_center"][1])))
		var dist: float = p_lead.distance_to(p_dst)
		if dist < 24.0: continue
		var mid: Vector2 = (p_lead + p_dst) * 0.5 + Vector2(0.0, -clampf(dist * 0.22, 16.0, 95.0))
		var u: float = fposmod(t * (0.20 if sim_state.research_deployed else 0.11) + float(i) * 0.23, 1.0)
		var pos: Vector2 = p_lead.lerp(mid, u).lerp(mid.lerp(p_dst, u), u)
		var prev_u: float = maxf(0.0, u - 0.03)
		var prev_p: Vector2 = p_lead.lerp(mid, prev_u).lerp(mid.lerp(p_dst, prev_u), prev_u)
		var dir: Vector2 = (pos - prev_p).normalized()
		if dir == Vector2.ZERO: dir = Vector2.RIGHT

		# Crisp dashed surgical-blue Cure flight arc + glowing blue plane!
		if sim_state.research_deployed:
			for s in range(0, 14, 2):
				var a1: float = float(s) / 14.0
				var a2: float = float(s + 1) / 14.0
				draw_line(p_lead.lerp(mid, a1).lerp(mid.lerp(p_dst, a1), a1), p_lead.lerp(mid, a2).lerp(mid.lerp(p_dst, a2), a2), Color(0.22, 0.82, 1.0, 0.42), 1.4, true)
		draw_circle(pos, 8.5, Color(0.18, 0.78, 1.0, 0.28))
		_draw_airplane_icon(pos, dir, Color(0.35, 0.90, 1.0, 0.98), 7.4)


func _draw_airplane_icon(pos: Vector2, dir: Vector2, col: Color, sz: float) -> void:
	var p := Vector2(-dir.y, dir.x)
	# Swept-wing jet silhouette!
	var pts := PackedVector2Array([
		pos + dir * sz * 1.15,
		pos + dir * sz * 0.25 + p * sz * 0.22,
		pos - dir * sz * 0.15 + p * sz * 1.05,
		pos - dir * sz * 0.45 + p * sz * 0.92,
		pos - dir * sz * 0.25 + p * sz * 0.20,
		pos - dir * sz * 0.85 + p * sz * 0.16,
		pos - dir * sz * 1.05 + p * sz * 0.48,
		pos - dir * sz * 1.12,
		pos - dir * sz * 1.05 - p * sz * 0.48,
		pos - dir * sz * 0.85 - p * sz * 0.16,
		pos - dir * sz * 0.25 - p * sz * 0.20,
		pos - dir * sz * 0.45 - p * sz * 0.92,
		pos - dir * sz * 0.15 - p * sz * 1.05,
		pos + dir * sz * 0.25 - p * sz * 0.22,
	])
	draw_colored_polygon(pts, col)


func _draw_ship_icon(pos: Vector2, dir: Vector2, col: Color, sz: float) -> void:
	var p := Vector2(-dir.y, dir.x)
	var hull := PackedVector2Array([
		pos + dir * sz * 1.1,
		pos + dir * sz * 0.35 + p * sz * 0.45,
		pos - dir * sz * 0.95 + p * sz * 0.42,
		pos - dir * sz * 0.95 - p * sz * 0.42,
		pos + dir * sz * 0.35 - p * sz * 0.45,
	])
	draw_colored_polygon(hull, col)


func _draw_collectibles(t: float) -> void:
	var f_bold: Font = ThemeFactory.font_display_bold()
	for c in sim_state.collectibles:
		var uv := Vector2(float(c["uv_x"]), float(c["uv_y"]))
		var pos: Vector2 = uv_to_screen(uv)
		if pos.x < -30 or pos.x > size.x + 30 or pos.y < -30 or pos.y > size.y + 30:
			continue
		var kind: String = str(c["kind"])
		# Iconic Plague Inc Bubble Palette: Fiery Red-Orange (first infection), Amber (DNA/Mutagen), Surgical Blue (Cure)
		var outer_col: Color = Color(1.0, 0.46, 0.12)
		var core_col: Color = Color(0.86, 0.16, 0.10)
		var label_s: String = "+%d" % int(c["value"])
		if kind == "surge":
			outer_col = Color(1.0, 0.66, 0.18)
			core_col = Color(0.82, 0.42, 0.06)
		elif kind == "disruptor":
			outer_col = Color(0.24, 0.80, 1.0)
			core_col = Color(0.08, 0.44, 0.78)
			label_s = "CURE"

		var life_left: float = float(int(c["expire_tick"]) - sim_state.tick) / maxf(1.0, float(int(c["expire_tick"]) - int(c["spawn_tick"])))
		var bob: float = sin(t * 3.6 + float(int(c["id"])) * 1.3) * 3.0
		var p: Vector2 = pos + Vector2(0.0, bob)
		var r: float = 17.5 + sin(t * 4.8 + float(int(c["id"]))) * 1.6

		# Glossy tactile glass bio-bubble (NOT flat wireframe!)
		draw_circle(p, r + 6.0, Color(outer_col.r, outer_col.g, outer_col.b, 0.24))
		draw_circle(p, r, Color(core_col.r, core_col.g, core_col.b, 0.94))
		draw_circle(p + Vector2(-r * 0.26, -r * 0.28), r * 0.34, Color(1.0, 0.96, 0.90, 0.28)) # Specular gloss!
		draw_arc(p, r, -PI * 0.5, -PI * 0.5 + TAU * clampf(life_left, 0.0, 1.0), 32, Color(1.0, 0.96, 0.90, 0.92), 2.5, true)
		draw_arc(p, r + 2.2, 0.0, TAU, 28, Color(outer_col.r, outer_col.g, outer_col.b, 0.75), 1.4, true)
		draw_string(f_bold, p + Vector2(-20, 5), label_s, HORIZONTAL_ALIGNMENT_CENTER, 40, 12 if kind == "disruptor" else 14, Color.WHITE)


func _draw_country_labels() -> void:
	var f_lbl: Font = ThemeFactory.font_body_semi()
	var placed: Array[Rect2] = []
	# Draw in priority order: Selected -> Tier 1 -> Tier 2 -> Tier 3, rejecting overlapping boxes!
	for pass_tier in [0, 1, 2, 3]:
		for r_def in sim_data.regions:
			var rid: String = str(r_def["id"])
			var is_sel: bool = (rid == selected_region_id)
			var is_hov: bool = (rid == hovered_region_id)
			var tier: int = int(r_def["label_tier"])
			if pass_tier == 0:
				if not is_sel: continue
			else:
				if is_sel or is_hov or tier != pass_tier: continue
				if tier == 2 and zoom < 1.85: continue
				if tier >= 3 and zoom < 2.85: continue

			var c: Array = r_def["uv_center"]
			var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
			if pos.x < 16 or pos.x > size.x - 16 or pos.y < 56 or pos.y > size.y - 104:
				continue

			var label_txt: String = str(r_def["name"]).to_upper()
			var fsize: int = 12 if is_sel else (10 if tier == 1 else 9)
			var tsize: Vector2 = f_lbl.get_string_size(label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize)
			var draw_pos: Vector2 = pos + Vector2(-tsize.x * 0.5, 4.0)
			var bbox := Rect2(draw_pos - Vector2(4.0, tsize.y + 2.0), tsize + Vector2(8.0, 5.0))

			if not is_sel:
				var collides: bool = false
				for pr in placed:
					if pr.intersects(bbox):
						collides = true
						break
				if collides:
					continue
			placed.append(bbox)

			if is_sel:
				var pad := Vector2(6.0, 2.5)
				var pill := Rect2(draw_pos - Vector2(pad.x, tsize.y + 1.0), tsize + pad * 2.0 + Vector2(0, 3.0))
				draw_rect(pill, Color(0.08, 0.11, 0.15, 0.92), true)
				draw_rect(pill, Color(0.92, 0.96, 1.0, 0.88), false, 1.2)
				draw_string(f_lbl, draw_pos, label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color.WHITE)
			else:
				draw_string(f_lbl, draw_pos + Vector2(1, 1), label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color(0.04, 0.06, 0.09, 0.85))
				draw_string(f_lbl, draw_pos, label_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, Color(0.96, 0.98, 1.0, 0.86))


func _draw_hover_tooltip() -> void:
	var r_def: Dictionary = sim_data.region_by_id.get(hovered_region_id, {})
	var rs: Dictionary = sim_state.regions.get(hovered_region_id, {})
	if r_def.is_empty() or rs.is_empty():
		return
	var pop: float = maxf(1.0, float(rs["pop"]))
	var inf: float = float(rs["active"])
	var dead: float = float(rs["collapsed"])
	var rec: float = float(rs["recovered"])
	var healthy: float = float(rs["unexposed"])

	var title: String = str(r_def["name"]).to_upper()
	var line1: String = "Infected: %s (%s)" % [FormatUtil.format_exact_short(inf), FormatUtil.format_pct(inf / pop)]
	var line2: String = "Dead: %s  •  Healthy: %s" % [FormatUtil.format_pop(dead), FormatUtil.format_pop(healthy)]
	if rec > 100.0:
		line2 = "Dead: %s  •  Cured: %s" % [FormatUtil.format_pop(dead), FormatUtil.format_pop(rec)]

	var w: float = 238.0
	var h: float = 68.0
	var bx: float = clampf(_mouse_pos.x + 18.0, 12.0, size.x - w - 12.0)
	var by: float = clampf(_mouse_pos.y - h - 12.0, 68.0, size.y - h - 105.0)
	var box := Rect2(bx, by, w, h)

	draw_rect(box, Color(0.075, 0.098, 0.128, 0.94), true)
	var accent: Color = ThemeFactory.COL_CRIMSON if inf >= 0.5 else Color(0.45, 0.56, 0.66)
	draw_rect(Rect2(bx, by, 4.0, h), accent, true)
	draw_rect(box, Color(0.28, 0.36, 0.44, 0.85), false, 1.0)

	var fd: Font = ThemeFactory.font_display_bold()
	var fm: Font = ThemeFactory.font_mono()
	draw_string(fd, Vector2(bx + 12.0, by + 20.0), title, HORIZONTAL_ALIGNMENT_LEFT, w - 18.0, 16, Color.WHITE)
	draw_string(fm, Vector2(bx + 12.0, by + 39.0), line1, HORIZONTAL_ALIGNMENT_LEFT, w - 18.0, 12, Color(1.0, 0.34, 0.32) if inf >= 0.5 else ThemeFactory.COL_TEXT_MUTED)
	draw_string(fm, Vector2(bx + 12.0, by + 56.0), line2, HORIZONTAL_ALIGNMENT_LEFT, w - 18.0, 11, ThemeFactory.COL_TEXT_MUTED)
