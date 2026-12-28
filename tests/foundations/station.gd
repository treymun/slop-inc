extends "res://tests/foundations/wire.gd"

const Clock := preload("res://src/sim/StationClock.gd")
const Edition := preload("res://src/sim/SignalEdition.gd")
const Interview := preload("res://src/sim/SignalInterview.gd")
var Rundown
var Presenter
var heard := {}
var sound := {}
const PRINT_ONLY := [
	"modern_correction", "modern_reading", "modern_close", "modern_recording", "modern_interview",
	"modern_notice_drawer", "modern_notice_fare", "e2019_notice_wool", "e1919_notice_seal"
]


func audio(item: Dictionary, key: String) -> void:
	var local := item.duplicate(true)
	var first: int = local.cues.find_custom(func(c): return c.voice_cue == key)
	verify(first >= 0, "clip has first caption " + key)
	if first < 0: return
	var cue := Clock.cue(key)
	var n := int(local.cues[first].parts)
	var desk = Presenter.new()
	var total := float(desk.time_item(era, local))
	var spoken := 0.0
	for i in n:
		var card: Dictionary = local.cues[first+i]
		var lookup := str(Presenter.cue_at(era, local, first+i))
		verify(lookup == (key if i == 0 else ""), "one start " + key)
		verify(card.duration > 0.95 and card.duration <= 10.5, "legible duration " + key)
		if i and cue.has("beats"):
			verify(absf(float(cue.beats[i-1].at)-spoken)<.01 and card.text.begins_with(cue.beats[i-1].phrase),"breath mark " + key)
		spoken += float(card.duration)
		verify(desk.show_line(card, false), "muted or unrecorded text survives CC off")
	verify(is_equal_approx(total, float(desk.time_item(era, local))), "replay time stable")
	var clip = desk._take(key)
	if key.trim_prefix("desk_") in PRINT_ONLY:
		verify(clip == null,"unvoiced script only")
	else:
		verify(clip is AudioStream and clip.get_length() > 1 and clip.get_length() < spoken, "recorded duration " + key)
		sound[key] = true
	desk.free()
	verify(Presenter.cue_at("unmapped",local,first) == "", "foreign recording refused")
	local.cues[first+n-1].text += "?"
	verify(Presenter.cue_at(era,local,first) == "", "changed last caption refused")
	local.cues[first+n-1].text = item.cues[first+n-1].text
	local.cues[first].speaker = "someone else"
	verify(Presenter.cue_at(era,local,first) == "", "changed speaker refused")
	local.cues[first].speaker = item.cues[first].speaker
	local.cues[first].voice_cue = "../title"
	verify(Presenter.cue_at(era,local,first) == "", "unknown asset refused")


func matches_voice(item: Dictionary, cue: String) -> bool:
	var words := PackedStringArray()
	var starts := 0
	for fragment in item.cues:
		if fragment.voice_group != cue: continue
		verify(fragment.part == words.size(), "continuous caption order")
		if fragment.voice_cue != "":
			starts += 1
			verify(fragment.voice_text == Clock.cue(cue).text, "full spoken line")
		words.append(fragment.text)
	if words.is_empty(): return false
	if not heard.has(cue): audio(item,cue)
	heard[cue] = true
	return starts == 1 and " ".join(words) == Clock.cue(cue).text


