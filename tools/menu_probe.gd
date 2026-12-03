extends Node

## Main menu still (user args: out_dir era=<id>).

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_user_data_dir()
	var era: String = "modern"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		else:
			out_dir = a
	GameState.career["last_era"] = era
	var mm: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(mm)
	await get_tree().create_timer(3.0).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out_dir.path_join("menu_%s.png" % era))
	get_tree().quit()
