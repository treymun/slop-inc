extends Control

## The original painted slides remain on the second stop of the instrument.
const P:=preload("res://src/ui/Print.gd")
const Viewer:=preload("res://src/ui/SpecimenViewer.gd")
const GLASS:=preload("res://assets/shaders/black_glass.gdshader")
var view:Viewer
var pane:ColorRect
var rim:Control
var lamp:ShaderMaterial
var stock:Color
var tint:Color
var mark:String
var live:Button
var zero:Button
var radius:=0.
var elapsed:=0.
var edition:=0
var _detail:=false
var _old_slide:=false


func _ready() -> void:
	clip_contents=true
	mouse_filter=MOUSE_FILTER_PASS
	var era:String=ThemeFactory._skin()
	edition=1 if era=="e1919" else (2 if era=="e2019" else 0)
	stock=P.color("raised")
	lamp=ShaderMaterial.new()
	lamp.shader=GLASS
	lamp.set_shader_parameter("ink",stock)
	lamp.set_shader_parameter("edition",edition)
	pane=ColorRect.new()
	pane.material=lamp
	pane.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(pane)
	pane.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	rim=Control.new()
	rim.mouse_filter=MOUSE_FILTER_IGNORE
	rim.draw.connect(_draw_rim)
	add_child(rim)
	rim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	view=Viewer.new()
	add_child(view)
	view.mode_changed.connect(_reset_mode)
	live=P.button(self,"Slide",_slide,"quiet","",14)
	zero=P.button(self,"Reset",_restore,"link","",14)
	live.tooltip_text="Switch between the original glass slide and the rotating model"
	zero.tooltip_text="Restore the opening angle and magnification"
	resized.connect(_fit)
	_fit()
	set_process(not GameState.settings.get("reduced_motion",false))


func _reset_mode(photo:bool) -> void:
	_old_slide=photo
	live.text="Model" if photo else "Slide"
	zero.visible=not photo
	_fit()


func _process(delta:float) -> void:
	if not is_visible_in_tree():return
	elapsed+=minf(delta,.16)
	lamp.set_shader_parameter("tick",elapsed)


func _slide() -> void:
	view.show_slide(not _old_slide)


func _restore() -> void:
	view.reset_angle()


func _fit() -> void:
	if not is_node_ready():return
	radius=minf(size.x*.43,size.y*.5)/(1.185 if edition==1 else 1.108)
	radius=maxf(radius,1.)
	view.size=Vector2.ONE*roundf(radius*(1.75 if _old_slide else 2.05))
	view.position=((size-view.size)*.5).round()
	lamp.set_shader_parameter("span",size)
	lamp.set_shader_parameter("r",radius)
	_detail=size.x*.5-radius*.86>98 and size.y>204.
	live.reset_size()
	zero.reset_size()
	live.position=Vector2(12.,size.y-live.size.y-11.)
	zero.position=Vector2(size.x-zero.size.x-12.,size.y-zero.size.y-11.)
	rim.queue_redraw()


func specimen(art:Texture2D,accent:Color,code:String,activity:=0.) -> void:
	var swap:=mark!="" and mark!=code
	tint=accent
	mark=code
	lamp.set_shader_parameter("light",tint)
	if swap: view.show_slide(false)
	view.display(art,activity)
	_fit()
	if swap and not GameState.settings.get("reduced_motion",false):
		view.modulate.a=.12
		view.create_tween().tween_property(view,"modulate:a",1.,.19)


func _draw_rim() -> void:
	if size.x<95. or size.y<60.:return
	var c:=size*.5
	var r:=radius
	var pen:Color=P.color("soft").lerp(tint,.32)
	var sheen:=Color(pen,.63)
	var mild:=Color(pen,.23)
	var historic:=edition==1
	var metal:=Color("e2bd82") if historic else pen
	for width in [1.,1.034,1.088 if not historic else 1.158]:
		rim.draw_arc(c,r*width,.0,TAU,144,Color(metal,.61 if width<1.05 else .21),1.,true)
	var n:=120 if historic else 80
	for i in n:
		var dir:=Vector2.from_angle(TAU*i/n)
		var limit:=r*(1.057 if historic else 1.035)
		var tip:=limit+r*(.083 if historic else .063)
		var heavy:=i%5==0
		var v:=tip if heavy else limit+r*(.037 if historic else .016)
		rim.draw_line(c+dir*limit,c+dir*v,Color("352512") if historic else (sheen if heavy else mild),1.6 if heavy else 1.,true)
	for i in 4:
		var dir:=Vector2.from_angle(i*TAU*.25)
		var across:=Vector2(-dir.y,dir.x)
		rim.draw_line(c+dir*r*.862,c+dir*r*1.04,sheen,1.3,true)
		for u in [-1.,1.]:
			var p:Vector2=c+dir*r*.937+across*u*.053*r
			rim.draw_line(p,p+dir*r*.032,sheen,1.,true)
	if size.x>290.:
		var cap:=P.font("type" if historic else "number")
		var h:=14 if size.y>246 else 12
		rim.draw_string(cap,Vector2(15,h+12),mark,HORIZONTAL_ALIGNMENT_LEFT,-1,h,metal)
		var text:="PLATE" if _old_slide else ("LENS" if historic else "3D")
		rim.draw_string(cap,Vector2(size.x-91,h+12),text,HORIZONTAL_ALIGNMENT_RIGHT,76,h,metal)
	if not _detail:return
	var gap:=minf(59.,(size.x*.5-r-34.)*.71)
	for j in 2:
		var x:=27. if j==0 else size.x-27.
		var s:=1.-j*2.
		if historic:
			for h in [-1.,1.]:
				var p:=Vector2(x,c.y+h*r*.5)
				rim.draw_circle(p,6.,Color("191611"))
				rim.draw_arc(p,6.,0.,TAU,23,Color(metal,.65),1.,true)
				rim.draw_line(p-Vector2(4.,3.),p+Vector2(4.,3.),sheen,1.,true)
		else:
			for k in range(-12,13):
				var pos:=Vector2(x,roundf(c.y+k*6.))
				var f:=1. if k==0 else (.48 if k%4==0 else .184)
				rim.draw_line(pos, pos+Vector2(f*s*gap,0.),sheen if k%4==0 else mild,1.)

