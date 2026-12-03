class_name GlobeView
extends Control

## 3D globe presentation of the live world map.
## The WorldMapView shader renders into an offscreen SubViewport; a sphere samples that texture, so every
## infection / death / Cure / cloud effect appears on the globe unchanged. Drag to rotate, wheel to zoom,
## click countries and bubbles exactly as on the flat map (events are re-emitted through the map view).

const MAP_W: int = 3072
const MAP_H: int = 1536
const LAT_MAX: float = 82.5
const LAT_SPAN: float = 139.0

var map_view: WorldMapView
var active: bool = false

var _map_vp: SubViewport
var _map_rect: ColorRect
var _container: SubViewportContainer
var _vp3d: SubViewport
var _cam: Camera3D
var _globe: Node3D
var _sphere_mat: ShaderMaterial
var _atmo_mat: ShaderMaterial
var _stars: ColorRect
var _era_ow: float = -1.0   # old_world of the era the globe was last tinted for

var _yaw: float = 0.0
var _pitch: float = 0.3
var _dist: float = 3.1
var _t_yaw: float = 0.0
var _t_pitch: float = 0.3
var _t_dist: float = 3.1
var _dragging: bool = false
var _drag_moved: bool = false
var _drag_start: Vector2 = Vector2.ZERO
var _last_input_t: float = 0.0
var _time: float = 0.0

# Main-menu presentation (set_cinematic): a slow turn with the night side kept toward the camera, framed off
# centre, no labels / bubbles / in-flight arcs, no input
var cinematic: bool = false
var show_labels: bool = true
var screen_shift: float = 0.0   # fraction of the width the globe is moved right (the 3D view is offset, not cropped)
const CINE_SPIN: float = 0.012  # rad/s: one turn in about nine minutes
var _off: Vector2 = Vector2.ZERO
var _fx_pops: Array = []        # {cid: int, pos: Vector2, text: String, col: Color, age: float, dur: float}
# Modern day: a couple of satellite orbits around the globe [radius, inclination, node (deg), seconds per orbit]
const ORBITS: Array = [[1.16, 51.6, 30.0, 70.0], [1.30, 97.5, -65.0, 95.0]]


