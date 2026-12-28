extends SceneTree

const Lab := preload("res://tests/foundations/Lab.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const Code := preload("res://src/sim/ChallengeCode.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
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


func run():
	var gs = root.get_node("GameState")
	gs.settings.reduced_motion = true
	root.content_scale_factor=1.30
	var owner := ScrollContainer.new()
	owner.size = Vector2(808,425)
	owner.follow_focus=true
	root.add_child(owner)
	var screen = load("res://src/ui/ScenarioWorkshop.gd").new()
	owner.add_child(screen)
	for i in 5: await process_frame
	verify(screen._build().ok,"sample")
	screen._branch_toggle.button_pressed=true
	screen._trail_toggle.button_pressed=true
	screen._delays[0].value=18
	screen._delays[1].value=77
	screen._terms[0].select(5)
	screen._service.select(2)
	screen._fields.title.text="L’été du dernier train"
	screen._fields.seed.text="-9007199254741217"
	var cfg: Dictionary=screen._build().cfg
	verify(cfg.story_script.nodes.start.choices[0].delay==18 and not cfg.story_script.nodes.start.choices[0].has("dna"),"custom terms")
	verify(cfg.story_script.nodes.start.choices[1].delay==77 and cfg.civic_lead=="coast","custom opening")
	var code := Code.encode(cfg)
	verify(Code.decode(code).cfg==cfg and cfg.seed==-9007199254741217,"custom round trip")
	var raw := Code.description(cfg)
	for bad in [null,{},{"terms":["script"]},{"terms":raw.workshop.terms,"days":[-1,2]},{"terms":raw.workshop.terms,"days":[0,91]}]:
		var invalid := raw.duplicate(true)
		invalid.workshop=bad
		verify(not Code.decode(JSON.stringify(invalid)).ok,"malformed terms")
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign(cfg)
	var mp := e.state.mp
	verify(Story.decide(e,0) and e.state.mp==mp,"quiet term")
	e.state.tick=108
	Story.day(e)
	verify(Story.pending(e.state).get("kind")=="decision","delayed handover")
	for i in 6:
		screen._show_page(i)
		for j in 4: await process_frame
		verify(screen.get_combined_minimum_size().x<=785,"page width %d = %d" % [i,screen.get_combined_minimum_size().x])
	screen._read("first",18,"A")
	await process_frame
	screen._read("first_a",18,"A / A1")
	await process_frame
	verify(screen._proof.get_child_count()>=2,"reread")
	screen._create("save")
	verify(gs.career.community_codes[0].code==code,"saved")
	screen._fields.title.text=""
	screen._store_draft()
	verify(not screen._build().ok and gs.career.workshop_draft.fields.title=="","unfinished draft")
	screen._recent_selected(1)
	verify(screen._preview==cfg and screen._fields.title.text=="","check leaves draft alone")
	screen._edit_source()
	verify(screen._build().cfg==cfg,"load + edit")
	screen._fields.title.text="Version 2"
	screen._create("save")
	verify(gs.career.community_codes.size()==2,"versions stay separate")
	screen._restore_draft()
	verify(screen._fields.title.text=="","restore incomplete")
	screen._undo_import()
	verify(screen._fields.title.text=="Version 2","undo")
	var cases := Cases.originals({"story_endings":{"night_shift/original":true},"tape02":"reply"}) + Cases.history()
	verify(cases.size()>=19,"all cases")
	for item in cases:
		var description := Code.description(item.cfg)
		var value := Code.decode(Code.encode(item.cfg))
		verify(value.ok and value.cfg.story_id==item.id and value.cfg.cases and value.cfg.civic,"preset " + item.id)
		description.era = "modern" if item.era!="modern" else "e1919"
		verify(not Code.decode(JSON.stringify(description)).ok,"wrong edition")
		if item.id=="night_shift_alt":
			verify(value.cfg.tape02=="reply" and not gs.career.has("tape02"),"no imported discovery")
			screen._source.text=Code.encode(item.cfg)
			screen._load_source()
			screen._edit_source()
			verify(screen._build().cfg.story_id=="community" and screen._fields.title.text=="Version 2","borrow original world")
	verify(not gs.career.has("story_endings") and gs.career.campaigns_completed==0,"no awards")
	owner.queue_free()
	await process_frame
	print("Workshop checks ",checks," failures ",failures)
	quit(1 if failures else 0)
