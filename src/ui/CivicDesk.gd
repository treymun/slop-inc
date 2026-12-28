extends "res://src/ui/EditionSheet.gd"

## Personal correspondence, the roster, services and the book of receipts.
## Each window has a read-only view of ONE moment. Re-read the terms on
## signature. No visual selection authorises a posting or spends a day.
signal filed(result: Dictionary)
signal locate(region_id: String, show_services: bool)
const Office:=preload("res://src/sim/CivicOffice.gd")
const Record:=preload("res://src/sim/CampaignRecord.gd")
const Route:=preload("res://src/ui/ServiceRoute.gd")
const Street:=preload("res://src/ui/CityWindow.gd")
const Books:=preload("res://src/ui/ServiceBook.gd")
const GRANT:={"modern":"Send reply","e1919":"Sign telegram","e2019":"Confirm order"}
var engine: SimEngine
var start_tab:=""
var highlight:=""
var order: Dictionary
var proposal: Dictionary
var _st: SimState
var _root: VBoxContainer
var _tabs: HBoxContainer
var _feedback: Label
var _body: HBoxContainer
var _main: HBoxContainer
var _letter: VBoxContainer
var _details: VBoxContainer
var _terms: VBoxContainer
var _confirm: Button
var _book: Books
var _back: Button
var _choices: Array[Button]=[]
var _selector: Array[Button]=[]
var _page: String
var _tab_keys:={}
var _letters:=[]
var _crews:=[]
var _paths:={}
var _summary:={}
var _permit: Label
var _observer:=false
var _narrow:=false
var _seal:=false
var _missed:=""
var _rail: ScrollContainer
var _wheel: ScrollContainer
var _style: String


func _ready() -> void:
	_st=engine.state
	edition=_st.era_id
	extent=Vector2(1422,852)
	super._ready()
	_narrow=size.y<780. or size.x<1254.
	_root=P.col(margin,12,true)
	_tabs=P.row(_root,6)
	_feedback=P.text(_root,"","strong",16,P.CALLOUT,edition,true)
	_feedback.visible=false
	_body=P.row(_root,18,true)
	_body.size_flags_vertical=SIZE_EXPAND_FILL
	_style={"e1919":"General service office","e2019":"SNN   /   Field assignments","modern":"District services"}.get(edition,"District services")
	_observer=Office.observing(_st)
	if _observer:
		exit_button.text="Back to map"
	_read()
	var first:=start_tab
	if first=="": first="requests" if not _letters.is_empty() else ("crews" if not _crews.is_empty() else "lines")
	show_page(first,highlight)


func _read() -> void:
	_paths.clear()
	_letters.clear()
	_summary=Office.summary(_st)
	for path in Office.routes(_st):
		_paths[path.id]=path
	_crews=Office.roster(_st)
	_crews.sort_custom(func(a:Dictionary,b:Dictionary):
		return _rank(a)<_rank(b))
	for row in Office.opportunities(_st):
		if row.kind=="decision":
			_letters.append(row)
	P.clear(_tabs)
	_tab_keys.clear()
	for pair in [["requests","Requests" if _letters.size() else "Agreements"],["crews","Crews"],["lines","Service routes"],["ledger","Record"],["proof","Receipts"]]:
		if pair[0]=="crews" and _crews.is_empty():continue
		var title:=str(pair[1])
		if pair[0]=="requests" and _letters.size()>0:title+="   %d"%_letters.size()
		var key:=P.button(_tabs,title,show_page.bind(pair[0]),"quiet",edition,15)
		_tab_keys[pair[0]]=key
	P.gap(_tabs)
	var free:Dictionary=_summary.get("authorizations",{})
	var permits:="" if free.is_empty() else "%d of %d permits available"%[free.get("available",0),free.get("limit",0)]
	_permit=P.text(_tabs,"Observing   /   Local decisions" if _observer else permits,"strong",15,P.color("soft"),edition)
	_permit.tooltip_text="Two field authorizations are shared by all districts. Sending one crew leaves one authorization until they return or settle abroad."
	_permit.mouse_filter=MOUSE_FILTER_PASS


static func _rank(row: Dictionary) -> int:
	if row.state=="stranded":return 0
	if row.kind=="negotiate":return 1
	if row.kind=="return":return 2
	if row.state=="ready":return 5
	if row.state in ["lost","resident"]:return 6
	return 4


