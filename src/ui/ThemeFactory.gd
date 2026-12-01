class_name ThemeFactory
extends RefCounted

## Matte Brushed-Steel & Clinical Bio-Command Theme for Clade Zero.
## Grounded, tactile commercial strategy aesthetic (inspired by Plague Inc: Evolved PC)
## — zero neon-outlined SaaS cards.

const COL_BG_DEEP := Color(0.055, 0.074, 0.098, 1.0)
const COL_PANEL := Color(0.082, 0.104, 0.132, 0.94)
const COL_PANEL_SOLID := Color(0.092, 0.116, 0.146, 0.98)
const COL_PANEL_ALT := Color(0.115, 0.142, 0.176, 0.96)
const COL_BORDER := Color(0.220, 0.275, 0.335, 0.90)
const COL_BORDER_BRIGHT := Color(0.360, 0.435, 0.515, 0.95)
const COL_TEXT := Color(0.925, 0.945, 0.968, 1.0)
const COL_TEXT_MUTED := Color(0.580, 0.650, 0.720, 1.0)

# Purposeful Plague Inc-inspired semantic accents
const COL_CRIMSON := Color(0.860, 0.145, 0.175, 1.0)     # Infection / Disease / Lethality
const COL_CRIMSON_HOT := Color(1.000, 0.240, 0.220, 1.0) # Bright Infected numbers
const COL_AMBER := Color(0.920, 0.560, 0.130, 1.0)       # Mutagen Points / Severity
const COL_CYAN := Color(0.150, 0.660, 0.940, 1.0)        # Cure / World / Science
const COL_EMERALD := Color(0.200, 0.780, 0.480, 1.0)     # Fungus / Unlocks / Open status
const COL_VIOLET := Color(0.680, 0.360, 0.920, 1.0)      # Spontaneous Mutation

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


static func make_panel_style(bg: Color = COL_PANEL, border: Color = COL_BORDER, radius: int = 2, border_w: int = 1, pad_h: int = 12, pad_v: int = 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.border_width_left = border_w
	sb.border_width_right = border_w
	sb.border_width_bottom = border_w
	sb.border_width_top = maxi(border_w, 2) # Subtle tactile top machined bevel rim
	sb.set_corner_radius_all(mini(radius, 3))
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.52)
	sb.shadow_size = 10
	sb.shadow_offset = Vector2(0, 4)
	return sb


static func make_button_style(bg: Color, border: Color, radius: int = 2, border_w: int = 1) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(mini(radius, 3))
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 7
	sb.content_margin_bottom = 7
	return sb


static func style_accent_button(btn: Button, accent: Color = COL_CRIMSON, font_sz: int = 16) -> void:
	btn.add_theme_font_override("font", font_display_bold())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color.WHITE)
	btn.add_theme_color_override("font_hover_color", Color.WHITE)
	btn.add_theme_color_override("font_disabled_color", Color(0.45, 0.50, 0.56))
	var fill_n := Color(accent.r * 0.68, accent.g * 0.68, accent.b * 0.68, 0.96)
	var fill_h := Color(accent.r * 0.88, accent.g * 0.88, accent.b * 0.88, 1.0)
	var fill_p := accent.lightened(0.08)
	var rim := accent.lightened(0.28)
	btn.add_theme_stylebox_override("normal", make_button_style(fill_n, Color(rim.r, rim.g, rim.b, 0.65), 2, 1))
	btn.add_theme_stylebox_override("hover", make_button_style(fill_h, rim, 2, 1))
	btn.add_theme_stylebox_override("pressed", make_button_style(fill_p, Color.WHITE, 2, 1))
	btn.add_theme_stylebox_override("disabled", make_button_style(Color(0.11, 0.13, 0.16, 0.78), Color(0.20, 0.24, 0.29, 0.60), 2, 1))


static func style_ghost_button(btn: Button, font_sz: int = 14) -> void:
	btn.add_theme_font_override("font", font_body_semi())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", COL_TEXT)
	btn.add_theme_color_override("font_hover_color", Color.WHITE)
	btn.add_theme_stylebox_override("normal", make_button_style(Color(0.125, 0.155, 0.192, 0.92), COL_BORDER, 2, 1))
	btn.add_theme_stylebox_override("hover", make_button_style(Color(0.175, 0.215, 0.265, 0.98), COL_BORDER_BRIGHT, 2, 1))
	btn.add_theme_stylebox_override("pressed", make_button_style(Color(0.220, 0.270, 0.330, 1.0), Color.WHITE, 2, 1))
	btn.add_theme_stylebox_override("disabled", make_button_style(Color(0.08, 0.10, 0.12, 0.58), Color(0.16, 0.20, 0.24, 0.45), 2, 1))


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
	t.set_color("font_disabled_color", "Button", Color(0.42, 0.48, 0.54))

	t.set_stylebox("panel", "PanelContainer", make_panel_style())
	t.set_stylebox("panel", "Panel", make_panel_style())
	t.set_stylebox("normal", "Button", make_button_style(Color(0.125, 0.155, 0.192, 0.92), COL_BORDER, 2, 1))
	t.set_stylebox("hover", "Button", make_button_style(Color(0.180, 0.220, 0.270, 0.98), COL_BORDER_BRIGHT, 2, 1))
	t.set_stylebox("pressed", "Button", make_button_style(Color(0.220, 0.275, 0.335, 1.0), Color.WHITE, 2, 1))
	t.set_stylebox("disabled", "Button", make_button_style(Color(0.08, 0.10, 0.12, 0.58), Color(0.16, 0.20, 0.24, 0.45), 2, 1))
	t.set_stylebox("focus", "Button", make_button_style(Color(0.16, 0.20, 0.25, 0.96), COL_BORDER_BRIGHT, 2, 1))

	t.set_stylebox("normal", "LineEdit", make_button_style(Color(0.06, 0.08, 0.11, 0.96), COL_BORDER, 2, 1))
	t.set_stylebox("focus", "LineEdit", make_button_style(Color(0.08, 0.11, 0.15, 0.98), COL_BORDER_BRIGHT, 2, 1))
	t.set_color("font_color", "LineEdit", COL_TEXT)
	t.set_color("font_placeholder_color", "LineEdit", COL_TEXT_MUTED)

	var pb_bg := StyleBoxFlat.new()
	pb_bg.bg_color = Color(0.05, 0.07, 0.09, 0.96)
	pb_bg.border_color = COL_BORDER
	pb_bg.set_border_width_all(1)
	pb_bg.set_corner_radius_all(2)
	var pb_fill := StyleBoxFlat.new()
	pb_fill.bg_color = COL_CYAN
	pb_fill.set_corner_radius_all(1)
	t.set_stylebox("background", "ProgressBar", pb_bg)
	t.set_stylebox("fill", "ProgressBar", pb_fill)

	t.set_stylebox("panel", "TooltipPanel", make_panel_style(Color(0.07, 0.09, 0.12, 0.98), COL_BORDER_BRIGHT, 2, 1, 10, 8))
	t.set_color("font_color", "TooltipLabel", COL_TEXT)
	t.set_font("font", "TooltipLabel", font_body())
	t.set_font_size("font_size", "TooltipLabel", 13)

	_theme_cache = t
	return t
