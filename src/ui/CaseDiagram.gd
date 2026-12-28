extends Control

## Letterpress diagrams on the working sheet. Hit zones and ordinary
## focusable buttons operate the same saved instrument.
signal command(id: String)

const Print := preload("res://src/ui/Print.gd")
const W := 440.0
const H := 132.0
var model: Dictionary = {}
var era := ""
var ink: Color
var red: Color
var hair: Color
var paper: Color
var _areas: Array = []
var _matrix := Transform2D.IDENTITY
var _hot := ""


func mount(parent: Control, values: Dictionary, period: String) -> void:
	model = values
	era = period
	ink = Print.color("ink", era)
	red = Print.color("mark", era)
	hair = Color(ink, .41)
	paper = Print.color("paper", era)
	custom_minimum_size = Vector2(0, H + 8)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_filter = MOUSE_FILTER_PASS
	mouse_exited.connect(_leave)
	parent.add_child(self)


func _leave() -> void:
	_hot = ""
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouse:
		var p: Vector2 = _matrix.affine_inverse() * event.position
		var current := ""
		for area in _areas:
			if area.rect.has_point(p):
				current = area.id
				break
		if _hot != current:
			_hot = current
			mouse_default_cursor_shape = CURSOR_POINTING_HAND if current != "" else CURSOR_ARROW
			queue_redraw()
		if current != "" and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			command.emit(current)


func _target(r: Rect2, id: String) -> void:
	_areas.append({"rect":r,"id":id})
	if id == _hot:
		draw_rect(r, Color(red, .093))


func _label(x: float, y: float, value: String, px: int = 12, c: Color = Color.TRANSPARENT, right := -1.0) -> void:
	var face := Print.font("mono", era)
	var point := Vector2(x, y)
	if right >= 0:
		point.x = right - face.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	draw_string(face, point, value, HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink if c.a == 0 else c)


func _line(x: float, y: float, x2: float, y2: float, c: Color, width: float = 1.0) -> void:
	draw_line(Vector2(x,y), Vector2(x2,y2), c, width, true)


func _bar(x: float, y: float, w: float, h: float, c: Color, solid := true) -> void:
	draw_rect(Rect2(x,y,w,h), c, solid, -1 if solid else 1.15, true)


func _dot(x: float, y: float, r: float, c: Color) -> void:
	draw_circle(Vector2(x,y), r, c, true, -1, true)


func _path(points: Array, color: Color, width: float = 2.0) -> void:
	var line := PackedVector2Array()
	for p in points:
		line.append(Vector2(p[0],p[1]))
	draw_polyline(line, color, width, true)


func _ruler() -> void:
	for i in 41:
		var x := 12 + i * 10
		_bar(x, 1, 1, 8 if i%5 == 0 else 4, hair)


func _draw() -> void:
	if model.is_empty():
		return
	_areas.clear()
	var factor := minf(size.x/W, size.y/H)
	if factor <= 0:
		return
	_matrix = Transform2D(0.0, Vector2(factor, factor), 0, (size - Vector2(W,H) * factor) * 0.5)
	draw_set_transform_matrix(_matrix)
	match model.mode:
		"cut": _splicer(model.state)
		"sync": _align(model.points)
		"switch": _switch(model.state)
		"harbour": _sea(model.state)
		"junction": _junction(model.state)
		"pulse": _pulse(model.state)
		"claim": _bag(model.state)
		"calendar": _calendar(model.state)
		"sort": _letters(model.state)
		"map": _fold(model.state)
		"proof": _galley(model.state)
		"timeline": _timeline(model.state)
		"permission": _permissions(model.state)
		"spelling": _spelling(model.state)
		"crop": _crop(model.state)
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _splicer(a: Array) -> void:
	var x := 8.0
	for i in 4:
		var w := [73.0,131.0,126.0,92.0][i] as float
		var c := ink if a[i] else hair
		_bar(x,28,w-3,68,c,false)
		for j in range(4, int(w)-6, 9):
			_bar(x+j,31,5,4,c)
			_bar(x+j,89,5,4,c)
		if a[i]:
			for j in range(4,int(w)-6,2):
				var t := j*.063
				var h := 3 + absf(sin(3.5*t) * cos(1.7*t+i)) * 15
				if i==2 and (j in [79,81,89,91]):
					h=23
				_bar(x+j,62-h,1,h*2,red if i == 2 else c)
		else:
			_line(x+5,82,x+w-8,41,red,1.5)
		_label(x,18,["00.00","01.35","05.25","08.85"][i])
		_label(x,118,["HOOK","WOMAN","REPLY","BADGE"][i],13,ink if a[i] else red)
		_target(Rect2(x,16,w-3,106),str(i))
		x+=w
	_label(0,18,"11.00",12,red,429)


