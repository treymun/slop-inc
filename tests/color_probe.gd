extends SceneTree

## Manual check: does the rendered colour of a plain ColorRect match its value? (HDR / bloom setup)
## Run windowed: godot --path . -s res://tests/color_probe.gd -- [noenv]

func _init() -> void:
	var noenv: bool = "noenv" in OS.get_cmdline_user_args()
	var c := ColorRect.new()
	c.color = Color(0.900, 0.640, 0.250)
	c.size = Vector2(200, 200)
	root.add_child(c)
	if noenv:
		var gs = root.get_node_or_null("GameState")
		if gs != null and gs._world_env != null:
			gs._world_env.queue_free()
	for _i in range(20):
		await process_frame
	var img: Image = root.get_texture().get_image()
	print("noenv=", noenv, " pixel=", img.get_pixel(100, 100), " hdr2d=", root.use_hdr_2d)
	quit(0)
