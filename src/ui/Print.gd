extends RefCounted

## Printed matter and screen furniture. Supply an explicit era for a mixed
## collection such as the listening room. Otherwise use the active edition.
const T := preload("res://src/ui/ThemeFactory.gd")
const INK := Color("241e17")
const RUBY := Color("8d291d")
const PARCHMENT := Color("e4d3ac")
const COAL := Color("0b1011")
const PORCELAIN := Color("f8f3e6")
const VERDIGRIS := Color("a6d7c5")
const FLARE := Color("ff694f")
const INDIGO := Color("101e38")
const OXIDE := Color("b92c1b")
const CALLOUT := Color("f0bb62")
const LINE := Color("91ada1")
const COLORS := {
	"modern": {
		"ground":"0b1011", "stock":"141e1f", "raised":"202d2c", "key":"ff7255",
		"paper":"ebe7d8", "ink":"182121", "line":"435250", "type":"f6f1e4",
		"muted":"b1bcb5", "soft":"a2d7c6", "action":"b73623", "mark":"953122"
	},
	"e1919":{
		"ground":"15130f", "stock":"25201a", "raised":"372f23", "key":"f3b961",
		"paper":"e4d3ac", "ink":"241e17", "line":"736044", "type":"faedcf",
		"muted":"d1c3a6", "soft":"e1c38b", "action":"8d291d", "mark":"802419"
	},
	"e2019":{
		"ground":"070f1e", "stock":"101e38", "raised":"193258", "key":"ff635d",
		"paper":"f0f3f7", "ink":"0b1e38", "line":"425779", "type":"ffffff",
		"muted":"b2c1d9", "soft":"78ccff", "action":"bb2233", "mark":"aa1831"
	},
}
static var _faces: Dictionary = {}


static func color(key: String, era: String = "") -> Color:
	var current: String = era if era != "" else T._skin()
	var scheme: Dictionary = COLORS.get(current, COLORS.modern)
	if T._high_contrast():
		if key in ["muted","type"]:
			return Color.WHITE
		if key in ["ink", "ground"]:
			return Color.BLACK
		if key == "paper":
			return Color.WHITE
		if key == "line":
			return Color("869a9a")
	return Color(scheme[key])


static func face(family: String, weight: int = 0, space: int = 0) -> Font:
	if DisplayServer.get_name() == "headless":
		return ThemeDB.fallback_font
	var key := "%s%d_%d" % [family, weight, space]
	if not _faces.has(key):
		var f := FontVariation.new()
		f.base_font = load("res://assets/fonts/%s.ttf" % family)
		if weight != 0:
			f.variation_opentype = {"weight": weight}
		f.set_spacing(TextServer.SPACING_GLYPH, space)
		_faces[key] = f
	return _faces[key]


static func font(role: String, era: String = "") -> Font:
	var when: String = era if era != "" else T._skin()
	match role:
		"head", "title":
			match when:
				"e1919": return face("OldStandard-Bold", 0, -1 if role == "title" else 0)
				"e2019": return face("Oswald-Variable", 650 if role == "title" else 530)
				_: return face("Inter-Variable", 740 if role == "title" else 630, -1 if role == "title" else 0)
		"body":
			return face("OldStandard-Regular") if when == "e1919" else face("Inter-Variable", 450)
		"strong":
			return face("OldStandard-Bold") if when == "e1919" else face("Inter-Variable", 660)
		"label":
			if when == "e1919":
				return face("SpecialElite-Regular")
			if when == "e2019":
				return face("Barlow-Bold", 0, 1)
			return face("IBMPlexMono-SemiBold", 0, 1)
		"number": return face("IBMPlexMono-SemiBold")
		"stamp": return face("Oswald-Variable", 570, 1)
		"type": return face("SpecialElite-Regular")
		_: return face("IBMPlexMono-Medium")


