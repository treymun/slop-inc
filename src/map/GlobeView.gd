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
var _clouds: MeshInstance3D
var _cloud_mat: ShaderMaterial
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
var _texture_age: float = 1.0
var _map_focus: String = ""
var _map_hover: String = ""
var _last_lens: int = -1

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
uniform vec3 sun_cam = vec3(0.5,0.2,-0.8);
uniform float limb_z = 0.30;
uniform float daylight = 1.0;
uniform vec2 centre = vec2(0.5); // the globe's centre on screen (moved right on the main menu)
uniform float old_world = 0.0; // 1919: the air glows a warm, faded brown like the rest of the old map, not blue
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
// one layer of round stars on a jittered grid: cell size, density, brightness
vec3 stars(vec2 fc, float cell, float dens, float bright, float t){
	vec2 g = floor(fc / cell);
	vec2 o = (vec2(h(g + 3.1), h(g + 9.7)) - 0.5) * 0.48 * cell;
	vec2 d = fc - (g + 0.5) * cell - o;
	float on = step(1.0 - dens, h(g));
	float sz = mix(0.6, 1.5, h(g + 1.7)) * bright;
	float core = 1.0 - smoothstep(sz * 0.2, sz, length(d)) + 0.061 * bright * exp(-dot(d,d) / (sz*sz*3.9));
	vec2 edge = fract(fc / cell);
	edge = min(edge, 1.0 - edge);
	core *= smoothstep(0.0, 0.2, min(edge.x, edge.y));
	float tw = 1.0 - 0.35 * (1.0 - reduced) * (0.5 + 0.5 * sin(t * (0.7 + 2.0 * h(g + 5.3)) + h(g) * 40.0));
	float temp = h(g + 11.1);
	vec3 col = temp < 0.2 ? vec3(1.0, 0.82, 0.62) : (temp > 0.8 ? vec3(0.70, 0.82, 1.0) : vec3(0.92, 0.94, 1.0));
	return col * core * on * bright * tw * (0.45 + 0.55 * h(g + 7.0));
}
void fragment(){
	vec2 fc = FRAGCOORD.xy;
	vec2 c = SCREEN_UV - centre;
	vec3 bg = mix(vec3(0.004, 0.005, 0.009), vec3(0.0007, 0.0010, 0.002), smoothstep(0.1, 0.85, length(c)));
	// a faint diagonal band of galaxy haze
	float band = exp(-pow(abs(c.y + c.x * 0.45) / 0.16, 2.0));
	float haze = vn(fc / 90.0) * 0.6 + vn(fc / 33.0) * 0.4;
	bg += vec3(0.005, 0.007, 0.012) * band * haze;
	vec3 s = stars(fc, 6.0, 0.030, 0.7, TIME) * (0.7 + 0.6 * band) + stars(fc + 311.0, 14.0, 0.040, 1.0, TIME * 0.7) + stars(fc + 97.0, 37.0, 0.050, 1.45, TIME * 0.5);
	// Halo of air just outside the globe's edge, fading into space; stars fade out behind it
	float d = length(c * vec2(aspect, 1.0));
	float out_d = max(d - globe_r, 0.0) / max(globe_r, 0.01);
	float halo = exp(-out_d / 0.055) * step(globe_r * 0.97, d);
	s *= smoothstep(globe_r, globe_r * 1.08, d);
	vec3 hc = mix(vec3(0.16, 0.30, 0.55), vec3(0.40, 0.31, 0.18), old_world);
	vec3 hc2 = mix(vec3(0.05, 0.09, 0.16), vec3(0.12, 0.09, 0.05), old_world);
	// Match the 3D shell's grazing ray. The bright limb and its sunset
	// turn with the same sun that lights the continents and clouds.
	vec2 ns = c * vec2(aspect, -1.0) / max(d, 0.0001);
	float mu = dot(vec3(ns * sqrt(max(0.0, 1.0 - limb_z * limb_z)), limb_z), sun_cam);
	float lit = smoothstep(-0.22, 0.54, mu) * daylight;
	float dusk = (1.0 - smoothstep(0.0, 0.16, abs(mu))) * daylight;
	bg += (hc * halo * 0.44 + hc2 * exp(-out_d / 0.19) * 0.36) * (0.19 + 1.15 * lit);
	bg += vec3(0.63, 0.21, 0.08) * dusk * halo * 0.31;
	bg += vec3(0.34,0.56,0.82) * lit * exp(-out_d / 0.013) * 0.58;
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

	# Elevated translucent 3D cloud shell (radius 1.014) for genuine atmospheric parallax & terminator rim light
	_clouds = MeshInstance3D.new()
	var cm := SphereMesh.new()
	cm.radius = 1.014
	cm.height = 2.028
	cm.radial_segments = 96
	cm.rings = 48
	_clouds.mesh = cm
	var cloud_sh := Shader.new()
	cloud_sh.code = """shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_back;
uniform vec3 sun_dir = vec3(0.4, 0.3, 0.85);
uniform float old_world = 0.0;
uniform float drift = 0.0;
uniform float daylight = 1.0;
varying vec3 v_loc;
varying vec3 v_wnorm;
varying vec3 v_wpos;

// Hash of a whole-number lattice cell. (The first version scaled by 127.1 / 311.7 / 74.7, which on whole numbers
// keeps only the tenths: values repeated every 10 cells and lined up, so the clouds tore along straight cell edges.)
float h3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}
float n3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = h3(i + vec3(0,0,0)); float n100 = h3(i + vec3(1,0,0));
	float n010 = h3(i + vec3(0,1,0)); float n110 = h3(i + vec3(1,1,0));
	float n001 = h3(i + vec3(0,0,1)); float n101 = h3(i + vec3(1,0,1));
	float n011 = h3(i + vec3(0,1,1)); float n111 = h3(i + vec3(1,1,1));
	float nx00 = mix(n000, n100, f.x); float nx10 = mix(n010, n110, f.x);
	float nx01 = mix(n001, n101, f.x); float nx11 = mix(n011, n111, f.x);
	return mix(mix(nx00, nx10, f.y), mix(nx01, nx11, f.y), f.z);
}
float fbm(vec3 p) {
	float v = 0.0; float a = 0.387;
	for (int i = 0; i < 5; i++) { v += a * n3(p); p = p.zxy * 2.16 + vec3(3.1, -1.7, 2.4); a *= 0.66; }
	return v;
}
void vertex() {
	v_loc = normalize(VERTEX);
	v_wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float ca = cos(drift); float sa = sin(drift);
	vec3 q = vec3(v_loc.x * ca - v_loc.z * sa, v_loc.y, v_loc.x * sa + v_loc.z * ca);
	// Jet streams at high latitudes shear the smaller cloudlets. The two
	// scales of curl stay continuous across the date line and the poles.
	float swirl = n3(q*3.8) + 0.32*n3(q*9.9);
	float shear = 1.0 + 0.38*smoothstep(0.3,0.77,abs(q.y));
	vec3 warped = q*vec3(6.8,9.9*shear,6.8) + vec3(swirl*2.3,-swirl*1.8,swirl*1.3);
	float c_raw = fbm(warped + 0.30*n3(warped*3.8));
	float crest = n3(warped*vec3(17.0,23.0,19.0));
	float polar_fade = 1.0 - smoothstep(0.76, 0.96, abs(v_loc.y));
	float wisp = smoothstep(0.53,0.80,c_raw+0.13*(crest-0.5)) * (0.45 + 0.55 * polar_fade);
	float ndl = dot(normalize(v_wnorm), normalize(sun_dir));
	float dayf = smoothstep(-0.18, 0.32, ndl) * daylight;
	float term = exp(-pow(abs(ndl + 0.02) / 0.16, 2.0)) * daylight;
	vec3 vdir = normalize(CAMERA_POSITION_WORLD - v_wpos);
	float fres = pow(1.0 - clamp(dot(normalize(v_wnorm), vdir), 0.0, 1.0), 2.4);
	vec3 day_c = mix(vec3(0.90, 0.94, 0.98), vec3(0.86, 0.79, 0.66), old_world);
	vec3 night_c = mix(vec3(0.022, 0.039, 0.084), vec3(0.060, 0.045, 0.029), old_world);
	vec3 rim_c = mix(vec3(0.95, 0.62, 0.42), vec3(0.84, 0.64, 0.38), old_world);
	vec3 col = mix(night_c, day_c*(0.72+0.28*crest), dayf) + rim_c * term * 0.38 + vec3(0.45, 0.68, 0.95) * (1.0 - old_world) * fres * 0.20;
	float alpha = wisp * mix(0.12, 0.28, dayf) * (1.0 + 0.32 * fres);
	ALBEDO = col;
	ALPHA = clamp(alpha, 0.0, 0.32);
}"""
	_cloud_mat = ShaderMaterial.new()
	_cloud_mat.shader = cloud_sh
	_clouds.material_override = _cloud_mat
	_globe.add_child(_clouds)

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
	_map_vp.render_target_update_mode = SubViewport.UPDATE_ONCE if on else SubViewport.UPDATE_DISABLED
	_texture_age = 1.0
	_vp3d.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if on:
		face_uv(map_view.cam_center, false)
		_t_dist = clampf(3.6 - map_view.zoom * 0.35, 1.6, 3.6)
	else:
		map_view._shader_mat.set_shader_parameter("eye_local", Vector3.ZERO)
		if cinematic:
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
	map_view.sun_lon_override = wrapf(-_yaw + 2.40, -PI, PI)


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


var keyboard_locked := false

func _process(delta: float) -> void:
	if not active:
		return
	_time += delta
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var k: float = 1.0 if reduced else 1.0 - exp(-9.0 * delta)
	for i in range(_fx_pops.size() - 1, -1, -1):
		_fx_pops[i]["age"] = float(_fx_pops[i]["age"]) + delta
		if float(_fx_pops[i]["age"]) >= float(_fx_pops[i]["dur"]):
			_fx_pops.remove_at(i)
	if not cinematic and is_visible_in_tree() and not keyboard_locked and get_viewport().gui_get_focus_owner() == null:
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
	sm.set_shader_parameter("reduced", 1.0 if reduced or bool(GameState.settings.get("reduce_flashing", false)) else 0.0)
	# Era tint of the air (halo, limb haze, polar caps): only when the era changes
	var ow: float = 0.0
	if map_view != null and map_view.sim_data != null:
		ow = float(map_view.sim_data.era.get("old_world", 0.0))
	if ow != _era_ow:
		_era_ow = ow
		sm.set_shader_parameter("old_world", ow)
		_sphere_mat.set_shader_parameter("old_world", ow)
		if _cloud_mat != null:
			_cloud_mat.set_shader_parameter("old_world", ow)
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
	# Subsolar point in planet space, then camera space. Terrain, ocean,
	# cirrus and atmospheric scattering agree through every drag and zoom.
	var lon: float = map_view._sun_lon
	var dec: float = map_view._sun_dec
	var solar := Vector3(sin(lon) * cos(dec), sin(dec), cos(lon) * cos(dec))
	var sdir := _globe.basis * solar
	var lit: float = 1.0 if bool(GameState.settings.get("daynight", true)) else 0.0
	sm.set_shader_parameter("sun_cam", sdir)
	sm.set_shader_parameter("limb_z", 1.0 / _dist)
	sm.set_shader_parameter("daylight", lit)
	map_view._shader_mat.set_shader_parameter("eye_local", _globe.basis.inverse() * _cam.position)
	_sphere_mat.set_shader_parameter("sun_dir", sdir)
	_sphere_mat.set_shader_parameter("daylight", lit)
	_atmo_mat.set_shader_parameter("sun_dir", sdir)
	_atmo_mat.set_shader_parameter("daylight", lit)
	# Close-up detail off saves over half the terrain shading on low-end GPUs.
	# Only the map texture is throttled. The sphere, hit tests and atmospheric
	# shells follow the display rate, even while turning the globe.
	var detail := bool(GameState.settings.get("map_detail", true))
	var resolution := Vector2i(MAP_W, MAP_H) if detail else Vector2i(2048, 1024)
	if _map_vp.size != resolution:
		_map_vp.size = resolution
		_map_rect.size = Vector2(resolution)
		_texture_age = 1.0
	_texture_age += delta
	var budget: float = 1.0 / (12.0 if cinematic else (30.0 if detail else 20.0))
	if _texture_age >= budget or _dragging or _map_hover != map_view.hovered_region_id or _map_focus != map_view.selected_region_id or _last_lens != map_view.map_mode:
		_map_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		_texture_age = 0.0
		_map_focus = map_view.selected_region_id
		_map_hover = map_view.hovered_region_id
		_last_lens = map_view.map_mode
	if _clouds != null and _cloud_mat != null:
		_clouds.visible = bool(GameState.settings.get("weather", true))
		_cloud_mat.set_shader_parameter("sun_dir", sdir)
		_cloud_mat.set_shader_parameter("daylight", lit)
		_cloud_mat.set_shader_parameter("drift", 0.0 if reduced else (_time * 0.006))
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
	var reduced := bool(GameState.settings.get("reduced_motion", false))
	var steady := reduced or bool(GameState.settings.get("reduce_flashing", false))
	var f_lbl: Font = ThemeFactory.font_caps()
	if map_view.sim_data.era_id == "modern":
		_draw_orbits()
	# Sparse ambient air & sea traffic on the visible hemisphere (thins out naturally as hubs close)
	if not cinematic:
		_draw_globe_ambient_traffic()
	# In-flight infections as great-circle arcs (split across horizon segments so arcs never cut across the globe)
	if st != null and not cinematic:
		var cam_dir: Vector3 = _cam.position.normalized()
		var horizon_dot: float = 1.0 / _dist - 0.05
		var g_sc: float = clampf(2.4 / maxf(1.2, _dist), 0.72, 1.35)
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
			var prev_pos := Vector2.ZERO
			var head_vis: bool = false
			var has_prev: bool = false
			var steps: int = 40 if not lane.is_empty() else 18
			for k in range(steps + 1):
				var f: float = minf(float(k) / float(steps), prog)
				var is_last: bool = (f >= prog - 0.0001) or (k == steps)
				var p: Vector3
				if lane.is_empty():
					p = a.slerp(b, f) * (1.0 + 0.065 * sin(f * PI))
				else:
					var luv: Vector2 = map_view._lane_at(lane, f)[0]
					p = uv_to_local(Vector2(fposmod(luv.x, 1.0), luv.y)) * 1.004
				var wp: Vector3 = _basis() * p
				var vis: bool = wp.dot(cam_dir) >= horizon_dot
				if vis:
					var sp_pt: Vector2 = _cam.unproject_position(wp) + _off
					seg_pts.append(sp_pt)
					seg_cols.append(Color(col.r, col.g, col.b, 0.22 + 0.74 * f / maxf(prog, 0.01)))
					if is_last:
						head_pos = sp_pt
						head_vis = true
					else:
						prev_pos = sp_pt
						has_prev = true
				if (not vis or is_last) and seg_pts.size() >= 2:
					draw_polyline_colors(seg_pts, seg_cols, 2.2, true)
				if not vis:
					seg_pts = PackedVector2Array()
					seg_cols = PackedColorArray()
				if is_last:
					break
			if head_vis:
				var hdir: Vector2 = (head_pos - prev_pos).normalized() if (has_prev and head_pos.distance_squared_to(prev_pos) > 0.25) else Vector2.RIGHT
				draw_circle(head_pos, 7.5 * g_sc, Color(col.r, col.g, col.b, 0.20))
				if mode_s == "air":
					_draw_globe_plane(head_pos, hdir, Color(1.0, 0.30, 0.24, 0.98), 6.2 * g_sc)
				elif mode_s == "sea":
					_draw_globe_ship(head_pos, hdir, Color(1.0, 0.44, 0.22, 0.98), 5.8 * g_sc, Color(1.0, 0.30, 0.16, 0.45))
				elif mode_s == "spore":
					draw_circle(head_pos, 4.5 * g_sc, Color(0.55, 1.0, 0.72, 0.96))
				else:
					draw_circle(head_pos, 3.6 * g_sc, col)
		# Live blue Cure research / delivery flights curving across the globe!
		_draw_globe_cure_flights(st)
		# Archetype active-ability bursts & persistent buffs on the globe
		_draw_globe_ability_fx(st)
	# Live Cure Lab Beacons & Disruption/Release FX on visible hemisphere
	var placed: Array[Rect2] = []
	if st != null and not cinematic:
		_draw_cure_labs(st, placed)
		for c in st.collectibles:
			var token := uv_to_screen(Vector2(float(c["uv_x"]), float(c["uv_y"])))
			if token.x >= 0.0:
				placed.append(Rect2(token - Vector2(25,25), Vector2(50,50)))
	# Labels in priority order: selected country first, then Tier 1, then Tier 2 when zoomed in
	if show_labels:
		var name_mode: String = str(GameState.settings.get("map_labels", "all"))
		var name_scale: float = clampf(float(GameState.settings.get("label_scale", 1.0)), 0.8, 1.5)
		var pass_list: Array[int] = [0, 1]
		if _dist < 2.2 and name_mode == "all":
			pass_list.append(2)
		for pass_t in pass_list:
			for r_def in map_view.sim_data.regions:
				var rid: String = str(r_def["id"])
				var is_sel: bool = (rid == map_view.selected_region_id)
				var tier: int = int(r_def["label_tier"])
				if pass_t == 0:
					if not is_sel: continue
				else:
					if is_sel or tier != pass_t or name_mode == "off": continue
				var sp: Vector2 = uv_to_screen(Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1])))
				if sp.x < 0.0:
					continue
				if not is_sel and (sp.y < 56.0 or sp.y > size.y - 114.0):
					continue
				var txt: String = str(r_def["name"]).to_upper()
				var fs: int = roundi((15 if is_sel else (12 if tier == 1 else 11)) * name_scale)
				var w: float = f_lbl.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
				var box := Rect2(sp + Vector2(-w * 0.5 - 3.0, 2.0 - fs), Vector2(w + 6.0, fs + 7.0))
				if box.position.x < map_view.label_clip_left or box.end.x > size.x - map_view.label_clip_right:
					continue   # under an overlay (menu column, side panel), as on the flat map
				var hit: bool = false
				for pr in placed:
					if is_sel and pr.intersects(box):
						var dy := pr.position.y - box.end.y - 3.0
						if box.position.y + dy < 52.0:
							dy = pr.end.y - box.position.y + 3.0
						sp.y += dy
						box.position.y += dy
					if pr.intersects(box):
						hit = true
						break
				if hit or box.position.y < 50.0 or box.end.y > size.y - 108.0:
					continue
				if is_sel and map_view._rect_hits(box, placed):
					continue
				placed.append(box)
				draw_string_outline(f_lbl, sp + Vector2(-w * 0.5, 4), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(0.03, 0.03, 0.035, 0.75))
				draw_string(f_lbl, sp + Vector2(-w * 0.5, 4), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ThemeFactory.COL_BONE if is_sel else Color(0.925, 0.900, 0.855, 0.85 if tier == 1 else 0.70))
	# DNA / Cure bubbles as hex tokens (plus edge compass pips for tokens on the far hemisphere)
	if st != null and not cinematic:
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
			draw_circle(sp2, 22.0 if steady else 22.0 + 3.0 * sin(_time * 4.0), Color(oc.r, oc.g, oc.b, 0.14))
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
		if not steady:
			draw_arc(center_fx, lerpf(12.0, 38.0, ease_fx), 0.0, TAU, 28, Color(col_fx.r, col_fx.g, col_fx.b, (1.0 - p_fx) * 0.8), 2.0, true)
		var pop_pos: Vector2 = center_fx + Vector2(0.0, -35.0 if reduced else -18.0 - 34.0 * ease_fx)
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


