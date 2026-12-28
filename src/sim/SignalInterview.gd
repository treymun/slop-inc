extends RefCounted

## Public replies commissioned for this station. Never play a case take,
## identify a witness from an actor or copy anything from a private file.
const Clock := preload("res://src/sim/StationClock.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const POSTS := {"deu":"rail", "grl":"packet"}


## Elected at the instant a real public circular is filed. The paper,
## recording and reply share one permanent ID. No extra simulation draw,
## report or replay state. Each response may be given once per world.
static func take(st: SimState, notice: Dictionary) -> Dictionary:
	var rid := str(notice.get("region_id", ""))
	var line := str(POSTS.get(rid, ""))
	if line == "" or st.status != "ongoing" or st.civic.is_empty() or st.flavor.get("desks_archived", false): return {}
	if notice.get("notice_key") not in ["route/" + line, "service/" + rid]: return {}
	var id := str(notice.get("station_id", ""))
	var relay := Clock.station(st, id)
	if relay.get("region_id") != rid or not relay.get("outside_live", false): return {}
	var place := Record.place(st, rid)
	if not place.get("power", true) or place.get("station_id") != id: return {}
	var route: Dictionary = place.get("line_" + line, {})
	if not route.get("charted", false) or route.get("from_id") != rid: return {}
	var open := bool(route.get("open", false))
	var key := Clock.cue_id(st.era_id, line + ("_open" if open else "_held"))
	var answer := Clock.cue(key)
	if answer.is_empty(): return {}
	for previous in Record.reports(st, {"event_key": "service_notice", "through_tick": st.tick}):
		if previous.get("on_record", {}).get("cue") == key: return {}
	return {"cue": key, "consent": true, "speaker": answer.name, "position": answer.position,
		"question": answer.question, "text": answer.text, "tick": st.tick, "route": line, "open": open,
		"station_id": id, "city": relay.city}


## The exact filed answer survives a future recast. A mismatched voice
## cue can never substitute a different line, name or question.
static func excerpt(era: String, row: Dictionary) -> Dictionary:
	if row.get("visibility") != "public" or row.get("event_key") != "service_notice": return {}
	var reply = row.get("on_record", {})
	if not reply is Dictionary or not reply.get("consent", false): return {}
	if int(reply.get("tick", -1)) != int(row.get("published_tick", -2)): return {}
	if reply.get("station_id") != row.get("station_id") or reply.get("city") != row.get("city"): return {}
	if POSTS.get(row.get("region_id")) != reply.get("route") or not reply.has_all(["speaker","question","text","position","route","open"]): return {}
	var key := str(reply.get("cue", ""))
	var script := Clock.cue(key)
	if script.get("era") != era or script.get("role") != "interview" or script.get("route") != reply.route \
			or script.get("open") != reply.open or script.get("name") != reply.speaker or script.get("position") != reply.position \
			or script.get("question") != reply.question or script.get("text") != reply.text:
		key = ""
	return {"voice_cue": key, "speaker": str(reply.speaker), "position": str(reply.position),
		"question": str(reply.question), "text": str(reply.text), "city": str(reply.city)}


## These public notices have fixed wording. Any changed or redacted
## proof, different attribution or alternate choice stays unvoiced.
static func reader(era: String, row: Dictionary) -> String:
	if row.get("visibility") != "public" or row.get("kind") != "case": return ""
	var event_key := str(row.get("event_key", ""))
	if "/ask_" not in event_key: return ""
	var key := Clock.cue_id(era, "notice_" + event_key.get_slice("/ask_", 1))
	var script := Clock.cue(key)
	if script.get("role") != "notice" or script.event_key != event_key or script.name != row.get("source"): return ""
	if script.text != row.get("text") or script.title != row.get("title"): return ""
	return key

