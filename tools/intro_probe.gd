extends Node

## Manual check: the era title card that opens a new campaign. User args: out_dir, era.

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else OS.get_user_data_dir()
	var era: String = args[1] if args.size() > 1 else "e1919"
	GameState.pending_loaded_state = null
	GameState.settings["cinematics"] = true
	GameState.pending_campaign_config = {"strain_name": "Intro", "archetype_id": "virus", "difficulty_id": "standard", "seed": 5, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for t in [0.9, 1.9, 3.0]:
		await get_tree().create_timer(t - (0.0 if t == 0.9 else (0.9 if t == 1.9 else 1.9))).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("intro_%s_%d.png" % [era, int(t * 10)]))
	get_tree().quit()