func _draw_flask_glyph(pos: Vector2, rad: float, col: Color) -> void:
	var nw: float = rad * 0.24
	var neck_y: float = -rad * 0.62
	var sh_y: float = -rad * 0.14
	var bw: float = rad * 0.68
	var bot_y: float = rad * 0.58
	var poly := PackedVector2Array([
		pos + Vector2(-nw, neck_y),
		pos + Vector2(nw, neck_y),
		pos + Vector2(nw, sh_y),
		pos + Vector2(bw, bot_y),
		pos + Vector2(-bw, bot_y),
		pos + Vector2(-nw, sh_y),
	])
	draw_colored_polygon(poly, Color(col.r, col.g, col.b, 0.26))
	var liq := PackedVector2Array([
		pos + Vector2(-bw * 0.58, rad * 0.16),
		pos + Vector2(bw * 0.58, rad * 0.16),
		pos + Vector2(bw * 0.90, bot_y - 0.6),
		pos + Vector2(-bw * 0.90, bot_y - 0.6),
	])
	draw_colored_polygon(liq, Color(col.r, col.g, col.b, 0.85))
	poly.append(poly[0])
	draw_polyline(poly, col, 1.25, true)
	draw_line(pos + Vector2(-nw * 1.45, neck_y), pos + Vector2(nw * 1.45, neck_y), col, 1.35, true)


