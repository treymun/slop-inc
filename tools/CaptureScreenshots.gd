extends Node

## Automated live-rendered visual QA capture harness for Clade Zero v2 (182 real-world countries).

var _cur_scene: Node = null


func _ready() -> void:
	call_deferred("_run_captures")


func _swap(scene_path: String) -> Node:
	if _cur_scene != null and is_instance_valid(_cur_scene):
		_cur_scene.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	var ps: PackedScene = load(scene_path)
	_cur_scene = ps.instantiate()
	add_child(_cur_scene)
	for _i in range(6):
		await get_tree().process_frame
	return _cur_scene


func _snap(filename: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("res://screenshots/" + filename))
	print("Captured: ", filename)


func _run_captures() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://screenshots"))

	# 1. Open-Globe Main Menu
	await _swap("res://src/scenes/MainMenu.tscn")
	await _snap("01_main_menu.png")

	# 2. Campaign Setup
	await _swap("res://src/scenes/CampaignSetup.tscn")
	await _snap("02_campaign_setup.png")

	# 3. 182-Country Origin Selection
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {
		"strain_name": "PAX-Zero",
		"archetype_id": "bacteria",
		"difficulty_id": "standard",
		"modifier_ids": ["cat_metabolic", "vec_maritime", "adp_cryophile"],
		"seed": 424242,
		"is_tutorial": false,
		"skip_origin_picker": false,
	}
	var gs: Node = await _swap("res://src/scenes/GameSession.tscn")
	await _snap("03_origin_selection.png")

	# 4. Initial Hotspot (Patient Zero in France — watch zoomed-in organic epicenter!)
	gs._launch_campaign_with_origin("fra")
	for _i in range(72):
		gs.engine.step_tick()
	gs.map_view.focus_region("fra", 2.9)
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("04_initial_hotspot.png")

	# 5. Hexagonal Evolution Web (Transmission + Symptoms)
	gs.engine.state.mp = 55
	gs.engine.evolve("tr_aerosol_1")
	gs.engine.evolve("tr_pelagic_1")
	gs.evolution_screen.open(gs.engine, "transmission")
	for _f in range(5):
		await get_tree().process_frame
	await _snap("05_evolution_transmission.png")

	gs.evolution_screen._select_category("symptoms")
	for _f in range(5):
		await get_tree().process_frame
	await _snap("06_evolution_symptoms.png")
	gs.evolution_screen.close()

	# 6. Midgame Global Pandemic Wave with Live Red Airplanes/Ships & Organic Spread!
	gs.engine.state.mp = 150
	for nid in ["tr_aerosol_2", "tr_pelagic_2", "tr_fauna_1", "tr_urban_1", "ab_drug_1", "sy_dermal_flush", "sy_respiratory_tick", "sy_pulmonary_mist", "sy_vascular_strain"]:
		gs.engine.evolve(nid)
	for _t in range(440):
		gs.engine.step_tick()
		if gs.engine.state.tick % 45 == 0:
			gs.engine.collect_all_bubbles()

	# World-zoom view (WORLD bottom bar showing huge exact Infected number!)
	gs.map_view.reset_camera()
	gs.map_view.selected_region_id = ""
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07_global_wave_world.png")

	# Zoomed Europe + Country Inspector showing real split nations (France, Germany, Spain, Italy, Poland, UK...)
	gs.map_view.selected_region_id = "fra"
	gs.map_view.focus_region("deu", 2.8)
	gs.map_view.refresh_gpu_state()
	gs.country_inspector.show_region("fra", gs.engine.state)
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07b_europe_organic_spread.png")

	# 7. World Statistics (182 Countries Matrix)
	gs.country_inspector.visible = false
	gs.stats_overlay.open(gs.engine.state)
	for _f in range(6):
		await get_tree().process_frame
	await _snap("08_world_statistics.png")
	gs.stats_overlay.close()

	# 8. Decline & Recovery Stage (Cure 100% sweeping blue over red!)
	gs.engine.state.research_discovered = true
	gs.engine.state.research_mobilized = true
	gs.engine.state.research_progress = 100.0
	gs.engine.state.research_deployed = true
	for _t in range(42):
		gs.engine.step_tick()
	gs.map_view.reset_camera()
	gs.map_view.selected_region_id = ""
	gs._set_map_mode(0)
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(10):
		await get_tree().process_frame
	await _snap("09_decline_recovery.png")

	# 9. Campaign Result Screen with Historical Map Playback
	gs.engine._conclude("victory", "PAX-Zero infected every nation on Earth before the Cure could be completed.")
	GameState.last_completed_state = gs.engine.state
	GameState.newly_unlocked_modifiers = ["cat_harvest", "vec_aerostream"]
	await _swap("res://src/scenes/CampaignResultScreen.tscn")
	for _f in range(10):
		await get_tree().process_frame
	await _snap("11_campaign_result_playback.png")

	print("ALL V2 SCREENSHOTS CAPTURED!")
	get_tree().quit(0)
