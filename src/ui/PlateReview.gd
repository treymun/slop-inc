extends HBoxContainer

## Two views of the same paused campaign. The personal spending book
## includes removed choices. The live index only lists those still held.
signal visit(id:String)
const P:=preload("res://src/ui/Print.gd")
const Scope:=preload("res://src/ui/Darkfield.gd")
const Copy:=preload("res://src/ui/TraitCopy.gd")
var _sim:SimEngine
var _small:bool
var _bench:Scope
var _archive:TimelineChart
var _figures:=[]
var _sizes:=[]
var _title:Label
var _status:Label
var _use:Label
var _cool:Label
var _note:Label
var _holding:Button
var _history:Button
var _scroll:ScrollContainer
var _rows:VBoxContainer
var _past:=false
var _cursor:=-1
var _links:=[]
var _foot:Label


func assemble(small:bool) -> void:
	_small=small
	add_theme_constant_override("separation",18 if small else 28)
	var left:=P.col(self,9 if small else 12)
	left.custom_minimum_size.x=370 if small else 455
	_title=P.text(left,"","head",25 if small else 30,P.color("type"))
	_status=P.text(left,"","number",13 if small else 15,P.color("soft"))
	_bench=Scope.new()
	_bench.size_flags_vertical=SIZE_EXPAND_FILL
	_bench.custom_minimum_size.y=180
	left.add_child(_bench)
	P.rule(left,P.color("line"))
	_use=P.text(left,"","strong",18 if small else 20,P.color("type"))
	_cool=P.text(left,"","number",14 if small else 15,P.color("soft"))
	_note=P.text(left,"","body",16 if small else 18,P.color("muted"),"",true)
	var right:=P.col(self,10 if small else 16,true)
	var row:=P.row(right,7)
	for key in ["INFECTED","DEAD","REACHED","CURE"]:
		var v:=P.col(row,2,true)
		P.text(v,key,"label",13 if small else 14,P.color("muted"))
		var val:=P.text(v,"","number",22 if small else 27,P.color("type"))
		var sub:=P.text(v,"","body",14 if small else 16,P.color("muted"))
		_figures.append([val,sub])
	_archive=TimelineChart.new()
	_archive.interactive=true
	_archive.size_flags_vertical=SIZE_EXPAND_FILL
	_archive.size_flags_stretch_ratio=1.18
	_archive.custom_minimum_size.y=140 if small else 189
	right.add_child(_archive)
	var bands:=P.row(P.panel(right,P.color("stock"),13,8),8)
	for column in ["Cold","Heat","Wealth","Air","Sea","Land"]:
		var v:=P.col(bands,1,true)
		P.text(v,column,"body",14 if small else 16,P.color("muted"))
		_sizes.append(P.text(v,"","number",16 if small else 18,P.color("type")))
	row=P.row(right,6)
	_holding=P.button(row,"Active traits",_switch.bind(false))
	_history=P.button(row,"DNA ledger",_switch.bind(true))
	P.gap(row)
	_foot=P.text(row,"","number",13 if small else 14,P.color("soft"))
	_scroll=ScrollContainer.new()
	_scroll.follow_focus=true
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical=SIZE_EXPAND_FILL
	_scroll.custom_minimum_size.y=142
	right.add_child(_scroll)
	_rows=P.col(_scroll,4,true)


func update_review(engine:SimEngine) -> void:
	_sim=engine
	var st:=engine.state
	var a:Dictionary=engine.data.archetype_by_id[st.archetype_id]
	var color:=Color(a.accent_color).lightened(.19)
	_title.text=a.name+"    /    "+a.codename
	_title.add_theme_color_override("font_color",color)
	_title.tooltip_text=a.mechanic_desc
	_title.mouse_filter=MOUSE_FILTER_PASS
	_status.text=Copy.line(engine)
	_bench.specimen(load(a.specimen_art),Color(a.accent_color),"%02d HELD"%st.owned_upgrades.size(),minf(1.,st.owned_upgrades.size()/16.))
	_use.text=a.active_ability_name
	_note.text=a.active_ability_desc
	var ability:=engine.can_use_active_ability()
	_cool.text=("%d DNA   /   Ready on the map"%int(ability.cost)) if ability.ok else ability.get("reason","Unavailable")
	var total:=maxf(1.,st.total_pop)
	var losses:=st.global_collapsed+st.global_risen
	_value(0,FormatUtil.format_exact_short(st.global_active),FormatUtil.format_pct(st.global_active/total)+" of the world")
	var sub:="%s walking"%FormatUtil.format_exact_short(st.global_risen) if st.global_risen>=1. else FormatUtil.format_pct(losses/total)+" of the world"
	_value(1,FormatUtil.format_exact_short(losses),sub)
	_value(2,str(st.regions_reached),"of %d regions"%st.regions.size())
	_value(3,"%d%%"%floori(st.research_progress),"Deployed" if st.research_deployed else ("Under way" if st.research_discovered else "Not started"))
	var keys:=["polar_adapt","arid_adapt","infra_pierce","air_affinity","sea_affinity","land_affinity"]
	for j in keys.size():
		var v:=float(st.stats.get(keys[j],0.))
		_sizes[j].text=("%.0f%%"%(100.*v)) if j<3 else ("None" if j==3 and not engine.data.era.flights else "×%.2f"%v)
	_archive.era=st.era_id
	_archive.events=preload("res://src/sim/CampaignRecord.gd").reports(st)
	_archive.set_data(st.snapshots)
	_switch(_past)


