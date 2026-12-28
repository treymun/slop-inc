extends SceneTree
## A reader may inspect a filed picture while keeping a second decoder
## on the same page. Observers do not own copies or saved frames.
const Lab:=preload("res://tests/foundations/Lab.gd")

var gs
var checks:=0
var failures:=0


func _initialize() -> void:
	if not Lab.isolated():
		quit(9)
		return
	run.call_deferred()


func check(ok:bool,description:String) -> void:
	checks+=1
	if not ok:
		print("FAIL ",description)
		failures+=1


func key(code:Key) -> void:
	for down in [true,false]:
		var e:=InputEventKey.new()
		e.keycode=code
		e.pressed=down
		root.push_input(e)
		await process_frame


func frames(n:=4) -> void:
	for i in n:await process_frame


func issue(era:String,role:String):
	var film:=era=="e1919"
	var sd:=SimData.get_shared()
	sd.apply_era(era)
	var st:=SimState.new()
	st.tick=48
	st.start_year=sd.era_start_year(era)
	st.era_id=era
	st.regions={"deu":{}}
	st.is_tutorial=role=="tutorial"
	var tape:="ev_all_infected" if film else "ev_hospitals"
	var article:={"tick":12,"day":2,"title":"Late edition","kind":"world","text":"A hall stands empty.","tape":tape,"region_id":"deu"}
	st.event_log=[article]
	st.flavor={"footage":{tape:article},"archive":{"config":{"civic_observer":role=="observer"}}}
	var eligible:=role=="player"
	gs.career.tapes_seen={}
	gs.career.tape_dates={}
	gs.career.viewing_shelf={"cc":true}
	var address:=("film:" if film else "tape:")+tape
	var desk=load("res://src/ui/BulletinDesk.gd").new()
	root.add_child(desk)
	var before:=st.to_dict().duplicate(true)
	desk.open_report(st,article)
	await frames()
	check(desk._frame.has_film and desk._monitor.visible,"visible "+era)
	check(gs.career.tapes_seen.has(address)==eligible,"news credit "+role)
	desk._monitor.seek_transport(2.,true)
	desk._frozen=true
	desk._layout()
	await key(KEY_I)
	if not is_instance_valid(desk._inspection):
		check(false,"inspect "+role)
		desk.queue_free()
		return
	var m=desk._inspection
	var source:Dictionary=m.bench.sources[0]
	check(m.bench.paused and absf(m.bench.at-2.)<.0002,"transfer time")
	check(m.bench.frame_index()==(36 if film else 60),"transfer exposure")
	check(m.bench.decks[0].stamp==desk._monitor.stamp,"current campaign date")
	await key(KEY_PERIOD)
	await key(KEY_B)
	check(m.bench.frame_index()==(37 if film else 61),"frame advance")
	check(load("res://src/ui/TapeNotes.gd").marks(source).size()==int(eligible),"mark eligibility")
	check(gs.career.tapes_seen.has(address)==eligible,"inspection credit")
	if eligible:check(gs.career.tape_dates.get(address)==st.get_date_string(sd.balance,2),"original date")
	await key(KEY_N)
	check(m._drawer.visible,"notes")
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	await frames()
	check(desk._frame.visible and desk._buttons.inspect.has_focus(),"return focus")
	check(desk._frozen and absf(desk._monitor.transport_time()-2.)<.001,"held reader")
	await key(KEY_W)
	await frames()
	check(desk._channel.visible,"programme")
	check(gs.career.tapes_seen.has(address)==eligible,"channel credit")
	await key(KEY_ESCAPE)
	await key(KEY_SPACE)
	await key(KEY_I)
	await key(KEY_ESCAPE)
	check(not desk._frozen and not desk._monitor._vp.paused,"unpaused reader")
	check(before==st.to_dict(),"unchanged world")
	desk._buttons.inspect.pressed.emit()
	desk.dismiss()
	await frames()
	check(not desk.visible and not is_instance_valid(desk._inspection),"external close")
	if eligible:
		gs.career.tapes_seen={}
		desk.size=Vector2(866,642)
		desk.open_report(st,article)
		await frames()
		check(not desk._frame.facing and desk._buttons.inspect.visible,"narrow picture access")
		check(not gs.career.tapes_seen.has(address),"hidden player grants nothing")
		await key(KEY_I)
		check(gs.career.tapes_seen.has(address),"deliberate inspection")
		desk.dismiss()
	desk.queue_free()
	await frames()
	gs.career.tapes_seen={}
	var feed=load("res://src/ui/EventTapeFeed.gd").new()
	root.add_child(feed)
	feed.st=st
	feed._show(tape,"Late edition")
	check(gs.career.tapes_seen.has(address)==eligible,"headline credit")
	feed._switch_off(true)
	feed.queue_free()
	await frames()
	if not film and eligible:
		load("res://src/ui/TapeMonitor.gd").file_copy(st,{"id":"ns_berlin","film":false,"stamp":""})
		check(not gs.career.tapes_seen.has("tape:ns_berlin"),"case stays private")


func run() -> void:
	gs=root.get_node("GameState")
	root.size=Vector2i(1280,720)
	gs.settings.master_volume=0.
	gs.settings.reduced_motion=true
	gs.settings.reduce_flashing=true
	for era in ["e1919","e2019","modern"]:
		for role in ["observer","tutorial","player"]:
			await issue(era,role)
	print("News inspection ",checks," checks, failures ",failures)
	quit(1 if failures else 0)
