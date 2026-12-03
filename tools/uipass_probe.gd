extends Node

## Manual check for the UI pass (user args: out_dir era=<id>): the frosted Options over the menu globe, the
## animated news ticker, the calendar flip, the frosted pause, photo mode and the era screen transition.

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
	GameState.career["last_era"] = era
	# 1. Options over the main menu
	var mm: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(mm)
	await get_tree().create_timer(2.5).timeout
	mm._show_options_modal()
	await get_tree().create_timer(0.9).timeout
	await _snap(out_dir.path_join("a_menu_options.png"))
	mm.queue_free()
	await get_tree().process_frame
	# 2. In game
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	GameState.settings["show_hover_tooltip"] = false
	gs.engine.state.mp = 300
	for nid in ["tr_air_1", "sy_coughing"]:
		gs.engine.evolve(nid)
	while gs.engine.state.get_day() < 70:
		gs.engine.step_tick()
		if gs.engine.state.tick % 30 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._set_speed(0)
	gs._refresh_hud()
	await get_tree().create_timer(1.5).timeout
	# a fresh long headline, caught mid-animation and settled
	gs._news_text.set_headline(EraStyle.voice("Officials in three countries say the outbreak is under control and ask people not to panic about the long queues outside hospitals."))
	await get_tree().create_timer(0.22).timeout
	await _snap(out_dir.path_join("b_ticker_mid.png"))
	await get_tree().create_timer(1.1).timeout
	await _snap(out_dir.path_join("c_ticker_late.png"))
	await get_tree().create_timer(4.0).timeout
	await _snap(out_dir.path_join("d_ticker_end.png"))
	# calendar flip
	gs._flip_calendar("FEB 28, 2026  ·  WINTER")
	await get_tree().create_timer(0.12).timeout
	await _snap(out_dir.path_join("e_flip_a.png"))
	await get_tree().create_timer(0.25).timeout
	await _snap(out_dir.path_join("f_flip_b.png"))
	# pause over the map
	gs._toggle_pause_modal()
	await get_tree().create_timer(0.8).timeout
	await _snap(out_dir.path_join("g_pause.png"))
	gs._toggle_pause_modal()
	await get_tree().create_timer(0.5).timeout
	# photo mode
	gs._set_photo_mode(true)
	await get_tree().create_timer(0.6).timeout
	await _snap(out_dir.path_join("h_photo.png"))
	await gs._save_photo()
	await get_tree().create_timer(0.5).timeout
	await _snap(out_dir.path_join("i_photo_saved.png"))
	gs._set_photo_mode(false)
	await get_tree().create_timer(0.5).timeout
	# era transition, mid-cover (the probe is the current scene, so it goes with it: quit from a tree timer)
	var tree := get_tree()
	tree.create_timer(2.5).timeout.connect(tree.quit)
	GameState.goto_scene("res://src/scenes/MainMenu.tscn")
	await get_tree().create_timer(0.17).timeout
	await _snap(out_dir.path_join("j_trans_out.png"))


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
