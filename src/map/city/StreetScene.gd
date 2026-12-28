extends Node3D

const Streets := preload("res://src/map/city/Streets.gd")
const Movement := preload("res://src/map/city/StreetTraffic.gd")
var traffic := Movement.new()
const Weather := preload("res://src/map/city/Weather.gd")
var air := Weather.new()
const SURFACE := preload("res://assets/shaders/street_surface.gdshader")
var material := ShaderMaterial.new()
var environment := Environment.new()
var camera := Camera3D.new()
var key := DirectionalLight3D.new()
var sky := ShaderMaterial.new()
var place: Dictionary
var weather: Dictionary
var lines := []
var lights := []
var level := 2
var angle := 0
var running := true
var clock := 0.
var signal_delay := 0.
var objects := 0
var triangles := 0
var scene_active := false
var clock_hands := []
var lanterns := []
var signs := []
static var _grain: Texture2D


func build(address: Dictionary, high: int, view: Dictionary, scenery: Streets = null) -> void:
	place=address
	# Complete, time-aligned signals and traffic in each quarter.
	# Noon in one city need not be the start of every red sequence.
	signal_delay=.0 if address.architecture in ["berlin","tokyo"] else fposmod(1.613*float(address.plan[0])+float(address.plan[1])*3.37,25.)
	level=high
	name="Street"
	material.shader=SURFACE
	if not _grain:
		var noise:=FastNoiseLite.new()
		noise.seed=80441
		noise.frequency=.041
		var map:=noise.get_seamless_image(256,256,false,false,.19)
		map.generate_mipmaps()
		_grain=ImageTexture.create_from_image(map)
	material.set_shader_parameter("grain_tex",_grain)
	sky.shader = preload("res://assets/shaders/street_sky.gdshader")
	sky.set_shader_parameter("grain_tex",material.get_shader_parameter("grain_tex"))
	var env:=WorldEnvironment.new()
	env.environment=environment
	environment.sky=Sky.new()
	environment.sky.radiance_size=Sky.RADIANCE_SIZE_64
	environment.sky.process_mode=Sky.PROCESS_MODE_INCREMENTAL
	environment.sky.sky_material=sky
	environment.background_mode=Environment.BG_SKY
	environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	environment.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode=Environment.TONE_MAPPER_ACES
	environment.adjustment_enabled=level>=1
	environment.adjustment_contrast=1.068
	environment.adjustment_saturation=1.057
	environment.fog_enabled=true
	environment.fog_sky_affect=.041
	environment.fog_sun_scatter=.144
	environment.glow_enabled=level>=1 and bool(GameState.settings.get("bloom",true))
	environment.glow_intensity=.608*clampf(float(GameState.settings.get("bloom_strength",1.)),.0,1.42)
	environment.glow_bloom=.047
	environment.glow_hdr_threshold=1.224
	environment.ssao_enabled=level>=2
	environment.ssao_radius=1.48
	environment.ssao_intensity=1.49
	add_child(env)
	key.shadow_enabled=level>=1
	key.directional_shadow_max_distance=76. if level>=2 else 41.
	key.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	key.shadow_normal_bias=1.046
	key.shadow_bias=.051
	key.rotation_degrees=Vector3(-31.,-51.,0.)
	add_child(key)
	add_child(camera)
	camera.current=true
	camera.near=.17
	camera.far=384.
	var city:=scenery
	if not city:
		city=Streets.new()
		city.compose(place,level>0)
	install(city)
	add_child(traffic)
	traffic.build(city,material,level)
	add_child(air)
	air.build(city,material.get_shader_parameter("grain_tex"),traffic.steamer,material)
	material.set_shader_parameter("highway",city.boulevard)
	if city.hall:
		var pivot:=Node3D.new()
		add_child(pivot)
		pivot.transform=city.clock_base
		for k in 2:
			var pointer:=Streets.new()
			pointer.block(0.,.326 if k else .217,.02*k,.053,.8 if k else .59,.047,Color("241f1e"))
			clock_hands.append(install(pointer,pivot))
		for i in 4:
			var spot:=OmniLight3D.new()
			spot.position=Vector3(city.sidewalk-1.404,3.078,7.55+(i-1.5)*4.694)
			spot.light_color=Color("ffd48d")
			spot.omni_range=5.463
			add_child(spot)
			lights.append(spot)
	for entry in city.lamp_points:
		if entry[0].z<(-34. if level>0 else -13.):continue
		var street:=OmniLight3D.new()
		add_child(street)
		street.position=entry[0]
		street.omni_range=9.71
		street.light_color=Color("ffc78b")
		lanterns.append([street,entry[1]])
	for entry in city.lamps_neon:
		var neon:=OmniLight3D.new()
		add_child(neon)
		neon.position=entry[0]
		neon.light_color=entry[1]
		neon.omni_range=7.56
		signs.append([neon,entry[2]])
	camera_view(0)
	refresh(view)
	scene_active=true


