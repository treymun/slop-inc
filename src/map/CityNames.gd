extends RefCounted

## City names (data/geo/cities.json, from Natural Earth): the biggest cities appear around continent zoom and
## smaller ones join as you zoom in, under the country names. Collisions use a coarse occupancy grid over the
## screen instead of testing every placed box, so a full screen of names costs a few hundred cell lookups.
const CITY_CELL: Vector2 = Vector2(16.0, 8.0)
const CITY_MAX: int = 70
var _cities: Array = []             # [name, uv, pop, capital, axis]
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
		var uv := WorldMapView._lonlat_uv(float(c[1]), float(c[2]))
		_cities.append([nm, uv, float(c[3]), int(c[4]) == 1, GlobeView.uv_to_local(uv)])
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


func begin() -> void:
	_city_grid.fill(0)


func paint(board: WorldMapView, target: Control, zoom: float, placed: Array[Rect2], markers: Array = []) -> void:
	var size := target.size
	var view_insets := board.view_insets
	var label_clip_left := board.label_clip_left
	var label_clip_right := board.label_clip_right
	var sim_state := board.sim_state
	var globe := target as GlobeView
	if not bool(GameState.settings.get("city_names", true)) or str(GameState.settings.get("map_labels", "all")) != "all":
		return
	if zoom < 2.45 or board.origin_selection_mode:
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
	for m in markers:
		_city_grid_mark(m, false)
	if _city_rid.size() != _cities.size():
		_city_rid.resize(_cities.size())
		for i in range(_cities.size()):
			_city_rid[i] = board.pick_region_at_uv(_cities[i][1])
	var lbl_scale: float = clampf(float(GameState.settings.get("label_scale", 1.0)), 0.8, 1.5)
	var fsize: int = int(round(12.0 * lbl_scale))
	var f_city: Font = ThemeFactory.font_body()
	if _city_w_size != fsize or _city_w.size() != _cities.size():
		_city_w_size = fsize
		_city_w.resize(_cities.size())
		_city_w.fill(0.)
	# Population needed to be named: ~6 million at continent zoom down to 150,000 at full zoom
	var zt: float = clampf((zoom - 2.45) / (WorldMapView.MAX_ZOOM - 0.6 - 2.45), 0.0, 1.0)
	var min_pop: float = pow(10.0, lerpf(6.8, 5.17, zt))
	var fade_in: float = clampf((zoom - 2.45) / 0.35, 0.0, 1.0)
	var live: bool = sim_state != null and board.playback_snapshot.is_empty() and board.map_mode == 0
	var asc: float = f_city.get_ascent(fsize)
	var n: int = 0
	var chart := board._get_map_draw_rect()
	var orientation := globe._basis() if globe else Basis.IDENTITY
	var limb := 1. / globe._dist + .061 if globe else .0
	var strong := bool(GameState.settings.get("high_contrast",false))
	for i in range(_cities.size()):
		var c: Array = _cities[i]
		var pop: float = float(c[2])
		var is_cap: bool = bool(c[3])
		if pop < min_pop and not (is_cap and pop >= min_pop * 0.35):
			if pop < min_pop * 0.35:
				break   # sorted biggest first: nothing further down qualifies
			continue
		var pos: Vector2
		if globe:
			var wp: Vector3 = orientation * c[4]
			if wp.z < limb: continue
			pos = globe._cam.unproject_position(wp) + globe._off
		else:
			var point: Vector2 = c[1]
			pos = chart.position + chart.size * point
		if pos.x < label_clip_left+6. or pos.x > size.x-label_clip_right-6. or pos.y < maxf(60.,view_insets.y+asc) or pos.y > size.y-maxf(112.,view_insets.w+asc):
			continue
		if _city_w[i] <= 0.:
			_city_w[i] = f_city.get_string_size(str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize).x
		var tw: float = _city_w[i]
		# Name to the right of its dot, or to the left when that side is taken
		var box := Rect2(pos + Vector2(5.0, -asc * 0.5 - 1.0), Vector2(tw + 3.0, asc + 3.0))
		if box.end.x>size.x-label_clip_right-3. or not _city_grid_mark(box, true):
			box.position.x = pos.x - 5.0 - box.size.x
			if box.position.x<label_clip_left+3. or not _city_grid_mark(box, true):
				continue
		var dot_r := Rect2(pos - Vector2(3.0, 3.0), Vector2(6.0, 6.0))
		if not _city_grid_mark(dot_r,true): continue
		_city_grid_mark(box.merge(dot_r).grow(3.0), false)
		var a: float = fade_in * (0.91 if is_cap else 0.80) * lerpf(0.87, 1.0, clampf(log(pop / min_pop) / 2.3, 0.0, 1.0))
		if strong: a = fade_in
		var col := Color(1., 1., 1., a) if strong else Color(0.93, 0.91, 0.88, a)
		if live and _city_rid[i] != "" and sim_state.regions.has(_city_rid[i]):
			var rs: Dictionary = sim_state.regions[_city_rid[i]]
			var rp: float = maxf(1.0, float(rs["pop"]))
			col = col.lerp(Color(1.0, 0.66, 0.58, a), clampf(float(rs["active"]) / rp * 3.0, 0.0, 1.0) * 0.6)
			col.a = a * lerpf(1.0, 0.5, smoothstep(0.6, 0.98, float(rs["collapsed"]) / rp))
		# A dot for a city, a small ringed square for a capital
		if is_cap:
			target.draw_rect(Rect2(pos - Vector2(2.6, 2.6), Vector2(5.2, 5.2)), Color(0.02, 0.02, 0.03, col.a * 0.8), true)
			target.draw_rect(Rect2(pos - Vector2(1.8, 1.8), Vector2(3.6, 3.6)), col, false, 1.0)
		else:
			target.draw_circle(pos, 2.4, Color(0.02, 0.02, 0.03, col.a * 0.7))
			target.draw_circle(pos, 1.5, col)
		var tp := Vector2(box.position.x + 1.5, pos.y + asc * 0.5 - 1.0)
		target.draw_string_outline(f_city, tp, str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, 6, Color(0.02, 0.02, 0.03, minf(1.0, col.a * 1.59)))
		target.draw_string(f_city, tp, str(c[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, col)
		n += 1
		if n >= CITY_MAX:
			break
