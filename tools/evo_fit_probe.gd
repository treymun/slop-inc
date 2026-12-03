extends Node

## Disease overview fit check (user args: out_dir era=<id> scale=<ui_scale>): opens the overview with a full set of
## traits and reports whether the chart or trait columns run under the bottom bar, then saves a shot.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := PackedStringArray()
	var era: String = "modern"
	var ui_scale: float = 1.0
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		elif a.begins_with("scale="):
			ui_scale = float(a.substr(6))
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	GameState.career["last_era"] = era
	GameState.settings["ui_scale"] = ui_scale
	get_tree().root.content_scale_factor = ui_scale
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "PAX-Zero", "archetype_id": "bacteria", "difficulty_id": "standard", "seed": 424242, "skip_origin_picker": true, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	await get_tree().create_timer(1.0).timeout
	gs._set_speed(0)
	gs.engine.state.mp = 900
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_bird_1", "sy_coughing", "sy_rash", "sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_sweating", "sy_insomnia", "sy_paranoia", "ab_hardening_1", "ab_hardening_2", "ab_cold_1", "ab_heat_1"]:
		gs.engine.evolve(nid)
	# Same order as the capture tool: the screen opens on another tab, then switches to the overview, and the shot
	# is taken six frames later (a fit that only runs on resize stays stale here)
	gs.evolution_screen.open(gs.engine, "symptoms")
	await get_tree().create_timer(0.5).timeout
	gs.evolution_screen._select_tab("disease")
	for _f in range(6):
		await get_tree().process_frame
	var es: Node = gs.evolution_screen
	var dv: Control = es._disease_view
	var mid: Control = dv.get_parent()
	print("viewport ", get_viewport().get_visible_rect().size, " page ", mid.size, " view ", dv.size)
	var bottom: float = mid.get_global_rect().end.y
	for c in [es._ov_chart_panel, es._ov_trait_scroll, es._ov_specimen, es._ov_mech]:
		var r: Rect2 = (c as Control).get_global_rect()
		print("  ", c.get_class(), " y=%.0f h=%.0f end=%.0f  over=%.0f" % [r.position.y, r.size.y, r.end.y, r.end.y - bottom])
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out_dir.path_join("evo_%s_%s.png" % [era, str(ui_scale)]))
	get_tree().quit()