func schedule():
	var e := start("fra", true)
	var s := e.state
	var running := {}
	var rng := e.rng.get_state()
	for tick in 12:
		s.tick = tick
		var guide := Clock.guide(s)
		var programme: Dictionary = Rundown.programme(s)
		var opening: Dictionary = programme.segments[0]
		verify(guide == programme.guide, "guide agrees with edition")
		verify(guide.live and guide.mode=="live" and not guide.closed, "studio live")
		verify(guide.stations.size()>=6 and guide.on_air==guide.stations.size(), "stations initially available")
		verify(guide.day_slots.size()==6 and guide.day_slots[tick%6]==guide.now,"six slots")
		verify(guide.now.time == "%02d:00" % ((tick%6)*4), "current time")
		verify(guide.next.time == "%02d:00" % (((tick+1)%6)*4) and guide.next.tick == tick+1, "handover")
		verify(guide.next.day == (tick+1)/6 and guide.next.stamp == Clock.stamp(s,tick+1), "midnight")
		verify(opening.voice_cue == guide.now.voice_cue and matches_voice(opening, guide.now.voice_cue), "scheduled opening")
		verify(matches_voice(opening, Clock.cue_id(era,"close")), "regular close")
		running[guide.now.title] = true
	verify(running.size()==6 and e.rng.get_state()==rng, "complete day, no draws")
	var first: Dictionary = s.record.events[0]
	var pin: Dictionary = Rundown.make_segment(s,first,0)
	verify(Presenter.clip_for(era,pin)==Clock.cue_id(era,"intro") and matches_voice(pin,Clock.cue_id(era,"intro")), "existing intro")
	var rewind: Dictionary = Rundown.make_segment(s,first,1,true)
	verify(Presenter.clip_for(era,rewind)==Clock.cue_id(era,"rewind") and matches_voice(rewind,Clock.cue_id(era,"rewind")), "existing rewind")
	verify(Clock.guide(s,1000).tick == s.tick, "future clamped")
	var historical := Clock.guide(s,2)
	verify(historical.mode=="archive" and not historical.live and historical.tick==2, "earlier guide")


func privacy():
	var e := start("deu",true)
	var s := e.state
	s.tick=7
	var private_id := Record.append(s,{"kind":"evidence","visibility":"private","source":"SEALED","title":"SEALED","text":"SEALED","tape":"ab_risen"})
	var held := Record.append(s,{"kind":"evidence","source":"LATER","text":"LATER","published_tick":20,"occurred_tick":5})
	var public := e.post_report({"kind":"letter","region_id":"deu","title":"Office letter","text":"I left the lamp lit at the desk.","source":"Reader"})
	var false_clip := {"event_id":public,"kind":"interview","title":"FORGED","text":"FORGED","tape":"ab_risen"}
	s.flavor["footage"]={"ab_risen":false_clip}
	var pinned: Array = Rundown.build(s,[false_clip],false_clip)
	verify(pinned[0].event_id == public and pinned[0].body=="I left the lamp lit at the desk." and pinned[0].tape=="","request resolved to authentic report")
	verify(Rundown.make_segment(s,{"event_id":private_id},0).role=="standby","private lookup blocked")
	s.tick=8
	var plain := e.post_report({"kind":"case","region_id":"deu","title":"An address","text":"The post office is on the east side.","source":"First desk","caused_by":private_id})
	var amendment := e.post_report({"kind":"correction","region_id":"deu","title":"West side","text":"The west side, not the east.","source":"Map desk","corrects":plain})
	var more := e.post_report({"kind":"correction","title":"Printer’s note","text":"A line has been taken out.","corrects":private_id})
	var first := Record.get_event(s,amendment)
	var marked: Dictionary = Rundown.make_segment(s,first,0)
	verify(marked.relation=="corrects" and marked.related_id==plain and marked.related.source=="First desk", "correction resolves only published report")
	verify(matches_voice(marked,Clock.cue_id(era,"correction")),"correction introduction")
	var redacted: Dictionary = Rundown.make_segment(s,{"event_id":more},0)
	verify(redacted.related_id==0 and redacted.related.is_empty(), "private correction target never copied")
	s.tick=9
	e.post_report({"kind":"dispatch","text":"The pavement is west of the entrance.","source":"Another desk","disputes":plain})
	var thread: Dictionary = Rundown.programme(s)
	verify(thread.segments.any(func(x):return x.relation=="disputes" and x.related_id==plain), "explicit contradictory source")
	var copy := JSON.stringify(thread)
	for word in ["LATER","SEALED","FORGED","ab_risen"]: verify(not word in copy, "no spill "+word)
	s.tick=20
	Record.release_due(s)
	var filing: Dictionary = Rundown.make_segment(s,{"event_id":held},0)
	verify(filing.event_id==held and filing.occurred_tick==5 and filing.published_tick==20 and filing.day==3,"delayed publication date")
	verify(matches_voice(filing,Clock.cue_id(era,"alert")), "urgent lead")
	var retrospective: Dictionary = Rundown.programme(s,{},19)
	verify(not "LATER" in JSON.stringify(retrospective) and not retrospective.guide.live,"archive cannot look ahead")
	var denied := Record.append(s,{"kind":"interview","text":"UNAPPROVED","consent":false})
	verify(Rundown.make_segment(s,{"event_id":denied},0).role=="standby","no interview without consent")


