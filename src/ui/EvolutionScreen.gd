class_name EvolutionScreen
extends Control

## Owns focus, selection and transport lifetime. Only the explicit action
## below may write to the running game. Selection and hover stay separate.
signal closed
signal state_changed
const P:=preload("res://src/ui/Print.gd")
const Copy:=preload("res://src/ui/TraitCopy.gd")
const Board:=preload("res://src/ui/TraitGraph.gd")
const Index:=preload("res://src/ui/TraitIndex.gd")
const Review:=preload("res://src/ui/PlateReview.gd")
const Card:=preload("res://src/ui/TraitCard.gd")
const Transport:=preload("res://src/ui/ContactPrint.gd")
var engine:SimEngine
var sim_data:SimData
var current_tab:="symptoms"
var selected_node_id:=""
var hovered_node_id:=""
var _selected:={}
var _tabs:={}
var _order:Array=[]
var _revealed:Array=[]
var _compact:=false
var _mounted:=false
var _listed:=false
var _ready_again:=true
var _reflow:=false
var _kit:Control
var _graph_canvas:Board
var _directory:Index
var _review:Review
var _card:Card
var _screen:Transport
var _heading:Label
var _date:Label
var _mp_label:Label
var _diagram:Button
var _index:Button
var _tabbed:Control
var _body:HBoxContainer
var _position:Label
var _hint:Label
var _legend:Label
var _close:Button
var _count_tween:Tween
var _shown:=-1
var _last:String
var _previous:WeakRef
var _pad_active:=false


func _ready() -> void:
	sim_data=SimData.get_shared()
	theme=ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_STOP
	hide()
	resized.connect(_fit)


func open(sim_engine:SimEngine,initial_tab:="") -> void:
	if is_visible_in_tree():return
	var focus:=get_viewport().gui_get_focus_owner()
	_previous=weakref(focus) if focus else null
	var first:=engine!=sim_engine
	engine=sim_engine
	sim_data=engine.data
	var extra:=engine.state.archetype_id=="revenant"
	_order=["disease","transmission","symptoms","abilities"]
	if extra:_order.append("undeath")
	if first:
		_selected.clear()
		_listed=false
		_shown=-1
		current_tab="undeath" if extra else "symptoms"
		_mounted=false
	if initial_tab in _order:current_tab=initial_tab
	if not current_tab in _order:current_tab="symptoms"
	show()
	if not _mounted or _compact!=_small():_build()
	_select_tab(current_tab)
	if not GameState.settings.get("reduced_motion",false):
		modulate.a=.21
		create_tween().tween_property(self,"modulate:a",1.,.128)


func close() -> void:
	if not visible:return
	_screen.stop()
	hovered_node_id=""
	hide()
	closed.emit()
	AudioManager.play_sfx("ui_close")
	if _previous and is_instance_valid(_previous.get_ref()) and _previous.get_ref().is_visible_in_tree():
		_previous.get_ref().grab_focus()
	_previous=null


func _small() -> bool:
	return size.x<1430 or size.y<844.


func _fit() -> void:
	if _mounted and not _reflow and visible and _small()!=_compact:
		_reflow=true
		_replace.call_deferred()


func _replace() -> void:
	_reflow=false
	if not visible or not is_inside_tree():return
	_build()
	_select_tab(current_tab)


