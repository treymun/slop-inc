class_name WorldMapView
extends Control

## High-performance Plague Inc-inspired Real-World Map Renderer for Slop Inc.
## Supports every country, organic creeping capillary spread via GPU shader,
## live ambient + infected red airplanes & ships, orange/blue bio-bubbles, and instant hover counters.

signal region_selected(region_id: String)
signal region_hovered(region_id: String)
signal collectible_clicked(collectible_id: int, screen_pos: Vector2)
signal cinematic_changed(active: bool)
signal token_arrived(is_cure: bool, index: int)
signal lens_changed(name: String)

const Conditions := preload("res://src/map/WorldConditions.gd")
const Traffic := preload("res://src/map/TrafficSymbols.gd")
var lens := "normal"
var chart := preload("res://src/map/WorldLens.gd").new()
const CHANNELS := ["normal","weather","services","traffic"]
var observation := 0
var campaign_days := 0.
var weather_centres := PackedVector4Array([Vector4.ZERO,Vector4.ZERO,Vector4.ZERO,Vector4.ZERO])


func set_lens(layer: String) -> void:
	if layer == lens or layer not in CHANNELS:
		return
	lens = layer
	observation = CHANNELS.find(lens)
	if _shader_mat:
		_shader_mat.set_shader_parameter("observation", observation)
	lens_changed.emit(lens)
	queue_redraw()


static func conditions(data: SimData, state: SimState, rid: String) -> Dictionary:
	return Conditions.sample(data, state, rid)

const MAP_ASPECT: float = 2.0
const MIN_ZOOM: float = 1.0
const MAX_ZOOM: float = 6.5
const SPREAD_W: int = 1600
const SPREAD_H: int = 800
const SPREAD_TOTAL: int = 1280000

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
## Screen pixels covered by the HUD on each side (left, top, right, bottom). The camera may pan the map's edge
## in as far as the inner edge of these, so countries under a side panel (Japan, Australia under the country
## picker) can always be dragged into the clear part of the screen; focus_region centres there too.
var view_insets: Vector4 = Vector4.ZERO
## Visible floating parts of the HUD in map coordinates. The outer frame
## belongs in view_insets. Shared by the map, globe and report cards.
var label_exclusions:Array[Rect2]=[]
## Photo mode hides the interactive layer on either projection and keeps
## cameras, weather, simulation colours and vehicles live. Don't consume
## invisible tokens or replace a selection when panning for a picture.
var photo_clean := false:
	set(value):
		if photo_clean == value:
			return
		photo_clean = value
		_pressed_report = ""
		if value:
			hovered_region_id = ""
			mouse_default_cursor_shape = Control.CURSOR_ARROW
			chart.clear_hits()
		if is_instance_valid(_pip):
			_pip.visible = not value and not _pip_ev.is_empty()
		refresh_gpu_state()
		if is_instance_valid(globe):
			globe.photo_visibility_changed()
		queue_redraw()

## 0..1. Replays on the results screen set this: dead land is drawn as pale ash, the map sits lighter and the
## clouds thin out, so a won game (nearly every country dead) stays readable.
var replay_lift: float = 0.0

var _dragging: bool = false
var _drag_moved: bool = false
var _drag_start: Vector2 = Vector2.ZERO
var _pressed_report := ""
var _drag_last: Vector2 = Vector2.ZERO
var _time_sec: float = 0.0
var globe_active: bool = false # set by GlobeView: flat map stops drawing but keeps simulating visuals
var globe: GlobeView = null
var sun_lon_override: float = NAN # set (radians) to pin the subsolar longitude: the menu globe keeps its night side facing you
# Era ambience (1919 telegraph lines, 2019 contrails, modern satellites): eased in and out so it fades under
# overlays (other map lenses, cinematics, the origin picker, replays) and never shows at close zoom
var _era_fx_a: float = 0.0
var _telegraph: Array = []        # [{pts, cum, total, a, b, code, period, off}] built once per era
var _telegraph_era: String = "-"
var _telegraph_mesh: ArrayMesh = null
# Daily infected count per country for the hover card's curve (the sim's own snapshots are 3+ days apart
# and rounded to 0.1% of the population, too coarse for a small outbreak). Updated at each new game day.
const HIST_DAYS: int = 60
var _hist: Dictionary = {}        # region id -> PackedFloat32Array, oldest first, at most HIST_DAYS
var _hist_day: int = -1
var _hist_state: SimState = null
var hover_card_enabled: bool = true
var tooltip_avoid_rect: Rect2 = Rect2()
var label_clip_left: float = 0.0   # country names left of this x are not drawn (main menu column)
var label_clip_right: float = 0.0  # ...nor names reaching into this much of the right edge (side panels)   # screen area the hover card stays out of (the tutorial coach)
var _hover_since: float = 0.0 # off for the main-menu background map
var tooltip_avoid_right: float = 0.0 # set by GameSession while the country panel is open
var tick_frac: float = 0.0 # fraction of the next sim tick elapsed (set by GameSession) for smooth carrier motion

# GPU map resources (256x8 RGBAF summary + 400x200 live spatial cellular contagion grid!)
var _map_rect: ColorRect
## Copies of the map drawn past its east and west edges (the 180th meridian joins up), so a map panned out from
## under a side panel never shows empty space beside it. Each is clipped to the strip it fills.
var _wrap_clips: Array[Control] = []
var _wrap_rects: Array[ColorRect] = []
var _shader_mat: ShaderMaterial
var _desktop_layers := false
var _full_atlas := false
var _state_img: Image
var _state_tex: ImageTexture
var _hit_img: Image
var _hit_w: int = 0
var _hit_h: int = 0
var _spread_id_tex: Texture2D
var _rank_bytes: PackedByteArray = PackedByteArray()
var _spark_rng := RandomNumberGenerator.new()

# Static spread grid (precomputed offline by tools/build_spread_layers.py)
var _country_cells: Array = []              # Array[PackedInt32Array] of grid cells per country
const COV_STRIDE: int = 5                    # per country: outbreak 0, dead share, Cure, outbreak 1, outbreak 2
var _cov_target: PackedFloat32Array          # n*5 coverage targets
var _cov_disp: PackedFloat32Array            # n*5 smoothed coverage shown on the GPU
var _pocket_layers: PackedInt32Array         # n*2: rank layer of outbreaks 1 and 2 (-1 = none)
var _country_meta: PackedFloat32Array        # n*4: anarchy, hospital strain, quarantine, spread speed
var _sun_lon: float = 0.0
var _sun_dec: float = 0.0
var _grid_outage := PackedFloat32Array()  # visual-only power loss by country, shared with the skyline
var _cov_spark_mark: PackedFloat32Array      # n*2: coverage at the last spark burst (inf, cure)
var _entry_layer: PackedInt32Array           # n: rank layer (entry district) per country
var _risen_share: PackedFloat32Array         # n: Revenant: walking dead as a share of the country's dead (state row 3 alpha)
# Infection age: per outbreak, a lagging copy of its coverage (game-time EMA). The band between the lag
# and the current coverage is "fresh" (infected in roughly the last week); everything inside is settled.
const AGE_TAU_DAYS: float = 7.0
var _age_lag: PackedFloat32Array             # n*3: lagged coverage per outbreak
var _age_layer: PackedInt32Array             # n*3: draw layer the lag belongs to (reset when it changes)
var _age_day: float = -1.0
const BORDER_LAYER0: int = 9                 # rank layers 9..16: entry along the border with land_links[k]

# Ephemeral visual FX + ambient live planes & ships
var _region_flash: Dictionary = {}
var _border_snap_t: Dictionary = {}  # rid -> float 0..1 transient border-lockdown snap flash
var _prev_hub_state: Dictionary = {} # rid -> [land_open, air_open, sea_open, govt_stage]
var _closure_flashes: Array = []     # {rid, uv, kind, label, age, dur}
var _lab_pulses: Array = []          # {rid, uv, kind, age, dur} ("disrupt" | "cure_launch")
# Screen boxes of this frame's markers (Cure labs, Patient Zero, closure plates, tokens). Country names step
# around them rather than sit underneath; rebuilt every _draw().
var _marker_rects: Array[Rect2] = []
## Markers drawn over the map by someone else (the results replay's origin tag), in this view's coordinates:
## country names step around these too.
var extra_marker_rects: Array[Rect2] = []
var _ability_fx: Array = []          # {id, uv, targets, age, dur} archetype active-ability bursts
var _shockwaves: Array = []
var _border_sparks: Array = [] # {from_uv: Vector2, to_uv: Vector2, age: float, duration: float}
var _case_sparks: Array = []   # {uv: Vector2, age: float, dur: float, is_cure: bool}
var _city_pulses: Array = []   # {uv, age, dur, big}: a city falling to the infection (front passes its rank)
var _city_mark: PackedFloat32Array = PackedFloat32Array()  # per country: coverage already checked for city flips
var _city_ranks: Dictionary = {}  # "idx:layer" -> Array of [rank, uv, weight] for the country's districts
var _pop_particles: Array = [] # {pos: Vector2, vel: Vector2, col: Color, age: float, dur: float}
var _float_texts: Array = []
var _ambient_traffic: Array = [] # {from_uv, to_uv, mode, phase, speed, from_id, to_id}
# Vehicle clock: advances with game speed (0 while paused or a full-screen panel is open). GameSession
# sets world_speed every frame; the main menu leaves it at 1.
var world_speed: float = 1.0
var _veh_t: float = 0.0
var _traffic_dirty := true
var _ports: Dictionary = {}     # country id -> Vector2 uv of its dock (data/geo/sea_lanes.json)
var _lanes_raw: Dictionary = {} # "a|b" -> Array of [u, v], a < b
var _lane_cache: Dictionary = {}
var _arc_cache: Dictionary = {}  # flight paths: "a>b" uv key -> lane-shaped dict (see _air_arc)
# Screen positions of the plague's own carriers and the Cure's, from the last frame: ordinary traffic keeps clear
var _prio_pts := PackedVector2Array()
var _prio_pts_next := PackedVector2Array()

# Cinematic moments: a short, skippable camera push-in with letterbox bars and a title card
const CINE_DUR: float = 4.6
var _cine: Dictionary = {}
var _cine_last: float = -999.0
const PIP_DUR: float = 7.0
var _pip: Control = null          # event cam inset (clips its own map)
var _pip_map: ColorRect = null
var _pip_mat: ShaderMaterial = null
var _pip_fx: Control = null
var _pip_film: ColorRect = null   # 1919 event cam: old-film filter
var _pip_ev: Dictionary = {}      # {rid, title, sub, col, uv, span, t}
var _pip_queue: Array = []        # events waiting their turn (at most two)
var _pip_hold: float = 0.0
var pip_suppressed: bool = false
var _token_seen: Dictionary = {} # collectible id -> time first drawn (pop-in animation)
# Collect feedback: hex shards burst out, then motes fly to the DNA counter (or the Cure bar)
var fly_target_dna: Vector2 = Vector2(-1, -1)  # screen position in this control, set by GameSession
var fly_target_cure: Vector2 = Vector2(-1, -1)
var _shards: Array = []   # {pos, vel, rot, spin, col, age, dur, size}
var _flyers: Array = []   # {p0, c, p2, col, age, dur, delay, is_cure, idx}

func _ready() -> void:
	sim_data = SimData.get_shared()
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_setup_gpu_map()
	_setup_pip()
	_load_hit_map()
	_init_spatial_grid()
	_load_sea_lanes()
	_init_ambient_traffic()
	set_process(true)


func _atlas_detail(enabled: bool) -> void:
	if not _desktop_layers or enabled == _full_atlas:
		return
	_full_atlas = enabled
	# Desktop terrain and city detail alone consume several hundred
	# megabytes. Never allocate these layers on a Low preset launch.
	# Keep the bathymetry, ID masks, spread ranks and population intact.
	var art := {
		"relief_hd_tex":"res://assets/map/world_relief_hd.png",
		"river_hd_tex":"res://assets/map/world_rivers_hd.png",
		"detail_tex":"res://assets/map/world_detail.png",
	}
	for key in art:
		var layer: Texture2D = load(art[key]) if enabled else null
		_shader_mat.set_shader_parameter(key,layer)
		if _pip_mat: _pip_mat.set_shader_parameter(key,layer)


func _setup_gpu_map() -> void:
	_map_rect = ColorRect.new()
	_map_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map_rect.show_behind_parent = true
	add_child(_map_rect)

	var shader: Shader = load("res://assets/shaders/world_map.gdshader")
	_shader_mat = ShaderMaterial.new()
	_shader_mat.shader = shader
	# The Compatibility renderer (the web build) has only 8 texture slots for this shader: it reads packed copies
	# from assets/map/web instead (tools/make_web_maps.py; WEB_PACKED in world_map.gdshader)
	var packed: bool = RenderingServer.get_current_rendering_method() == "gl_compatibility"
	var map_dir: String = "res://assets/map/web/" if packed else "res://assets/map/"
	_shader_mat.set_shader_parameter("base_tex", load(sim_data.atlas_path(map_dir + "world_base.png")))
	_shader_mat.set_shader_parameter("border_mask_tex", load(sim_data.atlas_path("res://assets/map/world_border_mask.png")))

	_state_img = Image.create(256, 8, false, Image.FORMAT_RGBAF)
	_state_img.fill(Color(0, 0, 0, 0))
	_state_tex = ImageTexture.create_from_image(_state_img)
	_shader_mat.set_shader_parameter("state_tex", _state_tex)

	_shader_mat.set_shader_parameter("pop_tex", load("res://assets/map/world_population.png"))
	_shader_mat.set_shader_parameter("terrain_tex", load("res://assets/map/world_terrain.png"))
	_spread_id_tex = load(sim_data.atlas_path("res://assets/map/spread_id.png"))
	var rank_tex: Texture2D = load(sim_data.atlas_path(map_dir + "spread_ranks.png"))
	_shader_mat.set_shader_parameter("rank_tex", rank_tex)
	if packed:
		_shader_mat.set_shader_parameter("hd_pack_tex", load("res://assets/map/web/world_hd_pack_8k.png"))
		_shader_mat.set_shader_parameter("detail_tex", load("res://assets/map/web/world_detail_8k.png"))
	else:
		_shader_mat.set_shader_parameter("region_id_tex", load(sim_data.atlas_path("res://assets/map/world_region_id.png")))
		_shader_mat.set_shader_parameter("spread_id_tex", _spread_id_tex)
		_shader_mat.set_shader_parameter("bathy_tex", load("res://assets/map/world_bathy.png"))
		_shader_mat.set_shader_parameter("habitat_tex", load("res://assets/map/world_habitat.res"))
		_desktop_layers = true
		_atlas_detail(bool(GameState.settings.get("map_detail",true)))
	if rank_tex != null:
		var rimg: Image = rank_tex.get_image()
		if rimg != null:
			if rimg.is_compressed():
				rimg.decompress()
			rimg.convert(Image.FORMAT_RGB8)
			_rank_bytes = rimg.get_data()

	_map_rect.material = _shader_mat
	for _i in range(2):
		var clip := Control.new()
		clip.clip_contents = true
		clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		clip.show_behind_parent = true
		clip.visible = false
		add_child(clip)
		var wr := ColorRect.new()
		wr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		wr.material = _shader_mat
		clip.add_child(wr)
		_wrap_clips.append(clip)
		_wrap_rects.append(wr)


func _load_hit_map() -> void:
	var tex: Texture2D = load(sim_data.atlas_path("res://assets/map/world_hit_id.png"))
	if tex != null:
		_hit_img = tex.get_image()
		if _hit_img != null:
			_hit_w = _hit_img.get_width()
			_hit_h = _hit_img.get_height()


func _init_spatial_grid() -> void:
	var n_reg: int = sim_data.regions.size()
	_country_cells.clear()
	_cov_target = PackedFloat32Array()
	_cov_target.resize(n_reg * COV_STRIDE)
	_cov_disp = PackedFloat32Array()
	_cov_disp.resize(n_reg * COV_STRIDE)
	_pocket_layers = PackedInt32Array()
	_pocket_layers.resize(n_reg * 2)
	_pocket_layers.fill(-1)
	_country_meta = PackedFloat32Array()
	_country_meta.resize(n_reg * 4)
	_cov_spark_mark = PackedFloat32Array()
	_cov_spark_mark.resize(n_reg * 2)
	_entry_layer = PackedInt32Array()
	_entry_layer.resize(n_reg)
	_risen_share = PackedFloat32Array()
	_risen_share.resize(n_reg)
	_grid_outage.resize(n_reg)
	_age_lag = PackedFloat32Array()
	_age_lag.resize(n_reg * 3)
	_age_layer = PackedInt32Array()
	_age_layer.resize(n_reg * 3)
	_age_layer.fill(-1)
	_age_day = -1.0
	_spark_rng.seed = 424242

	var lists: Array = []
	for _i in range(n_reg):
		lists.append([])
	if _spread_id_tex != null:
		var img: Image = _spread_id_tex.get_image()
		if img != null:
			if img.is_compressed():
				img.decompress()
			img.convert(Image.FORMAT_R8)
			var data: PackedByteArray = img.get_data()
			var total: int = mini(data.size(), SPREAD_TOTAL)
			for cell in range(total):
				var v: int = data[cell]
				if v > 0 and v <= n_reg:
					(lists[v - 1] as Array).append(cell)
	for i in range(n_reg):
		_country_cells.append(PackedInt32Array(lists[i]))


func _reset_spatial_grid() -> void:
	_case_sparks.clear()
	_city_pulses.clear()
	_city_mark = PackedFloat32Array()
	_cov_target.fill(0.0)
	_cov_disp.fill(0.0)
	_cov_spark_mark.fill(0.0)
	_pocket_layers.fill(-1)
	_age_lag.fill(0.0)
	_age_layer.fill(-1)
	_age_day = -1.0


func _cell_rank(cell: int, layer: int) -> float:
	var gx: int = cell % SPREAD_W
	var gy: int = cell / SPREAD_W + layer * SPREAD_H
	var bi: int = (gy * SPREAD_W + gx) * 3
	if bi + 1 >= _rank_bytes.size():
		return 1.0
	return float(int(_rank_bytes[bi]) * 256 + int(_rank_bytes[bi + 1])) / 65535.0


## Eases each outbreak's lag toward its coverage in game time. A new outbreak (or one now drawn from a
## different layer) starts with no settled area, so all of it reads as fresh.
func _update_age(idx: int, layers: Array, covs: Array, k: float, reset: bool) -> void:
	for p in range(3):
		var i3: int = idx * 3 + p
		var cov: float = float(covs[p])
		var lay: int = int(layers[p])
		if reset:
			_age_lag[i3] = cov
		elif _age_layer[i3] != lay:
			_age_lag[i3] = 0.0
		else:
			_age_lag[i3] += (cov - _age_lag[i3]) * k
		_age_lag[i3] = minf(_age_lag[i3], cov)
		_age_layer[i3] = lay


func _write_cov_row(idx: int) -> void:
	var b: int = idx * COV_STRIDE
	_state_img.set_pixel(idx, 3, Color(_cov_disp[b], _cov_disp[b + 1], _cov_disp[b + 2], _risen_share[idx] if idx < _risen_share.size() else 0.0))
	# Row 6: width of the fresh band per outbreak, in rank units (coverage minus its lagged copy)
	if not _age_lag.is_empty():
		var a3: int = idx * 3
		_state_img.set_pixel(idx, 6, Color(maxf(_cov_target[b] - _age_lag[a3], 0.0), maxf(_cov_target[b + 3] - _age_lag[a3 + 1], 0.0), maxf(_cov_target[b + 4] - _age_lag[a3 + 2], 0.0), _grid_outage[idx]))
	_state_img.set_pixel(idx, 5, Color(float(_pocket_layers[idx * 2]), _cov_disp[b + 3], float(_pocket_layers[idx * 2 + 1]), _cov_disp[b + 4]))


## A city falls when the front passes its arrival rank: a bright pulse rings out from it, bigger for big cities.
func _check_city_flips(idx: int, cov: float) -> void:
	if _city_mark.size() != _entry_layer.size():
		_city_mark.resize(_entry_layer.size())
		for i in range(_city_mark.size()):
			_city_mark[i] = _cov_disp[i * COV_STRIDE]
	var prev: float = _city_mark[idx]
	if cov <= prev:
		_city_mark[idx] = minf(prev, cov)
		return
	_city_mark[idx] = cov
	var layer: int = _entry_layer[idx]
	var key: String = "%d:%d" % [idx, layer]
	if not _city_ranks.has(key):
		var lst: Array = []
		var r_def: Dictionary = sim_data.region_by_index[idx]
		for d in r_def.get("districts", []):
			var duv := Vector2(float(d[0]), float(d[1]))
			var cell: int = clampi(int(duv.y * SPREAD_H), 0, SPREAD_H - 1) * SPREAD_W + clampi(int(duv.x * SPREAD_W), 0, SPREAD_W - 1)
			lst.append([_cell_rank(cell, layer), duv, float(d[2])])
		_city_ranks[key] = lst
	# At most two pulses per country and six on screen at once, so a fast spread doesn't turn into ring soup
	var in_country: int = 0
	for cp0 in _city_pulses:
		if int(cp0.get("idx", -1)) == idx:
			in_country += 1
	for c in _city_ranks[key]:
		var rk: float = float(c[0])
		if rk > prev and rk <= cov and float(c[2]) >= 0.06 and _city_pulses.size() < 6 and in_country < 2:
			_city_pulses.append({"uv": c[1], "age": 0.0, "dur": 1.6, "big": clampf(float(c[2]) * 2.5, 0.35, 1.0), "idx": idx})
			in_country += 1


func _draw_city_pulses() -> void:
	for cp in _city_pulses:
		var p: float = clampf(float(cp["age"]) / float(cp["dur"]), 0.0, 1.0)
		var pos: Vector2 = uv_to_screen(cp["uv"])
		if pos.x < -60 or pos.x > size.x + 60 or pos.y < -60 or pos.y > size.y + 60:
			continue
		var big: float = float(cp["big"])
		var sc: float = clampf(0.7 + zoom * 0.18, 0.8, 1.8) * (0.6 + 0.7 * big)
		var a: float = (1.0 - p)
		# flash, then two rings racing out
		_dot(pos, (3.5 + 9.0 * (1.0 - p)) * sc * (1.0 - p * 0.6), Color(1.0, 0.45, 0.25, 0.30 * a * a))
		_dot(pos, 2.2 * sc, Color(1.0, 0.85, 0.7, a))
		for k in range(2):
			var pk: float = clampf(p * 1.25 - float(k) * 0.22, 0.0, 1.0)
			if pk <= 0.0:
				continue
			draw_arc(pos, lerpf(3.0, 26.0, sqrt(pk)) * sc, 0.0, TAU, 28, Color(1.0, 0.22, 0.14, 0.75 * (1.0 - pk)), 1.6 - 0.6 * pk, true)


# Pops a couple of tiny case sparks right on the advancing front of a country.
func _spawn_front_sparks(idx: int, cov: float, layer: int, is_cure: bool) -> void:
	var cells: PackedInt32Array = _country_cells[idx]
	var n: int = cells.size()
	if n == 0 or _case_sparks.size() >= 48:
		return
	var added: int = 0
	for _try in range(28):
		var cell: int = cells[_spark_rng.randi() % n]
		var rk: float = _cell_rank(cell, layer)
		if rk <= cov and rk >= cov - 0.06:
			_case_sparks.append({
				"uv": Vector2((float(cell % SPREAD_W) + _spark_rng.randf()) / float(SPREAD_W), (float(cell / SPREAD_W) + _spark_rng.randf()) / float(SPREAD_H)),
				"age": 0.0, "dur": 0.6, "is_cure": is_cure,
			})
			added += 1
			if added >= 2:
				return


var _layer_origin_cache: Dictionary = {} # "idx:layer:src" -> Vector2 uv

## Where an outbreak drawn with `layer` starts: the earliest-ranked cell. For border layers several cells
## tie along the border, so take the one closest to the neighbour it came from.
func _layer_origin_uv(idx: int, layer: int, src_id: String = "") -> Vector2:
	var key: String = "%d:%d:%s" % [idx, layer, src_id]
	if _layer_origin_cache.has(key):
		return _layer_origin_cache[key]
	var cells: PackedInt32Array = _country_cells[idx] if idx < _country_cells.size() else PackedInt32Array()
	var r_def: Dictionary = sim_data.region_by_index[idx]
	var fallback := Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
	if cells.is_empty():
		return fallback
	var target := Vector2(-1, -1)
	if src_id != "" and sim_data.region_by_id.has(src_id):
		var sc: Array = sim_data.region_by_id[src_id]["uv_center"]
		target = Vector2(float(sc[0]), float(sc[1]))
	var best: int = -1
	var best_score: float = 1e9
	for cell in cells:
		var rk: float = _cell_rank(cell, layer)
		if rk > 0.03:
			continue
		var uv := Vector2((float(cell % SPREAD_W) + 0.5) / float(SPREAD_W), (float(cell / SPREAD_W) + 0.5) / float(SPREAD_H))
		var score: float = rk
		if target.x >= 0.0:
			var d := uv - target
			d.x = wrapf(d.x, -0.5, 0.5) * 2.0
			score = d.length()
		if score < best_score:
			best_score = score
			best = cell
	var out: Vector2 = fallback
	if best >= 0:
		out = Vector2((float(best % SPREAD_W) + 0.5) / float(SPREAD_W), (float(best / SPREAD_W) + 0.5) / float(SPREAD_H))
	_layer_origin_cache[key] = out
	return out


## Which rank layer to draw an outbreak with. An outbreak that crossed a land border is drawn spreading
## in from that border (border layers, built by tools/build_spread_layers.py); everything else grows from
## its landing city. Purely visual: the simulation's own outbreak uses its district either way.
func _draw_layer_for(r_def: Dictionary, rs: Dictionary, district: int) -> int:
	if rs.is_empty():
		return district
	var pf: Dictionary = rs.get("pocket_from", {})
	if pf.is_empty():
		return district
	var src: String = str(pf.get(str(district), ""))
	if src == "":
		return district
	var k: int = (r_def["land_links"] as Array).find(src)
	if k < 0 or k >= 8:
		return district
	return BORDER_LAYER0 + k


## Share of a country's land (in arrival-rank units from `layer`) to paint for `share` of its people.
## Mostly the populated area those people live in (cities and corridors first), with a little
## linear area so rural countries still show their outbreak; capped at the simulation's front.
## Tiny outbreaks (a handful of cases) stay a pin-point.
func _vis_area(rid: String, layer: int, share: float, cases: float, cap: float) -> float:
	if share <= 0.0 and cases < 0.5:
		return 0.0
	var a: float = clampf(share, 0.0, 1.0)
	var area: float = lerpf(sim_data.area_for_pop(rid, layer, minf(1.0, a * 1.12)), a, 0.3)
	if cases < 2000.0:
		area = minf(area, 0.0012 + 0.006 * sqrt(maxf(cases, 0.0) / 2000.0))
	return clampf(minf(area, maxf(cap, 0.0012)), 0.0008, 1.0)


# Eases the displayed coverage toward the simulation's target so fronts creep smoothly
# between sim ticks instead of jumping. Returns true when anything moved.
func _advance_coverage(delta: float) -> bool:
	if _cov_disp.is_empty():
		return false
	var moved: bool = false
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var allow_fx: bool = (not reduced and playback_snapshot.is_empty() and sim_state != null and (map_mode == 0 or map_mode == 3))
	var k: float = 1.0 if reduced else clampf(delta * 2.4, 0.0, 1.0)
	var n_reg: int = _entry_layer.size()
	for idx in range(n_reg):
		var row_moved: bool = false
		for c in range(COV_STRIDE):
			var i3: int = idx * COV_STRIDE + c
			var d: float = _cov_disp[i3]
			var tg: float = _cov_target[i3]
			var diff: float = tg - d
			if absf(diff) < 0.00002:
				if d != tg:
					_cov_disp[i3] = tg
					row_moved = true
				continue
			var step: float = diff * k
			var min_step: float = delta * 0.015
			if absf(step) < min_step:
				step = clampf(diff, -min_step, min_step)
			_cov_disp[i3] = d + step
			row_moved = true
		if row_moved:
			moved = true
			_write_cov_row(idx)
			if allow_fx:
				var inf_now: float = _cov_disp[idx * COV_STRIDE]
				if inf_now - _cov_spark_mark[idx * 2] > 0.012 and inf_now < 0.995:
					_cov_spark_mark[idx * 2] = inf_now
					_spawn_front_sparks(idx, inf_now, _entry_layer[idx], false)
				_check_city_flips(idx, inf_now)
				var cure_now: float = _cov_disp[idx * COV_STRIDE + 2]
				if cure_now - _cov_spark_mark[idx * 2 + 1] > 0.015 and cure_now < 0.995:
					_cov_spark_mark[idx * 2 + 1] = cure_now
					_spawn_front_sparks(idx, cure_now, 8, true)
	return moved


func _load_sea_lanes() -> void:
	var f := FileAccess.open(sim_data.atlas_path("res://data/geo/sea_lanes.json"), FileAccess.READ)
	if f == null:
		return
	var d: Variant = JSON.parse_string(f.get_as_text())
	if typeof(d) != TYPE_DICTIONARY:
		return
	for k in (d["ports"] as Dictionary).keys():
		var p2: Array = d["ports"][k]
		_ports[str(k)] = Vector2(float(p2[0]), float(p2[1]))
	_lanes_raw = d["lanes"]


## Where a country's planes land: its biggest city.
func _airport_uv(r_def: Dictionary) -> Vector2:
	var dl: Array = r_def.get("districts", [])
	if not dl.is_empty():
		return Vector2(float(dl[0][0]), float(dl[0][1]))
	return Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))


## Where a country's ships dock: just off its main harbour coast.
func _port_uv(rid: String) -> Vector2:
	if _ports.has(rid):
		return _ports[rid]
	var r_def: Dictionary = sim_data.region_by_id.get(rid, {})
	return _airport_uv(r_def) if not r_def.is_empty() else Vector2.ZERO


## A water-only shipping lane from a to b (uv points, continuous across the date line), with its
## cumulative length; empty if the two countries have no lane.
func _lane(a: String, b: String) -> Dictionary:
	var key: String = a + ">" + b
	if _lane_cache.has(key):
		return _lane_cache[key]
	var raw_key: String = (a + "|" + b) if a < b else (b + "|" + a)
	var out: Dictionary = {}
	if _lanes_raw.has(raw_key):
		var raw: Array = _lanes_raw[raw_key]
		var pts := PackedVector2Array()
		for q in raw:
			pts.append(Vector2(float(q[0]), float(q[1])))
		if a > b:
			pts.reverse()
		var cum := PackedFloat32Array([0.0])
		for i in range(1, pts.size()):
			cum.append(cum[i - 1] + pts[i - 1].distance_to(pts[i]))
		out = {"pts": pts, "cum": cum, "total": maxf(cum[cum.size() - 1], 0.0001)}
	_lane_cache[key] = out
	return out


## Point (uv, may lie past the date line) at arc distance d along a lane.
func _lane_point(lane: Dictionary, d: float) -> Vector2:
	var pts: PackedVector2Array = lane["pts"]
	var cum: PackedFloat32Array = lane["cum"]
	var target: float = clampf(d, 0.0, float(lane["total"]))
	var lo: int = 0
	var hi: int = cum.size() - 1
	while hi - lo > 1:
		var mid: int = (lo + hi) / 2
		if cum[mid] <= target: lo = mid
		else: hi = mid
	var seg: float = maxf(cum[hi] - cum[lo], 0.000001)
	return pts[lo].lerp(pts[hi], clampf((target - cum[lo]) / seg, 0.0, 1.0))


## Point (uv) and heading along a lane at fraction f of its length. The heading is the chord across a
## short look-ahead/look-behind window, so ships and planes turn smoothly instead of snapping at corners.
func _lane_at(lane: Dictionary, f: float) -> Array:
	var total: float = float(lane["total"])
	var d: float = clampf(f, 0.0, 1.0) * total
	var w: float = minf(0.006, total * 0.04)
	var ahead: Vector2 = _lane_point(lane, d + w) - _lane_point(lane, d - w)
	return [_lane_point(lane, d), ahead.normalized() if ahead.length() > 0.0 else Vector2.RIGHT]


