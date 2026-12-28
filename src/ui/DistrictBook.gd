extends VBoxContainer

## The private register follows decisions to their actual receipts. The
## public press and broadcast pages use a separate publication filter.
signal requested(tick: int)
const P := preload("res://src/ui/Print.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Street := preload("res://src/ui/ArchiveStreet.gd")
var state: SimState
var _events := []
var _choice: OptionButton
var _list: VBoxContainer
var _scroll: ScrollContainer
var _right: VBoxContainer
var _detail_scroll: ScrollContainer
var _selected := 0
var _links := {}
var _era := ""


func _ready():
	_era=state.era_id
	size_flags_horizontal=Control.SIZE_EXPAND_FILL
	size_flags_vertical=Control.SIZE_EXPAND_FILL
	custom_minimum_size.y=354
	add_theme_constant_override("separation",10)
	_events=Civic.ledger(state)
	for row in state.flavor.get("story",{}).get("history",[]):
		_events.append(row)
	if _events.is_empty():
		_events=Memory.public_points(state)
	_events.sort_custom(Memory._by_date)
	var selectors := P.row(self)
	P.text(selectors,"LOCATION","label",14,P.color("soft",_era),_era)
	_choice=OptionButton.new()
	_choice.fit_to_longest_item=false
	_choice.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	P.action(_choice,"quiet",_era)
	selectors.add_child(_choice)
	var places := []
	for rid in state.regions:
		var caption := Memory.label(state,rid,state.tick)
		places.append({"rid":rid,"caption":caption})
	places.sort_custom(func(a,b):return a.caption<b.caption)
	_choice.add_item("All personal records")
	_choice.set_item_metadata(0,"")
	for place in places:
		_choice.add_item(place.caption)
		_choice.set_item_metadata(_choice.item_count-1,place.rid)
	_choice.item_selected.connect(_filter)
	P.text(selectors,"Private file    /    Select a place to compare its first and last snapshots.","body",15,P.color("muted",_era),_era,true)
	var panes := P.row(self,16,true)
	panes.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_scroll=ScrollContainer.new()
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus=true
	_scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	panes.add_child(_scroll)
	_list=P.col(_scroll,5,true)
	_right=P.col(panes,8,true)
	_right.size_flags_stretch_ratio=1.43
	_filter(0)


func _filter(i: int):
	var rid := str(_choice.get_item_metadata(i))
	P.clear(_list)
	_scroll.scroll_vertical=0
	_links={}
	var group := []
	for row in _events:
		if rid=="" or rid in [row.get("region_id",""),row.get("destination","")]:
			group.append(row)
	if rid!="":
		var ending := {"tick":state.tick,"day":state.get_day(),"kind":"place","title":"First and last view","region_id":rid}
		group.push_front(ending)
	if group.is_empty():
		P.text(_list,"No private entries survive. Choose a location above to compare the saved streets.","body",18,P.color("type",_era),_era,true)
		P.clear(_right)
		return
	var select := 0
	var last := -1
	var ix := 0
	for row in group:
		var date := int(row.get("day",0))
		if row.get("kind")=="place":
			P.text(_list,"SAVED VIEWS    /    DAY 0 – %d" % date,"number",14,P.color("soft",_era),_era)
		elif date!=last:
			P.text(_list,"DAY %d    /    %s" % [date,state.get_date_string(SimData.get_shared().balance,date)],"number",14,P.color("soft",_era),_era)
			last=date
		var title := str(row.get("choice",""))
		if title=="": title=str(row.get("title",""))
		var kind := str(row.get("moment", row.get("kind","Record"))).capitalize()
		var button := P.button(_list,title if kind=="Place" else kind+"    /    "+title,_inspect.bind(row,ix),"quiet",_era,15)
		button.alignment=HORIZONTAL_ALIGNMENT_LEFT
		button.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		_links[ix]=button
		if rid=="" and select==0 and row.get("kind")=="decision" and group[0].get("kind")!="decision": select=ix
		ix+=1
	_inspect(group[select],select)
	_show_row(_links[select])


func _show_row(button: Button):
	await get_tree().process_frame
	if is_instance_valid(button) and is_inside_tree(): _scroll.ensure_control_visible(button)


func _inspect(row: Dictionary, index: int):
	if _links.has(_selected): P.action(_links[_selected],"quiet",_era)
	_selected=index
	P.action(_links[index],"chosen",_era)
	P.clear(_right)
	var tick := Memory._tick(row)
	var rid := str(row.get("region_id",""))
	var place := Memory.label(state,rid,tick)
	var text := str(row.get("text",""))
	var site := Civic.place(state,rid,tick)
	var label := Memory.witness(state,row)
	if rid!="": label+=("    /    " if label!="" else "")+place
	if row.get("kind")=="place":
		text="The map retains only one view of this place." if state.snapshots.size()<2 else ""
	if rid!="" and row.get("kind")!="place":
		label+="    /    DAY %d" % int(tick/6)
	var bar := P.row(_right)
	P.text(bar,label,"strong",16,P.color("soft",_era),_era,true)
	P.button(bar,"Show on map",_go.bind(tick),"quiet",_era)
	var scroll := ScrollContainer.new()
	_detail_scroll=scroll
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus=true
	_right.add_child(scroll)
	var gutter := P.margin(scroll,0,0,8,0)
	gutter.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var page := P.col(gutter,8,true)
	var card := P.col(P.panel(page,P.color("paper",_era),17,12),6,true)
	var ink := P.color("ink",_era)
	var mark := P.color("mark",_era)
	P.text(card,row.get("title",""),"head",21,ink,_era,true)
	if text!="": P.text(card,text,"body",17,ink,_era,true)
	var prior := Record.get_event(state,int(row.get("decision",row.get("caused_by",0))),true)
	if prior.get("choice","")!="":
		var who := "Local decision" if prior.get("automatic",false) else "Your decision"
		P.text(card,"%s    /    %s" % [who,prior.choice],"strong",16,mark,_era,true)
		if prior.get("forecast","")!="":
			P.text(card,"Promised    /    "+str(prior.forecast),"body",16,ink,_era,true)
	for name in ["choice","effect","cost","forecast"]:
		if row.get(name,"")!="": P.text(card,name.capitalize()+"    /    "+str(row[name]),"body",16,ink,_era,true)
	if site.has("service"):
		var air := "On air" if site.get("on_air",false) else "Silent"
		if _era=="e1919": air="Wire open" if site.get("on_air",false) else "Wire silent"
		P.text(card,"%s    ·    %s    ·    %s" % [site.service,str(site.access).capitalize(),air],"strong",15,mark,_era,true)
	if rid!="":
		var pair := Street.new()
		page.add_child(pair)
		if pair.show_pair(state,rid,tick):
			pair.custom_minimum_size.y=267 if row.get("kind")=="place" else 310
			P.text(page,"Street reconstruction    /    nearest earlier saved views","body",14,P.color("muted",_era),_era,true)
		else: pair.queue_free()


func page(step: int):
	if is_instance_valid(_detail_scroll):
		_detail_scroll.scroll_vertical+=int(_detail_scroll.size.y*.8)*step


func _process(delta: float):
	if not is_visible_in_tree() or not is_instance_valid(_detail_scroll): return
	for id in Input.get_connected_joypads():
		var axis := Input.get_joy_axis(id,JOY_AXIS_RIGHT_Y)
		if absf(axis)>.22:
			_detail_scroll.scroll_vertical+=roundi(axis*620.*delta)
			break


func _go(tick: int):
	requested.emit(tick)
