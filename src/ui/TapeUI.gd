extends RefCounted
## Workshop finishes used by the recording shelf, viewing table and controls.
const BONE := Color("f3eee4")
const SUB := Color("c0c6cb")
const FOOT := Color("aab1b9")
const GLASS := Color("0b1016")
const PANEL := Color("171d23")
const KEY := Color("252c34")
const LINE := Color("414a52")
const GOLD := Color("f1bd72")
const BLACK := Color("17120c")
const STOCK := preload("res://assets/fonts/OldStandard-Bold.ttf")
const HEAD := preload("res://assets/fonts/Barlow-Bold.ttf")
const BODY := preload("res://assets/fonts/Barlow-SemiBold.ttf")
const NUMBER := preload("res://assets/fonts/IBMPlexMono-Medium.ttf")
const P := preload("res://src/ui/Print.gd")
const TYPE := preload("res://assets/fonts/SpecialElite-Regular.ttf")


static func condensed() -> Font:
	return P.face("Oswald-Variable",625)


static func accent(medium: String) -> Color:
	if medium == "film":
		return Color("efcb8a")
	if medium == "vhs":
		return ThemeFactory.COL_AMBER.lightened(0.18)
	return ThemeFactory.COL_CYAN.lightened(0.22)


static func stock(medium: String) -> String:
	return {"film":"35 MM", "phone":"PHONE", "stream":"LIVE FEED", "cctv":"CCTV", "vhs":"VHS"}.get(medium, "VIDEO")


static func plate(fill: Color, border: Color, radius := 3, inset := 0) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = border
	box.set_corner_radius_all(radius)
	box.set_border_width_all(1)
	box.set_content_margin_all(float(inset))
	return box


static func backdrop(parent: Node, tint := GLASS) -> ColorRect:
	var bg := ColorRect.new()
	bg.color = tint
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return bg


static func position(node: Control, x: float, y: float, w: float, h: float) -> void:
	node.position = Vector2(roundf(x),roundf(y))
	node.size = Vector2(maxf(1,roundf(w)),maxf(1,roundf(h)))


static func label(parent: Node, text: String, point := 14, font: Font = BODY, colour := BONE) -> Label:
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.add_theme_font_override("font",font)
	l.add_theme_font_size_override("font_size",point)
	l.add_theme_color_override("font_color",colour)
	l.text = text
	parent.add_child(l)
	return l


static func button(parent: Node, text: String, action: Callable, hint := "", point := 14) -> Button:
	var b := Button.new()
	b.text = text
	b.clip_text = true
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.add_theme_font_override("font",BODY)
	b.add_theme_font_size_override("font_size",point)
	b.focus_mode = Control.FOCUS_ALL
	b.tooltip_text = hint
	if action.is_valid():
		b.pressed.connect(action)
	parent.add_child(b)
	style(b)
	return b


static func style(b: Button, selected := false, tint := GOLD) -> void:
	var base := tint if selected else KEY
	var pad := plate(base, tint.lightened(.15) if selected else LINE, 3, 3)
	pad.border_width_bottom = 3
	pad.border_color = tint.darkened(.30) if selected else Color("38434e")
	var hover := plate(base.lightened(.10), tint, 3, 3)
	hover.border_width_bottom = 3
	var depressed := plate(base.darkened(.04), tint, 3, 3)
	depressed.content_margin_top = 5
	depressed.content_margin_bottom = 1
	var ring := plate(Color.TRANSPARENT, BONE, 4)
	ring.set_border_width_all(2)
	ring.set_expand_margin_all(2.0)
	b.add_theme_stylebox_override("normal",pad)
	b.add_theme_stylebox_override("hover",hover)
	b.add_theme_stylebox_override("pressed",depressed)
	b.add_theme_stylebox_override("focus",ring)
	b.add_theme_stylebox_override("disabled",plate(PANEL,Color(LINE,.55),3,3))
	for state in ["font_color","font_pressed_color","font_hover_color","font_hover_pressed_color","font_focus_color"]:
		b.add_theme_color_override(state, BLACK if selected else BONE)
	b.add_theme_color_override("font_disabled_color",Color(FOOT,.67))


static func tab_cycle(items: Array) -> void:
	var order: Array[Control] = []
	for node in items:
		if node == null or not node.is_visible_in_tree() or node.focus_mode == Control.FOCUS_NONE:
			continue
		if node is BaseButton and node.disabled:
			continue
		order.append(node)
	for i in order.size():
		var link := order[i]
		link.focus_next = link.get_path_to(order[(i + 1) % order.size()])
		link.focus_previous = link.get_path_to(order[i-1])


static func stamp(seconds: float, fps: float) -> String:
	var frames := maxi(0, floori(seconds*fps+.001))
	var sec := floori(frames/fps)
	return "%02d:%02d:%02d" % [sec / 60,sec % 60,frames % int(fps)]


static func seconds_text(seconds: float) -> String:
	var s := maxi(0,roundi(seconds))
	return "%d:%02d" % [s / 60,s % 60]


static func topmost(node: Control) -> bool:
	if not node.is_visible_in_tree():
		return false
	var scopes := node.get_tree().get_nodes_in_group("kb_nav_root")
	for i in range(scopes.size()-1,-1,-1):
		var scope := scopes[i]
		if scope is CanvasItem and scope.is_visible_in_tree():
			return scope == node
	return true

