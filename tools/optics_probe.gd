extends Node

# Standalone Windows renderer check. Pass a folder for a 3x2 light table of the rotating models.
func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if not args.is_empty() else OS.get_user_data_dir()
	var index := 0
	for key in ["bacteria","virus","fungus","parasite","prion","revenant"]:
		var viewer := preload("res://src/ui/SpecimenViewer.gd").new()
		add_child(viewer)
		viewer.size = Vector2(450,450)
		viewer.position = Vector2(125+(index%3)*450,450*(index/3))
		viewer.display(load("res://assets/art/specimen_%s.png" % key))
		index += 1
	await get_tree().create_timer(.35).timeout
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		image.convert(Image.FORMAT_RGBA8)
		if get_viewport().use_hdr_2d: image.linear_to_srgb()
		image.save_png(folder.path_join("specimens.png"))
	get_tree().quit()
