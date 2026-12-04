class_name ThemeFactory
extends RefCounted

## The game's look, in three era skins. The skin follows the era the shared world is in
## (SimData.apply_era -> set_skin), so every screen built afterwards wears it:
##   "e1919"  THE WAR OFFICE   umber leather and brass, Old Standard serif, Oswald (Alternate Gothic) labels,
##                             typewriter figures, square corners, double-ruled panels with grain
##   "e2019"  BREAKING NEWS    broadcast navy glass, SNN red, slanted bars and buttons, Oswald throughout
##   "modern" CRISIS OPS       cold obsidian-slate instrumentation, Barlow + IBM Plex Mono, machined 2-3px edges,
##                             hairline steel framing, arterial crimson accents, zero rounded SaaS pills
## Amber stays DNA and cyan stays the Cure in every skin; only their tone shifts.

static var skin: String = ""

# Surface ladder and type colours (set by set_skin)
static var COL_BG_DEEP := Color(0.032, 0.037, 0.046, 1.0)
static var COL_PANEL := Color(0.062, 0.072, 0.088, 0.94)
static var COL_PANEL_SOLID := Color(0.068, 0.079, 0.097, 0.985)
static var COL_PANEL_ALT := Color(0.096, 0.110, 0.135, 0.97)
static var COL_PANEL_WELL := Color(0.042, 0.049, 0.062, 0.96)
static var COL_BONE := Color(0.935, 0.928, 0.905, 1.0)
static var COL_BORDER := Color(0.760, 0.830, 0.920, 0.13)
static var COL_BORDER_BRIGHT := Color(0.800, 0.870, 0.960, 0.30)
static var COL_HAIRLINE := Color(0.760, 0.830, 0.920, 0.09)
static var COL_TEXT := Color(0.925, 0.922, 0.910, 1.0)
static var COL_TEXT_MUTED := Color(0.565, 0.610, 0.665, 1.0)

# Semantic accents
static var COL_CRIMSON := Color(0.780, 0.135, 0.165, 1.0)     # actions, infection, disease
static var COL_CRIMSON_HOT := Color(0.930, 0.250, 0.230, 1.0) # infected telemetry
static var COL_AMBER := Color(0.945, 0.670, 0.220, 1.0)       # DNA / severity
static var COL_CYAN := Color(0.260, 0.785, 0.920, 1.0)        # the Cure
static var COL_EMERALD := Color(0.280, 0.790, 0.510, 1.0)     # unlocked / good
static var COL_VIOLET := Color(0.680, 0.530, 0.960, 1.0)      # spontaneous mutation

static var CUT: int = 10

const PALETTES := {
	"modern": {
		"BG_DEEP": Color(0.032, 0.037, 0.046, 1.0), "PANEL": Color(0.062, 0.072, 0.088, 0.94),
		"PANEL_SOLID": Color(0.068, 0.079, 0.097, 0.985), "PANEL_ALT": Color(0.096, 0.110, 0.135, 0.97),
		"PANEL_WELL": Color(0.042, 0.049, 0.062, 0.96), "BONE": Color(0.935, 0.928, 0.905, 1.0),
		"BORDER": Color(0.760, 0.830, 0.920, 0.13), "BORDER_BRIGHT": Color(0.800, 0.870, 0.960, 0.30),
		"HAIRLINE": Color(0.760, 0.830, 0.920, 0.09),
		"TEXT": Color(0.925, 0.922, 0.910, 1.0), "TEXT_MUTED": Color(0.565, 0.610, 0.665, 1.0),
		"CRIMSON": Color(0.780, 0.135, 0.165, 1.0), "CRIMSON_HOT": Color(0.930, 0.250, 0.230, 1.0),
		"AMBER": Color(0.945, 0.670, 0.220, 1.0), "CYAN": Color(0.260, 0.785, 0.920, 1.0),
		"EMERALD": Color(0.280, 0.790, 0.510, 1.0), "VIOLET": Color(0.680, 0.530, 0.960, 1.0),
		"BACK_CENTER": Color(0.062, 0.072, 0.090, 1.0), "BACK_EDGE": Color(0.018, 0.022, 0.029, 1.0), "RULES": 0.0,
	},
	"e2019": {
		"BG_DEEP": Color(0.030, 0.040, 0.070, 1.0), "PANEL": Color(0.055, 0.075, 0.125, 0.94),
		"PANEL_SOLID": Color(0.062, 0.084, 0.138, 0.98), "PANEL_ALT": Color(0.095, 0.125, 0.195, 0.97),
		"PANEL_WELL": Color(0.035, 0.050, 0.090, 0.96), "BONE": Color(0.975, 0.975, 0.985, 1.0),
		"BORDER": Color(0.55, 0.66, 0.88, 0.16), "BORDER_BRIGHT": Color(0.66, 0.76, 0.96, 0.40),
		"HAIRLINE": Color(0.60, 0.70, 0.92, 0.12),
		"TEXT": Color(0.945, 0.955, 0.985, 1.0), "TEXT_MUTED": Color(0.560, 0.625, 0.740, 1.0),
		"CRIMSON": Color(0.840, 0.090, 0.120, 1.0), "CRIMSON_HOT": Color(1.000, 0.270, 0.260, 1.0),
		"AMBER": Color(1.000, 0.760, 0.200, 1.0), "CYAN": Color(0.330, 0.760, 1.000, 1.0),
		"EMERALD": Color(0.300, 0.860, 0.500, 1.0), "VIOLET": Color(0.690, 0.560, 1.000, 1.0),
		"BACK_CENTER": Color(0.060, 0.085, 0.150, 1.0), "BACK_EDGE": Color(0.015, 0.022, 0.045, 1.0), "RULES": 0.0,
	},
	"e1919": {
		"BG_DEEP": Color(0.055, 0.045, 0.034, 1.0), "PANEL": Color(0.125, 0.104, 0.078, 0.95),
		"PANEL_SOLID": Color(0.135, 0.113, 0.085, 0.985), "PANEL_ALT": Color(0.178, 0.150, 0.112, 0.97),
		"PANEL_WELL": Color(0.088, 0.073, 0.054, 0.96), "BONE": Color(0.935, 0.885, 0.770, 1.0),
		"BORDER": Color(0.760, 0.610, 0.370, 0.30), "BORDER_BRIGHT": Color(0.820, 0.670, 0.410, 0.62),
		"HAIRLINE": Color(0.760, 0.610, 0.370, 0.20),
		"TEXT": Color(0.925, 0.875, 0.765, 1.0), "TEXT_MUTED": Color(0.660, 0.590, 0.470, 1.0),
		"CRIMSON": Color(0.640, 0.150, 0.110, 1.0), "CRIMSON_HOT": Color(0.940, 0.400, 0.280, 1.0),
		"AMBER": Color(0.880, 0.680, 0.300, 1.0), "CYAN": Color(0.420, 0.700, 0.720, 1.0),
		"EMERALD": Color(0.560, 0.700, 0.420, 1.0), "VIOLET": Color(0.660, 0.540, 0.740, 1.0),
		"BACK_CENTER": Color(0.105, 0.085, 0.062, 1.0), "BACK_EDGE": Color(0.030, 0.024, 0.018, 1.0), "RULES": 0.03,
	},
}

# Fonts per skin: [file, weight (variable fonts) or 0, glyph spacing, line trim px (tall faces), optional extra
# word space px (Barlow's bold caps sit so close that "PATIENT ZERO" read as one word)]
const FONTS := {
	"modern": {
		"display": ["Barlow-SemiBold.ttf", 0, 0, 0, 2], "display_bold": ["Barlow-Bold.ttf", 0, 0, 0, 3],
		"caps": ["Barlow-SemiBold.ttf", 0, 1, 0], "body": ["Barlow-Regular.ttf", 0, 0, 0],
		"body_semi": ["Barlow-SemiBold.ttf", 0, 0, 0], "mono": ["IBMPlexMono-SemiBold.ttf", 0, 0, 0],
	},
	"e2019": {
		"display": ["Oswald-Variable.ttf", 500, 0, 3], "display_bold": ["Oswald-Variable.ttf", 680, 0, 3],
		"caps": ["Oswald-Variable.ttf", 520, 1, 2], "body": ["Barlow-Regular.ttf", 0, 0, 0],
		"body_semi": ["Barlow-SemiBold.ttf", 0, 0, 0], "mono": ["IBMPlexMono-Medium.ttf", 0, 0, 0],
	},
	"e1919": {
		"display": ["OldStandard-Bold.ttf", 0, 0, 1], "display_bold": ["OldStandard-Bold.ttf", 0, 0, 1],
		"caps": ["Oswald-Variable.ttf", 480, 2, 2], "body": ["OldStandard-Regular.ttf", 0, 0, 1],
		"body_semi": ["OldStandard-Bold.ttf", 0, 0, 1], "mono": ["SpecialElite-Regular.ttf", 0, 0, 0],
	},
}

