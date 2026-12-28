extends SceneTree
## Tests the geometry independent of its renderer, textures and labels.
## Run with godot --headless --path . --script res://tests/test_local_works.gd
const Atlas:=preload("res://src/map/city/CityAtlas.gd")
const Works:=preload("res://src/map/city/LocalWorks.gd")
const Plans:=preload("res://src/map/city/LocalPlans.gd")
const Office:=preload("res://src/sim/CivicOffice.gd")
var total:=0
var failures:=0
var peak:=0
var tris:=0
var seen:={}
var tested:={}
var copies:={}
var largest:=""


func _initialize() -> void:
	run.call_deferred()
	create_timer(36.).timeout.connect(func():quit(91))


func expect(ok:bool,reason:String) -> void:
	if not ok:
		failures+=1
		if failures<40:printerr("FAILED  ",reason)


func run() -> void:
	if not load("res://src/map/city/LocalWorks.gd").can_instantiate():
		quit(2)
		return
	var data:=SimData.get_shared()
	var engine:=SimEngine.new(data)
	for era in ["modern","e2019","e1919"]:
		engine.start_new_campaign({"era":era,"starting_region_id":"deu","seed":2731,"civic":true})
		var before:int=engine.state.rng_state
		seen.clear()
		copies.clear()
		for rid in data.region_by_id:
			var station:=Office.place(engine.state,rid)
			for post in [false,true]:
				if post and not station.has("city"):continue
				var p:=Atlas.locality(data,rid,station.city if post else "")
				var plan:=Plans.get_plan(p)
				var label:=str(era)+"/"+str(rid)+"/"+str(p.city).replace("Godthaab","Godthåb")
				expect(not plan.is_empty(),label+" has no plan")
				if plan.is_empty():continue
				if plan[0]=="bespoke":
					expect(p.architecture in ["berlin","tokyo"],label+" has no bespoke set")
					continue
				var key:=str([plan[0],plan[1],plan[4]])
				if not post:
					expect(not seen.has(key),label+" same structure and dressing as "+str(seen.get(key,"")))
					seen[key]=label
				tested[str([era,p.city,rid])]=true
				for detail in [false,true]:_model(p,plan,label,detail)
		expect(before==engine.state.rng_state,"Scenery changed world randomness in "+str(era))
	expect(total>=1042,"Geometry did not cover every profile")
	print("Places ",tested.size()," geometry passes ",total," mean triangles ",tris/maxi(total,1)," peak ",peak," at ",largest," errors ",failures)
	quit(0 if failures==0 else 1)


func _model(p:Dictionary,plan:Array,label:String,detail:bool) -> void:
	var m:=Works.new()
	m.build(p,detail,3.4 if p.water else 5.6,8.58)
	total+=1
	var count:=m.indices.size()/3
	tris+=count
	if count>peak:
		peak=count
		largest=label
	expect(count>=148 and count<6100,label+" triangle count "+str(count))
	expect(m.vertices.size()==m.colours.size() and m.vertices.size()==m.normals.size() and m.vertices.size()==m.tags.size(),label+" invalid attributes")
	var id:=str([detail,hash(m.vertices)])
	if copies.has(id):expect(copies[id]==label,label+" identical geometry to "+copies[id])
	copies[id]=label
	var box:=AABB()
	var inv:=m.centre.affine_inverse()
	var low:=INF
	for i in m.vertices.size():
		var point:=m.vertices[i]
		if i<m.plot_size:box=box.expand(inv*point)
		elif absf(point.x)<3.4:low=minf(low,point.y)
	expect(low>=(6.65 if p.layout=="rail" else 5.4),label+" clearance "+str(low))
	expect(box.is_finite(),label+" non-finite bounds")
	expect(box.end.y>=plan[3]*.71,label+" short "+str(box))
	expect(box.position.y>-.27 and box.end.y<10.1,label+" height "+str(box))
	expect(box.end.x<3.41 and box.position.x> -3.41,label+" frontage "+str(box))
	var limit:=2.31 if p.water else 3.
	expect(box.end.z<limit and box.position.z> -limit,label+" depth "+str(box))