## Flight path between two airports: the great circle (bending toward the pole like real routes),
## kept on the map, plus a gentle bow so short hops still read as flights. Lane-shaped (pts/cum/total),
## continuous across the date line (u may leave 0..1; drawing wraps it).
func _air_arc(a_uv: Vector2, b_uv: Vector2) -> Dictionary:
	var key: String = "%.4f,%.4f>%.4f,%.4f" % [a_uv.x, a_uv.y, b_uv.x, b_uv.y]
	if _arc_cache.has(key):
		return _arc_cache[key]
	var A: Vector3 = _uv_to_unit(a_uv)
	var B: Vector3 = _uv_to_unit(b_uv)
	var om: float = acos(clampf(A.dot(B), -1.0, 1.0))
	var n: int = clampi(int(om * 36.0) + 10, 10, 64)
	var gc := PackedVector2Array()
	var last_x: float = a_uv.x
	for i in range(n + 1):
		var t: float = float(i) / float(n)
		var P: Vector3 = A if om < 0.00001 else (A * sin((1.0 - t) * om) + B * sin(t * om)) / sin(om)
		var uv: Vector2 = _unit_to_uv(P)
		while uv.x - last_x > 0.5: uv.x -= 1.0
		while last_x - uv.x > 0.5: uv.x += 1.0
		last_x = uv.x
		gc.append(uv)
	# Keep polar routes on the map: scale the great-circle bend back until it stays inside 78N..52S
	var a0: Vector2 = gc[0]
	var b0: Vector2 = gc[n]
	var v_top: float = (82.5 - 78.0) / 139.0
	var v_bot: float = (82.5 + 52.0) / 139.0
	var s: float = 1.0
	for i in range(n + 1):
		var straight_v: float = lerpf(a0.y, b0.y, float(i) / float(n))
		var dv: float = gc[i].y - straight_v
		if gc[i].y < v_top and dv < 0.0:
			s = minf(s, (v_top - straight_v) / dv)
		elif gc[i].y > v_bot and dv > 0.0:
			s = minf(s, (v_bot - straight_v) / dv)
	s = clampf(s, 0.0, 1.0)
	# Bow toward the nearer pole, measured in map-shaped space (x is twice as wide as y)
	var chord := Vector2((b0.x - a0.x) * 2.0, b0.y - a0.y)
	var nrm := Vector2(-chord.y, chord.x).normalized()
	var north: bool = (a0.y + b0.y) * 0.5 < 82.5 / 139.0
	if (nrm.y < 0.0) != north:
		nrm = -nrm
	var bow: float = chord.length() * 0.06
	var pts := PackedVector2Array()
	for i in range(n + 1):
		var t: float = float(i) / float(n)
		var straight: Vector2 = a0.lerp(b0, t)
		var q: Vector2 = straight + (gc[i] - straight) * s + Vector2(nrm.x * 0.5, nrm.y) * sin(PI * t) * bow
		q.y = clampf(q.y, v_top * 0.6, 0.99)
		pts.append(q)
	var cum := PackedFloat32Array([0.0])
	for i in range(1, pts.size()):
		cum.append(cum[i - 1] + pts[i - 1].distance_to(pts[i]))
	var out: Dictionary = {"pts": pts, "cum": cum, "total": maxf(cum[cum.size() - 1], 0.0001)}
	_arc_cache[key] = out
	return out


func _uv_to_unit(uv: Vector2) -> Vector3:
	var lon: float = deg_to_rad(uv.x * 360.0 - 180.0)
	var lat: float = deg_to_rad(82.5 - uv.y * 139.0)
	return Vector3(cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat))


func _unit_to_uv(p: Vector3) -> Vector2:
	var lat: float = rad_to_deg(asin(clampf(p.z, -1.0, 1.0)))
	var lon: float = rad_to_deg(atan2(p.y, p.x))
	return Vector2((lon + 180.0) / 360.0, (82.5 - lat) / 139.0)


## A heading measured in map uv space, turned into a screen heading (the map is twice as wide as it is
## tall, so uv directions must be stretched before an icon is pointed along them).
func _uv_dir_to_screen(d: Vector2) -> Vector2:
	var r: Rect2 = _get_map_draw_rect()
	var v := Vector2(d.x * r.size.x, d.y * r.size.y)
	return v.normalized() if v.length() > 0.0 else Vector2.RIGHT


## Screen position of a lane/arc point, wrapped across the date line (the map spans exactly 360 degrees).
func _wrap_screen(uv: Vector2) -> Vector2:
	return uv_to_screen(Vector2(fposmod(uv.x, 1.0), uv.y))


## draw_polyline_colors that breaks the line where it wraps across the date line.
func _polyline_wrapped(pts: PackedVector2Array, cols: PackedColorArray, width: float) -> void:
	var jump: float = _get_map_draw_rect().size.x * 0.5
	var start: int = 0
	for i in range(1, pts.size() + 1):
		if i == pts.size() or absf(pts[i].x - pts[i - 1].x) > jump:
			if i - start >= 2:
				draw_polyline_colors(pts.slice(start, i), cols.slice(start, i), width, true)
			start = i


func _init_ambient_traffic() -> void:
	## Real air and sea links become routes with a carrier or two. Routes fade out when either end closes
	## its airports/ports, so lockdowns are something you can see happen. Kept sparse on purpose: the busiest
	## links first, short hops left out, and no airport or port serving more than a few routes, so the map
	## reads as a handful of clean lanes rather than a swarm.
	_ambient_traffic.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = 918273
	var seen: Dictionary = {}
	var cands: Array = []
	var sky: float = float(sim_data.era.get("air_traffic", 1.0))
	for r_def in sim_data.regions:
		var fid: String = str(r_def["id"])
		for mode in ["air", "sea"]:
			for tid_v in r_def["%s_links" % mode]:
				var tid: String = str(tid_v)
				var key: String = (fid + "|" + tid) if fid < tid else (tid + "|" + fid)
				if seen.has(key + mode) or not sim_data.region_by_id.has(tid):
					continue
				seen[key + mode] = true
				var a_id: String = fid
				var b_id: String = tid
				if rng.randf() < 0.5:
					a_id = tid
					b_id = fid
				var fu: Vector2 = _airport_uv(sim_data.region_by_id[a_id]) if mode == "air" else _port_uv(a_id)
				var tu: Vector2 = _airport_uv(sim_data.region_by_id[b_id]) if mode == "air" else _port_uv(b_id)
				var dx: float = absf(fu.x - tu.x)
				dx = minf(dx, 1.0 - dx)
				var d: float = Vector2(dx, fu.y - tu.y).length()
				var lane: Dictionary = {}
				if mode == "sea":
					lane = _lane(a_id, b_id)
					if lane.is_empty():
						continue # no water route: ships never cut across land
					d = float(lane["total"])
					if d < 0.02:
						continue # a ferry hop a few pixels long only adds clutter at the coast
				elif d < 0.03 or d > 0.55:
					continue # short hops crowd Europe with planes that never get anywhere
				if mode == "air":
					lane = _air_arc(fu, tu)
				var big: bool = int(r_def["label_tier"]) == 1 or int(sim_data.region_by_id[tid]["label_tier"]) == 1
				var both_big: bool = int(r_def["label_tier"]) == 1 and int(sim_data.region_by_id[tid]["label_tier"]) == 1
				var roll: float = rng.randf()
				if mode == "air" and not both_big and roll > (0.18 if big else 0.07) * sky:
					continue
				if mode == "sea" and not big and roll > 0.55:
					continue
				var n_car: int = 1
				if both_big and rng.randf() < (0.30 if mode == "air" else 0.20) * minf(sky, 1.4):
					n_car = 2
				cands.append({"a": a_id, "b": b_id, "fu": fu, "tu": tu, "mode": mode, "d": d, "lane": lane,
					"major": both_big, "big": big, "n_car": n_car,
					# busiest first: major-to-major, then routes touching a major hub, long hauls ahead of short
					"prio": (2.0 if both_big else (1.0 if big else 0.0)) + minf(d, 0.4) + rng.randf() * 0.35})
	cands.sort_custom(func(x, y): return float(x["prio"]) > float(y["prio"]))
	# No hub serves more than a few routes: big hubs five, everyone else two (2019's packed skies one more)
	var hub_load: Dictionary = {}
	var extra: int = 1 if sky > 1.2 else 0
	for c in cands:
		var cap_a: int = (5 if int(sim_data.region_by_id[c["a"]]["label_tier"]) == 1 else 2) + extra
		var cap_b: int = (5 if int(sim_data.region_by_id[c["b"]]["label_tier"]) == 1 else 2) + extra
		var ka: String = str(c["mode"]) + ":" + str(c["a"])
		var kb: String = str(c["mode"]) + ":" + str(c["b"])
		if int(hub_load.get(ka, 0)) >= cap_a or int(hub_load.get(kb, 0)) >= cap_b:
			continue
		hub_load[ka] = int(hub_load.get(ka, 0)) + 1
		hub_load[kb] = int(hub_load.get(kb, 0)) + 1
		var n_car: int = int(c["n_car"])
		var d: float = float(c["d"])
		var mode: String = str(c["mode"])
		var phases: Array = []
		var dirs: Array = []
		var live: Array = []
		var crowd: Array = []
		var ph0: float = rng.randf()
		for _i in range(n_car):
			phases.append(fposmod(ph0 + float(_i) / float(n_car), 1.0)) # evenly spaced, never bunched
			dirs.append(1.0)
			live.append(1.0)
			crowd.append(0.0)   # everyone starts unseen and is let in by the spacing pass
		_ambient_traffic.append({
			"from_id": c["a"], "to_id": c["b"], "from_uv": c["fu"], "to_uv": c["tu"], "mode": mode,
			"phases": phases, "dirs": dirs, "live": live, "open": 1.0,
			# crowd: per carrier, eased 0..1; set each frame by the on-screen spacing pass (see _draw_ambient_traffic)
			"crowd": crowd, "crowd_tgt": crowd.duplicate(),
			"block_from": false, "block_to": false, "closed_t": 0.0,
			"lane": c["lane"],
			"major": bool(c["major"]),
			# Planes: a share of the route per second (unhurried: a long haul takes most of a minute);
			# ships: a steady speed in map units per second
			"speed": (rng.randf_range(0.030, 0.048) * clampf(0.25 / maxf(d, 0.05), 0.5, 1.8)) if mode == "air" else (rng.randf_range(0.0030, 0.0045) / d),
			"lift": clampf(d * (0.22 if mode == "air" else 0.06), 0.004, 0.08),
		})


func bind_state(state_ref: SimState) -> void:
	sim_state = state_ref
	playback_snapshot = {}
	_last_bound_state = state_ref
	_was_snap_mode = false
	_border_snap_t.clear()
	_prev_hub_state.clear()
	_closure_flashes.clear()
	_lab_pulses.clear()
	_ability_fx.clear()
	_reset_spatial_grid()
	refresh_gpu_state()


func set_playback_snapshot(snap: Dictionary) -> void:
	playback_snapshot = snap
	refresh_gpu_state()


func set_map_mode(mode_idx: int) -> void:
	var changed: bool = clampi(mode_idx, 0, 3) != map_mode
	map_mode = clampi(mode_idx, 0, 3)
	if changed and _map_rect != null and not bool(GameState.settings.get("reduced_motion", false)):
		# A quick dip and rise so switching views reads as a change of lens
		_map_rect.modulate = Color(0.55, 0.55, 0.58)
		create_tween().tween_property(_map_rect, "modulate", Color.WHITE, 0.30).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("map_mode", map_mode)
	queue_redraw()


func focus_region(region_id: String, desired_zoom: float = -1.0) -> void:
	if not sim_data.region_by_id.has(region_id):
		return
	if globe != null and globe_active:
		globe.focus_region(region_id)
	var r_def: Dictionary = sim_data.region_by_id[region_id]
	var c: Array = r_def["uv_center"]
	if desired_zoom > 0.0:
		target_zoom = clampf(desired_zoom, MIN_ZOOM, MAX_ZOOM)
	else:
		var b: Array = r_def["uv_bounds"]
		var span: float = maxf(float(b[2]) - float(b[0]), (float(b[3]) - float(b[1])) * 1.4)
		target_zoom = clampf(0.28 / maxf(0.035, span), 1.8, 4.4)
	target_cam_center = centre_for(Vector2(float(c[0]), float(c[1])), target_zoom)


## Push the camera into `region_id` for a few seconds with a title card, then return. Skipped on any
## click or key, rate-limited so big moments stay special, and off with Reduced Motion or the option.
func play_cinematic(region_id: String, title: String, sub: String, col: Color, fullscreen: bool = false) -> void:
	if globe_active or not sim_data.region_by_id.has(region_id):
		return
	if not bool(GameState.settings.get("cinematics", true)):
		return
	if not fullscreen:
		# Event cam: queue behind whatever is showing (at most two waiting; the same country never twice)
		var ev: Dictionary = {"rid": region_id, "title": title, "sub": sub, "col": col}
		if _pip_ev.is_empty() and _pip_queue.is_empty() and not pip_suppressed and not _panorama_open():
			_start_pip(ev)
		elif _pip_queue.size() < 2 and str(_pip_ev.get("rid", "")) != region_id:
			for pending in _pip_queue:
				if pending["rid"] == region_id:
					return
			_pip_queue.append(ev)
		return
	if bool(GameState.settings.get("reduced_motion", false)):
		return
	if not _cine.is_empty() or _time_sec - _cine_last < 35.0:
		return
	var r_def: Dictionary = sim_data.region_by_id[region_id]
	var b: Array = r_def["uv_bounds"]
	var span: float = maxf(float(b[2]) - float(b[0]), (float(b[3]) - float(b[1])) * 1.4)
	var z: float = clampf(0.30 / maxf(0.035, span), 2.2, 5.2)
	_cine = {
		"uv": Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1])),
		"zoom": z, "t": 0.0, "title": title, "sub": sub, "col": col,
		"prev_c": target_cam_center, "prev_z": target_zoom,
	}
	_cine_last = _time_sec
	cinematic_changed.emit(true)


func cinematic_active() -> bool:
	return not _cine.is_empty()


func _end_cinematic() -> void:
	if _cine.is_empty():
		return
	target_cam_center = _cine["prev_c"]
	target_zoom = _cine["prev_z"]
	_cine = {}
	cinematic_changed.emit(false)


func _advance_cinematic(delta: float) -> void:
	if _cine.is_empty():
		return
	var t: float = float(_cine["t"]) + delta
	_cine["t"] = t
	if t >= CINE_DUR or bool(GameState.settings.get("reduced_motion", false)) or not bool(GameState.settings.get("cinematics", true)):
		_end_cinematic()
		return
	if t < CINE_DUR - 0.9:
		# Push in, then a slow creep closer while the title holds
		target_zoom = float(_cine["zoom"]) * (1.0 + 0.05 * clampf((t - 0.8) / 2.8, 0.0, 1.0))
		target_cam_center = centre_for(_cine["uv"], target_zoom)
	else:
		target_cam_center = _cine["prev_c"]
		target_zoom = _cine["prev_z"]


func _draw_cinematic() -> void:
	if _cine.is_empty():
		return
	var t: float = float(_cine["t"])
	var inn: float = smoothstep(0.0, 0.55, t) * (1.0 - smoothstep(CINE_DUR - 0.75, CINE_DUR, t))
	var bar_h: float = size.y * 0.115 * inn
	draw_rect(Rect2(0, 0, size.x, bar_h), Color(0.0, 0.0, 0.0, 0.92))
	draw_rect(Rect2(0, size.y - bar_h, size.x, bar_h), Color(0.0, 0.0, 0.0, 0.92))
	# A brief lift of light at the start, like a camera cut
	var fl: float = (1.0 - smoothstep(0.0, 0.35, t)) * 0.10
	if fl > 0.001 and not bool(GameState.settings.get("reduce_flashing", false)):
		draw_rect(Rect2(Vector2.ZERO, size), Color(1.0, 0.92, 0.85, fl))
	var col: Color = _cine["col"]
	var txt_a: float = smoothstep(0.55, 1.05, t) * (1.0 - smoothstep(CINE_DUR - 1.1, CINE_DUR - 0.6, t))
	if txt_a <= 0.01:
		return
	var f_title: Font = ThemeFactory.font_display_bold()
	var f_sub: Font = ThemeFactory.font_caps()
	var title: String = str(_cine["title"])
	var sub: String = str(_cine["sub"])
	var ts: int = int(clampf(size.y * 0.046, 30.0, 64.0))
	var safe_width := size.x - 80.0
	ts = mini(ts, maxi(18, int(ts * safe_width / maxf(1.0, f_title.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x))))
	title = _fit_caption(title, f_title, ts, safe_width)
	var tw: float = f_title.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x
	var base_y: float = size.y - bar_h - size.y * 0.10
	var slide: float = (1.0 - smoothstep(0.55, 1.2, t)) * 18.0
	var x: float = (size.x - tw) * 0.5 + slide
	draw_string(f_title, Vector2(x + 2, base_y + 2), title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, Color(0, 0, 0, 0.7 * txt_a))
	draw_string(f_title, Vector2(x, base_y), title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, Color(ThemeFactory.COL_BONE, txt_a))
	var rule_w: float = tw * smoothstep(0.7, 1.4, t)
	draw_rect(Rect2((size.x - tw) * 0.5, base_y + 10.0, rule_w, 2.0), Color(col, 0.9 * txt_a))
	var ss: int = int(clampf(size.y * 0.016, 12.0, 20.0))
	sub = _fit_caption(sub, f_sub, ss, safe_width)
	var sw: float = f_sub.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, ss).x
	draw_string(f_sub, Vector2((size.x - sw) * 0.5, base_y + 22.0 + ss), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, ss, Color(ThemeFactory.COL_TEXT_MUTED, txt_a))


# --- Event cam -------------------------------------------------------------------------------------
# Turning points play in a small picture-in-picture inset (bottom right, above the Cure panel) with
# its own camera on the map shader, so the player keeps their view. Click it to fly there.

func _setup_pip() -> void:
	_pip = Control.new()
	_pip.clip_contents = true
	_pip.mouse_filter = Control.MOUSE_FILTER_STOP
	_pip.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_pip.visible = false
	add_child(_pip)
	_pip_map = ColorRect.new()
	_pip_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pip_mat = _shader_mat.duplicate() as ShaderMaterial
	_pip_mat.set_shader_parameter("globe_mode", 1.0)   # (only switches the screen vignette off: the inset has its own)
	_pip_map.material = _pip_mat
	_pip.add_child(_pip_map)
	# 1919: the inset is newsreel film (old-film filter over the map, under the captions)
	_pip_film = ColorRect.new()
	_pip_film.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pip_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pfm := ShaderMaterial.new()
	pfm.shader = load("res://assets/shaders/old_film.gdshader")
	_pip_film.material = pfm
	_pip_film.visible = false
	_pip.add_child(_pip_film)
	_pip_fx = Control.new()
	_pip_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pip.add_child(_pip_fx)
	_pip_fx.draw.connect(_draw_pip_fx)
	_pip.gui_input.connect(_on_pip_input)


func _start_pip(ev: Dictionary) -> void:
	var r_def: Dictionary = sim_data.region_by_id[str(ev["rid"])]
	var b: Array = r_def["uv_bounds"]
	ev["uv"] = Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
	# The inset frames the whole country with some of its neighbours around it
	ev["span"] = clampf(maxf(float(b[2]) - float(b[0]), (float(b[3]) - float(b[1])) * 1.7) * 1.3, 0.04, 0.2)
	ev["t"] = 0.0
	_pip_ev = ev
	_cine_last = _time_sec
	_pip.visible = not photo_clean
	AudioManager.play_sfx("ui_open")


func _end_pip() -> void:
	_pip_ev = {}
	if _pip != null:
		_pip.visible = false
	if not _pip_queue.is_empty():
		_pip_hold = 1.2   # a short beat before the next one


func _pip_rect() -> Rect2:
	var w: float = clampf(size.x * 0.235, 300.0, 470.0)
	var h: float = roundf(w * 0.60)
	# step left of the country panel when it is open on the right
	var shift: float = tooltip_avoid_right if tooltip_avoid_right > 0.0 else 0.0
	return Rect2(Vector2(size.x - w - 18.0 - shift, size.y - h - 128.0), Vector2(w, h))


func _panorama_open() -> bool:
	for panel in get_tree().get_nodes_in_group("country_panorama"):
		if panel.get_viewport() == get_viewport() and panel.is_visible_in_tree():
			return true
	return false


func _advance_pip(delta: float) -> void:
	if _pip_ev.is_empty() and _pip_queue.is_empty():
		return
	if not bool(GameState.settings.get("cinematics", true)):
		_pip_queue.clear()
		_end_pip()
		return
	# Hold the current cut and its queue while the region panorama owns this space.
	if _panorama_open():
		_pip.hide()
		return
	if _pip_ev.is_empty():
		if not _pip_queue.is_empty() and not pip_suppressed:
			_pip_hold -= delta
			if _pip_hold <= 0.0 and not globe_active:
				_start_pip(_pip_queue.pop_front())
		return
	if globe_active or pip_suppressed:
		_end_pip()
		return
	_pip.show()
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var t: float = float(_pip_ev["t"]) + delta
	_pip_ev["t"] = t
	_pip_film.visible = EraStyle.get_b("pip_film")
	if _pip_film.visible:
		(_pip_film.material as ShaderMaterial).set_shader_parameter("time_sec", _time_sec)
		(_pip_film.material as ShaderMaterial).set_shader_parameter("motion", 0.0 if reduced or bool(GameState.settings.get("reduce_flashing", false)) else 1.0)
	if t >= PIP_DUR:
		_end_pip()
		return
	var r: Rect2 = _pip_rect()
	# Slides in from the right edge, holds, slides back out
	var inn: float = 1.0 if reduced else smoothstep(0.0, 0.45, t) * (1.0 - smoothstep(PIP_DUR - 0.45, PIP_DUR, t))
	_pip.position = r.position + Vector2((1.0 - inn) * (r.size.x + 30.0), 0.0)
	_pip.size = r.size
	_pip.modulate.a = clampf(inn * 1.4, 0.0, 1.0) if not reduced else smoothstep(0.0, 0.3, t) * (1.0 - smoothstep(PIP_DUR - 0.3, PIP_DUR, t))
	_pip_fx.size = r.size
	# Camera: a quick push in on arrival, then a slow creep closer while it holds
	var span: float = float(_pip_ev["span"])
	if not reduced:
		var push: float = 1.0 - pow(1.0 - clampf(t / 1.1, 0.0, 1.0), 3.0)
		span *= lerpf(1.45, 1.0, push) * (1.0 - 0.10 * clampf((t - 1.1) / (PIP_DUR - 1.1), 0.0, 1.0))
	var map_w: float = r.size.x / span
	var map_sz := Vector2(map_w, map_w / MAP_ASPECT)
	var c: Vector2 = _pip_ev["uv"]
	# Keep the map filling the inset near the poles and the date line
	var hu: float = (r.size.x * 0.5) / map_sz.x
	var hv: float = minf(0.5, (r.size.y * 0.5) / map_sz.y)
	c = Vector2(clampf(c.x, hu, 1.0 - hu), clampf(c.y, hv, 1.0 - hv))
	_pip_map.size = map_sz
	_pip_map.position = r.size * 0.5 - c * map_sz
	_pip_ev["screen_c"] = r.size * 0.5 + (Vector2(_pip_ev["uv"]) - c) * map_sz
	for key in ["map_mode", "observation", "campaign_days", "map_brightness", "map_detail", "sun_lon", "sun_dec", "weather", "storms", "daynight", "time_sec", "high_contrast", "cb_mode", "reduced_motion", "reduce_flash", "emissive_gain", "old_world", "sodium", "light_tint", "light_gain"]:
		_pip_mat.set_shader_parameter(key, _shader_mat.get_shader_parameter(key))
	_pip_mat.set_shader_parameter("zoom_level", map_w / maxf(1.0, _get_base_map_size().x))
	_pip_mat.set_shader_parameter("map_px", map_sz)
	_pip_fx.queue_redraw()


func _on_pip_input(event: InputEvent) -> void:
	if _pip_ev.is_empty() or not (event is InputEventMouseButton) or not (event as InputEventMouseButton).pressed:
		return
	var mb: InputEventMouseButton = event as InputEventMouseButton
	if mb.button_index == MOUSE_BUTTON_LEFT:
		# Fly the main camera there and close the inset
		var rid: String = str(_pip_ev["rid"])
		_end_pip()
		focus_region(rid)
		selected_region_id = rid
		refresh_gpu_state()
		region_selected.emit(rid)
	elif mb.button_index == MOUSE_BUTTON_RIGHT:
		_end_pip()
	_pip.accept_event()


func _draw_pip_shadow() -> void:
	if _pip == null or not _pip.visible:
		return
	var r := Rect2(_pip.position, _pip.size)
	var a: float = _pip.modulate.a
	for k in range(4):
		var g: float = 3.0 + float(k) * 4.0
		draw_rect(r.grow(g).grow_individual(0, 0, 0, 2.0), Color(0, 0, 0, 0.16 * a * (1.0 - float(k) / 4.0)))


func _fit_caption(caption: String, font: Font, px: int, available: float) -> String:
	if font.get_string_size(caption, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= available:
		return caption
	var lo := 0
	var hi := caption.length()
	while lo + 1 < hi:
		var mid := (lo + hi) >> 1
		if font.get_string_size(caption.left(mid) + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= available:
			lo = mid
		else:
			hi = mid
	return caption.left(lo).strip_edges() + "…"


func _draw_pip_fx() -> void:
	if _pip_ev.is_empty():
		return
	var sz: Vector2 = _pip_fx.size
	var t: float = float(_pip_ev["t"])
	var reduced := bool(GameState.settings.get("reduced_motion", false))
	var steady := reduced or bool(GameState.settings.get("reduce_flashing", false))
	var col: Color = _pip_ev["col"]
	var f_title: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	var f_body: Font = ThemeFactory.font_body()
	# Lens: darker corners, faint scanlines and a brief flash on the cut
	var vg := Color(0, 0, 0, 0.0)
	var vd := Color(0, 0, 0, 0.72)
	_pip_fx.draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(sz.x, 0), Vector2(sz.x, sz.y * 0.24), Vector2(0, sz.y * 0.24)]), PackedColorArray([vd, vd, vg, vg]))
	_pip_fx.draw_polygon(PackedVector2Array([Vector2(0, sz.y * 0.50), Vector2(sz.x, sz.y * 0.50), Vector2(sz.x, sz.y), Vector2(0, sz.y)]), PackedColorArray([vg, vg, Color(0, 0, 0, 0.86), Color(0, 0, 0, 0.86)]))
	var y: float = 1.0
	while y < sz.y:
		_pip_fx.draw_line(Vector2(0, y), Vector2(sz.x, y), Color(0, 0, 0, 0.10), 1.0)
		y += 3.0
	var fl: float = 0.0 if steady else (1.0 - smoothstep(0.0, 0.30, t)) * 0.24
	if fl > 0.001:
		_pip_fx.draw_rect(Rect2(Vector2.ZERO, sz), Color(1.0, 0.95, 0.9, fl))
	# Target: the country in the crosshairs
	var c: Vector2 = _pip_ev.get("screen_c", sz * 0.5)
	var beat: float = 0.46 if steady else fposmod(t * 0.8, 1.0)
	_pip_fx.draw_arc(c, 10.0 + 26.0 * beat, 0.0, TAU, 40, Color(col, 0.65 * (1.0 - beat)), 1.5, true)
	var br: float = 22.0
	for q in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var corner: Vector2 = c + q * br
		_pip_fx.draw_line(corner, corner - Vector2(q.x * 7.0, 0), Color(col, 0.9), 1.5)
		_pip_fx.draw_line(corner, corner - Vector2(0, q.y * 7.0), Color(col, 0.9), 1.5)
	# Header: blinking LIVE tag and the event cam label, the hint on the right
	# Each era films it differently: a newsreel camera (1919), SNN's live cam (2019), a drone (modern)
	var pip_lbl: String = EraStyle.get_s("pip_label", "EVENT CAM")
	if EraStyle.is_1919():
		var rc := Vector2(15, 15)
		var spin: float = 0.0 if reduced else t * 4.0
		_pip_fx.draw_arc(rc, 6.0, 0.0, TAU, 20, Color(ThemeFactory.COL_BONE, 0.9), 1.4, true)
		for k in range(3):
			_pip_fx.draw_circle(rc + Vector2.from_angle(spin + TAU * float(k) / 3.0) * 3.2, 1.3, Color(ThemeFactory.COL_BONE, 0.9))
		_pip_fx.draw_string(f_caps, Vector2(28, 19.5), pip_lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(ThemeFactory.COL_BONE, 0.95))
	else:
		var blink: float = 1.0 if steady or fposmod(t, 1.0) < 0.6 else 0.25
		_pip_fx.draw_circle(Vector2(14, 15), 4.0, Color(1.0, 0.2, 0.18, blink))
		_pip_fx.draw_string(f_caps, Vector2(24, 19.5), "LIVE", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(ThemeFactory.COL_BONE, 0.95))
		_pip_fx.draw_string(f_caps, Vector2(62, 19.5), pip_lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(ThemeFactory.COL_TEXT_MUTED, 0.9))
	if EraStyle.get_s("ticker_badge") == "LIVE":
		# Drone feed: a thin centre reticle and a battery readout
		var mid: Vector2 = sz * 0.5 + Vector2(0, 8)
		_pip_fx.draw_line(mid - Vector2(14, 0), mid - Vector2(5, 0), Color(1, 1, 1, 0.35), 1.0)
		_pip_fx.draw_line(mid + Vector2(5, 0), mid + Vector2(14, 0), Color(1, 1, 1, 0.35), 1.0)
		_pip_fx.draw_line(mid - Vector2(0, 14), mid - Vector2(0, 5), Color(1, 1, 1, 0.35), 1.0)
		_pip_fx.draw_line(mid + Vector2(0, 5), mid + Vector2(0, 14), Color(1, 1, 1, 0.35), 1.0)
		_pip_fx.draw_string(ThemeFactory.font_mono(), Vector2(sz.x - 160, 44), "ALT 120 M  ·  BAT %d%%" % int(87.0 - t * 1.5), HORIZONTAL_ALIGNMENT_RIGHT, 148, 10, Color(1, 1, 1, 0.55))
	_pip_fx.draw_string(f_caps, Vector2(sz.x - 150, 19.5), "CLICK TO GO THERE", HORIZONTAL_ALIGNMENT_RIGHT, 140, 10, Color(ThemeFactory.COL_TEXT_MUTED, 0.75))
	# Caption: the title slides up, the line under it draws out, then the detail
	var txt_a: float = smoothstep(0.35, 0.9, t)
	var title: String = str(_pip_ev["title"])
	var ts: int = 22 if sz.x >= 360.0 else 19
	while ts > 13 and f_title.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x > sz.x - 28.0:
		ts -= 1
	title = _fit_caption(title, f_title, ts, sz.x - 28.0)
	var ty: float = sz.y - 51.0 + (0.0 if reduced else (1.0 - txt_a) * 8.0)
	_pip_fx.draw_string(f_title, Vector2(15, ty + 2), title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, Color(0, 0, 0, 0.7 * txt_a))
	_pip_fx.draw_string(f_title, Vector2(14, ty), title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, Color(ThemeFactory.COL_BONE, txt_a))
	var tw: float = minf(sz.x - 28.0, f_title.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x)
	_pip_fx.draw_rect(Rect2(14, ty + 6.0, tw * smoothstep(0.5, 1.2, t), 2.0), Color(col, 0.95 * txt_a))
	_pip_fx.draw_multiline_string(f_body, Vector2(14, ty + 24.0), str(_pip_ev["sub"]), HORIZONTAL_ALIGNMENT_LEFT, sz.x - 28.0, 13, 2, Color(ThemeFactory.COL_BONE, smoothstep(0.7, 1.3, t)))
	# Frame, event-coloured corner brackets, and a thin bar running down the time left
	_pip_fx.draw_rect(Rect2(Vector2(0.5, 0.5), sz - Vector2.ONE), Color(ThemeFactory.COL_BONE, 0.22), false, 1.0)
	var k: float = 16.0
	for q2 in [[Vector2(1, 1), Vector2(1, 1)], [Vector2(sz.x - 1, 1), Vector2(-1, 1)], [Vector2(sz.x - 1, sz.y - 1), Vector2(-1, -1)], [Vector2(1, sz.y - 1), Vector2(1, -1)]]:
		var o: Vector2 = q2[0]
		var dv: Vector2 = q2[1]
		_pip_fx.draw_line(o, o + Vector2(dv.x * k, 0), Color(col, 0.95), 2.0)
		_pip_fx.draw_line(o, o + Vector2(0, dv.y * k), Color(col, 0.95), 2.0)
	_pip_fx.draw_rect(Rect2(0, sz.y - 2.0, sz.x * (1.0 - t / PIP_DUR), 2.0), Color(col, 0.7))


