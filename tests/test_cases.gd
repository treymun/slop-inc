extends SceneTree

## godot --headless --path . --script res://tests/test_cases.gd
## Calendar fixtures advance the actual letter, courier and filing clocks
## without iterating the whole world. Add -- natural for the live map or
## -- branches for every reachable sequence of authored choices, or
## -- full to carry selected live campaigns through the final register.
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
var through_closing := false
var visited := {}
var endings := {}
var proofs := {}
var voices := {}
var instruments := {}
var paths_completed := {}
var found_secrets := {}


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
		if s.pending.is_empty() and s.facts["lead/" + task.id] == s.cause:
			var order := File.latest(st,"ask_" + task.id)
			verify(s.objective == order.text and order.text.contains(File.stamp(st,order.due_tick)),"dated assignment in transit")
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
		"spelling": seq = ["0","1","1","2"]
		"timeline": seq = ["0","1"]
		"permission": seq = ["0","0","0"] if pattern == 0 else ["0"]
		"crop": seq = ["1"] if pattern == 0 else (["2"] if pattern == 1 else ["0"])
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
	if row.id != "world":
		verify(st.era_id == row.era and s.thread == row.witness,"opening era and witness")
		verify(st.flavor.get("origin_city","") == row.locality,"day-zero location")
		var notice := str(st.flavor.get("pz",""))
		verify(not notice.is_empty() and not notice.contains(row.witness),"safe opening")
		var wire := false
		for copy in Record.reports(st,{"through_tick":0}):
			if copy.get("tag") == "pz":
				wire = true
				verify(copy.get("city") == row.locality and copy.text == notice,"opening edition")
				verify(copy.source_id == "wire" and copy.get("source") != row.witness,"neutral introduction")
		verify(wire,"day-zero edition")
		verify(not s.pending.is_empty() and s.pending.region_id == row.cfg.starting_region_id,"opening region")
		if row.id.begins_with("hist_"):
			var date_note := File.latest(st,"dates")
			verify(not date_note.is_empty() and date_note.text.contains("fictional"),"alternate calendar")
	var previous := -1
	for day in (10000 if through_closing else 700):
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
		if not through_closing and s.completed and s.echo_due < 0 and s.pending.is_empty() and s.jobs.is_empty():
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
	for key in s.wires:
		var notice := Record.get_event(st,int(s.wires[key]))
		verify(not notice.is_empty(),"publicly filed " + key)
		if notice.is_empty():
			continue
		var released := "%s  %s  %s" % [notice.source,notice.title,notice.text]
		verify(not released.contains(s.thread) or (row.id == "silent_passengers" and key == "names" and s.facts.has("name")),"consent on wire " + key)
	if row.id == "night_shift" and not observing:
		check_night(st)
	if through_closing:
		verify(st.status != "ongoing" and s.pending.is_empty(),"world reached its own conclusion")
		verify(s.has("closing") and File.latest(st,"last_" + s.ending_id).tick == st.tick,"case closed with world")
		verify(File.latest(st,"letter_end").get("absent",false) == not s.absence.is_empty(),"family closure")
		var excerpt := SimFlavor.epilogue(st,e.data)
		verify(not excerpt.text.is_empty() and not excerpt.text.contains("{"),"complete closing register")
		if st.status == "defeat_countermeasure" and not SimFlavor.unfinished_register(st):
			var imprints: Dictionary = e.data.flavor.epilogue.local
			var key := str(s.volume) + "/" + str(s.ending_id)
			verify(excerpt.text.contains(imprints.get(key,imprints[s.volume])),"local detail survived")
			verify(not excerpt.text.contains(s.thread),"private correspondent stays private")
		verify(SimFlavor.epilogue(st,e.data) == excerpt,"same edition on reread")
		print(st.status,"   ",excerpt.text,"   ",excerpt.cite)
	if st.status == "ongoing":
		var before: int = s.history.size()
		Arc.close(e,["victory","defeat_countermeasure","burnout"][pattern % 3])
		verify(s.history.size() > before and s.pending.is_empty(),"closing voice")
		if not natural and s.completed:
			st.status = "defeat_burnout"
			var page := SimFlavor.epilogue(st,e.data)
			var local: Dictionary = e.data.flavor.epilogue.local
			var binding := str(s.volume) + "/" + str(s.ending_id)
			verify(page.text.contains(local.get(binding,local[s.volume])),"local detail after burnout")
			verify(not page.text.contains("{") and not page.text.contains(s.thread),"anonymous local witness")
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
		for key in ["invite","wait"]:
			var slip := File.latest(st,"unsent_" + key)
			verify(slip.get("automatic",false) and slip.get("visibility") == "private","private unanswered envelope")
			if not slip.is_empty():
				verify(slip.caused_by == File.latest(st,"letter_" + key).event_id,"original question retained")
				verify(slip.tick == File.latest(st,"letter_" + key).tick + 21*6,"three Sundays")
				verify(s.facts["mail/" + key + "/unsent"] == slip.event_id,"explanation retained")
		verify(s.post.sent.is_empty() and s.last_contact.event_id == File.latest(st,"letter_return").event_id,"no reply invented")
		var gone: Dictionary = s.absence
		Post.close(e,"defeat_countermeasure")
		verify(s.postscript_home.absent and s.absence == gone,"no invented homecoming")
	else:
		verify(File.latest(st,"unsent_invite").is_empty() and File.latest(st,"unsent_wait").is_empty(),"no spurious missed reply")
		verify(s.absence.is_empty() and s.letters >= 14,"three years at home")
		verify(not File.latest(st,"letter_anniversary").is_empty(),"anniversary")
		verify(s.post.sent.size() == 2,"both opportunities")
		Post.close(e,"victory")
		verify(not s.absence.is_empty() and s.postscript_home.absent,"home lost")


