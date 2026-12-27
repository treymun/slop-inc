extends Button
## A numbered sleeve. Locked entries draw only the container, without
## loading the concealed picture, case name or contact label.
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const UI := preload("res://src/ui/TapeUI.gd")
const THUMBS := "res://assets/tape_thumbs/"
var row: Dictionary
var recovered := false
var chosen := false
var pinned := false
var marked := false
var _image: Texture2D
var _ink := UI.GOLD


func configure(source: Dictionary, unlocked: bool, hint: String) -> void:
	texture_repeat=CanvasItem.TEXTURE_REPEAT_ENABLED
	row=source
	recovered=unlocked
	_ink=UI.accent(row.medium)
	text=""
	clip_text=true
	mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	tooltip_text=hint
	focus_mode=FOCUS_ALL
	var bare := StyleBoxEmpty.new()
	for part in ["normal","hover","disabled","focus","pressed"]:
		add_theme_stylebox_override(part,bare)
	if recovered:
		var path := THUMBS + ("film/" if row.film else "vhs/") + str(row.id) + ".jpg"
		if ResourceLoader.exists(path):
			_image = load(path)
		accessibility_name = "%d, %s, %s" % [row.no,row.title,UI.stock(row.medium)]
		tooltip_text = str(row.title)+"    /    "+UI.stock(row.medium)
	else:
		accessibility_name = "Unrecovered recording %d. %s" % [row.no,hint]
	# Locked sleeves are clickable for guidance but are skipped by grid
	# navigation. Only one keyboard stop is needed for the same hint.
	if not recovered:
		focus_mode=FOCUS_CLICK
	mouse_entered.connect(queue_redraw)
	mouse_exited.connect(queue_redraw)
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)


