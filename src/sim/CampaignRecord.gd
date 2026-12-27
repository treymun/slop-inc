extends RefCounted

## Event IDs are local to a campaign. A chapter keeps its immutable prefix.
## Never recycle these IDs when the 140-row ticker discards older headlines.
## Sources pass literal copy and stable identifiers. Presentation reads copies.
const VERSION := 1
const PRIVATE := "private"
const PUBLIC := "public"
const QUEUED := "queued"


static func _initialize(st: SimState) -> void:
	st.record = {"version": VERSION, "events": [], "pending": [], "places": {}, "stations": {}}


static func validate(record: Dictionary) -> Dictionary:
	if record.is_empty():
		return {"ok": true}
	if not _integer(record.get("version")) or record.version < 1:
		return {"ok": false, "error": "Invalid campaign record."}
	if record.version > VERSION:
		return {"ok": false, "state": "future", "error": "This campaign uses a newer record format."}
	if not record.get("events") is Array or not record.get("pending") is Array:
		return {"ok": false, "error": "Invalid campaign events."}
	var seq := 0
	for row in record.events:
		seq += 1
		if not row is Dictionary or row.get("event_id") != seq:
			return {"ok": false, "error": "A campaign event is missing."}
		if not _integer(row.get("occurred_tick")) or not _integer(row.get("published_tick")):
			return {"ok": false, "error": "Invalid report date."}
		if row.get("visibility") not in [PRIVATE, PUBLIC, QUEUED]:
			return {"ok": false, "error": "Invalid publication state."}
	for id in record.pending:
		if not _integer(id) or id < 1 or id > seq or record.events[int(id) - 1].visibility != QUEUED:
			return {"ok": false, "error": "Invalid scheduled dispatch."}
	for key in ["places", "stations"]:
		if not record.get(key) is Dictionary:
			return {"ok": false, "error": "Invalid world history."}
		for changes in record[key].values():
			if not changes is Array:
				return {"ok": false, "error": "Invalid local history."}
			for change in changes:
				if not change is Dictionary or not _integer(change.get("tick")) or not change.get("values") is Dictionary:
					return {"ok": false, "error": "Invalid local change."}
	return {"ok": true}


static func _integer(n: Variant) -> bool:
	return typeof(n) in [TYPE_FLOAT, TYPE_INT] and is_finite(float(n)) and int(n) == n


static func _find(st: SimState, id: int) -> Dictionary:
	var events: Array = st.record.get("events", [])
	if id < 1 or id > events.size():
		return {}
	return events[id - 1]


static func _insert(st: SimState, row: Dictionary) -> int:
	var rows: Array = st.record.events
	var id := rows.size() + 1
	var tick := int(row.get("tick", int(row.day) * 6 if row.has("day") else st.tick))
	var occurred := int(row.get("occurred_tick", tick))
	var published := int(row.get("published_tick", tick))
	var visibility := str(row.get("visibility", PUBLIC))
	if visibility == PRIVATE or published < 0:
		visibility = PRIVATE
		published = -1
	elif published > st.tick and row.has("published_tick") and not row.get("legacy", false):
		visibility = QUEUED
		st.record.pending.append(id)
	else:
		visibility = PUBLIC
	row["event_id"] = id
	row["occurred_tick"] = occurred
	row["published_tick"] = published
	row["visibility"] = visibility
	if not row.has("stamp") and not row.get("legacy", false):
		row["stamp"] = st.get_date_string(SimData.get_shared().balance, int(tick / 6))
	row.merge({"tick": tick, "day": int(tick / 6), "region_id": "", "title": "", "text": "",
		"kind": "dispatch", "era_id": st.era_id, "source_id": "unattributed", "reliability": "unknown"})
	rows.append(row)
	return id


## Authoring boundary. A delayed statement receives its ID immediately but is
## unavailable to the public until the engine reaches its actual filing tick.
static func append(st: SimState, fields: Dictionary) -> int:
	if fields.is_empty():
		return 0
	if st.record.is_empty():
		restore(st)
	for key in ["corrects", "caused_by"]:
		if fields.has(key) and (not _integer(fields[key]) or _find(st, int(fields[key])).is_empty()):
			return 0
	for key in ["tick", "day", "occurred_tick", "published_tick"]:
		if fields.has(key) and (not _integer(fields[key]) or fields[key] < (-1 if key == "published_tick" else 0)):
			return 0
	if fields.get("published_tick", st.tick) >= 0 and int(fields.get("occurred_tick", 0)) > int(fields.get("published_tick", st.tick)):
		return 0
	var row := fields.duplicate(true)
	row.erase("legacy")
	if row.has("published_tick") and int(row.published_tick) >= 0 and not row.has("tick"):
		row["tick"] = int(row.published_tick)
	var id := _insert(st, row)
	if row.visibility == PUBLIC and not _can_file(st, row):
		_withhold(row)
	return id


