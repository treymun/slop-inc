class_name OptionsModal
extends Control

## Shared by the listening room and a paused campaign. All pages are
## generated from the same field list, including search and changed values.
signal closed
const P:=preload("res://src/ui/Print.gd")
const Book:=preload("res://src/ui/Preferences.gd")
const Line:=preload("res://src/ui/SettingLine.gd")
const Meter:=preload("res://src/ui/SettingsMeter.gd")
const Decision:=preload("res://src/ui/SettingDecision.gd")
const Store:=preload("res://src/ui/PreferenceStore.gd")
var _active_tab:="display"
var _tab_btns:={}
var _fields:Array
var _rows:=[]
var _changes:=false
var _memory:=Store.new()
var _focus:WeakRef
var _tight:bool
var _built:=false
var _rebuilding:=false
var _ask:Decision
var _switching:=""
var _pending:={}
var _binding:={}
var _saving:Timer
var _win:PanelContainer
var _scroll:ScrollContainer
var _body_box:VBoxContainer
var _meter:Meter
var _search:LineEdit
var _saved_lbl:Label
var _changed:Button
var _undo:Button
var _btn_reset_page:Button
var _btn_reset_all:Button
var _done:Button
var _head:Label


func _ready() -> void:
	add_to_group("kb_nav_root")
	add_to_group("user_preferences")
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_STOP
	theme=ThemeFactory.get_theme()
	resized.connect(_fit)
	_saving=Timer.new()
	_saving.one_shot=true
	_saving.wait_time=.37
	_saving.timeout.connect(_flush)
	add_child(_saving)
	hide()


func open(initial_tab:="display") -> void:
	if is_visible_in_tree():return
	var last:=get_viewport().gui_get_focus_owner()
	_focus=weakref(last) if last else null
	if last:last.release_focus()
	_fields=Book.rows()
	_active_tab=initial_tab if Book.TABS.has(initial_tab) else "display"
	_changes=false
	_memory.undo.clear()
	_switching=""
	_pending={}
	_build()
	show()
	_fit()
	_tab_btns[_active_tab].grab_focus()
	ThemeFactory.pop_in(_win,.154)
	AudioManager.play_sfx("ui_open")


func close() -> void:
	if not visible:return
	if _ask.visible:
		_ask._answer(false)
		return
	if not _flush().ok:
		_switching="unsaved"
		_ask.ask("Settings were not saved","The changes still work for this session. "+GameState.profile_error,"Close anyway","Stay")
		return
	_dismiss()


func _dismiss() -> void:
	_saving.stop()
	hide()
	AudioManager.play_sfx("ui_close")
	var previous:Control=_focus.get_ref() as Control if _focus else null
	if previous and previous.is_visible_in_tree() and previous.focus_mode!=FOCUS_NONE:
		previous.grab_focus()
	_focus=null
	closed.emit()


func prepare_exit() -> Dictionary:
	if _built and _ask.visible:_ask._answer(false)
	return _flush()


func _small() -> bool:
	return size.x<1382. or size.y<797.


func _fit() -> void:
	if not _built or not visible:return
	var inset:=Vector2(34.,28.) if _small() else Vector2(94.,76.)
	_win.size=(size-inset).max(Vector2(640.,420.)).min(Vector2(1410,881)).floor()
	_win.position=((size-_win.size)*.5).round()
	_meter.queue_redraw()
	if _small()!=_tight and not _ask.visible and not _rebuilding:
		_rebuilding=true
		_reflow.call_deferred()


func _reflow() -> void:
	_rebuilding=false
	if not visible or not is_inside_tree() or _ask.visible:return
	var v:=_scroll.scroll_vertical
	var previous:=_search.text
	var typing:=_search.has_focus()
	var info:=_saved_lbl.text
	_build(previous)
	_fit()
	_saved_lbl.text=info
	_position.call_deferred(v)
	if typing:
		_search.grab_focus()
		_search.caret_column=_search.text.length()


