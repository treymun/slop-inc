extends Control
## An unlisted copy can be found in a completed world without opening
## a branching save. Each visit is a new, read-only inventory.
signal closed(changed:bool)

const Index:=preload("res://src/ui/FootageIndex.gd")
const Post:=preload("res://src/ui/DeadLetters.gd")
const Notes:=preload("res://src/ui/TapeNotes.gd")
const Bench:=preload("res://src/ui/TapeBench.gd")
const Stock:=preload("res://src/ui/ArchiveFinish.gd")
const Switch:=preload("res://src/ui/ArchiveKey.gd")
const UI:=preload("res://src/ui/TapeUI.gd")
const Viewer:=preload("res://src/ui/TapeInspector.gd")
const GREEN:=Color("1c5047")
const LEATHER:=Color("0b2523")

var addresses:Array=[]
var request:=""
var index:=Index.new()
var _tickets:Array[Dictionary]=[]
var _buttons:Array[Button]=[]
var _closed:=false
var _pending:=true
var _fresh:=0
var _current:=-1
var _viewer:Control
var _heading:Label
var _tally:Label
var _title:Label
var _series:Label
var _origin:Label
var _stamp:Label
var _line:Label
var _note:Label
var _hint:Label
var _play:Button
var _retry:Button
var _close:Button
var _list:=VBoxContainer.new()
var _scroll:=ScrollContainer.new()
var _print:=preload("res://src/ui/ReturnPrint.gd").new()
var _tray:=Rect2()
var _paper:=Rect2()


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_STOP
	add_to_group("kb_nav_root")
	texture_repeat=CanvasItem.TEXTURE_REPEAT_ENABLED
	_heading=UI.label(self,"Lost & found",37,UI.STOCK,Stock.IVORY)
	_tally=UI.label(self,"Looking through your completed campaigns…",17,UI.BODY,Color("d1dbcb"))
	_close=Switch.build(self,"Back",dismiss,"Return to the archive    Esc",16)
	_close.face(true)
	_scroll.follow_focus=true
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_list.size_flags_horizontal=SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation",5)
	_scroll.add_child(_list)
	_series=UI.label(self,"UNFILED RECORDINGS",16,UI.NUMBER,Stock.GILT)
	_series.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_origin=UI.label(self,"CLAIM CHECK",15,UI.NUMBER,GREEN)
	_stamp=UI.label(self,"",15,UI.NUMBER,Stock.OXIDE)
	_stamp.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_title=UI.label(self,"Searching the stacks",32,UI.STOCK,Stock.INK)
	_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_line=UI.label(self,"",18,UI.TYPE,GREEN)
	_line.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_note=UI.label(self,"Only recordings you missed will appear here.",18,UI.BODY,Stock.INK)
	_note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_print.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(_print)
	_play=Switch.build(self,"Open and play",_view,"Watch the selected copy. Only this recording will be added to your collection.",18)
	_play.face(true,true)
	_play.hide()
	_retry=Switch.build(self,"Check again",_check,"Check completed campaigns for unfiled copies")
	_retry.face(true)
	_retry.hide()
	_hint=UI.label(self,"",16,UI.BODY,Stock.IVORY)
	_hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	resized.connect(_fit)
	_fit()
	_check()
	Notes.desk("satchel")


func _check() -> void:
	_pending=true
	_play.hide()
	_retry.hide()
	_tickets.clear()
	for b in _buttons:
		_list.remove_child(b)
		b.queue_free()
	_buttons.clear()
	_current=-1
	_origin.text="CLAIM CHECK"
	_stamp.text=""
	_title.text="Searching the stacks"
	_line.text=""
	_note.text="Only recordings you missed will appear here."
	_print.show_copy({},false)
	_tally.text="Looking through your completed campaigns…"
	_hint.text="You can leave at any time. Your campaigns stay unchanged."
	index.start(GameState.library)
	_close.grab_focus()
	set_process(true)
	queue_redraw()


