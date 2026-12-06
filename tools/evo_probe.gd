extends Node

## Manual check: every evolution tab with a few traits evolved and one selected. User arg: out_dir.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var era: String = "modern"
	var arch: String = "virus"
	for ua in OS.get_cmdline_user_args():
		if ua.begins_with("era="):
			era = ua.substr(4)
		elif ua.begins_with("arch="):
			arch = ua.substr(5)
	if OS.get_cmdline_user_args().size() > 1 and not OS.get_cmdline_user_args()[1].contains("="):
		get_tree().root.content_scale_factor = float(OS.get_cmdline_user_args()[1])
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": arch, "difficulty_id": "standard", "seed": 31, "skip_origin_picker": false, "era": era}
	GameState.settings["cinematics"] = false
	GameState.settings["symptom_tapes"] = false
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	gs.engine.state.mp = 600
	for nid in ["tr_air_1", "tr_water_1", "sy_coughing", "sy_nausea", "sy_pneumonia", "ab_cold_1", "ab_drug_1", "ab_rev_hunger_1", "ab_rev_hunger_2", "ab_rev_restless", "ab_rev_rigor"]:
		gs.engine.evolve(nid)
	gs.engine.state.mp = 37
	await get_tree().create_timer(0.4).timeout
	var ev: EvolutionScreen = gs.evolution_screen
	var picks: Dictionary = {"disease": "", "transmission": "tr_air_1", "symptoms": "sy_vomiting", "abilities": "ab_heat_1", "undeath": "ab_rev_frenzy"}
	var tabs: Array = ["disease", "transmission", "symptoms", "abilities"] + (["undeath"] if arch == "revenant" else [])
	for tab in tabs:
		ev.open(gs.engine, tab)
		await get_tree().create_timer(0.7).timeout
		if picks[tab] != "":
			ev._on_node_selected(picks[tab]) if ev.has_method("_on_node_selected") else null
		await get_tree().create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("evo_%s.png" % tab))
	GameState.settings["cinematics"] = true
	GameState.settings["symptom_tapes"] = true
	get_tree().quit()
