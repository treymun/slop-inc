extends RefCounted

## The public circular is redrawn from visible permissions. Staff names,
## private orders, forecasts and evidence never enter the newspaper copy.
const Record := preload("res://src/sim/CampaignRecord.gd")
const Interview := preload("res://src/sim/SignalInterview.gd")
const VALID_FOR := 75 * 6
const GAP := 18 * 6
const TITLES := {"e1919":"LOCAL WIRE","e2019":"REGIONAL DESK","modern":"SERVICE UPDATE"}


static func _change(st: SimState, rid: String, line: String = "") -> Dictionary:
	var opened := true
	var access := "public"
	var found := {}
	for row in st.record.get("places", {}).get(rid, []):
		if row.tick > st.tick: break
		var patch: Dictionary = row.values
		if line != "":
			patch = patch.get("line_" + line, {})
		var next_open := bool(patch.get("open", opened))
		var next := str(patch.get("charter" if line != "" else "access", access))
		if next != access or next_open != opened:
			opened = next_open
			access = next
			found = {"tick": int(row.tick), "access": next, "open": opened}
	if found.is_empty() or found.tick <= 0 or found.tick + VALID_FOR < st.tick: return {}
	return found


static func _station(st: SimState, site: Dictionary) -> bool:
	if site.get("lost", true) or not site.get("power", true): return false
	var station := Record.station(st, site.station_id)
	if not station.get("on_air", false) or not station.get("outside_live", true): return false
	var region: Dictionary = st.regions.get(site.region_id, {})
	return not region.is_empty() and not region.get("collapsed_announced", false) and int(region.get("govt_stage", 0)) < 7


static func _topic(row: Dictionary, route: bool) -> String:
	if route:
		if row.open: return "line_back"
		match row.access:
			"private": return "reserved"
			"withdrawn": return "strike"
		return "suspended"
	if not row.open: return "closed"
	if row.access == "public": return "restored"
	return "limited"


static func _put(out: Array, st: SimState, site: Dictionary, published: Dictionary, link: Dictionary = {}, other: String = ""):
	if not _station(st, site): return
	var line := str(link.get("id", ""))
	var rid := str(site.region_id)
	var change := _change(st, rid, line)
	if change.is_empty(): return
	var key := ("route/" + line) if line != "" else ("service/" + rid)
	if int(published.get(key, 0)) >= change.tick: return
	var live := link if line != "" else site
	if live.open != change.open or live.get("access", live.get("charter")) != change.access: return
	out.append({"key": key, "rid": rid, "topic": _topic(change, line != ""), "at": change.tick,
		"site": site, "line": line, "other": other, "route": str(link.get("name", ""))})


static func compose(st: SimState, text: Dictionary, draw: int) -> Dictionary:
	if st.flavor.get("desks_archived",false):return {}
	var sites: Dictionary = st.civic.get("sites", {})
	var book: Dictionary = st.flavor.get("circular", {})
	if sites.is_empty() or st.tick < int(book.get("last", -GAP)) + GAP: return {}
	var options := []
	var published: Dictionary = book.get("printed", {})
	for site in sites.values():
		_put(options, st, site, published)
	for link in st.civic.get("lines", {}).values():
		var a: Dictionary = sites.get(link.from_id, {})
		var b: Dictionary = sites.get(link.to_id, {})
		if a.is_empty() or b.is_empty() or not link.get("charted", false): continue
		_put(options, st, a, published, link, b.city)
	if options.is_empty(): return {}
	var other_towns := options.filter(func(x): return x.rid != book.get("rid", ""))
	if not other_towns.is_empty(): options = other_towns
	# JSON saves may be sorted. Preserve the draw across a resume, including
	# two valid services that changed during the very same tick.
	options.sort_custom(func(a, b): return a.key < b.key if a.at == b.at else a.at > b.at)
	var picked: Dictionary = options[draw % mini(3, options.size())]
	var pool: Array = text.get(st.era_id, {}).get(picked.topic, [])
	if pool.is_empty(): return {}
	var site: Dictionary = picked.site
	var line := str(pool[(draw >> 8) % pool.size()])
	var fields := {"city": site.city, "service": str(site.service).to_lower(), "other": picked.other,
		"route": "connection" if " – " in picked.route else str(picked.route).to_lower()}
	for k in fields: line = line.replace("{" + k + "}", str(fields[k]))
	var notice := {"kind": "ambient", "tag": "dispatch", "title": TITLES[st.era_id],
		"source_id": "bulletin/" + str(site.station_id), "source": str(site.city) + " desk",
		"event_key": "service_notice", "notice_key": picked.key, "notice_tick": picked.at,
		"notice_kind": picked.topic, "city": site.city, "station_id": site.station_id,
		"region_id": picked.rid, "live": true, "outside": true, "text": line}
	var reply := Interview.take(st, notice)
	if not reply.is_empty(): notice["on_record"] = reply
	return notice


static func remember(st: SimState, notice: Dictionary):
	var printed: Dictionary = st.flavor.get("circular", {}).get("printed", {})
	printed[notice.notice_key] = notice.notice_tick
	st.flavor["circular"] = {"last": st.tick, "rid": notice.region_id, "printed": printed}
