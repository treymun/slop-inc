extends RefCounted

## The remaining line. Time belongs to the simulation, never the display.
## A commitment travels, can fail in transit, then faces an actual calendar
## hearing. The future reply is never returned to the briefing or preview.
const Record := preload("res://src/sim/CampaignRecord.gd")
const Network := preload("res://src/sim/CivicNetwork.gd")
const Rules := preload("res://src/sim/CivicRules.gd")
const Fields := preload("res://src/sim/FieldCouncil.gd")
const FieldRoutes := preload("res://src/sim/FieldRoutes.gd")
const Crews := preload("res://src/sim/FieldCrews.gd")
const VERSION := 1
const BOOK := "res://data/events/civic_office.json"
const STAGES := {
	"hall": ["hall/light", "hall/crew", "hall/name", "hall/custody"],
	"coast": ["coast/berth", "coast/wages", "coast/register", "coast/charter"]
}
const REPLIES := {
	"relay": "cze", "hall": "deu", "reserve": "aut", "return": "cze", "lease": "cze", "joint": "cze",
	"name": "deu", "seal": "aut", "omit": "deu", "trust": "cze", "cabinet": "deu", "city": "deu",
	"bunks": "isl", "cargo": "isl", "lighter": "isl", "pay": "nor", "credit": "isl", "bond": "nor",
	"correct": "grl", "keep": "isl", "merge": "grl", "union": "isl", "quay": "isl", "company": "isl",
}
static var _book: Dictionary = {}


static func _data() -> Dictionary:
	if _book.is_empty():
		_book = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
	return _book


## Validate the optional office independently from simulation mechanics.
## A missing chapter belongs on the recovery shelf, never in a live tick.
static func validate(c: Dictionary, event_count: int) -> Dictionary:
	if c.is_empty():
		return {"ok": true}
	if Record._integer(c.get("version")) and c.version > VERSION:
		return {"ok": false, "state": "future", "error": "This campaign needs a newer civic office."}
	var bad := {"ok": false, "error": "A service agreement or pending decision is missing."}
	if c.get("version") != VERSION or not STAGES.has(c.get("turn")):
		return bad
	for key in ["cases", "sites", "lines", "pending"]:
		if not c.get(key) is Dictionary:
			return bad
	for key in ["events", "jobs", "calendar"]:
		if not c.get(key) is Array:
			return bad
	for key in ["next_offer", "next_hearing", "months", "began"]:
		if not Record._integer(c.get(key)):
			return bad
	if not c.get("closed") is bool or not c.get("observer") is bool or not c.lines.has_all(Network.EDGES.keys()):
		return bad
	for chain in STAGES:
		var current: Variant = c.cases.get(chain)
		if not current is Dictionary or not Record._integer(current.get("cursor")) or current.cursor < 0 or current.cursor > STAGES[chain].size():
			return bad
		if not current.has_all(Rules.initial().keys()) or not current.proof is Array or (not current.finished and current.cursor >= STAGES[chain].size()):
			return bad
	for key in c.sites:
		if not c.sites[key] is Dictionary or not c.sites[key].has_all(["city","lost","holder","institution","on_air","station_id","access"]):
			return bad
	if c.has("field"):
		var field_check := Fields.validate(c, event_count)
		if not field_check.ok:
			return field_check
	for key in c.lines:
		if not Network.EDGES.has(key) and (not c.has("field") or not key is String or not key.begins_with("field_") or not c.field.offices.has(key.trim_prefix("field_"))):
			return bad
		if not c.lines[key] is Dictionary or not c.lines[key].has_all(
			["charted","from_id","to_id","mode","charter","depart_tick","arrival_tick","reason"]):
			return bad
	for id in c.events:
		if not Record._integer(id) or id <= 0 or id > event_count:
			return bad
	for job in c.jobs:
		if not job is Dictionary or not job.has_all(["id","chain","rid","event_id","reply_event","choice",
			"status","title","route","destination","reply","settlement","arrival_tick","hearing_tick","cargo","automatic"]):
			return bad
		if not STAGES.has(job.chain) or not REPLIES.has(job.choice) or (job.route != "" and not c.lines.has(job.route)):
			return bad
		if not Record._integer(job.arrival_tick) or not Record._integer(job.hearing_tick):
			return bad
	var order: Dictionary = c.pending
	if not order.is_empty():
		if not order.has_all(["id","title","text","speaker","source_event","rid","chain","default","deadline_tick"]):
			return bad
		if not STAGES.has(order.chain) or not order.get("choices") is Array or not Record._integer(order.deadline_tick):
			return bad
		for option in order.choices:
			if not option is Dictionary or not option.has_all(["id","now","cost","later","label","reply","cargo","settlement"]):
				return bad
			if not REPLIES.has(option.id) or (option.has("route") and not c.lines.has(option.route)):
				return bad
	return {"ok": true}