func _draw() -> void:
	if row.is_empty():return
	var w:=floorf(size.x)
	var active:=has_focus() or is_hovered()
	var film:=bool(row.film)
	var frame:=Rect2(Vector2.ZERO,size)
	var still:=Rect2(6.,6.,w-12.,roundf((w-12.)*.75))
	var selected:=chosen or active
	var flag:=_strip()
	if film:
		draw_rect(frame,Color("5c4932"))
		Finish.paint(self,frame.grow(-1.),Finish.PAPER,Color.WHITE if selected else Color("f9f3eb"))
		Finish.bevel(self,frame.grow(-1.),Color("fff5cd"),Color("9b754d"),1.)
		still=still.grow(-2.)
		draw_rect(still.grow(2.),Color("6d4a2a"))
		draw_rect(still.grow(1.),Color("ead5a7"))
	else:
		draw_rect(frame,Finish.DEPTH)
		Finish.paint(self,frame.grow(-1.),Finish.VULCANITE,Color("e5f5ff") if selected else Color.WHITE)
		Finish.bevel(self,frame.grow(-1.),Color("64737b"),Color("080a0d"))
		if recovered:
			draw_rect(still.grow(2.),Color("030509"))
		for x in [2.,w-4.]:
			for k in 9:
				draw_rect(Rect2(x,11.+float(k)*6.,2.,3.),Color("121617"))
	if recovered and _image:
		draw_texture_rect(_image,still,false)
	elif film:
		_missing_print(still)
	else:
		_cassette(still)
	if film:
		for sign_x:float in [-1.,1.]:
			for sign_y:float in [-1.,1.]:
				var corner:=still.get_center()+still.size*.5*Vector2(sign_x,sign_y)
				corner+=Vector2(sign_x,sign_y)*2.
				var x_leg:=corner-Vector2(sign_x*13.,0.)
				var y_leg:=corner-Vector2(0.,sign_y*13.)
				draw_colored_polygon(PackedVector2Array([corner,x_leg,y_leg]),Color("513620"))
				draw_line(x_leg,y_leg,Color("a8804a"),1.,true)
	var label:=Rect2(5.,still.end.y+4.,w-10.,size.y-still.end.y-9.)
	var ink:=Finish.INK if film else Color("19262b")
	if film:
		for n in [18.,36.,52.]:
			draw_line(label.position+Vector2(0,n),Vector2(label.end.x,label.position.y+n),Color(Finish.INK,.21),1.)
		draw_line(label.position+Vector2(28,0),label.position+Vector2(28,17),Color(Finish.OXIDE,.5),1.)
	else:
		Finish.paint(self,label,Finish.LABEL,Color.WHITE if recovered else Color("c7c5b9"))
		draw_rect(Rect2(label.position,Vector2(5.,label.size.y)),flag)
		draw_line(label.position+Vector2(5.,16.),Vector2(label.end.x,label.position.y+16.),Color(Finish.INK,.26),1.)
	var x0:=label.position.x+(3. if film else 9.)
	var y:=label.position.y+13.
	var date:=str(row.stamp if row.stamp else row.date)
	var stock:=date if film and not date.is_empty() else UI.stock(row.medium)
	if not recovered:stock="SEALED" if film else "OFFLINE"
	draw_string(UI.NUMBER,Vector2(x0,y),"%03d" % int(row.no),HORIZONTAL_ALIGNMENT_LEFT,-1,12,Finish.OXIDE if film else ink)
	draw_string(UI.NUMBER,Vector2(x0+31.,y),stock,HORIZONTAL_ALIGNMENT_LEFT,w-69.,11,ink)
	if pinned or marked:
		var p:=Vector2(w-21.,y-13.)
		draw_colored_polygon(PackedVector2Array([p,p+Vector2(11,0),p+Vector2(11,15),p+Vector2(5,11),p+Vector2(0,15)]),Finish.OXIDE if pinned else Color("2e5964"))
	elif chosen:
		draw_circle(Vector2(w-16.,y-5.),4.,Finish.OXIDE)
	var title:=str(row.title) if recovered else "Unrecovered"
	_title(title,Vector2(x0,y+18.),label.end.x-x0-4.,ink,film)
	if selected:
		var focus:=Color("ffedd0") if has_focus() else (Finish.OXIDE if film else _ink)
		draw_rect(frame,Color("372616") if film else Finish.DEPTH,false,2.)
		draw_rect(frame.grow(-2.),focus,false,2.)
		if chosen:
			var p:=Vector2(7.,7.)
			draw_rect(Rect2(p,Vector2(23.,22.)),Finish.OXIDE if film else flag)
			draw_colored_polygon(PackedVector2Array([p+Vector2(7,5),p+Vector2(7,17),p+Vector2(17,11)]),UI.BONE)


func _strip() -> Color:
	var id:=str(row.id)
	if not recovered:return Color("79878b")
	if id.begins_with("hi_"):return Color("397186")
	if id.begins_with("ev_"):return Color("a05037")
	if id.begins_with("tx_"):return Color("8173a2")
	if id.begins_with("ab_"):return Color("94642c")
	return Color("347363")


