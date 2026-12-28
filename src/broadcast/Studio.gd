extends Node3D
## A miniature physical set for each service. Build one stage and at most
## two people. Standby and the end of a transmission leave the chair vacant.
const Print := preload("res://src/ui/Print.gd")
const Performer := preload("res://src/broadcast/Presenter.gd")
const Press := preload("res://src/broadcast/PressRoom.gd")
const Cable := preload("res://src/broadcast/NetworkSet.gd")
const Stream := preload("res://src/broadcast/StreamRoom.gd")
const Mill := preload("res://src/broadcast/Furniture.gd")
const FINISH := preload("res://assets/shaders/studio_finish.gdshader")
const WORLD := preload("res://assets/shaders/network_globe.gdshader")
const AIR := preload("res://assets/station/surface.res")
var era := ""
var reader := Performer.new()
var camera := Camera3D.new()
var room := ShaderMaterial.new()
var environment := Environment.new()
var earth: MeshInstance3D
var lenses := []
var hands: Array[MeshInstance3D] = []
var wheels: Array[MeshInstance3D] = []
var clapper: MeshInstance3D
var _turn := .0
var _latitude := .0
var _focus := 1.
var _story: Dictionary
var _received := 1.
var _hours := 0
var _moving := true
var _lights := []
var _neon: Array[Label3D] = []
var _lights_on := 1.
var _tuning := 1.
var _phase := .0
var _pose: Vector3
var _towards: Vector3
var _angle := .0
var _camera_id := 0
var _picture := ""


func build(id: String, high: bool) -> void:
	era = id
	add_child(reader)
	add_child(camera)
	camera.near = .041
	camera.far = 15.
	room.shader = FINISH
	_environment(high)
	match id:
		"e1919": _press_room()
		"e2019": _news_switch()
		_: _stream()
	_clock()
	_moving = not GameState.settings.get("reduced_motion",false)
	room.set_shader_parameter("calm", 1. if _moving else .0)


func _environment(high: bool) -> void:
	var old := era == "e1919"
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("101317")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("dfc095") if old else (Color("a0b8ee") if era == "e2019" else Color("b1c2cd"))
	environment.ambient_light_energy = .292 if old else .275
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.tonemap_exposure = .996 if era == "e2019" else .904
	environment.glow_enabled = high and GameState.settings.get("bloom",true)
	environment.glow_intensity = .49*float(GameState.settings.get("bloom_strength",1.))
	environment.glow_bloom = .023
	environment.glow_hdr_threshold = 1.07
	environment.ssao_enabled = high
	environment.ssao_radius = .168
	environment.ssao_power = 1.17
	environment.ssao_intensity = 1.697
	environment.adjustment_enabled = true
	environment.adjustment_contrast = 1.035
	environment.adjustment_saturation = .914
	camera.environment = environment
	if high:
		var lens := CameraAttributesPractical.new()
		lens.dof_blur_far_enabled = true
		lens.dof_blur_far_distance = 1.82
		lens.dof_blur_far_transition = 1.6
		lens.dof_blur_amount = .033 if era == "e2019" else .049
		camera.attributes = lens


func _light(where: Vector3, tone: Color, energy: float, reach: float, aim := Vector3.ZERO, shadows := false) -> void:
	var lamp: Light3D
	if shadows:
		var source := SpotLight3D.new()
		source.spot_angle = 48.
		source.spot_angle_attenuation = .58
		source.spot_range = reach
		source.spot_attenuation = 1.58
		source.shadow_enabled = true
		source.shadow_bias = .047
		source.shadow_normal_bias = .86
		source.shadow_blur = 2.37
		source.light_size = .037
		lamp = source
	else:
		var bounce := OmniLight3D.new()
		bounce.omni_range = reach
		bounce.omni_attenuation = 1.34
		lamp = bounce
	add_child(lamp)
	lamp.position = where
	if shadows: lamp.look_at(aim)
	lamp.light_energy = energy
	lamp.light_color = tone
	lamp.light_specular = .033 if where.y < -.30 else (.615 if shadows else .38)
	_lights.append([lamp, energy])


func _install(group: Mill) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	item.mesh = group.finish(room)
	item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(item)
	for row in group.signboards:
		var letters := Label3D.new()
		letters.font = Print.font("title",era)
		letters.font_size = 92
		letters.pixel_size = float(row[2]) / 83.
		letters.text = row[0]
		letters.transform = row[1]
		letters.modulate = row[3]
		letters.outline_size = 0
		letters.shaded = not row[4]
		if row[4]: _neon.append(letters)
		letters.double_sided = false
		letters.render_priority = 2
		item.add_child(letters)
	return item


