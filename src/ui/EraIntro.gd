class_name EraIntro
extends Control

## Opens a new campaign in its era's voice, for about three seconds (click or any key skips):
##   1919        a ruled cinema intertitle on old film over a darkened screen,
##   2019        an SNN lower third sliding in, LIVE,
##   modern day  a phone notification dropping in from the top.
## The map shows through as it fades. Reduced Motion: fades only.

const DUR: float = 3.4

var _t: float = 0.0
var _style: String = "cable"
var _year: int = 2026
var _title: String = ""
var _tag: String = ""
var _accent: Color = Color.WHITE
var _reduced: bool = false
var _film: ColorRect = null
var _done: bool = false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_ALL
	var sd: SimData = SimData.get_shared()
	var e: Dictionary = sd.era
	_style = str(e.get("broadcast", "cable"))
	_year = sd.era_start_year(sd.era_id)
	_title = str(e.get("title", "MODERN DAY"))
	_tag = str(e.get("tagline", ""))
	_accent = EraStyle.accent()
	_reduced = bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing", false))
	if _style == "newsreel":
		_film = ColorRect.new()
		_film.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var fm := ShaderMaterial.new()
		fm.shader = load("res://assets/shaders/old_film.gdshader")
		fm.set_shader_parameter("motion", 0.0 if _reduced else 1.0)
		_film.material = fm
		add_child(_film)
	grab_focus.call_deferred()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
		_skip()
		accept_event()


func _input(ev: InputEvent) -> void:
	if ev is InputEventKey and (ev as InputEventKey).is_pressed() and not (ev as InputEventKey).is_echo():
		_skip()
		get_viewport().set_input_as_handled()


func _skip() -> void:
	_t = maxf(_t, DUR - 0.45)


func _process(delta: float) -> void:
	if GameState._fading:return
	_t += delta
	if _film != null:
		var fm: ShaderMaterial = _film.material
		fm.set_shader_parameter("time_sec", _t)
		fm.set_shader_parameter("amount", _alpha())
	if _t >= DUR and not _done:
		_done = true
		queue_free()
		return
	queue_redraw()


## Overall visibility: in quickly, out over the last 0.7 s
func _alpha() -> float:
	return smoothstep(0.0, 0.35, _t) * (1.0 - smoothstep(DUR - 0.7, DUR, _t))


func _month() -> String:
	return "MARCH %d" % _year


func _draw() -> void:
	var sz: Vector2 = size
	var a: float = _alpha()
	match _style:
		"newsreel":
			_draw_intertitle(sz, a)
		"stream":
			_draw_push(sz, a)
		_:
			_draw_lower_third(sz, a)


func _draw_intertitle(sz: Vector2, a: float) -> void:
	# The screen goes dark like a cinema, the card holds, then the map comes up through the film
	var dark: float = smoothstep(0.0, 0.25, _t) * (1.0 - smoothstep(DUR - 1.1, DUR - 0.2, _t))
	draw_rect(Rect2(Vector2.ZERO, sz), Color(0.03, 0.025, 0.02, 0.93 * dark))
	var ink := Color(0.93, 0.89, 0.80, a)
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	var tw: float = f_big.get_string_size(_title, HORIZONTAL_ALIGNMENT_LEFT, -1, 50).x
	var cw: float = maxf(tw + 120.0, 560.0)
	var card := Rect2((sz.x - cw) * 0.5, sz.y * 0.5 - 120.0, cw, 236.0)
	draw_rect(card, Color(ink, 0.9 * a), false, 2.0)
	draw_rect(card.grow(-8.0), Color(ink, 0.55 * a), false, 1.0)
	# Corner flourishes
	for q in [card.position, Vector2(card.end.x, card.position.y), card.end, Vector2(card.position.x, card.end.y)]:
		draw_circle(q, 3.0, Color(ink, 0.8 * a))
	draw_string(f_caps, Vector2(0, card.position.y + 48.0), _month(), HORIZONTAL_ALIGNMENT_CENTER, sz.x, 15, Color(ink, 0.8 * a))
	draw_string(f_big, Vector2((sz.x - tw) * 0.5, card.position.y + 112.0), _title, HORIZONTAL_ALIGNMENT_LEFT, -1, 50, ink)
	draw_line(Vector2(sz.x * 0.5 - 110.0, card.position.y + 132.0), Vector2(sz.x * 0.5 + 110.0, card.position.y + 132.0), Color(ink, 0.6 * a), 1.0)
	draw_string(ThemeFactory.font_body(), Vector2(card.position.x + 40.0, card.position.y + 166.0), _tag, HORIZONTAL_ALIGNMENT_CENTER, cw - 80.0, 16, Color(ink, 0.85 * a))
	draw_string(f_caps, Vector2(0, card.end.y - 22.0), "A SLOP GAZETTE PICTURE", HORIZONTAL_ALIGNMENT_CENTER, sz.x, 11, Color(ink, 0.55 * a))


