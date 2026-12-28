extends "res://src/ui/EditionSheet.gd"

## A slot can originate in a different era than the one selected for the
## title room. Reading a row never changes the active atlas or the save.
signal workshop
signal campaign
signal stories
const Office := preload("res://src/sim/CivicOffice.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
var current_id := ""
var completed := false
var direct := false
var _repair := false
var _query := ""
var _order := 0
var _host: VBoxContainer
var _tools: HBoxContainer
var _items: VBoxContainer
var _scroll: ScrollContainer
var _message: Label
var _filter: LineEdit
var _summary: Array
var _problems: Array
var _name_box: HBoxContainer
var _active: Button
var _other := 0


func _ready() -> void:
	extent = Vector2(1240,772)
	super._ready()
	_host=P.col(margin,13,true)
	if direct:
		_open(current_id)
	else:
		_index()


func _index(feedback := "") -> void:
	direct=false
	_name_box=null
	caption("Campaign library","SAVED WORLDS     /     LOCAL ARCHIVE")
	P.clear(_host)
	var library:=GameState.library.catalogue()
	var live: Array=library.live
	var finished: Array=library.finished
	_problems=library.problems
	_other=live.size() if completed else finished.size()
	if _problems.is_empty():
		_repair=false
	_summary=_problems if _repair else (finished if completed else live)
	_tools=P.row(_host,6)
	for tab in [["In progress",live.size()],["Finished",finished.size()],["Recovery",_problems.size()]]:
		if tab[0]=="Recovery" and _problems.is_empty():
			continue
		var selected:bool=_repair if tab[0]=="Recovery" else not _repair and (tab[0]=="Finished")==completed
		var b:=P.button(_tools,"%s   %d"%tab,_tab.bind(tab[0]),"chosen" if selected else "quiet")
		if selected:
			_active=b
		if tab[0]=="Recovery":
			b.tooltip_text="Inspect interrupted saves and export their original files."
	P.gap(_tools)
	P.button(_tools,"Enter a code",_workshop,"link")
	_filter=LineEdit.new()
	_filter.placeholder_text="Find a world"
	_filter.clear_button_enabled=true
	_filter.custom_minimum_size=Vector2(188,36)
	_filter.text=_query
	_tools.add_child(_filter)
	_filter.text_changed.connect(func(value:String):
		_query=value
		_rows(false))
	var order:=OptionButton.new()
	for choice in ["Recently saved","World name","Days played"]:
		order.add_item(choice)
	_tools.add_child(order)
	order.select(_order)
	order.item_selected.connect(func(i:int):
		_order=i
		_rows(false))
	_message=P.text(_host,feedback,"body",15,P.color("soft"),"",true)
	_message.visible=feedback!=""
	_scroll=scroll(_host)
	_items=P.col(_scroll,0,true)
	_rows(true)
	_lay.call_deferred()


func _workshop() -> void:
	close()
	workshop.emit()


func _tab(key: String) -> void:
	_repair=key=="Recovery"
	completed=key=="Finished"
	_query=""
	current_id=""
	_index()


func _title(d: Dictionary) -> String:
	var caption_text:=str(d.get("label","")).strip_edges()
	if not caption_text.is_empty():
		return caption_text
	if d.get("tutorial",false):
		return "Tutorial"
	var story:=str(d.get("story",""))
	if story in ["World","World service",""]:
		story=str(d.get("archetype_id","campaign")).capitalize()
	return "%s   /   %s"%[d.get("strain_name","Campaign"),story]


func _rows(focus: bool) -> void:
	P.clear(_items)
	var search:=_query.strip_edges().to_lower()
	var ordered:=_summary.duplicate()
	if _order==1:
		ordered.sort_custom(func(a:Dictionary,b:Dictionary):return _title(a.get("summary",a)).naturalnocasecmp_to(_title(b.get("summary",b)))<0)
	elif _order==2:
		ordered.sort_custom(func(a:Dictionary,b:Dictionary):return int(a.get("summary",a).get("day",0))>int(b.get("summary",b).get("day",0)))
	var keeper: Button=_active
	var count:=0
	for item in ordered:
		var rec: Dictionary=item.summary if _repair else item
		var title:=_title(rec) if not rec.is_empty() else str(item.id)
		var lookup:="%s %s %s %s %s %s"%[title,item.id,rec.get("story",""),rec.get("start_year",""),rec.get("strain_name",""),rec.get("ending","")]
		if search!="" and not lookup.to_lower().contains(search):
			continue
		count+=1
		var id:=str(item.id)
		var stamp:="File  "+id.right(5).to_upper()
		if int(rec.get("saved_at",0))>0:
			var saved:=int(rec.saved_at)+int(Time.get_time_zone_from_system().bias)*60
			stamp+="    /    "+Time.get_datetime_string_from_unix_time(saved,true).left(16)
		P.rule(_items,P.color("line"))
		var h:=P.row(P.margin(_items,3,16,13,16),18)
		var date:=P.col(h,3)
		date.custom_minimum_size.x=108
		var year:=int(rec.get("start_year",0))
		var when:="e1919" if year==1919 else ("e2019" if year==2019 else "modern")
		P.text(date,str(year) if year>0 else "—","title",27,P.color("soft",when),when)
		P.text(date,"DAY %d"%int(rec.get("day",0)),"mono",14,P.color("muted"))
		var left:=P.col(h,4,true)
		P.text(left,title,"strong",20,P.color("type"),"",true)
		var line:=str(item.get("reason",""))
		if not _repair:
			var span:=int(item.get("regions_reached",0))
			line="%d %s    /    "%[span,"country" if span==1 else "countries"]
			if completed:
				var ending:=str(item.get("ending",""))
				line+=(ending if ending!="" else str(item.status).capitalize())+"    /    %s points"%FormatUtil.format_commas(float(item.get("score",0)))
			else:
				line+=("Serum %d%%" if item.get("era_id")=="e1919" else "Cure %d%%")%int(item.get("research_progress",0))
			if str(item.get("parent",""))!="":
				line+="    /    "+("Same starting world" if str(item.get("branch_label",""))=="" else "Branched on day %d"%int(item.branch_day))
				line+=" · "+str(item.parent).right(5).to_upper()
			if item.get("recovered",false):
				line+="    /    Previous working copy"
		P.text(left,line,"body",16,P.CALLOUT if _repair or item.get("recovered",false) else P.color("type"),"",true)
		P.text(left,stamp,"mono",13,P.color("muted"),"",true)
		var actions:=P.row(h,8)
		actions.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		var primary: Button
		if _repair:
			if "recover" in item.actions:
				primary=P.button(actions,"Recover",_recover.bind(id),"main")
			var ex:=P.button(actions,"Export copies",_export.bind(id))
			if not primary:
				primary=ex
		else:
			primary=P.button(actions,"Revisit" if completed else "Open",_open.bind(id),"main")
			primary.custom_minimum_size.x=103
			if not item.get("recovered",false):
				P.button(actions,"Rename",_rename.bind(id,str(item.get("label","")),left))
		if current_id==id:
			keeper=primary
	if count==0:
		var body:=P.col(P.margin(_items,4,44),12,true)
		var title:="No finished worlds yet" if completed else ("No campaigns in progress" if _other>0 else "Your first file begins in play")
		var hint:="Each campaign has its own save. Start a second world whenever you like. The tutorial stays separate."
		if completed:
			hint="Finish a campaign to revisit its map, read the last edition and compare your decisions."
		elif _other>0:
			hint="Your previous worlds are safe under Finished. Revisit one to choose a turning point and play a different outcome."
		if search!="":
			title="No matching campaigns"
			hint="Try a title, year, file number or case ending."
		P.text(body,title,"head",23,P.color("type"))
		P.text(body,hint,"body",18,P.color("muted"),"",true)
		if search!="":
			P.button(body,"Clear search",_tab.bind("Recovery" if _repair else ("Finished" if completed else "In progress")),"quiet").size_flags_horizontal=Control.SIZE_SHRINK_BEGIN
		else:
			var links:=P.row(body,10)
			if _other>0:
				P.button(links,"View open campaigns" if completed else "Revisit finished worlds",_tab.bind("In progress" if completed else "Finished"),"main")
			P.button(links,"New campaign",func():
				close()
				campaign.emit(),"main" if _other==0 else "quiet")
			P.button(links,"Browse stories",func():
				close()
				stories.emit())
			P.rule(body,P.color("line"))
			P.text(body,"IN THE ARCHIVE","label",14,P.color("soft"))
			for guide in [["01     Replay","Return to a specific day and watch a country change."],["02     Branch","Make a different decision from a saved checkpoint. The original stays on file."],["03     Compare","View the first time the two histories went their separate ways."]]:
				var entry:=P.row(body,19)
				var number:=P.text(entry,guide[0],"strong",17,P.color("soft"))
				number.custom_minimum_size.x=167
				P.text(entry,guide[1],"body",17,P.color("type"),"",true).size_flags_horizontal=SIZE_EXPAND_FILL
	_scroll.scroll_vertical=0
	if focus and is_instance_valid(keeper):
		keeper.grab_focus.call_deferred()
		_reveal.call_deferred(keeper)


func _reveal(node: Control) -> void:
	await get_tree().process_frame
	if is_instance_valid(node) and is_instance_valid(_scroll) and node.has_focus() and _scroll.is_ancestor_of(node):
		_scroll.ensure_control_visible(node)


func _open(id: String) -> void:
	current_id=id
	var read:=GameState.library.open_run(id)
	if not read.ok:
		_index(str(read.error))
		return
	var st:SimState=read.sim_state
	if st.status!="ongoing":
		GameState.replay_run(st)
		return
	direct=true
	P.clear(_host)
	caption(_title(read.summary),"WHEN YOU LEFT     /     DAY %d"%st.get_day())
	var top:=P.row(_host,17)
	for fact in [["Year",st.start_year],["Countries",st.regions_reached],["Serum" if st.era_id=="e1919" else "Cure","%d%%"%int(st.research_progress)],["DNA",st.mp],["Difficulty",st.difficulty_id.capitalize()]]:
		var cell:=P.col(top,4,true)
		P.text(cell,str(fact[0]).to_upper(),"label",13,P.color("muted"))
		P.text(cell,str(fact[1]),"head",22,P.color("type"))
	P.rule(_host,P.color("line"))
	_scroll=scroll(_host)
	var stack:=P.col(_scroll,11,true)
	if read.get("recovered",false):
		P.text(stack,"The last save was interrupted. This is the most recent working copy.","strong",17,P.CALLOUT,"",true)
	_requests(stack,st)
	for event in GameState.library.recap(st):
		var block:=P.col(stack,5)
		P.text(block,"DAY %d    /    %s"%[int(event.get("day",0)),str(event.get("title","Dispatch")).to_upper()],"label",13,P.color("soft"),"",true)
		P.text(block,str(event.get("text","")),"body",17,P.color("type"),"",true)
		if str(event.get("choice",""))!="":
			P.text(block,"Decision   /   "+str(event.choice),"strong",16,P.CALLOUT,"",true)
	if not stack.get_child_count():
		P.text(stack,"The first dispatches have yet to arrive.","body",17,P.color("muted"))
	var actions:=P.row(_host,12)
	P.button(actions,"All campaigns",_index)
	P.gap(actions)
	var play:=P.button(actions,"Resume campaign",GameState.continue_run.bind(read),"main")
	play.grab_focus()
	_lay.call_deferred()


func _requests(stack: VBoxContainer, st: SimState) -> void:
	var observer:=Office.observing(st) or Story.observing(st) or bool(st.flavor.get("archive",{}).get("config",{}).get("observer",false))
	if observer:
		P.text(stack,"OBSERVING    /    Local desks make the decisions. This world stays out of your career totals.","strong",16,P.CALLOUT,"",true)
	var requests:=[Story.pending(st),Office.brief(st)]
	requests.sort_custom(func(a:Dictionary,b:Dictionary):return int(a.get("deadline_tick",0x7fffffff))<int(b.get("deadline_tick",0x7fffffff)))
	for request in requests:
		if request.is_empty() or str(request.get("title","")).is_empty():
			continue
		var heading:="LOCAL DECISION" if observer else "AWAITING A REPLY"
		var due:=int(request.get("deadline_tick",-1))
		if request.get("kind","")=="ending":
			heading="CLOSING ACCOUNT"
		elif due>=st.tick:
			heading=("LOCAL DECISION    /    " if observer else "REPLY BY    /    ")+st.get_date_string(SimData.get_shared().balance,due/6)
		P.text(stack,heading+"    /    "+str(request.title).to_upper(),"label",14,P.CALLOUT,"",true)
		if not observer:
			P.text(stack,str(request.get("text","")),"body",17,P.color("type"),"",true)
		P.rule(stack,P.color("line"))


func _rename(id: String, label: String, parent: VBoxContainer) -> void:
	if is_instance_valid(_name_box):
		_name_box.queue_free()
	current_id=id
	_name_box=P.row(parent,7)
	var field:=LineEdit.new()
	field.max_length=60
	field.text=label
	field.placeholder_text="Leave empty for the original name"
	field.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var apply:=func():
		var result:=GameState.library.rename_run(id,field.text)
		_index("Saved the new title." if result.ok else str(result.error))
	_name_box.add_child(field)
	field.text_submitted.connect(func(_value):apply.call())
	P.button(_name_box,"Save",apply,"main")
	P.button(_name_box,"Cancel",_index)
	field.grab_focus()
	field.select_all()
	_reveal.call_deferred(field)


func _export(id: String) -> void:
	var target:="user://recovery/%d-%d"%[int(Time.get_unix_time_from_system()),Time.get_ticks_msec()]
	var result:=GameState.library.export_problem(id,target)
	_message.visible=true
	_message.text="Verified copies saved in "+str(result.path) if result.ok else str(result.error)


func _recover(id: String) -> void:
	var result:=GameState.library.recover_run(id)
	if result.ok:
		completed=result.sim_state.status!="ongoing"
		_repair=false
		_query=""
		current_id=id
	_index("Restored the last verified copy." if result.ok else str(result.error))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and direct and is_visible_in_tree():
		get_viewport().set_input_as_handled()
		_index()
		return
	super._unhandled_input(event)

