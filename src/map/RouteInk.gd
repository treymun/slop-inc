extends RefCounted

## A chart's broken lines and the little dots left behind a ship are
## textured strips. Cost is proportional to bends, not distance travelled
## or zoom. The two patterns share a single small, generated texture.
const PITCH := 6.4
const CYCLES := 512
const SPAN := PITCH * CYCLES
const PIXELS := 16
var _stamp: Texture2D
var _points := PackedVector2Array()
var _uv := PackedVector2Array()
var _colors := PackedColorArray()
var _indices := PackedInt32Array()


func _make_stamp() -> void:
	var bitmap := Image.create(PIXELS*CYCLES,32,false,Image.FORMAT_RGBA8)
	for y in 16:
		var v := (float(y)+.5-8.)*.25
		for x in PIXELS:
			var u := (float(x)+.5-8.)*PITCH/PIXELS
			var dot := 1.-smoothstep(.38,1.49,Vector2(u,v).length())
			var dash := 1.-smoothstep(.055,1.02,Vector2(maxf(.0,absf(u)-1.48),v).length())
			bitmap.set_pixel(x,y,Color(1.,1.,1.,dash))
			bitmap.set_pixel(x,y+16,Color(1.,1.,1.,dot))
	var width := PIXELS
	while width < bitmap.get_width():
		bitmap.blit_rect(bitmap,Rect2i(0,0,width,32),Vector2i(width,0))
		width *= 2
	_stamp = ImageTexture.create_from_image(bitmap)


func stripe(path: PackedVector2Array, ink: Color, width: float, trail: bool = false) -> void:
	var n := path.size()
	if n < 2 or ink.a < .004: return
	var v := .5 if trail else .0
	var length := 0.
	var before := (path[1]-path[0]).normalized()
	var join := false
	for k in n:
		var p := path[k]
		var next := path[k+1]-p if k+1<n else Vector2.ZERO
		var span := next.length()
		if k+1<n and span<.01: continue
		var after := next/span if span>.01 else before
		var normal := (before+after).normalized().orthogonal() * (2.*width)
		var color := ink
		if trail: color.a *= maxf(.13,float(k)/float(n-1))
		var j := _points.size()
		if join:
			_indices.append(j-2)
			_indices.append(j-1)
			_indices.append(j)
			_indices.append(j)
			_indices.append(j-1)
			_indices.append(j+1)
		_points.append(p-normal)
		_points.append(p+normal)
		_uv.append(Vector2(length/SPAN,v))
		_uv.append(Vector2(length/SPAN,v+.5))
		_colors.append(color)
		_colors.append(color)
		if length+span > SPAN:
			# Repeat at this vertex rather than stretching the dots on
			# transoceanic routes, even when viewing a 4K atlas at 6x.
			length = fmod(length,PITCH)
			_points.append(p-normal)
			_points.append(p+normal)
			_uv.append(Vector2(length/SPAN,v))
			_uv.append(Vector2(length/SPAN,v+.5))
			_colors.append(color)
			_colors.append(color)
		length += minf(span,SPAN-PITCH)
		before = after
		join = true


func flush(canvas: Control) -> void:
	if _indices.is_empty():
		if _points.is_empty(): return
	else:
		if _stamp == null: _make_stamp()
		RenderingServer.canvas_item_add_triangle_array(canvas.get_canvas_item(),_indices,_points,_colors,_uv,PackedInt32Array(),PackedFloat32Array(),_stamp.get_rid())
	_points.clear()
	_uv.clear()
	_colors.clear()
	_indices.clear()


## Cache split courses in normalized map space. Both halves end at
## precisely the same latitude on the date line. Wrapping never draws
## a chord across Eurasia, including during a Pacific camera pan.
static func sections(path: PackedVector2Array) -> Array[PackedVector2Array]:
	var runs: Array[PackedVector2Array] = []
	if path.size()<2: return runs
	var first := path[0]
	first.x = fposmod(first.x,1.)
	var run := PackedVector2Array([first])
	for j in range(1,path.size()):
		var p := path[j]
		p.x = fposmod(p.x,1.)
		var last := run[-1]
		if absf(p.x-last.x) > .5:
			var edge := 1. if last.x > .5 else .0
			var span := p.x+2.*edge-1.-last.x
			var t := clampf((edge-last.x)/span,.0,1.) if absf(span) > .000001 else .0
			var y := lerpf(last.y,p.y,t)
			run.append(Vector2(edge,y))
			runs.append(run)
			run = PackedVector2Array([Vector2(1.-edge,y)])
		run.append(p)
	runs.append(run)
	return runs