func _align(points: Array) -> void:
	for row in 2:
		var y := 43.0 + row * 55
		_bar(7,y-16,31,31,ink if row == 0 else red)
		_label(17,y+5,"B" if row else "A",14,paper)
		_line(52,y,430,y,hair)
		var p := float(points[row])
		for dx in 184:
			var x := 57 + dx*2.0
			var t := (x - 128) / 164
			var amp := absf(sin(dx*4.2+row)) * 2
			for at in [p, p+.26]:
				var distance: float = absf(t-at)
				amp += maxf(0, 1.0-distance*12.0) * (11 + absf(sin(dx))*11)
			_bar(x,y-amp,1.3,2*amp,ink if row == 0 else red)
	for i in 10:
		var x := 128 + i*32.8
		_line(x,15,x,125,Color(ink,.12))
		if i % 3 == 0:
			_label(x-9,13,"%.1f" % (i*.2))
	_line(336.3,17,336.3,129,red,1.1)
	_target(Rect2(5,4,207,125),"back")
	_target(Rect2(218,4,215,125),"forward")


func _switch(a: Array) -> void:
	for i in 3:
		var py := 23 + i * 43
		_label(325,py+5,str(model.targets[i]).to_upper(),14)
		_dot(302,py,10,ink)
		_dot(302,py,6,paper)
	for i in 2:
		var py := 34 + i * 63
		var y2 := 23 + int(a[i])*43
		var c := ink if i == 0 else red
		_label(10,py+4,str(model.sources[i]).to_upper(),14,c)
		_dot(106,py,10,c)
		_dot(106,py,5,paper)
		var path := Curve2D.new()
		path.add_point(Vector2(106,py),Vector2.ZERO,Vector2(115,24))
		path.add_point(Vector2(302,y2),Vector2(-82,35 - i*59))
		draw_polyline(path.get_baked_points(), paper,6,true)
		draw_polyline(path.get_baked_points(), c,3.3,true)
		_dot(302,y2,5,c)
		_target(Rect2(0,i*65,233,64),str(i))


func _sea(a: Array) -> void:
	for j in 50:
		for i in 3:
			var x := 38+i*125
			_line(x+j*2,113-absf(sin(j*.034+i))*8,x+2+j*2,113-absf(sin(j*.034+.034+i))*8,hair)
	for j in 8:
		var radius := 20.0+j*13
		draw_arc(Vector2(102,5),radius,0.0,PI*.5,72,hair,1.0,true)
	for j in 4:
		var theta := deg_to_rad(30.0*j)
		var p := Vector2(102,5)+Vector2(cos(theta),sin(theta))*108
		_line(102,5,p.x,p.y,red if a[0]==j else hair,2.3 if a[0]==j else 1)
		_dot(p.x,p.y,4.6,ink)
		_label(262,23+28*j,"%03d   %s"%[90+j*30, ["SLIP","STEPS","LIGHT","INLET"][j]],14,red if a[0]==j else ink)
		if a[0]==j:
			_dot(248,19+28*j,4,red)
			_dot(p.x,p.y,3,red)
	_label(6,26,"NUUK",15)
	_label(6,56,"+ TIDE" if a[1] else "DRIFT",13,red)
	_target(Rect2(84,4,350,122),"0")
	_target(Rect2(0,4,84,122),"1")


func _junction(a: Array) -> void:
	var track := int(a[0])*2+int(a[1])
	for i in 4:
		var y := 15+33*i
		var s := 34+int(i/2)*64
		_path([[9,65],[65,65],[105,s],[157,s],[186,y],[265,y]],hair)
		_dot(264,y,5,hair)
		_label(277,y+4,["DEPOT","FISH MARKET","TAILORS’ ST","SIDING"][i],13,red if i==track else ink)
	var at := 15+track*33
	var m := 34+int(a[0])*64
	_path([[9,65],[65,65],[105,m],[157,m],[186,at],[265,at]],red,3)
	for i in 2:
		var x := 64 + i*94
		var y := 65 if i==0 else m
		_dot(x,y,11,red)
		_label(x-4,y+4,"A" if not i else "B",12,paper)
		_target(Rect2(i*118,4,115,122),str(i))
	_bar(410,11,22,110,ink,false)
	for j in 13:
		_dot(421,19+j*8,2.6,red if a[2] else hair)
	_target(Rect2(405,6,34,121),"2")


