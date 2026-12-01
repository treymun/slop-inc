class_name ThemeFactory
extends RefCounted

## Handcrafted Dark-Charcoal Obsidian & Machined Titanium Strategy Theme for Clade Zero.
## Cohesive commercial PC strategy craft: warm gunmetal surfaces, crisp hairline dividers,
## custom sliders/scrollbars/switches, typographic hierarchy, and purposeful semantic accents.

# Grounded Warm-Charcoal & Machined Steel Surface Ladder (zero generic SaaS blue-grey!)
const COL_BG_DEEP := Color(0.048, 0.055, 0.068, 1.0)
const COL_PANEL := Color(0.082, 0.092, 0.110, 0.95)
const COL_PANEL_SOLID := Color(0.092, 0.103, 0.122, 0.98)
const COL_PANEL_ALT := Color(0.118, 0.132, 0.155, 0.97)
const COL_PANEL_WELL := Color(0.058, 0.066, 0.080, 0.96)
const COL_BORDER := Color(0.205, 0.232, 0.272, 0.88)
const COL_BORDER_BRIGHT := Color(0.340, 0.382, 0.440, 0.94)
const COL_HAIRLINE := Color(0.240, 0.270, 0.315, 0.45)
const COL_TEXT := Color(0.922, 0.935, 0.952, 1.0)
const COL_TEXT_MUTED := Color(0.565, 0.610, 0.668, 1.0)

# Purposeful Plague Inc-inspired semantic accents
const COL_CRIMSON := Color(0.820, 0.125, 0.155, 1.0)     # Infection / Disease / Primary CTA
const COL_CRIMSON_HOT := Color(0.985, 0.245, 0.215, 1.0) # High-contrast Infected telemetry
const COL_AMBER := Color(0.890, 0.545, 0.135, 1.0)       # Mutagen Points / Severity
const COL_CYAN := Color(0.145, 0.640, 0.910, 1.0)        # Cure / World / Science
const COL_EMERALD := Color(0.190, 0.745, 0.465, 1.0)     # Fungus / Open / Unlocked
const COL_VIOLET := Color(0.650, 0.350, 0.890, 1.0)      # Spontaneous Mutation

static var _font_display: Font = null
static var _font_display_bold: Font = null
static var _font_body: Font = null
static var _font_body_semi: Font = null
static var _font_mono: Font = null
static var _theme_cache: Theme = null
static var _backdrop_shader: Shader = null
static var _grabber_tex: Texture2D = null
static var _grabber_hl_tex: Texture2D = null


static func font_display() -> Font:
	if _font_display == null:
		_font_display = _load_font("res://assets/fonts/Rajdhani-SemiBold.ttf")
	return _font_display


static func font_display_bold() -> Font:
	if _font_display_bold == null:
		_font_display_bold = _load_font("res://assets/fonts/Rajdhani-Bold.ttf")
	return _font_display_bold


static func font_body() -> Font:
	if _font_body == null:
		_font_body = _load_font("res://assets/fonts/Barlow-Regular.ttf")
	return _font_body


static func font_body_semi() -> Font:
	if _font_body_semi == null:
		_font_body_semi = _load_font("res://assets/fonts/Barlow-SemiBold.ttf")
	return _font_body_semi


static func font_mono() -> Font:
	if _font_mono == null:
		_font_mono = _load_font("res://assets/fonts/IBMPlexMono-Medium.ttf")
	return _font_mono


static func _load_font(path: String) -> Font:
	if DisplayServer.get_name() == "headless":
		return ThemeDB.fallback_font
	if ResourceLoader.exists(path):
		var f: Resource = ResourceLoader.load(path)
		if f is Font:
			return f as Font
	var ff := FontFile.new()
	if ff.load_dynamic_font(path) == OK:
		return ff
	return ThemeDB.fallback_font


