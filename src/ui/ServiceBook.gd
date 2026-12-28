extends HBoxContainer

## The operator sees private receipts and causal links. Public bulletins are
## a different edition and must never be sourced from these internal pages.
signal page(id: String, selected: String)
signal locate(region_id: String)
const P:=preload("res://src/ui/Print.gd")
const Office:=preload("res://src/sim/CivicOffice.gd")
const Record:=preload("res://src/sim/CampaignRecord.gd")
const Route:=preload("res://src/ui/ServiceRoute.gd")
const LIMIT:=24
var _st: SimState
var _mode: String
var _entries: Array
var _labels:=[]
var _first:=0
var _selected:=-1
var _index: VBoxContainer
var _scroll: ScrollContainer
var _article: VBoxContainer
var _pages: HBoxContainer
var _sheet: ScrollContainer
var _buttons: Array[Button]=[]
var _recent: Dictionary
var _crew: Array
var _sites:={}
var _bar: HBoxContainer
var _era: String
var _paper: Color
var _ink: Color
var _lead: Color
var _quiet: Color


func _stack(host:Node) -> ScrollContainer:
	var sc:=ScrollContainer.new()
	sc.size_flags_vertical=SIZE_EXPAND_FILL
	sc.size_flags_horizontal=SIZE_EXPAND_FILL
	sc.follow_focus=true
	sc.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	host.add_child(sc)
	return sc


func browse(st:SimState, section:String, pick:String="") -> void:
	_mode=section
	_st=st
	_era=st.era_id
	_paper=P.color("paper")
	_ink=P.color("ink")
	_lead=P.color("mark")
	_quiet=P.color("muted")
	_crew=Office.roster(_st)
	add_theme_constant_override("separation",22)
	if section=="requests":
		_agreements()
		return
	if section=="lines":
		_entries=Office.routes(_st)
		_entries.sort_custom(func(a:Dictionary,b:Dictionary):
			return _priority(a)<_priority(b))
		for row in _entries:
			_sites[row.from_id]=Office.place(st,row.from_id)
			_sites[row.to_id]=Office.place(st,row.to_id)
			_labels.append([str(row.name),_status(row)])
	else:
		_entries=Office.evidence(st) if section=="proof" else Office.ledger(st)
		_entries.reverse()
		for item in _entries:
			var kind:=str(item.get("moment","entry")).capitalize()
			_labels.append([str(item.title),str(item.stamp)+"     /     "+kind])
	if _entries.is_empty():
		_empty()
		return
	var col:=P.col(self,8,true)
	col.size_flags_stretch_ratio=.58
	_scroll=_stack(col)
	_index=P.col(_scroll,4,true)
	_pages=P.row(col,6)
	P.rule(self,P.color("line"),1,true)
	var doc:=P.col(self,10,true)
	_sheet=_stack(doc)
	_article=P.col(_sheet,10,true)
	_bar=P.row(doc,10)
	var i:=0
	if pick!="":
		for j in _entries.size():
			var d:Dictionary=_entries[j]
			if (_mode=="lines" and pick in [d.id,d.from_id,d.to_id]) or (_mode!="lines" and str(d.event_id)==pick):
				i=j
				break
	_show_index(i)


func _priority(d:Dictionary) -> int:
	if d.get("trip","")=="stranded":return 0
	if d.get("trip","")=="in_transit":return 1
	if not d.open:return 2
	return 3


func _status(d:Dictionary) -> String:
	if d.get("trip","")=="stranded":return "Crew stranded"
	if d.get("trip","")=="in_transit":return "In transit"
	return ("Open" if d.open else "Closed")+"    /    "+str(d.charter).capitalize()


func _empty() -> void:
	var col:=P.col(P.margin(self,10,18),13,true)
	col.custom_minimum_size.x=720
	if _mode=="proof":
		P.text(col,"A signature on the other shore","title",31,P.color("type"),_era,true)
		P.text(col,"A crew can bring back an independent account from its own counter or a neighbouring district. The receipt stays here even if the person who signed it goes off the air.","body",19,P.color("type"),_era,true)
		P.text(col,"A crew receipt can settle a claim at the same counter for 45 days. A recall can invalidate it. A second visit gives you another chance.","body",18,_quiet,_era,true)
	else:
		P.text(col,"Waiting for the first entry","title",30,P.color("type"),_era,true)
		P.text(col,"Requests, replies and decisions stay in this book. Each entry links back to the event that led to it, including decisions made without you.","body",18,_quiet,_era,true)
	if not _crew.is_empty():
		P.button(col,"Choose a crew",page.emit.bind("crews",""),"main",_era).size_flags_horizontal=SIZE_SHRINK_BEGIN


