extends Control

## The channel has three sets. The picture stays 4:3 in each one, including
## inside the phone. Static type and decoration need only redraw once a second
## or when a message appears. Captions and transport run on the overlay.
const PAPER := Color("efe3c7")
const INK := Color("281e18")
const SEAL := Color("8a261e")
const COBALT := Color("11294c")
const NAVY := Color("07182e")
const RED := Color("cc1734")
const ICE := Color("a8d5ff")
const MINT := Color("62f4ca")
const NIGHT := Color("0c111d")
const LILAC := Color("c1b4ff")
const WHITE := Color("ffffff")
const MUTED := Color("b4c0d9")
const CENTER := HORIZONTAL_ALIGNMENT_CENTER
const RIGHT := HORIZONTAL_ALIGNMENT_RIGHT
const WRAP := TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE

var screen: Rect2
var era: String
var _accent: Color
var _story := {}
var _next := ""
var _order := ""
var _clock := ""
var _state := ""
var _chat_count := 0
var _caption := ""
var _balanced := ""
var _bold: Font
var _body: Font
var _semi: Font
var _caps: Font
var _mono: Font


func setup(id: String, buttons: Dictionary) -> void:
	era = id
	_bold = ThemeFactory.font_display_bold()
	_body = ThemeFactory.font_body()
	_semi = ThemeFactory.font_body_semi()
	_caps = ThemeFactory.font_caps()
	_mono = ThemeFactory.font_mono()
	var base := Color("242e46")
	var corners := 4
	var text := WHITE
	match era:
		"e1919":
			screen = Rect2(78, 128, 800, 600)
			_accent = SEAL
			base = Color("e2d1b0")
			text = INK
			corners = 1
		"e2019":
			screen = Rect2(40, 111, 816, 612)
			_accent = Color("ff4a63")
			base = Color("153660")
		_:
			screen = Rect2(62, 119, 648, 486)
			_accent = MINT
			corners = 25
	for key in buttons:
		var button: Button = buttons[key]
		var fill := base
		if key == "play":
			fill = SEAL if era == "e1919" else (RED if era == "e2019" else MINT)
		var ink := text if key != "play" else (NIGHT if era == "modern" else WHITE)
		button.add_theme_font_override("font", _caps)
		button.add_theme_font_size_override("font_size", 19)
		for state in ["normal", "hover", "pressed", "focus", "disabled"]:
			var bg := fill
			match state:
				"hover": bg = fill.lerp(text, 0.12)
				"pressed": bg = fill.darkened(0.16)
				"focus": bg = Color.TRANSPARENT
				"disabled": bg.a = 0.52
			var style := StyleBoxFlat.new()
			style.bg_color = bg
			style.set_corner_radius_all(corners)
			style.border_color = text if state == "focus" else Color(text, 0.26)
			style.set_border_width_all(2 if state == "focus" else 1)
			button.add_theme_stylebox_override(state, style)
			var name_override := "font_color" if state == "normal" else "font_%s_color" % state
			button.add_theme_color_override(name_override, Color(ink, 0.56) if state == "disabled" else ink)


func present(story: Dictionary, index: int, stories: Array) -> void:
	_story = story
	_caption = ""
	_order = "%02d / %02d" % [index + 1, stories.size()]
	_chat_count = 0
	_next = "End of edition"
	if index + 1 < stories.size():
		var following: Dictionary = stories[index + 1]
		_next = ("Returning to   " if following.returning else "") + str(following.title)
		if following.interrupt:
			_next = "The wire is open"
	queue_redraw()


func update_clock(seconds: float, length: float, paused: bool, ended: bool) -> void:
	if ended:
		seconds = ceil(length)
	var new_time := "%d:%02d / %d:%02d" % [int(seconds / 60), int(seconds) % 60, int(ceil(length)) / 60, int(ceil(length)) % 60]
	var new_state := "END" if ended else ("PAUSED" if paused else "PLAY")
	var count := 1 + int(seconds >= minf(2.0, length * 0.28)) + int(seconds >= minf(4.3, length * 0.65))
	if _clock == new_time and _state == new_state and count == _chat_count:
		return
	_state = new_state
	_clock = new_time
	_chat_count = count
	queue_redraw()


func _box(rect: Rect2, color: Color, radius: int) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	draw_style_box(style, rect)


func _text(value: String, rect: Rect2, font: Font, pts: int, color: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	while pts > 17 and font.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, pts).x > rect.size.x:
		pts -= 1
	var y := rect.get_center().y + (font.get_ascent(pts) - font.get_descent(pts)) * 0.5
	draw_string(font, Vector2(rect.position.x, y), value, align, rect.size.x, pts, color)


