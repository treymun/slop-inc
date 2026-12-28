extends Button

## Hand-cut instrument legends. Keep actual button semantics for focus,
## assistive technology and gamepad navigation.
const P:=preload("res://src/ui/Print.gd")
var edition:=""
var kind:=""
var symbol:=""
var style:=""
var lit:=false
var first:=""
var second:=""
var kbd:=""
var ink: Color
var stock: Color
var flare: Color
var secondary: Color
var focus:=0.
var _hot:=false
var _origin:Vector2
var _unit:float
var _pen:Color


static func add(host:Node,id:String,mark:String,span:float,height:float,action:Callable,offset:="",subtitle:="",key:="",variant:=""):
	var b:=new()
	b.name=id
	b.edition=P.T._skin()
	b.symbol=mark
	b.kind=id
	b.style=variant
	b.custom_minimum_size=Vector2(span,height)
	b.copy(offset,subtitle,key)
	b.focus_mode=Control.FOCUS_ALL
	if action.is_valid():b.pressed.connect(action)
	host.add_child(b)
	return b


func copy(a:String,b:="",hint:="") -> void:
	if a==first and b==second and hint==kbd:return
	first=a
	second=b
	kbd=hint
	text=(first+" "+second+" "+kbd).strip_edges()
	accessibility_name=text
	queue_redraw()


func select(want:bool) -> void:
	if lit==want:return
	lit=want
	queue_redraw()


func _ready() -> void:
	for k in ["normal","hover","pressed","hover_pressed","focus","disabled"]:
		add_theme_stylebox_override(k,StyleBoxEmpty.new())
	for k in ["font_color","font_focus_color","font_pressed_color","font_disabled_color","font_hover_color","font_hover_pressed_color"]:
		add_theme_color_override(k,Color.TRANSPARENT)
	add_theme_font_size_override("font_size",9)
	clip_text=true
	mouse_default_cursor_shape=CURSOR_POINTING_HAND
	mouse_entered.connect(_start)
	mouse_exited.connect(_start)
	focus_entered.connect(_start)
	focus_exited.connect(_start)
	button_up.connect(queue_redraw)
	button_down.connect(queue_redraw)
	visibility_changed.connect(_start)
	set_process(false)


func _start() -> void:
	var active:bool=(is_hovered() or has_focus() and GameState.keyboard_nav_active()) and is_visible_in_tree() and not disabled
	if active and not _hot:AudioManager.play_sfx("ui_hover")
	_hot=active
	set_process(true)


func _process(dt:float) -> void:
	var target:=1. if _hot else 0.
	focus=move_toward(focus,target,1. if GameState.settings.get("reduced_motion",false) else 11.*dt)
	queue_redraw()
	if focus==target:set_process(false)


func _at(x:float,y:float) -> Vector2:
	return _origin+Vector2(x,y)*_unit


func _line(x:float,y:float,u:float,v:float,w:=1.7) -> void:
	draw_line(_at(x,y),_at(u,v),_pen,w*_unit,true)


func _arc(x:float,y:float,r:float,s:=0.,e:=TAU,w:=1.7) -> void:
	draw_arc(_at(x,y),r*_unit,s,e,42,_pen,w*_unit,true)


func _dot(x:float,y:float,r:float) -> void:
	draw_circle(_at(x,y),r*_unit,_pen,true,-1.,true)


func _box(x:float,y:float,w:float,h:float,full:=false) -> void:
	draw_rect(Rect2(_at(x,y),Vector2(w,h)*_unit),_pen,full,-1. if full else 1.4*_unit,true)


func _triangle(x:float,l:float=10.) -> void:
	draw_colored_polygon(PackedVector2Array([_at(x,-7.),_at(x+l,0.),_at(x,7.)]),_pen)


