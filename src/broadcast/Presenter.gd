extends Node3D
## The studio director owns the clock. Pose at an absolute time so a held
## return, a pause, or a move to another camera has no effect on a performance.
const DATA := "res://data/events/station_beats.json"
const Library := preload("res://src/broadcast/StudioLibrary.gd")
const CLOTH := preload("res://assets/shaders/studio_fabric.gdshader")
const SHIRTS := {
	"park":["7e253c","451427",1],
	"ellis":["30524a","bd9268",2],
	"morgan":["1d3252","809495",3],
}
const COMPLEXION := {
	"park":"d6c1b8", "ellis":"dfd0c6", "bell":"ebd6c8", "hart":"e1ddd3",
	"morgan":"e1c8bb", "cole":"fff0e6"
}
const NAMES := {
	"E. Hart":"hart", "M. Bell":"bell", "Nina Park":"park",
	"Ravi Cole":"cole", "Jo Ellis":"ellis", "Dee Morgan":"morgan"
}
const BEATS := ["Part","Round","Wide","Press","Stress"]
const GLANCE := {
	"hart": [1.85, .35, -.091, 1.04], "bell": [2.61, .47, .04, .81],
	"park":[3.74, .46, .13, .96], "cole":[1.51, .35, -.07, .87],
	"ellis":[2.17, .67, -.21, 1.16], "morgan":[1.56, .55, .18, 1.05]
}
static var _book: Dictionary = {}
var library := Library.new()
var _body: Node3D
var _head: Node3D
var _neck: ShaderMaterial
var _name := ""
var _angle := .0
var _eye: Vector3
var _parts: Array[MeshInstance3D] = []
var _params: Array = []
var _key := ""
var _pattern: Array = []
var _voice := {}


static func take(key: String) -> Array:
	if _book.is_empty():
		_book = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _book.get(key, [])


func dress(speaker: String) -> void:
	var next := str(NAMES.get(speaker,""))
	visible = not next.is_empty()
	if not visible or _name == next: return
	_name = next
	_parts.clear()
	_params.clear()
	if _body:
		_body.free()
	var source := library.model(next)
	_body = source.instantiate() as Node3D
	add_child(_body)
	_head = _body.get_node("Head")
	_angle = _body.get_meta("lead")
	_eye = _body.get_meta("eye")
	preload("res://src/broadcast/Headset.gd").new().fit(_name,_head,_eye)
	var skin: MeshInstance3D = _body.get_node("skin")
	_neck = skin.mesh.surface_get_material(0).duplicate() as ShaderMaterial
	_neck.set_shader_parameter("warmth",Color(COMPLEXION[_name]))
	if _name == "cole":
		_neck.set_shader_parameter("fill", .243)
	if _name in ["park","ellis"]:
		_neck.set_shader_parameter("hem", .169 if _name=="park" else .187)
		_neck.set_shader_parameter("underlay", Color("e9dbbc") if _name=="park" else Color("151f24"))
	skin.material_override = _neck
	if SHIRTS.has(_name):
		var shirt := ShaderMaterial.new()
		shirt.shader = CLOTH
		shirt.set_shader_parameter("cloth",Color(SHIRTS[_name][0]))
		shirt.set_shader_parameter("accent",Color(SHIRTS[_name][1]))
		shirt.set_shader_parameter("cut",SHIRTS[_name][2])
		_body.get_node("suit").material_override = shirt
	for part in _body.find_children("*","MeshInstance3D",true,false):
		var ids := PackedStringArray()
		for i in part.get_blend_shape_count():
			ids.append(str(part.mesh.get_blend_shape_name(i)))
		if not ids.is_empty():
			_parts.append(part)
			_params.append(ids)


func _rhythm(at: float) -> void:
	_voice.clear()
	if _pattern.is_empty() or at < .0: return
	var t := at * 30.
	var f := floori(t)
	var k := f * BEATS.size()
	var later := k + BEATS.size()
	if later + BEATS.size() > _pattern.size(): return
	for i in BEATS.size():
		_voice[BEATS[i]] = lerpf(_pattern[k+i], _pattern[later+i], t-f)*.01


