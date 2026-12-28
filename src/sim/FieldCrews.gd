extends RefCounted

## Local staff, two shared authorizations and the terms of their return.
## Every actionable roster row expires when that crew changes assignment.
const Routes := preload("res://src/sim/FieldRoutes.gd")
const Network := preload("res://src/sim/CivicNetwork.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")


static func _assign(office: Dictionary, status: String, location: String, when: int) -> void:
	office.state = status
	office.location = location
	office.next_tick = when
	office.serial += 1


static func key(office: Dictionary) -> String:
	return "crew/%s/%d" % [office.id, office.serial]


static func authorise(st: SimState, office: Dictionary, target: String) -> String:
	if not Routes.valid(st, office.home):
		return "No staffed home office."
	if office.state != "ready":
		return "The crew is already committed."
	if office.charter == "sealed":
		return "The workers sealed this desk until the hearing."
	if Routes.available(st) < 1:
		return "Both authorizations are in use. Wait for a return or release a crew."
	if target == "away":
		return Routes.restriction(st, office)
	return ""


static func roster(st: SimState, rid: String = "") -> Array:
	if not Routes.enabled(st):
		return []
	var rows := []
	var free := Routes.available(st)
	var outside: bool = st.civic.closed or st.status != "ongoing"
	for office in st.civic.field.offices.values():
		if rid != "" and rid not in [office.home, office.away]:
			continue
		var job: Dictionary = office.assignment
		var action := ""
		if not outside:
			match office.state:
				"ready": action = "dispatch"
				"visiting": action = "negotiate" if not job.extended else "return"
				"stranded": action = "return"
		var reason := ""
		if office.state == "ready":
			reason = authorise(st, office, "home")
		elif action == "":
			reason = str(job.get("reason", "This crew is on duty."))
		elif office.state == "stranded":
			reason = Routes.restriction(st, office, true)
		var signed := []
		for receipt in office.proof:
			if not receipt.used and not receipt.get("withdrawn",false) and receipt.tick + 270 >= st.tick:
				signed.append({"event_id":receipt.event_id, "region_id":office[receipt.target],
					"valid_until":int(receipt.tick)+270, "date":Routes.day(st,int(receipt.tick)+270)})
		var rid_now: String = office.location if office.location != "" else job.get("destination", office.home)
		rows.append({"id": key(office), "chain":office.id, "kind":action, "name":office.team,
			"title":office.team, "speaker":st.civic.sites[rid_now].holder, "state":office.state,
			"region_id":rid_now, "place_name":st.civic.sites[rid_now].city, "location":office.location,
			"from_id":office.home, "to_id":office.away, "from_city":office.home_city, "city":office.away_city,
			"route":office.line, "standing":office.standing, "authority":office.authority,
			"workers":office.workers, "charter":office.charter, "guarantee":office.guarantee,
			"deadline_tick":office.next_tick, "deadline":Routes.day(st,office.next_tick),
			"reason":reason, "restriction":reason, "available":free, "limit":Routes.LIMIT,
			"proof_count":office.proof.size(), "receipts":signed, "sponsored_by":office.favour, "event_id":office.last_event, "order":office.stage})
	return rows


static func _dispatch(st: SimState, o: Dictionary) -> Array:
	var sheet: Dictionary = Routes.book()[o.id]
	var trip := Routes.trip(st, o, o.away)
	var local := Routes.trip(st, o, o.home)
	var days := int(trip.days) * 2 + 22
	var send := Routes.alternative("away", "Send to " + str(o.away_city),
		"Send %s with %s from %s. The %s can receive a witness." % [o.team, sheet.cargo, o.home_city, sheet.away[3].to_lower()],
		"One authorization for about %d days. The source desk loses its crew." % days,
		"Negotiate a longer stay for a guarantee or call them back once they arrive.", trip, authorise(st, o, "away"))
	var stay := Routes.alternative("home", "Staff " + str(o.home_city),
		"Put an independent witness at the %s." % str(sheet.home[3]).to_lower(),
		"One authorization for %d days. The crew cannot take another job." % (local.days + 17),
		"Reopen the local desk and restore a public route if the institution still stands.", local, authorise(st, o, "home"))
	stay.cargo = "Local duty"
	return [send, stay]


