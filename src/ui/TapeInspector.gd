extends Control
## Modal inspection table for the archive and case scenes. The host supplies
## the recordings and the clues that may be divulged on this visit. Only an
## explicit Mark action emits a finding. Reviewing the log never awards one.
signal marked(case_id: String, recording_id: String, mark_id: String, at: float)
signal replayed(case_id: String, mark_id: String, at: float)
signal closed
signal source_selected(recording_id: String)
signal unavailable(recording_id: String)

const UI := preload("res://src/ui/TapeUI.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
const Controls := preload("res://src/ui/TapeControls.gd")
const Notes := preload("res://src/ui/TapeNotes.gd")

var bench := Bench.new()
var controls := Controls.new()
var case_id := ""
var last_state := {}
var _prior: Control
var _heading: Label
var _owner: Label
var _status: Label
var _subtitle: Label
var _shortcuts: Label
var _sources: Array[Button] = []
var _captions: Button
var _log: Button
var _full: Button
var _close: Button
var _exit_large: Button
var _drawer: PanelContainer
var _scroll: ScrollContainer
var _items: VBoxContainer
var _list_close: Button
var _sheet_focus: Control
var _marks: Array = []
var _authored := []
var _captions_on := true
var _has_captions := false
var _log_was_playing := false
var _selected := {}
var _options := {}
var _dismissed := false
var _failure := false
var _holder: Control
var _subtitle_end := -1.0
var _message_until := 0


func _ready() -> void:
	_prior = get_viewport().gui_get_focus_owner()
	add_to_group("kb_nav_root")
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	UI.backdrop(self, Color("090d11"))
	_holder = Control.new()
	_holder.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_holder)
	_holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_heading = UI.label(_holder, "Inspection table", 22, UI.HEAD)
	_owner = UI.label(_holder, "", 13, UI.NUMBER, UI.SUB)
	_close = UI.button(_holder, "Close", dismiss, "Return    Esc")
	_full = UI.button(_holder, "Enlarge", _enlarge, "View the whole picture    F")
	_log = UI.button(_holder, "Notes", _show_sheet, "Frame marks and text transcript    N")
	_captions = UI.button(_holder, "CC", _toggle_cc, "Toggle captions    C")
	for i in 3:
		var text := ["A", "B", "Both"][i] as String
		var b := UI.button(_holder, text, _source.bind(i), ["Show source A    1", "Show source B    2", "Compare in sync    3"][i])
		_sources.append(b)
	add_child(bench)
	add_child(controls)
	controls.bind(bench)
	controls.mark_requested.connect(mark_frame)
	controls.replay_requested.connect(replay)
	controls.source_requested.connect(swap_source)
	bench.source_changed.connect(_source_changed)
	bench.ticked.connect(_update_caption)
	bench.muted_changed.connect(_remember_mute)
	bench.loop_changed.connect(_remember_loop)
	_subtitle = UI.label(self, "", 17, UI.BODY)
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_subtitle.max_lines_visible = 2
	_status = UI.label(_holder, "", 15, UI.BODY, UI.GOLD)
	_shortcuts = UI.label(_holder, "", 13, UI.NUMBER, UI.FOOT)
	_shortcuts.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_exit_large = UI.button(self, "Restore controls", _enlarge, "Return to controls    F")
	_exit_large.hide()
	_build_sheet()
	resized.connect(_fit)
	set_process(false)
	hide()


func open_recording(primary: Dictionary, secondary: Dictionary = {}, options: Dictionary = {}) -> bool:
	if not is_node_ready():
		open_recording.call_deferred(primary,secondary,options)
		return true
	_options = options.duplicate(true)
	_dismissed = false
	_failure = false
	_drawer.hide()
	case_id = str(options.get("case_id",""))
	_authored = options.get("marks",[]).duplicate(true)
	_selected = {}
	_captions_on = bool(options.get("cc",Notes.get_pref("cc",true)))
	var settings := options.duplicate()
	settings.merge({"muted":Notes.get_pref("muted",false),"loop":Notes.get_pref("loop",false)})
	show()
	if not bench.load_sources(primary,secondary,settings):
		_failure = true
		var missing := primary if not Bench.valid(primary) else secondary
		_heading.text = "Recording unavailable"
		_owner.text = "Return to the case to read the written account."
		_close.grab_focus()
		_fit()
		unavailable.emit(str(missing.get("id","")))
		return false
	_has_captions = false
	for row in bench.sources:
		if row.get("captions") is Array and not row.captions.is_empty():
			_has_captions = true
	_select_context()
	_refresh_marks()
	_update_caption(bench.at)
	_fit()
	controls.keys.play.grab_focus()
	return true


