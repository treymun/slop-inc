extends SceneTree
## Isolated lost footage, including played and unopened copies, aliasing,
## read-only generation checks, keyboard return and two matching addresses.
const Lab:=preload("res://tests/foundations/Lab.gd")
var gs
var failures:=0
var checks:=0


func _initialize():
	if not Lab.isolated():
		quit(9)
		return
	run.call_deferred()


func check(ok:bool,what:String):
	checks+=1
	if not ok:
		failures+=1
		print("FAIL ",what)


func frames(n:=4):
	for i in n:await process_frame


func make_return(lib,era,name,items,kind="normal"):
	var engine=load("res://src/sim/SimEngine.gd").new()
	var config={"era":era,"seed":23623,"archetype_id":"bacteria","starting_region_id":"deu","difficulty_id":"standard","strain_name":name,"modifier_ids":[],"skip_origin_picker":true}
	engine.start_new_campaign(config)
	var st=engine.state
	st.tick=216
	st.status="defeat_burnout" if kind!="live" else "ongoing"
	if st.status!="ongoing":st.end_tick=216
	st.is_tutorial=kind=="tutorial"
	lib.ensure_run(st)
	if kind=="observer":st.flavor.archive.config.civic_observer=true
	var sh=[]
	for i in items.size():
		sh.append({"day":i+3,"tape":items[i],"title":"concealed","text":"never read"})
	st.flavor.archive.footage=sh
	check(lib.save_run(st).ok,"save "+name)
	return st


func prepare():
	var lib=load("res://src/core/WorldLibrary.gd").new("user://tests/drawer_%d"%randi())
	gs.library=lib
	gs.settings.tape_sound=false
	gs.settings.symptom_tapes=false
	gs.career.tapes_seen={}
	gs.career.tape_dates={}
	gs.career.viewing_shelf={"cc":true}
	make_return(lib,"modern","The old watch",["tr_water_1","sy_sweating","ns_berlin","tx_water","no_asset","ev_discovered"])
	make_return(lib,"e1919","Night post",["tr_water_1","sy_sweating","hi_suffrage","hi_peace_day","hi_wireless","ev_all_infected","ab_hive"])
	make_return(lib,"e1919","Tutorial",["sy_sneezing"],"tutorial")
	make_return(lib,"modern","Observer",["ab_hive"],"observer")
	make_return(lib,"e2019","Unfinished",["sy_sneezing"],"live")
	make_return(lib,"e2019","The Brunswick Record",["tx_water","sy_insomnia","sy_insanity","tx_rodent","ev_hospitals"])
	return lib



func wait_for(m):
	var until:=Time.get_ticks_msec()+15000
	while m._pending and Time.get_ticks_msec()<until:
		await process_frame
	await frames()
	check(not m._pending,"scan completed")


func hashes(lib)->Dictionary:
	var files:={}
	for id in lib.return_slots():
		var path=lib._slot_path(id)
		if FileAccess.file_exists(path):files[id]=FileAccess.get_sha256(path)
	return files