func _build(term:="") -> void:
	_built=false
	for child in get_children():
		if child==_saving:continue
		remove_child(child)
		child.queue_free()
	_tab_btns.clear()
	_tight=_small()
	var dim:=ColorRect.new()
	dim.color=Color(.01,.014,.018,.83)
	add_child(dim)
	dim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_win=P.panel(self,P.color("ground"))
	var border:=P.style(P.color("ground"),0,0,P.color("line"),1)
	border.shadow_color=Color(0.,0.,0.,.47)
	border.shadow_size=28
	_win.add_theme_stylebox_override("panel",border)
	var col:=P.col(_win,0,true)
	P.rule(col,P.color("key"),3)
	var row:=P.row(P.margin(col,22,10 if _tight else 17),13)
	var word:=P.text(row,"Options","title",28 if _tight else 36,P.color("type"))
	word.custom_minimum_size.x=195 if _tight else 229
	_head=P.text(row,"","strong",18 if _tight else 21,P.color("soft"))
	_head.clip_text=true
	_head.size_flags_horizontal=SIZE_EXPAND_FILL
	_changed=P.button(row,"Changed only",_filter_changes,"quiet","",15)
	_changed.tooltip_text="Review non-default settings across all pages"
	_search=LineEdit.new()
	_search.accessibility_name="Search settings and shortcuts"
	_search.custom_minimum_size=Vector2(301 if _tight else 384,41)
	_search.placeholder_text="Search all settings    Ctrl + F"
	_search.clear_button_enabled=true
	_search.max_length=80
	_search.text=term
	_search.add_theme_font_override("font",P.font("body"))
	_search.add_theme_font_size_override("font_size",16)
	_search.add_theme_color_override("font_color",P.color("type"))
	_search.add_theme_color_override("font_placeholder_color",P.color("muted"))
	_search.add_theme_stylebox_override("normal",P.style(P.color("stock"),12,6,P.color("line"),1))
	_search.add_theme_stylebox_override("focus",P.style(Color.TRANSPARENT,12,6,P.color("soft"),1))
	_search.text_changed.connect(func(_v):_rebuild_body())
	_search.text_submitted.connect(_first_result)
	row.add_child(_search)
	P.rule(col,P.color("line"))
	var desk:=P.row(col,0,true)
	desk.size_flags_vertical=SIZE_EXPAND_FILL
	var rail:=P.panel(desk,P.color("stock"),12 if _tight else 18,15 if _tight else 23)
	rail.custom_minimum_size.x=221 if _tight else 267
	var items:=P.col(rail,4,true)
	for id in Book.TABS:
		var button:=P.button(items,Book.TABS[id],_select_tab.bind(id),"link","",17 if _tight else 19)
		button.alignment=HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size.y=43 if _tight else 53
		_tab_btns[id]=button
	_meter=Meter.new()
	_meter.size_flags_vertical=SIZE_EXPAND_FILL
	items.add_child(_meter)
	P.rule(desk,P.color("line"),1,true)
	_scroll=ScrollContainer.new()
	_scroll.follow_focus=true
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_horizontal=SIZE_EXPAND_FILL
	desk.add_child(_scroll)
	var pad:=P.margin(_scroll,17 if _tight else 26,6,14 if _tight else 23,19)
	pad.size_flags_horizontal=SIZE_EXPAND_FILL
	_body_box=P.col(pad,0,true)
	P.rule(col,P.color("line"))
	var bottom:=P.row(P.margin(col,19,11 if _tight else 17),9)
	_btn_reset_page=P.button(bottom,"Reset page",_press_reset.bind("page"))
	_btn_reset_all=P.button(bottom,"Reset all",_press_reset.bind("all"))
	_undo=P.button(bottom,"Undo",_undo_change)
	_undo.tooltip_text="Undo the last change    Ctrl + Z"
	_saved_lbl=P.text(bottom,"","body",15,P.color("soft"),"",true)
	_saved_lbl.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_saved_lbl.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_saved_lbl.max_lines_visible=2
	P.gap(bottom,6)
	_done=P.button(bottom,"Done    Esc",close,"main","",17 if _tight else 18)
	_done.custom_minimum_size=Vector2(151 if _tight else 184,43 if _tight else 49)
	_ask=Decision.new()
	add_child(_ask)
	_ask.answered.connect(_answer)
	_ask.offered.connect(_letter)
	_built=true
	_rebuild_body()



func _select_tab(id:String) -> void:
	_active_tab=id
	_changes=false
	_search.text=""
	_rebuild_body()
	_tab_btns[id].grab_focus()
	AudioManager.play_sfx("ui_click")


func _filter_changes() -> void:
	_changes=not _changes
	_rebuild_body()


func _first_result(_text:String) -> void:
	_search.release_focus()
	for entry in _rows:
		if entry.first and entry.first.focus_mode!=FOCUS_NONE and Book.enabled(entry.item):
			entry.first.grab_focus()
			return


