extends "res://src/broadcast/AirInk.gd"
## Printed edition, cable copy and the saved post. Only the active page's
## row buttons are drawn. Typography follows the actual logical viewport.
const Clock := preload("res://src/sim/StationClock.gd")
var guide:Dictionary={}
var box:=Rect2()
var rail:=Rect2()
var copy:=Rect2()
var art:=Rect2()
var image_area:=Rect2()
var banner:=.0
var tail:=.0
var compact:=false
var narrow:=false
var gap:=16.
var pad:=22.
var facing:=false
var channel_width:=0.
var row_count:=0
var row_height:=0.
var head_line:=""
var stamp:=""
var count_line:=""
var cause:=""
var photo:=""
var border:=""
var sign:=""
var has_article:=false
var has_film:=false
var has_view:=false
var index_caption:=""
var section_count:=""
var primary:Color
var annotation:Color
var stain:Color
var link:Color
var content:Color
var _source_width:=0.


func prepare(id:String,summary:Dictionary) -> void:
	tune(id)
	guide=summary
	primary=type if not old and not cable else ink
	annotation=primary.lerp(paper,.30) if old or cable else faint
	stain=P.color("mark",id) if old or cable else key
	link=ink.lerp(paper,.72) if old or cable else rule
	content=paper if old or cable else stock


func compose(dim:Vector2,has_location:bool) -> void:
	compact=dim.y<674 or dim.x<1095
	narrow=dim.x<940
	var inset:=9. if compact else minf(44.,dim.x*.029)
	var w:=minf(1656.,dim.x-inset*2.)
	var h:=minf(978.,dim.y-inset*2.)
	box=Rect2(((dim-Vector2(w,h))*.5).floor(),Vector2(w,h).floor())
	gap=10. if compact else 16.
	pad=14. if compact else 23.
	banner=68 if compact else 92
	tail=57 if compact else 71
	rail=Rect2(box.position+Vector2(0,banner),Vector2(floorf(w*(.264 if compact else .258)),h-banner-tail))
	row_count=clampi(floori((rail.size.y-79)/(66 if compact else 80)),3,10)
	row_height=floorf((rail.size.y-(77. if compact else 88.))/row_count)
	copy=Rect2(rail.end.x+gap,rail.position.y,w-rail.size.x-gap,rail.size.y)
	var col:=floorf(copy.size.x*(.431 if has_film else .389))
	facing=copy.size.x>=646.
	if not facing:col=0.
	art=Rect2(copy.end.x-col,copy.position.y,col,copy.size.y)
	if facing:
		copy.size.x-=col+(1 if old else gap)
	var img_cap:=art.size.y-(128 if has_location else 90)-(49 if has_film else 0)
	var iw:=floorf(minf(art.size.x-2*pad,img_cap*(4./3 if has_film else 1.76))) if facing else .0
	var ih:=roundf(iw*(.75 if has_film else .563))
	image_area=Rect2(art.position+Vector2(floorf((col-iw)/2),pad+31.),Vector2(iw,ih))
	if not facing:image_area=Rect2(-2.,-2.,1.,1.)
	channel_width=170 if compact else 220
	_source_width=box.size.x-channel_width*2-112.
	queue_redraw()


