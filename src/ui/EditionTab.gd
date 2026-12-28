extends Button

## Three small engraved station marks, cut for the date selector.
const P:=preload("res://src/ui/Print.gd")
const TITLE:={"e1919":"After the war","e2019":"Before the warning","modern":"Present day"}
var era:String
var year:String
var selected:bool
var stock:Color
var ink:Color
var tone:Color
var anchor:Vector2
var factor:float


func format(id:String,date:int,on:bool,small:bool) -> void:
	era=id
	year=str(date)
	selected=on
	P.action(self,"link")
	custom_minimum_size=Vector2(202 if small else 240,60 if small else 79)
	size_flags_horizontal=SIZE_EXPAND_FILL
	accessibility_name="%s, %s%s"%[year,TITLE[id],", selected" if on else ""]
	for part in ["normal","hover","pressed"]:
		add_theme_stylebox_override(part,P.style(Color.TRANSPARENT))
	var focus:=P.style(Color.TRANSPARENT,0,0,P.color("key").lightened(.6),2)
	focus.set_expand_margin_all(2.)
	add_theme_stylebox_override("focus",focus)


func _draw() -> void:
	stock=P.color("paper",era) if selected else P.color("stock")
	ink=P.color("ink",era) if selected else P.color("type")
	tone=P.color("mark",era) if selected else P.color("muted")
	if is_hovered() or has_focus():
		stock=stock.lightened(.048 if selected else .093)
	if is_pressed():stock=stock.darkened(.11)
	draw_rect(Rect2(Vector2.ZERO,size),stock)
	draw_rect(Rect2(0,size.y-4,size.x,4),tone if selected else P.color("line"))
	var yp:=clampi(int(size.y*.434),24,36)
	var start:=roundf(size.y*.21)
	var f:=P.font("head",era)
	draw_string(f,Vector2(start,roundf(size.y*.5)),year,HORIZONTAL_ALIGNMENT_LEFT,-1,yp,ink)
	var px:=16 if size.y>74. else 14
	var title:String=TITLE[era]
	var title_f:=P.font("strong",era)
	var extent:=start+title_f.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	draw_string(title_f,Vector2(start,roundf(size.y*.784)),title,HORIZONTAL_ALIGNMENT_LEFT,-1,px,tone)
	factor=minf(size.y/80.,(size.x-extent-8.)/115.)
	if factor<.45:return
	anchor=Vector2(size.x-112.*factor,size.y*.52)
	ink=Color(tone,.81 if selected else .53)
	if era=="e1919":_packet()
	elif era=="e2019":_mast()
	else:_orbit()


func _etch(x:float,y:float,u:float,v:float,w:=1.) -> void:
	draw_line(anchor+Vector2(x,y)*factor,anchor+Vector2(u,v)*factor,ink,maxf(.92,w*factor),true)


func _plate(vertices:Array) -> void:
	var shape:=PackedVector2Array()
	for pair in vertices:shape.append(anchor+Vector2(pair.x,pair.y)*factor)
	draw_colored_polygon(shape,ink)


func _packet() -> void:
	_plate([Vector2(1,5),Vector2(97,4),Vector2(88,14),Vector2(9,14)])
	_etch(16,2,75,2,3.)
	_etch(24,-2,70,-2,4.)
	_etch(23,-19,23,7,1.4)
	_etch(78,-17,78,6,1.5)
	_etch(4,5,23,-16)
	_etch(78,-14,96,5)
	_etch(25,-17,75,-15)
	for i in 3:
		var x:=33.+i*12.
		_etch(x,-5.,x+1.,-12.,6.5)
		_etch(x-1.,-14,x+5.,-14,1.8)
		_etch(x,-17.,x-14.,-22,1.3)
	_etch(65.,.0,65.,-9.,7.)
	_etch(60.,-9,70.,-9.,1.6)
	_etch(3,17,103,17,1.8)
	_etch(-5,20,52,20)
	_etch(27,23,87,23)


func _mast() -> void:
	var c:=anchor+Vector2(51,-4)*factor
	for i in 4:
		var radius:float=(8.+i*7.123)*factor
		for angle in [.0,PI]:
			draw_arc(c,radius,angle-.83,angle+.83,26,ink,1.8,true)
	draw_circle(c,3.75*factor,ink)
	for i in [-1,1]:
		_etch(51.,.0,51.+i*12.,24.,2.7)
		_etch(51.,-3.,51.,23.,1.46)
		_etch(51.+i*2.2,6,51.-i*5.87,12)
		_etch(51.+i*6,12,51.-i*10.,19)
	_etch(28,24,73,24,2.8)
	for i in 4:
		_etch(i*5.,17.-i*4,i*5.,23,2.)
		_etch(86.+i*5.,23,86.+i*5.,5.+i*4,2.)


func _orbit() -> void:
	var c:=anchor+Vector2(52,-1)*factor
	var r:=25.*factor
	draw_arc(c,r,0,TAU,64,ink,1.8,true)
	for j in [-1,1]:
		var path:=PackedVector2Array()
		for i in 49:
			var a:=i*TAU/48.
			path.append(c+Vector2(r*1.957*cos(a),r*.396*sin(a)).rotated(.352*j))
		draw_polyline(path,ink,1.16,true)
		var v:=path[21 if j<0 else 44]
		draw_circle(v,5.6*factor,stock)
		draw_circle(v,3.88*factor,ink)
	_etch(52,-25,52,23)
	for i in 3:
		var x:=37.+i*6.
		_etch(x,-17,x,-12,1.8)
		_etch(104-x,12,104-x,17,1.8)

