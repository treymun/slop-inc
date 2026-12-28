extends PanelContainer

## The chosen action stays pinned. Moving the pointer can audition other
## material without silently redirecting a purchase.
const P:=preload("res://src/ui/Print.gd")
const Copy:=preload("res://src/ui/TraitCopy.gd")
var bay:Control
var mark:Label
var price:Label
var heading:Label
var body:Label
var detail:Label
var _effects:Array[String]=[]
var branches:Label
var impact:Label
var notice:Label
var change:Button
var lines:=[]
var narrow:bool
var selected:=""
var _scroll:ScrollContainer


func assemble(small:bool,action:Callable) -> void:
	narrow=small
	custom_minimum_size.x=374 if small else 443
	var pad:=15 if narrow else 20
	add_theme_stylebox_override("panel",P.style(P.color("stock"),pad,pad))
	var page:=P.col(self,8 if narrow else 13)
	var line:=P.row(page,3)
	mark=P.text(line,"","label",12 if small else 14,P.color("soft"))
	P.gap(line)
	price=P.text(line,"","number",14 if small else 16,P.color("type"))
	heading=P.text(page,"","head",23 if small else 29,P.color("type"))
	heading.clip_text=true
	heading.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	bay=Control.new()
	bay.custom_minimum_size.y=128 if small else 176
	bay.size_flags_vertical=SIZE_EXPAND_FILL
	bay.size_flags_stretch_ratio=1.18
	page.add_child(bay)
	_scroll=ScrollContainer.new()
	_scroll.follow_focus=true
	_scroll.focus_mode=FOCUS_CLICK
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.custom_minimum_size.y=109 if small else 126
	_scroll.size_flags_vertical=SIZE_EXPAND_FILL
	page.add_child(_scroll)
	var space:=P.margin(_scroll,0,0,6,4)
	space.size_flags_horizontal=SIZE_EXPAND_FILL
	var notes:=P.col(space,6 if narrow else 9)
	body=P.text(notes,"","body",16 if narrow else 18,P.color("type"),"",true)
	detail=P.text(notes,"","strong",14 if narrow else 16,P.color("soft"),"",true)
	detail.resized.connect(_wrap_effects)
	branches=P.text(notes,"","body",14 if narrow else 16,P.color("muted"),"",true)
	P.rule(page,P.color("line"))
	var bottom:=P.col(page,4)
	impact=P.text(bottom,"","label",12 if small else 13,P.color("muted"))
	var measures:=P.row(bottom,8)
	for label in ["Infectivity","Severity","Lethality"]:
		var c:=P.col(measures,1,true)
		P.text(c,label,"strong",14 if small else 15,P.color("type"))
		var v:=P.text(c,"","number",14 if small else 16,P.color("muted"))
		lines.append(v)
	notice=P.text(bottom,"","body",14 if small else 15,P.color("muted"),"",true)
	notice.custom_minimum_size.y=23
	change=P.button(page,"Evolve",action,"main","",17 if narrow else 19)
	change.custom_minimum_size.y=44 if narrow else 52