func carrier(id: String, forward: bool) -> void:
	context = id + " / carrier " + str(forward)
	var e := start(Catalogue.listing(id))
	var st := e.state
	var s: Dictionary = st.flavor.story
	var rid: String = File.source("correspondents")[st.era_id].region_id
	for day in range(1,66):
		st.tick = day*6
		Post.day(e)
		if not Post.invitation(st).is_empty():
			verify(Post.reply(e,1 if forward else 0),"household reply")
		if day == 40:
			var reference := int(s.last_contact.event_id)
			verify(Office.silence(st,rid,"Line under repair",reference,60*6),"temporary outage")
			verify(File.condition(st,rid) == "dark","line closed")
	verify(File.condition(st,rid) == "open","line restored")
	if forward:
		var letter := File.latest(st,"letter_kept")
		verify(letter.get("delivery") == "carbon" and s.absence.is_empty(),"carrier delivered a duplicate")
	else:
		verify(not s.absence.is_empty() and s.post.agenda.is_empty(),"last contact survives reopening")
		verify(File.latest(st,"letter_kept").is_empty(),"no reply on the broken line")


func register(id: String) -> void:
	context = "long run / " + id
	var e := start(Catalogue.listing(id))
	var st := e.state
	st.tick = 6
	Post.day(e)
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
	st.status = "defeat_countermeasure"
	st.research_deployed = true
	st.tick = 6
	for seed_value in 12:
		st.initial_seed = seed_value
		for deaths in [0,1,11]:
			st.global_collapsed = float(deaths)
			var page := SimFlavor.epilogue(st,e.data)
			verify(not page.text.contains("1 days") and not page.text.contains("{"),"time and variables " + page.text)
			var expected := "no recorded deaths" if deaths == 0 else ("One death" if deaths == 1 else "11 deaths")
			verify(page.text.contains(expected),"accurate final count")
	st.research_deployed = false
	st.tick = 2200*6
	var unfinished := SimFlavor.epilogue(st,e.data)
	verify(unfinished.cite.contains("unfinished") and not unfinished.text.contains("release"),"calendar stop is not a release")
	st.research_deployed = true
	st.flavor["cure_day"] = 2199
	st.global_active = 0.0
	st.global_risen = 0.0
	st.arrivals.clear()
	verify(not SimFlavor.unfinished_register(st),"genuine recovery on the last day")
	st.arrivals.append({})
	verify(SimFlavor.unfinished_register(st),"unresolved arrival")
	st.arrivals.clear()
	st.global_risen = 5.0
	verify(SimFlavor.unfinished_register(st),"unresolved night shift")
	st.global_risen = 0.0
	st.global_active = 3.0
	unfinished = SimFlavor.epilogue(st,e.data)
	verify(unfinished.cite.contains("unfinished") and unfinished.text.contains("2199"),"a release alone does not close the register")
	verify(not unfinished.text.contains("{") and unfinished.text.contains("11 deaths"),"incomplete returns")
	st.flavor.story.post.kept = true
	SimFlavor.on_conclude(e,st.status)
	var early: String = File.source("correspondents")[st.era_id].lines.early
	verify(st.flavor.story.postscript_home.text == early,"no invented homecoming at calendar stop")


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
	var question := start(Catalogue.listing("hist_east"))
	Arc.close(question,"victory")
	var cut := str(File.latest(question.state,"cut").text)
	verify(cut.ends_with("Who is Nina?") and not cut.contains("?."),"punctuation on interrupted questions")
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