func reset_camera() -> void:
	target_cam_center = Vector2(0.51, 0.44)
	target_zoom = 1.05


func trigger_arrival_fx(to_id: String, mode: String, from_id: String = "", entry_uv: Vector2 = Vector2(-1.0, -1.0)) -> void:
	if not sim_data.region_by_id.has(to_id):
		return
	_region_flash[to_id] = 0.3 if bool(GameState.settings.get("reduce_flashing", false)) else 1.0
	var c: Array = sim_data.region_by_id[to_id]["uv_center"]
	var dst_uv: Vector2 = entry_uv if entry_uv.x >= 0.0 else Vector2(float(c[0]), float(c[1]))
	if mode == "land" and from_id != "" and sim_state != null:
		var td: Dictionary = sim_data.region_by_id[to_id]
		var k: int = (td["land_links"] as Array).find(from_id)
		var trs: Dictionary = sim_state.regions.get(to_id, {})
		if k >= 0 and k < 8 and (trs.get("pocket_from", {}) as Dictionary).values().has(from_id):
			dst_uv = _layer_origin_uv(int(td["index"]), BORDER_LAYER0 + k, from_id)
	var col: Color = ThemeFactory.COL_CRIMSON
	if mode == "spore":
		col = ThemeFactory.COL_EMERALD
	elif mode == "horde":
		col = Color(0.62, 0.88, 0.24)
	elif mode == "sea":
		col = Color(1.0, 0.36, 0.16)
	# At high game speed (or a burst of arrivals) rings piled up into stacks of concentric circles over every
	# country: one ring per landing spot at a time, and at most a dozen on the map, oldest dropped first.
	var dup: bool = false
	for sw in _shockwaves:
		if float(sw["age"]) < 0.8 and (sw["uv"] as Vector2).distance_squared_to(dst_uv) < 0.0001:
			dup = true
			break
	if not dup:
		if _shockwaves.size() >= 12:
			_shockwaves.remove_at(0)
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


func _lab_uv(rid: String) -> Vector2:
	if sim_data == null or not sim_data.region_by_id.has(rid):
		return Vector2(0.5, 0.5)
	var r_def: Dictionary = sim_data.region_by_id[rid]
	var ships: bool = not bool(sim_data.era.get("flights", true))
	if ships and _ports.has(rid):
		return _port_uv(rid)
	return _airport_uv(r_def)


func trigger_closure_fx(rid: String, kind: String) -> void:
	if sim_data == null or not sim_data.region_by_id.has(rid):
		return
	var r_def: Dictionary = sim_data.region_by_id[rid]
	_border_snap_t[rid] = 0.35 if bool(GameState.settings.get("reduce_flashing", false)) else 1.0
	var uv: Vector2
	var lbl: String = "SEALED"
	match kind:
		"air":
			uv = _airport_uv(r_def)
			lbl = "AIR SHUT"
		"sea":
			uv = _port_uv(rid) if _ports.has(rid) else Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
			lbl = "PORT SHUT"
		"anarchy":
			uv = Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
			lbl = "ANARCHY"
		_:
			uv = Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1]))
			lbl = "QUARANTINE" if EraStyle.is_1919() else "BORDERS SHUT"
	for i in range(_closure_flashes.size() - 1, -1, -1):
		if str(_closure_flashes[i]["rid"]) == rid:
			_closure_flashes.remove_at(i)
	if _closure_flashes.size() >= 10:
		_closure_flashes.remove_at(0)
	_closure_flashes.append({"rid": rid, "uv": uv, "kind": kind, "label": lbl, "age": 0.0, "dur": 2.85})


func trigger_cure_disrupt_fx() -> void:
	if sim_state == null or sim_state.research_top_contributors.is_empty():
		return
	var n: int = mini(3, sim_state.research_top_contributors.size())
	for i in range(n):
		var cid: String = str(sim_state.research_top_contributors[i]["region_id"])
		if not sim_data.region_by_id.has(cid):
			continue
		_lab_pulses.append({"rid": cid, "uv": _lab_uv(cid), "kind": "disrupt", "age": 0.0, "dur": 1.4})


func trigger_cure_release_fx(lead_id: String = "") -> void:
	if sim_state == null:
		return
	var target: String = lead_id
	if target == "" and not sim_state.research_top_contributors.is_empty():
		target = str(sim_state.research_top_contributors[0]["region_id"])
	if target != "" and sim_data.region_by_id.has(target):
		_lab_pulses.append({"rid": target, "uv": _lab_uv(target), "kind": "cure_launch", "age": 0.0, "dur": 2.4})
	for i in range(1, mini(3, sim_state.research_top_contributors.size())):
		var cid: String = str(sim_state.research_top_contributors[i]["region_id"])
		if cid != target and sim_data.region_by_id.has(cid):
			_lab_pulses.append({"rid": cid, "uv": _lab_uv(cid), "kind": "cure_launch", "age": -0.22 * float(i), "dur": 1.85})


func spawn_float_text(uv: Vector2, text: String, color: Color, amount: int = 0, is_cure: bool = false) -> void:
	_float_texts.append({"uv": uv, "text": text, "color": color, "age": 0.0, "duration": 1.15})
	var center: Vector2 = uv_to_screen(uv) + Vector2(0.0, -10.0)
	# The token bursts: a ring, a flash, and hex shards spinning outward
	_shockwaves.append({"uv": uv, "color": color, "age": 0.0, "duration": 0.55})
	for i in range(9):
		var ang: float = float(i) * (TAU / 9.0) + randf_range(-0.25, 0.25)
		var spd: float = randf_range(70.0, 150.0)
		_shards.append({"pos": center, "vel": Vector2(cos(ang), sin(ang)) * spd, "rot": randf() * TAU,
			"spin": randf_range(-9.0, 9.0), "col": color, "age": 0.0, "dur": randf_range(0.40, 0.62), "size": randf_range(3.0, 5.5)})
	for i in range(6):
		var ang2: float = randf() * TAU
		_pop_particles.append({"pos": center, "vel": Vector2(cos(ang2), sin(ang2)) * randf_range(20.0, 60.0), "col": color.lightened(0.4), "age": 0.0, "dur": 0.35})
	# Then the points travel to where they count
	var target: Vector2 = fly_target_cure if is_cure else fly_target_dna
	if target.x >= 0.0 and not bool(GameState.settings.get("reduced_motion", false)):
		var n: int = clampi(amount, 1, 8) if not is_cure else 4
		for i in range(n):
			var side: float = (float(i) - float(n - 1) * 0.5) * 22.0
			var mid: Vector2 = (center + target) * 0.5 + (target - center).orthogonal().normalized() * (side + randf_range(-30.0, 30.0)) + Vector2(0.0, -60.0)
			_flyers.append({"p0": center + Vector2(randf_range(-8, 8), randf_range(-8, 8)), "c": mid, "p2": target, "col": color,
				"age": 0.0, "dur": randf_range(0.55, 0.75), "delay": 0.10 + float(i) * 0.045, "is_cure": is_cure, "idx": i})


## A country's name flares red for a few seconds when it reports its first case (seen by scanning the state a few
## times a second; countries already sick when a game loads don't flash).
var _first_case: Dictionary = {}   # rid -> seconds since its first case
var _sick_seen: Dictionary = {}
var _sick_scan_t: float = 0.0
var _sick_state_ref: SimState = null
const FIRST_CASE_SECS := 3.4

func _scan_first_cases(delta: float) -> void:
	for rid in _first_case.keys():
		_first_case[rid] = float(_first_case[rid]) + delta
		if float(_first_case[rid]) > FIRST_CASE_SECS:
			_first_case.erase(rid)
	_sick_scan_t -= delta
	if _sick_scan_t > 0.0 or sim_state == null or not playback_snapshot.is_empty():
		return
	_sick_scan_t = 0.25
	var fresh: bool = _sick_state_ref != sim_state
	if fresh:
		_sick_seen.clear()
		_first_case.clear()
		_sick_state_ref = sim_state
	for rid in sim_state.regions:
		if _sick_seen.has(rid):
			continue
		var rs: Dictionary = sim_state.regions[rid]
		if float(rs.get("active", 0.0)) + float(rs.get("collapsed", 0.0)) >= 1.0:
			_sick_seen[rid] = true
			if not fresh:
				_first_case[rid] = 0.0


var keyboard_locked := false

func _process(delta: float) -> void:
	_time_sec += delta
	_scan_first_cases(delta)
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var hc: bool = bool(GameState.settings.get("high_contrast", false))

	if is_visible_in_tree() and not globe_active and not keyboard_locked and get_viewport().gui_get_focus_owner() == null:
		var pan_dir := Vector2.ZERO
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): pan_dir.x -= 1.0
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): pan_dir.x += 1.0
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): pan_dir.y -= 1.0
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): pan_dir.y += 1.0
		if pan_dir == Vector2.ZERO and bool(GameState.settings.get("edge_pan", false)) and not _dragging and _cine.is_empty() 				and DisplayServer.window_is_focused() and get_viewport().gui_get_hovered_control() == self:
			# Edge panning: the pointer resting at the edge of the window moves the map that way
			var mp: Vector2 = get_viewport().get_mouse_position()
			var vs: Vector2 = get_viewport_rect().size
			var em: float = 10.0
			if mp.x >= 0.0 and mp.y >= 0.0 and mp.x <= vs.x and mp.y <= vs.y:
				if mp.x < em: pan_dir.x -= 1.0
				elif mp.x > vs.x - em: pan_dir.x += 1.0
				if mp.y < em: pan_dir.y -= 1.0
				elif mp.y > vs.y - em: pan_dir.y += 1.0
		if pan_dir != Vector2.ZERO:
			var pan_mult: float = clampf(float(GameState.settings.get("camera_pan_speed", 1.0)), 0.4, 2.0)
			target_cam_center += pan_dir.normalized() * (0.44 * pan_mult / zoom) * delta

	_advance_cinematic(delta)
	_advance_pip(delta)
	var smooth: float = 1.0 if reduced else clampf(delta * (2.6 if not _cine.is_empty() else 10.5), 0.0, 1.0)
	zoom = lerpf(zoom, target_zoom, smooth)
	_clamp_camera()
	var travel := target_cam_center-cam_center
	travel.x = wrapf(travel.x,-.5,.5)
	cam_center += travel*smooth
	cam_center.x = fposmod(cam_center.x,1.)
	if _map_rect != null:
		_map_rect.visible = not globe_active
	_layout_map_rect()

	# Advance ambient planes & ships. Closures change what the carriers do: ships bound for a shut port
	# wait at anchor offshore, planes bound for a shut airport turn back, and nothing leaves a shut hub.
	var vdt: float = .0 if reduced else delta * maxf(world_speed, 0.0)
	_veh_t += vdt
	# On-screen spacing: carriers crowded out by a closer neighbour (or over the screen's budget) fade out
	# and back in gently, on real time, so panning while paused settles too
	for tr in _ambient_traffic:
		var cr: Array = tr["crowd"]
		var ct: Array = tr["crowd_tgt"]
		for i in range(cr.size()):
			cr[i] = float(ct[i]) if reduced else move_toward(float(cr[i]), float(ct[i]), delta * (0.9 if float(ct[i]) > float(cr[i]) else 1.6))
	if vdt > .0 or _traffic_dirty:
		_traffic_dirty = false
		for tr in _ambient_traffic:
			var ph: Array = tr["phases"]
			var dirs: Array = tr["dirs"]
			var live: Array = tr["live"]
			var is_air: bool = str(tr["mode"]) == "air"
			var b_from: bool = false
			var b_to: bool = false
			if sim_state != null:
				var frs: Dictionary = sim_state.regions.get(tr["from_id"], {})
				var trs: Dictionary = sim_state.regions.get(tr["to_id"], {})
				var key: String = "air_open" if is_air else "sea_open"
				b_from = frs.is_empty() or not bool(frs[key])
				b_to = trs.is_empty() or not bool(trs[key])
			tr["block_from"] = b_from
			tr["block_to"] = b_to
			var blocked: bool = b_from or b_to
			if reduced:
				# The miniature stays still, but a newly closed route
				# must not keep flying just because motion is disabled.
				tr["open"] = .0 if blocked else 1.
				tr["closed_t"] = 48. if blocked else .0
				continue
			tr["closed_t"] = (float(tr["closed_t"]) + vdt) if blocked else 0.0
			tr["open"] = move_toward(float(tr["open"]), 0.0 if blocked else 1.0, vdt * 0.6)
			var spd: float = float(tr["speed"]) * vdt
			for i in range(ph.size()):
				var u: float = float(ph[i])
				var d: float = float(dirs[i])
				var lv: float = float(live[i])
				if not blocked:
					d = 1.0
					u += spd
					if u >= 1.0:
						u = fposmod(u, 1.0)
						# landed: the next departure has to earn its place on screen again
						(tr["crowd"] as Array)[i] = 0.0
						(tr["crowd_tgt"] as Array)[i] = 0.0
					lv = move_toward(lv, 1.0, vdt * 0.8)
				elif b_to and d > 0.0:
					if is_air:
						# Turned away: planes past the midpoint swing round and head home
						u += spd
						if u >= 0.62 - 0.05 * float(i):
							d = -1.0
						if d < 0.0:
							lv = move_toward(lv, 0.0, vdt * 0.12) # turned-back flights thin out over a few seconds
					else:
						# Ships wait at anchor short of the closed port, each in its own slot: a queue back out to sea
						u = minf(u + spd, _queue_hold(tr, i))
						if float(tr["closed_t"]) > 45.0:
							lv = move_toward(lv, 0.35, vdt * 0.05)
				else:
					# Heading home, or the origin is shut: finish the leg, then nothing new departs
					u += spd * d
					if u <= 0.0 or u >= 1.0:
						lv = 0.0
						u = clampf(u, 0.0, 1.0)
				ph[i] = u
				dirs[i] = d
				live[i] = lv

	var flash_dirty: bool = false
	for rid in _region_flash.keys().duplicate():
		var v: float = float(_region_flash[rid]) - delta * 0.85
		if v <= 0.0: _region_flash.erase(rid)
		else: _region_flash[rid] = v
		flash_dirty = true
	for rid_s in _border_snap_t.keys().duplicate():
		var sv: float = float(_border_snap_t[rid_s]) - delta * 0.38
		if sv <= 0.0: _border_snap_t.erase(rid_s)
		else: _border_snap_t[rid_s] = sv
		flash_dirty = true

	var next_closures: Array = []
	for cf in _closure_flashes:
		cf["age"] = float(cf["age"]) + delta
		if float(cf["age"]) < float(cf["dur"]): next_closures.append(cf)
	_closure_flashes = next_closures

	var next_lab_p: Array = []
	for lp in _lab_pulses:
		lp["age"] = float(lp["age"]) + delta
		if float(lp["age"]) < float(lp["dur"]): next_lab_p.append(lp)
	_lab_pulses = next_lab_p

	var next_ab_fx: Array = []
	for af in _ability_fx:
		af["age"] = float(af["age"]) + delta
		if float(af["age"]) < float(af["dur"]): next_ab_fx.append(af)
	_ability_fx = next_ab_fx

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

	var next_pulses: Array = []
	for cp in _city_pulses:
		cp["age"] = float(cp["age"]) + delta
		if float(cp["age"]) < float(cp["dur"]): next_pulses.append(cp)
	_city_pulses = next_pulses
	var next_case_sparks: Array = []
	for cs in _case_sparks:
		cs["age"] = float(cs["age"]) + delta
		if float(cs["age"]) < float(cs["dur"]): next_case_sparks.append(cs)
	_case_sparks = next_case_sparks

	# Smoothly advance contagion / death / Cure fronts toward the latest sim state
	if _advance_coverage(delta) and _state_tex != null:
		_state_tex.update(_state_img)

	var next_shards: Array = []
	for sh in _shards:
		sh["age"] = float(sh["age"]) + delta
		sh["pos"] = (sh["pos"] as Vector2) + (sh["vel"] as Vector2) * delta
		sh["vel"] = (sh["vel"] as Vector2) * (1.0 - delta * 4.5) + Vector2(0.0, 120.0) * delta
		sh["rot"] = float(sh["rot"]) + float(sh["spin"]) * delta
		if float(sh["age"]) < float(sh["dur"]): next_shards.append(sh)
	_shards = next_shards
	var next_fly: Array = []
	for fl in _flyers:
		fl["age"] = float(fl["age"]) + delta
		if float(fl["age"]) - float(fl["delay"]) >= float(fl["dur"]):
			token_arrived.emit(bool(fl["is_cure"]), int(fl["idx"]))
		else:
			next_fly.append(fl)
	_flyers = next_fly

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
		var game_days: float = 0.0
		if not playback_snapshot.is_empty():
			game_days = float(playback_snapshot.get("day", 0))
		elif sim_state != null:
			game_days = (float(sim_state.tick) + tick_frac) / 6.0
		else:
			game_days = _time_sec / 4.0
		campaign_days = game_days
		_shader_mat.set_shader_parameter("campaign_days", campaign_days)
		_shader_mat.set_shader_parameter("observation", observation)
		var doy: float = fmod(72.0 + game_days, 365.0)
		var dec: float = deg_to_rad(-23.44 * cos(TAU * (doy + 10.0) / 365.0))
		_sun_dec = dec
		var target_lon: float = -fmod(game_days / 30.0, 1.0) * TAU + PI * 0.5
		var dl: float = wrapf(target_lon - _sun_lon, -PI, PI)
		_sun_lon = wrapf(target_lon if reduced else _sun_lon + dl * (1.0 - exp(-3.0 * delta)), -PI, PI)
		if not is_nan(sun_lon_override):
			_sun_lon = wrapf(sun_lon_override, -PI, PI)
		_shader_mat.set_shader_parameter("sun_lon", _sun_lon)
		_shader_mat.set_shader_parameter("sun_dec", dec)
		var wx_on: bool = bool(GameState.settings.get("weather", true))
		_shader_mat.set_shader_parameter("weather", (1.0 - 0.6 * replay_lift) if wx_on else 0.0)
		_shader_mat.set_shader_parameter("replay_lift", replay_lift)
		if wx_on:
			weather_centres = Conditions.storms(game_days)
			_shader_mat.set_shader_parameter("storms", weather_centres)
		_shader_mat.set_shader_parameter("daynight", 1.0 if bool(GameState.settings.get("daynight", true)) else 0.0)
		_shader_mat.set_shader_parameter("time_sec", _time_sec)
		_shader_mat.set_shader_parameter("high_contrast", 1.0 if hc else 0.0)
		_shader_mat.set_shader_parameter("reduced_motion", 1.0 if reduced else 0.0)
		_shader_mat.set_shader_parameter("reduce_flash", 1.0 if reduced or bool(GameState.settings.get("reduce_flashing", false)) else 0.0)
		_shader_mat.set_shader_parameter("zoom_level", zoom)
		var detailed := bool(GameState.settings.get("map_detail",true))
		_atlas_detail(detailed)
		_shader_mat.set_shader_parameter("map_detail", 1.0 if detailed else 0.0)
		_shader_mat.set_shader_parameter("map_brightness", clampf(float(GameState.settings.get("map_brightness", 1.0)), 0.7, 1.4))
		_shader_mat.set_shader_parameter("screen_vignette", 1.0 if bool(GameState.settings.get("screen_vignette", true)) else 0.0)
		_shader_mat.set_shader_parameter("map_px", _get_base_map_size() * zoom) # pins map-space patterns at a fixed on-screen size
		_shader_mat.set_shader_parameter("emissive_gain", GameState.emissive_gain())
		_shader_mat.set_shader_parameter("old_world", float(sim_data.era.get("old_world", 0.0)))
		_shader_mat.set_shader_parameter("sodium", 1. if sim_data.era_id == "e2019" else .0)
		var lt: Array = sim_data.era.get("light_tint", [1.0, 0.80, 0.52])
		if hc:
			lt = [0.96, 0.94, 0.86]   # colourblind colours: paper-white towns, so red infection never blends into them
		_shader_mat.set_shader_parameter("light_tint", Vector3(float(lt[0]), float(lt[1]), float(lt[2])))
		_shader_mat.set_shader_parameter("light_gain", float(sim_data.era.get("light_gain", 1.0)))
		var cbm: String = str(GameState.settings.get("cb_mode", "off"))
		_shader_mat.set_shader_parameter("cb_mode", 1 if cbm == "rg" else (2 if cbm == "by" else 0))

	# Era ambience fades out under overlays: other map lenses, cinematics, the origin picker, replays, the globe
	var fx_on: bool = map_mode == 0 and not origin_selection_mode and playback_snapshot.is_empty() and _cine.is_empty() and not globe_active
	_era_fx_a = move_toward(_era_fx_a, 1.0 if fx_on else 0.0, delta * (1.2 if fx_on else 3.0))

	if flash_dirty:
		refresh_gpu_state()
	queue_redraw()


# While _draw runs the camera cannot move, so the map rect is worked out once per draw instead of on every
# uv_to_screen call (thousands per frame with traffic, labels and markers)
var _draw_rect_frozen: bool = false
var _draw_rect_cache: Rect2 = Rect2()


func _get_base_map_size() -> Vector2:
	var vp: Vector2 = size
	if vp.x <= 1.0 or vp.y <= 1.0:
		return Vector2(1600.0, 800.0)
	var by_w: Vector2 = Vector2(vp.x, vp.x / MAP_ASPECT)
	var by_h: Vector2 = Vector2(vp.y * MAP_ASPECT, vp.y)
	return by_w if by_w.y >= vp.y * 0.96 else by_h


func _get_map_draw_rect() -> Rect2:
	if _draw_rect_frozen:
		return _draw_rect_cache
	var base: Vector2 = _get_base_map_size()
	var scaled: Vector2 = base * zoom
	var top_left: Vector2 = (size * 0.5) - (cam_center * scaled)
	return Rect2(top_left, scaled)


func _layout_map_rect() -> void:
	if _map_rect == null: return
	var r: Rect2 = _get_map_draw_rect()
	_map_rect.position = r.position
	_map_rect.size = r.size
	if _wrap_clips.size() < 2:
		return
	# West strip shows the map's east end, east strip its west end
	var gaps: Array = [r.position.x, size.x - r.end.x]
	for i in range(2):
		var gap: float = float(gaps[i])
		var on: bool = gap > 0.5 and not globe_active and _map_rect.visible
		_wrap_clips[i].visible = on
		if not on:
			continue
		var cx: float = 0.0 if i == 0 else r.end.x
		_wrap_clips[i].position = Vector2(cx, 0.0)
		_wrap_clips[i].size = Vector2(gap + 1.0, size.y)
		_wrap_rects[i].position = Vector2((r.position.x - r.size.x) - cx if i == 0 else 0.0, r.position.y)
		_wrap_rects[i].size = r.size
		_wrap_rects[i].modulate = _map_rect.modulate


func _clamp_camera() -> void:
	var base: Vector2 = _get_base_map_size()
	var scaled: Vector2 = base * target_zoom
	# The projection wraps horizontally. A Pacific or Alaskan focus
	# survives the switch back from orbit, including over the date line.
	target_cam_center.x = fposmod(target_cam_center.x,1.)
	target_cam_center.y = _clamp_axis(target_cam_center.y, size.y, scaled.y, view_insets.y, view_insets.w)


## One axis of the camera clamp: the map's near edge may come in to `lo_px` from that side of the screen and its
## far edge to `hi_px` from the other, so nothing hides for good behind the HUD. A map narrower than the clear
## area is centred in it.
static func _clamp_axis(c: float, view: float, scaled: float, lo_px: float, hi_px: float) -> float:
	var s: float = maxf(1.0, scaled)
	var lo_px2: float = clampf(lo_px, 0.0, view * 0.45)
	var hi_px2: float = clampf(hi_px, 0.0, view * 0.45)
	var lo: float = (view * 0.5 - lo_px2) / s
	var hi: float = 1.0 - (view * 0.5 - hi_px2) / s
	if lo > hi:
		return 0.5 - (lo_px2 - hi_px2) * 0.5 / s
	return clampf(c, lo, hi)


## The camera centre that puts `uv` in the middle of the part of the screen the HUD leaves clear.
func centre_for(uv: Vector2, at_zoom: float) -> Vector2:
	var s: Vector2 = _get_base_map_size() * at_zoom
	return uv - Vector2((view_insets.x - view_insets.z) * 0.5 / maxf(1.0, s.x), (view_insets.y - view_insets.w) * 0.5 / maxf(1.0, s.y))


func uv_to_screen(uv: Vector2) -> Vector2:
	var r: Rect2 = _get_map_draw_rect()
	return r.position + Vector2(uv.x * r.size.x, uv.y * r.size.y)


func screen_to_uv(pos: Vector2) -> Vector2:
	var r: Rect2 = _get_map_draw_rect()
	return Vector2(
		(pos.x - r.position.x) / maxf(1.0, r.size.x),
		(pos.y - r.position.y) / maxf(1.0, r.size.y)
	)


func pick_region_at_uv(uv: Vector2) -> String:
	if _hit_img == null or _hit_w <= 0 or uv.x < 0.0 or uv.x >= 1.0 or uv.y < 0.0 or uv.y >= 1.0:
		return ""
	var px: int = clampi(int(uv.x * float(_hit_w)), 0, _hit_w - 1)
	var py: int = clampi(int(uv.y * float(_hit_h)), 0, _hit_h - 1)
	var rid_int: int = int(round(_hit_img.get_pixel(px, py).r * 255.0))
	if rid_int <= 0 or rid_int > sim_data.regions.size():
		return ""
	return str(sim_data.region_by_index[rid_int - 1]["id"])


func pick_region_at_screen(pos: Vector2) -> String:
	if _hit_img == null or _hit_w <= 0:
		return ""
	var uv: Vector2 = screen_to_uv(pos)
	uv.x = fposmod(uv.x, 1.0) # the strips past the edges show the map wrapped round
	if uv.x < 0.0 or uv.x >= 1.0 or uv.y < 0.0 or uv.y >= 1.0:
		return ""
	var px: int = clampi(int(uv.x * float(_hit_w)), 0, _hit_w - 1)
	var py: int = clampi(int(uv.y * float(_hit_h)), 0, _hit_h - 1)
	var rid_int: int = int(round(_hit_img.get_pixel(px, py).r * 255.0))
	if rid_int <= 0 or rid_int > sim_data.regions.size():
		return ""
	return str(sim_data.region_by_index[rid_int - 1]["id"])


func _gui_input(event: InputEvent) -> void:
	if globe_active:
		return
	if not _cine.is_empty() and ((event is InputEventMouseButton and (event as InputEventMouseButton).pressed) or (event is InputEventKey and (event as InputEventKey).pressed)):
		_end_cinematic()
		accept_event()
		return
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if (mb.button_index == MOUSE_BUTTON_WHEEL_UP or mb.button_index == MOUSE_BUTTON_WHEEL_DOWN) and mb.pressed:
			# Options > Map & Camera: zoom speed and direction
			var zstep: float = pow(1.20, clampf(float(GameState.settings.get("zoom_speed", 1.0)), 0.4, 2.5))
			var zin: bool = (mb.button_index == MOUSE_BUTTON_WHEEL_UP) != bool(GameState.settings.get("invert_zoom", false))
			_zoom_at_point(mb.position, zstep if zin else 1.0 / zstep)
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
				_pressed_report = chart.hit(mb.position,observation)
				_drag_last = mb.position
			else:
				if _dragging and not _drag_moved and not photo_clean:
					var rid := _pressed_report
					if rid.is_empty(): rid = chart.hit(mb.position,observation)
					if rid.is_empty(): rid = pick_region_at_screen(mb.position)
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
		# DNA and Cure bubbles are collected just by sweeping the pointer over them (also while panning)
		if not origin_selection_mode and playback_snapshot.is_empty() and sim_state != null:
			var sweep_cid: int = _pick_collectible(mm.position)
			if sweep_cid > 0:
				collectible_clicked.emit(sweep_cid, mm.position)
		if _dragging:
			var delta_px: Vector2 = mm.position - _drag_last
			_drag_last = mm.position
			if mm.position.distance_to(_drag_start) > 6.0:
				_drag_moved = true
			if _drag_moved:
				var scaled: Vector2 = _get_base_map_size() * zoom
				target_cam_center -= Vector2(delta_px.x / maxf(1.0, scaled.x), delta_px.y / maxf(1.0, scaled.y))
				_clamp_camera()
		elif not photo_clean:
			var hov := chart.hit(mm.position,observation)
			if hov.is_empty(): hov = pick_region_at_screen(mm.position)
			if hov != hovered_region_id:
				hovered_region_id = hov
				_hover_since = _time_sec
				refresh_gpu_state()
				region_hovered.emit(hov)
			if hov != "":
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


var _token_pos: Dictionary = {}   # collectible id -> screen spot, laid out once a frame
var _token_pos_frame: int = -1


func _collectible_screen_pos(c: Dictionary) -> Vector2:
	var f: int = Engine.get_process_frames()
	if f != _token_pos_frame or not _token_pos.has(int(c["id"])):
		_token_pos_frame = f
		_layout_tokens()
	return _token_pos.get(int(c["id"]), Vector2.ZERO)


## Places every DNA and Cure token for this frame. A token sits on its spot (on whichever copy of the wrapped map
## is on screen); one whose spot is off screen or under the HUD is pinned to the edge of the clear area, and pinned
## tokens step aside along that edge so they never stack.
func _layout_tokens() -> void:
	_token_pos.clear()
	if sim_state == null:
		return
	var r: Rect2 = _get_map_draw_rect()
	var lo := Vector2(34.0 + view_insets.x, maxf(92.0, view_insets.y + 46.0))
	var hi := Vector2(size.x - 34.0 - view_insets.z, size.y - maxf(128.0, view_insets.w + 34.0))
	hi = Vector2(maxf(hi.x, lo.x), maxf(hi.y, lo.y))
	var mid: Vector2 = (lo + hi) * 0.5
	var pinned: Array[Vector2] = []
	for c in sim_state.collectibles:
		var pos: Vector2 = uv_to_screen(Vector2(float(c["uv_x"]), float(c["uv_y"])))
		if not globe_active:
			for k in [-1.0, 1.0]:
				var alt: float = pos.x + k * r.size.x
				if absf(alt - mid.x) < absf(pos.x - mid.x):
					pos.x = alt
		var cl := Vector2(clampf(pos.x, lo.x, hi.x), clampf(pos.y, lo.y, hi.y))
		if not cl.is_equal_approx(pos):
			# Slide along the edge it is pinned to (down a side edge, across the top or bottom) until clear
			var side: bool = cl.x != pos.x
			var step: Vector2 = Vector2(0.0, 48.0 if cl.y < mid.y else -48.0) if side else Vector2(48.0 if cl.x < mid.x else -48.0, 0.0)
			for _n in range(12):
				var hit: bool = false
				for q in pinned:
					if q.distance_to(cl) < 46.0:
						hit = true
						break
				if not hit:
					break
				cl = Vector2(clampf(cl.x + step.x, lo.x, hi.x), clampf(cl.y + step.y, lo.y, hi.y))
			pinned.append(cl)
		_token_pos[int(c["id"])] = cl


func _pick_collectible(screen_pt: Vector2) -> int:
	if photo_clean or sim_state == null:
		return -1
	var best_id: int = -1
	var best_dist: float = 30.0
	for c in sim_state.collectibles:
		var pos: Vector2 = _collectible_screen_pos(c)
		var d: float = (pos + Vector2(0.0, -10.0)).distance_to(screen_pt) # tokens float just above their spot
		if d < best_dist:
			best_dist = d
			best_id = int(c["id"])
	return best_id