func cut_in():
	var e := start("fra")
	var s := e.state
	s.tick=20
	var id := e.post_report({"text":"A clerk has left a note for the next shift. It was written on the wrapper of the evening paper.","title":"Night shift","region_id":"fra","kind":"world","tape":"ev_research"})
	s.tick=21
	var flash := e.post_report({"text":"The street has reopened. The signed order is on the public file.","title":"Signed order","region_id":"fra","kind":"evidence"})
	var result: Dictionary = Rundown.programme(s)
	verify(result.segments[0].event_id==id and result.segments[0].get("cut"),"ordinary story held")
	var now:Dictionary=result.segments[1]
	var back:Dictionary=result.segments[2]
	verify(now.event_id==flash and now.interrupt and now.urgent and matches_voice(now,Clock.cue_id(era,"flash")),"verified evidence cuts in")
	verify(back.event_id==id and back.returning and matches_voice(back,Clock.cue_id(era,"return")), "story returns")
	verify(Presenter.clip_for(era,back)==Clock.cue_id(era,"return"),"original return voice")
	var joined: Array = []
	for segment in [result.segments[0],back]:
		for card in segment.cues:
			if card.role=="caption": joined.append(card.text)
	verify(" ".join(joined)==back.body,"whole story intact")
	s.tick+=6
	var past: Dictionary = Rundown.programme(s,{},21)
	verify(not past.segments.any(func(x):return x.live or x.interrupt or not x.archive), "no fresh flash in earlier edition")
	var rows: Array = Rundown.programme(s).segments
	verify(not rows.any(func(x):return x.interrupt), "no recycled alert")
	var clip: Dictionary = Rundown.make_segment(s,{"event_id":id},1)
	verify(clip.recorded and not clip.live and matches_voice(clip,Clock.cue_id(era,"recording")), "recorded image label")


func loss():
	var e := start("deu",true)
	var s := e.state
	s.tick=4
	var station := "berlin_hall"
	var report := e.post_report({"station_id":station,"region_id":"deu","title":"From the square","text":"The desk is open.","kind":"case","live":true,"outside":true})
	verify(Rundown.make_segment(s,{"event_id":report},0).live, "verified field report")
	s.tick=10
	var cause := Record.append(s,{"text":"SEALED","visibility":"private"})
	Network.site(s,"deu",{"power":false,"open":false,"on_air":true,"crew":"exchange"},cause)
	var relay := Clock.station(s,station)
	verify(relay.status=="weak" and relay.on_air and relay.quality<0.8,"separate transmitter survives power loss")
	s.tick=11
	Record.change_station(s,station,{"outside_live":false},cause)
	verify(Clock.station(s,station).status=="desk","outside unit unavailable")
	var fail := e.post_report({"station_id":station,"title":"WITHHELD","text":"WITHHELD","live":true,"outside":true})
	verify(Rundown.make_segment(s,{"event_id":fail},0).role=="standby","no outside claim without unit")
	s.tick=15
	Network.site(s,"deu",{"power":true,"open":true,"on_air":true,"crew":"present"},cause)
	Record.change_station(s,station,{"outside_live":true},cause)
	Civic.silence(s,"deu","SEALED",cause,21)
	verify(Clock.station(s,station).status=="offline" and not Clock.station(s,station).permanent,"temporary outage")
	s.tick=21
	verify(Clock.station(s,station).status=="clear","restored at expiry")
	s.tick=22
	Civic.silence(s,"deu","SEALED",cause)
	s.tick=23
	Network.site(s,"deu",{"on_air":true},cause)
	var lost := Clock.station(s,station)
	verify(lost.permanent and not lost.on_air and lost.status=="lost","permanent outage resists later change")
	var archived: Dictionary = Rundown.make_segment(s,{"event_id":report},0)
	verify(archived.signal.on_air and not archived.signal_now.on_air and not archived.live and archived.archive,"live then, archived now")
	var viewed: Dictionary = Rundown.programme(s)
	verify(not "SEALED" in JSON.stringify(viewed) and not "WITHHELD" in JSON.stringify(viewed),"no silence reason on air")
	verify(Clock.station(s,station,4).status=="clear","historical bureau")