static var _fonts: Dictionary = {}
static var _themes: Dictionary = {}
static var _backdrop_shader: Shader = null
static var _grabber_tex: Dictionary = {}
static var _grain_tex: Texture2D = null


## Switch the look. Called whenever the era changes (SimData.apply_era); scenes built afterwards use it.
static func set_skin(s: String) -> void:
	if not PALETTES.has(s):
		s = "modern"
	if s == skin:
		return
	skin = s
	var p: Dictionary = PALETTES[s]
	COL_BG_DEEP = p["BG_DEEP"]
	COL_PANEL = p["PANEL"]
	COL_PANEL_SOLID = p["PANEL_SOLID"]
	COL_PANEL_ALT = p["PANEL_ALT"]
	COL_PANEL_WELL = p["PANEL_WELL"]
	COL_BONE = p["BONE"]
	COL_BORDER = p["BORDER"]
	COL_BORDER_BRIGHT = p["BORDER_BRIGHT"]
	COL_HAIRLINE = p["HAIRLINE"]
	COL_TEXT = p["TEXT"]
	COL_TEXT_MUTED = p["TEXT_MUTED"]
	COL_CRIMSON = p["CRIMSON"]
	COL_CRIMSON_HOT = p["CRIMSON_HOT"]
	COL_AMBER = p["AMBER"]
	COL_CYAN = p["CYAN"]
	COL_EMERALD = p["EMERALD"]
	COL_VIOLET = p["VIOLET"]


## Reduced Motion, read without naming the GameState autoload (so sim tests can load this file).
static func _reduced_motion() -> bool:
	var ml := Engine.get_main_loop() as SceneTree
	if ml == null or ml.root == null:
		return false
	var gs: Node = ml.root.get_node_or_null("GameState")
	return gs != null and bool(gs.get("settings").get("reduced_motion", false))


static func _high_contrast() -> bool:
	var ml := Engine.get_main_loop() as SceneTree
	if ml == null or ml.root == null:
		return false
	var gs: Node = ml.root.get_node_or_null("GameState")
	return gs != null and bool(gs.get("settings").get("high_contrast", false))


static func cb_color(normal: Color, cb: Color) -> Color:
	return cb if _high_contrast() else normal


static func _skin() -> String:
	if skin == "":
		set_skin("modern")
	return skin


# ------------------------------------------------------------------------------------------------- fonts

static func _font(role: String) -> Font:
	var key: String = _skin() + ":" + role
	if _fonts.has(key):
		return _fonts[key]
	var spec: Array = FONTS[skin][role]
	var base: Font = _load_font("res://assets/fonts/" + str(spec[0]))
	var f: Font = base
	var word_gap: int = int(spec[4]) if spec.size() > 4 else 0
	if DisplayServer.get_name() != "headless" and (int(spec[1]) > 0 or int(spec[2]) != 0 or int(spec[3]) != 0 or word_gap != 0):
		var fv := FontVariation.new()
		fv.base_font = base
		if int(spec[1]) > 0:
			fv.variation_opentype = {"wght": int(spec[1])}
		if int(spec[2]) != 0:
			fv.set_spacing(TextServer.SPACING_GLYPH, int(spec[2]))
		if word_gap != 0:
			fv.set_spacing(TextServer.SPACING_SPACE, word_gap)
		if int(spec[3]) != 0:
			# Tall faces (Oswald, Old Standard) would make every row taller than the layouts expect
			fv.set_spacing(TextServer.SPACING_TOP, -int(spec[3]))
			fv.set_spacing(TextServer.SPACING_BOTTOM, -int(spec[3]))
		f = fv
	_fonts[key] = f
	return f


## Gap between a small label and the big figure under it. 1919's serif figures have tall caps and accents that
## climb into the label above at the trimmed line height, so they get a few pixels; the other faces sit clear.
static func fig_gap() -> int:
	return 4 if _skin() == "e1919" else 0


static func font_display() -> Font:
	return _font("display")


static func font_display_bold() -> Font:
	return _font("display_bold")


## Tracked caps for headers, buttons and labels.
static func font_caps() -> Font:
	return _font("caps")


static func font_body() -> Font:
	return _font("body")


static func font_body_semi() -> Font:
	return _font("body_semi")


static func font_mono() -> Font:
	return _font("mono")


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


# ------------------------------------------------------------------------------------------- surfaces

static func make_backdrop(accent: Color = Color(0.42, 0.06, 0.09, 0.11)) -> ColorRect:
	## Full-screen backdrop in the skin's colours (vignette, corner bloom; ruled paper in 1919).
	var rect := ColorRect.new()
	rect.color = COL_BG_DEEP
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if DisplayServer.get_name() != "headless":
		if _backdrop_shader == null and ResourceLoader.exists("res://assets/shaders/ui_backdrop.gdshader"):
			_backdrop_shader = load("res://assets/shaders/ui_backdrop.gdshader")
		if _backdrop_shader != null:
			var p: Dictionary = PALETTES[_skin()]
			var mat := ShaderMaterial.new()
			mat.shader = _backdrop_shader
			mat.set_shader_parameter("accent_glow", accent if _skin() != "e1919" else Color(0.55, 0.36, 0.14, accent.a))
			mat.set_shader_parameter("col_center", p["BACK_CENTER"])
			mat.set_shader_parameter("col_edge", p["BACK_EDGE"])
			mat.set_shader_parameter("rule_alpha", float(p["RULES"]))
			rect.material = mat
	return rect


## A full-screen backdrop that shows the live map behind, frosted and darkened into the skin's colours
## (assets/shaders/ui_frost.gdshader). For menus that open over the map: you never lose your place.
static func make_frosted_backdrop(accent: Color = Color(0.42, 0.06, 0.09, 0.11), opacity: float = 0.84) -> ColorRect:
	var rect := ColorRect.new()
	rect.color = COL_BG_DEEP
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://assets/shaders/ui_frost.gdshader"):
		var p: Dictionary = PALETTES[_skin()]
		var mat := ShaderMaterial.new()
		mat.shader = load("res://assets/shaders/ui_frost.gdshader")
		mat.set_shader_parameter("accent_glow", accent if _skin() != "e1919" else Color(0.55, 0.36, 0.14, accent.a))
		mat.set_shader_parameter("col_center", p["BACK_CENTER"])
		mat.set_shader_parameter("col_edge", p["BACK_EDGE"])
		mat.set_shader_parameter("opacity", opacity)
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


