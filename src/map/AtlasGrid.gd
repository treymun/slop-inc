extends RefCounted

## The flat map, globe and pointer must all use the same edition of the
## atlas. Keep exact cell order for repeatable selection of visual events.
const CELLS := 1600 * 800
const ROOT := "res://assets/map/"
const ARCHIVE := ROOT + "atlas_grid.res"
const BOUNDARIES := ROOT + "boundaries.res"
var countries: Array = []
var _hits: Image
var _bounds := Vector2i.ZERO
var _ranks := PackedByteArray()


func bind(data: SimData, material: ShaderMaterial, packed: bool) -> void:
	if packed:
		_compatibility(data, material)
	else:
		# Keep the CPU copy of the two rank channels. The R8 lookup and
		# RG8 texture upload once. No GPU readback or in-game grid walk.
		var grid := load(data.atlas_path(ARCHIVE))
		var field: Image = grid.get_meta("field")
		var ranks: Image = grid.get_meta("ranks")
		countries = grid.get_meta("cells")
		_hits = grid.get_meta("hits")
		_ranks = ranks.get_data()
		material.set_shader_parameter("rank_tex", ImageTexture.create_from_image(ranks))
		material.set_shader_parameter("spread_id_tex", ImageTexture.create_from_image(field))
		material.set_shader_parameter("region_id_tex", load(data.atlas_path(BOUNDARIES)))
	if _hits:
		_bounds = _hits.get_size()
	while countries.size() < data.regions.size():
		countries.append(PackedInt32Array())


func pick(uv: Vector2, data: SimData) -> String:
	if not _hits or uv.x < 0.0 or uv.x >= 1.0 or uv.y < 0.0 or uv.y >= 1.0:
		return ""
	var x := mini(int(uv.x * _bounds.x), _bounds.x - 1)
	var y := mini(int(uv.y * _bounds.y), _bounds.y - 1)
	var index := roundi(_hits.get_pixel(x, y).r * 255.0) - 1
	if index < 0 or index >= data.regions.size():
		return ""
	return str(data.region_by_index[index]["id"])


func rank_at(cell: int, layer: int) -> float:
	var offset := (cell + layer * CELLS) * 2
	if offset < 0 or offset + 1 >= _ranks.size():
		return 1.0
	return float(_ranks[offset] * 256 + _ranks[offset + 1]) / 65535.0


func _compatibility(data: SimData, material: ShaderMaterial) -> void:
	# The eight-sampler layout keeps the cell index in the alpha channel.
	var hit: Texture2D = load(data.atlas_path(ROOT + "world_hit_id.png"))
	if hit: _hits = hit.get_image()
	var tex: Texture2D = load(data.atlas_path(ROOT + "web/spread_ranks.png"))
	if tex:
		material.set_shader_parameter("rank_tex", tex)
		var ranks := tex.get_image()
		if ranks:
			if ranks.is_compressed(): ranks.decompress()
			ranks.convert(Image.FORMAT_RG8)
			_ranks = ranks.get_data()
	var country: Texture2D = load(data.atlas_path(ROOT + "spread_id.png"))
	if not country: return
	var field := country.get_image()
	if not field: return
	if field.is_compressed(): field.decompress()
	field.convert(Image.FORMAT_R8)
	var indices := field.get_data()
	var lists := []
	for i in data.regions.size(): lists.append([])
	for i in mini(CELLS, indices.size()):
		var index := int(indices[i]) - 1
		if index >= 0 and index < lists.size(): lists[index].append(i)
	for list in lists: countries.append(PackedInt32Array(list))

