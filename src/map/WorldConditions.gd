extends RefCounted
## Read-only atmospheric and regional sample shared by every observer.
## The 30-day solar sweep is a visual clock. Calendar time stays in SimState.

const Anchors := preload("res://src/map/city/CityAnchors.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")


# Tropical cyclone basins: season (day of year, may wrap), track as three lon/lat points
const STORM_BASINS: Array = [
	{"d0": 150, "d1": 320, "off": 0.0, "p": [Vector2(-38, 13), Vector2(-74, 20), Vector2(-62, 38)]},   # North Atlantic
	{"d0": 120, "d1": 340, "off": 4.0, "p": [Vector2(152, 11), Vector2(124, 19), Vector2(138, 33)]},   # West Pacific
	{"d0": 150, "d1": 300, "off": 7.0, "p": [Vector2(-98, 12), Vector2(-112, 16), Vector2(-124, 21)]}, # East Pacific
	{"d0": 110, "d1": 330, "off": 2.0, "p": [Vector2(89, 9), Vector2(87, 16), Vector2(91, 22)]},      # Bay of Bengal
	{"d0": 320, "d1": 110, "off": 5.0, "p": [Vector2(84, -11), Vector2(64, -17), Vector2(52, -25)]},  # South Indian
	{"d0": 330, "d1": 100, "off": 9.0, "p": [Vector2(162, -13), Vector2(168, -19), Vector2(176, -28)]}, # South Pacific
]


static func sample(data: SimData, state: SimState, rid: String) -> Dictionary:
	if not data or not state or not data.region_by_id.has(rid) or not state.regions.has(rid):
		return {}
	var region: Dictionary = data.region_by_id[rid]
	var rs: Dictionary = state.regions[rid]
	var site: Dictionary = Civic.place(state, rid, state.tick)
	var locality := str(site.city) if site.has("city") else str(SimFlavor.place(data,rid)[0])
	var uv := Anchors.at(locality,region.uv_center)
	var pop := maxf(float(rs.get("pop", 1)), 1.0)
	var loss := clampf((float(rs.get("collapsed",0)) + float(rs.get("risen",0))) / pop, 0., 1.)
	var active := clampf(float(rs.get("active",0))/pop, 0., 1.)
	var recovered := float(rs.get("recovered",0))/pop if state.research_deployed else 0.
	var output := clampf(float(rs.get("eco_idx",1.0)),0.,1.)
	var fallen := int(rs.get("govt_stage",0)) >= 7
	var grid := 1.0 - outage(output, loss, fallen)
	var dead := loss >= .99998 or int(rs.get("collapsed",0)) + int(rs.get("risen",0)) >= int(pop)
	var emergency := 0.0 if dead else clampf(sqrt(active*2.8)+(.3 if fallen else 0.), 0.,1.)
	var people := (1.-loss)*(1.-active*.36)
	var connected := bool(rs.get("land_open",true)) or bool(rs.get("sea_open",false)) or bool(rs.get("air_open",false))
	var activity := people*(.31+.69*output)*(1.-.62*emergency)*(1. if connected else .42)
	# A newsroom can keep sending on batteries while the street is dark.
	var building := {} if site.get("press",false) else site
	var response := {"city":locality, "uv":uv, "tick":state.tick,
		"grid":grid, "activity":clampf(activity if not dead else 0.,0.,1.), "emergency":emergency, "loss":loss,
		"station":site, "service":str(building.get("service","")), "powered":not dead and bool(building.get("power",grid>.3)),
		"open":not dead and bool(building.get("open",connected and not fallen)), "closed":not connected, "fallen":fallen,
		"recovery":clampf(recovered,0.,1.), "risen":float(rs.get("risen",0))/pop, "vacant":dead,
		"air":bool(rs.get("air_open",false)), "land":bool(rs.get("land_open",false)),
		"sea":bool(rs.get("sea_open",false)), "era":data.era_id, "region":rid}
	response.merge(sky(uv, float(state.tick)/6.0, str(region.climate)))
	return response


static func outage(output: float, loss: float, fallen: bool) -> float:
	return SimState.grid_outage(output,loss,fallen)


