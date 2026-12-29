extends RefCounted

## A single observer for both projections. All hit boxes are transient
## display data, kept separate from the region ID texture.
const Civic := preload("res://src/sim/CivicOffice.gd")
const Conditions := preload("res://src/map/WorldConditions.gd")
const INK := Color(.017,.043,.067,.93)
const WHITE := Color(.901,.94,.953)
const WATER := Color(.322,.871,.966)
const WHEAT := Color(.985,.739,.342)
const WIRE := Color(.333,.91,.737)
const ORANGE := Color(1.,.482,.281)
const PAPER := Color(.919,.818,.589)

# Schematic service courses. Unlike general shipping, a dispatch must
# go to its own berth, which may not be the country's primary port.
# In particular the Iceland passage rounds Cape Farewell, not Greenland.
const COURSES := {
	"packet":[[-50.,60.],[-45.,58.73],[-31.,61.1],[-24.,64.2]],
	"tow":[[-23.9,63.75],[-20.,62.57],[-14.,62.34],[-6.,61.39],[2.,60.17]],
	"return":[[-2.,59.33],[-9.,59.79],[-22.,59.5],[-43.5,58.1],[-50.,60.5]],
	"rail":[[13.66,51.02],[14.,50.64]],
	"yard":[[16.11,48.78],[15.42,49.42]],
	"van":[[11.61,51.03],[12.27,49.],[13.39,48.56]],
	"field_ferryman":[[-56.76,-34.98],[-57.8,-34.84]],
	"field_pass":[[-69.11,-16.42],[-70.55,-16.31]],
	"field_lantern":[[34.62,-26.62],[39.81,-26.8],[46.51,-26.81],[50.23,-24.91],[50.74,-21.5]],
	"field_press":[[33.58,17.59],[31.44,19.11],[30.64,21.61],[32.85,24.19],[31.38,27.]],
	"field_school":[[87.33,24.14],[86.42,25.87],[85.38,26.97]],
	"field_pier":[[79.25,5.63],[81.09,4.84],[88.81,4.38],[96.32,6.37],[100.,4.17],[101.73,2.28],[103.47,1.09],[104.54,1.27],[104.69,3.8],[103.26,7.67],[101.23,10.64],[100.52,13.03]],
	"field_booth":[[139.72,34.84],[139.84,33.79],[132.34,26.31],[126.24,21.63],[121.,19.81],[119.32,18.02],[119.23,14.43],[120.48,14.26]],
	"field_shop":[[99.77,4.61],[101.36,2.67],[103.72,1.11],[104.66,1.42],[106.11,.58],[108.97,-2.31],[109.47,-5.61],[112.4,-6.24],[112.64,-6.82]],
	"field_slip":[[148.7,-43.56],[157.,-45.6],[165.,-48.43],[168.65,-48.31],[173.52,-46.78],[174.1,-43.42]],
	"field_depot":[[4.34,51.59],[4.71,51.77]],
	"field_atlantic":[[-10.31,40.6],[-17.29,35.11],[-22.,28.9],[-26.02,20.14],[-29.1,10.2],[-32.,-.54]],
}

var _state: SimState
var _layer := -1
var _revision := -1
var _tick := -1
var _toggles := -1
var _links: Array = []
var _rows: Dictionary = {}
var _sorted: Array = []
var _hits: Array = []
var _clearance: Array[Rect2] = []
var _placements: Dictionary = {}
var _details: Dictionary = {}
var _lettering := ""
var _view_id := 0
var _points := {}
var _ink := INK
var _paper := WHITE
var _report := WIRE
var _broken := ORANGE
var _quiet := false
var _epoch := false
var _type_size := 12
var _scale := 1.
var _drawn := 0
var _safe: Rect2
var _limit := 0


func hit(pos: Vector2, layer: int) -> String:
	if layer != _layer or layer == 0:
		return ""
	for item in _hits:
		if (item[0] as Rect2).has_point(pos):
			return item[1]
	return ""


