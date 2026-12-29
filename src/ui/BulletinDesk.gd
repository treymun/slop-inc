extends Control
## The news desk is a reader for a frozen, public edition. Selection is an
## address in that edition, never a caller-supplied article or private cue.
signal focus_region(region_id:String)

const Inspector:=preload("res://src/ui/TapeInspector.gd")
const P:=preload("res://src/ui/Print.gd")
const Clock:=preload("res://src/sim/StationClock.gd")
const Edition:=preload("res://src/sim/SignalEdition.gd")
const Desk:=preload("res://src/sim/SignalDesk.gd")
const Rundown:=preload("res://src/ui/LiveRundown.gd")
const TV:=preload("res://src/ui/LiveChannel.gd")
const GROUPS:=["all","pictures","letters","check","local"]
const LINKS:={"corrects":"Correction to","disputes":"Other account","caused_by":"Earlier decision",
	"bureau":"From the same desk","case":"From this file","region":"Also from this region","service":"Previous service notice"}
const MAX_STEPS:=24
var _state:SimState
var _guide:Dictionary={}
var _all:Array=[]
var _rows:Array=[]
var _labels:Array=[]
var _filter_by:="all"
var _region:=""
var _current:=-1
var _only_clips:=false
var _file:Dictionary={}
var _comparison:Dictionary={}
var _history:Array=[]
var _channel:TV
var _scheduled:=false
var _library:=preload("res://src/broadcast/StudioLibrary.gd").new()
var _frame:=preload("res://src/broadcast/IssuePrint.gd").new()
var _street:=preload("res://src/broadcast/FieldFeed.gd").new()
var _monitor:=TapeMonitor.new()
var _inspection:Inspector
var _picture:={}
var _scroll:=ScrollContainer.new()
var _article:=VBoxContainer.new()
var _buttons:Dictionary={}
var _prev:Button
var _next:Button
var _watch:Button
var _location:Button
var _clips:Button
var _entries:Array[Button]=[]
var _base:=0
var _read_time:=0.
var _prior:Control
var _snapshot:={}
var _height_wait:=0
var _reader_delay:=.0
var _reader_index:=2
var _restore_y:=-1
var _frozen:=false
var _menu:=PanelContainer.new()
var _groups:Array[Button]=[]


func _ready() -> void:
	hide()
	set_process(false)
	z_index=90
	add_to_group("kb_nav_root")
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_STOP
	add_child(_frame)
	_frame.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_frame.add_child(_scroll)
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus=true
	_scroll.add_child(_article)
	_article.size_flags_horizontal=SIZE_EXPAND_FILL
	_frame.add_child(_street)
	_frame.add_child(_monitor)
	_monitor.with_score=false
	_monitor.aperture_only=true
	_monitor.mouse_filter=MOUSE_FILTER_STOP
	_monitor.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	_monitor.tooltip_text="Inspect this frame   [I]"
	_monitor.gui_input.connect(_picture_input)
	_watch=_button("film",_watch_news,"Open this story on the channel   [W]")
	_button("tune",_schedule,"Watch the scheduled edition   [T]")
	_button("exit",dismiss,"Return to the map   [Esc]")
	_prev=_button("prev",_move.bind(-1),"Previous filing   [Left]")
	_next=_button("next",_move.bind(1),"Next filing   [Right]")
	_button("new",_latest,"Latest in this section   [End]")
	_button("history",_go_back,"Return to the page you came from   [Backspace]")
	_location=_button("map",_focus,"Open the country on the map   [L]")
	_button("still",_pause_picture,"Hold or resume the recording   [Space]")
	_button("inspect",_inspect_picture,"Inspect this frame, read the notes or step through the recording   [I]")
	_button("compare",_follow,"Open the earlier item   [R]")
	_clips=_button("pictures",_toggle_clips,"Show recordings in this issue   [2]")
	_button("section",_cycle_section,"Choose section   [1 to 5]")
	for i in 10:
		var b:=Button.new()
		_entries.append(b)
		_frame.add_child(b)
		b.flat=true
		b.hide()
		b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		b.focus_mode=Control.FOCUS_ALL
		b.draw.connect(_paint_entry.bind(i))
		b.pressed.connect(_pick.bind(i))
		for s in ["normal","hover","focus","pressed"]:
			b.add_theme_stylebox_override(s,StyleBoxEmpty.new())
		for s in [b.mouse_entered,b.mouse_exited,b.focus_entered,b.focus_exited]:
			s.connect(b.queue_redraw)
	_frame.add_child(_menu)
	_menu.hide()
	var col:=P.col(_menu,4)
	for id in GROUPS:
		_groups.append(P.button(col,"",_switch.bind(id)))
	resized.connect(_layout)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.014,.022,.023,.82))


