extends TextureRect
## A silent camera. The programme's own player owns speech and pause.
const Stage := preload("res://src/broadcast/Studio.gd")
const Library := preload("res://src/broadcast/StudioLibrary.gd")
const Lens := preload("res://assets/shaders/studio_camera.gdshader")
var studio: Stage
var port: SubViewport
var lens := ShaderMaterial.new()
var edition := ""
var _current: Dictionary
var _clock := -.1
var _full := false
var _steady := true
var _calm := true


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	lens.shader = Lens
	material = lens
	resized.connect(_size)


func build(era: String, library: Library = null) -> void:
	if edition == era and port: return
	shut()
	edition = era
	_full = bool(GameState.settings.get("map_detail",true))
	_steady = bool(GameState.settings.get("reduced_motion",false))
	_calm = _steady or bool(GameState.settings.get("reduce_flashing",false))
	lens.set_shader_parameter("generation",{"e1919":0,"e2019":1,"modern":2}[era])
	lens.set_shader_parameter("action",.0 if _calm else 1.)
	lens.set_shader_parameter("hdr",1. if get_viewport().use_hdr_2d else .0)
	lens.set_shader_parameter("speckle",1. if GameState.settings.get("film_grain",true) else .0)
	port = SubViewport.new()
	port.own_world_3d = true
	port.render_target_update_mode = SubViewport.UPDATE_DISABLED
	port.gui_disable_input = true
	port.msaa_3d = Viewport.MSAA_2X if _full else Viewport.MSAA_DISABLED
	port.positional_shadow_atlas_size = 2048 if _full else 1024
	port.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	add_child(port)
	_size()
	studio = Stage.new()
	if library: studio.reader.library = library
	port.add_child(studio)
	studio.build(era,_full)
	texture = port.get_texture()


func _size() -> void:
	if not port: return
	var w := clampf(size.x,492.,1420.) * (1.089 if _full else .783)
	port.size = Vector2i(roundi(w),roundi(w*maxf(.39,size.y/maxf(size.x,1.))))


func display(item: Dictionary, guide: Dictionary, index: int) -> void:
	_current = item
	studio.page(item,guide,index)
	_clock = -.1
	lens.set_shader_parameter("frame_id",float(absi(hash(item.id)) % 701))
	lens.set_shader_parameter("loss",clampf(1.-studio._received,.0,.956))
	lens.set_shader_parameter("mute", 1. if item.role=="signoff" else .0)


func expose(seconds: float, cue: String, audio: float, away: bool, force := false) -> void:
	if not visible or not studio: return
	var rate := 18.0 if edition=="e1919" or _steady else (30. if _full else 24.)
	if not force and floorf(seconds*rate) == floorf(_clock*rate): return
	_clock = seconds
	project(seconds)
	studio.expose(seconds,cue,audio,away)
	port.render_target_update_mode = SubViewport.UPDATE_ONCE


func project(seconds: float) -> void:
	lens.set_shader_parameter("elapsed",seconds)
	lens.set_shader_parameter("noise_time",.0 if _calm else seconds)


func shut() -> void:
	if port:
		texture = null
		port.render_target_update_mode = SubViewport.UPDATE_DISABLED
		port.free()
		port=null
		studio=null
	_current={}
	edition = ""
