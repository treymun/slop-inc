extends RefCounted

## A regional commission is an agreement with a deadline, not a dice roll.
## The hearing consumes an actual receipt, a named guarantee, or a signed
## concession. Pre-positioned staff and returns can change the legal options.
const Routes := preload("res://src/sim/FieldRoutes.gd")
const Crews := preload("res://src/sim/FieldCrews.gd")
const Network := preload("res://src/sim/CivicNetwork.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")


static func validate(c: Dictionary, event_count: int) -> Dictionary:
	var bad := {"ok":false, "error":"A field office, crew assignment or regional hearing is incomplete."}
	var f: Variant = c.field
	if not f is Dictionary:
		return bad
	if Record._integer(f.get("version")) and f.version > 1:
		return {"ok":false, "state":"future", "error":"This campaign requires a newer field service."}
	if f.get("version") != 1 or not f.get("offices") is Dictionary or not f.get("order") is Array:
		return bad
	if not f.get("pending") is Dictionary or not f.get("activated") is bool or not f.get("resolutions") is Array:
		return bad
	if not Record._integer(f.get("cursor")) or f.cursor < 0 or f.cursor > f.order.size() or not Record._integer(f.get("next_offer")):
		return bad
	var active := 0
	for key in f.offices:
		var o: Variant = f.offices[key]
		if not Routes.book().has(key) or not o is Dictionary or not o.has_all(["id","home","away","name","line",
			"team","workers","authority","home_city","away_city","charter","guarantee","location","state","standing"]):
			return bad
		var sheet: Dictionary = Routes.book()[key]
		if key != o.id or o.line != "field_" + str(key) or o.home != sheet.home[0] or o.away != sheet.away[0]:
			return bad
		if not c.lines.has(o.line) or not c.sites.has_all([o.home, o.away]) or not o.get("assignment") is Dictionary:
			return bad
		for k in ["stage","deliveries","last_hearing","last_event","serial","next_tick"]:
			if not Record._integer(o.get(k)):
				return bad
		if not o.get("proof") is Array or not o.get("decisions") is Array:
			return bad
		for p in o.proof:
			if not p is Dictionary or not p.has_all(["cause","event_id","target","tick","used"]) or not Record._integer(p.event_id) or p.event_id > event_count:
				return bad
		if o.state in ["outbound","working","visiting","stranded","returning"]:
			active += 1
			if not o.assignment.has_all(["cause","target","proof","destination","extended","return_by","arrival_tick"]):
				return bad
		elif o.state not in ["ready","resident","lost","interrupted"]:
			return bad
	if active > Routes.LIMIT:
		return bad
	for turn in f.order:
		if not turn is Dictionary or not f.offices.has(turn.get("office")) or turn.get("stage") not in [0,1,2]:
			return bad
	for task in f.resolutions:
		if not task is Dictionary or not task.has_all(["title","id","proof","choice","rid","event_id","promise",
			"verified","private","status","goal","automatic"]) or not Record._integer(task.get("hearing_tick")):
			return bad
		if not f.offices.has(task.get("chain")) or not c.sites.has(task.rid) or (task.choice == "joint" and not task.get("sponsor") is Dictionary):
			return bad
	var p: Dictionary = f.pending
	if not p.is_empty():
		if not f.offices.has(p.get("chain")) or not c.sites.has(p.get("rid")) or p.get("goal") not in ["home","away"]:
			return bad
		if not p.has_all(["title","speaker","text","default","deadline_tick","source_event","id","verified","private","crew","charter","joint"]):
			return bad
	return {"ok":true}


static func _proof(st: SimState, o: Dictionary, goal: String) -> Dictionary:
	for index in range(o.proof.size() - 1, -1, -1):
		var p: Dictionary = o.proof[index]
		if p.target == goal and not p.used and not p.get("withdrawn",false) and p.tick >= st.tick - 270:
			return p
	return {}