func setup(mv: WorldMapView) -> void:
	map_view = mv
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	visible = false

	_stars = ColorRect.new()
	_stars.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stars.show_behind_parent = true # overlays in _draw() must sit on top of the globe
	var star_sh := Shader.new()
	star_sh.code = """shader_type canvas_item;
uniform float reduced = 0.0;
uniform float globe_r = 0.45;
uniform float aspect = 1.78;
uniform vec2 centre = vec2(0.5); // the globe's centre on screen (moved right on the main menu)
uniform float old_world = 0.0; // 1919: the air glows a warm, faded brown like the rest of the old map, not blue
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
// one layer of round stars on a jittered grid: cell size, density, brightness
vec3 stars(vec2 fc, float cell, float dens, float bright, float t){
	vec2 g = floor(fc / cell);
	vec2 o = (vec2(h(g + 3.1), h(g + 9.7)) - 0.5) * 0.7 * cell;
	vec2 d = fc - (g + 0.5) * cell - o;
	float on = step(1.0 - dens, h(g));
	float sz = mix(0.6, 1.5, h(g + 1.7)) * bright;
	float core = smoothstep(sz, sz * 0.2, length(d)) + 0.10 * bright * exp(-length(d) / (sz * 2.2));
	float tw = 1.0 - 0.35 * (1.0 - reduced) * (0.5 + 0.5 * sin(t * (0.7 + 2.0 * h(g + 5.3)) + h(g) * 40.0));
	float temp = h(g + 11.1);
	vec3 col = temp < 0.2 ? vec3(1.0, 0.82, 0.62) : (temp > 0.8 ? vec3(0.70, 0.82, 1.0) : vec3(0.92, 0.94, 1.0));
	return col * core * on * bright * tw * (0.45 + 0.55 * h(g + 7.0));
}
void fragment(){
	vec2 fc = FRAGCOORD.xy;
	vec2 c = SCREEN_UV - centre;
	vec3 bg = mix(vec3(0.020, 0.024, 0.036), vec3(0.005, 0.006, 0.010), smoothstep(0.1, 0.85, length(c)));
	// a faint diagonal band of galaxy haze
	float band = exp(-pow((c.y + c.x * 0.45) / 0.16, 2.0));
	float haze = vn(fc / 90.0) * 0.6 + vn(fc / 33.0) * 0.4;
	bg += vec3(0.030, 0.034, 0.050) * band * haze;
	vec3 s = stars(fc, 6.0, 0.030, 0.7, TIME) * (0.7 + 0.6 * band) + stars(fc + 311.0, 14.0, 0.040, 1.0, TIME * 0.7) + stars(fc + 97.0, 37.0, 0.050, 1.45, TIME * 0.5);
	// Halo of air just outside the globe's edge, fading into space; stars fade out behind it
	float d = length(c * vec2(aspect, 1.0));
	float out_d = max(d - globe_r, 0.0) / max(globe_r, 0.01);
	float halo = exp(-out_d / 0.055) * step(globe_r * 0.97, d);
	s *= smoothstep(globe_r, globe_r * 1.08, d);
	vec3 hc = mix(vec3(0.16, 0.30, 0.55), vec3(0.40, 0.31, 0.18), old_world);
	vec3 hc2 = mix(vec3(0.05, 0.09, 0.16), vec3(0.12, 0.09, 0.05), old_world);
	bg += hc * halo * 0.40 + hc2 * exp(-out_d / 0.25) * 0.42;
	vec3 o = bg + s;
	// 1919: the sky is part of the same old sepia print as the map. Blue-black space, the galaxy band and the
	// blue-white stars all toned warm and desaturated (done in gamma space, like the map's own grade, since this
	// layer's output is read as linear light; the halo was already warm and keeps its tone)
	if (old_world > 0.001) {
		vec3 og = sqrt(max(o, vec3(0.0)));
		float lg = dot(og, vec3(0.299, 0.587, 0.114));
		vec3 sep = lg * vec3(1.14, 0.97, 0.76);
		o = mix(o, sep * sep, old_world);
	}
	COLOR = vec4(o, 1.0);
}"""
	var star_mat := ShaderMaterial.new()
	star_mat.shader = star_sh
	star_mat.set_shader_parameter("reduced", 1.0 if bool(GameState.settings.get("reduced_motion", false)) else 0.0)
	_stars.material = star_mat
	add_child(_stars)

	# Offscreen equirectangular map, sharing the live map material (state textures update automatically)
	_map_vp = SubViewport.new()
	_map_vp.size = Vector2i(MAP_W, MAP_H)
	_map_vp.disable_3d = true
	_map_vp.transparent_bg = false
	_map_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_map_vp)
	_map_rect = ColorRect.new()
	_map_rect.size = Vector2(MAP_W, MAP_H)
	_map_rect.material = mv._shader_mat
	_map_vp.add_child(_map_rect)

	_container = SubViewportContainer.new()
	_container.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_container.stretch = true
	_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_container.show_behind_parent = true
	add_child(_container)
	_vp3d = SubViewport.new()
	_vp3d.own_world_3d = true
	_vp3d.transparent_bg = true
	_vp3d.msaa_3d = Viewport.MSAA_4X
	_vp3d.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_container.add_child(_vp3d)

	_cam = Camera3D.new()
	_cam.fov = 38.0
	_cam.position = Vector3(0, 0, _dist)
	_vp3d.add_child(_cam)

	_globe = Node3D.new()
	_vp3d.add_child(_globe)
	var sphere := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = 160
	sm.rings = 96
	sphere.mesh = sm
	_sphere_mat = ShaderMaterial.new()
	_sphere_mat.shader = load("res://assets/shaders/globe.gdshader")
	_sphere_mat.set_shader_parameter("map_tex", _map_vp.get_texture())
	sphere.material_override = _sphere_mat
	_globe.add_child(sphere)

	var atmo := MeshInstance3D.new()
	var am := SphereMesh.new()
	am.radius = 1.055
	am.height = 2.11
	am.radial_segments = 96
	am.rings = 48
	atmo.mesh = am
	var atmo_mat := ShaderMaterial.new()
	atmo_mat.shader = load("res://assets/shaders/globe_atmosphere.gdshader")
	atmo.material_override = atmo_mat
	_atmo_mat = atmo_mat
	_vp3d.add_child(atmo) # stays camera-facing; doesn't need to rotate with the globe


