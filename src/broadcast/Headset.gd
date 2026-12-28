extends "res://src/broadcast/Furniture.gd"

const MILL := preload("res://assets/shaders/studio_finish.gdshader")
const FIBRES := preload("res://assets/shaders/broadcast_hair.gdshader")
const CUTS := {
	"park":["36292a","513127"],
	"hart":["482f26","4b3224"],
	"bell":["857970","6c5744"],
	"ellis":["693c28","6d4a36"],
	"morgan":["462a22","553528"],
	"cole":["211819","271e1d"]
}


func fit(who: String, bone: Node3D, eye: Vector3) -> void:
	var eyes: MeshInstance3D = bone.get_node("iris")
	var wet := eyes.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	wet.metallic_specular = .404
	wet.albedo_color = Color("c5bab9") if who in ["cole","ellis","hart"] else Color("dbd0c5")
	wet.roughness = .318
	eyes.material_override = wet
	# The white key and the return monitor both shine directly into
	# the mouth. Keep the interior in shadow and soften the lash fringe.
	var tongue: MeshInstance3D = bone.get_node("tongue")
	var mouth := tongue.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	mouth.albedo_color *= Color("9f8d88")
	mouth.roughness = .782
	tongue.material_override = mouth
	var lashes: MeshInstance3D = bone.get_node("lashes")
	var edge := lashes.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	edge.alpha_scissor_threshold = .373 if who in ["hart","bell","ellis"] else .342
	edge.albedo_color = Color("917065") if who == "bell" else Color("6c5141")
	lashes.material_override = edge
	for i in 2:
		var part: MeshInstance3D = bone.get_node("hair" if i == 0 else "brow")
		var surface := ShaderMaterial.new()
		surface.shader = FIBRES
		surface.set_shader_parameter("sheet",part.mesh.surface_get_material(0).albedo_texture)
		surface.set_shader_parameter("color",Color(CUTS[who][i]))
		surface.set_shader_parameter("brows",float(i))
		surface.set_shader_parameter("opacity",.285 if i==0 else (.345 if who in ["ellis","cole","hart"] else .198))
		part.material_override = surface
	match who:
		"bell": glasses(eye)
		"ellis": monitor_headphones()
		"park": earrings()
		"hart": clip()
		"morgan": monitor_headphones(true)
		"cole": earpiece()
	if not vertices.is_empty():
		var material := ShaderMaterial.new()
		material.shader = MILL
		material.set_shader_parameter("light",.71)
		var equipment := MeshInstance3D.new()
		equipment.mesh = finish(material)
		equipment.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bone.add_child(equipment)


func glasses(eyes: Vector3) -> void:
	var centre := Vector3(0,eyes.y-.012,eyes.z+.038)
	for signum in [-1.,1.]:
		var bridge := centre + Vector3(signum*.031,.0,.0)
		loop(bridge,Vector3(.025,0,-signum*.0037),Vector3(0,.022,.0),.0023,GILT,METAL,27)
		var link := bridge + Vector3(signum*.025,0,-.0037)
		bar(link,link+Vector3(signum*.01,.0,-.001),.003,GILT,METAL)
		var ear := Vector3(.081*signum,.043,-.007)
		bar(link+Vector3(.01*signum,.0,-.001),ear,.0028,Color("755442"),METAL)
		tube(ear,ear+Vector3(.0,-.027,-.019),.003,HIDE,METAL)
		roll(link,.0035,.003,GILT,METAL,8)
	loop(centre+Vector3(0,.002,.009),Vector3(.009,0,0),Vector3(0,.007,0),.0029,GILT,METAL,13,.0,PI)


func clip() -> void:
	var joint := Vector3(.079,.012,.0)
	tube(joint,joint+Vector3(.012,.0,-.001),.013,HIDE,METAL,14)
	loop(joint+Vector3(.005,-.008,-.001),Vector3(.0,.0,.023),Vector3(.0,.039,0),.0038,HIDE,METAL,24,.0,3.9)
	cable([joint+Vector3(.01,0,0),joint+Vector3(.004,-.044,-.029),Vector3(.061,-.113,-.043)],.003,HIDE)


func monitor_headphones(single := false) -> void:
	var band := Color("2f3739")
	var pad := Color("202428")
	if not single:
		loop(Vector3(0,.024,-.009),Vector3(.096,.0,.0),Vector3(.0,.139,-.002),.013,band,METAL,32,.0,PI)
		loop(Vector3(0,.027,-.009),Vector3(.096,.0,.0),Vector3(.0,.141,-.002),.0038,GILT,METAL,32,.0,PI)
		loop(Vector3(0,.019,-.009),Vector3(.089,.0,.0),Vector3(.0,.138,-.002),.017,pad,0,25,.74,PI-1.48)
	for signum in [-1.,1.]:
		if single and signum<0.:continue
		var ear := Vector3((.066 if single else .073)*signum,.011,-.008)
		var out := Vector3.RIGHT*float(signum)
		var scale := .511 if single else 1.0
		tube(ear,ear+out*.022,.042*scale,pad,0,28)
		tube(ear+out*.021,ear+out*.04,.039*scale,band,METAL,28,.027*scale)
		tube(ear+out*.033,ear+out*.035,.034*scale,STEEL,METAL,28)
		tube(ear+out*.04,ear+out*.043,.021*scale,HIDE,GLASS,28)
		tube(ear+out*.043,ear+out*.045,.009*scale,GILT if signum<0 else SEA,METAL,20)
		if signum>0:
			cable([ear+out*.024,ear+out*.028+Vector3(0,-.045,0),Vector3(.102,-.08,-.018),Vector3(.064,-.173,-.035)],.0041,band)


func earrings() -> void:
	for signum in [-1.,1.]:
		var position := Vector3(.076*signum,-.021,.016)
		roll(position,.0048,.006,CREAM,GLASS,11)
		tube(position,position+Vector3(.0,-.015,.0),.0013,GILT,METAL)
		roll(position+Vector3(0,-.017,.0),.0048,.007,GILT,METAL,8)


func earpiece() -> void:
	var point := Vector3(-.079,.009,-.009)
	roll(point,.009,.019,Color("724e3e"),0,12)
	# One continuous quiet lead from the ear to the back of his collar.
	# Separate metallic rings used to catch a distracting white reflection.
	var line := PackedVector3Array([point,point+Vector3(-.004,-.009,-.014)])
	for i in 86:
		var h := i/85.
		var center := point+Vector3(-.004+.02*h*h,-.016-.057*h,-.017-.018*h)
		line.append(center+.0039*Vector3(cos(h*TAU*11.),0,sin(h*TAU*11.)))
	line.append(Vector3(-.052,-.078,-.043))
	line.append(Vector3(-.024,-.177,-.043))
	cable(line,.00187,Color("60463a"))
