extends SceneTree

## Headless integration probe. Real scenes read unique test slots instead of player data.
## godot --headless --path . --script tests/test_archive_ui.gd
const Library := preload("res://src/core/WorldLibrary.gd")
const Stories := preload("res://src/sim/StoryCampaign.gd")
const Challenge := preload("res://src/sim/ChallengeCode.gd")
const CONFIG := {
	"seed": 66613, "story_id": "night_shift", "era": "modern",
	"archetype_id": "revenant", "starting_region_id": "deu", "difficulty_id": "standard",
	"strain_name": "Midnight Dispatch from Berlin 17", "modifier_ids": [], "skip_origin_picker": true,
}
var _failed := false


func _initialize() -> void:
	_run.call_deferred()


func _check(value: bool, message: String) -> void:
	if not value:
		_failed = true
		push_error(message)


func _finish(e: SimEngine, lib: RefCounted, outcome: String) -> void:
	Stories.acknowledge(e.state)
	e.state.tick = 540
	e.state.status = outcome
	e.state.end_tick = e.state.tick
	e.state.final_score = 1300
	e._record_snapshot()
	for i in 19:
		lib.note_news(e.state, {"day": i + 1, "tick": (i + 1) * 6, "title": "Night edition %d" % i,
			"text": "The overnight service to Vienna has left the station.", "kind": "ambient"})
	e.state.flavor["footage"] = {"ev_lockdown": {"tape": "ev_lockdown", "title": "Doors shut", "tick": 60, "day": 10, "text": "Berlin doors shut.", "kind": "alert"}}
	_check(root.get_node("GameState").archive_run(e.state), "Archive the completed world")


func _frame() -> void:
	for frame in 4:
		await process_frame


func _press(key: int = 0, pad: int = -1, button: Button = null) -> void:
	for down in [true, false]:
		var ev: InputEvent
		if button != null:
			ev = InputEventMouseButton.new()
			ev.position = button.get_global_rect().get_center()
			ev.button_index = MOUSE_BUTTON_LEFT
		elif pad >= 0:
			ev = InputEventJoypadButton.new()
			ev.button_index = pad
		else:
			ev = InputEventKey.new()
			ev.keycode = key
		ev.pressed = down
		root.push_input(ev, true)
		await process_frame


