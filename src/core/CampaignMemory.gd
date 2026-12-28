extends RefCounted

## A private retrospective and a public press file are separate publications.
## Freeze human testimony, decisions, dates and IDs, never dynamic prose from
## a later campaign. The terminal chapter is reserved before selecting inserts.
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const LEADS := {
	"origin":"The record begins here.",
	"choice":"It could have gone another way.",
	"service":"Somebody had to keep the place running.",
	"unresolved":"No answer came before the files closed.",
	"evidence":"One record survived.",
	"extinction":"In the end, nobody answered.",
	"recovery":"There were people left to tell it.",
	"burnout":"And then the reports stopped."
}
const FINAL := {
	"victory":["extinction","Total extinction"],
	"defeat_countermeasure":["recovery","The world survived"],
	"defeat_burnout":["burnout","The outbreak burned out"]
}
const REPORTS := ["milestone","outcome","research","alert","collapse","recovery","correction","case","civic"]


static func _tick(row: Dictionary) -> int:
	return int(row.get("tick",int(row.get("day",0))*6))


static func _by_date(a: Dictionary,b: Dictionary) -> bool:
	return _tick(a)<_tick(b) if _tick(a)!=_tick(b) else int(a.get("event_id",0))<int(b.get("event_id",0))


static func label(st: SimState, rid: String, tick: int) -> String:
	if rid=="": return ""
	var city := str(Civic.place(st,rid,tick).get("city",""))
	var country := str(SimData.get_shared().region_by_id.get(rid,{}).get("name",rid.to_upper()))
	return country if city=="" or city==country else city + ", " + country


static func printable(item: Dictionary) -> bool:
	# The engine's outcome record also carries replay hints for the player.
	return not (item.get("kind")=="outcome" and item.get("title")=="GAME OVER")


static func public_points(st: SimState) -> Array:
	var rows := []
	for item in Record.reports(st):
		if not printable(item) or item.get("kind") not in REPORTS or item.get("visibility")!="public": continue
		if item.get("title","")=="" or item.get("text","")=="": continue
		if st.status=="victory" and int(item.published_tick)>=st.end_tick: continue
		rows.append(item)
	if rows.size()<=3: return rows
	var goal := int(st.tick/2)
	var middle: Dictionary = rows[1]
	var best := INF
	for i in range(1,rows.size()-1):
		var sample: Dictionary = rows[i]
		var score := absf(float(sample.published_tick)-goal)
		if sample.kind in ["correction","civic","case"]: score*=0.48
		if sample.title in [rows.front().title,rows.back().title]: score+=st.tick
		if score<best:
			best=score
			middle=sample
	return [rows.front(), middle, rows.back()]


static func papers(st: SimState, points: Array) -> Array:
	var issues := []
	var mast := {"e1919":"THE SLOP GAZETTE", "e2019":"SLOP CITY CHRONICLE","modern":"THE GLOBAL SLOP"}
	for item in points:
		var tick := int(item.published_tick)
		var subject := str(item.get("thread",item.get("source_id","")))
		if subject.contains("/") or subject.contains("_"): subject=""
		var location := label(st,item.get("region_id",""),tick)
		var credit := [subject] if subject not in ["","unattributed","wire"] else []
		if location!="": credit.append(location)
		var i := issues.size()
		issues.append({"day":int(tick/6),"tick":tick,"event_id":item.event_id,"mast":mast[st.era_id],"city":location,
			"head":str(item.title).to_upper(),"sub":"    /    ".join(credit),"body":item.text,"tape":item.get("tape",""),
			"photo":"lab" if item.kind in ["research","recovery"] else ("ill" if i==0 else "chaos"),
			"off":[Vector2(-292,24),Vector2(292,-12),Vector2(0,30)][i],"rot":[-0.07,0.06,-0.015][i]})
	return issues


## Civic choices record the operator as author of the order. Credit the
## actual speaker for the quoted request, even if the operator chose it.
static func witness(st: SimState, source: Dictionary) -> String:
	var speaker := str(source.get("thread",source.get("source_id","")))
	if source.get("moment")=="decision" and speaker=="Operator":
		var request := Record.get_event(st,int(source.get("caused_by",0)),true)
		if request.get("moment")=="request" and request.get("order_id")==source.get("order_id"):
			speaker=str(request.get("thread",request.get("source_id","")))
	if speaker in ["wire","unattributed","Operator"] or speaker.contains("/") or speaker.contains("_"):
		return ""
	return speaker