static func _next_month(st: SimState, balance: Dictionary, tick: int) -> int:
	var day := int(tick / 6)
	var date := st.date_parts(balance, day)
	return (day + int(date.length) - int(date.day) + 1) * 6


static func _stamp(st: SimState, tick: int) -> String:
	return st.get_date_string(SimData.get_shared().balance, int(tick / 6))


static func start(engine, cfg: Dictionary) -> bool:
	var st: SimState = engine.state
	if not cfg.get("civic", false) or st.is_tutorial or st.status != "ongoing" or not st.civic.is_empty():
		return false
	var coast: bool = st.starting_region_id in ["grl", "isl", "nor"] or cfg.get("story_id") == "greenland_zero"
	var lead := str(cfg.get("civic_lead", "coast" if coast else "hall"))
	if not STAGES.has(lead):
		lead = "hall"
	st.civic = {"version": VERSION, "lead": lead, "turn": lead, "observer": bool(cfg.get("civic_observer", false)),
		"cases": {"hall": Rules.initial(), "coast": Rules.initial()}, "pending": {}, "jobs": [], "events": [],
		"next_hearing": _next_month(st, engine.data.balance, st.tick), "next_offer": st.tick + 30,
		"began": st.tick, "closed": false, "observed": bool(cfg.get("civic_observer", false)), "months": 0, "calendar": []}
	Network.install(st, engine.data)
	if not cfg.get("civic_pilots_only", false):
		FieldRoutes.install(st, engine.data)
	return true


static func enabled(st: SimState) -> bool:
	return st.civic.get("version") == VERSION and not st.flavor.get("desks_archived", false)


static func observing(st: SimState) -> bool:
	return bool(st.civic.get("observer", false))


static func observe(st: SimState, on: bool) -> void:
	if enabled(st):
		st.civic.observer = on
		if on:
			st.civic["observed"] = true


static func place(st: SimState, region_id: String, at_tick: int = -1) -> Dictionary:
	var result := Record.place(st, region_id, at_tick)
	if result.has("station_id"):
		var transmitter := Record.station(st, result.station_id, at_tick)
		result["on_air"] = transmitter.get("on_air", false)
		result["silence_reason"] = transmitter.get("silence_reason", "")
	return result


## A case can silence a transmitter without erasing its local paper trail.
## Availability is projected at the requested tick. A later repair to a
## waiting room cannot undo a permanent studio outage.
static func silence(st: SimState, rid: String, reason: String, event_id: int, until_tick: int = -1) -> bool:
	if not st.regions.has(rid) or (until_tick >= 0 and until_tick <= st.tick):
		return false
	var id := str(st.civic.get("sites", {}).get(rid, {}).get("station_id", ""))
	if id == "" and Network.SITES.has(rid):
		id = Network.SITES[rid][4]
	if id == "":
		id = rid + "_desk"
	var current := Record.station(st, id)
	if current.get("offline_until", 0) == -1 and until_tick != -1:
		return false
	var change := {"offline_until": until_tick, "region_id": rid, "silence_reason": reason}
	if current.is_empty():
		change["on_air"] = true
	if not Record.change_station(st, id, change, event_id):
		return false
	return Record.change_place(st, rid, {"station_id":id}, event_id)