func _button(id:String,action:Callable,hint:String)->Button:
	var b:=Button.new()
	b.tooltip_text=hint
	b.pressed.connect(action)
	b.clip_text=true
	_frame.add_child(b)
	_buttons[id]=b
	return b


func _place(id:String,label:String,r:Rect2,kind:="quiet",px:=15)->void:
	var b:Button=_buttons[id]
	b.text=label
	P.action(b,kind,_frame.era,px)
	b.position=r.position.round()
	b.size=r.size.round()


func open_report(state:SimState,selected:Dictionary={}) -> void:
	if not is_inside_tree() or state==null:return
	if is_instance_valid(_inspection):_inspection.dismiss()
	if not visible:_prior=get_viewport().gui_get_focus_owner()
	_state=state
	_all=Edition.reports(state)
	_guide=Clock.guide(state)
	_frame.prepare(state.era_id,_guide)
	_library.warm(state.era_id,false)
	# Give type, the street and the opening animation their own frames.
	# Uploading two complete sets of portrait maps here can stall both.
	_reader_delay=.31
	_reader_index=2 if _guide.get("closed",false) else 0
	_history.clear()
	_region=""
	var target:=Edition.locate(_all,selected)
	if target<0 and not selected.is_empty():
		target=Edition.locate(_all,GameState.library.full_report(state,selected))
	show()
	_frame.show()
	_apply("all",_all[target] if target>=0 else {})
	if not _watch.disabled:_watch.grab_focus()
	else:_buttons.tune.grab_focus()
	if not _frame.calm:ThemeFactory.pop_in(_frame,.16)
	if _frame.old:AudioManager.transport("clamp")
	else:AudioManager.play_sfx("desk_open")


func _apply(section:String,target:Dictionary={}) -> void:
	_hide_menu()
	_filter_by=section
	_only_clips=section=="pictures"
	_rows=[]
	_labels=[]
	for n in _all.size():
		var row:Dictionary=_all[n]
		if section=="local" and (_region=="" or row.get("region_id","")!=_region):continue
		if section not in ["all","local"] and not Edition._focus(row,section):continue
		_rows.append(row)
		_labels.append(n)
	var at:=Edition.locate(_rows,target)
	_select(at if at>=0 else _rows.size()-1)


func _section(which:String) -> void:
	var target:=_selected()
	if which=="local":
		var rid:=str(target.get("region_id",""))
		if rid=="" and _region=="":return
		if rid!="":_region=rid
	_apply(which,target)
	AudioManager.play_sfx("ui_click")


func _cycle_section() -> void:
	if _menu.visible:
		_hide_menu()
		return
	for b in _frame.get_children():
		if b is Button:b.focus_mode=FOCUS_NONE
	var source:=str(_file.get("region_id",""))
	if source=="":source=_region
	var names:=["All stories","Newsreels" if _frame.old else "Videos","Letters" if _frame.old else "Messages","Updates","Local reports"]
	var first:=_groups[0]
	for i in GROUPS.size():
		var id:String=GROUPS[i]
		var n:=0
		for row in _all:
			if id=="all" or (id=="local" and source!="" and row.get("region_id","")==source) or (id not in ["local","all"] and Edition._focus(row,id)):n+=1
		var b:=_groups[i]
		b.text="%d    %s    /    %d"%[i+1,names[i],n]
		b.disabled=id!="all" and n==0
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		if id==_filter_by and not b.disabled:first=b
		b.tooltip_text=_frame.cause if id=="local" and source!="" else ""
		P.action(b,"chosen" if id==_filter_by else "quiet",_frame.era,16)
		b.custom_minimum_size.y=42
	_menu.show()
	_menu.reset_size()
	first.grab_focus()


func _switch(id:String) -> void:
	_section(id)
	_buttons.section.grab_focus()


func _hide_menu() -> void:
	if not _menu.visible:return
	_menu.hide()
	for b in _frame.get_children():
		if b is Button:b.focus_mode=FOCUS_ALL
	_buttons.section.grab_focus()


