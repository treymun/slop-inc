extends RefCounted

## Read-only index of one paused world. Rounded saved observations are used
## for history. A separate exact reading is taken at the instant of opening.
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Chart := preload("res://src/ui/TimelineChart.gd")
const TOPICS := ["milestone","collapse","research","recovery","alert","correction","civic","case"]
var state: SimState
var countries := []
var by_id := {}
var samples := []
var reports := []
var decisions := []
var moments := []
var marks := []
var occasions := []
var _history := {}
var _incident := {}


func _init(st: SimState):
	state=st
	var data:=SimData.get_shared()
	var sources: Dictionary={}
	for lab in st.research_top_contributors:
		sources[lab.get("region_id","")]=float(lab.get("share",0.))
	var i:=0
	for spec in data.regions:
		var rid:=str(spec.id)
		var rs: Dictionary=st.regions.get(rid,{})
		if not rs.is_empty():
			var row:=_country(spec,rs,i,sources.get(rid,0.))
			countries.append(row)
			by_id[rid]=row
		i+=1
	# Keep the original sparse timeline intact. Use a shallow array copy,
	# then add only the present, without replacing the stored observations.
	samples=st.snapshots.duplicate()
	if not samples.is_empty() and Chart.tick(samples.back())==st.tick: samples.pop_back()
	var total:=maxf(1.,st.total_pop)
	samples.append({"day":st.get_day(),"tick":st.tick,"active_pct":st.global_active/total,
		"collapsed_pct":st.global_collapsed/total,"risen_pct":st.global_risen/total,
		"recovered_pct":st.global_recovered/total,"research_pct":st.research_progress*.01,
		"regions_reached":st.regions_reached,
		"gdp_pct":st.global_gdp/st.global_gdp_base if st.global_gdp_base>0. else 1.})
	reports=Record.reports(st,{"through_tick":st.tick}).filter(func(r):
		# A legacy world may be opened before the authoritative record exists.
		if r.get("visibility","public")!="public" or Chart.news_tick(r)>st.tick: return false
		if r.get("legacy",st.record.is_empty()) and r.get("kind","") in ["letter","absence","hearing","evidence","afterword","decision","ending"]: return false
		return Memory.printable(r))
	for report in reports:
		if report.get("kind") in TOPICS: marks.append(report)
	decisions=Civic.ledger(st,st.tick)
	for e in st.flavor.get("story",{}).get("history",[]):
		if Chart.tick(e)<=st.tick: decisions.append(e.duplicate(true))
	decisions.sort_custom(Memory._by_date)
	for source in decisions:
		if source.get("moment","") in ["decision","delivery","hearing","interrupted"] or source.get("kind","") in ["ending","decision","letter","absence","hearing","evidence","afterword"]:
			moments.append(source)
		var eid:=int(source.get("event_id",0))
		if eid>0: _incident[eid]=source
	# Network changes are timed independently of the thinned world map.
	var shifts: Dictionary={0:true}
	shifts[st.tick]=true
	for category in ["stations","places"]:
		for rows in st.record.get(category,{}).values():
			for change in rows:
				var t:=int(change.tick)
				if t<=st.tick: shifts[t]=true
				var restore:=int(change.values.get("offline_until",-1))
				if restore>0 and restore<=st.tick: shifts[restore]=true
	for t in shifts: occasions.append(int(t))
	occasions.sort()


func _country(spec: Dictionary, rs: Dictionary, i: int, lab: float) -> Dictionary:
	var rid:=str(spec.id)
	var site:=Civic.place(state,rid)
	var pop:=maxf(1.,float(rs.get("pop",1.)))
	var gates: Array=[]
	var shut: Array=[]
	for mode in ["air","sea","land"]:
		var have: bool=not spec.get("land_links",[]).is_empty() if mode=="land" else bool(spec.get("has_"+mode+"_hub",false))
		if mode=="air" and state.era_id=="e1919": have=false
		if have:
			gates.append(mode)
			if not rs.get(mode+"_open",true): shut.append(mode)
	var eco:=float(rs.get("eco_idx",1.))
	var name:=str(spec.name)
	var city:=str(site.get("city",""))
	var fatalities:=float(rs.get("collapsed",0.))+float(rs.get("risen",0.))
	return {"id":rid,"name":name,"i":i,"active":float(rs.active),"dead":fatalities,"risen":float(rs.get("risen",0.)),
		"loss":fatalities/pop,"well":float(rs.recovered),"response":float(rs.response_level),
		"pop":pop,"stage":clampi(int(rs.get("govt_stage",0)),0,7),"gates":gates,"shut":shut,"closed":shut.size(),
		"share":lab,"site":site,"city":city,"gdp":float(spec.get("gdp_usd",0.))*eco,"output":eco,
		"query":("%s %s %s %s %s" % [name,rid,city,site.get("service",""),site.get("holder","")]).to_lower()}


