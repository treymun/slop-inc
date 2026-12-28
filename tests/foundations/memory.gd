extends SceneTree

const Lab := preload("res://tests/foundations/Lab.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Code := preload("res://src/sim/ChallengeCode.gd")
const Ledger := preload("res://src/core/CareerLedger.gd")
var checks := 0
var failures := 0


func _initialize():
	if not Lab.isolated():
		printerr("Run with python tests/run_foundations.py")
		quit(1)
		return
	run.call_deferred()


func verify(condition, key):
	checks+=1
	if not condition:
		failures+=1
		if failures<20: printerr("FAIL ",key)


func start(witness := false, era: String = "modern") -> SimEngine:
	var cfg := {"era":era,"civic":true,"civic_observer":witness,"cases":false,
		"story_id":"world","seed":9501,"starting_region_id":"ury","strain_name":"Where the children left their gloves"}
	var e := SimEngine.new()
	e.start_new_campaign(cfg)
	var gs = root.get_node("GameState")
	gs.start_run(e.state,cfg)
	return e


func advance(e: SimEngine, tick: int):
	while e.state.tick<tick:
		e.state.tick+=1
		e.last_events.clear()
		Civic.step(e)


func finish(e: SimEngine, outcome: String, day := 844):
	var st := e.state
	st.tick=day*6
	st.status=outcome
	st.end_tick=st.tick
	st.end_reason="The last record from the campaign."
	st.final_score=1000
	Civic.conclude(e)
	Record.close(st)
	e._record_snapshot()


func history(e: SimEngine, key: String, text: String, day: int, choice := ""):
	var source := {"kind":key, "thread":"Ana", "title":"Ana’s file", "text":text, "region_id":"ury",
		"tick":day*6,"day":day,"visibility":"private","choice":choice}
	source["event_id"]=Record.append(e.state,source)
	e.state.flavor.story.history.append(source)


func parallel_accounts(source: SimState) -> void:
	var test := SimState.from_dict(source.to_dict().duplicate(true))
	var s: Dictionary = test.flavor.story
	s.history = []
	s.title = "The crossing"
	var entries := [
		[1,"letter_first","letter","The orange tree","The tree is bearing fruit."],
		[23,"final","ending","The last boat","The last boat left."],
		[73,"missing","absence","The key","Nobody came."],
		[83,"last_final","afterword","The last boat","No ticket was returned."],
		[83,"letter_end","afterword","The key","The oranges are gone."]
	]
	for item in entries:
		s.history.append({"id":item[1],"tick":item[0]*6,"kind":item[2],"title":item[3],"text":item[4],
			"thread":"Ana","region_id":"ury","event_id":90001+s.history.size()})
	var cut:=Memory.compose(test)
	var prior:=-1
	for item in cut:
		verify(item.tick>=prior,"stable ordering of separate letters")
		prior=item.tick
	for expected in entries:
		verify(cut.filter(func(x): return x.copy==expected[4]).size()==1,"retain account "+expected[1])
	verify(cut.any(func(x):return x.role=="Personal effects" and x.earlier_tick==6 and x.title=="Ana"),"family coda remembers its opening")
	verify(cut.any(func(x):return x.role=="Afterword" and x.title==s.title),"case coda kept separately")
	test.tick=2200*6
	test.status="defeat_countermeasure"
	test.research_deployed=true
	test.arrivals=[]
	test.global_active=0.
	test.global_risen=1.
	verify(Memory.verdict(test)[0]=="" and not Memory._coda(test).contains("last case closed"),"deadline is not a recovery")
	test.global_risen=0.
	verify(Memory.verdict(test)[0]=="recovery" and Memory._coda(test).contains("last case closed"),"recovery on last date")


func run():
	var gs = root.get_node("GameState")
	gs.settings.reduced_motion=true
	root.content_scale_factor=1.30
	var baseline: int = gs.career.campaigns_completed
	var e := start()
	var st := e.state
	var crew: Dictionary = Civic.roster(st,"ury")[0]
	verify(e.resolve_civic(crew.id,"away").ok,"send")
	advance(e,24)
	verify(st.flavor.has("story"),"source")
	for i in 10: history(e,"decision","A private question",0,"Answer %d"%i)
	history(e,"evidence","Letter in the handle of a suitcase",4)
	advance(e,30)
	var request := Civic.brief(st)
	verify(gs.checkpoint(st,request.title+" / "+request.id).ok,"branch mark")
	verify(gs.library.chapter_label(st.flavor.archive.bookmarks[0])==request.title,"internal checkpoint keys stay private")
	verify(e.resolve_civic(request.id,request.default).ok,"player choice")
	advance(e,180)
	e._record_snapshot()
	for i in 12:
		e.post_report({"kind":"milestone","title":"Bulletin %s"%i,"text":"Public words only.", "region_id":"ury","source_id":"International"})
	st.tick=830*6
	history(e,"absence","The bell rang without an answer",513)
	history(e,"afterword","Ana’s original remains on file",828)
	finish(e,"defeat_countermeasure")
	gs.record_campaign_result(st)
	verify(gs.career.campaigns_completed==baseline+1,"count once")
	verify(Ledger.unlocked(gs.career,"receipt") and gs.career.recollections.districts.has("ferryman"),"issue")
	parallel_accounts(st)
	var archive: Dictionary=st.flavor.archive
	var cut := Memory.read(st)
	verify(cut.front().cue=="origin" and cut.back().cue=="recovery" and cut.back().day==844,"retain final outcome")
	verify(cut.any(func(x):return x.source_kind=="absence") and cut.any(func(x):return x.source_kind=="afterword"),"retain long arc")
	verify(cut.any(func(x):return x.role=="The hearing") and cut.any(func(x):return x.role=="The promise"),"show policy")
	verify(not JSON.stringify(archive.papers).contains("private question"),"private testimony excluded")
	verify(not Memory.printable({"kind":"outcome","title":"GAME OVER"}) and cut.back().copy!=st.end_reason,"coaching stays off the air")
	verify(cut.any(func(x):return x.role=="The promise" and x.credit==request.speaker),"named witness for a promise")
	verify(archive.papers.size()==3 and archive.papers.back().get("event_id",0)>0,"printed sources")
	for row in cut:
		var snap := Memory.snapshot(st,row.tick)
		verify(snap<0 or st.snapshots[snap].tick<=row.tick,"no future map")
	var result: Dictionary = gs.library.open_run(archive.id)
	verify(result.ok and Memory.read(result.sim_state)==cut,"preserve cut")
	gs.record_campaign_result(st)
	verify(gs.career.campaigns_completed==baseline+1,"do not double credit")
	var branch: Dictionary = gs.library.branch(st,archive.bookmarks[0])
	var other := SimEngine.new()
	other.load_state(branch.sim_state)
	var b := Civic.brief(other.state)
	var alt = b.options.filter(func(x):return x.enabled and not x.default)[0]
	verify(other.resolve_civic(b.id,alt.id).ok,"change policy")
	finish(other,"victory",45)
	gs.record_campaign_result(other.state)
	verify(Ledger.unlocked(gs.career,"branch"),"new timeline")
	verify(gs.career.recollections.seals.receipt.count==1,"inherited receipts excluded")
	verify(gs.library.first_difference(st,other.state).size()==2,"policy divergence")
	other.state.action_log.append({"action":"ability","tick":12,"id":"earlier"})
	verify(gs.library.first_difference(st,other.state)[1].get("action_id")=="earlier","earlier gameplay choices appear first")
	other.state.action_log.pop_back()
	var total: int=gs.career.campaigns_completed
	var observed := start(true)
	advance(observed,180)
	Civic.observe(observed.state,false)
	finish(observed,"defeat_burnout",32)
	gs.record_campaign_result(observed.state)
	verify(gs.career.campaigns_completed==total,"observed play is uncredited")
	verify(gs.library.open_run(observed.state.flavor.archive.id).ok,"observed archived")
	for id in Ledger.SAMPLES:
		var owner := {"recollections":{"seals":{}}}
		owner.recollections.seals[id]=true
		var draft := Ledger.sample(owner,id)
		verify(draft.size()>0 and Code.decode(JSON.stringify(draft)).ok,"recovered draft "+id)
		verify(Ledger.sample({},id).is_empty(),"sealed")
	var doc = load("res://src/ui/Retrospective.gd").new()
	doc.setup(st)
	root.add_child(doc)
	for i in 3: await process_frame
	var city := false
	for i in doc._chapters.size():
		doc._seek(i)
		doc._process(.41)
		verify(doc._index==i and doc._t>.3,"navigate chapter")
		verify(doc._caption.text == Memory.LEADS.get(doc._chapters[i].cue,""),"accurate subtitle")
		verify(doc._speaker.text.is_empty()==doc._caption.text.is_empty(),"readers credited at their cue")
		if doc._street.visible: city=true
		doc._toggle()
		var held: float=doc._t
		doc._process(4.)
		verify(doc._t==held,"documentary pause")
		doc._toggle()
		await process_frame
	verify(city,"historical reconstructions")
	doc._toggle()
	for i in doc._chapters.size():
		doc._seek(i)
		if doc._map.visible:
			verify(doc._map.campaign_days==doc._map.playback_snapshot.day,"paused light uses saved date")
			verify(doc._map._get_map_draw_rect().is_equal_approx(doc._map._map_rect.get_rect()),"paused geometry follows projection")
			if doc._overview: verify(doc._map.zoom==1.,"whole planet on final card")
	doc._finish()
	doc.queue_free()
	await process_frame
	var notebook = load("res://src/ui/CareerNotebook.gd")
	for era in ["modern","e1919","e2019"]:
		load("res://src/ui/ThemeFactory.gd").set_skin(era)
		var book = notebook.open_book(root)
		for tab in book.INDEX:
			book._select(tab)
			for i in 3: await process_frame
			verify(book._leaf.get_child_count()>0 and book.is_ancestor_of(root.gui_get_focus_owner()),"leaf "+tab)
			verify(book._shell.size.x<=book.size.x+1 and book._shell.size.y<=book.size.y+1,"fit "+tab)
		book.close()
		await process_frame
	print("Memory checks ",checks," failures ",failures)
	quit(1 if failures else 0)
