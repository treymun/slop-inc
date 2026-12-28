extends SceneTree

## A fresh shelf never exposes the sound or handling notes on sealed reels.
## The same input frames must survive the 18 Hz and 30 Hz transports.
const Lab := preload("res://tests/foundations/Lab.gd")
var bench
var lib
var gs
var checks := 0
var failures := 0
var published := 0
var entries := 0
var original := 0


func _initialize():
	if not Lab.isolated():
		quit(9)
		return
	run.call_deferred()


func check(ok: bool, title: String):
	checks+=1
	if not ok:
		failures+=1
		print("FAIL ",title)


func wait_frames():
	for i in 3:
		await process_frame


func metadata():
	var observed: Dictionary={}
	var notes: Dictionary={}
	var pickups: Dictionary={}
	for film in [true,false]:
		var index=lib.index_entries(film)
		for tid in index:
			var meta: Dictionary=index[tid]
			var asset := "res://assets/tape_thumbs/%s/%s.jpg" % ["film" if film else "vhs",tid]
			check(ResourceLoader.exists(asset),"still available "+asset)
			if meta.has("case8"):continue
			original+=1
			var item:={"id":tid,"film":film}
			var key: String=bench.archive_key(item)
			var locked: Dictionary=bench.describe(item)
			check(locked.receipt=="" and locked.captions.is_empty() and locked.source=="","sealed "+key)
			if not meta.has("scan8"):continue
			published+=1
			if meta.scan8.medium=="vhs":
				var lock: Array=meta.scan8.get("thread_map",[])
				check(lock.size()==4,"head alignment "+key)
				if lock.size()==4:
					check(lock[0]>0. and lock[0]<.83 and absf(lock[1])<1.,"field and slew "+key)
					check(lock[2]>=.01 and lock[2]<.16 and lock[3]>=.03 and lock[3]<.4,"width and lock "+key)
					pickups[str(lock)]=true
			var row: Dictionary=bench.describe(item,true)
			check(not row.source.is_empty() and row.receipt.length()>=20 and row.captions.size()>=2,"source, note and cues "+key)
			check(not notes.has(row.receipt),"new field note "+key)
			notes[row.receipt]=true
			var prev:=-1.
			for line in row.captions:
				entries+=1
				var sec:=float(line.at)
				var pos:=sec*int(row.rate)
				check(sec>prev and sec<row.seconds,"monotonic "+key)
				check(absf(roundf(pos)-pos)<.001,"on projection frame "+key)
				check(bench.caption_at(row,sec)==line.text and line.text.length()<=52,"active cue "+key)
				prev=sec
			if key in ["tape:sy_rash","tape:ab_risen","tape:sy_paranoia","film:ab_bite","film:sy_haemophilia"]:
				observed[key]=true
	check(original==139 and observed.size()==5,"both source catalogues")
	check(pickups.size()>=6,"distinct head alignment by source")
	check(bench.caption_at({"captions":[{"at":1.,"until":2.,"text":"tap"}],"offset":.4,"seconds":3.},.7)=="tap","offset into recording")
	check(bench.caption_at({"captions":[{"at":1.,"until":2.,"text":"tap"}],"offset":.4,"seconds":3.},1.6)=="","half-open end")
	gs.career.tapes_seen=observed