func _show_index(which:int) -> void:
	_first=(which/LIMIT)*LIMIT
	_buttons.clear()
	P.clear(_index)
	P.clear(_pages)
	var last:=mini(_first+LIMIT,_entries.size())
	for i in range(_first,last):
		var note:Array=_labels[i]
		var b:=P.button(_index,"%s\n%s"%note,_select.bind(i),"link",_era)
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		_buttons.append(b)
		P.rule(_index,P.color("line"))
	if _entries.size()>LIMIT:
		P.button(_pages,"Newer",_show_index.bind(_first-LIMIT),"quiet",_era,14).disabled=_first==0
		P.gap(_pages)
		P.text(_pages,"%d–%d  /  %d"%[_first+1,last,_entries.size()],"mono",13,_quiet)
		P.gap(_pages)
		P.button(_pages,"Older",_show_index.bind(last),"quiet",_era,14).disabled=last==_entries.size()
	_select(which)
	_scroll.ensure_control_visible.call_deferred(_buttons[which-_first])


func _select(i:int) -> void:
	if i<0 or i>=_entries.size():return
	_selected=i
	P.clear(_article)
	P.clear(_bar)
	for j in _buttons.size():
		P.action(_buttons[j],"chosen" if j+_first==i else "link",_era)
	_buttons[i-_first].grab_focus()
	_recent=_entries[i]
	if _mode=="lines":
		_route(_recent)
	else:
		_entry(_recent)
	_sheet.scroll_vertical=0


func after_sign(key:String) -> void:
	if _mode!="ledger" or _recent.get("chain","")!=key:return
	P.text(_bar,"Signed","label",14,P.color("soft"),_era)


func _entry(item:Dictionary) -> void:
	var audience:="Public copy" if item.visibility=="public" else "Private copy"
	_heading(audience.to_upper()+"     /     "+str(item.medium).to_upper()+"     /     "+str(item.stamp),str(item.title))
	var panel:=P.panel(_article,_paper,22,18)
	var letter:=P.col(panel,9,true)
	var by:=str(item.source_id)
	if by=="Operator" and item.get("automatic",false):by="Local decision"
	var tag:=str(item.get("moment","")).capitalize()
	P.text(letter,"%s     /     %s"%( [tag.to_upper(),by.to_upper()] ),"label",14,_lead,_era,true)
	var text:=str(item.get("transcript",item.get("text","")))
	if text!="":P.text(letter,text,"type" if _era=="e1919" else "body",18,_ink,_era,true)
	var choice:=str(item.get("choice",""))
	if choice!="":
		P.rule(letter,Color(_ink,.35))
		var origin:="Local decision" if item.get("automatic",false) else "Signed"
		P.text(letter,origin+"   /   "+choice,"strong",19,_lead,_era,true)
	for p in [["effect","Now"],["cost","Cost"],["forecast","Expected"]]:
		var value:=str(item.get(p[0],""))
		if value!="" and value!=text:P.text(letter,p[1]+"   /   "+value,"body",17,_ink,_era,true)
	var links:=[]
	var chain:=str(item.get("chain",""))
	var event:=int(item.event_id)
	var cause:=int(item.get("caused_by",0))
	if cause>0:
		var prior:=Record.get_event(_st,cause,true)
		if prior.get("kind","")=="civic":
			_jump("From",prior)
	var following:=0
	for record in Office.ledger(_st):
		if int(record.get("caused_by",0))==event:
			_jump("Led to",record)
			links.append(record.event_id)
		elif following==0 and int(record.event_id)>event and str(record.get("chain",""))==chain:
			following=record.event_id
	if following>0 and links.is_empty():
		_jump("Next entry",Record.get_event(_st,following,true))
	for crew in _crew:
		if crew.chain==chain:
			for proof in crew.receipts:
				if proof.event_id==event:
					P.text(_article,"Usable here until "+str(proof.date),"strong",16,P.CALLOUT,_era,true)
			P.button(_bar,"Crew",page.emit.bind("crews",chain),"quiet",_era)
			break
	if item.get("route","")!="":
		P.button(_bar,"Service route",page.emit.bind("lines",str(item.route)),"quiet",_era)
	var rid:=str(item.get("region_id",""))
	if _st.regions.has(rid):
		P.button(_bar,"Locate on map",locate.emit.bind(rid),"quiet",_era)