func clear_hits() -> void:
	_hits.clear()
	_clearance.clear()
	_drawn = 0


func begin(view) -> void:
	clear_hits()
	var st: SimState = view.sim_state
	if st == null or view.origin_selection_mode or not view.playback_snapshot.is_empty():
		_layer = -1
		return
	_quiet = bool(GameState.settings.get("reduced_motion",false)) or bool(GameState.settings.get("reduce_flashing",false))
	var sky_on := bool(GameState.settings.get("weather",true))
	var toggles := int(sky_on)*2 + int(bool(GameState.settings.get("daynight",true)))
	var layer := int(view.observation)
	var seq := int(st.record.get("events",[]).size())
	if st == _state and _tick == st.tick and layer == _layer and seq == _revision and _toggles == toggles:
		return
	if _state != st or _layer != layer:
		_placements.clear()
	if _state != st:
		_points.clear()
	_details.clear()
	_state = st
	_tick = st.tick
	_layer = layer
	_toggles = toggles
	_revision = seq
	_epoch = view.sim_data.era_id == "e1919"
	_rows.clear()
	_sorted.clear()
	_links.clear()
	var office := Civic.enabled(st)
	var nodes: Dictionary = st.civic.get("sites",{}) if office else st.flavor.get("airwaves",{}).get("desks",{})
	if not office and _layer!=2:nodes={}
	if _layer in [0,1]:
		# The normal view only tracks real assigned vehicles. The weather
		# view has its own geography and no synthetic journeys.
		var busy := false
		if _layer == 0:
			if not office:return
			for line in st.civic.get("lines",{}).values():
				if str(line.get("trip","")) == "in_transit":
					busy = true
					break
			if not busy: return
	if _layer != 1 and office:
		_links = Civic.routes(st,st.tick)
	for region in view.sim_data.regions:
		var rid: String = region.id
		var local: bool = nodes.has(rid)
		if _layer == 0 and not local: continue
		var data: Dictionary
		if _layer in [2,0] or local:
			data = Conditions.sample(view.sim_data,st,rid)
			if data.is_empty(): continue
		else:
			var name := str(SimFlavor.place(view.sim_data,rid)[0])
			var pos := Conditions.Anchors.at(name,region.uv_center)
			data = {"city":name,"uv":pos, "region":rid,"station":{}}
			if _layer == 1:
				data.merge(Conditions.sky(pos,float(_tick)/6.,str(region.climate)))
		data["priority"] = int(region.label_tier)*2+int(not local)
		if _layer==2 and local and not office:
			data.priority=-10 if rid==st.starting_region_id else -int(data.station.get("reception",0))-1
		data["local"] = local
		_rows[rid] = data
		_sorted.append(rid)
	if _layer != 0:
		_sorted.sort_custom(func(a,b):
			return int(_rows[a].priority) < int(_rows[b].priority))


func _style(view) -> void:
	_ink = Color(.094,.068,.046,.941) if _epoch else INK
	_paper = Color(.995,.939,.802) if _epoch else WHITE
	_report = PAPER if _epoch else WIRE
	_broken = ORANGE
	if bool(GameState.settings.get("high_contrast",false)) or str(GameState.settings.get("cb_mode","off")) != "off":
		_report = Color(.471,.886,1.)
		_broken = Color(1.,.816,.28)
	_scale = clampf(float(GameState.settings.get("label_scale",1.)),.8,1.5)
	_type_size = maxi(11,roundi(12.*_scale))
	var inset: Vector4 = view.view_insets
	var top := maxf(16.,inset.y+4.)
	_safe = Rect2(Vector2(maxf(8.,inset.x+6.),top),Vector2(view.size.x-inset.z-inset.x-18.,view.size.y-top-maxf(11.,inset.w+4.)))
	_limit = clampi(int(_safe.get_area()/(60200.*_scale*_scale)),6,29)