func campaign():
	var deck=lib.new()
	deck.size=Vector2(244,lib.height_for(244))
	deck.with_score=false
	deck.premiere=true
	root.add_child(deck)
	gs.settings.tape_sound=false
	gs.settings.recording_captions=false
	deck.show_tape("ab_risen","Morgue B",0)
	deck.seek_transport(4.975)
	await wait_frames()
	check(not deck._sound_line.visible,"default off on campaign sets")
	gs.settings.recording_captions=true
	deck.seek_transport(4.975)
	await wait_frames()
	check(deck._sound_line.visible and deck._sound_line.text.contains("rings again"),"held bell even on a muted set")
	check(deck._screen_rect().encloses(deck._sound_line.get_rect()),"inside the picture at small size")
	deck.show_tape("ab_bite","Bitten",1)
	await wait_frames()
	check(deck.intertitle_active() and not deck._sound_line.visible,"no caption over the intertitle")
	check(deck.is_processing(),"film starts after a frame was held on the other tape")
	deck.seek_transport(4.1)
	await wait_frames()
	check(deck._sound_line.text.contains("boot"),"35 mm after switching")
	var held:float=deck.transport_time()
	gs.settings.recording_stills=true
	gs.apply_changes(["recording_stills"])
	await wait_frames()
	check(deck._photo.visible and deck._photo.cover!=null and deck._photo.period,"hold one film still")
	check(deck._vp.paused and deck._vp.self_modulate.a==0. and deck.transport_time()==held,"held clock undisturbed")
	check(deck._sound_line.text.contains("boot") and deck._sound_line.still,"on the listening strip")
	deck.show_tape("ab_risen","Morgue B",0)
	deck.seek_transport(4.975)
	await wait_frames()
	check(deck._photo.visible and not deck._photo.period and deck._photo.source_path.ends_with("/vhs/ab_risen.jpg"),"change picture")
	check(deck._screen_rect().encloses(deck._sound_line.get_rect()),"inside the small still")
	gs.settings.recording_stills=false
	gs.apply_changes(["recording_stills"])
	await wait_frames()
	check(not deck._photo.visible and deck._vp.self_modulate.a==1.,"return to video")
	check(deck._vp.paused and deck._sound_line.text.contains("rings again"),"resume at the same cue")
	gs.settings.recording_stills=true
	gs.apply_changes(["recording_stills"])
	for filmed in [false,true]:
		var index=lib.index_entries(filmed)
		for id in index:
			if not index[id].has("case8"):continue
			deck.show_tape(id,"Listening test",int(filmed))
			deck.seek_transport(0.)
			await wait_frames()
			check(deck._sound_line.visible and not deck._sound_line.text.is_empty(),"case sound cue "+id)
			check(deck._screen_rect().encloses(deck._sound_line.get_rect()),"small monitor "+id)
			check(not index[id].has("captions"),"case text stays separate "+id)
			var unopened:Dictionary=bench.describe({"id":id,"film":filmed})
			check(unopened.captions.is_empty(),"no leak into a sealed case "+id)
	gs.settings.recording_stills=false
	gs.apply_changes(["recording_stills"])
	deck.hide_tape(true)
	check(not deck._sound_line.visible and not deck._photo.visible,"caption hidden on power off")
	deck.queue_free()
	await wait_frames()


func two_clocks():
	# The 18 Hz side has to be able to show every frame even against
	# a 30 Hz follower. Offsets can start part way through either frame.
	var table=bench.new()
	root.add_child(table)
	await wait_frames()
	for offsets in [[0.,0.],[.023,-.114],[-.041,.51]]:
		var first={"id":"ab_bite","film":true,"offset":offsets[0]}
		var second={"id":"sy_rash","film":false,"offset":offsets[1]}
		check(table.load_sources(first,second,{"active":1,"paused":true,"muted":true}),"open A and B")
		for side in [1,0]:
			table.choose(side,true)
			var hz:=30 if side==1 else 18
			check(table.rate==hz,"timebase of the active picture")
			var first_frame:=floori((table.start+offsets[side])*hz+.001)
			var last_frame:=ceili((table.length+offsets[side])*hz-.001)-1
			check(table.frame_count()==last_frame-first_frame+1,"last partial frame is available")
			for k in table.frame_count():
				var t:float=table.to_time(k)
				check(t>=table.start and t<table.length,"reachable shared position")
				check(floori((t+offsets[side])*hz+.001)==first_frame+k,"no missing or repeated source frames")
				check(is_equal_approx(table.at_or_after(t),t),"a transcript entry holds its own frame")
			table.seek(table.start)
			for k in [1,2,3]:
				table.step_frame(1)
				check(table.frame_index()==k,"single step")
				check(is_equal_approx(table.decks[side].transport_time(),float(first_frame+k)/hz),"selected decoder follows its frame")
			table.step_frame(-1)
			check(table.frame_index()==2,"previous frame")
			var held:float=table.at
			for k in 6:
				table.choose(1-side,true)
				table.choose(side,true)
			check(table.at==held,"switching does not move the pictures")
			table.seek(table.length)
			check(table.frame_index()+1==table.frame_count(),"end lands on the final frame")
	table.clear()
	table.queue_free()
	await wait_frames()