static func _choices(st: SimState, o: Dictionary, order: Dictionary, show_blocked := false) -> Array:
	var goal: String = order.goal
	var sheet: Dictionary = Routes.book()[o.id]
	var destination: String = o[goal]
	var trip := Routes.trip(st, o, destination)
	var proof := _proof(st, o, goal)
	var transit: bool = o.state in ["outbound", "working"] and o.assignment.target == goal and o.assignment.proof == 0
	var why := ""
	var cost := "Commit one of two authorizations. %s will be unavailable for other work." % o.team
	var now := "Assign %s to %s in %s." % [o.team, st.civic.sites[destination].service, trip.city]
	if not proof.is_empty():
		now = "Present the signed receipt from %s." % Routes.day(st, proof.tick)
		cost = "The receipt can be used at only one hearing."
		trip.arrival_tick = proof.tick
		trip.arrival_date = Routes.day(st, proof.tick)
		trip.arrival_reason = "Already witnessed."
	elif transit:
		now = "Use the crew already committed to %s." % trip.city
		cost = "Their duty must finish before the hearing."
		trip.arrival_tick = o.assignment.arrival_tick
		trip.arrival_date = Routes.day(st, trip.arrival_tick)
	else:
		why = Crews.authorise(st, o, goal)
	if not Routes.valid(st,destination):
		why = "The receiving desk has closed."
	var hearing := Routes.next_month(st, maxi(st.tick, int(trip.arrival_tick)-1))
	var crew := Routes.alternative("crew",order.crew,now,cost,
		"A witnessed handover keeps public access and earns a guarantee. A missed one lets the crew withdraw.", trip, why, hearing)
	var local := Routes.trip(st,o,o.home)
	local.arrival_tick = st.tick
	local.arrival_date = Routes.day(st, st.tick)
	local.arrival_reason = "The concession can be signed today."
	local.cargo = "Signed concession"
	var charter := Routes.alternative("charter",order.charter,
		"Give %s control. No crew authorization is required." % sheet.authority,
		"The public loses the %s service and %s withdraw their guarantee." % [sheet.terrain,sheet.workers],
		"The operator funds a private counter. A new home shift can restore public access.",local,"",Routes.next_month(st,st.tick),true)
	var partner := Routes.sponsor(st,o)
	var barred := "Earn a signed guarantee in another district." if partner.is_empty() else ""
	if not Routes.valid(st,o.away):
		barred = "A signing office has closed."
	var guarantee := local.duplicate()
	guarantee.cargo = "Signed guarantee"
	guarantee.arrival_reason = "Both custodians can sign today."
	var joint := Routes.alternative("joint",order.joint,
		"Ask %s to guarantee a shared counter." % partner.get("name","a partner"),
		"Spend one guarantee instead of sending a crew.",
		"Both custodians keep a copy if the signing office remains available.",guarantee,barred,Routes.next_month(st,st.tick))
	for option in [crew,charter,joint]:
		option.hearing_date = Routes.day(st, option.hearing_tick)
	# An inaccessible crossing and no guarantor used to leave only the
	# automatic concession. The workers can instead seal their own books.
	# This never invents a journey or counts as a receipt from the far side.
	if not crew.enabled and not joint.enabled and Routes.valid(st,o.home):
		var notice: Array = sheet.custody
		var locked := local.duplicate()
		locked.cargo = "Local register"
		locked.arrival_reason = "No travel required. " + barred
		locked.days = 0
		var until: String = charter.hearing_date
		var closure := "The counter, route and station stay closed until %s. No new shifts." % until
		var station := Record.station(st,st.civic.sites[o.home].station_id)
		if not station.get("on_air",false):
			closure = "No counter, route or new shifts until %s. The station is already silent." % until
		var hold := Routes.alternative("custody",notice[0],
			"Seal the register in %s. %s keep the keys. No crew or guarantee needed." % [o.home_city,o.workers],closure,
			"If the desk survives, it reopens to everyone at the hearing. Travel bans and radio restrictions still apply.",
			locked,"",charter.hearing_tick)
		hold.hearing_date = until
		# The desk has three bindings. Keep the unavailable guarantee queryable
		# for existing saved orders and callers checking a proposed signature.
		return [crew,charter,hold,joint] if show_blocked else [crew,charter,hold]
	return [crew,charter,joint]