func show_page(id: String, selected: String="") -> void:
	if _seal:return
	_feedback.hide()
	_page=id
	_choices.clear()
	_selector.clear()
	_main=null
	_confirm=null
	_rail=null
	_book=null
	order={}
	proposal={}
	P.clear(_body)
	if not _tab_keys.has(id):
		id="requests"
		_page=id
	for key in _tab_keys:
		P.action(_tab_keys[key],"chosen" if id==key else "quiet",edition)
	_tab_keys[id].grab_focus()
	caption(_style,("OBSERVER" if _observer else "PERSONAL COPY")+"     /     "+_st.get_date_string(engine.data.balance))
	if id in ["ledger","lines","proof"] or id=="requests" and _letters.is_empty():
		_book=Books.new()
		_book.size_flags_horizontal=SIZE_EXPAND_FILL
		_body.add_child(_book)
		_book.page.connect(show_page)
		_book.locate.connect(_map)
		_book.browse(_st,id,selected)
		return
	var rows:=_crews if id=="crews" else _letters
	if rows.is_empty():return
	var which:=0
	for i in rows.size():
		if selected!="" and selected in [str(rows[i].get("chain","")),str(rows[i].id),str(rows[i].region_id),str(rows[i].get("to_id",""))]:
			which=i
			break
	if rows.size()>1:
		_rail=scroll(_body)
		_rail.size_flags_horizontal=SIZE_FILL
		_rail.custom_minimum_size.x=230. if _narrow else 252.
		var index:=P.col(_rail,3,true)
		for i in rows.size():
			var row:Dictionary=rows[i]
			var label:=str(row.title)
			var points:=str(row.place_name)
			if id=="crews":
				points+="    /    "+str(row.state).capitalize()
			var b:=P.button(index,label+"\n"+points,_choose.bind(i),"link",edition,14)
			b.alignment=HORIZONTAL_ALIGNMENT_LEFT
			b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
			b.custom_minimum_size.y=54
			b.tooltip_text=str(row.get("reason",""))
			_selector.append(b)
			P.rule(index,P.color("line"))
		P.rule(_body,P.color("line"),1,true)
	_main=P.row(_body,19,true)
	_choose(which)


func _choose(i:int) -> void:
	var row:Dictionary=(_crews if _page=="crews" else _letters)[i]
	_feedback.hide()
	if not _selector.is_empty():
		for j in _selector.size():
			P.action(_selector[j],"chosen" if i==j else "link",edition,14)
		_selector[i].grab_focus()
		_rail.ensure_control_visible.call_deferred(_selector[i])
	_choices.clear()
	_confirm=null
	proposal={}
	P.clear(_main)
	order=Office.brief(_st,row.id)
	var panel:=P.col(_main,9,true)
	panel.size_flags_stretch_ratio=.985
	var reading:=scroll(panel)
	_letter=P.col(reading,10,true)
	P.rule(_main,P.color("line"),1,true)
	var reply:=P.col(_main,10,true)
	reply.size_flags_stretch_ratio=1.12
	_wheel=scroll(reply)
	_details=P.col(_wheel,8,true)
	if order.is_empty():
		_show_crew(row)
		return
	_statement(order,row)
	var offered:Array=order.options
	P.text(_details,"COMPARE THE TERMS" if not _observer else "LOCAL OPTIONS","label",13,P.color("soft"),edition)
	var initial:=-1
	for j in offered.size():
		var choice:Dictionary=offered[j]
		var text:="%02d    %s"%[j+1,choice.label]
		if not choice.enabled:text+="    /    Unavailable"
		elif choice.get("default",false):text+="    /    If unanswered"
		var button:=P.button(_details,text,_select.bind(j),"quiet",edition,15)
		button.alignment=HORIZONTAL_ALIGNMENT_LEFT
		button.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		button.tooltip_text=str(choice.reason) if not choice.enabled else str(choice.now)
		_choices.append(button)
		if initial<0 and choice.enabled: initial=j
	_terms=P.col(_details,7,true)
	P.rule(reply,P.color("line"))
	var footer:=P.row(reply,8)
	_back=P.button(footer,"Leave open" if not _observer and order.deadline_tick>=0 else "Close",close,"link",edition)
	_back.tooltip_text="Return to the map. The date can advance again."
	P.gap(footer)
	_confirm=P.button(footer,"",_commit,"main",edition)
	_confirm.custom_minimum_size.x=173
	_select(maxi(0,initial))
	if _selector.is_empty() and not _choices.is_empty(): _choices[maxi(0,initial)].grab_focus()