## The city and map use the same visual threshold. An intact economy keeps
## its lights on, while blackouts cascade across districts as services fail.
## No additional simulation state or random draws, including during scrubs.
static func district_outage(output: float, loss: float, fallen: bool) -> float:
	return Conditions.outage(output, loss, fallen)


func refresh_gpu_state() -> void:
	_traffic_dirty = true
	if _state_img == null or _state_tex == null:
		return
	var use_snap: bool = not playback_snapshot.is_empty()
	var snap_regs: Array = playback_snapshot.get("regions", []) if use_snap else []

	var snap_now: bool = false
	if sim_state != _last_bound_state or use_snap != _was_snap_mode:
		_last_bound_state = sim_state
		_was_snap_mode = use_snap
		_reset_spatial_grid()
		snap_now = true

	# Game-time step for the infection-age lag (playback uses the snapshot's day; scrubbing back resets)
	var game_day: float = float(playback_snapshot.get("day", 0)) if use_snap else (float(sim_state.tick) / 6.0 if sim_state != null else 0.0)
	var age_reset: bool = snap_now or _age_day < 0.0 or game_day < _age_day - 0.01
	var age_k: float = 0.0 if age_reset else 1.0 - exp(-maxf(game_day - _age_day, 0.0) / AGE_TAU_DAYS)
	_age_day = game_day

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
		var front_sim: float = -1.0
		var pockets: Array = []
		var risen_r: float = 0.0

		if use_snap and idx < snap_regs.size():
			var row: Array = snap_regs[idx]
			if row.size() > 4:
				front_sim = float(row[4])
			if row.size() >= 11:
				for pi in range(3):
					if int(row[5 + pi * 2]) >= 0:
						pockets.append([int(row[5 + pi * 2]), float(row[6 + pi * 2])])
				if not pockets.is_empty():
					entry_di = int(pockets[0][0])
			active_r = float(row[0])
			active_abs = active_r * pop
			dead_r = float(row[1])
			rec_r = float(row[2])
			resp = float(row[3])
			risen_r = float(row[11]) if row.size() > 11 else 0.0
			dead_r += risen_r
			peak_r = maxf(active_r + dead_r + rec_r, 0.0)
		elif sim_state != null and sim_state.regions.has(rid):
			var rs: Dictionary = sim_state.regions[rid]
			pop = maxf(1.0, float(rs["pop"]))
			active_abs = float(rs["active"])
			active_r = active_abs / pop
			# The walking dead stand on the dead's ground; their share tints it (see world_map.gdshader)
			risen_r = float(rs.get("risen", 0.0)) / pop
			dead_r = (float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop
			rec_r = float(rs["recovered"]) / pop
			peak_r = float(rs["peak_reach"])
			resp = float(rs["response_level"])
			entry_di = int(rs.get("entry_district", 0))
			front_sim = float(rs.get("front", -1.0))
			pockets = (rs.get("pockets", []) as Array)

		if idx < _risen_share.size():
			_risen_share[idx] = clampf(risen_r / maxf(dead_r, 0.000001), 0.0, 1.0) if risen_r > 0.0002 else 0.0
		var affected_r: float = clampf(active_r + dead_r, 0.0, 1.0)
		var has_cases: bool = (active_abs >= 0.5 or dead_r > 0.0001)
		var rs_pf: Dictionary = sim_state.regions.get(rid, {}) if sim_state != null else {}
		var draw0: int = _draw_layer_for(r_def, rs_pf, clampi(entry_di, 0, 7))

		# Coverage = fraction of the country's geodesic arrival ranks the front has passed.
		var inf_cov: float = 0.0
		if has_cases:
			inf_cov = _vis_area(rid, draw0, affected_r, active_abs + dead_r * pop, 1.0)
		var dead_cov: float = 0.0 if dead_r <= 0.001 else clampf(_vis_area(rid, draw0, dead_r, 1e9, 1.0) / maxf(inf_cov, 0.001), 0.02, 1.0)
		var cure_cov: float = 0.0 if rec_r <= 0.002 else clampf(0.04 + pow(rec_r, 0.45) * 0.96, 0.04, 1.0)
		# Cyan only for the actual Cure; natural immunity before release isn't painted
		var cure_out: bool = (sim_state.research_deployed if (sim_state != null and not use_snap) else float(playback_snapshot.get("research_pct", 1.0)) >= 0.999)
		if not cure_out:
			cure_cov = 0.0
			rec_r = 0.0
		var cov1: float = 0.0
		var cov2: float = 0.0
		var lay1: int = -1
		var lay2: int = -1
		if front_sim >= 0.0 and has_cases and not pockets.is_empty():
			# The simulation's own outbreaks: each is drawn growing from its own landing city
			# The painted area follows the people actually infected or dead (cities fill first), split
			# across the outbreaks by how many people each one's front holds, and never passes the front.
			entry_di = clampi(int(pockets[0][0]), 0, 7)
			draw0 = _draw_layer_for(r_def, rs_pf, entry_di)
			var f0: float = clampf(float(pockets[0][1]), 0.0, 1.0)
			var r0: float = sim_data.pop_reached(rid, entry_di, f0)
			var f1: float = 0.0
			var f2: float = 0.0
			var r1: float = 0.0
			var r2: float = 0.0
			if pockets.size() > 1:
				var dl1: int = clampi(int(pockets[1][0]), 0, 7)
				lay1 = _draw_layer_for(r_def, rs_pf, dl1)
				f1 = clampf(float(pockets[1][1]), 0.0, 1.0)
				r1 = sim_data.pop_reached(rid, dl1, f1)
			if pockets.size() > 2:
				var dl2: int = clampi(int(pockets[2][0]), 0, 7)
				lay2 = _draw_layer_for(r_def, rs_pf, dl2)
				f2 = clampf(float(pockets[2][1]), 0.0, 1.0)
				r2 = sim_data.pop_reached(rid, dl2, f2)
			var r_sum: float = maxf(r0 + r1 + r2, 0.000001)
			var cases_all: float = active_abs + dead_r * pop
			inf_cov = _vis_area(rid, draw0, affected_r * r0 / r_sum, cases_all * r0 / r_sum, f0)
			if lay1 >= 0:
				cov1 = _vis_area(rid, lay1, affected_r * r1 / r_sum, cases_all * r1 / r_sum, f1)
			if lay2 >= 0:
				cov2 = _vis_area(rid, lay2, affected_r * r2 / r_sum, cases_all * r2 / r_sum, f2)
			# Nearly everyone reached: one outbreak covers the whole country, whatever the split between pockets
			if affected_r >= 0.97:
				inf_cov = 1.0
			# Dead are shown as a dark core inside each outbreak, sized by the dead share the same way
			dead_cov = 0.0 if dead_r <= 0.001 else clampf(_vis_area(rid, draw0, dead_r * r0 / r_sum, 1e9, f0) / maxf(inf_cov, 0.001), 0.02, 1.0)
			if affected_r >= 0.97 and dead_r > 0.001:
				# Whole country reached: size the dead by the whole country, not one pocket's share
				dead_cov = 1.0 if dead_r >= 0.97 else clampf(_vis_area(rid, draw0, dead_r, 1e9, 1.0), 0.02, 1.0)
			if rec_r > 0.002:
				cure_cov = clampf(sim_data.area_for_pop(rid, 8, rec_r) * 1.05 + 0.02, 0.03, 1.0)
		var share: float = clampf(active_r / maxf(affected_r + rec_r, 0.000001), 0.0, 1.0) if active_abs >= 0.5 else 0.0

		var cb: int = idx * COV_STRIDE
		# A new outbreak in a different city starts its own smooth growth
		if _pocket_layers[idx * 2] != lay1:
			_cov_disp[cb + 3] = 0.0
		if _pocket_layers[idx * 2 + 1] != lay2:
			_cov_disp[cb + 4] = 0.0
		_pocket_layers[idx * 2] = lay1
		_pocket_layers[idx * 2 + 1] = lay2
		_cov_target[cb] = inf_cov
		_cov_target[cb + 1] = dead_cov
		_cov_target[cb + 2] = cure_cov
		_cov_target[cb + 3] = cov1
		_cov_target[cb + 4] = cov2
		_update_age(idx, [draw0, lay1, lay2], [inf_cov, cov1, cov2], age_k, age_reset)
		if snap_now or use_snap:
			for c2 in range(COV_STRIDE):
				_cov_disp[cb + c2] = _cov_target[cb + c2]
			_cov_spark_mark[idx * 2] = inf_cov
			_cov_spark_mark[idx * 2 + 1] = cure_cov
		elif inf_cov < _cov_spark_mark[idx * 2]:
			_cov_spark_mark[idx * 2] = inf_cov

		var sel_hov: float = 0.0
		if rid == selected_region_id: sel_hov = 1.0
		elif rid == hovered_region_id: sel_hov = 0.5
		var flash: float = float(_region_flash.get(rid, 0.0))
		if photo_clean:
			sel_hov = 0.0
			flash = 0.0

		var dists: Array = r_def.get("districts", [])
		var fallback_c: Array = r_def["uv_center"]
		var seed0 := Vector2(float(fallback_c[0]), float(fallback_c[1]))
		var layer: int = 0
		if not dists.is_empty():
			layer = clampi(entry_di, 0, mini(7, dists.size() - 1))
			seed0 = Vector2(float(dists[layer][0]), float(dists[layer][1]))
		if _entry_layer[idx] != draw0:
			_entry_layer[idx] = draw0
		var is_orig: float = 1.0 if (sim_state != null and rid == sim_state.starting_region_id) else 0.0

		_state_img.set_pixel(idx, 0, Color(active_r, dead_r, rec_r, peak_r))
		_state_img.set_pixel(idx, 1, Color(resp, sel_hov, flash, share))
		_state_img.set_pixel(idx, 2, Color(seed0.x, seed0.y, float(draw0), is_orig))
		var anarchy_f: float = 0.0
		var strain_f: float = 0.0
		if use_snap:
			anarchy_f = 1.0 if dead_r >= 0.55 else 0.0
		elif sim_state != null and sim_state.regions.has(rid):
			var rs_g: Dictionary = sim_state.regions[rid]
			anarchy_f = 1.0 if int(rs_g.get("govt_stage", 0)) >= 7 else 0.0
			strain_f = clampf(float(rs_g.get("overflow", 0.0)), 0.0, 1.0)
		var quar_f: float = 0.0
		var rate_f: float = 0.0
		if not use_snap and sim_state != null and sim_state.regions.has(rid):
			var rs_q: Dictionary = sim_state.regions[rid]
			var g_q: int = int(rs_q.get("govt_stage", 0))
			quar_f = 1.0 if (g_q >= 3 and g_q < 7 and float(rs_q.get("front", 1.0)) < 0.98) else 0.0
			rate_f = clampf(float(rs_q.get("front_rate", 0.0)) / 0.06, 0.0, 1.0)
		_state_img.set_pixel(idx, 4, Color(anarchy_f, strain_f, quar_f, rate_f))
		# Old snapshots have no regional economy. Use only their own historical
		# population loss rather than leaking today's outages into yesterday's map.
		var output: float = 1.0 if use_snap else float(rs_pf.get("eco_idx", 1.0))
		_grid_outage[idx] = district_outage(output, dead_r, anarchy_f > 0.5)
		# Row 7: what the government is doing, drawn as one visual language on the map (see world_map.gdshader)
		var closed_f: float = 0.0
		var lock_f: float = 0.0
		var martial_f: float = 0.0
		var roll_f: float = 0.0
		if not use_snap and sim_state != null and sim_state.regions.has(rid):
			var rs7: Dictionary = sim_state.regions[rid]
			var g7: int = int(rs7.get("govt_stage", 0))
			var land_now: bool = bool(rs7.get("land_open", true))
			var air_now: bool = bool(rs7.get("air_open", true))
			var sea_now: bool = bool(rs7.get("sea_open", true))
			var has_land: bool = not (r_def.get("land_links", []) as Array).is_empty()
			if _prev_hub_state.has(rid) and not snap_now:
				var ph: Array = _prev_hub_state[rid]
				if int(ph[3]) < 7 and g7 >= 7:
					trigger_closure_fx(rid, "anarchy")
				elif bool(ph[1]) and not air_now and bool(r_def.get("has_air_hub", false)):
					trigger_closure_fx(rid, "air")
				elif bool(ph[2]) and not sea_now and bool(r_def.get("has_sea_hub", false)):
					trigger_closure_fx(rid, "sea")
				elif bool(ph[0]) and not land_now and has_land:
					trigger_closure_fx(rid, "land")
			_prev_hub_state[rid] = [land_now, air_now, sea_now, g7]
			var snap_v: float = clampf(float(_border_snap_t.get(rid, 0.0)), 0.0, 1.0)
			closed_f = (1.0 if (not land_now and has_land) else 0.0) + snap_v * 0.45
			lock_f = 1.0 if (g7 >= 4 and g7 <= 6) else 0.0
			martial_f = 1.0 if g7 == 6 else 0.0
			roll_f = 1.0 if (cure_out and cure_cov > 0.0 and cure_cov < 0.995) else 0.0
		_state_img.set_pixel(idx, 7, Color(closed_f, lock_f, martial_f, roll_f))
		_write_cov_row(idx)

	_state_tex.update(_state_img)


func _draw() -> void:
	var r0: Rect2 = _get_map_draw_rect()
	_prio_pts = _prio_pts_next
	_prio_pts_next = PackedVector2Array()
	var shifts: Array[float] = [0.0]
	if not globe_active and sim_data != null:
		if r0.position.x > 0.5:
			shifts.append(-r0.size.x)
		if r0.end.x < size.x - 0.5:
			shifts.append(r0.size.x)
	var t: float = 0.0 if bool(GameState.settings.get("reduced_motion", false)) else _time_sec
	var label_placed: Array[Rect2] = []
	if not photo_clean and not globe_active and sim_data != null:
		chart.begin(self)
	_city_grid.fill(0)
	_marker_rects.clear()
	_marker_rects.append_array(extra_marker_rects)
	if not photo_clean and sim_state != null and playback_snapshot.is_empty():
		# Reserve this frame's positions, including the token's lift, bob and halo.
		_token_pos_frame = Engine.get_process_frames()
		_layout_tokens()
		for tp in _token_pos.values():
			_marker_rects.append(Rect2(tp + Vector2(-29.0, -44.0), Vector2(58.0, 68.0)))
	_draw_rect_frozen = true
	for sx in shifts:
		_draw_rect_cache = Rect2(r0.position + Vector2(sx, 0.0), r0.size)
		_draw_map_overlays(t, label_placed)
	_draw_rect_cache = r0
	_draw_screen_overlays(t)
	_draw_rect_frozen = false


func _draw_map_overlays(t: float, label_placed: Array[Rect2]) -> void:
	if sim_data == null or globe_active:
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var use_snap: bool = not playback_snapshot.is_empty()

	# 0. Era ambience under everything else: 1919 telegraph wires, modern satellites (2019's contrails live in
	# the traffic below). Faint, gone by mid zoom, faded under overlays.
	if observation == 0: _draw_era_ambience(reduced)
	if not photo_clean:chart.routes(self,self)

	# 1. Subtle ambient global white airplanes & cargo ships (disabled when ports closed!)
	if not use_snap and not origin_selection_mode and sim_state != null and observation in [0,3]:
		_draw_ambient_traffic()

	if photo_clean:
		if sim_state != null and not use_snap:
			_draw_infected_transits(t)
			_draw_cure_planes(0.0 if reduced else _veh_t)
		return

	# 2. High-detail pinpoint outbreak epicenters, live frontier case sparks, hub markers & border arcs
	if sim_state != null and not use_snap and map_mode == 0:
		if bool(GameState.settings.get("show_port_badges", true)) and observation in [0,3]:
			_draw_hub_status_markers()
		_draw_outbreak_epicenters(t)
		if not origin_selection_mode and sim_state.regions_reached <= 12:
			_draw_origin_zero_marker(t)
		_draw_case_sparks()
		_draw_city_pulses()
		_draw_border_sparks()

	# 3. Live Cure Lab Beacons, World-Zoom Closure Snaps, Vivid Infected Carriers & Cyan Cure Planes!
	if sim_state != null and not use_snap:
		if not origin_selection_mode and (map_mode == 0 or map_mode == 2):
			_draw_cure_labs(t)
		if not origin_selection_mode and map_mode == 0:
			_draw_closure_flashes(t)
		_draw_infected_transits(t)
		_draw_cure_planes(0.0 if reduced else _veh_t)
		if not origin_selection_mode and map_mode == 0:
			_draw_ability_fx(t)

	# 4. Arrival Shockwaves
	for sw in _shockwaves:
		var p: float = float(sw["age"]) / float(sw["duration"])
		var pos: Vector2 = uv_to_screen(sw["uv"])
		if pos.x < -60.0 or pos.x > size.x + 60.0:
			continue
		var col: Color = sw["color"]
		var e: float = 1.0 - pow(1.0 - p, 3.0) # fast out, slow settle
		var big: float = 42.0 * clampf(zoom * 0.55, 0.8, 1.5)
		var fade: float = (1.0 - p) * (1.0 - p)
		# Landing flash, then two rings of different speed
		if p < 0.18:
			_dot(pos, lerpf(3.0, 10.0, p / 0.18), Color(1.0, 0.92, 0.82, 0.55 * (1.0 - p / 0.18)))
		draw_arc(pos, lerpf(4.0, big, e), 0.0, TAU, 40, Color(col.r, col.g, col.b, fade * 0.85), lerpf(2.6, 1.0, p), true)
		var p2: float = clampf((p - 0.12) / 0.88, 0.0, 1.0)
		if p2 > 0.0:
			var e2: float = 1.0 - pow(1.0 - p2, 3.0)
			draw_arc(pos, lerpf(3.0, big * 0.62, e2), 0.0, TAU, 32, Color(1.0, 0.90, 0.78, (1.0 - p2) * (1.0 - p2) * 0.55), 1.2, true)
		_dot(pos, 2.4, Color(col.r, col.g, col.b, fade))

	# 5. Origin Selection Reticle
	if origin_selection_mode and selected_region_id != "" and sim_data.region_by_id.has(selected_region_id):
		# Targeting brackets around the country, breathing slightly, with a pin on its main city
		var sr: Dictionary = sim_data.region_by_id[selected_region_id]
		var bb: Array = sr["uv_bounds"]
		var p0: Vector2 = uv_to_screen(Vector2(float(bb[0]), float(bb[1])))
		var p1: Vector2 = uv_to_screen(Vector2(float(bb[2]), float(bb[3])))
		if p1.x < p0.x:
			p1.x += _get_map_draw_rect().size.x
		var box := Rect2(p0, p1 - p0).abs()
		if box.end.x >= -60.0 and box.position.x <= size.x + 60.0:
			var grow: float = 10.0 + sin(t * 3.0) * 2.0
			box = box.grow(grow)
			if box.size.x < 60.0:
				box = box.grow_individual((60.0 - box.size.x) * 0.5, 0.0, (60.0 - box.size.x) * 0.5, 0.0)
			if box.size.y < 50.0:
				box = box.grow_individual(0.0, (50.0 - box.size.y) * 0.5, 0.0, (50.0 - box.size.y) * 0.5)
			var L: float = clampf(minf(box.size.x, box.size.y) * 0.22, 8.0, 22.0)
			var bc: Color = ThemeFactory.COL_CRIMSON_HOT
			for cn in [[box.position, Vector2(1, 0), Vector2(0, 1)], [Vector2(box.end.x, box.position.y), Vector2(-1, 0), Vector2(0, 1)], [Vector2(box.position.x, box.end.y), Vector2(1, 0), Vector2(0, -1)], [box.end, Vector2(-1, 0), Vector2(0, -1)]]:
				draw_line(cn[0], cn[0] + cn[1] * L, bc, 2.0, true)
				draw_line(cn[0], cn[0] + cn[2] * L, bc, 2.0, true)
			var dl: Array = sr.get("districts", [])
			var c: Array = sr["uv_center"]
			if not dl.is_empty():
				c = [dl[0][0], dl[0][1]]
			var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
			var rp: float = fmod(t * 0.7, 1.0)
			draw_arc(pos, lerpf(4.0, 16.0, rp), 0.0, TAU, 24, Color(bc.r, bc.g, bc.b, (1.0 - rp) * 0.8), 1.5, true)
			_dot(pos, 3.2, bc)

	# 6. Zoom-LOD Country Labels
	if _cine.is_empty() or float(_cine["t"]) > CINE_DUR - 0.6:
		label_placed.append_array(label_exclusions)
		chart.reports(self,self,label_placed)
		_draw_country_labels(label_placed)
		if observation == 0: _draw_city_labels(label_placed)


func _draw_screen_overlays(t: float) -> void:
	if photo_clean or sim_data == null or globe_active:
		return
	var use_snap: bool = not playback_snapshot.is_empty()

	# 7. Tactile Bio-Bubbles (Orange First-Arrival, Amber Mutagen, Blue Cure Flasks)
	if sim_state != null and not origin_selection_mode and not use_snap:
		_draw_collectibles(t)

	# 8. Pop particles & floating "+3" numbers
	for pt in _pop_particles:
		var a: float = 1.0 - (float(pt["age"]) / float(pt["dur"]))
		var c: Color = pt["col"]
		_dot(pt["pos"], 3.2 * a, Color(c.r, c.g, c.b, a))

	# Hex shards from burst tokens
	for sh in _shards:
		var a2: float = 1.0 - float(sh["age"]) / float(sh["dur"])
		var c2: Color = sh["col"]
		var hp := PackedVector2Array()
		for k in range(6):
			var ang: float = float(sh["rot"]) + float(k) * TAU / 6.0
			hp.append((sh["pos"] as Vector2) + Vector2(cos(ang), sin(ang)) * float(sh["size"]) * (0.6 + 0.4 * a2))
		draw_colored_polygon(hp, Color(c2.r, c2.g, c2.b, a2 * 0.95))

	# Motes flying to the counter: a glowing bead with a short tail, accelerating as it arrives
	for fl in _flyers:
		var tt: float = (float(fl["age"]) - float(fl["delay"])) / float(fl["dur"])
		if tt < 0.0:
			continue
		var e: float = tt * tt * (3.0 - 2.0 * tt)
		e = lerpf(e, tt * tt, 0.5)
		var cf: Color = fl["col"]
		for k in range(5):
			var u: float = clampf(e - float(k) * 0.035, 0.0, 1.0)
			var q: Vector2 = (fl["p0"] as Vector2).lerp(fl["c"], u).lerp((fl["c"] as Vector2).lerp(fl["p2"], u), u)
			var fa: float = (1.0 - float(k) / 5.0)
			_dot(q, (3.6 if k == 0 else 2.4) * fa, Color(cf.r, cf.g, cf.b, 0.85 * fa))
		var hq: Vector2 = (fl["p0"] as Vector2).lerp(fl["c"], e).lerp((fl["c"] as Vector2).lerp(fl["p2"], e), e)
		_dot(hq, 7.0, Color(cf.r, cf.g, cf.b, 0.22))
		_dot(hq, 2.0, Color(1, 1, 1, 0.9))

	# "+N": pops in big, settles, rises and fades
	var f_bold: Font = ThemeFactory.font_display_bold()
	for ft in _float_texts:
		var p: float = float(ft["age"]) / float(ft["duration"])
		var pop_s: float = 1.0 + 0.45 * (1.0 - smoothstep(0.0, 0.18, p))
		var fs: int = int(22.0 * pop_s)
		var pos: Vector2 = uv_to_screen(ft["uv"]) + Vector2(0.0, -30.0 - 40.0 * (1.0 - pow(1.0 - p, 2.0)))
		var col: Color = ft["color"].lightened(0.15)
		col.a = 1.0 - smoothstep(0.55, 1.0, p)
		var txt: String = str(ft["text"])
		var tw: float = f_bold.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var o: Vector2 = pos + Vector2(-tw * 0.5, 0.0)
		draw_string_outline(f_bold, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color(0.03, 0.02, 0.02, col.a * 0.85))
		draw_string(f_bold, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)

	# 9. Floating Hover Country Telemetry Card (shows exact Infected count instantaneously!)
	if bool(GameState.settings.get("show_hover_tooltip", true)) and sim_state != null and not use_snap and not origin_selection_mode and hovered_region_id != "" and not _dragging and _cine.is_empty() and hover_card_enabled:
		_draw_hover_tooltip()

	# 10. Cinematic letterbox and title card
	_draw_pip_shadow()
	_draw_cinematic()


var _trails := preload("res://src/map/RouteInk.gd").new()


## A route already travelled, including a turn back from a closed port.
## The lane's knots already describe its course. Slice to the vehicle's
## own position and project the result in one pass.
func _draw_route_path(lane: Dictionary, phase: float, turned: bool, col: Color) -> void:
	if col.a < .004 or lane.is_empty(): return
	var distance := phase*float(lane.total)
	var knots: PackedFloat32Array = lane.cum
	var path: PackedVector2Array = lane.pts
	var k := knots.bsearch(distance)
	if turned:
		path = path.slice(k)
		path.reverse()
	else:
		path = path.slice(0,k)
	path.append(_lane_point(lane,distance))
	if path.size()<2: return
	var rect := _draw_rect_cache
	var into_screen := Transform2D(.0,rect.size,.0,rect.position)
	# Crossing the date line only affects a small number of routes.
	if lane.get("wraps",false):
		for part in _trails.sections(path):
			_trails.stripe(into_screen*part,col,1.,true)
	else:
		_trails.stripe(into_screen*path,col,1.,true)


const QUEUE_HEAD: float = 0.87     # route fraction of the first ship held off a closed port
const QUEUE_WAITING: int = 3        # freighters drawn already waiting there, ahead of the lane's own ships


## Spacing (route fraction) between ships queued off a closed port: about the same sea distance on any lane.
static func _queue_gap(tr: Dictionary) -> float:
	var lane: Dictionary = tr.get("lane", {})
	var total: float = float(lane.get("total", 0.1)) if not lane.is_empty() else 0.1
	return clampf(0.0045 / maxf(total, 0.005), 0.015, 0.08)


## Where ship i of a lane waits when its destination port is shut (slot 0 nearest the harbour).
static func _queue_hold(tr: Dictionary, i: int) -> float:
	return maxf(0.4, QUEUE_HEAD - _queue_gap(tr) * float(QUEUE_WAITING + i))


## Vehicles pull out slowly, cruise, and slow again on arrival (gentler for ships than planes).
static func _ease_route(u: float, is_air: bool) -> float:
	var e: float = u * u * (3.0 - 2.0 * u)
	return lerpf(u, e, 0.30 if is_air else 0.45)


## Screen point and heading of a carrier at fraction u of its route (planes arc, ships follow the lane).
func _route_at(tr: Dictionary, u: float, p0: Vector2, mid: Vector2, p2: Vector2) -> Array:
	var lane: Dictionary = tr.get("lane", {})
	if not lane.is_empty():
		var la: Array = _lane_at(lane, u)
		return [_wrap_screen(la[0]), _uv_dir_to_screen(la[1])]
	var a: Vector2 = p0.lerp(mid, u).lerp(mid.lerp(p2, u), u)
	var b2: float = minf(1.0, u + 0.01)
	var b: Vector2 = p0.lerp(mid, b2).lerp(mid.lerp(p2, b2), b2)
	var dv: Vector2 = (b - a).normalized() if b2 > u else (a - p0).normalized()
	return [a, dv if dv != Vector2.ZERO else Vector2.RIGHT]


## 1919 telegraph network: capitals and cable landings ([lon, lat, region id whose fall silences the wire]).
const WIRE_NODES: Dictionary = {
	"london": [-0.13, 51.51, "gbr"], "paris": [2.35, 48.86, "fra"], "berlin": [13.40, 52.52, "deu"],
	"warsaw": [21.01, 52.23, "pol"], "moscow": [37.62, 55.75, "rus"], "madrid": [-3.70, 40.42, "esp"],
	"lisbon": [-9.14, 38.72, "prt"], "rome": [12.50, 41.90, "ita"], "cairo": [31.24, 30.04, "egy"],
	"bombay": [72.88, 19.08, "ind"], "singapore": [103.82, 1.35, ""], "batavia": [106.85, -6.21, "idn"],
	"melbourne": [144.96, -37.81, "aus"], "hongkong": [114.17, 22.32, ""], "peking": [116.40, 39.90, "chn"],
	"tokyo": [139.69, 35.69, "jpn"], "capetown": [18.42, -33.92, "zaf"], "newyork": [-74.01, 40.71, "usa"],
	"sanfran": [-122.42, 37.77, "usa"], "ottawa": [-75.70, 45.42, "can"], "mexico": [-99.13, 19.43, "mex"],
	"rio": [-43.20, -22.91, "bra"], "buenosaires": [-58.38, -34.60, "arg"],
}
const WIRE_LINES: Array = [
	["london", "newyork"], ["london", "paris"], ["paris", "berlin"], ["berlin", "warsaw"], ["warsaw", "moscow"],
	["paris", "madrid"], ["madrid", "lisbon"], ["paris", "rome"], ["rome", "cairo"], ["cairo", "bombay"],
	["bombay", "singapore"], ["singapore", "batavia"], ["batavia", "melbourne"], ["singapore", "hongkong"],
	["hongkong", "peking"], ["peking", "tokyo"], ["moscow", "peking"], ["cairo", "capetown"], ["newyork", "ottawa"],
	["newyork", "mexico"], ["newyork", "sanfran"], ["sanfran", "tokyo"], ["lisbon", "rio"], ["rio", "buenosaires"],
]
const WIRE_SPEED: float = 0.09    # a Morse packet's speed along a wire, in map widths per second
## Modern-day satellites: [inclination, ascending node, phase (degrees), seconds per orbit]. Slow on purpose.
const SATELLITES: Array = [
	[51.6, -40.0, 10.0, 230.0], [97.6, 25.0, 140.0, 270.0], [55.0, 115.0, 250.0, 310.0],
	[97.9, 165.0, 300.0, 285.0], [28.5, -125.0, 75.0, 250.0],
]


func _draw_era_ambience(reduced: bool) -> void:
	var a: float = _era_fx_a * (1.0 - smoothstep(1.6, 2.5, zoom))
	if a <= 0.01 or sim_data == null:
		return
	if EraStyle.is_1919():
		_draw_telegraph(a, reduced)
	elif sim_data.era_id == "modern":
		_draw_satellites(a, reduced)


## Era details fade where the HUD bars, the menu column or a side panel cover the map.
func _era_fade_at(p: Vector2) -> float:
	var fy: float = smoothstep(50.0, 96.0, p.y) * (1.0 - smoothstep(size.y - 150.0, size.y - 108.0, p.y))
	var right: float = maxf(label_clip_right, tooltip_avoid_right)
	var fx: float = smoothstep(label_clip_left, label_clip_left + 80.0, p.x) * (1.0 - smoothstep(size.x - right - 60.0, size.x - right, p.x))
	return fy * fx


static func _lonlat_uv(lon: float, lat: float) -> Vector2:
	return Vector2((lon + 180.0) / 360.0, (82.5 - lat) / 139.0)


## Wires as great circles (unwrapped across the date line), with the dashed base drawn from one prebuilt
## line mesh in map space, so the whole network costs a single draw call per frame.
func _build_telegraph() -> void:
	_telegraph.clear()
	_telegraph_mesh = null
	_telegraph_era = sim_data.era_id
	var rng := RandomNumberGenerator.new()
	rng.seed = 1919
	var codes: Array = ["-.-. --.-", "... ---", "--.- .-.", ".-. -..", "-.. ..-.", ".--. -.--", "-.-- ...", "--. .-.."]
	var dashes := PackedVector2Array()
	for ln in WIRE_LINES:
		var na: Array = WIRE_NODES[ln[0]]
		var nb: Array = WIRE_NODES[ln[1]]
		var a3: Vector3 = _uv_to_unit(_lonlat_uv(float(na[0]), float(na[1])))
		var b3: Vector3 = _uv_to_unit(_lonlat_uv(float(nb[0]), float(nb[1])))
		var n: int = maxi(4, int(ceil(rad_to_deg(a3.angle_to(b3)) / 1.2)))
		var pts := PackedVector2Array()
		var cum := PackedFloat32Array()
		for i in range(n + 1):
			var q: Vector2 = _unit_to_uv(a3.slerp(b3, float(i) / float(n)))
			if i > 0:
				while q.x - pts[i - 1].x > 0.5: q.x -= 1.0
				while q.x - pts[i - 1].x < -0.5: q.x += 1.0
				cum.append(cum[i - 1] + Vector2(q.x - pts[i - 1].x, (q.y - pts[i - 1].y) * 0.5).length())
			else:
				cum.append(0.0)
			pts.append(q)
		for i in range(0, n, 2):
			var d0 := Vector2(fposmod(pts[i].x, 1.0), pts[i].y)
			var d1 := Vector2(fposmod(pts[i + 1].x, 1.0), pts[i + 1].y)
			if absf(d1.x - d0.x) < 0.5:
				dashes.append(d0)
				dashes.append(d1)
		var marks: Array = []
		var pos: float = 0.0
		var code: String = codes[rng.randi() % codes.size()]
		for ch in code:
			if ch == " ":
				pos += 2.0
				continue
			var l: float = 3.0 if ch == "-" else 1.0
			marks.append([pos, pos + l])
			pos += l + 1.2
		_telegraph.append({"path": {"pts": pts, "cum": cum, "total": maxf(cum[cum.size() - 1], 0.0001)},
			"a": str(na[2]), "b": str(nb[2]), "marks": marks, "len_units": pos,
			"off": rng.randf() * 30.0, "pause": rng.randf_range(2.5, 7.5)})
	if dashes.size() >= 2:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = dashes
		_telegraph_mesh = ArrayMesh.new()
		_telegraph_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arr)


