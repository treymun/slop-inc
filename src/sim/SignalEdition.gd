extends RefCounted

## Compile a dated public edition. A caller may request an item by ID.
## Neither the request nor a clip catalogue supplies words for broadcast.
const Record := preload("res://src/sim/CampaignRecord.gd")
const Clock := preload("res://src/sim/StationClock.gd")
const FLASHES := ["SPREAD ALERT", "DISEASE DISCOVERED", "WORLD MOBILISED", "CURE MOBILIZED",
	"LOCKDOWN", "GLOBAL ANARCHY", "NATION COLLAPSED", "NATIONS COLLAPSING", "NO SAFE HARBOURS"]
const EXCLUDE := ["action", "objective", "outcome", "hearing", "absence", "afterword", "ending_private"]


static func published(item: Dictionary) -> int:
	return int(item.get("published_tick", item.get("tick", int(item.get("day", 0)) * 6)))


static func eligible(row: Dictionary, through: int) -> bool:
	if row.get("visibility", "public") != "public" or row.get("withheld", false): return false
	if row.get("kind", "") in EXCLUDE or row.get("source_id") == "player" or row.get("tag") == "story": return false
	if row.get("kind") in ["evidence", "interview"] and row.get("visibility") != "public": return false
	if row.get("kind") == "interview" and not row.get("consent", false): return false
	var title := str(row.get("title", "")).strip_edges()
	if title.to_upper() == "GAME OVER": return false
	if title.is_empty() and str(row.get("text", row.get("body", ""))).strip_edges().is_empty(): return false
	var tick := published(row)
	if tick < 0 or tick > through or int(row.get("occurred_tick", tick)) > tick: return false
	if int(row.get("tick", tick)) > through or int(row.get("day", tick / 6)) > through / 6: return false
	return true


static func alert(item: Dictionary) -> bool:
	return item.get("kind") in ["alert", "collapse", "correction", "evidence"] \
		or str(item.get("title", "")).to_upper() in FLASHES or item.get("tag") == "breaking" \
		or item.has("corrects") or (item.get("kind") == "case" and "/ask_" in str(item.get("event_key", "")))


static func _earlier(a: Dictionary, b: Dictionary) -> bool:
	return a._order < b._order if published(a) == published(b) else published(a) < published(b)


## A pre-record journal may have acquired its pictures later than its
## articles. Never merge a private or not-yet-received enclosure into
## public copy just because the two bear the same date and headline.
static func _legacy_media(st: SimState, through: int) -> Dictionary:
	var public := {}
	for source in [st.flavor.get("archive", {}).get("reports", []), st.event_log,
			st.flavor.get("story", {}).get("history", []), st.flavor.get("footage", {}).values()]:
		for item in source:
			if not item is Dictionary or not eligible(item, through): continue
			var key := Record.news_key(item)
			if not public.has(key):
				public[key] = item.duplicate(true)
			elif not str(item.get("tape", "")).is_empty():
				public[key].tape = item.tape
				if item.get("cue") is Dictionary: public[key]["cue"] = item.cue.duplicate(true)
	return public


## Legacy wire archives retain original order for ties. They have no
## trustworthy new IDs, so an exact legacy key is required to look one up.
static func reports(st: SimState, through_tick := -1) -> Array:
	var through := Clock.cutoff(st, through_tick)
	var source := Record.reports(st, {"through_tick": through})
	var legacy := _legacy_media(st, through) if st.record.is_empty() else {}
	var out := []
	for item in source:
		if not item is Dictionary: continue
		var row: Dictionary = item
		if st.record.is_empty():
			row = legacy.get(Record.news_key(item), {})
		if not eligible(row, through): continue
		if row.get("cue") is Dictionary:
			var media: Dictionary = row.cue
			if int(media.get("tick", 0)) > through or media.get("visibility", "public") != "public":
				row.erase("tape")
				row.erase("cue")
		row["_order"] = out.size()
		out.append(row)
	if st.record.is_empty(): out.sort_custom(_earlier)
	for item in out: item.erase("_order")
	return out


static func locate(rows: Array, item: Dictionary) -> int:
	if item.is_empty() or item.get("visibility", "public") != "public" or item.get("withheld", false): return -1
	var id := int(item.get("event_id", 0))
	var key := Record.news_key(item)
	for i in rows.size():
		if id > 0:
			if int(rows[i].get("event_id", 0)) == id: return i
		elif Record.news_key(rows[i]) == key: return i
	return -1


static func _focus(item: Dictionary, key: String) -> bool:
	match key:
		"check": return item.has("corrects") or item.has("disputes") or item.get("kind") in ["correction","case","evidence"]
		"letters": return item.has("on_record") or item.get("kind") in ["letter","interview","case"]
		"services": return item.get("kind") == "civic" or item.has("notice_key") or item.get("title") in ["LOCKDOWN","REOPENED"]
		"pictures": return item.get("tape", "") != ""
		"world": return item.get("kind") in ["world","economy","milestone","case","research"]
		_: return alert(item)


