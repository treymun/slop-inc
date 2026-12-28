extends RefCounted

## A lead is a requestable trip. A receipt can arrive intact, via carbon
## copy, or as a missed appointment. Only delivered pages enter the file.
const File := preload("res://src/sim/CaseFile.gd")
const Office := preload("res://src/sim/CivicOffice.gd")


static func _fields(d: Dictionary, fields: Array) -> Dictionary:
	var out := {}
	for key in fields:
		if d.has(key):
			out[key] = d[key]
	return out


static func leads(st: SimState) -> Array:
	var out := []
	if not File.active(st):
		return out
	for task in st.flavor.story.leads:
		if task.get("sent", false):
			continue
		var request := _fields(task, ["id", "region_id", "title", "clue", "deadline_tick", "days", "source", "mode"])
		request["condition"] = File.condition(st, task.region_id)
		request["remaining"] = maxi(0, ceili((int(task.deadline_tick) - st.tick) / 6.0))
		out.append(request)
	return out


static func _due(st: SimState, after: int) -> int:
	return (st.get_day() + maxi(1, after)) * 6


## A receipt can land after the next chapter has already opened. The
## sender still gets a dated page, but it mustn't displace a newer task.
static func _focus(st: SimState, lead: String, line: String) -> void:
	var s: Dictionary = st.flavor.story
	if s.completed or not s.pending.is_empty() or line.is_empty():
		return
	if s.facts.get("lead/" + lead, -1) == s.cause:
		s.objective = line


static func _filed(st: SimState, lead: String, paper: String, id: int) -> void:
	st.flavor.story.facts["answered/" + lead] = id
	var doc: Dictionary = File.archive(st).documents[paper]
	var line := File.variant_text(st, doc.get("follow", ""))
	if line.is_empty():
		line = "Read “%s” in the file." % File.latest(st, paper).title
	_focus(st, lead, line)


static func schedule(st: SimState, cause: int, spec: Dictionary) -> void:
	var s: Dictionary = st.flavor.story
	var book := File.archive(st)
	for id in spec.get("leads", []):
		if s.facts.has("lead/" + id) or not book.get("leads", {}).has(id):
			continue
		var task: Dictionary = book.leads[id].duplicate(true)
		if not File.matches(st, task.get("if", "")):
			continue
		if not st.regions.has(task.region_id):
			continue
		task["id"] = id
		task["sent"] = false
		task["cause"] = cause
		task["deadline_tick"] = _due(st, int(task.window))
		task["clue"] = File.variant_text(st, task.clue)
		s.leads.append(task)
		s.facts["lead/" + id] = cause
	for receipt in spec.get("post", []):
		if not File.matches(st, receipt.get("if", "")):
			continue
		var job: Dictionary = receipt.duplicate(true)
		job["due_tick"] = _due(st, int(receipt.days))
		job["cause"] = cause
		job["ordered_tick"] = st.tick
		s.jobs.append(job)


static func request(e: SimEngine, rid: String, key: String = "") -> bool:
	var st := e.state
	if not File.writable(st):
		return false
	var s: Dictionary = st.flavor.story
	for task in s.leads:
		if task.sent or task.region_id != rid or (key != "" and task.id != key):
			continue
		if st.tick >= int(task.deadline_tick):
			continue
		e.last_events.clear()
		var due := _due(st, int(task.days))
		var method := File.condition(st, rid)
		var text := "A copy has been requested. The reply is due on %s." % File.stamp(st, due)
		if method != "open":
			text = "The direct line is out. The duplicate register will be searched by %s." % File.stamp(st, due)
		var event := File.add(e, {"id":"ask_" + task.id, "kind":"enquiry", "region_id":rid,
			"title":task.title, "source":task.source, "text":text, "due_tick":due}, task.cause, true)
		task.sent = true
		var job := _fields(task, ["region_id", "source", "title", "file", "dark", "via", "shield", "route"])
		job.merge({"lead":task.id, "due_tick":due, "ordered_tick":st.tick,
			"cause":event, "condition":method})
		s.jobs.append(job)
		File.action(st, "investigate", event, {"id":task.id, "region_id":rid})
		File.flag(st, ["sent/" + task.id], event)
		_focus(st, str(task.id), text)
		return true
	return false


