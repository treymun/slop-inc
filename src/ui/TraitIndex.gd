extends VBoxContainer

signal select(id:String)
signal preview(id:String)
signal filtered
var search:LineEdit
const P:=preload("res://src/ui/Print.gd")
const Copy:=preload("res://src/ui/TraitCopy.gd")
var buttons:={}
var keys:Array=[]
var _small:bool
var _field:=0
var _filters:=[]
var _engine:SimEngine
var _shown:Array
var _selected:=""
var _page:ScrollContainer
var _stack:VBoxContainer
var _count:Label


func assemble(small:bool) -> void:
	_small=small
	var line:=P.row(self,6)
	for name in ["All discovered","Can afford","Held"]:
		_filters.append(P.button(line,name,_filter.bind(_filters.size())))
	search=LineEdit.new()
	search.placeholder_text="Find in this branch"
	search.accessibility_name="Search discovered traits in this branch"
	search.tooltip_text="Ctrl + F   Search names and descriptions"
	search.clear_button_enabled=true
	search.max_length=64
	search.size_flags_horizontal=SIZE_EXPAND_FILL
	search.add_theme_font_override("font",P.font("body"))
	search.add_theme_font_size_override("font_size",15 if small else 17)
	search.add_theme_stylebox_override("normal",P.style(P.color("stock"),10,4,P.color("line"),1))
	search.add_theme_stylebox_override("focus",P.style(Color.TRANSPARENT,10,4,P.color("soft"),1))
	search.add_theme_color_override("font_color",P.color("type"))
	search.add_theme_color_override("font_placeholder_color",P.color("muted"))
	search.text_changed.connect(func(_text):_filter(_field))
	line.add_child(search)
	_count=P.text(line,"","number",14,P.color("muted"))
	_page=ScrollContainer.new()
	_page.follow_focus=true
	_page.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_page.size_flags_vertical=SIZE_EXPAND_FILL
	add_child(_page)
	_stack=P.col(_page,3,true)


func _filter(idx:int) -> void:
	_field=idx
	bind(_engine,_shown,_selected)
	filtered.emit()


func reset() -> void:
	_field=0
	search.text=""
	_page.scroll_vertical=0


func find_term() -> void:
	search.grab_focus()
	search.select_all()


func bind(engine:SimEngine,items:Array,chosen:String) -> void:
	_engine=engine
	_shown=items
	_selected=chosen
	for j in _filters.size():P.action(_filters[j],"chosen" if _field==j else "quiet")
	buttons.clear()
	keys.clear()
	P.clear(_stack)
	var owns:=engine.state.owned_upgrades
	var query:=search.text.strip_edges().to_lower()
	for n in items:
		var id:String=n.id
		var desc:=Copy.caption(n,engine.state.era_id)
		if query!="" and (str(n.name)+" "+desc).to_lower().find(query)<0:continue
		var held:bool=owns.has(id)
		var check:Dictionary=engine.can_evolve(id)
		if _field==1 and not check.ok or _field==2 and not held:continue
		keys.append(id)
		var b:=P.button(_stack,"",_choose.bind(id),"link")
		var pad:=P.margin(b,13,6)
		var line:=P.row(pad,16)
		var art:=TextureRect.new()
		var ref:="res://assets/icons/node_%s.png"%n.icon
		art.texture=load(ref) if ResourceLoader.exists(ref) else load("res://assets/icons/node_dna.png")
		art.modulate=Copy.tone(n.category)
		art.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		art.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		art.custom_minimum_size=Vector2.ONE*(36. if _small else 44.)
		line.add_child(art)
		var c:=P.col(line,2,true)
		var state:=("Mutation" if owns.get(id,{}).get("origin","")=="mutated" else "Held") if held else "%d DNA"%engine.get_node_cost(id)
		P.text(c,n.name,"strong",16 if _small else 18,P.color("type"))
		P.text(c,desc,"body",14 if _small else 16,P.color("muted"),"",true)
		var price:=P.text(line,state,"number",14 if _small else 16,P.color("soft") if held else (P.CALLOUT if check.ok else P.color("muted")))
		price.custom_minimum_size.x=90 if _small else 113
		price.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		pad.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		b.custom_minimum_size.y=83 if _small else 88
		var fit:=func():
			if is_instance_valid(b):b.custom_minimum_size.y=maxf(68.,pad.get_combined_minimum_size().y)
		pad.minimum_size_changed.connect(fit)
		for child in b.find_children("*","Control",true,false):child.mouse_filter=MOUSE_FILTER_IGNORE
		b.accessibility_name="%s, %s"%[n.name,state]
		b.mouse_entered.connect(_point.bind(id))
		b.mouse_exited.connect(_point.bind(""))
		buttons[id]=b
	_count.text="%d / %d"%[keys.size(),items.size()]
	if keys.is_empty():
		P.gap(_stack,14)
		var hint:="Nothing here matches. Try another word or clear the search." if query!="" else "No choices here. Select All discovered to see the full list."
		P.text(_stack,hint,"body",17,P.color("muted"),"",true)
	focus_on(chosen,false)


func _point(id:String) -> void:
	if is_visible_in_tree():preview.emit(id)


func _choose(id:String) -> void:
	select.emit(id)


func step(current:String,direction:int) -> String:
	if keys.is_empty():return ""
	var idx:=keys.find(current)
	return keys[clampi(idx+direction,0,keys.size()-1)]


func focus_on(id:String,scroll:=true) -> void:
	_selected=id
	for k in buttons:
		var b:Button=buttons[k]
		var chosen:bool=k==id
		var st:=P.style(P.color("raised" if chosen else "stock"))
		if chosen:
			st.border_color=P.color("soft")
			st.border_width_left=3
		b.add_theme_stylebox_override("normal",st)
	if scroll and buttons.has(id):_scroll_to.call_deferred(id)


func _scroll_to(id:String) -> void:
	if is_inside_tree() and buttons.has(id):_page.ensure_control_visible(buttons[id])

