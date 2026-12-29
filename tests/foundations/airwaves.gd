extends SceneTree

## Playback follows the information available at each date, including
## a loss of power and a later return. Broadcasts must not affect strategy.
var conditions:Script
const Lab := preload("res://tests/foundations/Lab.gd")
const Local := preload("res://src/sim/RegionalPress.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Clock := preload("res://src/sim/StationClock.gd")
const Wire := preload("res://src/sim/CivicWire.gd")
const Shelf := preload("res://src/sim/CaseCatalogue.gd")
var checks := 0
var failures := 0


func _initialize():
	if not Lab.isolated():
		quit(1)
		return
	run.call_deferred()


func verify(ok: bool, label: String):
	checks+=1
	if not ok:
		failures+=1
		printerr("FAIL ",label)


func seed_world(era:String, origin: String, mode: String="") -> SimEngine:
	var e:=SimEngine.new(SimData.get_shared())
	var cfg:={"era":era,"seed":7712,"starting_region_id":origin}
	if mode=="tutorial":cfg.is_tutorial=true
	if mode=="old":cfg.merge({"civic":true,"cases":true,"story_id":"world"})
	e.start_new_campaign(cfg)
	return e


func phase(e: SimEngine, when: int, power: float, level: int, issued: int):
	var st:=e.state
	st.tick=when
	st.regions.egy.eco_idx=power
	Local.day(e)
	var office:Dictionary=st.flavor.airwaves.desks.egy
	var link:=Clock.station(st,office.id,st.tick)
	var filing:=Record.get_event(st,office.last_id)
	var caption:=Local.caption(st.era_id,level)
	verify(link.status==["clear","weak","desk","offline","lost"][level],caption+" strength in the guide")
	verify(office.level==level and link.on_air==(level<3),caption+" link")
	verify(link.outside_live==(level<2),caption+" outside")
	verify(st.flavor.airwaves.issued==issued and filing.reception==level,caption+" publication")
	verify(filing.live==(level<2 and st.era_id!="e1919"),caption+" field claim")
	verify(filing.has("station_id")==link.on_air,caption+" byline")
	verify(not filing.text.contains("{") and filing.text.contains(office.city) and not filing.title.contains("{"),caption+" city")
	verify(Story.pending(st).is_empty() and Civic.brief(st).is_empty() and st.civic.is_empty(),caption+" no request")
	verify(not e.last_events.any(func(x):return x.type in ["case_delivery","civic_offer","civic_change"]),caption+" no alert")
	Local.day(e)
	verify(st.flavor.airwaves.issued==issued,caption+" no duplicate")


func reception(era:String):
	var e:=seed_world(era,"egy")
	var st:=e.state
	Local.connect_world(st,e.data)
	var desk:Dictionary=st.flavor.airwaves.desks.egy
	var guard:=st.to_dict()
	Local.connect_world(st,e.data)
	verify(st.to_dict()==guard,era+" no duplicate start")
	verify(st.record.stations.size()==Local.NETWORK.size(),era+" geographic coverage")
	verify(Clock.guide(st).on_air==Local.NETWORK.size(),era+" opening roll")
	phase(e,48,1.,0,1)
	phase(e,120,.52,1,2)
	phase(e,192,.32,2,3)
	var street:Dictionary=conditions.sample(e.data,st,"egy")
	verify(not street.powered and street.station.on_air and street.service=="",era+" service by backup while street is dark")
	phase(e,264,.08,3,4)
	verify(Clock.station(st,desk.id,48).on_air and Clock.station(st,desk.id,192).status=="desk",era+" past preserved")
	var alpha:=Clock.station(st,desk.id)
	verify(not alpha.on_air and not alpha.permanent,era+" power loss")
	verify(Clock.guide(st).on_air==Local.NETWORK.size()-1,era+" loss counted")
	var saved:=st.to_dict()
	verify(SaveManager._validate(saved).ok,era+" valid station book")
	var bad:=saved.duplicate(true)
	bad.flavor.airwaves.desks.egy.erase("level")
	verify(not SaveManager._validate(bad).ok,era+" damaged reception rejected")
	bad.flavor.airwaves.desks=[]
	verify(not SaveManager._validate(bad).ok,era+" damaged list rejected")
	var path:="user://"+era+"-radio.json"
	verify(SaveManager.save_campaign(path,st).ok,era+" save")
	var loadback:=SaveManager.load_campaign(path)
	verify(loadback.ok and loadback.sim_state.flavor.airwaves==st.flavor.airwaves,era+" clock stored")
	var resumed:=SimEngine.new(e.data)
	resumed.load_state(loadback.sim_state)
	Local.connect_world(resumed.state,resumed.data)
	verify(resumed.state.record==saved.record,era+" no fabricated return")
	phase(e,336,1.,0,5)
	phase(resumed,336,1.,0,5)
	verify(st.record==resumed.state.record and st.flavor.airwaves==resumed.state.flavor.airwaves,era+" identical continuation")
	verify(Clock.station(st,desk.id,264).status=="offline",era+" at earlier outage")
	st.regions.egy.collapsed_announced=true
	phase(e,408,1.,4,6)
	st.regions.egy.collapsed_announced=false
	st.tick=576
	Local.day(e)
	verify(Clock.station(st,desk.id).permanent and not Clock.station(st,desk.id).on_air,era+" station cannot return")
	verify(Record.validate(st.record).ok,era+" valid chronology")
	var reports:=Record.reports(st,{"source_id":"reception/egy"})
	verify(reports.size()==6 and reports[5].caused_by==reports[4].event_id,era+" connected reports")


func legacy(era:String):
	var e:=seed_world(era,"egy","old")
	for i in 35:e.step_tick()
	var st:=e.state
	var initial:=Record.station(st,"berlin_hall",34)
	var frozen:=st.civic.duplicate(true)
	st.resume_play()
	Local.connect_world(st,e.data)
	verify(st.flavor.airwaves.desks.deu.id=="berlin_hall",era+" station identity")
	verify(Record.station(st,"berlin_hall",34)==initial and Record.station(st,"press_egy",34).is_empty(),era+" no backdating")
	verify(Wire.compose(st,e.data.news_templates.get("service_notes",{}),0).is_empty(),era+" retired notice service")
	for i in 102:e.step_tick()
	verify(st.civic==frozen and Story.pending(st).is_empty() and Civic.brief(st).is_empty(),era+" old dispatches frozen")
	verify(st.flavor.airwaves.issued>0,era+" new dispatches on resumed save")
	var taught:=seed_world(era,"egy","tutorial")
	Local.connect_world(taught.state,taught.data)
	verify(not taught.state.flavor.has("airwaves"),era+" tutorial unaffected")


func interrupted(era:String):
	var e:=seed_world(era,"deu","old")
	var st:=e.state
	st.tick=26
	verify(Civic.silence(st,"deu","temporary",0,114),era+" temporary interruption")
	verify(Civic.silence(st,"isl","permanent",0),era+" permanent interruption")
	verify(Civic.silence(st,"fra","distant",0,72),era+" off-network interruption")
	Record.change_place(st,"deu",{"power":false,"open":false,"crew":"away","access":"closed"})
	st.tick=36
	st.resume_play()
	Local.connect_world(st,e.data)
	var desks:Dictionary=st.flavor.airwaves.desks
	verify(desks.deu.level==Local.DOWN and not Clock.station(st,desks.deu.id).on_air,era+" still out")
	verify(desks.isl.level==Local.LOST and Clock.station(st,desks.isl.id).permanent,era+" still lost")
	verify(desks.fra.level==Local.DOWN and desks.fra.id=="fra_desk",era+" extra station retained")
	st.tick=108
	Local.day(e)
	verify(desks.fra.level==Local.FULL and desks.deu.level==Local.DOWN,era+" individual return times")
	st.tick=114
	Local.day(e)
	verify(desks.deu.level==Local.FULL and Clock.station(st,desks.deu.id).status=="clear",era+" restored")
	verify(Clock.station(st,desks.deu.id,108).status=="offline",era+" restored only from this date")
	verify(desks.isl.level==Local.LOST,era+" silent permanently")
	var site:=Record.place(st,"deu")
	verify(site.crew=="away" and site.access=="closed" and not site.power and not site.open,era+" office history respected")
	verify(conditions.sample(e.data,st,"deu").powered,era+" closed hall does not darken an entire street")


func paired(era:String):
	var a:=seed_world(era,"grl")
	var b:=seed_world(era,"grl")
	Local.connect_world(a.state,a.data)
	verify(a.state.flavor.airwaves.desks.has("grl"),era+" origin outside of standard network")
	for i in 324:
		a.step_tick()
		b.step_tick()
	verify(a.state.regions==b.state.regions and a.state.rng_state==b.state.rng_state,era+" identical strategy")
	verify(a.state.mp==b.state.mp and a.state.collectibles==b.state.collectibles,era+" identical DNA")
	verify(a.state.flavor.airwaves.issued==1 and not b.state.flavor.has("airwaves"),era+" single check-in")


func run():
	conditions=load("res://src/map/WorldConditions.gd")
	for era in ["modern","e1919","e2019"]:
		reception(era)
		legacy(era)
		interrupted(era)
		paired(era)
	var e:=SimEngine.new(SimData.get_shared())
	e.start_new_campaign(Shelf.listing("night_shift").cfg)
	var before:=e.state.to_dict()
	Local.connect_world(e.state,e.data)
	verify(not e.state.flavor.has("airwaves") and before==e.state.to_dict(),"no overlay on stories")
	print("Regional broadcast checks ",checks," failures ",failures)
	quit(0 if failures==0 else 1)