func set_active(on: bool) -> void:
	active = on
	visible = on
	if map_view == null:
		return
	map_view.globe_active = on
	map_view._shader_mat.set_shader_parameter("globe_mode", 1.0 if on else 0.0)
	map_view._shader_mat.set_shader_parameter("linear_out", 0.0 if on else 1.0) # the globe texture is not HDR
	_map_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	_vp3d.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if on:
		face_uv(map_view.cam_center, false)
		_t_dist = clampf(3.6 - map_view.zoom * 0.35, 1.6, 3.6)
	elif cinematic:
		map_view.sun_lon_override = NAN


## Main-menu background: turns slowly (holds still with Reduced Motion), keeps the night side toward the camera so
## the outbreak's lights glow, sits `shift` of the width right of centre, and takes no input.
func set_cinematic(shift: float, facing: Vector2, dist: float = 3.6, pitch: float = 0.34) -> void:
	cinematic = true
	screen_shift = shift
	show_labels = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_active(true)
	face_uv(facing, false)
	_pitch = pitch
	_t_pitch = pitch
	_dist = dist
	_t_dist = dist


## Rotate so the given map uv faces the camera.
func face_uv(uv: Vector2, animate: bool = true) -> void:
	var lon: float = (uv.x - 0.5) * TAU
	var lat: float = deg_to_rad(LAT_MAX - uv.y * LAT_SPAN)
	_t_yaw = -lon
	_t_pitch = clampf(lat, -1.2, 1.2)
	# take the short way round
	while _t_yaw - _yaw > PI: _t_yaw -= TAU
	while _t_yaw - _yaw < -PI: _t_yaw += TAU
	if not animate:
		_yaw = _t_yaw
		_pitch = _t_pitch


func focus_region(region_id: String) -> void:
	var r_def: Dictionary = map_view.sim_data.region_by_id.get(region_id, {})
	if r_def.is_empty():
		return
	face_uv(Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1])))
	_t_dist = minf(_t_dist, 2.2)


func reset_camera() -> void:
	_t_yaw = 0.0
	_t_pitch = 0.3
	_t_dist = 3.1
	_last_input_t = _time


static func uv_to_local(uv: Vector2) -> Vector3:
	var lon: float = (uv.x - 0.5) * TAU
	var lat: float = deg_to_rad(LAT_MAX - uv.y * LAT_SPAN)
	return Vector3(cos(lat) * sin(lon), sin(lat), cos(lat) * cos(lon))


static func local_to_uv(p: Vector3) -> Vector2:
	var q: Vector3 = p.normalized()
	var lat: float = asin(clampf(q.y, -1.0, 1.0))
	var lon: float = atan2(q.x, q.z)
	return Vector2(lon / TAU + 0.5, (LAT_MAX - rad_to_deg(lat)) / LAT_SPAN)


func _basis() -> Basis:
	return Basis(Vector3.RIGHT, _pitch) * Basis(Vector3.UP, _yaw)


## Screen position of a map uv on the globe, or Vector2(-1, -1) when it's on the far side.
func uv_to_screen(uv: Vector2) -> Vector2:
	var wp: Vector3 = _basis() * uv_to_local(uv)
	if wp.dot(_cam.position.normalized()) < 1.0 / _dist + 0.02:
		return Vector2(-1, -1)
	return _cam.unproject_position(wp) + _off


func screen_to_uv(pos: Vector2) -> Vector2:
	var o: Vector3 = _cam.project_ray_origin(pos - _off)
	var d: Vector3 = _cam.project_ray_normal(pos - _off)
	var b: float = o.dot(d)
	var c: float = o.dot(o) - 1.0
	var disc: float = b * b - c
	if disc < 0.0:
		return Vector2(-1, -1)
	var t: float = -b - sqrt(disc)
	var hit: Vector3 = o + d * t
	return local_to_uv(_basis().inverse() * hit)