func _source(i: int) -> void:
	if bench.sources.size() == 2:
		bench.choose(bench.active if i == 2 else i, i == 2)


func _source_changed(_slot: int) -> void:
	_select_context()
	_refresh_marks()
	_update_caption(bench.at)
	source_selected.emit(bench.sources[bench.active].id)


func swap_source() -> void:
	if bench.sources.size() == 2:
		_source(1-bench.active)
	else:
		_enlarge()


func _select_context() -> void:
	var row := bench.sources[bench.active]
	var tint := UI.accent(row.medium)
	var paired := bench.sources.size() == 2
	_heading.text = str(_options.get("title",row.title)) if not paired else str(_options.get("title","Compare recordings"))
	_heading.add_theme_font_override("font",UI.STOCK if row.film else UI.HEAD)
	var detail := str(row.source)
	if detail.is_empty():
		detail = str(row.stamp if row.stamp else row.date)
	_owner.text = "%s%s%s" % [("A    " if bench.active==0 else "B    ") if paired else "",UI.stock(row.medium),"    /    "+detail if not detail.is_empty() else ""]
	for i in 3:
		var b := _sources[i]
		b.visible = paired
		if not paired: continue
		var selected := (i==2) if bench.split else (bench.active==i)
		if i<2:
			var label := str(bench.sources[i].title)
			b.text = ("A    " if i==0 else "B    ") + label
			b.tooltip_text = label + ("    /    Audio selected" if bench.active==i else "    /    Switch audio and view")
		else:
			b.text = "Both"
		UI.style(b, selected, tint)
	UI.style(_captions,_captions_on,tint)
	_status.add_theme_color_override("font_color",tint)
	_shortcuts.text = "Space  Play    , .  Frame    X  A/B    B  Mark" if paired else "Space  Play    , .  Frame    J L  Jump    B  Mark"
	_refresh_status()


func _refresh_status() -> void:
	if bench.sources.is_empty(): return
	if not _selected.is_empty():
		_status.text = "Replay    %s    %s" % [UI.stamp(float(_selected.at),bench.rate),str(_selected.get("title","Marked frame"))]
	elif bench.sources.size()==2:
		_status.text = "Synchronized    /    Listening to %s" % ("A" if bench.active==0 else "B")
	else:
		_status.text = "Drag the ruler to hold a frame."


func _announce(text: String) -> void:
	_status.text = text
	_message_until = Time.get_ticks_msec()+3400
	set_process(true)


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() >= _message_until:
		_refresh_status()
		set_process(false)


func _remember_mute(on: bool) -> void:
	Notes.set_pref("muted",on)
	_announce("Sound off" if on else "Sound on")


func _remember_loop(on: bool) -> void:
	Notes.set_pref("loop",on)
	_announce("Loop on" if on else "Stop on the last frame")


func _toggle_cc() -> void:
	_captions_on = not _captions_on
	Notes.set_pref("cc",_captions_on)
	_select_context()
	_fit()
	_update_caption(bench.at)


func _lines(row: Dictionary) -> Array:
	var lines = row.get("captions",[])
	return lines if lines is Array else []


func _update_caption(at: float) -> void:
	if bench.sources.is_empty() or not _captions_on:
		_subtitle.text = ""
		return
	var row := bench.sources[bench.active]
	var lines := _lines(row)
	var time := at+float(row.offset)
	for n in lines.size():
		var entry: Dictionary = lines[n]
		var next := float(lines[n+1].at) if n+1<lines.size() else float(row.seconds)
		if time+.0001 >= float(entry.at) and time < float(entry.get("until",next))-.0001:
			_subtitle.text = str(entry.get("text",""))
			return
	_subtitle.text = ""


func _refresh_marks() -> void:
	_marks.clear()
	var row := bench.sources[bench.active]
	for authored in _authored:
		var slot := str(authored.get("source",""))
		if not slot.is_empty() and slot != str(row.id):
			continue
		var point: Dictionary = authored.duplicate(true)
		point.at = clampf(float(point.get("at",0.)),bench.start,bench.last())
		point["authored"] = true
		_marks.append(point)
	for stamp in Notes.marks(row):
		var at := float(stamp)-float(row.offset)
		if at < bench.start or at > bench.length or not _near(at,.01).is_empty():
			continue
		_marks.append({"title":"Saved frame","at":at,"source":row.id,"saved":true})
	_marks.sort_custom(func(a,b): return float(a.at)<float(b.at))
	controls.set_marks(_marks)
	_log.text = "Notes %d" % _marks.size() if _marks.size()>0 else "Notes"