## A wire falls silent once either end has collapsed.
func _wire_alive(w: Dictionary) -> bool:
	if sim_state == null:
		return true
	for rid in [w["a"], w["b"]]:
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if not rs.is_empty() and float(rs["collapsed"]) / maxf(1.0, float(rs["pop"])) > 0.95:
			return false
	return true


func _draw_telegraph(a: float, reduced: bool) -> void:
	if _telegraph_era != sim_data.era_id:
		_build_telegraph()
	var r: Rect2 = _get_map_draw_rect()
	if _telegraph_mesh != null:
		draw_mesh(_telegraph_mesh, null, Transform2D(Vector2(r.size.x, 0.0), Vector2(0.0, r.size.y), r.position), Color(0.86, 0.72, 0.48, 0.12 * a))
	if reduced:
		return   # the wires stay; nothing runs along them
	# Dots and dashes: one packet at a time per wire, out and back, with a pause between messages
	var unit: float = 2.4 / maxf(r.size.x, 1.0)
	var half: float = r.size.x * 0.5
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	for w in _telegraph:
		var path: Dictionary = w["path"]
		var total: float = float(path["total"])
		var plen: float = float(w["len_units"]) * unit
		var travel: float = (total + plen) / WIRE_SPEED
		var period: float = travel + float(w["pause"])
		var tt: float = _time_sec + float(w["off"])
		var k: int = int(floor(tt / period))
		var ph: float = tt - float(k) * period
		if ph > travel or not _wire_alive(w):
			continue
		var head: float = ph * WIRE_SPEED
		var back: bool = k % 2 == 1
		for m in w["marks"]:
			var s0: float = head - float(m[1]) * unit
			var s1: float = head - float(m[0]) * unit
			if s1 < 0.0 or s0 > total:
				continue
			s0 = clampf(s0, 0.0, total)
			s1 = clampf(s1, 0.0, total)
			if back:
				var tmp: float = s0
				s0 = total - s1
				s1 = total - tmp
			var q0: Vector2 = _wrap_screen(_lane_point(path, s0))
			var q1: Vector2 = _wrap_screen(_lane_point(path, s1))
			if absf(q1.x - q0.x) > half:
				continue
			var fa: float = _era_fade_at((q0 + q1) * 0.5) * a * (1.0 - 0.55 * float(m[0]) / maxf(1.0, float(w["len_units"])))
			if fa <= 0.01:
				continue
			pts.append(q0)
			pts.append(q1)
			cols.append(Color(1.0, 0.86, 0.58, 0.60 * fa))
	if not pts.is_empty():
		draw_multiline_colors(pts, cols, 1.6)


func _sat_uv(s: Array, tt: float) -> Vector2:
	var inc: float = deg_to_rad(float(s[0]))
	var th: float = deg_to_rad(float(s[2])) + TAU * tt / float(s[3])
	var lat: float = asin(sin(inc) * sin(th))
	var lon: float = deg_to_rad(float(s[1])) + atan2(cos(inc) * sin(th), cos(th)) - tt * 0.0035 # the Earth turning under it
	return Vector2(fposmod(rad_to_deg(lon) + 180.0, 360.0) / 360.0, (82.5 - rad_to_deg(lat)) / 139.0)


## Modern day: a few satellites crossing slowly at high altitude, tiny dots with short trails.
func _draw_satellites(a: float, reduced: bool) -> void:
	var tt: float = 0.0 if reduced else _time_sec
	for i in range(SATELLITES.size()):
		var s: Array = SATELLITES[i]
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		var head := Vector2.ZERO
		var head_a: float = 0.0
		for k in range(5):
			var uv: Vector2 = _sat_uv(s, tt - float(4 - k) * 0.9)
			var p: Vector2 = uv_to_screen(uv)
			var f: float = _era_fade_at(p) * a * smoothstep(0.0, 0.05, uv.y) * (1.0 - smoothstep(0.95, 1.0, uv.y))
			pts.append(p)
			cols.append(Color(0.80, 0.90, 1.0, 0.20 * f * float(k) / 4.0))
			head = p
			head_a = f
		if head_a <= 0.01:
			continue
		_polyline_wrapped(pts, cols, 1.0)
		var tw: float = 0.75 + 0.25 * sin(tt * 1.7 + float(i) * 2.3)
		_dot(head, 1.8, Color(0.70, 0.85, 1.0, 0.14 * head_a))
		_dot(head, 0.9, Color(0.92, 0.97, 1.0, 0.75 * head_a * tw))


func _draw_ambient_traffic() -> void:
	var traffic_mode: String = str(GameState.settings.get("traffic", "full"))
	if traffic_mode == "off":
		return
	var view := Rect2(Vector2(-40, -40), size + Vector2(80, 80))
	var far: bool = zoom < 1.8          # zoomed out: only the big routes, small icons, no trails
	var sz: float = clampf(0.55 + zoom * 0.17, 0.72, 1.55) * lerpf(1.0, 1.22, smoothstep(4.0, MAX_ZOOM, zoom))   # a touch larger right up close
	var activity: float = 1.0
	if sim_state != null and sim_state.global_gdp_base > 0.0:
		var alive: float = 1.0 - sim_state.global_collapsed / maxf(1.0, sim_state.total_pop)
		activity = clampf(minf(sim_state.global_gdp / sim_state.global_gdp_base, alive) * 1.15, 0.12, 1.0)
	var map_h: float = _get_map_draw_rect().size.y
	var map_w: float = _get_map_draw_rect().size.x
	# 2019's packed skies: longer, softer contrails that spread into a haze, drawn on the busy (major) lanes even
	# zoomed out; they shorten again as you zoom in, so close views get no busier
	var busy_sky: bool = float(sim_data.era.get("air_traffic", 1.0)) > 1.2
	var stationary := bool(GameState.settings.get("reduced_motion",false))
	var holds: Dictionary = {}
	var booms: Dictionary = {}
	# Spacing: no two carriers closer than `sep` on screen, none near the plague's own vehicles or the Cure's
	# (last frame's positions), at most two in any patch of screen (so traffic spreads evenly rather than
	# swarming the busy hubs) and at most `budget` in all. Major routes come first in the list, so when
	# something has to give it is a minor lane's carrier, and it fades rather than pops.
	var sep: float = lerpf(52.0, 40.0, smoothstep(1.4, 4.0, zoom))
	var sep2: float = sep * sep
	var area_k: float = clampf(sqrt(size.x * size.y / 1440000.0), 1.0, 1.8)
	var budget: int = int(round((24.0 if far else 36.0) * area_k * (0.75 if traffic_mode == "light" else 1.0)))
	const CELL_PX: float = 230.0
	var per_cell: int = 2
	var cells: Dictionary = {}
	var placed := PackedVector2Array()
	var prio_r2: float = (sep * 1.15) * (sep * 1.15)
	for pass_i in range(2):   # carriers already showing claim their space first, then newcomers fill the gaps
		for tr in _ambient_traffic:
			var is_air: bool = str(tr["mode"]) == "air"
			if (far or traffic_mode == "light") and not bool(tr.get("major", false)):
				if pass_i == 0:
					# hidden at this zoom: start from nothing, so they fade in when the view comes back to them
					(tr["crowd"] as Array).fill(0.0)
					(tr["crowd_tgt"] as Array).fill(0.0)
				continue
			var openness: float = float(tr["open"])
			var lane: Dictionary = tr.get("lane", {})
			var p0: Vector2 = uv_to_screen(tr["from_uv"])
			var p2: Vector2 = uv_to_screen(tr["to_uv"])
			var box := Rect2(p0, Vector2.ZERO).expand(p2).grow(80.0)
			if not lane.is_empty():
				# The lane's bounds in map space never change: work them out once, not by projecting every point
				# each frame. Same box, since the map-to-screen projection is only a scale and an offset.
				var ub: Rect2
				if tr.has("uv_box"):
					ub = tr["uv_box"]
				else:
					var lp: PackedVector2Array = lane["pts"]
					ub = Rect2(lp[0], Vector2.ZERO)
					for q in lp:
						if q.x < .0 or q.x >= 1.: lane["wraps"] = true
						ub = ub.expand(Vector2(fposmod(q.x, 1.0), q.y))
					tr["uv_box"] = ub
				box = Rect2(uv_to_screen(ub.position), Vector2.ZERO).expand(uv_to_screen(ub.end)).grow(30.0)
			if not view.intersects(box):
				continue
			var lift_px: float = float(tr["lift"]) * map_h
			var mid: Vector2 = (p0 + p2) * 0.5 + Vector2(0.0, -lift_px)
			var route_px: float = maxf(1.0, p0.distance_to(p2)) if lane.is_empty() else maxf(1.0, float(lane["total"]) * map_w)
			var ph: Array = tr["phases"]
			var dirs: Array = tr["dirs"]
			var live: Array = tr["live"]
			var crowd: Array = tr["crowd"]
			var crowd_tgt: Array = tr["crowd_tgt"]
			var n_show: int = 1 if far else maxi(1, int(ceil(float(ph.size()) * activity)))
			# Below close zoom the minor lanes carry one quiet vehicle each, so the big routes and the plague's own
			# traffic (orange: carriers turned back, cyan: the Cure) stand out instead of a sky full of white crosses
			var minor_dim: float = 1.0
			if not far and not bool(tr.get("major", false)) and zoom < 3.0:
				n_show = 1
				minor_dim = lerpf(0.55, 1.0, smoothstep(2.2, 3.0, zoom))
			var blocked: bool = bool(tr["block_from"]) or bool(tr["block_to"])
			var q_n: int = 0   # ships drawn waiting in this lane's queue (alternate sides)
			if blocked and not is_air and bool(tr["block_to"]) and not far and not booms.has(tr["to_id"]) and not lane.is_empty():
				# A closed port: a red-and-white boom strung across the approach, just off the harbour
				booms[tr["to_id"]] = true
				var gap: float = _queue_gap(tr)
				var qf: float = clampf(float(tr["closed_t"]) / 6.0, 0.0, 1.0)   # the boom and the queue appear as the port shuts
				var bh: Array = _route_at(tr, _ease_route(QUEUE_HEAD + gap * 0.8, false), p0, mid, p2)
				var bp: Vector2 = bh[0]
				var bn: Vector2 = (bh[1] as Vector2).orthogonal()
				var half: float = 9.0 * sz
				draw_line(bp + bn * (half + 1.0), bp - bn * (half + 1.0), Color(0.0, 0.0, 0.0, 0.55 * qf), 3.6, true)
				for k in range(6):
					var a0: float = -1.0 + float(k) / 3.0
					var bc: Color = Color(1.0, 0.30, 0.24, 0.95 * qf) if k % 2 == 0 else Color(0.96, 0.94, 0.90, 0.85 * qf)
					draw_line(bp + bn * half * a0, bp + bn * half * (a0 + 1.0 / 3.0), bc, 2.0, true)
				_dot(bp + bn * half, 1.8, Color(1.0, 0.30, 0.24, qf))
				_dot(bp - bn * half, 1.8, Color(1.0, 0.30, 0.24, qf))
				# Freighters already turned away wait at anchor in a line back out to sea (the lane's own ships join behind)
				for k in range(QUEUE_WAITING):
					var qa: float = qf * clampf(float(tr["closed_t"]) / 6.0 - float(k) * 0.6, 0.0, 1.0)
					if qa <= 0.02:
						continue
					var qh: Array = _route_at(tr, _ease_route(QUEUE_HEAD - gap * float(k), false), p0, mid, p2)
					var qd: Vector2 = (qh[1] as Vector2).rotated(sin(_veh_t * 0.35 + float(k) * 1.9) * 0.22)
					var qs: Vector2 = (qh[1] as Vector2).orthogonal() * (1.0 if k % 2 == 0 else -1.0) * 2.2 * sz
					var qb: Vector2 = Vector2(sin(_veh_t * 0.8 + float(k) * 2.3), cos(_veh_t * 0.6 + float(k))) * 0.7
					_draw_ship_icon(qh[0] + qs + qb, qd, Color(1.0, 0.80, 0.60, 0.85 * qa), 4.6 * sz, false)
			if stationary and blocked: continue
			for car_i in range(mini(n_show, ph.size())):
				var lv: float = float(live[car_i])
				if lv <= 0.02:
					continue
				var u: float = float(ph[car_i])
				var d: float = float(dirs[car_i])
				# Ease in out of the port / airport so nothing pops into existence mid-air
				var edge_fade: float = smoothstep(0.0, 0.06, u) * smoothstep(1.0, 0.94, u)
				var vis: float = lv * maxf(openness, 0.6 if blocked else openness) * edge_fade * minor_dim
				var anchored: bool = blocked and not is_air and bool(tr["block_to"]) and d > 0.0 and u >= _queue_hold(tr, car_i) - 0.002
				if anchored:
					vis = lv * maxf(openness, 0.6)
					if far:
						continue
				if vis <= 0.02:
					continue
				# Ships at anchor off a shut port always show (the queue is the point); everyone else takes a turn
				var incumbent: bool = anchored or float(crowd[car_i]) >= 0.5
				if (pass_i == 0) != incumbent:
					continue
				var ue: float = _ease_route(u, is_air)
				var head: Array = _route_at(tr, ue, p0, mid, p2)
				var hp: Vector2 = head[0]
				if not anchored:
					if not view.has_point(hp):
						# off screen: it comes in as a newcomer, fading up at the edge if there is room for it
						# At the date line, a carrier in the adjacent tile
						# still owns its space on the screen.
						if not view.has_point(hp+Vector2(map_w if hp.x<0. else -map_w,.0)):
							crowd[car_i] = 0.0
							crowd_tgt[car_i] = 0.0
						continue
					# A carrier already showing keeps flying unless it all but sits on another (a plane never
					# vanishes mid-route just for crossing a busy patch); a newcomer needs the full spacing
					var keep: bool = float(crowd_tgt[car_i]) > 0.5
					var cell := Vector2i(int(floor(hp.x / CELL_PX)), int(floor(hp.y / CELL_PX)))
					var room: bool = keep or (placed.size() < budget and int(cells.get(cell, 0)) < per_cell)
					var r2: float = sep2 * (0.2 if keep else 1.0)
					if room:
						for q in placed:
							if q.distance_squared_to(hp) < r2:
								room = false
								break
					if room:
						var pr2: float = prio_r2 * (0.35 if keep else 1.0)
						for q in _prio_pts:
							if q.distance_squared_to(hp) < pr2:
								room = false
								break
					crowd_tgt[car_i] = 1.0 if room else 0.0
					vis *= float(crowd[car_i])
					if not room and vis <= 0.02:
						continue
					if room:
						placed.append(hp)
						cells[cell] = int(cells.get(cell, 0)) + 1
				else:
					placed.append(hp)
				if vis <= 0.02:
					continue
				if anchored:
					q_n += 1
				if observation == 0 and not anchored and zoom >= 2.8:
					var strength := vis * smoothstep(2.8,3.6,zoom)
					var pc := Color(.92,.94,.98,.16*strength) if is_air else Color(.72,.86,.96,.16*strength)
					if d < .0: pc = Color(1.,.78,.55,.25*strength)
					_draw_route_path(lane,ue,d<.0,pc)
				var hd: Vector2 = (head[1] as Vector2) * (1.0 if d >= 0.0 else -1.0)
				var turned: bool = d < 0.0
				# Planes climb after take-off and descend to land: a touch bigger and further from their shadow mid-flight
				var alt: float = sin(clampf(u, 0.0, 1.0) * PI)
				if is_air:
					var col: Color = Color(1.0, 0.78, 0.55) if turned else Color(0.93, 0.95, 0.98)
					if not far or busy_sky:
						# Contrail: a thin pale line that fades to nothing behind the plane (2019: longer, over a soft haze)
						# up close the trail stretches out and spreads into a soft haze behind the twin lines
						var close_t: float = smoothstep(2.6, 5.0, zoom)
						var px_len: float = lerpf(14.0, 30.0, close_t) if not busy_sky else lerpf(46.0, 26.0, smoothstep(1.8, 4.0, zoom))
						var trail_u: float = minf(0.04 if not busy_sky else 0.12, px_len * sz / route_px)
						var n_pts: int = 4 if far else 7
						var cpts := PackedVector2Array()
						var ccols := PackedColorArray()
						var scols := PackedColorArray()
						var tot: float = float(lane.get("total", 0.0))
						var core_a: float = (0.20 if not busy_sky else (0.12 if far else 0.17)) * vis * (0.3 + 0.7 * alt)
						for k in range(n_pts):
							var f: float = float(k) / float(n_pts - 1)
							var uu: float = _ease_route(clampf(u - trail_u * (1.0 - f) * d, 0.0, 1.0), true)
							# planes always fly an arc: one lookup on it (same point _route_at gives, without the heading)
							cpts.append(_wrap_screen(_lane_point(lane, uu * tot)) if tot > 0.0 else _route_at(tr, uu, p0, mid, p2)[0])
							ccols.append(Color(col.r, col.g, col.b, core_a * f * f))
							if busy_sky:
								scols.append(Color(col.r, col.g, col.b, 0.055 * vis * f * (0.4 + 0.6 * alt)))
							elif close_t > 0.01:
								# the haze is widest and faintest where the trail is oldest
								scols.append(Color(col.r, col.g, col.b, 0.07 * close_t * vis * sin(f * PI) * (0.4 + 0.6 * alt)))
						if busy_sky:
							_polyline_wrapped(cpts, scols, 2.4 if far else 3.4)
						elif close_t > 0.01 and not far:
							_polyline_wrapped(cpts, scols, 4.0 * sz)
						if zoom >= 1.55 and not far and cpts.size() >= 2:
							# Delicate twin-engine parallel contrails offset along wing axis
							var wing_p := Vector2(-hd.y, hd.x) * (1.55 * sz)
							var cpts_l := PackedVector2Array()
							var cpts_r := PackedVector2Array()
							for ci in range(cpts.size()):
								cpts_l.append(cpts[ci] + wing_p)
								cpts_r.append(cpts[ci] - wing_p)
							_polyline_wrapped(cpts_l, ccols, 0.95)
							_polyline_wrapped(cpts_r, ccols, 0.95)
						else:
							_polyline_wrapped(cpts, ccols, 1.0)
					# zoomed out a plane keeps a faint ground shadow too (without one the 3 px silhouettes read as
					# scattered white crosses, unlike the rimmed ships next to them)
					_draw_airplane_icon(hp, hd, Color(col.r, col.g, col.b, (0.95 if turned else 0.74) * vis), (3.9 if far else 4.6) * sz * (0.86 + 0.18 * alt), true, 0.35 + 0.65 * alt)
				else:
					var scol: Color = Color(1.0, 0.80, 0.60) if (turned or anchored) else Color(0.86, 0.91, 0.95)
					if anchored:
						# Slight stagger and a slow swing at anchor, so the queue reads as moored ships, not a frozen convoy
						var side: Vector2 = hd.orthogonal() * (1.0 if q_n % 2 == 0 else -1.0) * 2.2 * sz
						var bob: Vector2 = Vector2(sin(_veh_t * 0.9 + float(car_i) * 2.1), cos(_veh_t * 0.7 + float(car_i))) * 0.8
						var swing: Vector2 = hd.rotated(sin(_veh_t * 0.35 + float(car_i) * 1.7) * 0.22)
						_draw_ship_icon(hp + side + bob, swing, Color(scol.r, scol.g, scol.b, 0.9 * vis), 4.6 * sz, false)
					else:
						var tot_s: float = float(lane.get("total", 0.0))
						if not far and zoom >= 2.6 and tot_s > 0.0:
							# A fading line of churned foam along the lane behind the ship
							var wake_u: float = minf(0.05, 26.0 * sz / route_px)
							var wpts := PackedVector2Array()
							var wcols := PackedColorArray()
							var wa: float = 0.16 * vis * smoothstep(2.6, 3.4, zoom)
							for k in range(6):
								var f: float = float(k) / 5.0
								var uw: float = _ease_route(clampf(u - wake_u * (1.0 - f) * d, 0.0, 1.0), false)
								wpts.append(_wrap_screen(_lane_point(lane, uw * tot_s)))
								wcols.append(Color(0.80, 0.90, 0.97, wa * f * f))
							_polyline_wrapped(wpts, wcols, 1.2 * sz)
						_draw_ship_icon(hp, hd, Color(scol.r, scol.g, scol.b, (0.95 if turned else 0.78) * vis), (3.4 if far else 4.3) * sz, not far)
			# Holding pattern over a newly shut airport
			if is_air and not far and bool(tr["block_to"]) and float(tr["closed_t"]) < 30.0 and zoom >= 2.0 and not holds.has(tr["to_id"]) and holds.size() < 4:
				holds[tr["to_id"]] = true
				var fade: float = 1.0 - float(tr["closed_t"]) / 30.0
				var rad: float = 9.0 + zoom * 1.5
				var r_map: Rect2 = _get_map_draw_rect()
				var d_hold := p0 - p2
				if r_map.size.x > 1.0:
					d_hold.x = fmod(d_hold.x + r_map.size.x * 1.5, r_map.size.x) - r_map.size.x * 0.5
				var dir_hold: Vector2 = d_hold.normalized() if d_hold.length_squared() > 0.001 else Vector2.LEFT
				var c0: Vector2 = p2 + dir_hold * rad * 2.2
				var a0: float = _veh_t * 1.6
				var arc := PackedVector2Array()
				for k in range(9):
					var a2: float = a0 - float(k) * 0.22
					arc.append(c0 + Vector2(cos(a2), sin(a2) * 0.6) * rad)
				draw_polyline(arc, Color(1.0, 0.78, 0.55, 0.22 * fade), 1.0, true)
				_draw_airplane_icon(arc[0], (arc[0] - arc[1]).normalized(), Color(1.0, 0.80, 0.58, 0.9 * fade), 5.0 * sz, true)

	_trails.flush(self)


func _draw_hub_status_markers() -> void:
	var f_s: float = clampf(0.62 + zoom * 0.09, 0.75, 1.2)
	for r_def in sim_data.regions:
		var tier: int = int(r_def["label_tier"])
		if (tier <= 1 and zoom < 2.6) or (tier == 2 and zoom < 3.4) or (tier > 2 and zoom < 4.4):
			continue
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if rs.is_empty():
			continue
		if bool(r_def["has_air_hub"]):
			var pa: Vector2 = uv_to_screen(_airport_uv(r_def)) + Vector2(0.0, -16.0 * f_s) # sits clear of the country's name
			# If the badge would still land on the name (airport near the label point), lift it above the label
			var lc: Array = r_def["uv_center"]
			var lp: Vector2 = uv_to_screen(Vector2(float(lc[0]), float(lc[1])))
			if absf(pa.x - lp.x) < 46.0 and pa.y > lp.y - 22.0 * f_s and pa.y < lp.y + 12.0:
				pa.y = lp.y - 22.0 * f_s
			if pa.x > 8 and pa.x < size.x - 8 and pa.y > 52 and pa.y < size.y - 112:
				_draw_hub_badge(pa, true, bool(rs["air_open"]), f_s)
		if bool(r_def["has_sea_hub"]) and _ports.has(rid):
			var pd: Vector2 = uv_to_screen(_port_uv(rid))
			var lc2: Array = r_def["uv_center"]
			var lp2: Vector2 = uv_to_screen(Vector2(float(lc2[0]), float(lc2[1])))
			if absf(pd.x - lp2.x) < 46.0 and absf(pd.y - (lp2.y - 2.0)) < 11.0:
				pd.y = lp2.y + 16.0 * f_s
			if pd.x > 8 and pd.x < size.x - 8 and pd.y > 52 and pd.y < size.y - 112:
				_draw_hub_badge(pd, false, bool(rs["sea_open"]), f_s)


func _draw_hub_badge(pos: Vector2, is_air: bool, is_open: bool, sc: float) -> void:
	var r: float = 6.2 * sc
	var ink := Color(0.045, 0.045, 0.05, 0.92)
	var c: Color = Color(0.90, 0.88, 0.82, 0.85) if is_open else Color(0.95, 0.40, 0.32, 0.80)
	# Hexagonal plate, so hubs read as part of the game's hex language
	var pts := PackedVector2Array()
	for i in range(6):
		var a: float = PI / 6.0 + float(i) * TAU / 6.0
		pts.append(pos + Vector2(cos(a), sin(a)) * r)
	if not _shape_meshes.has("hex"):
		var hx := PackedVector2Array()
		for i in range(6):
			var a: float = PI / 6.0 + float(i) * TAU / 6.0
			hx.append(Vector2(cos(a), sin(a)))
		_shape_mesh("hex", [hx])
	draw_mesh(_shape_meshes["hex"], null, Transform2D(0.0, Vector2(r, r), 0.0, pos), ink)
	var ring := pts.duplicate()
	ring.append(pts[0])
	draw_polyline(ring, Color(c.r, c.g, c.b, 0.85), 1.1, true)
	var g: float = r * 0.62
	if is_air:
		_draw_airplane_icon(pos + Vector2(0.0, 0.3), Vector2(0.0, -1.0), c, g * 0.95, false)
	else:
		# Anchor: shank, stock and curved flukes
		draw_line(pos + Vector2(0, -g * 0.85), pos + Vector2(0, g * 0.70), c, 1.2, true)
		draw_line(pos + Vector2(-g * 0.42, -g * 0.45), pos + Vector2(g * 0.42, -g * 0.45), c, 1.2, true)
		draw_arc(pos + Vector2(0, g * 0.05), g * 0.68, PI * 0.15, PI * 0.85, 10, c, 1.2, true)
		_dot(pos + Vector2(0, -g * 0.92), g * 0.16, c)
	if not is_open:
		draw_line(pos + Vector2(-r * 0.62, r * 0.62), pos + Vector2(r * 0.62, -r * 0.62), Color(0.95, 0.40, 0.32, 0.9), 1.4, true)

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
		_dot(pos, lerpf(2.2, 0.9, p), core_col)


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
		_dot(head, 4.2 * a + 1.5, Color(1.0, 0.45, 0.20, a * 0.95))


func _draw_outbreak_epicenters(t: float) -> void:
	for r_def in sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		if rs.is_empty(): continue
		var active: float = float(rs["active"])
		if active < 0.5: continue
		# Beacons only mark fresh outbreaks, not countries whose infected share fell because everyone died
		if float(rs["collapsed"]) / maxf(1.0, float(rs["pop"])) > 0.01 or float(rs["peak_reach"]) > 0.08:
			continue
		var dists: Array = r_def.get("districts", [])
		var e_di: int = int(rs.get("entry_district", 0))
		var c: Array = r_def["uv_center"]
		if not dists.is_empty() and e_di >= 0 and e_di < dists.size():
			c = [dists[e_di][0], dists[e_di][1]]
		var dl0: int = _draw_layer_for(r_def, rs, clampi(e_di, 0, 7))
		if dl0 >= BORDER_LAYER0:
			var src0: String = str((rs.get("pocket_from", {}) as Dictionary).get(str(clampi(e_di, 0, 7)), ""))
			var ouv: Vector2 = _layer_origin_uv(int(r_def["index"]), dl0, src0)
			c = [ouv.x, ouv.y]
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
			_dot(pos, 6.5, Color(1.0, 0.15, 0.14, 0.30))
			_dot(pos, 3.6, Color(1.0, 0.30, 0.20, 0.98))
		elif active_r < 0.06 and rec_r < 0.15:
			_dot(pos, 5.2, Color(1.0, 0.14, 0.14, 0.30))
			_dot(pos, 2.6, Color(1.0, 0.28, 0.20, 0.92))


func _draw_origin_zero_marker(t: float) -> void:
	var oid: String = sim_state.starting_region_id
	if oid == "" or not sim_data.region_by_id.has(oid):
		return
	var r_def: Dictionary = sim_data.region_by_id[oid]
	var rs: Dictionary = sim_state.regions.get(oid, {})
	if rs.is_empty():
		return
	var c: Array = r_def["uv_center"]
	var dists: Array = r_def.get("districts", [])
	var e_di: int = int(rs.get("entry_district", 0))
	if not dists.is_empty() and e_di >= 0 and e_di < dists.size():
		c = [dists[e_di][0], dists[e_di][1]]
	var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
	if pos.x < 24.0 or pos.x > size.x - 24.0 or pos.y < 54.0 or pos.y > size.y - 114.0:
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var fade: float = clampf(1.0 - float(maxi(0, sim_state.regions_reached - 6)) / 7.0, 0.28, 1.0)
	var cr: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
	var r_ret: float = 15.0
	var rot: float = 0.0 if reduced else (t * 0.45)
	_marker_rects.append(Rect2(pos - Vector2(r_ret + 5.0, r_ret + 5.0), Vector2(r_ret + 5.0, r_ret + 5.0) * 2.0))
	for seg in range(4):
		var a0: float = rot + float(seg) * (TAU * 0.25) + 0.22
		draw_arc(pos, r_ret, a0, a0 + (TAU * 0.25) - 0.44, 10, Color(cr.r, cr.g, cr.b, 0.68 * fade), 1.3, true)
	# Crisp cardinal reticle ticks
	for dir_t in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		draw_line(pos + dir_t * (r_ret - 3.0), pos + dir_t * (r_ret + 4.0), Color(cr.r, cr.g, cr.b, 0.85 * fade), 1.3, true)
	if zoom >= 1.45:
		var f_caps: Font = ThemeFactory.font_caps()
		var lbl_s: String = "INDEX CASE" if EraStyle.is_1919() else "PATIENT ZERO"
		var lw: float = f_caps.get_string_size(lbl_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 12.0
		var box := Rect2(pos.x - lw * 0.5, pos.y - r_ret - 25.0, lw, 16.0)
		for marker in _marker_rects:
			if marker.intersects(box.grow(2.0)):
				box.position.y = marker.position.y - box.size.y - 4.0
		if pos.y - box.position.y > 82.0 or box.position.y < 60.0 or box.position.x < 6.0 or box.end.x > size.x - 6.0 or _marker_hit(box).has_area():
			return
		_marker_rects.append(box)
		draw_rect(box, Color(0.04, 0.03, 0.035, 0.86 * fade), true)
		draw_rect(box, Color(cr.r, cr.g, cr.b, 0.68 * fade), false, 1.0)
		draw_string(f_caps, Vector2(box.position.x + 6.0, box.position.y + 12.0), lbl_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1.0, 0.88, 0.84, 0.96 * fade))


