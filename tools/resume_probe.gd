extends Node

## Manual check: resuming a save from a different era than the menu's (user args: out png, save era, menu era).

func _ready() -> void:
	GameState.suppress_era_intro = true
	var args := OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://resume.png"
	var save_era: String = args[1] if args.size() > 1 else "e1919"
	var menu_era: String = args[2] if args.size() > 2 else "modern"
	var sd := SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Resume", "archetype_id": "virus", "difficulty_id": "casual", "starting_region_id": "fra", "seed": 12, "era": save_era})
	for _t in range(900):
		e.step_tick()
	SaveManager.save_campaign("user://test_saves/resume.json", e.state)
	sd.apply_era(menu_era)
	GameState.pending_loaded_state = SaveManager.load_campaign("user://test_saves/resume.json")["sim_state"]
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	await get_tree().create_timer(2.0).timeout
	print("RESUME skin=", ThemeFactory.skin, " atlas=", sd.atlas_id, " regions=", sd.regions.size(), " theme_font=", (gs.theme.default_font as Resource).resource_path if gs.theme and gs.theme.default_font else "?")
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	get_tree().quit()
