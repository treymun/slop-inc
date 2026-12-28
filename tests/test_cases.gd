extends SceneTree

## godot --headless --path . --script res://tests/test_cases.gd
## Calendar fixtures advance the actual letter, courier and filing clocks
## without iterating the whole world. The natural mode also runs the map.
const Story := preload("res://src/sim/StoryCampaign.gd")
const Catalogue := preload("res://src/sim/CaseCatalogue.gd")
const Arc := preload("res://src/sim/CaseArc.gd")
const File := preload("res://src/sim/CaseFile.gd")
const Desk := preload("res://src/sim/CaseDesk.gd")
const Routes := preload("res://src/sim/CaseRoutes.gd")
const Inquiry := preload("res://src/sim/CaseInquiry.gd")
const Post := preload("res://src/sim/PrivatePost.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Office := preload("res://src/sim/CivicOffice.gd")
const CAREER := {"story_endings":{"night_shift/original":"A message for Mara"}}
var total := 0
var failed := 0
var context := ""
var natural := false
var visited := {}
var endings := {}
var proofs := {}
var voices := {}
var instruments := {}


func _initialize() -> void:
	run.call_deferred()


func verify(ok: bool, test: String) -> void:
	total += 1
	if not ok:
		failed += 1
		printerr("FAIL ",context,"   ",test)


func start(row: Dictionary, observer: bool = false, index: int = 0) -> SimEngine:
	var e := SimEngine.new(SimData.get_shared())
	var cfg: Dictionary = row.cfg.duplicate(true)
	cfg.civic_observer = true
	cfg.case_observer = observer
	if row.id == "night_shift_alt":
		cfg.tape02 = ["key","badge","reply"][index % 3]
	e.start_new_campaign(cfg)
	verify(File.active(e.state),"edition")
	return e


func read_pages(e: SimEngine, pattern: int) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	for task in Routes.leads(st):
		verify(st.regions.has(task.region_id) and task.remaining > 0,"lead region and dates")
		verify(Story.investigate(e,task.region_id),"request " + task.id)
		verify(not Routes.request(e,task.region_id,task.id),"duplicate request")
	if not Post.invitation(st).is_empty():
		verify(Post.reply(e,pattern % 2),"answer invitation")
		verify(not Post.reply(e,pattern % 2),"cannot duplicate a letter")
	for row in s.history.duplicate():
		if row.has("audio") and not voices.has(row.audio):
			var clip: String = "res://assets/audio/testimony/" + row.audio + ".ogg"
			verify(ResourceLoader.exists(clip) and row.get("transcript","") != "", "transcript " + row.id)
			voices[row.audio] = true
		for cue in row.get("marks",[]):
			if s.marks.has(row.id + "/" + cue.id) or not File.matches(st,cue.get("if","")):
				continue
			verify(Arc.mark(e,row.id,cue.id),"mark " + cue.id)
			verify(not Arc.mark(e,row.id,cue.id),"duplicate mark " + cue.id)
	for id in Inquiry.unresolved(st):
		compare(e,id,pattern % 2 == 1)


func compare(e: SimEngine, id: String, appeal: bool) -> void:
	var st := e.state
	var row := Inquiry.read(st,id)
	var alt := []
	for item in row.items:
		if not item.ready:
			return
		if item.index not in row.answer:
			alt.append(item.index)
	var path := "appeal" if appeal else "sealed"
	verify(not Inquiry.send(e,id,appeal),"cannot file two empty slots")
	if alt.size() >= 2:
		verify(Inquiry.pin(st,id,alt[0]) and Inquiry.pin(st,id,alt[1]),"alternate pair")
		verify(Inquiry.test(st,id) and not Inquiry.read(st,id).ready,"check rejects unrelated evidence")
		verify(not Inquiry.send(e,id,appeal),"unmatched pair")
	for i in row.answer:
		verify(Inquiry.pin(st,id,i),"pin %s" % i)
	verify(Inquiry.test(st,id) and Inquiry.read(st,id).ready,"coherent account")
	verify(Inquiry.send(e,id,appeal),"send " + path)
	verify(not Inquiry.send(e,id,appeal),"duplicate comparison")
	verify(not Inquiry.pin(st,id,0),"submitted evidence is frozen")
	var step := File.latest(st,"cross_"+id)
	verify(step.get("linked_events",[]).size() == 2 and step.choice_id == path,"two originals retained")
	verify(st.flavor.story.wires.has(row.appeal.wire.id) == appeal,"a notice requires explicit release")
	proofs[st.flavor.story.id + "/" + id + "/" + path] = true


func work(st: SimState, pattern: int) -> void:
	var table := Desk.read(st)
	if table.is_empty():
		return
	instruments[table.mode] = true
	var seq := []
	match table.mode:
		"sync": seq = ["forward","forward","forward","forward"]
		"switch": seq = ["1","1"]
		"junction": seq = ["0","2"]
		"calendar": seq = ["0"]
		"pulse": seq = ["0","1","4"] if st.flavor.story.pending.id == "start" else ["0","3","4"]
		"harbour": seq = ["0","0","1"]
		"sort": seq = ["2","2"]
		"map": seq = ["1"] if pattern % 2 == 0 else ["1","2"]
		"claim": seq = ["0","1","1","2"]
		"proof":
			for i in table.state.size():
				if table.state[i] == 0:
					seq.append(str(i))
		"cut": seq = ["3"] if pattern % 2 == 0 else ["0"]
		_:
			if table.controls.size() > 0:
				seq = [table.controls[0].id]
	verify(not Desk.operate(st,"inexistent"),"discard invalid control")
	if not seq.is_empty():
		verify(Desk.operate(st,seq[0]) and Desk.operate(st,"undo"),"undo")
		verify(Desk.read(st).state == table.state,"undo restores instrument")
	for key in seq:
		verify(Desk.operate(st,key),"operate " + table.mode + " " + str(key))
	verify(not Desk.read(st).reading.is_empty(),"reading " + table.mode)


func restore(e: SimEngine) -> void:
	var st := e.state
	var next := Story.next_tick(st)
	var reader := SimState.from_dict(bytes_to_var(var_to_bytes(st.to_dict())))
	e.load_state(reader)
	verify(e.state.rng_state == st.rng_state,"seed")
	verify(e.state.flavor.story == st.flavor.story,"story round trip")
	verify(Desk.read(e.state) == Desk.read(st),"working copy")
	verify(Story.next_tick(e.state) == next,"same deadline")


func route(row: Dictionary, path: String, pattern: int) -> void:
	context = row.id + " / " + path
	var observing := path == "observe"
	var attended := not observing and pattern != 3
	var e := start(row,observing,pattern)
	var st := e.state
	if not File.active(st):
		return
	var s: Dictionary = st.flavor.story
	var book := File.archive(st)
	var previous := -1
	for day in 700:
		if st.status != "ongoing":
			break
		if attended and previous != s.history.size():
			read_pages(e,pattern)
			previous = s.history.size()
		if not s.pending.is_empty() and not observing:
			var node: Dictionary = s.pending
			if node.kind == "ending":
				verify(not Story.decide(e,0),"ending is not an action")
				Story.acknowledge(st)
			else:
				if attended:
					work(st,pattern)
				if s.visits == 1 and pattern == 0:
					restore(e)
					st = e.state
					s = st.flavor.story
					node = s.pending
				var index := int(path[s.visits]) if path.length() > s.visits else 0
				verify(not Story.decide(e,-1) and not Story.decide(e,node.choices.size()),"invalid decision")
				if index >= node.choices.size() or not node.choices[index].enabled:
					verify(false,"action unavailable %s[%d]" % [node.id,index])
					index = 0
				var choice := str(node.choices[index].id)
				visited[row.id + "/" + node.id + "/" + choice] = true
				verify(Story.decide(e,index),"choose " + choice)
				if attended:
					read_pages(e,pattern)
		if s.completed and s.echo_due < 0 and s.pending.is_empty() and s.jobs.is_empty():
			break
		if natural:
			for j in 6:
				if st.status == "ongoing":
					e.step_tick()
		else:
			st.tick += 6
			Story.day(e)
	verify(s.completed and s.ending_id != "cut","case reached final chapter")
	verify(s.earned == (not observing and s.id != "world"),"outcome credit")
	verify(not s.history.is_empty() and Record.validate(st.record).ok,"valid archive")
	verify(s.visits >= 4 if s.id != "world" else s.visits >= 2,"sustained campaign")
	if observing:
		verify(s.answered == 0 and s.desk_log.is_empty(),"watching files no actions")
		verify(s.abstentions == s.visits,"all choices attributable")
	if attended and not natural and not row.historical and row.id != "world":
		verify(s.get("checks",{}).size() == Inquiry.available(st).size(),"all accessible conflicts found")
		for entry in book.checks:
			if not File.matches(st,entry.get("if","")):
				continue
			var response := Inquiry.read(st,entry.id)
			verify(response.filed and not response.result.is_empty(),"reply " + entry.id)
			if not response.result.is_empty():
				verify(response.result.tick == response.due_tick,"exact delivery date")
				for key in response.picked:
					verify(Inquiry.followups(st,response.items[key].file).has(response.result),"addendum on reread")
	if observing:
		verify(not s.earned,"no observer awards")
	elif row.id != "world":
		endings[row.id + "/" + s.ending_id] = true
	for item in s.history:
		verify(item.visibility == "private" and Record.get_event(st,item.event_id).is_empty(),"privacy " + item.id)
		verify(Record.get_event(st,item.event_id,true).get("title") == item.title,"preserved " + item.id)
		verify(item.get("caused_by",0) < item.event_id,"chronology " + item.id)
	if row.id == "night_shift" and not observing:
		check_night(st)
	if st.status == "ongoing":
		var before: int = s.history.size()
		Arc.close(e,["victory","defeat_countermeasure","burnout"][pattern % 3])
		verify(s.history.size() > before and s.pending.is_empty(),"closing voice")
	print(context, "   ",s.ending_id,"   day ",st.get_day(),"   ",s.history.size()," filings")


func check_night(st: SimState) -> void:
	var s: Dictionary = st.flavor.story
	if s.ending_id == "blackout":
		for rid in ["deu","aut","cze"]:
			verify(not Office.place(st,rid).get("on_air",true),"silent station " + rid)
	if s.ending_id == "original":
		verify(s.tape02 in Catalogue.WARDS,"continuity object")
	if s.ending_id == "badge":
		verify(File.matches(st,"file/archive"),"2055 proof")
	if s.ending_id == "loop":
		verify(s.get("permanent",false),"the ward remains open")


func household(id: String, reply: int) -> void:
	context = "home / " + id + " / " + str(reply)
	var e := start(Catalogue.listing(id))
	var st := e.state
	var s: Dictionary = st.flavor.story
	for d in 1111:
		st.tick += 6
		Post.day(e)
		if reply >= 0 and not Post.invitation(st).is_empty():
			verify(Post.reply(e,reply),"private reply")
	verify(not s.last_contact.is_empty(),"retained conversation")
	if reply < 0:
		verify(not s.absence.is_empty() and s.post.agenda.is_empty(),"unanswered deadline")
		var gone: Dictionary = s.absence
		Post.close(e,"defeat_countermeasure")
		verify(s.postscript_home.absent and s.absence == gone,"no invented homecoming")
	else:
		verify(s.absence.is_empty() and s.letters >= 14,"three years at home")
		verify(not File.latest(st,"letter_anniversary").is_empty(),"anniversary")
		verify(s.post.sent.size() == 2,"both opportunities")
		Post.close(e,"victory")
		verify(not s.absence.is_empty() and s.postscript_home.absent,"home lost")


func register(id: String) -> void:
	context = "long run / " + id
	var e := start(Catalogue.listing(id))
	var st := e.state
	st.tick = 251*6
	st.status = "defeat_burnout"
	for deaths in [0,1,14]:
		st.global_collapsed = float(deaths)
		for lab in 3:
			st.research_mobilized = lab > 0
			st.research_deployed = lab > 1
			var text := str(SimFlavor.epilogue(st,e.data).text)
			verify(not text.contains("{") and not text.contains("too fast"),"complete register " + text)
			if deaths == 0:
				verify(text.contains("no recorded deaths"),"zero deaths")
			elif deaths == 1:
				verify(text.contains("One death"),"one death")


func interrupted() -> void:
	context = "interrupted"
	var e := start(Catalogue.listing("night_shift"))
	var st := e.state
	verify(Story.decide(e,0),"assign custody")
	verify(Story.investigate(e,"aut"),"launch enquiry")
	Arc.close(e,"defeat_countermeasure")
	var s: Dictionary = st.flavor.story
	verify(not s.completed and not s.earned and s.ending_id == "cut","no credit for cut run")
	verify(s.pending.is_empty() and s.jobs.is_empty() and s.leads.is_empty(),"cancel outstanding work")
	verify(File.latest(st,"cut").text.contains("Undelivered"),"identify the missing paper")
	for path in ["tv","ward"]:
		e = start(Catalogue.listing("night_shift"))
		st = e.state
		verify(Story.decide(e,0 if path == "tv" else 1),"route")
		var first := File.latest(st,"start")
		verify(Office.silence(st,"aut","Fixture",first.event_id),"station goes dark")
		verify(Story.investigate(e,"aut"),"seek duplicate")
		for n in 5:
			st.tick += 6
			Story.day(e)
		var paper := "vienna_van" if path == "tv" else "vienna_carbon"
		verify(File.matches(st,"file/" + paper),"duplicate depends on custody")


func read_only() -> void:
	context = "observer"
	var e := SimEngine.new(SimData.get_shared())
	var cfg: Dictionary = Catalogue.listing("night_shift").cfg
	cfg.observer = true
	e.start_new_campaign(cfg)
	var st := e.state
	Story.observe(st,false)
	verify(Story.observing(st),"global observer is read-only")
	verify(not Desk.operate(st,"0") and not Story.decide(e,1),"desk and decision disabled")
	verify(not Arc.mark(e,"inventory","badge"),"no marks")
	var lead := false
	var prompt := false
	for d in 260:
		st.tick += 6
		Story.day(e)
		if not lead and Routes.leads(st).size():
			lead = true
			verify(not Story.investigate(e,"aut") and Story.clue(st).is_empty(),"no map claim")
		if not prompt and not Post.invitation(st).is_empty():
			prompt = true
			verify(not Post.reply(e,0),"no response")
	verify(lead and prompt,"observer opportunities exercised")
	verify(not Inquiry.pin(st,"drawer",1),"no comparisons")
	verify(st.flavor.story.completed and not st.flavor.story.earned,"no ending credit")
	verify(st.flavor.story.marks.is_empty() and st.flavor.story.secrets.is_empty(),"no evidence credit")
	verify(st.flavor.story.post.sent.is_empty() and st.flavor.story.desk_log.is_empty(),"no private actions")


func run() -> void:
	var args := OS.get_cmdline_user_args()
	natural = args.has("natural")
	var originals := Catalogue.originals(CAREER)
	var historical := Catalogue.history()
	verify(Catalogue.originals().size() == 8 and originals.size() == 9,"unlock Tape 02")
	verify(historical.size() == 10,"historical menu")
	var count := 0
	var rows := originals.duplicate()
	for initial in ["greenland_zero","homeward_bound","layover"]:
		var row := Catalogue.listing(initial)
		row.cfg.erase("story_id")
		row.id = "world"
		rows.append(row)
	for row in rows:
		var paths := ["0000","0101","1000","1101","0011","observe"]
		if row.id == "world":
			paths = ["00","01","10","11","observe"]
		if row.id == "night_shift_alt":
			paths[4] = "0111"
		if row.id == "night_shift":
			paths = ["00000","01111","11000","10011","02120","observe"]
		for j in paths.size():
			route(row,paths[j],j)
			count += 1
			await process_frame
		context = row.id
		if row.id == "world":
			continue
		for id in File.source(row.id).nodes:
			var node: Dictionary = File.source(row.id).nodes[id]
			if not node.has("choices"):
				verify(endings.has(row.id + "/" + id),"unreached ending " + id)
		if not natural:
			for pair in File.source(row.id).get("checks",[]):
				for kind in ["sealed","appeal"]:
					verify(proofs.has(row.id + "/" + pair.id + "/" + kind),"unresolved " + pair.id + "/" + kind)
	verify(voices.size() == 13,"spoken and sound readings " + str(voices.keys()))
	verify(instruments.size() >= 11,"all instruments")
	interrupted()
	read_only()
	for id in ["greenland_zero","homeward_bound","layover"]:
		register(id)
		for reply in [-1,0,1]:
			household(id,reply)
	print("CASE ROUTES ",count,"   ENDINGS ",endings.size(),"   COMPARISONS ",proofs.size(),"   CHECKS ",total,"   FAILURES ",failed)
	quit(1 if failed else 0)