static func make_backdrop(accent: Color = Color(0.42, 0.06, 0.09, 0.11)) -> ColorRect:
	## Reusable machined dark-field studio backdrop for full-screen interfaces.
	var rect := ColorRect.new()
	rect.color = COL_BG_DEEP
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if DisplayServer.get_name() != "headless":
		if _backdrop_shader == null and ResourceLoader.exists("res://assets/shaders/ui_backdrop.gdshader"):
			_backdrop_shader = load("res://assets/shaders/ui_backdrop.gdshader")
		if _backdrop_shader != null:
			var mat := ShaderMaterial.new()
			mat.shader = _backdrop_shader
			mat.set_shader_parameter("accent_glow", accent)
			rect.material = mat
	return rect


static func make_divider(vertical: bool = false, col: Color = COL_HAIRLINE) -> ColorRect:
	var r := ColorRect.new()
	r.color = col
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if vertical:
		r.custom_minimum_size = Vector2(1, 16)
		r.size_flags_vertical = Control.SIZE_EXPAND_FILL
	else:
		r.custom_minimum_size = Vector2(16, 1)
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return r


static func make_section_header(title_s: String, accent: Color = COL_TEXT_MUTED) -> Control:
	## Crisp editorial section header with small accent pip + subtle rule.
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	var pip := ColorRect.new()
	pip.color = accent
	pip.custom_minimum_size = Vector2(3, 13)
	pip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(pip)
	var lbl := Label.new()
	lbl.text = title_s.to_upper()
	lbl.add_theme_font_override("font", font_display_bold())
	lbl.add_theme_font_size_override("font_size", 14)
	lbl.add_theme_color_override("font_color", COL_TEXT if accent != COL_TEXT_MUTED else COL_TEXT_MUTED)
	h.add_child(lbl)
	var line := ColorRect.new()
	line.color = COL_HAIRLINE
	line.custom_minimum_size = Vector2(12, 1)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(line)
	return h


static func make_panel_style(bg: Color = COL_PANEL, border: Color = COL_BORDER, radius: int = 2, border_w: int = 1, pad_h: int = 14, pad_v: int = 11) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.border_width_left = border_w
	sb.border_width_right = border_w
	sb.border_width_bottom = border_w
	sb.border_width_top = maxi(border_w, 2)
	sb.set_corner_radius_all(mini(radius, 3))
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.50)
	sb.shadow_size = 12
	sb.shadow_offset = Vector2(0, 4)
	return sb


static func make_accent_card_style(bg: Color, accent: Color, pad_h: int = 16, pad_v: int = 14) -> StyleBoxFlat:
	## Matte steel panel with crisp colored top strip (zero glowing neon box border!).
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = COL_BORDER_BRIGHT
	sb.border_width_left = 1
	sb.border_width_right = 1
	sb.border_width_bottom = 1
	sb.border_width_top = 3
	# Godot StyleBoxFlat uses a single border_color, so keep it restrained & use subtle dark border + inner accent strip when needed
	sb.border_color = Color(accent.r * 0.65 + 0.16, accent.g * 0.65 + 0.16, accent.b * 0.65 + 0.18, 0.78)
	sb.set_corner_radius_all(2)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.45)
	sb.shadow_size = 10
	sb.shadow_offset = Vector2(0, 3)
	return sb


