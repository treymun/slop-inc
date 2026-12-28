extends Control

## The card is only on screen while real resources are moving. No loop,
## simulated throughput or promise of a remaining number of seconds.
const P:=preload("res://src/ui/Print.gd")
var era:=""
var operation:=""
var line:=""
var phase:=""
var fraction:=0.
var total:=0
var complete:=0
var high:=false


func _ready() -> void:
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func brief(ed:String,action:String,context:String) -> void:
	era=ed
	operation=action
	line=context
	high=P.T._high_contrast()
	queue_redraw()


func update_step(progress:float,done:int,steps:int,topic:String) -> void:
	fraction=clampf(progress,.0,1.)
	complete=done
	total=steps
	phase=topic
	queue_redraw()


func _title(font:Font,copy:String,xy:Vector2,w:float,point:int,col:Color,align:=HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(font,xy,copy,align,int(w),point,col)


func _draw() -> void:
	var ink:=P.color("type",era)
	var accent:=P.color("soft",era)
	var face:=P.font("title",era)
	var stamp:=P.font("label",era)
	var mono:=P.font("number",era)
	var width:=minf(size.x*.62,887.)
	var pt:=Vector2(roundf((size.x-width)*.5),roundf(size.y*.49))
	var density:=clampi(int(size.x/33.),32,57)
	var title:=line if not line.is_empty() else operation
	if era=="e2019":title=title.to_upper()
	while face.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,density).x>width and density>22:density-=1
	var small:=operation.to_upper() if not line.is_empty() else "SLOP INC"
	if era=="e1919":
		var r:=Rect2(pt-Vector2(48,133),Vector2(width+96,266))
		draw_rect(r,Color(accent,.77),false,2.)
		draw_rect(r.grow(-7),Color(accent,.51),false,1.)
		for c in [r.position,r.end,r.position+Vector2(r.size.x,0),r.position+Vector2(0,r.size.y)]:
			draw_circle(c,4.,ink)
		_title(stamp,small,pt+Vector2(0,-63),width,16,accent,HORIZONTAL_ALIGNMENT_CENTER)
		_title(face,title,pt+Vector2(0,9),width,density,ink,HORIZONTAL_ALIGNMENT_CENTER)
	elif era=="e2019":
		var flag:=Rect2(pt-Vector2(0,94),Vector2(102,40))
		draw_rect(flag,P.color("action",era))
		_title(P.font("stamp",era),"SNN",flag.position+Vector2(0,32),flag.size.x,32,ink,HORIZONTAL_ALIGNMENT_CENTER)
		_title(stamp,small,pt+Vector2(120,-63),width-120,18,ink)
		_title(face,title.to_upper(),pt+Vector2(0,9),width,density,ink)
	else:
		for i in 5:
			var h:=float(8+i*5)
			draw_rect(Rect2(pt.x+i*6.,pt.y-66.-h,4.,h),accent if complete*5>=total*i else Color(accent,.28))
		_title(stamp,small,pt+Vector2(46,-66),width-46.,16,accent)
		_title(face,title,pt+Vector2(0,9),width,density,ink)
	var gap:=4.
	var pieces:=maxi(total,1)
	var stride:=(width+gap)/pieces
	for i in pieces:
		var rect:=Rect2(pt.x+i*stride,pt.y+42.,stride-gap,4.)
		draw_rect(rect,Color(accent,.31))
		rect.size.x*=clampf(fraction*pieces-i,.0,1.)
		if rect.size.x>0.:draw_rect(rect,ink if high else accent)
	_title(P.font("body",era),phase,pt+Vector2(0,85),width-118,18,ink)
	if total>1:
		_title(mono,"%02d / %02d"%[complete,total],pt+Vector2(width-112.,85),112,17,accent,HORIZONTAL_ALIGNMENT_RIGHT)