func _position(offset:int) -> void:
	if is_instance_valid(_scroll):_scroll.scroll_vertical=offset


func _rebuild_body(keep_scroll:=false) -> void:
	var top:=_scroll.scroll_vertical if keep_scroll else 0
	P.clear(_body_box)
	_rows.clear()
	var query:=_search.text.strip_edges()
	var global:=_changes or query!=""
	for key in _tab_btns:
		P.action(_tab_btns[key],"chosen" if not global and key==_active_tab else "link","",17 if _tight else 19)
	_meter.show_page(_active_tab)
	P.action(_changed,"chosen" if _changes else "quiet")
	_btn_reset_page.disabled=global
	_btn_reset_page.tooltip_text="Choose one page to reset" if global else "Restore the defaults on this page"
	var section:=""
	var group:=""
	for row in _fields:
		if not global and row.tab!=_active_tab:continue
		if row.kind=="section":
			section=row.title
			continue
		if _changes and not Book.changed(row):continue
		if not Book.matches(row,query,section):continue
		var wanted:=str(Book.TABS[row.tab]) if global else section
		if wanted!=group and wanted!="":
			group=wanted
			_group(group)
		var line:=Line.new()
		_body_box.add_child(line)
		line.install(row,_tight)
		line.restore.connect(_one_default)
		line.picked.connect(_pick_choice)
		line.listen.connect(_capture)
		line.dragged.connect(_drag)
		_rows.append(line)
		P.rule(_body_box,Color(P.color("line"),.55))
	_head.text=Book.TABS[_active_tab]
	if global:
		_head.text=("%d settings changed"%_rows.size() if _changes else "%d results"%_rows.size())
		if _rows.size()==1:_head.text="1 change" if _changes else "1 result"
	if _rows.is_empty():
		P.gap(_body_box,52)
		var none:=("All values are at their defaults." if _changes and query.is_empty() else "No matching settings or shortcuts.")
		P.text(_body_box,none,"head",24,P.color("type"),"",true)
		P.gap(_body_box,14)
		var clear:=P.button(_body_box,"Show "+str(Book.TABS[_active_tab]).to_lower(),_select_tab.bind(_active_tab))
		clear.size_flags_horizontal=SIZE_SHRINK_BEGIN
	_undo.disabled=_memory.undo.is_empty()
	_position.call_deferred(top)


func _group(title:String) -> void:
	var rail:=P.row(P.margin(_body_box,11,9 if _tight else 14,7,5),12)
	P.text(rail,title.to_upper(),"label",13 if _tight else 14,P.color("soft"))
	var stripe:=P.rule(rail,P.color("line"))
	stripe.size_flags_vertical=SIZE_SHRINK_CENTER
	stripe.size_flags_horizontal=SIZE_EXPAND_FILL


func _capture(row:Dictionary) -> void:
	_binding=row
	_switching="bind"
	_ask.ask(row.title,"Press a letter to replace "+GameState.map_key(row.letter)+". WASD, E, I and M are reserved.","")
	_ask.note("Waiting for a key")


func _letter(letter:String) -> void:
	var proposal:=GameState.MapKeys.propose(GameState.settings,_binding.letter,letter)
	if proposal.is_empty():
		_ask.note("That key is reserved. Choose another letter.")
		return
	_switching="swap"
	_pending={"map_keys":proposal.keys}
	if proposal.exchange==null:
		_ask._answer(true)
	else:
		var other:String=GameState.MapKeys.NAMES[proposal.exchange]
		var prior:=GameState.map_key(_binding.letter)
		_ask.ask("Exchange shortcuts?","%s   %s   →   %s\n%s   %s   →   %s"%[_binding.title,prior,letter,other,letter,prior],"Exchange")


func _one_default(row:Dictionary) -> void:
	if row.kind=="key":
		_binding=row
		var proposal:=GameState.MapKeys.propose(GameState.settings,row.letter,row.letter)
		if proposal.exchange!=null:
			_letter(row.letter)
			return
		_offer({"map_keys":proposal.keys})
	else:_offer(_memory.reset([row]))


func _pick_choice(row:Dictionary,value:Variant) -> void:
	if not Book.enabled(row):return
	if row.kind=="action":
		AudioManager.play_sfx("evolve_purchase")
		return
	_offer(_memory.patch(row,value))