func file_interview(e: SimEngine, route: String, open: bool, repeat: bool):
	var s:=e.state
	s.tick+=127
	Network.line(s,route,{"charter":"public" if open else "private"},0)
	var item:= Wire.compose(s,e.data.news_templates.service_notes,12)
	verify(item.get("notice_key")=="route/"+route, "desk selected "+route)
	if item.is_empty():return
	var id:= e.post_report(item)
	Wire.remember(s,item)
	var row:= Record.get_event(s,id)
	var out: Dictionary = Rundown.make_segment(s,row,0)
	if repeat:
		verify(not row.has("on_record") and out.interview.is_empty(),"no second identical answer")
		return
	var key:=Clock.cue_id(era,route+("_open" if open else "_held"))
	verify(item.on_record.consent and item.on_record.open==open and item.on_record.cue==key,"on-record permissions")
	verify(out.event_id==id and out.recorded and not out.live and out.role=="interview","interview is a recording")
	verify(out.interview.text==Clock.cue(key).text and matches_voice(out,key),"approved reply and timed text")
	verify(matches_voice(out,Clock.cue_id(era,"interview")),"host voice")
	verify(out.interview.city==item.city and out.body==item.text and out.source==item.source,"original circular preserved")
	if open:
		verify(out.relation=="service" and out.related_id==id-1 and out.related.body!=out.body, "reopening linked to public closure")
		verify(Rundown.make_segment(s,{"event_id":id-1},0).interview.text!=out.interview.text,"earlier answer unchanged")
	var edit:=row.duplicate(true)
	edit.on_record.text+=" An erratum."
	verify(Interview.excerpt(era,edit).voice_cue=="","revised wording can't borrow a performance")
	edit.on_record.consent=false
	verify(Interview.excerpt(era,edit).is_empty(),"consent gate")


func interviews():
	for route in ["rail","packet"]:
		var e:=start("deu",true)
		var s:=e.state
		var rng:=e.rng.get_state()
		var before:int=s.record.events.size()
		file_interview(e,route,false,false)
		file_interview(e,route,true,false)
		file_interview(e,route,false,true)
		verify(s.record.events.size()==before+3 and e.rng.get_state()==rng,"single dispatch, no extra draw")
		var snapshot:=s.to_dict().duplicate(true)
		var archive: Dictionary = Rundown.programme(s)
		verify(s.to_dict()==snapshot and archive==Rundown.programme(s),"read only, repeatable")
		var path:="user://radio-"+era+".json"
		verify(SaveManager.save_campaign(path,s).ok,"save interviews")
		var replay:=SaveManager.load_campaign(path)
		verify(replay.ok and archive==Rundown.programme(replay.sim_state),"saved interview replays")
	var folder:=start("deu").state
	var fake:={"notice_key":"route/rail","station_id":"berlin_hall","region_id":"deu"}
	verify(Interview.take(folder,fake).is_empty(),"no civil network, no interview")


func notices():
	var e:=start("deu")
	var s:=e.state
	for id in Clock._catalogue():
		var script:=Clock.cue(id)
		if script.era!=era or script.role!="notice":continue
		s.tick+=6
		var row:={"kind":"case","source":script.name,"title":script.title,"text":script.text,"event_key":script.event_key}
		var news:=e.post_report(row)
		var page: Dictionary = Rundown.make_segment(s,{"event_id":news},0)
		verify(matches_voice(page,Clock.cue_id(era,"reading")),"reading preface")
		verify(page.notice_cue==id and page.recorded and matches_voice(page,id),"word-for-word public reading "+id)
		row.text="A different notice."
		var other:=e.post_report(row)
		verify(Rundown.make_segment(s,{"event_id":other},0).notice_cue=="","no voice on changed proof")
		row["visibility"]="private"
		row.text=script.text
		var secret:=e.post_report(row)
		verify(Rundown.make_segment(s,{"event_id":secret},0).event_id==0,"an exact match still needs publication")


