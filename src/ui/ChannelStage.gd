extends "res://src/broadcast/AirInk.gd"
## The desk, picture and caption rail share a single safe area. A reel
## always keeps its complete 4:3 window. News graphics live outside it.
const FULL := Rect2(0,0,1600,814)
const PICTURE := Rect2(32,89,1016,571.5)
const TAPE := Rect2(32,89,762,571.5)
const INSET := Rect2(810,89,238,214)
const PANEL := Rect2(1066,89,502,571.5)
const BAR := Rect2(32,672,1536,94)
const SCRUB := Rect2(32,810,1536,5)
const RIM := Color("c4a87a")
const INTRO := ["intro","schedule","recording","rewind","lead","return","flash","interview","reading","close","alert","correction"]
var screen := PICTURE
var host_rect := PICTURE
var guide: Dictionary = {}
var story: Dictionary = {}
var focus_picture := false
var field := ""
var tape := false
var _now := ""
var _next := ""
var _count := ""
var _stamp := ""
var _seconds := -1
var _responses := 0
var _clock := ""
var _paused := false
var _ended := false
var _state := ""
var _feed := ""
var _caption := ""
var _speaker := ""
var _role := ""
var _signal := 1.
var _armed := false
var _locator := preload("res://src/broadcast/LocationInset.gd").new()


func _init() -> void:
	add_child(_locator)


func setup(id:String, buttons:Dictionary) -> void:
	tune(id)
	for k in buttons:
		P.action(buttons[k],"main" if k=="play" else ("paper" if k=="guide" and old else "quiet"),era,21 if big else 19)
	_seconds = -1


func present(item:Dictionary, index:int, stories:Array, history:Dictionary) -> void:
	story = item
	_locator.prepare(era,item)
	guide = history
	_next = str(stories[index+1].strap) if stories.size()>index+1 else ""
	if item.get("cut",false): _next = "Awaiting the wire" if old else "Programme in progress"
	_count = "%02d / %02d" % [index+1,stories.size()]
	_now = str(guide.now.title)
	_stamp = "%s    %s" % [guide.now.stamp,guide.now.time]
	_feed = "%s    %s" % [item.stamp,item.time]
	_seconds = -1
	_responses = 0
	_signal = item.signal.get("quality",1.) if item.archive else guide.quality
	if item.role=="signoff": _signal=.0
	_speaker = ""
	_role = ""
	field = ""
	_caption = ""
	tape = item.tape!=""
	framing(focus_picture)


func framing(large:bool) -> void:
	focus_picture = large
	if large:
		screen = Rect2(308,0,984,738) if tape else Rect2(144,0,1312,738)
		host_rect = screen
	else:
		screen = TAPE if tape else PICTURE
		host_rect = INSET if tape else PICTURE
	queue_redraw()


func update_clock(seconds:float, length:float, paused:bool, ended:bool) -> void:
	var n := int(seconds)
	var show := 0
	if not story.chat.is_empty():
		show = clampi(1+floori(seconds/maxf(.95,length*.235)),1,story.chat.size())
	if _seconds==n and _responses==show and _paused==paused and _ended==ended: return
	_responses = show
	_seconds = n
	_clock = "%s  /  %s" % [clock_string(seconds),clock_string(ceilf(length))]
	_paused = paused
	_ended = ended
	_state = "END OF ITEM" if ended else ("HOLD" if paused else ("REPLAY" if not guide.live else ("RUNNING" if old else "PLAYING")))
	queue_redraw()


func cue(card:Dictionary, location:String, recorded:bool) -> void:
	var next_role := str(card.role)
	var next_speaker := str(card.get("speaker",""))
	if next_role in INTRO and next_speaker=="": next_speaker=story.host
	if next_role==_role and next_speaker==_speaker and field==location and _armed==recorded:return
	_role=next_role
	_speaker=next_speaker
	field=location
	_armed=recorded
	queue_redraw()


