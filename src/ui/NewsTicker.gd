class_name NewsTicker
extends Control

## The headline in the top bar, animated in each era's own manner:
##   1919    a strip of telegraph tape: the wire types itself out letter by letter on cream paper with a torn end,
##           and a long telegram feeds the tape leftwards so the newest letters stay in view
##   2019    a rolling-news chyron: a red bar wipes across and leaves the headline behind it; a headline too long
##           for the bar crawls along it, holds at the end and comes round again
##   modern  a phone notification: the new line slides up into place and pushes the old one out of the top
## Reduced motion shows each headline at once. The text is drawn here so all three can share one control.

var font: Font
var font_size: int = 13
var color: Color = Color.WHITE
var accent: Color = Color(0.9, 0.2, 0.2)
var mode: String = "modern"

var _text: String = ""
var _prev: String = ""
var _t: float = 99.0
var _crawl_t: float = 0.0

const TYPE_CPS := 42.0          # telegraph letters per second
const CRAWL_PX := 62.0          # chyron crawl speed
const CRAWL_HOLD := 2.2         # seconds the chyron rests at each end


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	custom_minimum_size = Vector2(60, 24)
	set_process(true)


func set_headline(text: String) -> void:
	if text == _text:
		return
	_prev = _text
	_text = text
	_t = 99.0 if _reduced() else 0.0
	_crawl_t = 0.0
	queue_redraw()


func _reduced() -> bool:
	return bool(GameState.settings.get("reduced_motion", false))


func _process(dt: float) -> void:
	if not is_visible_in_tree():
		return
	if _reduced():
		return
	_t += dt
	var busy: bool = false
	match mode:
		"e1919":
			busy = _t < float(_text.length()) / TYPE_CPS + 1.6 or _w(_text) > (size.x - 26.0)
		"e2019":
			busy = _t < 0.6 or _overflow() > 0.0
		_:
			busy = _t < 0.7
	if busy:
		_crawl_t += dt
		queue_redraw()


func _w(s: String) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x if font != null else 0.0


func _overflow() -> float:
	return maxf(0.0, _w(_text) - (size.x - 8.0))


## Shares its baseline with `align_to` (the story tag beside it) when given, so the two read as one line
## whatever their fonts; otherwise it centres its own line box.
var align_to: Label = null


func _baseline() -> float:
	if align_to != null and is_instance_valid(align_to) and align_to.is_visible_in_tree():
		var tf: Font = align_to.get_theme_font("font")
		var tfs: int = align_to.get_theme_font_size("font_size")
		var tb: float = (align_to.size.y - (tf.get_ascent(tfs) + tf.get_descent(tfs))) * 0.5 + tf.get_ascent(tfs)
		return align_to.global_position.y + tb - global_position.y
	return (size.y + font.get_ascent(font_size) - font.get_descent(font_size)) * 0.5


## Cut a line to fit `max_w`, ending on an ellipsis.
func _fit(s: String, max_w: float) -> String:
	if _w(s) <= max_w:
		return s
	var lo: int = 0
	var hi: int = s.length()
	while lo < hi:
		var mid: int = (lo + hi + 1) / 2
		if _w(s.left(mid) + "…") <= max_w:
			lo = mid
		else:
			hi = mid - 1
	return s.left(lo).strip_edges() + "…"


func _draw() -> void:
	if font == null or size.x < 20.0:
		return
	match mode:
		"e1919":
			_draw_tape()
		"e2019":
			_draw_chyron()
		_:
			_draw_stack()