func _chart(route: Dictionary, view) -> Dictionary:
	var id: String = route.id
	if _points.has(id): return _points[id]
	var line := PackedVector2Array([_rows[route.from_id].uv])
	for mark in COURSES.get(id,[]):
		line.append(Vector2(.5+float(mark[0])/360., (82.5-float(mark[1]))/139.))
	line.append(_rows[route.to_id].uv)
	var distances := PackedFloat32Array([.0])
	var total := .0
	for i in range(1,line.size()):
		total += line[i].distance_to(line[i-1])
		distances.append(total)
	var data := {"pts":line,"cum":distances,"total":maxf(.00001,total)}
	var points := PackedVector2Array()
	var count := clampi(ceili(323.*total),12,87)
	for i in count+1:
		points.append(view._lane_point(data,float(i)*total/count))
	data["sampled"] = points
	_points[id] = data
	return data


var _atlas := Transform2D.IDENTITY
var _visible_uv := Rect2()
var _planet := Transform3D.IDENTITY
var _horizon := .0
var _distance := .0
var _centre := Vector2.ZERO
var _focal := Vector2.ZERO
var _stripes := preload("res://src/map/RouteInk.gd").new()


## Project a whole network using one camera transform. Geography stays
## on the lane's presentation dictionary across days and rotations.
func _camera(canvas, view) -> void:
	if canvas == view:
		var rect: Rect2 = view._get_map_draw_rect()
		_atlas = Transform2D(.0,rect.size,.0,rect.position)
		_visible_uv = _atlas.affine_inverse()*_safe.grow(7.)
	else:
		_planet = Transform3D(canvas._basis(),Vector3.ZERO)
		_distance = canvas._dist
		_horizon = 1./_distance+.02
		_centre = canvas.size*.5+canvas._off
		var scale: float = canvas.size.y*.5/tan(deg_to_rad(canvas._cam.fov)*.5)
		_focal = Vector2(scale,-scale)


func _prepare(lane: Dictionary) -> void:
	var line: PackedVector2Array = lane.get("sampled",lane.pts)
	var sections := []
	for run in _stripes.sections(line):
		var bounds := Rect2(run[0],Vector2.ZERO)
		for pt in run: bounds = bounds.expand(pt)
		sections.append([bounds,run])
	lane["atlas"] = sections
	var points := PackedVector3Array()
	for uv in line:
		points.append(GlobeView.uv_to_local(uv))
	lane["globe"] = points


func _trace(canvas: Control, view, lane: Dictionary, ink: Color, width: float, broken: bool) -> void:
	if not lane.has("atlas"): _prepare(lane)
	if canvas == view:
		for run in lane.atlas:
			if _visible_uv.intersects(run[0],true):
				_line(canvas,_atlas*(run[1] as PackedVector2Array),ink,width,broken)
		return
	var path := PackedVector2Array()
	var bounds := Rect2()
	var knots: PackedVector3Array = _planet*(lane.globe as PackedVector3Array)
	for p in knots:
		if p.z < _horizon:
			if path.size()>1 and bounds.grow(2.).intersects(_safe):
				_line(canvas,path,ink,width,broken)
			if not path.is_empty(): path = PackedVector2Array()
			continue
		var pos := _centre+_focal*Vector2(p.x,p.y)/(_distance-p.z)
		bounds = Rect2(pos,Vector2.ZERO) if path.is_empty() else bounds.expand(pos)
		path.append(pos)
	if path.size()>1 and bounds.grow(2.).intersects(_safe):
		_line(canvas,path,ink,width,broken)


func _line(canvas: Control, path: PackedVector2Array, ink: Color, width: float, broken: bool) -> void:
	if broken:
		_stripes.stripe(path,ink,width)
		return
	if width > 1.1:
		canvas.draw_polyline(path,Color(_ink,.66),width+1.76,true)
	canvas.draw_polyline(path,ink,width,true)