func _draw() -> void:
	_locator.hide()
	draw_rect(Rect2(Vector2.ZERO,size),ground)
	if story.is_empty(): return
	if focus_picture:
		draw_rect(FULL,BLACK)
		return
	if old:
		draw_rect(Rect2(0,0,size.x,809),paper)
		for i in 179:
			draw_rect(Rect2(0,i*4.5,1600,1),Color(ink,.014))
		_gazette()
	elif cable:
		draw_rect(Rect2(0,0,size.x,80),NAVY)
		_snn()
	else:
		_stream()
	if tape:_reader()
	_copy()
	_under()


func _status() -> String:
	if guide.closed:
		return ("OFF AIR" if guide.silent else "CLOSED") if story.role=="signoff" else "REPLAY"
	if not guide.live:return "ARCHIVE"
	if story.role=="standby":return "STANDBY"
	if _paused:return "PAUSED"
	return "EDITION" if old else "ON AIR"


func _gazette() -> void:
	for y in [8,75,79]:
		draw_rect(Rect2(32,y,1536,1 if y!=75 else 3),ink)
	single(self,"The Gazette",Rect2(34,14,342,60),"title",55,ink)
	draw_rect(Rect2(366,19,2,46),ink)
	single(self,"No. %03d   /   %s" % [guide.day+1,_now],Rect2(389,15,497,58),"head",32,ink)
	tag(self,_status(),Rect2(923,23,143,37),P.RUBY,MILK,"type",20)
	single(self,_stamp,Rect2(1086,18,304,49),"type",23,ink,RIGHT)
	draw_rect(Rect2(32,89,1016,571.5).grow(3),ink,false,2.)


func _snn() -> void:
	var red := Rect2(32,11,120,57)
	tag(self,"SNN",red,CARMINE,Color.WHITE,"title",41)
	single(self,"WORLD REPORT",Rect2(169,6,269,63),"head",37,type)
	draw_rect(Rect2(428,16,2,45),rule)
	single(self,_now.to_upper() if _now!="World Report" else "MORNING EDITION",Rect2(455,7,450,62),"label",25,soft)
	tag(self,_status(),Rect2(923,21,143,37),CARMINE if guide.live and not _paused else rule,Color.WHITE,"label",20)
	single(self,_stamp,Rect2(1086,14,304,51),"number",23,type,RIGHT)
	draw_rect(Rect2(0,77,size.x,3),Color("2462a4"))


func _stream() -> void:
	for i in 5:
		var h := [19.,36.,48.,26.,15.][i] as float
		draw_rect(Rect2(33.+10.*i,40.-h*.5,6,h),key if i<3 else soft)
	single(self,"SNN",Rect2(97,6,143,67),"title",47,type)
	single(self,"/",Rect2(226,12,32,55),"body",35,rule)
	single(self,_now,Rect2(273,11,490,56),"title",34,type)
	var x := 872.
	for i in 5:
		var h := 5.+4.*i
		draw_rect(Rect2(x+8.*i,52.-h,5,h),MINT if float(i)<_signal*5. else rule)
	tag(self,_status(),Rect2(923,21,143,37),P.color("action",era) if guide.live and not _paused else rule,type,"label",20)
	single(self,_stamp,Rect2(1086,14,304,51),"number",22,type,RIGHT)
	draw_rect(Rect2(32,76,1536,2),rule)

func _reader() -> void:
	var face := ink if old else type
	var notes := Color("554731") if old else faint
	if not old:
		draw_rect(Rect2(810,306,238,354),stock)
	else:
		draw_rect(Rect2(810,305,238,2),ink)
		draw_rect(Rect2(810,658,238,2),ink)
	var left := 826.
	single(self,"PRESENTER" if not old else "NARRATED BY",Rect2(left,322,206,28),"label",18,notes)
	single(self,story.host,Rect2(left,355,206,47),"title",32,face)
	draw_rect(Rect2(left,414,206,1),Color(face,.32))
	single(self,"NEWSREEL" if old else "RECORDING",Rect2(left,432,206,34),"label",19,P.RUBY if old else soft)
	single(self,"Day %d  %s" % [int(story.day),story.time],Rect2(left,476,206,35),"number",22,face)
	var timing := "Report date and recording date can differ."
	if old: timing="The reel may predate this report."
	multi(self,timing,Rect2(left,529,206,105),"body",22,17,notes)


