extends Node

## Manual check: the results screen reveal (rating pips, unlock sweep). User args: out_dir, era.

func _ready() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var era: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "modern"
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "starting_region_id": "chn", "seed": 99, "era": era})
	for _i in range(900):
		e.step_tick()
	e._conclude("victory", "Probe wiped out every last human.")
	GameState.settings["end_broadcast"] = false
	GameState.last_completed_state = e.state
	GameState.newly_unlocked_modifiers = ["cat_harvest"]
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	for t in [1.0, 2.35, 3.6]:
		await get_tree().create_timer(t if t == 1.0 else (1.35 if t == 2.35 else 1.25)).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("res_%d.png" % int(t * 10)))
	GameState.settings["end_broadcast"] = true
	get_tree().quit()