static func routes(st: SimState, at_tick: int = -1) -> Array:
	return Network.routes(st, at_tick)


static func stations(st: SimState, at_tick: int = -1) -> Array:
	return Network.stations(st, at_tick)


static func ledger(st: SimState, through_tick: int = -1) -> Array:
	var receipts := []
	for id in st.civic.get("events", []):
		var item := Record.get_event(st, int(id), true)
		if not item.is_empty() and (through_tick < 0 or item.tick <= through_tick):
			receipts.append(item)
	return receipts


static func evidence(st: SimState, chain: String = "", through_tick: int = -1) -> Array:
	return ledger(st, through_tick).filter(func(row):
		return row.get("moment") == "delivery" and (chain.is_empty() or row.get("chain") == chain))


static func summary(st: SimState) -> Dictionary:
	if not enabled(st):
		return {}
	var obligations := []
	for job in st.civic.jobs:
		if job.status in ["travelling", "delivered", "missed"]:
			obligations.append(_select(job, ["id", "chain", "choice", "cost", "label", "status", "event_id",
				"route", "cargo", "arrival_tick", "hearing_tick", "promise", "problem"]))
	var permits := {}
	if FieldRoutes.enabled(st):
		permits = {"available": FieldRoutes.available(st), "limit": FieldRoutes.LIMIT}
		for job in st.civic.field.resolutions:
			if job.status == "promised":
				obligations.append(_select(job, ["id","chain","title","choice","cost","label","status",
					"event_id","destination","hearing_tick","promise"]))
	return {"observer": observing(st), "closed": st.civic.closed, "districts": roster(st), "authorizations": permits,
		"next_hearing": st.civic.next_hearing if next_tick(st) >= 0 else -1,
		"months": st.civic.months, "cases": st.civic.cases.duplicate(true), "commitments": obligations,
		"calendar": st.civic.calendar.duplicate(true)}


static func _select(source: Dictionary, keys: Array) -> Dictionary:
	var result := {}
	for key in keys:
		if source.has(key):
			result[key] = source[key]
	return result.duplicate(true)


static func _choice(st: SimState, order: Dictionary, option: Dictionary) -> Dictionary:
	var out := _select(option, ["id", "label", "now", "cost", "later", "route", "cargo"])
	var to: String = REPLIES[option.id]
	var travel := 1
	if option.has("route"):
		var line: Dictionary = st.civic.lines[option.route]
		to = line.to_id
		travel = 5 if line.mode == "sea" else 2
		if st.era_id == "e1919":
			travel += 2
		elif st.era_id == "e2019":
			out.cost += " The outside-broadcast truck travels with the crew."
		elif option.id in ["name", "correct"]:
			out.cost += " The witness approves the final wording before release."
	var arrival := st.tick + travel * 6
	var hearing := _next_month(st, SimData.get_shared().balance, arrival - 1)
	out["from_id"] = st.civic.lines[option.route].from_id if option.has("route") else order.rid
	out["from_city"] = st.civic.sites.get(out.from_id, {}).get("city", "")
	out["to_id"] = to
	out["region_id"] = to
	out["destination"] = to
	out["city"] = st.civic.sites.get(to, {}).get("city", "")
	out["place_name"] = out.city
	out["arrival_reason"] = ("%s from %s" % [st.civic.lines[option.route].name, out.from_city]) if option.has("route") else "A local handover"
	out["arrival_tick"] = arrival
	out["arrival_date"] = _stamp(st, arrival)
	out["hearing_tick"] = hearing
	out["hearing_date"] = _stamp(st, hearing)
	out["default"] = option.id == order.default
	out["reason"] = Rules.blocked(st, order.chain, option)
	if not _present(st, order.rid):
		out.reason = "The issuing office has closed."
	elif not _present(st, to):
		out.reason = "No one remains at the receiving desk."
	out["enabled"] = out.reason == ""
	out["restriction"] = out.reason
	return out