## Every optional line that goes to print is deliberate. A name can be
## restored independently of the other two details on its own proof.
func editions(id: String, key: String, words: Array) -> void:
	context = id + " / public proof"
	var e := start(Catalogue.listing(id))
	var st := e.state
	verify(Story.decide(e,0),"reach proof")
	while st.flavor.story.pending.is_empty() and st.get_day() < 120:
		st.tick += 6
		Story.day(e)
	var table := Desk.read(st)
	verify(table.get("mode") == "proof","editable public notice")
	if table.is_empty():
		return
	var state := var_to_bytes(st.to_dict())
	var results := {}
	for mask in 8:
		e.load_state(SimState.from_dict(bytes_to_var(state)))
		for j in 3:
			if int(table.state[j]) != ((mask >> j) & 1):
				verify(Desk.operate(e.state,str(j)),"proof bit " + str(j))
		verify(Story.decide(e,1),"issue edition " + str(mask))
		var edition := int(e.state.flavor.story.wires.get(key,0))
		var paper := Record.get_event(e.state,edition)
		verify(edition > 0 and paper.has("text"),"public receipt")
		var body := str(paper.get("text","")).to_lower()
		results[body] = true
		for j in 3:
			verify(body.contains(words[j]) == bool(mask & (1 << j)),"redaction " + str(words[j]) + " / " + str(mask))
	verify(results.size() == 8,"distinct public proofs")
	e.load_state(SimState.from_dict(bytes_to_var(state)))
	for j in 3:
		if int(table.state[j]) == 0:
			Desk.operate(e.state,str(j))
	verify(Story.decide(e,0) and not e.state.flavor.story.wires.has(key),"draft stays private")


## Passing the exact deadline makes the local default final. A saved
## working copy cannot be mistaken for either an order or a release.
func missed_deadline(id: String) -> void:
	context = id + " / deadline"
	var e := start(Catalogue.listing(id))
	var st := e.state
	var s: Dictionary = st.flavor.story
	var window := int(s.pending.deadline_tick)
	var intended: String = s.pending.choices[s.pending.default].id
	if not s.table.is_empty():
		verify(Desk.operate(st,"0"),"unsubmitted change")
	st.tick = window
	verify(not Story.decide(e,0),"deadline enforced before processing")
	Story.day(e)
	var receipt := File.latest(st,"start")
	verify(receipt.get("automatic",false) and receipt.choice_id == intended,"local filing")
	verify(not receipt.effect.contains("your ") and File.matches(st,"automatic/start"),"no claim for unsubmitted work")
	verify(s.answered == 0 and s.abstentions == 1 and s.desk_log.is_empty(),"no player credit or release")
	for task in Routes.leads(st):
		st.tick = int(task.deadline_tick)
		verify(not Routes.request(e,task.region_id,task.id),"enquiry window")
		Story.day(e)
		verify(File.matches(st,"missed/"+task.id),"expired request archived")
		if s.pending.is_empty() and s.facts["lead/" + task.id] == s.cause:
			var source: Dictionary = File.archive(st)
			var missed: String = source.leads[task.id].missed
			verify(s.objective == source.documents[missed].follow and s.objective != task.clue,"expired task replaced")