func _draw() -> void:
	if guide.is_empty() or box.size.x<100:return
	var x:=box.position.x
	var top:=box.position.y
	var w:=box.size.x
	var bottom:=box.end.y
	var entry:=Rect2(x,top,w,banner-gap)
	draw_rect(box.grow(6.),Color.BLACK*.44)
	draw_rect(box,ground)
	if old:
		draw_rect(entry,paper)
		for i in [4.,7.]:draw_line(Vector2(x,top+i),Vector2(x+w,top+i),ink)
		single(self,"The Evening Gazette",Rect2(x+pad,top+7.,_source_width,entry.size.y-9.),"title",40 if compact else 53,ink,LEFT,23)
		var start:=x+pad+P.font("title",era).get_string_size("The Evening Gazette",LEFT,-1,40 if compact else 53).x+22.
		if x+_source_width-start>153:
			single(self,stamp,Rect2(start,top+9,x+_source_width-start,entry.size.y-11),"label",18,stain,LEFT,14)
	elif cable:
		draw_rect(entry,stock)
		draw_rect(Rect2(x,top,banner*1.34,entry.size.y),CARMINE)
		single(self,"SNN",Rect2(x,top-3,banner*1.34,entry.size.y),"title",39 if compact else 54,Color.WHITE,CENTER)
		single(self,"WORLD REPORT",Rect2(x+banner*1.49,top-3,_source_width-banner*1.49,entry.size.y),"title",34 if compact else 51,type)
		draw_rect(Rect2(x,entry.end.y-3,w,3),soft)
	else:
		draw_rect(entry,ground)
		var y:=entry.get_center().y
		for i in 6:
			var extent:=float([10,20,35,14,26,9][i])*(.76 if compact else 1.)
			draw_rect(Rect2(x+pad+i*6,y-.5*extent,3.5,extent),key)
		single(self,"SNN",Rect2(x+pad+49.,top,90,entry.size.y),"title",31 if compact else 41,type)
		single(self,"/   Following",Rect2(x+pad+(129 if compact else 150),top,maxf(12,_source_width-174),entry.size.y),"body",25 if compact else 32,soft)
		draw_line(entry.position+Vector2(0,entry.size.y),entry.end,rule)
	draw_rect(rail,paper.darkened(.08) if old else stock)
	draw_rect(copy,content)
	if facing:
		draw_rect(art,content)
		if old:draw_line(art.position+Vector2(0,pad),Vector2(art.position.x,art.end.y-pad),link)
		_illustration()
	var y0:=rail.position.y+6.
	single(self,index_caption,Rect2(x+gap,y0,rail.size.x*.69,29),"label",14 if compact else 17,stain if old else soft,LEFT,12)
	single(self,section_count,Rect2(x+rail.size.x*.69,y0,rail.size.x*.31-gap,29),"number",15 if compact else 17,ink if old else faint,RIGHT,12)
	_marks()
	_paper_seal()
	var base:=bottom-tail
	draw_rect(Rect2(x,base+7,w,tail-7),stock)
	var left:=x+(201 if compact else 252)
	var remain:=box.end.x-left-(202 if compact else 248)
	if remain>84:
		single(self,head_line,Rect2(left,base+7,remain,tail-7),"strong",15 if compact else 18,type,LEFT,13)


func _illustration() -> void:
	var x:=art.position.x+pad
	var w:=art.size.x-2*pad
	var y:=art.position.y+pad
	var sub:=14 if compact else 16
	if has_view or has_film:
		single(self,photo,Rect2(x,y,w,22),"label",sub,stain,LEFT,12)
		draw_rect(image_area.grow(2),primary)
		draw_rect(image_area,COAL)
		y=image_area.end.y+8.
		single(self,border,Rect2(x,y,w,25),"strong",sub+1,primary,LEFT,12)
		y+=31.
	if not has_film:
		if has_view:
			y+=6.
			draw_line(Vector2(x,y),Vector2(x+w,y),link)
			y+=10.
		var bottom:=art.end.y-(57. if cause!="" else pad)
		if bottom-y>50.:
			_station(x,y,w,bottom,sub)


