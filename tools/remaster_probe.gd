extends Node
## Requires a dedicated test profile. Run under a temporary APPDATA, with SLOP_FIXTURE=1.
## Add an output folder after -- to capture views. Does not depend on screenshots to pass.
const SCENE = preload("res://src/scenes/GameSession.tscn")
const SETUP = preload("res://src/scenes/CampaignSetup.tscn")
var _failed := false
var _dest := ""

func check(ok: bool, detail: String) -> void:
	if not ok:
		_failed = true
		push_error(detail)
	else:
		print("OK ",detail)

func idle(count: int=3) -> void:
	for i in count: await get_tree().process_frame

func snap(id: String) -> void:
	if _dest.is_empty() or DisplayServer.get_name() == "headless": return
	await get_tree().create_timer(.45).timeout
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d: img.linear_to_srgb()
	img.save_jpg(_dest.path_join(id+".jpg"),.94)

func press_key(screen: Control, code: Key, shift: bool = false) -> void:
	var ev := InputEventKey.new()
	ev.keycode = code
	ev.shift_pressed = shift
	ev.pressed = true
	screen._input(ev)

func _ready() -> void:
	if OS.get_environment("SLOP_FIXTURE") != "1":
		push_error("An isolated test profile is required")
		get_tree().quit(2)
		return
	get_tree().create_timer(100.).timeout.connect(func(): get_tree().quit(2))
	var args := OS.get_cmdline_user_args()
	if not args.is_empty(): _dest = args[0]
	if args.size() > 1: get_tree().root.content_scale_factor = float(args[1])
	if "reduced" in args:
		GameState.settings["reduced_motion"] = true
		GameState.settings["reduce_flashing"] = true
	GameState.suppress_era_intro = true
	GameState.settings["cinematics"] = false
	GameState.settings["event_tapes"] = false
	GameState.settings["symptom_tapes"] = true
	GameState.pending_campaign_config = {
		"era":"modern", "seed": 92733, "story_id":"night_shift", "archetype_id":"revenant",
		"strain_name":"Nightfall","difficulty_id":"standard","modifier_ids":["cat_metabolic"],
		"skip_origin_picker":true, "starting_region_id":"deu", "return_from_map":true
	}
	var setup := SETUP.instantiate()
	add_child(setup)
	await idle()
	check(setup._seed_edit.text == "92733" and setup._name_edit.text == "Nightfall" and setup.selected_archetype == "revenant", "setup survives map return")
	await snap("setup-return")
	setup.queue_free()
	await idle()
	var g := SCENE.instantiate()
	add_child(g)
	g._set_speed(4)
	await idle(10)
	check(g._stories.visible,"fast-forward stops at first branch")
	var tick: int = g.engine.state.tick
	await snap("case-opening")
	check(tick == g.engine.state.tick,"clock frozen while choosing")
	g._save_autosave()
	var id: String = g.engine.state.flavor.archive.id
	g.queue_free()
	await idle()
	var loaded: Dictionary = GameState.library.open_run(id)
	check(loaded.ok,"autosave survives cold scene start")
	GameState.pending_loaded_state = loaded.sim_state
	GameState.pending_loaded_ui_state = loaded.ui_state
	g = SCENE.instantiate()
	add_child(g)
	await idle()
	check(g.speed_index == 0 and g._stories.visible and g.engine.state.tick == tick,"resume paused at same unanswered decision")
	g._stories._pick(0)
	if g._stories.visible: g._stories._pick(1)
	if g._stories.visible: g._stories._close()
	await idle()
	var st: SimState = g.engine.state
	g._set_speed(0)
	for tape in EventTapeFeed.IDS:
		g._event_tapes.trigger(tape,"Arrivals" if tape == "ev_spread" else tape)
	var footage: Dictionary = st.flavor.get("footage",{})
	check(footage.size()==EventTapeFeed.IDS.size() and g._event_tapes._queue.is_empty(),"autoplay off still retains every event clip")
	GameState.settings["event_tapes"] = true
	g._event_tapes.trigger("ev_spread","Arrivals")
	g._event_tapes._process(2.0)
	check(g._event_tapes.is_playing() and st.flavor.ev_tapes.has("ev_spread"),"autoplay starts an archived clip")
	g._event_tapes._switch_off(true)
	g._event_tapes.trigger("ev_spread","Arrivals")
	check(g._event_tapes._queue.is_empty(),"played clips do not autoplay twice")
	g._desk.open_report(st,footage.ev_spread)
	await idle()
	check(g._desk.visible and g._desk._monitor.visible,"original date and footage open from report")
	await snap("desk")
	g._desk._toggle_clips()
	check(g._desk._rows.size()>=EventTapeFeed.IDS.size(),"all clips remain reachable")
	g._desk._watch_news()
	await idle()
	check(g._desk._channel.visible and g._reading(),"broadcast keeps the world paused")
	await snap("channel")
	g._desk._channel.dismiss()
	check(g._desk._frame.visible and g._desk._monitor.visible,"broadcast returns to source story")
	g._desk.dismiss()
	g.stats_overlay.open(st)
	await idle()
	var before: int = g.stats_overlay._region_list.get_child_count()
	g.stats_overlay._filter_regions("qzzzx")
	check(g.stats_overlay._no_match.visible,"search no-match state")
	g.stats_overlay._filter_regions("ger")
	check(g.stats_overlay._region_list.get_child_count()==before and not g.stats_overlay._no_match.visible, "country filtering does not rebuild controls")
	g.stats_overlay.close()
	g.evolution_screen.open(g.engine)
	check(g.evolution_screen.current_tab=="undeath","Revenant opens its own trait tree")
	press_key(g.evolution_screen, KEY_3)
	check(g.evolution_screen.current_tab == "symptoms", "number key switches trait tree")
	var start_id: String = g.evolution_screen.selected_node_id
	for key in [KEY_RIGHT, KEY_LEFT, KEY_DOWN, KEY_UP]:
		press_key(g.evolution_screen,key)
		if g.evolution_screen.selected_node_id != start_id: break
	check(g.evolution_screen.selected_node_id != start_id, "arrows traverse the visible graph")
	g.evolution_screen._on_node_selected("sy_coughing")
	press_key(g.evolution_screen,KEY_ENTER)
	check(st.owned_upgrades.has("sy_coughing"),"keyboard purchases selected trait")
	press_key(g.evolution_screen,KEY_ENTER,true)
	check(not st.owned_upgrades.has("sy_coughing"),"keyboard removes selected trait")
	press_key(g.evolution_screen,KEY_TAB,true)
	check(g.evolution_screen.current_tab == "transmission","backwards tab navigation")
	press_key(g.evolution_screen,KEY_TAB)
	await idle()
	g.evolution_screen._on_node_hovered("sy_coughing")
	await get_tree().create_timer(.35).timeout
	var tape: TapeMonitor = g.evolution_screen._tape
	check(tape.is_visible_in_tree() and tape._vp.stream != null and tape._tape_id=="sy_coughing","hover loads the correct tape after rapid navigation")
	await snap("hover")
	g.evolution_screen._select_tab("disease")
	check(not tape.visible and not tape._vp.is_playing(), "leaving the graph stops playback")
	await snap("optics")
	g.evolution_screen.close()
	g.map_view.selected_region_id = "deu"
	g.map_view.region_selected.emit("deu")
	check(g.country_inspector.visible and g.country_inspector.current_region_id=="deu", "selecting a country opens its inspector")
	await snap("country")
	g.country_inspector.closed.emit()
	check(not g.country_inspector.visible and g.map_view.selected_region_id=="","closing a country restores global totals")
	st.mp = 100
	g._on_active_ability_pressed()
	g._refresh_hud()
	check(st.uprising_ticks>0 and g._btn_ability.text.begins_with("UPRISING") and g._ability_timer_bar != null, "Uprising duration is shown in the HUD")
	g._toggle_pause_modal()
	await snap("pause")
	g._show_journal()
	await snap("case-file")
	g._stories._close()
	g._save_autosave()
	var stored: Dictionary = GameState.library.open_run(id)
	check(stored.ok and stored.sim_state.flavor.get("footage",{}).size()==footage.size(), "footage survives save round-trip")
	g.queue_free()
	await idle(5)
	print("REMASTER ", "FAIL" if _failed else "PASS")
	get_tree().quit(1 if _failed else 0)
