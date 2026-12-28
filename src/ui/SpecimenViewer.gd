extends TextureRect
## A single, isolated optical stage. Each model is one batched mesh.

signal mode_changed(photo:bool)

const OPTICS = preload("res://assets/shaders/specimen.gdshader")
const PALETTE = {
	"bacteria": ["bd6426","ffdc93"], "virus": ["be1d41","ffafa7"],
	"fungus": ["097e74","a7ffbb"], "parasite": ["8f3bb2","ffc5ff"],
	"prion": ["304dcb","97eaff"], "revenant": ["608019","e7ff80"]
}

var _scope: SubViewport
var _mesh: MeshInstance3D
var _camera: Camera3D
var _lens: ShaderMaterial
var _still: Texture2D
var _photo := false
var _drag := false
var _tilt := Vector2.ZERO
var _speed := Vector2.ZERO
var _rng := RandomNumberGenerator.new()
var _points := PackedVector3Array()
var _normals := PackedVector3Array()
var _colors := PackedColorArray()
var _faces := PackedInt32Array()

func _ready() -> void:
	mouse_default_cursor_shape = Control.CURSOR_DRAG
	tooltip_text = "Drag to rotate · Scroll to zoom · Right-click for the original slide · Double-click to reset"
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	visibility_changed.connect(_sync)
	_sync()

func _make_stage() -> void:
	_scope = SubViewport.new()
	_scope.size = Vector2i(512,512) if GameState.settings.get("graphics_quality","high")!="low" else Vector2i(352,352)
	_scope.transparent_bg = true
	_scope.own_world_3d = true
	_scope.msaa_3d = Viewport.MSAA_2X if _scope.size.x>=512 else Viewport.MSAA_DISABLED
	_scope.handle_input_locally = false
	add_child(_scope)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.position.z = 4.0
	_scope.add_child(_camera)
	_mesh = MeshInstance3D.new()
	_lens = ShaderMaterial.new()
	_lens.shader = OPTICS
	_mesh.material_override = _lens
	_scope.add_child(_mesh)

func display(slide: Texture2D, activity: float = 0.0) -> void:
	if _lens and _lens.get_shader_parameter("activity") != activity:
		_lens.set_shader_parameter("activity", activity)
		_redraw_still()
	if slide == _still: return
	if _photo:mode_changed.emit(false)
	_still = slide
	var key := slide.resource_path.get_file().get_basename().trim_prefix("specimen_") if slide else ""
	if not PALETTE.has(key) or DisplayServer.get_name() == "headless":
		_photo = true
		_sync()
		mode_changed.emit(true)
		return
	if not _scope: _make_stage()
	_reset()
	_rng.seed = key.hash()
	match key:
		"bacteria": _amber()
		"virus": _ruby()
		"fungus": _jade()
		"parasite": _orchid()
		"prion": _cobalt()
		"revenant": _ember()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _points
	arrays[Mesh.ARRAY_NORMAL] = _normals
	arrays[Mesh.ARRAY_COLOR] = _colors
	arrays[Mesh.ARRAY_INDEX] = _faces
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	_points = PackedVector3Array()
	_normals = PackedVector3Array()
	_colors = PackedColorArray()
	_faces = PackedInt32Array()
	_mesh.mesh = m
	_lens.set_shader_parameter("dye",Color(PALETTE[key][0]))
	_lens.set_shader_parameter("edge",Color(PALETTE[key][1]))
	_lens.set_shader_parameter("activity",activity)
	_sync()

func _sync() -> void:
	var live := not _photo and _scope != null
	texture = _scope.get_texture() if live else _still
	var active := live and is_visible_in_tree()
	set_process(active and not GameState.settings.get("reduced_motion",false))
	if _scope:
		_scope.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if is_processing() else SubViewport.UPDATE_DISABLED
		_redraw_still()
	_drag = false

func _redraw_still() -> void:
	if _scope and not _photo and is_visible_in_tree() and not is_processing():
		_mesh.basis = Basis(Vector3.UP,_tilt.x) * Basis(Vector3.RIGHT,_tilt.y)
		_scope.render_target_update_mode = SubViewport.UPDATE_ONCE