func _carrier(canvas: Control, view, route: Dictionary, course: Dictionary) -> void:
	var start := int(route.get("depart_tick",-1))
	var end := int(route.get("arrival_tick",-1))
	if _tick < start or _tick >= end or end <= start or start < 0:
		return
	var elapsed := float(_tick-start)+(.0 if _quiet else float(view.tick_frac))
	var reverse := bool(route.get("reverse",false))
	var phase := clampf(elapsed/float(end-start),.0,1.)
	var marks: Array = view._lane_at(course,1.-phase if reverse else phase)
	var point: Vector2 = marks[0]
	var pos: Vector2 = canvas.call("uv_to_screen",point)
	if not _safe.grow(29.).has_point(pos) or (canvas != view and pos == Vector2(-1.,-1.)):
		return
	var next: Vector2 = canvas.call("uv_to_screen",point+(marks[1] as Vector2)*.00002)
	var d := (next-pos).normalized()
	if pos.distance_squared_to(next) > 4. or d == Vector2.ZERO: d = Vector2.RIGHT
	if reverse: d = -d
	var wave := .0 if _quiet else .5+.5*sin(float(view._time_sec)*2.9)
	var tone := _report if bool(route.get("open",false)) else _broken
	var span := 10.*_scale
	var room := Vector2.ONE*span*1.5
	_clearance.append(Rect2(pos-room,room*2.))
	var across := Vector2(-d.y,d.x)
	canvas.draw_circle(pos,span*1.32,Color(tone,.12+.061*wave))
	canvas.draw_circle(pos,span*.96,_ink)
	canvas.draw_arc(pos,span*.96,.0,TAU,20,tone,1.21,true)
	if str(route.mode) == "sea":
		var bow := PackedVector2Array([pos+d*span*.76,pos+across*span*.304,pos-d*span*.62+across*span*.304,pos-d*span*.62-across*span*.304,pos-across*span*.304])
		canvas.draw_colored_polygon(bow,_paper)
		canvas.draw_line(pos-d*span*.34-across*span*.185,pos-d*span*.34+across*span*.185,_ink,2.,true)
	else:
		var p := pos-d*span*.56
		canvas.draw_line(p,pos+d*span*.58,_paper,span*.57,true)
		canvas.draw_line(pos+d*span*.18-across*span*.246,pos+d*span*.18+across*span*.246,_ink,1.82,true)
		for k in [-1,1]:
			canvas.draw_line(p+across*span*.39*k,pos+d*span*.39+across*span*.39*k,tone,1.,true)
	for k in [-1,1]:
		canvas.draw_line(pos+d*span*1.54,pos+d*span*1.27+across*span*.29*k,tone,1.6,true)


func routes(canvas: Control, view) -> void:
	if _layer < 0 or _layer == 1 or (_layer == 0 and _links.is_empty()): return
	_style(view)
	_camera(canvas,view)
	var carriers := []
	if _layer == 3:
		_lanes(canvas,view)
	for record in _links:
		var route: Dictionary = record
		if not bool(route.get("charted",false)) or not _rows.has(route.from_id) or not _rows.has(route.to_id): continue
		var underway: bool = str(route.get("trip","")) == "in_transit"
		if _layer == 0 and not underway: continue
		var line := _chart(route,view)
		var passing := bool(route.get("open",false))
		var ink := _report if passing else _broken
		var selected: bool = view.selected_region_id in [route.from_id,route.to_id]
		var strong := selected or underway
		_trace(canvas,view,line,Color(ink,.96 if strong else (.674 if _layer == 2 else .42)),2. if strong else 1.24,not passing)
		if underway:
			carriers.append([route,line])
	_stripes.flush(canvas)
	for trip in carriers:
		_carrier(canvas,view,trip[0],trip[1])