## A section title in the skin's manner:
##   modern  a quiet bold label and a fading hairline
##   2019    a chyron: a red block, white caps, and a rule to the edge
##   1919    letter-spaced caps over a brass double rule, with a small fleuron
static func make_section_header(title_s: String, accent: Color = COL_TEXT_MUTED) -> Control:
	var h := HBoxContainer.new()
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sk: String = _skin()
	var lbl := Label.new()
	lbl.text = title_s.to_upper()
	lbl.add_theme_font_override("font", font_caps())
	lbl.add_theme_font_size_override("font_size", 13)
	match sk:
		"e2019":
			h.add_theme_constant_override("separation", 0)
			var tab := PanelContainer.new()
			tab.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var sb := StyleBoxFlat.new()
			var bg_c: Color = accent if accent != COL_TEXT_MUTED else COL_CRIMSON
			var fc_c: Color = Color.WHITE if bg_c.get_luminance() < 0.6 else Color(0.05, 0.06, 0.09)
			sb.bg_color = readable_fill(bg_c, fc_c)
			sb.content_margin_left = 9
			sb.content_margin_right = 11
			sb.content_margin_top = 1
			sb.content_margin_bottom = 1
			sb.skew = Vector2(0.22, 0)
			tab.add_theme_stylebox_override("panel", sb)
			lbl.add_theme_color_override("font_color", fc_c)
			tab.add_child(lbl)
			h.add_child(tab)
			var line := ColorRect.new()
			line.color = Color(1, 1, 1, 0.14)
			line.custom_minimum_size = Vector2(12, 2)
			line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(line)
		"e1919":
			h.add_theme_constant_override("separation", 10)
			var orn := Label.new()
			orn.text = "§"
			orn.add_theme_font_override("font", font_display())
			orn.add_theme_font_size_override("font_size", 15)
			orn.add_theme_color_override("font_color", accent if accent != COL_TEXT_MUTED else COL_AMBER)
			h.add_child(orn)
			lbl.add_theme_color_override("font_color", COL_TEXT)
			h.add_child(lbl)
			var rule := DoubleRule.new()
			rule.custom_minimum_size = Vector2(12, 5)
			rule.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			rule.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(rule)
		_:
			# Crisis Ops: crisp vertical accent index tick + tracked caps + subtle fading hairline
			h.add_theme_constant_override("separation", 8)
			var tick := ColorRect.new()
			tick.mouse_filter = Control.MOUSE_FILTER_IGNORE
			tick.color = accent if accent != COL_TEXT_MUTED else COL_CRIMSON
			tick.custom_minimum_size = Vector2(3, 12)
			tick.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(tick)
			lbl.add_theme_font_size_override("font_size", 12)
			lbl.add_theme_color_override("font_color", Color(COL_TEXT, 0.78))
			h.add_child(lbl)
			var rule := FadeRule.new()
			rule.custom_minimum_size = Vector2(12, 6)
			rule.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			rule.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(rule)
	return h


## Kept for older callers: a dashed hairline.
class DashedRule extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var y: float = floor(size.y * 0.5) + 0.5
		var x: float = 0.0
		var c := Color(ThemeFactory.COL_TEXT, 0.16)
		while x < size.x:
			draw_line(Vector2(x, y), Vector2(minf(x + 4.0, size.x), y), c, 1.0)
			x += 7.0


## Modern: a hairline that fades out to the right.
class FadeRule extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var y: float = floor(size.y * 0.5) + 0.5
		var n: int = 24
		for i in range(n):
			var a: float = 0.16 * (1.0 - float(i) / float(n))
			draw_line(Vector2(size.x * float(i) / n, y), Vector2(size.x * float(i + 1) / n, y), Color(1, 1, 1, a), 1.0)


## 1919: a brass double rule (a thick and a thin line), as on a printed form.
class DoubleRule extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var c := ThemeFactory.COL_BORDER_BRIGHT
		var y: float = floor(size.y * 0.5) - 1.0
		draw_line(Vector2(0, y), Vector2(size.x, y), Color(c, c.a * 0.9), 1.6)
		draw_line(Vector2(0, y + 3.0), Vector2(size.x, y + 3.0), Color(c, c.a * 0.55), 1.0)


## Panel ornaments by skin, added automatically to every major (shadowed) panel by `decorate_panel()`:
##   1919  paper grain, an inset brass rule and corner brackets: a framed ministry document
##   2019  a short red tab on the top edge and a glossy top highlight: a broadcast panel
##   modern nothing (the shape and shadow carry it)
class PanelOrnament extends Control:
	var kind: String = "e1919"
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		show_behind_parent = false
	func _draw() -> void:
		var par := get_parent() as Control
		if par == null:
			return
		var r := Rect2(-position, par.size)
		var sb_p := par.get_theme_stylebox("panel") as StyleBoxFlat
		var top_m: float = sb_p.content_margin_top if sb_p != null else 0.0
		var compact: bool = par.size.y < 130.0 or top_m < 10.0
		if kind == "e1919":
			var g: Texture2D = ThemeFactory.grain_texture()
			if g != null:
				draw_texture_rect(g, r, true, Color(1, 1, 1, 0.045))
			if not compact:
				var c := ThemeFactory.COL_BORDER_BRIGHT
				var inset := r.grow(-5.0)
				draw_rect(inset, Color(c, c.a * 0.45), false, 1.0)
				var L: float = clampf(minf(r.size.x, r.size.y) * 0.07, 7.0, 16.0)
				for q in [[inset.position, 1, 1], [Vector2(inset.end.x, inset.position.y), -1, 1], [inset.end, -1, -1], [Vector2(inset.position.x, inset.end.y), 1, -1]]:
					var p0: Vector2 = q[0]
					draw_line(p0, p0 + Vector2(L * q[1], 0), Color(c, c.a * 1.1), 2.0)
					draw_line(p0, p0 + Vector2(0, L * q[2]), Color(c, c.a * 1.1), 2.0)
					draw_circle(p0, 1.8, Color(c, c.a * 1.2))
		elif kind == "e2019":
			draw_rect(Rect2(r.position, Vector2(maxf(0.0, r.size.x - 18.0), 1)), Color(1, 1, 1, 0.14))   # stops at the clipped corner
			if not compact:
				var tab := PackedVector2Array([r.position + Vector2(16, 0), r.position + Vector2(78, 0), r.position + Vector2(72, 3), r.position + Vector2(10, 3)])
				draw_colored_polygon(tab, ThemeFactory.COL_CRIMSON)
		elif kind == "modern":
			# Crisis Ops: crisp 1px metallic top sheen + restrained corner registration ticks + short crimson alignment bar
			draw_line(r.position + Vector2(2, 0.5), Vector2(r.end.x - 2, r.position.y + 0.5), Color(0.86, 0.92, 1.0, 0.18), 1.0)
			if not compact:
				draw_rect(Rect2(r.position + Vector2(12, 0), Vector2(26, 2)), ThemeFactory.COL_CRIMSON)
				var tc := Color(0.84, 0.90, 0.98, 0.30)
				var L: float = 7.0
				for q in [[r.position + Vector2(1, 1), 1, 1], [Vector2(r.end.x - 1, r.position.y + 1), -1, 1],
						[r.end - Vector2(1, 1), -1, -1], [Vector2(r.position.x + 1, r.end.y - 1), 1, -1]]:
					var p0: Vector2 = q[0]
					draw_line(p0, p0 + Vector2(L * q[1], 0), tc, 1.2)
					draw_line(p0, p0 + Vector2(0, L * q[2]), tc, 1.2)


## Kept for compatibility (older probes may reference it).
class CornerTicks extends Control:
	var tick_col: Color = Color(0.925, 0.900, 0.855, 0.42)


static func grain_texture() -> Texture2D:
	## A small tileable paper/leather grain (1919 panels).
	if _grain_tex == null and DisplayServer.get_name() != "headless":
		var n: int = 128
		var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
		var rng := RandomNumberGenerator.new()
		rng.seed = 1919
		for y in range(n):
			for x in range(n):
				var v: float = rng.randf()
				var a: float = clampf((v - 0.5) * 0.8, -0.5, 0.5)
				img.set_pixel(x, y, Color(1, 0.92, 0.78, absf(a)) if a > 0 else Color(0, 0, 0, absf(a)))
		_grain_tex = ImageTexture.create_from_image(img)
	return _grain_tex


## Hover lifts and brightens a button a touch; pressing squashes it. Wide list rows only brighten.
static func add_button_feel(b: BaseButton) -> void:
	if b.has_meta("feel"):
		return
	b.set_meta("feel", true)
	b.set_meta("feel_base_mod", b.self_modulate)
	var center := func(): b.pivot_offset = b.size * 0.5
	b.resized.connect(center)
	center.call()
	var tw_to := func(sc: float, br: float):
		if not b.is_inside_tree():
			return
		if b.has_meta("feel_tw"):
			var prev := b.get_meta("feel_tw") as Tween
			if prev != null and prev.is_valid():
				prev.kill()
		if _reduced_motion():
			sc = 1.0
		if b.size.x > 360.0:
			sc = 1.0 + (sc - 1.0) * 0.15
		var base_mod: Color = b.get_meta("feel_base_mod", Color.WHITE)
		var target_mod := Color(base_mod.r * br, base_mod.g * br, base_mod.b * br, base_mod.a)
		var t := b.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		b.set_meta("feel_tw", t)
		t.tween_property(b, "scale", Vector2.ONE * sc, 0.09)
		t.parallel().tween_property(b, "self_modulate", target_mod, 0.09)
	b.mouse_entered.connect(func():
		if not b.disabled:
			tw_to.call(1.025, 1.07))
	b.mouse_exited.connect(func(): tw_to.call(1.0, 1.0))
	b.button_down.connect(func(): tw_to.call(0.965, 0.92))
	b.button_up.connect(func(): tw_to.call(1.025 if b.is_hovered() else 1.0, 1.07 if b.is_hovered() else 1.0))


