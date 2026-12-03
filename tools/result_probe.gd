extends Node

## End-of-game check (user args: out_dir era=<id> arch=<id>): plays a whole campaign to its natural end, opens the
## results screen and saves the replay map early, mid-game and on the last day.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := PackedStringArray()
	var era: String = "modern"
	var arch: String = "bacteria"
	var lethal: bool = false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		elif a.begins_with("arch="):
			arch = a.substr(5)
		elif a == "lethal":
			lethal = true
		else:
			args.append(a)
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	GameState.career["last_era"] = era
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": arch, "difficulty_id": "casual", "starting_region_id": "chn", "seed": 77, "era": era})
	# A lethal build so the run ends in extinction, like a won game
	var order: Array = ["tr_air_1", "tr_water_1", "tr_air_2", "tr_water_2", "tr_bird_1", "tr_rodent_1", "ab_cold_1", "ab_heat_1", "ab_drug_1", "ab_cold_2", "ab_heat_2", "ab_drug_2", "ab_hardening_1", "ab_hardening_2", "ab_reshuffle_1", "ab_reshuffle_2", "ab_reshuffle_3", "ab_bac_shell_1", "ab_bac_shell_2", "sy_coughing", "sy_sneezing", "sy_fever", "sy_pneumonia", "sy_insomnia", "sy_paranoia", "sy_immune_supp", "sy_systemic_inf", "sy_internal_haem", "sy_organ_failure", "sy_haem_shock", "sy_coma", "sy_necrosis"]
	var ticks: int = 0
	while e.state.status == "ongoing" and ticks < 20000:
		e.step_tick()
		ticks += 1
		if e.state.tick % 20 == 0:
			e.collect_all_bubbles()
			if lethal:
				e.state.mp = maxi(e.state.mp, 400)
			for nid in order:
				e.evolve(nid)
	print("ended: ", e.state.status, " day ", e.state.get_day(), " snaps ", e.state.snapshots.size())
	GameState.settings["end_broadcast"] = false
	GameState.last_completed_state = e.state
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(2.5).timeout
	scr._playing = false
	var n: int = e.state.snapshots.size()
	for f in [0.15, 0.6, 0.85, 1.0]:
		scr._set_frame(int(round(float(n - 1) * f)))
		await get_tree().create_timer(0.8).timeout
		await _snap(out_dir.path_join("result_%s%s_%d.png" % [era, "_x" if lethal else "", int(f * 100)]))
	GameState.settings["end_broadcast"] = true
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
	print("saved ", path)