func objectives(row: Dictionary) -> void:
	context = row.id + " / reading copy"
	var e := start(row)
	var st := e.state
	var s: Dictionary = st.flavor.story
	var book := File.archive(st)
	verify(e.data.flavor.epilogue.local.has(s.volume),"edition has its own local record")
	for lead in book.leads.values():
		for field in ["file","dark","missed","via"]:
			if lead.has(field):
				verify(not book.documents[lead[field]].get("follow","").is_empty(),"receipt reading " + field)
	while s.pending.is_empty() and st.get_day() < 90:
		st.tick += 6
		Story.day(e)
	verify(Story.decide(e,0),"opening")
	var leads := Routes.leads(st)
	if leads.is_empty():
		return
	var task: Dictionary = leads.front()
	verify(Story.investigate(e,task.region_id),"first enquiry")
	st.tick = int(File.latest(st,"ask_" + task.id).due_tick)
	Story.day(e)
	var paper: String = book.leads[task.id].file
	verify(s.objective == book.documents[paper].follow,"read the delivered page")
	for node in book.nodes.values():
		if node.has("choices"):
			verify(node.choices[node.get("default",0)].has("local"),"witness response at deadline")


func late_copy() -> void:
	context = "Funston / late copy"
	var e := start(Catalogue.listing("hist_funston"))
	var st := e.state
	var s: Dictionary = st.flavor.story
	verify(Story.decide(e,0),"authorize printing")
	st.tick = 33*6
	Story.day(e)
	verify(Story.investigate(e,"fra"),"late request")
	st.tick = 36*6
	Story.day(e)
	verify(Story.decide(e,0),"second assignment")
	var next: String = s.objective
	st.tick = 51*6
	Story.day(e)
	verify(File.matches(st,"landed/brest") and next == s.objective,"older page cannot overwrite newer task")


func handover() -> void:
	context = "Night Shift / lost paper"
	for sealed in [false,true]:
		var e := start(Catalogue.listing("night_shift"))
		var st := e.state
		var s: Dictionary = st.flavor.story
		for day in 120:
			if not s.pending.is_empty():
				if s.pending.id == "roll":
					verify(s.pending.text.contains("shredder"),"no signed Prague receipt invented")
					verify(Desk.operate(st,"1") and Desk.operate(st,"2"),"omit fourth and keep tenth")
				if s.pending.id == "dead_air":
					verify(s.pending.text.contains("proof never left") == sealed,"private proof stays in the room")
					verify(s.pending.text.contains("left the fourth card") != sealed,"public receipt reflects the edit")
					break
				verify(Story.decide(e,1 if sealed and s.pending.id == "roll" else 0),"advance without mail")
			st.tick += 6
			Story.day(e)
		verify(s.pending.get("id") == "dead_air","reach interruption")


