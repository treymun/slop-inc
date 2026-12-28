extends SceneTree
## Render-free street inventory. Compare the actual built positions in both
## detail modes. No letters, materials, vehicle colours or signage enter this
## comparison. A geometry test cannot replace looking at both camera views.
const Atlas:=preload("res://src/map/city/CityAtlas.gd")
const Streets:=preload("res://src/map/city/Streets.gd")
var visited:={}
var layouts:={}
var failures:=0
var districts:=0
var shots:=0
var primary:=0
var maximum:=0


func _initialize() -> void:
	run.call_deferred()
	create_timer(220.).timeout.connect(func():quit(91))


func verify(ok:bool,reason:String) -> void:
	if ok:return
	failures+=1
	if failures<18:printerr("FAILED   ",reason)


func _check_geometry(profile:Dictionary,detail:bool) -> void:
	var place:=str(profile.era)+"/"+str(profile.region)+"/"+str(profile.city).replace("Godthaab","Godthåb")
	var model:=Streets.new()
	model.compose(profile,detail)
	var value:=str([detail,model.vertices.size(),hash(model.vertices)])
	if layouts.has(value):
		# Both recent eras can depict the same city. A station and its
		# country's default address may also be in the same city.
		var other:Dictionary=layouts[value]
		verify(other.region==profile.region and other.city==str(profile.city).replace("Godthaab","Godthåb"),"Layout shared by %s and %s"%[place,other.place])
	else:
		layouts[value]={"region":profile.region,"place":place,"city":str(profile.city).replace("Godthaab","Godthåb")}
	var n:=model.vertices.size()
	var tris:=model.indices.size()/3
	verify(n>0 and n==model.colours.size() and n==model.tags.size() and n==model.uv.size() and n==model.normals.size(),place+" incomplete mesh")
	verify(tris>2800 and model.indices.size()%3==0,place+" empty street")
	maximum=maxi(tris,maximum)
	for k in range(0,n,197):verify(model.vertices[k].is_finite() and model.normals[k].is_finite(),place+" invalid vertex")
	visited[place]=true
	shots+=1


func run() -> void:
	var Conditions=load("res://src/map/WorldConditions.gd")
	var data:=SimData.get_shared()
	var engine:=SimEngine.new(data)
	for era in ["modern","e2019","e1919"]:
		engine.start_new_campaign({"era":era,"starting_region_id":"deu","seed":330614,"civic":true})
		var st:SimState=engine.state
		var before:int=st.rng_state
		var table:Dictionary=Atlas.RECORDS if era=="e1919" else Atlas.MODERN
		for id in data.region_by_id:
			var fields:Dictionary=Conditions.sample(data,st,id)
			verify(not fields.is_empty() and fields==Conditions.sample(data,st,id),"Missing or unstable climate in "+id)
			verify(table.has(id),"Missing street in "+id)
			primary+=1
			for station in [false,true]:
				if station and fields.station.is_empty():continue
				var p:=Atlas.locality(data,id,fields.city if station else "")
				verify(p.city!="" and p.district!="" and p.region==id and p.landmark!="" and p.era==era,id+" incomplete district")
				if station and p.city!=SimFlavor.place(data,id)[0] and p.city!="Godthåb":
					var branch:Dictionary=Atlas.PAST_SERVICES if p.archive else Atlas.SERVICES
					verify(branch.has(id),"Missing alternate street at "+str(p.city))
				for detail in [false,true]:_check_geometry(p,detail)
				districts+=1
			var rs:Dictionary=st.regions[id]
			var saved:=rs.duplicate(true)
			rs.collapsed=rs.pop
			rs.active=0
			var dead:Dictionary=Conditions.sample(data,st,id)
			verify(dead.vacant and not dead.open and not dead.powered and dead.grid==0 and dead.activity==0 and dead.emergency==0,id+" traffic or power after final loss")
			st.regions[id]=saved
			if primary%12==0:await process_frame
		verify(before==st.rng_state,"Streets moved the simulation clock")
		print(era,"   ",primary," entries   ",visited.size()," distinct addresses so far")
	verify(primary==439 and districts>=529 and visited.size()>=483,"Inventory incomplete")
	print("Atlas   ",shots," mesh builds   peak ",maximum," triangles   ",districts," addresses incl. service posts   failures ",failures)
	quit(int(failures>0))