## Soft entrance for overlays and modals: fade up from 0 and settle from 98.5% scale.
static func pop_in(c: Control, dur: float = 0.20) -> void:
	if c == null or _reduced_motion():
		return
	c.modulate.a = 0.0
	var t := c.create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(c, "modulate:a", 1.0, dur)
	# The dim backdrop fades while the window itself rises a little into place (a full-screen modal scaled as one
	# piece only ever read as a pop)
	var card: Control = _main_card(c)
	if card == null:
		c.pivot_offset = c.size * 0.5
		c.scale = Vector2.ONE * 0.985
		t.parallel().tween_property(c, "scale", Vector2.ONE, dur * 1.2)
		return
	# Wait a frame: a container sorts its children deferred too, so before then the card is still at the top-left
	# and the rise would end there (the window sat on the top edge of the screen until something re-sorted it)
	var old_t: Variant = card.get_meta("pop_tw") if card.has_meta("pop_tw") else null
	if not (old_t is Tween and (old_t as Tween).is_valid()):
		card.modulate.a = 0.0
	(func() -> void:
		if not is_instance_valid(card) or not card.is_inside_tree():
			if is_instance_valid(card):
				card.modulate.a = 1.0
			return
		await card.get_tree().process_frame
		if not is_instance_valid(card):
			return
		card.modulate.a = 1.0
		var old: Variant = card.get_meta("pop_tw") if card.has_meta("pop_tw") else null
		if old is Tween and (old as Tween).is_valid():
			(old as Tween).kill()
		var par: Control = card.get_parent() as Control
		var y0: float = card.position.y
		if card.has_meta("pop_y0") and old is Tween:
			y0 = float(card.get_meta("pop_y0"))   # re-opened mid-rise: start from where it belongs
		card.set_meta("pop_y0", y0)
		card.pivot_offset = Vector2(card.size.x * 0.5, 0.0)
		card.position.y = y0 + 16.0
		card.scale = Vector2.ONE * 0.98
		var t2 := card.create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		t2.tween_property(card, "position:y", y0, dur * 1.5)
		t2.parallel().tween_property(card, "scale", Vector2.ONE, dur * 1.5)
		if par is Container:
			t2.tween_callback(func() -> void:
				if is_instance_valid(par):
					(par as Container).queue_sort())
		card.set_meta("pop_tw", t2)
	).call_deferred()


## The window inside a full-screen modal: the biggest panel a few levels down that isn't itself full screen.
static func _main_card(root: Control) -> Control:
	var area: float = maxf(1.0, root.size.x * root.size.y)
	var best: Control = null
	var best_a: float = 0.0
	var queue: Array = [[root, 0]]
	while not queue.is_empty():
		var it: Array = queue.pop_front()
		var n: Node = it[0]
		var depth: int = int(it[1])
		for ch in n.get_children():
			if not (ch is Control) or not (ch as Control).visible:
				continue
			var cc := ch as Control
			var a: float = cc.size.x * cc.size.y
			if cc is PanelContainer and a > area * 0.10 and a < area * 0.92 and a > best_a:
				best = cc
				best_a = a
			if depth < 4:
				queue.append([cc, depth + 1])
	return best


## Side panels slide in a few pixels from the right as they fade up.
static func slide_in(c: Control, dist: float = 18.0, dur: float = 0.22) -> void:
	if c == null or _reduced_motion():
		return
	var x0: float = c.position.x
	c.modulate.a = 0.0
	c.position.x = x0 + dist
	var t := c.create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(c, "modulate:a", 1.0, dur)
	t.parallel().tween_property(c, "position:x", x0, dur)


static func decorate_panel(n: Node) -> void:
	if not (n is PanelContainer) or n.has_meta("ticks"):
		return
	var pc := n as PanelContainer
	if not pc.has_theme_stylebox_override("panel"):
		return
	var sb := pc.get_theme_stylebox("panel") as StyleBoxFlat
	if sb == null or sb.shadow_size < 10 or sb.bg_color.a < 0.5:
		return
	pc.set_meta("ticks", true)
	var t := PanelOrnament.new()
	t.kind = _skin()
	t.name = "PanelOrnament"
	pc.add_child(t)
	pc.resized.connect(t.queue_redraw)


## Corner shape by skin. `kind`: "panel" | "card" | "well" | "button" | "chip".
static func _shape(sb: StyleBoxFlat, kind: String) -> StyleBoxFlat:
	sb.anti_aliasing = true
	match _skin():
		"modern":
			var r: int = {"panel": 3, "card": 2, "well": 2, "button": 2, "chip": 2}.get(kind, 2)
			sb.set_corner_radius_all(r)
			sb.corner_detail = 3
		"e2019":
			sb.set_corner_radius_all(0)
			if kind == "button":
				sb.skew = Vector2(0.16, 0)
		_:
			sb.set_corner_radius_all(2 if kind != "chip" else 1)
			sb.corner_detail = 2
	return sb


## Older callers: the clipped-corner silhouette now follows the skin.
static func _cut(sb: StyleBoxFlat, cut: int = CUT) -> StyleBoxFlat:
	return _shape(sb, "button" if cut <= 8 else "panel")


## True for the plain outline colours (hairline, border, bright border), as opposed to an accent edge someone asked for.
static func _neutral_line(c: Color) -> bool:
	return c.a <= 0.7 and (c.is_equal_approx(COL_BORDER) or c.is_equal_approx(COL_BORDER_BRIGHT) or c.is_equal_approx(COL_HAIRLINE)
		or (absf(c.r - c.g) < 0.06 and absf(c.g - c.b) < 0.08 and c.a <= 0.3))


## A sheet inside another sheet (the alt and well tones): it gets no box of its own.
static func _is_inner(bg: Color) -> bool:
	return bg.is_equal_approx(COL_PANEL_ALT) or bg.is_equal_approx(COL_PANEL_WELL)


static func make_panel_style(bg: Color = COL_PANEL, border: Color = COL_BORDER, radius: int = 2, border_w: int = 1, pad_h: int = 14, pad_v: int = 11) -> StyleBoxFlat:
	## Surfaces are shapes, not outlined boxes: top-level sheets float on a soft shadow with a lit top edge (modern),
	## a chamfered broadcast plate (2019) or a framed document (1919); a sheet inside another sheet loses its box
	## altogether and is just a slightly different tone. An accent border passed in is kept.
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	var inner: bool = _is_inner(bg)
	var neutral: bool = _neutral_line(border)
	match _skin():
		"modern":
			# No outlined boxes: a sheet is a tone floating on its shadow with one lit top edge; a sheet inside a
			# sheet is only a darker tone
			if inner:
				sb.bg_color = Color(0.032, 0.039, 0.050, 0.72)
				if neutral:
					sb.set_border_width_all(0)
			else:
				if neutral:
					sb.set_border_width_all(0)
					sb.border_width_top = 1
					sb.border_color = Color(0.80, 0.88, 0.98, 0.17)
				sb.shadow_color = Color(0.0, 0.0, 0.0, 0.50)
				sb.shadow_size = 16
				sb.shadow_offset = Vector2(0, 6)
		"e2019":
			if inner:
				sb.bg_color = Color(COL_PANEL_WELL.r, COL_PANEL_WELL.g, COL_PANEL_WELL.b, 0.55)
				if neutral:
					sb.set_border_width_all(0)
			else:
				sb.shadow_color = Color(0.0, 0.02, 0.08, 0.55)
				sb.shadow_size = 14
				sb.shadow_offset = Vector2(0, 5)
				if neutral:
					sb.set_border_width_all(0)
					sb.border_width_top = 2
					sb.border_color = Color(1, 1, 1, 0.16)
		_:
			if inner:
				sb.bg_color = Color(0, 0, 0, 0.16)
				if neutral:
					sb.set_border_width_all(0)
					sb.border_width_top = 1
					sb.border_color = Color(COL_BORDER_BRIGHT, 0.45)
			else:
				sb.shadow_color = Color(0.0, 0.0, 0.0, 0.55)
				sb.shadow_size = 12
				sb.shadow_offset = Vector2(3, 6)
	if bg.a < 0.05:
		# a transparent section (a header or footer band) casts no shadow and draws no edge of its own
		sb.shadow_size = 0
		if neutral:
			sb.set_border_width_all(0)
	_shape(sb, "panel" if radius >= 0 else "card")
	if _skin() == "e2019" and not inner and bg.a >= 0.05:
		# broadcast plates have one clipped corner
		sb.corner_radius_top_right = 18
		sb.corner_detail = 1
	return sb