func _lanes(canvas: Control, view) -> void:
	var target := str(view.selected_region_id)
	if not target.is_empty() and view.sim_data.region_by_id.has(target):
		var source: Dictionary = view.sim_data.region_by_id[target]
		for mode in ["air","sea","land"]:
			var via_port: bool = mode == "sea"
			var key := str(mode)+"_open"
			var local := bool(_state.regions.get(target,{}).get(key,false))
			var focus: Vector2 = view._port_uv(target) if via_port else view._airport_uv(source)
			for rid in source.get(str(mode)+"_links",[]):
				if not view.sim_data.region_by_id.has(rid): continue
				var destination: Vector2 = view._airport_uv(view.sim_data.region_by_id[rid])
				var path: Dictionary = view._lane(target,rid) if via_port else view._air_arc(focus,destination)
				if path.is_empty(): continue
				var passing := local and bool(_state.regions.get(rid,{}).get(key,false))
				var colour := (WATER if via_port else (_paper if mode=="air" else _report)) if passing else _broken
				_trace(canvas,view,path,Color(colour,.53 if passing else .497),1.26,not passing)
		return
	var sparse := str(GameState.settings.get("traffic","full")) != "full"
	var close: bool = float(view.zoom) > 2.1 if view == canvas else float(canvas.get("_dist")) < 2.09
	var load_count := 0
	for item in view._ambient_traffic:
		var tr: Dictionary = item
		if not bool(tr.get("major",false)) and (sparse or not close): continue
		var lane: Dictionary = tr.get("lane",{})
		if lane.is_empty(): continue
		var key := str(tr.mode)+"_open"
		var passing := bool(_state.regions.get(tr.from_id,{}).get(key,false)) and bool(_state.regions.get(tr.to_id,{}).get(key,false))
		var tone := (_paper if str(tr.mode) == "air" else WATER) if passing else _broken
		_trace(canvas,view,lane,Color(tone,.204 if passing else .384),1.,not passing)
		load_count += 1
		if load_count > (34 if sparse else 65): break


func _reports(canvas: Control, view, data: Dictionary, selected: bool) -> Array:
	var headline := str(data.city).to_upper()
	if not bool(GameState.settings.get("city_names",true)) or _layer == 3:
		headline = str(view.sim_data.region_by_id[data.region].name).to_upper()
	var caption := ""
	var tint := _report
	var symbol := ""
	var lit := true
	if _layer == 1:
		caption = str(data.light).to_upper()
		symbol = "sun" if data.light != "night" else "moon"
		tint = WHEAT if data.light == "day" else WATER
		if not bool(GameState.settings.get("daynight",true)):
			caption = str(data.season).to_upper()
		if bool(GameState.settings.get("weather",true)):
			var sky := str(data.weather)
			if sky != "clear":
				symbol = sky
				tint = _broken if sky in ["dust","storm"] else WATER
			caption += "  ·  "+("CYCLONE" if float(data.get("cyclone",.0))>.52 else sky.to_upper())
		if _epoch and symbol not in ["storm","dust"]: tint = PAPER
	elif _layer == 2:
		if data.local:
			symbol = "relay"
			var site: Dictionary = data.station
			var signal_on := bool(site.get("on_air",false))
			var working := bool(data.open)
			lit = bool(data.powered)
			if not signal_on or not working: tint = _broken
			caption = "ON AIR" if signal_on else "SILENT"
			if site.has("reception"):
				var level:=int(site.reception)
				caption=SimEngine.RegionalPress.caption(_state.era_id,level)
				tint=_broken if level>=3 else (WHEAT if level>0 else _report)
				lit=level<3
			elif bool(site.get("lost",false)):
				caption = "SIGNAL LOST"
			elif not working:
				caption += "  ·  CLOSED"
			elif not lit:
				caption += "  ·  UNLIT"
			elif selected:
				caption += "  ·  OPEN"
			else:
				caption += "  ·  LIT"
		else:
			symbol = "grid"
			var grid := float(data.get("grid",1.))
			tint = WATER if grid > .58 else _broken
			caption = "GRID  %d%%" % roundi(grid*100.)
			lit = grid > .25
	else:
		symbol = "links"
		var area: Dictionary = view.sim_data.region_by_id[data.region]
		var local: Dictionary = _state.regions.get(data.region,{})
		var stops: Array[String] = []
		var destinations := 0
		var available := 0
		for kind in ["air","sea","land"]:
			var links: Array = area.get(str(kind)+"_links",[])
			if links.is_empty(): continue
			destinations += links.size()
			var gate := str(kind)+"_open"
			if not bool(local.get(gate,false)):
				stops.append(str(kind).to_upper())
				continue
			for rid in links:
				available += int(bool(_state.regions.get(rid,{}).get(gate,false)))
		if destinations == 0:
			return []
		caption = "%d/%d LINKS" % [available,destinations]
		if not stops.is_empty():
			tint = _broken
			lit = false
			caption = "ALL CLOSED" if available == 0 else " + ".join(stops)+" CLOSED"
		elif available == 0:
			caption = "NO OPEN LINK"
			tint = _broken
			lit = false
	return [headline,caption,symbol,tint,lit]