func sealed():
	for status in ["victory","defeat_countermeasure","defeat_burnout"]:
		var e:=start("deu",true)
		var s:=e.state
		s.civic["observer"]=true
		s.tick=46
		var last:=e.post_report({"station_id":"berlin_hall","region_id":"deu","title":"Report from Berlin","text":"Earlier words.","live":true})
		Record.append(s,{"text":"UNFILED","published_tick":81})
		s.tick=47
		s.end_tick=s.tick
		s.status=status
		Record.close(s)
		var view: Dictionary = Rundown.programme(s)
		var guide:Dictionary=view.guide
		var end:Dictionary=view.segments.back()
		verify(guide.closed and not guide.live and guide.next.is_empty() and guide.on_air==0,"permanent close")
		verify(guide.silent==(status=="victory"),"correct final register")
		verify(end.role=="signoff" and end.event_id==0 and end.host=="" and end.voice_cue=="","no invented last speech")
		verify(not view.segments.any(func(x):return x.live or x.interrupt or not x.archive or not x.chat.is_empty()),"archive-only playback")
		verify(not "UNFILED" in JSON.stringify(view) and view.segments[-2].event_id==last,"pending broadcast withheld")
		var then: Dictionary = Rundown.programme(s,{},46)
		verify(then.guide.mode=="archive" and not then.guide.closed and then.guide.on_air>0,"earlier conditions survive")
		verify(then.segments.back().event_id==last and not then.segments.back().live,"observer rewind")
		s.tick=200
		verify(Clock.guide(s).tick==47 and Clock.guide(s).closed,"no later transmission")


func legacy():
	var e:=start("fra")
	var s:=e.state
	s.record={}
	s.tick=19
	var row:Dictionary={"tick":9,"kind":"letter","region_id":"fra","title":"A card","text":"Same words.","id":"first"}
	var repeated:=row.duplicate()
	repeated.id="second"
	s.event_log.assign([row,repeated,{"tick":20,"title":"FUTURE","text":"FUTURE"}])
	s.flavor={"archive":{"reports":[row]},"story":{"history":[{"tick":4,"text":"PRIVATE","visibility":"private","kind":"letter"}]}}
	var sealed_clip:=row.duplicate(true)
	sealed_clip.merge({"visibility":"private","tape":"ab_risen","thread":"SEALED"})
	s.flavor.footage={"ab_risen":sealed_clip}
	var before:=s.to_dict().duplicate(true)
	var old: Dictionary = Rundown.programme(s,repeated)
	verify(old.segments.size()==2 and old.segments[0].id.ends_with("second"),"same-tick legacy chapters")
	verify(not "SEALED" in JSON.stringify(old) and not "ab_risen" in JSON.stringify(old),"private attachment blocked")
	verify(old.guide.stations.is_empty() and old.guide.quality==1.0,"no fictional legacy outages")
	verify(before==s.to_dict(),"no migration by playback")
	s.status="victory"
	s.event_log.clear()
	s.flavor={}
	var blank: Dictionary = Rundown.programme(s)
	verify(blank.segments.size()==1 and blank.segments[0].role=="signoff" and blank.guide.silent,"empty archived ending")


func run():
	gs=root.get_node("GameState")
	Rundown=load("res://src/ui/LiveRundown.gd")
	Presenter=load("res://src/audio/NewsPresenter.gd")
	for period in ["modern","e1919","e2019"]:
		era=period
		schedule()
		privacy()
		cut_in()
		loss()
		interviews()
		notices()
		sealed()
		legacy()
	for id in Clock._catalogue():
		verify(heard.has(id),"coverage "+id)
	verify(sound.size()==60, "60 performances")
	print("Station checks ",checks," failures ",failures," / ",heard.size()," spoken cue paths")
	quit(1 if failures else 0)