func screening(archive):
	var original_set: Dictionary=gs.career.tapes_seen.duplicate()
	gs.career.tapes_seen["tape:ns_berlin"]=true
	gs.career.viewing_shelf={"pinned":gs.career.tapes_seen.duplicate(),"cc":true,"muted":true,"loop":true}
	archive._select_tab(3)
	archive._search.text="Nobody found this"
	archive._rebuild(true)
	archive._screen_all()
	check(not archive._screening and archive._continuous.disabled,"empty list stays closed")
	archive._search.clear()
	archive._rebuild(true)
	archive._first()
	await wait_frames()
	archive._bench.seek(.33,true)
	var prior=archive._bench.frame_index()
	archive._screen_all()
	await wait_frames()
	var p=archive._screening
	if not p:
		check(false,"screening did not open")
		return
	check(p.order.size()==6 and not p.bench.looped and p.bench.muted,"all pins once, programme never loops")
	check(archive._bench.paused,"preview silent")
	var saw_note=false
	p.size=Vector2(1600,904)
	for i in p.order.size():
		p._show_index(i)
		await wait_frames()
		var item=p.order[i]
		var paper=p._programme
		check(not p._failed and p.index==i,"screening "+item.id)
		check(p.bench.rate==item.rate and p.bench.decks.size()==1,"one decoder and local clock")
		check(paper._title.size.y>20 and paper._receipt.size.y>20,"title and text fit on paper")
		if item.id=="ns_berlin":
			saw_note=true
			check(paper._receipt.text.contains("Mara"),"recovered case slip")
		var strip=paper.strip
		check(strip.picks.size()==3 and strip.visible,"three contacts "+item.id)
		p.size=Vector2(1230,692)
		p._fit()
		await wait_frames()
		check(strip.visible and strip.position.y>=paper._receipt.position.y+paper._receipt.size.y,"large text contact access "+item.id)
		check(strip.position.y+strip.size.y<=paper._group-6,"no overlap with running order")
		p.size=Vector2(1600,904)
		p._fit()
		if i==0:
			var saved=p._lengths[0]
			p._lengths[0]=.78
			p._tick(.11)
			p._tick(.31)
			check(paper._duration.text.begins_with("0:01 /"),"fractional running time advances through source second")
			p._lengths[0]=saved
		for j in strip.picks.size():
			strip.buttons[j].pressed.emit()
			check(p.bench.frame_index()==int(strip.picks[j]) and p.bench.paused,"contact selects source exposure")
		p._lights()
		check(not paper.visible,"unobstructed picture")
		p._lights()
	check(saw_note,"mixed case and media")
	p._show_index(0)
	p._programme._rows[1].pressed.emit()
	check(p.index==2,"skip directly from the running order")
	p._skip(-1)
	p._captions()
	p._hold_at(16)
	check(p._subtitle.text=="" and p.bench.frame_index()==16,"captions follow settings")
	p._captions()
	p._examine()
	await wait_frames()
	check(p._inspector.bench.frame_index()==16 and p._inspector.bench.paused,"inspector enters at current frame")
	p._inspector.bench.step_frame(1)
	p._inspector.dismiss()
	await wait_frames()
	check(p.bench.frame_index()==17 and p.bench.paused,"inspector restores exact hold")
	p._toggle()
	p.bench._complete(p.bench._generation)
	await wait_frames()
	check(p.index==2 and not p.bench.paused,"one automatic changeover")
	p._show_index(p.order.size()-1)
	p.bench._complete(p.bench._generation)
	await wait_frames()
	check(p._finished and p._hold.text=="Replay all","final hold")
	var display=p._programme._duration.text.split(" / ")
	check(display.size()==2 and display[0]==display[1],"counter ends on full programme length")
	check(p._hold.accessibility_name=="Replay all","spoken key follows last exposure")
	p._toggle()
	check(p.index==0 and not p.bench.paused,"replay all")
	p.dismiss()
	await wait_frames()
	check(not archive._screening and archive._bench.paused and archive._bench.frame_index()==prior,"preview at prior frame")
	check(gs.career.tapes_seen.size()==6,"only recovered recordings")
	archive._select_tab(2)
	archive._screen_all()
	await wait_frames()
	check(archive._screening.order.size()==1,"single case on shelf")
	archive._screening.dismiss()
	await wait_frames()
	check(gs.career.viewing_shelf.loop,"programme does not overwrite inspector looping")
	gs.career.tapes_seen=original_set