func _process(_delta:float) -> void:
	if not _pending:return
	if not index.advance():
		_tally.text="Checking completed campaigns    %d%%"%floori(100*index.progress())
		return
	_pending=false
	set_process(false)
	for ticket in index.tickets:
		if addresses.is_empty() or ticket.key in addresses:_tickets.append(ticket)
	_series.text="UNFILED RECORDINGS" if addresses.is_empty() else request.to_upper()
	if _tickets.is_empty():
		_empty()
		return
	for i in _tickets.size():
		var b:=Button.new()
		b.custom_minimum_size.y=65.
		b.focus_mode=FOCUS_ALL
		b.clip_text=true
		b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		var bare:=StyleBoxEmpty.new()
		for state in ["normal","hover","focus","pressed","disabled"]:b.add_theme_stylebox_override(state,bare)
		_list.add_child(b)
		_buttons.append(b)
		b.draw.connect(_row.bind(b,i))
		b.pressed.connect(_pick.bind(i))
		for event:Signal in [b.focus_entered,b.focus_exited,b.mouse_entered,b.mouse_exited]:
			event.connect(b.queue_redraw)
		b.focus_entered.connect(_pick.bind(i))
	_pick(0)
	_buttons[0].grab_focus()
	UI.tab_cycle(_buttons+[_play,_close])


func _empty() -> void:
	_series.text="RETURNS REGISTER" if addresses.is_empty() else request.to_upper()
	_tally.text="Checked %d completed campaign%s."%[index.worlds,"" if index.worlds==1 else "s"]
	_title.text="Nothing waiting"
	_line.text="No missing copies on file"
	if addresses.is_empty():
		_note.text="After a campaign ends, look here for recordings you missed. Case evidence stays with its original file."
		if index.worlds:
			_title.text="All filed"
			_note.text="Your collection already has every available recording from these campaigns. Case evidence stays in its original file."
	else:
		_note.text="No copy in these campaigns matches the envelope. Return to the letter and choose Where to look for both leads."
	_hint.text="Use Back to leave the register."
	UI.tab_cycle([_close])
	_close.grab_focus()
	_fit()
	queue_redraw()


func _series_number(t:Dictionary) -> String:
	return ("REEL   %03d" if t.source.film else "TAPE   %03d")%t.number


func _pick(i:int) -> void:
	# The viewer restores whichever control was focused before it closes.
	# Keep the ticket that actually played even if keyboard focus had lagged.
	if is_instance_valid(_viewer) or _pending or i<0 or i>=_tickets.size():return
	if _current>=0 and _current!=i:Notes.desk("index")
	_current=i
	var t:=_tickets[i]
	var seen:=Notes.seen(t.source)
	_print.show_copy(t,seen)
	_origin.text=_series_number(t)
	_stamp.text="FILED" if seen else "UNCLAIMED"
	_stamp.add_theme_color_override("font_color",GREEN if seen else Stock.OXIDE)
	_title.text=t.world
	_title.tooltip_text=t.world
	_line.text="DAY %03d     /     %s"%[t.day,t.stamp]
	_note.text="This copy was saved with the campaign. Play it here to keep it in your collection."
	var letter:=Post.find_letter(t.key)
	if letter>=0:_note.text="An envelope asks for this copy. Play it here, then check the letter ‘%s’."%Post.LETTERS[letter].title
	if seen:
		var source:=Bench.describe(t.source)
		_title.text=source.title
		_line.text=t.world
		_note.text=source.receipt if not str(source.receipt).is_empty() else "Filed in your collection. Use Inspect to mark a frame or follow the sound."
	_play.text="Watch again" if seen else "Open and play"
	_play.tooltip_text="Replay this copy." if seen else "Play the recording to add it to your collection."
	_play.face(true,true)
	_play.show()
	_retry.hide()
	var left:=0
	for j in _buttons.size():
		var entry:=_tickets[j]
		var recovered:=Notes.seen(entry.source)
		if not recovered:left+=1
		var b:=_buttons[j]
		b.accessibility_name="%s, %s, day %d, %s, %s"%[_series_number(entry),entry.world,entry.day,entry.stamp,"filed" if recovered else "unclaimed"]
		b.tooltip_text=b.accessibility_name
		b.queue_redraw()
	_tally.text="%d unclaimed    /    %d checked campaign%s"%[left,index.worlds,"" if index.worlds==1 else "s"]
	_hint.text="Choose a copy     [   ]         Play     Space         Back     Esc"
	if not left:_hint.text="All copies filed. Your recordings are on the shelf."
	_scroll.ensure_control_visible(_buttons[i])
	_fit()
	queue_redraw()


