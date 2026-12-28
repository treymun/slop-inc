extends RefCounted
## Pen strokes and the damaged dies used on the Vale letters. All coordinates
## are local to the sheet. Keep the signatures recognisable when printed small.
const DYE:=Color("243e51e3")
const IRON:=Color("473325e8")
const POST:=Color("63372591")


# A quick angular K and t, right-slanted, ending in a return stroke.
const KIT:=[
	[2,16, 4,10, 13,4, 16,5, 10,20, 5,35, 7,28],
	[11,20, 24,9, 34,3, 31,7, 13,20, 18,21, 24,32, 36,37, 54,34, 60,31],
	[28,26, 36,18, 33,29, 40,25, 48,17, 55,6, 50,11, 43,27, 44,30, 51,28, 60,21],
	[39,16, 50,16, 69,12], [37,13, 38,10]
]
# A fountain pen with a wider downstroke. One loop for the capital E,
# then all three letters together. The dot and flourish go down last.
const EDIE:=[
	[27,12, 31,8, 29,5, 21,4, 13,6, 10,12, 12,16, 21,18, 23,16, 13,17, 4,22, 2,29, 7,33, 18,32, 26,28],
	[39,20, 35,17, 29,19, 25,25, 26,30, 32,30, 39,23, 46,6, 46,3, 42,8, 37,25, 39,30, 47,25, 51,18, 48,27, 50,30, 56,27, 65,21, 65,17, 60,18, 56,24, 57,30, 63,31, 74,24],
	[52,13, 54,11], [23,37, 49,35, 76,34, 90,32]
]


static func _trace(c:CanvasItem,pen:Array,tone:Color) -> void:
	for row:Array in pen:
		var nodes:=PackedVector2Array()
		for i in range(0,row.size(),2):nodes.append(Vector2(row[i],row[i+1]))
		for j in nodes.size()-1:
			var a:=nodes[j]
			var b:=nodes[j+1]
			var p:=nodes[maxi(j-1,0)]
			var q:=nodes[mini(j+2,nodes.size()-1)]
			var w:=1.15+clampf((b.y-a.y)*.07,.05,1.22)
			if nodes.size()==2:w=2.55
			var ink:=PackedVector2Array([a])
			for t in range(1,7):ink.append(a.cubic_interpolate(b,p,q,float(t)/6.))
			c.draw_polyline(ink,tone,w,true)
			c.draw_circle(a,w*.46,tone,true,-1.,true)