func _pulse(a: Array) -> void:
	_ruler()
	for i in a.size():
		var w := 414.0 / a.size()
		var x := 12 + i*w
		_bar(x,22,w-5,78,hair,false)
		if a[i]:
			for j in range(4, int(w)-6, 2):
				var h := pow(1 - j/w, 2.2) * (17+absf(cos(j*2.1))*22)
				_bar(x+j,61-h,1.7,h*2,red)
		else:
			_line(x+4,61,x+w-9,61,hair)
		_label(x+w*.5-6,121,str(i+1),14)
		_target(Rect2(x,13,w-4,114),str(i))


func _bag(a: Array) -> void:
	var labels := ["TAG", "PHOTO", "PHONE"]
	for i in 3:
		var x := 9+i*143
		_bar(x+6,22,125,105,Color(ink,.19))
		_bar(x,15,125,105,paper)
		_bar(x,15,125,105,ink,false)
		_bar(x,15,125,24,ink)
		_label(x+8,32,labels[i],14,paper)
		_label(x+8,68,["BIA","CIDA","HOLD"][int(a[i])],21,red)
		for j in 49:
			if (j*13+i*7)%11 < 6:
				_bar(x+10+j*2,82,1.2 if j%3 else 2,15,ink)
		_label(x+9,111,["GRU  4176","03 · 1993","GRU  4176"][i],11)
		_target(Rect2(x,9,131,120),str(i))


func _calendar(a: Array) -> void:
	for j in 3:
		var x := 92+j*111
		_bar(x,4,102,120,hair,false)
		_label(x+8,36,str(10+7*j),28)
		_label(x+53,32,"MAR",13)
		_line(x,44,x+102,44,hair)
	for i in 2:
		var py := 53+i*36
		_label(5,py+18,"CALL" if i else "FLIGHT",14)
		_bar(99+111*int(a[i]),py,88,25,ink if i else red)
		_label(109+111*int(a[i]),py+17,"14:00" if i else "11:50",14,paper)
		_target(Rect2(6,py-5,420,31),str(i))


func _letters(a: Array) -> void:
	for i in 3:
		var x := 7 + 143*i
		_bar(x+5,25,126,92,Color(ink,.13))
		_bar(x,20,126,92,paper)
		_bar(x,20,126,92,ink,false)
		_path([[x,20],[x+63,65],[x+126,20]],hair,1.2)
		_path([[x,112],[x+44,59]],hair,1.2)
		_path([[x+126,112],[x+82,59]],hair,1.2)
		for h in 3:
			_line(x+80,28+h*4,x+122,28+h*4,red)
		draw_arc(Vector2(x+97,32),14,0,TAU,40,red,1.0,true)
		_label(x+88,36,"19",11,red)
		_bar(x+28,67,70,22,paper)
		_label(x+43,82,["HOME","SHIP","DOVER"][int(a[i])],15,red)
		_label(x+8,36,["01","02","03"][i],11)
		_target(Rect2(x,11,131,108),str(i))