static func brief(st: SimState, id: String = "", show_blocked := false) -> Dictionary:
	if not Routes.enabled(st) or st.civic.closed:
		return {}
	if id.begins_with("crew/"):
		return Crews.brief(st,id)
	var f: Dictionary = st.civic.field
	var order: Dictionary = f.pending
	if order.is_empty() or (not id.is_empty() and order.id != id) or f.offices[order.chain].state in ["lost","resident"]:
		return {}
	var out := order.duplicate(true)
	for hidden in ["verified","private","goal","crew","charter","joint"]:
		out.erase(hidden)
	out["options"] = _choices(st,f.offices[order.chain],order,show_blocked)
	out["observer"] = st.civic.observer
	out["remaining_ticks"] = maxi(0,int(order.deadline_tick)-st.tick)
	return out


static func opportunities(st: SimState, rid: String = "") -> Array:
	if not Routes.enabled(st) or st.civic.closed:
		return []
	var out := []
	var f: Dictionary = st.civic.field
	var p: Dictionary = f.pending
	if not p.is_empty() and (rid == "" or p.rid == rid):
		out.append({"id":p.id, "kind":"decision", "title":p.title, "speaker":p.speaker, "region_id":p.rid,
			"place_name":p.city, "deadline_tick":p.deadline_tick})
	var available := []
	for row in Crews.roster(st,rid):
		if row.kind in ["return","negotiate"]:
			out.append(row)
		elif row.kind == "dispatch":
			available.append(row)
	# Vary standing opportunities during the opening months. Once hearings
	# begin, prioritise the next districts to make advance work possible.
	if not f.activated and st.civic.months < 7 and not available.is_empty():
		var offset := int(st.civic.months) * 2 % available.size()
		available = available.slice(offset) + available.slice(0,offset)
		return (out+available).slice(0,4)
	# Always surface outstanding returns. Recommend the next two districts
	# without burying the full local roster behind another request.
	for pos in range(int(f.cursor),f.order.size()):
		var region: String = f.order[pos].office
		for row in available:
			if row.chain == region and row not in out:
				out.append(row)
				break
		if out.size() >= 4:
			break
	for row in available:
		if out.size() >= 4:
			break
		if row not in out:
			out.append(row)
	return out


static func _offer(engine) -> void:
	var st: SimState = engine.state
	var f: Dictionary = st.civic.field
	while f.cursor < f.order.size():
		var turn: Dictionary = f.order[int(f.cursor)]
		f.cursor += 1
		var o: Dictionary = f.offices[turn.office]
		var sheet: Dictionary = Routes.book()[o.id]
		var p: Dictionary = sheet.stages[int(turn.stage)].duplicate(true)
		var rid: String = o.home if p.speaker == sheet.home[2] else o.away
		if not Routes.valid(st,rid) or not Routes.valid(st,o.home) or o.state in ["lost","resident"]:
			continue
		var site: Dictionary = st.civic.sites[rid]
		var deadline := st.tick + 48 + (4 if st.era_id == "e2019" else 0)
		var id := "field/%s/%d" % [o.id,turn.stage]
		var previous := Record.get_event(st,o.last_hearing,true)
		var channel := Record.station(st,site.station_id)
		var format: String = {"e1919":"Signed telegram","e2019":"Bureau handover","modern":"Direct message"}[st.era_id]
		p.merge({"id":id,"chain":o.id,"rid":rid,"region_id":rid,"role":site.service,
			"institution":site.institution,"city":site.city,"source_id":p.speaker,"station_id":site.station_id,
			"format":format if channel.get("on_air",false) else "Office copy",
			"previous_event":o.last_hearing,"context":previous.get("text",""),"opened_tick":st.tick,
			"deadline_tick":deadline,"deadline":Routes.day(st,deadline),"default":"charter"})
		p["source_event"] = Routes.file(engine,o,rid,"request",p.title,p.text,o.last_hearing,false,
			{"order_id":id,"source_id":p.speaker,"deadline_tick":deadline,"objection":p.objection})
		f.pending = p
		f.next_offer = -1
		engine._emit({"type":"civic_offer","order_id":id,"region_id":rid,"event_id":p.source_event,
			"deadline_tick":deadline,"observer":st.civic.observer})
		return
	f.next_offer = -1


