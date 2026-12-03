extends Node

## Manual check of the end-of-game flavour on screen: plays a whole bot campaign in the sim, records it in the
## career (feats), opens the results screen, screenshots it, presses SAVE CARD and copies the card next to the
## screenshots. User args: out_dir, era (e1919|e2019|modern), archetype, origin, seed, difficulty, strategy.
##   godot --path . --windowed --resolution 1600x900 res://tools/card_probe.tscn -- <out_dir> <era> [arch] [origin] [seed] [difficulty] [strategy]

func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "modern"
	var arch: String = args[2] if args.size() > 2 else "virus"
	var origin: String = args[3] if args.size() > 3 else "prt"
	var seed_v: int = int(args[4]) if args.size() > 4 else 9100
	var diff: String = args[5] if args.size() > 5 else "casual"
	var strat: String = args[6] if args.size() > 6 else str({"bacteria": "bacteria_stealth", "virus": "virus_controlled", "fungus": "fungus_fortress", "parasite": "parasite_puppet", "prion": "prion_slowburn"}.get(arch, "virus_controlled"))
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Grey Matter", "archetype_id": arch, "difficulty_id": diff, "starting_region_id": origin, "seed": seed_v, "era": era})
	var r := RandomNumberGenerator.new()
	r.seed = 5
	while e.state.status == "ongoing" and e.state.get_day() < 2200:
		e.step_tick()
		if e.state.tick % 6 == 0:
			BalanceBot.click_bubbles(e, r)
		if e.state.tick % 12 == 0:
			BalanceBot.act(e, strat)
	print("ended day ", e.state.get_day(), " status ", e.state.status, " press ", e.state.press_name)
	GameState.settings["end_broadcast"] = false
	GameState.last_completed_state = e.state
	GameState.record_campaign_result(e.state)
	print("feats this game: ", GameState.last_feats)
	for cf in GameState.career_feats():
		if int(cf["count"]) > 0:
			print("career: ", cf)
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(4.0).timeout
	await RenderingServer.frame_post_draw
	_snap(out_dir.path_join("result_%s_%s.png" % [era, e.state.status]))
	scr.call("_save_card")
	await get_tree().create_timer(3.5).timeout
	await RenderingServer.frame_post_draw
	_snap(out_dir.path_join("result_%s_%s_saved.png" % [era, e.state.status]))
	var path: String = str(scr.get("_card_path"))
	print("card: ", ProjectSettings.globalize_path(path))
	if path != "":
		DirAccess.copy_absolute(ProjectSettings.globalize_path(path), out_dir.path_join("card_%s_%s.png" % [era, e.state.status]))
	GameState.settings["end_broadcast"] = true
	get_tree().quit()


func _snap(path: String) -> void:
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
