extends RefCounted

## In regular campaigns these desks only report. Their links reflect the
## same power loss as the streets. No orders, rewards or simulation draws.
const Record := preload("res://src/sim/CampaignRecord.gd")
const NETWORK := ["can","usa","mex","per","bra","arg","isl","gbr","deu","rus","egy","nga","ken","zaf","ind","chn","jpn","aus","nzl"]
const FULL := 0
const WEAK := 1
const DESK := 2
const DOWN := 3
const LOST := 4
const GAP := 12 * 6
const SOURCE := {"e1919":"Cable office","e2019":"Regional television","modern":"Local feed"}
const CENTRAL := {"e1919":"Foreign wires","e2019":"Network control","modern":"Feed monitor"}


static func connect_world(st: SimState, data: SimData) -> void:
	if st.is_tutorial or st.status!="ongoing" or st.in_scenario() or st.flavor.has("airwaves"):
		return
	# Keep the station names and the exact dates of older recorded bulletins.
	# A new bureau starts at the time of the upgrade, never in the past.
	var desks := {}
	var places := [st.starting_region_id]
	places.append_array(NETWORK)
	if st.flavor.get("desks_archived", false):
		places.append_array(st.civic.get("sites",{}).keys())
		for rid in st.record.get("places",{}):
			if Record.place(st,rid).has("station_id"):places.append(rid)
	for rid in places:
		if desks.has(rid) or not st.regions.has(rid) or not data.region_by_id.has(rid):continue
		var prior := Record.place(st,rid)
		var id := str(prior.get("station_id","press_"+str(rid)))
		var signal_state := Record.station(st,id)
		var city := str(prior.get("city",SimFlavor.place(data,rid)[0]))
		var closed: bool=prior.get("lost",false) or signal_state.get("lost",false) or int(signal_state.get("offline_until",0))<0
		var desk := {"id":id,"city":city,"level":-1,"since":st.tick,"filed":-1,"changed":false,
			"opening":false,"last_tick":-1,"last_id":0,"closed":closed,
			"hold_until":int(signal_state.get("offline_until",0))}
		desks[rid]=desk
		_update(st,rid,desk,true)
	st.flavor["airwaves"]={"desks":desks,"next":st.tick+48,"issued":0,"editions":{}}


static func _level(region: Dictionary, previous: int) -> int:
	var pop := maxf(1.,float(region.get("pop",1)))
	var loss := (float(region.get("collapsed",0))+float(region.get("risen",0)))/pop
	if loss>=.99998 or region.get("collapsed_announced",false):return LOST
	var fallen := int(region.get("govt_stage",0))>=7
	var grid := 1.-SimState.grid_outage(float(region.get("eco_idx",1)),loss,fallen)
	# A transmitter needs a little reserve to return. Brief changes around
	# a threshold should not generate alternating loss and recovery notices.
	if grid<(.18 if previous==DOWN else .125):return DOWN
	if grid<(.46 if previous>=DESK else .4):return DESK
	if grid<(.79 if previous>=WEAK else .75):return WEAK
	return FULL


static func _update(st: SimState, rid: String, desk: Dictionary, first:=false) -> void:
	if desk.level==LOST or not st.regions.has(rid):return
	var level:=LOST if desk.closed else _level(st.regions[rid],desk.level)
	# A temporary interruption already in the log takes precedence. Do not
	# announce a return or accept a local letter until the link is available.
	if level<DOWN and st.tick<int(desk.get("hold_until",0)):level=DOWN
	if level==desk.level:return
	var active:=level<DOWN
	var field:=level<DESK
	desk.level=level
	desk.since=st.tick
	if first:desk.filed=level
	desk.changed=level!=desk.filed
	# The transmitter and the public building have separate histories.
	# Never overwrite a saved access, crew or room-power entry to convey reception.
	Record.change_place(st,rid,{"city":desk.city,"station_id":desk.id,"press":true,
		"lost":level==LOST,"reception":level})
	Record.change_station(st,desk.id,{"region_id":rid,"city":desk.city,"on_air":active,
		"outside_live":field,"lost":level==LOST,"reception":level})


static func day(e: SimEngine) -> void:
	var st:=e.state
	if not st.flavor.has("airwaves") or st.status!="ongoing":return
	var net:Dictionary=st.flavor.airwaves
	for rid in net.desks:
		_update(st,rid,net.desks[rid])
	if st.tick<net.next or st.global_collapsed+st.global_risen>=st.total_pop-.5:return
	var pick:=""
	var best:=-1
	for rid in net.desks:
		var desk: Dictionary=net.desks[rid]
		if not desk.changed:continue
		# Only a few changes reach the national ticker. All of them
		# remain visible locally, even after an edition is full.
		if rid!=st.starting_region_id and (st.tick-int(desk.since)>GAP*2 or desk.last_id>0):
			desk.changed=false
			continue
		var score:=int(desk.level)*20+mini(40,(st.tick-int(desk.since))/6)
		if rid==st.starting_region_id:score+=100
		if score>best:
			best=score
			pick=rid
	if pick.is_empty():
		# The first transmission establishes the place we may lose later.
		var home:Dictionary=net.desks.get(st.starting_region_id,{})
		if home.is_empty() or home.opening or home.level!=FULL:return
		pick=st.starting_region_id
	_file(e,pick)


