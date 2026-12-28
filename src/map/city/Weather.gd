extends Node3D

const WEATHER:=preload("res://assets/shaders/street_weather.gdshader")
var precipitation: MultiMeshInstance3D
var vapour: MultiMeshInstance3D
var funnel: MultiMeshInstance3D
var live: Array[MultiMeshInstance3D]=[]
var noise: Texture2D
var rng:=RandomNumberGenerator.new()
var port: MeshInstance3D


func build(city,grain:Texture2D,liner:MeshInstance3D,street:ShaderMaterial=null) -> void:
	noise=grain
	rng.seed=city.info.seed
	precipitation=column(3664 if city.fine else 1391,Vector3.ZERO,0)
	var rain:ShaderMaterial=precipitation.material_override
	rain.set_shader_parameter("extent",maxf(city.sidewalk*2.271,29. if city.harbour else 18.7))
	rain.set_shader_parameter("shore",city.harbour)
	var roof:=Vector4.ZERO
	var eaves:=.0
	var vault:=Vector2.ZERO
	if city.section=="covered":
		vault=Vector2(city.boulevard+2.614,5.719+city.rise*.509)
	var approach:=preload("res://src/map/city/Approaches.gd").view(city.info)
	if not approach.is_empty():
		var eye:Vector3=approach[1]
		match str(approach[0]):
			"arcade","window","shelter":
				roof=Vector4(city.sidewalk-.26,-10.,eye.x+2.09,-2.)
				eaves=eye.y+1.96
			"souk":
				roof=Vector4(eye.x-1.99,-8.84,eye.x+1.99,-3.09)
				eaves=3.517
			"tea","souq","veranda","temple","ticket":
				roof=Vector4(eye.x-2.289,-9.819,eye.x+2.994,-2.157)
				eaves=maxf(.153,eye.y-1.916)+3.661
			"jetty","canopy":
				var w:float=1.36 if approach[0]=="jetty" else 1.85
				roof=Vector4(eye.x-1.19,eye.z-w,-5.28 if approach[0]=="jetty" else eye.x+1.91,eye.z+w)
				eaves=3.41
			"loge":
				if not (city.info.region in ["slv","ukr"] and not city.historic):
					roof=Vector4(eye.x-1.616,eye.z-3.111,city.sidewalk+.77,eye.z+3.631)
					eaves=eye.y+1.181
			"gazebo","awning":
				roof=Vector4(eye.x-3.118,eye.z-2.728,eye.x+4.051,eye.z+2.718)
				eaves=4.318 if approach[0]=="gazebo" else eye.y+1.394
			"passerelle","viaduct":
				roof=Vector4(-city.sidewalk,eye.z-2.03,city.sidewalk,eye.z+2.211)
				eaves=eye.y-2.267 if approach[0]=="viaduct" else eye.y+.987
	for surface in [rain,street]:
		if not surface:continue
		surface.set_shader_parameter("vault",vault)
		surface.set_shader_parameter("roof",roof)
		surface.set_shader_parameter("eaves",eaves)
	# The plume belongs to a shuttered block. Its root remains below
	# the roofs instead of hovering in the open harbour.
	var x:float=city.sidewalk+2.143+float(city.setback_m)*.537
	if not city.harbour and city.section not in ["line","sheds"]:x= -x
	var y:=9.1 if city.quarter in ["tower","slab","masonry"] else 3.137
	vapour=column(41,Vector3(x,y,-32.27),3)
	if liner and city.historic:
		port=liner
		funnel=column(19,Vector3.ZERO,4)


func column(count:int,at:Vector3,mode:int) -> MultiMeshInstance3D:
	var sprite:=QuadMesh.new()
	sprite.size=Vector2.ONE
	var mesh:=MultiMesh.new()
	mesh.transform_format=MultiMesh.TRANSFORM_3D
	mesh.use_custom_data=true
	mesh.mesh=sprite
	mesh.instance_count=count
	# Identity matrices plus seeded random values, allocated in one buffer.
	var values:=PackedFloat32Array()
	values.resize(count*16)
	for i in count:
		values[16*i]=1.
		values[16*i+5]=1.
		values[16*i+10]=1.
		for j in 4:values[16*i+12+j]=rng.randf()
	mesh.buffer=values
	var draw:=MultiMeshInstance3D.new()
	draw.multimesh=mesh
	draw.custom_aabb=AABB(Vector3(-36.,-4.,-49.),Vector3(72.,57.,117.))
	var style:=ShaderMaterial.new()
	style.shader=WEATHER
	style.set_shader_parameter("grain_tex",noise)
	style.set_shader_parameter("kind",mode)
	draw.material_override=style
	draw.position=at
	draw.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	draw.visible=false
	live.append(draw)
	add_child(draw)
	return draw


func sample(data:Dictionary,darkness:float) -> void:
	var dust:bool=data.weather=="dust"
	var snow:bool=data.weather=="snow"
	var wet:=smoothstep(.083,.814,data.wet)
	precipitation.visible=dust or wet>.013
	precipitation.material_override.set_shader_parameter("kind",2 if dust else (1 if snow else 0))
	precipitation.material_override.set_shader_parameter("strength",1. if dust else wet)
	precipitation.multimesh.visible_instance_count=32 if dust else -1
	var smoke:=smoothstep(.194,.742,data.loss)*(1.-smoothstep(.8,.998,data.loss))
	vapour.visible=smoke>.031
	vapour.material_override.set_shader_parameter("strength",smoke)
	if funnel:funnel.material_override.set_shader_parameter("strength",.88)
	for layer in live:
		layer.material_override.set_shader_parameter("darkness",darkness)
		layer.material_override.set_shader_parameter("wind",data.wind)


func animate(t:float) -> void:
	if is_instance_valid(port):
		funnel.visible=port.visible
		funnel.position=port.transform*Vector3(.0,16.022,-6.1)
	for layer in live:
		if layer.visible:layer.material_override.set_shader_parameter("clock",t)