func _fold(a: Array) -> void:
	var turned := bool(a[2])
	var coast: bool = a[0] and a[1]
	var street: bool = int(a[0]) + int(a[1]) == 1
	var tiles := ["W.6","BAKERY","EXCHANGE","E.4"]
	if street:
		tiles = ["W.6","No. 1","HELEN","E.4"]
	elif coast:
		tiles = ["SEA","BEACH","LIGHT","STEPS"]
	elif turned:
		tiles = ["WEST","46","47","EAST"]
	if turned and a[1] and not a[0]:
		tiles = ["PAPER","MILL","No. 1","HELEN"]
	for i in 4:
		var x := 8+i*105
		var folded: bool = (i<=1 and a[0]) or (i>=2 and a[1])
		var reverse := turned != folded
		_bar(x,9,105,115,Color(ink,.11) if reverse else paper)
		for j in 6:
			var y := 13+j*18
			if coast and not turned:
				var bottom := 3.0*sin(i*1.2+j*.14)
				for step in 8:
					var v := x+4+step*12
					_line(v,y+bottom+sin(step*1.5)*3,v+12,y+bottom+sin((step+1)*1.5)*3,Color(ink,.43))
			elif reverse:
				_line(x+4,y,x+101,y+12,Color(ink,.20))
			else:
				var site := 25+(j*11+i*17)%23
				_bar(x+3,y,site-7,12,hair,false)
				_bar(x+site+7,y,55-site,12,ink,false)
				_bar(x+67,y,28+j%2*4,12,hair,false)
		_bar(x,9,105,115,hair,false)
		var name := str(tiles[i])
		_bar(x+11,53,83,24,paper)
		_label(x+17,70,name,14,ink if reverse else red)
	if street and not turned:
		_line(218,10,218,124,red,3)
		_dot(218,41,6,red)
		_dot(218,41,3,paper)
	if coast and not turned:
		_path([[249,53],[252,35],[261,27],[270,35],[273,53]],red)
		_line(253,40,270,40,red,2)
		for i in 4:
			_line(244,36,i*10+173,20+8*i,red)
	if turned and a[1] and not a[0]:
		_path([[261,118],[245,100],[244,92],[251,95],[258,101],[250,84],[255,83],[265,95],[263,79],
			[268,80],[273,96],[276,83],[281,87],[282,98],[288,96],[280,117]],red)
	_target(Rect2(5,6,157,121),"0")
	_target(Rect2(165,6,105,121),"2")
	_target(Rect2(272,6,161,121),"1")
func _timeline(a: Array) -> void:
	var h := 123.0 / a.size()
	for i in a.size():
		var record: Dictionary = model.lines[int(a[i])]
		var y := 5 + i * h
		_bar(8,y,352,h-4,ink,false)
		_bar(8,y,37,h-4,ink)
		_label(20,y+h*.58,str(i+1),14,paper)
		_label(57,y+h*.59,record.text,14)
		if i + 1 < a.size():
			_line(370,y+h-12,387,y+h-12,hair,1.4)
			_line(370,y+h+8,387,y+h+8,hair,1.4)
			_line(395,y+h-14,395,y+h+12,red,2)
			_path([[389,y+h-8],[395,y+h-14],[401,y+h-8]],red)
			_line(413,y+h-14,413,y+h+12,red,2)
			_path([[407,y+h+6],[413,y+h+12],[419,y+h+6]],red)
			_target(Rect2(365,y+h-19,64,34),str(i))


func _permissions(a: Array) -> void:
	_label(6,16,"ACCESS",12)
	for j in 3:
		var x := 245+j*77
		_label(x-15,16,["SEAL","ROOM","AIR"][j],12)
		_line(x,22,x,128,hair)
	for i in a.size():
		var line: Dictionary = model.lines[i]
		var y := 39+i*36
		_label(6,y+4,line.text,13)
		_line(245,y,245+int(line.permit)*77,y,ink,3.0)
		for j in 3:
			var x := 245+j*77
			if j>int(line.permit):
				_path([[x-5,y-5],[x+5,y+5]],red,1.5)
				_path([[x-5,y+5],[x+5,y-5]],red,1.5)
			else:
				_dot(x,y,6,ink)
				_dot(x,y,4,paper)
			if int(a[i])==j:
				draw_arc(Vector2(x,y),11,0,TAU,32,red,2.5,true)
		_target(Rect2(2,y-16,433,32),str(i))


func _spelling(a: Array) -> void:
	for i in 3:
		var y := 20+i*32
		_dot(312,y,6,ink)
		_label(327,y+5,["KOVAL","KOWAL","OFFICE"][i],15)
	for i in 2:
		var y := 33+i*45
		var end := 20+int(a[i])*32
		var c := ink if i==0 else red
		_bar(7,y-15,85,28,c,false)
		_label(16,y+4,"WOOL" if i==0 else "TIN",15,c)
		_path([[92,y],[164,y],[251,end],[312,end]],paper,6)
		_path([[92,y],[164,y],[251,end],[312,end]],c,2)
		_target(Rect2(4,y-19,203,39),str(i))
	_line(5,101,432,101,hair)
	_label(9,121,"TWO NAMES    /    ONE PERMIT" if a[2] else "ONE NAME    /    ONE PERMIT",14,red)
	_target(Rect2(4,103,428,26),"2")