func _pulse(t: float, start: float, width: float, sharp: float) -> float:
	return smoothstep(start-sharp,start,t) * (1.-smoothstep(start+width,start+width+sharp,t))


func play(t: float, spoken: String, sample_time: float, camera: Vector3, fatigue: float, withdrawn: bool, quiet: bool, start: float) -> void:
	if not visible or not _body: return
	if spoken != _key:
		_key = spoken
		_pattern = take(spoken)
	_rhythm(sample_time)
	var action: Array = GLANCE[_name]
	var pitch: float = action[3]
	var clock := t * pitch + start
	var at := fposmod(clock, 8.37)
	var pause := float(action[0])
	var drift := sin(.84*clock) * .014 + sin(1.48*clock) * .017
	var blink := _pulse(at, pause, .028, .094) + _pulse(at, pause+3.38, .009, .082)
	var glance := _pulse(at, pause+.062, action[1], .12)
	var turn_page := _pulse(at, pause+.58, .178, .47)
	var copy := _pulse(at, pause+.16, float(action[1])*.82, .23)
	var stress := float(_voice.get("Stress",.0))
	var reading := _name in ["hart","bell"]
	var incidental := .17 if quiet else 1.
	if withdrawn:
		glance = .89 + drift
		copy = .82 + drift
	else:
		glance *= incidental
		copy *= incidental
	var breath := sin(clock*1.73) + sin(.57*clock)*.35
	var cue := (.32 if reading else .72) * turn_page
	if _name in ["ellis","morgan"]:
		cue += _pulse(at, pause+2.42,.23,.382) * .66
	_voice.Cue = clampf((.922*cue+.068*stress) * incidental,.0,1.)
	var tone := stress + .19 * sin(6.1*clock)
	var glance_x := float(action[2])
	var eyeline := camera - _eye
	var x := atan2(eyeline.x,eyeline.z)
	var y := -atan2(eyeline.y,eyeline.z)
	var down := .049 * fatigue + (.004 if reading else -.026)
	var aim_x := x + drift*incidental + glance_x*copy*.78
	var aim_y := y + down + .143*copy + incidental*(.021*breath + .032*tone + .015*sin(5.63*clock))
	# The eye finds a new line of copy just before the chin follows.
	var beat := _pulse(at,pause+1.29,.035,.183) * incidental
	aim_y += .047 * beat
	var tilt := (.43*drift + .017*breath + .011*tone + .016*beat)*incidental - .075*_angle
	# Keep the jacket facing the table while the chin addresses the lens.
	var turn := _angle * .46 + x * .08
	_body.rotation = Vector3(.0048*breath*incidental + .006*fatigue, turn, -.004 * breath * incidental)
	# Let the shoulders move while paper contact stays steady. The
	# resting hand is 35 cm in front of the spine.
	var rest_y := -.3968
	var drift_y := rest_y - (_body.basis * Vector3(.078,-.397,.35)).y
	_body.position = Vector3(.0027*breath*incidental, drift_y, .004*breath*incidental)
	_head.rotation = Vector3(aim_y-_body.rotation.x, aim_x-turn, tilt)
	_neck.set_shader_parameter("head",_head.basis)
	_voice.LookX = clampf((x-aim_x + glance*glance_x + drift*.24)/.33,-.69,.69)
	_voice.LookY = clampf((y-aim_y + (.25 if reading else .35)*glance + .031 * float(reading))/.33,-.41,.84)
	_voice.Lift = (.09 + tone*.19 + .077*sin(clock*2.1))*(1.-copy)
	_voice.Read = .024 + copy*.49 + fatigue*.203
	_voice.Worry = fatigue*.42 + (.092 if reading else .108) + drift*3.4 + .19*stress
	_voice.Blink = clampf(blink + .104*copy,.0,1.)
	_voice.Press = float(_voice.get("Press", .0))*.46
	for j in _parts.size():
		var part := _parts[j]
		var ids: PackedStringArray = _params[j]
		for i in ids.size():
			part.set_blend_shape_value(i,float(_voice.get(ids[i], .0)))
