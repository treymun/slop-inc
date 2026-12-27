extends SceneTree

const Lab := preload("res://tests/foundations/Lab.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
var checks := 0
var failed := 0


func _initialize():
	if not Lab.isolated():
		printerr("Run with python tests/run_foundations.py")
		quit(1)
		return
	run.call_deferred()


func verify(condition,key):
	checks += 1
	if not condition:
		failed += 1
		if failed <= 15:
			printerr("FAIL ",key)


func campaign(era: String, local: bool):
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign({"era":era,"story_id":"world","seed":7712,"starting_region_id":"egy",
		"civic":true,"cases":false,"civic_observer":local,"difficulty_id":"standard"})
	var st := e.state
	var sequence := []
	var max_gap := 0
	var last := 0
	var changed := 0
	var fallback := 0
	var began := Time.get_ticks_msec()
	while st.status=="ongoing" and st.get_day()<540:
		var events := e.step_tick()
		if not Story.pending(st).is_empty():
			if Story.pending(st).get("kind")=="ending": Story.acknowledge(st)
			else: verify(Story.decide(e,0),"world decision")
		if events.any(func(ev):return ev.type=="civic_offer"):
			var req := Civic.brief(st)
			verify(not req.is_empty(),"actual hearing")
			sequence.append(req.id)
			max_gap=maxi(max_gap,st.get_day()-last)
			last=st.get_day()
			var order: String = req.default
			verify(Civic.preview(st,req.id,req.default).enabled,"fallback available")
			if not local:
				if req.id.begins_with("field/"):
					if Civic.preview(st,req.id,"crew").enabled:
						order="crew"
						changed += 1
					elif Civic.preview(st,req.id,"joint").enabled:
						order="joint"
						changed += 1
					else:
						fallback+=1
				verify(e.resolve_civic(req.id,order).ok,"resolve " + req.id)
		if st.tick==1542:
			var path := "user://long.json"
			verify(SaveManager.save_campaign(path,st).ok,"write live")
			var loaded := SaveManager.load_campaign(path)
			verify(loaded.ok and loaded.sim_state.civic==st.civic and loaded.sim_state.record==st.record,"load live")
			e.load_state(loaded.sim_state)
			st=e.state
		if st.tick%360==0: await process_frame
	var hearings: Array = st.civic.field.resolutions
	var signatures := hearings.filter(func(x):return x.status=="witnessed").size()
	var readings := Record.reports(st,{"kind":"civic"})
	var accessible := Civic.routes(st).filter(func(x):return x.open).map(func(x):return x.id)
	print("TRACE ",era," ","local" if local else "staffed"," day ",st.get_day()," ",st.status," hearings ",hearings.size(),
		" changes ",changed," fallback ",fallback," witnessed ",signatures," gap ",max_gap,
		" routes ",accessible.size()," published ",readings.size()," elapsed ",Time.get_ticks_msec()-began,"ms")
	verify(st.get_day()>365 and hearings.size()>=4,"through year one")
	verify(max_gap<=35 and sequence.size()>12,"live pace")
	verify(readings.all(func(x):return x.visibility=="public" and x.published_tick<=st.tick),"published only")
	if not local: verify(changed>0 and signatures>0,"agency")
	return {"signatures":signatures,"rng":st.rng_state,"routes":accessible,"orders":sequence}


func run():
	for era in ["modern","e1919","e2019"]:
		var a = await campaign(era,false)
		var b = await campaign(era,true)
		verify(a.rng==b.rng and a.orders==b.orders,"common schedule")
		verify(a.signatures>b.signatures and a.routes!=b.routes,"distinct services")
	print("Live field checks ",checks," failures ",failed)
	quit(1 if failed else 0)