func _draw_cure_labs(st: SimState, placed: Array[Rect2]) -> void:
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var t: float = 0.0 if reduced else _time
	var is_old: bool = EraStyle.is_1919()
	var cy: Color = ThemeFactory.cb_color(Color(0.32, 0.86, 1.0) if not is_old else Color(0.55, 0.86, 0.80), Color(0.32, 0.88, 1.0))
	var f_lbl: Font = ThemeFactory.font_caps()
	var f_mono: Font = ThemeFactory.font_mono()
	var prog: float = clampf(st.research_progress / 100.0, 0.0, 1.0)

	if st.research_mobilized or st.research_deployed:
		var drawn: int = 0
		for entry in st.research_top_contributors:
			var cid: String = str(entry.get("region_id", ""))
			if not st.regions.has(cid):
				continue
			var rs: Dictionary = st.regions[cid]
			var pop: float = maxf(1.0, float(rs["pop"]))
			if float(rs["collapsed"]) / pop > 0.78 or int(rs["govt_stage"]) >= 7:
				continue
			var luv: Vector2 = map_view._lab_uv(cid)
			var sp: Vector2 = uv_to_screen(luv)
			if sp.x < 0.0 or sp.y < 52.0 or sp.y > size.y - 112.0:
				continue
			var is_lead: bool = (drawn == 0)
			var zoom_s: float = clampf(2.35 / maxf(1.2, _dist), 0.72, 1.28)
			var r_core: float = (11.5 if is_lead else 8.8) * zoom_s
			var pulse: float = 0.5 + 0.5 * sin(t * (3.6 if is_lead else 2.5) + float(drawn) * 1.7)
			if not reduced:
				var ring_f: float = fposmod(t * (0.48 if is_lead else 0.36) + float(drawn) * 0.33, 1.0)
				draw_arc(sp, lerpf(r_core * 1.1, r_core * (2.5 if is_lead else 2.0), ring_f), 0.0, TAU, 28, Color(cy.r, cy.g, cy.b, (1.0 - ring_f) * (0.42 if is_lead else 0.28)), 1.4, true)
			draw_circle(sp, r_core * 1.45, Color(cy.r, cy.g, cy.b, 0.14 + 0.08 * pulse))
			# Rotating segmented reticle
			var rot_a: float = t * (0.85 if is_lead else -0.58)
			var r_ret: float = r_core * 1.38
			for k in range(3):
				var a0: float = rot_a + float(k) * (TAU / 3.0)
				draw_arc(sp, r_ret, a0, a0 + 0.82, 12, Color(cy.r, cy.g, cy.b, 0.78 if is_lead else 0.52), 1.4, true)
			if is_lead:
				var rot_b: float = -t * 0.52
				for k in range(4):
					var b0: float = rot_b + float(k) * (TAU * 0.25)
					draw_arc(sp, r_ret + 3.4, b0, b0 + 0.42, 8, Color(cy.r, cy.g, cy.b, 0.36), 1.1, true)
			# Dark hex plate
			var hex := PackedVector2Array()
			for i in range(6):
				var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
				hex.append(sp + Vector2(cos(ang), sin(ang)) * r_core)
			draw_colored_polygon(hex, Color(0.03, 0.07, 0.10, 0.92))
			hex.append(hex[0])
			draw_polyline(hex, Color(cy.r, cy.g, cy.b, 0.85 if is_lead else 0.65), 1.3, true)
			if prog > 0.01:
				draw_arc(sp, r_core - 2.1, -PI * 0.5, -PI * 0.5 + TAU * prog, 24, Color(0.82, 0.98, 1.0, 0.92), 1.7, true)
			_draw_flask_glyph(sp, r_core * 0.66, Color(0.86, 0.98, 1.0, 0.96))
			if is_lead and sp.y + r_core + 20.0 < size.y - 114.0:
				var tag_s: String = "SERUM LAB" if is_old else "LEAD LAB"
				var tw: float = f_lbl.get_string_size(tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
				var pw: float = tw + 10.0
				var py: float = sp.y + r_core + 4.0
				var box := Rect2(sp.x - pw * 0.5, py, pw, 13.0)
				draw_rect(box, Color(0.02, 0.06, 0.09, 0.86), true)
				draw_rect(box, Color(cy.r, cy.g, cy.b, 0.68), false, 1.0)
				draw_string(f_lbl, Vector2(sp.x - tw * 0.5, py + 9.5), tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.84, 0.97, 1.0, 0.96))
				placed.append(box.grow(3.0))
			placed.append(Rect2(sp - Vector2(r_core + 4.0, r_core + 4.0), Vector2((r_core + 4.0) * 2.0, (r_core + 4.0) * 2.0)))
			drawn += 1
			if drawn >= 3:
				break

	# Project active disruption / Cure-release shockwaves onto the globe
	for lp in map_view._lab_pulses:
		var sp_p: Vector2 = uv_to_screen(lp["uv"] as Vector2)
		if sp_p.x < 0.0:
			continue
		var age: float = float(lp["age"])
		var dur: float = maxf(0.01, float(lp["dur"]))
		var f: float = clampf(age / dur, 0.0, 1.0)
		var ef: float = 1.0 - pow(1.0 - f, 3.0)
		var kind: String = str(lp["kind"])
		if kind == "disrupt":
			var dc: Color = ThemeFactory.cb_color(Color(1.0, 0.34, 0.22), Color(1.0, 0.52, 0.16))
			var am := Color(1.0, 0.76, 0.28)
			draw_arc(sp_p, lerpf(10.0, 48.0, ef), 0.0, TAU, 32, Color(dc.r, dc.g, dc.b, (1.0 - f) * 0.85), 2.4, true)
			draw_arc(sp_p, lerpf(6.0, 32.0, ef), 0.0, TAU, 24, Color(am.r, am.g, am.b, (1.0 - f) * 0.65), 1.4, true)
			if not reduced and f < 0.72:
				var ga: float = (1.0 - f / 0.72) * 0.85
				for k in range(4):
					var gy: float = sp_p.y + (float(k) - 1.5) * 6.5
					var jx: float = sin(t * 42.0 + float(k) * 5.7) * 9.0
					var gw: float = 16.0 + 10.0 * absf(cos(float(k) * 2.3 + t * 18.0))
					draw_rect(Rect2(sp_p.x - gw * 0.5 + jx, gy, gw, 2.0), Color(dc.r, dc.g, dc.b, ga), true)
			var txt: String = "−CURE"
			var tw_d: float = f_mono.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
			var ty_d: float = sp_p.y - 16.0 - 20.0 * ef
			var ta_d: float = (1.0 - smoothstep(0.55, 1.0, f)) * 0.95
			draw_string_outline(f_mono, Vector2(sp_p.x - tw_d * 0.5, ty_d), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 3, Color(0.04, 0.02, 0.02, ta_d))
			draw_string(f_mono, Vector2(sp_p.x - tw_d * 0.5, ty_d), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1.0, 0.72, 0.36, ta_d))
		elif kind == "cure_launch":
			for k in range(3):
				var f2: float = clampf((f - float(k) * 0.14) / 0.72, 0.0, 1.0)
				if f2 <= 0.0 or f2 >= 1.0:
					continue
				var ef2: float = 1.0 - pow(1.0 - f2, 2.6)
				draw_arc(sp_p, lerpf(10.0, 74.0 + float(k) * 20.0, ef2), 0.0, TAU, 40, Color(cy.r, cy.g, cy.b, (1.0 - f2) * 0.76), 2.5 - float(k) * 0.4, true)
			if f < 0.35:
				draw_circle(sp_p, lerpf(16.0, 6.0, f / 0.35), Color(0.88, 0.99, 1.0, (1.0 - f / 0.35) * 0.65))