func _reset() -> void:
	_tilt = Vector2.ZERO
	_speed = Vector2.ZERO
	_camera.size = 2.84
	_mesh.rotation = Vector3.ZERO
	_photo = false

func show_slide(photo:bool) -> void:
	if not _scope:return
	_photo=photo
	_sync()
	mode_changed.emit(photo)


func reset_angle() -> void:
	if not _scope:return
	_reset()
	_sync()
	mode_changed.emit(false)


func _gui_input(event: InputEvent) -> void:
	if not _scope: return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
			show_slide(not _photo)
		if event.button_index == MOUSE_BUTTON_LEFT:
			_drag = event.pressed
			if event.double_click:
				reset_angle()
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			_camera.size = clampf(_camera.size * (.89 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.12),1.4,4.8)
			_redraw_still()
		accept_event()
	elif event is InputEventMouseMotion and _drag and (event.button_mask & MOUSE_BUTTON_MASK_LEFT):
		_tilt += event.relative * .013
		_speed = (event.velocity * .006).limit_length(4.0)
		_redraw_still()
		accept_event()

func _process(delta: float) -> void:
	if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): _drag = false
	if not _drag and not GameState.settings.get("reduced_motion",false):
		_speed *= exp(-4.2*delta)
		_tilt += (Vector2(.20,.029)+_speed)*delta
	_mesh.basis = Basis(Vector3.UP,_tilt.x) * Basis(Vector3.RIGHT,_tilt.y)

func _r(a: float,b: float) -> float:
	return _rng.randf_range(a,b)

func _sun(i: int,n: int) -> Vector3:
	var h := (i+.5)*2.0/n-1.0
	var w := sqrt(1.0-h*h)
	return Vector3(cos(i*2.39996)*w,h,sin(i*2.39996)*w)

func _ring(o: Vector3, x: Vector3, y: Vector3, radius: float, tint: float, steps: int, join: bool, pitch: float = 0.) -> void:
	var start := _points.size()
	for j in steps:
		var a := TAU*j/steps
		var v := x*cos(a)+y*sin(a)
		_points.append(o+radius*v)
		_normals.append(v*cos(pitch)+x.cross(y)*sin(pitch))
		_colors.append(Color(tint,0.,0.))
		if join:
			var k := start+j
			var b := start+(j+1)%steps
			_faces.append_array(PackedInt32Array([k,b-steps,k-steps,k,b,b-steps]))

func _pearl(o: Vector3, radius: float, tint: float, n: int = 8) -> void:
	for i in range(n/2+1):
		var a := TAU*i/n-PI*.5
		_ring(o+Vector3.BACK*radius*sin(a),Vector3.RIGHT,Vector3.UP,radius*cos(a),tint,n,i>0,a)

func _strand(path: Array, width: float, tip: float, tint: float, steps: int = 8, rib: float = 0.) -> void:
	var x := Vector3.ZERO
	for i in path.size():
		var axis: Vector3 = (path[mini(i+1,path.size()-1)]-path[maxi(0,i-1)]).normalized()
		if i == 0: x = Vector3.UP if absf(axis.y)<.95 else Vector3.RIGHT
		x = x.slide(axis).normalized()
		var t := float(i)/(path.size()-1)
		var r := lerpf(width,tip,t)*(1.+rib*cos(i*1.68))
		_ring(path[i],x,axis.cross(x),r,tint+.27*t,steps,i>0)