func _symbol(mark:String,at:Vector2,unit:float,c:Color) -> void:
	_unit=unit
	_origin=at
	_pen=c
	match mark:
		"news":
			if edition=="e1919":
				_box(-11,-7,22,14)
				for i in 5:
					_dot(-8+i*4,-4,1.)
					_dot(-8+i*4,4,1.)
				_line(-6,0,7,0,1.1)
			else:
				_dot(0,0,2.8)
				for r in [6.,10.5]:
					_arc(0,0,r,-.95,.95)
					_arc(0,0,r,PI-.95,PI+.95)
		"feed":
			for i in 5:_line(-8+i*4,7,-8+i*4,3-i*3,2.2)
		"globe":
			_arc(0,0,9.5)
			_line(-9,0,9,0,1.27)
			for s in [-1.,1.]:
				var pts:=PackedVector2Array()
				for i in 20:
					var a:=PI*float(i)/19.
					pts.append(_at(s*4.3*sin(a),9.5*cos(a)))
				draw_polyline(pts,_pen,1.3*_unit,true)
		"map":
			for s in [-1.,1.]:
				_line(-10,s*7+1,-3,s*7-1)
				_line(-3,s*7-1,3,s*7+1)
				_line(3,s*7+1,10,s*7-1)
			for i in [-10,-3,3,10]:
				var h:=1 if i in [-10,3] else -1
				_line(i,h-7,i,h+7)
		"layers":
			for i in [-4.,1.,6.]:
				_line(-10,i,0,i+4.8)
				_line(0,i+4.8,10,i)
			_line(-10,-4,0,-8.8)
			_line(0,-8.8,10,-4)
		"search":
			_arc(-2.5,-2.5,6.6)
			_line(2,2,9,9,2.5)
		"pause":
			_box(-6,-7,4,14,true)
			_box(2,-7,4,14,true)
		"run":_triangle(-4,10.)
		"next":
			_triangle(-6,10.)
			_line(6,-7,6,7,2.3)
		"skip":
			_triangle(-10,9.)
			_triangle(-1,9.)
			_line(10,-7,10,7,1.8)
		"menu":
			for y in [-6,0,6]:_line(-9,y,9,y,2)
		"evolve":
			_arc(0,0,11.,-.75,4.8,1.1)
			for a in [-1,1]:
				var curve:=PackedVector2Array()
				for i in 17:
					var y:=float(i-8)
					curve.append(_at(4.*a*cos(.4*y),y))
				draw_polyline(curve,_pen,1.6*_unit,true)
			for i in [-6,-1,1,6]:_line(-2.7,i,2.7,i,1.2)
		"services":
			_line(-7,6,0,-7)
			_line(0,-7,7,6)
			_line(-7,6,7,6)
			_dot(-7,6,3.4)
			_dot(0,-7,3.4)
			_dot(7,6,3.4)
		"case":
			_box(-10,-5.2,20,13.)
			_line(-8,-8,-1,-8)
			_line(-8,-8,-10,-5.2)
			_line(-1,-8,1,-5.2)
			_line(-6,-1,6,-1,1.3)
			_line(-6,3,1,3,1.3)
		"mail":
			_box(-10,-6.7,20,13.4)
			_line(-10,-6.7,0,1.5)
			_line(0,1.5,10,-6.7)
		"chart":
			_line(-10,-9,-10,8)
			_line(-10,8,10,8)
			for j in 4:
				var h:float=[4.,9.,7.,15.][j]
				_box(-7.+4.6*j,5.-h,2.6,h,true)
		"bell":
			_arc(0,-1,6,PI,TAU)
			_line(-6,-1,-8,5)
			_line(6,-1,8,5)
			_line(-8,5,8,5)
			_arc(0,6,2.7,.18,PI-.18)
			_dot(0,-8,1.7)
		"target":
			_arc(0,0,7.)
			_dot(0,0,2.5)
			for s in [-1.,1.]:
				_line(0,5*s,0,11*s)
				_line(5*s,0,11*s,0)
		"close":
			_line(-6,-6,6,6,1.7)
			_line(6,-6,-6,6,1.7)
		"check":
			_line(-7,0,-2,6,2.4)
			_line(-2,6,8,-7,2.4)