func _draw_infected_transits(t: float) -> void:
	for arr in sim_state.arrivals:
		var from_def: Dictionary = sim_data.region_by_id.get(arr["from_id"], {})
		var to_def: Dictionary = sim_data.region_by_id.get(arr["to_id"], {})
		if from_def.is_empty() or to_def.is_empty(): continue
		var mode: String = str(arr["mode"])
		# Revenant hordes walk the land route; a ghost ship drifts along the sea lane
		var horde: bool = mode == "horde"
		if horde:
			mode = "sea" if bool(arr.get("by_sea", false)) else "land"
		var lane_i: Dictionary = _lane(str(arr["from_id"]), str(arr["to_id"])) if mode == "sea" else {}
		if mode == "sea" and lane_i.is_empty():
			continue # no water route between them: never draw a ship over land
		var p0: Vector2
		var p2: Vector2
		if mode == "air":
			p0 = uv_to_screen(_airport_uv(from_def))
			p2 = uv_to_screen(_airport_uv(to_def))
		elif mode == "sea":
			p0 = uv_to_screen(_port_uv(str(arr["from_id"])))
			p2 = uv_to_screen(_port_uv(str(arr["to_id"])))
		else:
			p0 = uv_to_screen(Vector2(float(from_def["uv_center"][0]), float(from_def["uv_center"][1])))
			p2 = uv_to_screen(Vector2(float(to_def["uv_center"][0]), float(to_def["uv_center"][1])))
		if mode == "air":
			lane_i = _air_arc(_airport_uv(from_def), _airport_uv(to_def))
		var dist: float = p0.distance_to(p2)
		if dist < 3.0 and lane_i.is_empty(): continue
		var lift: float = clampf(dist * (0.24 if mode != "land" else 0.08), 8.0, 115.0)
		var p1: Vector2 = (p0 + p2) * 0.5 + Vector2(0.0, -lift)

		var col: Color = Color(1.0, 0.16, 0.18, 1.0)
		if mode == "sea": col = Color(1.0, 0.34, 0.14, 1.0)
		elif mode == "spore": col = Color(0.24, 0.95, 0.56, 1.0)
		if horde: col = Color(0.62, 0.88, 0.24, 1.0)

		var dep: float = float(arr["depart_tick"])
		var arv: float = float(arr["arrive_tick"])
		var prog: float = clampf((float(sim_state.tick) + tick_frac - dep) / maxf(1.0, arv - dep), 0.0, 1.0)

		# Faint full route, then a bright gradient trail behind the carrier (ships follow their lane)
		var tr_i: Dictionary = {"lane": lane_i}
		var route := PackedVector2Array()
		var rcols := PackedColorArray()
		for s in range(41):
			route.append(_route_at(tr_i, float(s) / 40.0, p0, p1, p2)[0])
			rcols.append(Color(col.r, col.g, col.b, 0.09))
		_polyline_wrapped(route, rcols, 1.0)
		var tail_pts := PackedVector2Array()
		var tail_cols := PackedColorArray()
		var tail_start: float = maxf(0.0, prog - (0.32 if lane_i.is_empty() else 0.18))
		var isc: float = clampf(0.80 + zoom * 0.14, 1.0, 1.7)   # infected carriers grow with zoom, always larger than traffic
		# Two passes: a wide soft glow, then the bright core line (a red contrail / a churned red wake)
		for pass_i in range(2):
			tail_pts = PackedVector2Array()
			tail_cols = PackedColorArray()
			for s in range(13):
				var f: float = float(s) / 12.0
				tail_pts.append(_route_at(tr_i, _ease_route(lerpf(tail_start, prog, f), mode == "air"), p0, p1, p2)[0])
				tail_cols.append(Color(col.r, col.g, col.b, (0.9 * f * f) if pass_i == 1 else (0.22 * f)))
			_polyline_wrapped(tail_pts, tail_cols, (1.8 if pass_i == 1 else 5.5) * (0.8 + 0.2 * isc))

		var prog_e: float = _ease_route(prog, mode == "air")
		var hh: Array = _route_at(tr_i, prog_e, p0, p1, p2)
		var head: Vector2 = hh[0]
		var dir: Vector2 = hh[1]
		_prio_pts_next.append(head)

		# Infected carriers: red plane, red ship, green spore cloud, each on a dark halo with a slow beacon ring
		var beat: float = fposmod(t * 0.9 + float(dep) * 0.37, 1.0)
		_dot(head, 11.0 * isc, Color(0.0, 0.0, 0.0, 0.30))
		_dot(head, 9.0 * isc, Color(col.r, col.g, col.b, 0.20))
		draw_arc(head, (8.0 + 12.0 * beat) * isc, 0.0, TAU, 24, Color(col.r, col.g, col.b, 0.55 * (1.0 - beat)), 1.3, true)
		if horde and mode == "sea":
			_draw_ship_icon(head, dir, Color(0.58, 0.84, 0.24, 1.0), 7.0 * isc, true, Color(0.40, 0.70, 0.16))
		elif horde:
			# A shambling knot of the dead: a few figures milling around the head of the column
			for hi in range(6):
				var ha: float = float(hi) * 2.39996 + float(dep) * 0.11
				var hr: float = (2.0 + float(hi % 3) * 1.6) * isc
				var wob := Vector2(sin(t * 2.3 + ha * 3.0), cos(t * 1.9 + ha * 2.0)) * 0.9 * isc
				var hp: Vector2 = head - dir * float(hi) * 1.2 * isc + Vector2(cos(ha), sin(ha)) * hr + wob
				_dot(hp, 2.1 * isc, Color(0.05, 0.07, 0.03, 0.9))
				_dot(hp, 1.4 * isc, Color(0.70, 0.92, 0.32, 1.0))
		elif mode == "air":
			var alt_i: float = sin(prog * PI)
			_draw_airplane_icon(head, dir, Color(1.0, 0.26, 0.24, 1.0), 7.4 * isc * (0.86 + 0.18 * alt_i), true, 0.35 + 0.65 * alt_i)
		elif mode == "sea":
			_draw_ship_icon(head, dir, Color(1.0, 0.40, 0.20, 1.0), 7.0 * isc, true, Color(1.0, 0.30, 0.16))
		elif mode == "spore":
			_dot(head, 4.5 + sin(t * 9.0) * 0.9, Color(0.6, 1.0, 0.78, 0.98))
		elif EraStyle.is_1919():
			_draw_train_icon(head, dir, Color(1.0, 0.30, 0.22, 1.0), 6.0 * isc, t)
		else:
			_dot(head, 3.8, Color(1.0, 0.22, 0.22, 1.0))


func _draw_flask_glyph(pos: Vector2, r: float, col: Color) -> void:
	## Crisp miniature lab flask silhouette (neck + triangular bulb + lit meniscus).
	var neck_w: float = r * 0.28
	var top_y: float = -r * 0.85
	var sh_y: float = -r * 0.24
	var bot_y: float = r * 0.72
	var base_w: float = r * 0.78
	var outline := PackedVector2Array([
		pos + Vector2(-neck_w, top_y),
		pos + Vector2(neck_w, top_y),
		pos + Vector2(neck_w, sh_y),
		pos + Vector2(base_w, bot_y),
		pos + Vector2(-base_w, bot_y),
		pos + Vector2(-neck_w, sh_y),
		pos + Vector2(-neck_w, top_y),
	])
	var liquid := PackedVector2Array([
		pos + Vector2(-base_w * 0.62, r * 0.18),
		pos + Vector2(base_w * 0.62, r * 0.18),
		pos + Vector2(base_w * 0.88, bot_y - 0.5),
		pos + Vector2(-base_w * 0.88, bot_y - 0.5),
	])
	draw_colored_polygon(liquid, Color(col.r, col.g, col.b, col.a * 0.62))
	draw_polyline(outline, col, maxf(1.1, r * 0.20), true)
	draw_line(pos + Vector2(-neck_w * 1.45, top_y), pos + Vector2(neck_w * 1.45, top_y), col, maxf(1.2, r * 0.22), true)


func _draw_cure_labs(t: float) -> void:
	if not sim_state.research_mobilized or sim_state.research_top_contributors.is_empty():
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var old: bool = EraStyle.is_1919()
	var base_col: Color = Color(0.46, 0.84, 0.86) if old else ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.84, 1.0))
	var prog_frac: float = 1.0 if sim_state.research_deployed else clampf(sim_state.research_progress / 100.0, 0.0, 1.0)
	var f_caps: Font = ThemeFactory.font_caps()
	var n_labs: int = mini(3, sim_state.research_top_contributors.size())
	for rank in range(n_labs):
		var entry: Dictionary = sim_state.research_top_contributors[rank]
		var cid: String = str(entry.get("region_id", ""))
		if cid == "" or not sim_data.region_by_id.has(cid):
			continue
		var rs: Dictionary = sim_state.regions.get(cid, {})
		if not rs.is_empty() and float(rs["collapsed"]) / maxf(1.0, float(rs["pop"])) >= 0.90:
			continue
		var share_v: float = float(entry.get("share", 0.0))
		if share_v <= 0.01 and rank > 0:
			continue
		var pos: Vector2 = uv_to_screen(_lab_uv(cid))
		if pos.x < -60.0 or pos.x > size.x + 60.0 or pos.y < 44.0 or pos.y > size.y - 104.0:
			continue
		var sc: float = (1.12 if rank == 0 else (0.92 if rank == 1 else 0.78)) * clampf(0.84 + zoom * 0.09, 0.86, 1.28)
		var r_core: float = 10.5 * sc
		var pulse: float = 0.5 if reduced else (0.5 + 0.5 * sin(t * (3.2 if sim_state.research_deployed else 2.2) + float(rank) * 1.9))
		# Soft ambient beacon glow
		_dot(pos, r_core * (2.25 + 0.35 * pulse), Color(base_col.r, base_col.g, base_col.b, 0.08 + 0.07 * pulse))
		_dot(pos, r_core * 1.45, Color(base_col.r, base_col.g, base_col.b, 0.14 + 0.06 * pulse))
		# Rotating segmented targeting arcs
		var rot: float = 0.0 if reduced else t * (0.72 if rank == 0 else -0.58) + float(rank) * 1.2
		var r_ring: float = r_core + 4.8 * sc
		_marker_rects.append(Rect2(pos - Vector2(r_ring + 2.0, r_ring + 2.0), Vector2(r_ring + 2.0, r_ring + 2.0) * 2.0))
		for seg in range(3):
			var a0: float = rot + float(seg) * (TAU / 3.0) + 0.20
			var a1: float = a0 + (TAU / 3.0) - 0.58
			draw_arc(pos, r_ring, a0, a1, 14, Color(base_col.r, base_col.g, base_col.b, 0.68 if rank == 0 else 0.48), 1.4, true)
		# Dark obsidian hex core plate
		var hex_pts := PackedVector2Array()
		for k in range(6):
			var ang: float = PI / 6.0 + float(k) * (TAU / 6.0)
			hex_pts.append(pos + Vector2(cos(ang), sin(ang)) * r_core)
		draw_colored_polygon(hex_pts, Color(0.03, 0.055, 0.075, 0.94))
		var hex_ring := hex_pts.duplicate()
		hex_ring.append(hex_pts[0])
		draw_polyline(hex_ring, Color(base_col.r, base_col.g, base_col.b, 0.50), 1.1, true)
		# Radial Cure progress arc right around the lab core
		draw_arc(pos, r_core + 1.4, -PI * 0.5, -PI * 0.5 + TAU * prog_frac, 28, Color(base_col.lightened(0.25), 0.94), 2.0, true)
		# Miniature lab flask glyph inside core
		_draw_flask_glyph(pos + Vector2(0.0, 0.5), 5.4 * sc, Color(0.90, 0.98, 1.0, 0.95))
		# Compact lead-lab pill below beacon (only rank 0 and enough room so map stays uncluttered)
		if rank == 0 and zoom >= 1.12:
			var tag_s: String = ("%s · %d%%" % ["SERUM LAB" if old else "LEAD LAB", int(round(share_v * 100.0))]) if share_v > 0.04 else ("SERUM LAB" if old else "LEAD LAB")
			var tw: float = f_caps.get_string_size(tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x + 10.0
			var pr := Rect2(pos.x - tw * 0.5, pos.y + r_ring + 3.0, tw, 14.0)
			_marker_rects.append(pr)
			draw_rect(pr, Color(0.025, 0.045, 0.065, 0.86), true)
			draw_rect(pr, Color(base_col.r, base_col.g, base_col.b, 0.55), false, 1.0)
			draw_string(f_caps, Vector2(pr.position.x + 5.0, pr.position.y + 10.5), tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, base_col.lightened(0.25))

	# Disruption glitch waves & Cure 100% release shockwaves
	for lp in _lab_pulses:
		var age: float = float(lp["age"])
		if age < 0.0:
			continue
		var dur: float = maxf(0.01, float(lp["dur"]))
		var p: float = clampf(age / dur, 0.0, 1.0)
		var pos2: Vector2 = uv_to_screen(lp["uv"])
		if pos2.x < -160.0 or pos2.x > size.x + 160.0:
			continue
		var kind_s: String = str(lp["kind"])
		if kind_s == "disrupt":
			var e: float = 1.0 - pow(1.0 - p, 3.0)
			var fade: float = (1.0 - p) * (1.0 - p)
			var rcol := Color(1.0, 0.30, 0.18, fade * 0.95)
			var acol := Color(1.0, 0.68, 0.22, fade * 0.78)
			draw_arc(pos2, lerpf(10.0, 52.0, e), 0.0, TAU, 32, rcol, lerpf(2.8, 1.0, p), true)
			draw_arc(pos2, lerpf(8.0, 34.0, e), 0.4, 2.7, 18, acol, 1.6, true)
			draw_arc(pos2, lerpf(8.0, 34.0, e), 3.6, 5.9, 18, acol, 1.6, true)
			# Brief horizontal interference glitch bars across the lab beacon
			if p < 0.55:
				var ga: float = (1.0 - p / 0.55) * 0.85
				for k in range(3):
					var gx: float = sin(t * 48.0 + float(k) * 7.3) * 11.0
					var gy: float = (float(k) - 1.0) * 6.5
					draw_line(pos2 + Vector2(gx - 13.0, gy), pos2 + Vector2(gx + 13.0, gy), Color(1.0, 0.32, 0.22, ga), 1.8)
			# Floating "-CURE" tag rising above disrupted lab
			var tag_y: float = pos2.y - 18.0 - 22.0 * e
			var dtxt: String = "−SERUM" if old else "−CURE"
			var dtw: float = f_caps.get_string_size(dtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
			draw_string_outline(f_caps, Vector2(pos2.x - dtw * 0.5, tag_y), dtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, 4, Color(0.03, 0.02, 0.02, fade * 0.9))
			draw_string(f_caps, Vector2(pos2.x - dtw * 0.5, tag_y), dtxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1.0, 0.42, 0.28, fade))
		elif kind_s == "cure_launch":
			# Dramatic 3-ring surgical cyan deployment wave radiating from lead lab
			if p < 0.22:
				var fa: float = (1.0 - p / 0.22)
				_dot(pos2, lerpf(12.0, 38.0, p / 0.22), Color(0.75, 0.98, 1.0, fa * 0.45))
			for ring_i in range(3):
				var rp: float = clampf((p - float(ring_i) * 0.14) / 0.72, 0.0, 1.0)
				if rp <= 0.0 or rp >= 1.0:
					continue
				var er: float = 1.0 - pow(1.0 - rp, 2.6)
				var rf: float = (1.0 - rp) * (1.0 - rp)
				var max_r: float = (135.0 - float(ring_i) * 24.0) * clampf(0.85 + zoom * 0.15, 0.9, 1.45)
				draw_arc(pos2, lerpf(10.0, max_r, er), 0.0, TAU, 48, Color(base_col.r, base_col.g, base_col.b, rf * (0.90 - float(ring_i) * 0.18)), lerpf(3.2, 1.0, rp), true)


func _draw_closure_flashes(t: float) -> void:
	if _closure_flashes.is_empty():
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var f_caps: Font = ThemeFactory.font_caps()
	# Closures that land close together (a coast of ports shutting the same week) share one plate and one tag
	# ("3 PORTS SHUT") instead of stacking their tags into an unreadable pile. The newest leads its group.
	var groups: Array = []   # [lead flash, screen pos, [kinds]]
	for i in range(_closure_flashes.size() - 1, -1, -1):
		var gf: Dictionary = _closure_flashes[i]
		var gp: Vector2 = uv_to_screen(gf["uv"])
		if gp.x < -70.0 or gp.x > size.x + 70.0 or gp.y < 44.0 or gp.y > size.y - 104.0:
			continue
		var joined: bool = false
		for og in groups:
			if (og[1] as Vector2).distance_to(gp) < 58.0:
				(og[2] as Array).append(str(gf["kind"]))
				joined = true
				break
		if not joined:
			groups.append([gf, gp, [str(gf["kind"])]])
	var tags_placed: Array[Rect2] = []
	for grp in groups:
		var cf: Dictionary = grp[0]
		var p: float = clampf(float(cf["age"]) / maxf(0.01, float(cf["dur"])), 0.0, 1.0)
		var pos: Vector2 = grp[1]
		var kinds: Array = grp[2]
		var kind_s: String = str(cf["kind"])
		var col: Color = Color(1.0, 0.28, 0.20) if kind_s in ["air", "anarchy"] else Color(1.0, 0.58, 0.16)
		var a_in: float = smoothstep(0.0, 0.07, p)
		var a_out: float = 1.0 - smoothstep(0.68, 1.0, p)
		var alpha: float = a_in * a_out
		if alpha <= 0.01:
			continue
		var slam: float = 1.0 if reduced else lerpf(1.65, 1.0, 1.0 - pow(1.0 - clampf(p / 0.14, 0.0, 1.0), 3.0))
		# Initial shock ring on slam
		if p < 0.35 and not reduced:
			var sp: float = p / 0.35
			var se: float = 1.0 - pow(1.0 - sp, 2.5)
			draw_arc(pos, lerpf(8.0, 34.0, se), 0.0, TAU, 28, Color(col.r, col.g, col.b, (1.0 - sp) * 0.78), lerpf(2.4, 0.9, sp), true)
		var r_h: float = 10.5 * slam
		# Four snapping corner brackets around the shutter plate
		var br: float = r_h + 4.0 * slam
		var bl: float = 4.5
		for corner in [[Vector2(-br, -br), Vector2(1, 0), Vector2(0, 1)], [Vector2(br, -br), Vector2(-1, 0), Vector2(0, 1)], [Vector2(-br, br), Vector2(1, 0), Vector2(0, -1)], [Vector2(br, br), Vector2(-1, 0), Vector2(0, -1)]]:
			var cp: Vector2 = pos + corner[0]
			draw_line(cp, cp + corner[1] * bl, Color(col.r, col.g, col.b, alpha * 0.85), 1.5, true)
			draw_line(cp, cp + corner[2] * bl, Color(col.r, col.g, col.b, alpha * 0.85), 1.5, true)
		# Hex shutter plate + glyph + diagonal red strike-through
		var pts := PackedVector2Array()
		for i in range(6):
			var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
			pts.append(pos + Vector2(cos(ang), sin(ang)) * r_h)
		draw_colored_polygon(pts, Color(0.055, 0.035, 0.035, alpha * 0.94))
		var ring := pts.duplicate()
		ring.append(pts[0])
		draw_polyline(ring, Color(col.r, col.g, col.b, alpha * 0.95), 1.5, true)
		var g: float = r_h * 0.58
		var gc := Color(0.95, 0.92, 0.86, alpha * 0.9)
		if kind_s == "air":
			_draw_airplane_icon(pos + Vector2(0.0, 0.3), Vector2(0.0, -1.0), gc, g * 0.92, false)
		elif kind_s == "sea":
			draw_line(pos + Vector2(0, -g * 0.8), pos + Vector2(0, g * 0.65), gc, 1.3, true)
			draw_line(pos + Vector2(-g * 0.42, -g * 0.4), pos + Vector2(g * 0.42, -g * 0.4), gc, 1.3, true)
			draw_arc(pos + Vector2(0, g * 0.05), g * 0.65, PI * 0.15, PI * 0.85, 10, gc, 1.3, true)
		elif kind_s == "anarchy":
			draw_polyline(PackedVector2Array([pos + Vector2(-g * 0.35, -g * 0.75), pos + Vector2(g * 0.18, -g * 0.05), pos + Vector2(-g * 0.18, g * 0.10), pos + Vector2(g * 0.35, g * 0.80)]), col, 1.8, true)
		else:
			# Sealed border barrier bars
			draw_line(pos + Vector2(-g * 0.65, -g * 0.35), pos + Vector2(g * 0.65, -g * 0.35), gc, 1.5, true)
			draw_line(pos + Vector2(-g * 0.65, g * 0.35), pos + Vector2(g * 0.65, g * 0.35), gc, 1.5, true)
			draw_line(pos + Vector2(-g * 0.35, -g * 0.65), pos + Vector2(-g * 0.35, g * 0.65), gc, 1.3, true)
			draw_line(pos + Vector2(g * 0.35, -g * 0.65), pos + Vector2(g * 0.35, g * 0.65), gc, 1.3, true)
		if kind_s != "anarchy":
			draw_line(pos + Vector2(-r_h * 0.62, r_h * 0.62), pos + Vector2(r_h * 0.62, -r_h * 0.62), Color(1.0, 0.25, 0.18, alpha), 1.8, true)
		# Crisp micro-tag pill above shutter (below it, or left out, if another group's tag is already there)
		var lbl_s: String = str(cf["label"]) if kinds.size() == 1 else _closure_group_label(kinds)
		var lw: float = f_caps.get_string_size(lbl_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x + 10.0
		_marker_rects.append(Rect2(pos - Vector2(br + 2.0, br + 2.0), Vector2(br + 2.0, br + 2.0) * 2.0))
		var box := Rect2(pos.x - lw * 0.5, pos.y - r_h - 19.0, lw, 14.0)
		if _rect_hits(box, tags_placed):
			box.position.y = pos.y + r_h + 5.0
			if _rect_hits(box, tags_placed):
				continue
		tags_placed.append(box)
		_marker_rects.append(box)
		draw_rect(box, Color(0.05, 0.03, 0.03, alpha * 0.88), true)
		draw_rect(box, Color(col.r, col.g, col.b, alpha * 0.78), false, 1.0)
		draw_string(f_caps, Vector2(box.position.x + 5.0, box.position.y + 10.5), lbl_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, col.lightened(0.25))


## The tag for several closures shown as one: "3 PORTS SHUT" when they are all one kind, else "3 CLOSURES".
func _closure_group_label(kinds: Array) -> String:
	var n: int = kinds.size()
	var k0: String = str(kinds[0])
	for k in kinds:
		if str(k) != k0:
			return "%d CLOSURES" % n
	match k0:
		"air":
			return "%d AIRPORTS SHUT" % n
		"sea":
			return "%d PORTS SHUT" % n
		"anarchy":
			return "%d IN ANARCHY" % n
	return ("%d QUARANTINES" % n) if EraStyle.is_1919() else ("%d BORDERS SHUT" % n)


func _top_infected_uvs(max_n: int = 6) -> Array:
	var out: Array = []
	if sim_state == null or sim_data == null:
		return out
	var ranked: Array = []
	for r_def in sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = sim_state.regions.get(rid, {})
		var act: float = float(rs.get("active", 0.0))
		if act >= 1.0:
			ranked.append([act, rid])
	ranked.sort_custom(func(a, b): return float(a[0]) > float(b[0]))
	for i in range(mini(max_n, ranked.size())):
		var rid2: String = str(ranked[i][1])
		var r2: Dictionary = sim_data.region_by_id[rid2]
		out.append({"rid": rid2, "uv": Vector2(float(r2["uv_center"][0]), float(r2["uv_center"][1]))})
	return out


func trigger_ability_fx(ability_id: String) -> void:
	if sim_state == null or sim_data == null:
		return
	var hotspots: Array = _top_infected_uvs(6)
	var epi_uv: Vector2 = Vector2(0.5, 0.38)
	if not hotspots.is_empty():
		epi_uv = hotspots[0]["uv"] as Vector2
	elif sim_data.region_by_id.has(sim_state.starting_region_id):
		var sr: Dictionary = sim_data.region_by_id[sim_state.starting_region_id]
		epi_uv = Vector2(float(sr["uv_center"][0]), float(sr["uv_center"][1]))

	var targets: Array = []
	if ability_id == "spore_volley":
		# Gather freshly launched spore arrivals as emerald targets!
		var seen: Dictionary = {}
		for arr in sim_state.arrivals:
			if str(arr.get("mode", "")) == "spore":
				var tid: String = str(arr.get("to_id", ""))
				if not seen.has(tid) and sim_data.region_by_id.has(tid):
					seen[tid] = true
					var td: Dictionary = sim_data.region_by_id[tid]
					targets.append({"rid": tid, "uv": Vector2(float(td["uv_center"][0]), float(td["uv_center"][1]))})
		if targets.is_empty():
			targets = hotspots
	elif ability_id == "puppet_hosts":
		# Gather infected hubs + their immediate land neighbours for covert border-crossing tendrils
		for h in hotspots:
			var h_rid: String = str(h["rid"])
			var hd: Dictionary = sim_data.region_by_id.get(h_rid, {})
			for nb in hd.get("land_links", []):
				var nid: String = str(nb)
				if sim_data.region_by_id.has(nid):
					var nd: Dictionary = sim_data.region_by_id[nid]
					targets.append({"from_uv": h["uv"], "uv": Vector2(float(nd["uv_center"][0]), float(nd["uv_center"][1]))})
					if targets.size() >= 10:
						break
			if targets.size() >= 10:
				break
	else:
		targets = hotspots

	_ability_fx.append({
		"id": ability_id,
		"uv": epi_uv,
		"targets": targets,
		"age": 0.0,
		"dur": 2.9 if ability_id == "spore_volley" else 2.5,
	})
	# Virus Drift Harvest: siphon glowing violet DNA motes right into the Evolve counter!
	if ability_id == "stabilize_drift" and fly_target_dna.x > 0.0 and not bool(GameState.settings.get("reduced_motion", false)):
		var vi: Color = ThemeFactory.COL_VIOLET.lightened(0.22)
		for k in range(mini(6, maxi(3, hotspots.size()))):
			var src_uv: Vector2 = (hotspots[k % hotspots.size()]["uv"] as Vector2) if not hotspots.is_empty() else epi_uv
			var sp0: Vector2 = uv_to_screen(src_uv)
			var mid: Vector2 = (sp0 + fly_target_dna) * 0.5 + Vector2(sin(float(k) * 1.9) * 52.0, -70.0)
			_flyers.append({
				"p0": sp0, "c": mid, "p2": fly_target_dna, "col": vi,
				"age": 0.0, "dur": 0.72, "delay": float(k) * 0.06, "is_cure": false, "idx": k,
			})
	queue_redraw()


func _draw_hex_outline(center: Vector2, rad: float, col: Color, width: float, rot: float = PI / 6.0) -> void:
	var pts := PackedVector2Array()
	for i in range(7):
		var a: float = rot + float(i % 6) * (TAU / 6.0)
		pts.append(center + Vector2(cos(a), sin(a)) * rad)
	draw_polyline(pts, col, width, true)


func _draw_ability_fx(t: float) -> void:
	if sim_state == null:
		return
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var f_caps: Font = ThemeFactory.font_caps()
	var sc: float = clampf(0.85 + zoom * 0.14, 0.85, 1.5)

	# --- A. Persistent ambience while a timed archetype ability is active ---
	if sim_state.resonance_surge_ticks > 0 or sim_state.puppet_ticks > 0 or sim_state.dormancy_ticks > 0:
		var hot: Array = _top_infected_uvs(6)
		if sim_state.resonance_surge_ticks > 0:
			var am: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.84, 0.24))
			var pulse: float = 0.5 if reduced else (0.5 + 0.5 * sin(t * 3.4))
			for i in range(hot.size()):
				var p: Vector2 = uv_to_screen(hot[i]["uv"] as Vector2)
				if p.x < -60.0 or p.x > size.x + 60.0: continue
				var r0: float = (18.0 + 4.0 * pulse) * sc
				_dot(p, r0 * 1.25, Color(am.r, am.g, am.b, 0.07 + 0.05 * pulse))
				_draw_hex_outline(p, r0, Color(am.r, am.g, am.b, 0.42 + 0.22 * pulse), 1.5, PI / 6.0 + (0.0 if reduced else t * 0.28))
				if i > 0:
					var p_prev: Vector2 = uv_to_screen(hot[i - 1]["uv"] as Vector2)
					if p.distance_to(p_prev) < size.x * 0.42:
						draw_line(p_prev, p, Color(am.r, am.g, am.b, 0.16 + 0.08 * pulse), 1.1, true)
		elif sim_state.puppet_ticks > 0:
			var vi: Color = ThemeFactory.COL_VIOLET.lightened(0.18)
			var pulse_p: float = 0.5 if reduced else (0.5 + 0.5 * sin(t * 2.8))
			for h in hot:
				var p1: Vector2 = uv_to_screen(h["uv"] as Vector2)
				if p1.x < -60.0 or p1.x > size.x + 60.0: continue
				_dot(p1, 14.0 * sc, Color(vi.r, vi.g, vi.b, 0.10 + 0.06 * pulse_p))
				draw_arc(p1, (14.0 + 3.0 * pulse_p) * sc, 0.0, TAU, 24, Color(vi.r, vi.g, vi.b, 0.48), 1.3, true)
				var hd: Dictionary = sim_data.region_by_id.get(str(h["rid"]), {})
				var drawn_nb: int = 0
				for nb in hd.get("land_links", []):
					var nd: Dictionary = sim_data.region_by_id.get(str(nb), {})
					if nd.is_empty(): continue
					var p2: Vector2 = uv_to_screen(Vector2(float(nd["uv_center"][0]), float(nd["uv_center"][1])))
					if p1.distance_to(p2) > size.x * 0.25: continue
					draw_line(p1, p2, Color(vi.r, vi.g, vi.b, 0.28), 1.2, true)
					if not reduced:
						var u_c: float = fposmod(t * 0.65 + float(drawn_nb) * 0.37, 1.0)
						_dot(p1.lerp(p2, u_c), 2.6, Color(1.0, 0.78, 1.0, 0.85))
					drawn_nb += 1
					if drawn_nb >= 2: break
		elif sim_state.dormancy_ticks > 0:
			var ice := Color(0.46, 0.72, 1.0)
			var pulse_d: float = 0.5 if reduced else (0.5 + 0.5 * sin(t * 1.9))
			for h in hot:
				var pd: Vector2 = uv_to_screen(h["uv"] as Vector2)
				if pd.x < -60.0 or pd.x > size.x + 60.0: continue
				var rd: float = (17.0 - 2.5 * pulse_d) * sc
				_dot(pd, rd * 1.3, Color(ice.r, ice.g, ice.b, 0.08))
				for seg in range(6):
					var a0: float = float(seg) * (TAU / 6.0) + (0.0 if reduced else -t * 0.24)
					draw_arc(pd, rd, a0, a0 + 0.58, 8, Color(ice.r, ice.g, ice.b, 0.46), 1.4, true)
			# Hushed scan-dampening ring over active Cure labs
			for entry in sim_state.research_top_contributors.slice(0, 3):
				var cid: String = str(entry.get("region_id", ""))
				if cid == "" or not sim_data.region_by_id.has(cid): continue
				var lp: Vector2 = uv_to_screen(_lab_uv(cid))
				if lp.x < -40.0 or lp.x > size.x + 40.0: continue
				draw_arc(lp, 22.0 * sc, 0.0, TAU, 28, Color(ice.r, ice.g, ice.b, 0.36 + 0.18 * pulse_d), 1.3, true)

	# --- B. Dramatic one-shot trigger bursts ---
	for af in _ability_fx:
		var p: float = clampf(float(af["age"]) / maxf(0.01, float(af["dur"])), 0.0, 1.0)
		var aid: String = str(af["id"])
		var epi: Vector2 = uv_to_screen(af["uv"] as Vector2)
		var tgts: Array = af["targets"]
		var fade: float = (1.0 - p) * (1.0 - p)
		var ease_o: float = 1.0 - pow(1.0 - p, 2.8)
		var banner_s: String = ""
		var banner_c: Color = ThemeFactory.COL_AMBER

		if aid == "resonance_pulse":
			var am2: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.22))
			banner_s = "RESONANCE SURGE"
			banner_c = am2
			for k in range(3):
				var rk: float = clampf((p - float(k) * 0.11) / 0.78, 0.0, 1.0)
				if rk <= 0.0 or rk >= 1.0: continue
				var ek: float = 1.0 - pow(1.0 - rk, 2.5)
				var rad: float = lerpf(16.0, (215.0 - float(k) * 38.0) * sc, ek)
				_draw_hex_outline(epi, rad, Color(am2.r, am2.g, am2.b, (1.0 - rk) * (0.85 - float(k) * 0.18)), lerpf(3.0, 1.1, rk), PI / 6.0 + ek * 0.25)
			for i in range(tgts.size()):
				var tp: Vector2 = uv_to_screen(tgts[i]["uv"] as Vector2)
				if tp.x < -80.0 or tp.x > size.x + 80.0: continue
				_draw_hex_outline(tp, lerpf(10.0, 48.0 * sc, ease_o), Color(am2.r, am2.g, am2.b, fade * 0.72), 1.8)
				if i > 0 and epi.distance_to(tp) < size.x * 0.45:
					draw_line(epi, tp, Color(am2.r, am2.g, am2.b, fade * 0.42), 1.6, true)
		elif aid == "stabilize_drift":
			var vi2: Color = ThemeFactory.COL_VIOLET.lightened(0.24)
			banner_s = "DRIFT HARVEST"
			banner_c = vi2
			draw_arc(epi, lerpf(12.0, 130.0 * sc, ease_o), 0.0, TAU, 40, Color(vi2.r, vi2.g, vi2.b, fade * 0.88), 2.6, true)
			for th in tgts:
				var tp2: Vector2 = uv_to_screen(th["uv"] as Vector2)
				if tp2.distance_to(epi) > size.x * 0.45 or tp2.distance_to(epi) < 8.0: continue
				var mid2: Vector2 = (tp2 + epi) * 0.5 + (epi - tp2).orthogonal().normalized() * 24.0
				var arc2 := PackedVector2Array()
				for s in range(13):
					var u2: float = float(s) / 12.0
					arc2.append(tp2.lerp(mid2, u2).lerp(mid2.lerp(epi, u2), u2))
				draw_polyline(arc2, Color(vi2.r, vi2.g, vi2.b, fade * 0.72), 2.0, true)
				var sp_u: float = clampf(p * 1.45, 0.0, 1.0)
				_dot(tp2.lerp(mid2, sp_u).lerp(mid2.lerp(epi, sp_u), sp_u), 4.2, Color(1.0, 0.88, 1.0, fade))
		elif aid == "puppet_hosts":
			var vi3: Color = Color(0.92, 0.36, 0.88)
			banner_s = "PUPPET HOSTS"
			banner_c = vi3
			draw_arc(epi, lerpf(12.0, 150.0 * sc, ease_o), 0.0, TAU, 36, Color(vi3.r, vi3.g, vi3.b, fade * 0.75), 2.2, true)
			for ln in tgts:
				var a_p: Vector2 = uv_to_screen(ln["from_uv"] as Vector2)
				var b_p: Vector2 = uv_to_screen(ln["uv"] as Vector2)
				if a_p.distance_to(b_p) > size.x * 0.30: continue
				var head_p: Vector2 = a_p.lerp(b_p, clampf(ease_o * 1.3, 0.0, 1.0))
				draw_line(a_p, head_p, Color(vi3.r, vi3.g, vi3.b, fade * 0.85), 2.2, true)
				_dot(head_p, 4.0, Color(1.0, 0.82, 1.0, fade))
		elif aid == "dormancy":
			var ice2 := Color(0.48, 0.78, 1.0)
			banner_s = "DORMANCY  ·  STEALTH"
			banner_c = ice2
			# Inward-contracting glacial stealth veil wave
			var in_r: float = lerpf(210.0 * sc, 16.0 * sc, ease_o)
			_draw_hex_outline(epi, in_r, Color(ice2.r, ice2.g, ice2.b, fade * 0.82), 2.4, PI / 6.0 - ease_o * 0.4)
			draw_arc(epi, in_r * 0.72, 0.0, TAU, 40, Color(ice2.r, ice2.g, ice2.b, fade * 0.50), 1.4, true)
			for th_d in tgts:
				var tp_d: Vector2 = uv_to_screen(th_d["uv"] as Vector2)
				if tp_d.x < -80.0 or tp_d.x > size.x + 80.0: continue
				_draw_hex_outline(tp_d, lerpf(48.0 * sc, 14.0 * sc, ease_o), Color(ice2.r, ice2.g, ice2.b, fade * 0.74), 1.6)
		elif aid == "spore_volley":
			var em: Color = ThemeFactory.cb_color(ThemeFactory.COL_EMERALD, Color(0.32, 0.94, 0.62))
			var gold := Color(0.86, 0.98, 0.56)
			banner_s = "SPORE BURST"
			banner_c = em
			# Lush emerald-gold spore cloud erupting from the epicenter
			for k in range(2):
				var rk2: float = clampf((p - float(k) * 0.12) / 0.76, 0.0, 1.0)
				if rk2 <= 0.0 or rk2 >= 1.0: continue
				var ek2: float = 1.0 - pow(1.0 - rk2, 2.4)
				draw_arc(epi, lerpf(12.0, (140.0 - float(k) * 32.0) * sc, ek2), 0.0, TAU, 36, Color(em.r, em.g, em.b, (1.0 - rk2) * 0.80), 2.4, true)
			for m in range(22):
				var ang: float = float(m) * (TAU / 22.0) + sin(float(m) * 3.7) * 0.18
				var spd_m: float = (42.0 + 96.0 * fposmod(float(m) * 0.618, 1.0)) * sc
				var mp: Vector2 = epi + Vector2(cos(ang), sin(ang) * 0.75) * spd_m * ease_o + Vector2(0.0, -18.0 * ease_o)
				var mr: float = lerpf(4.8, 1.4, p) * (0.7 + 0.5 * fposmod(float(m) * 0.37, 1.0))
				_dot(mp, mr * 2.2, Color(em.r, em.g, em.b, fade * 0.24))
				_dot(mp, mr, Color(gold.r, gold.g, gold.b, fade * 0.92))
			# High-altitude ballistic spore arcs fanning to every target country + landing bloom ripples
			for ti in range(tgts.size()):
				var dst_p: Vector2 = uv_to_screen(tgts[ti]["uv"] as Vector2)
				if absf(dst_p.x - epi.x) > size.x * 0.55: continue
				var dist_t: float = epi.distance_to(dst_p)
				var ctrl_t: Vector2 = (epi + dst_p) * 0.5 + Vector2(0.0, -clampf(dist_t * 0.34, 28.0, 130.0))
				var f_arc: float = clampf(p * 1.65, 0.0, 1.0)
				var pts_s := PackedVector2Array()
				var cols_s := PackedColorArray()
				for s in range(17):
					var u_s: float = (float(s) / 16.0) * f_arc
					pts_s.append(epi.lerp(ctrl_t, u_s).lerp(ctrl_t.lerp(dst_p, u_s), u_s))
					cols_s.append(Color(em.r, em.g, em.b, fade * (0.18 + 0.76 * float(s) / 16.0)))
				if pts_s.size() >= 2:
					draw_polyline_colors(pts_s, cols_s, 2.4, true)
				var head_s: Vector2 = pts_s[pts_s.size() - 1]
				_dot(head_s, 7.5, Color(em.r, em.g, em.b, fade * 0.32))
				_dot(head_s, 3.2, Color(gold.r, gold.g, gold.b, fade * 0.96))
				if f_arc > 0.72:
					var lp2: float = clampf((f_arc - 0.72) / 0.28, 0.0, 1.0)
					draw_arc(dst_p, lerpf(6.0, 38.0 * sc, lp2), 0.0, TAU, 28, Color(em.r, em.g, em.b, fade * 0.85), 2.0, true)

		# Sleek ability announcement badge floating above epicenter
		if banner_s != "" and epi.x > 60.0 and epi.x < size.x - 60.0 and epi.y > 76.0 and epi.y < size.y - 120.0:
			var ba: float = smoothstep(0.0, 0.12, p) * (1.0 - smoothstep(0.68, 1.0, p))
			if ba > 0.02:
				var by: float = epi.y - 26.0 - 24.0 * ease_o
				var btw: float = f_caps.get_string_size(banner_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 16.0
				var bbox := Rect2(epi.x - btw * 0.5, by - 14.0, btw, 18.0)
				draw_rect(bbox, Color(0.03, 0.035, 0.045, ba * 0.88), true)
				draw_rect(bbox, Color(banner_c.r, banner_c.g, banner_c.b, ba * 0.85), false, 1.2)
				draw_string(f_caps, Vector2(bbox.position.x + 8.0, bbox.position.y + 12.5), banner_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, banner_c.lightened(0.28))


func _draw_cure_planes(t: float) -> void:
	if not sim_state.research_mobilized or sim_state.research_top_contributors.is_empty():
		return
	var ships: bool = not bool(sim_data.era.get("flights", true)) # 1919: the Cure sails, on cyan steamers
	var lead_id: String = str(sim_state.research_top_contributors[0]["region_id"])
	if ships:
		for c_entry in sim_state.research_top_contributors:
			var cid: String = str(c_entry["region_id"])
			var c_def: Dictionary = sim_data.region_by_id.get(cid, {})
			if not c_def.is_empty() and not (c_def.get("sea_links", []) as Array).is_empty() and _ports.has(cid):
				lead_id = cid
				break
	if not sim_data.region_by_id.has(lead_id): return
	var lead_def: Dictionary = sim_data.region_by_id[lead_id]
	var p_lead: Vector2 = uv_to_screen(_port_uv(lead_id) if ships else _airport_uv(lead_def))
	var count: int = 8 if sim_state.research_deployed else mini(3, sim_state.research_top_contributors.size())
	var targets: Array = ["usa", "gbr", "deu", "jpn", "chn", "bra", "aus", "zaf", "ind", "fra"]
	if ships:
		var sea_targets: Array = []
		var sea_infected: Array = []
		var sea_other: Array = []
		for link_v in (lead_def.get("sea_links", []) as Array):
			var lid: String = str(link_v)
			if not sim_data.region_by_id.has(lid) or not _ports.has(lid):
				continue
			var l_act: float = float(sim_state.regions.get(lid, {}).get("active", 0.0))
			if l_act >= 100.0:
				sea_infected.append([l_act, lid])
			else:
				sea_other.append(lid)
		sea_infected.sort_custom(func(x, y): return float(x[0]) > float(y[0]))
		for si in sea_infected:
			sea_targets.append(si[1])
		for so in sea_other:
			sea_targets.append(so)
		if sea_targets.is_empty():
			return
		targets = sea_targets.slice(0, 8)
		count = mini(count, targets.size())
	elif sim_state.research_deployed:
		# Deliveries go to the countries that still have the most infected
		var sick: Array = []
		for r_def2 in sim_data.regions:
			var a2: float = float(sim_state.regions[str(r_def2["id"])]["active"])
			if a2 >= 1000.0:
				sick.append([a2, str(r_def2["id"])])
		sick.sort_custom(func(x, y): return float(x[0]) > float(y[0]))
		if not sick.is_empty():
			targets.clear()
			for k in range(mini(10, sick.size())):
				targets.append(sick[k][1])
	for i in range(count):
		var tid: String = str(targets[i % targets.size()]) if ships else (str(sim_state.research_top_contributors[i]["region_id"]) if (not sim_state.research_deployed and i < sim_state.research_top_contributors.size()) else targets[i % targets.size()])
		if tid == lead_id or not sim_data.region_by_id.has(tid): continue
		var p_dst: Vector2 = uv_to_screen(_port_uv(tid) if ships else _airport_uv(sim_data.region_by_id[tid]))
		var dist: float = p_lead.distance_to(p_dst)
		var arc: Dictionary = _lane(lead_id, tid) if ships else _air_arc(_airport_uv(lead_def), _airport_uv(sim_data.region_by_id[tid]))
		if arc.is_empty() or (not ships and dist < 24.0):
			continue
		var u: float = fposmod(t * (0.20 if sim_state.research_deployed else 0.11) * (0.45 if ships else 1.0) + float(i) * 0.23, 1.0)
		var ue: float = _ease_route(u, not ships)
		var la: Array = _lane_at(arc, ue)
		var pos: Vector2 = _wrap_screen(la[0])
		var dir: Vector2 = _uv_dir_to_screen(la[1])
		_prio_pts_next.append(pos)

		# Continuous Cure flight arc: faint full route plus a bright fading trail behind the plane
		var route := PackedVector2Array()
		var rcols := PackedColorArray()
		for s in range(33):
			route.append(_wrap_screen(_lane_at(arc, float(s) / 32.0)[0]))
			rcols.append(Color(0.22, 0.82, 1.0, 0.06 if sim_state.research_deployed else 0.04))
		_polyline_wrapped(route, rcols, 1.0)
		var trail_len: float = 0.22
		var trail := PackedVector2Array()
		var trail_cols := PackedColorArray()
		for s in range(13):
			var a2: float = _ease_route(maxf(0.0, u - trail_len * (1.0 - float(s) / 12.0)), not ships)
			trail.append(_wrap_screen(_lane_at(arc, a2)[0]))
			var fs: float = float(s) / 12.0
			trail_cols.append(Color(0.35, 0.90, 1.0, 0.60 * fs * fs))
		_polyline_wrapped(trail, trail_cols, 1.6)
		_dot(pos, 6.0, Color(0.18, 0.78, 1.0, 0.16))
		if ships:
			_draw_ship_icon(pos, dir, Color(0.55, 0.94, 1.0, 0.95), 6.0, true, Color(0.40, 0.90, 1.0))
		else:
			_draw_airplane_icon(pos, dir, Color(0.55, 0.94, 1.0, 0.95), 6.0, true)


# Airliner outline in its own frame (x along the heading, y to its left, in units of the icon size):
# slim fuselage, swept wings with engines, small tailplane. Icons are placed with one Transform2D, which
# gives the same points as building each vertex in script, at a fraction of the cost (hundreds per frame).
const PLANE_BODY: PackedVector2Array = [
	Vector2(1.20, 0.0), Vector2(1.00, 0.13), Vector2(0.22, 0.14), Vector2(-0.10, 1.05), Vector2(-0.30, 1.05),
	Vector2(-0.22, 0.14), Vector2(-0.78, 0.11), Vector2(-1.02, 0.46), Vector2(-1.14, 0.44), Vector2(-1.08, 0.0),
	Vector2(-1.14, -0.44), Vector2(-1.02, -0.46), Vector2(-0.78, -0.11), Vector2(-0.22, -0.14), Vector2(-0.30, -1.05),
	Vector2(-0.10, -1.05), Vector2(0.22, -0.14), Vector2(1.00, -0.13),
]


func _draw_airplane_icon(pos: Vector2, dir: Vector2, col: Color, sz: float, shadow: bool = true, altitude: float = 1.0) -> void:
	var p := Vector2(-dir.y, dir.x)
	var xf := Transform2D(dir * sz, p * sz, pos)
	var body: ArrayMesh = _shape_mesh("plane", [PLANE_BODY])
	if shadow:
		# A soft shadow on the ground below gives the plane height
		var off := Vector2(sz * 0.55, sz * 0.75) * (0.35 + 0.9 * altitude)
		draw_mesh(body, null, xf.translated(off), Color(0.0, 0.0, 0.0, 0.32 * col.a))
	# A stationary airport badge only needs the silhouette. Airborne
	# flights carry a canopy, engines, winglets and navigation lights.
	if not shadow or sz < 3.75:
		draw_mesh(body,null,xf,col)
		return
	draw_mesh(Traffic.get_model(&"jet"),null,xf,col)
	if zoom >= 2.2 and sz >= 5.4 and col.a > .45 and not bool(GameState.settings.get("reduce_flashing",false)) and not bool(GameState.settings.get("reduced_motion",false)):
		var lamp := pow(maxf(.0,cos(_veh_t*5.7+pos.y*.0048)),6.)
		if lamp>.047: _dot(pos-dir*sz*1.196,sz*.14,Color(1.,1.,1.,lamp*col.a))


# Prebuilt meshes for the small shapes drawn hundreds of times a frame (ships, planes, hub plates). draw_mesh
# with a transform and a modulate colour gives the same pixels as draw_colored_polygon on the transformed points
# (checked pixel for pixel), without triangulating and uploading a new buffer for every icon: about 25x cheaper.
static var _shape_meshes: Dictionary = {}


## Mesh for one or more polygons given in a local frame; `alphas` (optional, one per vertex of the first polygon)
## fades vertices out, for gradients that the modulate colour then tints.
static func _shape_mesh(key: String, polys: Array, alphas: PackedFloat32Array = PackedFloat32Array()) -> ArrayMesh:
	if _shape_meshes.has(key):
		return _shape_meshes[key]
	var verts := PackedVector2Array()
	var idx := PackedInt32Array()
	for poly in polys:
		var base: int = verts.size()
		for i in Geometry2D.triangulate_polygon(poly):
			idx.append(base + i)
		verts.append_array(poly)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_INDEX] = idx
	if not alphas.is_empty():
		var cols := PackedColorArray()
		for a in alphas:
			cols.append(Color(1.0, 1.0, 1.0, a))
		arr[Mesh.ARRAY_COLOR] = cols
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_shape_meshes[key] = m
	return m