static func preview(st: SimState, order_id: String, choice_id: String, destination: String = "") -> Dictionary:
	if not enabled(st):
		return {}
	if order_id.begins_with("field/") or order_id.begins_with("crew/"):
		for choice in Fields.brief(st,order_id,true).get("options",[]):
			if choice.id == choice_id and destination in ["",choice.destination]:
				return choice
		return {}
	var order: Dictionary = st.civic.get("pending", {})
	if order.is_empty() or order.get("id") != order_id:
		return {}
	for option in order.choices:
		if option.id == choice_id:
			var view := _choice(st, order, option)
			if destination != "" and destination != view.destination:
				return {}
			return view
	return {}


static func options(st: SimState, order_id: String) -> Array:
	if not enabled(st):
		return []
	if order_id.begins_with("field/") or order_id.begins_with("crew/"):
		return Fields.brief(st,order_id).get("options",[])
	var order: Dictionary = st.civic.get("pending", {})
	if order.is_empty() or order.get("id") != order_id:
		return []
	var rows := []
	for option in order.choices:
		rows.append(_choice(st, order, option))
	return rows


static func brief(st: SimState, order_id: String = "") -> Dictionary:
	if not enabled(st):
		return {}
	var order: Dictionary = st.civic.get("pending", {})
	if st.status != "ongoing":
		return {}
	if order.is_empty() or (order_id != "" and order_id != order.id):
		return Fields.brief(st,order_id)
	var out := _select(order, ["id", "chain", "rid", "speaker", "role", "title", "text", "objection", "default",
		"source_id", "station_id", "city", "institution", "opened_tick", "deadline_tick", "deadline",
		"source_event", "previous_event", "format", "context"])
	out["region_id"] = out.rid
	out["options"] = options(st, order.id)
	out["remaining_ticks"] = maxi(0, int(order.deadline_tick) - st.tick)
	out["observer"] = observing(st)
	return out


## Compact menu rows. The full briefing remains the source of previews.
static func opportunities(st: SimState, region_id: String = "") -> Array:
	if not enabled(st):
		return []
	var out := []
	var pending: Dictionary = st.civic.get("pending", {})
	if not pending.is_empty() and (region_id == "" or region_id == pending.rid):
		out.append({"kind": "decision", "id": pending.id, "region_id": pending.rid, "place_name": pending.city,
			"title": pending.title, "deadline_tick": pending.deadline_tick, "speaker": pending.speaker})
	out.append_array(Fields.opportunities(st,region_id))
	return out.slice(0,4)


static func roster(st: SimState, region_id: String = "") -> Array:
	return Crews.roster(st,region_id) if enabled(st) else []


## Return the next service change. Host combines this with story, user and
## simulation stops. A negative value means there is no outstanding business.
static func next_tick(st: SimState) -> int:
	if not enabled(st) or st.civic.closed:
		return -1
	var c := st.civic
	var next := -1
	if not c.pending.is_empty():
		next = c.pending.deadline_tick
	elif c.next_offer > st.tick:
		next = c.next_offer
	for job in c.jobs:
		var at := -1
		if job.status == "travelling":
			at = job.arrival_tick
		elif job.status in ["delivered", "missed"]:
			at = job.hearing_tick
		if at > st.tick and (next < 0 or at < next):
			next = at
	var field_stop := Fields.next_tick(st)
	if field_stop > st.tick and (next < 0 or field_stop < next):
		next = field_stop
	return next


static func _present(st: SimState, rid: String) -> bool:
	return not st.civic.sites.get(rid, {}).get("lost", true) and not st.regions.get(rid, {}).get("collapsed_announced", true)