func _line_text(value:String,role:String,px:int,center:float,x:float,width:float,c:Color,align:=HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if width<=1. or value=="":return
	var font:=P.font(role,edition)
	var copy_text:=value
	while copy_text.length()>1 and font.get_string_size(copy_text,align,-1,px).x>width:
		if px>(13 if role=="number" else 14) and role!="mono":
			px-=1
		else:
			var left:=1
			var right:=copy_text.length()-1
			while left<right:
				var mid:=(left+right+1)/2
				if font.get_string_size(copy_text.left(mid)+"…",align,-1,px).x<=width:left=mid
				else:right=mid-1
			copy_text=copy_text.left(left).strip_edges()+"…"
			break
	var baseline:=roundf(center+(font.get_ascent(px)-font.get_descent(px))*.5)
	draw_string(font,Vector2(x,baseline),copy_text,align,width,px,c)


func _draw() -> void:
	var fg:=P.color("type",edition)
	var bg:=P.color("stock",edition)
	var bright:=P.color("soft",edition)
	var paper:=edition=="e1919"
	var mark:=style in ["emblem","main"] or lit and style=="important"
	var reverse:=lit and not mark or style=="ivory"
	stock=P.color("action",edition) if mark else (P.color("paper",edition) if reverse else bg)
	ink=Color.WHITE if mark else (P.color("ink",edition) if reverse else fg)
	secondary=P.color("mark",edition) if reverse else (Color("ffe2cf") if mark else bright)
	flare=P.color("key",edition)
	stock=stock.lerp(ink,.09*focus)
	if disabled:
		ink=ink.lerp(stock,.37)
		secondary=secondary.lerp(stock,.28)
	elif button_pressed:
		stock=stock.lerp(ink,.16)
	var box:=Rect2(Vector2.ZERO,size)
	draw_rect(box,stock)
	if style in ["flat","important","tool","contact"] and not lit:
		draw_rect(box.grow(-.5),P.color("line"),false,1.)
	if paper and height_ok() and style!="plain":
		draw_rect(box.grow(-3.5),Color(ink,.31),false,1.)
	if edition=="e2019" and mark:
		var b:=size.x
		draw_colored_polygon(PackedVector2Array([Vector2(b-16,0),Vector2(b,0),Vector2(b,size.y),Vector2(b-31,size.y)]),Color(ink,.065))
	if focus>0.0:
		draw_rect(Rect2(0,size.y-2.4,size.x,2.4),Color(ink if reverse else flare,focus))
	if not disabled and has_focus() and GameState.keyboard_nav_active():
		draw_rect(box.grow(-1.25),ink,false,2.)
	var y:=size.y*.5+(1. if button_pressed and not disabled else 0.)
	var left:=13.
	if style=="emblem":
		if edition=="modern":
			_symbol("news",Vector2(23,y),1.14,ink)
			_line_text("FEED","number",17,y-6.,43.,size.x-46.,ink)
			_line_text(GameState.map_key("B")+"   /   AIR","mono",11,y+12.,43.,size.x-45.,secondary)
		elif edition=="e2019":
			_line_text("SNN","stamp",32,y-6.,0,size.x,ink,HORIZONTAL_ALIGNMENT_CENTER)
			_line_text("WORLD  /  "+GameState.map_key("B"),"label",11,y+16.,0,size.x,ink,HORIZONTAL_ALIGNMENT_CENTER)
		else:
			_line_text("The Wire","head",21,y-5.,0,size.x,ink,HORIZONTAL_ALIGNMENT_CENTER)
			_line_text("POST   /   "+GameState.map_key("B"),"mono",11,y+14.,0,size.x,secondary,HORIZONTAL_ALIGNMENT_CENTER)
		return
	if style=="only":
		if symbol!="":_symbol(symbol,Vector2(size.x*.5,y),1.,ink)
		else:_line_text(first,"number",16,y,1,size.x-2.,ink,HORIZONTAL_ALIGNMENT_CENTER)
		return
	if not symbol.is_empty():
		var scale_factor:=1.48 if style=="main" or style=="ivory" else (1.04 if second!="" else .88)
		var offset:=4. if style in ["main","ivory"] else 0.
		var pos:=Vector2(22.+offset,y)
		if first=="":pos.x=.5*size.x
		_symbol(symbol,pos,scale_factor,ink if mark or second=="" else secondary)
		left=41.+offset*2.
	var w:=size.x-left-11.
	if kbd!="":
		var key_size:=maxf(23.,P.font("mono",edition).get_string_size(kbd,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x+11.)
		var ky:=y-(8. if second!="" else 0.)
		draw_rect(Rect2(size.x-key_size-9.,ky-9.,key_size,18.),Color(ink,.33),false,1.)
		_line_text(kbd,"mono",12,ky,size.x-key_size-9.,key_size,ink,HORIZONTAL_ALIGNMENT_CENTER)
		w-=key_size+7.
	if second!="":
		_line_text(first,"head" if style in ["main","ivory"] else "strong",23 if style in ["main","ivory"] else 16,y-9.,left,w,ink)
		_line_text(second,"number" if style in ["main","ivory"] else "body",15 if style in ["main","ivory"] else 14,y+11.,left,size.x-left-10.,secondary)
	elif first!="":
		_line_text(first,"strong",15,y,left,w,ink,HORIZONTAL_ALIGNMENT_CENTER if symbol=="" else HORIZONTAL_ALIGNMENT_LEFT)


func height_ok() -> bool:
	return size.y>=45.

