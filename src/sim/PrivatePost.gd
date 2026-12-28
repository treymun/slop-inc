extends RefCounted

## Private, dated correspondence. A player may write back, ask a second
## person to look in, or let the envelope sit unopened. Losing a person
## closes their side of the thread, even if the world later recovers.
const File := preload("res://src/sim/CaseFile.gd")


static func _book(st: SimState) -> Dictionary:
	return File.source("correspondents").get(st.era_id, {})


static func _sunday(st: SimState, earliest: int) -> int:
	var date := st.date_parts(SimData.get_shared().balance, earliest)
	var seconds := Time.get_unix_time_from_datetime_dict({"year":date.year, "month":date.month, "day":date.day})
	var weekday := posmod(int(seconds / 86400) + 4, 7)
	return earliest + posmod(-weekday, 7)


static func start(st: SimState) -> void:
	var s: Dictionary = st.flavor.story
	var agenda := []
	for row in [[1,"first"], [9,"habit"], [26,"invite"], [48,"kept"], [73,"other"], [98,"wait"],
			[143,"return"], [180,"miss"], [211,"check"], [284,"long"], [362,"year"], [509,"second"],
			[694,"parcel"], [861,"postmark"], [1093,"anniversary"]]:
		var day := st.get_day() + int(row[0])
		agenda.append({"day":_sunday(st, day) if day > 1 else day, "key":row[1]})
	s["post"] = {"agenda":agenda, "invitation":"", "sent":{}, "until":-1, "from":0,
		"requested":0, "secondary":false, "question":{}, "last_tick":-1, "kept":false}
	s["last_contact"] = {}
	s["absence"] = {}


static func _question(st: SimState, key: String, cause: int) -> void:
	var mail: Dictionary = st.flavor.story.post
	var d: Dictionary = _book(st).questions[key]
	var next_day := _sunday(st, st.get_day() + 18)
	mail.invitation = key
	mail.from = cause
	mail.until = next_day * 6
	mail.question = {"id":key, "text":d.text, "choices":d.choices.duplicate(true),
		"deadline_tick":mail.until, "event_id":cause, "source":_book(st).primary}


static func invitation(st: SimState) -> Dictionary:
	if not File.active(st) or st.status != "ongoing":
		return {}
	return st.flavor.story.post.question.duplicate(true)


static func reply(e: SimEngine, index: int) -> bool:
	var st := e.state
	var q := invitation(st)
	if not File.writable(st) or q.is_empty() or index < 0 or index >= q.choices.size() or st.tick >= q.deadline_tick:
		return false
	var d := _book(st)
	var mail: Dictionary = st.flavor.story.post
	var answer: Dictionary = q.choices[index]
	var town := str(d.region_id)
	var mode := str(answer.id)
	var when := int(mail.until)
	var receipt := File.add(e, {"id":"reply_" + q.id, "kind":"outgoing", "title":answer.label,
		"text":answer.text, "region_id":town, "source":"Outgoing post", "effect":answer.effect,
		"stamp":"By " + File.stamp(st, when), "choice":answer.label, "choice_id":mode}, mail.from, true)
	mail.sent[q.id] = mode
	if mode == "forward":
		mail.secondary = true
	mail.invitation = ""
	mail.question = {}
	mail.until = -1
	mail.requested = receipt
	File.flag(st, ["mail/" + q.id + "/" + mode], receipt)
	File.action(st, "correspond", receipt, {"id":q.id, "region_id":town, "choice":answer.label, "index":index})
	return true


static func _leave(e: SimEngine, detail: String, root: int = 0) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	if not s.absence.is_empty():
		return
	var d := _book(st)
	var mail: Dictionary = s.post
	var last := int(s.last_contact.get("event_id", root))
	var title := str(d.missing)
	var text := detail
	if not s.last_contact.is_empty():
		text += " Last contact on %s." % str(s.last_contact.stamp)
	var id := File.add(e, {"id":"missing", "kind":"absence", "source":d.primary, "region_id":d.region_id,
		"title":title, "text":text, "stamp":d.medium}, last)
	s.absence = {"event_id":id, "tick":st.tick, "title":title, "text":text, "source":d.primary,
		"region_id":d.region_id, "last_tick":mail.last_tick}
	mail.agenda.clear()
	mail.invitation = ""
	mail.question = {}
	mail.until = -1
	File.flag(st, ["absence"], id)


