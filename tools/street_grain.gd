extends SceneTree
## Bake the original seamless noise once. All street cameras and skies
## share exactly the same texels, including the low-detail views.
const DEST := "res://assets/map/street_grain.res"


func _initialize() -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 80441
	noise.frequency = .041
	var sample := noise.get_seamless_image(256, 256, false, false, .19)
	sample.generate_mipmaps()
	if not "--verify" in OS.get_cmdline_user_args():
		var status := ResourceSaver.save(ImageTexture.create_from_image(sample), DEST, ResourceSaver.FLAG_COMPRESS)
		if status != OK:
			printerr("Street texture could not be written. ", error_string(status))
			quit(1)
			return
	var saved := load(DEST) as Texture2D
	if not saved or saved.get_image().get_data() != sample.get_data():
		printerr("The street grain has changed.")
		quit(2)
		return
	print("Street grain and mip chain verified, ", sample.get_data_size(), " bytes")
	quit(0)