func _draw_globe_plane(pos: Vector2, dir: Vector2, col: Color, sz: float) -> void:
	var p := Vector2(-dir.y, dir.x)
	var xf := Transform2D(dir * sz, p * sz, pos)
	var mesh: ArrayMesh = WorldMapView._shape_mesh("plane", [WorldMapView.PLANE_BODY])
	draw_mesh(mesh, null, xf.translated(Vector2(sz * 0.4, sz * 0.55)), Color(0.0, 0.0, 0.0, 0.35 * col.a))
	draw_mesh(mesh, null, xf, col)


func _draw_globe_ship(pos: Vector2, dir: Vector2, col: Color, sz: float, wake_col: Color = Color(0.75, 0.88, 0.96, 0.24)) -> void:
	var p := Vector2(-dir.y, dir.x)
	if WorldMapView._ship_hull.is_empty():
		WorldMapView._build_ship_shapes()
	var xf := Transform2D(dir * sz, p * sz, pos)
	if wake_col.a > 0.01:
		draw_mesh(WorldMapView._m_ship["wake"], null, xf, Color(wake_col.r, wake_col.g, wake_col.b, wake_col.a * col.a))
	draw_mesh(WorldMapView._m_ship["rim"], null, xf, Color(0.02, 0.03, 0.04, 0.55 * col.a))
	draw_mesh(WorldMapView._m_ship["hull"], null, xf, col)


