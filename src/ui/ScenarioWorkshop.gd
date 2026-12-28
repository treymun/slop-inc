extends VBoxContainer

## Scenario desk inside the host's scrolling modal. Opening a code is
## read-only until the player asks to edit a copy. Drafts are separate from
## playable challenges and never become simulation input without validation.
const Ledger := preload("res://src/core/CareerLedger.gd")
const Code := preload("res://src/sim/ChallengeCode.gd")
const P := preload("res://src/ui/Print.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const CHAPTERS := ["Open", "World", "Dispatch", "Branches", "Evidence", "Read-through"]
const ERA_NAMES := {"e1919":"1919","e2019":"2019","modern":"Today"}
const CONTRACTS := {
	"advance":"3 DNA now", "retainer":"2 DNA now", "collect":"3 tokens in 30 days  /  6 DNA",
	"watch":"1 token in 7 days  /  4 DNA", "wait":"12 days  /  5 DNA", "quiet":"No reward"
}
var _fields := {}
var _source: TextEdit
var _status: Label
var _recent: OptionButton
var _preview: Dictionary = {}
var _play_preview: Button
var _edit_preview: Button
var _save_preview: Button
var _copy_preview: Button
var _toolbar: HBoxContainer
var _branch_toggle: CheckBox
var _trail_toggle: CheckBox
var _branch_box: VBoxContainer
var _trail_box: VBoxContainer
var _labels := {}
var _feedback: Label
var _imported_modifiers: Array = []
var _pages := []
var _tabs := []
var _terms := []
var _delays := []
var _service: OptionButton
var _undo := {}
var _undo_button: Button
var _restore: Button
var _proof: VBoxContainer
var _active := 0
var _page_title: Label
var _borrowed: Label
var _has_cases := true


func _ready() -> void:
	add_theme_constant_override("separation", 10)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var tabs := P.row(self, 4)
	var i := 0
	for title in CHAPTERS:
		var tab := P.button(tabs, title, _show_page.bind(i), "quiet")
		tab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_tabs.append(tab)
		i += 1
	var spine := P.row(self,12)
	P.rule(spine, P.color("key"), 4, true)
	_page_title = P.text(spine,"","head",22,P.color("type"),"",true)
	_undo_button = P.button(spine,"Undo import",_undo_import,"link")
	_undo_button.hide()
	for page in CHAPTERS:
		_pages.append(P.col(self,10,true))
	_open_page()
	_world_page()
	_write_page()
	_build_branches()
	_build_trail()
	_proof = _pages[5]
	_countries()
	_choose("starting_region_id","gbr")
	_choose("trail_0_region_id","fra")
	_choose("trail_1_region_id","ita")
	_format_changed()
	P.rule(self,P.color("line"))
	var actions := P.row(self,6)
	_toolbar = actions
	P.button(actions,"Keep draft",_store_draft)
	_restore = P.button(actions,"Restore draft",_restore_draft)
	_restore.disabled = not GameState.career.has("workshop_draft")
	P.gap(actions)
	P.button(actions,"Save copy",_create.bind("save"))
	P.button(actions,"Copy code",_create.bind("code"))
	P.button(actions,"Copy JSON",_create.bind("json"))
	P.button(actions,"Play story",_create.bind("play"),"main")
	_feedback = _label(self,"",15,P.color("soft"))
	_show_page(0)


func _show_page(index: int) -> void:
	_active = index
	_toolbar.visible = index != 0
	for i in _tabs.size():
		P.action(_tabs[i],"chosen" if i==index else "quiet")
		_pages[i].visible = i==index
	_page_title.text = ["Open a shared challenge", "Set the opening", "Write the first dispatch",
		"A second message", "Follow the paper trail", "Read your story"][index]
	if is_instance_valid(_feedback):
		_feedback.hide()
	if index==5:
		_read()
	var parent := get_parent()
	while parent != null and not parent is ScrollContainer:
		parent = parent.get_parent()
	if parent:
		(parent as ScrollContainer).ensure_control_visible.call_deferred(_tabs[index])


func _open_page() -> void:
	var page: Control = _pages[0]
	var bar := P.row(page)
	_recent = _picker(bar,{})
	_recent.item_selected.connect(_recent_selected)
	_refresh_recent()
	P.button(bar,"Create a story",_show_page.bind(1))
	var recovered := P.row(page,6)
	_label(recovered, "Recovered drafts",14,P.color("soft"))
	for id in Ledger.SAMPLES:
		var available := Ledger.unlocked(GameState.career,id)
		var legend := str(Ledger.SAMPLES[id][0]) if available else "Locked   /   " + str({"e1919":"1919","e2019":"2019","modern":"Today"}[Ledger.SAMPLES[id][1]])
		var btn := P.button(recovered,legend,_sample.bind(id),"chosen" if available else "quiet")
		btn.tooltip_text = Ledger.DISTINCTIONS[id][1]
	_source = TextEdit.new()
	_source.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_source.placeholder_text = "Paste a SLOP1 code or challenge JSON here"
	_source.custom_minimum_size.y = 81
	_source.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_source.text_changed.connect(_invalidate)
	_source.gui_input.connect(_editor_key.bind(_source))
	_ink(_source)
	page.add_child(_source)
	var tools := P.row(page)
	P.button(tools,"Check code",_load_source)
	_edit_preview = P.button(tools,"Edit a copy",_edit_source)
	_edit_preview.disabled = true
	_save_preview = P.button(tools,"Save loaded",_save_loaded)
	_save_preview.disabled = true
	_copy_preview = P.button(tools,"Copy code",_copy_loaded)
	_copy_preview.disabled = true
	_play_preview = P.button(tools,"Play loaded",_launch_preview,"main")
	_play_preview.disabled = true
	_status = _label(page,"Check the starting position here or choose World to create a story.",16,P.color("soft"))
	_label(page,"The last 20 challenges you saved or played stay on this computer. Load one here to replay it. Keep draft preserves unfinished work separately.",14,P.color("muted"))


func _sample(id: String) -> void:
	var copy := Ledger.sample(GameState.career,id)
	if copy.is_empty():
		_message("To recover this draft, finish a campaign with this distinction. " + str(Ledger.DISTINCTIONS[id][1]))
		return
	_source.text = JSON.stringify(copy)
	_load_source()


func _world_page() -> void:
	var page: Control = _pages[1]
	var line := _row(page)
	_text(line,"title","Title",40,"The Last Train")
	_text(line,"thread","Correspondent",28,"Robin Bell")
	_text(line,"strain_name","Strain name",96,"Night Express")
	_text(line,"seed","World seed",20,"140319")
	var settings := _row(page)
	var era := _select(settings,"era","Edition",ERA_NAMES)
	era.item_selected.connect(func(_i): _countries())
	_select(settings,"starting_region_id","Origin",{})
	var data := SimData.get_shared()
	var arch := {}
	for item in data.archetypes:
		arch[item.id]=item.name
	_select(settings,"archetype_id","Pathogen",arch)
	var difficulties := {}
	for item in data.balance.difficulties.values():
		difficulties[item.id]=item.name
	_select(settings,"difficulty_id","Difficulty",difficulties)
	_choose("era","modern")
	_choose("difficulty_id","standard")
	var routing := P.row(page)
	var col := P.col(routing,3,true)
	_label(col,"Field services",14,P.color("muted"))
	_service = _picker(col,{"auto":"Open near the origin", "hall":"Berlin waiting hall first","coast":"North Atlantic first","off":"No civic hearings"})
	_label(routing,"Your story keeps its own decisions. Enable field services to add routes, deliveries and hearings.",15,P.color("muted"))
	_borrowed = _label(page,"",14,P.color("soft"))
	_borrowed.hide()
	P.button(page,"Write the opening",_show_page.bind(2),"main")


func _write_page() -> void:
	var page: Control = _pages[2]
	_text(page,"prompt","Opening dispatch",220,"The last train has arrived with every seat empty. One suitcase is still warm.")
	var paths := _row(page)
	var a := _column(paths)
	var b := _column(paths)
	_text(a,"left","Choice A",28,"Open the case")
	_text(b,"right","Choice B",28,"Board the train")
	_contract(a)
	_contract(b)
	_text(a,"first","Ending A",200,"A tiny train circles the lining, right on time.")
	_text(b,"second","Ending B",200,"Everyone you know is waiting in the next carriage.")
	_label(page,"Open Branches for four endings. Evidence adds a two-stop search after any ending.",14,P.color("muted"))


func _contract(parent: Control) -> void:
	var opt := _picker(parent,CONTRACTS)
	opt.select(CONTRACTS.keys().find(Code.DEFAULT_TERMS[_terms.size()]))
	_terms.append(opt)


func _picker(parent: Control, items: Dictionary) -> OptionButton:
	var choice := OptionButton.new()
	choice.fit_to_longest_item = false
	choice.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	choice.custom_minimum_size.y = 34
	P.action(choice,"quiet","",14)
	for id in items:
		choice.add_item(str(items[id]))
		choice.set_item_metadata(choice.item_count-1,id)
	parent.add_child(choice)
	return choice


func _ink(editor: Control):
	editor.add_theme_font_override("font",P.font("body"))
	editor.add_theme_font_size_override("font_size",16)
	editor.add_theme_stylebox_override("normal",P.style(P.color("ground"),8,6,P.color("line"),1))
	editor.add_theme_stylebox_override("focus",P.style(Color.TRANSPARENT,8,6,P.color("soft"),2))
	editor.add_theme_color_override("font_color",P.color("type"))
	editor.add_theme_color_override("caret_color",P.color("key"))


func _toggle(parent: Control, t: String) -> CheckBox:
	var toggle := CheckBox.new()
	toggle.text = t
	toggle.add_theme_font_override("font", P.font("strong"))
	toggle.add_theme_font_size_override("font_size", 14)
	toggle.toggled.connect(func(_on): _format_changed())
	parent.add_child(toggle)
	return toggle


func _format_changed() -> void:
	var extended := _branch_toggle.button_pressed
	_branch_box.visible = extended
	_trail_box.visible = _trail_toggle.button_pressed
	_labels.first.text = "Reply after A" if extended else "Ending A"
	_labels.second.text = "Reply after B" if extended else "Ending B"
	if is_instance_valid(_feedback):
		_feedback.hide()


func _build_branches() -> void:
	_branch_toggle = _toggle(_pages[3],"Continue each answer with a second dispatch and two further choices")
	_branch_box = _column(_pages[3])
	var sample := [
		["Lift the engine", "The passengers in the tiny windows point up at you.", "Check its clock", "It stops when the station clock starts."],
		["Ask for a ticket", "Their tickets are for the day you were born.", "Pull the brake", "The train stops in front of your childhood home."]
	]
	var headers := _row(_branch_box)
	_label(headers, "After A", 17, P.color("key"))
	_label(headers, "After B", 17, P.color("key"))
	var follow := _row(_branch_box)
	for i in range(2):
		var v := _column(follow)
		var waitbar := P.row(v,4)
		_label(waitbar,"Days until the reply",14,P.color("soft"))
		var days := SpinBox.new()
		days.min_value = 1
		days.max_value = 90
		days.value = 24
		days.custom_minimum_size.x = 90
		_ink(days.get_line_edit())
		waitbar.add_child(days)
		_delays.append(days)
		var tag := "A" if i == 0 else "B"
		var key := "branches_%d_" % i
		_text(v, key + "left", "Choice " + tag + "1", 28, sample[i][0])
		_contract(v)
		_text(v, key + "first", "Ending " + tag + "1", 200, sample[i][1])
		_text(v, key + "right", "Choice " + tag + "2", 28, sample[i][2])
		_contract(v)
		_text(v, key + "second", "Ending " + tag + "2", 200, sample[i][3])


func _build_trail() -> void:
	_trail_toggle = _toggle(_pages[4],"Leave a clue in two places after the ending")
	_trail_box = _column(_pages[4])
	_label(_trail_box, "After the ending   /   Find both countries in order for +4 DNA", 17, P.color("key"))
	var trail := _row(_trail_box)
	var sample := [
		["The left luggage office", "Find a station in Paris.", "A porter hands you the lost ticket. Its destination is Rome."],
		["Platform zero", "Trace the ticket to Rome.", "The same porter hands you your suitcase."]
	]
	for i in range(2):
		var v := _column(trail)
		var key := "trail_%d_" % i
		_select(v, key + "region_id", "Country " + str(i + 1), {})
		_text(v, key + "clue", "Map clue", 134, sample[i][1])
		_text(v, key + "title", "Evidence title", 36, sample[i][0])
		_text(v, key + "text", "What the player finds", 180, sample[i][2])


func _row(parent: Control = null) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	(parent if parent != null else self).add_child(row)
	return row


func _column(parent: Control) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(v)
	return v


func _label(parent: Control, t: String, sz: int, tint: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_override("font", P.font("strong"))
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", tint)
	parent.add_child(l)
	return l


func _text(parent: Control, key: String, caption: String, limit: int, initial: String) -> void:
	var v := _column(parent)
	if limit > 100:
		var top := _row(v)
		_labels[key] = _label(top, caption, 14, P.color("muted"))
		var count := _label(top, "", 12, P.color("muted"))
		count.size_flags_horizontal = Control.SIZE_SHRINK_END
		count.custom_minimum_size.x = 76
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		var article := TextEdit.new()
		article.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
		article.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		article.custom_minimum_size.y = 66
		article.add_theme_font_size_override("font_size", 15)
		article.add_theme_font_override("font", P.font("body"))
		article.text = initial
		article.placeholder_text = caption
		article.gui_input.connect(_editor_key.bind(article))
		article.text_changed.connect(_count_text.bind(article, count, limit))
		_ink(article)
		v.add_child(article)
		_count_text(article, count, limit)
		_fields[key] = article
		return
	_labels[key] = _label(v, caption, 14, P.color("muted"))
	var box := LineEdit.new()
	box.max_length = limit
	box.text = initial
	box.custom_minimum_size.y = 34
	box.add_theme_font_size_override("font_size", 15)
	_ink(box)
	v.add_child(box)
	_fields[key] = box


func _count_text(article: TextEdit, label: Label, limit: int) -> void:
	var n := article.text.strip_edges().length()
	label.text = "%d / %d" % [n, limit]
	label.add_theme_color_override("font_color", P.color("key") if n > limit or n == 0 else P.color("muted"))


func _editor_key(event: InputEvent, article: TextEdit) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_TAB:
		var dest := article.find_prev_valid_focus() if event.shift_pressed else article.find_next_valid_focus()
		if dest:
			article.accept_event()
			dest.grab_focus()


func _select(parent: Control, key: String, caption: String, items: Dictionary) -> OptionButton:
	var v := _column(parent)
	_label(v, caption, 14, P.color("muted"))
	var choice := _picker(v,items)
	_fields[key] = choice
	return choice


func _choose(key: String, id: String) -> void:
	var box: OptionButton = _fields[key]
	for i in range(box.item_count):
		if box.get_item_metadata(i) == id:
			box.select(i)
			return


func _countries() -> void:
	var era: OptionButton = _fields.era
	var names: Dictionary = Code.countries(era.get_selected_metadata())
	var ids := names.keys()
	ids.sort_custom(func(a, b): return names[a] < names[b])
	for key in ["starting_region_id", "trail_0_region_id", "trail_1_region_id"]:
		var box: OptionButton = _fields[key]
		var old := str(box.get_selected_metadata()) if box.item_count > 0 else ""
		box.clear()
		for id in ids:
			box.add_item(names[id])
			box.set_item_metadata(box.item_count - 1, id)
		_choose(key, old)


func _invalidate() -> void:
	_preview = {}
	_save_preview.disabled = true
	_copy_preview.disabled = true
	_play_preview.disabled = true
	_edit_preview.disabled = true
	_status.text = "Check this code to see its starting position."
	_status.add_theme_color_override("font_color",P.color("soft"))
	_feedback.hide()


func _refresh_recent() -> void:
	_recent.clear()
	_recent.add_item("Saved challenges")
	var saved: Variant = GameState.career.get("community_codes",[])
	if not saved is Array:
		return
	for row in saved:
		if not row is Dictionary or not row.get("code") is String:
			continue
		var suffix := str(row.get("edition",""))
		_recent.add_item(str(row.get("title","Unnamed")) + (("    /    " + suffix) if suffix != "" else ""))
		_recent.set_item_metadata(_recent.item_count - 1,row.code)


func _recent_selected(i: int) -> void:
	if i > 0:
		_source.text = _recent.get_item_metadata(i)
		_load_source()


func _load_source() -> void:
	_invalidate()
	var result := Code.decode(_source.text)
	if not result.ok:
		_status.text = result.error
		_status.add_theme_color_override("font_color",P.color("key"))
		return
	_preview = result.cfg
	_save_preview.disabled = false
	_copy_preview.disabled = false
	_play_preview.disabled = false
	_edit_preview.disabled = false
	var raw := Code.description(_preview)
	var origin := str(Code.countries(raw.era)[raw.starting_region_id])
	var title := str(raw.get("title",Cases.listing(raw.story_id).get("title",raw.strain_name)))
	var diff := str(SimData.get_shared().balance.difficulties[raw.difficulty_id].name)
	_status.text = "%s    /    %s   ·   %s   ·   %s   ·   %s   ·   Seed %s" % [title,ERA_NAMES[raw.era],origin,str(raw.archetype_id).capitalize(),diff,raw.seed]
	_status.text += "   ·   Field services" if raw.civic else "   ·   No field services"
	if not raw.modifier_ids.is_empty():
		var names := []
		for id in raw.modifier_ids:
			names.append(str(SimData.get_shared().modifier_by_id[id].name))
		_status.text += "   ·   " + ", ".join(names)
	if raw.story_id=="community":
		_edit_preview.text = "Edit a copy"
		_status.text += "    ·    4 endings" if raw.has("branches") else "    ·    2 endings"
		if raw.has("trail"):
			_status.text += " + map clues"
	else:
		_edit_preview.text = "Use world only"
		_status.text += "\nUse this starting position for your own writing. The original case stays separate."
	if raw.story_id=="night_shift_alt":
		_status.text += " An imported handover does not grant the original discovery."


func _controls() -> Dictionary:
	var draft := {"fields":{}, "terms":[], "days":[], "branch":_branch_toggle.button_pressed,
		"trail":_trail_toggle.button_pressed, "service":_service.get_selected_metadata(),
		"modifiers":_imported_modifiers.duplicate(), "cases":_has_cases}
	for key in _fields:
		var field = _fields[key]
		draft.fields[key] = field.get_selected_metadata() if field is OptionButton else field.text
	for choice in _terms:
		draft.terms.append(choice.get_selected_metadata())
	for delay in _delays:
		if delay.get_line_edit().has_focus():
			delay.apply()
		draft.days.append(int(delay.value))
	return draft


func _restore_controls(draft: Dictionary) -> void:
	var values: Dictionary = draft.fields
	_choose("era",str(values.get("era","modern")))
	_countries()
	for key in _fields:
		if not values.has(key): continue
		var field = _fields[key]
		if field is OptionButton:
			_choose(key,str(values[key]))
		else:
			field.text = str(values[key])
	for i in _terms.size():
		var id: String = draft.terms[i] if draft.terms.size()>i else Code.DEFAULT_TERMS[i]
		_terms[i].select(maxi(0,CONTRACTS.keys().find(id)))
	for i in 2:
		_delays[i].value = int(draft.days[i]) if draft.days.size()>i else 24
	for i in _service.item_count:
		if _service.get_item_metadata(i) == draft.service:
			_service.select(i)
	_imported_modifiers = draft.get("modifiers",[]).duplicate()
	_has_cases = draft.get("cases",true)
	_borrowed.visible = not _imported_modifiers.is_empty()
	_borrowed.text = "Inherited genes    /    " + ", ".join(_imported_modifiers)
	_branch_toggle.button_pressed = draft.branch
	_trail_toggle.button_pressed = draft.trail
	_format_changed()


func _save_loaded() -> void:
	if not _preview.is_empty() and _remember(_preview):
		_message("Saved on this computer.")


func _copy_loaded() -> void:
	if not _preview.is_empty():
		DisplayServer.clipboard_set(Code.encode(_preview))
		_message("Challenge code copied.")


func _edit_source() -> void:
	if _preview.is_empty(): return
	_undo = _controls()
	_undo_button.show()
	var current := _controls()
	var raw := Code.description(_preview)
	current.service = raw.get("civic_lead","auto") if raw.civic else "off"
	current.modifiers = raw.modifier_ids.duplicate()
	if raw.story_id=="community":
		current.branch = raw.has("branches")
		current.trail = raw.has("trail")
		current.days = raw.get("workshop",{}).get("days",[24,24])
		current.terms = raw.get("workshop",{}).get("terms",Code.DEFAULT_TERMS)
		current.cases = raw.cases
	for key in _fields:
		var parts := str(key).split("_",true,2)
		if parts[0] in ["branches","trail"]:
			if raw.has(parts[0]):
				current.fields[key] = raw[parts[0]][int(parts[1])][parts[2]]
		elif raw.has(key):
			current.fields[key] = str(raw[key])
	_restore_controls(current)
	_show_page(1)
	_message("Working copy opened. Save copy keeps the original challenge.")
	_tabs[1].grab_focus()


func _undo_import() -> void:
	if _undo.is_empty(): return
	_restore_controls(_undo)
	_undo = {}
	_undo_button.hide()
	_show_page(1)
	_tabs[1].grab_focus()


func _store_draft() -> void:
	var draft := _controls()
	if JSON.stringify(draft).length()>32000:
		_message("Reduce the draft to 32,000 characters before saving.",true)
		return
	if _persist("workshop_draft", draft):
		_restore.disabled = false
		_message("Draft saved on this computer. Restore draft opens this exact version.")


func _valid_draft(draft: Variant) -> bool:
	if not draft is Dictionary or not draft.get("fields") is Dictionary or not draft.get("terms") is Array:
		return false
	if not draft.get("days") is Array or not draft.get("modifiers") is Array or not draft.get("branch") is bool or not draft.get("trail") is bool:
		return false
	if draft.get("service") not in ["auto","coast","hall","off"] or not draft.get("cases") is bool:
		return false
	for term in draft.terms:
		if not term is String or not Code.TERMS.has(term):
			return false
	for day in draft.days:
		if typeof(day) not in [TYPE_INT,TYPE_FLOAT] or day<1 or day>90:
			return false
	return true


func _restore_draft() -> void:
	var draft: Variant = GameState.career.get("workshop_draft")
	if not _valid_draft(draft):
		_message("This draft is incomplete. Your current text is unchanged.",true)
		return
	_undo = _controls()
	_undo_button.show()
	_restore_controls(draft)
	_show_page(1)
	_message("Draft restored. Undo import returns to the previous text.")


func _persist(key: String, value: Variant) -> bool:
	var old: Variant = GameState.career.get(key)
	GameState.career[key]=value
	var result: Dictionary = GameState.save_profile()
	if result.ok: return true
	if old == null: GameState.career.erase(key)
	else: GameState.career[key]=old
	_message("Could not save this copy. " + str(result.error),true)
	return false


func _build() -> Dictionary:
	var d := _controls()
	var raw := {"version":1, "story_id":"community", "modifier_ids":d.modifiers,
		"civic":d.service!="off", "cases":d.cases, "workshop":{"terms":d.terms.slice(0,6 if d.branch else 2)}}
	if d.service in ["coast","hall"]: raw["civic_lead"] = d.service
	if d.branch:
		raw["branches"]=[{},{}]
		raw.workshop["days"]=d.days
	if d.trail: raw["trail"]=[{},{}]
	for key in d.fields:
		var value := str(d.fields[key]).strip_edges().replace("\n"," ").replace("\r"," ").replace("\t"," ")
		var parts := str(key).split("_",true,2)
		if parts[0] in ["branches","trail"]:
			if raw.has(parts[0]):
				raw[parts[0]][int(parts[1])][parts[2]]=value
		else:
			raw[key]=value
	return Code.decode(JSON.stringify(raw))


func _read(at: String = "start", elapsed: int = 0, breadcrumb: String = "") -> void:
	P.clear(_proof)
	var result := _build()
	if not result.ok:
		_label(_proof,result.error,16,P.color("key"))
		return
	var cfg: Dictionary = result.cfg
	var script: Dictionary = cfg.story_script
	var story: Dictionary = script.nodes[at]
	var era: String = cfg.era
	var paper := P.col(P.panel(_proof,P.color("paper",era),18,13),6,true)
	var mark := P.color("mark",era)
	var ink := P.color("ink",era)
	var number := "DAY %d    /    %s    /    %s" % [elapsed,ERA_NAMES[era],script.thread]
	P.text(paper,number,"label",14,mark,era,true)
	P.rule(paper,mark,2)
	P.text(paper,story.title,"head",24,ink,era,true)
	P.text(paper,story.text,"body",18,ink,era,true)
	if not breadcrumb.is_empty():
		P.text(paper,breadcrumb,"strong",15,mark,era,true)
	var buttons := P.row(_proof,10)
	if story.has("choices"):
		for i in 2:
			var option: Dictionary = story.choices[i]
			var frame := P.col(buttons,6,true)
			var trail := breadcrumb + ("   /   " if breadcrumb!="" else "") + str(option.label)
			var delay := int(option.get("delay",0))
			var choose := P.button(frame,option.label,_read.bind(option.next,elapsed+delay,trail))
			choose.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			choose.custom_minimum_size.y = 40
			var hint := str(option.detail) + ("   ·   Reply after %d days" % delay if delay else "")
			_label(frame,hint,15,P.color("soft"))
	else:
		if script.has("trail"):
			for evidence in script.trail:
				var page := P.col(buttons,5,true)
				_label(page,evidence.clue,15,P.color("soft"))
				_label(page,"%s    /    %s" % [Code.countries(era)[evidence.region_id],evidence.title],16,P.color("type"))
				_label(page,evidence.text,15,P.color("muted"))
		else:
			_label(buttons,"End of this path.",16,P.color("soft"))
	var back := P.row(_proof)
	var rewind := P.button(back,"Read from the start",_read)
	_label(back,"Rehearsal only. Dates assume immediate answers. Nothing is added to your record.",14,P.color("muted"))
	if at!="start":
		if story.has("choices"):
			(buttons.get_child(0).get_child(0) as Button).grab_focus.call_deferred()
		else:
			rewind.grab_focus.call_deferred()


func _message(value: String, error := false) -> void:
	_feedback.text=value
	_feedback.add_theme_color_override("font_color",P.color("key" if error else "soft"))
	_feedback.show()
	var scope := get_parent()
	while scope != null and not scope is ScrollContainer:
		scope = scope.get_parent()
	if scope != null:
		(scope as ScrollContainer).ensure_control_visible.call_deferred(_feedback)


func _create(action: String) -> void:
	var result := _build()
	if not result.ok:
		_message(str(result.error),true)
		return
	var code := Code.encode(result.cfg)
	var title := str(result.cfg.story_script.title)
	if action=="play":
		_play(result.cfg)
	elif action=="save":
		if _remember(result.cfg):
			_message("Saved in Open    /    " + title)
	else:
		var payload := JSON.stringify(Code.description(result.cfg),"  ") if action=="json" else code
		if payload.length()>Code.LIMIT:
			payload = JSON.stringify(Code.description(result.cfg))
		DisplayServer.clipboard_set(payload)
		_message(("JSON" if action=="json" else "Challenge code")+" copied    /    "+title)


func _remember(cfg: Dictionary = _preview) -> bool:
	var code := Code.encode(cfg)
	if code.is_empty():
		_message("The challenge cannot be shared in this format.",true)
		return false
	var saved: Variant = GameState.career.get("community_codes",[])
	if not saved is Array: saved=[]
	var list: Array = saved.filter(func(item): return item is Dictionary and item.get("code") != code)
	var title := str(cfg.get("story_script",{}).get("title",Cases.listing(cfg.story_id).get("title",cfg.strain_name)))
	list.push_front({"title":title,"edition":ERA_NAMES[cfg.era],"code":code})
	if not _persist("community_codes",list.slice(0,20)): return false
	_refresh_recent()
	return true


func _launch_preview() -> void:
	if not _preview.is_empty(): _play(_preview)


func _play(cfg: Dictionary) -> void:
	if not _remember(cfg): return
	AudioManager.play_sfx("ui_click")
	GameState.pending_loaded_state = null
	GameState.pending_loaded_ui_state = {}
	GameState.pending_campaign_config = cfg.duplicate(true)
	GameState.career["last_era"] = cfg.era
	GameState.goto_scene("res://src/scenes/GameSession.tscn")