static func sky(uv: Vector2, days: float, climate: String) -> Dictionary:
	var latitude := deg_to_rad(82.5-uv.y*139.)
	var longitude := (uv.x-.5)*TAU
	var declination := deg_to_rad(-23.44*cos(TAU*(82.+days)/365.))
	var solar_angle := longitude + days/30.*TAU - PI*.5
	var sun := sin(latitude)*sin(declination)+cos(latitude)*cos(declination)*cos(solar_angle)
	var season := fposmod((days+13.)/365.+(.5 if latitude<0 else 0.),1.)
	var phase := ["spring","summer","autumn","winter"][int(season*4.)] as String
	if not bool(GameState.settings.get("daynight",true)):
		sun = -1.
	var arid := climate == "arid"
	var polar := climate == "polar"
	var tropical := climate == "tropical"
	var lat := rad_to_deg(latitude)
	var cool := smoothstep(28.,54.,abs(lat)-26.*sin(latitude)*sin(declination)*1.8)
	var dynamic := bool(GameState.settings.get("weather",true))
	var air := 0.
	var wind := 0.
	var vortex := .0
	if dynamic:
		air = front(uv, days)
		# Use the same track, central eye and skirt as the weather
		# chart. A station under the eyewall cannot report clear skies.
		for storm in storms(days):
			if storm.w<.002: continue
			var delta := Vector2(wrapf(uv.x-storm.x,-.5,.5)*2.,uv.y-storm.y)
			var r := delta.length()/maxf(.001,storm.z)
			vortex = maxf(vortex,storm.w*(1.-smoothstep(.71,2.15,r))*smoothstep(.03,.19,r))
		air = maxf(air,minf(1.,vortex*1.27))
		wind = clampf(.07+abs(cos(longitude*4.6+latitude*3.+days*.169))*.44+air*.431+vortex*.577,.0,1.)
	var wet := smoothstep(.27 if tropical or climate == "maritime" else .414, .92, air)
	var snow := 0.
	var weather := "cloud" if air>.29 else "clear"
	if vortex>.52:
		weather = "storm"
		wet = maxf(wet,.87)
	elif arid:
		wet *= .173
		if air>.693: weather = "dust"
	elif dynamic and (polar or cool>.23):
		snow = clampf((.37 if polar else 0.) + cool*(.6+.4*wet),0.,1.)
		if wet>.22: weather = "snow"
	elif wet>.29:
		weather = "storm" if wet>.864 and wind>.613 else "rain"
	return {"weather":weather,"cyclone":vortex,"wind":wind,"wet":wet,"snow":snow,"cloud":air,
		"season":phase,"sun":sun,"solar_hour":fposmod(12.+solar_angle*12./PI,24.),
		"light":"day" if sun>.2 else ("night" if sun<-.219 else "twilight")}


static func front(uv: Vector2, days: float) -> float:
	# Periodic bands bend around the sphere at the seam. Keep these wave
	# numbers in sync with the globe's weather field.
	var u := TAU*uv.x
	var v := uv.y*PI
	var a := u*4.0-v*6.0-days*.187+sin(v*3.0+days*.067)*1.8
	var b := u*9.0+v*11.0-days*.323+sin(a)*1.4
	var c := u*17.0-v*14.0-days*.519
	return clampf(.394+.338*sin(a)+.239*cos(b)+.158*cos(c),0.,1.)



static func _hash_cell_2d(ix: int, iy: int) -> float:
	var n: int = (ix * 374761393 + iy * 668265263) ^ (ix * 1274126177)
	n = (n ^ (n >> 13)) * 1274126177
	return float((n ^ (n >> 16)) & 0x7fff) / 32767.0


## Up to four cyclones for this moment: each basin spawns one every ~11 days in its season,
## which lives 8 days, strengthens, then weakens as it curves away along the basin's track.
static func storms(game_days: float) -> PackedVector4Array:
	var doy := fmod(72.+game_days,365.)
	var out := PackedVector4Array()
	for b in STORM_BASINS:
		if out.size() >= 4:
			break
		var d0: float = float(b["d0"])
		var d1: float = float(b["d1"])
		var in_season: bool = (doy >= d0 and doy <= d1) if d0 <= d1 else (doy >= d0 or doy <= d1)
		if not in_season:
			continue
		var tt: float = game_days + float(b["off"])
		var k: float = floor(tt / 11.0)
		var age: float = tt - k * 11.0
		if age > 8.0:
			continue
		var j: float = _hash_cell_2d(int(k), int(b["off"] * 7.0))
		if j < 0.25:
			continue # not every slot becomes a storm
		var f: float = age / 8.0
		var pts: Array = b["p"]
		var a: Vector2 = (pts[0] as Vector2).lerp(pts[1], f)
		var c: Vector2 = (pts[1] as Vector2).lerp(pts[2], f)
		var ll: Vector2 = a.lerp(c, f) + Vector2((j - 0.5) * 9.0, (fposmod(j * 13.7, 1.0) - 0.5) * 5.0)
		var strength: float = smoothstep(0.0, 0.18, f) * (1.0 - smoothstep(0.70, 1.0, f)) * (0.7 + 0.3 * j)
		out.append(Vector4((ll.x + 180.0) / 360.0, (82.5 - ll.y) / 139.0, 0.020 + 0.010 * j, strength))
	while out.size() < 4:
		out.append(Vector4.ZERO)
	return out