func _draw_globe_ambient_traffic() -> void:
	var traffic_mode: String = str(GameState.settings.get("traffic", "full"))
	if traffic_mode == "off" or map_view._ambient_traffic.is_empty():
		return
	var cam_dir: Vector3 = _cam.position.normalized()
	var horizon_dot: float = 1.0 / _dist - 0.02
	var b: Basis = _basis()
	var g_sc: float = clampf(2.4 / maxf(1.2, _dist), 0.68, 1.20)
	var drawn: int = 0
	# Same rules as the flat map: a modest number on the visible face, none bunched together
	var max_v: int = 10 if traffic_mode == "light" else 18
	var placed := PackedVector2Array()
	var sep2: float = pow(40.0 * g_sc, 2.0)
	for tr in map_view._ambient_traffic:
		if not bool(tr.get("major", false)):
			continue
		var openness: float = float(tr["open"])
		if openness <= 0.15:
			continue
		var is_air: bool = str(tr["mode"]) == "air"
		var lane: Dictionary = tr.get("lane", {})
		var ph: Array = tr["phases"]
		var dirs: Array = tr["dirs"]
		var live: Array = tr["live"]
		if ph.is_empty() or float(live[0]) <= 0.05:
			continue
		var u: float = float(ph[0])
		var d: float = float(dirs[0])
		var edge_fade: float = smoothstep(0.0, 0.06, u) * smoothstep(1.0, 0.94, u)
		var vis: float = float(live[0]) * openness * edge_fade
		if vis <= 0.08:
			continue
		var p_now: Vector3
		var p_prev: Vector3
		if is_air:
			var a3: Vector3 = uv_to_local(tr["from_uv"] as Vector2)
			var b3: Vector3 = uv_to_local(tr["to_uv"] as Vector2)
			var u2: float = clampf(u - 0.035 * d, 0.0, 1.0)
			p_now = a3.slerp(b3, u) * (1.0 + 0.048 * sin(u * PI))
			p_prev = a3.slerp(b3, u2) * (1.0 + 0.048 * sin(u2 * PI))
		else:
			if lane.is_empty():
				continue
			var l1: Vector2 = map_view._lane_at(lane, u)[0]
			var l0: Vector2 = map_view._lane_at(lane, clampf(u - 0.025 * d, 0.0, 1.0))[0]
			p_now = uv_to_local(Vector2(fposmod(l1.x, 1.0), l1.y)) * 1.003
			p_prev = uv_to_local(Vector2(fposmod(l0.x, 1.0), l0.y)) * 1.003
		var wp_n: Vector3 = b * p_now
		if wp_n.dot(cam_dir) < horizon_dot:
			continue
		var sp_n: Vector2 = _cam.unproject_position(wp_n) + _off
		var wp_p: Vector3 = b * p_prev
		var sp_p: Vector2 = _cam.unproject_position(wp_p) + _off
		var hdir: Vector2 = (sp_n - sp_p).normalized() if sp_n.distance_squared_to(sp_p) > 0.25 else Vector2.RIGHT
		var crowded: bool = false
		for q in placed:
			if q.distance_squared_to(sp_n) < sep2:
				crowded = true
				break
		if crowded:
			continue
		placed.append(sp_n)
		# fade out toward the limb, so carriers don't crowd the planet's edge where everything is foreshortened
		vis *= smoothstep(horizon_dot, horizon_dot + 0.12, wp_n.dot(cam_dir))
		if is_air:
			if wp_p.dot(cam_dir) >= horizon_dot:
				draw_line(sp_p, sp_n, Color(0.90, 0.94, 1.0, 0.20 * vis), 1.0, true)
			_draw_globe_plane(sp_n, hdir, Color(0.92, 0.95, 0.98, 0.78 * vis), 4.2 * g_sc)
		else:
			_draw_globe_ship(sp_n, hdir, Color(0.84, 0.90, 0.95, 0.78 * vis), 3.8 * g_sc, Color(0.75, 0.88, 0.98, 0.22 * vis))
		drawn += 1
		if drawn >= max_v:
			break