static func _file(e: SimEngine, rid: String) -> void:
	var st:=e.state
	var net:Dictionary=st.flavor.airwaves
	var desk:Dictionary=net.desks[rid]
	var origin:=rid==st.starting_region_id
	var level:=int(desk.level)
	var key:String="open" if not desk.changed else ("return" if level<int(desk.filed) else ["open","weak","desk","down","lost"][level])
	# The receiving desk can report a cut. A station with no power cannot.
	var connected:=level<DOWN
	var entry:=_copy(st,desk,key,origin)
	if entry.is_empty():return
	var report:={"kind":"notice","title":entry.title,"text":entry.text,"city":desk.city,"region_id":rid,
		"source_id":"reception/"+rid,"source":SOURCE[st.era_id] if connected else CENTRAL[st.era_id],
		"event_key":"reception/"+key,"notice_key":"reception/"+rid,"reception":level,
		"occurred_tick":desk.since if key!="open" else st.tick,
		"live":connected and level<DESK and st.era_id!="e1919","outside":connected and level<DESK,
		"reliability":"attributed"}
	if connected:report.station_id=desk.id
	if int(desk.last_id)>0:report.caused_by=desk.last_id
	var event:=e.post_report(report)
	if event==0 or Record.get_event(st,event).is_empty():return
	desk.filed=level
	desk.opening=true
	desk.changed=false
	desk.last_tick=st.tick
	desk.last_id=event
	net.next=st.tick+GAP
	net.issued+=1


static func _copy(st: SimState, desk: Dictionary, key: String, origin: bool) -> Dictionary:
	var group:Dictionary=_book().get(st.era_id,{})
	var pool:Array=group.get(key,[])
	if pool.is_empty():return {}
	var counts:Dictionary=st.flavor.airwaves.editions
	var used:=int(counts.get(key,0))
	if used>=pool.size() and not origin:
		desk.changed=false
		return {}
	var start:=SimFlavor.roll(st,"report/"+key)%pool.size()
	var row:Array=pool[(start+used)%pool.size()]
	counts[key]=used+1
	var text:=str(row[1])
	if origin and desk.last_id>0 and key in ["lost","down"]:
		var previous:=Record.get_event(st,desk.last_id)
		if not previous.is_empty():
			var date:=st.get_date_string(SimData.get_shared().balance,int(desk.last_tick)/6)
			text+=" The last report filed here was dated "+date+"."
	return {"title":str(row[0]).replace("{city}",desk.city.to_upper()),"text":text.replace("{city}",desk.city)}


static var _script:Dictionary={}
static func _book() -> Dictionary:
	if _script.is_empty():
		var doc:Variant=JSON.parse_string(FileAccess.get_file_as_string("res://data/events/airwaves.json"))
		if doc is Dictionary:_script=doc
	return _script


# A malformed desk would otherwise break the map, clock and simulation on load.
static func valid(net: Dictionary) -> bool:
	if not net.get("desks") is Dictionary or not net.get("editions") is Dictionary:return false
	for key in ["next","issued"]:
		if typeof(net.get(key)) not in [TYPE_INT,TYPE_FLOAT]:return false
	for count in net.editions.values():
		if typeof(count) not in [TYPE_INT,TYPE_FLOAT] or count<0:return false
	for row in net.desks.values():
		if not row is Dictionary or not row.get("id") is String or not row.get("city") is String:return false
		for key in ["level","since","filed","last_tick","last_id"]:
			if typeof(row.get(key)) not in [TYPE_INT,TYPE_FLOAT]:return false
		if row.level<0 or row.level>LOST or row.filed<0 or row.filed>LOST:return false
		if typeof(row.get("hold_until",0)) not in [TYPE_INT,TYPE_FLOAT]:return false
		for key in ["changed","opening","closed"]:
			if not row.get(key) is bool:return false
	return true


static func caption(era: String, level: int) -> String:
	var copy:Array={
		"e1919":["WIRE OPEN","WEAK LINE","DESK ONLY","NO REPLY","LINE LOST"],
		"e2019":["ON AIR","WEAK SIGNAL","STUDIO ONLY","OFF AIR","SIGNAL LOST"],
		"modern":["LIVE","WEAK SIGNAL","TEXT ONLY","OFFLINE","FEED LOST"]
	}[era]
	return copy[clampi(level,0,LOST)]