static func make_accent_card_style(bg: Color, accent: Color, pad_h: int = 16, pad_v: int = 14) -> StyleBoxFlat:
	## A surface with one accent edge (left; top in the broadcast skin).
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = accent
	if _skin() == "e2019":
		sb.border_width_top = 3
	else:
		sb.border_width_left = 3
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.40)
	sb.shadow_size = 14
	sb.shadow_offset = Vector2(0, 5)
	return _shape(sb, "card")


static func make_figure_style(pad_h: int = 2, pad_v: int = 8) -> StyleBoxFlat:
	## Unboxed key figure: a hairline rule above, no fill, no border box.
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0)
	sb.border_color = Color(COL_TEXT, 0.22) if _skin() != "e1919" else Color(COL_BORDER_BRIGHT, 0.7)
	sb.border_width_top = 1 if _skin() != "e2019" else 2
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return sb


static func make_well_style(pad_h: int = 12, pad_v: int = 10) -> StyleBoxFlat:
	## A recessed patch for a figure or a field: a quiet instrument bay with crisp framing.
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.032, 0.039, 0.050, 0.72) if _skin() == "modern" else (Color(0, 0, 0, 0.22) if _skin() == "e2019" else Color(0, 0, 0, 0.14))
	sb.border_color = Color(COL_BORDER_BRIGHT, 0.35) if _skin() == "e1919" else Color(0.76, 0.84, 0.94, 0.16)
	sb.set_border_width_all(0)
	if _skin() != "e2019":
		sb.border_width_bottom = 1   # a recessed bay with a floor line, not a framed box
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return _shape(sb, "well")


## A row in a settings list or a table of rows: no fill, a hairline underneath (a ledger line in 1919).
static func make_row_style(pad_h: int = 4, pad_v: int = 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0)
	sb.border_color = Color(COL_BORDER_BRIGHT, 0.32) if _skin() == "e1919" else Color(COL_TEXT, 0.07)
	sb.border_width_bottom = 1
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
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return _shape(sb, "button")


## WCAG relative luminance and contrast ratio (for keeping text readable on coloured fills).
static func wcag_lum(c: Color) -> float:
	var f := func(x: float) -> float: return x / 12.92 if x <= 0.04045 else pow((x + 0.055) / 1.055, 2.4)
	return 0.2126 * f.call(c.r) + 0.7152 * f.call(c.g) + 0.0722 * f.call(c.b)


static func contrast(a: Color, b: Color) -> float:
	var la: float = wcag_lum(a)
	var lb: float = wcag_lum(b)
	return (maxf(la, lb) + 0.05) / (minf(la, lb) + 0.05)


## Step a fill darker (light text) or lighter (dark text) until the text on it reads at `target`:1.
static func readable_fill(fill: Color, text: Color, target: float = 4.5) -> Color:
	var light_text: bool = wcag_lum(text) > wcag_lum(fill)
	var k: int = 0
	while contrast(text, fill) < target and k < 24:
		fill = fill.darkened(0.04) if light_text else fill.lightened(0.04)
		k += 1
	return fill


static func style_accent_button(btn: Button, accent: Color = COL_CRIMSON, font_sz: int = 16) -> void:
	## The main action: solid colour. Modern: a rounded pill-ish key. 2019: a slanted bar. 1919: a stamped
	## plate with a brass rim.
	btn.add_theme_font_override("font", font_caps())
	btn.add_theme_font_size_override("font_size", font_sz)
	var dark_text: bool = accent.get_luminance() > 0.55
	var fc: Color = Color(0.06, 0.06, 0.07) if dark_text else Color(1.0, 0.975, 0.94)
	if _skin() == "e1919" and not dark_text:
		fc = Color(0.97, 0.92, 0.80)
	btn.add_theme_color_override("font_color", fc)
	btn.add_theme_color_override("font_hover_color", fc)
	btn.add_theme_color_override("font_pressed_color", fc)
	btn.add_theme_color_override("font_focus_color", fc)
	btn.add_theme_color_override("font_disabled_color", Color(COL_TEXT_MUTED, 0.7))
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var rim: Color = Color(0, 0, 0, 0)
	var rim_w: int = 0
	if _skin() == "e1919":
		rim = Color(0.86, 0.70, 0.42, 0.85)
		rim_w = 1
	# Fills are nudged just enough that the label always reads at 4.5:1 (normal, hover and pressed)
	var f_n: Color = readable_fill(accent.darkened(0.10), fc)
	var f_h: Color = readable_fill(accent.lightened(0.08), fc)
	var f_p: Color = readable_fill(accent.darkened(0.30), fc)
	var sb_n := make_button_style(f_n, rim, 0, rim_w)
	var sb_h := make_button_style(f_h, rim.lightened(0.2), 0, rim_w)
	var sb_p := make_button_style(f_p, rim, 0, rim_w)
	var sb_d := make_button_style(Color(1, 1, 1, 0.035), COL_HAIRLINE, 0, 1)
	if _skin() == "modern":
		# Machined command plate: crisp 2px bevel, hairline steel rim, grounded dark drop shadow (no neon glow smog)
		for s in [sb_n, sb_h, sb_p, sb_d]:
			s.set_corner_radius_all(2)
			s.corner_detail = 3
		sb_n.border_color = Color(1.0, 0.94, 0.92, 0.20)
		sb_n.set_border_width_all(1)
		sb_n.shadow_color = Color(0.0, 0.0, 0.0, 0.45)
		sb_n.shadow_size = 5
		sb_n.shadow_offset = Vector2(0, 2)
		sb_h.border_color = Color(1.0, 0.96, 0.94, 0.38)
		sb_h.set_border_width_all(1)
		sb_h.shadow_color = Color(0.0, 0.0, 0.0, 0.52)
		sb_h.shadow_size = 6
		sb_h.shadow_offset = Vector2(0, 2)
		sb_p.border_color = Color(0.0, 0.0, 0.0, 0.35)
		sb_p.set_border_width_all(1)
	elif _skin() == "e2019":
		# Glossy top edge, like broadcast graphics
		for s in [sb_n, sb_h]:
			s.border_color = Color(1, 1, 1, 0.28)
			s.border_width_top = 1
	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_p)
	btn.add_theme_stylebox_override("disabled", sb_d)
	btn.add_theme_stylebox_override("focus", sb_h)