static func _event(engine, chain: String, moment: String, rid: String, source: String, title: String,
		text: String, cause: int, public: bool, extra: Dictionary = {}) -> int:
	var st: SimState = engine.state
	var site: Dictionary = st.civic.sites.get(rid, {})
	var station := str(site.get("station_id", ""))
	var can_air := public and st.status == "ongoing" and _present(st, rid) and bool(site.get("on_air", false))
	var row := {"kind": "civic", "event_key": chain + "/" + moment, "chain": chain, "moment": moment,
		"source_id": source, "region_id": rid, "station_id": station, "title": title, "text": text,
		"visibility": "public" if can_air else "private", "reliability": "filed" if can_air else "local",
		"thread": source, "medium": _data().eras[st.era_id].format if can_air else "Office copy"}
	if cause > 0:
		row["caused_by"] = cause
	row.merge(extra, true)
	var id: int = engine.post_report(row)
	if id > 0:
		st.civic.events.append(id)
		st.civic.cases[chain].last_event = id
		engine._emit({"type": "civic_change", "event_id": id, "region_id": rid, "chain": chain, "moment": moment})
	return id


static func _offer(engine) -> void:
	var st: SimState = engine.state
	var c := st.civic
	if not c.pending.is_empty():
		return
	# Never show two unanswered commissions. Defer a chain until the previous
	# obligation is heard, even if a crossing ran into the following month.
	for chain in [c.turn, Rules.PARTNER[c.turn]]:
		var current: Dictionary = c.cases[chain]
		if current.finished or current.get("waiting", false):
			continue
		var id: String = STAGES[chain][int(current.cursor)]
		var order: Dictionary = _data().orders[id].duplicate(true)
		var era: Dictionary = _data().eras[st.era_id]
		if not _present(st, order.rid):
			current.missed += 1
			current.cursor += 1
			current.finished = current.cursor >= STAGES[chain].size()
			current.agreement = "interrupted"
			_event(engine, chain, "interrupted", order.rid, "Office register", order.title,
				"The issuing office closed before a request could be filed.", current.last_event, false, {"order_id": id})
			continue
		for field in ["text", "role", "objection"]:
			order[field] = order[field].format(era)
		for option in order.choices:
			for field in ["now", "cost", "later", "reply", "settlement"]:
				option[field] = option[field].format(era)
		var site: Dictionary = c.sites[order.rid]
		order["city"] = site.city
		order["institution"] = site.institution
		order["station_id"] = site.station_id
		order["id"] = id
		order["chain"] = chain
		order["source_id"] = order.speaker
		order["format"] = era.format if Record.station(st,site.station_id).get("on_air",false) else "Office copy"
		order["opened_tick"] = st.tick
		order["deadline_tick"] = st.tick + int(order.days) * 6
		# Cable desks close the book at the last scheduled handover.
		if st.era_id == "e2019":
			order.deadline_tick += 4
		order["deadline"] = _stamp(st, order.deadline_tick)
		order["previous_event"] = current.last_event
		var prior := Record.get_event(st, current.last_event, true)
		order["context"] = str(prior.get("text", ""))
		order["source_event"] = _event(engine, chain, "request", order.rid, order.speaker, order.title,
			order.text, current.last_event, false, {"order_id": id, "objection": order.objection,
				"deadline_tick": order.deadline_tick, "role": order.role})
		c.pending = order
		c.turn = Rules.PARTNER[chain]
		c.next_offer = -1
		engine._emit({"type": "civic_offer", "order_id": id, "region_id": order.rid,
			"event_id": order.source_event, "deadline_tick": order.deadline_tick, "observer": c.observer})
		return
	c.next_offer = -1 if c.cases.hall.finished and c.cases.coast.finished else c.next_hearing + 12


static func _deny(message: String) -> Dictionary:
	return {"ok": false, "error": message, "event_id": 0, "events": []}


