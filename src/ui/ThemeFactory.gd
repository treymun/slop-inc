class_name ThemeFactory
extends RefCounted

## Cohesive "Dark-Field Biosurveillance" visual theme for Clade Zero.
## Zero generic default Godot widgets; unified precision glass panels, typography, and color hierarchy.

const COL_BG_DEEP := Color(0.027, 0.055, 0.082, 1.0)
const COL_PANEL := Color(0.047, 0.086, 0.122, 0.92)
const COL_PANEL_SOLID := Color(0.055, 0.098, 0.137, 0.98)
const COL_PANEL_ALT := Color(0.070, 0.122, 0.168, 0.92)
const COL_BORDER := Color(0.165, 0.295, 0.390, 0.85)
const COL_BORDER_BRIGHT := Color(0.320, 0.620, 0.780, 0.95)
const COL_TEXT := Color(0.890, 0.935, 0.965, 1.0)
const COL_TEXT_MUTED := Color(0.560, 0.675, 0.755, 1.0)
const COL_AMBER := Color(1.000, 0.640, 0.180, 1.0)
const COL_CRIMSON := Color(0.950, 0.220, 0.260, 1.0)
const COL_CYAN := Color(0.240, 0.840, 0.960, 1.0)
const COL_EMERALD := Color(0.240, 0.860, 0.560, 1.0)
const COL_VIOLET := Color(0.720, 0.450, 0.980, 1.0)

static var _font_display: Font = null
static var _font_display_bold: Font = null
static var _font_body: Font = null
static var _font_body_semi: Font = null
static var _font_mono: Font = null
static var _theme_cache: Theme = null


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


static func make_panel_style(bg: Color = COL_PANEL, border: Color = COL_BORDER, radius: int = 5, border_w: int = 1, pad_h: int = 12, pad_v: int = 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.42)
	sb.shadow_size = 8
	sb.shadow_offset = Vector2(0, 3)
	return sb


static func make_button_style(bg: Color, border: Color, radius: int = 4, border_w: int = 1) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


static func style_accent_button(btn: Button, accent: Color = COL_AMBER, font_sz: int = 16) -> void:
	btn.add_theme_font_override("font", font_display_bold())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color(0.98, 0.99, 1.0))
	btn.add_theme_color_override("font_hover_color", Color(1.0, 1.0, 1.0))
	btn.add_theme_color_override("font_disabled_color", Color(0.45, 0.52, 0.58))
	btn.add_theme_stylebox_override("normal", make_button_style(Color(accent.r * 0.24, accent.g * 0.24, accent.b * 0.24, 0.94), accent, 5, 2))
	btn.add_theme_stylebox_override("hover", make_button_style(Color(accent.r * 0.38, accent.g * 0.38, accent.b * 0.38, 0.98), accent.lightened(0.25), 5, 2))
	btn.add_theme_stylebox_override("pressed", make_button_style(Color(accent.r * 0.50, accent.g * 0.50, accent.b * 0.50, 1.0), Color.WHITE, 5, 2))
	btn.add_theme_stylebox_override("disabled", make_button_style(Color(0.08, 0.11, 0.14, 0.72), Color(0.18, 0.24, 0.30, 0.65), 5, 1))


static func style_ghost_button(btn: Button, font_sz: int = 14) -> void:
	btn.add_theme_font_override("font", font_body_semi())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", COL_TEXT)
	btn.add_theme_color_override("font_hover_color", COL_CYAN)
	btn.add_theme_stylebox_override("normal", make_button_style(Color(0.06, 0.11, 0.16, 0.82), COL_BORDER, 4, 1))
	btn.add_theme_stylebox_override("hover", make_button_style(Color(0.10, 0.18, 0.25, 0.95), COL_BORDER_BRIGHT, 4, 1))
	btn.add_theme_stylebox_override("pressed", make_button_style(Color(0.14, 0.25, 0.34, 1.0), COL_CYAN, 4, 1))
	btn.add_theme_stylebox_override("disabled", make_button_style(Color(0.05, 0.08, 0.11, 0.55), Color(0.14, 0.20, 0.26, 0.45), 4, 1))


static func get_theme() -> Theme:
	if _theme_cache != null:
		return _theme_cache
	var t := Theme.new()
	t.default_font = font_body()
	t.default_font_size = 14

	t.set_color("font_color", "Label", COL_TEXT)
	t.set_color("font_color", "Button", COL_TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", COL_CYAN)
	t.set_color("font_disabled_color", "Button", Color(0.42, 0.50, 0.56))

	t.set_stylebox("panel", "PanelContainer", make_panel_style())
	t.set_stylebox("panel", "Panel", make_panel_style())
	t.set_stylebox("normal", "Button", make_button_style(Color(0.07, 0.13, 0.18, 0.88), COL_BORDER, 4, 1))
	t.set_stylebox("hover", "Button", make_button_style(Color(0.11, 0.20, 0.28, 0.96), COL_BORDER_BRIGHT, 4, 1))
	t.set_stylebox("pressed", "Button", make_button_style(Color(0.15, 0.28, 0.38, 1.0), COL_CYAN, 4, 1))
	t.set_stylebox("disabled", "Button", make_button_style(Color(0.05, 0.08, 0.11, 0.60), Color(0.14, 0.21, 0.27, 0.50), 4, 1))
	t.set_stylebox("focus", "Button", make_button_style(Color(0.10, 0.19, 0.27, 0.92), COL_CYAN, 4, 1))

	# LineEdit
	t.set_stylebox("normal", "LineEdit", make_button_style(Color(0.04, 0.08, 0.12, 0.95), COL_BORDER, 4, 1))
	t.set_stylebox("focus", "LineEdit", make_button_style(Color(0.05, 0.10, 0.15, 0.98), COL_CYAN, 4, 2))
	t.set_color("font_color", "LineEdit", COL_TEXT)
	t.set_color("font_placeholder_color", "LineEdit", COL_TEXT_MUTED)

	# ProgressBar
	var pb_bg := StyleBoxFlat.new()
	pb_bg.bg_color = Color(0.03, 0.06, 0.09, 0.95)
	pb_bg.border_color = COL_BORDER
	pb_bg.set_border_width_all(1)
	pb_bg.set_corner_radius_all(3)
	var pb_fill := StyleBoxFlat.new()
	pb_fill.bg_color = COL_CYAN
	pb_fill.set_corner_radius_all(2)
	t.set_stylebox("background", "ProgressBar", pb_bg)
	t.set_stylebox("fill", "ProgressBar", pb_fill)

	# TooltipPanel
	t.set_stylebox("panel", "TooltipPanel", make_panel_style(Color(0.04, 0.07, 0.11, 0.97), COL_BORDER_BRIGHT, 4, 1, 10, 8))
	t.set_color("font_color", "TooltipLabel", COL_TEXT)
	t.set_font("font", "TooltipLabel", font_body())
	t.set_font_size("font_size", "TooltipLabel", 13)

	_theme_cache = t
	return t
