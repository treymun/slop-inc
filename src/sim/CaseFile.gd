extends RefCounted

## One saved reading copy per receipt. Private evidence and the version a
## newspaper actually ran have distinct event IDs. A replay never grants a
## finding, airs a private statement or retrospectively edits a witness.
const Record := preload("res://src/sim/CampaignRecord.gd")
const Office := preload("res://src/sim/CivicOffice.gd")
const Catalogue := preload("res://src/sim/CaseCatalogue.gd")
const ROOT := "res://data/events/cases/"
static var _books: Dictionary = {}


static func active(st: SimState) -> bool:
	return st != null and st.has_live_story() and st.flavor.story.get("edition", 0) == 8


static func writable(st: SimState) -> bool:
	return active(st) and st.status == "ongoing" and not st.flavor.story.get("observer", false)


static func source(id: String) -> Dictionary:
	if not _books.has(id):
		var path := ROOT + id + ".json"
		if not FileAccess.file_exists(path):
			return {}
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if data is Dictionary:
			_books[id] = data
	return _books.get(id, {})


static func archive(st: SimState) -> Dictionary:
	if not active(st):
		return {}
	var s: Dictionary = st.flavor.story
	return s.script if s.has("script") else source(s.volume)


static func present(st: SimState, rid: String) -> bool:
	var area: Dictionary = st.regions.get(rid, {})
	if area.is_empty() or st.status == "victory":
		return false
	return float(area.get("unexposed", 0)) + float(area.get("active", 0)) + float(area.get("recovered", 0)) >= 1.0


static func condition(st: SimState, rid: String) -> String:
	if not present(st, rid):
		return "lost"
	var site := Office.place(st, rid)
	if site.get("lost", false):
		return "lost"
	if not site.get("on_air", true) or not site.get("power", true) or not site.get("open", true):
		return "dark"
	var area: Dictionary = st.regions.get(rid, {})
	if float(area.get("collapsed", 0)) >= 0.2 * maxf(1.0, float(area.get("pop", 1))):
		return "dark"
	return "open"


## Predicates on evidence, approaches or location, never executable text.
## '+' is all, '|' any, '!' excludes. Facts are saved with their source ID.
static func matches(st: SimState, clause: String = "") -> bool:
	if clause.is_empty():
		return true
	var facts: Dictionary = st.flavor.story.facts
	for alternative in clause.split("|", false):
		var ok := true
		for literal in alternative.split("+", false):
			var key: String = literal.trim_prefix("!")
			var hit := facts.has(key)
			if key.begins_with("open/"):
				hit = condition(st, key.substr(5)) == "open"
			elif key.begins_with("lost/"):
				hit = condition(st, key.substr(5)) == "lost"
			if hit == literal.begins_with("!"):
				ok = false
				break
		if ok:
			return true
	return false


static func variant_text(st: SimState, value: Variant) -> String:
	if value is Array:
		for part in value:
			if part is String:
				return part
			if matches(st, str(part.get("if", ""))):
				return str(part.value)
		return ""
	return str(value)


static func stamp(st: SimState, tick: int = -1) -> String:
	return st.get_date_string(SimData.get_shared().balance, int(tick / 6) if tick >= 0 else -1)


static func events(st: SimState, id: String) -> Array:
	var out := []
	for row in st.flavor.get("story", {}).get("history", []):
		if row.get("id") == id:
			out.append(row)
	return out


static func latest(st: SimState, id: String) -> Dictionary:
	var history: Array = st.flavor.get("story", {}).get("history", [])
	for i in range(history.size() - 1, -1, -1):
		if history[i].id == id:
			return history[i]
	return {}


static func prepare(st: SimState, d: Dictionary) -> Dictionary:
	var out := d.duplicate(true)
	for key in ["title", "text", "stamp", "source", "detail", "effect", "objective", "label", "note", "question", "transcript", "credit"]:
		if out.has(key):
			out[key] = variant_text(st, out[key])
	for paragraph in out.get("add", []):
		if matches(st, str(paragraph.get("if", ""))):
			out["text"] = str(out.get("text", "")) + "\n\n" + str(paragraph.text)
	out.erase("add")
	return out