func sorted_rows(key: String, descending: bool, query := "") -> Array:
	var term:=query.strip_edges().to_lower()
	var out := countries.filter(func(x):return term.is_empty() or x.query.contains(term))
	out.sort_custom(func(a,b):
		var l: Variant=a.get(key,0)
		var r: Variant=b.get(key,0)
		if l==r: return a.name<b.name
		return l>r if descending else l<r)
	return out


func location(rid: String) -> String:
	var row: Dictionary=by_id.get(rid,{})
	var city:=str(row.get("city",""))
	return city if city!="" else str(row.get("name",""))


func headline(at: int, pool: Array) -> Dictionary:
	for i in range(pool.size()-1,-1,-1):
		var item: Dictionary = pool[i]
		var t:=Chart.news_tick(item) if item.get("visibility","public")=="public" else Chart.tick(item)
		if t<=at: return item
	return {}


func roll(at: int) -> Dictionary:
	at=clampi(at,0,state.tick)
	var sample: int=occasions.bsearch(at,true)
	if sample>=occasions.size() or occasions[sample]>at: sample-=1
	if _history.has(sample): return _history[sample]
	var routes:=Civic.routes(state,at)
	var stations:=Civic.stations(state,at)
	var open:=routes.filter(func(x):return x.get("open",false)).size()
	var online:=stations.filter(func(x):return x.get("on_air",false)).size()
	var services := []
	for rid in state.civic.get("sites",{}):
		var site:=Civic.place(state,rid,at)
		if not site.is_empty(): services.append(site)
	_history[sample]={"open":open,"online":online,"routes":routes,"stations":stations,"services":services}
	return _history[sample]


func include_time(at: int) -> int:
	at=clampi(at,0,state.tick)
	var i:=occasions.bsearch(at)
	if i>=occasions.size() or occasions[i]!=at:
		occasions.insert(i,at)
		_history.clear()
	return i


## The last relevant change is often older than the latest entry for this
## town. A route opening should never be attributed to an unrelated letter.
func change_for(mode: int, item: Dictionary) -> Dictionary:
	var group := "stations" if mode==1 else "places"
	var key: String=item.id if mode==1 else item.rid
	var props: Array=[["open","charter","reason"],["on_air","offline_until","owner","silence_reason"],["access","open","power","holder","institution"]][mode]
	var last:Dictionary={}
	var tick:=-1
	var event:=0
	for patch in state.record.get(group,{}).get(key,[]):
		if patch.tick>item.tick: break
		var payload:Dictionary=patch.values
		if mode==0: payload=payload.get("line_"+str(item.id),{})
		var touched:=false
		for property in props:
			if payload.has(property) and last.get(property)!=payload[property]:
				last[property]=payload[property]
				touched=true
		if touched:
			tick=int(patch.tick)
			event=int(patch.event_id)
	if mode==1 and last.get("offline_until",-1)>tick and last.offline_until<=item.tick:
		tick=last.offline_until
		event=0
	if tick<0:return {}
	var link:=Record.get_event(state,event,true) if event>0 else {}
	if not link.is_empty() and (Chart.news_tick(link)>item.tick or link.get("visibility")==Record.QUEUED): link={}
	return {"tick":tick,"source":link}


func cause(entry: Dictionary) -> Dictionary:
	return _incident.get(int(entry.get("decision",entry.get("caused_by",0))),{})


func follow_up(entry: Dictionary) -> Dictionary:
	var target:=int(entry.get("event_id",0))
	if target<=0:return {}
	var earliest: Dictionary={}
	for row in decisions:
		if row.get("decision",0)==target and row.get("moment")=="hearing": return row
		if int(row.get("caused_by",0))==target and earliest.is_empty(): earliest=row
	return earliest


func latest(rid: String, at: int) -> Dictionary:
	for i in range(moments.size()-1,-1,-1):
		var item: Dictionary=moments[i]
		if Chart.tick(item)>at: continue
		if rid in [item.get("region_id",""),item.get("destination","")]:return item
	return {}


func date(t: int, with_clock := false) -> String:
	var value:=state.get_date_string(SimData.get_shared().balance,int(t/6))
	return value+"    %02d:00" % (posmod(t,6)*4) if with_clock else value