## Filled dot: the same 64-sided polygon draw_circle makes (pixel for pixel), from a cached mesh, so the
## hundreds of dots in trails, sparks and markers each frame don't each build and upload a new buffer.
func _dot(pos: Vector2, r: float, col: Color) -> void:
	if r == 0.0:
		return
	if not _shape_meshes.has("dot"):
		var c := PackedVector2Array()
		for i in range(64):
			c.append(Vector2(cos(float(i) * TAU / 64.0), sin(float(i) * TAU / 64.0)))
		_shape_mesh("dot", [c])
	draw_mesh(_shape_meshes["dot"], null, Transform2D(0.0, Vector2(r, r), 0.0, pos), col)


# Ship outlines in the ship's own frame (x along the heading, y to its left, in units of the icon size), built
# once: hull long and slim with a rounded bow and a square stern, seen from above; the rim 18% larger; the wake
# a tapering wedge behind the stern (longer when tinted for an infected ship); deck fittings on top.
static var _ship_hull: PackedVector2Array = PackedVector2Array()
static var _ship_rim: PackedVector2Array = PackedVector2Array()
static var _ship_wake: PackedVector2Array = PackedVector2Array()
static var _ship_wake_long: PackedVector2Array = PackedVector2Array()
static var _m_ship: Dictionary = {}


static func _build_ship_shapes() -> void:
	var hull := PackedVector2Array()
	hull.append(Vector2(1.35, 0.0))
	for k in range(1, 5):
		var a: float = float(k) / 5.0 * PI * 0.5
		hull.append(Vector2(0.75 + 0.60 * cos(a), 0.36 * sin(a)))
	hull.append(Vector2(-1.0, 0.36))
	hull.append(Vector2(-1.0, -0.36))
	for k in range(4, 0, -1):
		var a: float = float(k) / 5.0 * PI * 0.5
		hull.append(Vector2(0.75 + 0.60 * cos(a), -0.36 * sin(a)))
	var rim := PackedVector2Array()
	for q in hull:
		rim.append(q * 1.18)
	_ship_rim = rim
	_ship_wake = PackedVector2Array([Vector2(-1.0, 0.26), Vector2(-1.0 - 2.8, 0.80), Vector2(-1.0 - 2.8, -0.80), Vector2(-1.0, -0.26)])
	_ship_wake_long = PackedVector2Array([Vector2(-1.0, 0.26), Vector2(-1.0 - 4.2, 0.80), Vector2(-1.0 - 4.2, -0.80), Vector2(-1.0, -0.26)])
	var fade := PackedFloat32Array([1.0, 0.0, 0.0, 1.0])
	_m_ship = {
		"hull": _shape_mesh("ship_hull", [hull]), "rim": _shape_mesh("ship_rim", [rim]),
		"wake": _shape_mesh("ship_wake", [_ship_wake], fade), "wake_long": _shape_mesh("ship_wake_long", [_ship_wake_long], fade),
	}
	_ship_hull = hull


## 1919 land crossings: a little steam locomotive with a tender, puffing as it goes.
func _draw_train_icon(pos: Vector2, dir: Vector2, col: Color, sz: float, t: float) -> void:
	var p := Vector2(-dir.y, dir.x)
	# Same construction as the ships and planes: cached meshes in the engine's own frame, drawn with a transform
	# (it built and uploaded three new polygons per train per frame), with a dark rim round the whole train so it
	# reads on bright land the way the ships' rims do
	var xf := Transform2D(dir * sz, p * sz, pos)
	if not _shape_meshes.has("train_loco"):
		var loco := PackedVector2Array([Vector2(1.1, 0.38), Vector2(-0.5, 0.38), Vector2(-0.5, -0.38), Vector2(1.1, -0.38)])
		var tend := PackedVector2Array([Vector2(-0.65, 0.34), Vector2(-1.45, 0.34), Vector2(-1.45, -0.34), Vector2(-0.65, -0.34)])
		var rim := PackedVector2Array([Vector2(1.28, 0.50), Vector2(-1.60, 0.50), Vector2(-1.60, -0.50), Vector2(1.28, -0.50)])
		_shape_mesh("train_loco", [loco])
		_shape_mesh("train_tender", [tend])
		_shape_mesh("train_rim", [rim])
	draw_mesh(_shape_meshes["train_rim"], null, xf, Color(0.04, 0.03, 0.03, 0.6 * col.a))
	draw_mesh(_shape_meshes["train_loco"], null, xf, col)
	draw_mesh(_shape_meshes["train_tender"], null, xf, Color(col.r * 0.7, col.g * 0.6, col.b * 0.55, col.a))
	_dot(pos + dir * sz * 0.75, sz * 0.18, Color(0.08, 0.06, 0.05, col.a)) # chimney
	var ph: float = (0.0 if bool(GameState.settings.get("reduced_motion", false)) else t * 0.8)
	for puff in range(6):
		var f: float = fposmod(ph + float(puff) / 6.0, 1.0)
		var sc_p: Color = Color(0.95, 0.50, 0.20, 0.42 * (1.0 - f)) if puff == 0 else Color(0.68, 0.62, 0.54, 0.40 * (1.0 - f))
		_dot(pos + dir * sz * (0.75 - f * 2.9) + Vector2(0, -sz * (0.3 + f * 1.4)), sz * (0.20 + f * 0.40), sc_p)


func _draw_ship_icon(pos: Vector2, dir: Vector2, col: Color, sz: float, wake: bool = true, wake_col: Color = Color(0.75, 0.86, 0.95, 0.0)) -> void:
	var p := Vector2(-dir.y, dir.x)
	if _ship_hull.is_empty():
		_build_ship_shapes()
	var xf := Transform2D(dir * sz, p * sz, pos)
	if wake:
		# Wake: crisp sea-foam (or crimson/cyan for special ships) tapering wedge + V-shaped Kelvin bow arms
		var tinted: bool = wake_col.a > 0.0
		var w_c: Color = wake_col if tinted else Color(0.78, 0.90, 0.98)
		draw_mesh(_m_ship["wake_long" if tinted else "wake"], null, xf, Color(w_c.r, w_c.g, w_c.b, (0.42 if tinted else 0.22) * col.a))
		if zoom >= 1.35:
			var bow: Vector2 = pos + dir * sz * 1.15
			var arm_l: Vector2 = pos - dir * sz * (3.2 if tinted else 2.5) + p * sz * 1.05
			var arm_r: Vector2 = pos - dir * sz * (3.2 if tinted else 2.5) - p * sz * 1.05
			var va: float = (0.42 if tinted else 0.26) * col.a
			draw_line(bow, arm_l, Color(w_c.r, w_c.g, w_c.b, va), 1.0, true)
			draw_line(bow, arm_r, Color(w_c.r, w_c.g, w_c.b, va), 1.0, true)
			draw_line(pos - dir * sz * 1.0, pos - dir * sz * (3.6 if tinted else 2.6), Color(1.0, 1.0, 1.0, va * 0.72), 0.9, true)
	if sz < 3.5:
		draw_mesh(_m_ship["rim"],null,xf,Color(.02,.03,.04,.55*col.a))
		draw_mesh(_m_ship["hull"],null,xf,col)
		return
	var steam := sim_data.era_id=="e1919"
	draw_mesh(Traffic.get_model(&"liner" if steam else &"container"),null,xf,col)
	if steam and wake:
		var air := .0 if bool(GameState.settings.get("reduced_motion",false)) else _time_sec
		_draw_smoke(self,pos,dir,sz,air,col.a)


static func _draw_smoke(canvas: Control, pos: Vector2, heading: Vector2, sz: float, t: float, opacity: float) -> void:
	var wind := heading.rotated(.135*sin(t*1.34+heading.y*3.))
	var north := wind.orthogonal() * (-1. if wind.x>.0 else 1.)
	var plume := Transform2D(wind*sz*(1.15+.127*sin(t*1.64)),north*sz,pos-heading*sz*.337)
	canvas.draw_mesh(Traffic.get_model(&"smoke"),null,plume,Color(.79,.746,.72,.87*opacity))


func _draw_collectibles(t: float) -> void:
	var f_bold: Font = ThemeFactory.font_caps()
	var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
	var steady := reduced or bool(GameState.settings.get("reduce_flashing", false))
	var mpos: Vector2 = get_local_mouse_position()
	for c in sim_state.collectibles:
		var pos: Vector2 = _collectible_screen_pos(c)
		var kind: String = str(c["kind"])
		# Iconic Plague Inc Bubble Palette: Fiery Red-Orange (first infection), Amber (DNA/Mutagen), Surgical Blue (Cure)
		var outer_col: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
		var core_col: Color = ThemeFactory.cb_color(Color(0.56, 0.09, 0.07), Color(0.54, 0.16, 0.06))
		var label_s: String = "+%d" % int(c["value"])
		if kind == "surge":
			outer_col = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.20))
			core_col = ThemeFactory.cb_color(Color(0.44, 0.24, 0.04), Color(0.42, 0.32, 0.05))
		elif kind == "disruptor":
			outer_col = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.32, 0.82, 1.0))
			core_col = ThemeFactory.cb_color(Color(0.04, 0.24, 0.42), Color(0.06, 0.28, 0.48))
			label_s = "CURE"

		var life_left: float = clampf(float(int(c["expire_tick"]) - sim_state.tick) / maxf(1.0, float(int(c["expire_tick"]) - int(c["spawn_tick"]))), 0.0, 1.0)
		var urgent: bool = life_left < 0.26
		var cid: int = int(c["id"])
		var bob: float = 0.0 if reduced else sin(t * (7.2 if urgent else 3.6) + float(cid) * 1.3) * (3.6 if urgent else 2.8)
		var tremor := Vector2.ZERO
		if urgent and not reduced:
			tremor = Vector2(sin(t * 36.0 + float(cid) * 4.1) * 1.3, cos(t * 29.0 + float(cid) * 2.7) * 0.9)
		var p: Vector2 = pos + Vector2(0.0, bob - 10.0) + tremor
		# Tokens pop in with a small overshoot the first time they appear
		if not _token_seen.has(cid):
			_token_seen[cid] = _time_sec
		var age: float = 1.0 if reduced else clampf((_time_sec - float(_token_seen[cid])) / 0.32, 0.0, 1.0)
		var pop: float = 1.0 + 0.18 * sin(age * PI) * (1.0 - age) if age < 1.0 else 1.0
		pop *= lerpf(0.4, 1.0, 1.0 - pow(1.0 - age, 3.0))
		var hover_d: float = p.distance_to(mpos)
		var mag: float = clampf(1.0 - hover_d / 56.0, 0.0, 1.0)
		var r: float = 17.5 * pop * (1.0 + 0.08 * mag)

		# Anchor: a fine stem down to the exact spot, with a soft shadow on the ground
		draw_line(p + Vector2(0.0, r), pos + Vector2(0.0, 2.0), Color(outer_col.r, outer_col.g, outer_col.b, 0.62), 1.3, true)
		_dot(pos + Vector2(0.0, 2.0), 2.5, Color(outer_col.r, outer_col.g, outer_col.b, 0.90))
		_dot(p + Vector2(2.0, 4.5), r + 2.5, Color(0, 0, 0, 0.34))

		# Layered glass-capsule hexagonal token: outer glow, bright rim, deep tinted core, upper specular bevel
		var hex_out := PackedVector2Array()
		var hex_in := PackedVector2Array()
		var hex_top := PackedVector2Array()
		for i in range(6):
			var ang: float = PI / 6.0 + float(i) * (TAU / 6.0)
			var dv := Vector2(cos(ang), sin(ang))
			hex_out.append(p + dv * r)
			hex_in.append(p + dv * (r - 3.2))
		# Upper faceted glass specular cap
		hex_top.append(p + Vector2((r - 3.4) * cos(PI / 6.0), 0.0))
		for a_top in [-PI / 6.0, -PI / 2.0, -5.0 * PI / 6.0]:
			hex_top.append(p + Vector2(cos(a_top), sin(a_top)) * (r - 3.4))
		hex_top.append(p - Vector2((r - 3.4) * cos(PI / 6.0), 0.0))

		var pulse_spd: float = 8.5 if urgent else 4.0
		var pulse: float = 0.5 if steady else (0.5 + 0.5 * sin(t * pulse_spd + float(cid)))
		var ring_col: Color = Color(1.0, 0.28, 0.18) if (urgent and kind != "disruptor") else outer_col
		_dot(p, r + 8.5 + pulse * (5.5 if urgent else 3.0), Color(ring_col.r, ring_col.g, ring_col.b, (0.18 if urgent else 0.11) + (0.14 if urgent else 0.08) * pulse))
		if urgent and not steady:
			var wf: float = fposmod(t * 1.8 + float(cid) * 0.27, 1.0)
			draw_arc(p, lerpf(r + 2.0, r + 18.0, wf), 0.0, TAU, 28, Color(ring_col.r, ring_col.g, ring_col.b, (1.0 - wf) * 0.72), 1.6, true)
		if mag > 0.05:
			draw_arc(p, r + 9.0 - mag * 4.0, 0.0, TAU, 32, Color(1.0, 0.96, 0.88, mag * 0.65), 1.4, true)

		draw_colored_polygon(hex_out, outer_col)
		draw_colored_polygon(hex_in, core_col.darkened(0.55))
		# Soft radial core bloom inside capsule + glass specular cap
		_dot(p, r * 0.64, Color(outer_col.r, outer_col.g, outer_col.b, 0.20))
		draw_colored_polygon(hex_top, Color(1.0, 0.98, 0.95, 0.12))
		# Subtle inner watermark emblem (crystalline flask for Cure, biohazard trefoil for DNA/Outbreak)
		if kind == "disruptor":
			_draw_flask_glyph(p + Vector2(0.0, 0.5), r * 0.52, Color(outer_col.lightened(0.35).r, outer_col.lightened(0.35).g, outer_col.lightened(0.35).b, 0.34))
		else:
			for b_i in range(3):
				var ba: float = -PI * 0.5 + float(b_i) * (TAU / 3.0)
				_dot(p + Vector2(cos(ba), sin(ba)) * (r * 0.32), r * 0.20, Color(outer_col.r, outer_col.g, outer_col.b, 0.24))
		# Inner glass hairline bevel
		var hex_bv := PackedVector2Array()
		for i in range(7):
			var ang2: float = PI / 6.0 + float(i % 6) * (TAU / 6.0)
			hex_bv.append(p + Vector2(cos(ang2), sin(ang2)) * (r - 3.6))
		draw_polyline(hex_bv, Color(1.0, 1.0, 1.0, 0.24), 1.0, true)
		# Draining lifetime ring (shifts hot red-amber when urgent!)
		draw_arc(p, r + 4.6, -PI * 0.5, -PI * 0.5 + TAU * life_left, 40, Color(ring_col.r, ring_col.g, ring_col.b, 0.92), 2.4 if urgent else 2.0, true)
		var t_fs: int = int((9.5 if kind == "disruptor" else 14.5) * pop)
		var tx_w: float = f_bold.get_string_size(label_s, HORIZONTAL_ALIGNMENT_LEFT, -1, t_fs).x
		draw_string_outline(f_bold, p + Vector2(-tx_w * 0.5, 4.5), label_s, HORIZONTAL_ALIGNMENT_LEFT, -1, t_fs, 3, Color(0.02, 0.02, 0.03, 0.88))
		draw_string(f_bold, p + Vector2(-tx_w * 0.5, 4.5), label_s, HORIZONTAL_ALIGNMENT_LEFT, -1, t_fs, Color(1.0, 0.96, 0.90) if urgent else outer_col.lightened(0.38))
	if _token_seen.size() > 64:
		var live: Dictionary = {}
		for c2 in sim_state.collectibles:
			live[int(c2["id"])] = true
		for k in _token_seen.keys():
			if not live.has(k):
				_token_seen.erase(k)


