extends Control
## One line of the timetable. The moving emblem is the position of the duty
## on the game clock, never a real-time prediction between two frozen dates.
const P:=preload("res://src/ui/Print.gd")
var start_city: String
var finish_city: String
var mode:= "local"
var direction:=1
var dist:=.5
var available:=true
var edition: String
var _stroke: Color
var _stock: Color
var _accent: Color
var _base: Vector2
var _u:=1.


func chart(a: String, b: String, path: Dictionary, era: String, tick: int=-1) -> void:
	start_city=a
	finish_city=b
	edition=era
	mode=str(path.get("mode","local")) if a!=b else "local"
	available=bool(path.get("open",true))
	mouse_filter=MOUSE_FILTER_IGNORE
	direction=-1 if path.get("reverse",false) else 1
	dist=.5
	if tick>=0 and path.get("trip","")=="in_transit":
		dist=clampf(float(tick-path.depart_tick)/maxf(1.,float(path.arrival_tick-path.depart_tick)),0.,1.)
		if direction<0: dist=1.-dist
	elif path.get("trip","")=="stranded":
		dist=1. if direction>0 else 0.
	custom_minimum_size.y=76
	_stroke=P.color("ink",era)
	_stock=P.color("paper",era)
	_accent=P.color("mark",era)
	queue_redraw()


func _at(x:float,y:float) -> Vector2:
	return _base+Vector2(x*direction,y)*_u


func _bar(x:float,y:float,w:float,h:float,c:Color) -> void:
	draw_rect(Rect2(_at(x if direction>0 else x+w,y),_u*Vector2(w,h)),c)


func _wheel(x:float,y:float,r:float,c:Color) -> void:
	draw_circle(_at(x,y),r*_u,c,true,-1.,true)


func _vehicle() -> void:
	if not available:
		_wheel(0,0,11,_accent)
		_bar(-7,-1.5,14,3,_stock)
		return
	if mode=="local":
		_bar(-13,-7,26,16,_accent)
		_bar(-16,-8,32,3,_stroke)
		_bar(-5,0,10,9,_stock)
		for x in [-9,9]:
			_bar(x-1,-3,2,5,_stock)
		_bar(0,-19,1.4,13,_stroke)
		_bar(1,-19,10,6,_accent)
	elif mode=="sea":
		draw_colored_polygon(PackedVector2Array([_at(-22,-1),_at(22,-3),_at(15,7),_at(-18,7)]),_stroke)
		_bar(-14,-8,22,6,_accent)
		_bar(-11,-15,5,7,_stroke)
		_bar(-2,-12,7,4,_stroke)
		for i in 4: _bar(-11+i*5,-6,2,2,_stock)
		_bar(12,-18,1,16,_stroke)
		_bar(7,-14,9,1,_stroke)
		for j in 2:
			var water:=PackedVector2Array()
			for i in 59:
				water.append(_at(i-29,9+j*3+sin(float(i+j*2)*.59)))
			draw_polyline(water,_accent,1.45*_u,true)
	else:
		_bar(-22,-8,38,13,_stroke)
		_bar(-19,-13,28,5,_accent)
		_bar(8,-16,2,7,_stroke)
		_bar(14,-11,5,15,_accent)
		_bar(17,-4,4,8,_stroke)
		for i in 5:
			_bar(i*6-18,-6,4,5,_stock)
		for x in [-14,-6,12]:
			_wheel(x,6,4.5,_stroke)
			_wheel(x,6,1.83,_stock)
		_bar(-24,10,48,1.4,_stroke)


func _draw() -> void:
	if size.x<90. or edition.is_empty():return
	draw_rect(Rect2(Vector2.ZERO,size),_stock)
	var left:=24.
	var right:=size.x-24.
	var y:=27.
	var local:=mode=="local"
	var pin:=Vector2(lerpf(left,right,dist),y)
	_u=.93
	_base=pin
	if mode=="sea":
		draw_dashed_line(Vector2(left,y),Vector2(right,y),_stroke,1.55,5.)
	elif not local:
		for offset in [-2,2]:
			draw_line(Vector2(left,y+offset),Vector2(right,y+offset),_stroke,1.25)
	else:
		draw_line(Vector2(left,y),Vector2(right,y),Color(_stroke,.36),1.2)
	for end in [left,right]:
		draw_circle(Vector2(end,y),7.,_accent,true,-1.,true)
		draw_circle(Vector2(end,y),3.,_stock,true,-1.,true)
	draw_rect(Rect2(pin-Vector2(29,14),Vector2(58,28)),_stock)
	_vehicle()
	if not local:
		var x:=left+(right-left)*(.78 if dist<.68 else .19)
		x+=3.*direction
		draw_polyline(PackedVector2Array([Vector2(x-7.*direction,y-7.),Vector2(x,y),Vector2(x-7.*direction,y+7.)]),_accent,3.2,true)
	var f:=P.font("strong",edition)
	var h:=16
	var half:=size.x*.5-24.
	while h>12 and maxf(f.get_string_size(start_city,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x,f.get_string_size(finish_city,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x)>half:
		h-=1
	if local:
		draw_string(f,Vector2(0.,63.),start_city+"    /    Local",HORIZONTAL_ALIGNMENT_CENTER,size.x,h,_stroke)
	else:
		draw_string(f,Vector2(16.,63.),start_city,HORIZONTAL_ALIGNMENT_LEFT,half,h,_stroke)
		draw_string(f,Vector2(size.x-half-16.,63.),finish_city,HORIZONTAL_ALIGNMENT_RIGHT,half,h,_stroke)

