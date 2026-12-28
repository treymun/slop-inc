extends SceneTree
## Run with tests/run_foundations.py. No actual sound device required.
const Lab:=preload("res://tests/foundations/Lab.gd")
const Plan:=preload("res://src/audio/ScorePlan.gd")
const Mix:=preload("res://src/audio/LocationMix.gd")
var failed:=0
var count:=0


func _initialize() -> void:
	if not Lab.isolated():
		quit(2)
		return
	run.call_deferred()


func check(ok:bool,label:String) -> void:
	count+=1
	if not ok:
		failed+=1
		printerr("FAIL   ",label)


func run()->void:
	var all:Dictionary={}
	var s:=SimState.new()
	s.global_gdp=800.
	s.global_gdp_base=800.
	s.total_pop=10000
	s.tick=242
	s.civic={"sites":{"station":{"open":true}}}
	var snapshot:=s.to_dict().duplicate(true)
	for id:String in Plan.COURSES:
		for period:String in Plan.GAPS:
			if period=="silence":
				check(Plan.pick(id,period,[])=="","End of transmission")
				continue
			var seen:=[]
			var options:=Plan.order(id,period)
			for run_index in 18:
				var next:=Plan.pick(id,period,seen)
				check(next in options and (seen.is_empty() or seen.back()!=next),period+" repeats")
				check(Plan.waiting(period,run_index)>1.0,"Allow a gap")
				if run_index<options.size():check(not seen.has(next),"Use each cue")
				seen.append(next)
				all[next]=true
		for setting in ["river","harbour","quay","rail","market","highstreet"]:
			for climate in ["rain","snow","storm","dust","clear"]:
				for angle in 2:
					var c:={"activity":.9,"region":"abc","weather":climate,"water":setting=="quay","layout":setting,"vacant":true}
					var outside:=Mix.outdoor(id,c,angle)
					check(not outside.has("road") and not outside.has("pave") and not outside.has("tram") and not outside.has("steam"),"Empty district")
					check(outside.has("rain")==(climate in ["rain","storm"]),"Weather "+climate)
					check(outside.has("tide")==(setting in ["river","harbour","quay"]),"Harbour")
					c.vacant=false
					outside=Mix.outdoor(id,c,angle)
					check(outside.has("pave" if id=="e1919" else "road"),"Transport period")
					check(outside.has("steam" if id=="e1919" else "tram")==(setting=="rail"),"Station")
					check(not outside.has("road" if id=="e1919" else "pave"),"Traffic leak")
					for layer:String in outside:
						check(ResourceLoader.exists(Mix.ROOT+layer+".ogg"),"Sound "+layer)
	for key:String in all:
		var stream:=load("res://assets/audio/score/"+key+".ogg") as AudioStreamOggVorbis
		check(stream and stream.get_length()>60 and not stream.loop,"Missing or short "+key)
	check(all.size()==17,"Unreachable music")
	for p in ["paper","desk","tower","carrier","reel","start","stop","clamp","cut","switch","knob","paperflip"]:
		var effect:=load(Mix.ROOT+p+".ogg") as AudioStreamOggVorbis
		check(effect and effect.get_length()>.2,"No media "+p)
	check(Plan.survey(s).mood=="work","A quiet start")
	check(s.to_dict()==snapshot,"Listener must not alter state")
	s.civic.cases={"rail":{"agreement":"broken"}}
	check(Plan.survey(s).mood=="strain","Broken agreement")
	s.flavor.story={"id":"night_shift","history":[]}
	check(Plan.survey(s).mood=="ward","Night shift")
	s.flavor.story.history.resize(5)
	check(Plan.survey(s).mood=="recall","Late case")
	s.flavor.story.ending="Farewell"
	s.research_progress=75
	check(Plan.survey(s).mood=="crisis","Last stages")
	s.civic.sites.station.lost=true
	check(Plan.survey(s).mood=="after","Lost last station")
	s.record.silence_tick=s.tick
	check(Plan.survey(s).mood=="silence" and Plan.survey(s).office==0.,"Silence")
	print("Audio direction   ",count," checks   failures ",failed)
	quit(1 if failed else 0)
