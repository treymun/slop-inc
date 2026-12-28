extends Control

## The notification tray is personal. A receipt or a private message
## reaching this tray does not imply an announcement on the public wire.
signal read_history
const P:=preload("res://src/ui/Print.gd")
const Switch:=preload("res://src/ui/MapKey.gd")
const Sheet:=preload("res://src/ui/EditionSheet.gd")
var history: Array
var button: Switch
var _banner: PanelContainer
var _caption: Label
var _title: Label
var _body: Label
var _fold: Button
var _state: SimState
var _left:=0.
var _era: String
var _active:=""
var _under:=false
var _slide: Tween
var blocked:=false


func _ready() -> void:
	_era=P.T._skin()
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	offset_right=-14
	offset_left=-402
	offset_top=76
	offset_bottom=272
	button=Switch.add(self,"Notices","bell",165,40,read_history.emit,"Notices","",GameState.map_key("N"),"tool")
	button.tooltip_text=GameState.map_hints("Read the notices for this campaign    [{N}]")
	button.position=Vector2(223,0)
	button.hide()
	_banner=P.panel(self,P.color("stock"))
	_banner.size.x=388.
	_banner.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	_banner.mouse_entered.connect(func():_under=true)
	_banner.mouse_exited.connect(func():_under=false)
	_banner.gui_input.connect(_read)
	var contents:=P.col(_banner,0,true)
	var top:=P.row(P.margin(contents,15,7,6,4))
	_caption=P.text(top,"","label",12,P.color("soft"),_era)
	P.gap(top)
	_fold=P.button(top,"Dismiss",_clear,"link",_era,13)
	var note:=P.panel(contents,P.color("paper") if _era!="modern" else P.color("raised"),15,12)
	var column:=P.col(note,5,true)
	_title=P.text(column,"","strong",17,P.color("type"),_era,true)
	_body=P.text(column,"","type" if _era=="e1919" else "body",16,P.color("ink" if _era!="modern" else "type"),_era,true)
	_body.max_lines_visible=4
	_body.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_banner.hide()
	set_process(false)


func bind(st:SimState,initial:Variant) -> void:
	_state=st
	if initial is Array:
		for row in initial.slice(-30):
			if row is Dictionary and row.has_all(["title","body","date","count"]):history.append(row)
	_clear()


func _read(event:InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		accept_event()
		read_history.emit()


func push(title:String,body:String,accent:Color) -> void:
	if _state==null:return
	var day:=_state.get_date_string(SimData.get_shared().balance)
	var group:=1
	var temporary:=title in ["SAVED","CAMERA","TIME HELD"]
	var repeated:=title==_active and _banner.visible
	if not temporary:
		if not history.is_empty() and history[-1].title==title and repeated:
			group=int(history.pop_back().count)+1
		history.append({"title":title,"body":body,"date":day,"count":group,"tint":accent.to_html(false)})
		if history.size()>30:history.pop_front()
	var badge:String={"modern":"ALERT","e2019":"SNN  /  DESK","e1919":"TELEGRAM"}.get(_era,"NOTICE")
	_caption.text=badge+"     /     "+day
	_title.text=EraStyle.title(title)+("    ×%d"%group if group>1 else "")
	_title.add_theme_color_override("font_color",P.color("mark") if _era!="modern" else accent.lightened(.26))
	_body.text=body
	_active=title
	button.hide()
	_left=2.3 if temporary else 6.25
	_banner.size=Vector2(388,0)
	_banner.tooltip_text=body+GameState.map_hints("\n\nFull record    [{N}]")
	_banner.show()
	if not repeated:
		if _slide:_slide.kill()
		if not GameState.settings.get("reduced_motion",false):
			_banner.position=Vector2(16,-4) if _era=="modern" else Vector2(0,-10)
			_banner.modulate.a=.2
			_slide=create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			_slide.tween_property(_banner,"position",Vector2.ZERO,.21)
			_slide.tween_property(_banner,"modulate:a",1.,.14)
	set_process(true)


func _clear() -> void:
	_active=""
	_under=false
	_banner.hide()
	button.visible=not history.is_empty()
	button.copy("Notices   %d"%history.size(),"",GameState.map_key("N"))
	set_process(false)


func _process(delta:float) -> void:
	if blocked or _under or not is_visible_in_tree():return
	_left-=delta
	if _left<=0.:_clear()


func push_aside(gap:float) -> void:
	if absf(offset_right+14.+gap)>.35:
		offset_right=-14.-gap
		offset_left=offset_right-388.


func open(host:Node) -> Sheet:
	_clear()
	var book:=Sheet.new()
	book.edition=_era
	book.extent=Vector2(874,736)
	host.add_child(book)
	book.caption("Notices","PERSONAL COPY     /     LATEST FIRST")
	var sc:=book.scroll(book.margin)
	var col:=P.col(sc,11,true)
	if history.is_empty():
		P.text(col,"No notices yet.","body",18,P.color("type"),_era,true)
	for i in range(history.size()-1,-1,-1):
		var line:Dictionary=history[i]
		var title:=EraStyle.title(str(line.title))
		if int(line.count)>1:title+="   ×%d"%int(line.count)
		var tint:=Color.from_string(str(line.get("tint","")),P.color("soft")).lightened(.21)
		P.text(col,str(line.date)+"     /     "+title,"strong",17,tint,_era,true)
		P.text(col,str(line.body),"body",17,P.color("type"),_era,true)
		if i!=0:P.rule(col,P.color("line"))
	return book


func sync_shortcuts() -> void:
	button.tooltip_text=GameState.map_hints("Read the notices for this campaign    [{N}]")
	button.copy(button.first,button.second,GameState.map_key("N"))
	if not _banner.tooltip_text.is_empty():
		_banner.tooltip_text=_banner.tooltip_text.get_slice("\n\nFull record",0)+GameState.map_hints("\n\nFull record    [{N}]")
