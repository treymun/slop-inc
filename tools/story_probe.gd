extends SceneTree

## Test real menu, editor and media presentation from an isolated APPDATA directory.
## --headless --script res://tools/story_probe.gd -- isolated
var _failed := false


func _initialize() -> void:
	_run.call_deferred()


func _check(b: bool, report: String) -> void:
	if not b:
		_failed = true
		push_error(report)


func _tap(key: Key) -> void:
	for held in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.pressed = held
		root.push_input(ev)
		await process_frame


func _shot(key: String) -> void:
	for x in 5:
		await process_frame
	if DisplayServer.get_name() == "headless":
		return
	for frame in 5:
		await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if root.use_hdr_2d:
		img.linear_to_srgb()
	var path := OS.get_environment("APPDATA").path_join("story-" + key + ".jpg")
	img.save_jpg(path, 0.92)
	print(path)


func _run() -> void:
	if not "isolated" in OS.get_cmdline_user_args() or OS.get_environment("APPDATA").get_file() != "story-test":
		push_error("Set APPDATA to a scratch folder called story-test and pass -- isolated.")
		quit(2)
		return
	var gs = root.get_node("GameState")
	gs.settings.master_volume = 0.0
	gs.settings.reduced_motion = true
	gs.career.erase("story_endings")
	gs.suppress_era_intro = true
	root.content_scale_factor = 1.30
	var menu = load("res://src/scenes/MainMenu.tscn").instantiate()
	root.add_child(menu)
	await _shot("menu")
	menu._show_scenarios_modal()
	await _shot("original")
	var stories: Array = menu._original_scenarios()
	_check(stories.size() == 8, "Expected eight unlocked starts")
	for p in stories:
		var c: Dictionary = p.cfg
		var code = load("res://src/sim/ChallengeCode.gd")
		_check(code.decode(code.encode(c)).ok, "No challenge code for " + p.title)
	var first: Dictionary = stories[0].cfg
	menu._show_scenarios_modal("community")
	await _shot("workshop")
	var editor = menu._modal_content.get_child(-1).get_child(0)
	editor._fields.prompt.grab_focus()
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == editor._fields.left, "Tab trapped inside a dispatch")
	var saved_title = editor._fields.title.text
	editor._fields.title.text = "Draft retained"
	menu._fill_scenarios(editor.get_parent(), "original")
	menu._fill_scenarios(editor.get_parent(), "community")
	_check(editor.visible and editor._fields.title.text == "Draft retained", "Switching tabs lost the draft")
	editor._fields.title.text = saved_title
	editor._create("save")
	_check(editor._preview.story_id == "community", "Workshop did not build a community story")
	editor._load_source()
	_check(not editor._play_preview.disabled, "Saved challenge invalid")
	var simple := str(editor._source.text)
	editor._branch_toggle.button_pressed = true
	editor._trail_toggle.button_pressed = true
	editor._fields.branches_1_second.text = "A special issue of tomorrow's paper is waiting."
	editor._create("save")
	var extended := str(editor._source.text)
	_check(extended != simple and editor._preview.story_script.nodes.size() == 7, "Advanced editor did not save four endings")
	editor._source.text = simple
	editor._load_source()
	_check(not editor._branch_toggle.button_pressed and not editor._trail_toggle.button_pressed, "Simple import did not reset optional fields")
	editor._source.text = extended
	editor._load_source()
	_check(editor._fields.branches_1_second.text == "A special issue of tomorrow's paper is waiting.", "Custom ending was lost")
	_check(editor._preview.story_script.trail[1].region_id == "ita", "Map settings were lost")
	var authored: Dictionary = editor._preview.duplicate(true)
	await _shot("editor-top")
	menu._modal_scroll.scroll_vertical = 99999
	await _shot("editor-bottom")
	menu.queue_free()
	await process_frame
	gs.pending_campaign_config = first
	var session = load("res://src/scenes/GameSession.tscn").instantiate()
	root.add_child(session)
	await _shot("night")
	var d = session._stories
	_check(d.visible and d._mode == "decision", "Night shift did not appear")
	_check(d._player == null, "Reduced motion started playing a story tape automatically")
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == d._buttons[1], "Tab did not select the next choice")
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == d._buttons[2], "No keyboard control to play reduced-motion footage")
	await _tap(KEY_ENTER)
	_check(d._player != null and root.gui_get_focus_owner() == d._buttons[2], "Opt-in video didn't play or lost focus")
	await _shot("opt-in")
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == d._buttons[0], "Focus escaped a decision")
	d._pick(0)
	await _shot("tv")
	d._pick(1)
	await _shot("badge")
	_check(gs.career.story_endings.has("night_shift/badge"), "2055 not unlocked")
	d._close()
	d.open_journal()
	await _shot("journal")
	d._toggle_watch()
	d._close()
	var points := int(session.engine.state.mp)
	session.map_view.region_selected.emit("aut")
	session.map_view.region_selected.emit("cze")
	_check(session.engine.state.mp == points + 4, "Country selection did not solve both clues")
	var restored := gs.library.open_run(session.engine.state.flavor.archive.id) as Dictionary
	_check(restored.ok and restored.sim_state.flavor.story.trail_index == 2, "Solved case did not autosave")
	_check(restored.sim_state.flavor.story.history.back().text.contains("twenty-nine years"), "Saved case lost the chosen postscript")
	d.open_journal()
	await _shot("case")
	d._close()
	var director = load("res://src/ui/StoryDirector.gd")
	var test_engine := SimEngine.new()
	test_engine.start_new_campaign({"is_tutorial": true})
	var guard = director.new()
	root.add_child(guard)
	guard.configure(test_engine)
	guard.poll()
	guard.open_journal()
	_check(not guard.visible, "Tutorial opened an unavailable story")
	test_engine.start_new_campaign({"seed": 1234})
	guard.open_journal()
	_check(not guard.visible, "No-story save opened an unavailable journal")
	guard.configure(test_engine)
	guard.open_journal()
	_check(guard.visible, "Original campaign did not receive journal support")
	guard._close()
	guard.queue_free()
	director.show_reel(session)
	await _shot("2055")
	var reel = session.get_child(-1)
	reel._next_cut()
	reel._next_cut()
	reel._next_cut()
	session.queue_free()
	await process_frame
	gs.career.tapes_seen = {}
	var archive = load("res://src/ui/TapeArchive.gd").new()
	root.add_child(archive)
	await _shot("empty")
	_check(archive._stop.disabled and archive._idle.visible, "Empty archive offered playback")
	await _tap(KEY_PAGEDOWN)
	_check(archive._scroller.scroll_vertical > 0, "Archive didn't scroll with the keyboard")
	archive._header_buttons[-1].grab_focus()
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == archive._tabs[0], "Empty archive lost focus")
	gs.career.tapes_seen = {"tape:ab_bite": true, "tape:ev_extinction": true}
	archive._rebuild()
	archive._header_buttons[-1].grab_focus()
	await _tap(KEY_TAB)
	_check(root.gui_get_focus_owner() == archive._previous, "Unable to tab to playback controls")
	archive._toggle_filter()
	await process_frame
	archive._toggle_play()
	await _shot("playing")
	_check(archive._now == "ab_bite" and not archive._idle.visible, "Failed to start the first tape")
	archive._step(-1)
	_check(archive._now == "ev_extinction", "Previous tape didn't wrap to last")
	archive._toggle_filter()
	await process_frame
	_check(archive._now == "ev_extinction", "Filtering stopped playback")
	archive._toggle_play()
	_check(archive._now == "" and archive._idle.visible, "Archive didn't eject")
	archive.close()
	await process_frame
	gs.settings.reduced_motion = false
	gs.settings.reduce_flashing = false
	gs.pending_campaign_config = authored
	var authored_session = load("res://src/scenes/GameSession.tscn").instantiate()
	root.add_child(authored_session)
	await _shot("community")
	var viewer = authored_session._stories
	_check(viewer._player != null, "Story tape did not autoplay with normal settings")
	var before := viewer._node.duplicate(true) as Dictionary
	viewer._node.title = "Wide words, wider letters. ".repeat(2).left(40)
	viewer._node.text = "A special edition of tomorrow's paper is waiting. ".repeat(6).left(220)
	viewer._node.choices[1].label = "W".repeat(28)
	viewer._render()
	await _shot("long")
	viewer._node.merge(before, true)
	viewer._render()
	viewer._pick(1)
	var story_engine: SimEngine = authored_session.engine
	for i in range(144):
		story_engine.step_tick()
	viewer.poll()
	await _shot("community-followup")
	viewer._pick(1)
	_check(viewer._node.text == "A special issue of tomorrow's paper is waiting.", "Editor did not launch the chosen branch")
	viewer._close()
	authored_session.map_view.region_selected.emit("fra")
	authored_session.map_view.region_selected.emit("ita")
	_check(story_engine.state.flavor.story.trail_index == 2, "Custom trail did not complete")
	var reloaded: Dictionary = gs.library.open_run(story_engine.state.flavor.archive.id)
	_check(reloaded.ok, "Missing saved community campaign")
	var saved: SimState = reloaded.sim_state
	saved.event_log.clear()
	var reports: Array = gs.library.reports_for(saved)
	for entry in saved.flavor.story.history:
		_check(entry in reports, "Lost a saved dispatch after clearing live headlines")
	var desk = authored_session._desk
	desk.open_report(saved)
	if desk.get("_all") is Array:
		for entry in saved.flavor.story.history:
			_check(entry in desk._all, "Bulletin missing " + entry.id)
	desk.dismiss()
	_check(gs.library.turning_points(saved)[2].kind == "ending", "Replay did not retain community ending")
	authored_session.queue_free()
	await process_frame
	for era in ["e1919", "e2019", "modern"]:
		var world := SimEngine.new()
		world.start_new_campaign({"story_id": "world", "era": era})
		var view = director.new()
		root.add_child(view)
		view.configure(world)
		for day in [1, 50, 100, 105, 230]:
			world.state.tick = day * 6
			SimFlavor.Stories.day(world)
			view.poll()
			if day == 100 or day == 230:
				_check(view.visible and view._mode == "world", "No world bulletin in " + era)
				if day == 230:
					await _shot("wire-" + era)
				view._pick(1)
		view.queue_free()
		await process_frame
	print("Story UI check ", "FAILED" if _failed else "passed")
	quit(1 if _failed else 0)