func set_entry(sim:SimEngine,id:String) -> void:
	var reset:=id!=selected
	selected=id
	visible=not id.is_empty()
	if not visible:return
	var n:Dictionary=sim.data.upgrade_by_id[id]
	var held:bool=sim.state.owned_upgrades.has(id)
	var bill:Dictionary=sim.can_devolve(id) if held else sim.can_evolve(id)
	var owned:Dictionary=sim.state.owned_upgrades.get(id,{})
	var mutation:bool=owned.get("origin","")=="mutated"
	var status:=("MUTATED" if mutation else "EVOLVED") if held else ("AVAILABLE" if bill.ok else "DISCOVERED")
	var color:=Copy.tone(n.category)
	var delta:=sim.get_devolve_delta(id) if held else -sim.get_node_cost(id)
	mark.text=status
	mark.add_theme_color_override("font_color",Color("dbb3ff") if mutation else color)
	price.text=sim.state.get_date_string(sim.data.balance,int(owned.tick)/6) if held and owned.has("tick") else "%d DNA"%sim.get_node_cost(id)
	heading.text=n.name
	heading.tooltip_text=n.name
	body.text=Copy.caption(n,sim.state.era_id)
	_effects=Copy.effects(sim,n,held)
	_wrap_effects()
	detail.visible=not detail.text.is_empty()
	branches.text=_link_note(sim,n)
	branches.visible=not branches.text.is_empty()
	if reset:_scroll.scroll_vertical=0
	change.disabled=not bill.ok
	P.action(change,"quiet" if held or not bill.ok else "main","",17 if narrow else 19)
	if bill.ok:
		if held:
			change.text=("Remove    +%d DNA"%delta) if delta>=0 else ("Remove    −%d DNA"%(-delta))
		else:
			change.text="Evolve    −%d DNA"%(-delta)
		var left:=sim.state.mp+delta
		notice.text="%d DNA left after %s"%[left,"removal" if held else "purchase"]
		notice.add_theme_color_override("font_color",P.color("muted"))
		change.tooltip_text="Shift + Enter   Remove the selected trait" if held else "Enter   Evolve the selected trait"
	else:
		var reason:String=bill.get("reason","Unavailable")
		if not held and sim.state.mp < -delta:reason="Short by %d DNA"%(-delta-sim.state.mp)
		change.text="Removal locked" if held else "Evolve    %d DNA"%(-delta)
		change.tooltip_text=reason
		notice.text=reason
		notice.add_theme_color_override("font_color",P.CALLOUT)
	_measure(sim,id,held)


# Break at the edge of an effect, never between a signed number and
# its measure. A long sentence can still wrap within a single row.
func _wrap_effects() -> void:
	var font:=detail.get_theme_font("font")
	var px:=detail.get_theme_font_size("font_size")
	var width:=maxf(1.,detail.size.x-3.)
	var rows:=PackedStringArray()
	var line:=""
	for effect in _effects:
		var more:=line+"   /   "+effect
		if line=="":
			line=effect
		elif font.get_string_size(more,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x<=width:
			line=more
		else:
			rows.append(line)
			line=effect
	if line!="":rows.append(line)
	var result:="\n".join(rows)
	if result!=detail.text:detail.text=result


func _link_note(sim:SimEngine,n:Dictionary) -> String:
	var direct:Array[String]=[]
	var unknown:=0
	for other in sim.data.get_nodes_for_archetype(n.category,sim.state.archetype_id):
		if not n.id in other.get("prereqs",[]) or sim.state.owned_upgrades.has(other.id):continue
		if sim.is_node_revealed(other.id):direct.append(other.name)
		else:unknown+=1
	if unknown>0:direct.append("%d undiscovered"%unknown)
	if direct.is_empty():return ""
	return "Connected to "+"  ·  ".join(direct)


func _measure(sim:SimEngine,id:String,held:bool) -> void:
	impact.text="IF REMOVED" if held else "IF EVOLVED"
	var diff:=sim.preview_node_stats(id,held)
	var keys:=["dispersal","salience","virulence"]
	for i in keys.size():
		var key:String=keys[i]
		var line:Label=lines[i]
		var prior:float=diff.before[key]
		var post:float=diff.after[key]
		var d:=post-prior
		var fmt:="%.0f" if absf(roundf(prior)-prior)<.02 else "%.1f"
		var status:=fmt%prior
		if absf(d)>=.049:
			status+=" %s%.1f"%["+" if d>0. else "−",absf(d)]
		line.text=status
		line.add_theme_color_override("font_color",P.color("type") if absf(d)<.049 else P.color("soft"))
		line.mouse_filter=MOUSE_FILTER_PASS
		line.tooltip_text="Current %.2f   /   After %.2f"%[prior,post]


func page(direction:int) -> void:
	_scroll.scroll_vertical+=int(_scroll.size.y*.83*direction)

