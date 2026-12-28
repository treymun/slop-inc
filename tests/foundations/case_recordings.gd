extends SceneTree

## Headless in an isolated profile. Run via v8/features/verify.py, or
## tests/run_foundations.py when registered in its probe list.
const Lab := preload("res://tests/foundations/Lab.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const File := preload("res://src/sim/CaseFile.gd")
const Office := preload("res://src/sim/CivicOffice.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
const Arc := preload("res://src/sim/CaseArc.gd")
const START := {
	"night_shift":"ns_berlin", "night_shift_alt":"ns_phone", "greenland_zero":"gr_berth",
	"east_asian_drift":"ea_window", "madagascar_spores":"md_hold", "silent_passengers":"br_claim",
	"layover":"ly_gate", "homeward_bound":"hb_bag", "the_slow_fold":"sf_proof"
}
const EXTRA := ["ns_relay","ns_prague","ns_ward","ns_kitchen"]
var checks := 0
var failures := 0
var available := false
var gs
var bench
var notes
var reader_type
var expected := {}
var opened := {}
var evidence := {}


func _initialize():
	if not Lab.isolated():
		printerr("Requires a disposable lab profile.")
		quit(1)
		return
	available = OS.get_cmdline_user_args().has("available")
	run.call_deferred()


func verify(ok, message):
	checks += 1
	if not ok:
		failures += 1
		printerr("FAIL ",message)


func frames(count := 3):
	for j in count:
		await process_frame


func input(code: int, gamepad := false):
	for down in [true,false]:
		var ev
		if gamepad:
			ev = InputEventJoypadButton.new()
			ev.button_index = code
		else:
			ev = InputEventKey.new()
			ev.keycode = code
		ev.pressed = down
		root.push_input(ev,true)
		await process_frame


func start(case_id, observer := false) -> SimEngine:
	var e := SimEngine.new(SimData.get_shared())
	var cfg: Dictionary = Cases.listing(case_id).cfg
	cfg.civic_observer = true
	cfg.case_observer = observer
	e.start_new_campaign(cfg)
	return e


func advance(e, days: int):
	for k in days:
		e.state.tick += 6
		Story.day(e)


func choose(e, index):
	var node: Dictionary = e.state.flavor.story.pending
	var delay := int(node.choices[index].delay)
	verify(Story.decide(e,index),"choose "+node.id)
	return delay


func validate_library():
	var ids := []
	for case_id in START:
		var book := File.source(case_id)
		var first: String = START[case_id]
		verify(book.nodes.start.get("tape") == first and Cases.listing(case_id).tape==first,"featured "+first)
		for id in book.documents:
			var doc: Dictionary = book.documents[id]
			if not doc.has("tape"):
				continue
			var tape: String = doc.tape
			var film := tape == "hb_bag"
			verify(tape not in ids and (tape == first or tape in EXTRA and case_id == "night_shift"),"unique "+tape)
			ids.append(tape)
			expected[tape] = id
			verify(doc.has("captions") and doc.has("marks") and doc.text.length()>40,"written source "+tape)
			var prior := 0.0
			for line in doc.captions:
				verify(is_equal_approx(float(line.at),prior) and line.until>line.at and line.text.length()>8,"reading strip "+tape)
				prior = float(line.until)
			for mark in doc.marks:
				verify(mark.has("at") and mark.at>=0 and mark.at<prior and not mark.finding.is_empty(),"time mark "+tape)
			var item := {"id":tape,"film":film}
			verify(not notes.seen(item) and bench.describe(item).captions.is_empty(),"no advance receipt "+tape)
			if not bench.valid(item):
				verify(available,"missing recording "+tape)
				continue
			var spec: Dictionary = bench.describe(item)
			verify(spec.case_id == case_id and not spec.source.is_empty(),"catalogue owner "+tape)
			verify(bench.describe(item,true).captions==doc.captions,"text-only operator can inspect archived film "+tape)
			verify(absf(float(spec.seconds)-prior) < .06,"full duration "+tape)
			var path := "res://assets/tape_thumbs/%s/%s.jpg" % ["film" if film else "vhs",tape]
			verify(ResourceLoader.exists(path) or available and FileAccess.file_exists(path),"still "+tape)
			evidence[bench.archive_key(item)] = doc
	verify(ids.size()==13,"13 private sources")
	verify(bench.valid({"id":"ab_risen"}) and bench.describe({"id":"ab_risen"}).case_id == "","evolution tape untouched")


func press(r, key):
	if not r._buttons.has(key):
		verify(false,"missing "+key)
		return
	r._buttons[key].grab_focus()
	r._buttons[key].pressed.emit()
	await frames()


func read(e, tape: String, observer := false):
	var st: SimState = e.state
	var id: String = expected[tape]
	var page := File.latest(st,id)
	verify(page.get("tape") == tape,"receipt for "+tape)
	if page.is_empty():
		return
	var s: Dictionary = st.flavor.story
	var saved_tick := st.tick
	var copy := SimState.from_dict(bytes_to_var(var_to_bytes(st.to_dict())))
	var frozen := File.latest(copy,id)
	verify(frozen == page and Record.validate(copy.record).ok,"state round-trip "+tape)
	verify(Record.get_event(st,page.event_id).is_empty(),"private "+tape)
	verify(Record.reports(st,{"tape":tape}).is_empty(),"no public footage "+tape)
	verify(gs.library.footage(st).filter(func(row):return row.tape==tape).size()==1,"one archive copy "+tape)
	verify(not gs.library.turning_points(st).any(func(row):return row.get("tape")==tape),"no private newspaper "+tape)
	verify(Record.get_event(st,page.event_id,true).tape == tape,"evidence id "+tape)
	var r = reader_type.new()
	root.add_child(r)
	r.start(e)
	await frames()
	var item: Dictionary = r._recording(page)
	verify(item.id == tape and item.film == (tape=="hb_bag"),"carrier "+tape)
	verify(r._recording(page.merged({"received_tick":st.tick+1},true)).is_empty(),"no future insert "+tape)
	verify(r._recording(page.merged({"case_id":"different"},true)).is_empty(),"no borrowed recording "+tape)
	if tape == "ns_berlin":
		var old := page.duplicate(true)
		old.tape = "ab_risen"
		verify(r._recording(old).id == "ns_berlin" and old.tape == "ab_risen","early inventory alias is read only")
	verify(r._recording_page({"kind":"briefing","tape":"unrelated"},s.history).is_empty(),"no unrelated footage")
	if s.pending.get("tape","") == tape and not observer:
		verify(r._buttons.has("inspect/"+id)==bench.valid(item),"assignment player "+tape)
		await press(r,"read/"+id)
	else:
		r._navigate(1)
		await frames()
		await press(r,"filter/3")
		await press(r,"index/"+str(page.event_id))
	verify(r._sheet.event_id == page.event_id and r._buttons.has("filter/3"),"find by receipt "+tape)
	var mark: Dictionary = page.marks.back()
	verify(r._buttons.has("mark/"+mark.id),"non-visual path "+tape)
	var button := "inspect/"+id
	var receipt: String = id+"/"+mark.id
	if bench.valid(item):
		await press(r,button)
		var v = r._viewer
		verify(is_instance_valid(v) and not v._failure,"play "+tape)
		if is_instance_valid(v) and not v._failure:
			var deck = v.bench
			verify(deck.paused and deck.sources[deck.active].id==tape,"pause on receipt "+tape)
			verify(deck.sources.size()==(2 if tape=="ns_relay" else 1),"only authorized pair "+tape)
			if tape == "ns_relay":
				verify(deck.sources[0].id=="ns_berlin","Berlin precedes Vienna")
				v.swap_source()
				verify(deck.active==0 and deck.paused,"reverse source")
				v.swap_source()
			if tape == "ns_berlin" and not observer:
				await input(KEY_N)
				verify(v._drawer.visible and v._items.get_child_count()>=page.captions.size(),"transcript drawer")
				await input(KEY_ESCAPE)
				verify(not v._drawer.visible and deck.paused,"read and return paused")
				await input(JOY_BUTTON_RIGHT_SHOULDER,true)
				verify(deck.frame_index()==1,"controller frame step")
				await input(KEY_COMMA)
				verify(deck.frame_index()==0,"keyboard frame step")
			for line in page.captions:
				v._update_caption((line.at+line.until)*.5)
				verify(v._subtitle.text==line.text,"caption at "+str(line.at)+" "+tape)
			v.jump_to(mark.at)
			verify(not v._subtitle.text.is_empty(),"on-screen description "+tape)
			v.mark_frame()
			v.replay()
			verify(not deck.paused and absf(deck.at-float(mark.at))<.08,"replay "+tape)
			v.dismiss()
			await frames()
			verify(root.gui_get_focus_owner()==r._buttons[button],"focus returns to source "+tape)
		if observer:
			verify(not s.marks.has(receipt) and not notes.seen(item),"no observer award "+tape)
		else:
			verify(notes.seen(item),"recovered "+tape)
			verify(bench.describe({"id":item.id,"film":item.film}).captions == page.captions,"archive reading strip "+tape)
			verify(gs.career.tape_dates.get(bench.archive_key(item)) == page.stamp,"receipt date "+tape)
			opened[tape] = true
	elif not observer:
		verify(not r._buttons.has(button),"no empty player "+tape)
		await press(r,"mark/"+mark.id)
	if not observer:
		verify(s.marks.has(receipt),"recorded finding "+tape)
		var found := File.latest(st,"mark_"+receipt)
		if not found.is_empty():
			verify(found.caused_by==page.event_id and found.cue.at==mark.at,"linked frame "+tape)
			await press(r,"mark/"+mark.id)
			verify(r._sheet.event_id==found.event_id,"return through findings "+tape)
			if bench.valid(item):
				await press(r,"replay/"+id)
				if is_instance_valid(r._viewer):
					verify(absf(float(r._viewer.bench.at)-mark.at)<.08,"return to mark "+tape)
					r._viewer.dismiss()
					await frames()
		verify(not Arc.mark(e,id,mark.id),"no duplicate evidence "+tape)
		var accessible := SimEngine.new(e.data)
		accessible.load_state(copy)
		verify(Arc.mark(accessible,id,mark.id),"mark the reading strip "+tape)
		verify(File.latest(accessible.state,"mark_"+receipt).text==found.text,"equivalent finding "+tape)
	verify(st.tick==saved_tick,"no elapsed game time "+tape)
	r.queue_free()
	await frames()


func scales():
	var initial := root.content_scale_factor
	for scale in [1.0,1.3]:
		root.content_scale_factor=scale
		await frames()
		for case_id in START:
			var shell := Control.new()
			root.add_child(shell)
			shell.size = Vector2(1600,900)/scale
			var r = reader_type.new()
			shell.add_child(r)
			var e := start(case_id)
			r.start(e)
			await frames()
			for stage in ["assignment","recordings","file"]:
				if stage == "recordings":
					await press(r,"read/"+str(expected[START[case_id]]))
					await press(r,"filter/3")
				elif stage == "file":
					await press(r,"filter/0")
				var prefix := "%s %s %s " % [case_id,stage,scale]
				verify(r._frame.size.x<=r.size.x+1 and r._frame.size.y<=r.size.y+1,prefix+"frame")
				var outside := []
				for b in r._buttons.values():
					if b.global_position.x < -2 or b.global_position.x+b.size.x>r.size.x+2:
						outside.append(b.text)
				verify(outside.is_empty(),prefix+"width "+str(outside))
				if stage=="assignment":
					var reel := str(expected[START[case_id]])
					var button: Button = r._buttons["read/"+reel]
					var viewport: ScrollContainer = r._columns[0]
					var below := button.get_global_rect().end.y-viewport.get_global_rect().end.y
					verify(below<=1,prefix+"visible reading action")
					button.grab_focus()
					await frames()
					verify(button.get_global_rect().end.y<=viewport.get_global_rect().end.y+1,prefix+"scroll to strip")
			shell.queue_free()
			await frames()
	root.content_scale_factor = initial
	await frames()


func sealed(e):
	var director = load("res://src/ui/StoryDirector.gd")
	var holder := Control.new()
	root.add_child(holder)
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	director.show_reel(holder)
	verify(holder.get_child_count()==0,"sealed reel waits for the badge")
	verify(Cases.originals(gs.career).size()==8,"Tape 02 requires handover")
	var ending = director.new()
	holder.add_child(ending)
	ending.configure(e)
	ending.poll()
	await frames()
	verify(Cases.originals(gs.career).size()==9 and gs.career.tape02 == e.state.flavor.story.tape02,"object carried into Tape 02")
	ending._reader.dismiss()
	ending.queue_free()
	await frames()
	var tv := start("night_shift")
	for index in [0,0,0,1,1]:
		advance(tv,choose(tv,index))
	verify(tv.state.flavor.story.ending_id=="badge","badge branch")
	verify(File.latest(tv.state,"corridor").is_empty() and File.latest(tv.state,"kitchen").is_empty(),"no ward films on TV route")
	var proof = director.new()
	holder.add_child(proof)
	proof.configure(tv)
	proof.poll()
	await frames()
	verify(gs.career.get("proof2055",{}).has("cut"),"editorial proof")
	proof._reader.dismiss()
	proof.queue_free()
	await frames()
	director.show_reel(holder)
	await frames()
	verify(holder.get_child_count()==1,"sealed proof admitted")
	if holder.get_child_count()==1:
		var slip = holder.get_child(0)
		if opened.has("ns_berlin") and opened.has("ns_relay"):
			slip._compare_sealed()
			await frames()
			var two := Array(slip._table.bench.sources)
			verify(two.size()==2 and two[0].id=="ns_berlin" and two[1].id=="ns_relay","sealed inventory pair")
			verify(not slip._table._subtitle.text.is_empty(),"captioned proof")
			slip._table.dismiss()
			await frames()
		for j in 3:
			slip._next_cut()
			await frames()
	holder.queue_free()
	await frames()


# A close-up counts only when it shows the same thing as a paper or sound
# source. Run both ways. Both require the same subsequent investigation.
func equivalent():
	var pairs := {
		"greenland_zero":["finder","ticket","two_holes","daughter"],
		"east_asian_drift":["booth","clerk","left_hand","reverse"],
		"madagascar_spores":["quay","taps","long_pause","vessel"],
		"layover":["counter","pass","twins","short"],
		"homeward_bound":["packet","voice","oven","confession"],
		"silent_passengers":["carousel","tag","ticket","return"],
		"the_slow_fold":["lamp","directory","back","sun"],
	}
	for id in pairs:
		var test: Array = pairs[id]
		for source in [test[0],test[1]]:
			var e := start(id)
			var st := e.state
			var label: String = id+" / "+source
			verify(Arc.mark(e,source,test[2]),"first mark "+label)
			verify(File.latest(st,test[3]).is_empty(),"independent second clue required "+label)
			var inputs: Array = {"east_asian_drift":["0","2"], "madagascar_spores":["0","1","4"],
				"layover":["0"],"homeward_bound":["2","2"],"silent_passengers":["0","1","1","2"]}.get(id,[])
			for key in inputs:
				verify(Arc.Desk.operate(st,key),"work desk "+label)
			var delay = choose(e,0)
			match id:
				"greenland_zero":
					advance(e,delay)
					choose(e,0)
					verify(Story.investigate(e,"nor"),label+" ask for the punch")
					advance(e,14)
					verify(Arc.mark(e,"punch","signature"),label+" pair with signature")
				"east_asian_drift":
					verify(Story.investigate(e,"jpn"),label+" ask for transfer")
					advance(e,9)
					verify(Arc.mark(e,"transfer","transfer"),label+" pair with transfer")
				"the_slow_fold":
					verify(Story.investigate(e,"nld"),label+" find canal")
					advance(e,delay)
					choose(e,0)
					verify(Story.investigate(e,"swe"),label+" ask for stamp")
					advance(e,16)
					verify(Arc.mark(e,"stamp","worker"),label+" pair with worker")
			verify(not File.latest(st,test[3]).is_empty(),"same discovery "+label)
			var other: String = test[1] if source == test[0] else test[0]
			verify(Arc.mark(e,other,test[2]),"distinct original "+label)
			verify(File.events(st,test[3]).size()==1,"no duplicate discovery "+label)


func archive_receipts(e):
	var st: SimState = e.state
	var s: Dictionary = st.flavor.story
	var clips := []
	for event in s.history:
		if event.has("captions"):
			clips.append(event.tape)
	verify(clips == ["ns_berlin","ns_relay","ns_prague","ns_ward","ns_kitchen"],"receipt chronology")
	st.status = "defeat_countermeasure"
	st.end_tick = st.tick
	st.final_score = 1034
	e._record_snapshot()
	var old_credits: Dictionary = gs.career.duplicate(true)
	verify(gs.archive_run(st),"write the finished campaign")
	var readback: Dictionary = gs.library.open_run(st.flavor.archive.id)
	verify(readback.ok,"read the finished campaign")
	if not readback.ok:
		return
	var restored: SimState = readback.sim_state
	var archive: Dictionary = restored.flavor.archive
	for tape in clips:
		var receipt := File.latest(restored,expected[tape])
		verify(receipt.tape == tape and receipt.captions == File.latest(st,receipt.id).captions,"saved description "+tape)
		verify(archive.footage.filter(func(row):return row.tape==tape).size()==1,"one film in saved world "+tape)
		verify(not archive.papers.any(func(row):return row.get("tape")==tape),"private film absent from press "+tape)
	verify(restored.flavor.story.marks == s.marks and restored.flavor.story.secrets == s.secrets,"marks and discoveries restored")
	verify(Memory.read(restored).any(func(row):return row.get("tape")=="ns_kitchen"),"saved handover")
	var again := SimEngine.new(e.data)
	again.start_new_campaign(gs.library.retry_config(restored))
	verify(File.latest(again.state,"inventory").tape=="ns_berlin","retry reopens first copy")
	verify(File.latest(again.state,"kitchen").is_empty() and again.state.flavor.story.marks.is_empty(),"fresh investigation")
	verify(gs.career==old_credits,"no credit on replay")


func night():
	var e := start("night_shift")
	var st := e.state
	var s: Dictionary = st.flavor.story
	verify(gs.start_run(st,Cases.listing("night_shift").cfg).ok,"open save slot")
	verify(File.latest(st,"relay").is_empty(),"no premature comparison")
	advance(e,choose(e,1))
	await read(e,"ns_relay")
	verify(Arc.mark(e,"phone","cup"),"remember the family habit")
	var copy := st.to_dict().duplicate(true)
	var days = choose(e,0)
	verify(Story.investigate(e,"cze"),"ask for original")
	advance(e,7)
	verify(File.latest(st,"prague_log").is_empty(),"no unsigned copy")
	advance(e,1)
	await read(e,"ns_prague")
	advance(e,days-8)
	verify(File.latest(st,"corridor").is_empty(),"description only at roll call")
	advance(e,choose(e,0))
	advance(e,choose(e,1))
	verify(s.pending.id=="ward" and File.latest(st,"kitchen").is_empty(),"corridor before handover")
	await read(e,"ns_ward")
	advance(e,choose(e,1))
	verify(s.ending_id=="original" and s.earned,"handover")
	await read(e,"ns_kitchen")
	verify(File.matches(st,"file/other_side+verified_operator"),"the handle and the family habit")
	await sealed(e)
	Story.acknowledge(st)
	verify(File.latest(st,"original").tape=="ns_kitchen","private ending retains receipt")
	verify(Memory.compose(st).any(func(row):return row.get("tape")=="ns_kitchen"),"handed-over kitchen close")
	for route in ["carbon","yard","missed"]:
		var alternate := SimEngine.new(e.data)
		alternate.load_state(SimState.from_dict(copy.duplicate(true)))
		var other := alternate.state
		var delay = choose(alternate,0 if route=="yard" else 1)
		if route != "missed":
			verify(Office.silence(other,"cze","No return line",int(other.flavor.story.cause)),"lose the station")
			verify(Story.investigate(alternate,"cze"),"request other route")
		advance(alternate,delay)
		var receipt := File.latest(other,"prague_"+route)
		verify(not receipt.is_empty() and not receipt.has("captions"),"paper only "+route)
		verify(File.latest(other,"prague_log").is_empty(),"no unearned Prague tape")
		advance(alternate,choose(alternate,1))
		advance(alternate,choose(alternate,1))
		advance(alternate,choose(alternate,0))
		verify(other.flavor.story.ending_id == "loop" and File.latest(other,"kitchen").is_empty(),"closed door")
		verify(not Memory.compose(other).any(func(row):return row.get("tape")=="ns_kitchen"),"no alternate ending leak")
	archive_receipts(e)


func shelf():
	var archive = load("res://src/ui/TapeArchive.gd").new()
	root.add_child(archive)
	await frames()
	archive._select_tab(2)
	await frames()
	verify(archive._found.size()==opened.size(),"case shelf includes only recovered sources")
	for key in evidence:
		verify(key in archive._found,"recovered key "+key)
		archive._play(key)
		await frames()
		var entry = archive._candidate
		verify(not entry.is_empty() and entry.captions==evidence[key].captions,"shelf matching text "+key)
		if entry.is_empty():
			continue
		archive._inspect()
		await frames()
		var inspector = archive._inspector
		verify(is_instance_valid(inspector) and not inspector._failure,"archive launches "+key)
		if is_instance_valid(inspector):
			inspector.jump_to(evidence[key].marks[0].at)
			verify(not inspector._subtitle.text.is_empty(),"recovered caption "+key)
			inspector.dismiss()
			await frames()
	archive.close()
	await frames()


func run():
	gs = root.get_node("GameState")
	bench = load("res://src/ui/TapeBench.gd")
	notes = load("res://src/ui/TapeNotes.gd")
	reader_type = load("res://src/ui/CaseReader.gd")
	validate_library()
	equivalent()
	await scales()
	await read(start("night_shift",true),"ns_berlin",true)
	for id in START:
		await read(start(id),START[id])
	await night()
	await shelf()
	verify(opened.size()==evidence.size(),"all installed sources exercised")
	print("Case recordings ",expected.size()," filed, ",opened.size()," installed and replayed, ",checks," checks, failures ",failures)
	quit(1 if failures else 0)