static func resolve(engine, order_id: String, choice: String, destination: String = "", automatic: bool = false) -> Dictionary:
	var st: SimState = engine.state
	if not enabled(st) or st.civic.closed or st.status != "ongoing":
		return _deny("No service is accepting orders.")
	if order_id.begins_with("field/") or order_id.begins_with("crew/"):
		return Fields.resolve(engine,order_id,choice,destination,automatic)
	var c := st.civic
	var order: Dictionary = c.pending
	if order.get("id") != order_id or order.is_empty():
		return _deny("That request is no longer open.")
	if not automatic and (c.observer or st.tick >= order.deadline_tick):
		return _deny("The local authority is deciding this request.")
	var view := preview(st, order_id, choice, destination)
	if view.is_empty():
		return _deny("That destination does not belong to this choice.")
	if not view.enabled:
		return _deny(view.reason)
	var first: int = engine.last_events.size()
	var chosen: Dictionary
	for option in order.choices:
		if option.id == choice:
			chosen = option
			break
	var chain: String = order.chain
	var body := {"order_id": order.id, "choice_id": choice, "choice": chosen.label,
		"cost": chosen.cost, "effect": chosen.now, "forecast": chosen.later, "automatic": automatic,
		"destination": view.destination, "route": view.get("route", "")}
	if not automatic:
		body["action_id"] = st.action_log.size() + 1
	var id := _event(engine, chain, "decision", order.rid, order.speaker if automatic else "Operator",
		order.title, order.text, order.source_event, false, body)
	if not automatic:
		Record.log_action(st, {"tick": st.tick, "action": "civic", "id": order_id,
			"index": order.choices.find(chosen), "choice_id": choice, "choice": chosen.label, "region_id": order.rid,
			"destination": view.destination, "event_id": id, "effect": chosen.now})
	var job := {"chain": chain, "id": order.id, "title": order.title, "rid": order.rid,
		"speaker": order.speaker, "event_id": id, "tick": st.tick, "choice": choice, "label": chosen.label,
		"cost": view.cost, "promise": chosen.later, "cargo": chosen.cargo, "route": view.get("route", ""),
		"destination": view.destination, "arrival_tick": view.arrival_tick, "hearing_tick": view.hearing_tick,
		"status": "travelling", "reply": chosen.reply, "settlement": chosen.settlement,
		"reply_event": 0, "settled_event": 0, "automatic": automatic, "problem": ""}
	c.jobs.append(job)
	Rules.begin(st, job)
	c.cases[chain].waiting = true
	c.pending = {}
	c.next_offer = c.next_hearing + 12
	return {"ok": true, "error": "", "event_id": id, "events": engine.last_events.slice(first)}


static func _lapse(engine, reason: String) -> void:
	var st: SimState = engine.state
	var order: Dictionary = st.civic.pending
	_event(engine, order.chain, "missed", order.rid, "Office register", order.title, reason, order.source_event, false,
		{"order_id": order.id, "automatic": true})
	var current: Dictionary = st.civic.cases[order.chain]
	current.missed += 1
	current.cursor += 1
	current.finished = current.cursor >= STAGES[order.chain].size()
	st.civic.pending = {}
	st.civic.next_offer = -1 if st.civic.cases.hall.finished and st.civic.cases.coast.finished else st.civic.next_hearing + 12


static func _arrive(engine, job: Dictionary) -> void:
	var st: SimState = engine.state
	var rid: String = REPLIES[job.choice]
	var issue := ""
	if job.route != "":
		issue = Network.reason(st, st.civic.lines[job.route])
	if not _present(st, rid) or (job.route == "" and not _present(st, job.rid)):
		issue = "A required office is no longer staffed."
	var delivered := issue == ""
	var title: String = job.cargo if delivered else "Delivery interrupted"
	var caller: String = st.civic.sites[rid].holder if delivered else "Office register"
	var text: String = job.reply if delivered else job.cargo + " could not be delivered. " + issue
	job.status = "delivered" if delivered else "missed"
	job.problem = issue
	var extra := {"order_id": job.id, "choice_id": job.choice, "automatic": job.automatic}
	if delivered:
		extra["witness_ids"] = [caller]
		extra["transcript"] = text
		extra["reliability"] = "witnessed"
		if job.choice in ["name", "correct"] and not st.civic.cases[job.chain].proof.is_empty():
			extra["corrects"] = st.civic.cases[job.chain].proof[0]
	var permitted: bool = delivered and job.choice not in ["seal", "keep", "cabinet", "quay"]
	job.reply_event = _event(engine, job.chain, "delivery" if delivered else "failure",
		rid, caller, title, text, job.event_id, permitted, extra)
	Rules.arrived(st, job, delivered)