func _paragraph(value: String, rect: Rect2, font: Font, pts: int, ink: Color, align := HORIZONTAL_ALIGNMENT_LEFT) -> float:
	if value == "":
		return 0.0
	var height := font.get_multiline_string_size(value, align, rect.size.x, pts, -1, WRAP).y
	while pts > 22 and height > rect.size.y:
		pts -= 1
		height = font.get_multiline_string_size(value, align, rect.size.x, pts, -1, WRAP).y
	var lines := maxi(1, int(rect.size.y / font.get_height(pts)))
	draw_multiline_string(font, rect.position + Vector2(0, font.get_ascent(pts)), value, align, rect.size.x, pts, lines, ink, WRAP)
	return minf(rect.size.y, height)


func _copy() -> String:
	var message: String = _story.body
	if message.to_upper() == _story.title.to_upper():
		message = ""
	if _story.choice != "":
		message += "\nDecision   /   %s" % _story.choice
	return message.strip_edges()


func _draw() -> void:
	if _story.is_empty():
		return
	match era:
		"e1919": _gazette()
		"e2019": _world_report()
		_: _phone()
	_text(_clock, Rect2(1111, 828, 210, 50), _mono, 21, INK if era == "e1919" else WHITE, CENTER)


func _gazette() -> void:
	draw_rect(Rect2(0, 0, 1600, 900), PAPER)
	draw_rect(Rect2(0, 0, 1600, 8), INK)
	for y in [94, 99, 754, 759]:
		draw_rect(Rect2(40, y, 1520, 2), INK)
	_text("THE OVERSEAS DESK", Rect2(42, 23, 380, 50), _caps, 24, INK)
	_text("The Slop Gazette", Rect2(430, 15, 740, 74), _bold, 66, INK, CENTER)
	_text(_story.stamp, Rect2(1180, 24, 375, 50), _mono, 28, INK, RIGHT)
	draw_rect(Rect2(40, 116, 876, 624), Color("1a1610"))
	for i in 19:
		for x in [51, 888]:
			_box(Rect2(x, 128 + i * 32, 17, 18), PAPER.darkened(0.13), 3)
	draw_rect(Rect2(941, 116, 2, 624), INK)
	var banner := "THE MOVING PICTURE"
	if _story.archive:
		banner = "FROM OUR FILES"
	elif _story.urgent:
		banner = "TELEGRAM   /   URGENT"
	elif _story.returning:
		banner = "RESUMING THE REEL"
	elif _story.kind == "advert":
		banner = "ADVERTISEMENT"
	elif _story.kind == "letter":
		banner = "CORRESPONDENCE"
	_text(banner, Rect2(969, 124, 579, 40), _caps, 27, SEAL, CENTER)
	_text("REEL   %s" % _order, Rect2(977, 172, 565, 34), _mono, 22, INK, CENTER)
	draw_rect(Rect2(972, 215, 578, 1), INK)
	var h := _paragraph(_story.title, Rect2(974, 244, 570, 168), _bold, 46, INK, CENTER)
	var y := 268.0 + h
	var copy := _copy()
	if _story.urgent:
		copy = EraStyle.telegram(copy)
	_paragraph(copy, Rect2(976, y, 570, 608 - y), _mono if _story.urgent else _body, 28 if _story.urgent else 31, INK)
	draw_rect(Rect2(972, 626, 578, 1), INK)
	_text("%s    /    DAY %d" % [_story.source.to_upper(), _story.day], Rect2(974, 643, 570, 35), _caps, 21, SEAL)
	_text("Edited by %s" % _story.host, Rect2(974, 681, 570, 44), _body, 30, INK)
	_text("NEXT ON THE WIRE", Rect2(44, 765, 251, 35), _caps, 19, SEAL)
	_text(_next, Rect2(310, 765, 1036, 35), _body, 26, INK)
	_text(_state, Rect2(1350, 765, 203, 35), _caps, 21, SEAL, RIGHT)