func install(block, parent: Node = null) -> MeshInstance3D:
	var item:=MeshInstance3D.new()
	item.mesh=block.finish(material)
	triangles+=int(block.indices.size()/3)
	objects+=1
	if not parent:parent=self
	parent.add_child(item)
	for board in block.signboards:
		var letters:=Label3D.new()
		letters.font=ThemeFactory.font_display_bold()
		letters.font_size=64
		letters.pixel_size=float(board[2])/48.
		letters.text=board[0]
		letters.transform=board[1]
		letters.outline_size=0
		letters.modulate=board[3]
		letters.shaded=not board[4]
		letters.double_sided=false
		parent.add_child(letters)
		lines.append([letters,board[3],board[4],board[5]])
	return item


func camera_view(which: int) -> void:
	angle=which
	var approach:=preload("res://src/map/city/Approaches.gd").view(place)
	var axis:=which
	# If the first lens already looks across the port, preserve a
	# street-axis view on the second camera instead of repeating it.
	if which==1 and preload("res://src/map/city/Approaches.gd").use_street_axis(approach):
		axis=0
	var at:=Vector3(-4.324,5.491,21.028)
	var target:=Vector3(3.357,5.769,-8.023)
	var fov:=47.322
	if axis==1:
		at=Vector3(-4.073,4.386,10.133)
		target=Vector3(7.224,3.488,6.817)
		fov=46.1
	if place.architecture=="tokyo":
		at=Vector3(-1.814,4.313,11.161) if axis==0 else Vector3(2.964,2.128,1.774)
		target=Vector3(.281,4.764,-11.341) if axis==0 else Vector3(-1.288,4.667,-19.411)
		fov=48.4 if axis==0 else 38.4
	if place.water:
		var step:float=place.plan[1]
		var berth:String=place.plan[2]
		var elevated:bool=berth in ["terraces","reefs","bulk","seawall","lighters"]
		if axis==0:
			# Sight lines vary with the shape of the quay so that the
			# landing and the opposite shore don't hide one another.
			at=Vector3(.41+step*.27,4.62+.18*step,17.71)
			target=Vector3(-3.49,4.171,-6.93)
			fov=51.2
			if elevated:
				at=Vector3(2.881,6.366+.34*step,16.591+.61*step)
				target=Vector3(-4.874,3.381,-5.746)
				fov=53.9
			elif berth in ["sand","fingers","slips"]:
				at=Vector3(-.611+step*.317,3.694+step*.081,15.747+step*.611)
				target=Vector3(-1.664,4.483,-4.393)
				fov=55.2
			elif berth in ["steps","lace"]:
				at=Vector3(2.317,4.148+step*.46,13.399)
				target=Vector3(-3.487,3.759,-5.477)
				fov=54.8
			if place.landmark in ["cn","auckland","salvo","shard","pearl","sugarloaf","lotus"]:
				target.y+=1.803
				at.z+=.78
		else:
			# A quay seen from the promenade. Face the port diagonally to
			# include the moored vessel and a slice of the working street.
			at=Vector3(minf(4.417,float(place.plan[0])-.69),3.685 if elevated else 3.296,4.127+.644*step)
			target=Vector3(-8.366,3.923 if elevated else 3.33,-6.178)
			fov=52.1 if place.architecture!="swahili" else 58.7
			if berth in ["seawall","slips","lace"]:
				at.z=2.986
				target=Vector3(-6.956,3.381,-5.38)
				fov=58.63
	elif place.architecture not in ["berlin","tokyo"]:
		var row:String=place.plan[2]
		var curb:float=place.plan[0]*(.9 if place.archive else 1.)
		var bay:float=place.plan[1]
		var rise:int=place.plan[5]
		var narrow:=row in ["covered","bazaar","mews","courtyard"]
		var high:=row in ["axial","median","sunken","mall","banks"]
		if axis==0:
			at=Vector3(-curb*.692,4.22+rise*.358,14.881+.267*bay)
			target=Vector3(3.97,4.626,-11.386)
			fov=51.34
			if high:
				at=Vector3(-curb*.683,5.296+rise*.52,17.278+bay*.313)
				target=Vector3(2.391,4.437,-9.846)
				fov=49.37
			elif narrow:
				at=Vector3(-curb*.573,3.613+.14*bay,11.74+bay*.481)
				target=Vector3(2.291,3.81,-9.277)
				fov=55.87
			elif row=="line":
				at=Vector3(-.671*curb,4.172 if rise<2 else 5.233,14.244 if rise<1 else 16.011)
				target=Vector3(1.831,4.37 if rise<2 else 4.724,-11.324)
				fov=52.47 if rise>0 else 49.1
			if place.layout=="steps":
				at.y+=.56
				target.y+=1.51
			if place.layout=="square":
				at.z+=1.871
				at.x-=.66
				target.x+=1.178
			if place.landmark in ["eiffel","woolworth","empire","shard","petronas","burj","taipei","milad","minato","kingdom"]:
				target.y+=1.711
		else:
			at=Vector3(-.457*curb,2.774+rise*.459,1.161+.527*bay)
			target=Vector3(curb+2.253,3.156+rise*.362,-4.163)
			fov=53.76
			if place.layout=="steps":target.y+=1.687
			if narrow or place.layout=="market":
				at.z=1.766
				at.x=-.377*curb
				fov=61.17
			if place.layout=="square" or high:
				target=Vector3(curb+2.817,3.978,-5.071)
				fov=47.467
	# A television field camera sees both the feed point and the street.
	if axis==0 and place.broadcast:
		at.y+=.57
		at.z+=1.21
		if place.water:
			at.x-=.971
			target.x+=.49
		elif place.architecture not in ["tokyo","berlin"]:
			at.x+=.891
			target.x-=2.397
		fov+=1.67
	elif axis==0 and place.archive and place.architecture not in ["tokyo","berlin"]:
		at.y-=.36
		at.x+=.387
		target.x-=.48
	if place.layout=="rail" and not place.architecture in ["tokyo","berlin"]:
		at.y=maxf(at.y,4.791)
	if not approach.is_empty():
		if which==0:
			at=approach[1]
			target=approach[2]
			fov=approach[3]
		elif approach[0] in ["passerelle","viaduct"]:
			at=Vector3(-4.171,3.231,7.348)
			target=Vector3(2.871,4.747,-10.417)
			fov=58.438
	if which==1:
		var alternate:=preload("res://src/map/city/Approaches.gd").reverse(place)
		if not alternate.is_empty():
			at=alternate[0]
			target=alternate[1]
			fov=alternate[2]
	# The collector on a passing trolley reaches above its passenger
	# windows. Do not position a camera in the swept wire envelope.
	if place.layout=="rail" and not place.architecture in ["tokyo","berlin"]:
		var track:float=2.11 if place.left else -2.11
		if absf(at.x-track)<1.724 and at.y<5.871:
			if axis==1:
				at.x=.107*signf(track)
			else:
				at.y=6.647
				if absf(at.z-12.16)<3.346:at.z=16.281
	camera.fov=fov
	camera.position=at
	camera.look_at(target)


