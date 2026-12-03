extends Node

## Manual check: the found-footage symptom tape playing in the evolution screen while a symptom is hovered.
## Run:  godot --path . tools/tape_probe.tscn -- <out_dir> [symptoms|transmission|abilities] [era]

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var tab: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "symptoms"
	var era: String = OS.get_cmdline_user_args()[2] if OS.get_cmdline_user_args().size() > 2 else "modern"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "standard", "seed": 31, "skip_origin_picker": false, "era": era}
	GameState.settings["cinematics"] = false
	print("symptom_tapes setting was ", GameState.settings.get("symptom_tapes"))
	GameState.settings["symptom_tapes"] = true
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	gs._set_speed(0)
	gs.engine.state.mp = 400
	await get_tree().create_timer(0.5).timeout
	var ev: EvolutionScreen = gs.evolution_screen
	ev.open(gs.engine, tab)
	await get_tree().create_timer(0.6).timeout
	# hover the first revealed symptom that has a tape, then a second one (tape swap)
	var shots: Array = []
	for n in ev._get_revealed_nodes(tab):
		if TapeMonitor.has_tape(str(n["id"])):
			shots.append(str(n["id"]))
	print("revealed symptoms with tapes: ", shots)
	# later tapes too (not revealed this early, so drive the monitor directly)
	var extras: Dictionary = {"symptoms": ["sy_vomiting", "sy_necrosis", "sy_organ_failure"], "transmission": ["tr_rodent_1", "tr_blood_1", "tr_bird_1"],
		"abilities": ["ab_heat_1", "ab_drug_1", "ab_cold_2"]}
	for extra in extras.get(tab, []):
		shots.append(extra)
	var k: int = 0
	for nid in shots.slice(0, 5):
		ev._graph_canvas.hovered_id = nid
		ev._update_tape(nid)
		for t in [0.05, 0.5, 1.6]:
			await get_tree().create_timer(t if t == 0.05 else 0.6).timeout
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			img.linear_to_srgb()
			img.save_png(out_dir.path_join("tape_%s_%d_%d.png" % [tab.left(2), k, int(t * 100)]))
		k += 1
	ev._on_node_hovered("")
	await get_tree().create_timer(0.1).timeout
	await RenderingServer.frame_post_draw
	var img2: Image = get_viewport().get_texture().get_image()
	img2.convert(Image.FORMAT_RGBA8)
	img2.linear_to_srgb()
	img2.save_png(out_dir.path_join("tape_off.png"))
	GameState.settings["cinematics"] = true
	get_tree().quit()
