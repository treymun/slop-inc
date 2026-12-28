extends Control
## Inspect four-day samples without moving simulation time. Each trace keeps
## its own scale. The two figures under the pointer are actual samples.
const P:=preload("res://src/ui/Print.gd")
var _start:=0
var _count:=0
var _act:Array
var _gdp:Array
var _peak:=1.
var _ceiling:=1.
var _floor:=0.
var _look:=-1
var _origin:=0.
var _name:=""
var _era:=""


func _ready() -> void:
	focus_mode=FOCUS_ALL
	custom_minimum_size.y=104
	mouse_filter=MOUSE_FILTER_PASS
	mouse_default_cursor_shape=CURSOR_CROSS
	mouse_exited.connect(_release)
	focus_exited.connect(_release)
	focus_entered.connect(queue_redraw)
	tooltip_text="Drag or use the arrow keys to inspect earlier four-day samples. Each line has its own scale."
	accessibility_name="Local cases and economic output"
	_era=P.T._skin()


func _release() -> void:
	_look=-1
	queue_redraw()


func _gui_input(event:InputEvent) -> void:
	if _count<1:return
	if event is InputEventMouseMotion or (event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT):
		if event is InputEventMouseButton and event.pressed:grab_focus()
		_look=_start+clampi(roundi((event.position.x-5.)/maxf(1.,size.x-10.)*(_count-1)),0,_count-1)
		queue_redraw()
	elif event.is_action_pressed("ui_left",true) or event.is_action_pressed("ui_right",true):
		_look=clampi((_start+_count-1 if _look<0 else _look)+(1 if event.is_action_pressed("ui_right",true) else -1),_start,_start+_count-1)
		accept_event()
		queue_redraw()
	elif event is InputEventKey and event.pressed and event.keycode in [KEY_HOME,KEY_END]:
		_look=_start if event.keycode==KEY_HOME else _start+_count-1
		accept_event()
		queue_redraw()


func feed(st:SimState,rid:String,pop:float) -> void:
	if rid!=_name:_look=-1
	_name=rid
	_origin=pop
	var r:Dictionary=st.regions[rid]
	_act=r.get("history_active",[])
	_gdp=r.get("history_gdp",[])
	_count=maxi(_act.size(),_gdp.size())
	_start=st.tick/24-_count+1
	_peak=maxf(.000000001,_act.max() if not _act.is_empty() else 0.)
	_ceiling=maxf(1.,_gdp.max() if not _gdp.is_empty() else 1.)
	_floor=minf(.96,_gdp.min() if not _gdp.is_empty() else 1.)
	if _look>=0:_look=maxi(_start,_look)
	queue_redraw()


func _label(x:float,y:float,s:String,ink:Color,px:=13) -> void:
	draw_string(P.font("mono",_era),Vector2(x,y),s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,ink)


func _plot(data:Array,base:float,peak:float,ink:Color,at:int) -> void:
	if data.is_empty():return
	var back:=_count-data.size()
	var points:=PackedVector2Array()
	for i in data.size():
		var x:=5.+float(i+back)/maxi(_count-1,1)*(size.x-10.)
		var y:=27.+(size.y-52.)*(1.-clampf((float(data[i])-base)/(peak-base),0.,1.))
		points.append(Vector2(x,y))
	if points.size()>1:draw_polyline(points,ink,1.8,true)
	if at>=back:draw_circle(points[at-back],3.,ink,true,-1.,true)


func _draw() -> void:
	var paper:=P.color("raised")
	var words:=P.color("type")
	var ink:=P.color("key")
	var soft:=P.color("soft")
	draw_rect(Rect2(Vector2.ZERO,size),paper)
	if has_focus():draw_rect(Rect2(Vector2.ZERO,size),soft,false,1.)
	if _count==0:
		_label(10.,20.,"LOCAL RECORD",soft)
		_label(10.,size.y*.61,"First figures on day four",words,14)
		return
	var at:=_count-1 if _look<0 else clampi(_look-_start,0,_count-1)
	var x:=5.+(size.x-10.)*at/maxi(1,_count-1)
	for i in 3:
		var y:=27.+(size.y-52.)*i*.5
		draw_line(Vector2(5.,y),Vector2(size.x-5.,y),Color(words,.13),1.)
	if _look>=0:draw_line(Vector2(x,22.),Vector2(x,size.y-20.),Color(words,.55),1.)
	_plot(_act,0.,_peak,ink,at)
	_plot(_gdp,_floor,_ceiling,soft,at)
	var a:=at-_count+_act.size()
	var b:=at-_count+_gdp.size()
	_label(7.,16.,"ACTIVE  "+(FormatUtil.format_exact_short(roundf(_act[a]*_origin)) if a>=0 else "—"),ink)
	_label(size.x*.55,16.,"OUTPUT  "+(FormatUtil.format_change(_gdp[b]) if b>=0 else "—"),soft)
	_label(7.,size.y-6.,"DAY %d"%((_start+at)*4),words)
	_label(size.x-137.,size.y-6.,"EVERY FOUR DAYS",soft,12)

