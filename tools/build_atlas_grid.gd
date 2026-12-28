extends SceneTree

## Run from a checkout after regenerating the source atlases.
## godot --headless --path . --script tools/build_atlas_grid.gd
## Add -- --verify to compare the committed resources with every original
## pixel and every ordered country cell without writing to the checkout.
const ROOT := "res://assets/map/"
var verify := false


func _initialize() -> void:
	verify = OS.get_cmdline_user_args().has("--verify")
	for folder in ["", "era_1919/"]:
		if not prepare(ROOT + folder):
			push_error("Atlas mismatch in " + ROOT + folder)
			quit(1)
			return
	quit(0)


func raw(folder: String, file: String) -> Image:
	return Image.load_from_file(ProjectSettings.globalize_path(folder + file + ".png"))


func prepare(folder: String) -> bool:
	var world := raw(folder, "world_region_id")
	var hit := raw(folder, "world_hit_id")
	var field := raw(folder, "spread_id")
	var ranks := raw(folder, "spread_ranks")
	if world == null or hit == null or field == null or ranks == null: return false
	if world.get_size() != Vector2i(4096, 2048) or hit.get_size() != Vector2i(2048, 1024): return false
	if field.get_size() != Vector2i(1600, 800) or ranks.get_size() != Vector2i(1600, 13600): return false
	var source_regions := world.get_data()
	var source_picking := hit.get_data()
	var source_ranks := ranks.get_data()
	world.convert(Image.FORMAT_R8)
	hit.convert(Image.FORMAT_R8)
	ranks.convert(Image.FORMAT_RG8)
	field.convert(Image.FORMAT_R8)
	var keys := field.get_data()
	var lists := []
	for i in keys.size():
		var id := int(keys[i])
		if id == 0: continue
		while lists.size() < id:
			lists.append([])
		lists[id-1].append(i)
	var atlas := folder + "atlas_grid.res"
	var plate := folder + "boundaries.res"
	if not verify:
		var grid := Resource.new()
		var cells := []
		for list in lists:
			cells.append(PackedInt32Array(list))
		grid.set_meta("cells", cells)
		grid.set_meta("hits", hit)
		grid.set_meta("ranks", ranks)
		grid.set_meta("field", field)
		if ResourceSaver.save(grid, atlas, ResourceSaver.FLAG_COMPRESS) != OK: return false
		if ResourceSaver.save(ImageTexture.create_from_image(world), plate, ResourceSaver.FLAG_COMPRESS) != OK: return false
	# Test the stored bytes. Roundtrip to the original pixel formats even
	# when the dropped channels were expected to be empty.
	var readback := ResourceLoader.load(atlas, "", ResourceLoader.CACHE_MODE_IGNORE)
	var chart := ResourceLoader.load(plate, "", ResourceLoader.CACHE_MODE_IGNORE) as Texture2D
	if not readback or not chart: return false
	var cells: Array = readback.get_meta("cells")
	if cells.size() != lists.size(): return false
	for i in lists.size():
		if cells[i] != PackedInt32Array(lists[i]): return false
	if readback.get_meta("field").get_data() != keys: return false
	if not exact(readback.get_meta("hits"), Image.FORMAT_R8, source_picking): return false
	if not exact(readback.get_meta("ranks"), Image.FORMAT_RG8, source_ranks): return false
	if not exact(chart.get_image(), Image.FORMAT_R8, source_regions): return false
	print(atlas, " • all ", cells.size(), " country lists, 1,280,000 cells, 17 ranks, hit map and chart identical")
	return true


func exact(image: Image, format: Image.Format, source: PackedByteArray) -> bool:
	if not image or image.get_format() != format: return false
	var copy: Image = image.duplicate()
	copy.convert(Image.FORMAT_RGB8)
	return copy.get_data() == source