static func make_well_style(pad_h: int = 12, pad_v: int = 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = COL_PANEL_WELL
	sb.border_color = Color(0.16, 0.18, 0.21, 0.85)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(2)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return sb


static func make_button_style(bg: Color, border: Color, radius: int = 2, border_w: int = 1, pad_h: int = 14, pad_v: int = 7) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(mini(radius, 3))
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return sb


static func style_accent_button(btn: Button, accent: Color = COL_CRIMSON, font_sz: int = 16) -> void:
	btn.add_theme_font_override("font", font_display_bold())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color.WHITE)
	btn.add_theme_color_override("font_hover_color", Color.WHITE)
	btn.add_theme_color_override("font_pressed_color", Color.WHITE)
	btn.add_theme_color_override("font_disabled_color", Color(0.42, 0.46, 0.52))
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var fill_n := Color(accent.r * 0.72, accent.g * 0.72, accent.b * 0.72, 0.98)
	var fill_h := Color(accent.r * 0.92, accent.g * 0.92, accent.b * 0.92, 1.0)
	var fill_p := accent.lightened(0.08)
	var rim := accent.lightened(0.32)
	var sb_n := make_button_style(fill_n, Color(rim.r, rim.g, rim.b, 0.55), 2, 1)
	sb_n.border_width_top = 2
	var sb_h := make_button_style(fill_h, Color(rim.r, rim.g, rim.b, 0.90), 2, 1)
	sb_h.border_width_top = 2
	var sb_p := make_button_style(fill_p, Color.WHITE, 2, 1)
	var sb_d := make_button_style(Color(0.10, 0.11, 0.13, 0.78), Color(0.18, 0.21, 0.25, 0.60), 2, 1)
	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_p)
	btn.add_theme_stylebox_override("disabled", sb_d)
	btn.add_theme_stylebox_override("focus", sb_h)


static func style_ghost_button(btn: Button, font_sz: int = 14) -> void:
	btn.add_theme_font_override("font", font_body_semi())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", COL_TEXT)
	btn.add_theme_color_override("font_hover_color", Color.WHITE)
	btn.add_theme_color_override("font_pressed_color", Color.WHITE)
	btn.add_theme_color_override("font_disabled_color", Color(0.40, 0.44, 0.50))
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	btn.add_theme_stylebox_override("normal", make_button_style(Color(0.125, 0.140, 0.165, 0.92), COL_BORDER, 2, 1))
	btn.add_theme_stylebox_override("hover", make_button_style(Color(0.175, 0.198, 0.232, 0.98), COL_BORDER_BRIGHT, 2, 1))
	btn.add_theme_stylebox_override("pressed", make_button_style(Color(0.220, 0.248, 0.290, 1.0), Color.WHITE, 2, 1))
	btn.add_theme_stylebox_override("disabled", make_button_style(Color(0.08, 0.09, 0.11, 0.55), Color(0.15, 0.17, 0.20, 0.42), 2, 1))
	btn.add_theme_stylebox_override("focus", make_button_style(Color(0.16, 0.18, 0.21, 0.96), COL_BORDER_BRIGHT, 2, 1))


static func style_nav_item(btn: Button, accent: Color = COL_CRIMSON, font_sz: int = 16) -> void:
	## Editorial borderless Main Menu navigation item with left highlight bar on hover (no stacked HTML boxes!).
	btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn.add_theme_font_override("font", font_display_bold())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color(0.78, 0.82, 0.87))
	btn.add_theme_color_override("font_hover_color", Color.WHITE)
	btn.add_theme_color_override("font_pressed_color", Color.WHITE)
	btn.add_theme_color_override("font_disabled_color", Color(0.36, 0.40, 0.45))
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

	var sb_n := StyleBoxFlat.new()
	sb_n.bg_color = Color(0.08, 0.095, 0.115, 0.36)
	sb_n.border_color = Color(0.28, 0.32, 0.38, 0.42)
	sb_n.border_width_left = 2
	sb_n.content_margin_left = 14
	sb_n.content_margin_right = 14
	sb_n.content_margin_top = 6
	sb_n.content_margin_bottom = 6

	var sb_h := StyleBoxFlat.new()
	sb_h.bg_color = Color(0.14, 0.16, 0.195, 0.88)
	sb_h.border_color = accent
	sb_h.border_width_left = 4
	sb_h.content_margin_left = 18
	sb_h.content_margin_right = 14
	sb_h.content_margin_top = 6
	sb_h.content_margin_bottom = 6

	var sb_p := sb_h.duplicate()
	sb_p.bg_color = Color(accent.r * 0.45, accent.g * 0.45, accent.b * 0.45, 0.92)

	var sb_d := sb_n.duplicate()
	sb_d.bg_color = Color(0.06, 0.07, 0.085, 0.20)
	sb_d.border_color = Color(0.18, 0.20, 0.24, 0.25)

	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_p)
	btn.add_theme_stylebox_override("disabled", sb_d)
	btn.add_theme_stylebox_override("focus", sb_h)