## Check the actual return page for every small arrangement, including
## adjacent settings that lead to the same branch in the main story.
func receipts(id: String) -> void:
	var e := start(Catalogue.listing(id))
	var opening := var_to_bytes(e.state.to_dict())
	var count := {"layover":9,"silent_passengers":27,"hist_east":18,"hist_wuhan":12,"night_shift":16}
	for index in count[id]:
		context = id + " / desk " + str(index)
		e.load_state(SimState.from_dict(bytes_to_var(opening)))
		var st := e.state
		var s: Dictionary = st.flavor.story
		var setting := [index%3,(index/3)%3,index/9]
		var paper := ""
		var choice := 0
		match id:
			"layover":
				setting.resize(2)
				paper = "visits"
			"silent_passengers":
				paper = "rack"
			"hist_east":
				paper = "match"
			"hist_wuhan":
				setting = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,1,0],[2,0,1]][index%6]
				choice = index/6
				paper = "report"
			"night_shift":
				setting = [index & 1,(index >> 1) & 1,(index >> 2) & 1,(index >> 3) & 1]
				paper = "tv_cut"
		s.table.state = setting
		verify(Story.decide(e,choice),"file arrangement")
		st.tick = (12 if id == "silent_passengers" else 9)*6
		Story.day(e)
		var receipt := File.latest(st,paper)
		verify(not receipt.is_empty(),"receipt delivered")
		if receipt.is_empty():
			continue
		var body: String = receipt.text
		match id:
			"layover":
				var gap := absi(int(setting[1])-int(setting[0]))
				verify((body.contains("fortnight") or body.contains("Two whole Sundays")) == (gap == 2),"two-week gap")
				verify(body.contains("at once") == (gap == 0),"same-day booking")
			"silent_passengers":
				verify(body.contains("loose tag") == (setting[0] == 2),"held tag")
				verify(not body.contains("public"),"no public label before approval")
				if setting[1] == 2:
					verify(not body.contains("Cida has") and not body.contains("Bia’s name"),"held photograph")
			"hist_east":
				verify(body.contains("parcels stayed on the rack") == (setting[0] == 2 and setting[1] == 2),"held parcels")
				if setting[2] == 0 and setting[0] != setting[1] and 2 not in setting:
					verify(body.contains("kept the tin") or body.contains("stay in the office"),"single fare")
			"hist_wuhan":
				verify(s.wires.has("bus") == (choice == 0),"no transmission from private desk")
				if choice == 0:
					var report := Record.get_event(st,s.wires.bus)
					verify(report.text.contains("search for a young passenger has ended") == (setting[2] == 2),"last slip on wire")
					var returned := body.contains("safe return") or body.contains("crossed the boy")
					verify(returned == (setting[2] == 2),"receipt follows final slip")
				else:
					verify(receipt.source == "Room phone" and receipt.title == "A telephone reply","private byline")
			"night_shift":
				verify(body.contains("blank leader") == (index == 0),"blank copy")
				verify(body.contains("sound ends") == (index != 0 and setting[2] == 0),"excluded audio")
				verify(body.contains("stills of the badge") == (setting[3] == 1),"badge receipt")


## Fork a fresh serialized state for each offered action. Both comparison
## outcomes are played, including evidence that changes which choices exist.
func walkthrough(e: SimEngine, prefix: String, pattern: int) -> void:
	var st := e.state
	var s: Dictionary = st.flavor.story
	var id: String = s.id
	context = id + " / " + prefix
	var previous := -1
	while not s.completed and s.pending.is_empty() and st.tick < 900*6:
		if previous != s.history.size():
			read_pages(e,pattern)
			previous = s.history.size()
		st.tick += 6
		Story.day(e)
	read_pages(e,pattern)
	for secret in s.secrets:
		found_secrets[id+"/"+secret] = true
	if s.completed:
		verify(not s.ending.is_empty() and s.earned,"full ending")
		verify(s.visits == prefix.length(),"one receipt per choice")
		var key: String = id+"/"+prefix
		paths_completed[key] = s.ending_id
		return
	if prefix.length() >= 7 or s.pending.is_empty():
		verify(false,"missing next chapter or unbounded cycle")
		return
	work(st,pattern)
	Arc.refresh(st)
	var branch := var_to_bytes(st.to_dict())
	var node: Dictionary = s.pending
	for i in node.choices.size():
		var option: Dictionary = node.choices[i]
		context = id + " / " + prefix + str(i)
		var fresh := SimState.from_dict(bytes_to_var(branch))
		e.load_state(fresh)
		verify(e.state.flavor.story.pending.choices[i] == option,"fresh pending")
		if not option.enabled:
			verify(not Story.decide(e,i),"locked action")
			continue
		var action_key := "%s/%s/%s" % [id,node.id,option.id]
		visited[action_key] = true
		if not Story.decide(e,i):
			verify(false,"available action refused")
			continue
		walkthrough(e,prefix+str(i),pattern)