func _draw_lower_third(sz: Vector2, a: float) -> void:
	# Cable news: a soft vignette, then the SNN lower third slides in from the left, LIVE
	draw_rect(Rect2(Vector2.ZERO, sz), Color(0, 0, 0, 0.35 * a))
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	var f_mono: Font = ThemeFactory.font_mono()
	var slide: float = 0.0 if _reduced else (1.0 - smoothstep(0.1, 0.55, _t)) * -520.0 + smoothstep(DUR - 0.6, DUR, _t) * -520.0
	var x0: float = 60.0 + slide
	var y0: float = sz.y - 250.0
	var red := Color(0.78, 0.10, 0.10, a)
	draw_rect(Rect2(x0, y0, 92, 64), red)
	draw_string(f_big, Vector2(x0 + 14.0, y0 + 46.0), "SNN", HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color(1, 1, 1, a))
	var tw: float = f_big.get_string_size(_title, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x
	draw_rect(Rect2(x0 + 92, y0, tw + 52.0, 64), Color(0.96, 0.95, 0.92, a))
	draw_string(f_big, Vector2(x0 + 118, y0 + 47.0), _title, HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color(0.10, 0.09, 0.08, a))
	var sub: String = "%s  ·  %s" % [_month(), _tag]
	var sw: float = f_mono.get_string_size(sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 40.0
	draw_rect(Rect2(x0, y0 + 64, maxf(sw, tw + 144.0), 38), Color(0.05, 0.06, 0.08, 0.94 * a))
	draw_string(f_mono, Vector2(x0 + 18, y0 + 89), sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.93, 0.92, 0.88, a))
	var blink: float = 1.0 if fposmod(_t, 1.0) < 0.6 else 0.3
	draw_circle(Vector2(x0 + 8, y0 - 16), 5.0, Color(1.0, 0.2, 0.16, blink * a))
	draw_string(f_caps, Vector2(x0 + 20, y0 - 10), "LIVE  ·  SPECIAL COVERAGE", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.9 * a))


func _draw_push(sz: Vector2, a: float) -> void:
	# Modern day: a notification drops in from the top, like the phone in your pocket
	var drop: float = 0.0 if _reduced else (1.0 - smoothstep(0.05, 0.45, _t)) * -140.0 + smoothstep(DUR - 0.55, DUR, _t) * -140.0
	var w: float = 520.0
	var r := Rect2((sz.x - w) * 0.5, 34.0 + drop, w, 96.0)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.13, 0.13, 0.14, 0.96 * a)
	sb.border_color = Color(1, 1, 1, 0.12 * a)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(18)
	sb.shadow_color = Color(0, 0, 0, 0.5 * a)
	sb.shadow_size = 18
	sb.shadow_offset = Vector2(0, 6)
	draw_style_box(sb, r)
	var ic := StyleBoxFlat.new()
	ic.bg_color = Color(0.86, 0.20, 0.16, a)
	ic.set_corner_radius_all(7)
	draw_style_box(ic, Rect2(r.position + Vector2(18, 18), Vector2(30, 30)))
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_body: Font = ThemeFactory.font_body()
	draw_string(f_big, r.position + Vector2(24, 39), "S", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 1, 1, a))
	draw_string(f_body, r.position + Vector2(60, 30), "SNN  ·  now", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.78, 0.77, 0.75, 0.85 * a))
	draw_string(f_big, r.position + Vector2(60, 56), "%s  ·  %s" % [_title, _month()], HORIZONTAL_ALIGNMENT_LEFT, w - 80.0, 19, Color(1, 1, 1, a))
	draw_string(f_body, r.position + Vector2(60, 80), _tag, HORIZONTAL_ALIGNMENT_LEFT, w - 80.0, 14, Color(0.86, 0.85, 0.83, a))
