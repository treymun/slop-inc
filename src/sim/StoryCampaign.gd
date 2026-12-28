extends RefCounted

## All pending transmissions and community scripts travel with the save.
const PATH := "res://data/events/story_campaigns.json"
const Record := preload("res://src/sim/CampaignRecord.gd")
const Cases := preload("res://src/sim/CaseArc.gd")
static var _book: Dictionary = {}


static func book() -> Dictionary:
	if _book.is_empty():
		var doc: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if doc is Dictionary:
			_book = doc
	return _book


static func attach(e: SimEngine, cfg: Dictionary) -> void:
	var st := e.state
	if bool(cfg.get("cases", cfg.get("civic", false))) and Cases.attach(e, cfg):
		return
	var id := str(cfg.get("story_id", ""))
	if id == "" or st.is_tutorial or st.flavor.has("story") or st.status != "ongoing":
		return
	var data: Dictionary = book().get("campaigns", {}).get(id, {})
	if id == "community":
		data = cfg.get("story_script", {})
	if data.is_empty() and id != "world":
		return
	var s := {
		"id": id, "title": str(data.get("title", "World service")), "history": [],
		"thread": str(data.get("thread", "")), "ending": "", "ending_id": "",
		"next": "start" if not data.is_empty() else "", "due": st.get_day(),
		"begin": st.get_day(), "world_stage": 0, "letters": 0, "watch": true,
		"contracts": [], "pending": {}, "visits": 0,
	}
	if id == "community":
		s["script"] = data.duplicate(true)
	st.flavor["story"] = s
	if not data.is_empty():
		_advance(e)


static func brief(st: SimState) -> Dictionary:
	if not st.has_live_story():
		return {}
	if Cases.File.active(st):
		return Cases.brief(st)
	var old: Dictionary = st.flavor.get("story", {})
	if old.is_empty():
		return {}
	return {"title":old.title, "objective":str(pending(st).get("title", "")), "pending":not pending(st).is_empty(),
		"due_tick":-1, "unread":0, "lead_region":clue(st).get("region_id", ""), "observer":false, "deadline_tick":-1}


static func next_tick(st: SimState) -> int:
	return Cases.next_tick(st)


static func observe(st: SimState, enabled: bool) -> void:
	Cases.observe(st, enabled)


static func observing(st: SimState) -> bool:
	return st.flavor.get("story", {}).get("observer", false)


static func _format(e: SimEngine, t: String, rid: String) -> String:
	return t.replace("{country}", e.data.news_name(rid)).replace("{name}", e.state.strain_name).replace("{reach}", str(e.state.regions_reached)).replace("{day}", str(e.state.get_day()))


static func _stage(e: SimEngine, source: Dictionary, id: String, thread: String, kind: String) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	var node := source.duplicate(true)
	var rid := str(node.get("region_id", st.starting_region_id))
	if not st.regions.has(rid):
		rid = st.starting_region_id
	node["region_id"] = rid
	node["id"] = id
	node["kind"] = kind
	node["thread"] = thread
	node["title"] = _format(e, str(node["title"]), rid)
	node["text"] = _format(e, str(node["text"]), rid)
	s["pending"] = node


