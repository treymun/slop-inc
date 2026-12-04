extends Node

## Automated live-rendered visual QA capture harness for Clade Zero v2.1 (Plague Inc-style Progressive Hex Trees).

var _cur_scene: Node = null
var _era: String = ""      # user arg era=<id>: capture every screen in that era's skin, into screenshots/era_<id>/
var _out: String = ""      # user arg out=<abs dir>: write there instead (layout audits at other sizes)


func _ready() -> void:
	GameState.suppress_era_intro = true
	# Start from the default settings every time: probes share a scratch profile, and one that saved Interface
	# Size 1.3 or cinematics off would otherwise leak into every capture
	GameState.reset_settings_to_defaults()
	GameState.settings["event_tapes"] = false   # keeps the map shots clear; 07k_event_tape shows one on purpose
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			_era = a.substr(4)
		elif a.begins_with("out="):
			_out = a.substr(4)
		elif a.begins_with("scale="):
			# Interface Size, as the Options slider sets it
			GameState.settings["ui_scale"] = float(a.substr(6))
			get_tree().root.content_scale_factor = float(a.substr(6))
	if _era != "":
		GameState.career["last_era"] = _era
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
	if get_viewport().use_hdr_2d:
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
	var dir: String = "res://screenshots/" + (("era_" + _era + "/") if _era != "" else "")
	var abs_dir: String = (_out.trim_suffix("/") + "/") if _out != "" else ProjectSettings.globalize_path(dir)
	DirAccess.make_dir_recursive_absolute(abs_dir)
	img.save_png(abs_dir + filename)
	print("Captured: ", filename)