## Every action retains a stable inexpensive reference. Only meaningful
## choices require a full private record. Routine clicks stay in action_log.
static func log_action(st: SimState, action: Dictionary, keep: bool = true) -> int:
	var id := st.action_log.size() + 1
	action["action_id"] = id
	if keep and not action.has("event_id"):
		var copy := action.duplicate(true)
		copy.merge({"kind": "action", "visibility": PRIVATE, "source_id": "player"})
		action["event_id"] = append(st, copy)
	st.action_log.append(action)
	return id


## Engine headlines receive late tag/fold metadata inside the same tick.
## Keep this one dictionary shared with the ticker while the engine emits it.
static func bind_wire(st: SimState, entry: Dictionary, source_event: int = 0) -> void:
	if st.record.is_empty():
		restore(st)
	var original := _find(st, source_event)
	if not original.is_empty():
		entry["event_id"] = source_event
		original["wire_title"] = entry.get("title", "")
		original["wire_text"] = entry.get("text", "")
		return
	entry["source_id"] = "wire"
	_insert(st, entry)


static func _can_file(st: SimState, row: Dictionary) -> bool:
	var source := str(row.get("station_id", ""))
	if source.is_empty():
		return not row.get("live", false) or st.status != "victory"
	var desk := station(st, source, int(row.published_tick))
	return desk.get("on_air", true) and (not row.get("outside", false) or desk.get("outside_live", true))


static func _withhold(row: Dictionary) -> void:
	row["visibility"] = PRIVATE
	row["scheduled_tick"] = row.published_tick
	row["published_tick"] = -1
	row["withheld"] = true


## Called once by the simulation. Replaying the broadcast cannot trigger it.
static func release_due(st: SimState) -> Array:
	var ids: Array = st.record.get("pending", [])
	if ids.is_empty():
		return []
	var due := []
	var later := []
	for id in ids:
		var row := _find(st, id)
		if int(row.published_tick) > st.tick:
			later.append(id)
		elif _can_file(st, row):
			row["visibility"] = PUBLIC
			due.append(row.duplicate(true))
		else:
			_withhold(row)
	st.record.pending = later
	due.sort_custom(_by_publication)
	return due


## Seal scheduled live activity at the end. Existing recorded material remains
## available, including an earlier programme from a now-silent transmitter.
static func close(st: SimState) -> void:
	if st.record.is_empty():
		restore(st)
	for id in st.record.pending:
		_withhold(_find(st, id))
	st.record.pending.clear()
	st.record["closed_tick"] = st.tick
	if st.status == "victory":
		st.record["silence_tick"] = st.tick


static func get_event(st: SimState, id: int, include_private: bool = false) -> Dictionary:
	var row := _find(st, id)
	if row.is_empty() or row.visibility == QUEUED or (row.visibility == PRIVATE and not include_private):
		return {}
	return row.duplicate(true)


static func _by_publication(a: Dictionary, b: Dictionary) -> bool:
	var ta := int(a.published_tick) if a.published_tick >= 0 else int(a.occurred_tick)
	var tb := int(b.published_tick) if b.published_tick >= 0 else int(b.occurred_tick)
	return a.event_id < b.event_id if ta == tb else ta < tb


static func _by_occurrence(a: Dictionary, b: Dictionary) -> bool:
	return a.event_id < b.event_id if a.occurred_tick == b.occurred_tick else a.occurred_tick < b.occurred_tick


static func reports(st: SimState, query: Dictionary = {}) -> Array:
	if st.record.is_empty():
		# In-memory older callers can query a world before it has been migrated.
		return legacy_reports(st).duplicate(true)
	var ordered := []
	var private_access := bool(query.get("include_private", false))
	var through := int(query.get("through_tick", 0x7fffffff))
	var filters := []
	for key in ["region_id", "source_id", "station_id", "kind", "tape", "event_key", "caused_by", "corrects"]:
		if query.has(key):
			filters.append(key)
	for item in st.record.events:
		if item.visibility == QUEUED or (item.visibility == PRIVATE and not private_access):
			continue
		if (item.published_tick if item.published_tick >= 0 else item.occurred_tick) > through:
			continue
		var hit := true
		for key in filters:
			if item.get(key) != query[key]:
				hit = false
				break
		if hit:
			ordered.append(item.duplicate(true))
	ordered.sort_custom(_by_occurrence if query.get("order") == "occurred" else _by_publication)
	return ordered


static func attach_media(st: SimState, event_id: int, tape: String, cue: Dictionary = {}) -> bool:
	var row := _find(st, event_id)
	if row.is_empty() or tape.is_empty() or (not str(row.get("tape", "")).is_empty() and row.tape != tape):
		return false
	row["tape"] = tape
	if not cue.is_empty():
		row["cue"] = cue.duplicate(true)
	return true