func _jump(title:String,target:Dictionary) -> void:
	if target.is_empty():return
	var b:=P.button(_article,"%s    /    %s    /    %s"%[title,target.stamp,target.title],page.emit.bind("ledger",str(target.event_id)),"quiet",_era)
	b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	b.alignment=HORIZONTAL_ALIGNMENT_LEFT


func _heading(small:String,large:String) -> void:
	P.text(_article,small,"label",14,P.color("soft"),_era,true)
	P.text(_article,large,"title",28,P.color("type"),_era,true)


func _route(item:Dictionary) -> void:
	var a:Dictionary=_sites[item.from_id]
	var b:Dictionary=_sites[item.to_id]
	_heading(("SEA" if item.mode=="sea" else "OVERLAND")+"     /     "+_status(item).to_upper(),item.name)
	var sketch:=Route.new()
	_article.add_child(sketch)
	sketch.chart(a.city,b.city,item,_era,_st.tick)
	var message:=""
	if item.get("trip","")=="in_transit":
		message=str(item.get("cargo","Crew"))+"   /   Expected "+_date(item.arrival_tick)
	if str(item.get("reason",""))!="":
		message+=("    ·    " if message!="" else "")+str(item.reason)
	if message!="":P.text(_article,message,"strong",16,P.CALLOUT,_era,true)
	var stops:=P.row(_article,21,true)
	for site in [a,b]:
		var col:=P.col(stops,6,true)
		var hold:="Service open" if site.open else "Service closed"
		var signal_state:="On air" if site.on_air else ("Lost" if site.lost else "Off air")
		P.text(col,site.city,"head",23,P.color("type"),_era,true)
		P.text(col,site.service,"strong",17,P.color("soft"),_era,true)
		P.rule(col,P.color("line"))
		for t in [site.holder,site.institution,hold+"    /    "+str(site.access).capitalize(),"Transmitter    /    "+signal_state,"Power    /    "+("On" if site.power else "Off"),"Staff    /    "+str(site.crew).capitalize()]:
			P.text(col,t,"body",16,P.color("type"),_era,true)
		if not site.on_air and site.get("silence_reason","")!="":P.text(col,site.silence_reason,"body",16,_quiet,_era,true)
		P.button(col,"Locate "+str(site.city),locate.emit.bind(str(site.region_id)),"quiet",_era)
	for crew in _crew:
		if crew.route==item.id:
			P.button(_bar,"Review crew",page.emit.bind("crews",str(crew.id)),"main",_era)
			break


func _date(tick:int) -> String:
	return _st.get_date_string(SimData.get_shared().balance,tick/6)


func _agreements() -> void:
	var summary:=Office.summary(_st)
	_article=P.col(_stack(self),12,true)
	_heading("NEXT HEARING     /     "+_date(summary.next_hearing) if summary.next_hearing>=0 else "SERVICE RECORD","No unanswered requests")
	P.text(_article,"Hearings settle earlier promises on the first of the month. A public service can stay open even if its transmitter goes quiet. Check both stops before you send a crew.","body",18,P.color("type"),_era,true)
	var stations:=P.row(_article,14,true)
	for branch in ["hall","coast"]:
		var status:Dictionary=summary.cases[branch]
		var p:=P.panel(stations,_paper,17,13)
		p.size_flags_horizontal=SIZE_EXPAND_FILL
		var col:=P.col(p,7,true)
		P.text(col,"Berlin    /    Prague    /    Vienna" if branch=="hall" else str(Office.place(_st,"grl").get("city","Nuuk"))+"    /    Reykjavík    /    Bergen","strong",18,_lead,_era,true)
		P.rule(col,Color(_ink,.37))
		for item in ["workers","council","account","agreement"]:
			P.text(col,item.capitalize()+"   /   "+str(status[item]).capitalize(),"body",17,_ink,_era,true)
		if status.guarantee:
			P.text(col,"A guarantee is available.","strong",17,_lead,_era,true)
	for job in summary.commitments:
		var line:=str(job.get("label",job.get("title","Duty")))+"    /    "+str(job.status).capitalize()
		if int(job.get("hearing_tick",-1))>=0:line+="    /    "+_date(job.hearing_tick)
		P.button(_article,line,page.emit.bind("ledger",str(job.event_id)),"quiet",_era)
	if not _crew.is_empty():
		P.text(_article,"Two shared authorizations cover twelve districts. Keep someone at home or send a crew to earn a signed receipt abroad. A returning crew releases its authorization.","body",17,_quiet,_era,true)
		var act:=P.row(_article)
		P.button(act,"Check crews",page.emit.bind("crews",""),"main",_era)
		P.button(act,"Routes and transmitters",page.emit.bind("lines",""),"quiet",_era)

