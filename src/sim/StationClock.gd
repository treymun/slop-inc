extends RefCounted

## A read-only guide to the six daily shifts. The campaign clock is the
## only time source. Historical views never borrow present-day reception.
const Record := preload("res://src/sim/CampaignRecord.gd")
const SCRIPT_PATH := "res://data/events/station_cues.json"
const SHIFTS := ["midnight", "early", "morning", "noon", "afternoon", "evening"]
const NAMES := {"e1919": "The Gazette", "e2019": "SNN World Report", "modern": "SNN Live"}
static var _scripts: Dictionary = {}


static func _catalogue() -> Dictionary:
	if _scripts.is_empty():
		var doc = JSON.parse_string(FileAccess.get_file_as_string(SCRIPT_PATH))
		if doc is Dictionary: _scripts = doc.get("cues", {})
	return _scripts


static func cue(id: String) -> Dictionary:
	return _catalogue().get(id, {}).duplicate(true)


static func cue_id(era: String, role: String) -> String:
	return "desk_%s_%s" % [era, role]


static func _era(st: SimState) -> String:
	return st.era_id if NAMES.has(st.era_id) else "modern"


static func stamp(st: SimState, tick: int) -> String:
	return st.get_date_string(SimData.get_shared().balance, maxi(0, tick) / 6)


static func time(tick: int) -> String:
	return "%02d:00" % ((maxi(0, tick) % 6) * 4)


static func _end(st: SimState) -> int:
	var last := int(st.record.get("closed_tick", -1))
	if last < 0 and st.status != "ongoing":
		last = st.end_tick if st.end_tick >= 0 else st.tick
	var silent := int(st.record.get("silence_tick", -1))
	if silent >= 0 and (last < 0 or silent < last): last = silent
	return last


static func cutoff(st: SimState, through_tick := -1) -> int:
	var now := st.tick if through_tick < 0 else mini(st.tick, through_tick)
	var end := _end(st)
	return maxi(0, mini(now, end) if end >= 0 else now)


static func _mode(st: SimState, tick: int) -> String:
	var end := _end(st)
	if end >= 0 and tick >= end:
		if st.status == "victory" or tick >= int(st.record.get("silence_tick", 0x7fffffff)): return "silent"
		return "closed"
	if tick < st.tick or st.status != "ongoing": return "archive"
	return "live"


## Each slot is a programme promise, never a prediction of a specific report.
static func slot(st: SimState, tick: int) -> Dictionary:
	var era := _era(st)
	tick = maxi(0, tick)
	var key: String = SHIFTS[tick % 6]
	var voice := cue_id(era, key)
	var entry := cue(voice)
	return {"id": key, "tick": tick, "day": tick / 6, "time": time(tick), "stamp": stamp(st, tick),
		"title": entry.get("title", NAMES[era]), "deck": entry.get("deck", ""), "host": entry.get("name", ""),
		"focus": entry.get("focus", "world"), "voice_cue": voice}


## Return a safe projection. No cause, private order, address, witness or
## silence reason leaves the ledger. Quality is a presentation weight.
static func station(st: SimState, id: String, through_tick := -1) -> Dictionary:
	if id.is_empty() or not st.record.get("stations", {}).has(id): return {}
	var tick := cutoff(st, through_tick)
	var row := Record.station(st, id, tick)
	if not row.has("last_tick"): return {}
	var rid := str(row.get("region_id", ""))
	var site := Record.place(st, rid, tick) if rid != "" else {}
	if site.get("station_id", id) != id: site = {}
	var last := maxi(int(row.last_tick), int(site.get("last_tick", 0)))
	var mode := _mode(st, tick)
	var final := mode in ["closed", "silent"]
	var lost := bool(row.get("lost", false)) or bool(site.get("lost", false)) or int(row.get("offline_until", 0)) < 0
	var press := bool(site.get("press",false)) and row.has("reception")
	var power := bool(site.get("power",true))
	if press:power = not lost and int(row.reception) < 3
	var ready := not lost and bool(row.get("on_air", false)) and not final
	var field := ready and bool(row.get("outside_live", true))
	var status := "clear"
	var quality := 1.0
	var reason := ""
	if lost or mode == "silent":
		status = "lost"
		reason = "Signal ended"
	elif final:
		status = "closed"
		reason = "End of coverage"
	elif not ready:
		status = "offline"
		reason = "Off air" if power or row.get("silenced",false) else "No power"
	elif not field:
		status = "desk"
		reason = "Desk only"
		quality = 0.39
	elif press:
		if int(row.reception)>0:
			quality = .67
			status = "weak"
			reason = "Weak line" if _era(st)=="e1919" else "Weak signal"
	else:
		# On the exchange relay the waiting hall loses power while its
		# separate transmitter remains on air. The station log governs.
		if not power:
			quality -= 0.24
			reason = "Reduced power"
		var access := str(site.get("access", row.get("access", "public")))
		if access != "public" or not site.get("open", true):
			quality -= 0.17
			reason = "Limited service"
		if site.get("crew", "") in ["withdrawn", "unreachable", "travelling", "borrowed", "exchange", "away"]:
			quality -= 0.18
			reason = "Reduced crew"
		if quality < 1.0: status = "weak"
	if not ready: quality = 0.0
	return {"id": id, "city": str(row.get("city", site.get("city", ""))), "region_id": rid,
		"status": status, "quality": quality, "on_air": ready, "outside_live": field, "reason": reason,
		"permanent": lost or final, "last_tick": last, "tick": tick}


static func _order(a: Dictionary, b: Dictionary) -> bool:
	return a.id < b.id if a.city == b.city else a.city < b.city


static func _end_card(era: String, silent: bool) -> Dictionary:
	if silent:
		match era:
			"e1919": return {"title":"End of the surviving reel", "text":"No later issue of the Gazette survives."}
			"e2019": return {"title":"End of transmission", "text":"The broadcast record ends here. There is no further signal."}
			_: return {"title":"Signal lost", "text":"The feed ended here. Only saved reports remain."}
	match era:
		"e1919": return {"title":"Last edition", "text":"The file closes with this issue. Earlier editions remain in the library."}
		"e2019": return {"title":"Coverage ended", "text":"World Report ends here. Earlier editions are preserved in the picture library."}
		_: return {"title":"End of the feed", "text":"This feed has closed. You can replay its public posts."}


static func guide(st: SimState, through_tick := -1) -> Dictionary:
	var tick := cutoff(st, through_tick)
	var mode := _mode(st, tick)
	var closed := mode in ["closed", "silent"]
	var era := _era(st)
	var day := tick / 6
	var slots := []
	for i in SHIFTS.size():
		var start := day * 6 + i
		if closed and start > tick: break
		slots.append(slot(st, start))
	var stations := []
	var total := 0.0
	var on_air := 0
	for id in st.record.get("stations", {}):
		var item := station(st, str(id), tick)
		if item.is_empty(): continue
		stations.append(item)
		total += float(item.quality)
		on_air += int(item.on_air)
	stations.sort_custom(_order)
	var quality := total / stations.size() if not stations.is_empty() else 1.0
	var silent := mode == "silent"
	return {"era": era, "network": NAMES[era], "tick": tick, "day": day,
		"live": mode == "live", "mode": mode, "closed": closed, "silent": silent,
		"now": slots[tick % 6], "next": {} if closed else slot(st, tick + 1), "day_slots": slots,
		"stations": stations, "on_air": on_air, "quality": 0.0 if closed else quality,
		"signoff": _end_card(era, silent) if closed else {}}