static func resolve(engine, order_id: String, option: String, destination: String, automatic: bool = false) -> Dictionary:
	var st: SimState = engine.state
	if not Routes.enabled(st) or st.civic.closed or (st.civic.observer and not automatic):
		return Routes.reject("The service is unavailable or under local control.")
	var f: Dictionary = st.civic.field
	if order_id.begins_with("crew/"):
		var prior: int = engine.last_events.size()
		var result := Crews.resolve(engine, order_id, option, destination)
		if result.ok and option == "transfer" and f.pending.get("chain") == order_id.get_slice("/",1):
			_interrupt(engine)
			result.events = engine.last_events.slice(prior)
		return result
	var order: Dictionary = f.pending
	if order.is_empty() or order.id != order_id or (not automatic and st.tick >= order.deadline_tick):
		return Routes.reject("This hearing has closed.")
	var o: Dictionary = f.offices[order.chain]
	if o.state in ["lost","resident"]:
		return Routes.reject("The original crew no longer serves this district.")
	var matches := _choices(st,o,order).filter(func(x):return x.id == option and destination in ["",x.destination])
	if matches.size() != 1:
		return Routes.reject("Select an available destination.")
	var choice: Dictionary = matches.front()
	if not choice.enabled:
		return Routes.reject(choice.reason)
	var first: int = engine.last_events.size()
	var id := Routes.action(engine,o,order,choice,automatic)
	var task := {"id":order.id, "choice":option, "title":order.title, "chain":o.id, "rid":order.rid, "event_id":id,
		"hearing_tick":choice.hearing_tick, "automatic":automatic, "status":"promised", "proof":0,
		"goal":order.goal, "verified":order.verified, "private":order.private, "promise":choice.later,
		"label":choice.label, "cost":choice.cost, "destination":choice.destination}
	if option == "crew":
		var p := _proof(st,o,order.goal)
		if not p.is_empty():
			p.used = true
			task.proof = p.event_id
		else:
			if o.state == "ready":
				Crews.send(st,o,choice,id)
			task["mission"] = o.assignment.cause
	elif option == "joint":
		var partner := Routes.sponsor(st,o)
		Routes.spend(st,partner)
		task["sponsor"] = partner
		o.favour = partner.name
	elif option == "custody":
		# The original hearing can come from abroad. The counter and its
		# custodian live at home even if the far end subsequently goes dark.
		task.rid = o.home
		o.charter = "sealed"
		o.guarantee = false
		Network.line(st,o.line,{"charter":"sealed"},id)
		Network.site(st,o.home,{"access":"sealed","institution":o.workers,"open":false,"on_air":false,"power":false},id)
	else:
		Network.site(st,o.home,{"access":"licensed","institution":o.authority},id)
	f.resolutions.append(task)
	o.decisions.append(id)
	f.pending = {}
	f.next_offer = Routes.next_month(st,st.tick)+12 if f.cursor < f.order.size() else -1
	return Routes.submitted(engine,first,id)


