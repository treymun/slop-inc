extends Node

## Manual check: the New Campaign screen fits the window (prints the launch button's rect).
## User args: out png path, [content scale], [era].

func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "user://setup.png"
	if OS.get_cmdline_user_args().size() > 1:
		get_tree().root.content_scale_factor = float(OS.get_cmdline_user_args()[1])
	if OS.get_cmdline_user_args().size() > 2:
		GameState.career["last_era"] = OS.get_cmdline_user_args()[2]
	var scr: Node = (load("res://src/scenes/CampaignSetup.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(1.0).timeout
	for ua in OS.get_cmdline_user_args():
		if ua.begins_with("arch="):
			scr._select_archetype(ua.substr(5))
			await get_tree().create_timer(0.6).timeout
	_dump(scr, 0)
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	get_tree().quit()


func _dump(n: Node, depth: int) -> void:
	if n is Button and str((n as Button).text).begins_with("SELECT STARTING"):
		print("LAUNCH ", (n as Control).get_global_rect(), " viewport ", get_viewport().get_visible_rect().size)
	if n is Control and depth <= 4:
		print("  ".repeat(depth), n.get_class(), " ", (n as Control).get_global_rect())
	for c in n.get_children():
		_dump(c, depth + 1)
