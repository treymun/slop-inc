extends PanelContainer

## Form for the active campaign and its optional starting choices.
const P:=preload("res://src/ui/Print.gd")
const CHALLENGE:={
	"casual":"A forgiving first run. More DNA and extra time before the Cure gathers pace.",
	"standard":"The standard game. Balance the race against the Cure with requests from the districts.",
	"tactical":"Warnings travel faster. Borders close early and the Cure leaves less room for mistakes.",
	"apex":"For returning players. Governments act almost at once. Even early decisions carry a cost."
}
var editor:Control
var genes:=false
var name_edit:LineEdit
var seed_edit:LineEdit
var _slim:bool
var _paper:bool
var _label:Color
var _ink:Color
var _minor:Color
var _rule:Color
var _rule_tab:Button
var _gene_tab:Button
var _details:VBoxContainer
var _genes:VBoxContainer
var _levels:={}
var _entries:={}
var _beholder:Button
var _story:Button
var _description:Label
var _record:Label
var _seed_tag:Label
var _role:Label
var _preview_head:Label
var _preview:Label
var _preview_goal:Label
var _highlight:=""
var _totals:=[]


func assemble(scene:Control,title:String,digits:String) -> void:
	editor=scene
	_slim=scene.compact
	_paper=scene.selected_era=="e1919"
	_label=P.color("mark" if _paper else "soft")
	_ink=P.color("ink" if _paper else "type")
	_minor=Color(_ink,.83) if _paper else P.color("muted")
	_rule=Color(_ink,.37) if _paper else P.color("line")
	var fill:=P.color("paper" if _paper else "stock")
	custom_minimum_size.x=382 if _slim else 475
	add_theme_stylebox_override("panel",P.style(fill,15 if _slim else 22,10 if _slim else 17))
	var root:=P.col(self,7 if _slim else 13)
	var row:=P.row(root,2)
	_rule_tab=_choice(row,"Campaign",show_genes.bind(false),16)
	_gene_tab=_choice(row,"Genes",show_genes.bind(true),16)
	_gene_tab.tooltip_text="G    View and equip your unlocked genes"
	_details=P.col(root,5 if _slim else 9)
	_details.size_flags_vertical=SIZE_EXPAND_FILL
	_genes=P.col(root,4 if _slim else 6)
	_genes.size_flags_vertical=SIZE_EXPAND_FILL
	_settings(title,digits)
	_drawer()
	P.rule(root,_rule)
	row=P.row(root,10)
	for header in ["START DNA","CURE RATE","SCORE"]:
		var block:=P.col(row,0,true)
		P.text(block,header,"label",11 if _slim else 12,_minor)
		_totals.append(P.text(block,"","number",19 if _slim else 23,_ink))
	show_genes(genes,false)


func _settings(title:String,digits:String) -> void:
	var both:=P.row(_details,6)
	_legend(both,"DIFFICULTY")
	P.gap(both)
	_record=P.text(both,"","body",14,_minor)
	var grid:=P.col(_details,3)
	var levels:HBoxContainer
	for i in editor.ORDER.size():
		var id:String=editor.ORDER[i]
		var diff:Dictionary=editor.sim_data.get_difficulty(id)
		if i%2==0:levels=P.row(grid,4)
		var btn:=_choice(levels,diff.name,editor._select_difficulty.bind(id),15 if _slim else 16)
		btn.tooltip_text=diff.description
		_levels[id]=btn
	_description=P.text(_details,"","body",15 if _slim else 17,_minor,"",true)
	_description.custom_minimum_size.y=54 if _slim else 60
	_description.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	P.gap(_details)
	P.rule(_details,_rule)
	var fields:=P.row(_details,12)
	var left:=P.col(fields,5,true)
	_legend(left,"STRAIN NAME")
	name_edit=_field(left,title,"Strain name",48)
	name_edit.placeholder_text="Random name"
	var right:=P.col(fields,5)
	right.custom_minimum_size.x=132 if _slim else 164
	_seed_tag=_legend(right,"SEED")
	seed_edit=_field(right,digits,"World seed",17)
	seed_edit.placeholder_text="Random"
	seed_edit.tooltip_text="A number, up to 15 digits. Repeat the same settings and seed to play the same opening."
	seed_edit.text_changed.connect(_validate)
	var dice:=P.row(_details,12)
	_choice(dice,"New name",_new_name,14)
	var roll:=_choice(dice,"New seed",_new_seed,14)
	roll.size_flags_horizontal=SIZE_FILL
	roll.custom_minimum_size.x=right.custom_minimum_size.x
	P.gap(_details)
	P.rule(_details,_rule)
	_legend(_details,"YOUR ROLE")
	var mode:=P.row(_details,4)
	_story=_choice(mode,"Play",_change_role.bind(false),16)
	_beholder=_choice(mode,"Observe",_change_role.bind(true),16)
	_role=P.text(_details,"","body",15 if _slim else 17,_minor,"",true)


