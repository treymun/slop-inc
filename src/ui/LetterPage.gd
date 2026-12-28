extends Control
## A typed envelope, two pinned positive prints and an unfolded incoming letter.
signal inspect(side:int)
const Ink:=preload("res://src/ui/LetterInk.gd")
const Post:=preload("res://src/ui/DeadLetters.gd")
const Stock:=preload("res://src/ui/ArchiveFinish.gd")
const UI:=preload("res://src/ui/TapeUI.gd")
const RED:=Color("822e20")
const BLUE:=Color("214046")

var _eyes:Array[Button]=[]
var _ref:Array[Label]=[]
var _photos:Array[TextureRect]=[]
var _letter:Dictionary
var _title:Label
var _file:Label
var _seal:Label
var _question:Label
var _body:Label
var _signature:Label
var _ready_pair:=false
var _opened:=false
var _help:=false
var _inset:=0.
var _rule:=0.
var _stamp:=Vector2.ZERO
var _unfold:Tween
var _die:=1.
var _post_scale:=1.


func _ready() -> void:
	texture_repeat=TEXTURE_REPEAT_ENABLED
	mouse_filter=MOUSE_FILTER_IGNORE
	_title=UI.label(self,"",36,UI.STOCK,Stock.INK)
	_file=UI.label(self,"",15,UI.NUMBER,RED)
	_seal=UI.label(self,"",16,UI.NUMBER,RED)
	_question=UI.label(self,"",24,UI.HEAD,Stock.INK)
	_body=UI.label(self,"",20,UI.BODY,BLUE)
	_signature=UI.label(self,"",25,UI.STOCK,Stock.INK)
	_signature.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	for label:Label in [_question,_body]:
		label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		label.text_overrun_behavior=TextServer.OVERRUN_NO_TRIMMING
		label.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	for j in 2:
		var print_image:=TextureRect.new()
		print_image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		print_image.stretch_mode=TextureRect.STRETCH_SCALE
		print_image.mouse_filter=MOUSE_FILTER_IGNORE
		add_child(print_image)
		_photos.append(print_image)
		var title:=UI.label(self,"",18,UI.BODY,BLUE)
		title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		_ref.append(title)
		var eye:=Button.new()
		eye.flat=true
		eye.mouse_default_cursor_shape=CURSOR_POINTING_HAND
		for state in ["normal","hover","pressed","focus"]:
			eye.add_theme_stylebox_override(state,StyleBoxEmpty.new())
		eye.pressed.connect(inspect.emit.bind(j))
		for sig:Signal in [eye.mouse_entered,eye.mouse_exited,eye.focus_entered,eye.focus_exited]:
			sig.connect(queue_redraw)
		add_child(eye)
		_eyes.append(eye)
	resized.connect(_fit)


func present(letter:Dictionary,available:bool,solved:bool,clues:bool,guide:=false) -> void:
	if _unfold:_unfold.kill()
	_impress(1.)
	modulate.a=1.
	_ready_pair=available
	_opened=solved
	_help=clues
	_letter=letter
	_title.text=letter.title
	_file.text="VALE    /    "+str(letter.date)
	_seal.text="DELIVERED" if solved else ("ENCLOSED" if available else "UNCLAIMED")
	_seal.add_theme_color_override("font_color",BLUE if solved else RED)
	var pair:=Post.match_pair(letter) if solved else {}
	for i in 2:
		var row:=Post.address(letter.a if i==0 else letter.b)
		var eye:=_eyes[i]
		eye.visible=solved and not pair.is_empty()
		eye.disabled=not eye.visible
		var code:="A" if i==0 else "B"
		if row.sealed:
			_photos[i].texture=null
			_ref[i].text="%s     /     %s"%[code,row.ref]
			_ref[i].tooltip_text="Still sealed"
			if guide and clues:
				var source:=str(letter.a[0] if i==0 else letter.b[0])
				var lead:=Post.route(source)
				eye.visible=true
				eye.disabled=false
				eye.accessibility_name="%s. %s"%[code,lead.button]
				eye.tooltip_text="Follow %s    /    %s    /    %d"%[code,lead.button,i+1]
				_ref[i].text="%s     /     %s"%[code,lead.button]
			continue
		var picture:=Post.photograph(letter,pair,i) if solved else {}
		if picture.is_empty():
			var jpg:="res://assets/tape_thumbs/"+("film/" if row.film else "vhs/")+str(row.id)+".jpg"
			_photos[i].texture=load(jpg) if ResourceLoader.exists(jpg) else null
			_ref[i].text="%s    /    %03d    %s"%[code,row.no,row.title]
		else:
			_photos[i].texture=picture["print"]
			var label:="%ds %02d"%[floori(float(picture.local)/picture.fps),int(picture.local)%int(picture.fps)]
			_ref[i].text="%s   /   %s     %sf"%[code,row.title,label]
			eye.accessibility_name="Inspect %s at your mark. %d frames per second."%[row.title,picture.fps]
			eye.tooltip_text="Replay %s at your mark    /    %d fps    /    %d"%[row.title,picture.fps,i+1]
		_ref[i].tooltip_text=row.title
	_question.visible=not solved
	_signature.visible=solved
	if solved:
		_body.text=letter.letter
		_signature.text="Kit and Edie Vale" if letter.id=="face" else str(letter.from)+" Vale"
		if letter.id=="face":_signature.text="Kit and Edie Vale     /     No. 6, Bell Street"
	elif available:
		_question.text=letter.clue
		_body.text=("A     "+letter.a_hint+"\nB     "+letter.b_hint) if clues else "A strip of paper in the envelope says to play the two recordings together. Mark the moment they agree and the seal will lift."
	else:
		_question.text="Waiting for the other copy" if _photos[0].texture or _photos[1].texture else "Two recordings are missing"
		_body.text="The mailbag arrived with seven letters trapped inside. Each envelope names two items in the archive. Recover them in play, then return here to compare the copies."
		if clues:
			_question.text="Where to look"
			_body.text=Post.delivery_slip(letter)
	_body.add_theme_font_override("font",UI.TYPE if solved else UI.BODY)
	_fit()