func _street(id: String) -> void:
	if not _st.regions.has(id):return
	var site:=Office.place(_st,id)
	var frame:=P.panel(_letter,P.color("ground"))
	var col:=P.col(frame,0,true)
	if DisplayServer.get_name()!="headless":
		var street:=Street.new()
		col.add_child(street)
		street.custom_minimum_size.y=120. if _narrow else 164.
		street.add_child(street.thumbnail)
		var r:Dictionary=_st.regions[id]
		var pop:=maxf(1.,float(r.pop))
		var risen:=float(r.get("risen",0.))/pop
		street.update_view(engine.data,_st,id,clampf(float(r.collapsed)/pop+risen,0.,1.),float(r.active)/pop,float(r.get("recovered",0.))/pop,risen)
		if edition=="e1919" or GameState.settings.get("reduced_motion",false): street.set_still(site)
	var foot:=P.row(P.margin(col,10,4,6,4),6)
	var showing:="RECONSTRUCTION"
	if edition=="e1919":showing="PLATE"
	if edition=="e2019":showing="STREET MODEL"
	P.text(foot,showing+"   /   "+str(site.get("city",id)).to_upper(),"mono",12,P.color("muted"),edition,true)
	var btn:=P.button(foot,"Map",_map.bind(id),"link",edition,14)
	btn.tooltip_text="Pause and show this service on the atlas."


func _statement(note:Dictionary,row:Dictionary) -> void:
	var near:=_narrow and _page=="crews"
	_street(note.region_id)
	P.text(_letter,str(note.format).to_upper()+"    /    "+str(note.institution).to_upper(),"label",13,P.color("soft"),edition,true)
	P.text(_letter,note.title,"title",24 if near else 28,P.color("type"),edition,true)
	P.text(_letter,"%s    /    %s"%[note.speaker,note.role],"strong",16,P.color("soft"),edition,true)
	if note.deadline_tick>=0:
		var prefix:="Crew due" if _page=="crews" else "Reply by"
		P.text(_letter,prefix+"   "+note.deadline,"number",15,P.CALLOUT,edition,true)
	var paper:=edition=="e1919"
	var stock:=P.panel(_letter,P.color("paper") if paper else P.color("raised"),16,13)
	var ink:=P.color("ink") if paper else P.color("type")
	P.text(stock,note.text,"type" if paper else "body",17 if near else 18,ink,edition,true)
	if not str(note.objection).is_empty():
		P.text(_letter,str(note.objection),"body",16,P.color("type"),edition,true)
	if not str(note.context).is_empty():
		P.rule(_letter,P.color("line"))
		P.text(_letter,"LAST CONTACT","label",13,P.color("muted"),edition)
		P.text(_letter,str(note.context),"body",16,P.color("muted"),edition,true)
	if int(note.previous_event)>0:
		P.button(_letter,"Read the previous entry",show_page.bind("ledger",str(note.previous_event)),"link",edition)
	if _page=="crews": _receipt_links(_letter,row)


func _receipt_links(parent: Node, row: Dictionary) -> void:
	for item in row.get("receipts",[]):
		P.button(parent,"Receipt valid through "+item.date,show_page.bind("proof",str(item.event_id)),"quiet",edition,14)



func _show_crew(row: Dictionary) -> void:
	_street(row.region_id)
	P.text(_letter,row.title,"title",27,P.color("type"),edition,true)
	P.text(_letter,"%s   /   %s"%[row.speaker,row.workers],"strong",17,P.color("soft"),edition,true)
	P.text(_letter,row.reason,"body",17,P.color("type"),edition,true)
	_receipt_links(_letter,row)
	P.text(_details,"CREW STATUS","label",14,P.color("soft"),edition)
	P.text(_details,str(row.state).capitalize(),"title",29,P.color("type"),edition,true)
	var sketch:=Route.new()
	_details.add_child(sketch)
	sketch.chart(row.from_city,row.city,_paths.get(row.route,{}),edition,_st.tick)
	if row.deadline_tick>=0:
		var label:="Arrival" if row.state in ["outbound","returning"] else "End of shift"
		P.text(_details,label+"    /    "+row.deadline,"number",16,P.CALLOUT,edition,true)
	P.text(_details,"%s   /   %s route"%[row.authority,str(row.charter).capitalize()],"strong",17,P.color("type"),edition,true)
	P.text(_details,"Standing    /    "+str(row.standing).capitalize(),"body",17,P.color("soft"),edition,true)
	if row.guarantee:
		P.text(_details,"A guarantee from this crew can be used at another district’s hearing.","body",16,P.CALLOUT,edition,true)
	if row.event_id>0:
		P.button(_details,"Last entry",show_page.bind("ledger",str(row.event_id)),"link",edition)
	P.button(_details,"See both stops",show_page.bind("lines",str(row.route)),"quiet",edition)


