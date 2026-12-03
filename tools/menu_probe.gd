extends Node

## Manual check: the main menu. User arg: out png path.

func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "user://menu.png"
	var scr: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(2.0).timeout
	if OS.get_cmdline_user_args().size() > 1 and OS.get_cmdline_user_args()[1] == "scenarios":
		scr._show_scenarios_modal()
		await get_tree().create_timer(0.6).timeout
	if OS.get_cmdline_user_args().size() > 1 and OS.get_cmdline_user_args()[1] == "career":
		scr._show_stats_modal()
		await get_tree().create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	get_tree().quit()