static func _rank(a: Dictionary, b: Dictionary) -> bool:
	return a.i > b.i if a.rank == b.rank else a.rank > b.rank


## Keep places for this edition's subject, a local voice, a picture and
## the newest filing. The remaining reports compete for attention by age
## and topicality. Every selected story retains its publication order,
## apart from an explicit selection or a fresh leading headline.
static func choose(rows: Array, guide: Dictionary, first: int, limit: int) -> Array:
	if rows.is_empty(): return []
	var picked := {}
	var roles := {}
	var ranked := []
	var lead := first
	var incoming := -1
	var preceding := -1
	var cutoff := int(guide.tick)
	for i in range(rows.size() - 1, -1, -1):
		var row: Dictionary = rows[i]
		var age := cutoff - published(row)
		var focus := _focus(row, guide.now.focus)
		var flash := alert(row)
		if guide.live and age == 0 and flash and incoming < 0: incoming = i
		if preceding < 0 and not flash and age <= 12 and not row.has("on_record") and row.get("kind") not in ["advert","interview"]:
			preceding = i
		if not roles.has("focus") and focus: roles.focus = i
		if not roles.has("picture") and row.get("tape", "") != "": roles.picture = i
		if not roles.has("person") and (row.has("on_record") or row.get("kind") in ["letter","case","interview"]): roles.person = i
		if not roles.has("service") and row.has("notice_key"): roles.service = i
		if not roles.has("amendment") and row.has("corrects"): roles.amendment = i
		var rank := (9 if flash else 0) + (7 if focus else 0) + (12 if row.has("on_record") else 0)
		rank += (6 if row.get("tape", "") != "" else 0) + (4 if row.get("kind") in ["letter","case","civic"] else 0)
		if row.get("kind") == "advert": rank -= 5
		ranked.append({"i": i, "rank": rank - age / 24})
	if lead < 0 and incoming >= 0:
		# When an alert arrives during a regular story, keep that story
		# on either side of the interruption. Otherwise lead on the alert.
		lead = preceding if preceding >= 0 and preceding < incoming else incoming
	if lead < 0 and guide.live and rows.size() > 4:
		lead = int(roles.get("focus", rows.size() - 1))
		if cutoff - published(rows[lead]) > 18: lead = rows.size() - 1
	if lead >= 0: picked[lead] = true
	if incoming >= 0: picked[incoming] = true
	picked[rows.size() - 1] = true
	for index in roles.values():
		if picked.size() < limit: picked[index] = true
	ranked.sort_custom(_rank)
	var commercial := false
	var counts := {}
	for i in picked:
		if rows[i].get("kind") == "advert": commercial = true
		var title := str(rows[i].get("title", ""))
		counts[title] = int(counts.get(title, 0)) + 1
	for article in ranked:
		if picked.size() >= limit: break
		if picked.has(article.i): continue
		var title := str(rows[article.i].get("title", ""))
		if int(counts.get(title, 0)) >= 2 and title in ["LOCKDOWN","ANARCHY","NATION COLLAPSED","ECONOMY","REOPENED"]: continue
		if rows[article.i].get("kind") == "advert":
			if commercial: continue
			commercial = true
		picked[article.i] = true
		counts[title] = int(counts.get(title, 0)) + 1
	var order := picked.keys()
	order.sort()
	if lead >= 0:
		order.erase(lead)
		if incoming > lead:
			order.erase(incoming)
			order.push_front(incoming)
		order.push_front(lead)
	return order


## Explicit links win. Merely sharing a place never implies agreement,
## contradiction or causation. No lookup can cross the publication date.
static func comparison(rows: Array, index: int) -> Dictionary:
	if index <= 0: return {}
	var current: Dictionary = rows[index]
	for key in ["corrects", "disputes", "caused_by"]:
		if int(current.get(key, 0)) <= 0: continue
		for j in range(index - 1, -1, -1):
			if rows[j].get("event_id") == current[key]:
				return {"item": rows[j], "link": key}
		if key == "corrects": return {}
	var rid := str(current.get("region_id", ""))
	var local := -1
	for j in range(index - 1, -1, -1):
		var earlier: Dictionary = rows[j]
		if current.has("notice_key") and current.notice_key == earlier.get("notice_key"):
			return {"item": earlier, "link": "service"}
		if rid.is_empty() or earlier.get("region_id") != rid: continue
		if current.has("case_id") and current.case_id == earlier.get("case_id"):
			return {"item": earlier, "link": "case"}
		if current.has("chain") and current.chain == earlier.get("chain"):
			return {"item": earlier, "link": "bureau"}
		if published(current) - published(earlier) > 14 * 6: continue
		if local < 0 and earlier.get("kind") in ["civic","letter","case"] and earlier.get("source_id") != current.get("source_id"):
			local = j
	if local >= 0: return {"item":rows[local], "link":"region"}
	return {}

