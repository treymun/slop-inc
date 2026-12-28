extends RefCounted

## Timed case files. Turns collect their posted receipts and commit local
## changes. Existing 7.x saves retain their schedule in StoryCampaign.gd.
const File := preload("res://src/sim/CaseFile.gd")
const Routes := preload("res://src/sim/CaseRoutes.gd")
const Desk := preload("res://src/sim/CaseDesk.gd")
const Post := preload("res://src/sim/PrivatePost.gd")
const Catalogue := preload("res://src/sim/CaseCatalogue.gd")
const Office := preload("res://src/sim/CivicOffice.gd")
const MAX_TICK := 0x7fffffff


static func attach(e: SimEngine, cfg: Dictionary) -> bool:
	var st := e.state
	if st.is_tutorial or st.flavor.has("story") or st.status != "ongoing":
		return false
	var id := str(cfg.get("story_id", "world"))
	if id.is_empty():
		id = "world"
	var volume := id if id != "world" else "service_" + st.era_id
	var row := Catalogue.listing(id)
	var community := id == "community"
	if not community and id != "world" and (row.is_empty() or row.era != st.era_id):
		return false
	var book: Dictionary = cfg.get("story_script", {}) if community else File.source(volume)
	if book.is_empty() or not book.has("nodes"):
		return false
	var observer := bool(cfg.get("case_observer", false)) or bool(cfg.get("observer", false))
	var s := {
		"edition":8, "id":id, "volume":volume, "title":book.title, "thread":book.thread, "history":[],
		"begin":st.get_day(), "visits":0, "next":"start", "due":st.get_day() + int(book.get("start", 0)),
		"pending":{}, "contracts":[], "ending":"", "ending_id":"", "unread":[], "watch":true, "letters":0,
		"observer":observer, "observed":observer, "spectator":bool(cfg.get("observer", false)), "abstentions":0, "answered":0,
		"objective":book.get("objective", ""), "facts":{}, "marks":{}, "wires":{}, "leads":[],
		"jobs":[], "table":{}, "cause":0, "locations":{}, "desk_log":[], "visits_by_id":{},
		"echo_due":-1, "earned":false, "completed":false, "secrets":[]
	}
	if community:
		s["script"] = book.duplicate(true)
	if id == "night_shift_alt":
		var carry := str(cfg.get("tape02", "key"))
		s["tape02"] = carry if carry in Catalogue.WARDS else "key"
		s.facts["carried/" + s.tape02] = 0
	st.flavor["story"] = s
	Post.start(st)
	_open(e)
	return true


static func observe(st: SimState, on: bool) -> void:
	if File.active(st) and st.status == "ongoing" and not st.flavor.story.get("spectator", false):
		st.flavor.story.observer = on
		if on:
			st.flavor.story.observed = true


static func _story_due(st: SimState) -> int:
	var s: Dictionary = st.flavor.story
	if not s.pending.is_empty():
		return int(s.pending.get("deadline_tick", MAX_TICK))
	if s.next != "":
		return int(s.due) * 6
	return int(s.echo_due) * 6 if s.echo_due >= 0 else MAX_TICK


static func next_tick(st: SimState) -> int:
	if not File.active(st) or st.status != "ongoing":
		return -1
	var t := mini(_story_due(st), mini(Routes.next_tick(st), Post.next_tick(st)))
	return t if t < MAX_TICK else -1


static func brief(st: SimState) -> Dictionary:
	if not File.active(st):
		return {}
	var s: Dictionary = st.flavor.story
	var pending: Dictionary = s.pending
	var lead := Routes.leads(st)
	var due := _story_due(st)
	var objective := str(pending.get("objective", s.objective))
	if objective.is_empty():
		objective = str(pending.get("question",pending.get("title",s.title)))
	if not lead.is_empty() and pending.is_empty():
		objective = str(lead[0].clue)
		due = int(lead[0].deadline_tick)
	if not s.post.question.is_empty() and pending.is_empty() and lead.is_empty():
		objective = str(s.post.question.text)
		due = int(s.post.until)
	if s.observer:
		objective = "Local decisions    /    " + str(pending.get("title",s.ending if s.completed else s.title))
		lead = []
	if st.status != "ongoing":
		due = MAX_TICK
		objective = str(s.ending)
	return {
		"title":s.title, "objective":objective, "pending":not pending.is_empty(),
		"due_tick":due if due < MAX_TICK else -1, "unread":s.unread.size(),
		"lead_region":str(lead[0].region_id) if not lead.is_empty() else "",
		"observer":s.observer, "deadline_tick":int(pending.get("deadline_tick", -1)),
		"private_post":not s.observer and not s.post.question.is_empty(), "case_id":s.id, "chapter":pending.get("title", "")
	}


