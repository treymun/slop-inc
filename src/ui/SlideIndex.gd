extends HBoxContainer

## Six glass slides and one reversible optical stage. Keep the optics out
## of the tree's render loop when the notebook is covering the instrument.
const P:=preload("res://src/ui/Print.gd")
const Scope:=preload("res://src/ui/Darkfield.gd")
const BYLINE:={
	"bacteria":"Keep an even hand",
	"virus":"A game of chance",
	"fungus":"Bank sudden turns",
	"parasite":"Borrowed time",
	"prion":"Play the long game",
	"revenant":"Count the dead twice",
}
var editor:Control
var rows:={}
var frames:={}
var notes:=false
var _slim:bool
var _scope:Scope
var _turn:Button
var _lookup:Label
var _title:Label
var _name:Label
var _action:Label
var _price:Label
var _exhibit:VBoxContainer
var _reverse:PanelContainer
var _reading:VBoxContainer
var _scroll:ScrollContainer
var _slide_id:=""


func assemble(owner_scene:Control,width:int) -> void:
	editor=owner_scene
	_slim=editor.compact
	add_theme_constant_override("separation",14 if _slim else 23)
	var index:=P.col(self,0)
	index.custom_minimum_size.x=width
	var entries:Array=editor.sim_data.archetypes
	for i in entries.size():_make_row(index,entries[i],i)
	var unit:=P.col(self,8 if _slim else 12,true)
	var rail:=P.row(unit,10)
	_name=P.text(rail,"","title",29 if _slim else 38,P.color("type"))
	P.gap(rail)
	_turn=P.button(rail,"Field notes",_switch,"quiet","",14)
	_turn.size_flags_vertical=SIZE_SHRINK_CENTER
	_turn.tooltip_text="F   Show the complete notes for this slide"
	_exhibit=P.col(unit,0)
	_exhibit.size_flags_vertical=SIZE_EXPAND_FILL
	_scope=Scope.new()
	_scope.size_flags_vertical=SIZE_EXPAND_FILL
	_scope.custom_minimum_size.y=164
	_exhibit.add_child(_scope)
	var tag:=P.row(P.panel(_exhibit,P.color("stock"),13,7),8)
	_lookup=P.text(tag,"","label",12 if _slim else 13,P.color("soft"))
	P.gap(tag)
	P.text(tag,"Drag to turn   /   Scroll to zoom","body",13 if _slim else 14,P.color("muted"))
	_reverse=P.panel(unit,P.color("paper"),16 if _slim else 21,14)
	_reverse.size_flags_vertical=SIZE_EXPAND_FILL
	_scroll=ScrollContainer.new()
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.focus_mode=FOCUS_ALL
	_scroll.follow_focus=true
	_reverse.add_child(_scroll)
	_reading=P.col(P.margin(_scroll,0,0,9,0),9,true)
	_reading.get_parent().size_flags_horizontal=SIZE_EXPAND_FILL
	var copy:=P.col(unit,6 if _slim else 8)
	var row:=P.row(copy,6)
	_title=P.text(row,"","head",19 if _slim else 23,P.color("type"))
	_price=P.text(row,"","number",13 if _slim else 15,P.color("soft"))
	_price.size_flags_horizontal=SIZE_EXPAND_FILL
	_price.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_action=P.text(copy,"","body",16 if _slim else 18,P.color("type"),"",true)
	_action.custom_minimum_size.y=62 if _slim else 69
	_action.vertical_alignment=VERTICAL_ALIGNMENT_TOP
	show_notes(notes,false)


func _make_row(index:VBoxContainer,arch:Dictionary,i:int) -> void:
	var id:String=arch.id
	var b:=P.button(index,"",editor._select_archetype.bind(id),"link")
	rows[id]=b
	b.size_flags_vertical=SIZE_EXPAND_FILL
	b.tooltip_text="%d    %s"%[i+1,BYLINE.get(id,arch.name)]
	var line:=P.margin(b,12 if _slim else 16,1,8,1)
	line.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var row:=P.row(line,10 if _slim else 13)
	var icon:=TextureRect.new()
	# The black surround of the plate disappears on the illuminated tray.
	var positive:=CanvasItemMaterial.new()
	positive.blend_mode=CanvasItemMaterial.BLEND_MODE_ADD
	icon.material=positive
	icon.texture=load(arch.specimen_art)
	icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size=Vector2.ONE*(54. if _slim else 69.)
	row.add_child(icon)
	var stamp:=P.col(row,1)
	stamp.alignment=BoxContainer.ALIGNMENT_CENTER
	var tip:=P.text(stamp,arch.name,"head",21 if _slim else 24,P.color("type"))
	var signature:=P.text(stamp,arch.mechanic_title,"body",14 if _slim else 16,P.color("muted"))
	frames[id]={"name":tip,"tag":signature,"slide":icon,"tint":Color(arch.accent_color)}
	for ch in b.find_children("*","Control",true,false):ch.mouse_filter=MOUSE_FILTER_IGNORE
	var focus:=P.style(Color.TRANSPARENT,0,0,P.color("soft"),2)
	focus.set_expand_margin_all(0.)
	b.add_theme_stylebox_override("focus",focus)


