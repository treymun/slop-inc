extends Node3D

const WEATHER:=preload("res://assets/shaders/street_weather.gdshader")
var precipitation: MultiMeshInstance3D
var vapour: MultiMeshInstance3D
var funnel: MultiMeshInstance3D
var live: Array[MultiMeshInstance3D]=[]
var noise: Texture2D
var rng:=RandomNumberGenerator.new()
var port: MeshInstance3D


func build(city,grain:Texture2D,liner:MeshInstance3D) -> void:
	noise=grain
	rng.seed=city.info.seed
	precipitation=column(3664 if city.fine else 1391,Vector3.ZERO,0)
	precipitation.material_override.set_shader_parameter("extent",city.sidewalk*2.271)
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