static func style_list_row(btn: Button, selected: bool = false, accent: Color = COL_CRIMSON) -> void:
	## Clean borderless table / list row with hairline bottom separator (no clunky box stacks!).
	btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var sb_n := StyleBoxFlat.new()
	sb_n.bg_color = Color(accent.r * 0.35, accent.g * 0.35, accent.b * 0.35, 0.55) if selected else Color(0.09, 0.10, 0.12, 0.45)
	sb_n.border_color = accent if selected else Color(0.20, 0.23, 0.27, 0.32)
	sb_n.border_width_left = 3 if selected else 0
	sb_n.border_width_bottom = 1
	sb_n.content_margin_left = 10
	sb_n.content_margin_right = 10
	sb_n.content_margin_top = 5
	sb_n.content_margin_bottom = 5

	var sb_h := sb_n.duplicate()
	sb_h.bg_color = Color(0.16, 0.18, 0.22, 0.88)
	sb_h.border_color = COL_BORDER_BRIGHT
	sb_h.border_width_left = 3

	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_h)
	btn.add_theme_stylebox_override("focus", sb_h)


static func make_switch_button(is_on: bool, on_text: String = "ON", off_text: String = "OFF", accent: Color = COL_CYAN) -> Button:
	## Crisp machined ON/OFF toggle button replacing default ugly Godot CheckButton!
	var b := Button.new()
	b.custom_minimum_size = Vector2(82, 30)
	update_switch_button(b, is_on, on_text, off_text, accent)
	return b


static func update_switch_button(b: Button, is_on: bool, on_text: String = "ON", off_text: String = "OFF", accent: Color = COL_CYAN) -> void:
	b.text = on_text if is_on else off_text
	if is_on:
		style_accent_button(b, accent, 13)
	else:
		style_ghost_button(b, 12)
		b.add_theme_color_override("font_color", COL_TEXT_MUTED)