func _build() -> void:
	_mounted=false
	if is_instance_valid(_screen):_screen.stop()
	if _count_tween:_count_tween.kill()
	P.clear(self)
	_tabs.clear()
	_compact=_small()
	_shown=-1
	var fill:=ColorRect.new()
	fill.color=P.color("ground")
	add_child(fill)
	fill.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var pad:=P.margin(self,16 if _compact else 29,12 if _compact else 21)
	pad.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var root:=P.col(pad,9 if _compact else 13)
	var strip:=P.row(root,13 if _compact else 22)
	var names:=P.col(strip,2,true)
	_heading=P.text(names,"","title",25 if _compact else 32,P.color("type"))
	_heading.clip_text=true
	_heading.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	_heading.mouse_filter=MOUSE_FILTER_PASS
	_date=P.text(names,"","number",13 if _compact else 15,P.color("muted"))
	var tabs:=P.row(strip,2 if _compact else 4)
	for i in _order.size():
		var id:String=_order[i]
		var b:=P.button(tabs,"",_select_tab.bind(id),"link","",14 if _compact else 16)
		b.custom_minimum_size=Vector2(138 if id=="transmission" else 112,41) if _compact else Vector2(169 if id=="transmission" else 141,50)
		b.size_flags_vertical=SIZE_SHRINK_CENTER
		_tabs[id]=b
	_mp_label=P.text(strip,"","number",23 if _compact else 29,P.CALLOUT)
	_mp_label.custom_minimum_size.x=121 if _compact else 148
	_mp_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_close=P.button(strip,"World map",close,"quiet","",16)
	_close.tooltip_text="E   Return to the map"
	_close.size_flags_vertical=SIZE_SHRINK_CENTER
	P.rule(root,P.color("line"))
	_review=Review.new()
	root.add_child(_review)
	_review.size_flags_vertical=SIZE_EXPAND_FILL
	_review.assemble(_compact)
	_review.visit.connect(_locate)
	_body=P.row(root,14 if _compact else 22)
	_body.size_flags_vertical=SIZE_EXPAND_FILL
	var sheet:=P.col(_body,9 if _compact else 14,true)
	var row:=P.row(sheet,4)
	_diagram=P.button(row,"Diagram",_list.bind(false))
	_index=P.button(row,"Index",_list.bind(true))
	_index.tooltip_text="I   Show the text index and filters"
	P.gap(row)
	_position=P.text(row,"","number",13 if _compact else 15,P.color("muted"))
	_graph_canvas=Board.new()
	_graph_canvas.size_flags_vertical=SIZE_EXPAND_FILL
	sheet.add_child(_graph_canvas)
	_graph_canvas.node_selected.connect(_on_node_selected)
	_graph_canvas.node_double_clicked.connect(_double)
	_graph_canvas.node_hovered.connect(_on_node_hovered)
	_directory=Index.new()
	_directory.size_flags_vertical=SIZE_EXPAND_FILL
	sheet.add_child(_directory)
	_directory.assemble(_compact)
	_directory.filtered.connect(_refilter)
	_directory.select.connect(_on_node_selected)
	_directory.preview.connect(_on_node_hovered)
	_legend=P.text(sheet,"","body",14 if _compact else 16,P.color("muted"),"",true)
	_card=Card.new()
	_body.add_child(_card)
	_card.assemble(_compact,_change)
	P.rule(root,P.color("line"))
	row=P.row(root,12)
	_hint=P.text(row,"","body",14 if _compact else 16,P.color("muted"),"",true)
	var mode:=P.text(row,"PAUSED","label",13,P.color("soft"))
	mode.tooltip_text="The map clock is stopped"
	_screen=Transport.new()
	add_child(_screen)
	_screen.install(_card.bay,_compact)
	_mounted=true


func _select_tab(id:String) -> void:
	if id not in _order:return
	var entering:=id!=current_tab
	current_tab=id
	_graph_canvas.hovered_id=""
	hovered_node_id=""
	_screen.stop()
	_screen.player.allow_discovery=TapeMonitor.can_collect(engine.state)
	_screen.player.stamp=engine.state.get_date_string(sim_data.balance)
	_last=""
	var overview:=id=="disease"
	_review.visible=overview
	_body.visible=not overview
	_screen.visible=not overview
	if overview:
		if entering:AudioManager.play_sfx("specimen_open")
		_review.update_review(engine)
	else:
		_directory.reset()
		selected_node_id=_selected.get(current_tab,"")
	_refresh_all()
	if not overview:_graph_canvas.cascade_in()


func _list(value:bool) -> void:
	_listed=value
	hovered_node_id=""
	_screen.inspect("")
	_graph_canvas.visible=not value
	_directory.visible=value
	P.action(_diagram,"quiet" if value else "chosen")
	P.action(_index,"chosen" if value else "quiet")
	if value:_directory.bind(engine,_revealed,selected_node_id)
	_refilter()
	_legend.text="Ctrl + F    Search this branch       Enter   Leave search       Esc   Clear search" if value else "A number is the DNA cost.    +   Held       M   Mutation       ?   Undiscovered"
	_hint_text()


func _refilter() -> void:
	# A selected action must always be visible in the current result set.
	if _listed and _directory.keys.is_empty():
		_card.hide()
		_screen.stop()
		_screen.hide()
		return
	if _listed and not selected_node_id in _directory.keys:
		selected_node_id=_directory.keys[0]
		_selected[current_tab]=selected_node_id
		_graph_canvas.select(selected_node_id)
		_directory.focus_on(selected_node_id,true)
	_last=""
	_card.set_entry(engine,selected_node_id)
	_screen.show()
	_screen.select(selected_node_id,false)
	_screen.fit.call_deferred()
	_hint_text()


func _hint_text() -> void:
	if current_tab=="disease":
		_hint.text="Left / Right   Active traits or ledger       Up / Down   Browse       %s   Locate on diagram"%("A" if _pad_active else "Enter")
	elif _last!="":
		_hint.text=_last
	elif _pad_active:
		_hint.text="D-pad   Select       A   Evolve       X   Remove       LB / RB   Branch       View   Index       Y   Recording       B   Map"
	else:
		_hint.text="Arrows   Select       Enter   Evolve       Shift + Enter   Remove       Tab   Branch       I   Index       Space   Recording"
	_hint.add_theme_color_override("font_color",P.color("soft" if _last!="" else "muted"))


