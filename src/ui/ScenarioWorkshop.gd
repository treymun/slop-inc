extends VBoxContainer

const Code = preload("res://src/sim/ChallengeCode.gd")
var _fields := {}
var _source: TextEdit
var _status: Label
var _recent: OptionButton
var _preview: Dictionary = {}
var _play_preview: Button
var _branch_toggle: CheckBox
var _trail_toggle: CheckBox
var _branch_box: VBoxContainer
var _trail_box: VBoxContainer
var _labels := {}
var _feedback: Label
var _imported_modifiers: Array = []


func _ready() -> void:
	add_theme_constant_override("separation", 10)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var bar := _row()
	_label(bar, "Play a challenge", 20, ThemeFactory.COL_BONE)
	_recent = OptionButton.new()
	_recent.fit_to_longest_item = false
	_recent.custom_minimum_size = Vector2(255, 34)
	_recent.item_selected.connect(_recent_selected)
	bar.add_child(_recent)
	_refresh_recent()
	var tools := _row()
	_source = TextEdit.new()
	_source.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_source.placeholder_text = "Paste a SLOP1 code or challenge JSON"
	_source.custom_minimum_size.y = 62
	_source.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_source.text_changed.connect(_invalidate)
	_source.gui_input.connect(_editor_key.bind(_source))
	tools.add_child(_source)
	_button(tools, "LOAD", _load_source)
	_play_preview = _button(tools, "PLAY LOADED", _launch_preview)
	_play_preview.disabled = true
	_status = _label(self, "Load a challenge to check the start before playing.", 15, ThemeFactory.COL_CYAN)
	add_child(ThemeFactory.make_divider())
	var format := _row()
	_label(format, "Write your scenario", 20, ThemeFactory.COL_BONE)
	_branch_toggle = _toggle(format, "SECOND CHOICE   /   4 ENDINGS")
	_trail_toggle = _toggle(format, "MAP CLUES")
	var data := SimData.get_shared()
	var line := _row()
	_text(line, "title", "Title", 40, "The Last Train")
	_text(line, "thread", "Correspondent", 28, "Robin Bell")
	_text(line, "strain_name", "Strain name", 96, "Night Express")
	_text(line, "seed", "Seed", 20, "140319")
	var settings := _row()
	var eras := {"e1919": "1919", "e2019": "2019", "modern": "Today"}
	var era := _select(settings, "era", "Era", eras)
	era.item_selected.connect(func(_i): _countries())
	_select(settings, "starting_region_id", "Origin", {})
	var arch := {}
	for item in data.archetypes:
		arch[item.id] = item.name
	_select(settings, "archetype_id", "Pathogen", arch)
	var difficulties := {}
	for item in data.balance.difficulties.values():
		difficulties[item.id] = item.name
	_select(settings, "difficulty_id", "Difficulty", difficulties)
	_choose("era", "modern")
	_choose("difficulty_id", "standard")
	_text(self, "prompt", "Opening dispatch", 220, "The last train has arrived with every seat empty. One suitcase is still warm.")
	var paths := _row()
	var a := _column(paths)
	var b := _column(paths)
	_text(a, "left", "Choice A    /    +3 DNA now", 28, "Open the case")
	_text(b, "right", "Choice B    /    +6 DNA for 3 tokens in 30 days", 28, "Board the train")
	_text(a, "first", "Ending A", 200, "A tiny train circles the lining, right on time.")
	_text(b, "second", "Ending B", 200, "Everyone you know is waiting in the next carriage.")
	_build_branches()
	_build_trail()
	_countries()
	_choose("starting_region_id", "gbr")
	_choose("trail_0_region_id", "fra")
	_choose("trail_1_region_id", "ita")
	_format_changed()
	var actions := _row()
	_button(actions, "SAVE", _create.bind("save"))
	_button(actions, "COPY CODE", _create.bind("code"))
	_button(actions, "COPY JSON", _create.bind("json"))
	_button(actions, "PLAY YOUR STORY", _create.bind("play"), true)
	_feedback = _label(self, "", 15, ThemeFactory.COL_CYAN)
	_feedback.hide()
	_label(self, "Your 20 most recent challenges stay on this computer. Share a code to give someone the same opening, seed and choices.", 14, ThemeFactory.COL_TEXT_MUTED)


func _toggle(parent: Control, t: String) -> CheckBox:
	var toggle := CheckBox.new()
	toggle.text = t
	toggle.add_theme_font_override("font", ThemeFactory.font_body_semi())
	toggle.add_theme_font_size_override("font_size", 14)
	toggle.toggled.connect(func(_on): _format_changed())
	parent.add_child(toggle)
	return toggle