static func _serve(st: SimState, task: Dictionary, cause: int, rid: String) -> void:
	if task.has("service"):
		var service: Dictionary = task.service
		File.stock(st, service.get("region_id", rid), service, cause)
	var cut: Dictionary = task.get("silence", {})
	if not cut.is_empty() and File.matches(st, cut.get("if", "")):
		var until := -1
		if cut.has("days"):
			until = st.tick + int(cut.days) * 6
		for id in cut.regions:
			Office.silence(st, id, str(cut.reason), cause, until)


static func _execute(e: SimEngine, spec: Dictionary, cause: int, rid: String, source: String) -> void:
	var st := e.state
	File.flag(st, spec.get("facts", []), cause)
	if spec.has("wire"):
		File.publish(e, spec.wire, cause, source)
	Routes.schedule(st, cause, spec)
	_serve(st, spec, cause, rid)
	for file in spec.get("files", []):
		Routes.deliver(e, File.variant_text(st, file), cause)
	for effect in spec.get("consequences", []):
		if File.matches(st, effect.get("if", "")):
			_execute(e, effect, cause, rid, source)


static func _options(st: SimState, offered: Array) -> Array:
	var out := []
	for j in offered.size():
		var item: Dictionary = offered[j]
		if not File.matches(st, item.get("if", "")):
			continue
		var choice := File.prepare(st, item)
		choice["id"] = str(item.get("id", j))
		choice["enabled"] = File.matches(st, item.get("requires", ""))
		choice["delay"] = maxi(0, int(choice.get("delay", 0)))
		out.append(choice)
	return out


static func _finalize(e: SimEngine, spec: Dictionary, entry: Dictionary) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	s.ending_id = entry.id
	s.ending = entry.title
	s.completed = true
	s.earned = s.answered > 0 and not s.observed and not s.get("last_auto", false) and s.id not in ["community", "world"]
	entry.kind = "ending"
	if not s.earned and s.id == "night_shift" and entry.id in ["original", "badge"]:
		entry.effect = "Filed by a local witness. The archive remains unchanged."
	var cause := File.add(e, entry, s.cause, true)
	s.cause = cause
	s.objective = entry.get("effect", "")
	if s.id == "community" and s.script.has("trail"):
		s["trail"] = s.script.trail.duplicate(true)
		s["trail_index"] = 0
	if s.id == "night_shift" and entry.id == "original":
		s["tape02"] = "reply" if File.matches(st, "verified_sound") else ("badge" if File.matches(st, "badge") else "key")
	if spec.has("afterword"):
		s.echo_due = st.get_day() + int(spec.get("after_days", 74))
	if not s.observer and not s.get("last_auto", false):
		s.pending = entry.duplicate(true)
		s.pending["event_id"] = cause
		s.pending["files"] = []
		s.pending["choices"] = []
	_execute(e, spec, cause, entry.region_id, entry.source)
	if not s.pending.is_empty():
		for paper in spec.get("files", []):
			var id := File.variant_text(st, paper)
			if s.facts.has("file/" + id):
				s.pending.files.append(id)