func opened() -> void:
	if bool(GameState.settings.get("reduced_motion",false)) or bool(GameState.settings.get("reduce_flashing",false)):return
	if _unfold:_unfold.kill()
	_unfold=create_tween()
	_impress(0.)
	_unfold.tween_property(self,"modulate:a",1.,.29).from(.83).set_trans(Tween.TRANS_SINE)
	_unfold.tween_method(_impress,0.,1.,.145).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


func _impress(amount:float) -> void:
	_die=amount
	_seal.modulate.a=amount
	_seal.scale=Vector2.ONE*(1.+(1.-_die)*.21)
	queue_redraw()


func _type(l:Label,x:float,y:float,w:float,h:float,size_px:int) -> void:
	var face:=l.get_theme_font("font")
	var pt:=size_px
	while pt>14:
		var measured:=face.get_multiline_string_size(l.text,HORIZONTAL_ALIGNMENT_LEFT,w-5.,pt)
		if measured.y*1.07+7.<h:break
		pt-=1
	l.add_theme_font_size_override("font_size",pt)
	UI.position(l,x,y,w,h)


func _fit() -> void:
	if size.x<200. or _letter.is_empty():return
	var w:=size.x
	var h:=size.y
	var small:=h<582.
	var tight:=w<680.
	_inset=floorf(clampf(w*.056,23.,69.))
	var content:=w-_inset*2.
	var header:=75. if small else (97. if h<770. else 113.)
	var margin:=floorf(header*.18)
	UI.position(_file,_inset,margin-3.,content-144.,21.)
	_file.add_theme_font_size_override("font_size",13 if tight else 15)
	var pt:=25 if tight else (31 if small else 38)
	while pt>21 and UI.STOCK.get_string_size(_title.text,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x>content-160.:pt-=1
	_title.add_theme_font_size_override("font_size",pt)
	UI.position(_title,_inset,margin+17.,content-149.,header-margin-16.)
	UI.position(_seal,w-_inset-122.,header*.5-13.,122.,26.)
	_seal.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_seal.pivot_offset=_seal.size*.5
	_seal.rotation=-.08
	var free:=content-UI.STOCK.get_string_size(_title.text,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x-154.
	_post_scale=minf((free-12.)/83.,minf((header-20.)/63.,1.23))
	_stamp=Vector2(w-_inset-61.,header*.5)
	var top:=header+18.
	var photo_h:=floorf(minf(content*.298,h*(.23 if _opened else .326)))
	var pw:=floorf(photo_h*4./3.)
	for j in 2:
		var x:=_inset+(j+.5)*content*.5
		UI.position(_photos[j],x-pw*.5,top,pw,photo_h)
		UI.position(_eyes[j],x-pw*.5-7.,top-7.,pw+14.,photo_h+14.)
		var space:=content*.5-8.
		var fs:=18
		while fs>13 and UI.BODY.get_string_size(_ref[j].text,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>space:fs-=1
		_ref[j].add_theme_font_size_override("font_size",fs)
		UI.position(_ref[j],x-space*.5,top+photo_h+12.,space,26.)
	_rule=top+photo_h+45.
	var y:=_rule+clampf(h*.038,13.,45.)
	if _opened:
		var foot:=38. if small else 55.
		_type(_body,_inset,y,content,h-y-foot-11.,clampi(roundi(h*.034),18,27))
		_signature.add_theme_font_size_override("font_size",18 if tight else (21 if small else 25))
		UI.position(_signature,_inset,h-foot-7.,content,foot)
	else:
		var question_h:=minf(h*.119,82.)
		_type(_question,_inset,y,content,question_h,clampi(roundi(content*.041),21,32))
		var bottom:=y+question_h+6.
		_type(_body,_inset,bottom,content,h-bottom-13.,clampi(roundi(content*.028),17,23))
	queue_redraw()


func _draw() -> void:
	if size.x<200. or _letter.is_empty():return
	var r:=Rect2(Vector2.ZERO,size)
	draw_rect(Rect2(Vector2(6.,7.),size),Color("140e0a85"))
	Stock.paint(self,r,Stock.PAPER if _opened else Stock.LABEL)
	Stock.bevel(self,r,Color.WHITE,Stock.INK)
	var w:=size.x
	if _opened:
		Ink.folds(self,_letter.from=="Edie")
		Ink.signature(self,_signature,_letter.id)
	for i in int(w/43.):
		var x:=i*43.+4.
		var col:=Color(BLUE,.75) if i%2 else Color(RED,.77)
		draw_colored_polygon(PackedVector2Array([Vector2(x,0),Vector2(x+23.,0),Vector2(x+15.,7.),Vector2(x-4.,7.)]),col)
	draw_line(Vector2(_inset-15.,13.),Vector2(_inset-15.,size.y-13.),Color(RED,.26))
	for y in [_rule,_rule+3.]:
		draw_line(Vector2(_inset,y),Vector2(size.x-_inset,y),Color(Stock.INK,.4),1.)
	for j in 2:
		var print_image:=_photos[j]
		var photo:=print_image.get_rect()
		var eye:=_eyes[j]
		var focus:=eye.visible and (eye.has_focus() or eye.is_hovered())
		draw_rect(Rect2(photo.position+Vector2(2.,4.),photo.size).grow(8.),Color(Stock.INK,.16))
		if focus:draw_rect(photo.grow(11.),Stock.OXIDE)
		draw_rect(photo.grow(8.),Color(Stock.INK,.32))
		draw_rect(photo.grow(7.),Color("f7f2e3"))
		draw_rect(photo.grow(1.),Stock.INK)
		for d in [-1,1]:
			var p:=Vector2(photo.get_center().x+d*photo.size.x*.36,photo.position.y-6.)
			draw_rect(Rect2(p.x-17,p.y-6,34,12),Color("ab976b9a"))
		if print_image.texture:continue
		_envelope(photo,j)
	var seal:=BLUE if _opened else RED
	if _opened and _post_scale>.68 and _die>.56:
		Ink.postmark(self,_letter.id,_stamp-Vector2(76.+42.*_post_scale,0.),_post_scale)
	draw_set_transform(_stamp,-.08,Vector2.ONE*(1.+(1.-_die)*.21))
	for n in [1.,4.]:
		draw_rect(Rect2(-65.-n,-16.-n,130.+2.*n,32.+2.*n),Color(seal,.71*_die),false,1.2)
	draw_set_transform(Vector2.ZERO)


func _envelope(rect:Rect2,j:int) -> void:
	var a:=rect.position
	var b:=rect.end
	var c:=rect.get_center()
	var fold:=Color("8f6740")
	var radius:=floorf(minf(rect.size.x,rect.size.y)*.116)
	var pin:=c+Vector2(0.,radius*.54)
	Stock.paint(self,rect,Stock.PAPER,Color("f0d7ba") if j==0 else Color("e7e2c8"))
	for side in [a.x,b.x]:
		draw_line(Vector2(side,b.y),c,fold,1.5,true)
		draw_line(Vector2(side,b.y-1.),c-Vector2(0,1),Color("efdeba"),1.,true)
	var flap:=PackedVector2Array([a,Vector2(b.x,a.y),pin+Vector2(radius,0),pin-Vector2(radius,0)])
	draw_colored_polygon(flap,Color("dac29b") if j==0 else Color("dbc8a8"))
	draw_polyline(PackedVector2Array([a,pin-Vector2(radius,0),pin+Vector2(radius,0),Vector2(b.x,a.y)]),fold,1.7,true)
	draw_line(Vector2(a.x+4.,a.y+2.),Vector2(b.x-4.,a.y+2.),Color("ffe9c4"),2.)
	var shadow:=PackedVector2Array()
	for n in 60:
		var u:=TAU*n/60.+j
		shadow.append(pin+Vector2(cos(u),sin(u))*radius*(1.196+.056*cos(3.*u+j)+.086*sin(7.*u)))
	draw_colored_polygon(shadow,Color("682916"))
	draw_circle(pin,radius,Color("8a251c"))
	draw_arc(pin,radius*.87,-1.,4.3,44,Color("d4875c"),1.,true)
	draw_arc(pin+Vector2(0,1),radius*.64,.86,5.7,42,Color("551b16"),2.,true)
	draw_string(UI.STOCK,pin+Vector2(-radius,.4*radius),"V",HORIZONTAL_ALIGNMENT_CENTER,2.*radius,int(radius),Color("e9a67d"))
	if rect.size.y>120.:
		var at:=Vector2(b.x-37.,b.y-20.)
		draw_set_transform(at,-.122+.04*j)
		draw_rect(Rect2(-32,-12,64,21),Color(RED,.77),false,1.3)
		draw_string(UI.NUMBER,Vector2(-29,3),"SEALED",HORIZONTAL_ALIGNMENT_CENTER,58.,13,RED)
		draw_set_transform(Vector2.ZERO)