static func signature(c:Control,signature:Label,id:String) -> void:
	var pen:=signature.get_theme_font("font")
	var pt:=signature.get_theme_font_size("font_size")
	var label:=pen.get_string_size(signature.text,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x
	var room:=signature.size.x-label-16.
	var two:=id=="face"
	var edie:=id in ["turn","cup","wire"]
	var w:=181. if two else 96.
	var factor:=minf(room/w,minf(1.35,signature.size.y/42.))
	if factor<.60:return
	var end:=Vector2(signature.get_rect().end.x-label-19.,signature.get_rect().get_center().y)
	var at:=end-Vector2(w*factor,18.*factor)
	c.draw_set_transform(at,-.056 if not edie else -.029,Vector2.ONE*factor)
	_trace(c,EDIE if edie else KIT,IRON if edie else DYE)
	if two:
		c.draw_set_transform(at+Vector2(83.,-1.)*factor,.017,Vector2.ONE*factor)
		_trace(c,EDIE,IRON)
	c.draw_set_transform(Vector2.ZERO)


static func _line(c:CanvasItem,points:Array,w:=1.9) -> void:
	var poly:=PackedVector2Array()
	for i in range(0,points.size(),2):poly.append(Vector2(points[i],points[i+1]))
	c.draw_polyline(poly,POST,w,true)


static func _ring(c:CanvasItem,x:float,y:float,r:float,start:=-PI,end:=PI,w:=1.6) -> void:
	c.draw_arc(Vector2(x,y),r,start,end,56,POST,w,true)


static func postmark(c:Control,id:String,at:Vector2,s:float) -> void:
	c.draw_set_transform(at,.12,Vector2.ONE*s)
	# A small chip in the edge runs through every copy. The postal dies
	# have an identifying picture instead of a return address.
	_ring(c,0,0,31.,-2.4,2.2,2.1)
	_ring(c,0,0,31.,2.39,3.77,2.1)
	_ring(c,0,0,27.,-2.73,3.16,1.0)
	for k in 13:
		var u:=float(k)*TAU/13.
		var v:=Vector2.from_angle(u)
		c.draw_line(v*23.6,v*25.4,POST,1.55,true)
	for j in 3:
		var v:=PackedVector2Array()
		for i in 64:v.append(Vector2(i+22.,(j-1)*7.+sin(i*.132)*2.3))
		c.draw_polyline(v,Color(POST,.30),1.2,true)
	match id:
		"pipes":
			_line(c,[-15,-6, -5,-6, -5,-11, -1,-11, -1,-6, 7,-6, 12,-3, 12,4, 5,4, 5,1, -15,1,-15,-6])
			_line(c,[-10,-13,4,-13],2.6)
			_line(c,[8,6, 5,12, 6,15, 10,15, 11,12, 8,6])
		"cup":
			_line(c,[-14,-6, 6,-6, 4,9, 1,12, -9,12, -12,8, -14,-6])
			_line(c,[6,-3, 13,-3, 14,1, 12,5, 5,7])
			_line(c,[-15,-9, 7,-9])
			_line(c,[-14,15, 12,15],1.)
		"latch":
			_line(c,[-17,-9, 17,-9, 17,9, -17,9, -17,-9])
			_line(c,[-16,-8, 0,3, 16,-8])
			_line(c,[-16,8, -6,-1])
			_line(c,[16,8, 6,-1])
		"turn":
			for x in [-11.,0.,11.]:
				_ring(c,x,-6,3.4)
				_line(c,[x-4,8, x-4,2, x,0, x+4,2, x+4,8])
			_line(c,[-10,12,10,12])
		"wire":
			for r in [10.,16.]:
				_ring(c,0,-4,r,-.83,.83)
				_ring(c,0,-4,r,2.31,3.97)
			_ring(c,0,-4,2.8)
			_line(c,[-6,15, 0,0, 6,15])
			_line(c,[-3,11, 3,11])
		"bell":
			_line(c,[-13,9, -8,4, -7,-5, -5,-9, 0,-11, 5,-9, 7,-5, 8,4, 13,9, -13,9])
			_ring(c,0,-13,2.)
			_ring(c,0,10,3.8,0.,PI)
		"face":
			_ring(c,-9,-7,7.)
			_ring(c,-9,-7,3.)
			_line(c,[-4,-2, 12,14, 16,10, 13,7, 10,10, 5,5, 8,2],2.5)
	c.draw_set_transform(Vector2.ZERO)


static func folds(c:Control,old:bool) -> void:
	# One horizontal fold and a hint of the vertical crease. Both sit
	# behind the ink. Stop at the paper, never the label or mount.
	var w:=c.size.x
	var h:=c.size.y
	var y:=roundf(h*(.69 if old else .703))
	for k in 8:
		c.draw_line(Vector2(3.,y+k),Vector2(w-2.,y+k-1),Color(.27,.13,.04,.036*(8.-k)/8.))
	c.draw_line(Vector2(3.,y-1),Vector2(w-2.,y-2),Color(1.,1.,.96,.26))
	c.draw_line(Vector2(w*.5,11.),Vector2(w*.5-2.,h-2.),Color(.37,.14,.08,.06))
	if not old:return
	var p:=Vector2(w-2.,h-2.)
	c.draw_colored_polygon(PackedVector2Array([p,p-Vector2(24.,0.),p-Vector2(0.,24.)]),Color("403326"))
	c.draw_colored_polygon(PackedVector2Array([p-Vector2(24.,0.),p-Vector2(20.,23.),p-Vector2(0.,24.)]),Color("b19667"))
	c.draw_line(p-Vector2(24.,0.),p-Vector2(0.,24.),Color("fff3d7"),1.7,true)

