extends Node

## Manual check: the starting-country picker. User args: out png path, era.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "user://origin.png"
	var era: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "modern"
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "standard", "seed": 31, "skip_origin_picker": false, "era": era}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	await get_tree().create_timer(1.0).timeout
	gs._selected_origin_id = "jpn"
	gs._update_origin_preview()
	await get_tree().create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	get_tree().quit()