static func _advance(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	var id := str(s["next"])
	if id == "" or st.get_day() < int(s["due"]) or not (s["pending"] as Dictionary).is_empty():
		return
	var data: Dictionary = s.get("script", book().get("campaigns", {}).get(str(s["id"]), {}))
	var node: Dictionary = data.get("nodes", {}).get(id, {})
	s["next"] = ""
	if node.is_empty():
		return
	var ending := not node.has("choices")
	_stage(e, node, id, str(s["thread"]), "ending" if ending else "decision")
	if ending:
		s["ending"] = s["pending"]["title"]
		s["ending_id"] = id
		_record(e, s["pending"], "", str(node.get("effect", "")))
		if data.has("trail"):
			s["trail"] = data.trail.duplicate(true)
			s["trail_index"] = 0
			if node.has("postscript"):
				s["postscript"] = node.postscript


static func pending(st: SimState) -> Dictionary:
	return st.flavor.story.get("pending", {}) if st.has_live_story() else {}


static func _record(e: SimEngine, node: Dictionary, choice: String, effect: String) -> Dictionary:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	if Cases.File.active(st):
		Cases.File.add(e, node.merged({"choice":choice, "effect":effect}), int(s.cause))
		return s.history.back()
	var entry := {
		"tick": st.tick, "day": st.get_day(), "title": str(node["title"]),
		"text": str(node["text"]), "choice": choice, "effect": effect,
		"region_id": str(node.get("region_id", st.starting_region_id)),
		"thread": str(node.get("thread", s["thread"])), "id": str(node["id"]),
		"kind": str(node["kind"]), "tape": str(node.get("tape", "")),
		"stamp": st.get_date_string(e.data.balance),
		"tag": "letter" if node["kind"] == "letter" else "dispatch",
	}
	var watched: bool = node["kind"] != "letter" or bool(s["watch"])
	entry["source_id"] = str(node.get("source_id", s["id"]))
	entry["event_key"] = str(s["id"]) + "/" + str(node["id"])
	entry["visibility"] = "public" if watched else "private"
	if choice != "":
		entry["action_id"] = st.action_log.size() + 1
		entry["choice_id"] = str(node.get("choice_id", ""))
	entry["event_id"] = Record.append(st, entry)
	s["history"].append(entry)
	var text := str(node.get("wire", entry["text"]))
	if choice != "":
		text = choice + ". " + effect
	var kind := str(node["kind"])
	if watched:
		var heading := str(entry["thread"]) if kind == "letter" else str(entry["title"])
		e._add_news("letter" if kind == "letter" else "milestone", heading.to_upper(), text, str(entry["region_id"]), entry.event_id)
		st.event_log.back()["tag"] = "story"
		st.event_log.back()["story_kind"] = kind
	return entry


static func decide(e: SimEngine, index: int) -> bool:
	var st := e.state
	if Cases.File.active(st):
		var response := Cases.choose(e, index)
		if response.is_empty():
			return false
		_apply(e, response.option, response.entry)
		return true
	var node := pending(st)
	if node.is_empty() or st.status != "ongoing":
		return false
	var s: Dictionary = st.flavor["story"]
	var options: Array = node.get("choices", [])
	if index < 0 or index >= options.size():
		return false
	var option: Dictionary = options[index]
	s["pending"] = {}
	s["visits"] = int(s["visits"]) + 1
	var detail := str(option["detail"])
	if int(option.get("delay", 0)) > 0:
		detail += "   ·   Next edition on day %d" % (st.get_day() + int(option.delay))
	var entry := _record(e, node.merged({"choice_id": str(option.get("id", index))}), str(option["label"]), detail)
	st.action_log.append({"tick": st.tick, "action": "story", "story_id": s["id"],
		"event_id": entry.event_id, "action_id": entry.action_id,
		"id": node["id"], "index": index, "choice": entry["choice"], "effect": entry["effect"],
		"region_id": entry["region_id"], "tape": entry["tape"]})
	_apply(e, option, entry)
	if node["kind"] == "decision":
		s["next"] = str(option.get("next", ""))
		s["due"] = st.get_day() + int(option.get("delay", 0))
		_advance(e)
	elif node["kind"] == "world":
		s["previous_call"] = index
		s["broadcast"] = str(option.get("response", ""))
		s["broadcast_day"] = st.get_day() + 5
		s["broadcast_region"] = entry["region_id"]
		s["broadcast_title"] = entry["thread"]
	return true


static func acknowledge(st: SimState) -> void:
	if pending(st).get("kind", "") == "ending":
		st.flavor["story"]["pending"] = {}


## Optional two-stop mystery after a story. Visiting a country never requires a
## simulation event there. The same evidence can be found on either map.
static func clue(st: SimState) -> Dictionary:
	var s: Dictionary = st.flavor.get("story", {})
	if not st.has_live_story() or observing(st):
		return {}
	if Cases.File.active(st) and s.id != "community":
		var queue := Cases.Routes.leads(st)
		return queue.front() if not queue.is_empty() else {}
	var trail: Array = s.get("trail", [])
	var step := int(s.get("trail_index", 0))
	return trail[step] if step < trail.size() else {}


static func investigate(e: SimEngine, rid: String) -> bool:
	var st := e.state
	if observing(st):
		return false
	if Cases.File.active(st) and st.flavor.story.id != "community":
		return Cases.Routes.request(e, rid)
	var lead := clue(st)
	if st.status != "ongoing" or lead.is_empty() or not pending(st).is_empty() or rid != lead.region_id:
		return false
	var s: Dictionary = st.flavor.story
	s.trail_index = int(s.trail_index) + 1
	var final := clue(st).is_empty()
	var text := str(lead.text)
	var result := "Case closed   ·   +4 DNA" if final else "Next clue in your journal  [J]"
	if final:
		_give(st, 4)
		if s.has("postscript"):
			text += " " + str(s.postscript)
	e.last_events.clear()
	var source := _record(e, {"id": "evidence_%d" % int(s.trail_index), "kind": "evidence",
		"thread": s.thread, "region_id": rid, "title": lead.title,
		"wire": result + ("   ·   Read the final dispatch in your journal  [J]" if final else ""),
		"text": text + "   ·   " + result}, "", "")
	Record.log_action(st, {"tick": st.tick, "action": "investigate", "region_id": rid,
		"event_id": source.event_id, "step": s.trail_index})
	return true


static func _give(st: SimState, n: int) -> void:
	st.mp += n
	st.total_mp_earned += n


static func _apply(e: SimEngine, opt: Dictionary, entry: Dictionary) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	_give(st, int(opt.get("dna", 0)))
	if opt.has("contract"):
		var c: Dictionary = opt["contract"].duplicate(true)
		c["start"] = st.get_day()
		c["base"] = _count(st, str(c["when"]))
		c["region_id"] = entry["region_id"]
		c["title"] = entry["choice"]
		c["thread"] = entry["thread"]
		s["contracts"].append(c)
	if st.archetype_id != "revenant" or not str(s["id"]).begins_with("night_shift"):
		return
	var door := str(opt.get("door", opt.get("next", "")))
	if Cases.File.active(st) and opt.has("doors"):
		s.doors = opt.doors.duplicate()
	match door:
		"tv":
			s["doors"] = ["deu", "aut", "cze"]
		"ward":
			s["doors"] = ["deu"]
		"badge", "original":
			s["doors"] = []
		"blackout", "loop":
			s["permanent"] = door == "loop"
			for rid in s.get("doors", []):
				_door(e, str(rid), 9 if bool(s["permanent"]) else 3)
			if not bool(s["permanent"]):
				s["doors"] = []
			# The first Uprising is paid for by Mara's recording.
			var arch: Dictionary = e.data.archetype_by_id["revenant"]
			st.ability_cooldown_ticks = int(arch["active_ability_cooldown_days"]) * 6
			st.uprising_ticks = 21 * 6
			e.recompute_stats()
			e._aggregate_globals()
			e._emit({"type": "ability_used", "id": "uprising", "raised": 9})
			if st.snapshots.size() == 1 and st.tick == 0:
				st.snapshots.clear()
				e._record_snapshot()


## An impossible door in a Revenant story exchanges living and walking dead one for one.
static func _door(e: SimEngine, rid: String, count: int) -> void:
	if not e.state.regions.has(rid):
		return
	var rs: Dictionary = e.state.regions[rid]
	var raised := minf(float(count), float(rs["unexposed"]))
	if raised <= 0:
		return
	if int(rs["first_exposed_tick"]) < 0:
		rs["first_exposed_tick"] = e.state.tick
		rs["pockets"] = [[0, 0.012]]
		rs["front"] = 0.012
		rs["entry_district"] = 0
		if not (rs["district_heat"] as Array).is_empty():
			rs["district_heat"][0] = 0.14
	rs["unexposed"] = float(rs["unexposed"]) - raised
	rs["risen"] = float(rs.get("risen", 0.0)) + raised


static func on_ability(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	if st.archetype_id == "revenant" and bool(s.get("permanent", false)):
		_door(e, "deu", 9)
		e._aggregate_globals()
		_record(e, {"id": "return", "kind": "echo", "thread": "Mara Weiss",
			"title": "Camera 04", "text": "The Berlin ward clock jumps twelve hours. The same nine names appear on the register.", "region_id": "deu"}, "", "")
	_settle(e)


static func _count(st: SimState, key: String) -> int:
	match key:
		"days": return st.get_day()
		"reach": return st.regions_reached
		"drift": return st.mutation_count
		"spend": return st.total_mp_spent
		"bank": return st.mp
		"ability", "collect", "evolve", "devolve":
			var n := 0
			for a in st.action_log:
				if a["action"] == key:
					n += 1
				elif key == "collect" and a["action"] == "collect_all":
					n += int(a.get("count", 0))
			return n
	return 0


static func progress(st: SimState, c: Dictionary) -> int:
	var key := str(c["when"])
	return maxi(0, _count(st, key) - (0 if key == "bank" else int(c["base"])))


static func _settle(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	var remaining := []
	for c in s["contracts"]:
		var ok := progress(st, c) >= int(c["target"])
		if not ok and st.get_day() < int(c["start"]) + int(c["days"]):
			remaining.append(c)
			continue
		var reward := int(c["reward"]) if ok else 0
		_give(st, reward)
		var result := "Paid  ·  +%d DNA" % reward if ok else "Time ran out"
		_record(e, {"id": "contract", "kind": "reward", "title": str(c["title"]),
			"thread": c["thread"], "text": result + ". " + str(c["goal"]), "region_id": c["region_id"]}, "", result)
	s["contracts"] = remaining


static func contact(st: SimState) -> Dictionary:
	return book().get("contacts", {}).get(st.era_id, {})


static func _letter(e: SimEngine, phase: String) -> void:
	var st := e.state
	var c := contact(st)
	if not c.has(phase):
		return
	var rid := str(c.get("region_id", st.starting_region_id))
	if not st.regions.has(rid):
		rid = st.starting_region_id
	_record(e, {"id": "letter_" + phase, "kind": "letter", "region_id": rid,
		"thread": str(c["name"]), "title": str(c["subject"]), "text": _format(e, str(c[phase]), rid)}, "", "")


static func day(e: SimEngine) -> void:
	var st := e.state
	var s: Dictionary = st.flavor["story"]
	if Cases.File.active(st):
		_settle(e)
		Cases.day(e)
		return
	var elapsed := st.get_day() - int(s["begin"])
	_settle(e)
	_advance(e)
	if s.get("broadcast", "") != "" and st.get_day() >= int(s["broadcast_day"]):
		_record(e, {"id": "reply", "kind": "echo", "region_id": s["broadcast_region"],
			"thread": s["broadcast_title"], "title": s["broadcast_title"], "text": s["broadcast"]}, "", "")
		s["broadcast"] = ""
	var letters := int(s["letters"])
	if letters == 0 and elapsed >= 1:
		_letter(e, "first")
		s["letters"] = 1
	elif letters == 1 and elapsed >= 15 and (st.research_discovered or elapsed >= 50):
		_letter(e, "window")
		s["letters"] = 2
	elif letters == 2 and (st.regions_collapsed > 0 or st.research_progress >= 60):
		_letter(e, "wait")
		s["letters"] = 3
	if not pending(st).is_empty() or s["next"] != "":
		return
	var stage := int(s["world_stage"])
	if (stage == 0 and elapsed >= 55 and (st.research_discovered or elapsed >= 100)) or (stage == 1 and elapsed >= 125 and (st.research_progress >= 35.0 or st.regions_collapsed >= 1 or elapsed >= 230)):
		var event: Dictionary = book()["events"][st.era_id][stage].duplicate(true)
		if stage == 1 and event.has("followups"):
			var path := clampi(int(s.get("previous_call", 0)), 0, 1)
			event.merge(event.followups[path], true)
			event.erase("followups")
		_stage(e, event, "world_" + str(stage), str(event["thread"]), "world")
		s["world_stage"] = stage + 1


static func conclude(e: SimEngine, outcome: String) -> void:
	if Cases.File.active(e.state):
		Cases.close(e, outcome)
		return
	var s: Dictionary = e.state.flavor["story"]
	if int(s["letters"]) > 0 and outcome != "unfinished":
		_letter(e, "lost" if outcome == "victory" else ("return" if outcome == "defeat_countermeasure" else "home"))
	if s["ending"] == "" and s["id"] != "world":
		s["ending"] = "Transmission interrupted"
		s["ending_id"] = "cut"
		_record(e, {"id": "cut", "kind": "ending", "title": s["ending"],
			"text": "The station went quiet before the next edition could go to air."}, "", "")
	s["pending"] = {}