static func _returns(st: SimState, o: Dictionary) -> Array:
	var job: Dictionary = o.assignment
	var reason := Routes.restriction(st, o, true)
	var route := Routes.trip(st, o, o.home, true)
	var here := Routes.trip(st, o, o.away, true)
	var early: bool = o.state == "visiting" and st.tick < job.return_by
	var cost := "Leave early. The host withdraws the receipt and any unspent guarantee." if early else "The authorization stays in use until the journey ends."
	var back := Routes.alternative("return", "Bring the crew home",
		"Return from %s to %s by the %s." % [o.away_city, o.home_city, Routes.book()[o.id].terrain],
		cost, "Restore the home service on arrival.", route, reason, -1, true)
	back.cargo = o.team
	var refusal := ""
	if job.extended:
		refusal = "The workers have already agreed to one extension."
	elif o.standing in ["withdrawn", "broken"]:
		refusal = "The workers require a public home shift before extending another loan."
	elif o.state == "stranded":
		refusal = "The host cannot guarantee a return while the route is closed."
	var stay := Routes.alternative("extend", "Trade time for a signature",
		"Give %s an extra 21 days. Its staff countersign the next agreement." % o.away_city,
		"Keep one authorization and the crew away. Only one extension is permitted.",
		"The receiving desk can guarantee one agreement elsewhere.", here, refusal)
	stay.arrival_tick = job.return_by + 126
	stay.arrival_date = Routes.day(st, stay.arrival_tick)
	stay.arrival_reason = "New date for the return journey."
	var release := Routes.alternative("transfer", "Leave the crew in " + str(o.away_city),
		"Release one authorization immediately. The receiving office gains a permanent crew.",
		"The home service loses its team for the remainder of the campaign.",
		"The crew cannot return. Any open hearing in this district is cancelled.", here, "")
	release.arrival_tick = st.tick
	release.arrival_date = Routes.day(st, st.tick)
	release.arrival_reason = "A permanent transfer takes effect today."
	return [back, stay, release]


static func brief(st: SimState, id: String) -> Dictionary:
	if not Routes.enabled(st) or st.civic.closed or not id.begins_with("crew/"):
		return {}
	var o: Dictionary = st.civic.field.offices.get(id.get_slice("/", 1), {})
	if o.is_empty() or key(o) != id or o.state not in ["ready","visiting","stranded"]:
		return {}
	var local: bool = o.state == "ready"
	var rid: String = o.home if local else o.away
	var site: Dictionary = st.civic.sites[rid]
	var previous := Record.get_event(st, o.last_event, true)
	var options := _dispatch(st, o) if local else _returns(st, o)
	var info := "%d of %d authorizations available. %s" % [Routes.available(st), Routes.LIMIT, o.name]
	var text := "%s can staff our counter or travel to %s. Which service needs a witness?" % [o.team, o.away_city]
	if not local:
		text = "%s are posted in %s. Their return matters to %s." % [o.team, o.away_city, o.workers]
	if o.state == "stranded":
		text += " " + Routes.restriction(st, o, true)
	if local:
		text += " Hold a signed receipt for up to 45 days. Bring it to a hearing for the same desk."
	return {"id":id, "chain":o.id, "rid":rid, "region_id":rid, "speaker":site.holder,
		"role":site.service, "title":o.team, "text":text, "objection":info,
		"default":"" if local else "return", "source_id":site.holder, "station_id":site.station_id,
		"city":site.city, "institution":site.institution, "opened_tick":o.assignment.get("depart_tick",st.tick),
		"deadline_tick":o.next_tick, "deadline":Routes.day(st,o.next_tick), "remaining_ticks":maxi(0,int(o.next_tick)-st.tick),
		"source_event":o.last_event, "previous_event":o.last_event, "format":"Duty roster",
		"context":previous.get("text",""), "observer":st.civic.observer, "options":options}