func _press_room() -> void:
	var frame := Press.new(774)
	frame.compose()
	_install(frame)
	for p in [Press.REEL, Press.REEL+Vector3(.307,-.105,0)]:
		var hub := Press.new()
		hub.spokes()
		var disk := _install(hub)
		disk.position = p+Vector3(0,0,.016)
		wheels.append(disk)
	var striker := Mill.new()
	striker.block(-.069,.0,.0,.137,.012,.018,Mill.GILT,Mill.METAL)
	striker.post(-.127,.0,.0,.017,.013,Mill.CARBON,Mill.METAL)
	clapper = _install(striker)
	clapper.position = Press.WIRE+Vector3(.068,.026,.011)
	_light(Vector3(-.58,.367,.646),Color("ffdfab"),.84,2.05,Vector3(.017,-.036,.0),true)
	_light(Vector3(.391,-.01,.537),Color("f7c8a1"),.102,1.15)
	_light(Vector3(.354,.324,-.387),Color("98c3d1"),.992,1.22)
	_light(Vector3(-.447,-.135,.236),Color("ffae5e"),.112,.481)
	_light(Vector3(-.378,.103,-1.251),Color("ffbe76"),.83,1.52)
	lenses = [
		[Vector3(.37,.021,1.476),Vector3(-.022,-.106,.043),24.31],
		[Vector3(-.415,.021,1.652),Vector3(.102,-.129,.014),26.14],
		[Vector3(.172,.372,1.356),Vector3(.062,-.184,.027),32.64],
	]

func _news_switch() -> void:
	var frame := Cable.new(790)
	frame.compose()
	_install(frame)
	earth = MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = .373
	sphere.height = .746
	sphere.radial_segments = 64
	sphere.rings = 26
	earth.mesh = sphere
	earth.position = Cable.SPHERE
	earth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := ShaderMaterial.new()
	paint.shader = WORLD
	paint.set_shader_parameter("surface",AIR)
	earth.material_override = paint
	add_child(earth)
	_light(Vector3(-.567,.412,.874),Color("ffeadd"),.967,2.03, Vector3(0,-.14,.032),true)
	_light(Vector3(.823,.146,.462),Color("e2eeff"),.422,1.66)
	_light(Vector3(.384,.473,-.431),Color("93bbff"),.865,1.25)
	_light(Vector3(-.186,.043,-.769),Color("5a84fc"),1.44,1.34)
	_light(Vector3(-.287,-.311,.511),Color("89b3ff"),.145,.611)
	lenses = [
		[Vector3(.0,-.017,1.721),Vector3(-.012,-.105,.0),22.82],
		[Vector3(.071,.022,1.591),Vector3(.016,-.093,.033),23.45],
		[Vector3(.277,.316,1.721),Vector3(.0,-.18,.0),30.58]
	]


func _stream() -> void:
	var frame := Stream.new(909)
	frame.compose()
	_install(frame)
	_light(Vector3(.477,.298,.732),Color("ffe8d8"),.747,1.81,Vector3(.0,-.061,.02),true)
	_light(Vector3(-.441,.034,.321),Color("7bcbff"),.138,.926)
	_light(Vector3(-.166,.475,-.31),Color("fa845c"),.703,1.3)
	_light(Vector3(.712,-.054,-.679),Color("ffb158"),.682,1.33)
	_light(Vector3(-.758,.06,-.637),Color("3ecbc5"),.498,1.01)
	lenses = [
		[Vector3(.122,.061,1.082),Vector3(.017,-.102,.017),31.038],
		[Vector3(-.267,.081,1.168),Vector3(.064,-.106,.0),33.76],
		[Vector3(.408,.255,1.328),Vector3(-.023,-.166,.046),35.064]
	]


func _clock() -> void:
	if earth: return
	var anchor := Press.CLOCK if era == "e1919" else Stream.CLOCK
	var radius := .215 if era=="e1919" else .111
	for i in 3:
		var hand := Mill.new()
		var reach := float([.497,.762,.789][i])
		var w := float([.064,.041,.017][i])
		hand.block(.0,reach*.414*radius,.0,radius*w,reach*1.164*radius,.005,Mill.MARK if i ==2 else Mill.HIDE)
		var needle := _install(hand)
		needle.position = anchor + Vector3(0,0,.045+i*.005)
		hands.append(needle)


