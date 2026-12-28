extends "res://tests/foundations/replay.gd"

const Record := preload("res://src/sim/CampaignRecord.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const Network := preload("res://src/sim/CivicNetwork.gd")
const Atlas := preload("res://src/map/city/CityAtlas.gd")
const Wire := preload("res://src/sim/CivicWire.gd")
var places:=0
var intros:=0
var printed:=0


func start(rid: String, active := false) -> SimEngine:
	var e:=SimEngine.new()
	e.start_new_campaign({"seed":14339,"era":era,"story_id":"world","cases":false,
		"starting_region_id":rid,"civic":active})
	return e


func edition(text: String, period: String):
	verify(not text.is_empty() and not ("{" in text or "}" in text or "  " in text),"unfilled "+text)
	if period=="e1919":
		var lower:=text.to_lower()
		for word in ["#", "%", "...", "karaoke", "email", "wifi", "livestream", "smartphone", "website", "airport", "airliner", "dashboard", "uploaded", "group chat", "online"]:
			verify(not word in lower,"period "+word+" in "+text)


func case_leads():
	var rows:=Cases._source()
	for id in rows:
		var spec:Dictionary=rows[id]
		var e:=SimEngine.new()
		e.start_new_campaign(spec.cfg)
		var s:=e.state
		var item:Dictionary=s.record.events[0]
		verify(item.tag=="pz" and item.get("city")==spec.locality and item.text==s.flavor.pz,"case location "+id)
		verify(item.text.contains(spec.locality) and item.visibility=="public" and not item.text.contains(spec.witness),"first filing "+id)
		verify(item.text!=SimFlavor.Stories.book().get("campaigns",{}).get(id,{}).get("opening",""),"private opening "+id)
		if id.begins_with("night_shift"):
			for token in ["Mara","Weiss","Kern","birth","1997","417","kitchen","recording","tape"]:
				verify(not item.text.contains(token),"identity "+token)
		edition(item.text,s.era_id)
	var moved:Dictionary=Cases.listing("homeward_bound").cfg.duplicate(true)
	moved.starting_region_id="aut"
	var custom:=SimEngine.new()
	custom.start_new_campaign(moved)
	verify(not custom.state.flavor.pz.contains("Brest") and custom.state.flavor.origin_city=="Vienna","mismatched legacy start")


func local_print():
	var d:=SimData.get_shared()
	d.apply_era(era)
	var files:Dictionary=d.flavor.patient_zero["local_e1919" if era=="e1919" else "local_now"]
	verify(files.size()==d.regions.size(),"every locality")
	var framed:Dictionary={}
	for region in d.regions:
		var id:=str(region.id)
		var e:=start(id)
		var s:=e.state
		var row:=Atlas.locality(d,id)
		var key:String="water" if row.layout in ["lake","canal","river"] else row.layout
		verify(files[id][0]==key,"street in "+row.city)
		verify(row.city==s.flavor.origin_city and s.record.events[0].city==row.city,"opening dateline "+id)
		s.flavor.last_alive=id
		edition(SimFlavor.last_human(s,d).line,era)
		edition(SimFlavor.official(e).full,era)
		edition(SimFlavor.scientist(e,id,0).full,era)
		var first:=e.rng.get_state()
		var unique:Dictionary={}
		for number in 80:
			s.initial_seed=number
			var line:=SimFlavor.patient_zero_line(e)
			verify(SimFlavor.patient_zero_line(e)==line and row.city in line and not "{" in line,"paper "+id)
			if not unique.has(line):
				edition(line,era)
				if row.layout!="quay":
					for word in ["harbour","quay","dock","troopship","sea wall","cruise","beach","surf school"]:
						verify(not word in line.to_lower(),"inland "+line)
				unique[line]=true
			var closer:=SimFlavor.border_line(e,id,"borders")
			if closer!="":
				verify("borders" in closer and not "{" in closer,"closure "+id)
				if not framed.has(id): edition(closer,era)
				framed[id]=true
		verify(unique.size()>=9 and unique.has(files[id][1].replace("{city}",row.city)),"variety "+id)
		verify(first==e.rng.get_state(),"unchanged draw")
		places+=1
		intros+=unique.size()
	verify(framed.size()>=45,"local closures")


func circulars():
	var e:=start("deu",true)
	var s:=e.state
	var text:Dictionary=e.data.news_templates.service_notes
	var rng:=e.rng.get_state()
	s.tick=31
	var id:=Record.append(s,{"visibility":"private","title":"Sealed name","text":"KEEP SEALED","kind":"decision"})
	Network.site(s,"deu",{"access":"licensed","holder":"Private witness"},id)
	var first:=Wire.compose(s,text,91)
	verify(first.get("notice_kind")=="limited" and not first.text.contains("Private witness") and not first.text.contains("KEEP SEALED"),"public summary")
	verify(first.city=="Berlin" and first.notice_tick==31 and first.station_id=="berlin_hall","traceable dateline")
	edition(first.text,era)
	Wire.remember(s,first)
	s.tick+=110
	verify(Wire.compose(s,text,90).is_empty(),"no repeated circular")
	Network.site(s,"deu",{"access":"public"},0)
	var back:=Wire.compose(s,text,95)
	verify(back.notice_kind=="restored","public service restored")
	Wire.remember(s,back)
	s.tick+=110
	Network.line(s,"rail",{"charter":"private"},0)
	var q:=Wire.compose(s,text,311)
	verify(q.notice_kind=="reserved" and q.text.contains("Prague") and q.text.contains("Berlin"),"route to receiving office")
	verify(Civic.silence(s,"deu","case",id,s.tick+20),"temporary silence")
	verify(Wire.compose(s,text,90).is_empty(),"no dispatch from silent office")
	s.tick+=21
	var optional:Array=e.data.news_templates["ambient"+str(e.data.era.get("news_pool",""))]
	while s.tick<300:
		SimFlavor.ambient(e,optional,str(optional[0]),"")
		if s.event_log.back().get("event_key")=="service_notice":break
		s.tick+=1
	verify(s.event_log.back().get("notice_kind")=="reserved","live filing after silence")
	verify(s.event_log.back()==Record.get_event(s,s.event_log.back().event_id),"reported in the record")
	s.tick+=120
	Network.line(s,"rail",{"charter":"public"},0)
	verify(Wire.compose(s,text,7).notice_kind=="line_back","route reopened")
	s.tick+=500
	verify(Wire.compose(s,text,7).is_empty(),"stale circular")
	Network.site(s,"deu",{"open":false},id)
	var closed:=Wire.compose(s,text,512)
	verify(closed.get("notice_kind")=="closed","closed to callers")
	edition(closed.text,era)
	Wire.remember(s,closed)
	s.tick+=110
	Network.line(s,"rail",{"charter":"withdrawn"},id)
	var strike:=Wire.compose(s,text,6)
	verify(strike.get("notice_kind")=="strike","staff withdrew")
	edition(strike.text,era)
	Wire.remember(s,strike)
	s.tick+=110
	Network.line(s,"rail",{"charter":"closed"},id)
	var halted:=Wire.compose(s,text,512)
	verify(halted.get("notice_kind")=="suspended","service suspended")
	edition(halted.text,era)
	Network.site(s,"deu",{"lost":true},id)
	verify(Wire.compose(s,text,9).is_empty(),"lost office cannot file a service notice")
	verify(e.rng.get_state()==rng,"no simulation draws")


func rotation():
	var e:=start("fra")
	var s:=e.state
	var suffix:String=e.data.era.get("news_pool","")
	var pool:Dictionary=e.data.news_templates
	var rng:=e.rng.get_state()
	for base in ["ambient","humorous"]:
		for phase in ["","_crisis","_grim","_end","_cure"]:
			var name:String=base+phase+suffix
			var lines:Array=pool[name]
			var read:Dictionary={}
			for i in lines.size():
				SimFlavor.ambient(e,lines,lines[0],phase,base=="humorous")
				var item:Dictionary=s.event_log.back()
				edition(item.text,era)
				verify(not read.has(item.text),"repeat "+name)
				read[item.text]=true
				s.tick+=60
				printed+=1
			verify(lines.size()==read.size(),"complete cycle "+name)
	verify(e.rng.get_state()==rng,"wire preserves RNG")
	var path:="user://wire-"+era+".json"
	var lines:Array=pool["ambient"+suffix]
	SimFlavor.ambient(e,lines,lines[0],"")
	verify(SaveManager.save_campaign(path,s).ok,"write issued cards")
	var result:=SaveManager.load_campaign(path)
	verify(result.ok,"load issued cards")
	if result.ok:
		var other:=SimEngine.new()
		other.load_state(result.sim_state)
		for i in 35:
			SimFlavor.ambient(e,lines,lines[i%lines.size()],"")
			SimFlavor.ambient(other,lines,lines[i%lines.size()],"")
			verify(e.state.event_log.back().text==other.state.event_log.back().text,"saved rotation")
		s.flavor.erase("editions")
		var last:String=s.event_log.back().text
		verify(SimFlavor.fresh(s,"news/",lines,last)!=last,"old save reads recent headlines")
	for event in pool.world_events:
		var block:Dictionary=pool.world_events[event]
		if SimFlavor.era_lines(block,e.data).is_empty(): continue
		for host in ["","fra"]:
			for i in 6:
				var line:=SimFlavor.world_event_text(e,{"id":event,"region_id":host,"end_tick":s.tick+42,"desc":"A local notice."})
				edition(line,era)


func newsroom():
	var e:=start("deu",true)
	var s:=e.state
	var before:=e.rng.get_state()
	var desk:Dictionary=s.flavor
	var city:Dictionary=s.regions.deu
	var stories:Dictionary=e.data.news_templates["milestones"+e.data.era.milestone_pool]
	var fields:={"region":"Germany","leader":"France","mode":"borders","list":"France and Germany",
		"n":2,"bloc":"Alliance","from":"Austria","survivors":"4"}
	for name in stories:
		for trial in 5:
			s.tick+=1
			edition(e._fmt_template(name,fields),era)
	# No press conferences from an office which goes missing between
	# the first estimate and the newspaper's follow-up phone call.
	s.tick+=180
	s.research_mobilized=true
	s.research_discovered=true
	city.govt_stage=7
	desk.sci={"stage":0,"n":0,"due":s.tick}
	desk.sci_rid="deu"
	s.research_top_contributors.assign([{"region_id":"deu"},{"region_id":"fra"}])
	SimFlavor._step_official(e)
	verify(desk.official.stage==4 and s.event_log.size()==1,"official silent")
	SimFlavor._step_scientist(e)
	verify(s.event_log.back().get("tag")=="scientist" and s.event_log.back().region_id=="fra","working replacement")
	if era=="e1919": verify(s.event_log.back().title=="THE SERUM COMMITTEE","period title")
	verify(s.event_log.back().get("city")=="Paris","correspondent address")
	s.regions.fra.collapsed_announced=true
	s.research_deployed=true
	s.tick+=12
	SimFlavor._step_scientist(e)
	verify(s.event_log.back().title=="THE LAB GOES QUIET" and desk.sci.rid=="","desk fell before announcement")
	s.tick+=36
	desk.sci.due=s.tick
	SimFlavor._step_scientist(e)
	verify(s.event_log.size()==3,"no congratulation issued")
	var jk:Dictionary=e.data.flavor.jokes
	desk.ports_shut_day=1
	desk.air_shut_day=1
	for id in ["all_ports","all_airports"]: verify(SimFlavor._joke(e,id,jk).is_empty(),"no stale embargo")
	# One remaining correspondent. Suppress a conspicuous early death
	# and messages while the regional station is out of service.
	s.research_deployed=false
	s.global_collapsed=s.total_pop*0.65
	city.govt_stage=0
	city.active=120.0
	verify(SimFlavor._letter_stage(s,"deu")=="early","local register")
	s.tick+=7
	desk.letter_next=s.tick
	Civic.silence(s,"deu","silence test",0,s.tick+20)
	SimFlavor._step_letters(e)
	verify(s.event_log.size()==3,"no letters across a broken line")
	s.tick+=36
	SimFlavor._step_letters(e)
	verify(s.event_log.back().get("tag")=="letter" and s.event_log.back().region_id=="deu","local post after service resumes")
	city.collapsed=city.pop*0.10
	verify(SimFlavor._letter_stage(s,"deu")=="late","local loss reflected")
	city.collapsed=0.0
	s.research_deployed=true
	verify(SimFlavor._letter_stage(s,"deu")=="early","no early claim of recovery")
	city.recovered=50.0
	verify(SimFlavor._letter_stage(s,"deu")=="cure","recovered reaches notice")
	verify(e.rng.get_state()==before,"office reports left RNG alone")


func run():
	gs=root.get_node("GameState")
	case_leads()
	for when in ["modern","e1919","e2019"]:
		era=when
		local_print()
		circulars()
		rotation()
		newsroom()
	print("Wire checks ",checks," failures ",failures," / ",places," datelines / ",intros," openings seen / ",printed," ambient stories")
	quit(1 if failures else 0)