static func _route_closed(st: SimState, id: String) -> bool:
	if id != "" and Office.enabled(st):
		for route in Office.routes(st):
			if route.id == id:
				return not route.open
	return false


static func _proof(st: SimState, rid: String) -> int:
	for row in Office.evidence(st):
		if row.region_id == rid:
			return int(row.event_id)
	return 0


static func deliver(e: SimEngine, file_id: String, cause: int, meta: Dictionary = {}) -> int:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var docs: Dictionary = File.archive(st).get("documents", {})
	if file_id.is_empty() or not docs.has(file_id) or s.facts.has("file/" + file_id):
		return 0
	var source: Dictionary = docs[file_id]
	if not File.matches(st, source.get("if", "")):
		return 0
	var record := _fields(source, ["title", "source", "text", "stamp", "region_id", "kind", "audio",
		"transcript", "tape", "captions", "marks", "compare", "note", "add", "form", "labels", "ink"])
	record["id"] = file_id
	record.merge(meta)
	var id := File.add(e, record, cause)
	if id <= 0:
		return 0
	File.flag(st, ["file/" + file_id], id)
	File.flag(st, source.get("facts", []), id)
	if source.has("wire"):
		File.publish(e, source.wire, id, source.source)
	if source.has("silence"):
		for rid in source.silence.regions:
			Office.silence(st, rid, str(source.silence.reason), id, st.tick + int(source.silence.days) * 6)
	if source.has("service"):
		File.stock(st, source.get("region_id", st.starting_region_id), source.service, id)
	schedule(st, id, source)
	return id


static func _receipt(e: SimEngine, job: Dictionary) -> void:
	var st := e.state
	var paper := File.variant_text(st, job.file)
	var meta := {"ordered_tick":job.ordered_tick}
	var route := str(job.get("route", ""))
	var rid := str(job.get("region_id", ""))
	var via := "direct"
	if rid != "" and (File.condition(st, rid) != "open" or _route_closed(st, route) or job.get("condition", "") != "open" and job.has("lead")):
		via = "carbon"
		var proof := _proof(st, rid)
		var kept := job.has("shield") and File.matches(st, job.shield)
		if job.has("via") and (kept or proof > 0):
			paper = str(job.via)
			via = "redirected"
			if proof > 0:
				meta["proof_event"] = proof
				File.flag(st, ["office/" + rid], proof)
		elif job.has("dark"):
			paper = str(job.dark)
		if job.has("lead"):
			File.flag(st, ["diverted/" + str(job.lead)], int(job.cause))
	meta["delivery"] = via
	var id := deliver(e, paper, job.cause, meta)
	if job.has("lead") and id > 0:
		File.flag(st, ["landed/" + str(job.lead)], id)
		_filed(st, str(job.lead), paper, id)


static func advance(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var ready := []
	var later := []
	for job in s.jobs:
		if int(job.due_tick) <= st.tick:
			ready.append(job)
		else:
			later.append(job)
	s.jobs = later
	for job in ready:
		_receipt(e, job)
	var passed := []
	var open := []
	for task in s.leads:
		if task.sent:
			continue
		if int(task.deadline_tick) <= st.tick:
			passed.append(task)
		else:
			open.append(task)
	s.leads = open
	for task in passed:
		File.flag(st, ["missed/" + str(task.id)], task.cause)
		var event := deliver(e, str(task.missed), task.cause, {"delivery":"missed"})
		if event > 0:
			_filed(st, str(task.id), str(task.missed), event)


static func next_tick(st: SimState) -> int:
	var s: Dictionary = st.flavor.story
	var t := 0x7fffffff
	for job in s.jobs:
		t = mini(t, job.due_tick)
	for task in s.leads:
		if not task.sent:
			t = mini(t, task.deadline_tick)
	return t

