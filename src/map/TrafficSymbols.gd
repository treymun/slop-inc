extends RefCounted

## Small top-down silhouettes for the route chart. Use the same model
## and heading in both projections, including before and after a turn.
## Every layer of a vehicle is baked into a single reusable draw.
static var _library: Dictionary = {}
var _vertices := PackedVector2Array()
var _indices := PackedInt32Array()
var _tints := PackedColorArray()


static func get_model(key: StringName) -> ArrayMesh:
	if _library.has(key): return _library[key]
	var builder := new()
	match key:
		&"jet": builder._jet()
		&"smoke": builder._smoke()
		_: builder._vessel(key==&"liner")
	var channels := []
	channels.resize(Mesh.ARRAY_MAX)
	channels[Mesh.ARRAY_VERTEX] = builder._vertices
	channels[Mesh.ARRAY_INDEX] = builder._indices
	channels[Mesh.ARRAY_COLOR] = builder._tints
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,channels)
	_library[key] = mesh
	return mesh


func _plate(points: PackedVector2Array, tint: Color) -> void:
	var offset := _vertices.size()
	for k in Geometry2D.triangulate_polygon(points):
		_indices.append(k+offset)
	_vertices.append_array(points)
	for _i in points.size(): _tints.append(tint)


func _block(x: float, y: float, w: float, h: float, tint: Color) -> void:
	_plate([Vector2(x,y),Vector2(x+w,y),Vector2(x+w,y+h),Vector2(x,y+h)],tint)


func _oval(x: float, y: float, w: float, h: float, tint: Color) -> void:
	var points := PackedVector2Array()
	for k in 12:
		points.append(Vector2(x,y)+Vector2.from_angle(float(k)*TAU/12.)*Vector2(w,h))
	_plate(points,tint)


func _jet() -> void:
	var edge := Color(.032,.048,.068,.62)
	for sign_y in [-1.,1.]:
		var d := float(sign_y)
		# Swept wing with a dark trailing edge and upturned tip.
		_plate([Vector2(.46,.06*d),Vector2(-.27,1.23*d),Vector2(-.54,1.25*d),Vector2(-.18,.04*d)],edge)
		_plate([Vector2(.38,.072*d),Vector2(-.23,1.14*d),Vector2(-.447,1.18*d),Vector2(-.091,.051*d)],Color(.748,.847,.928))
		_plate([Vector2(.336,.094*d),Vector2(-.257,1.162*d),Vector2(-.378,1.155*d),Vector2(.14,.071*d)],Color.WHITE)
		# Horizontal stabiliser, nacelle, and steady wingtip navigation lights.
		_plate([Vector2(-.79,.039*d),Vector2(-1.111,.496*d),Vector2(-1.314,.493*d),Vector2(-1.132,.03*d)],Color(.896,.942,1.))
		_oval(.066,.526*d,.217,.109,edge)
		_oval(.118,.536*d,.163,.086,Color.WHITE)
		_block(.224,.533*d-.086,.07,.172,Color(.198,.278,.331))
		_oval(-.311,1.169*d,.106,.134,Color(.325,1.,.514) if d>.0 else Color(1.,.257,.221))
	_plate([Vector2(-1.31,.0),Vector2(-.79,.155),Vector2(.83,.182),Vector2(1.17,.119),Vector2(1.33,.0),Vector2(1.17,-.119),Vector2(.83,-.182),Vector2(-.79,-.155)],Color(.741,.838,.907))
	_plate([Vector2(-1.258,-.021),Vector2(-.632,.061),Vector2(.91,.078),Vector2(1.293,.0),Vector2(1.15,-.124),Vector2(.742,-.174),Vector2(-.696,-.125)],Color.WHITE)
	_plate([Vector2(-1.23,.069),Vector2(-.735,.0),Vector2(-1.299,-.041)],Color(.364,.507,.647))
	_oval(.997,-.018,.089,.129,Color(.047,.114,.191))


func _vessel(steamer: bool) -> void:
	var steel := Color(.32,.441,.527)
	var shade := Color(.127,.218,.293)
	var oak := Color(.651,.531,.398)
	var hull := PackedVector2Array([Vector2(1.509,0.),Vector2(1.235,.241),Vector2(.821,.369),Vector2(-.927,.369),Vector2(-1.232,.281),Vector2(-1.246,-.277),Vector2(-.927,-.369),Vector2(.872,-.369),Vector2(1.235,-.241)])
	_plate(Transform2D(.0,Vector2(1.08,1.34),.0,Vector2(.0,.041))*hull,Color(.02,.036,.055,.772))
	_plate(hull,Color(.824,.873,.918))
	_plate(Transform2D(.0,Vector2(.92,.78),.0,Vector2.ZERO)*hull,oak if steamer else shade)
	_oval(1.073,.0,.127,.153,Color.WHITE)
	if steamer:
		_block(-.729,-.172,1.37,.345,Color(1.,.963,.842))
		_block(.482,-.351,.21,.705,Color.WHITE)
		for k in 2:
			var x := .163-.537*k
			_oval(x+.017,.043,.191,.202,Color(.372,.198,.119))
			_oval(x,.0,.178,.154,Color(.917,.518,.247))
			_oval(x,.0,.12,.125,Color(.096,.067,.063))
	else:
		# Ranks of containers ahead of the white bridge.
		for k in 4:
			var x := -.529+.352*k
			_block(x,-.255,.293,.232,Color(.753,.405,.286) if k in [0,2] else steel)
			_block(x,.018,.293,.232,Color(.537,.656,.68) if k<2 else Color(.637,.495,.284))
			_block(x,-.265,.057,.525,Color(.815,.877,.925))
		_block(-1.021,-.227,.286,.448,steel)
		_block(-.943,-.314,.241,.628,Color.WHITE)
		_block(-.767,-.211,.067,.432,shade)
		_oval(-1.048,.0,.112,.133,shade)


func _smoke() -> void:
	# Three soft-edged eddies, carried away by the wind in one draw.
	for k in 4:
		var w := .26+.129*float(k)
		var x := -.793*float(k)
		var y := (-.436 if k%2 else -.328)*float(k)
		var first := _vertices.size()
		_vertices.append(Vector2(x,y))
		_tints.append(Color(.998,.946,.894,.78-float(k)*.152))
		for j in 10:
			_vertices.append(Vector2(x,y)+Vector2.from_angle(TAU*float(j)/10.)*w)
			_tints.append(Color(1.,1.,1.,.0))
			_indices.append(first)
			_indices.append(first+1+j)
			_indices.append(first+1+(j+1)%10)