func _view() -> void:
	if _current<0 or not _play.visible or is_instance_valid(_viewer):return
	var t:=_tickets[_current]
	var recovered:=Notes.seen(t.source)
	if not recovered and not index.verify(t):
		_play.hide()
		_retry.show()
		_note.text="The campaign file has changed. Check again to find a current copy."
		UI.tab_cycle(_buttons+[_retry,_close])
		_retry.grab_focus()
		return
	var source:Dictionary=t.source.duplicate()
	source.stamp=t.stamp
	_viewer=Viewer.new()
	add_child(_viewer)
	_viewer.closed.connect(_return_from_view)
	Notes.desk("spool" if source.film else "deck")
	if _viewer.open_recording(source,{},{"premiere":true}) and not recovered:
		TapeMonitor.mark_seen(t.key,t.stamp if TapeMonitor._campaign_dated(source.id,source.film) else "")
		_fresh+=1


func _return_from_view() -> void:
	_viewer=null
	Notes.desk("file")
	_pick(_current)
	_buttons[_current].grab_focus()


func dismiss() -> void:
	if _closed or is_instance_valid(_viewer):return
	_closed=true
	set_process(false)
	hide()
	Notes.desk("fold")
	closed.emit(_fresh>0)
	queue_free()


func _input(e:InputEvent) -> void:
	if not UI.topmost(self):return
	if e.is_action_pressed("ui_cancel"):dismiss()
	elif _current>=0 and e.is_action_pressed("ui_accept") and _buttons[_current].has_focus():_view()
	elif _current>=0 and e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_BRACKETLEFT,KEY_BRACKETRIGHT:
				var next:=posmod(_current+(-1 if e.keycode==KEY_BRACKETLEFT else 1),_tickets.size())
				_buttons[next].grab_focus()
			KEY_SPACE:
				if _retry.visible:_check()
				elif _close.has_focus():dismiss()
				else:_view()
			_:return
	else:return
	get_viewport().set_input_as_handled()

func _fit() -> void:
	if not is_node_ready():return
	var mx:=roundf(maxf((size.x-1380.)*.5,size.x*.048))
	var w:=size.x-2.*mx
	var h:=size.y
	var top:=roundf(clampf(h*.133,82.,128.))
	var height:=roundf(minf(h-top-75.,780.))
	var offset:=top+floorf(maxf(0.,h-top-75.-height)*.5)
	var lane:=floorf(w*.385)
	_tray=Rect2(mx,offset,lane,height)
	_paper=Rect2(mx+lane+24.,offset,w-lane-24.,height)
	UI.position(_heading,mx,offset-77.,lane,67.)
	UI.position(_tally,_paper.position.x,offset-74.,_paper.size.x-136.,61.)
	UI.position(_close,mx+w-114.,offset-62.,114.,38.)
	UI.position(_series,mx+12.,offset+8.,lane-24.,39.)
	UI.position(_scroll,mx+14.,offset+56.,lane-28.,height-72.)
	UI.position(_hint,mx,_tray.end.y+11.,w,47.)
	var x:=_paper.position.x
	var cw:=_paper.size.x
	var fig:=roundf(clampf(height*.415,124.,315.))
	UI.position(_origin,x+36.,offset+10.,cw*.5-38.,48.)
	UI.position(_stamp,x+cw*.5,offset+10.,cw*.5-35.,48.)
	UI.position(_print,x+41.,offset+65.,cw-82.,fig-10.)
	var base:=offset+fig+61.
	_title.add_theme_font_size_override("font_size",29 if height<585. else 36)
	UI.position(_title,x+26.,base,cw-52.,52.)
	UI.position(_line,x+35.,base+48.,cw-70.,31.)
	_note.add_theme_font_size_override("font_size",16 if height<590. else 18)
	UI.position(_note,x+48.,base+80.,cw-96.,_paper.end.y-base-160.)
	for b:Button in [_play,_retry]:UI.position(b,x+cw*.5-112.,_paper.end.y-66.,224.,41.)
	queue_redraw()