var lettering := preload("res://src/map/CountryNames.gd").new()
var _label_order: Array = []
var _label_order_src: Array = []


func _draw_country_labels(placed: Array[Rect2] = []) -> void:
	var f_lbl: Font = ThemeFactory.font_caps()
	var strong := bool(GameState.settings.get("high_contrast",false))
	var lbl_mode: String = str(GameState.settings.get("map_labels", "all"))
	var lbl_scale: float = clampf(float(GameState.settings.get("label_scale", 1.0)), 0.8, 1.5)
	# Within a tier, bigger countries claim their spot first (the data order is arbitrary, so a small
	# neighbour used to push a large country's name off the map)
	if not is_same(_label_order_src, sim_data.regions) or _label_order.size() != sim_data.regions.size():
		_label_order_src = sim_data.regions
		_label_order = sim_data.regions.duplicate()
		_label_order.sort_custom(func(a, b): return float(a["synthetic_pop"]) > float(b["synthetic_pop"]))
	# Draw in priority order: Selected -> Tier 1 -> Tier 2 -> Tier 3, rejecting overlapping boxes!
	for pass_tier in [0, 1, 2, 3]:
		for r_def in _label_order:
			var rid: String = str(r_def["id"])
			var is_sel: bool = (rid == selected_region_id)
			var is_hov: bool = (rid == hovered_region_id)
			var tier: int = int(r_def["label_tier"])
			if pass_tier == 0:
				if not is_sel: continue
			else:
				if is_sel or is_hov or tier != pass_tier: continue
				if observation > 0 and (tier > 1 or zoom < 1.95): continue
				if lbl_mode == "off" or (lbl_mode == "major" and tier > 1): continue
				if tier == 2 and zoom < 1.85: continue
				if tier >= 3 and zoom < 2.85: continue

			var c: Array = r_def["uv_center"]
			var pos: Vector2 = uv_to_screen(Vector2(float(c[0]), float(c[1])))
			if pos.x < 16 or pos.x > size.x - 16 or pos.y < 56 or pos.y > size.y - 114:
				continue

			if observation==3 and chart.names_country(rid):continue
			var label_txt: String = str(r_def["name"]).to_upper()
			var fsize: int = int(round((15.0 if is_sel else (12.0 if tier == 1 else 11.0)) * lbl_scale))
			var nameplate:=lettering.measure(f_lbl,label_txt,fsize)
			var tsize:Vector2=nameplate.size
			var draw_pos:Vector2=pos+Vector2(-tsize.x*.5,nameplate.baseline)
			var bbox:=Rect2(draw_pos-Vector2(4.,tsize.y-1.),tsize+Vector2(8.,5.))
			if bbox.position.y<maxf(48.,view_insets.y+3.) or bbox.end.y>size.y-maxf(105.,view_insets.w+3.):continue
			if bbox.position.x < label_clip_left or bbox.end.x > size.x - label_clip_right:
				continue   # under an overlay (menu column, side panel): a half-hidden name looks broken

			if observation > 0 and _rect_hits(bbox,placed): continue
			# A marker (lab, token, Patient Zero, closure plate) on the name: step the name just below it, or above
			var mk: Rect2 = _marker_hit(bbox)
			if mk.has_area():
				var moved: bool = false
				for below in [true, false]:
					var cb := bbox
					var obstacle := mk
					for attempt in range(4):
						cb.position.y = obstacle.end.y + 3.0 if below else obstacle.position.y - cb.size.y - 3.0
						obstacle = _marker_hit(cb)
						if not obstacle.has_area():
							break
					if obstacle.has_area() or absf(cb.position.y - bbox.position.y) > 78.0 or cb.position.y < maxf(50.,view_insets.y+3.) or cb.end.y > size.y - maxf(108.,view_insets.w+3.) or (not is_sel and _rect_hits(cb, placed)):
						continue
					draw_pos.y += cb.position.y - bbox.position.y
					bbox = cb
					moved = true
					break
				if not moved:
					continue
			elif not is_sel and _rect_hits(bbox, placed):
				continue
			if is_sel and _rect_hits(bbox,label_exclusions):continue
			if bbox.position.y < 50.0 or bbox.end.y > size.y - 108.0:
				continue
			placed.append(bbox)

			if is_sel:
				nameplate.paint(self,f_lbl,draw_pos,Color.WHITE if strong else ThemeFactory.COL_BONE,5,.98 if strong else .89)
				draw_rect(Rect2(draw_pos + Vector2(0.0, 3.0), Vector2(tsize.x, 2.0)), ThemeFactory.COL_CRIMSON, true)
			else:
				var a_lbl: float = 0.94 if tier == 1 else 0.82
				var lcol := Color(0.925, 0.900, 0.855, a_lbl)
				if sim_state != null and sim_state.regions.has(rid) and playback_snapshot.is_empty() and map_mode == 0:
					# Labels carry a hint of state: warmer as a country sickens, dim once it is mostly dead
					var lrs: Dictionary = sim_state.regions[rid]
					var lpop: float = maxf(1.0, float(lrs["pop"]))
					var inf_s: float = clampf(float(lrs["active"]) / lpop * 3.0, 0.0, 1.0)
					var dead_s: float = clampf(float(lrs["collapsed"]) / lpop, 0.0, 1.0)
					lcol = lcol.lerp(Color(1.0, 0.70, 0.62, a_lbl), inf_s * 0.55)
					lcol.a = a_lbl * lerpf(1.0, 0.55, smoothstep(0.6, 0.98, dead_s))
				var fc: float = 0.0
				if _first_case.has(rid) and playback_snapshot.is_empty():
					var ft: float = float(_first_case[rid]) / FIRST_CASE_SECS
					fc = (1.0 - ft) * (1.0 - ft) * (0.75 + 0.25 * sin(float(_first_case[rid]) * 9.0))
					if bool(GameState.settings.get("reduce_flashing", false)):
						fc = (1.0 - ft) * 0.55   # one steady fade, no flicker
					lcol = lcol.lerp(Color(1.0, 0.36, 0.28, 1.0), clampf(fc * 1.2, 0.0, 1.0))
				nameplate.paint(self,f_lbl,draw_pos,Color.WHITE if strong else lcol,4,.96 if strong else .79*lcol.a/a_lbl)
				if fc > 0.02:
					# a red rule draws out under the name, then fades
					var grow: float = clampf(float(_first_case[rid]) / 0.5, 0.0, 1.0)
					draw_rect(Rect2(draw_pos + Vector2(0.0, 3.0), Vector2(tsize.x * grow, 2.0)), Color(ThemeFactory.COL_CRIMSON_HOT, clampf(fc * 1.3, 0.0, 1.0)), true)


## City names (data/geo/cities.json, from Natural Earth): the biggest cities appear around continent zoom and
## smaller ones join as you zoom in, under the country names. Collisions use a coarse occupancy grid over the
## screen instead of testing every placed box, so a full screen of names costs a few hundred cell lookups.
const CITY_CELL: Vector2 = Vector2(16.0, 8.0)
const CITY_MAX: int = 70
var _cities: Array = []             # [name, uv, pop, capital]
var _city_era_1919: bool = false    # which era's names _cities holds
var _city_rid: PackedStringArray = PackedStringArray()
var _city_w: PackedFloat32Array = PackedFloat32Array()   # name widths at _city_w_size
var _city_w_size: int = -1
var _city_grid: PackedByteArray = PackedByteArray()
var _city_grid_w: int = 0
var _city_grid_h: int = 0


func _load_cities() -> void:
	_cities = []
	var f := FileAccess.open("res://data/geo/cities.json", FileAccess.READ)
	if f == null:
		return
	var doc: Variant = JSON.parse_string(f.get_as_text())
	if typeof(doc) != TYPE_DICTIONARY:
		return
	# 1919: period names (Petrograd, Danzig, Bombay) and no cities that were not founded yet
	var rename: Dictionary = {}
	var drop: Dictionary = {}
	if EraStyle.is_1919():
		var ef := FileAccess.open("res://data/geo/era_1919/city_names.json", FileAccess.READ)
		if ef != null:
			var ed: Variant = JSON.parse_string(ef.get_as_text())
			if typeof(ed) == TYPE_DICTIONARY:
				rename = (ed as Dictionary).get("rename", {})
				for n in (ed as Dictionary).get("drop", []):
					drop[str(n)] = true
	_city_era_1919 = EraStyle.is_1919()
	for c in (doc as Dictionary).get("cities", []):
		var nm: String = str(c[0])
		if drop.has(nm):
			continue
		var at_lon: String = "%s@%d" % [nm, roundi(float(c[1]))]
		if rename.has(at_lon):
			nm = str(rename[at_lon])
		elif rename.has(nm):
			nm = str(rename[nm])
		_cities.append([nm, _lonlat_uv(float(c[1]), float(c[2])), float(c[3]), int(c[4]) == 1])
	_city_w_size = -1
	_city_rid.resize(0)


func _city_grid_mark(r: Rect2, check: bool) -> bool:
	var x0: int = maxi(0, int(r.position.x / CITY_CELL.x))
	var y0: int = maxi(0, int(r.position.y / CITY_CELL.y))
	var x1: int = mini(_city_grid_w - 1, int(r.end.x / CITY_CELL.x))
	var y1: int = mini(_city_grid_h - 1, int(r.end.y / CITY_CELL.y))
	if x1 < x0 or y1 < y0:
		return not check
	if check:
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				if _city_grid[y * _city_grid_w + x] != 0:
					return false
		return true
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			_city_grid[y * _city_grid_w + x] = 1
	return true


func _draw_city_labels(placed: Array[Rect2]) -> void:
	if not bool(GameState.settings.get("city_names", true)) or str(GameState.settings.get("map_labels", "all")) != "all":
		return
	if zoom < 2.45 or origin_selection_mode:
		return
	if _cities.is_empty() or _city_era_1919 != EraStyle.is_1919():
		_load_cities()
		if _cities.is_empty():
			return
	var gw: int = int(ceil(size.x / CITY_CELL.x)) + 1
	var gh: int = int(ceil(size.y / CITY_CELL.y)) + 1
	if gw != _city_grid_w or gh != _city_grid_h:
		_city_grid_w = gw
		_city_grid_h = gh
		_city_grid.resize(gw * gh)
		_city_grid.fill(0)
	# Country names and markers first: cities only take the space left over
	for q in placed:
		_city_grid_mark(q.grow(2.0), false)
	for m in _marker_rects:
		_city_grid_mark(m, false)
	if _city_rid.size() != _cities.size():
		_city_rid.resize(_cities.size())
		for i in range(_cities.size()):
			_city_rid[i] = pick_region_at_uv(_cities[i][1])
	var lbl_scale: float = clampf(float(GameState.settings.get("label_scale", 1.0)), 0.8, 1.5)
	var fsize: int = int(round(11.0 * lbl_scale))
	var f_city: Font = ThemeFactory.font_body()
	if _city_w_size != fsize or _city_w.size() != _cities.size():
		_city_w_size = fsize
		_city_w.resize(_cities.size())
		for i in range(_cities.size()):
			_city_w[i] = f_city.get_string_size(str(_cities[i][0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize).x
	# Population needed to be named: ~6 million at continent zoom down to 150,000 at full zoom
	var zt: float = clampf((zoom - 2.45) / (MAX_ZOOM - 0.6 - 2.45), 0.0, 1.0)
	var min_pop: float = pow(10.0, lerpf(6.8, 5.17, zt))
	var fade_in: float = clampf((zoom - 2.45) / 0.35, 0.0, 1.0)
	var live: bool = sim_state != null and playback_snapshot.is_empty() and map_mode == 0
	var asc: float = f_city.get_ascent(fsize)
	var n: int = 0
	for i in range(_cities.size()):
		var c: Array = _cities[i]
		var pop: float = float(c[2])
		var is_cap: bool = bool(c[3])
		if pop < min_pop and not (is_cap and pop >= min_pop * 0.35):
			if pop < min_pop * 0.35:
				break   # sorted biggest first: nothing further down qualifies
			continue
		var pos: Vector2 = uv_to_screen(c[1])
		if pos.x < label_clip_left+6. or pos.x > size.x-label_clip_right-6. or pos.y < maxf(60.,view_insets.y+asc) or pos.y > size.y-maxf(112.,view_insets.w+asc):
			continue
		var tw: float = _city_w[i]
		# Name to the right of its dot, or to the left when that side is taken
		var box := Rect2(pos + Vector2(5.0, -asc * 0.5 - 1.0), Vector2(tw + 3.0, asc + 3.0))
		if box.end.x>size.x-label_clip_right-3. or not _city_grid_mark(box, true):
			box.position.x = pos.x - 5.0 - box.size.x
			if box.position.x<label_clip_left+3. or not _city_grid_mark(box, true):
				continue
		var dot_r := Rect2(pos - Vector2(3.0, 3.0), Vector2(6.0, 6.0))
		_city_grid_mark(box.merge(dot_r).grow(3.0), false)
		var a: float = fade_in * (0.80 if is_cap else 0.66) * lerpf(0.82, 1.0, clampf(log(pop / min_pop) / 2.3, 0.0, 1.0))
		var col := Color(0.90, 0.88, 0.84, a)
		if live and _city_rid[i] != "" and sim_state.regions.has(_city_rid[i]):
			var rs: Dictionary = sim_state.regions[_city_rid[i]]
			var rp: float = maxf(1.0, float(rs["pop"]))
			col = col.lerp(Color(1.0, 0.66, 0.58, a), clampf(float(rs["active"]) / rp * 3.0, 0.0, 1.0) * 0.6)
			col.a = a * lerpf(1.0, 0.5, smoothstep(0.6, 0.98, float(rs["collapsed"]) / rp))
		# A dot for a city, a small ringed square for a capital
		if is_cap:
			draw_rect(Rect2(pos - Vector2(2.6, 2.6), Vector2(5.2, 5.2)), Color(0.02, 0.02, 0.03, col.a * 0.8), true)
			draw_rect(Rect2(pos - Vector2(1.8, 1.8), Vector2(3.6, 3.6)), col, false, 1.0)
		else:
			_dot(pos, 2.4, Color(0.02, 0.02, 0.03, col.a * 0.7))
			_dot(pos, 1.5, col)
		var tp := Vector2(box.position.x + 1.5, pos.y + asc * 0.5 - 1.0)
		draw_string_outline(f_city, tp, str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, 5, Color(0.02, 0.02, 0.03, minf(1.0, col.a * 1.25)))
		draw_string(f_city, tp, str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, col)
		n += 1
		if n >= CITY_MAX:
			break


func _marker_hit(r: Rect2) -> Rect2:
	for m in _marker_rects:
		if m.intersects(r):
			return m
	return Rect2()


func _rect_hits(r: Rect2, rects: Array[Rect2]) -> bool:
	for q in rects:
		if q.intersects(r):
			return true
	return false


## The hover card's numbers tick once per game day with the HUD (GameSession calls this at day change).
var _day_snap: Dictionary = {}

func take_day_snapshot() -> void:
	_day_snap.clear()
	if sim_state == null:
		return
	for rid in sim_state.regions.keys():
		var rs: Dictionary = sim_state.regions[rid]
		_day_snap[rid] = [float(rs["active"]), float(rs["collapsed"]), float(rs["recovered"]), float(rs["unexposed"])]
	_record_history()


## Appends today's infected count per country to the hover card's history (once per game day; this is also
## called when the selection changes). A new or reloaded campaign starts from the sim's own coarser snapshots.
func _record_history() -> void:
	var day: int = sim_state.get_day()
	# New campaign, a load, a scrub back, or days skipped in bulk (a fast-forward): rebuild from the snapshots
	# rather than drawing a made-up straight line across the gap
	if sim_state != _hist_state or day < _hist_day or day - _hist_day > 3:
		_hist.clear()
		_hist_state = sim_state
		_hist_day = _seed_history()
	if day <= _hist_day:
		return
	var gap: int = mini(day - _hist_day, HIST_DAYS) if _hist_day >= 0 else 1
	_hist_day = day
	for rid in sim_state.regions.keys():
		var v: float = float(sim_state.regions[rid]["active"])
		var h: PackedFloat32Array = _hist.get(rid, PackedFloat32Array())
		var last: float = h[h.size() - 1] if not h.is_empty() else v
		for k in range(1, gap):   # days skipped in one frame (very low frame rate at 10x): fill them in
			h.append(lerpf(last, v, float(k) / float(gap)))
		h.append(v)
		if h.size() > HIST_DAYS:
			h = h.slice(h.size() - HIST_DAYS)
		_hist[rid] = h


## Backfills the last HIST_DAYS days from the simulation's snapshots (every few days, active share of each
## country), so a resumed game shows its curve straight away. Returns the last day filled (-1 if none).
func _seed_history() -> int:
	var snaps: Array = sim_state.snapshots
	var day: int = sim_state.get_day()
	var prev: Dictionary = {}
	var last_day: int = -1
	for s in snaps:
		var sd: int = int(s.get("day", 0))
		if sd >= day or sd < day - HIST_DAYS:
			continue
		var rows: Array = s.get("regions", [])
		if rows.size() != sim_data.regions.size():
			continue
		var prev_day: int = int(prev.get("day", sd - 1))
		var prev_rows: Array = prev.get("regions", rows)
		for idx in range(rows.size()):
			var rid: String = str(sim_data.region_by_index[idx]["id"])
			var pop: float = float(sim_state.regions[rid]["pop"]) if sim_state.regions.has(rid) else 0.0
			var v1: float = float(rows[idx][0]) * pop
			var v0: float = float(prev_rows[idx][0]) * pop
			var h: PackedFloat32Array = _hist.get(rid, PackedFloat32Array())
			var n: int = maxi(1, sd - prev_day)
			for k in range(1, n + 1):
				h.append(lerpf(v0, v1, float(k) / float(n)))
			_hist[rid] = h
		prev = s
		last_day = sd
	for rid in _hist.keys():
		var h2: PackedFloat32Array = _hist[rid]
		if h2.size() > HIST_DAYS - 1:
			_hist[rid] = h2.slice(h2.size() - (HIST_DAYS - 1))
	return last_day


func _draw_hover_tooltip() -> void:
	var r_def: Dictionary = sim_data.region_by_id.get(hovered_region_id, {})
	var rs: Dictionary = sim_state.regions.get(hovered_region_id, {})
	if r_def.is_empty() or rs.is_empty():
		return
	var pop: float = maxf(1.0, float(rs["pop"]))
	var snap: Array = _day_snap.get(hovered_region_id, [float(rs["active"]), float(rs["collapsed"]), float(rs["recovered"]), float(rs["unexposed"])])
	var inf: float = float(snap[0])
	var dead: float = float(snap[1])
	var rec: float = float(snap[2])
	var healthy: float = float(snap[3])

	var title: String = str(r_def["name"]).to_upper()
	var eco_i: float = float(rs.get("eco_idx", 1.0))
	var cured_mode: bool = rec > 100.0 and sim_state.research_deployed

	# Why isn't it (fully) infected? Plain-language blockers from the simulation
	var reasons: Array = []
	if inf < pop * 0.5:
		reasons = SimEngine.explain_blockers(sim_data, sim_state, hovered_region_id)
		if reasons.size() > 3:
			reasons = reasons.slice(0, 3)
	# Infection curve over the last weeks, shown once there have been cases in that window
	var hist: PackedFloat32Array = _hist.get(hovered_region_id, PackedFloat32Array())
	var h_max: float = 0.0
	for hv in hist:
		h_max = maxf(h_max, hv)
	var spark_h: float = 38.0 if (hist.size() >= 3 and h_max >= 0.5) else 0.0
	var w: float = 260.0
	var routes_h: float = 20.0
	var h: float = 112.0 + routes_h + spark_h + (12.0 + 17.0 * float(reasons.size()) if not reasons.is_empty() else 0.0)
	var right_lim: float = size.x - w - 12.0 - tooltip_avoid_right
	var bx: float = _mouse_pos.x + 20.0
	if bx > right_lim:
		bx = _mouse_pos.x - w - 20.0
	bx = clampf(bx, 12.0, maxf(12.0, right_lim))
	var by: float = clampf(_mouse_pos.y - h - 14.0, 68.0, size.y - h - 105.0)
	# keep clear of the tutorial coach (pinned top-left): drop below it rather than hiding under it
	if tooltip_avoid_rect.has_area() and Rect2(bx, by, w, h).intersects(tooltip_avoid_rect.grow(6.0)):
		by = minf(tooltip_avoid_rect.end.y + 10.0, size.y - h - 105.0)
	# settles into place over a few frames when you point at a new country
	if not bool(GameState.settings.get("reduced_motion", false)):
		var e: float = clampf((_time_sec - _hover_since) / 0.14, 0.0, 1.0)
		by += (1.0 - e * e * (3.0 - 2.0 * e)) * 7.0

	# Card: soft shadow, ink fill, hairline, cut corner, state accent on the left
	var cut: float = 10.0
	for k in range(3):
		var g: float = 3.0 + float(k) * 4.0
		draw_rect(Rect2(bx - g * 0.5, by + 4.0 + g * 0.3, w + g, h + g * 0.4), Color(0, 0, 0, 0.12), true)
	var accent: Color = ThemeFactory.COL_CRIMSON if inf >= 0.5 else (ThemeFactory.COL_CYAN if cured_mode else Color(0.60, 0.58, 0.54))
	if ThemeFactory.skin == "modern":
		# Crisp machined tactical hover readout card with 2px bevel and left state bar
		var csb := StyleBoxFlat.new()
		csb.bg_color = Color(ThemeFactory.COL_PANEL_SOLID, 0.97)
		csb.set_corner_radius_all(2)
		csb.corner_detail = 3
		csb.set_border_width_all(1)
		csb.border_color = Color(0.76, 0.84, 0.94, 0.22)
		csb.anti_aliasing = true
		draw_style_box(csb, Rect2(bx, by, w, h))
		draw_rect(Rect2(bx, by, 3.0, h), accent, true)
	else:
		var card := PackedVector2Array([Vector2(bx, by), Vector2(bx + w, by), Vector2(bx + w, by + h - cut), Vector2(bx + w - cut, by + h), Vector2(bx, by + h)])
		draw_colored_polygon(card, Color(ThemeFactory.COL_PANEL_SOLID, 1.0))
		var outline := card.duplicate()
		outline.append(card[0])
		draw_polyline(outline, Color(ThemeFactory.COL_BORDER_BRIGHT, 0.5), 1.0, true)
		draw_rect(Rect2(bx, by, 3.0, h), accent, true)

	var fcap: Font = ThemeFactory.font_caps()
	var fbig: Font = ThemeFactory.font_display_bold()
	var fb: Font = ThemeFactory.font_body()
	var x: float = bx + 14.0
	var tw: float = w - 24.0
	draw_string(fcap, Vector2(x, by + 21.0), title, HORIZONTAL_ALIGNMENT_LEFT, tw, 14, ThemeFactory.COL_BONE)
	# Headline figure: infected, with its share alongside
	var inf_s: String = FormatUtil.format_exact_short(inf) if inf >= 0.5 else "No cases"
	var inf_col: Color = ThemeFactory.COL_CRIMSON_HOT if inf >= 0.5 else ThemeFactory.COL_TEXT_MUTED
	draw_string(fbig, Vector2(x, by + 50.0), inf_s, HORIZONTAL_ALIGNMENT_LEFT, tw, 24, inf_col)
	if inf >= 0.5:
		var iw: float = fbig.get_string_size(inf_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		draw_string(fb, Vector2(x + iw + 8.0, by + 49.0), "infected  ·  %s" % FormatUtil.format_pct(inf / pop), HORIZONTAL_ALIGNMENT_LEFT, tw - iw - 8.0, 12, ThemeFactory.COL_TEXT_MUTED)
	# Population bar: infected, dead, cured/recovered, healthy
	var bar := Rect2(x, by + 60.0, tw, 4.0)
	draw_rect(bar, Color(0.925, 0.900, 0.855, 0.10), true)
	var bxp: float = bar.position.x
	for seg in [[inf / pop, ThemeFactory.COL_CRIMSON_HOT], [dead / pop, Color(0.62, 0.65, 0.70)], [(rec / pop) if cured_mode else 0.0, ThemeFactory.COL_CYAN]]:
		var sw: float = clampf(float(seg[0]), 0.0, 1.0) * tw
		if sw > 0.4:
			draw_rect(Rect2(bxp, bar.position.y, maxf(sw, 1.5), bar.size.y), seg[1], true)
			bxp += sw
	var line2: String = "%s dead  ·  %s %s" % [FormatUtil.format_pop(dead), FormatUtil.format_pop(rec if cured_mode else healthy), "cured" if cured_mode else "healthy"]
	draw_string(fb, Vector2(x, by + 82.0), line2, HORIZONTAL_ALIGNMENT_LEFT, tw, 12, Color(0.80, 0.78, 0.74))
	var line_e: String = "Economy %s" % FormatUtil.format_money(float(r_def.get("gdp_usd", 0.0)) * eco_i)
	if eco_i < 0.995:
		line_e += "  %s" % FormatUtil.format_change(eco_i)
	draw_string(fb, Vector2(x, by + 100.0), line_e, HORIZONTAL_ALIGNMENT_LEFT, tw, 12, ThemeFactory.COL_AMBER if eco_i < 0.995 else ThemeFactory.COL_TEXT_MUTED)
	_draw_hover_routes(r_def, rs, Vector2(x, by + 120.0), tw)
	if spark_h > 0.0:
		_draw_hover_spark(hist, h_max, Rect2(x, by + 113.0 + routes_h, tw, 24.0))
	if not reasons.is_empty():
		var ly: float = by + 112.0 + routes_h + spark_h
		draw_line(Vector2(x, ly), Vector2(bx + w - 14.0, ly), Color(0.925, 0.900, 0.855, 0.10), 1.0)
		for i in range(reasons.size()):
			var ry: float = ly + 18.0 + 17.0 * float(i)
			draw_rect(Rect2(x + 1.0, ry - 7.0, 4.0, 4.0), ThemeFactory.COL_AMBER, true)
			draw_string(fb, Vector2(x + 11.0, ry), str(reasons[i]), HORIZONTAL_ALIGNMENT_LEFT, tw - 12.0, 12, Color(0.86, 0.84, 0.80))


## The hover card's gates: air, sea and land, each open (bone), shut (amber, struck through) or absent (dim dash).
func _draw_hover_routes(r_def: Dictionary, rs: Dictionary, at: Vector2, tw: float) -> void:
	var fcap: Font = ThemeFactory.font_caps()
	var flights: bool = bool(sim_data.era.get("flights", true))
	var gates: Array = [
		["AIR", bool(r_def.get("has_air_hub", false)) and flights, bool(rs.get("air_open", true))],
		["SEA", bool(r_def.get("has_sea_hub", false)), bool(rs.get("sea_open", true))],
		["LAND", not (r_def.get("land_links", []) as Array).is_empty(), bool(rs.get("land_open", true))],
	]
	var x: float = at.x
	var slot: float = tw / 3.0
	for g in gates:
		var has: bool = bool(g[1])
		var open: bool = bool(g[2])
		var col: Color = Color(0.925, 0.900, 0.855, 0.26)
		var word: String = "NONE"
		if has:
			col = Color(0.88, 0.86, 0.82, 0.92) if open else ThemeFactory.COL_AMBER
			word = "OPEN" if open else "SHUT"
		# a small status pip, the gate's name, then its state
		if has and open:
			_dot(Vector2(x + 3.0, at.y - 4.0), 3.0, col)
		elif has:
			draw_rect(Rect2(x, at.y - 7.0, 6.0, 6.0), col, false, 1.4)
			draw_line(Vector2(x - 0.5, at.y - 0.5), Vector2(x + 6.5, at.y - 7.5), col, 1.4, true)
		else:
			draw_rect(Rect2(x, at.y - 4.5, 6.0, 1.5), col, true)
		var nm: String = str(g[0])
		draw_string(fcap, Vector2(x + 11.0, at.y), nm, HORIZONTAL_ALIGNMENT_LEFT, slot - 12.0, 10, Color(0.70, 0.68, 0.64, 0.9 if has else 0.4))
		var nw: float = fcap.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
		draw_string(fcap, Vector2(x + 15.0 + nw, at.y), word, HORIZONTAL_ALIGNMENT_LEFT, maxf(8.0, slot - 18.0 - nw), 10, col)
		x += slot


## The hover card's infection curve: daily infected over the last HIST_DAYS days (newest at the right edge),
## with a rising / falling / steady verdict from the change over the past week. Drawn with one triangle array
## for the fill and one polyline, so it costs next to nothing per frame.
func _draw_hover_spark(hist: PackedFloat32Array, h_max: float, box: Rect2) -> void:
	var n: int = hist.size()
	var cur: float = hist[n - 1]
	var prev: float = hist[maxi(0, n - 8)]
	var trend: int = 0
	if cur - prev >= 1.0 and cur > prev * 1.04:
		trend = 1
	elif prev - cur >= 1.0 and cur < prev * 0.96:
		trend = -1
	var red: Color = ThemeFactory.COL_CRIMSON_HOT
	var t_col: Color = red if trend > 0 else (ThemeFactory.COL_BONE if trend < 0 else ThemeFactory.COL_TEXT_MUTED)
	var plot := Rect2(box.position, Vector2(box.size.x - 86.0, box.size.y))
	var base_y: float = plot.end.y
	draw_line(Vector2(plot.position.x, base_y + 0.5), Vector2(plot.end.x, base_y + 0.5), Color(0.925, 0.900, 0.855, 0.12), 1.0)
	var step: float = plot.size.x / float(HIST_DAYS - 1)
	var x0: float = plot.end.x - step * float(n - 1)
	var line := PackedVector2Array()
	var tri_pts := PackedVector2Array()
	var tri_cols := PackedColorArray()
	var idx := PackedInt32Array()
	for i in range(n):
		var p := Vector2(x0 + step * float(i), base_y - clampf(hist[i] / h_max, 0.0, 1.0) * (plot.size.y - 2.0))
		line.append(p)
		tri_pts.append(p)
		tri_pts.append(Vector2(p.x, base_y))
		tri_cols.append(Color(red.r, red.g, red.b, 0.28))
		tri_cols.append(Color(red.r, red.g, red.b, 0.02))
		if i > 0:
			var a0: int = (i - 1) * 2
			idx.append_array(PackedInt32Array([a0, a0 + 1, a0 + 2, a0 + 2, a0 + 1, a0 + 3]))
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, tri_pts, tri_cols)
	draw_polyline(line, Color(red.r, red.g, red.b, 0.95), 1.4, true)
	_dot(line[n - 1], 2.4, red)
	# Trend: a drawn arrow (fonts differ by era skin) and the change over the last seven days
	var tx: float = plot.end.x + 12.0
	var ty: float = box.position.y + 6.0
	if trend > 0:
		draw_colored_polygon(PackedVector2Array([Vector2(tx, ty + 4.0), Vector2(tx + 8.0, ty + 4.0), Vector2(tx + 4.0, ty - 3.0)]), t_col)
	elif trend < 0:
		draw_colored_polygon(PackedVector2Array([Vector2(tx, ty - 3.0), Vector2(tx + 8.0, ty - 3.0), Vector2(tx + 4.0, ty + 4.0)]), t_col)
	else:
		draw_rect(Rect2(tx, ty - 0.5, 8.0, 2.0), t_col, true)
	var word: String = "RISING" if trend > 0 else ("FALLING" if trend < 0 else "STEADY")
	draw_string(ThemeFactory.font_caps(), Vector2(tx + 13.0, ty + 4.5), word, HORIZONTAL_ALIGNMENT_LEFT, 56.0, 10, t_col)
	var fb: Font = ThemeFactory.font_body()
	var room: float = box.end.x - tx
	var sub: String = "last %d days" % n
	if prev < 1.0 and cur >= 1.0:
		sub = "new this week"
	elif prev >= 1.0:
		sub = FormatUtil.format_change(cur / prev) + " in a week"
		if fb.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x > room:
			sub = FormatUtil.format_change(cur / prev) + " / week"   # wide serif figures (1919)
	draw_string(fb, Vector2(tx, ty + 19.0), sub, HORIZONTAL_ALIGNMENT_LEFT, room, 10, ThemeFactory.COL_TEXT_MUTED)
