extends RefCounted

## Conflicting accounts remain open even after the principal case has ended.
## Pinning papers only changes the player's working copy. A filed comparison
## points back to both originals and gets a new dated receipt of its own.
const File := preload("res://src/sim/CaseFile.gd")
const Routes := preload("res://src/sim/CaseRoutes.gd")


static func available(st: SimState) -> Array:
	var result := []
	if not File.active(st) or st.flavor.story.id == "community":
		return result
	for task in File.archive(st).get("checks", []):
		if File.matches(st, task.get("if", "")):
			result.append(task.id)
	return result


static func _source(st: SimState, id: String) -> Dictionary:
	if id in available(st):
		for task in File.archive(st).checks:
			if task.id == id:
				return task
	return {}


static func unresolved(st: SimState) -> Array:
	var pending := []
	for id in available(st):
		if not File.matches(st, "checked/" + id):
			pending.append(id)
	return pending


static func _holder(st: SimState, id: String) -> Dictionary:
	return st.flavor.story.get("checks", {}).get(id, {})


static func _working(st: SimState, id: String) -> Dictionary:
	var s: Dictionary = st.flavor.story
	if not s.has("checks"):
		s["checks"] = {}
	if not s.checks.has(id):
		s.checks[id] = {"picked":[], "filed":false, "tries":0}
	return s.checks[id]


static func read(st: SimState, id: String) -> Dictionary:
	var task := _source(st, id)
	if task.is_empty():
		return {}
	var saved := _holder(st, id)
	var row := File.prepare(st, task)
	row["picked"] = saved.get("picked", []).map(func(index): return int(index))
	row["answer"] = row.answer.map(func(index): return int(index))
	row["filed"] = saved.get("filed", false)
	row["tries"] = int(saved.get("tries", 0))
	row["ready"] = false
	row["error"] = ""
	row["tested"] = saved.get("tested", false)
	row["result"] = {}
	if row.filed:
		row["route"] = str(saved.route)
		row["due_tick"] = int(saved.due_tick)
		row["result"] = File.latest(st, saved.paper)
	for j in task.items.size():
		var item: Dictionary = row.items[j]
		var exhibit := File.latest(st, item.file)
		item["source"] = exhibit
		item["index"] = j
		item["ready"] = not exhibit.is_empty() and File.matches(st, item.get("requires", ""))
		item["chosen"] = j in row.picked
		item["line"] = File.variant_text(st, item.line)
	if row.picked.size() == 2:
		row.ready = true
		for key in row.picked:
			if key not in row.answer:
				row.ready = false
				row.error = row.items[key].get("miss", "One more account is needed.")
				break
	return row


static func _active(st: SimState, row: Dictionary) -> bool:
	return File.writable(st) and not row.is_empty() and not row.filed


static func pin(st: SimState, id: String, index: int) -> bool:
	var row := read(st, id)
	if not _active(st, row) or index < 0 or index >= row.items.size() or not row.items[index].ready:
		return false
	var saved := _working(st, id)
	saved["tested"] = false
	if index in saved.picked:
		saved.picked.erase(index)
	else:
		# Like a comparison table with two spaces, the older exhibit is
		# returned to the file as soon as a third one is laid on the desk.
		if saved.picked.size() >= 2:
			saved.picked.pop_front()
		saved.picked.append(index)
	return true


static func test(st: SimState, id: String) -> bool:
	var row := read(st, id)
	if not _active(st, row) or row.picked.size() != 2 or row.tested:
		return false
	var saved := _working(st, id)
	saved.tries += 1
	saved["tested"] = true
	return true


static func send(e: SimEngine, id: String, release: bool) -> bool:
	var st := e.state
	var row := read(st, id)
	if not _active(st, row) or not row.ready or not row.tested:
		return false
	var route := "appeal" if release else "sealed"
	var request: Dictionary = row[route]
	var sources := []
	var pages := []
	for index in row.picked:
		var item: Dictionary = row.items[index]
		if not item.ready:
			return false
		sources.append(int(item.source.event_id))
		pages.append(item.file)
	e.last_events.clear()
	var ev := "cross_" + id
	var due := st.tick - st.tick % 6 + int(request.days) * 6
	var entry := {"id":ev, "kind":"evidence", "title":row.title, "text":row.resolved,
		"source":row.source, "region_id":row.region_id, "stamp":"Comparison",
		"choice":request.label, "effect":request.detail, "choice_id":route,
		"due_tick":due, "linked_events":sources, "action_id":st.action_log.size() + 1}
	var issued := File.add(e, entry, sources.max(), true)
	if issued <= 0:
		return false
	var saved := _working(st, id)
	saved.merge({"filed":true, "route":route, "paper":request.file, "pages":pages, "due_tick":due,
		"event_id":issued}, true)
	File.flag(st, ["checked/" + id, "checked/" + id + "/" + route], issued)
	File.action(st, "annotate", issued, {"id":ev, "choice_id":route, "choice":request.label,
		"region_id":row.region_id, "linked_events":sources})
	st.flavor.story.secrets.append(ev)
	if release:
		File.publish(e, request.wire, issued, row.source)
	if request.has("service"):
		File.stock(st, row.region_id, request.service, issued)
	Routes.schedule(st, issued, {"post":[{"days":request.days, "file":request.file}]})
	return true


static func followups(st: SimState, file_id: String) -> Array:
	var out := []
	for data in st.flavor.story.get("checks", {}).values():
		if file_id in data.get("pages", []):
			var revised := File.latest(st, data.paper)
			if not revised.is_empty():
				out.append(revised)
	return out