func _row(b:Button,i:int) -> void:
	if i>=_tickets.size():return
	var t:=_tickets[i]
	var seen:=Notes.seen(t.source)
	var r:=Rect2(Vector2.ZERO,b.size)
	var on:=i==_current
	var active:=b.has_focus() or b.is_hovered()
	if on:
		Stock.paint(b,r,Stock.PAPER)
	else:
		b.draw_rect(r,Color("304741") if active else Color("19332f"))
	if active:b.draw_rect(r.grow(-1.),Stock.GILT if not on else Stock.OXIDE,false,2.)
	var ink:=Stock.INK if on else Stock.IVORY
	var tint:Color=GREEN if on else Color("aed6c3")
	var flag:=Stock.OXIDE if on else Stock.GILT
	var font:=UI.TYPE if t.source.film else UI.HEAD
	b.draw_string(font,Vector2(15,26),t.world,HORIZONTAL_ALIGNMENT_LEFT,int(r.size.x-60.),18,ink)
	b.draw_string(UI.NUMBER,Vector2(15,49),_series_number(t)+"    /    "+str(t.stamp),HORIZONTAL_ALIGNMENT_LEFT,int(r.size.x-51.),13,tint)
	var dot:=Vector2(r.end.x-22.,32.)
	b.draw_circle(dot,6.,flag,seen,-1. if seen else 1.7,true)
	if seen:b.draw_circle(dot,2.,GREEN if not on else Stock.IVORY)
	if on:b.draw_rect(Rect2(0.,4.,5.,r.size.y-8.),Stock.OXIDE)


func _draw() -> void:
	if _tray.size.x<5.:return
	Stock.paint(self,Rect2(Vector2.ZERO,size),Stock.WOOD,Color(.69,.74,.73))
	var r:=_tray
	draw_rect(r.grow(4.),Color("150e08"))
	Stock.paint(self,r,Stock.CLOTH,Color(.29,.58,.69))
	Stock.bevel(self,r,Color("8c8765"),Color("17201b"),2.)
	draw_rect(r.grow(-9.),LEATHER)
	draw_rect(r.grow(-10.),Color("517169"),false,1.)
	for side:float in [r.position.x+20.,r.end.x-20.]:
		Stock.screw(self,Vector2(side,r.position.y+27.),true)
	if _tickets.is_empty():
		for y in range(int(r.position.y)+52,int(r.end.y)-34,40):
			draw_line(Vector2(r.position.x+23.,y),Vector2(r.end.x-23.,y),Color("31514a"),1.)
		var mark:=r.get_center()
		for a in [63.,58.,48.]:draw_arc(mark,a,0.,TAU,88,Color("4d6757"),2. if a==58. else 1.,true)
		draw_string(UI.STOCK,mark+Vector2(-48.,15.),"?",HORIZONTAL_ALIGNMENT_CENTER,96.,42,Color("86967d"))
	r=_paper
	draw_rect(r.grow(6.),Color(0,0,0,.36))
	for shift in [5.,3.,0.]:
		var page:=Rect2(r.position+Vector2(-shift,shift),r.size)
		Stock.paint(self,page,Stock.PAPER)
		Stock.bevel(self,page,Color("f5e9cb"),Color("775436"))
	draw_rect(r.grow(-14.),Color(GREEN,.54),false,1.)
	for y in [r.position.y+55.,r.end.y-80.]:
		draw_dashed_line(Vector2(r.position.x+3.,y),Vector2(r.end.x-3.,y),Color("6d6046"),1.,5.)
		for x in [r.position.x,r.end.x]:draw_circle(Vector2(x,y),6.,Color("241812"),true,-1.,true)
	for x in range(int(r.position.x)+24,int(r.end.x)-9,19):
		draw_circle(Vector2(x,r.position.y+6.),2.3,Color("6d5338"),true,-1.,true)
	if _current>=0 and Notes.seen(_tickets[_current].source):
		var corner:=r.position+Vector2(r.size.x-54.,35.)
		draw_rect(Rect2(corner-Vector2(55,15),Vector2(87.,29.)),GREEN,false,1.4)
