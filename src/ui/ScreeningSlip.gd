extends Control
## A printed running order. Keep the short source description beside
## the picture and only the next two contact prints in memory.
signal selected(i: int)
signal hold_at(frame: int)
var strip:=preload("res://src/ui/ScreeningStrip.gd").new()
const UI := preload("res://src/ui/TapeUI.gd")
const Stock := preload("res://src/ui/ArchiveFinish.gd")

var _head: Label
var _duration: Label
var _stamp: Label
var _title: Label
var _address: Label
var _receipt: Label
var _next: Label
var _rows: Array[Button]=[]
var _lines: Array[Label]=[]
var _numbers: Array[Label]=[]
var _thumbs: Array[TextureRect]=[]
var _total:=0.
var _page:=-1
var _film:=false
var _left:=0
var _text:=Color.WHITE
var _rust:=Color.WHITE
var _group:=0.
var _mark:=0.
var _inset:=17.


func _ready() -> void:
	texture_repeat=TEXTURE_REPEAT_ENABLED
	clip_contents=true
	_head=UI.label(self,"",15,UI.NUMBER)
	_duration=UI.label(self,"",13,UI.NUMBER)
	_duration.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_stamp=UI.label(self,"",15,UI.NUMBER)
	_title=UI.label(self,"",28,UI.HEAD)
	_address=UI.label(self,"",18,UI.BODY)
	_receipt=UI.label(self,"",18,UI.BODY)
	for label:Label in [_title,_address,_receipt]:
		label.clip_text=false
		label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		label.text_overrun_behavior=TextServer.OVERRUN_NO_TRIMMING
	_next=UI.label(self,"",14,UI.NUMBER)
	add_child(strip)
	strip.chosen.connect(func(frame):hold_at.emit(frame))
	for i in 2:
		var b:=Button.new()
		b.flat=true
		b.clip_text=true
		b.focus_mode=FOCUS_ALL
		b.mouse_default_cursor_shape=CURSOR_POINTING_HAND
		b.add_theme_stylebox_override("normal",StyleBoxEmpty.new())
		b.add_theme_stylebox_override("hover",UI.plate(Color("60401319"),Color("56422a"),0))
		b.add_theme_stylebox_override("pressed",UI.plate(Color("60401340"),Color("56422a"),0))
		var ring:=UI.plate(Color.TRANSPARENT,Stock.OXIDE,0)
		ring.set_border_width_all(2)
		b.add_theme_stylebox_override("focus",ring)
		b.pressed.connect(_jump.bind(i+1))
		add_child(b)
		var print_image:=TextureRect.new()
		print_image.mouse_filter=Control.MOUSE_FILTER_IGNORE
		print_image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		print_image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		b.add_child(print_image)
		_thumbs.append(print_image)
		_rows.append(b)
		_lines.append(UI.label(b,"",17,UI.BODY))
		_numbers.append(UI.label(b,"",13,UI.NUMBER))
	resized.connect(_arrange)


func _jump(step: int) -> void:
	if _left>=step:selected.emit(_page+step)


func shortcuts() -> Array:
	var result:Array=[]
	if strip.visible:result.append_array(strip.buttons)
	result.append_array(_rows.filter(func(b):return b.visible))
	return result


func set_time(sec:float) -> void:
	var seconds:=_total if is_equal_approx(sec,_total) else floorf(sec)
	_duration.text=UI.seconds_text(seconds)+" / "+UI.seconds_text(_total)


func _stamp_for(d: Dictionary) -> String:
	return "%s   %03d" % [UI.stock(str(d.medium)),int(d.no)]


func set_page(items: Array[Dictionary], i: int, total: float) -> void:
	_total=total
	_page=i
	_left=items.size()-i-1
	var current:=items[i]
	_film=bool(current.film)
	_text=Stock.INK if _film else Color("122229")
	_rust=Stock.OXIDE if _film else Color("2d5260")
	_head.text="%02d   /   %02d" % [i+1,items.size()]
	_title.text=str(current.title)
	_title.add_theme_font_override("font",UI.STOCK if _film else UI.HEAD)
	_address.text=str(current.source)
	_receipt.text=str(current.receipt)
	if not str(current.case_id).is_empty() and _receipt.text.is_empty():
		var book:Dictionary=preload("res://src/sim/CaseFile.gd").source(current.case_id)
		for doc in book.get("documents",{}).values():
			if doc.get("tape","")==current.id:
				_receipt.text=str(doc.get("text",""))
				break
	strip.configure(current)
	_stamp.text=_stamp_for(current)
	var date:=str(current.date)
	if not date.is_empty():_stamp.text+="    "+date
	_next.text="NEXT IN THE PROGRAMME" if _left else "FINAL RECORDING"
	for k in _rows.size():
		var b:=_rows[k]
		b.visible=k<_left
		if not b.visible:
			_thumbs[k].texture=null
			continue
		var other:=items[i+1+k]
		b.tooltip_text="Play "+str(other.title)
		b.accessibility_name=b.tooltip_text
		_lines[k].text=str(other.title)
		_numbers[k].text=_stamp_for(other)+"   "+UI.seconds_text(float(other.seconds))
		var path:="res://assets/tape_thumbs/"+("film/" if other.film else "vhs/")+str(other.id)+".jpg"
		_thumbs[k].texture=load(path) if ResourceLoader.exists(path) else null
	for l:Label in [_title,_receipt]+_lines:l.add_theme_color_override("font_color",_text)
	for l:Label in [_head,_address,_next,_stamp,_duration]+_numbers:l.add_theme_color_override("font_color",_rust)
	_arrange()