func _station(x:float,y:float,w:float,bottom:float,sub:int) -> void:
	var live:=not bool(guide.closed)
	var title:=str(guide.now.title) if live else str(guide.signoff.title)
	single(self,sign,Rect2(x,y,w,24),"label",sub,stain,LEFT,12)
	y+=26.
	var h:=minf(bottom-y,62.)
	y+=multi(self,title,Rect2(x,y,w,h),"head",23 if compact else 28,16,primary,false,2)+6.
	if bottom-y>28 and live:
		single(self,"%s   /   %s"%[guide.now.time,guide.now.host],Rect2(x,y,w,26),"strong",sub+1,annotation,LEFT,13)
		y+=32.
	if bottom-y>64 and not has_view and live:
		y+=multi(self,str(guide.now.deck),Rect2(x,y,w,bottom-y-2),"body",sub+2,sub,primary,false,4)+13
	if not has_view and live and bottom-y>75 and not guide.next.is_empty():
		draw_line(Vector2(x,y),Vector2(x+w,y),link)
		y+=10.
		single(self,"NEXT    "+str(guide.next.time),Rect2(x,y,w,20),"label",sub,stain,LEFT,12)
		y+=25.
		multi(self,str(guide.next.title),Rect2(x,y,w,bottom-y),"strong",sub+2,sub,primary,false,2)


func print_row(b:Button,file:Dictionary,active:bool) -> void:
	var w:=b.size.x
	var h:=b.size.y
	var white:=(paper if active else ink) if old else (ink if active else type)
	var ruby:=(key if active else stain) if old else P.color("mark",era) if active else (key if file.flash else soft)
	var fields:=(stock if active else paper.lightened(.219) if b.is_hovered() else paper.darkened(.08)) if old else (paper if active else P.color("raised",era) if b.is_hovered() else stock)
	b.draw_rect(Rect2(0,0,w,h),fields)
	b.draw_line(Vector2(0,h),Vector2(w,h),rule)
	if active:b.draw_rect(Rect2(0,0,5,h),ruby)
	if b.has_focus():b.draw_rect(Rect2(2,2,w-4,h-4),ruby,false,2.)
	var info:=str(file.caption)
	single(b,info,Rect2(13,4,w-26,21),"label",13 if compact else 15,ruby,LEFT,12)
	multi(b,str(file.title),Rect2(13,26,w-26,h-30),"strong",16 if compact else 18,14,white,false,2)

func _marks() -> void:
	if old:
		# Feed marks on the outside margin, aligned with the Gazette's fold.
		for i in range(ceilf(rail.size.y/19.)):
			var y:=rail.position.y+9.+19*i
			if y<rail.end.y-2.:
				draw_circle(Vector2(rail.position.x+5,y),1.72,Color(ink,.4))
		var pos:=art.end-Vector2(pad+12.,26.)
		if not facing or has_film or cause!="":return
		draw_line(pos-Vector2(54,0),pos-Vector2(18,0),link)
		draw_circle(pos-Vector2(8,0),2.,stain)
	elif cable:
		var n:=int(round(guide.quality*5))
		for j in 5:
			var h:=6.+3*j
			var pos:=Vector2(box.position.x+box.size.x-2*channel_width-gap-142.+j*8,box.position.y+banner*.55)
			if pos.x<box.position.x+banner*1.49+360 and j==0:return
			draw_rect(Rect2(pos,Vector2(5,-h)).abs(),soft if j<n else rule)


func _paper_seal() -> void:
	if not old or not has_article or not facing or has_film or art.size.y<500.:return
	var h:=art.size.y
	var d:=70.
	if has_view and image_area.end.y+158.>art.end.y-d-64:return
	if not has_view and h<561.:return
	var x:=art.get_center().x
	var y:=art.end.y-95.
	var inkred:=Color(stain,.61)
	draw_set_transform(Vector2(x,y),-.137)
	for r in [30.,33.]:draw_arc(Vector2.ZERO,r,0.,TAU,56,inkred,1.,true)
	for v in [-9.,10.]:draw_line(Vector2(-62,v),Vector2(62,v),inkred,1.1)
	draw_rect(Rect2(-32,-7,64,16),paper)
	single(self,"No. %03d"%[guide.day+1],Rect2(-52,-9,104,19),"type",16,inkred,CENTER,12)
	single(self,"E G",Rect2(-23,-26,46,15),"head",12,inkred,CENTER,11)
	single(self,"FILE",Rect2(-26,10,52,15),"type",13,inkred,CENTER,11)
	draw_set_transform(Vector2.ZERO,0.)

