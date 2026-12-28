extends Node3D
## Movement follows lane distance. Stop lines and pedestrian releases share
## a physical intersection. Closed services have no moving passengers.
const Fleet := preload("res://src/map/city/Fleet.gd")
const Walker := preload("res://src/map/city/Passerby.gd")
const Vessels := preload("res://src/map/city/Vessels.gd")
const PAINT := [Color("702a25"),Color("303745"),Color("cac5bc"),Color("323e44"),Color("8f9090"),Color("ae8d41")]
var traffic: Array = []
var walkers: Array = []
var batches: Array[MultiMesh] = []
var poses: Array[Node3D] = []
var locality: Dictionary
var status: Dictionary
var weather: Dictionary
var style: ShaderMaterial
var width: float
var historic: bool
var left_driving: bool
var avenue: bool
var hall: bool
var station: bool
var rails: bool
var seafront := false
var left_margin := 0.
var steamer: MeshInstance3D
var alongside: MeshInstance3D
var berthing: Vector3
var rng:=RandomNumberGenerator.new()
var dispatch: MeshInstance3D
var dispatch_side:=1.
var train: MeshInstance3D
var medic:=false
var material: ShaderMaterial
var low:=false


func build(city, mat: ShaderMaterial, level: int) -> void:
	locality=city.info
	historic=city.historic
	left_driving=city.info.left
	hall=city.hall
	station=city.tokyo
	rails=city.siding and not station
	seafront=city.harbour
	width=city.boulevard
	low=level==0
	rng.seed=city.info.seed+877
	var shot:=preload("res://src/map/city/Approaches.gd").view(city.info)
	var bus_bay:bool=not shot.is_empty() and shot[0]=="upper"
	# Keep the dispatch lane clear of parked cars, the rail approach
	# and the two observation buses. Aid arrives on that same pavement.
	dispatch_side= -1. if left_driving else 1.
	if bus_bay:dispatch_side=-signf(shot[1].x)
	var exposure:=int(city.rise)
	var coach:=str(city.fixture)
	var office_van:bool=city.info.broadcast and city.info.service_site and not city.info.water
	var shuttles:bool=city.info.region in ["ind","bgd","pak","lka","tha","idn","phl","vnm","mmr","khm","eth","uga","tza","ken","gha","nga","ben","moz"]
	var beach:=str(city.section) in ["reefs","sand","lighters","fingers"]
	var freighter:bool=coach in ["cranes","sails","sheds","reeds","bonded","acacia"] or city.section=="sheds"
	var taxi_hue:=Color("cf8524")
	if city.info.region in ["gbr","ind","jpn","deu","egy"]:taxi_hue=Color("1e2935")
	if city.info.region in ["fra","ita","arg","ury","ven"]:taxi_hue=Color("d8d9c9")
	if city.info.region=="kor":taxi_hue=Color("e26024")
	material=mat
	if seafront:
		var local:=Vessels.new()
		var district:=str(city.info.region)
		if district in ["dji","ago","jpn","can","nld","cmr","cod","nzl","nig","bel","deu","gbr"]:
			local.tug(Color("c55033") if district in ["jpn","dji","nld","deu","can"] else Color("cd9a37"),historic)
		elif district in ["vnm","tha","khm","idn","tto","sur","cub","irq","brn","mys","ind","moz","grc","tur","png","aze","swe","fin","gab","mdg","mli"]:
			var tint:=Color("366958") if district in ["vnm","cub","ind","irq","aze","mdg"] else (Color("bb5c2f") if district in ["png","tur","swe","mli"] else Color("415c87"))
			local.launch(tint,district not in ["aze","grc","sur","swe","mdg","fin"])
		elif city.info.architecture in ["swahili","gulf"] or district in ["egy","ken","omn","yem"]:
			local.dhow()
		elif historic:
			local.lighter()
		else:
			local.cutter()
		alongside=vehicle(local,1.,false)
		berthing=Vector3(-7.647,-1.343,-14.872)
		if city.info.layout=="quay" and city.section in ["slips","fingers","bulk","lighters"] and city.info.terrain not in ["ice","ridge","mountain"] and city.info.landmark not in ["lagos","bridge"] and city.info.region not in ["swe","jpn","dji"]:
			var liner:=Vessels.new()
			liner.packet(historic)
			steamer=vehicle(liner,1.,false)
			var length:float=.79 if historic else .576
			steamer.scale=Vector3.ONE*length
			steamer.rotation.y=PI*.354
	if width>2.9:
		var n:=2+2*mini(1,exposure) if historic else (6+exposure*2)
		if station or hall or bus_bay: n=8
		if n>=10 and (seafront or width<5.43 or city.section=="median"):n=8
		for i in n:
			var model:=Fleet.new(i+247)
			var s:=-1. if i%2==0 else 1.
			if left_driving:s=-s
			var lane:=1.91 if width>5. else 1.623
			if has_median(city):lane=1.907 if bus_bay and s*dispatch_side<.0 else 2.39
			if seafront:lane=1.393
			if rails:lane=2.11
			var idle:=i>7
			if historic:
				model.motor(PAINT[absi(city.info.seed+i)%6].darkened(.32),i%2==int(freighter),city.info.palms or (i%3==int(city.hillside)))
			elif city.info.region=="cub" and i in [1,2,5]:
				model.convertible([Color("b15656"),Color("36a59f"),Color("2a7f98")][i%3])
			elif city.info.region=="ago" and i in [1,4]:
				model.van(false,true)
			elif city.info.region in ["irq","dji","png"] and i in [1,3]:
				model.utility(Color("dacea8"),city.info.region!="irq")
			elif i==3 and (office_van or hall):
				model.van(false)
			elif shuttles and i in [0,3]:
				model.tricycle(taxi_hue if i==0 else Color("2a685f"))
			elif (freighter or beach) and i in [1,4]:
				model.utility(PAINT[absi(city.info.seed+i)%6],beach and i==1)
			elif exposure>=1 and i in [1,5]:
				model.taxi(taxi_hue,Color("e4e2d7") if city.info.region=="kor" else Color("e5bd62"),(i==5)!=(city.info.region=="ven"))
			else:
				model.car(PAINT[absi(city.info.seed+i)%6],i%3==1)
			var body:=vehicle(model,s,not idle and (i<3 or not low))
			body.rotation.y=.0 if s>0 else PI
			if idle:
				body.set_instance_shader_parameter("lamps_on",.0)
				body.position=Vector3(-dispatch_side*(width-1.16),.0,4.64 if i==8 else -14.88)
				continue
			var direction:=s*(1. if left_driving else -1.)
			body.rotation.y=.0 if direction>0 else PI
			traffic.append({"body":body,"x":lane*s,"direction":direction,"index":i/2,
				"offset":(i/2)*23.731+(12.3 if s>0 else -4.72),"show":.081+.217*int(i/2)})
		if rails or station:
			var model:=Fleet.new()
			if historic:model.trolley(Color("315c41") if city.info.region!="prt" else Color("b99531"))
			else:model.transit(station,city.info.region)
			train=vehicle(model,1.,not low)
			if station:train.rotation.y=PI*.5
		if not historic and not station and not seafront:
			var van:=Fleet.new()
			van.van(true)
			dispatch=vehicle(van,1.,not low)
			dispatch.rotation.y=PI
	var types:=8 if not low else 5
	for i in types:
		var body:=Walker.new(locality.seed+i)
		body.form(i,historic,city.info.warm,i==types-1)
		var mesh:=MultiMesh.new()
		mesh.transform_format=MultiMesh.TRANSFORM_3D
		mesh.use_custom_data=true
		mesh.mesh=body.finish(mat)
		mesh.instance_count=22
		mesh.visible_instance_count=0
		batches.append(mesh)
		var group:=MultiMeshInstance3D.new()
		group.multimesh=mesh
		add_child(group)
	for j in (42 if not low else 28):
		var s:=-1. if j%2==0 else 1.
		var to:=1. if (j/2)%2 else -1.
		var sidewalk:=width+rng.randf_range(.804,1.112)
		if to>0.:sidewalk+=.689
		if hall and s>0.:sidewalk+=.711
		if seafront and s<0.:sidewalk=2.837+.294*to
		var turn:=0.
		var role:="walk"
		var z:=rng.randf_range(-23.,23.)
		var scale_person:=rng.randf_range(.907,1.093)
		var speed:=rng.randf_range(1.026,1.372)
		var chance:=rng.randf_range(.021,.921)
		var variant:=j%(types-1)
		# Queues gather at the public service, small conversations
		# elsewhere. Keep both sides of residential blocks alive.
		var queue:int=6 if hall or station or city.info.service_site else (4 if city.plaza or city.market or city.siding else 2)
		if j<queue:
			sidewalk=width+1.136+.087*(j%3)
			z=4.37+.791*j if queue>4 else (3.117+1.134*j+city.setback_m*.518)
			s=1.
			turn=-PI*.5+([-.192,.744,-.84,.037,.776,-.351][j] as float)
			role="wait"
		elif j==6 or j==7:
			s=1.
			role="aid"
			z=8.813+1.223*(j-6)
			variant=types-1
		elif j in [8,9,10,11]:
			role="cross"
			z=-1.121+.379*to+.087*(j%2)
		elif j in [12,13,14] and hall:
			turn=-PI*.5+.113*float(j-13)
			s=1.
			sidewalk=6.025
			z=[3.027,7.457,13.132][j-12]
			variant=[0,2,3][j-12]
			role="sit"
			scale_person=1.
			chance=.122+.118*(j-12)
		elif j in [15,16,17,18] and not seafront:
			# Two companions keep pace. Leave a path behind the benches.
			var pair:=j<=16
			to=1. if pair else -1.
			s=-1. if pair else 1.
			speed=1.103 if pair else .991
			z=-.036 if pair else 11.684
			if j%2:z+=.344
			sidewalk=width+1.137+(j%2)*.744
			if hall and not pair:sidewalk+=.512
			if j==15:scale_person=.732
			chance=.193 if pair else .447
		walkers.append({"variant":variant,"role":role,"side":s,
			"x":s*sidewalk,"z":z,"to":to,"angle":turn,"stride":scale_person,
			"step":rng.randf_range(.0,1.),"speed":speed,"chance":chance})
	for local in city.residents:
		var point:Vector3=local[0]
		var index:=posmod(int(local[4]),types-1)
		walkers.append({"variant":index,"role":local[2],"side":signf(point.x),
			"x":point.x,"y":point.y,"z":point.z,"to":1.,"angle":local[1],
			"stride":1.,"step":rng.randf_range(.0,1.),"speed":.0,"chance":local[3]})