static func send(st: SimState, o: Dictionary, option: Dictionary, cause: int) -> void:
	var away: bool = option.destination == o.away
	var job := {"cause":cause, "target":"away" if away else "home", "destination":option.destination,
		"depart_tick":st.tick, "arrival_tick":option.arrival_tick, "return_by":int(option.arrival_tick)+(132 if away else 102),
		"extended":false, "proof":0, "recalled":false}
	o.assignment = job
	_assign(o, "outbound" if away else "working", "" if away else o.home, job.arrival_tick)
	var changes := {"crew":"travelling" if away else "working"}
	if away and st.era_id == "e2019":
		changes["truck"] = "away"
	if away and st.era_id == "e1919":
		changes["on_air"] = false
	Network.site(st, o.home, changes, cause)
	if away:
		Network.line(st, o.line, {"trip":"in_transit", "reverse":false, "depart_tick":st.tick,
			"arrival_tick":job.arrival_tick, "cargo":option.cargo}, cause)


static func _start_return(st: SimState, o: Dictionary, event: int) -> void:
	var trip := Routes.trip(st, o, o.home, true)
	o.assignment.arrival_tick = trip.arrival_tick
	_assign(o, "returning", "", trip.arrival_tick)
	Network.site(st, o.away, {"crew":"present", "guests":0}, event)
	Network.line(st, o.line, {"trip":"in_transit", "reverse":true, "depart_tick":st.tick,
		"arrival_tick":trip.arrival_tick, "cargo":o.team}, event)


static func resolve(engine, order_id: String, choice_id: String, destination: String) -> Dictionary:
	var st: SimState = engine.state
	var request := brief(st, order_id)
	if request.is_empty():
		return Routes.reject("That assignment has already changed.")
	var o: Dictionary = st.civic.field.offices[request.chain]
	var matches: Array = request.options.filter(func(item):return item.id == choice_id and destination in ["", item.destination])
	if matches.size() != 1:
		return Routes.reject("Check the destination and the current roster.")
	var choice: Dictionary = matches.front()
	if not choice.enabled:
		return Routes.reject(choice.reason)
	var first: int = engine.last_events.size()
	var event := Routes.action(engine, o, request, choice, false)
	match choice_id:
		"away","home":
			send(st, o, choice, event)
		"return":
			if o.state == "visiting" and st.tick < o.assignment.return_by:
				o.standing = "broken"
				o.guarantee = false
				o.assignment.recalled = true
				for receipt in o.proof:
					if receipt.cause == o.assignment.cause:
						receipt["withdrawn"] = true
			_start_return(st, o, event)
		"extend":
			o.assignment.extended = true
			o.assignment.return_by += 126
			o.guarantee = true
			o.standing = "trusted"
			_assign(o, "visiting", o.away, o.assignment.return_by)
			Network.site(st, o.away, {"crew":"extended visit"}, event)
		"transfer":
			o.standing = "transferred"
			o.charter = "private"
			o.guarantee = false
			_assign(o, "resident", o.away, -1)
			Network.site(st, o.away, {"crew":"resident","institution":o.workers},event)
			Network.site(st, o.home, {"crew":"absent","open":false,"on_air":false,"access":"closed"},event)
			Network.line(st, o.line, {"charter":"private","trip":"transferred"},event)
	return Routes.submitted(engine, first, event)


static func _home(st: SimState, o: Dictionary, event: int) -> void:
	_assign(o, "ready", o.home, -1)
	o.assignment = {}
	Network.site(st, o.home, {"crew":"present","truck":"home","on_air":o.charter not in ["withdrawn","closed","sealed"]},event)
	Network.line(st, o.line, {"trip":"idle","cargo":"","reverse":false,"arrival_tick":-1,"depart_tick":-1},event)