func _select(index:int) -> void:
	if _seal or order.is_empty() or index<0 or index>=order.options.size():return
	for i in _choices.size():P.action(_choices[i],"chosen" if i==index else "quiet",edition,15)
	var option:Dictionary=order.options[index]
	proposal=Office.preview(_st,order.id,option.id,option.destination)
	P.clear(_terms)
	_confirm.disabled=true
	if proposal.is_empty():
		_feedback.text="This request has changed. Reopen the page to check the terms."
		_feedback.show()
		return
	_feedback.hide()
	_confirm.text=str(GRANT.get(edition,"Confirm"))
	if _observer:
		_confirm.text="Observing"
	elif not proposal.enabled:
		_confirm.text="Unavailable"
	else:
		_confirm.disabled=false
	_confirm.tooltip_text="Local authorities decide." if _observer else (str(proposal.label) if proposal.enabled else str(proposal.reason))
	var p:=proposal
	if not p.enabled:
		P.text(_terms,str(p.reason),"strong",16,P.CALLOUT,edition,true)
	if _observer and p.get("default",false):
		P.text(_terms,"The local authority expects to choose this when the deadline passes.","strong",16,P.CALLOUT,edition,true)
	_annotation("Now",p.now)
	_annotation("Cost",p.cost,true)
	_annotation("Later",p.later)
	var drawing:=Route.new()
	_terms.add_child(drawing)
	var path:Dictionary=_paths.get(p.get("route",""),{}).duplicate()
	if not path.is_empty() and p.from_id!=path.from_id:
		path["open"]=bool(p.enabled)
	path.erase("reverse")
	drawing.chart(p.from_city,p.city,path,edition)
	var dates:=[]
	if p.arrival_tick>=0 and str(p.arrival_date)!="":dates.append("Expected   "+str(p.arrival_date))
	if p.hearing_tick>=0 and str(p.hearing_date)!="":dates.append("Hearing   "+str(p.hearing_date))
	if not dates.is_empty():
		P.text(_terms,"\n".join(dates),"number",15,P.color("soft"),edition,true)
	if str(p.get("arrival_reason",""))!="":
		P.text(_terms,p.arrival_reason,"body",16,P.color("muted"),edition,true)
	if p.destination!=p.from_id:
		P.button(_terms,"Locate "+p.city,_map.bind(str(p.destination)),"link",edition)
	_wheel.scroll_vertical=0


func _annotation(name_text:String, body:String, caution:=false) -> void:
	if body.is_empty():return
	var line:=P.row(_terms,8)
	var field:=P.text(line,name_text.to_upper(),"label",13,P.CALLOUT if caution else P.color("soft"),edition)
	field.custom_minimum_size.x=63.
	field.size_flags_vertical=SIZE_SHRINK_BEGIN
	P.text(line,body,"body",16 if _narrow else 17,P.color("type"),edition,true)


func _map(id:String) -> void:
	close()
	locate.emit(id,true)


func _commit() -> void:
	if _seal or proposal.is_empty() or _observer or not proposal.enabled:return
	var checked:=Office.preview(_st,order.id,proposal.id,proposal.destination)
	if checked.is_empty() or not checked.enabled or checked!=proposal:
		show_page(_page,str(order.id))
		_feedback.text="The duty changed before signature. Review the new terms."
		_feedback.show()
		return
	_seal=true
	var label:=str(order.title)+" / "+str(order.id)
	var point:=GameState.checkpoint(_st,label)
	# A failed bookmark must never make an operator lose a decision by
	# advancing time or hiding the fact that the branch was not written.
	if not point.ok and _missed!=label:
		_feedback.text="No branch copy saved. "+str(point.error)+"  Press again to continue without a copy."
		_feedback.show()
		_missed=label
		_seal=false
		return
	var result:=engine.resolve_civic(order.id,checked.id,checked.destination)
	_seal=false
	if not result.ok:
		_read()
		show_page(_page)
		_feedback.text=str(result.error)
		_feedback.show()
		return
	var duty:=str(order.chain)
	_read()
	show_page("ledger",str(result.event_id))
	_feedback.text="Filed   /   "+str(checked.label)
	if not point.ok:_feedback.text+="    ·    No branch copy saved"
	_feedback.show()
	var status:=_tabs.get_child(0) as Button
	if _page=="ledger":
		if not _letters.is_empty(): status.grab_focus()
		else:exit_button.grab_focus()
	AudioManager.play_sfx("checkpoint")
	filed.emit(result)
	if _page=="ledger" and is_instance_valid(_book):
		_book.after_sign(duty)


func report_problem(text:String) -> void:
	_feedback.text=text
	_feedback.show()


func _unhandled_input(event:InputEvent) -> void:
	if closing or not visible:return
	if event is InputEventKey and event.pressed and not event.echo:
		var k:int=event.keycode
		if k>=KEY_1 and k<=KEY_3 and not _choices.is_empty():
			var i:=k-KEY_1
			if i<_choices.size():
				_select(i)
				_choices[i].grab_focus()
			get_viewport().set_input_as_handled()
			return
		if k==GameState.map_code("C"):
			close()
			get_viewport().set_input_as_handled()
			return
	super._unhandled_input(event)

