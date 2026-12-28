extends Control
## The margin is a reference strip. Levels are real master-bus readings.
## The samples use the legend colours read by the map, not approximations.
const P:=preload("res://src/ui/Print.gd")
const Legend:=preload("res://src/ui/MapDashboard.gd").LensLegend
var tab:=""
var _levels:=[-80.,-80.]
var _last:=-1
var _frames:=0
var _measure:=0
var _t:=.0


func _ready() -> void:
	mouse_filter=MOUSE_FILTER_IGNORE
	set_process(false)
	visibility_changed.connect(_toggle)


func show_page(id:String) -> void:
	if tab!=id and id=="display":
		_measure=Time.get_ticks_msec()
		_frames=0
		_last=-1
	tab=id
	_toggle()
	queue_redraw()


func _toggle() -> void:
	set_process(is_visible_in_tree() and tab in ["audio","display"] and DisplayServer.get_name()!="headless")


func _process(d:float) -> void:
	_t+=d
	if tab=="display":
		_frames+=1
		var now:=Time.get_ticks_msec()
		if now-_measure<545:return
		_last=roundi(_frames*1000./(now-_measure))
		_frames=0
		_measure=now
		_t=.0
		queue_redraw()
	elif _t>=.041 and not GameState.settings.get("reduced_motion",false) and not GameState.settings.get("reduce_flashing",false):
		_levels[0]=maxf(_levels[0]-_t*43.,AudioServer.get_bus_peak_volume_left_db(0,0))
		_levels[1]=maxf(_levels[1]-_t*43.,AudioServer.get_bus_peak_volume_right_db(0,0))
		_t=.0
		queue_redraw()


func _text(copy:String,y:float,x:=.0,strong:=false) -> void:
	draw_string(P.font("strong" if strong else "number"),Vector2(x,y),copy,HORIZONTAL_ALIGNMENT_LEFT,int(size.x-x),15 if strong else 13,P.color("type" if strong else "muted"))


func _draw() -> void:
	if size.y<118. or size.x<150.:return
	var y:=size.y-117.
	draw_line(Vector2(0,y),Vector2(size.x,y),P.color("line"),1.)
	if tab in ["map","access"]:
		_text("Map legends",y+24.,0.,true)
		var set:Dictionary=Legend.CB_RAMPS.get(str(GameState.settings.get("cb_mode","off")),{})
		for i in 3:
			var ramp:Array=set.get(i+1,Legend.KEYS[i+1][4])
			var yy:=y+48.+i*25.
			var key:String=["Reach","Cure","Spread"][i]
			_text(key,yy)
			var unit:=(size.x-63.)/20.
			for j in 20:
				var start:=0 if j<10 else 1
				var current:Color=ramp[start].lerp(ramp[start+1],(j%10)/9.)
				draw_rect(Rect2(63.+j*unit,yy-12.,maxf(2.,unit-1.),12.),current)
	elif tab=="audio":
		_text("Stereo output",y+24.,0.,true)
		var still:bool=GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false)
		if still:
			_text("Meter held",y+54.)
			_text("Master   %d%%"%roundi(GameState.settings.master_volume*100.),y+84.)
			return
		var width:=(size.x-25.)/32.
		for i in 2:
			var yy:=y+55.+i*24.
			_text("R" if i else "L",yy)
			for k in 32:
				var lit:bool=float(_levels[i])>=-48.+k*1.5
				var c:=P.color("soft" if k<27 else "key")
				draw_rect(Rect2(22.+k*width,yy-12.,maxf(width-1.,1.),12.),c if lit else Color(c,.19))
		_text("−48   −36  −24  −12   0",y+103.,18.)
	else:
		var root_size:=get_window().size
		var detail:=str(GameState.settings.street_detail)
		match tab:
			"graphics":
				_text("Rendering",y+24.,0.,true)
				_text("Base     "+str(GameState.settings.graphics_quality).capitalize(),y+53.)
				_text("Streets  "+("Follow" if detail=="auto" else detail.capitalize()),y+78.)
				_text("MSAA     "+str(GameState.settings.msaa_2d).to_upper(),y+102.)
			"controls":
				_text("Navigation",y+24.,0.,true)
				_text("Ctrl + F     Search",y+53.)
				_text("Ctrl + Tab   Next",y+78.)
				_text("Esc          Back",y+102.)
			"gameplay":
				_text("Applied to all worlds",y+24.,0.,true)
				_text("Auto collect   "+("On" if GameState.settings.auto_collect else "Off"),y+53.)
				_text("Title card     "+("On" if GameState.settings.era_intro else "Off"),y+78.)
				_text("Last edition   "+("On" if GameState.settings.end_broadcast else "Off"),y+102.)
			_:
				_text("Current window",y+24.,0.,true)
				_text("%d × %d"%[root_size.x,root_size.y],y+53.)
				_text("Interface   %d%%"%roundi(GameState.settings.ui_scale*100.),y+78.)
				_text("FPS         %s"%(str(_last) if _last>=0 else "—"),y+102.)

