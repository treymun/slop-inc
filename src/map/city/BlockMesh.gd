extends RefCounted
## Geometry is grouped by rigid body, not by primitive. One surface, one
## draw for a whole block of flats. Metres, Y upright and -Z down street.
## UV is the local face. UV2 carries surface class and a circuit number.

const STONE := 0
const ASPHALT := 1
const GLASS := 2
const LAMP := 3
const SERVICE := 4
const NEON := 5
const LIGHT := 6
const WATER := 7
const LEAF := 8
const BEACON := 9
const METAL := 10
const EAVE := 11
const PAVING := 12
const CAB := 13
const RAIL := 14
const HAZARD := 15
const CITY := 16
const SHADE := 17
const SIGNAL := 18
const GARAGE := 19
const PAINT := 20
const MAN := 21
const SAIL := 23
const SHUTTER := 24
const RUBBLE := 25
const FLYER := 26
const HERE := 27
const BROKEN := 28
const CORDON := 29

var vertices := PackedVector3Array()
var normals := PackedVector3Array()
var colours := PackedColorArray()
var uv := PackedVector2Array()
var tags := PackedVector2Array()
var indices := PackedInt32Array()
var signboards := []
var random := RandomNumberGenerator.new()
var basis := Transform3D.IDENTITY
var fine := true


func _init(key: int = 7) -> void:
	random.seed = key


func real(lo: float, hi: float) -> float:
	return random.randf_range(lo,hi)


func pick(options: Array):
	return options[random.randi_range(0,options.size()-1)]


func dye(tint: Color, offset: float = .09) -> Color:
	var k := real(1.-offset,1.+offset)
	return Color(tint.r*k,tint.g*k,tint.b*k)


func at(point: Vector3, yaw: float = 0.) -> void:
	basis = Transform3D(Basis(Vector3.UP,yaw),point)


func face(a: Vector3, b: Vector3, c: Vector3, d: Vector3, tint: Color, kind: int = 0, circuit: float = .5) -> void:
	panel(basis*a,basis*b,basis*c,basis*d,tint,kind,circuit)


func panel(a: Vector3,b: Vector3,c: Vector3,d: Vector3,tint: Color,kind: int,circuit: float) -> void:
	var i := vertices.size()
	var n := ((d-b).cross(c-a)).normalized()
	var pair := Vector2(kind,circuit)
	vertices.append(a)
	vertices.append(b)
	vertices.append(c)
	vertices.append(d)
	normals.append(n)
	normals.append(n)
	normals.append(n)
	normals.append(n)
	uv.append(Vector2(0,0))
	uv.append(Vector2(1,0))
	uv.append(Vector2(1,1))
	uv.append(Vector2(0,1))
	for k in 4:
		colours.append(tint)
		tags.append(pair)
	indices.append(i)
	indices.append(i+1)
	indices.append(i+2)
	indices.append(i)
	indices.append(i+2)
	indices.append(i+3)


func box(p: Vector3, size: Vector3, tint: Color, kind: int = 0, circuit: float = .5, rot: Basis = Basis.IDENTITY) -> void:
	var middle := basis*p
	var axes := basis.basis*rot
	var ux := axes.x*size.x*.5
	var uy := axes.y*size.y*.5
	var uz := axes.z*size.z*.5
	var left := middle-ux
	var right := middle+ux
	var a := left+uy+uz
	var b := right+uy+uz
	var c := right-uy+uz
	var d := left-uy+uz
	var e := left+uy-uz
	var f := right+uy-uz
	var g := right-uy-uz
	var h := left-uy-uz
	panel(a,b,c,d,tint,kind,circuit)
	panel(f,e,h,g,tint,kind,circuit)
	panel(e,a,d,h,tint,kind,circuit)
	panel(b,f,g,c,tint,kind,circuit)
	panel(e,f,b,a,tint,kind,circuit)
	panel(d,c,g,h,tint,kind,circuit)


func block(x: float,y: float,z: float,w: float,h: float,d: float,col: Color,kind: int = 0,ckt: float = .5) -> void:
	box(Vector3(x,y,z),Vector3(w,h,d),col,kind,ckt)


func front(x: float,y: float,z: float,w: float,h: float,col: Color,kind: int = 0,ckt: float = .5) -> void:
	face(Vector3(x-.5*w,y+.5*h,z),Vector3(x+.5*w,y+.5*h,z),
		Vector3(x+.5*w,y-.5*h,z),Vector3(x-.5*w,y-.5*h,z),col,kind,ckt)


func tube(a: Vector3,b: Vector3,radius: float,tint: Color,kind: int = 0,sides: int = 7,tip: float = -1.,circuit: float = .5) -> void:
	var q := (b-a).normalized()
	var u := (Vector3.FORWARD if absf(q.y)>.97 else Vector3.UP).cross(q).normalized()
	var v := q.cross(u)
	var offset := u
	if tip<0.: tip=radius
	for j in sides:
		var t := TAU*(j+1)/sides
		var end := u*cos(t)+v*sin(t)
		face(a+offset*radius,b+offset*tip,b+end*tip,a+end*radius,tint,kind,circuit)
		face(b,b+end*tip,b+offset*tip,b,tint,kind,circuit)
		if absf(q.y)<.5:
			face(a,a+offset*radius,a+end*radius,a,tint,kind,circuit)
		offset=end


func post(x: float,z: float,lo: float,hi: float,r: float,tint: Color,kind: int = 0,sides: int = 7,tip: float = -1.,circuit:float=.5) -> void:
	tube(Vector3(x,lo,z),Vector3(x,hi,z),r,tint,kind,sides,tip,circuit)


func bar(a: Vector3,b: Vector3,r: float,col: Color,kind: int = 0,ckt: float = .5) -> void:
	if a.is_equal_approx(b):return
	var q := (b-a).normalized()
	var x := (Vector3.FORWARD if absf(q.y)>.97 else Vector3.UP).cross(q).normalized()
	box((a+b)*.5,Vector3(r,r,a.distance_to(b)),col,kind,ckt,Basis(x,q.cross(x),q))


func wire(a: Vector3,b: Vector3,slack: float,r: float,col: Color) -> void:
	var last:=a
	for j in 7:
		var t := (j+1.)/7.
		var p := a.lerp(b,t)+Vector3.DOWN*(4.*t*(1.-t)*slack)
		bar(last,p,r,col)
		last=p


func lettering(caption: String, p: Vector3, size: float, tint: Color, illuminated: bool = true, service: bool = false) -> void:
	if not caption.is_empty():
		signboards.append([caption,Transform3D(basis.basis,basis*p),size,tint,illuminated,service])


func finish(mat: Material) -> ArrayMesh:
	var out := ArrayMesh.new()
	if indices.is_empty():
		return out
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = vertices
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_COLOR] = colours
	data[Mesh.ARRAY_TEX_UV] = uv
	data[Mesh.ARRAY_TEX_UV2] = tags
	data[Mesh.ARRAY_INDEX] = indices
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	out.surface_set_material(0,mat)
	return out