func _draw_globe_cure_flights(st: SimState) -> void:
	if not st.research_mobilized or st.research_top_contributors.is_empty():
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var vt: float = 0.0 if reduced else map_view._veh_t
	var ships: bool = not bool(map_view.sim_data.era.get("flights", true))
	var lead_id: String = str(st.research_top_contributors[0]["region_id"])
	if ships:
		for ce in st.research_top_contributors:
			var cid: String = str(ce["region_id"])
			var cd: Dictionary = map_view.sim_data.region_by_id.get(cid, {})
			if not cd.is_empty() and not (cd.get("sea_links", []) as Array).is_empty() and map_view._ports.has(cid):
				lead_id = cid
				break
	if not map_view.sim_data.region_by_id.has(lead_id):
		return
	var lead_def: Dictionary = map_view.sim_data.region_by_id[lead_id]
	var count: int = 8 if st.research_deployed else mini(3, st.research_top_contributors.size())
	var targets: Array = ["usa", "gbr", "deu", "jpn", "chn", "bra", "aus", "zaf", "ind", "fra"]
	if ships:
		var sea_t: Array = []
		for lv in (lead_def.get("sea_links", []) as Array):
			var lid: String = str(lv)
			if map_view.sim_data.region_by_id.has(lid) and map_view._ports.has(lid):
				sea_t.append(lid)
		if sea_t.is_empty():
			return
		targets = sea_t.slice(0, 8)
		count = mini(count, targets.size())
	elif st.research_deployed:
		var sick: Array = []
		for r_def2 in map_view.sim_data.regions:
			var a2: float = float(st.regions[str(r_def2["id"])]["active"])
			if a2 >= 1000.0:
				sick.append([a2, str(r_def2["id"])])
		sick.sort_custom(func(x, y): return float(x[0]) > float(y[0]))
		if not sick.is_empty():
			targets.clear()
			for k in range(mini(10, sick.size())):
				targets.append(sick[k][1])

	var cam_dir: Vector3 = _cam.position.normalized()
	var horizon_dot: float = 1.0 / _dist - 0.04
	var b: Basis = _basis()
	var g_sc: float = clampf(2.4 / maxf(1.2, _dist), 0.72, 1.35)
	var cy: Color = ThemeFactory.cb_color(Color(0.35, 0.90, 1.0), Color(0.32, 0.88, 1.0))

	for i in range(count):
		var tid: String = str(targets[i % targets.size()]) if ships else (str(st.research_top_contributors[i]["region_id"]) if (not st.research_deployed and i < st.research_top_contributors.size()) else str(targets[i % targets.size()]))
		if tid == lead_id or not map_view.sim_data.region_by_id.has(tid):
			continue
		var lane: Dictionary = map_view._lane(lead_id, tid) if ships else {}
		if ships and lane.is_empty():
			continue
		var a3: Vector3 = uv_to_local(map_view._airport_uv(lead_def)) if not ships else Vector3.ZERO
		var b3: Vector3 = uv_to_local(map_view._airport_uv(map_view.sim_data.region_by_id[tid])) if not ships else Vector3.ZERO
		var u: float = fposmod(vt * (0.20 if st.research_deployed else 0.11) * (0.45 if ships else 1.0) + float(i) * 0.23, 1.0)
		var u_start: float = maxf(0.0, u - 0.24)
		# Faint full-route guide arc
		var r_pts := PackedVector2Array()
		var r_cols := PackedColorArray()
		var r_steps: int = 28
		for s in range(r_steps + 1):
			var fu: float = float(s) / float(r_steps)
			var p3: Vector3
			if ships:
				var luv: Vector2 = map_view._lane_at(lane, fu)[0]
				p3 = uv_to_local(Vector2(fposmod(luv.x, 1.0), luv.y)) * 1.004
			else:
				p3 = a3.slerp(b3, fu) * (1.0 + 0.068 * sin(fu * PI))
			var wp: Vector3 = b * p3
			var vis: bool = wp.dot(cam_dir) >= horizon_dot
			if vis:
				r_pts.append(_cam.unproject_position(wp) + _off)
				r_cols.append(Color(cy.r, cy.g, cy.b, 0.11 if st.research_deployed else 0.07))
			if (not vis or s == r_steps) and r_pts.size() >= 2:
				draw_polyline_colors(r_pts, r_cols, 1.0, true)
			if not vis:
				r_pts = PackedVector2Array()
				r_cols = PackedColorArray()
		# Luminous surgical-cyan contrail + oriented Cure plane / 1919 steamer
		var t_pts := PackedVector2Array()
		var t_cols := PackedColorArray()
		var head_pos := Vector2.ZERO
		var prev_pos := Vector2.ZERO
		var head_vis: bool = false
		var has_prev: bool = false
		var t_steps: int = 14
		for s in range(t_steps + 1):
			var frac: float = float(s) / float(t_steps)
			var fu2: float = lerpf(u_start, u, frac)
			var p3_t: Vector3
			if ships:
				var luv2: Vector2 = map_view._lane_at(lane, fu2)[0]
				p3_t = uv_to_local(Vector2(fposmod(luv2.x, 1.0), luv2.y)) * 1.004
			else:
				p3_t = a3.slerp(b3, fu2) * (1.0 + 0.068 * sin(fu2 * PI))
			var wp_t: Vector3 = b * p3_t
			var vis_t: bool = wp_t.dot(cam_dir) >= horizon_dot
			if vis_t:
				var sp_t: Vector2 = _cam.unproject_position(wp_t) + _off
				t_pts.append(sp_t)
				t_cols.append(Color(cy.r, cy.g, cy.b, 0.78 * frac * frac))
				if s == t_steps:
					head_pos = sp_t
					head_vis = true
				else:
					prev_pos = sp_t
					has_prev = true
			if (not vis_t or s == t_steps) and t_pts.size() >= 2:
				draw_polyline_colors(t_pts, t_cols, 1.9, true)
			if not vis_t:
				t_pts = PackedVector2Array()
				t_cols = PackedColorArray()
		if head_vis:
			var hdir: Vector2 = (head_pos - prev_pos).normalized() if (has_prev and head_pos.distance_squared_to(prev_pos) > 0.25) else Vector2.RIGHT
			draw_circle(head_pos, 7.0 * g_sc, Color(cy.r, cy.g, cy.b, 0.22))
			if ships:
				_draw_globe_ship(head_pos, hdir, Color(0.58, 0.95, 1.0, 0.96), 5.6 * g_sc, Color(0.40, 0.90, 1.0, 0.45))
			else:
				_draw_globe_plane(head_pos, hdir, Color(0.58, 0.96, 1.0, 0.98), 6.0 * g_sc)


