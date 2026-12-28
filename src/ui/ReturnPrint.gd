extends Control
## The outline on the packet is stationery. A print only appears after
## the reader successfully threads the recording.
const Ink:=preload("res://src/ui/ArchiveFinish.gd")
const UI:=preload("res://src/ui/TapeUI.gd")
const BLUE:=Color("204649")
const FADE:=Color("326562")
const PAPER:=Color("f0deb2")
var film:=false
var serial:=""
var cover:Texture2D


func show_copy(ticket:Dictionary,recovered:bool) -> void:
	cover=null
	film=ticket.get("source",{}).get("film",false)
	serial="" if ticket.is_empty() else "%03d"%ticket.number
	if recovered:
		var path:="res://assets/tape_thumbs/%s/%s.jpg"%["film" if film else "vhs",ticket.source.id]
		if ResourceLoader.exists(path):cover=load(path)
	queue_redraw()


func _draw() -> void:
	if size.x<=10. or size.y<=10.:return
	var s:=minf(size.x/480.,size.y/220.)
	var centre:=size*.5
	draw_set_transform(centre,0.,Vector2.ONE*s)
	if cover:
		draw_set_transform(centre,-.041,Vector2.ONE*s)
		draw_rect(Rect2(-131,-91,270,199),Color("563d25",.3))
		draw_rect(Rect2(-133,-96,266,193),Color("fff6df"))
		draw_texture_rect(cover,Rect2(-121,-90,242,181.5),false)
		for i in [-1.,1.]:
			draw_set_transform(centre+Vector2(121*i,-74*i)*s,-.48,Vector2.ONE*s)
			draw_rect(Rect2(-44,-11,88,22),Color("ccaf69",.76))
			draw_line(Vector2(-43,9),Vector2(44,9),Color("f8e1b6",.71),1.)
	else:
		# Shallow offset overprint, like the blue spot ink in the ledger.
		for x in 18:
			var a:=Vector2(-173.+x*19.,-83.)
			draw_line(a,a+Vector2(46.,165.),Color(FADE,.14),.9,true)
		if film:_reel()
		else:_tape()
	draw_set_transform(Vector2.ZERO)


func _reel() -> void:
	var c:=Vector2(-22.,0.)
	for r in [102.,98.,88.,84.,80.,76.]:
		draw_arc(c,r,0,TAU,80,BLUE,1.4 if r!=98. else 4.,true)
	draw_circle(c,75.,BLUE,true,-1.,true)
	for i in 6:
		var p:=c+Vector2.from_angle(.4+i*PI/3.)*48.
		draw_circle(p,21.,PAPER,true,-1.,true)
		draw_arc(p,18.,.55,3.81,30,FADE,1.5,true)
	for r in [19.,10.,6.]:
		draw_arc(c,r,0.,TAU,32,PAPER,1.4,true)
	draw_rect(Rect2(c-Vector2(3.,4.),Vector2(6.,8.)),PAPER)
	# Tail curls back through the winding bench.
	var tail:=PackedVector2Array()
	var edge:=PackedVector2Array()
	for i in 73:
		var t:=i/72.
		var point:=Vector2(-46.+243.*t,88.-60.*t*t+19.*sin(t*TAU))
		tail.append(point)
		edge.append(point+Vector2(-1,10))
		if i%2==0:draw_line(point,point+Vector2(-1,10),BLUE,1.5,true)
	draw_polyline(tail,BLUE,2.,true)
	draw_polyline(edge,BLUE,2.,true)


func _tape() -> void:
	var r:=Rect2(-158,-84,316,168)
	draw_rect(Rect2(-153,-78,316,168),Color(BLUE,.47))
	draw_rect(r,BLUE)
	draw_rect(r.grow(-6.),PAPER,false,1.5)
	draw_line(Vector2(-158,-57),Vector2(158,-57),PAPER,2.)
	for y in 4:
		draw_line(Vector2(-142,-74+y*3),Vector2(65,-74+y*3),PAPER,1.)
	for side in [-1.,1.]:
		var c:=Vector2(93*side,5)
		draw_rect(Rect2(c-Vector2(43,42),Vector2(86,84)),PAPER)
		for i in (10 if side<0 else 5):
			draw_arc(c,18.+i*2.25,0.,TAU,38,BLUE,1.6,true)
		for i in 7:
			var dir:=Vector2.from_angle(i*TAU/7.)
			draw_line(c+dir*9.,c+dir*15.,BLUE,3.,true)
		for y in 17:
			draw_line(Vector2(140*side,-41+y*6),Vector2(148*side,-41+y*6),PAPER,1.)
		draw_circle(Vector2(135*side,67),5.,PAPER,true,-1.,true)
		draw_circle(Vector2(135*side,67),3.,BLUE,true,-1.,true)
	draw_rect(Rect2(-42,-38,84,86),PAPER)
	draw_rect(Rect2(-39,-34,78,78),BLUE,false,1.)
	draw_string(UI.NUMBER,Vector2(-39,-11),"COPY",HORIZONTAL_ALIGNMENT_CENTER,78.,16,BLUE)
	draw_string(UI.TYPE,Vector2(-40,25),serial if serial!="" else "///",HORIZONTAL_ALIGNMENT_CENTER,80.,31,Ink.OXIDE)
	draw_rect(Rect2(-105,60,210,16),PAPER,false,1.3)
	for x in range(-100,100,5):
		draw_line(Vector2(x,62),Vector2(x,73),PAPER,2.)