func _copy() -> void:
	var panel := PANEL
	var left := panel.position.x+21.
	var col := panel.size.x-42.
	var b := Color("432e22") if old else faint
	var tag_tone := P.RUBY if old else (key if story.urgent else soft)
	var text_tone := ink if old else type
	if old:
		draw_rect(Rect2(1066,89,502,2),ink)
		draw_rect(Rect2(1066,657,502,3),ink)
		draw_rect(Rect2(1066,651,502,1),ink)
	else:
		draw_rect(panel,stock)
		draw_rect(Rect2(1066,89,502,3),key if story.urgent else rule)
	single(self,str(story.strap).to_upper(),Rect2(left,108,col-113,30),"label",21,tag_tone)
	single(self,_count,Rect2(left+col-113,108,113,30),"number",19,b,RIGHT)
	var h := multi(self,story.headline,Rect2(left,149,col,136),"title",42 if not old else 43,28,text_tone)
	var cy := 164.+h
	single(self,story.source,Rect2(left,cy,col,34),"strong",24,text_tone)
	single(self,_feed,Rect2(left,cy+39,col,25),"number",18,b)
	cy+=79.
	draw_rect(Rect2(left,cy,col,1),Color(text_tone,.34))
	cy+=16.
	if not story.chat.is_empty():
		_chat(cy)
		return
	var foot := 640.
	if story.disclaimer!="" and not tape:
		foot -= 40.
		single(self,story.disclaimer,Rect2(left,foot,col,37),"strong",20,tag_tone)
	if not story.related.is_empty() and foot-cy>156.:
		var link := str({"corrects":"CORRECTS", "disputes":"OTHER ACCOUNT", "caused_by":"EARLIER DECISION",
			"service":"EARLIER NOTICE","case":"SAME FILE", "bureau":"FROM THIS OFFICE"}.get(story.relation,"EARLIER REPORT"))
		foot-=100.
		draw_rect(Rect2(left,foot,col,1),Color(text_tone,.31))
		single(self,"%s    /    DAY %d" % [link,story.related.day],Rect2(left,foot+8,col,29),"label",17,tag_tone)
		multi(self,story.related.headline,Rect2(left,foot+41,col,56),"strong",21,18,text_tone)
	elif story.station_id!="" and not story.signal.is_empty() and foot-cy>180.:
		foot-=57.
		_relay(left,foot,col,text_tone)
	var copy := str(story.body).strip_edges()
	if copy.is_empty() or copy.to_lower()==str(story.headline).to_lower():
		copy = _context()
	if foot>cy+34:
		var used := multi(self,copy,Rect2(left,cy,col,foot-cy-5),"body",27 if old else 25,20,text_tone)
		_locator.slot(Rect2(left,cy+used+19.,col,foot-cy-used-24.))


func _relay(left:float,top:float,w:float,fg:Color) -> void:
	var s: Dictionary = story.signal
	var newer: Dictionary = story.signal_now
	var state := str(s.status).to_upper()
	if guide.live and not newer.is_empty() and newer.status!=s.status:
		state+="   /   NOW "+str(newer.status).to_upper()
	single(self,"%s   ·   %s" % [s.city,state],Rect2(left,top,w,36),"label",18,fg)
	for k in 12:
		var x := left+k*w/12.
		draw_rect(Rect2(x,top+41,w/12.-5,5),fg if k<s.quality*12 else Color(fg,.19))


func _context() -> String:
	if story.kind=="decision" and story.choice!="": return story.choice
	if not story.interview.is_empty():return story.interview.question
	if story.role in ["signoff","standby"]:return ""
	if not guide.live:return "From the surviving edition of %s." % guide.now.stamp
	return guide.now.deck