static func _change(st: SimState, key: String, name: String, values: Dictionary, cause: int) -> bool:
	if st.record.is_empty():
		restore(st)
	if name == "" or values.is_empty() or (cause != 0 and _find(st, cause).is_empty()):
		return false
	var changes: Dictionary = st.record[key]
	if not changes.has(name):
		changes[name] = []
	changes[name].append({"tick": st.tick, "values": values.duplicate(true), "event_id": cause})
	return true


static func _at(st: SimState, key: String, name: String, tick: int) -> Dictionary:
	var state := {}
	for row in st.record.get(key, {}).get(name, []):
		if row.tick > tick:
			break
		state.merge(row.values.duplicate(true), true)
		state["last_tick"] = row.tick
		state["event_id"] = row.event_id
	return state


static func change_place(st: SimState, rid: String, values: Dictionary, cause: int = 0) -> bool:
	return st.regions.has(rid) and _change(st, "places", rid, values, cause)


static func change_station(st: SimState, id: String, values: Dictionary, cause: int = 0) -> bool:
	return _change(st, "stations", id, values, cause)


static func place(st: SimState, rid: String, at_tick: int = -1) -> Dictionary:
	return _at(st, "places", rid, st.tick if at_tick < 0 else at_tick)


static func station(st: SimState, id: String, at_tick: int = -1) -> Dictionary:
	var tick := st.tick if at_tick < 0 else at_tick
	var state := _at(st, "stations", id, tick)
	if state.has("offline_until"):
		var end := int(state.offline_until)
		if end < 0 or tick < end:
			state["on_air"] = false
			state["outside_live"] = false
			state["silenced"] = true
		else:
			state.erase("silence_reason")
			state.erase("offline_until")
	if tick >= int(st.record.get("silence_tick", 0x7fffffff)):
		state["on_air"] = false
		state["outside_live"] = false
	return state


static func news_key(item: Dictionary) -> String:
	return "%d|%s|%s|%s|%s" % [int(item.get("tick", item.get("day", 0) * 6)), item.get("title", ""),
		item.get("region_id", ""), item.get("text", ""), item.get("id", "")]


## One migration of a v6/v7 campaign. No retroactive events, voices or
## invented dates. Original publications remain verbatim.
static func restore(st: SimState) -> void:
	if not st.record.is_empty():
		return
	var legacy := legacy_reports(st)
	_initialize(st)
	var references := {}
	for source in legacy:
		var row: Dictionary = source.duplicate(true)
		row["legacy"] = true
		var id := _insert(st, row)
		var key := news_key(source)
		references[key] = id if not references.has(key) else 0
	var archive: Dictionary = st.flavor.get("archive", {})
	for rows in [st.event_log, st.flavor.get("story", {}).get("history", []), st.flavor.get("footage", {}).values()]:
		for item in rows:
			var id := int(references.get(news_key(item), 0))
			if id > 0:
				item["event_id"] = id
	if archive.has("reports"):
		archive.reports = []
	if st.status != "ongoing":
		close(st)


## Compatibility with callers which handed the code an already-built
## journal entry or acquired a clip after the original dispatch.
static func sync_sources(st: SimState) -> void:
	restore(st)
	for row in st.flavor.get("story", {}).get("history", []):
		if not row.has("event_id"):
			row["event_id"] = append(st, row)
	for clip in st.flavor.get("footage", {}).values():
		if clip.get("tape", "") == "":
			continue
		var id := int(clip.get("event_id", 0))
		if id == 0:
			var key := news_key(clip)
			for event in st.record.events:
				if news_key(event) == key:
					id = event.event_id
					break
			if id == 0:
				id = append(st, clip)
			clip["event_id"] = id
		attach_media(st, id, clip.tape)


static func legacy_reports(st: SimState) -> Array:
	var reports: Array = st.flavor.get("archive", {}).get("reports", [])
	var merged := reports.duplicate()
	var keys := {}
	for i in merged.size():
		keys[news_key(merged[i])] = i
	for source in [st.event_log, st.flavor.get("story", {}).get("history", []), st.flavor.get("footage", {}).values()]:
		for item in source:
			if item.get("tag") == "story":
				continue
			var key := news_key(item)
			if not keys.has(key):
				keys[key] = merged.size()
				merged.append(item)
			elif item.get("tape", "") != "":
				# Footage may arrive after the headline. Pair only an exact report,
				# without changing the player's save or borrowing another day's film.
				var index: int = keys[key]
				var enriched: Dictionary = merged[index].duplicate()
				enriched.merge(item)
				enriched.tape = item.tape
				merged[index] = enriched
	# Several choices can be made on the same tick. Keep their original order.
	var by_tick := {}
	for item in merged:
		var tick := int(item.get("tick", item.get("day", 0) * 6))
		if not by_tick.has(tick):
			by_tick[tick] = []
		by_tick[tick].append(item)
	var ticks := by_tick.keys()
	ticks.sort()
	var ordered := []
	for tick in ticks:
		ordered.append_array(by_tick[tick])
	return ordered