func _value(index:int,v:String,sub:String) -> void:
	_figures[index][0].text=v
	_figures[index][1].text=sub


func _switch(past:bool) -> void:
	_past=past
	_cursor=-1
	_links.clear()
	P.action(_holding,"quiet" if past else "chosen")
	P.action(_history,"chosen" if past else "quiet")
	P.clear(_rows)
	_scroll.scroll_vertical=0
	var st:=_sim.state
	if past:
		_foot.text="%d DNA spent"%st.total_mp_spent
		var printed:=0
		for i in range(st.action_log.size()-1,-1,-1):
			var entry:Dictionary=st.action_log[i]
			if entry.get("action","") not in ["evolve","devolve","ability"]:continue
			var desc:Dictionary=_sim.data.upgrade_by_id.get(entry.get("node_id",""),{})
			var what:String=desc.get("name","")
			var cost:="—"
			if entry.action=="ability":
				var a:Dictionary=_sim.data.archetype_by_id[st.archetype_id]
				what=a.active_ability_name
				# A legacy action can omit its actual cost.
				if entry.has("cost"):cost="−%d DNA"%entry.cost
			elif entry.action=="devolve":
				what="Removed "+what
				if entry.has("delta"):cost=("%+d DNA"%entry.delta).replace("-","−")
			elif entry.has("cost"):cost="−%d DNA"%entry.cost
			_ledger(what,int(entry.get("tick",0)),cost)
			printed+=1
		if printed==0:_blank("Purchases, removals and special actions will appear here.")
	else:
		var count:=st.owned_upgrades.size()
		_foot.text="%d held    /    %d mutations"%[count,st.mutation_count]
		var items:=st.owned_upgrades.keys()
		items.reverse()
		for id in items:
			var n:Dictionary=_sim.data.upgrade_by_id.get(id,{})
			if n.is_empty():continue
			var record:Dictionary=st.owned_upgrades[id]
			var owner:String="Mutation" if record.get("origin","")=="mutated" else Copy.NAMES.get(n.category,"")
			_ledger(n.name,int(record.get("tick",0)),owner,id)
		if count==0:_blank("Select a branch above to see what you can afford. Traits bought or discovered on their own will appear here.")


func _blank(copy:String) -> void:
	P.text(_rows,copy,"body",16 if _small else 18,P.color("muted"),"",true)


func _ledger(title:String,tick:int,stamp:String,id:="") -> void:
	var line:=P.row(_rows,13)
	var date:=_sim.state.get_date_string(_sim.data.balance,int(tick/6))
	var date_key:=P.text(line,date,"number",13 if _small else 14,P.color("muted"))
	date_key.custom_minimum_size.x=131 if _small else 156
	if id!="":
		var b:=P.button(line,title,func():visit.emit(id),"link","",15 if _small else 17)
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.size_flags_horizontal=SIZE_EXPAND_FILL
		b.tooltip_text="Locate on the board"
		_links.append([b,id])
	else:
		var posted:=P.text(line,title,"body",16 if _small else 18,P.color("type"))
		posted.size_flags_horizontal=SIZE_EXPAND_FILL
	P.text(line,stamp,"number",14,P.color("soft"))
	P.rule(_rows,P.color("line"))


func browse(k:int) -> bool:
	if k in [KEY_LEFT,KEY_RIGHT]:
		_switch(k==KEY_RIGHT)
		return true
	if k in [KEY_UP,KEY_DOWN,KEY_PAGEUP,KEY_PAGEDOWN]:
		if _past or k in [KEY_PAGEUP,KEY_PAGEDOWN]:
			var direction:=1 if k in [KEY_DOWN,KEY_PAGEDOWN] else -1
			_scroll.scroll_vertical+=direction*(int(_scroll.size.y*.85) if k in [KEY_PAGEUP,KEY_PAGEDOWN] else 48)
		elif not _links.is_empty():
			if _cursor>=0:P.action(_links[_cursor][0],"link","",15 if _small else 17)
			_cursor=clampi(_cursor+(1 if k==KEY_DOWN else -1),0,_links.size()-1)
			var link:Button=_links[_cursor][0]
			P.action(link,"chosen","",15 if _small else 17)
			_scroll.ensure_control_visible(link)
		return true
	if k in [KEY_ENTER,KEY_KP_ENTER] and _cursor>=0:
		visit.emit(_links[_cursor][1])
		return true
	return false