func _known(category:String) -> Array:
	var seen:=[]
	for n in sim_data.get_nodes_for_archetype(category,engine.state.archetype_id):
		if engine.is_node_revealed(n.id):seen.append(n)
	return seen


func _refresh_all() -> void:
	var st:=engine.state
	_heading.text=st.strain_name
	_heading.tooltip_text=st.strain_name
	_date.text=st.get_date_string(sim_data.balance)+"  /  "+str(sim_data.archetype_by_id[st.archetype_id].name)
	_set_dna(st.mp)
	for id in _order:
		var b:Button=_tabs[id]
		var title:String=Copy.NAMES[id]
		var count:=0
		var known:=_known(id) if id!="disease" else []
		for n in known:
			if engine.can_evolve(n.id).ok:count+=1
		b.text=title+("  %d"%count if count>0 else "")
		b.tooltip_text="%d    %s"%[1+_order.find(id),title]
		if id!="disease":b.tooltip_text+="\n%d available at your current balance"%count
		P.action(b,"chosen" if id==current_tab else "link","",14 if _compact else 16)
		if id==current_tab:_revealed=known
	if current_tab=="disease":
		_hint_text()
		return
	var ids:=[]
	for n in _revealed:ids.append(n.id)
	if not ids.has(selected_node_id):selected_node_id=ids[0] if not ids.is_empty() else ""
	_selected[current_tab]=selected_node_id
	var all:=sim_data.get_nodes_for_archetype(current_tab,st.archetype_id)
	_position.text="%d / %d discovered    ·    %d held"%[ids.size(),all.size(),ids.filter(func(i):return st.owned_upgrades.has(i)).size()]
	_graph_canvas.bind(engine,current_tab,_revealed,all.size(),selected_node_id)
	_list(_listed)


func _set_dna(amount:int) -> void:
	if _shown==amount:return
	if _count_tween:_count_tween.kill()
	var prior:=_shown
	_shown=amount
	_mp_label.text="%d DNA"%amount
	if prior<0 or GameState.settings.get("reduced_motion",false):return
	_count_tween=create_tween()
	_count_tween.tween_method(func(n:float):_mp_label.text="%d DNA"%roundi(n),float(prior),float(amount),.21).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


func _on_node_selected(id:String,scroll:=false) -> void:
	if not visible or not _graph_canvas._contacts.has(id) or not engine.is_node_revealed(id):return
	selected_node_id=id
	_selected[current_tab]=id
	hovered_node_id=""
	_last=""
	_graph_canvas.select(id)
	_card.set_entry(engine,id)
	if _listed:_directory.focus_on(id,scroll)
	_screen.select(id,true)
	_hint_text()
	AudioManager.play_sfx("ui_click")


func _on_node_hovered(id:String) -> void:
	if not is_visible_in_tree() or not _mounted or current_tab=="disease" or _screen.large:return
	hovered_node_id=id
	_screen.inspect(id)


func _locate(id:String) -> void:
	var info:Dictionary=sim_data.upgrade_by_id.get(id,{})
	if info.is_empty() or info.category not in _order:return
	_listed=false
	_selected[info.category]=id
	_select_tab(info.category)
	_on_node_selected(id)


func _double(id:String) -> void:
	if id!=selected_node_id or engine.state.owned_upgrades.has(id):return
	_change()


func _change() -> void:
	if not visible or current_tab=="disease" or not _card.visible or _card.change.disabled or _screen.large:return
	var id:=selected_node_id
	if id=="" or not _ready_again:return
	var held:=engine.state.owned_upgrades.has(id)
	var before:=engine.state.mp
	var ok:=engine.devolve(id) if held else engine.evolve(id)
	if not ok:return
	_ready_again=false
	get_tree().create_timer(.174).timeout.connect(_release)
	var old:=[]
	for n in _revealed:old.append(n.id)
	_screen.inspect("")
	_refresh_all()
	if not held:_graph_canvas.trigger_purchase_burst(id,_mp_label.position)
	var added:=0
	for n in _revealed:
		if n.id not in old:
			added+=1
			_graph_canvas.trigger_reveal_pop(n.id)
	var delta:=engine.state.mp-before
	var cost:="%+d DNA"%delta
	var more:="    ·    %d new %s"%[added,"choice" if added==1 else "choices"] if added>0 else ""
	_last="%s %s    /    %s%s"%["Removed" if held else "Evolved",sim_data.upgrade_by_id[id].name,cost.replace("-","−"),more]
	_hint_text()
	AudioManager.play_sfx("ui_close" if held else "evolve_purchase")
	state_changed.emit()


