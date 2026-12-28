extends SceneTree

## Pack the reusable cast. Run with --headless --path . --script
## tools/station/build_studio_cast.gd -- <working_dir> [names...]
const TARGET := "res://assets/station/on_air/"
const FACE := preload("res://assets/shaders/portrait.gdshader")
var folder: String
var input: FileAccess
var role: String


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	folder = args[0]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(TARGET))
	var who := args.slice(1)
	if who.is_empty(): who = ["park", "cole", "ellis", "morgan", "hart", "bell"]
	for name in who:
		role = name
		if not _pack_role():
			quit(1)
			return
	quit(0)


func _texture(desc: Dictionary) -> PortableCompressedTexture2D:
	var image := Image.load_from_file(folder.path_join(desc.image))
	if desc.kind in ["hair", "brow", "lashes"]:
		image.fix_alpha_edges()
	image.generate_mipmaps()
	var map := PortableCompressedTexture2D.new()
	map.keep_compressed_buffer = true
	# Keep the 2K portrait and all mip levels resident in BC7 on Windows.
	map.create_from_image(image, PortableCompressedTexture2D.COMPRESSION_MODE_BPTC)
	map.resource_name = desc.kind
	return map


func _material(desc: Dictionary) -> Material:
	var map := _texture(desc)
	if desc.kind == "skin":
		var portrait := ShaderMaterial.new()
		portrait.shader = FACE
		portrait.set_shader_parameter("skin", map)
		return portrait
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = map
	mat.albedo_color = Color(desc.color)
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = .76
	mat.metallic_specular = .15
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	match desc.kind:
		"hair", "brow", "lashes":
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			mat.alpha_scissor_threshold = .32 if desc.kind == "hair" else .24
			mat.roughness = .667
		"iris":
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			mat.alpha_scissor_threshold = .18
			mat.roughness = .32
			mat.metallic_specular = .47
		"enamel", "tongue":
			mat.roughness = .54
			mat.metallic_specular = .14
		"suit":
			var tint := {"park":"ccf0ff", "cole":"adcaff", "ellis":"f5ab87", "hart":"eedac1", "bell":"8e9593", "morgan":"c0e6dc"}
			mat.albedo_color = Color(tint[role])
	return mat


func _points(n: int) -> PackedVector3Array:
	return input.get_buffer(n * 12).to_vector3_array()


func _model(desc: Dictionary) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	mesh.resource_name = role.capitalize() + " " + str(desc.kind)
	mesh.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var n := int(desc.vertices)
	arrays[Mesh.ARRAY_VERTEX] = _points(n)
	arrays[Mesh.ARRAY_NORMAL] = _points(n)
	arrays[Mesh.ARRAY_TEX_UV] = input.get_buffer(n * 8).to_vector2_array()
	arrays[Mesh.ARRAY_COLOR] = input.get_buffer(n * 16).to_color_array()
	arrays[Mesh.ARRAY_INDEX] = input.get_buffer(int(desc.triangles) * 12).to_int32_array()
	var shapes: Array[Array] = []
	for label in desc.poses:
		mesh.add_blend_shape(label)
		var pose := []
		pose.resize(Mesh.ARRAY_MAX)
		pose[Mesh.ARRAY_VERTEX] = _points(n)
		pose[Mesh.ARRAY_NORMAL] = _points(n)
		shapes.append(pose)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, shapes)
	mesh.surface_set_material(0, _material(desc))
	var actor := MeshInstance3D.new()
	actor.name = desc.kind
	actor.mesh = mesh
	actor.extra_cull_margin = .12
	if desc.kind in ["iris","lashes","brow","tongue","enamel"]:
		actor.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return actor


func _pack_role() -> bool:
	var path := folder.path_join(role)
	var data := JSON.parse_string(FileAccess.get_file_as_string(path + ".json")) as Dictionary
	input = FileAccess.open(path + ".meshdata", FileAccess.READ)
	if input == null: return false
	var body := Node3D.new()
	body.name = role.capitalize()
	body.set_meta("eye", Vector3(data.eye[0],data.eye[1],data.eye[2]))
	body.set_meta("lead", float(data.pose))
	var head := Node3D.new()
	head.name = "Head"
	body.add_child(head)
	head.owner = body
	for piece in data.parts:
		var part := _model(piece)
		(head if piece.head else body).add_child(part)
		part.owner = body
	assert(input.get_position() == input.get_length())
	input.close()
	var scene := PackedScene.new()
	var result := scene.pack(body)
	if result == OK:
		result = ResourceSaver.save(scene, TARGET + role + ".scn", ResourceSaver.FLAG_COMPRESS)
	body.free()
	print(role, " ", error_string(result))
	return result == OK