func _run() -> void:
	var gs = root.get_node("GameState")
	root.content_scale_factor = 1.30
	var scratch := "user://tests/archive_%d_%d" % [Time.get_ticks_usec(), randi()]
	var lib := Library.new(scratch)
	gs.library = lib
	gs.settings["reduced_motion"] = true
	gs.settings["end_broadcast"] = false
	gs.settings["master_volume"] = 0.0
	var e := SimEngine.new()
	e.start_new_campaign(CONFIG)
	_check(lib.start_run(e.state, CONFIG).ok, "Original slot")
	_check(lib.checkpoint(e.state, "Before Night Shift").ok, "First story checkpoint")
	_check(Stories.decide(e, 0), "First decision")
	_check(lib.checkpoint(e.state, "Before One minute on air").ok, "Second story checkpoint")
	_check(Stories.decide(e, 1), "Second decision")
	var story: Dictionary = e.state.flavor.story
	_check(story.ending_id == "badge", "Story ending")
	_finish(e, lib, "defeat_burnout")
	var source := lib.latest_world()
	_check(source.flavor.archive.papers.size() == 3 and source.flavor.archive.papers[0].off is Vector2, "Printed editions survive the save")
	var challenge := Challenge.decode(Challenge.encode(lib.retry_config(source)))
	_check(challenge.ok and challenge.cfg.seed == CONFIG.seed and challenge.cfg.story_id == CONFIG.story_id, "Challenge code preserves the original setup")
	var first = load("res://src/ui/WorldDossier.gd").new()
	first.state = source
	first.initial_tab = 3
	root.add_child(first)
	await _frame()
	var links := []
	for child in first._stack.find_children("*","Button",true,false):
		if child.text.begins_with("Branch from day "):
			links.append(child)
	_check(links.size() == 1, "First comparison links the original decision without repeating a simultaneous date")
	var prior: Array = source.flavor.archive.bookmarks
	source.flavor.archive.bookmarks = []
	first._show(3)
	await _frame()
	var actions = first._stack.find_children("*","Button",true,false)
	_check(actions.size() == 1 and actions.front().text == "See replay options", "No branch offered in an older edition without a bookmark")
	source.flavor.archive.bookmarks = prior
	first.queue_free()
	await _frame()
	var marker: Dictionary = source.flavor.archive.bookmarks[1]
	var branch := lib.branch(source, marker)
	_check(branch.ok, "Branch load")
	var altered := SimEngine.new()
	altered.load_state(branch.sim_state)
	_check(Stories.pending(altered.state).id == "tv", "Branch opens on original pending choice")
	_check(Stories.decide(altered, 0), "Alternate decision")
	_finish(altered, lib, "victory")
	_check(altered.state.flavor.story.ending_id != "badge" and source.flavor.story.ending_id == "badge", "Alternate endings")
	var distinct := lib.first_difference(source, altered.state)
	_check(distinct.size() == 2 and distinct[0].choice == "Freeze the picture" and distinct[1].choice == "Trigger Uprising", "First changed decision")
	_check(lib.list_runs(true).size() == 2, "Parent and branch available independently")
	var reader = load("res://src/ui/NewsBroadcast.gd").new()
	var paper: Array = reader.prepare_editions(source)
	_check(paper.size() == 3 and paper[1].choice == "Freeze the picture" and paper[2].head == str(story.ending).to_upper(), "Three recorded front pages")
	reader.free()
	var active := SimEngine.new()
	active.start_new_campaign(CONFIG)
	lib.start_run(active.state, CONFIG)
	gs.last_completed_state = source
	gs.viewing_archive = true
	var result = load("res://src/scenes/CampaignResultScreen.tscn").instantiate()
	root.add_child(result)
	await _frame()
	_check(result._btn_card.get_global_rect().end.y <= result.size.y, "Footer stays on screen at 130 percent")
	await _press(0, JOY_BUTTON_RIGHT_SHOULDER)
	_check(not result._playing and result._frame_idx > 0, "Shoulder button seeks and holds replay")
	await _press(KEY_P)
	await _frame()
	var desk = result.get_child(-1)
	_check(desk._papers.size() == 3 and desk._clips.size() >= 3, "Recorded papers and tapes in dossier")
	await _press(0, JOY_BUTTON_DPAD_RIGHT)
	_check(gs.keyboard_nav_active() and desk.is_ancestor_of(root.gui_get_focus_owner()), "D-pad keeps visible focus inside the dossier")
	await _press(KEY_PAGEDOWN)
	_check(desk._issue == 1, "Page key advances the paper")
	await _frame()
	await _press(0, -1, desk._tabs[1])
	await _frame()
	_check(desk._player != null, "Mouse opens footage playback")
	await _press(0, JOY_BUTTON_RIGHT_SHOULDER)
	await _frame()
	_check(desk._current == 2 and desk._player == null, "Controller moves sections and closes the clip")
	await _press(KEY_4)
	await _frame()
	_check(desk._comparison.get_child_count() > 0, "Side-by-side comparison present")
	await _press(KEY_5)
	desk._filter_reports("VIENNA HAS LEFT")
	_check(desk._matches.size() == 19, "Full archive search includes ambient reports past the ticker")
	await _press(KEY_PAGEDOWN)
	_check(desk._page == 1 and desk._older.disabled, "Browse older dispatches")
	desk._play_report(desk._matches[12])
	await _frame()
	_check(desk._channel.visible and not desk._content.visible, "News log opens the player in place")
	await _press(0, JOY_BUTTON_B)
	_check(not desk._channel.visible and desk._content.visible and desk._page == 1, "Controller returns to the same page")
	var reader_id: int = desk.get_instance_id()
	desk._watch()
	await _frame()
	var broadcast = result.get_child(-1)
	await _press(0, JOY_BUTTON_START)
	var time: float = broadcast._t
	broadcast._process(1.0)
	_check(broadcast._paused and broadcast._t == time, "Pause documentary to read")
	await _press(KEY_ESCAPE)
	if is_instance_valid(broadcast): broadcast._process(0.5)
	await _frame()
	desk = result.get_child(-1)
	_check(result._archive_open and desk.visible and desk.get_instance_id() == reader_id and desk._current == 4 and desk._page == 1 and desk._matches.size() == 19, "Exiting the film restores the exact search and page")
	desk._jump(15)
	await _frame()
	_check(not result._archive_open and not result._playing, "Jump returns to paused replay")
	result.queue_free()
	await _frame()
	var menu = load("res://src/scenes/MainMenu.tscn").instantiate()
	root.add_child(menu)
	await _frame()
	menu._show_library(false)
	await _frame()
	_check(menu._resume_id == active.state.flavor.archive.id, "Resume independent active slot")
	menu._on_continue_pressed()
	await _frame()
	_check(menu._modal_layer.direct and menu._modal_layer.issue.text.begins_with("WHEN YOU LEFT"), "Resume recap")
	menu._show_library(true)
	await _frame()
	_check(menu._modal_layer.completed and menu._modal_layer._summary.size() >= 2 and menu._modal_layer._items.get_child_count() >= 4, "Campaign archive shows both finished runs")
	menu._show_library(true, source.flavor.archive.id)
	await _frame()
	var picked := root.gui_get_focus_owner()
	_check(picked is Button and picked.text == "Revisit" and menu._modal_layer.current_id == source.flavor.archive.id, "Restore focus to previously opened archive row")
	gs.career.story_endings = {"night_shift/badge": "A date for the archive"}
	menu._show_tape_archive()
	await _frame()
	var shelf = menu.get_child(-1)
	var reel: Button = null
	for button in shelf.find_children("*", "Button", true, false):
		if button.text.contains("2055") or (button.text == "Sealed reel" and button.tooltip_text.contains("2055")):
			reel = button
	_check(reel != null, "Sealed reel available after finding the badge")
	if reel != null:
		reel.pressed.emit()
		await _frame()
		var viewer = shelf.get_child(-1)
		_check(viewer._mode == "reel", "Sealed 2055 reel opens")
		viewer._next_cut()
		viewer._next_cut()
		viewer._next_cut()
		await _frame()
	shelf.close()
	menu.queue_free()
	await _frame()
	if not _failed:
		for folder in [scratch + "/worlds", scratch + "/checkpoints", scratch]:
			for file in DirAccess.get_files_at(folder):
				DirAccess.remove_absolute(ProjectSettings.globalize_path(folder.path_join(file)))
			DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
		print("Archive, alternate story and post-game UI checks passed.")
	quit(1 if _failed else 0)