static func style_ghost_button(btn: Button, font_sz: int = 14) -> void:
	## Quiet secondary button. Modern: a soft filled chip. 2019: an outlined slanted bar. 1919: a brass-ruled tab.
	btn.add_theme_font_override("font", font_caps())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color(COL_TEXT, 0.86))
	btn.add_theme_color_override("font_hover_color", COL_BONE)
	btn.add_theme_color_override("font_pressed_color", COL_BONE)
	btn.add_theme_color_override("font_focus_color", COL_BONE)
	btn.add_theme_color_override("font_disabled_color", Color(COL_TEXT_MUTED, 0.6))
	btn.add_theme_color_override("icon_normal_color", Color(COL_TEXT, 0.86))
	btn.add_theme_color_override("icon_hover_color", COL_BONE)
	btn.add_theme_color_override("icon_pressed_color", COL_BONE)
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	# Text-forward: no slab at rest. Modern: a soft pill appears under the pointer. 2019: an underline that turns
	# red. 1919: a ruled line under the words, like a form field, that warms to brass.
	match _skin():
		"modern":
			# a soft filled chip, no outline; hover lifts the fill and lights its floor
			var n := make_button_style(Color(0.76, 0.84, 0.94, 0.075), Color(0, 0, 0, 0), 0, 0)
			var h := make_button_style(Color(0.76, 0.84, 0.94, 0.14), Color(0.88, 0.93, 0.99, 0.55), 0, 0)
			h.border_width_bottom = 1
			var pr := make_button_style(Color(0.76, 0.84, 0.94, 0.20), COL_BONE, 0, 0)
			pr.border_width_bottom = 1
			var d := make_button_style(Color(0.76, 0.84, 0.94, 0.025), Color(0, 0, 0, 0), 0, 0)
			btn.add_theme_stylebox_override("normal", n)
			btn.add_theme_stylebox_override("hover", h)
			btn.add_theme_stylebox_override("pressed", pr)
			btn.add_theme_stylebox_override("disabled", d)
			btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		"e2019":
			var n := make_button_style(Color(1, 1, 1, 0.04), Color(1, 1, 1, 0.22), 0, 0)
			n.border_width_bottom = 2
			var h := make_button_style(Color(1, 1, 1, 0.08), COL_CRIMSON, 0, 0)
			h.border_width_bottom = 2
			var pr := make_button_style(Color(COL_CRIMSON.r, COL_CRIMSON.g, COL_CRIMSON.b, 0.35), COL_CRIMSON, 0, 0)
			pr.border_width_bottom = 2
			var d := make_button_style(Color(0, 0, 0, 0), Color(1, 1, 1, 0.08), 0, 0)
			d.border_width_bottom = 1
			btn.add_theme_stylebox_override("normal", n)
			btn.add_theme_stylebox_override("hover", h)
			btn.add_theme_stylebox_override("pressed", pr)
			btn.add_theme_stylebox_override("disabled", d)
			btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		_:
			var line: Color = COL_BORDER_BRIGHT
			var n := make_button_style(Color(0, 0, 0, 0.10), Color(line, line.a * 0.75), 0, 0)
			n.border_width_bottom = 1
			var h := make_button_style(Color(COL_AMBER.r, COL_AMBER.g, COL_AMBER.b, 0.10), line, 0, 0)
			h.border_width_bottom = 2
			var pr := make_button_style(Color(COL_AMBER.r, COL_AMBER.g, COL_AMBER.b, 0.18), COL_BONE, 0, 0)
			pr.border_width_bottom = 2
			var d := make_button_style(Color(0, 0, 0, 0), Color(line, 0.15), 0, 0)
			d.border_width_bottom = 1
			btn.add_theme_stylebox_override("normal", n)
			btn.add_theme_stylebox_override("hover", h)
			btn.add_theme_stylebox_override("pressed", pr)
			btn.add_theme_stylebox_override("disabled", d)
			btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())


## One option in a row of mutually exclusive options (difficulty, window mode, map mode, speed, sort, tabs).
## The row reads as a single control: a shared track, with the chosen option as a thumb inside it
## (modern: a light pill in a dark pill track; 2019: a slanted red bar on a navy strip; 1919: an inked,
## underlined entry on a ruled strip). Call on every option whenever the choice changes; the row's spacing
## is set to 0 so the track is continuous.
static func style_choice(btn: Button, selected: bool, accent: Color = COL_CRIMSON, font_sz: int = 12) -> void:
	btn.add_theme_font_override("font", font_caps())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var box := btn.get_parent() as BoxContainer
	var first: bool = true
	var last: bool = true
	if box != null:
		box.add_theme_constant_override("separation", 0)
		var sibs: Array = []
		for c in box.get_children():
			if c is Button and (c as Control).visible:
				sibs.append(c)
		first = sibs.is_empty() or sibs[0] == btn
		last = sibs.is_empty() or sibs.back() == btn
	var sk: String = _skin()
	var track: Color
	var thumb: Color
	var fc_on: Color
	var fc_off: Color = Color(COL_TEXT, 0.62)
	match sk:
		"modern":
			track = Color(0.032, 0.039, 0.052, 0.88)
			if accent.is_equal_approx(COL_BONE) or accent.s < 0.15:
				thumb = Color(0.18, 0.22, 0.28, 1.0)
				fc_on = COL_BONE
			else:
				thumb = accent.darkened(0.12)
				fc_on = Color(0.06, 0.07, 0.08) if thumb.get_luminance() > 0.55 else Color(0.98, 0.97, 0.95)
				thumb = readable_fill(thumb, fc_on)
		"e2019":
			track = Color(0.02, 0.03, 0.07, 0.75)
			thumb = accent if accent != COL_BONE else COL_CRIMSON
			fc_on = Color.WHITE if thumb.get_luminance() < 0.6 else Color(0.05, 0.06, 0.09)
			thumb = readable_fill(thumb, fc_on)
		_:
			track = Color(0, 0, 0, 0.20)
			thumb = Color(COL_AMBER.r, COL_AMBER.g, COL_AMBER.b, 0.16)
			fc_on = COL_BONE
	var mk := func(fill: Color, on: bool, hover: bool) -> StyleBoxFlat:
		var sb := StyleBoxFlat.new()
		sb.anti_aliasing = true
		sb.content_margin_left = 12
		sb.content_margin_right = 12
		sb.content_margin_top = 6
		sb.content_margin_bottom = 6
		match sk:
			"modern":
				# Continuous machined instrument trough with crisp 1px steel borders and a lit top accent on active segment
				sb.bg_color = fill if on else (Color(0.76, 0.84, 0.94, 0.085) if hover else track)
				var r: int = 2
				sb.corner_radius_top_left = r if first else 0
				sb.corner_radius_bottom_left = r if first else 0
				sb.corner_radius_top_right = r if last else 0
				sb.corner_radius_bottom_right = r if last else 0
				sb.corner_detail = 3
				# One dark trough, no outlines: the options sit in it as words, the chosen one as a filled thumb
				# with a lit top edge; a faint tick parts neighbours that are both unchosen
				if on:
					var top_c: Color = Color(0.92, 0.94, 0.98, 0.85) if (accent.is_equal_approx(COL_BONE) or accent.s < 0.15) else accent.lightened(0.28)
					sb.border_color = top_c
					sb.border_width_top = 2
				else:
					sb.border_color = Color(0.76, 0.84, 0.94, 0.07)
					sb.border_width_right = 0 if last else 1
			"e2019":
				sb.bg_color = fill if on else (Color(1, 1, 1, 0.07) if hover else track)
				sb.skew = Vector2(0.16, 0)
				sb.border_color = Color(1, 1, 1, 0.10)
				sb.border_width_right = 0 if last or on else 1
				if on:
					sb.border_color = Color(1, 1, 1, 0.30)
					sb.border_width_top = 1
			_:
				sb.bg_color = fill if on else (Color(COL_AMBER.r, COL_AMBER.g, COL_AMBER.b, 0.07) if hover else track)
				sb.border_color = COL_BORDER_BRIGHT if on else Color(COL_BORDER_BRIGHT, 0.35)
				sb.border_width_bottom = 2 if on else 1
				sb.border_width_right = 0 if last else 1
				if not on:
					sb.border_color = Color(COL_BORDER_BRIGHT, 0.30)
		return sb
	var sb_n: StyleBoxFlat = mk.call(thumb, selected, false)
	var sb_h: StyleBoxFlat = mk.call(thumb.lightened(0.06), selected, true)
	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_h)
	btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())   # focus is drawn over the state: keep it from lighting a segment
	# an option you can't pick yet is only words: no track, so it doesn't pose as a button
	var sb_d: StyleBoxFlat = mk.call(Color(0, 0, 0, 0), false, false)
	sb_d.bg_color = Color(0, 0, 0, 0)
	if sk == "e1919":
		sb_d.border_color = Color(COL_BORDER_BRIGHT, 0.15)
	btn.add_theme_stylebox_override("disabled", sb_d)
	var fc: Color = fc_on if selected else fc_off
	btn.add_theme_color_override("font_color", fc)
	btn.add_theme_color_override("font_hover_color", fc_on if selected else COL_BONE)
	btn.add_theme_color_override("font_pressed_color", fc_on if selected else COL_BONE)
	btn.add_theme_color_override("font_focus_color", fc)
	# icons follow the text colour (a white icon would vanish on a light thumb)
	btn.add_theme_color_override("icon_normal_color", fc)
	btn.add_theme_color_override("icon_hover_color", fc_on if selected else COL_BONE)
	btn.add_theme_color_override("icon_pressed_color", fc_on if selected else COL_BONE)
	btn.add_theme_color_override("icon_focus_color", fc)
	btn.add_theme_color_override("font_disabled_color", Color(COL_TEXT_MUTED, 0.45))