func run():
	gs=root.get_node("GameState")
	gs.career["tapes_seen"]={}
	gs.career["viewing_shelf"]={}
	bench=load("res://src/ui/TapeBench.gd")
	lib=load("res://src/ui/TapeMonitor.gd")
	metadata()
	await campaign()
	await two_clocks()
	var archive=load("res://src/ui/TapeArchive.gd").new()
	root.add_child(archive)
	await wait_frames()
	archive._search.text="Paris"
	archive._rebuild(true)
	check(archive._found.is_empty(),"sealed place never shows in results")
	archive._search.text="Berlin 058 rings again"
	archive._rebuild(true)
	await wait_frames()
	check(archive._found==["ab_risen"] and archive._start.text.begins_with("Hold"),"exact search by source, number and caption")
	if "ab_risen" in archive._found:
		archive._first()
		await wait_frames()
		check(not archive._player._sound_line.visible,"no double captions on archive player")
		check(archive._bench.paused and archive._bench.frame_index()==148,"film head on bell")
		check(archive._cc.visible and archive._readout.text.contains("rings again"),"captions on preview")
		archive._cc.pressed.emit()
		check(not archive._readout.text.contains("rings again"),"hide captions")
		archive._inspect()
		await wait_frames()
		var inspector=archive._inspector
		check(not inspector._captions_on and not inspector._subtitle.visible,"inspector respects preview preference")
		inspector._toggle_cc()
		inspector._show_sheet()
		await wait_frames()
		check(inspector._items.get_child_count()>=9,"receipt, source and jump list")
		var buttons=inspector._items.find_children("*","Button",true,false)
		check(buttons.size()==6,"one button per cue")
		if buttons.size()==6:
			buttons[2].pressed.emit()
			await wait_frames()
			check(inspector.bench.frame_index()==91 and inspector._subtitle.text.contains("grunt"),"transcript jump")
		inspector.dismiss()
		await wait_frames()
		check(archive._bench.paused and archive._readout.text.contains("grunt"),"preview after jump")
		archive._inspect({"id":"ab_bite","film":true})
		await wait_frames()
		inspector=archive._inspector
		inspector.bench.choose(1,true)
		inspector.bench.seek(3.9,true)
		check(inspector._subtitle.text.contains("boot"),"second deck subtitles")
		inspector.bench.choose(0,true)
		check(inspector._subtitle.text.contains("grunt"),"first deck subtitles")
		inspector._show_sheet()
		check(inspector._items.find_children("*","Button",true,false).size()==5,"unreachable caption omitted from paired timeline")
		inspector.dismiss()
		await wait_frames()
		archive._search.text="Morgue"
		archive._rebuild(true)
		archive._play("ab_risen")
		check(not archive._bench.paused and archive._bench.at<.1,"normal title search restarts at beginning")
	archive._select_tab(1)
	archive._search.text="059 boot"
	archive._rebuild(true)
	archive._first()
	await wait_frames()
	check(archive._bench.paused and archive._bench.rate==18 and archive._readout.text.contains("boot"),"film search in its own timebase")
	await screening(archive)
	archive.close()
	await wait_frames()
	check(gs.career.tapes_seen.size()==5,"catalogue did not unlock any other source")
	print("Archive cue sheets ",published,"/",original,", ",entries," positions, ",checks," checks, failures ",failures)
	quit(1 if failures else 0)