func _toggle_clips() -> void:
	_section("all" if _only_clips else "pictures")


func _selected() -> Dictionary:
	return _rows[_current] if _current>=0 and _current<_rows.size() else {}


func _move(step:int) -> void:
	var n:=clampi(_current+step,0,maxi(0,_rows.size()-1))
	if n!=_current and not _rows.is_empty():_select(n)


func _latest() -> void:
	if not _rows.is_empty():_select(_rows.size()-1)


func _pick(n:int) -> void:
	var i:=_base-n
	if i>=0 and i<_rows.size() and i!=_current:
		_select(i)
		if _base>=i and _base-i<_entries.size():_entries[_base-i].grab_focus()


func _paint_entry(n:int) -> void:
	var i:=_base-n
	if i<0 or i>=_rows.size() or _state==null:return
	var row:Dictionary=_rows[i]
	var f:=Desk.byline(_state,row)
	var urgent:=Edition.alert(row)
	var kind:=_kind(row,urgent)
	var info:="D%d    %s    %s"%[f.day,f.time,kind]
	_frame.print_row(_entries[n],{"caption":info,"title":f.headline,"flash":urgent},i==_current)


func _kind(row:Dictionary,urgent:bool) -> String:
	if row.has("corrects") or row.get("kind")=="correction":return "CORRECTION"
	if row.has("disputes"):return "DISPUTED"
	if row.get("kind")=="advert":return "ADVERTISEMENT"
	if row.get("tape","")!="":return "REEL" if _frame.old else "VIDEO"
	if urgent:return "BULLETIN" if _frame.old else "ALERT"
	var kind:=str(row.get("kind",""))
	if kind=="letter":return "LETTER" if _frame.old else "MESSAGE"
	if kind in ["world","case","civic","interview","notice","economy","research","evidence"]:return kind.to_upper()
	return "DISPATCH" if _frame.old else "REPORT"


func _select(n:int) -> void:
	if n<-1 or n>=_rows.size():return
	if _frame.old and _current>=0 and n>=0 and n!=_current:AudioManager.transport("paperflip")
	_current=n
	_read_time=.0
	_scroll.scroll_vertical=0
	_restore_y=-1
	_file={}
	_comparison={}
	_frame.has_article=n>=0
	_frame.has_film=false
	_frame.has_view=false
	_frame.border=""
	_frame.cause=""
	_frame.photo=""
	_location.visible=false
	_frozen=false
	if n>=0:
		var row:=_selected()
		_file=Desk.byline(_state,row)
		_comparison=Edition.comparison(_all,_labels[n])
		var rid:=str(_file.region_id)
		var origin:=SimData.get_shared()
		if _state.regions.has(rid) and origin.region_by_id.has(rid) and origin.era_id==_state.era_id:
			_frame.cause=origin.news_name(rid)
			_location.visible=true
			_location.tooltip_text="Show %s on the map   [L]" % _frame.cause
	_display()
	_layout()
	set_process(true)


func _display() -> void:
	_monitor.hide_tape(true)
	_street.shut()
	_picture={}
	if _file.is_empty():return
	# Resolve only the picture attached to this published article. Loading a
	# decoder on a narrow page does not count as seeing the recording.
	var tape:=TapeMonitor.recorded_id(str(_selected().get("tape","")),_frame.old)
	if tape!="":
		_frame.has_film=true
		_frame.photo="MOTION PICTURE" if _frame.old else "RECORDED PICTURES" if _frame.cable else "SAVED VIDEO"
		_frame.border=str(_file.source)
		_monitor.stamp=str(_selected().get("stamp",_file.stamp))
		_picture={"id":tape,"film":_frame.old,"stamp":_monitor.stamp}
		_monitor.show_tape(tape,_file.headline,int(_frame.old))
		_monitor.aperture_only=true
		return
	if _file.region_id=="" or size.x<898:return
	_street.set_report(_frame.era,_file)
	_frame.has_view=not _street.city.is_empty()
	if _frame.has_view:
		_frame.photo="LOCATION SKETCH" if _frame.old else "LOCATION MODEL"
		_frame.border=_street.city+"   /   "+_street.district
		_street.show()