func _draw_tape() -> void:
	var n: int = mini(_text.length(), int(_t * TYPE_CPS))
	var typed: String = _text.left(n)
	var tw: float = _w(typed)
	var room: float = size.x - 26.0
	var total_w: float = _w(_text)
	var over_tape: float = maxf(0.0, total_w - room)
	var feed: float = maxf(0.0, tw - room)   # the tape feeds left once the telegram is longer than the slot
	if _reduced():
		n = _text.length()
		typed = _text if over_tape <= 0.0 else _fit(_text, room)
		tw = _w(typed)
		feed = 0.0
	elif n >= _text.length() and over_tape > 0.0:
		var post_t: float = _t - float(_text.length()) / TYPE_CPS
		if post_t > 1.4:
			var travel: float = over_tape / CRAWL_PX
			var cyc: float = CRAWL_HOLD * 2.0 + travel
			var u: float = fmod(post_t - 1.4, cyc)
			feed = 0.0 if u < CRAWL_HOLD else (over_tape if u > CRAWL_HOLD + travel else (u - CRAWL_HOLD) * CRAWL_PX)
	var y0: float = size.y * 0.5 - 10.0
	var strip_r: float = minf(size.x - 2.0, tw - feed + 22.0)
	# the paper strip, with a torn right end and a hairline shadow
	var paper := Color(0.86, 0.80, 0.66, 0.96)
	var pts := PackedVector2Array([Vector2(0, y0), Vector2(strip_r, y0)])
	var teeth: int = 5
	for i in range(1, teeth + 1):
		var fy: float = y0 + 20.0 * float(i) / float(teeth)
		pts.append(Vector2(strip_r + (3.0 if i % 2 == 1 else -1.0), fy))
	pts.append(Vector2(0, y0 + 20.0))
	draw_colored_polygon(pts, paper)
	draw_line(Vector2(0, y0 + 20.5), Vector2(strip_r - 2.0, y0 + 20.5), Color(0, 0, 0, 0.35), 1.0)
	# punched feed holes along the top edge, moving with the tape
	var hole := Color(0.45, 0.38, 0.28, 0.35)
	var hx: float = fposmod(-feed, 9.0)
	while hx < strip_r - 6.0:
		draw_circle(Vector2(hx + 3.0, y0 + 2.6), 0.9, hole)
		hx += 9.0
	# ink
	var ink := Color(0.17, 0.12, 0.08)
	draw_string(font, Vector2(8.0 - feed, _baseline() + 1.0), typed, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, ink)
	# the printing head: a block that blinks once the line is done
	var done: bool = n >= _text.length()
	if not done or fmod(_t, 0.9) < 0.5:
		if not (done and _t > float(_text.length()) / TYPE_CPS + 1.5):
			var cx: float = 8.0 - feed + tw + 1.0
			draw_rect(Rect2(cx, y0 + 4.0, 6.0, 12.0), Color(ink, 0.75))


func _draw_chyron() -> void:
	var by: float = _baseline()
	var wipe: float = clampf(_t / 0.42, 0.0, 1.0)
	wipe = 1.0 - pow(1.0 - wipe, 3.0)
	var over: float = _overflow()
	if not _reduced() and over > 0.0 and wipe >= 1.0:
		# hold, crawl to the end, hold, fade, and start again
		var travel: float = over / CRAWL_PX
		var cyc: float = CRAWL_HOLD * 2.0 + travel
		var u: float = fmod(maxf(0.0, _crawl_t - 0.42), cyc)
		var off: float = 0.0 if u < CRAWL_HOLD else (over if u > CRAWL_HOLD + travel else (u - CRAWL_HOLD) * CRAWL_PX)
		var fade_a: float = 1.0
		if u > cyc - 0.3:
			fade_a = (cyc - u) / 0.3
		elif u < 0.3 and _crawl_t > cyc:
			fade_a = u / 0.3
		draw_string(font, Vector2(4.0 - off, by), _text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * fade_a))
		return
	var shown: String = _text if over <= 0.0 else _fit(_text, size.x - 8.0)
	var reveal: float = (size.x + 40.0) * wipe
	# the headline is left behind the bar's trailing edge: draw only the letters it has passed
	var bar_l: float = reveal - 38.0
	var n: int = shown.length()
	if wipe < 1.0:
		var lo: int = 0
		var hi: int = shown.length()
		while lo < hi:
			var mid: int = (lo + hi + 1) / 2
			if 4.0 + _w(shown.left(mid)) <= bar_l:
				lo = mid
			else:
				hi = mid - 1
		n = lo
	if n > 0:
		draw_string(font, Vector2(4.0, by), shown.left(n), HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)
	if wipe < 1.0:
		draw_rect(Rect2(bar_l, size.y * 0.5 - 9.0, 34.0, 18.0), accent)
		draw_rect(Rect2(bar_l + 34.0, size.y * 0.5 - 9.0, 4.0, 18.0), Color(1, 1, 1, 0.85))


func _draw_stack() -> void:
	var by: float = _baseline()
	var u: float = clampf(_t / 0.55, 0.0, 1.0)
	var e: float = 1.0 - pow(1.0 - u, 3.0)
	var h: float = size.y
	if _prev != "" and u < 1.0:
		draw_string(font, Vector2(4.0, by - h * 0.9 * e), _fit(_prev, size.x - 8.0), HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * (1.0 - e)))
	var y: float = by + h * 0.9 * (1.0 - e)
	draw_string(font, Vector2(4.0, y), _fit(_text, size.x - 8.0), HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * clampf(u * 2.0, 0.0, 1.0)))