func _run_captures() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://screenshots"))

	# 1. Open-Globe Main Menu + 4-Tab PC Options Modal
	var mm: Node = await _swap("res://src/scenes/MainMenu.tscn")
	await get_tree().create_timer(1.2).timeout # menu intro animation
	await _snap("01_main_menu.png")
	if mm._options_modal != null:
		mm._options_modal.open()
		for _f in range(6):
			await get_tree().process_frame
		await _snap("01b_options_modal.png")
		mm._options_modal._select_tab("graphics")
		for _f in range(6):
			await get_tree().process_frame
		await _snap("01g_options_graphics.png")
		mm._options_modal._select_tab("gameplay")
		for _f in range(6):
			await get_tree().process_frame
		await _snap("01h_options_gameplay.png")
		for tab in ["map", "display", "audio", "access", "controls"]:
			mm._options_modal._select_tab(tab)
			for _f in range(6):
				await get_tree().process_frame
			await _snap("01i_options_%s.png" % tab)
		mm._options_modal.close()
	mm._show_scenarios_modal()
	await get_tree().create_timer(0.4).timeout
	await _snap("01c_scenarios.png")
	mm._show_stats_modal()
	await get_tree().create_timer(0.4).timeout
	await _snap("01d_career.png")
	mm._modal_scroll.scroll_vertical = 10000
	await get_tree().create_timer(0.3).timeout
	await _snap("01d2_career_titles.png")
	mm._show_unlocks_modal()
	await get_tree().create_timer(0.4).timeout
	await _snap("01e_genes.png")
	mm._show_credits_modal()
	await get_tree().create_timer(0.4).timeout
	await _snap("01f_credits.png")
	mm._modal_layer.visible = false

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
		"era": _era if _era != "" else "modern",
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

	# Open world, zoomed on the Mediterranean: docks, airports, ships on their lanes
	gs.map_view.target_cam_center = Vector2(0.535, 0.300)
	gs.map_view.target_zoom = 3.6
	for _f in range(90):
		await get_tree().process_frame
	await _snap("04e_vehicles.png")
	gs.map_view.focus_region("fra", 2.9)
	for _f in range(40):
		await get_tree().process_frame

	# 5A. PROGRESSIVE SYMPTOMS AT START — ONLY THE 6 OUTER RING SYMPTOMS ARE VISIBLE!
	gs.evolution_screen.open(gs.engine, "symptoms")
	for _f in range(6):
		await get_tree().process_frame
	await _snap("05_evolution_symptoms_early.png")

	# 5B. PROGRESSIVE TRANSMISSION — Evolve Air 1/2 + Water 1/2 -> Extreme Bioaerosol UNLOCKS!
	gs.engine.state.mp = 260
	gs.engine.state.total_mp_earned += 260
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
	# Hover the least-infected major country on screen so the "why not infected" explainer shows
	var best_rid: String = ""
	var best_share: float = 2.0
	for r_def in gs.sim_data.regions:
		if int(r_def["label_tier"]) != 1:
			continue
		var sp: Vector2 = gs.map_view.uv_to_screen(Vector2(float(r_def["uv_center"][0]), float(r_def["uv_center"][1])))
		if sp.x < 200 or sp.x > gs.map_view.size.x - 400 or sp.y < 120 or sp.y > gs.map_view.size.y - 260:
			continue
		var rs_h: Dictionary = gs.engine.state.regions[str(r_def["id"])]
		var sh: float = float(rs_h["active"]) / float(rs_h["pop"])
		if sh < best_share:
			best_share = sh
			best_rid = str(r_def["id"])
	if best_rid != "":
		var c_h: Array = gs.sim_data.region_by_id[best_rid]["uv_center"]
		gs.map_view._mouse_pos = gs.map_view.uv_to_screen(Vector2(float(c_h[0]), float(c_h[1])))
		gs.map_view.hovered_region_id = best_rid
	for _f in range(4):
		await get_tree().process_frame
	await _snap("04b_europe_vascular_spread.png")
	gs.map_view.hovered_region_id = ""

	# Close zoom on a city: real 3 km lights, road web and street blocks
	gs.map_view.target_cam_center = Vector2(0.5065, 0.2420) # Paris
	gs.map_view.target_zoom = 6.5
	for _f in range(70):
		await get_tree().process_frame
	await _snap("04c_city_zoom.png")
	gs.map_view.target_cam_center = Vector2(0.5170, 0.2140) # Rhine-Ruhr / Benelux
	gs.map_view.target_zoom = 4.2
	for _f in range(70):
		await get_tree().process_frame
	await _snap("04d_region_zoom.png")
	gs.map_view.focus_region("deu", 2.65)
	for _f in range(50):
		await get_tree().process_frame

	# Spread-speed map mode, mid-pandemic while fronts are still moving
	gs._set_map_mode(3)
	for _f in range(10):
		await get_tree().process_frame
	await _snap("07e_spread_mode.png")
	gs._set_map_mode(1)
	for _f in range(10):
		await get_tree().process_frame
	await _snap("07i_reach_mode.png")
	gs._set_map_mode(2)
	for _f in range(10):
		await get_tree().process_frame
	await _snap("07j_cure_mode.png")
	gs._set_map_mode(0)

	# An event tape under the ticker, the way the game plays it when a country closes its borders
	GameState.settings["event_tapes"] = true
	gs._event_tape_for_news("LOCKDOWN", "fra")
	await get_tree().create_timer(EventTapeFeed.DELAY + 2.6).timeout
	await _snap("07k_event_tape.png")
	gs._event_tapes._switch_off(true)
	GameState.settings["event_tapes"] = false

	# Resting the pointer on the headline drops the latest reports under the bar
	gs._news_peek.hovering = true
	await get_tree().create_timer(0.6).timeout
	await _snap("07l_news_peek.png")
	gs._news_peek.hovering = false

	# Auto-collect: tokens on the map are picked up for the full amount a beat after they appear
	var tok_before: int = gs.engine.state.collectibles.size()
	var mp_before: int = gs.engine.state.mp
	GameState.settings["auto_collect"] = true
	await get_tree().create_timer(1.2).timeout
	print("AUTO-COLLECT: tokens %d -> %d, DNA %d -> %d" % [tok_before, gs.engine.state.collectibles.size(), mp_before, gs.engine.state.mp])
	GameState.settings["auto_collect"] = false

	# 5C. PROGRESSIVE SYMPTOMS MID-PATH — Unfurl inward toward Total Organ Failure!
	gs.engine.state.mp = 260
	gs.engine.state.total_mp_earned += 260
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

	# 6. Global pandemic mid-wave (v5 lethality kills fast, so capture before the world goes dark)
	for _t in range(140):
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

	# Cinematic moment (camera push-in, letterbox, title card)
	gs.map_view.play_cinematic("usa", "UNITED STATES HAS FALLEN", "Its government, hospitals and labs have stopped working", ThemeFactory.COL_CRIMSON)
	for _f in range(110):
		await get_tree().process_frame
	await _snap("07g_cinematic.png")
	gs.map_view._end_cinematic()
	gs.map_view._end_pip()
	gs.map_view.reset_camera()
	for _f in range(60):
		await get_tree().process_frame

	# 6B. Globe view of the same moment
	gs._toggle_globe()
	gs.globe_view.face_uv(Vector2(0.56, 0.36), false)
	for _f in range(30):
		await get_tree().process_frame
	await _snap("07c_globe_view.png")
	gs.globe_view.face_uv(Vector2(0.76, 0.40), false)
	for _f in range(20):
		await get_tree().process_frame
	await _snap("07d_globe_asia.png")
	gs._toggle_globe()

	gs.map_view.selected_region_id = "fra"
	gs.map_view.focus_region("deu", 2.8)
	gs.map_view.refresh_gpu_state()
	gs.country_inspector.show_region("fra", gs.engine.state)
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07b_europe_organic_spread.png")

	# Island group (several small nations played as one region)
	gs.map_view.selected_region_id = "cbn"
	gs.map_view.focus_region("cbn", 3.2)
	gs.map_view.refresh_gpu_state()
	gs.country_inspector.show_region("cbn", gs.engine.state)
	gs._refresh_hud()
	for _f in range(14):
		await get_tree().process_frame
	await _snap("07f_island_group.png")

	# Pause menu with the situation summary
	gs._toggle_pause_modal()
	for _f in range(8):
		await get_tree().process_frame
	await _snap("07h_pause.png")
	gs._toggle_pause_modal()

	# 7. World Statistics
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
	gs.engine.state.research_points = gs.engine.state.cure_requirement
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

	# 9. Campaign Result Screen with Historical Map Playback. The session above was staged (DNA handed out, Cure
	# forced), so its numbers can't make an ending. Play the same strain through to a real extinction instead,
	# so the broadcast, the replay and the score all agree.
	var won: SimState = _play_to_extinction(_era if _era != "" else "modern")
	if won == null:
		gs.engine._conclude("victory", "PAX-Zero wiped out every last human before the Cure could reach them.")
		won = gs.engine.state
	GameState.last_completed_state = won
	GameState.newly_unlocked_modifiers = ["cat_harvest", "vec_aerostream"]
	GameState.settings["end_broadcast"] = true
	await _swap("res://src/scenes/CampaignResultScreen.tscn")
	# The SNN special report plays first: the replay, then the front pages; then skip to the results
	await get_tree().create_timer(5.5).timeout
	await _snap("10a_news_broadcast.png")
	await get_tree().create_timer(6.4).timeout
	await _snap("10b_news_front_pages.png")
	for nb in _find_broadcasts(get_tree().root):
		nb._skip()
	await get_tree().create_timer(1.2).timeout
	await get_tree().create_timer(3.2).timeout # score count-up and stars
	await _snap("11_campaign_result_playback.png")

	print("ALL V4.0 SCREENSHOTS CAPTURED!")
	get_tree().quit(0)


