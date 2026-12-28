extends RefCounted
## Public events only. This is a listener, not a simulation participant.
## Recompute only on a change of tick. No timers or RNG in the saved state.
const COURSES := {
	"e1919": ["postroom","nighttrain","blackout","vellum"],
	"e2019": ["uplink","standby","interrupt","deadchannel"],
	"modern": ["lastseen","overprint","backlog","unsent"],
}
const GAPS := {"title":12.0, "work":9.0, "strain":4.5, "crisis":1.75, "after":17., "ward":13., "recall":4., "record":12., "silence":0.}


static func survey(st:SimState) -> Dictionary:
	var pop:=maxf(1.,st.total_pop)
	var loss:=clampf((st.global_collapsed+st.global_risen)/pop,0.,1.)
	var share:=clampf(st.global_active/pop,0.,1.)
	var survival:=1.-loss
	var gdp:=clampf(st.global_gdp/st.global_gdp_base,0.,1.) if st.global_gdp_base>0. else 1.
	var services:Dictionary=st.civic.get("sites",{})
	var reach:=.0
	for site:Dictionary in services.values():
		if site.get("lost",false):continue
		if site.get("on_air",true):reach+=.5
		if site.get("power",true):reach+=.3
		if site.get("open",true):reach+=.2
	reach=reach/services.size() if not services.is_empty() else 1.
	var withdrawn:=0
	for record:Dictionary in st.civic.get("cases",{}).values():
		if record.get("agreement","") in ["broken","sealed","interrupted"]:withdrawn+=1
	var tension:=maxf(1.-reach,1.-gdp)
	tension=maxf(tension,clampf(share*2.+loss*.8,0.,1.))
	if st.research_discovered:tension=maxf(tension,.27)
	tension=maxf(tension,st.research_progress*.01)
	if not st.active_world_event.is_empty() or withdrawn>0:tension=maxf(.33,tension)
	var office:=clampf(minf(.4*gdp+.6*reach,survival*1.18),0.,1.)
	var story:Dictionary=st.flavor.get("story",{})
	var ward:=str(story.get("id","")).begins_with("night_shift")
	var period:="work"
	var cutoff:=int(st.record.get("silence_tick",-1))
	if (cutoff>=0 and st.tick>=cutoff) or loss>.975:
		period="silence"
		office=0.
	elif loss>.69 or (reach<=.001 and not services.is_empty()):
		period="after"
	elif ward and not story.get("ended",false) and str(story.get("ending","")).is_empty():
		period="recall" if tension>.56 or story.get("history",[]).size()>=5 else "ward"
	elif tension>=.65 or st.research_deployed:
		period="crisis"
	elif tension>=.25:
		period="strain"
	return {"mood":period,"office":office,"tension":tension,"loss":loss,"ward":ward}


static func order(era:String,period:String) -> Array:
	var group:Array=COURSES.get(era,COURSES.modern)
	match period:
		"title":return ["dialtone","names","ofrecord"]
		"ward":return ["porters","admissions",group[3],"names"]
		"recall":return ["admissions","porters",group[2],group[3]]
		"work":return [group[0],group[1],"dialtone","names"]
		"strain":return [group[1],group[0],"names",group[2]]
		"crisis":return [group[2],group[3],group[1],"admissions" if era=="modern" else "names"]
		"after":return [group[3],"names","dialtone","ofrecord"]
		"record":return ["ofrecord","names",group[3],"dialtone"]
	return []


static func pick(era:String,period:String,history:Array) -> String:
	var candidates:=order(era,period)
	# A previously unused cue first, otherwise the least recent. If we are
	# changing mood, the signature cue wins unless it just played.
	for id:String in candidates:
		if not history.has(id):return id
	var best:=""
	var i:=history.size()
	for id:String in candidates:
		var n:=history.rfind(id)
		if n<i:
			best=id
			i=n
	return best


static func waiting(phase:String,sequence:int)->float:
	var base:=float(GAPS.get(phase,6.))
	return base*(1.+.14*float((sequence*7)%5-2))
