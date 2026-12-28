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
	wet.metallic_specular = .315
	wet.albedo_color = Color("bdb8b2") if who in ["cole","ellis"] else Color("d2c7bc")
	wet.roughness = .396
	eyes.material_override = wet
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
		loop(Vector3(0,.024,-.009),Vector3(.098,.0,.0),Vector3(.0,.153,-.002),.013,band,METAL,28,.0,PI)
		loop(Vector3(0,.029,-.009),Vector3(.097,.0,.0),Vector3(.0,.15,-.002),.004,GILT,METAL,24,.0,PI)
	for signum in [-1.,1.]:
		if single and signum<0.:continue
		var ear := Vector3(.078*signum,.011,-.008)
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
	roll(point,.009,.019,Color("724e3e"),METAL,12)
	for i in 19:
		var h := i*.003
		loop(point+Vector3(.0,-.022-h,-.014-h*.22),Vector3(.005,0,0),Vector3(0,.0,.005),.0011,Color("988071"),GLASS,7)
