extends RefCounted

## Small public-service network. Its permissions, charters and passengers are
## distinct from the world's general transport. Real atlas access still wins.
const Record := preload("res://src/sim/CampaignRecord.gd")
const SITES := {
	"deu": ["Berlin", "Waiting hall", "Hanne Vogt", "Hall committee", "berlin_hall"],
	"cze": ["Prague", "Crew hostel", "Otakar Vlk", "Railway lodge", "prague_yard"],
	"aut": ["Vienna", "Receiving room", "Elise Kern", "Municipal exchange", "vienna"],
	"grl": ["Nuuk", "Boat shed", "Pavia Lund", "Deckhands’ lodge", "nuuk_quay"],
	"isl": ["Reykjavík", "Landing house", "Sigrún Ólafsdóttir", "Relief committee", "reykjavik"],
	"nor": ["Bergen", "Repair berth", "Liv Nilsen", "West Quay Company", "bergen_quay"],
}
const EDGES := {
	"rail": ["deu", "cze", "land", "Night train"],
	"van": ["deu", "aut", "land", "Exchange van"],
	"yard": ["aut", "cze", "land", "Workshop train"],
	"packet": ["grl", "isl", "sea", "Packet boat"],
	"tow": ["isl", "nor", "sea", "Repair tender"],
	"return": ["nor", "grl", "sea", "Home passage"],
}


static func install(st: SimState, data: SimData) -> void:
	var office := st.civic
	office["sites"] = {}
	office["lines"] = {}
	for rid in SITES:
		if not st.regions.has(rid):
			continue
		var site: Array = SITES[rid]
		var city: String = site[0]
		if rid == "grl" and st.era_id == "e1919":
			city = "Godthåb"
		var service := {"region_id": rid, "city": city, "service": site[1], "holder": site[2],
			"institution": site[3], "station_id": site[4], "access": "public", "open": true,
			"power": true, "on_air": true, "lost": false, "guests": 0, "crew": "present"}
		office.sites[rid] = service
		Record.change_place(st, rid, service)
		Record.change_station(st, site[4], {"on_air": true, "region_id": rid, "city": city,
			"holder": site[2], "owner": site[3], "access": "public", "lost": false})
	for id in EDGES:
		var spec: Array = EDGES[id]
		var a: String = spec[0]
		var b: String = spec[1]
		var link := str(spec[2]) + "_links"
		var valid: bool = office.sites.has(a) and office.sites.has(b) and b in data.region_by_id[a].get(link, [])
		office.lines[id] = {"id": id, "from_id": a, "to_id": b, "mode": spec[2], "name": spec[3],
			"charted": valid, "charter": "public", "open": true, "depart_tick": -1, "arrival_tick": -1,
			"cargo": "", "reason": ""}
	refresh(st, true)


static func site(st: SimState, rid: String, changes: Dictionary, event_id: int) -> bool:
	var current: Dictionary = st.civic.get("sites", {}).get(rid, {})
	if current.is_empty() or (current.lost and not changes.get("lost", false)):
		return false
	current.merge(changes, true)
	Record.change_place(st, rid, changes, event_id)
	if changes.has("on_air") or changes.has("access") or changes.has("holder") or changes.has("institution") or changes.has("truck"):
		var values := {"on_air": current.on_air, "access": current.access,
			"holder": current.holder, "owner": current.institution, "lost": current.lost}
		if st.era_id == "e2019":
			values["outside_live"] = current.on_air and current.get("truck", "home") == "home"
		Record.change_station(st, current.station_id, values, event_id)
	return true


static func line(st: SimState, id: String, changes: Dictionary, event_id: int) -> void:
	var route: Dictionary = st.civic.lines[id]
	route.merge(changes, true)
	route.reason = reason(st, route)
	route.open = route.reason == ""
	Record.change_place(st, route.from_id, {"line_" + id: route.duplicate(true)}, event_id)


static func reason(st: SimState, route: Dictionary) -> String:
	if not route.charted:
		return "This crossing is absent from the period atlas."
	var transport := str(route.mode) + "_open"
	for rid in [route.from_id, route.to_id]:
		var local: Dictionary = st.civic.sites.get(rid, {})
		if local.is_empty() or local.lost:
			return "The receiving office is gone."
		if not st.regions.get(rid, {}).get(transport, false):
			return "%s has suspended %s traffic." % [local.city, "port" if route.mode == "sea" else "overland"]
	match route.charter:
		"private": return "The operator accepts only company bookings."
		"sealed": return "The workers sealed the register until the hearing."
		"withdrawn": return "The crew has withdrawn its labour."
		"closed": return "The public service ended."
	return ""


## Route permission is re-evaluated at arrival, not promised in advance.
## Only real changes enter the history. A vanished bureau cannot reopen.
static func refresh(st: SimState, first := false) -> void:
	for rid in st.civic.sites:
		var location: Dictionary = st.civic.sites[rid]
		if location.lost:
			continue
		var region: Dictionary = st.regions.get(rid, {})
		if region.is_empty() or region.get("collapsed_announced", false):
			var event := Record.append(st, {"kind": "civic", "event_key": "office_lost", "region_id": rid,
				"source_id": "register", "visibility": "private", "title": location.city + " stops answering",
				"text": "No handover was received from the " + str(location.service).to_lower() + "."})
			site(st, rid, {"lost": true, "access": "closed", "open": false, "on_air": false,
				"power": false, "crew": "unreachable"}, event)
	for id in st.civic.lines:
		var current: Dictionary = st.civic.lines[id]
		var why := reason(st, current)
		if first or current.reason != why:
			line(st, id, {}, 0)


static func routes(st: SimState, at_tick: int = -1) -> Array:
	var out := []
	for id in st.civic.get("lines", {}):
		var route: Dictionary = st.civic.lines[id]
		var original: Dictionary = Record.place(st, route.from_id, at_tick).get("line_" + id, {})
		if not original.is_empty():
			out.append(original)
	return out


static func stations(st: SimState, at_tick: int = -1) -> Array:
	var out := []
	for station_id in st.record.get("stations", {}):
		var current := Record.station(st, station_id, at_tick)
		if current.has("region_id"):
			current["id"] = station_id
			out.append(current)
	return out

