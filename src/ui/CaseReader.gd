extends Control

## The case reader holds the game clock through its parent StoryDirector.
## Intake, investigation and private mail are separate reading surfaces.
signal changed
signal closed
signal located(region_id: String)

const P := preload("res://src/ui/Print.gd")
const Story := preload("res://src/sim/StoryCampaign.gd")
const Cases := preload("res://src/sim/CaseArc.gd")
const File := preload("res://src/sim/CaseFile.gd")
const Routes := preload("res://src/sim/CaseRoutes.gd")
const Desk := preload("res://src/sim/CaseDesk.gd")
const Inquiry := preload("res://src/sim/CaseInquiry.gd")
const Post := preload("res://src/sim/PrivatePost.gd")
const Diagram := preload("res://src/ui/CaseDiagram.gd")
const Inspector := preload("res://src/ui/TapeInspector.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
const TESTIMONY := "res://assets/audio/testimony/%s.ogg"
const POST_KINDS := ["letter", "outgoing", "absence"]
const SHEETS := ["Assignment", "File", "Post", "Places", "Compare"]

var _engine: SimEngine
var _st: SimState
var _s: Dictionary
var _era := ""
var _tab := 0
var _check_id := ""
var _sheet: Dictionary
var _list_kind := 0
var _turn := 0
var _checkpoint := true
var _dirty := false
var _working := false
var _notice := ""
var _pending: Dictionary
var _frame: MarginContainer
var _columns: Array[ScrollContainer] = []
var _buttons: Dictionary = {}
var _first := ""
var _focus_key := ""
var _hearing: AudioStreamPlayer
var _listening := ""
var _viewer: Control
var _layout_queued := false
var _compact := false
var _slim := false
var _drawn := false
var _paint_index := 0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	_hearing = AudioStreamPlayer.new()
	add_child(_hearing)
	_hearing.finished.connect(_stop_voice)
	set_process(false)
	resized.connect(_resize)


func start(engine: SimEngine, ok: bool = true) -> void:
	_engine = engine
	_st = engine.state
	_s = _st.flavor.story
	_pending = _s.pending
	_era = _st.era_id
	_checkpoint = ok
	if _s.observer:
		_tab = 1 if _count_unread(false) or not _count_unread(true) else 2
	elif _pending.is_empty():
		if not _s.post.question.is_empty():
			_tab = 2
		elif not Routes.leads(_st).is_empty():
			_tab = 3
		elif not _s.unread.is_empty():
			_tab = 1 if _count_unread(false) > 0 else 2
	_paint()


func _resize() -> void:
	if not _drawn or _layout_queued or is_instance_valid(_viewer):
		return
	_layout_queued = true
	_reflow.call_deferred()


func _reflow() -> void:
	_layout_queued = false
	if is_inside_tree() and not is_queued_for_deletion() and not is_instance_valid(_viewer):
		_paint(_focus_key, true)


func _color(key: String) -> Color:
	return P.color(key, _era)


func _text(parent: Node, text: String, style := "body", px := 17, color := "type", wrap := true) -> Label:
	var item := P.text(parent, text, style, px, _color(color), _era, wrap)
	item.add_theme_constant_override("line_spacing", 3 if style == "body" else 1)
	return item


func _button(parent: Control, id: String, caption: String, handler: Callable, kind := "quiet", px := 15, expand := false) -> Button:
	var b := P.button(parent, caption, handler, kind, _era, px)
	b.set_meta("case_control", id)
	b.custom_minimum_size.y = 35 if _compact else 39
	_buttons[id] = b
	if expand:
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if _first == "" and not id.begins_with("nav/"):
		_first = id
	b.focus_entered.connect(_retain.bind(id))
	return b


func _retain(id: String) -> void:
	_focus_key = id


func _navigate(section: int, item: Dictionary = {}, request_focus := "") -> void:
	_stop_voice()
	_notice = ""
	_tab = section
	_sheet = item
	if item.is_empty():
		_list_kind = 0
		_turn = 0
	_paint(request_focus)


func _paint(request_focus: String = "", keep_scroll: bool = false) -> void:
	var previous := []
	for sc in _columns:
		previous.append(int(sc.scroll_vertical))
	_columns.clear()
	if is_instance_valid(_frame):
		remove_child(_frame)
		_frame.queue_free()
	_drawn = true
	_compact = size.y < 750 or size.x < 1230
	_slim = size.x < 920
	_first = ""
	_buttons.clear()
	var side := roundi(maxf((size.x - 1560) * .5, 10 if _slim else (22 if _compact else 40)))
	var edge := 12 if _compact else 30
	_frame = P.margin(self, side, edge)
	_frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var page := P.col(_frame, 0, true)
	_header(page)
	var body := P.panel(page, _color("stock"))
	body.size_flags_vertical = SIZE_EXPAND_FILL
	var grid := P.row(body, 0, true)
	var left := _column(grid, .44 if _tab == 0 else .36)
	P.rule(grid, _color("line"), 1, true)
	var right := _column(grid, .56 if _tab == 0 else .64)
	match _tab:
		0: _assignment(left, right)
		1, 2: _files(left, right)
		3: _places(left, right)
		4: _inquiry(left, right)
	_foot(page)
	var ring := []
	for id in _buttons:
		var b: Button = _buttons[id]
		if not b.disabled:
			ring.append(b)
	for i in ring.size():
		var b: Button = ring[i]
		b.focus_previous = b.get_path_to(ring[i-1])
		b.focus_next = b.get_path_to(ring[(i+1)%ring.size()])
	var target: Button = _buttons.get(request_focus, _buttons.get(_first, _buttons["nav/exit"]))
	if target.disabled:
		target = _buttons["nav/exit"]
	_paint_index += 1
	_focus_after_layout(target, _paint_index, previous if keep_scroll else [])


func _focus_after_layout(target: Button, version: int, previous: Array) -> void:
	# Nested scrolls have not yet computed their maximum while painting.
	# Defer the focus jump until the first actual layout. In particular the
	# operator should always see the top of a newly received picture.
	await get_tree().process_frame
	if version != _paint_index or not is_inside_tree() or not is_instance_valid(target) or is_instance_valid(_viewer):
		return
	for i in _columns.size():
		_columns[i].scroll_vertical = previous[i] if i < previous.size() else 0
	target.grab_focus()
	for sc in _columns:
		if sc.is_ancestor_of(target):
			sc.ensure_control_visible(target)


func _column(parent: Control, ratio: float) -> VBoxContainer:
	var sc := ScrollContainer.new()
	sc.size_flags_horizontal = SIZE_EXPAND_FILL
	sc.size_flags_vertical = SIZE_EXPAND_FILL
	sc.size_flags_stretch_ratio = ratio
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	parent.add_child(sc)
	_columns.append(sc)
	var inset := 12 if _compact else 24
	var margin := P.margin(sc, inset, inset)
	margin.size_flags_horizontal = SIZE_EXPAND_FILL
	return P.col(margin, 9 if _compact else 14, true)


func _header(parent: Control) -> void:
	var bar := P.panel(parent, _color("ground"), 16 if _compact else 24, 9 if _compact else 15)
	var row := P.row(bar, 5 if _compact else 9)
	var identity := P.col(row, 1, true)
	var heading := "Case file" if not _s.id.begins_with("hist_") else "Alternate history • Fiction"
	var order: String = {"e1919":"FOLIO", "e2019":"DESK", "modern":"CASE"}[_era]
	if _pending.is_empty():
		order = "Record"
	if not _slim:
		_text(identity, heading.to_upper() + "    /    " + File.stamp(_st), "label", 12, "soft")
	var title := _text(identity, str(_s.title), "title", 24 if _compact else 31, "type", false)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	for i in SHEETS.size():
		var caption := str(SHEETS[i])
		if i == 4:
			if Inquiry.available(_st).is_empty():
				continue
			if not Inquiry.unresolved(_st).is_empty():
				caption += " •"
		if i == 0:
			caption = order if _slim else ("Assignment" if not _pending.is_empty() else "Record")
		if i == 1:
			var total := _count_unread(false)
			if total > 0:
				caption += " · %d" % total
		if i == 2:
			var post := _count_unread(true)
			if not _s.post.question.is_empty() and not _s.observer:
				caption += " •"
			elif post > 0:
				caption += " · %d" % post
		_button(row, "nav/" + str(i), caption, _navigate.bind(i), "chosen" if i == _tab else "quiet", 14).size_flags_vertical = SIZE_SHRINK_CENTER
	_button(row, "nav/exit", "Map  Esc" if _slim else "Return to map    Esc", dismiss, "main", 14).size_flags_vertical = SIZE_SHRINK_CENTER
	P.rule(parent, _color("action" if _era != "modern" else "soft"), 3)


func _foot(parent: Control) -> void:
	P.rule(parent, _color("line"))
	var row := P.row(P.panel(parent, _color("ground"), 16, 8 if _compact else 12), 20)
	if _s.observer:
		_text(row, "OBSERVER    /    Witnesses make all decisions. You can read the file and listen to the recordings.", "strong", 14, "soft")
	elif _notice != "":
		_text(row, _notice, "strong", 15, "soft")
	elif not _checkpoint:
		_text(row, "This checkpoint could not be saved. The decision remains open.", "strong", 15, "key")
	elif not _pending.is_empty() and _pending.kind != "ending":
		var due := File.stamp(_st, _pending.deadline_tick)
		var default_at := clampi(int(_pending.default), 0, _pending.choices.size()-1)
		var option := str(_pending.choices[default_at].label)
		_text(row, "Filed locally on %s if left open    /    %s" % [due, option], "strong", 14, "soft")
	elif not _s.post.question.is_empty():
		_text(row, "A private reply is due by " + File.stamp(_st, _s.post.until) + ".", "strong", 14, "soft")
	else:
		_text(row, GameState.map_hints("Tab to move    /    Enter to select    /    {J} to close"), "strong", 14, "muted")
	_text(row, "PAUSED", "label", 13, "key", false)


func _count_unread(post: bool) -> int:
	var n := 0
	for entry in _s.history:
		if _s.unread.has(entry.event_id) and (entry.kind in POST_KINDS) == post:
			n += 1
	return n


func _read(entry: Dictionary) -> void:
	if not entry.is_empty() and _s.unread.has(entry.event_id):
		_s.unread.erase(entry.event_id)
		_dirty = true
		for idx in [1,2]:
			var b: Button = _buttons.get("nav/" + str(idx))
			if b:
				var n := _count_unread(idx == 2)
				b.text = SHEETS[idx]
				if idx == 2 and not _s.post.question.is_empty() and not _s.observer:
					b.text += " •"
				elif n > 0:
					b.text += " · %d" % n


# A tape name on a decision is a reference, not a second delivery. Only
# receipts in the current save contain the reading strip and original marks.
func _recording(doc: Dictionary) -> Dictionary:
	if doc.get("captions", []).is_empty() or doc.get("tape", "") == "":
		return {}
	if _s.id in ["world","community"] or doc.get("case_id","") != _s.id or int(doc.get("received_tick",0)) > _st.tick:
		return {}
	var id := str(doc.tape)
	# Early Night Shift development saves used the evolution tape's name.
	# The 417 inventory now has its own identity on the evidence shelf.
	if _s.id == "night_shift" and doc.id == "inventory" and id == "ab_risen":
		id = "ns_berlin"
	var film := _era == "e1919"
	var index := TapeMonitor.index_entries(film)
	if index.has(id) and index[id].get("case8","") != _s.id:
		return {}
	return {"id":id, "film":film, "source":doc.source, "title":doc.title,
		"captions":doc.captions, "stamp":doc.get("provenance","")}


func _recording_page(item: Dictionary, pages: Array) -> Dictionary:
	if item.get("tape", "") == "":
		return {}
	for page in pages:
		if item.kind == "evidence" and item.get("caused_by",0) != page.event_id:
			continue
		var reel := _recording(page)
		if not reel.is_empty() and (item.tape == reel.id or item.tape == page.tape):
			return page
	return {}


func _source_image(parent: Control, copy: Dictionary, height: float) -> void:
	var base := "film" if copy.film else "vhs"
	var path := "res://assets/tape_thumbs/%s/%s.jpg" % [base,copy.id]
	if not ResourceLoader.exists(path):
		return
	var img := TextureRect.new()
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	img.custom_minimum_size = Vector2(0, height)
	img.size_flags_horizontal = SIZE_EXPAND_FILL
	img.texture = load(path)
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(img)


func _video(parent: Control, doc: Dictionary, featured: bool = false) -> void:
	var copy := _recording(doc)
	if not Bench.valid(copy):
		if featured:
			_button(parent,"read/"+doc.id,"Read & mark    /    "+doc.title,_select.bind(1,doc),"quiet",15,true)
		return
	var prior := File.latest(_st,doc.compare) if doc.has("compare") else {}
	var original := _recording(prior)
	var pair := Bench.valid(original)
	var strip := P.row(P.panel(parent,Color.BLACK,8,7),8)
	var height := clampf(size.x * (.119 if featured else .162),105,134 if _compact and featured else 222)
	if pair:
		_source_image(strip,original,height)
	_source_image(strip,copy,height)
	var spec := Bench.describe(copy)
	var row: Control
	if not pair:
		var codes := P.col(strip,4,true)
		codes.size_flags_vertical = SIZE_SHRINK_CENTER
		var stock := preload("res://src/ui/TapeUI.gd").stock(spec.medium)
		if spec.medium == "stream":
			stock = "STREAM"
		if featured and _compact:
			_text(codes,"%s  /  %03d   ·   %.2f s" % [stock,spec.no,spec.seconds],"number",13,"soft")
			_text(codes,doc.title,"strong",15)
			row = codes
		else:
			_text(codes,"%s    /    %03d" % [stock,spec.no],"number",13,"soft")
			_text(codes,doc.title,"strong",16)
			_text(codes,doc.source,"body",15,"muted")
			_text(codes,"%s    ·    %.2f s" % [spec.date,spec.seconds],"mono",12,"soft")
	if row == null:
		row = P.row(parent,6)
	var label := "Inspect film" if copy.film else ("Inspect tape" if spec.medium == "vhs" else "Inspect clip")
	_button(row,"inspect/"+doc.id,"Compare A + B" if pair else label,_open_video.bind(doc,prior if pair else {}),"quiet",15,true)
	if featured:
		_button(row,"read/"+doc.id,"Read & mark",_select.bind(1,doc),"quiet",15,true)
	elif pair:
		_button(row,"alone/"+doc.id,"View B alone",_open_video.bind(doc,{}),"quiet",15,true)


func _clipping(parent: Control, doc: Dictionary) -> void:
	var panel := P.col(P.panel(parent,_color("paper"),15,13),5)
	var origin := P.row(panel,6)
	_text(origin,str(doc.source).to_upper(),"label",12,"mark")
	_text(origin,"№ %04d" % int(doc.event_id),"number",12,"ink",false)
	P.rule(panel,Color(_color("ink"),.28))
	_text(panel,doc.title,"head",20 if _compact else 23,"ink")
	if doc.provenance != "":
		_text(panel,doc.provenance,"mono",13,"mark")
	_text(panel,doc.text,"body",16 if _compact else 18,"ink")
	if doc.has("labels"):
		for line in doc.labels:
			_text(panel,line,"mono",14,"ink")
	var label := "Read & mark" if doc.has("marks") else "Open source"
	if doc.has("audio"):
		label = "Listen & read"
	var key := "source/" + str(doc.event_id)
	_button(panel,key,label,_select.bind(1,doc),"paper",15,true)


func _previous_copy(parent: Control) -> void:
	var records: Array = _s.desk_log
	if records.is_empty():
		return
	var first: Dictionary = records.front()
	# Keep a dated impression of the first choice beside the late letter,
	# including the original marks even if a new statement superseded it.
	var original: Dictionary = File.archive(_st).nodes.get(first.id,{}).get("desk",{})
	if original.is_empty():
		return
	var model := original.duplicate(true)
	model["state"] = first.state.duplicate()
	if model.mode == "sync":
		model["points"] = [1.27, .47 + float(model.state[0])*.2]
	var original_record := File.latest(_st,first.id)
	var copy := P.col(P.panel(parent,_color("paper"),15,12),4)
	var cap := P.row(copy,8)
	_text(cap,model.name,"strong",16,"ink")
	_text(cap,"FILED   /   " + str(original_record.stamp),"label",11,"mark",false)
	var plate := Diagram.new()
	plate.mount(copy,model,_era)
	plate.mouse_filter = MOUSE_FILTER_IGNORE
	plate.custom_minimum_size.y = 102 if _compact else 126
	_text(copy,first.reading,"body",15,"ink")


func _assignment(left: VBoxContainer, right: VBoxContainer) -> void:
	if _pending.is_empty():
		_backlog(left,right)
		return
	var opening: bool = _pending.kind != "ending"
	var pages := []
	for key in _pending.files:
		var page := File.latest(_st,key)
		if not page.is_empty():
			pages.append(page)
	var video := _recording_page(_pending,pages)
	# Keep the desk in reach. The two inventory cameras form part of the
	# apparatus. The other recordings are optional sources, never a gate.
	var inventory: bool = video.get("id","") in ["inventory","relay"] and _s.id == "night_shift"
	if inventory:
		_video(left,video,true)
	_instrument(left)
	if not pages.is_empty():
		if not video.is_empty():
			if not inventory:
				_video(left,video,true)
			var source_list: Control = P.row(left,6) if pages.size() <= 3 else P.col(left,6)
			for page in pages:
				if page.event_id != video.event_id:
					_link(source_list,page,"source/")
		elif opening and _s.table.is_empty():
			_clipping(left,pages[0])
			for j in range(1,pages.size()):
				_link(left,pages[j],"source/")
			if pages.size() <= 2:
				_previous_copy(left)
		else:
			_text(left, "SOURCES    /    %02d" % pages.size(), "label", 12, "soft")
			for page in pages:
				_link(left,page,"source/")
		if not opening:
			_summary(left)
	elif _s.id == "community":
		_text(left,"COMMUNITY    /    ORIGINAL SUBMISSION","label",13,"soft")
		_text(left,_s.thread,"head",24)
		_text(left,"Filed under the name supplied by the author. Your choices and their terms are kept in this campaign.", "body",16,"muted")
		_contracts(left)
	elif not opening:
		_summary(left)
	var panel := _ear(right)
	var tag := str(_pending.get("act","")) if opening else "FINAL ACCOUNT"
	if tag.is_empty():
		tag = "ENTRY   %02d" % (int(_s.visits)+1)
	_text(panel,tag,"label",13,"key")
	_text(right,_pending.title,"title",32 if _compact else 40)
	_text(right,_pending.source + "    /    " + _pending.stamp, "strong",15,"soft")
	_text(right,_pending.text,"body",18 if _compact else 20)
	if opening:
		P.rule(right,_color("line"))
		if _pending.question != "":
			_text(right,_pending.question,"head",20 if _compact else 22)
		for i in _pending.choices.size():
			var choice: Dictionary = _pending.choices[i]
			var line := P.col(right,4)
			var btn := _button(line, "decide/" + str(i), choice.label, _choose.bind(i), "quiet", 16 if _compact else 17, true)
			btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
			btn.disabled = _s.observer or not choice.enabled
			_text(line,choice.detail if choice.enabled else choice.get("reason","Evidence required."),"body",15 if _compact else 16,"muted" if choice.enabled else "key")
		if _pending.objective != "" and not _s.id == "community":
			_text(right,_pending.objective,"body",15 if _compact else 16,"soft")
	else:
		P.rule(right,_color("line"))
		if _pending.effect != "":
			_text(right, _pending.effect, "strong",17,"soft")
		if not _s.earned and _s.id not in ["world","community"]:
			_text(right,"This account was completed by the local desk.","body",15,"muted")
		if _s.id == "community":
			_contracts(right)
		_button(right,"return","Continue campaign",dismiss,"main",17,true)


func _ear(parent: Control) -> Control:
	var line := P.row(parent,10)
	P.rule(line,_color("action"),5,true)
	return line


func _instrument(left: VBoxContainer) -> void:
	var table := Desk.read(_st)
	if table.is_empty():
		return
	var shell := P.col(P.panel(left,_color("paper"),13,12),3)
	var head := P.row(shell,6)
	_text(head,table.name,"head",19,"ink")
	_text(head,"WORKING COPY","label",11,"mark",false)
	_text(shell,table.hint,"body",15,"ink")
	var plate := Diagram.new()
	plate.mount(shell,table,_era)
	if _s.observer:
		plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	else:
		plate.command.connect(_operate)
	if _compact:
		plate.custom_minimum_size.y = 105 if _pending.tape != "" else 128
	var controls := HFlowContainer.new()
	controls.add_theme_constant_override("h_separation",4)
	controls.add_theme_constant_override("v_separation",4)
	shell.add_child(controls)
	for control in table.controls:
		var b := _button(controls,"op/"+control.id,control.label,_operate.bind(control.id),"paper",14)
		b.custom_minimum_size.y = 31
		b.disabled = _s.observer
		b.tooltip_text = "Change " + str(control.label)
		if control.selected:
			b.add_theme_stylebox_override("normal",P.style(Color(_color("mark"),.13),10,7,_color("mark"),1))
	if table.moves > 0 and not _s.observer:
		_button(controls,"op/undo","Undo",_operate.bind("undo"),"paper",14)
	P.gap(shell,3)
	_text(shell,table.reading,"strong",15,"mark")


func _operate(id: String) -> void:
	if Desk.operate(_st,id):
		_dirty = true
		_notice = "Working copy changed. It will be filed with your decision."
		AudioManager.play_sfx("story_choice")
		_paint("op/" + id, true)


func _choose(index: int) -> void:
	if _working:
		return
	_working = true
	_engine.last_events.clear()
	var same := int(_pending.event_id) == int(_s.pending.get("event_id",0))
	if same and Story.decide(_engine,index):
		AudioManager.play_sfx("story_choice")
		changed.emit()
		_dirty = false
		dismiss()
	else:
		_notice = "The assignment changed. Reopen it to see the current choices."
		_paint()
	_working = false


func _summary(parent: Control) -> void:
	var pending := Inquiry.unresolved(_st)
	for id in pending:
		var row := Inquiry.read(_st,id)
		_button(parent,"compare/"+str(id),"Compare    /    " + str(row.title),_compare.bind(id),"quiet",15,true)
	_text(parent,"WORKING RECORD","label",12,"soft")
	for note in _s.desk_log:
		var file := P.col(P.panel(parent,_color("raised"),12,10),3)
		_text(file,note.name,"head",18)
		_text(file,note.reading,"body",15,"muted")
	if not _s.secrets.is_empty():
		_text(parent,"LINKED EVIDENCE","label",13,"soft")
		for id in _s.secrets:
			var item := File.latest(_st,id)
			if not item.is_empty():
				_link(parent,item,"secret/")


func _contracts(parent: Control) -> void:
	for c in _s.contracts:
		var n := mini(Story.progress(_st,c),int(c.target))
		_text(parent,"%s    %d / %d" % [c.goal,n,int(c.target)],"head",18)
		_text(parent,"Due %s    /    +%d DNA" % [File.stamp(_st,6*(int(c.start)+int(c.days))),int(c.reward)],"number",14,"soft")
	if _s.has("trail"):
		var lead := Story.clue(_st)
		if not lead.is_empty():
			_text(parent,lead.clue,"body",17)
			_button(parent,"custom-trail","Visit the marked country",_map.bind(str(lead.region_id),true),"quiet",15,true)
		else:
			_text(parent,"Both leads recovered.","strong",16,"soft")


func _backlog(left: Control, right: Control) -> void:
	if _s.completed:
		_text(right,"FILED    /    " + str(_s.thread).to_upper(),"label",13,"soft")
		var result := File.latest(_st,_s.ending_id)
		_text(right,_s.ending,"title",34 if _compact else 42)
		_text(right,result.get("text",""),"body",18)
		if _s.has("later"):
			var echo := File.latest(_st,"echo_" + _s.ending_id)
			_text(right,echo.get("text",""),"body",17,"soft")
		_button(right,"record","Read the account",_navigate.bind(1,result),"quiet",15,true)
	else:
		_text(right, "NEXT EDITION", "label",13,"key")
		_text(right,File.stamp(_st,int(_s.due)*6),"title",35 if _compact else 42)
		_text(right,_s.objective,"body",18)
		var last := _last_decision()
		if not last.is_empty():
			P.rule(right,_color("line"))
			_text(right,"LOCAL DECISION" if last.get("automatic",false) else "YOUR DECISION","label",12,"soft")
			_text(right,last.choice,"head",23)
			_text(right,last.effect,"body",17)
	if not _s.post.question.is_empty() and not _s.observer:
		_button(right,"private","Answer " + str(_s.post.question.source),_navigate.bind(2),"main",16,true)
	if not Routes.leads(_st).is_empty() or not _s.jobs.is_empty():
		_leads(left)
	_summary(left)
	if _s.id == "community":
		_contracts(right)
	if _s.history.is_empty():
		_text(left,"PRIVATE MAIL","label",13,"soft")
		_text(left,"Letters and messages have a separate drawer. The first will arrive tomorrow. You can reply or leave them sealed.","body",18)
		_button(left,"mail","Open post",_navigate.bind(2),"quiet",15,true)


func _last_decision() -> Dictionary:
	for i in range(_s.history.size()-1,-1,-1):
		var row: Dictionary = _s.history[i]
		if row.kind in ["decision","world"]:
			return row
	return {}


func _link(parent: Control, item: Dictionary, prefix: String) -> Button:
	var title := str(item.title)
	if _s.unread.has(item.event_id):
		title = "•  " + title
	var selected: bool = item.get("event_id",-2) == _sheet.get("event_id",-1)
	var caption := title
	if prefix == "index/":
		if item.kind in ["decision","world"]:
			caption = ("Local   /   " if item.get("automatic",false) else "Filed   /   ") + str(item.choice)
		elif item.kind == "briefing":
			caption = "Offer   /   " + title
		caption += "\n" + str(item.stamp) + "   /   " + str(item.source)
	var key := prefix + str(item.event_id)
	var page := 2 if item.kind in POST_KINDS else 1
	var b := _button(parent, key, caption, _select.bind(page,item), "chosen" if selected else "quiet", 14 if _compact else 15, true)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if selected:
		_first = key
	return b


func _select(section: int, item: Dictionary) -> void:
	_stop_voice()
	var moved := _tab != section
	var keep := false
	match _list_kind:
		1: keep = item.has("marks") or item.kind == "evidence" or _s.secrets.has(item.id)
		2: keep = item.kind in ["decision","world","ending","afterword"]
		3: keep = item.has("captions")
	if moved or not keep:
		_list_kind = 0
	_notice = ""
	_tab = section
	_sheet = item
	_read(item)
	_paint("index/" + str(item.event_id), not moved)
	if _columns.size() == 2:
		_columns[1].set_deferred("scroll_vertical", 0)


func _files(left: Control, right: Control) -> void:
	var mail := _tab == 2
	var rows := []
	var filmed := false
	for j in range(_s.history.size()-1,-1,-1):
		var item: Dictionary = _s.history[j]
		if (item.kind in POST_KINDS) != mail:
			continue
		if item.has("captions"):
			filmed = true
		elif not mail and _list_kind == 3:
			continue
		if not mail and _list_kind == 1 and not item.has("marks") and item.kind != "evidence" and not _s.secrets.has(item.id):
			continue
		if not mail and _list_kind == 2 and item.kind not in ["decision","world","ending","afterword"]:
			continue
		rows.append(item)
	if mail:
		var d := Post._book(_st)
		_text(left,d.primary,"head",22)
		_text(left,d.subject,"strong",15,"soft")
		_button(left,"watch","Mute notices" if _s.watch else "Resume notices",_watch,"quiet",14,true)
	else:
		var filters := HFlowContainer.new()
		left.add_child(filters)
		var sections := ["All","Findings","Decisions"]
		if filmed:
			sections.append("Recordings")
		for i in sections.size():
			var text: String = sections[i]
			_button(filters,"filter/"+str(i),text,_filter.bind(i),"chosen" if i == _list_kind else "quiet",14)
	if rows.is_empty():
		_text(right,"The file is empty","title",28)
		_text(right,"Mark part of a document to keep it here." if _list_kind == 1 else "A delivery will carry the date and the sender’s name.","body",17,"muted")
		return
	if _sheet.is_empty() or not rows.has(_sheet):
		_sheet = rows[0]
		if mail and not _s.post.question.is_empty():
			for candidate in rows:
				if candidate.event_id == _s.post.question.event_id:
					_sheet = candidate
					break
	var per := 6 if _compact else 9
	_turn = clampi(int(rows.find(_sheet)/per), 0, int((rows.size()-1)/per))
	_read(_sheet)
	if rows.size() > per:
		var step := P.row(left,5)
		_button(step,"earlier","Newer",_select.bind(_tab,rows[maxi(0,(_turn-1)*per)]),"quiet",14,true).disabled = _turn==0
		_button(step,"later","Older",_select.bind(_tab,rows[mini(rows.size()-1,(_turn+1)*per)]),"quiet",14,true).disabled = (_turn+1)*per>=rows.size()
	for i in range(_turn*per,mini(rows.size(),(_turn+1)*per)):
		_link(left,rows[i],"index/")
	if mail and not _s.observer and not _s.post.question.is_empty() and _sheet.event_id != _s.post.question.event_id:
		_button(right,"letter","Reply due    /    Open the latest request",_select_invite,"main",15,true)
	_document(right,_sheet)
	if mail and not _s.observer and _sheet.event_id == _s.post.question.get("event_id",-1):
		_reply_form(right)


func _filter(i: int) -> void:
	_list_kind = i
	_sheet = {}
	_notice = ""
	_stop_voice()
	_paint("filter/"+str(i))


func _watch() -> void:
	_s.watch = not _s.watch
	_dirty = true
	_notice = "Mail stays private. New arrivals are still filed here."
	_paint("watch",true)


func _select_invite() -> void:
	_sheet = {}
	_notice = ""
	_paint()


func _reply_form(parent: Control) -> void:
	var question := Post.invitation(_st)
	if question.is_empty():
		return
	_text(parent,"PRIVATE REPLY    /    BY " + File.stamp(_st,question.deadline_tick),"label",13,"soft")
	_text(parent,question.text,"head",19 if _compact else 22)
	for i in question.choices.size():
		var answer: Dictionary = question.choices[i]
		var row := P.col(parent,3)
		_button(row,"reply/"+str(i),answer.label,_reply.bind(i),"quiet",16,true).alignment = HORIZONTAL_ALIGNMENT_LEFT
		_text(row,answer.effect,"body",15,"muted")


func _reply(i: int) -> void:
	_engine.last_events.clear()
	if Post.reply(_engine,i):
		_posted("Reply filed. A copy stays in your private post.")
		_sheet = _s.history.back()
		_paint()


func _document(parent: Control, item: Dictionary) -> void:
	var receipt := str(item.stamp)
	var mode := str(item.get("delivery",""))
	var tracking := {"direct":"DIRECT", "redirected":"REDIRECTED", "carbon":"COPY", "missed":"MISSED"}
	var badge := str(tracking.get(mode,str(item.kind).to_upper()))
	if _s.secrets.has(item.id):
		badge = "LINKED EVIDENCE"
	if item.get("automatic",false):
		badge = "LOCAL DECISION"
	_text(_ear(parent),"%s    /    %s    /    %s" % [badge,receipt,_engine.data.news_name(item.region_id)],"label",13,"soft")
	if item.has("captions") and not item.tape.is_empty():
		_video(parent,item)
	elif not item.tape.is_empty():
		var receipt_page := _recording_page(item,_s.history)
		if not receipt_page.is_empty():
			var paths := P.row(parent,6)
			if item.has("cue") and Bench.valid(_recording(receipt_page)):
				_button(paths,"replay/"+receipt_page.id,"Replay marked frame",_open_video.bind(receipt_page,{},float(item.cue.at)),"quiet",15,true)
			_link(paths,receipt_page,"recording/")
	var paper := P.col(P.panel(parent,_color("paper"),17 if _compact else 24,17),9)
	var ruler := P.row(paper,8)
	_text(ruler,str(item.source).to_upper(),"label",13,"mark")
	_text(ruler,"№ %04d" % int(item.event_id),"number",13,"ink",false)
	P.rule(paper,Color(_color("ink"),.3))
	_text(paper,item.title,"title",24 if _compact else 29,"ink")
	if item.provenance != "":
		_text(paper,item.provenance,"mono",13,"mark")
	_text(paper,item.text,"body",18 if _compact else 19,"ink")
	if item.has("labels"):
		for line in item.labels:
			P.rule(paper,Color(_color("ink"),.22))
			_text(paper,line,"mono",15,"ink")
	if item.has("audio"):
		var cue := str(item.audio)
		if ResourceLoader.exists(TESTIMONY % cue):
			_button(paper,"voice/" + cue,"Stop" if _listening==cue else "Play recording",_voice.bind(cue),"paper",15,true)
	if item.has("transcript"):
		_text(paper,"TRANSCRIPT","label",12,"mark")
		_text(paper,item.transcript,"body",17,"ink")
	if item.has("captions"):
		var fold := P.col(paper,3)
		_text(fold,"TIME ON COPY    /    READING STRIP","label",12,"mark")
		for line in item.captions:
			var pair := P.row(fold,10)
			_text(pair,"%05.2f" % float(line.at),"number",14,"mark",false)
			_text(pair,line.text,"body",16,"ink")
	if item.get("choice","") != "":
		P.rule(paper,Color(_color("ink"),.5))
		_text(paper,item.choice,"strong",17,"mark")
	if item.get("effect","") != "":
		_text(paper,item.effect,"body",16,"ink")
	var note: Dictionary = item.get("desk",{})
	if not note.is_empty():
		_text(paper,note.name,"strong",17,"mark")
		_text(paper,note.reading,"body",16,"ink")
	if item.has("marks"):
		_text(parent,"MARK THE READING COPY","label",13,"soft")
		for finding in item.marks:
			if not File.matches(_st,finding.get("if","")):
				continue
			var marked: bool = _s.marks.has(item.id + "/" + finding.id)
			var col := P.col(parent,3)
			var when := "%05.2f    /    " % float(finding.at) if finding.has("at") else ""
			var caption: String = ("Marked    /    " if marked else "Mark    /    ") + when + finding.title
			var button := _button(col,"mark/"+finding.id,caption,_mark.bind(item.id,finding.id),"chosen" if marked else "quiet",15,true)
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			button.disabled = _s.observer and not marked
			_text(col,finding.finding if marked else finding.text,"body",16,"soft" if marked else "muted")
	for addendum in Inquiry.followups(_st,item.id):
		_text(parent,"A LATER READING    /    " + str(addendum.stamp),"label",13,"key")
		_text(parent,addendum.text,"body",17)
		_link(parent,addendum,"amend/")
	for id in Inquiry.available(_st):
		var row := Inquiry.read(_st,id)
		for exhibit in row.items:
			if exhibit.file == item.id:
				_button(parent,"check/"+str(id),"Compare    /    " + str(row.title),_compare.bind(id),"quiet",15,true)
				break
	if item.has("linked_events"):
		for prior in _s.history:
			if prior.event_id in item.linked_events:
				_link(parent,prior,"linked/")
	elif item.has("caused_by"):
		for prior in _s.history:
			if prior.event_id == item.caused_by:
				_button(parent,"context","Earlier    /    " + str(prior.title),_select.bind(2 if prior.kind in POST_KINDS else 1,prior),"quiet",15,true)
				break
	if not _pending.is_empty() and _tab == 1:
		_button(parent,"go-back","Return to " + str(_pending.title),_navigate.bind(0),"main",15,true)


func _compare(id: String) -> void:
	_check_id = id
	_navigate(4)


func _inquiry(left: Control, right: Control) -> void:
	var ids := Inquiry.available(_st)
	if ids.is_empty():
		return
	if _check_id not in ids:
		var todo := Inquiry.unresolved(_st)
		_check_id = str(todo.front() if not todo.is_empty() else ids.back())
	var row := Inquiry.read(_st,_check_id)
	if ids.size() > 1:
		var strip := P.row(left,5)
		for id in ids:
			var title := str(Inquiry.read(_st,id).tab)
			_button(strip,"claim/"+str(id),title,_compare.bind(id),"chosen" if id == _check_id else "quiet",14,true)
	_text(left,"EXHIBITS    /    %02d SELECTED" % row.picked.size(),"label",13,"soft")
	if not row.filed:
		_text(left,"Pick two. A third replaces the oldest selection. Open a source to inspect or mark it.","body",15,"muted")
	for item in row.items:
		var strip := P.row(left,6)
		var tag := "%02d   " % (item.index + 1)
		var label := tag + str(item.name)
		if item.chosen:
			label = "✓  " + label
		var mark := _button(strip,"pin/"+str(item.index),label,_pin.bind(item.index),"chosen" if item.chosen else "quiet",15,true)
		mark.alignment = HORIZONTAL_ALIGNMENT_LEFT
		mark.disabled = _s.observer or row.filed or not item.ready
		if not item.source.is_empty():
			_button(strip,"proof/"+str(item.index),"Open",_select.bind(1,item.source),"quiet",14)
		if item.ready:
			_text(left,item.line,"body",15,"soft" if item.chosen else "muted")
		else:
			_text(left,str(item.get("hint","Source outstanding.")),"body",15,"key")
		if item.index + 1 < row.items.size():
			P.rule(left,_color("line"))
	_text(_ear(right),"CROSS-CHECK    /    " + str(row.source).to_upper(),"label",13,"key")
	_text(right,row.title,"title",29 if _compact else 34)
	var stock := P.col(P.panel(right,_color("paper"),16,12),7)
	_text(stock,row.text,"body",17 if _compact else 19,"ink")
	if not row.filed:
		P.rule(stock,Color(_color("ink"),.3))
		_text(stock,row.question,"strong",17,"mark")
	if row.filed:
		_text(right,row.resolved,"body",17)
		_text(right,str(row[row.route].label),"head",19,"soft")
		if row.result.is_empty():
			_text(right,"Reply expected on " + File.stamp(_st,row.due_tick) + ".","body",17)
		else:
			var title := "New reading   /   " + str(row.result.title)
			_button(right,"addendum",title,_select.bind(1,row.result),"main",16,true)
	elif _s.observer:
		_text(right,"The originals can be consulted. Comparisons are closed to observers.","body",17)
	elif row.picked.size() < 2:
		_text(right,"Both exhibits stay in your file. Comparing them costs no time. You decide whether anyone else sees the result.","body",16,"muted")
	elif row.tested and row.ready:
		_text(right,row.resolved,"body",17)
		for field in ["sealed","appeal"]:
			var opt: Dictionary = row[field]
			_button(right,"file/"+field,opt.label,_file_check.bind(field=="appeal"),"quiet",16,true)
			_text(right,opt.detail + "   /   %d days" % opt.days,"body",15,"muted")
	elif row.tested:
		_text(right,"These accounts can coexist","head",21,"soft")
		_text(right,row.error,"body",17)
		if row.tries >= 2:
			_text(right,row.hint,"strong",15,"soft")
	else:
		for index in row.picked:
			var item: Dictionary = row.items[index]
			_text(right,"%02d    /    %s" % [index+1, item.name],"strong",15,"soft")
			_text(right,item.line,"body",16)
		_button(right,"compare","Compare these accounts",_test_check,"main",16,true)
	if not _pending.is_empty():
		_button(right,"assignment","Assignment    /    " + str(_pending.title),_navigate.bind(0),"quiet",15,true)


func _pin(index: int) -> void:
	if Inquiry.pin(_st,_check_id,index):
		_dirty = true
		_notice = "Working copy. The originals stay in the file."
		_paint("pin/"+str(index),true)


func _test_check() -> void:
	if Inquiry.test(_st,_check_id):
		_dirty = true
		_notice = "Compared privately. Nothing sent."
		_paint("pin/0",true)
		if _columns.size() > 1:
			_columns[1].set_deferred("scroll_vertical",0)


func _file_check(release: bool) -> void:
	if Inquiry.send(_engine,_check_id,release):
		Cases.refresh(_st)
		_posted("Public appeal filed. Original documents remain private." if release else "Private enquiry filed. Both sources are linked in the file.")
		_paint()


func _posted(text: String) -> void:
	_notice = text
	_dirty = false
	AudioManager.play_sfx("story_choice")
	changed.emit()


func _mark(id: String, finding: String) -> void:
	var key := id + "/" + finding
	if _s.marks.has(key):
		var record := File.latest(_st,"mark_" + key)
		if not record.is_empty():
			_select(1,record)
		return
	var links := int(_s.secrets.size())
	_engine.last_events.clear()
	if Cases.mark(_engine,id,finding):
		var text := "Marked. Read it again under Findings."
		if int(_s.secrets.size()) > links:
			var item := File.latest(_st, str(_s.secrets.back()))
			text = "Linked evidence added    /    " + str(item.title)
		_posted(text)
		_paint("mark/"+finding,true)


func _leads(parent: Control) -> void:
	var active := Routes.leads(_st)
	if not active.is_empty():
		_text(parent,"OPEN ENQUIRIES","label",12,"soft")
	for item in active:
		_text(parent,item.title,"head",22)
		_text(parent,item.clue,"body",17)
		_text(parent,"Before %s    /    %d days in transit" % [File.stamp(_st,item.deadline_tick), item.days],"mono",13,"soft")
		if item.condition != "open":
			_text(parent,"Direct link out. The archive can search its duplicates.","strong",15,"key")
		if not _s.observer:
			_button(parent,"send/"+item.id,"Request from " + str(item.source), _send.bind(item),"main",15,true)
		_button(parent,"map/"+item.id,"Show on map" if _s.observer else "Request on map",_map.bind(str(item.region_id),not _s.observer),"quiet",15,true)
	for job in _s.jobs:
		if job.has("lead"):
			_text(parent,"IN TRANSIT","label",12,"soft")
			_text(parent,job.title,"strong",17)
			_text(parent,"Expected on " + File.stamp(_st,job.due_tick),"body",15,"muted")
		else:
			_text(parent,"Next delivery    /    " + File.stamp(_st,job.due_tick),"strong",15,"muted")


func _send(item: Dictionary) -> void:
	if Routes.request(_engine,item.region_id,item.id):
		_posted("Enquiry sent. Replies will arrive in the file.")
		_paint()


func _places(left: Control, right: Control) -> void:
	_text(left,"Where to look","title",27)
	if _s.jobs.is_empty() and Routes.leads(_st).is_empty():
		_text(left,"No request is due. When a witness can be reached, their address and collection window will appear here.","body",17,"muted")
	else:
		_leads(left)
	if _s.id == "community":
		_contracts(left)
	_text(right,"Local record","title",27)
	var areas: Array = _s.locations.keys()
	for note in _s.history:
		if note.region_id not in areas:
			areas.append(note.region_id)
	if _st.starting_region_id not in areas:
		areas.append(_st.starting_region_id)
	for rid in areas:
		P.rule(right,_color("line"))
		var local: Dictionary = _s.locations.get(rid,{})
		var display: String = _engine.data.news_name(rid)
		var state := File.condition(_st,rid)
		var signal_text := "reachable" if state == "open" else ("diverted" if state == "dark" else "lost")
		_text(right,display + "    /    " + signal_text,"head",20)
		if not local.is_empty():
			_text(right,local.case_service,"strong",17,"soft")
			_text(right,local.case_access,"body",16)
		var service := Cases.Office.place(_st,rid)
		if service.get("silence_reason","") != "" and not service.get("on_air",true):
			_text(right,service.silence_reason,"body",16,"key")
		_button(right,"visit/"+str(rid),"Show on map",_map.bind(str(rid),false),"quiet",14,true)


func _map(rid: String, request: bool) -> void:
	if request and Story.investigate(_engine,rid):
		_posted("Request filed.")
	dismiss()
	located.emit(rid)


func _voice(id: String) -> void:
	if id == _listening:
		_stop_voice()
		return
	_stop_voice()
	var path := TESTIMONY % id
	if not ResourceLoader.exists(path):
		return
	var stream: AudioStream = load(path)
	if not stream:
		return
	_listening = id
	_hearing.stream = stream
	_process(0)
	set_process(true)
	AudioManager.duck_music(true)
	_hearing.play()
	var b: Button = _buttons.get("voice/" + id)
	if b:
		b.text = "Stop"


func _process(_delta: float) -> void:
	if _listening.is_empty():
		return
	var cfg: Dictionary = GameState.settings
	var mute := bool(cfg.get("mute_unfocused", false)) and not get_window().has_focus()
	var level := float(cfg.get("master_volume", .85)) * float(cfg.get("voice_volume", .85))
	if _listening == "case_vola_knocks":
		level = float(cfg.get("master_volume",.85)) * float(cfg.get("sfx_volume",.85))
	_hearing.volume_db = -80 if mute else linear_to_db(clampf(level,.0001,1.0))


func _stop_voice() -> void:
	if _listening == "":
		return
	_hearing.stop()
	_hearing.stream = null
	AudioManager.duck_music(false)
	var b: Button = _buttons.get("voice/" + _listening)
	if is_instance_valid(b):
		b.text = "Play recording"
	_listening = ""
	set_process(false)


func _exit_tree() -> void:
	_stop_voice()


func _open_video(item: Dictionary, prior: Dictionary, cue := -1.0) -> void:
	if is_instance_valid(_viewer):
		return
	var media := []
	var marks := []
	var received := {}
	for page in [prior,item]:
		if page.is_empty():
			continue
		var copy := _recording(page)
		if not Bench.valid(copy):
			return
		media.append(copy)
		received[copy.id] = page
		for note in page.get("marks",[]):
			if not File.writable(_st) or not note.has("at") or not File.matches(_st,note.get("if","")):
				continue
			marks.append({"id":note.id, "title":note.title, "text":note.text, "source":copy.id,
				"at":note.at, "window":note.get("window",.45)})
	if media.is_empty():
		return
	_stop_voice()
	var paired := media.size()>1
	var viewer := Inspector.new()
	_viewer = viewer
	add_child(viewer)
	viewer.marked.connect(_camera_mark)
	viewer.closed.connect(_camera_closed)
	var opts := {"case_id":_s.id,"title":"Compare the recordings" if paired else item.title,
		"transient":_s.observed or _s.observer,
		"marks":marks,"paused":true,"split":paired,"at":0.54 if paired else maxf(0.0,cue),"active":1 if paired else 0}
	if viewer.open_recording(media[0],media[1] if paired else {},opts):
		for source in media:
			var receipt: Dictionary = received[source.id]
			_read(receipt)
			if not _s.observed and not _s.observer:
				var key := Bench.archive_key(source)
				TapeMonitor.mark_seen(key, receipt.stamp)


func _camera_mark(case_id: String, recording_id: String, mark_id: String, _at: float) -> void:
	if case_id != _s.id or recording_id.is_empty() or mark_id.is_empty():
		return
	for page in _s.history:
		if _recording(page).get("id","") != recording_id:
			continue
		var count := int(_s.secrets.size())
		_engine.last_events.clear()
		if Cases.mark(_engine,page.id,mark_id):
			_notice = "Recording marked. See Findings in your file."
			if int(_s.secrets.size()) > count:
				_notice = "Linked evidence added    /    " + str(File.latest(_st,_s.secrets.back()).title)
			changed.emit()
		break


func _camera_closed() -> void:
	_viewer = null
	_paint(_focus_key,true)


func dismiss() -> void:
	if is_instance_valid(_viewer):
		_viewer.dismiss()
		return
	_stop_voice()
	if _pending.get("kind", "") == "ending":
		Story.acknowledge(_st)
		_dirty = true
	if _dirty:
		_engine.last_events.clear()
		changed.emit()
	closed.emit()


func _input(event: InputEvent) -> void:
	if not visible or not is_visible_in_tree() or is_instance_valid(_viewer) or not _drawn:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		dismiss()
		return
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if event.keycode == GameState.map_code("J"):
		get_viewport().set_input_as_handled()
		dismiss()
	elif event.keycode in [KEY_HOME, KEY_END, KEY_PAGEUP, KEY_PAGEDOWN]:
		get_viewport().set_input_as_handled()
		var focus := get_viewport().gui_get_focus_owner()
		var first: bool = focus != null and _columns[0].is_ancestor_of(focus)
		var column := _columns[0] if first != event.shift_pressed else _columns[1]
		var step := roundi(column.size.y * .75)
		match event.keycode:
			KEY_HOME: column.scroll_vertical=0
			KEY_END: column.scroll_vertical=ceili(column.get_v_scroll_bar().max_value)
			KEY_PAGEUP: column.scroll_vertical-=step
			KEY_PAGEDOWN: column.scroll_vertical+=step