func _format_changed() -> void:
	var extended := _branch_toggle.button_pressed
	_branch_box.visible = extended
	_trail_box.visible = _trail_toggle.button_pressed
	_labels.first.text = "Day 24 after A    /    Second dispatch" if extended else "Ending A"
	_labels.second.text = "Day 24 after B    /    Second dispatch" if extended else "Ending B"
	if is_instance_valid(_feedback):
		_feedback.hide()


func _build_branches() -> void:
	_branch_box = _column(self)
	var sample := [
		["Lift the engine", "The passengers in the tiny windows point up at you.", "Check its clock", "It stops when the station clock starts."],
		["Ask for a ticket", "Their tickets are for the day you were born.", "Pull the brake", "The train stops in front of your childhood home."]
	]
	var headers := _row(_branch_box)
	_label(headers, "After A", 17, ThemeFactory.COL_AMBER)
	_label(headers, "After B", 17, ThemeFactory.COL_AMBER)
	var follow := _row(_branch_box)
	for i in range(2):
		var v := _column(follow)
		var tag := "A" if i == 0 else "B"
		var key := "branches_%d_" % i
		_text(v, key + "left", tag + "1    /    +2 DNA now", 28, sample[i][0])
		_text(v, key + "first", "Ending " + tag + "1", 200, sample[i][1])
		_text(v, key + "right", tag + "2    /    +5 DNA after 12 days", 28, sample[i][2])
		_text(v, key + "second", "Ending " + tag + "2", 200, sample[i][3])


func _build_trail() -> void:
	_trail_box = _column(self)
	_label(_trail_box, "After the ending   /   Find both countries in order for +4 DNA", 17, ThemeFactory.COL_AMBER)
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
	l.add_theme_font_override("font", ThemeFactory.font_body_semi())
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", tint)
	parent.add_child(l)
	return l


func _text(parent: Control, key: String, caption: String, limit: int, initial: String) -> void:
	var v := _column(parent)
	if limit > 100:
		var top := _row(v)
		_labels[key] = _label(top, caption, 14, ThemeFactory.COL_TEXT_MUTED)
		var count := _label(top, "", 12, ThemeFactory.COL_TEXT_MUTED)
		count.size_flags_horizontal = Control.SIZE_SHRINK_END
		count.custom_minimum_size.x = 76
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		var article := TextEdit.new()
		article.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
		article.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		article.custom_minimum_size.y = 66
		article.add_theme_font_size_override("font_size", 15)
		article.add_theme_font_override("font", ThemeFactory.font_body())
		article.text = initial
		article.placeholder_text = caption
		article.gui_input.connect(_editor_key.bind(article))
		article.text_changed.connect(_count_text.bind(article, count, limit))
		v.add_child(article)
		_count_text(article, count, limit)
		_fields[key] = article
		return
	_labels[key] = _label(v, caption, 14, ThemeFactory.COL_TEXT_MUTED)
	var box := LineEdit.new()
	box.max_length = limit
	box.text = initial
	box.custom_minimum_size.y = 34
	box.add_theme_font_size_override("font_size", 15)
	v.add_child(box)
	_fields[key] = box


func _count_text(article: TextEdit, label: Label, limit: int) -> void:
	var n := article.text.strip_edges().length()
	label.text = "%d / %d" % [n, limit]
	label.add_theme_color_override("font_color", ThemeFactory.COL_AMBER if n > limit or n == 0 else ThemeFactory.COL_TEXT_MUTED)


func _editor_key(event: InputEvent, article: TextEdit) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_TAB:
		var dest := article.find_prev_valid_focus() if event.shift_pressed else article.find_next_valid_focus()
		if dest:
			article.accept_event()
			dest.grab_focus()


func _button(parent: Control, t: String, fn: Callable, primary := false) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size.y = 38
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if primary:
		ThemeFactory.style_accent_button(b, ThemeFactory.COL_CRIMSON, 15)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		ThemeFactory.style_ghost_button(b, 14)
	b.pressed.connect(fn)
	parent.add_child(b)
	return b


func _select(parent: Control, key: String, caption: String, items: Dictionary) -> OptionButton:
	var v := _column(parent)
	_label(v, caption, 14, ThemeFactory.COL_TEXT_MUTED)
	var choice := OptionButton.new()
	choice.fit_to_longest_item = false
	choice.custom_minimum_size.y = 36
	choice.add_theme_font_size_override("font_size", 15)
	for id in items:
		choice.add_item(items[id])
		choice.set_item_metadata(choice.item_count - 1, id)
	v.add_child(choice)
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
	_preview.clear()
	_play_preview.disabled = true
	_status.text = "Load to check this challenge."
	_status.add_theme_color_override("font_color", ThemeFactory.COL_CYAN)
	_feedback.hide()