static func _open(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	if s.next == "" or s.due > st.get_day() or not s.pending.is_empty():
		return
	var book := File.archive(st)
	var id := str(s.next)
	var spec: Dictionary = book.nodes.get(id, {})
	if spec.is_empty():
		push_error("Missing chapter %s in %s" % [id, s.id])
		s.next = ""
		return
	var row := File.prepare(st, spec)
	var rid := str(row.get("region_id", st.starting_region_id))
	if not st.regions.has(rid):
		rid = st.starting_region_id
	var item := {
		"id":id, "kind":"decision", "title":row.title, "text":row.text, "thread":row.get("source", s.thread),
		"source":row.get("source", s.thread), "region_id":rid, "stamp":row.get("stamp", ""),
		"tape":row.get("tape", "") if s.id != "community" else "", "opened_tick":st.tick,
		"effect":row.get("effect", ""), "objective":row.get("objective", s.objective if s.visits == 0 else "")
	}
	if s.id in ["community","world"]:
		item.text = str(item.text).replace("{country}", e.data.news_name(rid)).replace("{name}", st.strain_name).replace("{day}", str(st.get_day())).replace("{reach}", str(st.regions_reached))
	s.next = ""
	if not row.has("choices"):
		_finalize(e, spec, item)
		return
	if s.id == "world":
		item.kind = "world"
	item["deadline_tick"] = (st.get_day() + maxi(1, int(row.get("window", 21)))) * 6
	item["default"] = int(row.get("default", 0))
	item["question"] = str(row.get("question", ""))
	item["act"] = str(row.get("act", ""))
	item["files"] = []
	item["event_id"] = File.add(e, item.merged({"id":"open_" + id, "kind":"briefing"}, true), s.cause, true)
	s.cause = item.event_id
	for page in row.get("files", []):
		var filename := File.variant_text(st, page)
		Routes.deliver(e, filename, item.event_id)
		if s.facts.has("file/" + filename):
			item.files.append(filename)
	if row.has("wire"):
		File.publish(e, row.wire, item.event_id, item.source)
	if row.has("service") or row.has("silence"):
		_serve(st, row, item.event_id, rid)
	Routes.schedule(st, item.event_id, row)
	item["choices"] = _options(st, row.choices)
	s.pending = item
	Desk.begin(s, row.get("desk", {}))
	e._emit({"type":"case_offer", "event_id":item.event_id, "region_id":rid,
		"id":id, "title":item.title, "deadline_tick":item.deadline_tick, "observer":s.observer})


static func refresh(st: SimState) -> void:
	var s: Dictionary = st.flavor.story
	var node: Dictionary = s.pending
	if node.is_empty() or node.kind == "ending":
		return
	node.choices = _options(st, File.archive(st).nodes.get(node.id, {}).get("choices", []))


static func _freeze(st: SimState, auto: bool) -> Dictionary:
	var s: Dictionary = st.flavor.story
	if auto or s.table.is_empty():
		return {}
	var table := Desk.read(st)
	if table.is_empty():
		return {}
	var receipt := {"mode":table.mode, "name":table.name, "reading":table.reading,
		"state":table.state.duplicate(), "moves":table.moves, "flags":table.flags.duplicate()}
	if table.has("ranges"):
		receipt["ranges"] = table.ranges.duplicate(true)
	return receipt


static func choose(e: SimEngine, index: int, auto: bool = false) -> Dictionary:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var node: Dictionary = s.pending
	if st.status != "ongoing" or node.is_empty() or node.kind == "ending" or (s.observer and not auto):
		return {}
	if index < 0 or index >= node.choices.size() or (not auto and st.tick >= int(node.deadline_tick)):
		return {}
	var option: Dictionary = node.choices[index]
	if not option.get("enabled", true) or not File.matches(st, option.get("requires", "")):
		return {}
	var table := _freeze(st, auto)
	var title := str(option.label)
	var effect := str(option.detail)
	if auto:
		# The desk is a working copy until the player submits it. Local
		# witnesses cannot release its contents or accept workshop rewards.
		var local := File.variant_text(st, option.get("local", ""))
		if s.id == "community":
			local = "The local account stands. No reward or contract was taken."
		if local.is_empty():
			local = "The decision was left to %s." % node.source
		effect = ("Observed local decision. " if s.observer else "Deadline passed. ") + local
	var row := {
		"id":node.id, "kind":node.kind, "title":node.title, "text":node.text, "source":node.source,
		"thread":node.thread, "stamp":node.stamp, "tape":node.tape, "choice":title,
		"choice_id":option.id, "effect":effect, "region_id":node.region_id, "automatic":auto,
		"actor":node.source if auto else "Player", "opened_tick":node.opened_tick,
		"desk":table, "deadline_tick":node.deadline_tick
	}
	if not auto:
		row["action_id"] = st.action_log.size() + 1
	var cause := File.add(e, row, node.event_id, not auto)
	if cause <= 0:
		return {}
	if not auto:
		File.action(st, "story", cause, {"id":node.id, "index":index, "choice":title, "choice_id":option.id,
			"effect":effect, "region_id":node.region_id, "tape":node.tape, "desk":table})
		s.answered += 1
	else:
		s.abstentions += 1
		File.flag(st, ["automatic/" + str(node.id)], cause)
	s.cause = cause
	s.last_auto = auto
	s.visits += 1
	s.visits_by_id[node.id] = cause
	File.flag(st, ["choice/" + str(option.id)], cause)
	if not table.is_empty():
		s.desk_log.append(table.merged({"event_id":cause, "id":node.id}))
		File.flag(st, table.flags, cause)
		for key in table.flags:
			File.flag(st, [str(node.id) + "/" + str(key)], cause)
	s.pending = {}
	s.table = {}
	_execute(e, option, cause, node.region_id, node.source)
	s.next = File.variant_text(st, option.get("next", ""))
	s.due = st.get_day() + int(option.delay)
	s.objective = File.variant_text(st, option.get("objective", option.detail))
	if auto and not option.has("objective"):
		s.objective = effect
	var entry := File.latest(st, node.id)
	_unlock(e)
	_open(e)
	return {"entry":entry, "option":option, "event_id":cause}


static func _unlock(e: SimEngine) -> void:
	var st := e.state
	if not File.writable(st):
		return
	var s: Dictionary = st.flavor.story
	var book := File.archive(st)
	for row in book.get("secrets", []):
		if row.id in s.secrets or not File.matches(st, row["if"]):
			continue
		var linked := int(s.facts.get(row.get("cause", ""), s.cause))
		if Routes.deliver(e, row.id, linked) > 0:
			s.secrets.append(row.id)


static func mark(e: SimEngine, doc: String, finding: String) -> bool:
	if not File.mark(e, doc, finding):
		return false
	_unlock(e)
	refresh(e.state)
	return true


static func day(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	Post.day(e)
	Routes.advance(e)
	_unlock(e)
	_open(e)
	if not s.pending.is_empty() and s.pending.kind != "ending":
		refresh(st)
		if st.tick >= int(s.pending.deadline_tick):
			var pick := clampi(int(s.pending.default), 0, s.pending.choices.size() - 1)
			if not s.pending.choices[pick].enabled:
				pick = 0
			choose(e, pick, true)
	if s.echo_due >= 0 and st.get_day() >= int(s.echo_due):
		var ending: Dictionary = File.archive(st).nodes.get(s.ending_id, {})
		var echo := File.variant_text(st, ending.get("afterword", ""))
		if not echo.is_empty():
			var last := {"id":"echo_" + str(s.ending_id), "kind":"afterword", "title":s.ending,
				"text":echo, "source":s.thread, "stamp":"Later filing"}
			s["later"] = File.add(e, last, s.cause)
		s.echo_due = -1


static func _sentence(line: String) -> String:
	var clean := line.strip_edges()
	if clean.is_empty() or clean.right(1) in [".", "?", "!", "…", "’", "”"]:
		return clean
	return clean + "."


static func close(e: SimEngine, outcome: String) -> void:
	var st := e.state
	# The six-year calendar stop shares a result code with deployment.
	# Only a real recovery can reopen the local office or bring a family home.
	if outcome == "defeat_countermeasure" and not st.research_deployed and st.get_day() >= 2200:
		outcome = "unfinished"
	var s: Dictionary = st.flavor.story
	var book := File.archive(st)
	var cause := int(s.cause)
	if not s.completed:
		s.ending_id = "cut"
		s.ending = str(book.get("interruption", "An unfinished account"))
		var interrupted := File.variant_text(st, book.get("cut", "A decision was still outstanding when the record closed."))
		var last: Dictionary = {}
		for row in s.history:
			if row.kind in ["decision", "world", "evidence", "hearing"]:
				last = row
		if not last.is_empty():
			var filed := str(last.choice if last.choice != "" else last.text)
			interrupted += "\n\n%s  /  %s\n%s" % [last.stamp, last.title, _sentence(filed)]
		if not s.pending.is_empty():
			interrupted += "\n\nUnanswered — " + _sentence(str(s.pending.title))
		if not s.jobs.is_empty():
			interrupted += " Undelivered copies remain in the outgoing tray."
		var item := {"id":"cut", "kind":"ending", "source":s.thread, "title":s.ending,
			"text":interrupted, "stamp":"Unfinished case"}
		s.cause = File.add(e, item, cause, true)
	else:
		var ending: Dictionary = book.nodes.get(s.ending_id, {})
		var fate := "silence" if outcome == "victory" else ("recovered" if outcome == "defeat_countermeasure" else "remaining")
		var closing := File.variant_text(st, ending.get(fate, book.get(fate, "")))
		if not closing.is_empty():
			var row := {"id":"last_" + str(s.ending_id), "source":s.thread, "kind":"afterword",
				"title":s.ending, "text":closing, "stamp":"Last account"}
			s["closing"] = File.add(e, row, cause, true)
	Post.close(e, outcome)
	s.pending = {}
	s.next = ""
	s.echo_due = -1
	s.table = {}
	s.jobs.clear()
	s.leads.clear()