func _world_report() -> void:
	draw_rect(Rect2(0, 0, 1600, 900), NAVY)
	draw_rect(Rect2(0, 0, 1600, 733), COBALT)
	draw_rect(Rect2(0, 0, 1600, 92), Color("193f70"))
	# The arcs and oblique bars are the channel's station ident.
	for radius in range(402, 700, 27):
		draw_arc(Vector2(1540, 140), radius, 1.63, 4.0, 68, Color("ffffff0b"), 2.0, true)
	draw_colored_polygon(PackedVector2Array([Vector2(0, 0), Vector2(220, 0), Vector2(180, 92), Vector2(0, 92)]), RED)
	_text("SNN", Rect2(26, 0, 143, 82), _bold, 64, WHITE, CENTER)
	_text("WORLD REPORT", Rect2(238, 1, 442, 83), _caps, 44, WHITE)
	_text("EDITION   %s" % _order, Rect2(758, 13, 330, 59), _caps, 23, ICE, RIGHT)
	_text(_story.stamp, Rect2(1114, 12, 442, 59), _mono, 31, WHITE, RIGHT)
	draw_rect(screen.grow(3), Color("7eaad0"))
	var banner := "WORLD DESK"
	if _story.archive:
		banner = "EARLIER"
	elif _story.urgent:
		banner = "BREAKING NEWS"
	elif _story.returning:
		banner = "BACK TO OUR REPORT"
	elif _story.kind == "advert":
		banner = "ADVERTISEMENT"
	elif _story.kind == "letter":
		banner = "LETTERS TO SNN"
	draw_rect(Rect2(894, 111, 666, 67), RED if _story.urgent else Color("235b92"))
	_text(banner, Rect2(917, 107, 410, 66), _bold, 31, WHITE)
	_text("DAY %d" % _story.day, Rect2(1345, 111, 193, 67), _mono, 22, WHITE, RIGHT)
	var height := _paragraph(_story.title.to_upper(), Rect2(894, 199, 659, 200), _bold, 57, WHITE)
	var y := 226.0 + height
	draw_rect(Rect2(894, y - 7, 77, 5), RED if _story.urgent else ICE)
	_paragraph(_copy(), Rect2(894, y + 14, 659, 583 - y), _body, 32, Color("e3eefa"))
	draw_rect(Rect2(894, 614, 666, 109), WHITE)
	draw_rect(Rect2(894, 614, 10, 109), RED)
	_text(_story.host.to_upper(), Rect2(930, 616, 602, 58), _bold, 37, NAVY)
	_text(_story.source.to_upper(), Rect2(932, 675, 450, 35), _caps, 21, COBALT)
	_text(_state, Rect2(1398, 672, 140, 38), _caps, 21, RED, RIGHT)
	draw_rect(Rect2(40, 742, 174, 48), RED)
	_text("NEWSWIRE", Rect2(42, 739, 170, 48), _caps, 24, WHITE, CENTER)


func _phone() -> void:
	draw_rect(Rect2(0, 0, 1600, 900), NIGHT)
	draw_circle(Vector2(310, 292), 490, Color("121f31"))
	_box(Rect2(42, 12, 688, 783), Color("46516c"), 53)
	_box(Rect2(45, 15, 682, 777), Color("080b12"), 49)
	_box(Rect2(57, 25, 658, 753), Color("151c29"), 43)
	_box(Rect2(315, 25, 142, 21), Color("080b12"), 11)
	draw_circle(Vector2(114, 78), 29, MINT)
	_text("S", Rect2(86, 49, 56, 56), _bold, 35, NIGHT, CENTER)
	_text(_story.host, Rect2(161, 43, 344, 43), _bold, 30, WHITE)
	_text("@snn.live", Rect2(161, 79, 344, 26), _body, 20, MUTED)
	_box(Rect2(551, 55, 130, 45), RED, 13)
	draw_circle(Vector2(575, 78), 5, WHITE)
	_text("LIVE" if _state == "PLAY" else _state, Rect2(578, 53, 96, 46), _caps, 23, WHITE, CENTER)
	_box(Rect2(284, 754, 204, 6), Color("ced5e5"), 3)
	var headline := "SNN LIVE"
	if _story.archive:
		headline = "EARLIER POST"
	elif _story.urgent:
		headline = "BREAKING UPDATE"
	elif _story.returning:
		headline = "BACK TO THE FEED"
	elif _story.kind == "advert":
		headline = "ADVERTISEMENT"
	var ink := Color("ff7b8d") if _story.urgent else MINT
	draw_circle(Vector2(797, 66), 8, ink)
	_text(headline, Rect2(823, 42, 464, 48), _caps, 27, ink)
	_text(_story.stamp, Rect2(1250, 42, 302, 48), _mono, 24, WHITE, RIGHT)
	var h := _paragraph(_story.title, Rect2(790, 107, 764, 137), _bold, 55, WHITE)
	_paragraph(_copy(), Rect2(790, 126 + h, 764, 211 - h), _body, 29, Color("dfe5f3"))
	_text(_story.source.to_upper(), Rect2(790, 344, 764, 29), _caps, 19, MUTED)
	draw_rect(Rect2(790, 386, 760, 1), Color("3b4961"))
	_text("STREAM CHAT", Rect2(790, 394, 354, 51), _caps, 22, MINT)
	_text("DAY %d    /    %s" % [_story.day, _order], Rect2(1172, 394, 378, 51), _mono, 20, MUTED, RIGHT)
	for i in mini(_chat_count, _story.chat.size()):
		var pair: Array = _story.chat[i]
		var y := 453 + 115 * i
		var tint: Color = [LILAC, MINT, Color("ffbc8e")][i]
		if i == 1:
			_box(Rect2(777, y - 5, 789, 109), Color("132f34"), 15)
		draw_circle(Vector2(822, y + 35), 29, tint)
		_text(str(pair[0]).left(1).to_upper(), Rect2(793, y + 5, 58, 58), _bold, 30, NIGHT, CENTER)
		_text(pair[0] + ("    •    DESK REPLY" if i == 1 else ""), Rect2(876, y + 2, 661, 30), _semi, 22, tint)
		_paragraph(pair[1], Rect2(876, y + 34, 661, 66), _body, 25, WHITE)