func _refresh_recent() -> void:
	_recent.clear()
	_recent.add_item("Saved challenges")
	for item in GameState.career.get("community_codes", []):
		_recent.add_item(str(item.title))
		_recent.set_item_metadata(_recent.item_count - 1, str(item.code))


func _recent_selected(i: int) -> void:
	if i > 0:
		_source.text = _recent.get_item_metadata(i)
		_load_source()


func _load_source() -> void:
	_invalidate()
	var result := Code.decode(_source.text)
	if not result.ok:
		_status.text = result.error
		_status.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		return
	_preview = result.cfg
	_play_preview.disabled = false
	var raw := Code.description(_preview)
	var origin := str(Code.countries(raw.era)[raw.starting_region_id])
	var title := str(raw.get("title", raw.strain_name))
	var era_name := {"e1919": "1919", "e2019": "2019", "modern": "Today"}
	_status.text = "%s    /    %s    /    %s    /    %s    /    %s    /    Seed %d" % [title, era_name.get(raw.era, raw.era), origin, str(raw.archetype_id).capitalize(), SimData.get_shared().balance.difficulties[raw.difficulty_id].name, int(raw.seed)]
	if not raw.modifier_ids.is_empty():
		var genes: Array[String] = []
		for id in raw.modifier_ids:
			genes.append(str(SimData.get_shared().modifier_by_id[id].name))
		_status.text += "    /    " + ", ".join(genes)
	if raw.story_id == "community":
		_branch_toggle.button_pressed = raw.has("branches")
		_trail_toggle.button_pressed = raw.has("trail")
		_format_changed()
		_imported_modifiers = raw.get("modifier_ids", []).duplicate()
		_choose("era", raw.era)
		_countries()
		for key in _fields:
			var parts := str(key).split("_", true, 2)
			var value: String
			if parts[0] in ["branches", "trail"]:
				if not raw.has(parts[0]):
					continue
				value = str(raw[parts[0]][int(parts[1])][parts[2]])
			else:
				value = str(raw[key])
			if _fields[key] is OptionButton:
				_choose(key, value)
			else:
				_fields[key].text = value
		_status.text += "    ·    4 endings" if raw.has("branches") else "    ·    2 endings"
		if raw.has("trail"):
			_status.text += " + map clues"


func _message(t: String, error: bool = false) -> void:
	_feedback.text = t
	_feedback.add_theme_color_override("font_color", ThemeFactory.COL_AMBER if error else ThemeFactory.COL_CYAN)
	_feedback.show()
	var scope := get_parent()
	while scope != null and not scope is ScrollContainer:
		scope = scope.get_parent()
	if scope != null:
		(scope as ScrollContainer).ensure_control_visible.call_deferred(_feedback)


func _create(action: String) -> void:
	var raw := {"version": 1, "story_id": "community", "modifier_ids": _imported_modifiers}
	if _branch_toggle.button_pressed:
		raw["branches"] = [{}, {}]
	if _trail_toggle.button_pressed:
		raw["trail"] = [{}, {}]
	for key in _fields:
		var field = _fields[key]
		var value: String = field.get_selected_metadata() if field is OptionButton else field.text.strip_edges()
		if field is TextEdit:
			value = value.replace("\n", " ").replace("\t", " ")
		var parts := str(key).split("_", true, 2)
		if parts[0] in ["branches", "trail"]:
			if raw.has(parts[0]):
				raw[parts[0]][int(parts[1])][parts[2]] = value
		else:
			raw[key] = value
	if not raw.seed.is_valid_int() or str(int(raw.seed)) != raw.seed:
		_message("Use a whole number for the seed.", true)
		return
	var result := Code.decode(JSON.stringify(raw))
	if not result.ok:
		_message(str(result.error), true)
		return
	var code := Code.encode(result.cfg)
	_source.text = JSON.stringify(raw, "  ") if action == "json" else code
	_load_source()
	if action == "play":
		_launch_preview()
	elif action == "save":
		_remember()
		_message("Saved locally   /   " + str(raw.title))
	else:
		DisplayServer.clipboard_set(_source.text)
		_message(("JSON" if action == "json" else "Challenge code") + " copied   /   " + str(raw.title))


func _remember() -> void:
	var code := Code.encode(_preview)
	var saved: Array = GameState.career.get("community_codes", [])
	saved = saved.filter(func(item): return item.code != code)
	var title := str(_preview.get("story_script", {}).get("title", _preview.strain_name))
	saved.push_front({"title": title, "code": code})
	GameState.career.community_codes = saved.slice(0, 20)
	GameState.save_profile()
	_refresh_recent()


func _launch_preview() -> void:
	if _preview.is_empty():
		return
	_remember()
	AudioManager.play_sfx("ui_click")
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = _preview.duplicate(true)
	GameState.career["last_era"] = _preview.era
	GameState.goto_scene("res://src/scenes/GameSession.tscn")