func branches() -> void:
	var rows := Catalogue.originals(CAREER) + Catalogue.history()
	for row in rows:
		for pattern in [0,1]:
			walkthrough(start(row,false,pattern),"",pattern)
			await process_frame
		var book := File.source(row.id)
		context = row.id
		for node_id in book.nodes:
			for option in book.nodes[node_id].get("choices", []):
				var action_key: String = row.id + "/" + node_id + "/" + option.id
				verify(visited.has(action_key),"unvisited "+action_key)
		for secret in book.secrets:
			verify(found_secrets.has(row.id+"/"+secret.id),"unread "+secret.id)
	print("ALL ACTIONS   ",visited.size(),"   PATHS   ",paths_completed.size(),"   SECRETS   ",found_secrets.size(),"   CHECKS   ",total,"   FAILURES   ",failed)
	quit(1 if failed else 0)


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.has("full"):
		natural = true
		through_closing = true
		for trial in [["night_shift","00000",0],["night_shift","10011",1],["night_shift_alt","0111",2],
				["layover","0101",1],["hist_kivu","0000",0],["homeward_bound","1000",3]]:
			route(Catalogue.listing(trial[0]),trial[1],trial[2])
			await process_frame
		print("WORLD ENDINGS   CHECKS ",total,"   FAILURES ",failed)
		quit(1 if failed else 0)
		return
	if args.has("branches"):
		await branches()
		return
	natural = args.has("natural")
	var originals := Catalogue.originals(CAREER)
	var historical := Catalogue.history()
	verify(Catalogue.originals().size() == 8 and originals.size() == 9,"unlock Tape 02")
	verify(historical.size() == 10,"historical menu")
	var count := 0
	var rows := originals.duplicate()
	rows.append_array(historical)
	for initial in ["greenland_zero","homeward_bound","layover"]:
		var row := Catalogue.listing(initial)
		row.cfg.erase("story_id")
		row.id = "world"
		rows.append(row)
	for row in rows:
		var paths := ["0000","0101","1000","1101","0011","observe"]
		if row.id.begins_with("hist_"):
			paths = ["0000","1001","0110","1111","0011","observe","0120" if row.id == "hist_ganges" else "0020"]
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
			if row.id.begins_with("hist_") and node.get("choices",[]).size() > 2:
				verify(visited.has(row.id + "/" + id + "/" + node.choices[2].id),"optional hearing " + id)
			if not node.has("choices"):
				verify(endings.has(row.id + "/" + id),"unreached ending " + id)
		if not natural:
			for pair in File.source(row.id).get("checks",[]):
				for kind in ["sealed","appeal"]:
					verify(proofs.has(row.id + "/" + pair.id + "/" + kind),"unresolved " + pair.id + "/" + kind)
	verify(voices.size() == 13,"spoken and sound readings " + str(voices.keys()))
	verify(instruments.size() == 15,"all instruments " + str(instruments.keys()))
	verify(endings.size() == 76,"all original and historical endings")
	if not natural:
		verify(proofs.size() == 40,"all public and private comparisons")
	interrupted()
	read_only()
	late_copy()
	handover()
	for id in ["layover","silent_passengers","hist_east","hist_wuhan","night_shift"]:
		receipts(id)
	for row in rows:
		objectives(row)
	editions("silent_passengers","names",["bia lima","86","third row"])
	editions("homeward_bound","notice",["child","wedding","moreau"])
	for id in ["night_shift","hist_kivu","hist_clerk","hist_fair","hist_funston"]:
		missed_deadline(id)
	for id in ["greenland_zero","homeward_bound","layover"]:
		register(id)
		carrier(id,false)
		carrier(id,true)
		for reply in [-1,0,1]:
			household(id,reply)
	print("CASE ROUTES ",count,"   ENDINGS ",endings.size(),"   COMPARISONS ",proofs.size(),"   CHECKS ",total,"   FAILURES ",failed)
	quit(1 if failed else 0)