func _amber() -> void:
	for k in 3:
		var o: Vector3 = [Vector3(.15,.21,.17),Vector3(-.16,-.45,-.06),Vector3(-.61,.41,-.28)][k]
		var axis: Vector3 = [Vector3(.83,.56,0.),Vector3(.82,-.51,.24),Vector3(.19,.96,.2)][k].normalized()
		var side := axis.cross(Vector3.BACK).normalized()
		var scale_factor: float = [1.,.79,.58][k]
		var p := []
		for i in 25:
			var d := (i-12)/24.
			p.append(o+scale_factor*(axis*d+side*d*d*.44))
		_strand(p,.234*scale_factor,.228*scale_factor,.07,28,.019)
		for j in [0,24]: _pearl(p[j],.232*scale_factor,.07,26)
		for j in 56:
			var v := side.rotated(axis,_r(0,TAU))
			var b: Vector3 = p[_rng.randi_range(0,24)]
			_pearl(b+v*.227*scale_factor,_r(.011,.022)*scale_factor,_r(.1,.7))
			if j%3: continue
			var c := []
			for i in 16:
				var t := i/15.
				c.append(b+scale_factor*(v*(.2+.22*t)+axis*(sin(6.*t+j)*.05-.26*t)))
			_strand(c,.013,.003,.5,6)

func _ruby() -> void:
	_pearl(Vector3.ZERO,.81,0.,64)
	for i in 430:
		var v := _sun(i,430)
		_pearl(v*.795,_r(.05,.094),_r(.01,.21),10)
	for i in 88:
		var v := _sun(i,88)
		var b := v*_r(1.00,1.19)
		_strand([v*.83,b],.037,.024,.12)
		for j in 3:
			_pearl(b+v.cross(Vector3.UP).normalized().rotated(v,TAU*j/3.)*.039,.048,.83,10)

func _jade() -> void:
	for k in 3:
		var o: Vector3 = [Vector3(.15,.37,.15),Vector3(-.61,-.04,-.27),Vector3(.72,-.31,-.32)][k]
		var r: float = [.49,.33,.24][k]
		var path := []
		for j in 17:
			var t := j/16.
			path.append(o.lerp(Vector3(-.18,-1.16,.12),t)+Vector3(sin(t*PI)*.16,0,.18*sin(5.*t)))
		_strand(path,.066,.094,.04,16)
		_pearl(o,r*.71,.12,32)
		for i in 76:
			var dir := _sun(i,76)
			var l := r*_r(.93,1.48)
			_strand([o+dir*r*.6,o+dir*l],.022,.012,.28)
			for j in 3: _pearl(o+dir*(l-j*r*.2),r*_r(.085,.148),_r(.18,.97))

func _orchid() -> void:
	for k in 3:
		var path := []
		for i in 116:
			var t := i/115.
			var a := t*6.8+k*2.1
			path.append(Vector3(.68*sin(a)+.24*sin(a*2.),(1.-2.*t)*.90,.39*cos(a)))
		_strand(path,.171,.005,.17,22,.04)
		_pearl(path[0],.176,.22,24)
		for i in 30:
			var v := _sun(i,30)
			_pearl(path[0]+v*.16,.033,.56)

func _cobalt() -> void:
	_pearl(Vector3.ZERO,.61,.09,48)
	for i in 234:
		var v := _sun(i,234)
		var side := v.cross(Vector3.UP).normalized()
		var path := []
		var l := _r(.85,1.23)
		for j in 12:
			var t := j/11.
			path.append(v*(.50+(l-.50)*t)+side.rotated(v,t*3.)*(.19*t))
		_strand(path,.078,.005,_r(.01,.43),8,.12)
		if i%4==0: _pearl(path.back(),.027,.76)

func _ember() -> void:
	_pearl(Vector3.ZERO,.46,.07,40)
	for i in 170:
		_pearl(_sun(i,170)*.445,_r(.033,.127),_r(.01,.21),10)
	for i in 13:
		var v := _sun(i,13)
		var side := v.cross(Vector3.UP).normalized()
		var path := []
		for j in 18:
			var t := j/17.
			var p := v*(.33+.91*t)+side*(.119*sin(5.*t+i)+_r(-.019,.019))
			path.append(p)
			if j in [6,10,14]:
				var b := side.rotated(v,_r(0,TAU))
				var end := p+b*.32+v*.14
				_strand([p,p+b*.09+v*.12,end],.032,.008,.36)
				_pearl(end,.032,.82)
		_strand(path,.124,.008,.14,12,.08)