func _layout() -> void:
	if _state==null or not is_inside_tree() or not visible or not _frame.visible:return
	_frame.compose(size,_location.visible)
	var s:=_frame.compact
	var r:=_frame.box
	var m:=_frame.rail
	var a:=_frame.art
	var p:=_frame.pad
	var w:=_frame.channel_width
	var offset:=_frame.gap
	var hh:=39 if s else 44
	var top:=r.position.y+floorf((_frame.banner-offset-hh)*.5)
	var x:=r.end.x-offset
	var size1:=14 if s else 16
	var size2:=13 if s else 15
	var contrast:="paper" if _frame.old else "quiet"
	_place("exit","Close",Rect2(x-76,top,76,hh),contrast,size1)
	x-=84.
	_place("tune","Edition   [T]" if _frame.old else "Schedule   [T]",Rect2(x-w,top,w,hh),contrast,size1)
	x-=w+8
	var watch:="Watch reel" if _frame.old else "Watch report" if _frame.cable else "Play story"
	_place("film",watch+"   [W]",Rect2(x-w,top,w,hh),"main",size1)
	_watch.disabled=_current<0
	_frame.stamp=Clock.stamp(_state,_guide.tick)
	_frame.head_line="%s    %s    /    %s"%[_frame.stamp,_guide.now.time,_guide.now.title]
	if _guide.closed:_frame.head_line="%s    /    %s"%[_frame.stamp,_guide.signoff.title]
	_frame.index_caption="THIS ISSUE" if _frame.old else "RUNNING ORDER" if _frame.cable else "PUBLIC FEED"
	_frame.section_count="%d / %d"%[maxi(0,_current+1),_rows.size()]
	var filter_name:=str({"all":"All stories","pictures":"Sections","letters":"Letters","check":"Updates","local":"Local"}.get(_filter_by))
	if _filter_by=="all":filter_name="Sections"
	var sw:=floorf((m.size.x-3.*offset)*.51)
	var sh:=36 if s else 39
	var sy:=m.position.y+35
	_place("section",filter_name,Rect2(m.position.x+offset,sy,sw,sh),"main" if _filter_by not in ["all","pictures"] else "paper" if _frame.old else "quiet",size2)
	_place("pictures","All" if _only_clips else "Reels" if _frame.old else "Videos",Rect2(m.position.x+2*offset+sw,sy,m.size.x-3*offset-sw,sh),"main" if _only_clips else "paper" if _frame.old else "quiet",size2)
	_clips.disabled=not _only_clips and not _all.any(func(v):return not str(v.get("tape","")).is_empty())
	_menu.add_theme_stylebox_override("panel",P.style(_frame.stock,7,7,_frame.soft,1))
	_menu.position=Vector2(m.position.x,sy+sh)
	_menu.custom_minimum_size.x=maxf(244.,m.size.x)
	_buttons.section.tooltip_text="All stories [1]    Pictures [2]    Letters [3]    Updates [4]    Selected region [5]"
	_base=mini(_rows.size()-1,maxi(_frame.row_count-1,_current+_frame.row_count/2))
	for i in _entries.size():
		var b:=_entries[i]
		var n:=_base-i
		b.visible=i<_frame.row_count and n>=0
		if not b.visible:continue
		b.position=Vector2(m.position.x,sy+sh+(6 if s else 11)+i*_frame.row_height)
		b.size=Vector2(m.size.x,_frame.row_height)
		b.tooltip_text=str(_rows[n].get("title",""))
		b.queue_redraw()
	var y:=r.end.y-_frame.tail+floorf((_frame.tail+7.-hh)*.5)
	var unit:=90 if s else 111
	_place("prev","Earlier",Rect2(r.position.x+offset,y,unit-7,hh),"quiet",size1)
	_place("next","Later",Rect2(r.position.x+offset+unit,y,unit-7,hh),"quiet",size1)
	_prev.disabled=_current<=0
	_next.disabled=_current<0 or _current>=_rows.size()-1
	x=r.end.x-offset
	_place("new","Latest",Rect2(x-unit,y,unit,hh),"quiet",size1)
	_buttons.new.disabled=_next.disabled
	_place("history","Back",Rect2(x-2*unit-8,y,unit,hh),"quiet",size1)
	_buttons.history.disabled=_history.is_empty()
	_frame.sign="ARCHIVE" if _guide.closed else "AT THE WIRE" if _frame.old else "ON AIR" if _frame.cable else "STREAMING"
	if not _guide.closed and _state.flavor.has("airwaves"):
		_frame.sign="AT THE GAZETTE" if _frame.old else "SNN ON AIR" if _frame.cable else "SNN LIVE"
	_street.position=_frame.image_area.position
	_street.size=_frame.image_area.size
	_monitor.position=_frame.image_area.position
	_monitor.size=_frame.image_area.size
	_buttons.still.visible=_frame.has_film and _frame.facing
	_buttons.inspect.visible=_frame.has_film
	if _frame.has_film:
		_monitor.visible=_frame.facing
		_monitor.set_transport_paused(_frozen or not _frame.facing)
		if _frame.facing and GameState.settings.get("tape_sound",true):AudioManager.duck_for_dialog(_monitor)
		if _frame.facing:
			if _monitor._vp.stream!=null:TapeMonitor.file_copy(_state,_picture)
			var span:=a.size.x-2*p
			var hold:=floorf((span-7.)*.44)
			var by:=_frame.image_area.end.y+37
			var ink:="paper" if _frame.old or _frame.cable else "quiet"
			_place("still","Resume" if _frozen else "Pause",Rect2(a.position.x+p,by,hold,hh),ink,size2)
			_place("inspect","Inspect   [I]",Rect2(a.position.x+p+hold+7.,by,span-7.-hold,hh),ink,size2)
	if _frame.has_view:_street.visible=_frame.facing
	if _location.visible:
		var pos:=Rect2(a.position.x+p,a.end.y-51,a.size.x-2*p,hh)
		if not _frame.facing:
			pos=Rect2(r.get_center().x-88.,y,176.,hh)
			_frame.head_line=""
		_place("map","Map   /   "+_frame.cause,pos,"paper" if _frame.facing and (_frame.old or _frame.cable) else "quiet",size1)
	var paper:=_frame.copy
	var link:=not _comparison.is_empty()
	_buttons.compare.visible=link
	var lower:=p
	if _frame.has_film and not _frame.facing:
		lower+=hh+9
		_place("inspect","Inspect recording   [I]",Rect2(paper.position.x+p,paper.end.y-lower+6,paper.size.x-2*p,hh),contrast,size1)
	if link:
		lower+=hh+9
		_place("compare","Read earlier report   [R]",Rect2(paper.position.x+p,paper.end.y-lower+6,paper.size.x-2*p,hh),"paper" if _frame.old or _frame.cable else "quiet",size1)
	_scroll.position=paper.position+Vector2(p,p)
	_scroll.size=paper.size-Vector2(p+p-4,p+lower)
	_scroll.get_v_scroll_bar().add_theme_stylebox_override("scroll",P.style(_frame.link,3))
	_scroll.get_v_scroll_bar().add_theme_stylebox_override("grabber",P.style(_frame.stain,3))
	_render_copy()
	_frame.queue_redraw()