static func _make_grabber_texture(fill: Color, rim: Color) -> Texture2D:
	var img := Image.create(14, 18, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in range(18):
		for x in range(14):
			if x >= 1 and x <= 12 and y >= 1 and y <= 16:
				var is_edge: bool = (x == 1 or x == 12 or y == 1 or y == 16)
				img.set_pixel(x, y, rim if is_edge else fill)
	return ImageTexture.create_from_image(img)


static func get_theme() -> Theme:
	if _theme_cache != null:
		return _theme_cache
	var t := Theme.new()
	t.default_font = font_body()
	t.default_font_size = 14

	t.set_color("font_color", "Label", COL_TEXT)
	t.set_color("font_color", "Button", COL_TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", Color.WHITE)
	t.set_color("font_disabled_color", "Button", Color(0.40, 0.44, 0.50))

	t.set_stylebox("panel", "PanelContainer", make_panel_style())
	t.set_stylebox("panel", "Panel", make_panel_style())
	t.set_stylebox("normal", "Button", make_button_style(Color(0.125, 0.140, 0.165, 0.92), COL_BORDER, 2, 1))
	t.set_stylebox("hover", "Button", make_button_style(Color(0.175, 0.198, 0.232, 0.98), COL_BORDER_BRIGHT, 2, 1))
	t.set_stylebox("pressed", "Button", make_button_style(Color(0.220, 0.250, 0.292, 1.0), Color.WHITE, 2, 1))
	t.set_stylebox("disabled", "Button", make_button_style(Color(0.08, 0.09, 0.11, 0.55), Color(0.15, 0.17, 0.20, 0.42), 2, 1))
	t.set_stylebox("focus", "Button", make_button_style(Color(0.16, 0.18, 0.21, 0.96), COL_BORDER_BRIGHT, 2, 1))

	t.set_stylebox("normal", "LineEdit", make_button_style(Color(0.055, 0.062, 0.076, 0.98), COL_BORDER, 2, 1, 10, 6))
	t.set_stylebox("focus", "LineEdit", make_button_style(Color(0.070, 0.080, 0.098, 1.0), COL_CYAN, 2, 1, 10, 6))
	t.set_color("font_color", "LineEdit", COL_TEXT)
	t.set_color("font_placeholder_color", "LineEdit", COL_TEXT_MUTED)
	t.set_color("caret_color", "LineEdit", COL_CYAN)

	# Custom Precision HSlider (replaces raw grey default Godot slider!)
	var sl_bg := StyleBoxFlat.new()
	sl_bg.bg_color = Color(0.055, 0.064, 0.078, 1.0)
	sl_bg.border_color = COL_BORDER
	sl_bg.set_border_width_all(1)
	sl_bg.set_corner_radius_all(2)
	sl_bg.content_margin_top = 3
	sl_bg.content_margin_bottom = 3

	var sl_fill := StyleBoxFlat.new()
	sl_fill.bg_color = COL_CYAN
	sl_fill.set_corner_radius_all(2)

	var sl_fill_hl := StyleBoxFlat.new()
	sl_fill_hl.bg_color = COL_CYAN.lightened(0.18)
	sl_fill_hl.set_corner_radius_all(2)

	t.set_stylebox("slider", "HSlider", sl_bg)
	t.set_stylebox("grabber_area", "HSlider", sl_fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", sl_fill_hl)
	if DisplayServer.get_name() != "headless":
		if _grabber_tex == null:
			_grabber_tex = _make_grabber_texture(Color(0.84, 0.88, 0.92), Color(0.28, 0.34, 0.42))
			_grabber_hl_tex = _make_grabber_texture(Color.WHITE, COL_CYAN)
		t.set_icon("grabber", "HSlider", _grabber_tex)
		t.set_icon("grabber_highlight", "HSlider", _grabber_hl_tex)

	# Custom Thin Precision VScrollBar & HScrollBar (replaces clunky default scrollbars!)
	var sb_track := StyleBoxFlat.new()
	sb_track.bg_color = Color(0.045, 0.052, 0.064, 0.72)
	sb_track.content_margin_left = 3
	sb_track.content_margin_right = 3
	var sb_grab := StyleBoxFlat.new()
	sb_grab.bg_color = Color(0.25, 0.29, 0.35, 0.82)
	sb_grab.set_corner_radius_all(2)
	var sb_grab_h := StyleBoxFlat.new()
	sb_grab_h.bg_color = Color(0.42, 0.48, 0.56, 0.95)
	sb_grab_h.set_corner_radius_all(2)
	var sb_grab_p := StyleBoxFlat.new()
	sb_grab_p.bg_color = COL_CYAN
	sb_grab_p.set_corner_radius_all(2)
	for cls in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", cls, sb_track)
		t.set_stylebox("grabber", cls, sb_grab)
		t.set_stylebox("grabber_highlight", cls, sb_grab_h)
		t.set_stylebox("grabber_pressed", cls, sb_grab_p)

	# Progress Bar
	var pb_bg := StyleBoxFlat.new()
	pb_bg.bg_color = Color(0.05, 0.06, 0.075, 0.96)
	pb_bg.border_color = COL_BORDER
	pb_bg.set_border_width_all(1)
	pb_bg.set_corner_radius_all(2)
	var pb_fill := StyleBoxFlat.new()
	pb_fill.bg_color = COL_CYAN
	pb_fill.set_corner_radius_all(1)
	t.set_stylebox("background", "ProgressBar", pb_bg)
	t.set_stylebox("fill", "ProgressBar", pb_fill)

	t.set_stylebox("panel", "TooltipPanel", make_panel_style(Color(0.065, 0.075, 0.092, 0.98), COL_BORDER_BRIGHT, 2, 1, 10, 8))
	t.set_color("font_color", "TooltipLabel", COL_TEXT)
	t.set_font("font", "TooltipLabel", font_body())
	t.set_font_size("font_size", "TooltipLabel", 13)

	_theme_cache = t
	return t