static func _stranded(engine, o: Dictionary, reason: String) -> void:
	var st: SimState = engine.state
	var event := Routes.file(engine,o,o.away,"stranded",o.team,
		reason + " The receiving office has retained the crew’s return papers.",o.last_event,false)
	_assign(o,"stranded",o.away,-1)
	o.assignment["reason"] = reason
	Network.line(st,o.line,{"trip":"stranded"},event)
	Network.site(st,o.away,{"crew":"stranded"},event)


static func _arrive(engine, o: Dictionary) -> void:
	var st: SimState = engine.state
	var away: bool = o.state == "outbound"
	var issue := Routes.restriction(st,o) if away else ""
	if issue != "":
		var cancelled := Routes.file(engine,o,o.home,"failure",o.team,
			issue + " The crew returned without a signature.",o.assignment.cause,false)
		_home(st,o,cancelled)
		return
	var sheet: Dictionary = Routes.book()[o.id]
	var rid: String = o.away if away else o.home
	var contact: String = st.civic.sites[rid].holder
	var text: String = sheet.proof if away else sheet.home_proof
	var commission := Record.get_event(st, o.assignment.cause, true)
	var id := Routes.file(engine,o,rid,"delivery",sheet.team,text,o.assignment.cause,true,
		{"order_id":commission.get("order_id",""), "choice_id":commission.get("choice_id",""),
		"transcript":text,"witness_ids":[contact],"reliability":"witnessed","duty":o.assignment.target})
	var proof := {"event_id":id,"tick":st.tick,"target":o.assignment.target,"cause":o.assignment.cause,"used":false}
	o.proof.append(proof)
	o.deliveries += 1
	o.assignment.proof = id
	if away:
		_assign(o,"visiting",o.away,o.assignment.return_by)
		Network.line(st,o.line,{"trip":"delivered"},id)
		Network.site(st,o.away,{"crew":"visiting","open":true,"power":true,"guests":int(sheet.seats)},id)
	else:
		_assign(o,"working",o.home,o.assignment.return_by)
		if o.charter == "sealed":
			Network.site(st,o.home,{"crew":"on duty"},id)
			return
		o.charter = "public"
		o.standing = "recognised"
		Network.line(st,o.line,{"charter":"public"},id)
		Network.site(st,o.home,{"crew":"on duty","open":true,"access":"public","power":true,"on_air":true,"institution":o.workers},id)


static func step(engine) -> void:
	var st: SimState = engine.state
	for o in st.civic.field.offices.values():
		if o.state in ["lost","resident"]:
			continue
		if st.tick % 6 == 0:
			if not Routes.valid(st, o.home) or (o.state in ["visiting","stranded"] and not Routes.valid(st,o.away)):
				var lost := Routes.file(engine,o,o.home,"interrupted",o.team,
					"No further contact was recorded with this crew.",o.last_event,false)
				o.guarantee = false
				o.standing = "interrupted"
				_assign(o,"lost","",-1)
				Network.line(st,o.line,{"trip":"interrupted","charter":"closed"},lost)
				continue
			if o.state == "stranded" and Routes.restriction(st,o,true) == "":
				_start_return(st,o,o.last_event)
		if o.next_tick < 0 or o.next_tick > st.tick:
			continue
		match o.state:
			"outbound","working":
				if o.assignment.proof == 0:
					_arrive(engine,o)
				else:
					_home(st,o,o.last_event)
			"visiting","returning":
				var issue := Routes.restriction(st,o,true)
				if issue != "":
					_stranded(engine,o,issue)
				elif o.state == "visiting":
					_start_return(st,o,o.last_event)
				else:
					var event := Routes.file(engine,o,o.home,"return",o.team,
						"%s have returned to %s. Their authorization is available." % [o.team,o.home_city],o.last_event,false)
					_home(st,o,event)


static func next_tick(st: SimState) -> int:
	var next := -1
	for o in st.civic.field.offices.values():
		if o.next_tick > st.tick and (next < 0 or o.next_tick < next):
			next = o.next_tick
	return next