static func add(e: SimEngine, item: Dictionary, cause: int = 0, silent: bool = false) -> int:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var row := prepare(st, item)
	var name := str(row.get("source", s.thread))
	var kind := str(row.get("kind", "hearing"))
	var stamp_line := str(row.get("stamp", ""))
	var rid := str(row.get("region_id", st.starting_region_id))
	if not st.regions.has(rid):
		rid = st.starting_region_id
	row.merge({
		"kind": kind, "thread": name, "source": name, "visibility": "private",
		"choice": "", "effect": "", "tape": "", "case_id": s.id,
		"tag": "letter" if kind in ["letter", "absence"] else "dispatch",
		"source_id": str(s.id) + "/" + name, "event_key": str(s.id) + "/" + str(row.id),
		"day": st.get_day(), "tick": st.tick, "occurred_tick": st.tick, "title": s.title, "text": ""
	})
	row["region_id"] = rid
	row["stamp"] = stamp(st)
	row["provenance"] = stamp_line
	row["received_tick"] = st.tick
	row["visibility"] = "private"
	if cause > 0:
		row["caused_by"] = cause
	var id := Record.append(st, row)
	if id <= 0:
		push_error("Invalid filing in %s / %s" % [s.id, row.id])
		return 0
	row["event_id"] = id
	s.history.append(row)
	if not silent:
		s.unread.append(id)
		if bool(s.watch) or kind not in ["letter", "absence"]:
			e._emit({"type":"case_delivery", "event_id":id, "story_kind":kind, "region_id":rid, "title":row.title})
	return id


static func publish(e: SimEngine, statement: Dictionary, cause: int, _private_source: String) -> int:
	var st := e.state
	var row := prepare(st, statement)
	if not matches(st, row.get("if", "")):
		return 0
	var rid := str(row.get("region_id", st.starting_region_id))
	if not st.regions.has(rid):
		rid = st.starting_region_id
	var place := Office.place(st, rid)
	var fallback := "Regional wire" if st.era_id == "e1919" else ("Cable desk" if st.era_id == "e2019" else "Regional desk")
	# A public byline must be named explicitly. Never inherit the owner of a private file.
	var speaker := str(row.get("source", fallback))
	var kind := str(row.get("kind", "case"))
	var id := str(st.flavor.story.id) + "/" + str(row.get("id", cause))
	var printable := {
		"kind":kind, "tag":"case", "region_id":rid, "source_id":str(st.flavor.story.id) + "/" + speaker,
		"source":speaker, "thread":speaker, "event_key":id, "title":row.title, "text":row.text,
		"caused_by":cause, "case_id":st.flavor.story.id, "live":false, "reliability":"attributed"
	}
	if row.get("live", false) and condition(st, rid) == "open":
		printable.live = true
		if place.has("station_id"):
			printable["station_id"] = place.station_id
	elif row.get("live", false):
		return 0
	if row.has("corrects"):
		var first := int(st.flavor.story.wires.get(str(row.corrects), 0))
		if first > 0:
			printable["corrects"] = first
	var published := e.post_report(printable)
	if published > 0:
		st.flavor.story.wires[str(row.get("id", cause))] = published
	return published


static func action(st: SimState, kind: String, event_id: int, note: Dictionary = {}) -> void:
	var row := {"tick": st.tick, "action":kind, "event_id":event_id, "story_id":st.flavor.story.id}
	row.merge(note)
	Record.log_action(st, row)


static func mark(e: SimEngine, file_id: String, mark_id: String) -> bool:
	var st := e.state
	if not writable(st) or mark_id.is_empty():
		return false
	var doc := latest(st, file_id)
	if doc.is_empty():
		return false
	var s: Dictionary = st.flavor.story
	var key := file_id + "/" + mark_id
	if s.marks.has(key):
		return false
	for m in doc.get("marks", []):
		if m.id != mark_id or not matches(st, m.get("if", "")):
			continue
		var reading := {"id":"mark_" + key, "kind":"evidence", "title":m.title, "text":m.get("finding", m.text),
			"region_id":doc.region_id, "stamp":doc.title, "mark":key, "source":"Reading copy", "tape":doc.tape,
			"cue":{"at":m.get("at",0), "mark_id":mark_id}}
		var id := add(e, reading, doc.event_id, true)
		if id <= 0:
			return false
		s.marks[key] = id
		s.facts[mark_id] = id
		action(st, "annotate", id, {"id":key, "region_id":doc.region_id, "tape":doc.tape})
		return true
	return false


static func flag(st: SimState, names: Array, id: int) -> void:
	for name in names:
		if not st.flavor.story.facts.has(name):
			st.flavor.story.facts[name] = id


static func stock(st: SimState, rid: String, service: Dictionary, cause: int) -> void:
	if service.is_empty() or not st.regions.has(rid):
		return
	var filing := {"case_id":st.flavor.story.id, "case_service":variant_text(st, service.title),
		"case_access":variant_text(st, service.text), "case_event":cause}
	Record.change_place(st, rid, filing, cause)
	st.flavor.story.locations[rid] = filing