static func _hearing(engine) -> void:
	var st: SimState = engine.state
	var c := st.civic
	var settled := []
	c.months += 1
	for job in c.jobs:
		if job.status not in ["delivered", "missed"] or job.hearing_tick > st.tick:
			continue
		var success: bool = job.status == "delivered"
		var body: String = job.settlement if success else "The crew withdrew the service after the missed handover. " + str(job.problem)
		var current: Dictionary = c.cases[job.chain]
		job.status = "settled" if success else "failed"
		if success and (not _present(st, job.rid) or not _present(st, job.destination)):
			success = false
			job.status = "interrupted"
			body = "The receipt arrived. An office closed before its keeper could sign the agreement."
		if success and st.era_id == "modern" and job.choice in ["return", "pay", "joint", "bond"]:
			body += " The witness approved the name alone for public use."
		var site: Dictionary = c.sites[job.rid]
		job.settled_event = _event(engine, job.chain, "hearing", job.rid, site.institution, job.title,
			body, job.reply_event, success, {"order_id": job.id, "choice_id": job.choice, "automatic": job.automatic,
			"result": job.status, "decision": job.event_id, "promise": job.promise})
		if job.status == "interrupted":
			current.agreement = "interrupted"
			current.guarantee = false
			current.missed += 1
		else:
			Rules.settle(st, job)
		current.cursor += 1
		current.waiting = false
		current.finished = current.cursor >= STAGES[job.chain].size()
		settled.append(job.settled_event)
	if not settled.is_empty():
		c.calendar.append({"tick": st.tick, "date": _stamp(st, st.tick), "events": settled})
	c.next_hearing = _next_month(st, engine.data.balance, st.tick)
	if c.cases.hall.finished and c.cases.coast.finished:
		c.next_offer = -1


static func step(engine) -> void:
	var st: SimState = engine.state
	if not enabled(st) or st.civic.closed:
		return
	var c := st.civic
	if st.tick % 6 == 0:
		Network.refresh(st)
	if not c.pending.is_empty():
		if not _present(st, c.pending.rid):
			_lapse(engine, "The requesting office stopped answering before the deadline.")
		elif st.tick >= int(c.pending.deadline_tick):
			var issued := resolve(engine, c.pending.id, c.pending.default, "", true)
			if not issued.ok:
				_lapse(engine, issued.error)
	for job in c.jobs:
		if job.status == "travelling" and st.tick >= int(job.arrival_tick):
			_arrive(engine, job)
	if st.tick >= c.next_hearing:
		_hearing(engine)
	if c.next_offer >= 0 and st.tick >= c.next_offer:
		_offer(engine)
	if FieldRoutes.enabled(st):
		Fields.step(engine)


static func conclude(engine) -> void:
	var st: SimState = engine.state
	if not enabled(st) or st.civic.closed:
		return
	var c := st.civic
	if not c.pending.is_empty():
		_lapse(engine, "The campaign ended before anyone could decide this request.")
	for job in c.jobs:
		if job.status not in ["travelling", "delivered", "missed"]:
			continue
		var text := "No delivery was confirmed." if job.status == "travelling" else "The hearing never took place."
		job.status = "interrupted"
		job.settled_event = _event(engine, job.chain, "interrupted", job.rid, "Office register",
			job.title, text, job.reply_event if job.reply_event > 0 else job.event_id, false,
			{"order_id": job.id, "result": "interrupted", "decision": job.event_id})
		c.cases[job.chain].waiting = false
		c.cases[job.chain].agreement = "interrupted"
	Fields.close(engine)
	c.closed = true
	c.next_offer = -1
	c.next_hearing = -1
	if st.status == "victory":
		for rid in c.sites:
			Network.site(st, rid, {"lost": true, "open": false, "on_air": false, "access": "closed", "power": false}, 0)
		for id in c.lines:
			Network.line(st, id, {"charter": "closed"}, 0)