func _process(delta: float) -> void:
	if not active:
		return
	_time += delta
	var k: float = clampf(delta * 8.0, 0.0, 1.0)
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	for i in range(_fx_pops.size() - 1, -1, -1):
		_fx_pops[i]["age"] = float(_fx_pops[i]["age"]) + delta
		if float(_fx_pops[i]["age"]) >= float(_fx_pops[i]["dur"]):
			_fx_pops.remove_at(i)
	if not cinematic and is_visible_in_tree() and get_viewport().gui_get_focus_owner() == null:
		var rot_dir := Vector2.ZERO
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): rot_dir.x += 1.0
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): rot_dir.x -= 1.0
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): rot_dir.y += 1.0
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): rot_dir.y -= 1.0
		if rot_dir != Vector2.ZERO:
			_last_input_t = _time
			var pan_mult: float = clampf(float(GameState.settings.get("camera_pan_speed", 1.0)), 0.4, 2.0)
			var rot_spd: float = 1.45 * pan_mult * ((_dist - 0.8) / 2.3)
			rot_dir = rot_dir.normalized()
			_t_yaw += rot_dir.x * rot_spd * delta
			_t_pitch = clampf(_t_pitch + rot_dir.y * rot_spd * delta, -1.25, 1.25)
	if cinematic:
		if not reduced:
			_t_yaw += delta * CINE_SPIN
		# The sun stays behind the globe, a little to the right: night faces the camera, with a thin dawn
		# crescent on the right limb (the map shader's subsolar longitude follows the turn)
		map_view.sun_lon_override = wrapf(-_yaw + 2.40, -PI, PI)
	# Slow idle drift so the globe feels alive
	elif not _dragging and _time - _last_input_t > 6.0 and not reduced:
		_t_yaw += delta * 0.03
	_yaw = lerpf(_yaw, _t_yaw, k)
	_pitch = lerpf(_pitch, _t_pitch, k)
	_dist = lerpf(_dist, _t_dist, k)
	_globe.basis = _basis()
	_cam.position = Vector3(0, 0, _dist)
	# The star layer draws the halo out in space (the 3D view's transparent background can't): it needs
	# the globe's on-screen radius, in screen-height units, and the screen's aspect.
	var ang: float = asin(clampf(1.0 / _dist, 0.0, 1.0))
	var r_h: float = 0.5 * tan(ang) / tan(deg_to_rad(_cam.fov) * 0.5)
	var sm: ShaderMaterial = _stars.material as ShaderMaterial
	sm.set_shader_parameter("globe_r", r_h)
	sm.set_shader_parameter("reduced", 1.0 if reduced else 0.0)
	# Era tint of the air (halo, limb haze, polar caps): only when the era changes
	var ow: float = 0.0
	if map_view != null and map_view.sim_data != null:
		ow = float(map_view.sim_data.era.get("old_world", 0.0))
	if ow != _era_ow:
		_era_ow = ow
		sm.set_shader_parameter("old_world", ow)
		_sphere_mat.set_shader_parameter("old_world", ow)
		_atmo_mat.set_shader_parameter("glow_color", Color(0.30, 0.48, 0.70).lerp(Color(0.50, 0.40, 0.26), ow))
	sm.set_shader_parameter("aspect", size.x / maxf(1.0, size.y))
	# Off-centre framing: slide the 3D view right (its background is transparent, so no edge shows) and tell
	# the star layer where the globe now sits
	var shift_px: float = roundf(size.x * screen_shift)
	if _container.offset_left != shift_px:
		_container.offset_left = shift_px
		_container.offset_right = shift_px
	_off = Vector2(shift_px, 0.0)
	var vp_size: Vector2 = get_viewport_rect().size
	sm.set_shader_parameter("centre", (get_global_rect().get_center() + _off) / Vector2(maxf(1.0, vp_size.x), maxf(1.0, vp_size.y)))
	# Sun circles slowly (real time) so the terminator drifts across the globe
	var sa: float = _time * 0.05
	_sphere_mat.set_shader_parameter("sun_dir", Vector3(sin(sa), 0.30, cos(sa)))
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if not active:
		return
	_last_input_t = _time
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			_t_dist = clampf(_t_dist * 0.9, 1.35, 4.5)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			_t_dist = clampf(_t_dist / 0.9, 1.35, 4.5)
		elif mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				var cid: int = _pick_bubble(mb.position)
				if cid > 0:
					_spawn_collect_fx(cid, mb.position)
					map_view.collectible_clicked.emit(cid, mb.position)
					accept_event()
					return
				_dragging = true
				_drag_moved = false
				_drag_start = mb.position
			else:
				if _dragging and not _drag_moved:
					var uv: Vector2 = screen_to_uv(mb.position)
					var rid: String = map_view.pick_region_at_uv(uv) if uv.x >= 0.0 else ""
					map_view.selected_region_id = rid
					map_view.refresh_gpu_state()
					map_view.region_selected.emit(rid)
				_dragging = false
		elif mb.button_index == MOUSE_BUTTON_RIGHT or mb.button_index == MOUSE_BUTTON_MIDDLE:
			_dragging = mb.pressed
			_drag_moved = true
		accept_event()
	elif event is InputEventMouseMotion:
		var mm: InputEventMouseMotion = event
		# sweep the pointer over a bubble to collect it, as on the flat map
		var sweep_cid: int = _pick_bubble(mm.position)
		if sweep_cid > 0:
			_spawn_collect_fx(sweep_cid, mm.position)
			map_view.collectible_clicked.emit(sweep_cid, mm.position)
		if _dragging:
			if mm.position.distance_to(_drag_start) > 5.0:
				_drag_moved = true
			if _drag_moved:
				var s: float = 0.0042 * (_dist - 0.9) / 2.2
				_t_yaw += mm.relative.x * s
				_t_pitch = clampf(_t_pitch + mm.relative.y * s, -1.25, 1.25)
		else:
			var uv2: Vector2 = screen_to_uv(mm.position)
			var hov: String = map_view.pick_region_at_uv(uv2) if uv2.x >= 0.0 else ""
			if hov != map_view.hovered_region_id:
				map_view.hovered_region_id = hov
				map_view.refresh_gpu_state()
				map_view.region_hovered.emit(hov)
			mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if (hov != "" or _pick_bubble(mm.position) > 0) else Control.CURSOR_ARROW