func _change_role(value:bool) -> void:
	editor.observer=value
	editor.refresh()


func _field(parent:Control,value:String,description:String,limit:int) -> LineEdit:
	var e:=LineEdit.new()
	e.max_length=limit
	e.text=value
	e.select_all_on_focus=true
	e.size_flags_horizontal=SIZE_EXPAND_FILL
	e.custom_minimum_size.y=35 if _slim else 40
	e.accessibility_name=description
	e.add_theme_font_override("font",P.font("type" if _paper else "number"))
	e.add_theme_font_size_override("font_size",16)
	var hue:=Color(_ink,.07) if _paper else P.color("ground")
	e.add_theme_stylebox_override("normal",P.style(hue,8,4,_rule,1))
	e.add_theme_stylebox_override("focus",P.style(Color.TRANSPARENT,8,4,_label,2))
	e.add_theme_color_override("font_color",_ink)
	e.add_theme_color_override("font_placeholder_color",_minor)
	e.add_theme_color_override("selection_color",P.color("action"))
	e.add_theme_color_override("font_selected_color",Color.WHITE)
	e.add_theme_color_override("caret_color",_ink)
	e.text_submitted.connect(func(_s):e.release_focus())
	parent.add_child(e)
	return e


func _new_name() -> void:
	var names:Array=editor.RANDOM_NAMES.duplicate()
	names.erase(name_edit.text)
	name_edit.text=names.pick_random()


func _new_seed() -> void:
	seed_edit.text=str(randi_range(10000,9999999))
	_validate(seed_edit.text)


func valid_seed() -> bool:
	var digits:=seed_edit.text.strip_edges()
	return digits.is_empty() or (digits.is_valid_int() and digits.trim_prefix("-").trim_prefix("+").length()<=15)


func _validate(_value:String) -> void:
	_seed_tag.text="SEED" if valid_seed() else "1–15 DIGITS"
	_seed_tag.add_theme_color_override("font_color",_label if valid_seed() else P.color("mark" if _paper else "key"))
	editor.refresh()


func _legend(parent:Control,what:String) -> Label:
	return P.text(parent,what,"label",12 if _slim else 13,_label)


func _choice(parent:Control,caption:String,fn:Callable,px:int) -> Button:
	var b:=P.button(parent,caption,fn,"paper" if _paper else "quiet","",px)
	b.size_flags_horizontal=SIZE_EXPAND_FILL
	b.custom_minimum_size.y=29 if _slim else 35
	_paint(b,false)
	return b


func _paint(b:Button,on:bool,available:=true) -> void:
	var fill:=_ink if on else Color.TRANSPARENT
	var chosen:=P.color("paper" if _paper else "ink")
	var text:=chosen if on else (_ink if available else _minor)
	var y:=3 if _slim else 5
	var edge:=_rule if available else Color(_rule,.41)
	b.add_theme_stylebox_override("normal",P.style(fill,5,y,edge,0 if on else 1))
	b.add_theme_stylebox_override("hover",P.style(_ink.lerp(_label,.23) if on else Color(_ink,.095),5,y,_ink,1))
	b.add_theme_stylebox_override("pressed",P.style(_ink if on else Color(_ink,.19),5,y,_label,1))
	var focus:=P.style(Color.TRANSPARENT,5,y,_label,2)
	focus.set_expand_margin_all(1.)
	b.add_theme_stylebox_override("focus",focus)
	for attr in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
		b.add_theme_color_override(attr,text)
	if not available:b.add_theme_font_override("font",P.font("body"))
	b.accessibility_name=b.text+(", selected" if on else ("" if available else ", locked"))