func run():
	gs=root.get_node("GameState")
	var lib=prepare()
	var orig=hashes(lib)
	check(orig.size()==6,"all fixtures")
	var intake=load("res://src/ui/ReturnsDesk.gd")
	# Quit the drawer while the first read is in flight. Neither the worker
	# nor its pending results should outlive the job or affect a second desk.
	var first=intake.new()
	root.add_child(first)
	first._process(0.)
	var job=first.index._job
	check(job!=null and first._pending,"private worker dispatched")
	first.dismiss()
	var desk=intake.new()
	root.add_child(desk)
	await wait_for(desk)
	check(not is_instance_valid(first) and job.ready,"cancelled drawer reaped")
	check(desk.index.worlds==3,"valid endings")
	var tampered:Dictionary=desk._tickets[0].duplicate(true)
	tampered.source.id="sy_sneezing"
	check(not desk.index.verify(tampered),"altered address rejected")
	tampered=desk._tickets[0].duplicate(true)
	tampered.stamp="APR 01, 2000"
	check(not desk.index.verify(tampered),"altered date rejected")
	check(gs.career.tapes_seen.is_empty(),"nothing opened by scan")
	check(desk._tickets.size()==14,"distinct unfiled sources")
	var keys=[]
	for i in desk._tickets.size():
		var ticket=desk._tickets[i]
		keys.append(ticket.key)
		desk._pick(i)
		check(desk.index.verify(ticket),"verified "+ticket.key)
		check(not desk._print.cover and not ticket.has("title") and not ticket.has("text") and not ticket.has("receipt"),"sealed "+ticket.key)
		if ticket.key=="tape:tx_water":check(ticket.world=="The Brunswick Record","latest copy of alias")
	for key in ["tape:ns_berlin","tape:ab_hive","tape:sy_sneezing","film:sy_sneezing","tape:no_asset"]:
		check(not key in keys,"omit "+key)
	desk.dismiss()
	await frames()
	var shelf=load("res://src/ui/TapeArchive.gd").new()
	shelf.browse.connect(func(x):check(false,"unexpected campaign "+x))
	root.add_child(shelf)
	await frames()
	shelf._read_mail()
	await frames()
	var m=shelf._bag
	check(m._returns.visible,"directions")
	m._look_back()
	desk=m._intake
	await wait_for(desk)
	check(desk._tickets.size()==2,"letter filter")
	for i in desk._tickets.size():
		desk._pick(i)
		desk._view()
		await frames()
		check(is_instance_valid(desk._viewer) and not desk._viewer._failure,"loaded")
		check(gs.career.tapes_seen.size()==i+1,"one copy at a time")
		if is_instance_valid(desk._viewer):desk._viewer.dismiss()
		await frames()
		check(desk._print.cover!=null,"picture "+str(i))
		check(desk._current==i and desk._buttons[i].has_focus(),"return to "+str(i))
		desk._view()
		await frames()
		if is_instance_valid(desk._viewer):desk._viewer.dismiss()
		await frames()
		check(desk._fresh==i+1,"no duplicates")
	desk.dismiss()
	await frames()
	check(m._available and m._compare.has_focus() and not m._returns.visible,"pair unlocked")
	m._pick(6)
	check(not m._returns.visible,"Night Shift stays private")
	m.dismiss()
	await frames()
	check(shelf._found.size()==2 and shelf._mail.text=="Letters 1","shelf refresh")
	shelf._look_back()
	desk=shelf._intake
	await wait_for(desk)
	check(desk._tickets.size()==12,"only outstanding")
	for i in desk._tickets.size():
		var entry=desk._tickets[i]
		if entry.key=="film:tx_water":
			desk._pick(i)
			desk._view()
			await frames()
			if desk._viewer:desk._viewer.dismiss()
			await frames()
			check(gs.career.tape_dates.get(entry.key)==entry.stamp,"date from original world")
	check(orig==hashes(lib),"no changes to any saves")
	# Simulate a rename in another window. The generation must be re-read.
	var t=desk._tickets[0]
	desk._pick(0)
	check(lib.rename_run(t.slot,"New name").ok,"rename")
	check(not desk.index.verify(t),"stale source")
	desk._view()
	check(desk._retry.visible and not is_instance_valid(desk._viewer) and not t.key in gs.career.tapes_seen,"refresh before playback")
	desk._check()
	await wait_for(desk)
	check(desk._tickets.size()==11 and desk._tickets[0].world=="New name","fresh claim")
	var replacement:Dictionary=desk._tickets[0]
	var path=lib._slot_path(replacement.slot)
	var staged=path+".writing"
	var backup=path+".bak"
	check(FileAccess.file_exists(backup),"older generation present")
	check(DirAccess.rename_absolute(path,staged)==OK,"simulate interrupted save")
	check(not desk.index.verify(replacement),"do not claim the backup")
	desk._check()
	await wait_for(desk)
	check(desk.index.worlds==2 and not desk._tickets.any(func(x):return x.slot==replacement.slot),"skip staged and backup sources")
	check(DirAccess.rename_absolute(staged,path)==OK,"restore fixture")
	desk.dismiss()
	await frames()
	check(shelf._returns.has_focus(),"restored focus")
	shelf.close()
	await frames()
	gs.library=load("res://src/core/WorldLibrary.gd").new("user://tests/empty")
	var empty=intake.new()
	root.add_child(empty)
	await wait_for(empty)
	check(empty._tickets.is_empty() and not empty._play.visible,"empty collection")
	empty.dismiss()
	await frames(10)
	print("Lost and found ",checks," checks, failures ",failures)
	quit(1 if failures else 0)