func _glyph(c: Control, pos: Vector2, symbol: String, accent: Color, lit: bool, t: float) -> void:
	var r := 6.4*_scale
	var stroke := maxf(1.15,1.28*_scale)
	var up := Vector2.UP*r
	var right := Vector2.RIGHT*r
	match symbol:
		"relay":
			var a := pos+up*.39
			c.draw_circle(a,r*.241,accent)
			c.draw_line(a,pos-up*.87,accent,stroke,true)
			c.draw_line(pos-up*.8-right*.46,pos-up*.8+right*.46,accent,stroke,true)
			for side in [.0,PI]:
				for arch in 2:
					var sweep := 1. if _quiet else .657+.343*sin(t*2.4-arch*1.28)
					c.draw_arc(a,r*(.581+arch*.439),side-.865,side+.865,9,Color(accent,sweep),stroke,true)
			if not lit:
				c.draw_line(pos-up*.92-right*.9,pos+up*.98+right*.87,_broken,stroke*1.3,true)
		"grid":
			var roof := pos+up
			var foot := pos-up
			c.draw_polyline(PackedVector2Array([foot-right*.54,roof,foot+right*.54]),accent,stroke,true)
			for i in [0.,.47]:
				var a: Vector2 = pos-up*i+up*.35
				c.draw_line(a-right*(.81+.37*i),a+right*(.81+.37*i),accent,stroke,true)
		"links":
			var loop := PackedVector2Array()
			for index in 3:
				loop.append(pos+Vector2.from_angle(index*TAU/3.-PI/2.)*r)
			loop.append(loop[0])
			c.draw_polyline(loop,accent,stroke,true)
			for index in 3:
				c.draw_circle(loop[index],r*.291,accent)
			if not lit:
				c.draw_line(pos-up*.944-right*.899,pos+up*.917+right*.844,_broken,stroke,true)
		"sun":
			c.draw_circle(pos,r*.486,accent)
			for k in 8:
				var ray := Vector2.from_angle(TAU*k/8.)*r
				c.draw_line(pos+ray*.72,pos+ray*1.09,accent,stroke,true)
		"moon":
			c.draw_circle(pos,r*.884,accent)
			c.draw_circle(pos+(up+right)*.329,r*.752,_ink)
		"dust":
			for k in [-1,0,1]:
				var start: Vector2 = pos+up*k*.58+right*(.162 if k else -.124)
				c.draw_line(start-right,start+right*.55,accent,stroke,true)
				c.draw_circle(start+right,r*.143,accent)
		_:
			var offset := up*(.38 if symbol != "cloud" else .0)
			c.draw_circle(pos+offset-up*.058-right*.51,r*.491,accent)
			c.draw_circle(pos+offset+up*.17,r*.683,accent)
			c.draw_circle(pos+offset-up*.144+right*.581,r*.424,accent)
			if symbol == "rain":
				for k in [-1.,0.,1.]:
					var start: Vector2 = pos+right*k*.62-up*.46
					c.draw_line(start,start-up*.525-right*.181,accent,stroke,true)
			elif symbol == "snow":
				for k in [-1.,0.,1.]:
					c.draw_circle(pos+right*k*.661-up*(.934 if k else .611),r*.187,accent)
			elif symbol == "storm":
				c.draw_polyline(PackedVector2Array([pos+right*.47,pos-right*.198-up*.589,pos+right*.264-up*.589,pos-right*.487-up*1.19]),WHEAT,stroke*1.27,true)


