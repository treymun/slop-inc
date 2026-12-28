extends Control
## Wood type
## breaks on the thinnest strokes and shows an orange registration pass.
const P := preload("res://src/ui/Print.gd")
const PAPER := Color("f7f2df")
const VERMILION := Color("ff5c3d")
var h := 0.


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)
	set_process(false)


func _draw() -> void:
	if minf(size.x,size.y)<2.:
		return
	var tall := P.face("Oswald-Variable",700,-3)
	var call := P.face("Oswald-Variable",630,-1)
	var ink := Color("100f0e")
	var point := 128
	var title := "SLOP"
	var real := tall.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,point).x
	var w := real+124.
	h=minf(size.x/w,size.y/128.)
	draw_set_transform(Vector2(0.,maxf(0.,size.y-h*126.)*.52),.0,Vector2.ONE*h)
	# Registration, then the main impression.
	draw_string(tall,Vector2(-1.26,103.5),title,HORIZONTAL_ALIGNMENT_LEFT,-1.,point,Color(VERMILION,.54))
	draw_string(tall,Vector2(-3,102),title,HORIZONTAL_ALIGNMENT_LEFT,-1.,point,PAPER)
	var x:=real+8.
	var rw:=call.get_string_size("INC",HORIZONTAL_ALIGNMENT_LEFT,-1.,67).x
	draw_colored_polygon(PackedVector2Array([Vector2(x,47.),Vector2(x+rw+16.,43.),
		Vector2(x+rw+16.2,100.),Vector2(x+.4,104.)]),VERMILION)
	draw_set_transform(Vector2((x+7.)*h,maxf(0.,size.y-h*126.)*.52+h*96),-.033,Vector2.ONE*h)
	draw_string(call,Vector2.ZERO,"INC",HORIZONTAL_ALIGNMENT_LEFT,-1.,67,ink)
	draw_set_transform(Vector2(0.,maxf(0.,size.y-h*126.)*.52),.0,Vector2.ONE*h)
	var gen:=RandomNumberGenerator.new()
	gen.seed=18041917
	for i in 365:
		var top:=gen.randf_range(13.,101.)
		var ox:=gen.randf_range(1.,real+rw+22.)
		if ox>real and top<48.:
			continue
		var dist:=gen.randf_range(.16,.89)
		draw_rect(Rect2(ox,top,dist*gen.randf_range(1.,5.3),dist),Color(ink,gen.randf_range(.17,.78)))
	# Horizontal pressure streaks in the distressed type.
	for y in [24.6,66.1,86.4,94.6]:
		var from:=gen.randf_range(17.,real*.61)
		draw_rect(Rect2(from,y,gen.randf_range(.0,.57)*real,.63), Color(ink,.38))
	draw_rect(Rect2(6.,118.,real+rw+11.,1.56),Color(PAPER,.71))
	draw_rect(Rect2(6.,118.,65.,1.56),VERMILION)
	for i in range(6):
		draw_line(Vector2(real+21.+i*13.,23.),Vector2(real+15.+i*13.,35.), Color(PAPER,.77),3.,true)