func _title(text_in:String, at:Vector2, room:float, colour:Color, film:bool) -> void:
	var font:Font=UI.STOCK if film else UI.BODY
	var pt:=16 if film else 15
	if font.get_string_size(text_in,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x<=room:
		draw_string(font,at,text_in,HORIZONTAL_ALIGNMENT_LEFT,room,pt,colour)
		return
	var cut:=1
	while cut<text_in.length() and font.get_string_size(text_in.left(cut+1),HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x<=room:
		cut+=1
	var space:=text_in.left(cut).rfind(" ")
	if space>0:cut=space
	draw_string(font,at,text_in.left(cut),HORIZONTAL_ALIGNMENT_LEFT,room,pt,colour)
	var rest:=text_in.substr(cut).strip_edges()
	if font.get_string_size(rest,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x>room:
		while rest.length()>1 and font.get_string_size(rest+"…",HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x>room:
			rest=rest.left(-1)
		rest+="…"
	draw_string(font,at+Vector2(0.,16.),rest,HORIZONTAL_ALIGNMENT_LEFT,room,pt,colour)


func _missing_print(r: Rect2) -> void:
	Finish.paint(self,r,Finish.CLOTH,Color("c8b18e"))
	var c:=r.get_center()
	var radius:=minf(36.,r.size.y*.32)
	draw_circle(c,radius+1.,Color("392a19"))
	draw_arc(c,radius,0,TAU,52,Color("896944"),1.5,true)
	draw_circle(c,5.,Color("a28458"))
	for i in 5:
		var p:=c+Vector2.UP.rotated(TAU*.2*i)*radius*.58
		draw_circle(p,radius*.26,Color("80643c"))
	var angle:=float(int(row.no)%5)*.023-.12
	draw_set_transform(c,angle)
	var strip:=Rect2(-r.size.x*.38,-10.,r.size.x*.76,21.)
	Finish.paint(self,strip,Finish.PAPER)
	draw_rect(strip.grow(-2.),Color(Finish.OXIDE,.67),false,1.)
	draw_string(UI.TYPE,Vector2(strip.position.x,5.),"HELD BACK",HORIZONTAL_ALIGNMENT_CENTER,strip.size.x,13,Finish.OXIDE)
	draw_set_transform(Vector2.ZERO)


func _cassette(r: Rect2) -> void:
	var c:=r.get_center()
	var box:=Rect2(r.position.x+3.,c.y-r.size.x*.298,r.size.x-6.,r.size.x*.596)
	var offset:=float(int(row.no)%7)/7.
	var radius:=floorf(box.size.x*.152)
	draw_rect(box.grow(2.),Color("090c0f"))
	Finish.paint(self,box,Finish.STEEL,Color("a2a6a6"))
	Finish.bevel(self,box,Color("566369"),Finish.DEPTH,1.)
	for i in 4:
		draw_rect(Rect2(box.position.x+8.,box.position.y+4.+i*2.,box.size.x-16.,1.),Color("141b20"))
	var well:=Rect2(box.position+Vector2(5.,16.),box.size-Vector2(10.,31.))
	draw_rect(well,Color("0c1015"))
	Finish.bevel(self,well,Color.BLACK,Finish.EDGE)
	for side in [-1.,1.]:
		var centre:=c+Vector2(box.size.x*.258*float(side),1.)
		var rr:=radius*(1.1+.33*(offset-.5)*float(side))
		draw_circle(centre,rr,Color("332f29"),true,-1.,true)
		for rad in [rr,rr*.85,rr*.75]:
			draw_arc(centre,rad,0,TAU,28,Color("4d453d"),1.,true)
		draw_circle(centre,radius*.58,Color("7e8889"),true,-1.,true)
		draw_circle(centre,radius*.34,Color("14191d"),true,-1.,true)
		for k in 6:
			var tooth:=Vector2.UP.rotated(offset+TAU*float(k)/6.)
			draw_line(centre+tooth*radius*.22,centre+tooth*radius*.37,UI.SUB,1.5,true)
		for side_y:float in [-1.,1.]:
			Finish.screw(self,c+Vector2(float(side)*(box.size.x*.5-5.),side_y*(box.size.y*.5-5.)),false,side_y*.71,2.)
	draw_rect(Rect2(c-Vector2(11.,well.size.y*.5),Vector2(22.,well.size.y)),Color("233036"))
	draw_string(UI.NUMBER,c+Vector2(-13.,5.),"SP",HORIZONTAL_ALIGNMENT_CENTER,26.,12,UI.FOOT)
	var stamp:=Rect2(c.x-27.,box.end.y-13.,54.,10.)
	draw_rect(stamp,Color("a2a6a1"))
	draw_string(UI.NUMBER,stamp.position+Vector2(0.,8.),"B / %03d"%row.no,HORIZONTAL_ALIGNMENT_CENTER,54.,9,Finish.DEPTH)

