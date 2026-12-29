extends Control

## Projection controls use the actual camera. Map filters describe the
## campaign, detail overlays describe the place. They are independent.
signal command(action:String,value:Variant)
const P:=preload("res://src/ui/Print.gd")
const Switch:=preload("res://src/ui/MapKey.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const Story:=preload("res://src/sim/StoryCampaign.gd")
const Dials:=preload("res://src/ui/MapDashboard.gd")
const BASES:=["Cases","Reach","Response","Spread"]
const DETAILS:=["normal","services","weather","traffic"]
const NOTES:=["","Service lines and active transmitters","Current local sky and light","Transport and route interruptions"]
var tools: HBoxContainer
var tab: Switch
var projection: Switch
var find: Switch
var home: Switch
var layers: PanelContainer
var _base:={}
var _details:={}
var guide: PanelContainer
var guide_note: Label
var _legend:Dials.LensLegend
var case_link: Switch
var office: Switch
var drawer: VBoxContainer
var collapse: Switch
var minimized:=false
var _era: String
var _mode:=0
var _view:="normal"
var _coverage:=""
var _watching:=false
var _data:SimData
var _last_seen:=[]
var _case_first:=""
var _case_second:=""
var _service_first:=""
var _service_second:=""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_IGNORE
	_era=P.T._skin()
	_data=SimData.get_shared()
	tools=P.row(self,4)
	tools.position=Vector2(14,76)
	projection=Switch.add(tools,"Projection","globe",47,41,command.emit.bind("globe",null),"","","","tool")
	tab=Switch.add(tools,"Layers","layers",151,41,toggle,"Layers","",GameState.map_key("L"),"tool")
	find=Switch.add(tools,"Find","search",47,41,command.emit.bind("find",null),"","","","tool")
	home=Switch.add(tools,"Home","target",47,41,command.emit.bind("reset",null),"","","","tool")
	sync_shortcuts()
	_legend=Dials.LensLegend.new()
	add_child(_legend)
	_legend.position=Vector2(22,133)
	_legend.set_mode(0)
	guide=P.panel(self,P.color("stock"),10,7)
	guide.mouse_filter=MOUSE_FILTER_IGNORE
	guide_note=P.text(guide,"","body",14,P.color("soft"),_era,false)
	guide.size.x=307.
	guide.hide()
	drawer=P.col(self,4)
	drawer.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
	drawer.grow_vertical=GROW_DIRECTION_BEGIN
	case_link=Switch.add(drawer,"Case","case",292,56,command.emit.bind("case",null),"Case file","",GameState.map_key("J"),"contact")
	office=Switch.add(drawer,"Service","services",292,56,command.emit.bind("service",""),"Districts","",GameState.map_key("C"),"contact")
	collapse=Switch.add(self,"Minimise","close",29,26,_collapse,"","","","tool")
	collapse.set_anchors_preset(PRESET_BOTTOM_LEFT)
	collapse.tooltip_text="Fold or unfold the contacts"
	collapse.accessibility_name=collapse.tooltip_text
	_build_layers()
	resized.connect(_fit)
	_fit()


func _build_layers() -> void:
	layers=P.panel(self,P.color("stock"),17,13)
	layers.position=Vector2(14,123)
	layers.hide()
	var c:=P.col(layers,6,true)
	P.text(c,"MAP","label",13,P.color("soft"))
	for i in [0,3,1,2]:
		var detail:String=["Active cases","Places already reached","Public response","Rate of change"][i]
		var b:=P.button(c,detail,_apply.bind(i,""),"quiet",_era,15)
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		_base[i]=b
	P.rule(c,P.color("line"))
	P.text(c,"DETAIL","label",13,P.color("soft"))
	var row:=P.row(c,5)
	for i in DETAILS.size():
		if i==2:row=P.row(c,5)
		var key:=str(DETAILS[i])
		var b:=P.button(row,"Off" if i==0 else key.capitalize(),_apply.bind(-1,key),"quiet",_era,15)
		b.custom_minimum_size.x=129
		b.tooltip_text=NOTES[i] if i!=0 else "Hide the extra layer"
		_details[key]=b
	P.rule(c,P.color("line"))
	P.button(c,"Done",dismiss,"link",_era)
	layers.size.x=306.


func has_services() -> bool:
	return _details["services"].visible


func set_services(st:SimState) -> void:
	var available:=Civic.enabled(st) or st.flavor.has("airwaves")
	var key:Button=_details["services"]
	key.visible=available
	if st.flavor.has("airwaves"):
		key.text="Wires" if _era=="e1919" else "Signals"
		key.tooltip_text="Telegraph links and local power" if _era=="e1919" else "News coverage and local power"
	_details["normal"].size_flags_horizontal=SIZE_SHRINK_BEGIN if available else SIZE_EXPAND_FILL


func _apply(m:int,view:String) -> void:
	command.emit("layers",[_mode if m<0 else m,_view if view.is_empty() else view])


func refresh_map(m:int,view:String,globe:bool) -> void:
	projection.select(globe)
	projection.symbol="map" if globe else "globe"
	projection.queue_redraw()
	_mode=clampi(m,0,3)
	_view=view if view in DETAILS else "normal"
	for i in _base:P.action(_base[i],"chosen" if _mode==i else "quiet",_era)
	for key in _details:P.action(_details[key],"chosen" if _view==key else "quiet",_era)
	tab.select(layers.visible or _mode!=0 or _view!="normal")
	var label:String=str(BASES[_mode]) if _mode!=0 else "Layers"
	if _view!="normal":label=_details[_view].text
	tab.copy(label,"",GameState.map_key("L"))
	_legend.set_mode(_mode)
	_legend.visible=not layers.visible and _mode!=0
	guide.visible=not layers.visible and _view!="normal"
	guide_note.text=_details[_view].tooltip_text if _view!="normal" else ""
	if _view=="services" and _coverage!="":guide_note.text=_coverage
	guide.position=Vector2(14.,185. if _mode>0 else 124.)
	guide.size=Vector2(306,0)
	_fit()


func toggle() -> void:
	if layers.visible:
		dismiss()
		return
	layers.show()
	_legend.hide()
	guide.hide()
	tab.select(true)
	if GameState.keyboard_nav_active():_base[_mode].grab_focus()
	_fit()


func dismiss() -> void:
	if not layers.visible:return
	layers.hide()
	_legend.visible=_mode!=0
	guide.visible=_view!="normal"
	tab.select(_mode!=0 or _view!="normal")
	_fit()
	if GameState.keyboard_nav_active():tab.grab_focus()


func _collapse() -> void:
	minimized=not minimized
	_fit()


func _fit() -> void:
	if not is_instance_valid(collapse):return
	var tight:=size.y<745 or size.x<1360
	var folded:=minimized or (layers.visible and size.y<830.)
	var width:=58. if folded else (300. if tight else 340.)
	var h:=48. if folded else (52. if tight else 56.)
	var n:=int(case_link.visible)+int(office.visible)
	for b in [case_link,office]:
		b.custom_minimum_size=Vector2(width,h)
	if not folded:
		case_link.copy(_case_first,_case_second,GameState.map_key("J"))
		office.copy(_service_first,_service_second,GameState.map_key("C"))
	else:
		for b in [case_link,office]:
			b.copy("")
			b.accessibility_name=b.tooltip_text
	var height:=n*h+4.*maxi(0,n-1)
	drawer.visible=n>0 and (not layers.visible or size.y>720)
	drawer.offset_left=14
	drawer.offset_right=14+width
	drawer.offset_bottom=-112
	drawer.offset_top=-112-height
	collapse.visible=drawer.visible and not layers.visible
	collapse.offset_left=18+width
	collapse.offset_right=47+width
	collapse.offset_top=-112-height
	collapse.offset_bottom=-86-height
	collapse.symbol="next" if folded else "close"
	collapse.queue_redraw()


func select_view(st:SimState,rid:String,observer:bool,force:=false) -> void:
	var key:=[st.get_day(),rid,st.record.get("events",[]).size(),observer]
	if not force and _last_seen==key:return
	_last_seen=key
	_watching=observer
	if st.flavor.has("airwaves"):
		var desks:Dictionary=st.flavor.airwaves.desks
		var live:=0
		for desk in desks.values():
			if desk.level<SimEngine.RegionalPress.DOWN:live+=1
		var unit:="wires open" if _era=="e1919" else ("stations on air" if _era=="e2019" else "feeds online")
		_coverage="%d / %d %s    ·    Local power"%[live,desks.size(),unit]
		if _view=="services":guide_note.text=_coverage
	var file:=Story.brief(st)
	case_link.visible=not file.is_empty() and not st.is_tutorial
	if case_link.visible:
		_case_first=str(file.get("title","Case file"))
		if _case_first=="":_case_first="Case file"
		var unread:=int(file.get("unread",0))
		var status:="  ·  %d unread"%unread if unread>0 else ""
		var awaiting:bool=file.get("pending",false) and not observer
		var objective:=str(file.get("objective",""))
		var deadline:=int(file.get("deadline_tick",-1))
		var chapter:=str(file.get("chapter",""))
		if chapter=="":chapter="Private mail" if unread>0 else "Read the file"
		_case_second=chapter if not awaiting or deadline<0 else "Reply by "+_date(st,deadline)
		case_link.symbol="mail" if unread>0 else "case"
		case_link.select(awaiting)
		case_link.tooltip_text=_case_first+status+GameState.map_hints("    [{J}]\n")+_case_second
		if objective!="":case_link.tooltip_text+="\n"+objective
		_case_first+=status
	office.visible=Civic.enabled(st) and not st.is_tutorial
	if office.visible:
		var request:=Civic.brief(st)
		office.select(not request.is_empty() and not observer)
		_service_first="District services" if _era!="e1919" else "Service office"
		if not request.is_empty():
			_service_first=str(request.city)+"   /   "+str(request.speaker)
			_service_second=("Local reply   " if observer else "Reply by   ")+str(request.deadline)
			office.tooltip_text=str(request.title)+GameState.map_hints("    [{C}]\n")+str(request.text)+"\n"+_service_second
		else:
			var crews:=Civic.roster(st)
			var away:=0
			var here:Dictionary
			for item in crews:
				if item.state in ["visiting","stranded"]:away+=1
				if rid!="" and rid in [item.from_id,item.to_id]:here=item
			_service_second="Inspect agreements and routes"
			if not here.is_empty():_service_second=str(here.title)+"   /   "+str(here.state).capitalize()
			elif away>0:_service_second="%d %s abroad   /   Review"%[away,"crew" if away==1 else "crews"]
			elif not crews.is_empty():_service_second="%d of %d permits available"%[crews[0].available,crews[0].limit]
			office.tooltip_text=GameState.map_hints("District services    [{C}]\n")+_service_second+"\nManage crews, read receipts and check transmitters."
	_fit()


func _date(st:SimState,t:int) -> String:
	return st.get_date_string(_data.balance,maxi(st.get_day(),t/6))


func ceiling() -> float:
	if layers.visible:return layers.position.y+layers.size.y+9.
	if guide.visible:return guide.position.y+guide.size.y+9.
	return 187. if _mode>0 else 125.


func sync_shortcuts() -> void:
	projection.tooltip_text=GameState.map_hints("Switch atlas and globe    [{G}]")
	tab.tooltip_text=GameState.map_hints("Choose a map and an overlay    [{L}]")
	find.tooltip_text=GameState.map_hints("Find a country or city    [{F}]")
	home.tooltip_text=GameState.map_hints("Return to the whole world    [{R}]")
	for b in [projection,find,home]:b.accessibility_name=b.tooltip_text