static func style_nav_item(btn: Button, accent: Color = COL_CRIMSON, font_sz: int = 16) -> void:
	## A menu entry on the backdrop. Modern: a soft rounded highlight. 2019: a red slanted bar sweeps in.
	## 1919: a brass rule and a pointing index on hover.
	btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn.add_theme_font_override("font", font_caps())
	btn.add_theme_font_size_override("font_size", font_sz)
	btn.add_theme_color_override("font_color", Color(COL_TEXT, 0.78))
	btn.add_theme_color_override("font_hover_color", COL_BONE if _skin() != "e2019" else Color.WHITE)
	btn.add_theme_color_override("font_pressed_color", COL_BONE)
	btn.add_theme_color_override("font_focus_color", COL_BONE)
	btn.add_theme_color_override("font_disabled_color", Color(COL_TEXT_MUTED, 0.5))
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

	var sb_n := StyleBoxFlat.new()
	sb_n.bg_color = Color(0, 0, 0, 0)
	sb_n.border_color = COL_HAIRLINE
	sb_n.border_width_bottom = 1
	sb_n.content_margin_left = 8 if _skin() == "modern" else 4
	sb_n.content_margin_right = 14
	sb_n.content_margin_top = 8
	sb_n.content_margin_bottom = 8

	var sb_h := StyleBoxFlat.new()
	sb_h.content_margin_left = 14
	sb_h.content_margin_right = 14
	sb_h.content_margin_top = 8
	sb_h.content_margin_bottom = 8
	match _skin():
		"modern":
			sb_h.bg_color = Color(0.76, 0.84, 0.94, 0.08)
			sb_h.border_color = accent
			sb_h.border_width_left = 2
			sb_h.border_width_bottom = 1
			sb_h.set_corner_radius_all(2)
			sb_h.corner_detail = 2
		"e2019":
			sb_h.bg_color = accent
			sb_h.skew = Vector2(0.18, 0)
		_:
			sb_h.bg_color = Color(COL_AMBER.r, COL_AMBER.g, COL_AMBER.b, 0.10)
			sb_h.border_color = COL_BORDER_BRIGHT
			sb_h.border_width_left = 3
			sb_h.border_width_bottom = 1
	var sb_p := sb_h.duplicate()
	sb_p.bg_color = Color(sb_h.bg_color.r, sb_h.bg_color.g, sb_h.bg_color.b, minf(1.0, sb_h.bg_color.a + 0.12))
	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_p)
	btn.add_theme_stylebox_override("disabled", sb_n.duplicate())
	btn.add_theme_stylebox_override("focus", sb_h)


static func style_list_row(btn: Button, selected: bool = false, accent: Color = COL_CRIMSON) -> void:
	## Table row: hairline separator; hover and selection by skin.
	btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var sb_n := StyleBoxFlat.new()
	sb_n.bg_color = Color(accent.r, accent.g, accent.b, 0.14) if selected else Color(0, 0, 0, 0)
	sb_n.border_color = accent if selected else COL_HAIRLINE
	sb_n.border_width_left = 2 if selected else 0
	sb_n.border_width_bottom = 1
	sb_n.content_margin_left = 10
	sb_n.content_margin_right = 10
	sb_n.content_margin_top = 5
	sb_n.content_margin_bottom = 5
	if _skin() == "modern":
		sb_n.set_corner_radius_all(2)
	var sb_h := sb_n.duplicate()
	sb_h.bg_color = Color(0.76, 0.84, 0.94, 0.075)
	sb_h.border_color = accent
	sb_h.border_width_left = 2
	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_h)
	btn.add_theme_stylebox_override("focus", sb_h)


## A real toggle: a track with a sliding knob and the state written beside it (modern: a rounded switch;
## 2019: a slanted bar; 1919: a brass lever plate). The button keeps its text for screen readers but draws none.
static func make_switch_button(is_on: bool, on_text: String = "ON", off_text: String = "OFF", accent: Color = COL_CRIMSON) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(92, 30)
	b.flat = true
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var sw := ToggleSwitch.new()
	sw.name = "Switch"
	sw.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	b.add_child(sw)
	b.mouse_entered.connect(func(): sw.hover = true)
	b.mouse_exited.connect(func(): sw.hover = false)
	update_switch_button(b, is_on, on_text, off_text, accent)
	return b


static func update_switch_button(b: Button, is_on: bool, on_text: String = "ON", off_text: String = "OFF", accent: Color = COL_CRIMSON) -> void:
	b.text = ""
	b.tooltip_text = b.tooltip_text
	var sw := b.get_node_or_null("Switch") as ToggleSwitch
	if sw == null:
		return
	sw.label = on_text if is_on else off_text
	sw.accent = accent if accent.s > 0.25 else COL_CRIMSON
	sw.set_on(is_on)


class ToggleSwitch extends Control:
	var on: bool = false
	var hover: bool = false:
		set(v):
			hover = v
			queue_redraw()
	var label: String = ""
	var accent: Color = Color(0.96, 0.30, 0.27)
	var _k: float = -1.0   # knob position 0..1, eases to `on`

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func set_on(v: bool) -> void:
		on = v
		if _k < 0.0 or ThemeFactory._reduced_motion():
			_k = 1.0 if v else 0.0
		set_process(true)
		queue_redraw()

	func _process(delta: float) -> void:
		var t: float = 1.0 if on else 0.0
		_k = move_toward(_k, t, delta * 7.0)
		queue_redraw()
		if is_equal_approx(_k, t):
			set_process(false)

	func _draw() -> void:
		var sk: String = ThemeFactory._skin()
		var tw: float = 42.0 if sk == "modern" else 44.0
		var th: float = 18.0
		var r := Rect2(size.x - tw - 2.0, (size.y - th) * 0.5, tw, th)
		var k: float = clampf(_k, 0.0, 1.0)
		var off_col := Color(ThemeFactory.COL_TEXT, 0.16 if not hover else 0.24)
		var track: Color = off_col.lerp(accent, k)
		var f: Font = ThemeFactory.font_caps()
		var lc: Color = ThemeFactory.COL_TEXT.lerp(accent.lightened(0.3), k * 0.6) if on else Color(ThemeFactory.COL_TEXT_MUTED, 0.9)
		draw_string(f, Vector2(0.0, size.y * 0.5 + 4.0), label, HORIZONTAL_ALIGNMENT_RIGHT, r.position.x - 10.0, 11, lc)
		match sk:
			"modern":
				# Precision machined tactical slide switch (no iOS pill)
				draw_rect(r, Color(0.032, 0.039, 0.052, 0.95), true)
				if k > 0.01:
					draw_rect(Rect2(r.position + Vector2(2, 2), Vector2((r.size.x - 4.0) * k, r.size.y - 4.0)), Color(accent, 0.48 * k), true)
				var rim_c: Color = Color(0.76, 0.84, 0.94, 0.26 if not hover else 0.45).lerp(Color(accent.lightened(0.25), 0.85), k)
				draw_rect(r, rim_c, false, 1.0)
				var kw: float = 16.0
				var kx_m: float = lerpf(r.position.x + 2.0, r.end.x - kw - 2.0, k)
				var knob := Rect2(kx_m, r.position.y + 2.0, kw, r.size.y - 4.0)
				draw_rect(knob, Color(0.84, 0.86, 0.90).lerp(Color(0.97, 0.96, 0.94), k), true)
				draw_line(knob.position + Vector2(0, 0.5), Vector2(knob.end.x, knob.position.y + 0.5), Color(1, 1, 1, 0.55), 1.0)
				var gx: float = floor(knob.position.x + knob.size.x * 0.5) + 0.5
				draw_line(Vector2(gx, knob.position.y + 3.0), Vector2(gx, knob.end.y - 3.0), Color(0.18, 0.21, 0.26, 0.55), 1.0)
			"e2019":
				var pts := PackedVector2Array([r.position + Vector2(4, 0), Vector2(r.end.x, r.position.y), r.end - Vector2(4, 0), Vector2(r.position.x, r.end.y)])
				draw_colored_polygon(pts, track)
				var kx: float = lerpf(r.position.x + 2.0, r.end.x - 18.0, k)
				draw_colored_polygon(PackedVector2Array([Vector2(kx + 4, r.position.y + 2), Vector2(kx + 18, r.position.y + 2), Vector2(kx + 14, r.end.y - 2), Vector2(kx, r.end.y - 2)]), Color.WHITE)
			_:
				# a brass plate with a lever that throws left or right
				draw_rect(r, Color(0, 0, 0, 0.25), true)
				draw_rect(r, Color(ThemeFactory.COL_BORDER_BRIGHT, 0.8), false, 1.0)
				if k > 0.01:
					draw_rect(Rect2(r.position + Vector2(2, 2), Vector2((r.size.x - 4.0) * k, r.size.y - 4.0)), Color(accent, 0.55 * k), true)
				var kx2: float = lerpf(r.position.x + 3.0, r.end.x - 13.0, k)
				draw_rect(Rect2(kx2, r.position.y - 2.0, 10.0, r.size.y + 4.0), Color(0.86, 0.72, 0.44), true)
				draw_rect(Rect2(kx2, r.position.y - 2.0, 10.0, r.size.y + 4.0), Color(0.30, 0.22, 0.10), false, 1.0)