func _release() -> void:
	_ready_again=true


func _walk(dir:Vector2) -> void:
	var id:=_directory.step(selected_node_id,-1 if dir.x+dir.y<0 else 1) if _listed else _graph_canvas.neighbor(dir)
	if id=="" or id==selected_node_id:return
	var focus:=get_viewport().gui_get_focus_owner()
	if focus:focus.release_focus()
	_graph_canvas._hover("")
	_on_node_selected(id,true)


func _input(event:InputEvent) -> void:
	if not is_visible_in_tree() or not _mounted:return
	var handled:=false
	if event is InputEventJoypadButton or event is InputEventKey or event is InputEventMouseButton:
		var pad:=event is InputEventJoypadButton
		if _pad_active!=pad:
			_pad_active=pad
			_hint_text()
	if _listed and _directory.search.has_focus():
		if event is InputEventKey and event.pressed:
			if event.keycode==KEY_ESCAPE and not _directory.search.text.is_empty():
				_directory.search.clear()
				_directory._filter(_directory._field)
			elif event.keycode in [KEY_ESCAPE,KEY_DOWN,KEY_ENTER,KEY_KP_ENTER,KEY_TAB]:
				_directory.search.release_focus()
			else:return
			get_viewport().set_input_as_handled()
		elif event is InputEventJoypadButton and event.pressed:
			_directory.search.release_focus()
			get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and event.is_command_or_control_pressed() and event.keycode==KEY_F and not _screen.large and current_tab!="disease":
		if not _listed:_list(true)
		_directory.find_term()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.alt_pressed and not event.ctrl_pressed and not event.meta_pressed:
		var k:int=event.keycode
		if event.echo and k not in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN,KEY_PAGEUP,KEY_PAGEDOWN]:return
		handled=_key(k,event.shift_pressed)
	elif event is InputEventJoypadButton and event.pressed:
		var k:int=event.button_index
		if _screen.large:
			if k==JOY_BUTTON_B:_screen.collapse()
			elif k==JOY_BUTTON_Y:_screen.mute()
			elif k==JOY_BUTTON_X:_screen.pause_play()
			else:return
			handled=true
		elif k==JOY_BUTTON_LEFT_SHOULDER or k==JOY_BUTTON_RIGHT_SHOULDER:
			handled=_key(KEY_TAB,k==JOY_BUTTON_LEFT_SHOULDER)
		elif k==JOY_BUTTON_B:
			close()
			handled=true
		elif current_tab=="disease":
			var nav:={JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN}
			if nav.has(k):handled=_review.browse(nav[k])
		else:
			match k:
				JOY_BUTTON_A:handled=_key(KEY_ENTER,false)
				JOY_BUTTON_X:handled=_key(KEY_ENTER,true)
				JOY_BUTTON_Y:handled=_key(KEY_SPACE,false)
				JOY_BUTTON_BACK:handled=_key(KEY_I,false)
				JOY_BUTTON_DPAD_LEFT:handled=_key(KEY_LEFT,false)
				JOY_BUTTON_DPAD_RIGHT:handled=_key(KEY_RIGHT,false)
				JOY_BUTTON_DPAD_UP:handled=_key(KEY_UP,false)
				JOY_BUTTON_DPAD_DOWN:handled=_key(KEY_DOWN,false)
	if handled:get_viewport().set_input_as_handled()


func _key(k:int,shift:bool) -> bool:
	if _screen.large:
		if k in [KEY_ESCAPE,GameState.map_code("Q"),KEY_E]:_screen.collapse()
		elif k==KEY_SPACE:_screen.pause_play()
		elif k==KEY_M:_screen.mute()
		else:return false
		return true
	if k in [KEY_ESCAPE,KEY_E,GameState.map_code("Q")]:close()
	elif k>=KEY_1 and k<KEY_1+_order.size():_select_tab(_order[k-KEY_1])
	elif k==KEY_TAB:_select_tab(_order[posmod(_order.find(current_tab)+(-1 if shift else 1),_order.size())])
	elif current_tab=="disease":return _review.browse(k)
	elif k==KEY_I:_list(not _listed)
	elif k in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN]:
		_walk({KEY_LEFT:Vector2.LEFT,KEY_RIGHT:Vector2.RIGHT,KEY_UP:Vector2.UP,KEY_DOWN:Vector2.DOWN}[k])
	elif k in [KEY_ENTER,KEY_KP_ENTER]:
		if shift==engine.state.owned_upgrades.has(selected_node_id):_change()
	elif k in [KEY_PAGEUP,KEY_PAGEDOWN]:_card.page(1 if k==KEY_PAGEDOWN else -1)
	elif k==KEY_SPACE:_screen.expand()
	else:return false
	return true