func _drag(done:bool) -> void:
	if not done:_saving.stop()
	_memory.drag(done)
	if done:_after()


func _press_reset(mode:String) -> void:
	var all:=mode=="all"
	if not all and (_changes or not _search.text.strip_edges().is_empty()):return
	var data:=_fields if all else _fields.filter(func(item):return item.tab==_active_tab)
	_pending=_memory.reset(data)
	if _memory.previous(_pending).is_empty():
		_status("Already at defaults")
		return
	_switching="reset"
	var target:String="all settings and map keys" if all else str(Book.TABS[_active_tab]).to_lower()+" settings"
	_ask.ask("Restore "+target+"?","Your campaigns, recordings and career will stay in place.","Reset")


func _undo_change() -> void:
	if _memory.undo.is_empty():return
	_offer(_memory.undo.back().duplicate(true),true)


func _offer(values:Dictionary,undo:=false) -> void:
	if _memory.previous(values).is_empty():return
	if _memory.trial(values):
		_switching="revert_display" if undo else "display"
		var pending:=GameState.settings.duplicate()
		pending.merge(values,true)
		var detail:=str(pending.display_mode).capitalize()
		if pending.display_mode=="windowed":detail+="    /    "+str(pending.resolution).replace("x"," × ")
		_ask.ask("Keep these display settings?",detail,"Keep","Revert",15.)
		return
	_memory.apply(values,not undo)
	if undo:_memory.undo.pop_back()
	_after(values)


func _answer(yes:bool) -> void:
	var mode:=_switching
	_switching=""
	match mode:
		"display","revert_display":
			var changes:=_memory.pending.duplicate()
			_memory.resolve(yes,mode=="display")
			if yes and mode=="revert_display":_memory.undo.pop_back()
			if yes:_after(changes)
			else:_status("Previous display restored")
			_fit.call_deferred()
		"reset","swap":
			if yes:_offer(_pending)
		"unsaved":
			if yes:_dismiss()
	_pending={}
	_binding={}


func _after(values:Dictionary={}) -> void:
	for line in _rows:line.refresh()
	_meter.queue_redraw()
	_undo.disabled=_memory.undo.is_empty()
	if _memory.dragging:return
	if values.has("contrast_text") or values.has("cb_mode"):
		_reflow.call_deferred()
	elif _changes or (not _search.text.is_empty() and values.has("map_keys")):
		_rebuild_body.call_deferred(true)
	if _memory.dirty:
		_status("Saving changes…")
		_saving.start()


func _status(copy:String,error:=false) -> void:
	if not _built:return
	_saved_lbl.text=copy
	_saved_lbl.tooltip_text=copy
	_saved_lbl.add_theme_color_override("font_color",P.CALLOUT if error else P.color("soft"))


func _flush() -> Dictionary:
	_saving.stop()
	var result:=_memory.flush()
	if result.ok:_status("Saved")
	else:_status("Save failed    /    "+str(result.get("error","Check available space.")),true)
	return result


func _input(event:InputEvent) -> void:
	if not is_visible_in_tree() or not _built or _ask.visible:return
	if event.is_action_pressed("ui_cancel"):
		if _search.text!="":
			_search.text=""
			_rebuild_body()
		elif _search.has_focus():_search.release_focus()
		elif _changes:_filter_changes()
		else:close()
	elif event is InputEventJoypadButton and event.pressed and event.button_index in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:
		_cycle(-1 if event.button_index==JOY_BUTTON_LEFT_SHOULDER else 1)
	elif event is InputEventKey and event.pressed and not event.alt_pressed:
		var k:int=event.keycode
		var modified:bool=event.is_command_or_control_pressed()
		if k==KEY_TAB and modified:_cycle(-1 if event.shift_pressed else 1)
		elif k==KEY_F and modified:
			_search.grab_focus()
			_search.select_all()
		elif k==KEY_Z and modified and not _search.has_focus():_undo_change()
		elif k in [KEY_PAGEDOWN,KEY_PAGEUP] and not _search.has_focus():
			_scroll.scroll_vertical+=int(_scroll.size.y*.9)*(1 if k==KEY_PAGEDOWN else -1)
		else:return
	else:return
	get_viewport().set_input_as_handled()


func _cycle(step:int) -> void:
	var tabs:=Book.TABS.keys()
	_select_tab(tabs[posmod(tabs.find(_active_tab)+step,tabs.size())])