func _drawer() -> void:
	var n:=0
	for slot in editor.selected_modifiers:
		if n>0:P.gap(_genes)
		var cap:=P.row(_genes)
		_legend(cap,str(slot).to_upper())
		P.gap(cap)
		if n==0:P.text(cap,"Optional   /   One per group","body",13,_minor)
		var cards:=P.col(_genes,4)
		var grid:HBoxContainer
		var mods:Array=editor.sim_data.modifiers_by_slot[slot]
		for j in mods.size():
			if j%2==0:grid=P.row(cards,4)
			var mod:Dictionary=mods[j]
			var id:String=mod.id
			var unlocked:=GameState.is_modifier_unlocked(id)
			var title:String=mod.name if unlocked else "– "+str(mod.name)
			var b:=_choice(grid,title,_pick.bind(id),14 if _slim else 15)
			_entries[id]=b
			var preview:=_inspect.bind(id)
			b.focus_entered.connect(preview)
			b.mouse_entered.connect(preview)
			b.tooltip_text=str(mod.desc) if unlocked else "Locked   /   "+str(mod.unlock_label)
		n+=1
	P.gap(_genes)
	P.rule(_genes,_rule)
	_preview_head=P.text(_genes,"","strong",16 if _slim else 18,_label)
	_preview=P.text(_genes,"","body",15 if _slim else 17,_ink,"",true)
	_preview.custom_minimum_size.y=38 if _slim else 45
	_preview.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	_preview_goal=P.text(_genes,"","body",14 if _slim else 16,_minor,"",true)
	_preview_goal.custom_minimum_size.y=32 if _slim else 38
	_preview_goal.vertical_alignment=VERTICAL_ALIGNMENT_TOP


func _pick(id:String) -> void:
	_inspect(id)
	if GameState.is_modifier_unlocked(id):
		editor._toggle_modifier(editor.sim_data.modifier_by_id[id].slot,id)


func _inspect(id:String) -> void:
	_highlight=id
	if id.is_empty():
		_preview_head.text="Your collection"
		_preview.text="Point to a gene or use the arrow keys to inspect it. Choose it again to remove it."
		_preview_goal.text="Locked genes open as you complete campaigns."
		return
	var mod:Dictionary=editor.sim_data.modifier_by_id[id]
	var available:=GameState.is_modifier_unlocked(id)
	var offered:bool=editor.selected_modifiers[mod.slot]==id
	_preview_head.text=mod.name+("   /   Chosen" if offered else ("" if available else "   /   Locked"))
	_preview.text=mod.desc
	if not available:
		_preview_goal.text=str(mod.unlock_label)+_progress(str(mod.unlock_condition))
	elif id=="vec_aerostream" and editor.selected_era=="e1919":
		_preview_goal.text="No flights in 1919. This gene will have no effect."
	else:
		_preview_goal.text="Choose again to remove." if offered else "Available for this campaign."


func _progress(cond:String) -> String:
	var record:Dictionary=GameState.career
	if cond=="reach_30_regions":return "   %d / 30"%int(record.get("max_regions_reached",0))
	if cond=="win_all_3":
		var count:=0
		for key in ["bacteria","virus","fungus"]:
			if record.get("victories_by_archetype",{}).get(key,0)>0:count+=1
		return "   %d / 3"%count
	return ""


func show_genes(on:bool,focus:=true) -> void:
	genes=on
	_details.visible=not genes
	_genes.visible=genes
	_paint(_gene_tab,genes)
	_paint(_rule_tab,not genes)
	if focus:
		if genes:_gene_tab.grab_focus()
		else:_rule_tab.grab_focus()


func refresh(diff:Dictionary,initial:int) -> void:
	var era:Dictionary=editor.sim_data.era
	for id in _levels:_paint(_levels[id],id==diff.id)
	var count:=int(GameState.career.get("victories_by_difficulty",{}).get(diff.id,0))
	_record.text="%d %s on %s"%[count,"win" if count==1 else "wins",diff.name]
	_description.text=CHALLENGE[diff.id]
	_totals[0].text=str(initial)
	_totals[1].text="%.0f%%"%(diff.research_rate_mult*era.research_rate_mult*100.)
	_totals[1].mouse_filter=MOUSE_FILTER_PASS
	_totals[1].tooltip_text="Starting rate for this difficulty and era. Genes, funding and world events change the final rate."
	_totals[2].text="×%.2f"%(diff.score_mult*era.score_mult) if not editor.observer else "—"
	_paint(_beholder,editor.observer)
	_paint(_story,not editor.observer)
	_role.text="The districts answer their own requests. The run earns no career rewards." if editor.observer else "Race the Cure, assign crews and decide which promises to keep."
	var used:int=3-editor.selected_modifiers.values().count("")
	_gene_tab.text="Genes    %d / 3"%used
	_gene_tab.accessibility_name=_gene_tab.text+(", selected" if genes else "")
	for mid in _entries:
		_paint(_entries[mid],editor.selected_modifiers.values().has(mid),GameState.is_modifier_unlocked(mid))
	_inspect(_highlight)