static func _settle(engine, task: Dictionary, ending := false) -> void:
	var st: SimState = engine.state
	var o: Dictionary = st.civic.field.offices[task.chain]
	var charter := "public"
	var text: String = task.verified
	if task.choice == "crew" and task.proof == 0:
		for proof in o.proof:
			if proof.cause == task.get("mission") and proof.target == task.goal and not proof.used and not proof.get("withdrawn", false):
				task.proof = proof.event_id
				proof.used = true
				break
	if task.proof > 0:
		for receipt in o.proof:
			if receipt.event_id == task.proof and receipt.get("withdrawn",false):
				task.proof = 0
	if ending or o.state in ["lost","resident"] or not Routes.valid(st,o.home) or not Routes.valid(st,task.rid):
		task.status = "interrupted"
		text = "The last receipt survived. No decision was entered in the register." if task.proof else "The hearing ended without a signed receipt."
	elif task.choice == "charter":
		task.status = "licensed"
		charter = "private"
		text = task.private
	elif task.choice == "custody":
		task.status = "reopened"
		text = Routes.book()[o.id].custody[1]
	elif task.choice == "joint" and Routes.valid(st,task.sponsor.region_id) and Routes.valid(st,o.away):
		task.status = "shared"
		text = "%s signed the agreement with %s. Both offices retained a copy." % [task.sponsor.name,o.workers]
	elif task.choice == "crew" and task.proof > 0:
		task.status = "witnessed"
	else:
		task.status = "unfulfilled"
		charter = "withdrawn"
		text = "The promised signature never reached %s. %s have withdrawn the public service." % [o.home_city,o.workers]
	var source: String = o.authority if task.choice == "charter" else o.workers
	var id := Routes.file(engine,o,task.rid,"hearing",task.title,text,task.event_id,task.status != "interrupted",
		{"source_id":source,"result":task.status,"order_id":task.id,"choice_id":task.choice,
		"proof_id":task.proof,"decision":task.event_id,"automatic":task.automatic,"promise":task.promise})
	task["settled_event"] = id
	o.last_hearing = id
	o.stage += 1
	st.civic.calendar.append({"tick":st.tick,"date":Routes.day(st,st.tick),"events":[id]})
	if task.status == "interrupted":
		return
	o.standing = {"witnessed":"trusted","licensed":"exclusive","shared":"shared","unfulfilled":"withdrawn","reopened":"recognised"}[task.status]
	o.charter = charter
	o.guarantee = task.status == "witnessed"
	Network.line(st,o.line,{"charter":charter},id)
	Network.site(st,o.home,{"access":"company" if charter=="private" else charter, "open":charter!="withdrawn",
		"institution":source, "on_air":charter!="withdrawn" and (st.era_id!="e1919" or o.state in ["ready","working"]),
		"power":charter!="withdrawn"},id)


static func next_tick(st: SimState) -> int:
	if not Routes.enabled(st) or st.civic.closed:
		return -1
	var f: Dictionary = st.civic.field
	var next := Crews.next_tick(st)
	for value in [f.next_offer,f.pending.get("deadline_tick",-1)]:
		if value > st.tick and (next < 0 or value < next):
			next = value
	for task in f.resolutions:
		if task.status == "promised" and (next < 0 or task.hearing_tick < next):
			next = task.hearing_tick
	return next


static func step(engine) -> void:
	var st: SimState = engine.state
	var f: Dictionary = st.civic.field
	Crews.step(engine)
	if not f.activated:
		if not st.civic.cases.hall.finished or not st.civic.cases.coast.finished:
			return
		f.activated = true
		f.next_offer = st.tick+12
	for task in f.resolutions:
		if task.status == "promised" and st.tick >= task.hearing_tick:
			_settle(engine,task)
	if not f.pending.is_empty():
		if f.offices[f.pending.chain].state in ["lost","resident"] or not Routes.valid(st,f.pending.rid) or not Routes.valid(st,f.offices[f.pending.chain].home):
			_interrupt(engine)
		elif st.tick >= f.pending.deadline_tick:
			resolve(engine, f.pending.id, f.pending.default, "", true)
	if f.next_offer >= 0 and st.tick >= f.next_offer and f.pending.is_empty():
		_offer(engine)


static func _interrupt(engine) -> void:
	var st: SimState = engine.state
	var f: Dictionary = st.civic.field
	var p: Dictionary = f.pending
	Routes.file(engine,f.offices[p.chain],p.rid,"interrupted",p.title,
		"The original request is on file. No ruling was received.",p.source_event,false)
	f.pending = {}
	f.next_offer = Routes.next_month(st,st.tick)+12


static func close(engine) -> void:
	var st: SimState = engine.state
	if not Routes.enabled(st):
		return
	var f: Dictionary = st.civic.field
	if not f.pending.is_empty():
		_interrupt(engine)
	for task in f.resolutions:
		if task.status == "promised":
			_settle(engine,task,true)
	for o in f.offices.values():
		if o.state in ["working","visiting","stranded","outbound","returning"]:
			var event := Routes.file(engine,o,o.home,"interrupted",o.team,
				"No later handover was recorded for %s." % o.team,o.last_event,false)
			o.state = "interrupted"
			o.next_tick = -1
			Network.line(st,o.line,{"trip":"interrupted"},event)
	f.next_offer = -1