func _switch() -> void:
	show_notes(not notes)


func show_notes(on:bool,focus:=true) -> void:
	notes=on
	_exhibit.visible=not notes
	_reverse.visible=notes
	_turn.text="View slide" if notes else "Field notes"
	_turn.tooltip_text="F   Return to the instrument" if notes else "F   Read the full entry"
	if focus:_turn.grab_focus()
	if notes and _slide_id!="":_notes(editor.sim_data.archetype_by_id[_slide_id])


func _notes(arch:Dictionary) -> void:
	P.clear(_reading)
	var ink:=P.color("ink")
	var mark:=P.color("mark")
	var sz:=16 if _slim else 18
	var head:=P.row(_reading)
	P.text(head,arch.codename,"label",14,mark)
	P.gap(head)
	var wins:=int(GameState.career.get("victories_by_archetype",{}).get(arch.id,0))
	P.text(head,"%d %s"%[wins,"victory" if wins==1 else "victories"],"strong",14,ink)
	P.text(_reading,arch.description,"body",sz,ink,"",true)
	P.text(_reading,arch.mechanic_title,"head",20,mark)
	P.text(_reading,arch.mechanic_desc,"body",sz,ink,"",true)
	P.rule(_reading,Color(ink,.35))
	P.text(_reading,"BASE VALUES    /    BEFORE GENES","label",12,mark)
	var group:=P.row(_reading,7)
	var stats:Dictionary=arch.base_stats
	var ids:=["polar_adapt","arid_adapt","tropical_adapt","air_affinity","sea_affinity","land_affinity"]
	var names:=["Cold","Heat","Tropics","Air","Sea","Land"]
	for i in ids.size():
		var c:=P.col(group,0,true)
		var v:=float(stats.get(ids[i],0.))
		var val:="%.0f%%"%(v*100.) if i<3 else "×%.2f"%v
		if i==3 and not editor.sim_data.era.flights:val="None"
		P.text(c,names[i],"body",14,ink)
		P.text(c,val,"number",14,ink)
	_scroll.scroll_vertical=0


func refresh(arch:Dictionary,wait:int) -> void:
	var id:String=arch.id
	if _slide_id!=id:
		_slide_id=id
		for key in rows:
			var on:bool=key==id
			var w:Dictionary=frames[key]
			var btn:Button=rows[key]
			var tint:Color=w.tint
			var shade:Color=P.color("stock").lerp(tint,.119) if on else Color.TRANSPARENT
			for part in ["normal","hover","pressed"]:
				var st:=P.style(shade if part=="normal" else P.color("raised").lerp(tint,.14 if part=="hover" else .22))
				st.border_color=tint if on else P.color("line")
				st.border_width_left=4 if on else 0
				st.border_width_bottom=0 if on else 1
				btn.add_theme_stylebox_override(part,st)
			btn.accessibility_name="%s, %s%s"%[w.name.text,w.tag.text,", selected" if on else ""]
			w.name.add_theme_color_override("font_color",tint.lightened(.26) if on else P.color("type"))
			w.tag.add_theme_color_override("font_color",P.color("type" if on else "muted"))
			w.slide.modulate=Color.WHITE if on else Color(.91,.91,.91)
		_name.text=arch.name
		_name.add_theme_color_override("font_color",Color(arch.accent_color).lightened(.26))
		_lookup.text=arch.codename
		_scope.specimen(frames[id].slide.texture,Color(arch.accent_color),"NO. %02d"%(1+rows.keys().find(id)))
		if notes:_notes(arch)
		_title.text=arch.active_ability_name
		_action.text=arch.active_ability_desc
	_price.text="%d DNA   /   %d days"%[int(arch.active_ability_cost),wait]
	_price.tooltip_text="Cost and time until the ability is ready again"
	_price.mouse_filter=MOUSE_FILTER_PASS