func _draw_globe_ability_fx(st: SimState) -> void:
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var g_sc: float = clampf(2.4 / maxf(1.2, _dist), 0.72, 1.35)
	# Persistent buff halos on visible hemisphere
	if st.resonance_surge_ticks > 0 or st.puppet_ticks > 0 or st.dormancy_ticks > 0:
		var hot: Array = map_view._top_infected_uvs(5)
		var bc: Color = ThemeFactory.COL_AMBER if st.resonance_surge_ticks > 0 else (Color(0.92, 0.36, 0.88) if st.puppet_ticks > 0 else Color(0.46, 0.74, 1.0))
		var pulse: float = 0.5 if reduced else (0.5 + 0.5 * sin(_time * 3.0))
		for h in hot:
			var sp: Vector2 = uv_to_screen(h["uv"] as Vector2)
			if sp.x < 0.0: continue
			draw_arc(sp, (14.0 + 3.0 * pulse) * g_sc, 0.0, TAU, 24, Color(bc.r, bc.g, bc.b, 0.48), 1.5, true)
	# Active one-shot trigger bursts
	for af in map_view._ability_fx:
		var sp_e: Vector2 = uv_to_screen(af["uv"] as Vector2)
		if sp_e.x < 0.0:
			continue
		var p: float = clampf(float(af["age"]) / maxf(0.01, float(af["dur"])), 0.0, 1.0)
		var ef: float = 1.0 - pow(1.0 - p, 2.6)
		var fade: float = (1.0 - p) * (1.0 - p)
		var aid: String = str(af["id"])
		var col: Color = ThemeFactory.COL_AMBER
		if aid == "stabilize_drift": col = ThemeFactory.COL_VIOLET.lightened(0.24)
		elif aid == "puppet_hosts": col = Color(0.92, 0.36, 0.88)
		elif aid == "dormancy": col = Color(0.48, 0.78, 1.0)
		elif aid == "spore_volley": col = ThemeFactory.COL_EMERALD
		var r_wave: float = lerpf(105.0 * g_sc, 14.0 * g_sc, ef) if aid == "dormancy" else lerpf(12.0 * g_sc, 118.0 * g_sc, ef)
		draw_arc(sp_e, r_wave, 0.0, TAU, 36, Color(col.r, col.g, col.b, fade * 0.84), 2.4, true)
		draw_arc(sp_e, r_wave * 0.65, 0.0, TAU, 28, Color(col.r, col.g, col.b, fade * 0.48), 1.4, true)
