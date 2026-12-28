extends SceneTree

## Exercise the public launch policy separately from the old low-level
## simulation flags, which let us construct genuine 7.x and 8.0 saves.
const Lab := preload("res://tests/foundations/Lab.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
const Catalogue := preload("res://src/sim/CaseCatalogue.gd")
const Office := preload("res://src/sim/CivicOffice.gd")
const Orders := preload("res://src/core/Orders.gd")
const Ledger := preload("res://src/core/CareerLedger.gd")
const Challenge := preload("res://src/sim/ChallengeCode.gd")
const Library := preload("res://src/core/WorldLibrary.gd")
var checks := 0
var failures := 0
var prompts := []
var stops := []
var library := Library.new()


func _initialize():
	if not Lab.isolated():
		quit(1)
		return
	run.call_deferred()


func expect(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func world(era: String) -> Dictionary:
	return {"era":era,"seed":68553,"strain_name":"Home","starting_region_id":"egy",
		"difficulty_id":"standard","archetype_id":"bacteria","modifier_ids":[]}


func start(cfg: Dictionary) -> SimEngine:
	var engine := SimEngine.new(SimData.get_shared())
	engine.start_new_campaign(cfg)
	return engine


func present(kind: String, id: String) -> bool:
	prompts.append([kind,id])
	return true


func dispatch(events: Array):
	for event in events:
		if event.type in ["case_delivery","civic_offer","civic_change"]:
			prompts.append(event.type)


func watch(engine: SimEngine) -> Orders:
	prompts.clear()
	stops.clear()
	var clock := Orders.new()
	clock.setup(engine,present,dispatch,func():return true,func(reason):stops.append(reason))
	return clock


func quiet(engine: SimEngine, label: String):
	var st := engine.state
	var clock := watch(engine)
	var before := st.tick
	expect(not clock.observer and not Ledger.observer(st),label+" career")
	expect(not clock.deliver() and not st.has_live_story() and not Office.enabled(st),label+" no desk")
	expect(Story.pending(st).is_empty() and Story.brief(st).is_empty() and Story.clue(st).is_empty(),label+" no letter")
	expect(Office.brief(st).is_empty() and Office.opportunities(st).is_empty() and Office.roster(st).is_empty(),label+" no request")
	expect(clock.next_date().tick==before+186 and clock.next_date().reason=="One month",label+" calendar")
	clock.advance_to_next(true)
	expect(clock.stop_at==before+42,label+" week")
	clock.cancel()
	for i in 300:
		if not clock._step():break
	expect(st.tick==before+300 and prompts.is_empty() and stops.is_empty(),label+" 50 uninterrupted days")
	expect(st.event_log.size()>1 and st.next_collectible_id>1,label+" news and DNA")
	expect(not Story.decide(engine,0),label+" no hidden choice")


func new_world(era: String):
	var old := world(era)
	old.merge({"story_id":"world","civic":true,"cases":true,"civic_lead":"hall"})
	var incoming := Challenge.decode(Challenge.encode(old))
	expect(incoming.ok and not incoming.cfg.civic and not incoming.cfg.cases,era+" shared 8.0 world")
	var cfg := SimState.play_config(incoming.cfg)
	expect(not cfg.has("story_id") and not cfg.has("civic_lead"),era+" no implicit file")
	var game := start(cfg)
	expect(not game.state.flavor.has("story") and game.state.civic.is_empty(),era+" regular start")
	var before := game.state.mp
	expect(not game.state.collectibles.is_empty() and game.collect_bubble(game.state.collectibles[0].id).mp>0 and game.state.mp>before,era+" DNA collected")
	quiet(game,era)
	var retry := library.retry_config(game.state)
	expect(not retry.civic and not retry.cases and retry.seed==old.seed and not retry.has("story_id"),era+" retry")
	expect(Challenge.decode(Challenge.encode(retry)).ok,era+" share after retry")
	var normal := SimState.play_config(world(era))
	expect(not normal.civic and not normal.cases,era+" regular defaults")
	var spectator := normal.duplicate(true)
	spectator.observer=true
	var showing := start(spectator)
	expect(library.start_run(showing.state,spectator).ok,era+" observe slot")
	expect(watch(showing).observer and Ledger.observer(showing.state),era+" observe remains read only")
	expect(not showing.state.has_live_story() and not Office.enabled(showing.state),era+" observe has no requests")


func resume_old(era: String, eighth: bool):
	var cfg := world(era)
	cfg.story_id="world"
	cfg.civic=eighth
	cfg.cases=eighth
	var old := start(cfg)
	var st := old.state
	if eighth:
		for i in 100:
			if not Office.brief(st).is_empty():break
			old.step_tick()
		var request := Office.brief(st)
		expect(not request.is_empty(),era+" original district request")
		var pending := SimEngine.new(SimData.get_shared())
		pending.load_state(SimState.from_dict(st.to_dict()))
		pending.state.resume_play()
		expect(not pending.resolve_civic(request.id,request.default).ok,era+" old district command rejected")
		quiet(pending,era+" district save")
	for i in 720:
		if not Story.pending(st).is_empty():break
		old.step_tick()
	expect(not Story.pending(st).is_empty(),era+" original prompt exists")
	expect(library.start_run(st,cfg).ok,era+" original save")
	expect(library.checkpoint(st,"Before the reply").ok,era+" original branch")
	expect(library.save_run(st).ok,era+" store bookmark")
	var slot: String=st.flavor.archive.id
	var loaded := library.open_run(slot)
	expect(loaded.ok and not Story.pending(loaded.sim_state).is_empty(),era+" inspection untouched")
	var continuing := SimEngine.new(SimData.get_shared())
	continuing.load_state(loaded.sim_state)
	var resumed := continuing.state
	var office := resumed.civic.duplicate(true)
	var file: Dictionary=resumed.flavor.story.duplicate(true)
	var mp := resumed.mp
	var seed_value := resumed.rng_state
	var tick := resumed.tick
	resumed.resume_play()
	resumed.resume_play()
	expect(resumed.mp==mp and resumed.tick==tick and resumed.rng_state==seed_value,era+" no time or currency charged")
	quiet(continuing,era+" old save")
	expect(file==resumed.flavor.story and office==resumed.civic,era+" old papers frozen verbatim")
	expect(library.save_run(resumed).ok,era+" save again")
	var reread := library.open_run(slot)
	expect(reread.ok and not reread.sim_state.has_live_story() and not Office.enabled(reread.sim_state),era+" stored closure")
	var fork := library.branch(resumed,resumed.flavor.archive.bookmarks[0])
	expect(fork.ok,era+" original branch readable")
	if fork.ok:
		fork.sim_state.resume_play()
		expect(not fork.sim_state.has_live_story() and not Office.enabled(fork.sim_state),era+" branched play")
	var retry := library.retry_config(resumed)
	expect(not retry.civic and not retry.cases and not retry.has("story_id"),era+" replay old world")


func scenarios():
	for row in Catalogue.originals({"story_endings":{"night_shift/original":true}})+Catalogue.history():
		var cfg := SimState.play_config(row.cfg)
		var e := start(cfg)
		var st := e.state
		st.resume_play()
		expect(st.in_scenario() and st.has_live_story() and st.flavor.story.id==cfg.story_id and Office.enabled(st),cfg.story_id+" preserved")
		var next := library.retry_config(st)
		expect(next.cases and next.civic and next.story_id==cfg.story_id,cfg.story_id+" retry")
		if cfg.story_id!="night_shift":continue
		expect(library.start_run(st,cfg).ok,"Night Shift saved")
		var clock := watch(e)
		for i in 250:
			if not Story.pending(st).is_empty() or not clock._step(): break
		clock.deliver()
		expect(not prompts.is_empty() and not Story.pending(st).is_empty(),"Night Shift still presents")
		expect(Story.decide(e,0),"Night Shift accepts a reply")
	var tutorial := SimState.play_config({"is_tutorial":true,"story_id":"night_shift","cases":true,"civic":true})
	expect(not tutorial.civic and not tutorial.cases and not tutorial.has("story_id"),"tutorial")
	var custom := SimState.play_config({"story_id":"community","civic":false,"cases":true})
	expect(not custom.civic and custom.cases and custom.story_id=="community","workshop respects settings")


func run():
	for era in ["modern","e1919","e2019"]:
		new_world(era)
		resume_old(era,true)
	resume_old("modern",false)
	scenarios()
	print("Free play checks ",checks," failures ",failures)
	quit(0 if failures==0 else 1)