func _spawn_collect_fx(cid: int, fallback_pos: Vector2) -> void:
	if map_view == null or map_view.sim_state == null:
		return
	for fx in _fx_pops:
		if int(fx.get("cid", -1)) == cid:
			return
	for c in map_view.sim_state.collectibles:
		if int(c["id"]) == cid:
			var kind: String = str(c["kind"])
			var oc: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
			var lbl: String = "+%d" % int(c["value"])
			if kind == "surge":
				oc = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.20))
			elif kind == "disruptor":
				oc = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0))
				lbl = "CURE"
			var sp: Vector2 = uv_to_screen(Vector2(float(c["uv_x"]), float(c["uv_y"])))
			_fx_pops.append({
				"cid": cid,
				"pos": sp if sp.x >= 0.0 else fallback_pos,
				"text": lbl,
				"col": oc,
				"age": 0.0,
				"dur": 0.85,
			})
			return


func _pick_bubble(pos: Vector2) -> int:
	if map_view.sim_state == null:
		return -1
	var best: int = -1
	var best_d: float = 28.0
	for c in map_view.sim_state.collectibles:
		var sp: Vector2 = uv_to_screen(Vector2(float(c["uv_x"]), float(c["uv_y"])))
		if sp.x < 0.0:
			continue
		var d: float = sp.distance_to(pos)
		if d < best_d:
			best_d = d
			best = int(c["id"])
	return best