func _earth_focus(id: String) -> void:
	var sd := SimData.get_shared()
	var site: Array = sd.region_by_id.get(id,{}).get("uv_center",[])
	var valid := site.size() == 2
	var lon := (float(site[0])-.5)*TAU if valid else -.34
	var lat := deg_to_rad(82.5-float(site[1])*139.) if valid else .387
	var paint := earth.material_override as ShaderMaterial
	paint.set_shader_parameter("point",Vector3(cos(lat)*sin(lon),sin(lat),cos(lat)*cos(lon)))
	paint.set_shader_parameter("marked",1.0 if valid else .0)
	_turn = -lon
	_latitude = lat


func _power(p: float) -> void:
	for signpost in _neon:
		signpost.visible = p > .26
	for l in _lights:
		# Compensate the studio key for the relief presenter. Keep the
		# monitor wall and the globe on the independent programme supply.
		var gain := 1.
		if reader.visible and reader._name == "cole":
			gain = 1.76 if l[0] is SpotLight3D else 1.26
		l[0].light_energy = l[1] * p * gain
	room.set_shader_parameter("light",p * (.614 if era == "e2019" else 1.))
	if earth:
		earth.material_override.set_shader_parameter("power",p)
	_lights_on = p


func page(item: Dictionary, guide: Dictionary, index: int) -> void:
	_story = item
	_hours = str(guide.now.time).get_slice(":",0).to_int()
	_picture = item.role
	_phase = absi(hash(str(item.id)+item.role+str(index))) % 3701 * .00217
	_received = float(item.signal.get("quality",1.)) if item.archive else float(guide.quality)
	_tuning = 1.
	if item.role == "standby":
		_received = float(guide.quality)
	if item.role == "signoff":
		_received = .0
		_tuning = .023 if guide.silent else .18
	var accent := Color("fa4236") if item.urgent else (Color("ef973a") if era=="e1919" else Color("71efca"))
	var night := .3 if _hours >= 8 and _hours < 16 else 1.
	room.set_shader_parameter("accent",accent)
	room.set_shader_parameter("signal",_received)
	room.set_shader_parameter("night",night)
	reader.dress(item.host)
	if earth:_earth_focus(item.region_id)
	_camera_id = 2 if item.role in ["signoff","standby"] else (1 if item.second or item.interrupt else 0)
	if index>0 and (index%4==3 or item.returning) and not item.second: _camera_id=2
	_pose = lenses[_camera_id][0]
	_towards = lenses[_camera_id][1]
	_angle = lenses[_camera_id][2]
	_focus = _pose.distance_to(Vector3.ZERO)
	if camera.attributes is CameraAttributesPractical:
		camera.attributes.dof_blur_far_distance = _focus+.122
	_power(_tuning*(.64+.36*_received))

## No timers or uninterruptible tweens. The programme transport can freeze
## every practical in the room, even during breaking news.
func expose(clock: float, key: String, audio: float, away: bool) -> void:
	var motion := 1. if _moving else .0
	var t := clock*motion
	var move := sin(t*.19 + _phase*.72)*motion
	var dolly := .043 if _camera_id != 2 else .094
	camera.position = _pose + Vector3(.019*move,sin(.32*t)*.004,-dolly*move)
	# Leave room for the full station ident in the narrow inset beside
	# a recording. Re-evaluate after enlarging or restoring the picture.
	var port := get_viewport() as SubViewport
	var inset := era == "e2019" and _camera_id != 2 and port and port.size.x*4 < port.size.y*5
	camera.look_at(_towards + (Vector3(-.132,-.042,0) if inset else Vector3.ZERO))
	camera.fov = _angle * (1.196 if inset else 1.)
	camera.rotation.z = -.014 if era == "modern" else .0
	reader.play(clock,key,audio,camera.position,1.-_received,away,not _moving,_phase)
	room.set_shader_parameter("time",t)
	if earth:
		earth.basis = Basis(Vector3.RIGHT,_latitude)*Basis(Vector3.UP,_turn+.093*move)
	if clapper:
		clapper.rotation.z = (.037+.07*maxf(.0,sin(31.*t))) * motion
		wheels[0].rotation.z = -.93*t
		wheels[1].rotation.z = -1.13*t+.316
	if not hands.is_empty():
		hands[0].rotation.z = -_hours*TAU/12.
		hands[1].rotation.z = -t*TAU/3600.
		hands[2].rotation.z = -floor(t)*TAU/60.
