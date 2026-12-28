extends SceneTree

const Lab := preload("res://tests/foundations/Lab.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
var checks := 0
var failures := 0
var gs
var era := "modern"


func _initialize():
	if not Lab.isolated():
		printerr("Run with python tests/run_foundations.py")
		quit(1)
		return
	run.call_deferred()


func verify(condition,key):
	checks+=1
	if not condition:
		failures+=1
		if failures<20: printerr("FAIL ",key)


func frames(n:=4):
	for i in n: await process_frame


func shot(_caption: String):
	await frames()


func key(code: int):
	for down in [true,false]:
		var input := InputEventKey.new()
		input.keycode=code
		input.pressed=down
		root.push_input(input,true)
		await process_frame


func story_fixture() -> SimState:
	var cfg := {"era":era,"story_id":"world","cases":false,"civic":true,"seed":7712,
		"strain_name":"The last ticket on the Montevideo crossing","starting_region_id":"ury"}
	var e := SimEngine.new()
	e.start_new_campaign(cfg)
	var st := e.state
	gs.viewing_archive=false
	verify(gs.start_run(st,cfg).ok,"origin")
	var crew: Dictionary=Civic.roster(st,"ury")[0]
	verify(e.resolve_civic(crew.id,"away").ok,"send boat")
	while st.tick<1510:
		st.tick+=1
		e.last_events.clear()
		Civic.step(e)
		if st.tick%120==0: e._record_snapshot()
		if e.last_events.any(func(x):return x.type=="civic_offer"):
			var b := Civic.brief(st)
			if st.get_day()<40 or st.get_day()>220: verify(gs.checkpoint(st,b.title+" / "+b.id).ok,"checkpoint")
			verify(e.resolve_civic(b.id,"crew" if b.id.begins_with("field/") else b.default).ok,"resolve")
	st.flavor["footage"]={"source":{"tape":"hi_versailles" if era=="e1919" else "hi_notredame",
		"title":"The surviving recording","text":"One print was retained.","tick":240,"day":40,"kind":"archive"}}
	st.status="defeat_burnout"
	st.end_reason="The outbreak ended before the last hearing."
	st.end_tick=st.tick
	st.final_score=1807
	Civic.conclude(e)
	e._record_snapshot()
	gs.record_campaign_result(st)
	return st


func lens():
	var s := story_fixture()
	var guards: Dictionary=s.to_dict()
	gs.viewing_archive=true
	gs.last_completed_state=s
	var screen=load("res://src/scenes/CampaignResultScreen.tscn").instantiate()
	root.add_child(screen)
	await shot("register")
	verify(screen._btn_card.get_global_rect().end.y<=screen.size.y,"footer")
	verify(screen._content.size.x<=screen.size.x+1,"width")
	screen._open_dossier(0)
	await frames()
	var desk=screen.get_child(-1)
	for section in range(6):
		desk._show(section)
		await shot("file%d"%section)
		verify(desk._current==section and desk._content.size.x<=screen.size.x+1,"file %d"%section)
		if section==1:
			verify(desk._player!=null,"viewer active")
			if desk._player!=null:
				desk._examine()
				await frames()
				verify(not desk._content.visible,"inspection")
				await key(KEY_ESCAPE)
				await frames()
				verify(desk._content.visible and desk._inspector==null,"inspection restores")
		if section==5:
			verify(desk._district._links.size()>0,"district")
			verify(desk._district._scroll.get_global_rect().intersects(desk._district._links[desk._district._selected].get_global_rect()),"selected entry is visible")
			var regions: OptionButton=desk._district._choice
			for i in regions.item_count:
				if regions.get_item_metadata(i)=="ury":
					regions.select(i)
					desk._district._filter(i)
					break
			await shot("street")
			desk._district.page(1)
			await frames()
	desk._watch()
	await frames()
	var doc=screen.get_child(-1)
	verify(doc._counter.get_global_rect().end.x<screen.size.x,"heading")
	if not doc._paused: doc._toggle()
	for i in doc._chapters.size():
		doc._seek(i)
		await shot("shot%d"%i)
		verify(doc._play.get_global_rect().end.y<=screen.size.y,"screening")
		if doc._tape.visible:
			verify(doc._tape._transport_paused and doc._tape.transport_time()==0.,"held on the first frame")
			doc._toggle()
			await frames()
			verify(not doc._tape._transport_paused,"resume chapter")
			doc._toggle()
			verify(not doc._tape._sticker.visible,"the film aperture is unobstructed")
	await key(KEY_ESCAPE)
	await frames()
	verify(desk.visible and desk._current==5,"reopen file")
	desk._district._go(121)
	await frames()
	verify(not screen._playing and screen._frame_idx==Memory.snapshot(s,121),"matching snapshot")
	verify(s.to_dict()==guards,"rereading is isolated")
	screen.queue_free()
	await frames()


func run():
	gs=root.get_node("GameState")
	gs.settings.reduced_motion=true
	gs.settings.end_broadcast=false
	root.content_scale_factor=1.30
	for style in ["modern","e1919","e2019"]:
		era=style
		load("res://src/ui/ThemeFactory.gd").set_skin(era)
		await lens()
	print("Replay checks ",checks," failures ",failures)
	quit(1 if failures else 0)