static func style(bg: Color, x: int = 0, y: int = 0, line: Color = Color.TRANSPARENT, w: int = 0) -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = bg
	st.anti_aliasing = false
	st.border_color = line
	st.set_border_width_all(w)
	st.content_margin_left = x
	st.content_margin_right = x
	st.content_margin_top = y
	st.content_margin_bottom = y
	return st


static func text(parent: Node, caption: String, role: String, px: int, ink: Color, era: String = "", wrap := false) -> Label:
	var l := Label.new()
	l.text = caption
	l.add_theme_font_override("font", font(role, era))
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", ink)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if parent:
		parent.add_child(l)
	return l


static func rule(parent: Node, ink: Color, thick := 1, vert := false) -> ColorRect:
	var r := ColorRect.new()
	r.color = ink
	r.custom_minimum_size = Vector2(thick, 0) if vert else Vector2(0, thick)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(r)
	return r


static func margin(parent: Node, x: int, y: int, right: int = -1, bottom: int = -1) -> MarginContainer:
	var frame := MarginContainer.new()
	frame.add_theme_constant_override("margin_left", x)
	frame.add_theme_constant_override("margin_top", y)
	frame.add_theme_constant_override("margin_right", right if right >= 0 else x)
	frame.add_theme_constant_override("margin_bottom", bottom if bottom >= 0 else y)
	parent.add_child(frame)
	return frame


static func row(parent: Node, gap: int = 8, expand := false) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	if expand:
		h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(h)
	return h


static func col(parent: Node, gap: int = 8, expand := false) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", gap)
	if expand:
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(v)
	return v


static func panel(parent: Node, bg: Color, x: int = 0, y: int = 0) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", style(bg, x, y))
	parent.add_child(p)
	return p


static func gap(parent: Node, extent: int = -1) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if extent < 0:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	elif parent is HBoxContainer:
		c.custom_minimum_size.x = extent
	else:
		c.custom_minimum_size.y = extent
	parent.add_child(c)
	return c


static func action(b: Button, kind := "quiet", era := "", px: int = 15) -> void:
	var ground := color("ground", era)
	var ink := color("type", era)
	var hero := kind == "main"
	var paper := kind == "paper"
	var full := kind == "chosen"
	var fill := color("action", era) if hero else (color("paper", era) if full else Color.TRANSPARENT)
	var fg := color("ink",era) if paper or full else (Color.WHITE if hero else ink)
	var hl := color("soft",era)
	var edge := color("line",era) if not paper else Color(fg, .43)
	var hover := fill.lightened(.097) if hero else (hl if full else (Color(fg,.114) if paper else color("raised",era)))
	var x := 16 if hero else 12
	var y := 8
	var normal := style(fill,x,y,edge,0 if hero or full or kind == "link" else 1)
	b.add_theme_stylebox_override("normal",normal)
	b.add_theme_stylebox_override("disabled",style(Color(fill,.24) if hero else Color.TRANSPARENT,x,y,Color(edge,.36),1))
	b.add_theme_stylebox_override("hover",style(hover,x,y,fg,1))
	b.add_theme_stylebox_override("pressed",style(hover.darkened(.13),x,y,fg,1))
	var focus := style(Color.TRANSPARENT,x,y,fg if paper else color("key",era).lightened(.55),2)
	focus.set_expand_margin_all(2.)
	b.add_theme_stylebox_override("focus",focus)
	b.add_theme_color_override("font_disabled_color", fg.lerp(ground,.34) if not paper else Color(fg,.67))
	for attr in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
		b.add_theme_color_override(attr,fg)
	b.add_theme_font_override("font",font("strong",era))
	b.add_theme_font_size_override("font_size",px)
	b.focus_mode = Control.FOCUS_ALL
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if not b.has_meta("print_feel"):
		b.set_meta("print_feel", true)
		T.add_button_feel(b)


static func button(parent: Node, caption: String, fn: Callable, kind := "quiet", era := "", px: int = 15) -> Button:
	var b := Button.new()
	b.text = caption
	action(b,kind,era,px)
	if fn.is_valid():
		b.pressed.connect(fn)
	parent.add_child(b)
	return b


static func clear(parent: Node) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()