func _crop(a: Array) -> void:
	# The people in the foreground line up with the exposure marks.
	var left: int = [5,5,237,122][int(a[0])]
	var right: int = [435,203,435,318][int(a[0])]
	var bottom := 73 if a[1] else 127
	for i in 32:
		var x := 6 + i*13
		_line(x,4,x+14,21,Color(ink,.12))
	for j in 3:
		var x := 34+j*87
		var y := 26+j*10
		_path([[x-27,67],[x-27,y+22],[x,y],[x+30,y+22],[x+30,67]],ink)
		_line(x-27,y+22,x+30,y+22,ink)
		for k in 5:
			_line(x-20+10*k,y+22,x,y,hair if k%2 else ink,1.4)
		_line(x,y,x,y-14,ink)
		_path([[x,y-14],[x+16,y-10],[x,y-6]],red)
	draw_arc(Vector2(355,43),32,0,TAU,50,ink,1.9,true)
	for i in 14:
		var pos:=Vector2(355,43)+Vector2.from_angle(i*TAU/14)*32
		_line(355,43,pos.x,pos.y,hair)
		_dot(pos.x,pos.y,3,ink)
	_path([[335,75],[355,43],[371,75]],ink)
	_bar(9,73,420,4,ink)
	for j in 7:
		var x := 30+63*j
		var y := 88 + (j*3)%5
		_dot(x,y,9,ink)
		_path([[x-18,121],[x-15,108],[x-5,y+7],[x+5,y+7],[x+15,108],[x+18,121]],ink,2)
		match j:
			0, 4:
				_bar(x-10,y-10,20,4,ink)
				_line(x-14,y-6,x+12,y-6,ink,2)
			1, 6:
				_dot(x+7,y-6,5,ink)
				_line(x+9,y-6,x+11,y+8,ink,4)
			2, 5:
				draw_arc(Vector2(x,y+1),10,PI,TAU,22,ink,3,true)
		_dot(x-3,y-1,1,paper)
		_dot(x+3,y-1,1,paper)
		# The co-op’s handwritten place cards survive a face-only mask.
		_bar(x-21,106,42,14,paper)
		_bar(x-21,106,42,14,ink,false)
		_line(x-15,116,x-12,109,ink,1.3)
		_line(x-12,109,x-8,115,ink,1.3)
		for k in 4:
			var dx := x-8+k*4
			_line(dx,115,dx+4,111+(k*j+j)%5,ink,1.25)
		_line(x+8,114,x+15-(3*j)%5,114,ink,1.3)
		if a[2]:
			_bar(x-15,y-5,30,8,red)
	_bar(5,4,430,124,ink,false)
	if a[1]: _bar(5,bottom,430,127-bottom,Color(paper,.87))
	if left > 5: _bar(5,5,left-5,bottom-5,Color(paper,.87))
	if right < 435: _bar(right,5,435-right,bottom-5,Color(paper,.87))
	_bar(left,4,right-left,bottom-4,red,false)
	for x in [left,right]:
		_line(x-4,4,x+4,4,red,3)
		_line(x-4,bottom,x+4,bottom,red,3)
	_target(Rect2(4,2,432,58),"0")
	_target(Rect2(4,60,432,20),"1")
	_target(Rect2(4,80,432,49),"2")


func _galley(a: Array) -> void:
	var count: int = model.lines.size()
	var h := 120.0/count
	_line(42,4,42,126,Color(red,.51))
	for i in count:
		var py := 6+i*h
		_line(5,py+h,430,py+h,hair)
		_label(8,py+h*.64,"%02d" % (i+1),13,red)
		var text := str(model.lines[i].text)
		_label(54,py+h*.64,text.left(41),14,ink if a[i] else Color(ink,.68))
		if not a[i]:
			_line(52,py+.53*h,377,py+.44*h,red,1.8)
			_line(395,py+.72*h,418,py+.28*h,red,2.4)
		else:
			_path([[400,py+.5*h],[405,py+.63*h],[415,py+.32*h]],red)
		_target(Rect2(4,py,428,h),str(i))

