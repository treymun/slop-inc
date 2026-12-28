extends Button
const P := preload("res://src/ui/Print.gd")
var primary := false
var note := ""
var small := false
var featured := false
var glow := 0.
var armed := false
var resting := false
var number := ""
var control_id := ""
var current := false
var display_width := 0.


func _ready() -> void:
	focus_mode = Control.FOCUS_ALL
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	for k in ["normal","hover","pressed","disabled","focus","hover_pressed"]:
		add_theme_stylebox_override(k,StyleBoxEmpty.new())
	for k in ["font_color","font_hover_color","font_pressed_color","font_disabled_color","font_focus_color","font_hover_pressed_color"]:
		add_theme_color_override(k,Color.TRANSPARENT)
	add_theme_font_size_override("font_size",12)
	clip_text = true
	resized.connect(queue_redraw)
	focus_entered.connect(_engage)
	focus_exited.connect(_release)
	mouse_entered.connect(_enter)
	mouse_exited.connect(_release)
	visibility_changed.connect(_release)
	button_down.connect(func(): armed=true;queue_redraw())
	button_up.connect(func(): armed=false;queue_redraw())
	set_process(false)


func _enter() -> void:
	if is_visible_in_tree() and not disabled and not has_focus():
		grab_focus()
	_engage()


func _engage() -> void:
	if not current and not disabled:
		current = true
		if Engine.get_process_frames()>18 and is_visible_in_tree():
			AudioManager.play_sfx("ui_hover")
	set_process(true)


func _release() -> void:
	current = has_focus() and is_visible_in_tree()
	set_process(true)


func _process(dt: float) -> void:
	var target:=1. if current else 0.
	resting=GameState.settings.get("reduced_motion",false)
	glow=move_toward(glow,target,1. if resting else dt*9.5)
	queue_redraw()
	if glow==target:
		set_process(false)


func _draw() -> void:
	var y:=size.y*.5
	var scale:=clampf(minf(display_width*.003, size.y/39.),.86,1.24)
	var tint:=Color("f6f2e5")
	var red:=Color("ff7353")
	var hot:=1. if armed else glow
	var move:=0. if resting else 5.5*hot
	var x:=22.+move
	var f:=P.face("Inter-Variable",650 if primary else 520)
	var fs:=roundi((22 if primary else 19)*scale)
	if small:
		f=P.face("IBMPlexMono-SemiBold")
		fs=roundi(15.*scale)
		var c:=Color("c1c9c3").lerp(red,hot)
		draw_string(f,Vector2(0.,y+fs*.345),text,HORIZONTAL_ALIGNMENT_LEFT,size.x,fs,c)
		if hot>0.:
			draw_rect(Rect2(0.,y+fs*.718,minf(size.x-3.,f.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x),1.7),Color(red,hot))
		return
	var col:=tint if primary else Color("d3dbd5")
	var extra:=0. if note=="" else 9.5
	if primary:
		draw_rect(Rect2(0.,1.,size.x,size.y-2.),Color("9d2f20").lerp(Color("c63b23"),hot))
		draw_rect(Rect2(0.,1.,3.,size.y-2.),Color("ff8a66"))
		draw_rect(Rect2(0.,size.y-2.,size.x,1.),Color(1.,.67,.42,.49))
		var arrow:=Vector2(size.x-28.+move*.76,y)
		draw_line(arrow+Vector2(-14,0),arrow,tint,1.72,true)
		draw_polyline(PackedVector2Array([arrow-Vector2(6.6,6.),arrow,arrow+Vector2(-6.6,6.)]),tint,1.74,true)
	else:
		draw_rect(Rect2(0.,1.,size.x,size.y-1.),Color(.24,.32,.30,.52*glow))
		if hot > .01:
			draw_colored_polygon(PackedVector2Array([Vector2(4.,y-5.),Vector2(10.,y),Vector2(4.,y+5.)]),Color(red,hot))
		if featured:
			col=Color("acdfce")
		col=col.lerp(Color.WHITE,hot)
	draw_string(f,Vector2(x,y+fs*.339-extra),text,HORIZONTAL_ALIGNMENT_LEFT,size.x-x-35.,fs,col)
	if note!="":
		draw_string(P.face("IBMPlexMono-Medium"),Vector2(x,y+fs*.339+13.),note,HORIZONTAL_ALIGNMENT_LEFT,size.x-x-27.,roundi(12.7*scale),Color("fff0d6"))
	if not primary and number!="":
		var end_ink:=Color(.92,.93,.88, .77 if featured else (.51+hot*.41))
		if control_id=="Archive":
			end_ink=Color("eeba72").lerp(Color("ffe6c7"),hot)
			var a:=Vector2(roundf(size.x-54.),roundf(y-6.))
			var seal:=a+Vector2(9.5,7.)
			draw_rect(Rect2(a,Vector2(19.,12.)),end_ink,false,1.3,true)
			draw_polyline(PackedVector2Array([a,seal,a+Vector2(19.,0.)]),end_ink,1.3,true)
		draw_string(P.face("IBMPlexMono-Medium"),Vector2(size.x-64.,y+fs*.197),number,HORIZONTAL_ALIGNMENT_RIGHT,48.,roundi(12.4*scale),end_ink)
	if has_focus() and primary:
		draw_rect(Rect2(0.,1.,size.x,size.y-2.),Color(1.,.85,.65,.687),false,1.6)