func refresh(data: Dictionary) -> void:
	weather=data
	traffic.boarding(data)
	environment.glow_enabled=level>=1 and bool(GameState.settings.get("bloom",true))
	environment.glow_intensity=.608*clampf(float(GameState.settings.get("bloom_strength",1.)),.0,1.42)
	var sun: float=weather.sun
	var day:=smoothstep(-.27,.334,sun)
	var night:=1.-smoothstep(-.174,.23,sun)
	var twilight:=smoothstep(-.43,-.031,sun)*(1.-smoothstep(.039,.46,sun))
	var cloud: float=weather.cloud
	var warm:=Color("ff9860") if not place.archive else Color("e39951")
	var dawn:=Color("acbac7").lerp(warm,.86*twilight)
	var backdrop:=Color("233343").lerp(dawn,day)
	var horizon:=backdrop.lerp(Color("8a999b"),cloud*.31)
	if weather.weather=="dust":horizon=horizon.lerp(Color("b58159"),.451)
	var atmospheric:=Color("354962").lerp(Color("4271a6"),day)
	var zenith:=atmospheric.lerp(Color("84888b"),cloud*.61).srgb_to_linear()
	var hz:=horizon.srgb_to_linear()
	sky.set_shader_parameter("horizon",Vector3(hz.r,hz.g,hz.b))
	sky.set_shader_parameter("zenith",Vector3(zenith.r,zenith.g,zenith.b))
	sky.set_shader_parameter("daylight",day)
	sky.set_shader_parameter("hour",weather.solar_hour)
	sky.set_shader_parameter("mist",twilight)
	sky.set_shader_parameter("cover",cloud)
	sky.set_shader_parameter("direction",Vector2(place.plan[0]*.416,place.plan[1]*.358))
	environment.ambient_light_color=Color("96bcf4").lerp(Color("a6c3e1"),day)
	environment.ambient_light_energy=.159+day*.311+day*.173*cloud
	environment.background_energy_multiplier=.347+day*.669
	environment.fog_light_color=horizon
	environment.fog_light_energy=.283+day*.334
	environment.fog_density=.00368+.00353*cloud+.0071*float(weather.wet)
	environment.fog_height=1.674
	environment.fog_height_density=.021
	environment.tonemap_exposure=.797+.463*night
	environment.adjustment_contrast=1.053-.047*night
	environment.adjustment_saturation=1.064-.103*cloud-.031*night
	key.light_color=Color("95bef1").lerp(Color("ffecd3"),day).lerp(warm,twilight*.671)
	key.light_energy=.263+day*2.332*(1.-cloud*.776)
	# Different street axes are given a different bearing against the
	# same local sun. This lights both the upper stories and the road.
	var reverse:bool=place.plan[2] in ["terraces","fingers","gates","sunken","basin","covered","cliff","axial"]
	var yaw:float=-29.-place.plan[1]*3.641+31.*sin(weather.solar_hour*PI/12.)
	if reverse:yaw=-yaw
	key.rotation_degrees=Vector3(-9.2-absf(sun)*27.6,yaw,.0)
	var water_tone:=Color("295454")
	if place.frigid:water_tone=Color("203b4b")
	elif place.layout in ["river","canal"]:water_tone=Color("384539") if place.warm or place.terrain=="delta" else Color("293e48")
	elif place.layout=="lake":water_tone=Color("264747")
	elif place.palms:water_tone=Color("1b6269") if place.plan[2] in ["sand","reefs"] else Color("254f60")
	else:water_tone=Color("284151")
	var water:=water_tone.srgb_to_linear()
	material.set_shader_parameter("watercolour",Vector3(water.r,water.g,water.b))
	material.set_shader_parameter("estuary",float(place.layout in ["river","canal","lake"]))
	material.set_shader_parameter("far_shore",preload("res://src/map/city/DistrictPlan.gd").waterfront_extent(place.layout,place.plan))
	for i in lights.size():
		lights[i].light_energy=(1.29+night*3.16) if weather.powered else 0.
	for lamp in lanterns:
		lamp[0].light_energy=night*11.6*smoothstep(.0,.091,weather.grid-lamp[1])
	for lamp in signs:
		var powered:=float(weather.powered) if lamp[1]<.0 else smoothstep(.0,.091,weather.grid-lamp[1])
		lamp[0].light_energy=(.41+night*6.441)*powered
	for k in clock_hands.size():
		clock_hands[k].rotation.z=-TAU*(weather.solar_hour if k else weather.solar_hour/12.)
	for board in lines:
		var tint: Color=board[1]
		var lit: bool=board[2] and (weather.powered if board[3] else weather.grid>.37)
		board[0].modulate=tint*(1.+night*.751 if lit else .317)
	running=not bool(GameState.settings.get("reduced_motion",false))
	var flashing:=running and not bool(GameState.settings.get("reduce_flashing",false))
	air.sample(data,night)
	var parameters := {"darkness":night,"grid":weather.grid,"wet":weather.wet,"snow":weather.snow,
		"closures":maxf(weather.loss,(1.-weather.activity)*.69),
		"wind":weather.wind,"activity":weather.activity,"distress":weather.emergency,"emptiness":weather.loss,
		"restricted":float(not weather.open),"service_power":float(weather.powered),
		"dusk":Vector3(backdrop.r,backdrop.g,backdrop.b),"vapour":Vector3(horizon.r,horizon.g,horizon.b),
		"heritage":float(place.archive),"movement":float(running),"cadence":float(flashing)}
	for entry in parameters:
		material.set_shader_parameter(entry,parameters[entry])


func animate(dt: float) -> void:
	if running:
		if floori((clock+dt)*3.)!=floori(clock*3.):
			sky.set_shader_parameter("current",clock*(.26+weather.wind))
		clock+=dt
	material.set_shader_parameter("clock",clock+signal_delay)
	traffic.play(clock+signal_delay)
	air.animate(clock)

