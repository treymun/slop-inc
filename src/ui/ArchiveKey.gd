extends Button
## Raised steel or brass keys beneath the work lamp. The top tabs have
## shoulders so their lower lip joins the active drawer.
const UI := preload("res://src/ui/TapeUI.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
var tab:=false
var film:=false
var lit:=false
var point:=15
var index:=-1


static func build(parent:Node,caption:String,action:Callable,hint:="",pt:=15):
	var b:=new()
	b.text=caption
	b.accessibility_name=caption
	b.tooltip_text=hint
	b.point=pt
	b.clip_text=true
	b.focus_mode=Control.FOCUS_ALL
	b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	b.texture_repeat=CanvasItem.TEXTURE_REPEAT_ENABLED
	var bare:=StyleBoxEmpty.new()
	for state in ["normal","hover","pressed","disabled","focus"]:
		b.add_theme_stylebox_override(state,bare)
	for attr in ["font_color","font_hover_color","font_pressed_color","font_hover_pressed_color","font_focus_color","font_disabled_color"]:
		b.add_theme_color_override(attr,Color.TRANSPARENT)
	b.add_theme_font_size_override("font_size",9)
	b.pressed.connect(action)
	parent.add_child(b)
	b.mouse_entered.connect(b.queue_redraw)
	b.mouse_exited.connect(b.queue_redraw)
	b.focus_entered.connect(b.queue_redraw)
	b.focus_exited.connect(b.queue_redraw)
	return b


func face(period:bool,active:=false,slot:=-1):
	film=period
	lit=active
	tab=slot>=0
	index=slot
	accessibility_name=text+(", selected" if active else "")
	queue_redraw()


func _draw() -> void:
	var w:=size.x
	var h:=size.y
	if w<3. or h<3.:return
	var accent:=Finish.GILT if film else Finish.TUNGSTEN
	var colour:Color
	var font:Font=UI.STOCK if film else UI.BODY
	var fs:=point+(1 if film else 0)
	var base:=0.
	var inset:=6.
	if tab:
		var y:=2.0 if lit else 8.0
		var shadow:=Color("27190f") if film else Finish.DEPTH
		var cut:=7.0 if film else 4.
		var polygon:=PackedVector2Array([Vector2(0,h),Vector2(2,y+cut),Vector2(cut+2.,y),Vector2(w-cut-2.,y),Vector2(w-2.,y+cut),Vector2(w,h)])
		draw_colored_polygon(polygon,shadow)
		for i in 4:polygon[1+i]+=Vector2(1. if i<2 else -1.,1.)
		if film:
			var shade:=Color("ddc69a") if lit else Color("967954")
			draw_colored_polygon(polygon,shade)
			Finish.paint(self,Rect2(4,y+cut,w-8,h-y-cut),Finish.PAPER,Color("f3eddf") if lit else Color("ac9a80"))
			colour=Color("321f10")
			var edge:=Color("ffdfad") if lit else Color("c3a871")
			draw_polyline(polygon,edge,1.,true)
			if lit:
				draw_line(Vector2(10.,y+5.),Vector2(w-10.,y+5.),Finish.OXIDE,2.)
			else:
				draw_rect(Rect2(0,h-4,w,4),Color(0.,0.,0.,.28))
		else:
			draw_colored_polygon(polygon,Color("42535b") if lit else Color("263039"))
			draw_polyline(polygon,Color("647782") if lit else Color("445059"),1.,true)
			colour=Color("171a18") if lit else Color("d3dce1")
			var strip:=Rect2(5,y+6,w-10,h-y-10)
			draw_rect(strip.grow(1.),Finish.DEPTH)
			if lit:Finish.paint(self,strip,Finish.LABEL)
			else:draw_rect(strip,Color("151f26"))
			var flag:Color=[Color("db6944"),Color("dcb151"),Color("5bada5"),Color("6c98b3")][clampi(index,0,3)]
			draw_rect(Rect2(strip.position,Vector2(4.,strip.size.y)),flag)
			if lit:
				draw_rect(Rect2(w*.39,y+1,w*.22,2),accent)
		if is_hovered():draw_colored_polygon(polygon,Color(1.,1.,1.,.13))
		if has_focus():draw_polyline(polygon,UI.BONE,2.,true)
		base=y*.5
		inset=10.
	else:
		colour=Finish.cap(self,film,lit,is_pressed(),is_hovered(),has_focus(),disabled)
		if is_pressed():base+=1.
		if film and lit:
			font=UI.HEAD
	var room:=maxf(5.,w-2.*inset)
	while fs>11 and font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>room:fs-=1
	base+=h*.5+(font.get_ascent(fs)-font.get_descent(fs))*.50
	draw_string(font,Vector2(inset,roundf(base)),text,HORIZONTAL_ALIGNMENT_CENTER,room,fs,colour)

