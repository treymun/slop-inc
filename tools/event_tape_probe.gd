extends Node

## Manual check: the event tape that slides in under the news ticker (EventTapeFeed).
## User args: out_dir, ids (comma list, default every event tape; "history" jumps to each real event of the era;
## "options" shoots the Gameplay options page),
## [scale], era=e1919|e2019|modern.
## Writes evtape_<era>_<id>.png about 2.6 s into each tape. Any tape id works (sy_coughing) for testing the box.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := PackedStringArray()
	var era: String = "modern"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var ids: Array = Array(args[1].split(",")) if args.size() > 1 and args[1] != "all" else Array(EventTapeFeed.IDS)
	if args.size() > 2:
		get_tree().root.content_scale_factor = float(args[2])
	if args.size() > 1 and args[1] == "options":
		# the Gameplay page of Options, where the Event Tapes switch lives
		GameState.career["last_era"] = era
		var mm: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
		add_child(mm)
		await get_tree().create_timer(2.0).timeout
		mm._show_options_modal()
		await get_tree().create_timer(0.5).timeout
		mm._options_modal._select_tab("gameplay")
		await get_tree().create_timer(0.6).timeout
		await _snap(out_dir.path_join("options_gameplay_%s.png" % era))
		print("EVENT_TAPE_PROBE_DONE")
		get_tree().quit()
		return
	GameState.pending_loaded_state = null
	GameState.settings["event_tapes"] = true
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("bra")
	GameState.settings["show_hover_tooltip"] = false
	while gs.engine.state.get_day() < 60:
		gs.engine.step_tick()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(0)
	await get_tree().create_timer(1.0).timeout
	var feed: EventTapeFeed = gs._event_tapes
	if args.size() > 1 and args[1] == "history":
		# jump the calendar to each real event of the era and let GameSession pick it up (ticker headline + tape)
		var hist: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string("res://data/events/history_tapes.json")) as Dictionary).get("tapes", {})
		var bal: Dictionary = gs.sim_data.balance
		var st: SimState = gs.engine.state
		var start_dn: int = EventTapeFeed.day_number(st.start_year if st.start_year > 0 else int(bal.get("start_year", 2028)), int(bal.get("start_month", 3)), int(bal.get("start_day", 14)))
		for hid in hist.keys():
			var p: PackedStringArray = str(hist[hid]["date"]).split("-")
			var off: int = EventTapeFeed.day_number(int(p[0]), int(p[1]), int(p[2])) - start_dn
			if off <= 0 or off > 2100 or not EventTapeFeed.has_event_tape(str(hid)):
				continue
			st.tick = off * 6
			gs._history_day = -1
			feed._since = 999.0
			gs._check_history_tapes()
			gs._refresh_hud()
			await get_tree().create_timer(EventTapeFeed.DELAY + 2.6).timeout
			await _snap(out_dir.path_join("evtape_%s_%s.png" % [era, hid]))
			feed._switch_off(true)
			await get_tree().process_frame
		print("EVENT_TAPE_PROBE_DONE")
		get_tree().quit()
		return
	for id in ids:
		var ev_id: String = str(id)
		if not EventTapeFeed.has_event_tape(ev_id):
			print("no tape for ", ev_id, " in ", era)
			continue
		(gs.engine.state.flavor.get("ev_tapes", {}) as Dictionary).erase(ev_id)
		feed._since = 999.0
		feed.trigger(ev_id, "The Democratic Republic of the Congo shuts its borders" if ev_id == "ev_lockdown" else "First case abroad  ·  Brazil")
		await get_tree().create_timer(EventTapeFeed.DELAY + 2.6).timeout
		await _snap(out_dir.path_join("evtape_%s_%s.png" % [era, ev_id]))
		feed._switch_off(true)
		await get_tree().process_frame
	print("EVENT_TAPE_PROBE_DONE")
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