static func _chapter(st: SimState, source: Dictionary, role: String, cue := "") -> Dictionary:
	var tick := _tick(source)
	var rid := str(source.get("region_id",""))
	var speaker := witness(st,source)
	var choice := str(source.get("choice",""))
	var consequence := str(source.get("effect",""))
	# The local file keeps the mechanical reward and precise follow-up terms.
	if consequence.contains(" DNA") or consequence.contains(" [J]"): consequence=""
	var action := ""
	if choice!="":
		var actor := str(source.get("actor","Local authority")) if source.get("automatic",false) else "You"
		action = "%s    /    %s" % [actor,choice]
	return {"role":role,"tick":tick,"day":int(tick/6),"title":source.get("title",""),
		"copy":source.get("text",""),"credit":speaker,"action":action,"effect":consequence,
		"region_id":rid,"place":label(st,rid,tick),"cue":cue,"tape":source.get("tape",""),
		"event_id":int(source.get("event_id",0)), "caused_by":int(source.get("caused_by",0)),
		"source_kind":source.get("kind",""),"source_id":source.get("source_id",""),
		"date":st.get_date_string(SimData.get_shared().balance,int(tick/6))}


static func _insert(st: SimState, sequence: Array, source: Dictionary, role: String, cue := "") -> void:
	if source.is_empty() or _tick(source)>st.tick: return
	for chapter in sequence:
		if chapter.event_id>0 and chapter.event_id==source.get("event_id"): return
		if chapter.tick==_tick(source) and chapter.title==source.get("title") and chapter.copy==source.get("text"): return
	sequence.append(_chapter(st,source,role,cue))


static func _local_arc(st: SimState) -> Array:
	var weight := -1
	var result := []
	for row in Civic.ledger(st):
		if row.get("moment")!="hearing" or row.get("result")=="interrupted": continue
		var decision := Record.get_event(st,int(row.get("decision",0)),true)
		if decision.is_empty(): continue
		var score := 0 if decision.get("automatic",false) else 10
		if row.get("result") in ["witnessed","shared","unfulfilled"]: score+=3
		if row.get("result")=="settled": score+=1
		if score>=weight:
			weight=score
			result=[decision,row]
	return result


static func verdict(st: SimState) -> Array:
	if SimFlavor.unfinished_register(st): return ["","The register closed"]
	return FINAL.get(st.status,["","End of the record"])


static func _coda(st: SimState) -> String:
	var days := "one day" if st.get_day()==1 else "%d days" % st.get_day()
	var places := "one country" if st.regions_reached==1 else "%d countries" % st.regions_reached
	var name := st.press_name if st.press_name!="" else st.strain_name
	var lead := name.left(1).to_upper()+name.substr(1)
	match st.status:
		"victory":
			return "The record covers %s. There is no later entry and no one left to make one." % days
		"defeat_countermeasure":
			if SimFlavor.unfinished_register(st):
				return "The last date in the register is day %d. Reports were still coming in when the record closed." % st.get_day()
			if not st.research_deployed:
				return "The file on %s closes after %s. The world is still here." % [name,days]
			var treatment := "serum" if st.era_id=="e1919" else "Cure"
			return "%s reached %s. The last case closed on day %d, after the %s went into use." % [lead,places,st.get_day(),treatment]
		"defeat_burnout":
			return "%s reached %s. After %s there were no new cases to record." % [lead,places,days]
	return st.end_reason