func _caption(content:String,face:String,px:int,col:Color)->Label:
	var label:=P.text(_article,content,face,px,col,_frame.era,true)
	if face=="body":
		label.add_theme_constant_override("line_spacing",3)
	return label


func _render_copy() -> void:
	P.clear(_article)
	var compact:=_frame.compact
	var old:=_frame.old
	var fg:=_frame.primary
	var dim:=_frame.annotation
	var hi:=_frame.stain
	var sub:=14 if compact else 16
	var body:=(18 if old else 17) if compact else (22 if old else 20)
	var title:=(24 if old else 23) if compact else (35 if old else 32)
	_article.add_theme_constant_override("separation",7 if compact else 10)
	if _file.is_empty():
		_caption(_frame.stamp,"label",sub,hi)
		P.rule(_article,hi,2)
		var names:={"all":"No public reports yet","pictures":"No recordings","letters":"No letters yet","check":"No updates yet","local":"No local reports yet"}
		_caption(names[_filter_by],"title",title,fg)
		_caption("The next edition will carry the first report to reach the wire." if _all.is_empty() and not _guide.closed else "Choose All stories to return to the complete public file.","body",body,fg)
		return
	var row:=_selected()
	var meta:=_kind(row,Edition.alert(row))
	var place:="%s  /  %s"%[_file.stamp,_file.time]
	if row.get("reliability","") in ["rumour","disputed","unconfirmed","unverified"]:
		meta+="    /    UNCONFIRMED"
	_caption(meta+"  •  "+place,"label",sub-1,hi)
	P.rule(_article,hi if _frame.cable else fg,4 if _frame.cable else 1)
	var headline:=str(_file.headline).strip_edges()
	var original:=str(_file.original_title).strip_edges()
	var body_text:=str(_file.body).strip_edges()
	if headline=="" or (headline.ends_with("…") and not original.is_empty() and original.begins_with(headline.trim_suffix("…"))):
		headline=original
	var author:=str(_file.source).strip_edges()
	if _file.city!="" and _file.city.to_lower() not in author.to_lower():author+="   /   "+str(_file.city)
	var quote:=str(row.get("kind","")) in ["letter","interview"]
	if quote and original!="" and headline!=original:headline=original
	if old:
		_caption(headline,"title",title,fg)
		P.rule(_article,_frame.link,1)
		_caption(author,"label",sub,hi)
	elif _frame.cable:
		_caption(headline,"head",title,fg)
		_caption(author,"strong",sub+1,hi)
	else:
		_caption(author,"strong",sub+2,_frame.soft)
		_caption(headline,"title",title,fg)
	if body_text!="" and headline.to_lower()!=body_text.to_lower():
		if body_text.begins_with(headline+". ") and original!=headline:
			body_text=body_text.substr(headline.length()+2)
		_caption(body_text,"body",body,fg)
	for field in ["choice","effect"]:
		if str(row.get(field,"")).strip_edges()!="":
			_caption(row[field],"strong" if field=="choice" else "body",body-1,fg)
	if _file.occurred_tick<_file.published_tick:
		_caption("Dated %s, %s. Published %s."%[Clock.stamp(_state,_file.occurred_tick),Clock.time(_file.occurred_tick),place],"body",sub,dim)
	if _file.signal.get("status","")=="weak":
		_caption("At filing   /   "+str(_file.signal.reason),"body",sub,dim)
	if not _comparison.is_empty():
		var first:=Desk.byline(_state,_comparison.item)
		P.gap(_article,4)
		P.rule(_article,_frame.link)
		_caption(str(LINKS[_comparison.link]).to_upper()+"    /    "+str(first.stamp),"label",sub,hi)
		_caption(first.source,"strong",sub+1,dim)
		_caption(first.body if first.body!="" else first.headline,"body",body-2,fg)
	_extras(sub,body,dim,hi)