func has_median(city)->bool:
	return city.section=="median" and width>5.


func vehicle(model, _side: float, lamp: bool) -> MeshInstance3D:
	var body:=MeshInstance3D.new()
	body.mesh=model.finish(material)
	if lamp:
		for s in [-1.,1.]:
			var head:=SpotLight3D.new()
			head.position=Vector3(.637*s,.836,6.29 if model.wheels.is_empty() else 2.259)
			head.rotation_degrees=Vector3(-17.1,180.+s*2.,.0)
			head.light_color=Color("ffda91") if historic else Color("ffe7ca")
			head.spot_range=6.027
			head.spot_angle=22.14
			head.spot_angle_attenuation=.841
			head.light_specular=.046
			head.light_energy=.948
			body.add_child(head)
	add_child(body)
	return body


func boarding(data: Dictionary) -> void:
	weather=data


func play(t: float) -> void:
	if weather.is_empty():return
	var people: float=weather.activity
	var open: bool=weather.open and not weather.vacant
	var phase:=fposmod(t+3.714,25.)
	var responders: bool=not historic and not weather.vacant and weather.emergency>.254 and weather.loss<.834
	var train_on:=false
	if is_instance_valid(alongside):
		alongside.position=berthing+Vector3(.061*sin(t*.71),.104*sin(t*.98)*weather.wind,.178*sin(t*.44))
		alongside.rotation=Vector3(sin(t*.91)*.015,.034+.023*sin(t*.32),sin(t*1.086)*.041)
	if is_instance_valid(steamer):
		steamer.visible=weather.sea and not weather.vacant and people>.114
		var slip:=.717+t*.031
		steamer.position=Vector3(-86.+29.*cos(slip),-1.344,-33.-48.*sin(slip))
		steamer.rotation.y=atan2(-29.*sin(slip),-48.*cos(slip))
	if is_instance_valid(train):
		train_on=open and people>.102 and not weather.closed
		train.visible=train_on
		if station:
			train.position=Vector3(fposmod(t*14.+29.,133.)-38.,5.872,-23.198)
		else:
			var travel:=route_progress(phase,10.612,24.882)*126.
			train.position=Vector3(2.11 if left_driving else -2.11,.019,fposmod(travel+64.,126.)-84.)
	for item in traffic:
		var body: MeshInstance3D=item.body
		var heading: float=item.direction
		var move:bool=people>item.show and not weather.vacant and not (rails and heading>0. and train_on)
		if responders and is_instance_valid(dispatch) and item.x*dispatch_side>0. and width-1.244-absf(item.x)<2.32:
			move=false
		body.visible=move
		if not move:continue
		# Initially waiting. Smooth acceleration, ordinary cruising, then
		# gradual compression toward the next red. Cars queue off the crosswalk.
		var launch:float=10.618+item.index*.49
		var distance:=route_progress(phase,launch,23.463+item.index*.476)*104.
		var stop: float=1.52 if heading<0. else -13.87
		var back:=33. if heading<0. else 64.
		var across:=fposmod(distance-item.index*7.882+back,104.)-back
		body.position=Vector3(item.x,.014,stop+heading*(across-2.756))
		body.set_instance_shader_parameter("rotation_run",across)
	if is_instance_valid(dispatch):
		dispatch.visible=responders
		var arrival:=51.671*(1.-smoothstep(.0,7.491,phase))
		var departure:=72.43*smoothstep(17.647,25.,phase)
		dispatch.position=Vector3(dispatch_side*(width-1.244),.018,8.91+arrival-departure)
		dispatch.set_instance_shader_parameter("rotation_run",-dispatch.position.z)
	var counts:=PackedInt32Array()
	counts.resize(batches.size())
	for walker in walkers:
		var role: String=walker.role
		if weather.vacant:continue
		if role=="aid":
			if not responders or not is_instance_valid(dispatch):continue
		elif people<walker.chance: continue
		var idx: int=walker.variant
		var i:=counts[idx]
		var stride: float=walker.stride
		var direction: float=walker.to
		var x: float=walker.x
		var z: float=walker.z
		var rot:=0. if direction>0 else PI
		var go:=1.
		var speed: float=walker.speed
		var y:=.157
		var dist:=speed*t
		var action:=.0
		match role:
			"walk":
				var zz:=fposmod(dist+walker.z+34.,68.)-34.
				z=direction*zz
				if z> -9.91 and z< -2.026 or seafront and x<0.:y=0.
			"wait":
				if not open:continue
				rot=walker.angle
				go=.0
				action=1. if walker.step>.36 else .0
			"sit":
				rot=walker.angle
				go=.0
				y=-.072
				action=2.
			"cross":
				var leg:=floori((t+3.714)/25.)
				if leg%2==1:direction=-direction
				var progress:=clampf((phase-.933-.46*walker.step-.926*(idx%2))/7.967,.0,1.)
				dist=progress*(width+.531)*2.
				x=direction*(dist-width-.53)
				rot=direction*PI*(.5-smoothstep(21.71+walker.step,23.87+walker.step,phase))
				y=.157*smoothstep(width-.167,width+.186,absf(x))
				if seafront:
					x=remap(x,-width-.531,width+.531,-2.893,width+.461)
					if x<0.: y=0.
				go=1. if progress>0. and progress<1. else 0.
			"host","talk","view","rest":
				if role=="host" and not open:continue
				rot=walker.angle
				go=.0
				y=walker.y
				if role=="rest":
					y-=.728
					action=2.
				elif role!="view":action=1.
			"aid":
				action=3.
				var pass_in:=smoothstep(8.,12.,phase)
				var pass_out:=smoothstep(14.,18.,phase)
				var arc:=pass_in-pass_out
				if arc<.03 or arc>.979:continue
				dist=arc*2.911
				x=dispatch_side*(width-.38+dist)
				rot=dispatch_side*(PI*.5 if phase<=13. else -PI*.5)
				y=smoothstep(width-.237,width+.14,absf(x))*.157
		var mx:=Transform3D(Basis(Vector3.UP,rot).scaled(Vector3.ONE*stride),Vector3(x,y,z))
		var phase_step:=fposmod(dist/(stride*1.08)+walker.step,1.)
		batches[idx].set_instance_transform(i,mx)
		batches[idx].set_instance_custom_data(i,Color(phase_step,go,action,walker.step))
		counts[idx]=i+1
	for i in batches.size():
		batches[i].visible_instance_count=counts[i]


func route_progress(phase:float,start:float,stop:float) -> float:
	# Integrate a trapezoidal speed profile with two-second acceleration.
	var duration:=stop-start
	var t:=clampf(phase-start,.0,duration)
	const RAMP:=2.214
	var distance:=t-.5*RAMP
	if t<RAMP:distance=t*t/(2.*RAMP)
	elif t>duration-RAMP:distance=duration-RAMP-(duration-t)*(duration-t)/(2.*RAMP)
	return distance/(duration-RAMP)