static func _note(e: SimEngine, key: String, text: String, other: bool = false, extra: Dictionary = {}) -> int:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var d := _book(st)
	var mail: Dictionary = s.post
	var source := str(d.secondary if other else d.primary)
	var title := str(d.titles.get(key, d.subject))
	var cause := int(mail.requested) if mail.requested else int(s.last_contact.get("event_id", 0))
	var row := {"id":"letter_" + key, "kind":"letter", "region_id":d.region_id, "source":source,
		"title":title, "text":text, "stamp":d.other_medium if other else d.medium}
	row.merge(extra, true)
	var id := File.add(e, row, cause)
	mail.requested = 0
	s.letters += 1
	if not other:
		mail.last_tick = st.tick
		s.last_contact = {"event_id":id, "tick":st.tick, "stamp":File.stamp(st), "source":source,
			"title":title, "text":text, "region_id":d.region_id}
	return id


static func _beat(e: SimEngine, key: String) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var d := _book(st)
	var mail: Dictionary = s.post
	if not s.absence.is_empty():
		return
	var where := File.condition(st, d.region_id)
	if where == "lost":
		_leave(e, d.no_line)
		return
	if where == "dark" and not mail.secondary and key not in ["first", "habit", "invite"]:
		_leave(e, d.no_line)
		return
	var line: String = key
	var other := false
	var extra := {}
	match key:
		"kept":
			line = str(mail.sent.get("invite", "unsent"))
			if line == "forward":
				other = true
		"other":
			if not mail.secondary:
				return
			other = true
		"return":
			line = "arrange_" + str(mail.sent.get("wait", "unsent"))
			other = line == "arrange_forward"
		"miss":
			var condition := str(mail.sent.get("wait", "unsent"))
			if condition == "unsent" or (where != "open" and not mail.secondary):
				_leave(e, d.lapse, mail.from)
				return
			line = "miss_" + condition
			other = true
			mail.kept = true
			mail.secondary = true
		"check", "parcel":
			other = key == "parcel"
		"long", "postmark":
			if where != "open":
				other = true
				line = "dark_" + key
		"first":
			if d.has("audio") and s.id != "layover":
				extra = {"audio":d.audio, "transcript":d.transcript}
	# Contact under a failed link travels as a retained copy with a carrier.
	if where == "dark":
		extra["delivery"] = "carbon"
		extra["stamp"] = d.other_medium
	if key == "first" and s.id == "layover":
		line = "layover"
	var text := File.variant_text(st, d.lines[line])
	var cause := _note(e, key, text, other, extra)
	if d.questions.has(key):
		_question(st, key, cause)


static func day(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var mail: Dictionary = s.post
	if not s.absence.is_empty():
		return
	if mail.until >= 0 and st.tick >= mail.until:
		# Keep the unanswered envelope in Post. It records the deadline,
		# never a reply by the player or a sign of life from the family.
		var key := str(mail.invitation)
		var book := _book(st)
		var slip: Dictionary = book.questions[key].unanswered
		var filed := File.add(e, {"id":"unsent_" + key, "kind":"letter", "automatic":true,
			"source":book.subject, "region_id":book.region_id, "title":slip.title, "text":slip.text,
			"stamp":"No reply by " + File.stamp(st, mail.until)}, mail.from)
		mail.requested = filed
		File.flag(st, ["mail/" + key + "/unsent"], filed)
		mail.question = {}
		mail.invitation = ""
		mail.until = -1
	while not mail.agenda.is_empty() and int(mail.agenda[0].day) <= st.get_day():
		var note: Dictionary = mail.agenda.pop_front()
		_beat(e, note.key)


static func next_tick(st: SimState) -> int:
	var mail: Dictionary = st.flavor.story.post
	var t := 0x7fffffff
	if mail.until >= 0:
		t = mail.until
	if not mail.agenda.is_empty():
		t = mini(t, int(mail.agenda[0].day) * 6)
	return t


static func close(e: SimEngine, result: String) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var mail: Dictionary = s.post
	var d := _book(st)
	if s.letters <= 0:
		return
	if s.absence.is_empty() and (result == "victory" or not File.present(st, d.region_id)):
		_leave(e, d.no_line)
	var gone: bool = not s.absence.is_empty()
	var last: String = "silent" if gone else ("reopen" if result == "defeat_countermeasure" else "home")
	if not gone and (not mail.kept or result == "unfinished"):
		last = "early"
	var text := str(d.lines[last])
	if gone and mail.last_tick >= 0:
		text += " The last reply is dated %s." % File.stamp(st, mail.last_tick)
	s["postscript_home"] = {"id":"letter_end", "kind":"afterword", "title":d.missing if gone else d.subject,
		"text":text, "region_id":d.region_id, "source":d.primary, "stamp":"Personal effects", "absent":gone}
	File.add(e, s.postscript_home, int(s.absence.get("event_id", s.last_contact.get("event_id", 0))), true)
	mail.question = {}
	mail.invitation = ""
	mail.until = -1