func _draw() -> void:
	if not active or map_view == null or map_view.sim_data == null:
		return
	var st: SimState = map_view.sim_state
	var f_lbl: Font = ThemeFactory.font_caps()
	if map_view.sim_data.era_id == "modern":
		_draw_orbits()
	# In-flight infections as great-circle arcs (split across horizon segments so arcs never cut across the globe)
	if st != null and not cinematic:
		var cam_dir: Vector3 = _cam.position.normalized()
		var horizon_dot: float = 1.0 / _dist - 0.05
		for arr in st.arrivals:
			var fd: Dictionary = map_view.sim_data.region_by_id.get(arr["from_id"], {})
			var td: Dictionary = map_view.sim_data.region_by_id.get(arr["to_id"], {})
			if fd.is_empty() or td.is_empty():
				continue
			var mode_s: String = str(arr["mode"])
			var a_uv: Vector2 = map_view._airport_uv(fd) if mode_s == "air" else Vector2(float(fd["uv_center"][0]), float(fd["uv_center"][1]))
			var b_uv: Vector2 = map_view._airport_uv(td) if mode_s == "air" else Vector2(float(td["uv_center"][0]), float(td["uv_center"][1]))
			var a: Vector3 = uv_to_local(a_uv)
			var b: Vector3 = uv_to_local(b_uv)
			var prog: float = clampf((float(st.tick) + map_view.tick_frac - float(arr["depart_tick"])) / maxf(1.0, float(arr["arrive_tick"]) - float(arr["depart_tick"])), 0.0, 1.0)
			var col: Color = ThemeFactory.COL_CRIMSON_HOT if mode_s != "spore" else ThemeFactory.COL_EMERALD
			# Ships hug the water: follow the shipping lane on the surface instead of an arc over land
			var lane: Dictionary = {}
			if mode_s == "sea":
				lane = map_view._lane(str(arr["from_id"]), str(arr["to_id"]))
				if lane.is_empty():
					continue
			var seg_pts := PackedVector2Array()
			var seg_cols := PackedColorArray()
			var head_pos := Vector2.ZERO
			var head_vis: bool = false
			var steps: int = 40 if not lane.is_empty() else 16
			for k in range(steps + 1):
				var f: float = minf(float(k) / float(steps), prog)
				var is_last: bool = (f >= prog - 0.0001) or (k == steps)
				var p: Vector3
				if lane.is_empty():
					p = a.slerp(b, f) * (1.0 + 0.06 * sin(f * PI))
				else:
					var luv: Vector2 = map_view._lane_at(lane, f)[0]
					p = uv_to_local(Vector2(fposmod(luv.x, 1.0), luv.y)) * 1.004
				var wp: Vector3 = _basis() * p
				var vis: bool = wp.dot(cam_dir) >= horizon_dot
				if vis:
					var sp_pt: Vector2 = _cam.unproject_position(wp) + _off
					seg_pts.append(sp_pt)
					seg_cols.append(Color(col.r, col.g, col.b, 0.25 + 0.7 * f / maxf(prog, 0.01)))
					if is_last:
						head_pos = sp_pt
						head_vis = true
				if (not vis or is_last) and seg_pts.size() >= 2:
					draw_polyline_colors(seg_pts, seg_cols, 2.0, true)
				if not vis:
					seg_pts = PackedVector2Array()
					seg_cols = PackedColorArray()
				if is_last:
					break
			if head_vis:
				draw_circle(head_pos, 3.5, col)
	# Labels in priority order: selected country first, then Tier 1, then Tier 2 when zoomed in
	var placed: Array[Rect2] = []
	if show_labels:
		var pass_list: Array[int] = [0, 1]
		if _dist < 2.2:
			pass_list.append(2)
		for pass_t in pass_list:
			for r_def in map_view.sim_data.regions:
				var rid: String = str(r_def["id"])
				var is_sel: bool = (rid == map_view.selected_region_id)
				var tier: int = int(r_def["label_tier"])
				if pass_t == 0:
					if not is_sel: continue
				else:
					if is_sel or tier != pass_t: continue
				var sp: Vector2 = uv_to_screen(Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1])))
				if sp.x < 0.0:
					continue
				var txt: String = str(r_def["name"]).to_upper()
				var fs: int = 11 if is_sel else (9 if tier == 1 else 8)
				var w: float = f_lbl.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
				var box := Rect2(sp + Vector2(-w * 0.5 - 3.0, -8.0), Vector2(w + 6.0, 15.0))
				if box.position.x < map_view.label_clip_left or box.end.x > size.x - map_view.label_clip_right:
					continue   # under an overlay (menu column, side panel), as on the flat map
				var hit: bool = false
				for pr in placed:
					if pr.intersects(box):
						hit = true
						break
				if hit and not is_sel:
					continue
				placed.append(box)
				draw_string_outline(f_lbl, sp + Vector2(-w * 0.5, 4), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(0.03, 0.03, 0.035, 0.75))
				draw_string(f_lbl, sp + Vector2(-w * 0.5, 4), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ThemeFactory.COL_BONE if is_sel else Color(0.925, 0.900, 0.855, 0.85 if tier == 1 else 0.70))
	# DNA / Cure bubbles as hex tokens (plus edge compass pips for tokens on the far hemisphere)
	if st != null:
		var globe_c: Vector2 = size * 0.5 + _off
		var rad_px: float = (size.y * 0.5) * tan(asin(clampf(1.0 / _dist, 0.0, 1.0))) / tan(deg_to_rad(_cam.fov) * 0.5)
		for c in st.collectibles:
			var kind: String = str(c["kind"])
			var oc: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
			var lbl: String = "+%d" % int(c["value"])
			if kind == "surge":
				oc = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.20))
			elif kind == "disruptor":
				oc = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0))
				lbl = "CURE"
			var cuv := Vector2(float(c["uv_x"]), float(c["uv_y"]))
			var sp2: Vector2 = uv_to_screen(cuv)
			if sp2.x < 0.0:
				var wp_c: Vector3 = _basis() * uv_to_local(cuv)
				var d2 := Vector2(wp_c.x, -wp_c.y)
				d2 = d2.normalized() if d2.length_squared() > 0.0001 else Vector2.RIGHT
				var pip: Vector2 = globe_c + d2 * (rad_px + 10.0)
				var side := Vector2(-d2.y, d2.x)
				var tri := PackedVector2Array([pip + d2 * 6.0, pip - d2 * 4.0 + side * 4.5, pip - d2 * 4.0 - side * 4.5])
				draw_colored_polygon(tri, Color(oc.r, oc.g, oc.b, 0.88))
				continue
			var life_left: float = float(int(c["expire_tick"]) - st.tick) / maxf(1.0, float(int(c["expire_tick"]) - int(c["spawn_tick"])))
			var hex_o := PackedVector2Array()
			var hex_i := PackedVector2Array()
			for i in range(6):
				var ang: float = PI / 6.0 + float(i) * TAU / 6.0
				hex_o.append(sp2 + Vector2(cos(ang), sin(ang)) * 16.0)
				hex_i.append(sp2 + Vector2(cos(ang), sin(ang)) * 12.5)
			draw_circle(sp2, 22.0 + 3.0 * sin(_time * 4.0), Color(oc.r, oc.g, oc.b, 0.14))
			draw_colored_polygon(hex_o, oc)
			draw_colored_polygon(hex_i, Color(0.05, 0.05, 0.055, 0.96))
			draw_arc(sp2, 20.5, -PI * 0.5, -PI * 0.5 + TAU * clampf(life_left, 0.0, 1.0), 32, Color(oc.r, oc.g, oc.b, 0.85), 2.0, true)
			draw_string(f_lbl, sp2 + Vector2(-24, 5), lbl, HORIZONTAL_ALIGNMENT_CENTER, 48, 12 if kind == "disruptor" else 14, oc.lightened(0.35))
	# Pop feedback on token click/sweep
	var f_pop: Font = ThemeFactory.font_display_bold()
	for fx in _fx_pops:
		var p_fx: float = clampf(float(fx["age"]) / maxf(0.01, float(fx["dur"])), 0.0, 1.0)
		var col_fx: Color = fx["col"]
		var ease_fx: float = 1.0 - pow(1.0 - p_fx, 3.0)
		var center_fx: Vector2 = fx["pos"]
		draw_arc(center_fx, lerpf(12.0, 38.0, ease_fx), 0.0, TAU, 28, Color(col_fx.r, col_fx.g, col_fx.b, (1.0 - p_fx) * 0.8), 2.0, true)
		var pop_pos: Vector2 = center_fx + Vector2(0.0, -18.0 - 34.0 * ease_fx)
		var a_fx: float = 1.0 - smoothstep(0.45, 1.0, p_fx)
		var fcol := Color(col_fx.r, col_fx.g, col_fx.b, a_fx).lightened(0.15)
		var t_fx: String = str(fx["text"])
		var tw_fx: float = f_pop.get_string_size(t_fx, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
		var tp_fx: Vector2 = pop_pos + Vector2(-tw_fx * 0.5, 0.0)
		draw_string_outline(f_pop, tp_fx, t_fx, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 5, Color(0.03, 0.02, 0.02, a_fx * 0.85))
		draw_string(f_pop, tp_fx, t_fx, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, fcol)


## Modern day: two faint satellite orbits around the globe, each with one satellite moving slowly along it.
## They turn with the Earth, dim where they pass behind it and break where the globe hides them.
func _draw_orbits() -> void:
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var tt: float = 0.0 if reduced else _time
	var cam: Vector3 = _cam.position
	var b: Basis = _basis()
	var n_seg: int = 96
	for o in ORBITS:
		var rad: float = float(o[0])
		var inc: float = deg_to_rad(float(o[1]))
		var node: float = deg_to_rad(float(o[2]))
		var e1 := Vector3(sin(node), 0.0, cos(node))
		var e2: Vector3 = Vector3(cos(node), 0.0, -sin(node)) * cos(inc) + Vector3.UP * sin(inc)
		var run := PackedVector2Array()
		var run_c := PackedColorArray()
		for i in range(n_seg + 1):
			var th: float = TAU * float(i) / float(n_seg)
			var wp: Vector3 = b * ((e1 * cos(th) + e2 * sin(th)) * rad)
			var vis: bool = not _behind_globe(cam, wp)
			if vis:
				run.append(_cam.unproject_position(wp) + _off)
				# where it passes in front of the planet it fades right down: a near edge-on orbit otherwise drew a
				# hard straight line across the globe that read as a scratch on the image
				var over: float = 1.0 - smoothstep(0.90, 1.10, Vector2(wp.x, wp.y).length()) if wp.z > 0.0 else 0.0
				run_c.append(Color(0.70, 0.85, 1.0, lerpf(0.085 if wp.z > 0.0 else 0.045, 0.028, over)))
			if (not vis or i == n_seg) and run.size() >= 2:
				draw_polyline_colors(run, run_c, 1.0, true)
			if not vis or i == n_seg:
				run = PackedVector2Array()
				run_c = PackedColorArray()
		# the satellite: a tiny bright point with a short fading trail
		var th0: float = TAU * tt / float(o[3]) + node
		var trail := PackedVector2Array()
		var trail_c := PackedColorArray()
		var head_vis: bool = false
		var head := Vector2.ZERO
		for k in range(6):
			var th: float = th0 - float(5 - k) * 0.035
			var wp2: Vector3 = b * ((e1 * cos(th) + e2 * sin(th)) * rad)
			if _behind_globe(cam, wp2):
				head_vis = false
				continue
			head = _cam.unproject_position(wp2) + _off
			head_vis = true
			trail.append(head)
			trail_c.append(Color(0.85, 0.93, 1.0, 0.45 * float(k) / 5.0))
		if trail.size() >= 2:
			draw_polyline_colors(trail, trail_c, 1.2, true)
		if head_vis:
			draw_circle(head, 2.6, Color(0.70, 0.85, 1.0, 0.18))
			draw_circle(head, 1.2, Color(0.95, 0.98, 1.0, 0.95))


## True when the globe (unit sphere at the origin) hides world point p from the camera at c.
static func _behind_globe(c: Vector3, p: Vector3) -> bool:
	var d: Vector3 = p - c
	var l: float = d.length()
	var dn: Vector3 = d / maxf(l, 0.0001)
	var bb: float = c.dot(dn)
	var disc: float = bb * bb - (c.dot(c) - 1.0)
	if disc <= 0.0:
		return false
	var t0: float = -bb - sqrt(disc)
	return t0 > 0.0 and t0 < l
