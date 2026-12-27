extends Control

## Both views share one material. This is a visualisation of the current
## region, so opening it never advances simulation time or draws from its RNG.
const CITY_SHADER := preload("res://assets/shaders/city_window.gdshader")
const HERITAGE := {
	"fra":1, "gbr":4, "egy":7, "tur":7, "irn":7, "irq":7, "syr":7, "mar":7,
	"tun":7, "dza":7, "pak":7, "uzb":7, "rus":8, "ukr":8, "blr":8, "tha":11,
	"khm":11, "mmr":11, "btn":11, "lao":11, "npl":11, "tib":11, "aut":13,
	"cze":13, "swe":13, "est":13, "bel":13, "hun":13, "dnk":13, "irl":13,
	"nld":13, "che":13, "pol":13, "ita":13, "esp":13, "nor":13, "prt":13
}
const MODERN := {
	"jpn":2, "can":3, "gul":5, "usa":6, "chn":9, "deu":10, "mys":12,
	"bra":14, "aus":15, "kor":3, "nzl":3, "twn":6, "sau":7, "ind":7
}
const ARCHIVE := {
	"deu":13, "can":13, "aus":13, "jpn":11, "chn":11, "kor":11, "sau":7, "ind":7
}
const MOUNTAIN_CITIES := [
	"afg", "arm", "bol", "bra", "btn", "che", "chl", "geo", "grl", "irn",
	"isl", "ita", "jpn", "kaz", "kgz", "kor", "mex", "mng", "npl", "tib", "tjk"
]

var city: String
var thumbnail := ColorRect.new()
var _mat := ShaderMaterial.new()
var _window := PanelContainer.new()
var _name := Label.new()
var _details := Label.new()
var _region := ""
var _target: Vector3
var _current: Vector3


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat.shader = CITY_SHADER
	thumbnail.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	thumbnail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	thumbnail.material = _mat


func _ready() -> void:
	_window.visible = false
	_window.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(
		ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 10, 8))
	add_child(_window)
	_window.add_to_group("country_panorama")
	var body := VBoxContainer.new()
	body.add_theme_constant_override("separation", 6)
	_window.add_child(body)
	var top := HBoxContainer.new()
	body.add_child(top)
	_name.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_name.add_theme_font_size_override("font_size", 18)
	_name.clip_text = true
	_name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(_name)
	var close := Button.new()
	close.text = "CLOSE"
	ThemeFactory.style_ghost_button(close, 11)
	close.pressed.connect(_window.hide)
	top.add_child(close)
	var panorama := ColorRect.new()
	panorama.material = _mat
	panorama.set_instance_shader_parameter("caption", 0.0)
	panorama.size_flags_vertical = Control.SIZE_EXPAND_FILL
	panorama.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	panorama.gui_input.connect(func(event: InputEvent):
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			panorama.accept_event()
			_window.hide()
	)
	body.add_child(panorama)
	_details.add_theme_font_override("font", ThemeFactory.font_caps())
	_details.add_theme_font_size_override("font_size", 12)
	_details.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_details.clip_text = true
	_details.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	body.add_child(_details)
	visibility_changed.connect(func():
		if not is_visible_in_tree():
			_window.hide()
	)


func toggle_panorama() -> void:
	_window.visible = not _window.visible
	if _window.visible:
		_position_window()


func show_thumbnail(enabled: bool) -> void:
	thumbnail.visible = enabled
	if not enabled:
		_window.hide()


func _position_window() -> void:
	var available_h := get_viewport_rect().size.y - global_position.y - 172.0
	var w := minf(minf(928.0, global_position.x - 54.0), available_h * 2.13)
	# Keep the map around the panorama usable. It follows UI scaling,
	# window resizing and the inspector's entrance animation.
	_window.size = Vector2(maxf(240.0,w), maxf(112.0,w/2.13) + 72.0)
	_window.position = Vector2(-_window.size.x - 27.0, -14.0)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	if _window.visible:
		_position_window()
	if _current != _target:
		_current = _current.lerp(_target, 1.0 - exp(-3.6 * delta))
		if _current.distance_squared_to(_target) < 0.00001:
			_current = _target
		_apply_lighting()


func _apply_lighting() -> void:
	_mat.set_shader_parameter("sunlight", _current.x)
	_mat.set_shader_parameter("rain", _current.y)
	_mat.set_shader_parameter("outage", _current.z)