static func _make_grabber_texture(fill: Color, rim: Color, round_knob: bool) -> Texture2D:
	var w: int = 16 if round_knob else 14
	var h: int = 16 if round_knob else 18
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in range(h):
		for x in range(w):
			if round_knob:
				var d: float = Vector2(x + 0.5 - w * 0.5, y + 0.5 - h * 0.5).length()
				if d <= 7.0:
					img.set_pixel(x, y, rim if d > 5.6 else fill)
			elif x >= 1 and x <= w - 2 and y >= 1 and y <= h - 2:
				var is_edge: bool = (x == 1 or x == w - 2 or y == 1 or y == h - 2)
				img.set_pixel(x, y, rim if is_edge else fill)
	return ImageTexture.create_from_image(img)


static func get_theme() -> Theme:
	var sk: String = _skin()
	if _themes.has(sk):
		return _themes[sk]
	var t := Theme.new()
	t.default_font = font_body()
	t.default_font_size = 14

	t.set_color("font_color", "Label", COL_TEXT)
	t.set_color("font_color", "Button", COL_TEXT)
	t.set_color("font_hover_color", "Button", COL_BONE)
	t.set_color("font_pressed_color", "Button", COL_BONE)
	t.set_color("font_disabled_color", "Button", Color(COL_TEXT_MUTED, 0.6))
	t.set_font("font", "Button", font_caps())

	t.set_stylebox("panel", "PanelContainer", make_panel_style())
	t.set_stylebox("panel", "Panel", make_panel_style())
	var line: Color = COL_BORDER_BRIGHT
	# Modern: a plain button is a filled chip with no outline (the other skins keep their ruled edges)
	var bw: int = 0 if sk == "modern" else 1
	t.set_stylebox("normal", "Button", make_button_style(Color(0.76, 0.84, 0.94, 0.075) if sk == "modern" else Color(1, 1, 1, 0.025), Color(line, 0.5), 0, bw))
	t.set_stylebox("hover", "Button", make_button_style(Color(0.76, 0.84, 0.94, 0.14) if sk == "modern" else Color(1, 1, 1, 0.08), line, 0, bw))
	t.set_stylebox("pressed", "Button", make_button_style(Color(1, 1, 1, 0.18) if sk == "modern" else Color(1, 1, 1, 0.14), COL_BONE, 0, bw))
	t.set_stylebox("disabled", "Button", make_button_style(Color(0.76, 0.84, 0.94, 0.02) if sk == "modern" else Color(0, 0, 0, 0), Color(line, 0.12), 0, bw))
	t.set_stylebox("focus", "Button", make_button_style(Color(1, 1, 1, 0.08), line, 0, bw))

	# Inputs: underlined fields (1919, 2019) or recessed instrument fields (modern)
	var le_n := StyleBoxFlat.new()
	le_n.bg_color = Color(0.032, 0.039, 0.052, 0.92) if sk == "modern" else Color(1, 1, 1, 0.03)
	le_n.border_color = Color(0.76, 0.84, 0.94, 0.22) if sk == "modern" else Color(COL_TEXT, 0.28)
	# a recessed field with a floor line (modern) or an underline (the others), never a framed box
	le_n.border_width_bottom = 1
	if sk == "modern":
		le_n.set_corner_radius_all(2)
		le_n.corner_radius_bottom_left = 0
		le_n.corner_radius_bottom_right = 0
	le_n.content_margin_left = 10
	le_n.content_margin_right = 10
	le_n.content_margin_top = 7
	le_n.content_margin_bottom = 7
	var le_f := le_n.duplicate()
	le_f.border_color = COL_CRIMSON
	le_f.border_width_bottom = 2
	le_f.bg_color = Color(0.045, 0.054, 0.072, 0.96) if sk == "modern" else Color(1, 1, 1, 0.05)
	t.set_stylebox("normal", "LineEdit", le_n)
	t.set_stylebox("focus", "LineEdit", le_f)
	t.set_color("font_color", "LineEdit", COL_TEXT)
	t.set_color("font_placeholder_color", "LineEdit", COL_TEXT_MUTED)
	t.set_color("caret_color", "LineEdit", COL_CRIMSON)
	t.set_color("selection_color", "LineEdit", Color(COL_CRIMSON.r, COL_CRIMSON.g, COL_CRIMSON.b, 0.35))

	# Slider: crisp track + machined rectangular grabber across all skins
	var sl_bg := StyleBoxFlat.new()
	sl_bg.bg_color = Color(COL_TEXT, 0.14)
	sl_bg.content_margin_top = 1
	sl_bg.content_margin_bottom = 1
	var sl_fill := StyleBoxFlat.new()
	sl_fill.bg_color = COL_CRIMSON
	var sl_fill_hl := StyleBoxFlat.new()
	sl_fill_hl.bg_color = COL_CRIMSON.lightened(0.14)
	if sk == "modern":
		for s in [sl_bg, sl_fill, sl_fill_hl]:
			s.set_corner_radius_all(1)
	t.set_stylebox("slider", "HSlider", sl_bg)
	t.set_stylebox("grabber_area", "HSlider", sl_fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", sl_fill_hl)
	if DisplayServer.get_name() != "headless":
		if not _grabber_tex.has(sk):
			_grabber_tex[sk] = [_make_grabber_texture(COL_BONE, Color(0.30, 0.34, 0.40) if sk != "e1919" else Color(0.55, 0.42, 0.22), false),
				_make_grabber_texture(Color.WHITE, COL_CRIMSON, false)]
		t.set_icon("grabber", "HSlider", _grabber_tex[sk][0])
		t.set_icon("grabber_highlight", "HSlider", _grabber_tex[sk][1])

	# Scrollbars: razor-thin tactical slivers
	var sb_track := StyleBoxFlat.new()
	sb_track.bg_color = Color(0, 0, 0, 0)
	sb_track.content_margin_left = 4
	sb_track.content_margin_right = 4
	var sb_grab := StyleBoxFlat.new()
	sb_grab.bg_color = Color(COL_TEXT, 0.18)
	var sb_grab_h := StyleBoxFlat.new()
	sb_grab_h.bg_color = Color(COL_TEXT, 0.36)
	var sb_grab_p := StyleBoxFlat.new()
	sb_grab_p.bg_color = COL_CRIMSON
	if sk == "modern":
		for s in [sb_grab, sb_grab_h, sb_grab_p]:
			s.set_corner_radius_all(1)
	for cls in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", cls, sb_track)
		t.set_stylebox("grabber", cls, sb_grab)
		t.set_stylebox("grabber_highlight", cls, sb_grab_h)
		t.set_stylebox("grabber_pressed", cls, sb_grab_p)

	# Progress bars
	var pb_bg := StyleBoxFlat.new()
	pb_bg.bg_color = Color(COL_TEXT, 0.08)
	var pb_fill := StyleBoxFlat.new()
	pb_fill.bg_color = COL_CYAN
	if sk == "modern":
		pb_bg.set_corner_radius_all(1)
		pb_fill.set_corner_radius_all(1)
	t.set_stylebox("background", "ProgressBar", pb_bg)
	t.set_stylebox("fill", "ProgressBar", pb_fill)

	var tip := make_panel_style(COL_PANEL_SOLID, COL_BORDER_BRIGHT, 2, 1, 10, 8)
	tip.shadow_size = 8
	t.set_stylebox("panel", "TooltipPanel", tip)
	t.set_color("font_color", "TooltipLabel", COL_TEXT)
	t.set_font("font", "TooltipLabel", font_body())
	t.set_font_size("font_size", "TooltipLabel", 13)

	_themes[sk] = t
	return t