func _chat(top:float) -> void:
	var left := PANEL.position.x+21
	var w := PANEL.size.x-42.
	single(self,"CHAT",Rect2(left,top-5,154,26),"label",18,soft)
	single(self,"ON AIR" if _role=="answer" else "PUBLIC REPLIES",Rect2(left+w-208.,top-5,208,26),"label",16,faint,RIGHT)
	top += 30.
	var line := (650.-top)/3.
	if _responses<3:
		var mark_y := top + _responses*line+15.
		for i in 3:
			draw_circle(Vector2(left+4.+i*13.,mark_y),3.4,Color(faint,.54))
	# While the first reply is alone, the newsroom's locator holds the
	# empty part of the feed. It leaves the full width to later replies.
	if _responses==1 and not calm:
		_locator.slot(Rect2(left,top+line+32.,w,line*2.-36.))
	for n in _responses:
		var pair: Array = story.chat[n]
		var y := top+n*line
		var mark := MINT if pair[0]=="snn.verify" else (Color("ffa886") if n==0 else Color("ccccff"))
		draw_rect(Rect2(left,y+6.,4,line-13.),Color(mark,.74))
		single(self,pair[0],Rect2(left+15,y,w-18,24),"number",18,mark)
		multi(self,pair[1],Rect2(left+15,y+25.,w-17,line-26.),"body",21,16,type)


func _under() -> void:
	var muted := ink if old else faint
	var label := "NEXT" if not old else "NEXT ITEM"
	var coming := _next
	if _next=="" and not guide.next.is_empty() and guide.live:
		label = "NEXT EDITION" if old else "UP NEXT"
		coming = "%s   %s" % [guide.next.time,guide.next.title]
	if coming=="": label = "END OF FILE"
	if cable:
		tag(self,"NEWSWIRE",Rect2(32,771,165,33),CARMINE,Color.WHITE,"label",18)
	else:
		single(self,label,Rect2(34,768,172,37),"label",18,P.RUBY if old else soft)
		single(self,coming,Rect2(217,767,855,38),"strong",21,muted)
	single(self,_state,Rect2(1120,768,196,36),"label",18,muted,RIGHT)
	single(self,_clock,Rect2(1326,768,240,36),"number",21,muted,RIGHT)

func _nameplate(layer:Control,seconds:float) -> void:
	if story.role in ["standby","signoff"] or tape:return
	var frame := screen
	var label := str(story.host)
	var title := str(guide.network)
	var header := "PRESENTER"
	if old: header="GAZETTE OFFICE"
	if field!="":
		label = field
		title = "City model   /   "+str(story.stamp)
		header = "ILLUSTRATION"
	elif _role not in INTRO and _role!="question":
		label = story.source
		header = story.strap.to_upper()
		title = _feed
	elif not guide.live:
		header="FROM THE FILE"
	if _role=="answer" and not story.interview.is_empty():
		label = story.interview.speaker
		title = story.interview.position+"   /   "+story.interview.city
		header = "RECORDED ANSWER"
	var entered := .0 if calm else 1.-smoothstep(.0,.49,seconds)
	var y := frame.end.y-106. + 16.*entered
	var x := frame.position.x+24.
	if old:
		var r := Rect2(x,y-2.,411,88.)
		layer.draw_rect(r,Color("1c160ff0"))
		layer.draw_rect(r.grow(-4),RIM,false,1.5)
		layer.draw_rect(r.grow(-7),Color(RIM,.57),false,1.)
		single(layer,label,Rect2(x+16,y+7,379,43),"head",32,MILK,CENTER)
		single(layer,title,Rect2(x+16,y+49,379,28),"type",18,soft,CENTER)
	elif cable:
		var bright := CARMINE if story.urgent else Color("18539d")
		var ribbon := 425.-114.*entered
		layer.draw_rect(Rect2(x,y,ribbon,84),Color("f8fcfffa"))
		layer.draw_rect(Rect2(x,y,9,84),bright)
		single(layer,label,Rect2(x+24,y+2,ribbon-34.,43),"title",32,NAVY)
		single(layer,title,Rect2(x+24,y+48,ribbon-34.,28),"strong",18,NAVY)
		tag(layer,header,Rect2(x,y-33,271,33),bright,Color.WHITE,"label",17)
	else:
		var width := clampf(P.font("strong",era).get_string_size(label,LEFT,-1,28).x+74.,391.,504.)
		layer.draw_rect(Rect2(x,y,width,84),Color("080e10ed"))
		layer.draw_rect(Rect2(x,y,5,84),key if story.urgent else MINT)
		single(layer,label,Rect2(x+18,y+6,width-30.,37),"strong",29,type)
		single(layer,title,Rect2(x+18,y+43,width-30.,32),"number",17,faint)
	if focus_picture and field!="" and _role=="answer":
		tag(layer,"CITY MODEL",Rect2(frame.end.x-192.,19.,168.,32.),Color("080e10f2"),MILK)
	if field!="" and _role=="answer" and not focus_picture:
		tag(layer,field.to_upper()+"   /   MODEL",Rect2(frame.end.x-294,frame.position.y+15,276,34),Color("0b1014e8"),MILK)


