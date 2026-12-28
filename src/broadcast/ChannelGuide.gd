extends "res://src/broadcast/AirInk.gd"
## Open in place on top of the held picture. Browse dates freely.
## Tuning a slot is the only action which changes the programme.
signal tuned(tick:int)
signal cancelled
const Clock := preload("res://src/sim/StationClock.gd")
const PAGE := 8
var _st: SimState
var _guide: Dictionary = {}
var _slots: Array[Button] = []
var _buttons: Dictionary = {}
var _tuned := 0
var _end := 0
var _day := 0
var _offset := 0


func _ready() -> void:
	size = Vector2(1600,900)
	mouse_filter = MOUSE_FILTER_STOP
	hide()
	_make("back",Rect2(1350,45,185,52),"CLOSE   [G]",func():cancelled.emit())
	_make("prev",Rect2(64,133,181,48),"Earlier day",_step.bind(-1))
	_make("next",Rect2(722,133,178,48),"Later day",_step.bind(1))
	_make("up",Rect2(1010,687,145,47),"Previous",_roster.bind(-1))
	_make("down",Rect2(1394,687,140,47),"Next",_roster.bind(1))
	_make("now",Rect2(1178,788,356,60),"Go to latest   [Home]",func():tuned.emit(_end))
	for i in 6:
		var btn := _make(str(i),Rect2(64,199+91*i,836,80),"",_take.bind(i))
		btn.draw.connect(_draw_slot.bind(i))
		_slots.append(btn)


func _make(id:String, rect:Rect2, text:String, callback:Callable) -> Button:
	var button := P.button(self,text,callback,"quiet",era,22)
	button.clip_text = true
	button.position = rect.position
	button.size = rect.size
	_buttons[id] = button
	return button


func show_day(st:SimState,programme:Dictionary) -> void:
	_st = st
	tune(programme.era)
	_tuned = programme.tick
	_end = Clock.cutoff(st)
	_day = _tuned/6
	_offset = 0
	_guide = programme
	show()
	_buttons.now.text = "Last edition    [Home]" if Clock.guide(_st).closed else "Go to latest    [Home]"
	for id in _buttons:
		P.action(_buttons[id],"main" if id=="now" else "quiet",era,22)
	_refresh()
	_slots[_tuned%6].grab_focus()


func close() -> void:
	hide()
	_st = null
	_guide = {}


func _step(n:int) -> void:
	_day = clampi(_day+n,0,_end/6)
	_offset = 0
	var end_day := mini(_end,_day*6+5)
	_guide = Clock.guide(_st,_tuned if _day==_tuned/6 else end_day)
	_refresh()


func _roster(n:int) -> void:
	_offset = clampi(_offset+n*PAGE,0,maxi(0,(_guide.stations.size()-1)/PAGE*PAGE))
	_refresh()


func _take(n:int) -> void:
	if _day*6+n <= _end:tuned.emit(_day*6+n)


func _refresh() -> void:
	_buttons.prev.disabled = _day<=0
	_buttons.next.disabled = _day>=_end/6
	_buttons.up.disabled = _offset==0
	_buttons.down.disabled = _offset+PAGE>=_guide.stations.size()
	_buttons.up.visible = _guide.stations.size()>PAGE
	_buttons.down.visible = _buttons.up.visible
	for i in 6:
		var b := _slots[i]
		b.disabled = _day*6+i>_end
		b.tooltip_text = "This edition has not aired." if b.disabled else "Watch "+_guide.day_slots[i].title
		if _guide.closed and b.disabled: b.tooltip_text="End of coverage"
		b.queue_redraw()
	queue_redraw()


func _draw_slot(n:int) -> void:
	if _guide.is_empty() or not visible:return
	var layer := _slots[n]
	var tick := _day*6+n
	var active := tick==_tuned
	var color := faint if layer.disabled else type
	var info: Dictionary = _guide.day_slots[n] if n<_guide.day_slots.size() else {}
	if active:layer.draw_rect(Rect2(5,6,6,68),key)
	single(layer,Clock.time(tick),Rect2(25,6,111,68),"number",25,color)
	if info.is_empty():
		single(layer,"Off air",Rect2(165,6,597,68),"strong",22,faint)
		return
	single(layer,info.title,Rect2(165,4,375,36),"strong",25,color)
	var subtitle := "Showing" if active else ("Scheduled" if tick>_end else ("Latest" if tick==_end else "Replay"))
	single(layer,subtitle.to_upper(),Rect2(570,5,242,34),"label",17,key if active else soft,RIGHT)
	single(layer,info.deck,Rect2(165,39,649,32),"body",21,faint)


func _draw() -> void:
	if _guide.is_empty():return
	draw_rect(Rect2(Vector2.ZERO,size),ground)
	draw_rect(Rect2(40,27,1520,90),stock)
	draw_rect(Rect2(40,27,8,90),key)
	single(self,"Programme guide" if not old else "Index of editions",Rect2(65,32,661,76),"title",47,type)
	single(self,_guide.network,Rect2(773,33,529,72),"head",35,soft,RIGHT)
	single(self,"%s    /    Day %d" % [_guide.now.stamp,_day],Rect2(257,125,445,66),"number",23,type,CENTER)
	draw_rect(Rect2(951,141,1,592),rule)
	single(self,"Regional desks",Rect2(1007,127,350,58),"head",32,type)
	single(self,"%s   %s" % [_guide.now.stamp,_guide.now.time],Rect2(1281,138,252,42),"number",18,faint,RIGHT)
	var total: int = _guide.stations.size()
	if total==0:
		multi(self,"No regional transmitter log was kept for this edition.",Rect2(1011,221,492,140),"body",26,20,faint)
	for n in mini(PAGE,total-_offset):
		var s: Dictionary = _guide.stations[_offset+n]
		var y := 197.+n*60.
		var tone := (soft if s.quality>=.7 else P.CALLOUT) if s.on_air else key
		draw_rect(Rect2(1011,y,523,1),rule)
		single(self,s.city,Rect2(1010,y+4,290,50),"strong",24,type)
		var condition := str({"weak":"Limited","desk":"Desk only","lost":"Signal lost","offline":"Off air",
			"closed":"Closed","clear":"Clear"}.get(s.status,str(s.status).capitalize()))
		single(self,condition,Rect2(1284,y+4,162,50),"strong",20,tone,RIGHT)
		for i in 5:
			var h := 8.+i*5.
			draw_rect(Rect2(1471.+13.*i,y+42.-h,8,h),tone if i<s.quality*5. else rule)
	if total>0:
		single(self,"%d–%d  /  %d" % [_offset+1,mini(total,_offset+PAGE),total],Rect2(1168,689,218,44),"number",19,faint,CENTER)
	draw_rect(Rect2(64,767,1470,2),rule)
	single(self,"Select an edition to watch it. The campaign clock stays paused.",Rect2(65,778,1073,44),"strong",24,type)
	single(self,"[   ]   Change shift        Page Up / Page Down   Change day        Esc   Cancel",Rect2(65,824,1080,37),"number",19,faint)