func _find_broadcasts(n: Node) -> Array:
	var out: Array = []
	if n is NewsBroadcast:
		out.append(n)
	for c in n.get_children():
		out.append_array(_find_broadcasts(c))
	return out


## Plays a lethal PAX-Zero (bacteria, France, standard) in the bare sim until it ends. Returns the state if the world
## died, null otherwise (the caller then falls back to a staged ending).
func _play_to_extinction(era: String) -> SimState:
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign({"strain_name": "PAX-Zero", "archetype_id": "bacteria", "difficulty_id": "standard", "modifier_ids": ["cat_metabolic", "vec_maritime", "adp_cryophile"], "starting_region_id": "fra", "seed": 424242, "era": era})
	var order: Array = ["tr_air_1", "tr_water_1", "tr_air_2", "tr_water_2", "tr_bird_1", "tr_rodent_1", "ab_cold_1", "ab_heat_1", "ab_drug_1", "ab_cold_2", "ab_heat_2", "ab_drug_2", "ab_hardening_1", "ab_hardening_2", "sy_coughing", "sy_sneezing", "sy_fever", "sy_pneumonia", "sy_insomnia", "sy_paranoia", "sy_immune_supp", "sy_systemic_inf", "sy_internal_haem", "sy_organ_failure", "sy_haem_shock", "sy_coma", "sy_necrosis"]
	var ticks: int = 0
	while e.state.status == "ongoing" and ticks < 20000:
		e.step_tick()
		ticks += 1
		if e.state.tick % 20 == 0:
			e.collect_all_bubbles()
			if e.state.mp < 400:   # the bot's DNA top-up counts as earned, so "DNA spent" stays honest
				e.state.total_mp_earned += 400 - e.state.mp
				e.state.mp = 400
			for nid in order:
				e.evolve(nid)
	print("capture ending: ", e.state.status, " day ", e.state.get_day())
	return e.state if e.state.status == "victory" else null
