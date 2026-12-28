extends ColorRect
## A studio-sized view of the real geography. Its owner may pass the
## last finished world. Programmes get only a place from the public file.
const AIR := preload("res://assets/shaders/station_sphere.gdshader")
const FIELD := preload("res://assets/station/surface.res")
const Conditions := preload("res://src/map/WorldConditions.gd")
var mat := ShaderMaterial.new()
var _longitude := .0
var _latitude := .0
var _origin := Vector3.ZERO
var _clock := .0
var _rate := .043

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mat.shader = AIR
	mat.set_shader_parameter("terrain",FIELD)
	mat.set_shader_parameter("hdr",1. if get_viewport().use_hdr_2d else .0)
	material = mat
	resized.connect(_fit)
	_fit()

func _fit() -> void:
	mat.set_shader_parameter("aspect",size.x/maxf(size.y,1.))

func configure() -> void:
	mat.set_shader_parameter("cloud",1. if GameState.settings.get("weather",true) else .0)

func station(edition:String,atlas:String,point:Vector2,world:SimState=null) -> void:
	var uv_file := "res://assets/map/world_hit_id.png"
	if atlas!="":
		var id := "res://assets/map/"+atlas+"/world_hit_id.png"
		if ResourceLoader.exists(id):uv_file=id
	mat.set_shader_parameter("regions",load(uv_file))
	var cells:=Image.create(256,1,false,Image.FORMAT_RGBA8)
	cells.fill(Color.BLACK)
	if world and world.status!="ongoing" and SimData.get_shared().era_id==edition:
		var data:=SimData.get_shared()
		for index in mini(255,data.regions.size()):
			var row:Dictionary=world.regions.get(data.region_by_index[index].id,{})
			if row.is_empty():continue
			var pop:=maxf(float(row.pop),1.)
			var loss:=(float(row.collapsed)+float(row.get("risen",0)))/pop
			var blackout:=Conditions.outage(float(row.get("eco_idx",1.)),loss,int(row.get("govt_stage",0))>=7)
			cells.set_pixel(index+1,0,Color(sqrt(clampf(float(row.active)/pop,.0,1.)),blackout,clampf(loss,.0,1.)))
	mat.set_shader_parameter("record",ImageTexture.create_from_image(cells))
	mat.set_shader_parameter("age",1. if edition=="e1919" else .0)
	configure()
	face(point)

func face(point:Vector2,mark:=false) -> void:
	var lat := deg_to_rad(82.5-point.y*139.)
	var lon := (point.x-.5)*TAU
	_latitude=clampf(lat,-1.11,1.11)
	_longitude=lon+(.075 if mark else .237)
	_clock=.0
	_origin=Vector3(cos(lat)*sin(lon),sin(lat),cos(lat)*cos(lon))
	_rate=.013 if mark else .043
	mat.set_shader_parameter("site",_origin)
	mat.set_shader_parameter("indicated",1. if mark else .0)
	advance(.0)

func advance(dt:float) -> void:
	_clock+=dt
	var direction:=Basis(Vector3.UP,_longitude+_clock*_rate)*Basis(Vector3.RIGHT,-_latitude)
	mat.set_shader_parameter("basis",direction)
	mat.set_shader_parameter("elapsed",_clock)