func _position(label: Label, y: float, px: int, minimum: float) -> float:
	label.add_theme_font_size_override("font_size",px)
	var w:=size.x-2.*_inset
	UI.position(label,_inset,y,w,minimum)
	var face:=label.get_theme_font("font")
	var lines:=face.get_multiline_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,w-3.,px)
	var height:=maxf(label.get_minimum_size().y+2.,ceilf(lines.y*1.05)+3.)
	label.size.y=maxf(minimum,height)
	return label.position.y+label.size.y


func _arrange() -> void:
	if _rows.size()<2 or size.x<100.:return
	_inset=clampf(floorf(size.x*.068),15.,34.)
	var h:=size.y
	var w:=size.x-_inset*2.
	var compact:=w<285. or h<598.
	var y:=_inset*.85
	UI.position(_head,_inset,y,w*.47,23.)
	UI.position(_duration,_inset+w*.45,y,w*.55,23.)
	y+=35.
	UI.position(_stamp,_inset,y+3.,w,23.)
	_stamp.add_theme_font_size_override("font_size",13 if compact else 15)
	_mark=y
	y=_position(_title,y+34.,23 if compact else clampi(roundi(w*.089),26,36),30.)
	if not _address.text.is_empty():y=_position(_address,y+5.,16 if compact else 17,22.)
	y+=15.
	var limit:=minf(101.,h*.128)
	var pts:=16 if compact else clampi(roundi(w*.052),17,20)
	# Shorten the two upcoming rows before the reader loses an exposure.
	# A particularly long case receipt can use the second row as well.
	var contacts:=not strip.picks.is_empty()
	var reserve:=96. if contacts else 24.
	var last:=h-_inset-31.
	var stop:=_position(_receipt,y,pts,0.)
	while stop+reserve>last-112. and pts>14:
		pts-=1
		stop=_position(_receipt,y,pts,0.)
	_group=floorf(maxf(stop+reserve,h-2.*limit-_inset-48.))
	_group=minf(_group,floorf(last-55.))
	var room:=floorf(_group-stop-24.)
	strip.visible=room>=62. and contacts
	if strip.visible:
		var sh:=minf(room,floorf(w*.25+31.))
		UI.position(strip,_inset,stop+floorf((_group-stop-sh)*.4),w,sh)
	UI.position(_next,_inset,_group,w,24.)
	var entry_h:=floorf((h-_inset-_group-31.)/2.)
	for i in 2:
		var short:=entry_h<53.
		var rh:=entry_h*2. if short else entry_h
		var box:=_rows[i]
		box.visible=i<_left and not (i==1 and short)
		UI.position(box,_inset-6.,_group+31.+rh*i,w+12.,rh)
		var ph:=minf(72. if w>=275. else 53.,rh-13.)
		var pw:=roundf(ph*4./3.)
		UI.position(_thumbs[i],6.,(rh-ph)*.5,pw,ph)
		var pad:=pw+15.
		var point:=17
		while point>14 and UI.BODY.get_string_size(_lines[i].text,HORIZONTAL_ALIGNMENT_LEFT,-1,point).x>w-pad+7:point-=1
		_lines[i].add_theme_font_size_override("font_size",point)
		UI.position(_lines[i],pad,rh*.5-23,w-pad+7,24.)
		UI.position(_numbers[i],pad,rh*.5+1,w-pad+7,21.)
		_numbers[i].add_theme_font_size_override("font_size",12 if compact else 13)
	queue_redraw()


func _draw() -> void:
	if size.x<100. or _page<0:return
	var r:=Rect2(Vector2.ZERO,size)
	Stock.paint(self,r,Stock.PAPER if _film else Stock.LABEL)
	Stock.bevel(self,r,Color.WHITE,_text)
	draw_rect(Rect2(0,0,size.x,4.),_rust)
	for y in [_mark-2.,_group-6.]:
		draw_line(Vector2(_inset,y),Vector2(size.x-_inset,y),_rust,1.)
	draw_line(Vector2(_inset,_mark+31.),Vector2(size.x-_inset,_mark+31.),Color(_rust,.57))
	for i in 2:
		if not _rows[i].visible:continue
		var frame:=Rect2(_rows[i].position+_thumbs[i].position,_thumbs[i].size)
		draw_rect(frame.grow(2.),_text)
		draw_rect(frame.grow(1.),Color("eadfca"))
	if _left==0:
		var box:=Rect2(_inset,_group+43.,size.x-_inset*2.,size.y-_group-49.-_inset)
		var p:=box.get_center()
		var radius:=minf(51.,box.size.y*.41)
		if radius<14.:return
		for r0 in [1.,.9,.29]:
			draw_arc(p,radius*r0,0.,TAU,72,Color(_rust,.66),1.5,true)
		for i in 6:
			var a:=TAU*float(i)/6.+.27
			draw_circle(p+Vector2(cos(a),sin(a))*radius*.593,radius*.184,Color(_rust,.58),true,-1.,true)