func _near(at: float, tolerance: float) -> Dictionary:
	var best := {}
	var distance := INF
	for point in _marks:
		var delta := absf(at-float(point.at))
		if delta < distance and delta <= float(point.get("window",tolerance)):
			best = point
			distance = delta
	return best


func mark_frame() -> void:
	if bench.sources.is_empty(): return
	bench.pause()
	var row := bench.sources[bench.active]
	var slot := _near(bench.at,.50)
	var id := str(slot.get("id",""))
	_selected = slot.duplicate()
	_selected["at"] = bench.at
	_selected["source"] = row.id
	if _selected.get("title","") == "":
		_selected.title = "Marked frame"
	Notes.set_mark(row,bench.at+float(row.offset),true)
	_refresh_marks()
	_announce("Marked    %s    %s" % [UI.stamp(bench.at,bench.rate),str(_selected.title)])
	marked.emit(case_id,str(row.id),id,bench.at)


func replay() -> void:
	if bench.sources.is_empty(): return
	var target := _selected.duplicate()
	if target.is_empty():
		if not _marks.is_empty():
			target = _marks.front()
		else:
			target = {"id":"","at":float(_options.get("at",bench.start))}
	var seconds := float(target.get("at",bench.start))
	bench.seek(seconds,false)
	_announce("Replay    "+UI.stamp(bench.at,bench.rate))
	replayed.emit(case_id,str(target.get("id","")),seconds)


func jump_to(seconds: float, hold := true) -> void:
	bench.seek(seconds,hold)


func _enlarge() -> void:
	if _failure: return
	var large := not bench.enlarged
	bench.enlarge(large)
	_holder.visible = not large
	controls.visible = not large
	_exit_large.visible = large
	_fit()
	if large: _exit_large.grab_focus()
	else: _full.grab_focus()


func _fit() -> void:
	if not is_node_ready() or size.x<=0: return
	var w := size.x
	var h := size.y
	var paired := bench.sources.size()==2
	var inset := clampf(roundf(.027*w),15.,60.)
	var top := 59.0
	var caption_h := 46.0 if _has_captions and _captions_on and not _failure else 0.0
	var cw := minf(w-inset*2.,1260.0)
	var left := (w-cw)*.5
	_captions.visible = _has_captions and not _failure
	_full.visible = not _failure
	_log.visible = not _failure
	controls.visible = not _failure and not bench.enlarged
	var right := w-inset
	for b in [_close,_full,_log,_captions]:
		if not b.visible: continue
		var bw := 48 if b==_captions else 89
		right-=bw
		UI.position(b,right,14,bw,35)
		right-=6
	UI.position(_heading,inset,5,right-inset-6,30)
	UI.position(_owner,inset,33,right-inset-6,20)
	if paired:
		var pair_w := (cw-105.)/2.
		for i in 2:
			UI.position(_sources[i],left+float(i)*(pair_w+5.),top,pair_w,32.)
		UI.position(_sources[2],left+cw-95.,top,95.,32.)
		top+=37.
	var row_h := 105.
	var bottom := h-37.-row_h
	UI.position(controls,left,bottom,cw,row_h)
	UI.position(_status,left,h-35.,cw*.52,29.)
	UI.position(_shortcuts,left+cw*.52,h-35.,cw*.48,29.)
	if bench.enlarged:
		top=0.
		bottom=h
		UI.position(_exit_large,w-155.,6.,148.,32.)
		UI.tab_cycle([_exit_large])
	else:
		UI.tab_cycle(controls.focus_list()+[_full,_log,_captions]+_sources+[_close])
	UI.position(bench,0,top,w,bottom-top-caption_h)
	UI.position(_subtitle,left,bottom-caption_h,cw,caption_h)
	_subtitle.visible = caption_h>0.
	if _drawer:
		var sw := minf(740.,w-28.)
		UI.position(_drawer,(w-sw)*.5,18.,sw,h-36.)


func _build_sheet() -> void:
	_drawer = PanelContainer.new()
	_drawer.add_theme_stylebox_override("panel",UI.plate(UI.PANEL,UI.LINE,5,18))
	add_child(_drawer)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation",10)
	_drawer.add_child(v)
	var bar := HBoxContainer.new()
	v.add_child(bar)
	var title := UI.label(bar,"Marks and transcript",23,UI.HEAD)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	_list_close = UI.button(bar,"Back",_close_sheet,"Return to the viewing table    Esc")
	_list_close.custom_minimum_size = Vector2(82,32)
	_scroll = ScrollContainer.new()
	_scroll.follow_focus = true
	_scroll.size_flags_vertical = SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(_scroll)
	_items = VBoxContainer.new()
	_items.size_flags_horizontal = SIZE_EXPAND_FILL
	_items.add_theme_constant_override("separation",7)
	_scroll.add_child(_items)
	_drawer.hide()