func update_view(data: SimData, state: SimState, rid: String, loss: float, active: float, cured: float, risen: float) -> void:
	var r: Dictionary = data.region_by_id[rid]
	var rs: Dictionary = state.regions[rid]
	var old := EraStyle.is_1919()
	var climate := str(r["climate"])
	var cold := climate == "polar"
	var arid := climate == "arid"
	var city_seed := float(rid.hash() % 997)
	if _region != rid:
		city = str(SimFlavor.place(data, rid)[0])
		_name.text = "%s  /  %s" % [city.to_upper(), str(r["name"]).to_upper()]
		var landmark := int((ARCHIVE if old else MODERN).get(rid, HERITAGE.get(rid,0)))
		var urban := clampf(float(r["density"]) * 0.54 + float(r["infrastructure"]) * 0.55, 0.05, 1.0)
		if rid in ["grl", "isl", "pac", "btn", "png", "mng", "lso", "blz"]:
			urban *= 0.27
		elif rid in ["fra", "cze", "aut", "irl", "nld", "bel", "che", "nor", "dnk", "est"]:
			urban *= 0.45
		elif rid in ["usa", "gul", "jpn", "chn", "mys", "twn", "kor", "can"]:
			urban = 1.0
		var crossing := 0
		if rid in ["usa","gbr"] or (not old and rid in ["jpn","chn","tur","can","kor","idn","ind","prt"]):
			crossing = 1
		elif urban < 0.29 or rid in ["aus","nzl","bra","pac","cbn","phl","grc","pan"]:
			crossing = 2
		elif rid not in ["fra","aut","cze","deu"] and int(city_seed)%2 == 1:
			crossing = 3
		var relief := 0.78 if rid in MOUNTAIN_CITIES else fmod(city_seed,13.0)*0.019
		_mat.set_shader_parameter("city_seed", city_seed)
		_mat.set_shader_parameter("landmark", landmark)
		_mat.set_shader_parameter("crossing", crossing)
		_mat.set_shader_parameter("urban", urban)
		_mat.set_shader_parameter("mountains", relief)
		_mat.set_shader_parameter("arid", float(arid))
		_mat.set_shader_parameter("polar", float(cold))
		_mat.set_shader_parameter("old_world", float(old))

	# Same 30-day rotation and seasonal declination as the world view.
	var uv: Array = r["uv_center"]
	var lat := deg_to_rad(82.5 - float(uv[1]) * 139.0)
	var lon := (float(uv[0]) - 0.5) * TAU
	var day := float(state.tick) / 6.0
	var dec := deg_to_rad(-23.44 * cos(TAU*(82.0+day)/365.0))
	var sun_lon := -fmod(day / 30.0, 1.0)*TAU + PI*0.5
	var sun := sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(lon-sun_lon)
	if not bool(GameState.settings.get("daynight", true)):
		sun = -1.0
	var wet := 0.0
	if bool(GameState.settings.get("weather", true)) and not arid:
		var front := sin(city_seed+day*0.41)*0.62 + cos(city_seed*2.0+day*0.13)*0.38
		wet = smoothstep(0.07 if climate in ["maritime","tropical"] else 0.33, 0.89, front)
	var fallen := int(rs.get("govt_stage", 0)) >= 7
	var outage := WorldMapView.district_outage(float(rs.get("eco_idx", 1.0)), loss, fallen)
	var reduced := bool(GameState.settings.get("reduced_motion", false))
	_target = Vector3(sun, wet, outage)
	if _region != rid or reduced:
		_current = _target
		_apply_lighting()
	_region = rid
	_mat.set_shader_parameter("motion", float(not reduced))
	_mat.set_shader_parameter("high_contrast", float(bool(GameState.settings.get("high_contrast", false))))
	_mat.set_shader_parameter("emergency", sqrt(clampf(active*2.0, 0.0, 1.0)))
	_mat.set_shader_parameter("recovery", smoothstep(0.01, 0.55, cured))
	_mat.set_shader_parameter("risen", smoothstep(0.001,0.23,risen))
	_mat.set_shader_parameter("smoke", maxf(0.9 if fallen else 0.0, smoothstep(0.10,0.73,loss)))
	var light := ("DAYLIGHT" if sun > 0.20 else "TWILIGHT") if sun > -0.21 else "NIGHT"
	var sky := ("SNOW" if cold else "RAIN") if wet > 0.37 else light
	var grid := "BLACKOUT" if outage > 0.83 else ("POWER CUTS" if outage > 0.19 else "POWER ON")
	if old:
		grid = "DARK STREETS" if outage > 0.19 else "STREET LAMPS"
	var traffic := "STREETS EMPTY" if outage > 0.86 else ("LIGHT TRAFFIC" if outage > 0.33 else "TRAFFIC MOVING")
	_details.text = "DAY %d   ·   %s   ·   %s   ·   %s" % [state.get_day(), sky, grid, traffic]
	_details.tooltip_text = _details.text
