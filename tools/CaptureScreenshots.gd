extends Node

## Automated live-rendered visual QA capture harness for Clade Zero v2.1 (Plague Inc-style Progressive Hex Trees).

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

	# 1. Open-Globe Main Menu + 4-Tab PC Options Modal
	var mm: Node = await _swap("res://src/scenes/MainMenu.tscn")
	await _snap("01_main_menu.png")
	if mm._options_modal != null:
		mm._options_modal.open()
		for _f in range(6):
			await get_tree().process_frame
		await _snap("01b_options_modal.png")
		mm._options_modal.close()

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

	# 4. Patient Zero (Day 0 — LITERALLY 1 INFECTED in France!)
	gs._launch_campaign_with_origin("fra")
	gs.map_view.focus_region("fra", 2.9)
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("04_initial_hotspot.png")

	# 5A. PROGRESSIVE SYMPTOMS AT START — ONLY THE 6 OUTER RING SYMPTOMS ARE VISIBLE!
	gs.evolution_screen.open(gs.engine, "symptoms")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("05_evolution_symptoms_early.png")

	# 5B. PROGRESSIVE TRANSMISSION — Evolve Air 1/2 + Water 1/2 -> Extreme Bioaerosol UNLOCKS!
	gs.engine.state.mp = 260
	for nid in ["tr_air_1", "tr_air_2", "tr_water_1", "tr_water_2", "tr_bird_1", "ab_bac_shell_1", "ab_drug_1"]:
		gs.engine.evolve(nid)
	gs.evolution_screen._select_tab("transmission")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("05b_evolution_transmission.png")

	# 4B. MID-SPREAD VASCULAR TENDRILS IN EUROPE (Day ~115 — organic multi-city red webs creeping across borders!)
	gs.evolution_screen.close()
	for nid in ["tr_bioaerosol", "ab_drug_2", "ab_cold_1", "ab_heat_1", "sy_coughing", "sy_rash"]:
		gs.engine.evolve(nid)
	for _t in range(680):
		gs.engine.step_tick()
		if gs.engine.state.tick % 45 == 0:
			gs.engine.collect_all_bubbles()
	gs.map_view.selected_region_id = ""
	gs.map_view.focus_region("deu", 2.65)
	gs.map_view.refresh_gpu_state()
	# Step 20 ticks live so incandescent frontier edges & live pinpoint sparks crackle across Europe!
	for _t2 in range(20):
		gs.engine.step_tick()
		if _t2 % 4 == 0:
			gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(10):
		await get_tree().process_frame
	await _snap("04b_europe_vascular_spread.png")

	# 5C. PROGRESSIVE SYMPTOMS MID-PATH — Unfurl inward toward Total Organ Failure!
	gs.engine.state.mp = 260
	for nid in ["sy_pneumonia", "sy_pulm_oedema", "sy_necrosis", "sy_sweating", "sy_insomnia", "sy_paranoia", "ab_hardening_1", "ab_hardening_2"]:
		gs.engine.evolve(nid)
	gs.evolution_screen.open(gs.engine, "symptoms")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("06_evolution_symptoms_unfurling.png")

	# 5D. DISEASE OVERVIEW TAB (3D Specimen + Traits Summary)
	gs.evolution_screen._select_tab("disease")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("05c_evolution_disease_overview.png")

	# 5E. ABILITIES TAB (Progressive reveal)
	gs.evolution_screen._select_tab("abilities")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("06b_evolution_abilities.png")
	gs.evolution_screen.close()

	# 6. Global Pandemic Climax — Vibrant Blood-Crimson Continents + Charred Obsidian Dead Cores + Red/Blue Planes!
	for _t in range(340):
		gs.engine.step_tick()
		if gs.engine.state.tick % 45 == 0:
			gs.engine.collect_all_bubbles()

	gs.map_view.reset_camera()
	gs.map_view.selected_region_id = ""
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07_global_wave_world.png")

	gs.map_view.selected_region_id = "fra"
	gs.map_view.focus_region("deu", 2.8)
	gs.map_view.refresh_gpu_state()
	gs.country_inspector.show_region("fra", gs.engine.state)
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07b_europe_organic_spread.png")

	# 7. World Statistics (182 Nations Matrix)
	gs.country_inspector.visible = false
	gs.stats_overlay.open(gs.engine.state)
	for _f in range(6):
		await get_tree().process_frame
	await _snap("08_world_statistics.png")
	gs.stats_overlay.close()

	# 8. Cure 100% Deployment with Bioluminescent Blue Cure Wavefronts & Blue Planes!
	gs.engine.state.research_discovered = true
	gs.engine.state.research_mobilized = true
	gs.engine.state.research_progress = 100.0
	gs.engine.state.research_deployed = true
	gs.engine.state.cure_deploy_ticks = 0
	for _t in range(34):
		gs.engine.step_tick()
		if _t % 6 == 0:
			gs.map_view.refresh_gpu_state()
	gs.map_view.reset_camera()
	gs.map_view.selected_region_id = ""
	gs._set_map_mode(0)
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	for _f in range(8):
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

	print("ALL V4.0 SCREENSHOTS CAPTURED!")
	get_tree().quit(0)
