extends SceneTree

const Lab := preload("res://tests/foundations/Lab.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Routes := preload("res://src/sim/FieldRoutes.gd")
const Network := preload("res://src/sim/CivicNetwork.gd")
var checks := 0
var failed := 0


func _initialize():
	if not Lab.isolated():
		printerr("Run with python tests/run_foundations.py")
		quit(1)
		return
	run.call_deferred()


func verify(condition, key):
	checks += 1
	if not condition:
		failed += 1
		if failed <= 20:
			printerr("FAIL ",key)


func start(era: String, initial_seed: int = 4140, witness := false) -> SimEngine:
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign({"era":era,"seed":initial_seed,"story_id":"world","starting_region_id":"ury",
		"civic_observer":witness, "civic":true,"cases":false})
	var st := e.state
	verify(Civic.enabled(st) and Civic.roster(st).size() == 12,"districts")
	verify(Civic.stations(st).size() == 30 and Civic.routes(st).size() == 18,"network")
	verify(Civic.routes(st).all(func(x):return x.charted and x.open),"atlas")
	verify(st.civic.field.order[0].office == "ferryman","local priority")
	verify(Civic.validate(st.civic,st.record.events.size()).ok,"initial validation")
	return e


func advance(e: SimEngine, until: int):
	while e.state.tick < until:
		e.state.tick += 1
		e.last_events.clear()
		Civic.step(e)


func resume(e: SimEngine):
	var path := "user://field-%d.json" % e.state.tick
	verify(SaveManager.save_campaign(path,e.state).ok,"write during assignment")
	var load_result := SaveManager.load_campaign(path)
	verify(load_result.ok,"read assignment")
	if load_result.ok:
		verify(load_result.sim_state.civic == e.state.civic and load_result.sim_state.record == e.state.record,"exact save")
		e.load_state(load_result.sim_state)


func journey(era: String):
	var e := start(era)
	var st := e.state
	var roster := Civic.roster(st)
	var first: Dictionary = roster[0]
	var req := Civic.brief(st,first.id)
	verify(req.options.size()==2 and req.default=="","optional dispatch")
	var trip := Civic.preview(st, first.id,"away",first.to_id)
	verify(trip.enabled and trip.city==first.city and trip.arrival_tick>0,"journey")
	verify(e.resolve_civic(first.id,"away",first.to_id).ok,"send")
	verify(not e.resolve_civic(first.id,"away").ok,"stale id")
	verify(e.resolve_civic(roster[1].id,"home").ok,"second crew")
	var denial := Civic.preview(st,roster[2].id,"home")
	verify(not denial.enabled and not denial.reason.is_empty() and not e.resolve_civic(roster[2].id,"home").ok,"shared permits")
	verify(Civic.summary(st).authorizations.available==0,"two active crews")
	verify(Civic.roster(st,first.to_id).size()==1 and Civic.place(st,first.from_id).crew=="travelling","place state")
	var access := Record.station(st,first.from_id+"_desk")
	verify(access.on_air == (era!="e1919") and (era!="e2019" or not access.outside_live),"era effects")
	advance(e,1)
	resume(e)
	st=e.state
	advance(e,trip.arrival_tick)
	var arrival: Dictionary = Civic.roster(st,first.to_id)[0]
	verify(arrival.kind=="negotiate" and arrival.state=="visiting","arrival")
	verify(Civic.evidence(st,first.chain).size()==1 and Civic.opportunities(st).has(arrival),"searchable proof + return")
	verify(e.resolve_civic(arrival.id,"extend").ok,"extension")
	var stay: Dictionary = Civic.roster(st,first.to_id)[0]
	verify(stay.guarantee and stay.deadline_tick==arrival.deadline_tick+126,"terms")
	verify(not e.resolve_civic(stay.id,"extend").ok,"only one extension")
	verify(e.resolve_civic(stay.id,"return").ok,"early return")
	var returning: Dictionary = Civic.roster(st,first.from_id)[0]
	verify(returning.state=="returning" and not returning.guarantee and returning.standing=="broken","trust cost")
	advance(e,returning.deadline_tick)
	verify(Civic.roster(st,first.from_id)[0].state=="ready" and Civic.place(st,first.from_id).on_air,"home")
	verify(Civic.place(st,first.to_id,trip.arrival_tick-1).guests==0 and Civic.place(st,first.to_id).guests==0,"historical state")
	verify(Civic.routes(st,trip.arrival_tick-1).any(func(x):return x.id==first.route and x.trip=="in_transit"),"journey retained")
	return trip.arrival_tick


func advance_assignment():
	var e := start("modern",4140,true)
	var st := e.state
	while not st.civic.field.activated and st.tick<1530:
		advance(e,st.tick+1)
	verify(st.civic.field.activated,"activate appointments")
	Civic.observe(st,false)
	verify(st.civic.observed and not Civic.observing(st),"witness history retained")
	var crew: Dictionary = Civic.roster(st,"ury")[0]
	verify(e.resolve_civic(crew.id,"away").ok,"early departure")
	advance(e,st.tick+24)
	var b := Civic.brief(st)
	verify(b.id=="field/ferryman/0" and Civic.preview(st,b.id,"crew").arrival_reason=="Already witnessed.","advance receipt")
	verify(e.resolve_civic(b.id,"crew").ok,"receipt accepted")
	var current: Dictionary = Civic.roster(st,"ury")[0]
	verify(current.receipts.is_empty() and e.resolve_civic(current.id,"return").ok,"recall cancels receipt")
	advance(e,st.civic.field.resolutions.front().hearing_tick)
	verify(st.civic.field.resolutions.front().status=="unfulfilled","witness withdrew")
	var denied: Dictionary = Civic.roster(st,"ury")[0]
	verify(not Civic.preview(st,denied.id,"away").enabled and e.resolve_civic(denied.id,"home").ok,"local repair")
	advance(e,st.tick+24)
	verify(Civic.place(st,"ury").open and Civic.place(st,"ury").access=="public","home duty restores service")


func restrictions():
	var e := start("modern")
	var st := e.state
	var crew: Dictionary = Civic.roster(st,"ury")[0]
	var view := Civic.preview(st,crew.id,"away")
	verify(e.resolve_civic(crew.id,"away").ok,"outbound")
	st.regions.arg.sea_open=false
	advance(e,view.arrival_tick)
	verify(Civic.evidence(st,crew.chain).is_empty(),"cancellation leaves no proof")
	var again: Dictionary = Civic.roster(st,"arg")[0]
	verify(not Civic.preview(st,again.id,"away").enabled and Civic.preview(st,again.id,"home").enabled,"fallback")
	st.regions.arg.sea_open=true
	advance(e,st.tick+6)
	verify(e.resolve_civic(again.id,"away").ok,"reopened route")
	advance(e,Civic.roster(st,"arg")[0].deadline_tick)
	st.regions.arg.sea_open=false
	advance(e,Civic.roster(st,"arg")[0].deadline_tick)
	var stranded: Dictionary = Civic.roster(st,"arg")[0]
	verify(stranded.state=="stranded" and not e.resolve_civic(stranded.id,"return").ok,"no teleport")
	verify(e.resolve_civic(stranded.id,"transfer").ok,"release permit")
	verify(Civic.summary(st).authorizations.available==2 and not Civic.place(st,"ury").open,"new custody")
	verify(Civic.roster(st,"arg")[0].state=="resident" and Civic.place(st,"arg").crew=="resident","permanent")
	var f: Dictionary = st.civic.field.duplicate(true)
	st.civic.field.version=9
	verify(Civic.validate(st.civic,st.record.events.size()).get("state")=="future","future field")
	st.civic.field=f
	st.civic.field.offices.ferryman.erase("assignment")
	verify(not Civic.validate(st.civic,st.record.events.size()).ok,"missing assignment")


func silence():
	var e := start("e2019")
	var st := e.state
	advance(e,2)
	var id := Record.append(st,{"kind":"test","visibility":"private"})
	verify(Civic.silence(st,"deu","Staff withdrew",id),"permanent")
	verify(Civic.silence(st,"ury","Fault",id,4),"temporary")
	verify(not Civic.place(st,"ury").on_air and Civic.place(st,"ury",1).on_air,"prior recording")
	advance(e,4)
	verify(Civic.place(st,"ury").on_air and not Civic.place(st,"ury",3).on_air,"recovered")
	verify(not Civic.silence(st,"deu","Fault",id,8),"no timer on permanent")
	Network.site(st,"deu",{"on_air":true,"access":"open"},id)
	verify(not Civic.place(st,"deu").on_air,"repair does not reopen")
	var withheld := e.post_report({"kind":"test","station_id":"berlin_hall","region_id":"deu","visibility":"public"})
	verify(Record.get_event(st,withheld).is_empty() and Record.get_event(st,withheld,true).withheld,"no false broadcast")
	var crew: Dictionary = Civic.roster(st,"ury")[0]
	verify(e.resolve_civic(crew.id,"home").ok,"early duty")
	st.status="victory"
	Civic.conclude(e)
	verify(Civic.roster(st,"ury")[0].state=="interrupted","seal pending duty")
	verify(Civic.stations(st).all(func(x):return not x.on_air),"silence at end")
	verify(Civic.next_tick(st)<0 and Civic.opportunities(st).is_empty(),"sealed")


func hearings(era: String, policy: String):
	var e := start(era,4140,policy=="observer")
	var st := e.state
	var before := st.rng_state
	var decisions := []
	var max_gap := 0
	var last := 0
	var field := 0
	var took_joint := false
	while st.tick < 8500:
		var due := Civic.next_tick(st)
		if due<0:
			break
		verify(due > st.tick, "progress")
		if due <= st.tick: break
		advance(e,due)
		var b := Civic.brief(st)
		if b.is_empty() or b.id in decisions: continue
		max_gap=maxi(max_gap,st.get_day()-last)
		last=st.get_day()
		decisions.append(b.id)
		verify(b.options.size()==3 and b.speaker!="" and b.role!="" and b.deadline_tick>st.tick,"authored request")
		verify(Civic.preview(st,b.id,b.default).enabled,"available fallback")
		var preferred: String = b.default
		if b.id.begins_with("field/"):
			field+=1
			if field==1 and policy=="crew":
				resume(e)
				st=e.state
				verify(Civic.brief(st)==b,"resume hearing")
			verify(not b.has("verified") and not b.has("private"),"no spoiler")
			verify(Civic.opportunities(st)[0].id==b.id,"available from desk")
			for option in b.options:
				verify(option.cost!="" and option.later!="" and option.city!="" and option.arrival_reason!="" and option.hearing_date!="","terms")
				verify(Civic.preview(st,b.id,option.id,option.destination)==option,"preview")
				verify(Civic.preview(st,b.id,option.id,"xxx").is_empty(),"no forged destinations")
			if policy=="crew":
				if field%4==0 and Civic.preview(st,b.id,"joint").enabled:
					preferred="joint"
					took_joint=true
				elif Civic.preview(st,b.id,"crew").enabled:
					preferred="crew"
		if policy=="observer":
			verify(not e.resolve_civic(b.id,preferred).ok,"witness")
		else:
			verify(e.resolve_civic(b.id,preferred).ok,"decision "+b.id)
			verify(not e.resolve_civic(b.id,preferred).ok,"stale")
	var tasks: Array = st.civic.field.resolutions
	var counts := {}
	for task in tasks:
		counts[task.status]=counts.get(task.status,0)+1
		verify(task.status!="promised" and task.settled_event>0,"real consequence")
		if task.status=="witnessed":
			verify(Record.get_event(st,task.proof,true).moment=="delivery","signed proof")
	verify(st.rng_state==before and Civic.next_tick(st)<0,"independent deterministic time")
	verify(decisions.size()==44 and field==36 and tasks.size()==36,"complete roster")
	verify(Civic.summary(st).commitments.is_empty() and max_gap<=34 and last>1200,"pace")
	verify(Civic.validate(st.civic, st.record.events.size()).ok,"finished validation")
	if policy=="crew":
		verify(took_joint and counts.get("witnessed",0)>18 and counts.get("shared",0)>0,"cross-border guarantee")
	else:
		verify(counts.get("licensed",0)==36 and st.action_log.is_empty(),"observer policy")
	var open := Civic.routes(st).filter(func(x):return x.open).size()
	print("TRACE ",era," ",policy," decisions ",decisions.size()," day ",st.get_day()," longest gap ",max_gap," routes ",open," outcomes ",counts)
	return {"open":open,"decisions":decisions,"calendar":st.civic.calendar}


func custody(era: String):
	var e := start(era,4140,true)
	var st := e.state
	# Let the local authorities spend the first eight months without
	# securing a guarantee, then close the crossing for the next job.
	while not st.civic.field.activated and st.tick<1530:
		advance(e,st.tick+1)
	Civic.observe(st,false)
	st.regions.ury.sea_open=false
	advance(e,st.civic.field.next_offer)
	var b := Civic.brief(st)
	verify(b.id=="field/ferryman/0" and b.default=="charter","ordinary fallback")
	verify(not Civic.preview(st,b.id,"crew").enabled and not Civic.preview(st,b.id,"joint").enabled,"no forged passage")
	var protect := Civic.preview(st,b.id,"custody")
	verify(protect.enabled and b.options.size()==3 and protect.cost.contains(protect.hearing_date),"dated closure")
	var before := st.tick
	var copy := SimState.from_dict(bytes_to_var(var_to_bytes(st.to_dict())))
	verify(Civic.silence(st,"ury","Final service telegram",b.source_event),"locked transmitter")
	verify(Civic.preview(st,b.id,"custody").cost.contains("already silent"),"silence reflected")
	verify(e.resolve_civic(b.id,"custody").ok,"seal local books")
	verify(not Civic.place(st,"ury").open and not Civic.place(st,"ury").power,"actual closure")
	var crew: Dictionary=Civic.roster(st,"ury")[0]
	verify(not e.resolve_civic(crew.id,"home").ok,"shift cannot evade the closure")
	var due: int=protect.hearing_tick
	resume(e)
	st=e.state
	advance(e,due-1)
	verify(not Civic.place(st,"ury").open,"held through the night")
	advance(e,due)
	verify(Civic.place(st,"ury").access=="public" and Civic.place(st,"ury").open,"public again")
	verify(not Civic.place(st,"ury",before).open and not Civic.place(st,"ury").on_air,"history and permanent silence")
	verify(not st.civic.lines.field_ferryman.open and Civic.evidence(st,"ferryman").is_empty(),"no imaginary return or witness")
	verify(st.civic.field.resolutions[0].status=="reopened" and not st.civic.field.offices.ferryman.guarantee,"custody outcome")
	var automatic:=SimEngine.new(e.data)
	automatic.load_state(copy)
	advance(automatic,due)
	verify(automatic.state.civic.field.resolutions[0].status=="licensed","unanswered stays private")


func run():
	var travel := []
	for era in ["modern","e2019","e1919"]:
		custody(era)
		travel.append(journey(era))
		var a = hearings(era,"crew")
		var b = hearings(era,"observer")
		verify(a.decisions==b.decisions and a.open>b.open,"same docket, different geography")
		await process_frame
	verify(travel==[24,30,36],"different era transport")
	advance_assignment()
	restrictions()
	silence()
	verify(start("modern",900).state.civic.field.order != start("modern",500).state.civic.field.order,"varied schedule")
	print("Field checks ",checks," failures ",failed)
	quit(1 if failed else 0)