func _show_sheet() -> void:
	if _drawer.visible: return
	if bench.enlarged: _enlarge()
	_sheet_focus = get_viewport().gui_get_focus_owner()
	_log_was_playing = not bench.paused
	bench.pause()
	_drawer.show()
	_holder.hide()
	bench.hide()
	_subtitle.hide()
	controls.hide()
	_fill_sheet()
	_list_close.grab_focus()


func _fill_sheet() -> void:
	for child in _items.get_children():
		_items.remove_child(child)
		child.queue_free()
	var buttons := [_list_close]
	for point in _marks:
		_sheet_item(point,buttons)
	var rows := _lines(bench.sources[bench.active])
	if not rows.is_empty():
		var txt := "Transcript    /    " + str(bench.sources[bench.active].title)
		UI.label(_items,txt,17,UI.BODY,UI.GOLD)
		for line in rows:
			_sheet_item({"at":float(line.at)-float(bench.sources[bench.active].offset),"text":str(line.get("text",""))},buttons)
	if _items.get_child_count()==0:
		_sheet_item({"at":bench.at,"text":"Use Mark to save a frame. Choose its time here to return to it."},buttons)
	_scroll.scroll_vertical = 0
	UI.tab_cycle(buttons)


func _sheet_item(point: Dictionary, buttons: Array) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",10)
	_items.add_child(row)
	var jump := UI.button(row,UI.stamp(float(point.at),bench.rate),_inspect_point.bind(point),"Hold this moment")
	jump.custom_minimum_size = Vector2(103.,35.)
	jump.size_flags_vertical = SIZE_SHRINK_CENTER
	buttons.append(jump)
	var text := str(point.get("title",""))
	var note := str(point.get("text",""))
	if not note.is_empty():
		text += ("\n" if not text.is_empty() else "")+note
	var l := UI.label(row,text,16)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.clip_text = false
	l.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	l.size_flags_horizontal=SIZE_EXPAND_FILL
	if point.get("saved",false):
		var remove := UI.button(row,"Remove",_remove.bind(point),"Remove this saved frame")
		remove.custom_minimum_size = Vector2(78,34)
		remove.size_flags_vertical = SIZE_SHRINK_CENTER
		buttons.append(remove)


func _inspect_point(point: Dictionary) -> void:
	_selected = point.duplicate()
	_log_was_playing = false
	_close_sheet()
	bench.seek(float(point.at),true)
	_refresh_status()


func _remove(point: Dictionary) -> void:
	var row := bench.sources[bench.active]
	Notes.set_mark(row,float(point.at)+float(row.offset),false)
	_selected = {}
	_refresh_marks()
	_fill_sheet()
	_list_close.grab_focus()


func _close_sheet() -> void:
	_drawer.hide()
	_holder.show()
	bench.show()
	controls.show()
	_fit()
	if _log_was_playing: bench.toggle_play()
	if is_instance_valid(_sheet_focus) and _sheet_focus.is_visible_in_tree():
		_sheet_focus.grab_focus()
	else: _log.grab_focus()


func _input(e: InputEvent) -> void:
	if _dismissed or not UI.topmost(self): return
	var handled := true
	if e.is_action_pressed("ui_cancel"):
		if _drawer.visible: _close_sheet()
		elif bench.enlarged: _enlarge()
		else: dismiss()
	elif _failure or _drawer.visible:
		return
	elif e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and not e.alt_pressed and e.keycode in [KEY_1,KEY_2,KEY_3,KEY_F,KEY_N,KEY_C]:
		match e.keycode:
			KEY_1: _source(0)
			KEY_2: _source(1)
			KEY_3: _source(2)
			KEY_F: _enlarge()
			KEY_N: _show_sheet()
			KEY_C: _toggle_cc()
	else:
		handled = controls.shortcut(e)
	if handled: get_viewport().set_input_as_handled()


func dismiss() -> void:
	if _dismissed: return
	_dismissed = true
	last_state = {"at":bench.at,"paused":bench.paused,"muted":bench.muted,"loop":bench.looped,"active":bench.active}
	bench.clear()
	hide()
	if is_instance_valid(_prior) and _prior.is_visible_in_tree():
		_prior.grab_focus()
	closed.emit()
	queue_free()