func _caption_bar(layer:Control,caption:String) -> void:
	var bar := BAR if not focus_picture else Rect2(0,738,1600,72)
	var high := Color("2d231b") if old else (Color("112c51") if cable else Color("162223"))
	layer.draw_rect(bar,high)
	var who := _speaker
	var heading := "IN THE STUDIO"
	match _role:
		"answer":
			heading="ON THE RECORD"
		"notice":
			heading="PUBLIC NOTICE"
		"signoff","standby":
			heading="SERVICE"
			who=guide.network
		"question":
			heading="QUESTION"
		"context","caption","choice","effect","archive","source":
			heading="AS FILED"
			who=story.source
	if old and heading=="IN THE STUDIO":heading="NARRATOR"
	if not guide.live and heading=="IN THE STUDIO":heading="ARCHIVE"
	if not _armed and heading in ["IN THE STUDIO","NARRATOR"]:heading="TRANSCRIPT"
	if caption=="":
		var note := str(story.strap)+"    /    "+str(story.headline)
		single(layer,note,bar.grow_individual(-56.,0,-56.,0),"strong",24,type,CENTER)
		return
	# The nameplate already identifies the speaker. Keep the whole line
	# centred beneath them. The rail carries the name when the witness
	# is out of shot, the source is a recording or the sound is absent.
	var on_camera: bool = (not tape or not focus_picture) and story.role not in ["standby","signoff"] and field==""
	var named: bool = who!="" and (who==story.host and _role in INTRO or (_role=="answer" and not story.interview.is_empty()))
	if on_camera and named and _armed and (not tape or who==story.host):
		multi(layer,caption,bar.grow_individual(-58.,-4.,-58.,-4.),"strong",32 if big else 29,20,type,true)
		return
	var x := bar.position.x+22.
	var y := bar.get_center().y
	single(layer,heading,Rect2(x,y-32.,247.,28.),"label",17,soft)
	single(layer,who,Rect2(x,y-7.,247.,38.),"strong",25,type)
	layer.draw_rect(Rect2(x+266.,y-27.,2.,54.),Color(type,.36))
	var shape := Rect2(x+289.,bar.position.y+3.,bar.size.x-340.,bar.size.y-6.)
	multi(layer,caption,shape,"strong",32 if big else 29,20,type,true)


func paint_overlay(layer:Control,elapsed:float,total:float,caption:String) -> void:
	if not focus_picture: _locator.draw_caption(self,layer)
	_nameplate(layer,elapsed)
	if story.interrupt and elapsed<2.08 and not tape:
		var text := "URGENT TELEGRAM" if old else ("BREAKING NEWS" if cable else "JUST IN")
		var pos := screen.position+Vector2(0,17)
		var w := 326. if calm else 326.*smoothstep(.0,.217,elapsed)
		if w>0.:
			layer.draw_rect(Rect2(pos.x,pos.y,w,47),P.RUBY if old else CARMINE)
			if w>315.:single(layer,text,Rect2(pos.x,pos.y,326,47),"label",24,MILK,CENTER)
	_caption_bar(layer,caption)
	layer.draw_rect(SCRUB,rule)
	layer.draw_rect(Rect2(SCRUB.position,Vector2(SCRUB.size.x * elapsed / maxf(total,.1),5)),key)