func _collision(view, globe: bool, box: Rect2, placed: Array[Rect2]) -> bool:
	if not _safe.encloses(box): return true
	if not _clearance.is_empty() and view._rect_hits(box,_clearance): return true
	if not globe and view._marker_hit(box).has_area(): return true
	return view._rect_hits(box,placed)


func _card(canvas: Control, view, pos: Vector2, data: Dictionary, placed: Array[Rect2], important: bool, detail: Array) -> bool:
	if detail.is_empty(): return false
	var title: String = detail[0]
	var subtitle: String = detail[1]
	var accent: Color = detail[3]
	var face: Font = ThemeFactory.font_caps()
	var secondary: Font = ThemeFactory.font_mono()
	var size2 := maxi(10,_type_size-1)
	if detail.size()==5:
		var w1 := face.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,_type_size).x
		var w2 := secondary.get_string_size(subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,size2).x
		detail.append(maxf(w1,w2))
	var text_w := float(detail[5])
	var h := ceilf(_type_size*2.18+8.)
	var dim := Vector2(ceilf(text_w+34.*_scale),h)
	var box := Rect2()
	var off := 14.*_scale
	var sign_x := 1. if pos.x < _safe.get_center().x else -1.
	# A label receives priority on hover. Preserve the physical side of
	# its leader, so this never pulls a card out from under the pointer.
	if _placements.has(data.region):
		var saved: Vector2 = _placements[data.region]
		var prev_x := pos.x+off if saved.x>.0 else pos.x-dim.x-off
		var proposed := Rect2(Vector2(prev_x,pos.y+h*saved.y).round(),dim)
		if not _collision(view,canvas!=view,proposed.grow(3.),placed): box = proposed
	for shift in ([-.828,.17,-1.625,-.455,.923] if important else [-.808,-.17]):
		if box.has_area(): break
		for side in [sign_x,-sign_x]:
			var x := pos.x+off if float(side) > .0 else pos.x-dim.x-off
			var candidate := Rect2(Vector2(x,pos.y+h*float(shift)).round(),dim)
			if _collision(view,canvas!=view,candidate.grow(3.),placed): continue
			box = candidate
			_placements[data.region] = Vector2(float(side),float(shift))
			break
	if not box.has_area(): return false
	var corner := Vector2(box.position.x if box.position.x > pos.x else box.end.x,clampf(pos.y,box.position.y+6.,box.end.y-6.))
	canvas.draw_line(pos,corner,_ink,2.8,true)
	canvas.draw_line(pos,corner,Color(accent,.87),1.18,true)
	canvas.draw_circle(pos,3.62*_scale,_ink)
	canvas.draw_circle(pos,2.07*_scale,accent)
	canvas.draw_rect(Rect2(box.position+Vector2(1.,2.),box.size),Color(.0,.0,.0,.258))
	canvas.draw_rect(box,_ink)
	canvas.draw_rect(box,Color(accent,.73 if important else .25),false,1.)
	canvas.draw_line(box.position,Vector2(box.position.x,box.end.y),accent,1.874)
	var tp := (box.position+Vector2(27.*_scale,h*.455)).round()
	canvas.draw_string(face,tp,title,HORIZONTAL_ALIGNMENT_LEFT,-1,_type_size,_paper)
	canvas.draw_string(secondary,tp+Vector2(0.,roundf(h*.405)),subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,size2,accent)
	var clock := .0 if _quiet else float(view._time_sec)
	_glyph(canvas,Vector2(box.position.x+14.*_scale,box.get_center().y),detail[2],accent,detail[4],clock)
	placed.append(box.grow(3.))
	placed.append(Rect2(pos-Vector2(6.,6.),Vector2(12.,12.)))
	_hits.append([box,str(data.region)])
	_drawn += 1
	return true


