extends RefCounted

## The local crews are permanent residents of their regions. An authorization
## pays for a temporary assignment. It cannot teleport anyone between offices.
const Network := preload("res://src/sim/CivicNetwork.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const PATH := "res://data/events/civic_routes.json"
const LIMIT := 2
static var _definitions: Dictionary = {}


static func book() -> Dictionary:
	if _definitions.is_empty():
		_definitions = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _definitions


static func _site(st: SimState, location: Array, owner: String, city: String) -> void:
	var rid: String = location[0]
	var id := rid + "_desk"
	var site := {"region_id": rid, "city": city, "service": location[3], "holder": location[2],
		"institution": owner, "station_id": id, "access": "public", "open": true, "power": true,
		"on_air": true, "lost": false, "guests": 0, "crew": "present"}
	st.civic.sites[rid] = site
	Record.change_place(st, rid, site)
	Record.change_station(st, id, {"on_air": true, "region_id": rid, "city": city, "holder": location[2],
		"owner": owner, "access": "public", "lost": false})


static func install(st: SimState, data: SimData) -> void:
	var field := {"version": 1, "order": [], "offices": {}, "pending": {}, "resolutions": [],
		"next_offer": -1, "cursor": 0, "activated": false}
	st.civic["field"] = field
	var ranked := []
	var origin: Dictionary = data.region_by_id.get(st.starting_region_id, {})
	for key in book():
		var sheet: Dictionary = book()[key]
		var a: String = sheet.home[0]
		var b: String = sheet.away[0]
		var edge := str(sheet.mode) + "_links"
		if not st.regions.has(a) or not st.regions.has(b):
			continue
		if b not in data.region_by_id[a][edge] or a not in data.region_by_id[b][edge]:
			continue
		var cities: Array = sheet.get("names1919", [sheet.home[1], sheet.away[1]]) if st.era_id == "e1919" else [sheet.home[1], sheet.away[1]]
		_site(st, sheet.home, sheet.workers, cities[0])
		_site(st, sheet.away, sheet.authority, cities[1])
		var line_id := "field_" + str(key)
		var name := "%s – %s" % cities
		var route := {"id": line_id, "from_id": a, "to_id": b, "mode": sheet.mode, "name": name,
			"charted": true, "charter": "public", "open": true, "depart_tick": -1, "arrival_tick": -1,
			"terrain": sheet.terrain, "capacity": int(sheet.seats), "cargo": "", "reason": "", "trip": "idle"}
		st.civic.lines[line_id] = route
		Network.line(st, line_id, {}, 0)
		var office := {"id": key, "line": line_id, "home": a, "away": b, "name": name, "team": sheet.team,
			"home_city": cities[0], "away_city": cities[1], "workers": sheet.workers, "authority": sheet.authority,
			"state": "ready", "location": a, "serial": 1, "assignment": {}, "next_tick": -1,
			"standing": "open", "guarantee": false, "proof": [], "favour": "",
			"stage": 0, "last_event": 0, "last_hearing": 0, "deliveries": 0, "decisions": [], "charter": "public"}
		field.offices[key] = office
		# Seeded scheduling draws no simulation RNG. Prioritise an actual home
		# service, then a local continent, then the other bureaux.
		var priority := 2
		if st.starting_region_id in [a, b]:
			priority = 0
		elif origin.get("continent") in [data.region_by_id[a].continent, data.region_by_id[b].continent]:
			priority = 1
		var tie := ("%s|%s|%s" % [st.initial_seed, st.era_id, key]).hash()
		ranked.append({"id": key, "rank": priority, "tie": tie})
	ranked.sort_custom(func(a, b): return a.rank < b.rank if a.rank != b.rank else a.tie < b.tie)
	# Follow three sets of people at a time. Revisit their previous decision
	# before introducing three new districts.
	for start in range(0, ranked.size(), 3):
		for stage in 3:
			for row in ranked.slice(start, start + 3):
				field.order.append({"office": row.id, "stage": stage})


static func enabled(st: SimState) -> bool:
	return st.civic.get("field", {}).get("version") == 1 and not st.flavor.get("desks_archived", false)


static func balance() -> Dictionary:
	return SimData.get_shared().balance


static func day(st: SimState, tick: int) -> String:
	return st.get_date_string(balance(), int(tick / 6)) if tick >= 0 else ""


static func next_month(st: SimState, tick: int) -> int:
	var at := int(tick / 6)
	var month := st.date_parts(balance(), at)
	return (at + int(month.length) - int(month.day) + 1) * 6


static func valid(st: SimState, rid: String) -> bool:
	return st.regions.has(rid) and not st.regions[rid].get("collapsed_announced", false) and not st.civic.sites.get(rid, {}).get("lost", true)


static func available(st: SimState) -> int:
	var count := LIMIT
	for office in st.civic.field.offices.values():
		if office.state in ["working", "outbound", "visiting", "returning", "stranded"]:
			count -= 1
	return maxi(0, count)


static func restriction(st: SimState, office: Dictionary, returning := false) -> String:
	if not valid(st, office.home) or not valid(st, office.away):
		return "One of the two offices is no longer answering."
	var line: Dictionary = st.civic.lines[office.line]
	# A signed return for a crew already at work is a different contract
	# from public bookings. A closed border still blocks that return.
	if returning and line.charter != "public":
		line = line.duplicate()
		line.charter = "public"
	return Network.reason(st, line)


static func trip(st: SimState, office: Dictionary, destination: String, returning := false) -> Dictionary:
	var sheet: Dictionary = book()[office.id]
	var from: String = office.away if returning else office.home
	var local: bool = from == destination
	var days := 4 if local else int(sheet.days)
	var schedule := "A shift at the home counter." if local else str(sheet.terrain).capitalize() + " service."
	var restricted: bool = not local and st.date_parts(balance()).month in sheet.months
	if restricted:
		days += 4
		schedule += " " + str(sheet.restriction)
	if st.era_id == "e1919":
		days += 2
		schedule += " Two days for the signed waybill."
	elif st.era_id == "e2019":
		days += 1
		schedule += " One day to return the camera team."
	else:
		schedule += " A signed reply can come back by phone."
	var arrival := st.tick + days * 6
	return {"from_id": from, "from_city": st.civic.sites[from].city, "destination": destination,
		"to_id": destination, "region_id": destination, "place_name": st.civic.sites[destination].city,
		"city": st.civic.sites[destination].city, "arrival_reason": schedule, "arrival_tick": arrival,
		"arrival_date": day(st, arrival), "route": "" if local else office.line, "cargo": sheet.cargo,
		"seasonal_delay": restricted, "days": days}


static func sponsor(st: SimState, office: Dictionary) -> Dictionary:
	for key in ["hall", "coast"]:
		var prior: Dictionary = st.civic.cases[key]
		var rid := "cze" if key == "hall" else "isl"
		if prior.guarantee and prior.workers != "withdrawn" and valid(st, rid):
			return {"id": key, "region_id": rid, "name": st.civic.sites[rid].institution}
	for other in st.civic.field.offices.values():
		if other.id != office.id and other.guarantee and valid(st, other.home) and other.standing != "withdrawn":
			return {"id": other.id, "region_id": other.home, "name": other.workers}
	return {}


static func spend(st: SimState, source: Dictionary) -> void:
	var parent: Dictionary = st.civic.cases if st.civic.cases.has(source.id) else st.civic.field.offices
	parent[source.id].guarantee = false


static func file(engine, office: Dictionary, rid: String, moment: String, title: String, text: String,
		cause: int, public: bool, fields: Dictionary = {}) -> int:
	var st: SimState = engine.state
	var seat: Dictionary = st.civic.sites[rid]
	var live: bool = public and st.status == "ongoing" and valid(st, rid) and seat.on_air
	var row := {"kind": "civic", "event_key": office.id + "/" + moment, "chain": office.id,
		"moment": moment, "source_id": seat.holder if valid(st, rid) else "Office register",
		"station_id": seat.station_id, "region_id": rid, "title": title, "text": text, "visibility": "public" if live else "private",
		"reliability": "filed" if live else "local", "route": office.line,
		"medium": {"modern": "Direct message", "e2019": "Bureau log", "e1919": "Service telegram"}[st.era_id] if live else "Office copy"}
	if cause > 0:
		row["caused_by"] = cause
	row.merge(fields, true)
	row["thread"] = row.source_id
	var id: int = engine.post_report(row)
	if id > 0:
		st.civic.events.append(id)
		office.last_event = id
		engine._emit({"type":"civic_change", "event_id":id, "region_id":rid, "chain":office.id, "moment":moment})
	return id


static func action(engine, office: Dictionary, request: Dictionary, choice: Dictionary, auto: bool) -> int:
	var st: SimState = engine.state
	var row := {"order_id": request.id, "choice_id": choice.id, "choice": choice.label, "automatic": auto,
		"destination": choice.destination, "effect": choice.now, "cost": choice.cost, "forecast": choice.later,
		"source_id": request.speaker if auto else "Operator"}
	if not auto:
		row["action_id"] = st.action_log.size() + 1
	var id := file(engine, office, request.rid, "decision", request.title, request.text,
		request.get("source_event", office.last_event), false, row)
	if not auto:
		Record.log_action(st, {"tick": st.tick, "action":"civic", "id":request.id,
			"choice_id":choice.id, "choice":choice.label, "effect":choice.now, "event_id":id,
			"region_id":request.rid, "destination":choice.destination})
	return id


static func alternative(id: String, label: String, now: String, cost: String, later: String, travel: Dictionary,
		why: String, hearing: int = -1, is_default: bool = false) -> Dictionary:
	var item := {"id":id, "label":label, "now":now, "cost":cost, "later":later, "enabled":why.is_empty(),
		"reason":why, "restriction":why, "default":is_default, "hearing_tick":hearing, "hearing_date":""}
	item.merge(travel)
	return item


static func reject(message: String) -> Dictionary:
	return {"ok":false, "error":message, "event_id":0, "events":[]}


static func submitted(engine, first: int, id: int) -> Dictionary:
	return {"ok":true, "error":"", "event_id":id, "events":engine.last_events.slice(first)}