## A cue should break near its centre instead of leaving a single word on
## the last line. Shape it once per cue and keep that break while paused.
func _shape_caption(text: String, width: float) -> String:
	if _caption == text:
		return _balanced
	_caption = text
	_balanced = text
	var total := _semi.get_string_size(text, CENTER, -1, 28).x
	if total > width and total < width * 2.0:
		var best := total
		for i in text.length():
			if text[i] != " ":
				continue
			var left := _semi.get_string_size(text.left(i), CENTER, -1, 28).x
			var right := _semi.get_string_size(text.substr(i + 1), CENTER, -1, 28).x
			if maxf(left, right) <= width and absf(left - right) < best:
				best = absf(left - right)
				_balanced = text.left(i) + "\n" + text.substr(i + 1)
	return _balanced


func paint_overlay(layer: Control, elapsed: float, total: float, caption: String) -> void:
	# A one-beat interruption card leaves the actual footage and its captions
	# visible. The static alternative keeps the same hierarchy with no wipe.
	var still: bool = GameState.settings.get("reduced_motion", false) or GameState.settings.get("reduce_flashing", false)
	var picture_type := "ILLUSTRATION" if _story.tape == "" else ("NEWSREEL" if era == "e1919" else "RECORDED")
	var frame := screen
	var badge := Color("130f0cde") if era == "e1919" else Color("061225df")
	var label := Rect2(frame.position + Vector2(17, 16), Vector2(205, 40))
	if era != "e1919" and _story.tape != "":
		label.position.x = frame.get_center().x - label.size.x * 0.5
	layer.draw_rect(label, badge)
	layer.draw_string(_caps, label.position + Vector2(0, 27), picture_type, CENTER, label.size.x, 19, WHITE)
	if _story.interrupt and elapsed < 2.4:
		var t := 1.0 if still else clampf(minf(elapsed / 0.22, (2.4 - elapsed) / 0.25), 0.0, 1.0)
		var title: String = {"e1919": "URGENT TELEGRAM", "e2019": "BREAKING NEWS", "modern": "JUST IN"}.get(era, "JUST IN")
		var panel := Rect2(frame.position.x, frame.get_center().y - 53, frame.size.x, 106)
		layer.draw_rect(Rect2(panel.position, Vector2(panel.size.x * t, panel.size.y)), SEAL if era == "e1919" else RED)
		if t > 0.96:
			layer.draw_string(_bold, panel.position + Vector2(0, 70), title, CENTER, panel.size.x, 50, WHITE)
	if caption != "":
		# Leave the camcorder date in view beside the cable captions.
		if era == "e2019" and _story.tape != "":
			frame.position.x += 263
			frame.size.x -= 263
		var width := frame.size.x - 62.0
		caption = _shape_caption(caption, width)
		var pts := 28
		var height := _semi.get_multiline_string_size(caption, CENTER, width, pts, -1, WRAP).y
		while height > 112 and pts > 20:
			pts -= 1
			height = _semi.get_multiline_string_size(caption, CENTER, width, pts, -1, WRAP).y
		var top := frame.end.y - height - 30.0
		if era == "modern":
			top = frame.end.y + (130.0 - height) * 0.5
		else:
			layer.draw_rect(Rect2(frame.position.x + 13, top - 10, frame.size.x - 26, height + 20), Color("030508df"))
		layer.draw_multiline_string(_semi, Vector2(frame.position.x + 31, top + _semi.get_ascent(pts)), caption, CENTER, width, pts, 4, WHITE, WRAP)
	elif era == "modern":
		layer.draw_string(_caps, Vector2(89, 680), _state + "     /     CC OFF", CENTER, 594, 23, MUTED)
	layer.draw_rect(Rect2(40, 804, 1520, 5), Color("dbc6a3") if era == "e1919" else Color("364458"))
	layer.draw_rect(Rect2(40, 804, 1520.0 * elapsed / maxf(total, 0.1), 5), _accent)