func _follow() -> void:
	if _comparison.is_empty():return
	_history.append({"section":_filter_by,"region":_region,"target":_selected(),"y":_scroll.scroll_vertical})
	if _history.size()>MAX_STEPS:_history.pop_front()
	_apply("all",_comparison.item)
	if _buttons.history.visible:_buttons.history.grab_focus()


func _go_back() -> void:
	if _history.is_empty():return
	var last:Dictionary=_history.pop_back()
	_region=last.region
	_apply(last.section,last.target)
	_restore_y=int(last.y)
	_height_wait=2
	if _buttons.compare.visible:_buttons.compare.grab_focus()


func _pause_picture() -> void:
	if not _monitor.visible:return
	_frozen=not _frozen
	_monitor.set_transport_paused(_frozen)
	_buttons.still.text="Resume" if _frozen else "Pause"


func _picture_input(e:InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
		_monitor.accept_event()
		_inspect_picture()


func _inspect_picture() -> void:
	if _picture.is_empty() or not _frame.visible or is_instance_valid(_inspection):return
	# Hold the actual read head on the page. Moving through the inspection
	# copy must not move the reader, their scroll, or the article's clock.
	var at:=_monitor.transport_time()
	_snapshot={"scroll":_scroll.scroll_vertical,"frozen":_frozen}
	_monitor.set_transport_paused(true)
	_monitor.hide()
	_frame.hide()
	set_process(false)
	_inspection=Inspector.new()
	add_child(_inspection)
	_inspection.closed.connect(_inspection_closed)
	var viewing:=TapeMonitor.can_collect(_state)
	if TapeMonitor.index_entries(_picture.film)[_picture.id].has("case8"):viewing=false
	if _inspection.open_recording(_picture,{},{"at":at,"paused":true,"transient":not viewing,"score":false}):
		TapeMonitor.file_copy(_state,_picture)
		if GameState.settings.get("tape_sound",true):AudioManager.duck_for_dialog(_inspection)


func _inspection_closed() -> void:
	_inspection=null
	if not visible or _state==null:return
	_restore_page()
	_buttons.inspect.grab_focus()


func _schedule() -> void:
	_watch_news(true)


func _watch_news(schedule:=false) -> void:
	if _state==null or (_current<0 and not schedule):return
	_scheduled=schedule
	_snapshot={"scroll":_scroll.scroll_vertical,"frozen":_frozen}
	# Keeping this decoder on the exact frame also preserves an in-progress intertitle.
	if _frame.has_film:
		_monitor.set_transport_paused(true)
		_monitor.hide()
	_street.shut()
	set_process(false)
	if not is_instance_valid(_channel):
		_channel=TV.new()
		add_child(_channel)
		_channel.closed.connect(_desk_return)
	_frame.hide()
	_channel.open_channel(_state,{} if schedule else _selected(),_library)
	if schedule:_channel._toggle_guide()


func _desk_return() -> void:
	if not visible or _state==null:return
	_restore_page()
	if _scheduled:_buttons.tune.grab_focus()
	else:_watch.grab_focus()


func _restore_page() -> void:
	_frame.show()
	_read_time=.0
	if not _frame.has_film:_display()
	_frozen=_snapshot.get("frozen",false)
	_layout()
	_restore_y=int(_snapshot.get("scroll",0))
	_height_wait=2
	set_process(true)


func _focus() -> void:
	if not _location.visible or _file.is_empty():return
	var rid:=str(_file.region_id)
	dismiss()
	focus_region.emit(rid)


func dismiss() -> void:
	if not visible:return
	_hide_menu()
	hide()
	set_process(false)
	if is_instance_valid(_channel) and _channel.visible:_channel.dismiss()
	if is_instance_valid(_inspection):_inspection.dismiss()
	_picture={}
	_monitor.hide_tape(true)
	_street.shut()
	_library.clear()
	_state=null
	_rows=[]
	_labels=[]
	_history=[]
	_all=[]
	_guide={}
	_file={}
	_comparison={}
	if is_instance_valid(_prior) and _prior.is_visible_in_tree():_prior.grab_focus()
	_prior=null
	AudioManager.play_sfx("ui_close")


func _exit_tree() -> void:
	_library.clear()


func _process(delta:float) -> void:
	if _restore_y>=0:
		_height_wait-=1
		if _height_wait<=0:
			_scroll.scroll_vertical=_restore_y
			_restore_y=-1
	if _street.visible and not _frame.old:
		_read_time+=delta
		_street.expose(_read_time)
	if _reader_index<2:
		_reader_delay-=minf(.05,delta)
		if _reader_delay<=0.:
			_library.prepare(_reader_index)
			_reader_index+=1
			_reader_delay=.34
	if _reader_index==2 and _restore_y<0 and (not _street.visible or _frame.calm or _frame.old):set_process(false)


func _input(ev:InputEvent) -> void:
	if not is_visible_in_tree() or not _frame.visible:return
	if _menu.visible:
		var cancel:bool=ev is InputEventKey and ev.pressed and ev.keycode==KEY_ESCAPE
		cancel=cancel or (ev is InputEventJoypadButton and ev.pressed and ev.button_index==JOY_BUTTON_B)
		if ev is InputEventMouseButton and ev.pressed and ev.button_index==MOUSE_BUTTON_LEFT:
			cancel=not _menu.get_global_rect().has_point(ev.position)
		if cancel:
			_hide_menu()
			get_viewport().set_input_as_handled()
			return
		if not (ev is InputEventKey and ev.keycode>=KEY_1 and ev.keycode<=KEY_5):return
	if ev is InputEventMouseButton:
		if not ev.pressed or not is_instance_valid(_state) or not _frame.rail.has_point(_frame.get_local_mouse_position()):return
		if ev.button_index==MOUSE_BUTTON_WHEEL_UP:_move(1)
		elif ev.button_index==MOUSE_BUTTON_WHEEL_DOWN:_move(-1)
		else:return
	elif ev is InputEventJoypadButton and ev.pressed:
		match ev.button_index:
			JOY_BUTTON_B:dismiss()
			JOY_BUTTON_LEFT_SHOULDER:_move(-1)
			JOY_BUTTON_RIGHT_SHOULDER:_move(1)
			JOY_BUTTON_BACK:_schedule()
			JOY_BUTTON_Y:_watch_news()
			JOY_BUTTON_X:_toggle_clips()
			_:return
	elif ev is InputEventKey and ev.pressed:
		if ev.echo and ev.keycode not in [KEY_LEFT,KEY_RIGHT,KEY_PAGEUP,KEY_PAGEDOWN]:return
		if ev.keycode==GameState.map_code("B"):
			dismiss()
		else:
			match ev.keycode:
				KEY_ESCAPE:dismiss()
				KEY_W:_watch_news()
				KEY_T:_schedule()
				KEY_L:_focus()
				KEY_R:_follow()
				KEY_BACKSPACE:_go_back()
				KEY_SPACE:_pause_picture()
				KEY_I:_inspect_picture()
				KEY_1,KEY_2,KEY_3,KEY_4,KEY_5:_section(GROUPS[ev.keycode-KEY_1])
				KEY_HOME:
					if not _rows.is_empty():_select(0)
				KEY_END:_latest()
				KEY_LEFT:_move(-1)
				KEY_RIGHT:_move(1)
				KEY_PAGEUP:_scroll.scroll_vertical-=roundi(_scroll.size.y*.74)
				KEY_PAGEDOWN:_scroll.scroll_vertical+=roundi(_scroll.size.y*.74)
				_:return
	else:return
	get_viewport().set_input_as_handled()


func _extras(sub:int,body:int,dim:Color,hi:Color)->void:
	var row:=_selected()
	if not _file.get("station_id","").is_empty():
		var id:=str(_file.station_id)
		var reception:=Clock.station(_state,id,_guide.tick)
		if not reception.is_empty() and (not reception.on_air or reception.quality < .97):
			P.rule(_article,_frame.link)
			var state:=str(reception.reason) if reception.on_air else ("Closed" if reception.permanent else "Off air")
			_caption(str(reception.city)+"   /   "+state,"strong",sub,hi)
	if _guide.closed:return
	if _frame.era=="modern" or row.has("on_record"):
		var item:=Rundown._produce(_state,_all,_labels[_current],0,_guide,false,false,false)
		if not item.interview.is_empty():
			var qa:Dictionary=item.interview
			P.rule(_article,_frame.link)
			_caption("ON THE RECORD   /   "+str(qa.speaker),"label",sub,hi)
			_caption(qa.question,"strong",body-2,dim)
			_caption(qa.text,"body",body-1,_frame.primary)
		if _frame.era=="modern" and not item.chat.is_empty():
			P.gap(_article,3)
			P.rule(_article,_frame.link)
			_caption("Channel replies","strong",sub,_frame.soft)
			for post in item.chat:
				var lane:=P.row(_article,9,true)
				var note:bool=post[0]=="snn.verify"
				var tone:=_frame.soft if note else dim
				var who:=P.text(lane,"@"+str(post[0]),"number",sub-1,tone,_frame.era,true)
				who.custom_minimum_size.x=97 if _frame.compact else 118
				who.size_flags_horizontal=SIZE_FILL
				P.text(lane,post[1],"body",sub,_frame.primary,_frame.era,true)
			return
	if _comparison.is_empty() and not _all.is_empty():
		# A second index by writer, only when the attribution actually matches.
		# A default newsroom credit shared by unrelated rows isn't a writer.
		var field:=""
		for candidate in ["thread","source_id","station_id","source"]:
			if not str(row.get(candidate,"")).is_empty():
				field=candidate
				break
		if field!="" and not row.get(field) in ["world","player","system","neutral","news","common","desk"]:
			for j in range(_labels[_current]-1,-1,-1):
				if _all[j].get(field)!=row[field]:continue
				var prior:=Desk.byline(_state,_all[j])
				if prior.source!=_file.source or prior.headline==_file.headline:continue
				P.rule(_article,_frame.link)
				_caption(("IN AN EARLIER ISSUE" if _frame.old else "FROM THE SAME SOURCE")+"   /   "+str(prior.stamp),"label",sub,hi)
				_caption(prior.headline,"head",body,_frame.primary)
				P.button(_article,"Read this filing",_source_page.bind(j),"paper" if _frame.old or _frame.cable else "quiet",_frame.era,sub)
				break


func _source_page(index:int) -> void:
	if index>=_all.size():return
	_history.append({"section":_filter_by,"region":_region,"target":_selected(),"y":_scroll.scroll_vertical})
	if _history.size()>MAX_STEPS:_history.pop_front()
	_apply("all",_all[index])
	_buttons.history.grab_focus()