func reports(canvas: Control, view, placed: Array[Rect2]) -> void:
	if _layer < 1 or _rows.is_empty(): return
	_style(view)
	var style := str([_type_size,_report,GameState.settings.get("city_names",true),GameState.settings.get("weather",true),GameState.settings.get("daynight",true)])
	if style!=_lettering:
		_lettering = style
		_details.clear()
	if _view_id != canvas.get_instance_id():
		_view_id = canvas.get_instance_id()
		_placements.clear()
	var selected := str(view.selected_region_id)
	var globe: bool = canvas != view
	var zoom: float = (3.1/maxf(.3,float(canvas.get("_dist"))-.95)) if globe else float(view.zoom)
	var labels := str(GameState.settings.get("map_labels","all"))
	var focused := str(view.hovered_region_id)
	var order: Array = []
	if _rows.has(selected): order.append(selected)
	if _rows.has(focused) and selected != focused: order.append(focused)
	order.append_array(_sorted)
	var stops := PackedVector2Array()
	for index in order.size():
		var rid: String = order[index]
		var selected_here := rid == selected
		var priority := selected_here or rid == focused
		if priority and index>=order.size()-_sorted.size(): continue
		var data: Dictionary = _rows[rid]
		var local := bool(data.local) and _layer == 2
		if not priority and not local:
			if _layer == 2 and zoom < 1.76: continue
			if _layer==2 and _state.flavor.has("airwaves") and zoom<3.1 and float(data.get("grid",1.))>.75:continue
			var tier: int = view.sim_data.region_by_id[rid].label_tier
			if tier > 1 and (zoom < 1.63 or labels != "all"): continue
			if tier > 2 and zoom < 2.44: continue
		var uv: Vector2 = data.uv
		if _layer == 3:
			var centre: Array = view.sim_data.region_by_id[rid].uv_center
			uv = Vector2(centre[0],centre[1])
		var at: Vector2 = canvas.call("uv_to_screen",uv)
		if not _safe.has_point(at) or (globe and at==Vector2(-1.,-1.)): continue
		var dense := false
		var spacing := (25. if local else (135. if zoom < 1.7 else 89.))*_scale
		for prior in stops:
			if at.distance_squared_to(prior)<spacing*spacing:
				dense=true
				break
		var name_allowed := labels != "off" or priority
		if not dense and name_allowed and _drawn < _limit:
			var box := Rect2(at-Vector2(5.,5.),Vector2(10.,10.))
			if not _collision(view,globe,box,placed):
				var key := rid+"*" if selected_here else rid
				if not _details.has(key):
					_details[key]=_reports(canvas,view,data,selected_here)
				if _card(canvas,view,at,data,placed,priority or local,_details[key]):
					stops.append(at)
					continue
		if local and not _collision(view,globe,Rect2(at-Vector2(4.,4.),Vector2(8.,8.)),placed):
			var col := _report if bool(data.station.get("on_air",false)) else _broken
			canvas.draw_circle(at,5.21,_ink)
			canvas.draw_circle(at,3.94,col,false,1.17,true)
			if bool(data.powered): canvas.draw_circle(at,1.84,col)
			if not bool(data.open): canvas.draw_line(at-Vector2(4.,4.),at+Vector2(4.,4.),_broken,1.45,true)
			placed.append(Rect2(at-Vector2(6.,6.),Vector2(12.,12.)))



func names_country(region:String) -> bool:
	if _layer!=3:return false
	for item in _hits:
		if item[1]==region:return true
	return false