static func compose(st: SimState) -> Array:
	var story: Dictionary = st.flavor.get("story",{})
	var origin := str(SimData.get_shared().region_by_id.get(st.starting_region_id,{}).get("name",st.starting_region_id))
	var lead := "The first entry in this file places the origin in %s." % origin
	for item in Record.reports(st,{"through_tick":0,"region_id":st.starting_region_id}):
		if item.get("kind")=="milestone" and item.get("text","")!="":
			lead=str(item.text)
			break
	var opening := _chapter(st,{"tick":0,"region_id":st.starting_region_id,"title":st.strain_name,
		"text":lead},"Opening","origin")
	var middle := []
	var decisions := []
	var outcome := {}
	var late := {}
	var correspondence := {}
	var returned := {}
	var family := {}
	var evidence := {}
	var absence := {}
	for item in story.get("history",[]):
		match str(item.get("kind","")):
			"decision","world":
				if item.get("choice","")!="": decisions.append(item)
			"ending": outcome=item
			"letter":
				if item.get("id","")=="letter_first": correspondence=item
				if not item.get("automatic",false) and (late.is_empty() or late.kind!="afterword"): late=item
			"afterword":
				# The final private post often arrives in the same tick as
				# the closing account. Keep both people in the edit.
				if item.get("id","")=="letter_end": family=item
				elif str(item.get("id","")).begins_with("last_"): returned=item
				else: late=item
			"echo":
				if late.is_empty() or late.kind!="afterword": late=item
			"absence": absence=item
			"evidence": evidence=item
	var first: Dictionary = {}
	for row in decisions:
		if first.is_empty() or (first.get("automatic",false) and not row.get("automatic",false)): first=row
	_insert(st,middle,first,"Decision","choice")
	var pair := _local_arc(st)
	if not pair.is_empty():
		_insert(st,middle,pair[0],"The promise","service")
		var hearing: Dictionary = pair[1].duplicate()
		var span := int(_tick(hearing)/6)-int(_tick(pair[0])/6)
		if span>0 and hearing.get("title")==pair[0].get("title"):
			hearing.title = "The next day" if span==1 else "%d days later" % span
		_insert(st,middle,hearing,"The hearing")
		if not middle.is_empty() and middle.back().role=="The hearing":
			middle.back()["earlier_tick"]=_tick(pair[0])
			middle.back()["earlier_choice"]=str(pair[0].get("choice",""))
	elif decisions.size()>1:
		_insert(st,middle,decisions.back(),"Later decision")
	if not evidence.is_empty(): _insert(st,middle,evidence,"Evidence","evidence")
	if not outcome.is_empty(): _insert(st,middle,outcome,"Case closed" if story.get("ending_id")!="cut" else "Case interrupted")
	if not absence.is_empty(): _insert(st,middle,absence,"Missing reply","unresolved")
	if not correspondence.is_empty() and (not family.is_empty() or not absence.is_empty()):
		_insert(st,middle,correspondence,"First message")
	if not returned.is_empty():
		var last: Dictionary = returned.duplicate()
		if not outcome.is_empty() and last.get("title")==outcome.get("title"):
			last.title = str(story.get("title",last.title))
		_insert(st,middle,last,"Afterword")
	elif not late.is_empty() and (late.kind=="afterword" or _tick(late)>_tick(outcome)):
		_insert(st,middle,late,"Afterword" if late.kind=="afterword" else "Letter")
	if not family.is_empty():
		var home: Dictionary = family.duplicate()
		var speaker := witness(st,home)
		if speaker!="" and home.get("title") in [absence.get("title"),correspondence.get("title")]:
			home.title=speaker
		_insert(st,middle,home,"Personal effects")
		if not middle.is_empty() and middle.back().role=="Personal effects":
			if speaker==home.title: middle.back().credit=""
			if not correspondence.is_empty():
				middle.back()["earlier_tick"]=_tick(correspondence)
				middle.back()["earlier_title"]=str(correspondence.title)
	var accompanied := middle.any(func(x):return x.tape!="")
	if not accompanied:
		# Archival inserts must come from a dated event the player actually saw.
		for entry in st.flavor.get("footage",{}).values():
			if entry.get("tape","")!="" and entry.get("title","")!="" and _tick(entry)<=st.tick:
				_insert(st,middle,entry,"Recorded insert","evidence")
				break
	if middle.size()<3:
		var news := public_points(st)
		for item in news:
			if item.kind!="outcome" and _tick(item)>0:
				_insert(st,middle,item,"Press file")
			if middle.size()>=3: break
	middle.sort_custom(_by_date)
	var credits := [opening]
	credits.append_array(middle)
	if st.status!="ongoing":
		var final := verdict(st)
		var at := st.end_tick if st.end_tick>0 else st.tick
		var record := {"title":final[1],"text":_coda(st),"tick":at,"region_id":""}
		if st.status=="victory":
			record.region_id=st.flavor.get("last_alive","")
			if record.region_id!="":
				record["effect"]="Last recorded population    /    "+str(SimData.get_shared().region_by_id.get(record.region_id,{}).get("name",record.region_id))
		elif st.total_pop>0:
			var alive := maxi(0,int(round(st.total_pop-st.global_collapsed-st.global_risen)))
			record["effect"]="One person still alive" if alive==1 else "%s people still alive" % FormatUtil.format_commas(float(alive))
		credits.append(_chapter(st,record,"Final record",str(final[0])))
	return credits


static func read(st: SimState) -> Array:
	var archived: Array = st.flavor.get("archive",{}).get("retrospective",[])
	return archived.duplicate(true) if not archived.is_empty() else compose(st)


## Playback never advances the map past the event shown beside it.
static func snapshot(st: SimState, tick: int) -> int:
	var index := -1
	for i in st.snapshots.size():
		var s: Dictionary = st.snapshots[i]
		if _tick(s)>tick: break
		index=i
	return index
