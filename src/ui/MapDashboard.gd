## Map controls and self-contained HUD drawing. All simulation state comes from GameSession.
extends RefCounted

## Pulsing red dot for the modern-day LIVE badge.
class LiveDot extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var t: float = 0.0 if bool(GameState.settings.get("reduced_motion", false)) else Time.get_ticks_msec() / 1000.0
		var c: Vector2 = size * 0.5
		var u: float = fposmod(t * 0.8, 1.0)
		draw_circle(c, 3.5 + 4.0 * u, Color(1.0, 0.25, 0.2, 0.35 * (1.0 - u)))
		draw_circle(c, 3.5, Color(1.0, 0.27, 0.22, 1.0))


class HudPopBar extends Control:
	## Infected / dead / cured shares of the population. Segments ease to their new widths, dead is a
	## readable grey (not black), and faint quarter ticks give the bar a scale.
	var a_r: float = 0.0
	var d_r: float = 0.0
	var r_r: float = 0.0
	var _a: float = 0.0
	var _d: float = 0.0
	var _r: float = 0.0
	var _first: bool = true

	func _ready() -> void:
		set_process(true)

	func set_ratios(active: float, dead: float, cured: float) -> void:
		a_r = clampf(active, 0.0, 1.0)
		d_r = clampf(dead, 0.0, 1.0)
		r_r = clampf(cured, 0.0, 1.0)
		if _first or bool(GameState.settings.get("reduced_motion", false)):
			_first = false
			_a = a_r
			_d = d_r
			_r = r_r
		queue_redraw()

	func _process(delta: float) -> void:
		var k: float = clampf(delta * 6.0, 0.0, 1.0)
		var moved: bool = absf(_a - a_r) + absf(_d - d_r) + absf(_r - r_r) > 0.0005
		if moved:
			_a = lerpf(_a, a_r, k)
			_d = lerpf(_d, d_r, k)
			_r = lerpf(_r, r_r, k)
			queue_redraw()

	func _draw() -> void:
		var h: float = size.y
		draw_rect(Rect2(Vector2.ZERO, size), Color(ThemeFactory.COL_TEXT, 0.14), true)
		var x: float = 0.0
		var w_d: float = size.x * _d
		if w_d > 0.5:
			draw_rect(Rect2(x, 0, w_d, h), Color(0.52, 0.54, 0.58, 1.0), true)
			x += w_d
		var w_a: float = size.x * _a
		if a_r > 0.0:
			w_a = maxf(3.0, w_a)
			var wa: float = minf(w_a, size.x - x)
			draw_rect(Rect2(x, 0, wa, h), ThemeFactory.COL_CRIMSON_HOT, true)
			# The leading edge of the infection glows a little brighter
			draw_rect(Rect2(x + wa - minf(2.0, wa), 0, minf(2.0, wa), h), Color(1.0, 0.72, 0.55, 0.9), true)
			x += w_a
		var w_r: float = size.x * _r
		if w_r > 0.5:
			draw_rect(Rect2(x, 0, minf(w_r, size.x - x), h), ThemeFactory.COL_CYAN, true)
		# quarter ticks as small gaps, not lines over a boxed bar
		for q in [0.25, 0.5, 0.75]:
			var tx: float = floor(size.x * q)
			draw_rect(Rect2(tx, 0, 2.0, h), Color(ThemeFactory.COL_PANEL_SOLID, 1.0), true)


class Odometer extends Control:
	## Draws a counter's text; characters that changed roll up into place (old out the top, new in from below).
	var font: Font
	var font_size: int = 20
	var color: Color = Color.WHITE
	var _old: String = ""
	var _new: String = ""
	var _p: float = 1.0

	func _ready() -> void:
		clip_contents = true
		set_process(false)
		fit()

	## Clip to the line of text itself, not the whole label: the label is taller than its glyphs, so a digit rolling
	## a full line up or down stayed visible above and below the counter ("2.³⁶B", "19⁶M").
	func fit() -> void:
		if font == null:
			return
		var h: float = font.get_height(font_size)
		anchor_left = 0.0
		anchor_right = 1.0
		anchor_top = 0.5
		anchor_bottom = 0.5
		offset_left = 0.0
		offset_right = 0.0
		offset_top = -ceilf(h * 0.5)
		offset_bottom = ceilf(h * 0.5)

	func roll_to(txt: String) -> void:
		if txt == _new:
			return
		_old = _new
		_new = txt
		var calm: bool = bool(GameState.settings.get("reduced_motion", false))
		_p = 1.0 if (calm or _old == "" or _old.length() != _new.length()) else 0.0
		set_process(_p < 1.0)
		queue_redraw()

	func _process(delta: float) -> void:
		_p = minf(1.0, _p + delta / 0.22)
		queue_redraw()
		if _p >= 1.0:
			set_process(false)

	func _draw() -> void:
		if font == null or _new == "":
			return
		var asc: float = font.get_ascent(font_size)
		var h: float = font.get_height(font_size)
		var base_y: float = (size.y - h) * 0.5 + asc
		var e: float = 1.0 - pow(1.0 - _p, 3.0)
		for i in range(_new.length()):
			var c: String = _new[i]
			# Place each character where the whole string would put it (kerning and sub-pixel advances), so the
			# text is exactly as wide as the label sized for it; summing per-character widths ran a few px over
			# and the clip ate the last letter ("1.41B DEAC").
			var x: float = font.get_string_size(_new.left(i), HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
			if _p < 1.0 and i < _old.length() and _old[i] != c:
				var o: String = _old[i]
				draw_string(font, Vector2(x, base_y - h * e), o, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * (1.0 - e)))
				draw_string(font, Vector2(x, base_y + h * (1.0 - e)), c, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, color.a * e))
			else:
				draw_string(font, Vector2(x, base_y), c, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


class ConsoleDivider extends Control:
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var x: float = floor(size.x * 0.5) + 0.5
		var c: Color = ThemeFactory.COL_BORDER_BRIGHT
		match ThemeFactory.skin:
			"e1919":
				draw_line(Vector2(x - 1.5, 6), Vector2(x - 1.5, size.y - 6), Color(c, c.a * 0.8), 1.0)
				draw_line(Vector2(x + 1.5, 6), Vector2(x + 1.5, size.y - 6), Color(c, c.a * 0.45), 1.0)
			"e2019":
				draw_line(Vector2(x + 5, 4), Vector2(x - 5, size.y - 4), Color(1, 1, 1, 0.14), 1.5, true)
			_:
				# fades out at both ends
				var n: int = 16
				for i in range(n):
					var t0: float = float(i) / n
					var a: float = 0.13 * sin(PI * (t0 + 0.5 / n))
					draw_line(Vector2(x, 8 + (size.y - 16) * t0), Vector2(x, 8 + (size.y - 16) * (t0 + 1.0 / n)), Color(1, 1, 1, a), 1.0)


class CureBar extends Control:
	## The Cure's progress: eases to its value, notches at the 50% and 90% warnings, an accelerating
	## cyan urgency shimmer past 75%, and red-amber interference glitches when disrupted.
	var value: float = 0.0:
		set(v):
			value = clampf(v, 0.0, 100.0)
			if _shown < 0.0 or bool(GameState.settings.get("reduced_motion", false)):
				_shown = value
			queue_redraw()
	var _shown: float = -1.0
	var _disrupt_t: float = 0.0

	func _ready() -> void:
		set_process(true)

	func trigger_disrupt() -> void:
		_disrupt_t = 0.72
		queue_redraw()

	func _process(delta: float) -> void:
		var dirty: bool = false
		if absf(_shown - value) > 0.01:
			_shown = lerpf(_shown, value, clampf(delta * 5.0, 0.0, 1.0))
			dirty = true
		if _disrupt_t > 0.0:
			_disrupt_t = maxf(0.0, _disrupt_t - delta)
			dirty = true
		if value >= 75.0 and not bool(GameState.settings.get("reduced_motion", false)):
			dirty = true
		if dirty:
			queue_redraw()

	func _draw() -> void:
		var w: float = size.x
		var h: float = size.y
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var cy: Color = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.30, 0.86, 1.0))
		draw_rect(Rect2(0, 0, w, h), Color(ThemeFactory.COL_TEXT, 0.07), true)
		var fw: float = w * maxf(_shown, 0.0) / 100.0
		if fw > 0.5:
			var urg: float = smoothstep(75.0, 100.0, value)
			var base_c: Color = Color(cy.r * 0.75, cy.g * 0.75, cy.b * 0.75).lerp(cy.lightened(0.14), urg * 0.55)
			if _disrupt_t > 0.0:
				var df: float = clampf(_disrupt_t / 0.72, 0.0, 1.0)
				base_c = base_c.lerp(Color(1.0, 0.42, 0.24), df * 0.55)
			draw_rect(Rect2(0, 0, fw, h), base_c, true)
			draw_rect(Rect2(0, 0, fw, h * 0.45), Color(1, 1, 1, 0.12 + 0.08 * urg), true)
			if value >= 75.0 and not reduced:
				var sec: float = float(Time.get_ticks_msec()) / 1000.0
				var spd: float = lerpf(0.42, 1.15, urg)
				var sw: float = lerpf(0.10, 0.16, urg) * w
				var sx: float = fposmod(sec * spd, 1.35) * fw - sw
				var x0: float = clampf(sx, 0.0, fw)
				var x1: float = clampf(sx + sw, 0.0, fw)
				if x1 > x0 + 0.5:
					draw_rect(Rect2(x0, 0, x1 - x0, h), Color(0.88, 0.99, 1.0, 0.22 + 0.20 * urg), true)
			if value < 99.9:
				var lead_w: float = minf(2.0 + 3.5 * urg, fw)
				draw_rect(Rect2(maxf(0.0, fw - lead_w), 0, lead_w, h), Color(0.85, 0.98, 1.0, 0.95), true)
		# Red-amber disruption interference bands when Cure is rolled back
		if _disrupt_t > 0.0:
			var df2: float = clampf(_disrupt_t / 0.72, 0.0, 1.0)
			var dc: Color = ThemeFactory.cb_color(Color(1.0, 0.34, 0.22), Color(1.0, 0.54, 0.18))
			draw_rect(Rect2(0, -1, w, h + 2), Color(dc.r, dc.g, dc.b, df2 * 0.65), false, 1.4)
			if not reduced:
				var sec_d: float = float(Time.get_ticks_msec()) / 1000.0
				for k in range(5):
					var gx: float = fposmod(sin(sec_d * 28.0 + float(k) * 3.7) * 0.5 + 0.5, 1.0) * maxf(fw, w * 0.35)
					var gw: float = 6.0 + 12.0 * absf(cos(float(k) * 2.1 + sec_d * 19.0))
					draw_rect(Rect2(clampf(gx, 0.0, w - 4.0), 0, minf(gw, w - gx), h), Color(1.0, 0.72, 0.28, df2 * 0.85), true)
		for m in [50.0, 90.0]:
			var mx: float = floor(w * m / 100.0) + 0.5
			var past: bool = _shown >= m
			draw_line(Vector2(mx, -2.0), Vector2(mx, h + 2.0), Color(1, 1, 1, 0.55) if past else Color(0.925, 0.900, 0.855, 0.30), 1.0)


class PulseRim extends Control:
	## A slow breathing outline + periodic diagonal light sheen on actionable HUD buttons.
	var tint: Color = Color(1.0, 0.55, 0.45)
	var _outer: StyleBoxFlat = null
	var _inner: StyleBoxFlat = null
	var _base_ref: StyleBox = null
	var active: bool = false:
		set(v):
			active = v
			visible = v
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)
	func _process(_d: float) -> void:
		if active:
			queue_redraw()
	func _draw() -> void:
		if bool(GameState.settings.get("reduced_motion", false)):
			return
		var sec: float = float(Time.get_ticks_msec()) / 1000.0
		var ph: float = 0.5 + 0.5 * sin(sec * 2.4)
		var g: float = 2.0 + ph * 4.0
		var c := Color(tint.r, tint.g, tint.b, 0.12 + 0.24 * ph)
		var tl: Color = tint.lightened(0.32)
		var c2 := Color(tl.r, tl.g, tl.b, 0.10 + 0.14 * ph)
		# Trace the button's own shape (rounded in modern, slanted in 2019, square in 1919), not a plain box
		var btn := get_parent() as Control
		var base: StyleBoxFlat = btn.get_theme_stylebox("normal") as StyleBoxFlat if btn != null else null
		if ThemeFactory.skin == "modern":
			# Modern draws no outlines: the ready button breathes as a soft glow in its own shape, with a lit left edge
			if base != null:
				if _outer == null or _base_ref != base:
					_base_ref = base
					_outer = base.duplicate() as StyleBoxFlat
					_outer.shadow_size = 0
					_outer.set_border_width_all(0)
				_outer.draw_center = true
				_outer.bg_color = Color(tint.r, tint.g, tint.b, 0.05 + 0.09 * ph)
				_outer.shadow_color = Color(tint.r, tint.g, tint.b, 0.10 + 0.14 * ph)
				_outer.shadow_size = int(4.0 + 6.0 * ph)
				draw_style_box(_outer, Rect2(Vector2.ZERO, size))
			draw_rect(Rect2(0.0, 3.0, 3.0, size.y - 6.0), Color(tl.r, tl.g, tl.b, 0.55 + 0.40 * ph))
		elif base == null:
			draw_rect(Rect2(Vector2(-g, -g), size + Vector2(g, g) * 2.0), c, false, 1.5)
			draw_rect(Rect2(Vector2(-g * 0.4, -g * 0.4), size + Vector2(g, g) * 0.8), c2, false, 1.0)
		else:
			if _outer == null or _base_ref != base:
				_base_ref = base
				_outer = base.duplicate() as StyleBoxFlat
				_outer.draw_center = false
				_outer.shadow_size = 0
				_inner = _outer.duplicate() as StyleBoxFlat
			for pair in [[_outer, g, 2, c], [_inner, g * 0.4, 1, c2]]:
				var sb: StyleBoxFlat = pair[0]
				var grow: float = pair[1]
				sb.set_border_width_all(int(pair[2]))
				sb.border_color = pair[3]
				sb.set_expand_margin_all(grow)
				sb.corner_radius_top_left = base.corner_radius_top_left + int(round(grow)) if base.corner_radius_top_left > 0 else 0
				sb.corner_radius_top_right = base.corner_radius_top_right + int(round(grow)) if base.corner_radius_top_right > 0 else 0
				sb.corner_radius_bottom_left = base.corner_radius_bottom_left + int(round(grow)) if base.corner_radius_bottom_left > 0 else 0
				sb.corner_radius_bottom_right = base.corner_radius_bottom_right + int(round(grow)) if base.corner_radius_bottom_right > 0 else 0
				draw_style_box(sb, Rect2(Vector2.ZERO, size))
		# Subtle diagonal sheen sweeping across the button face every ~2.8s
		var cyc: float = fposmod(sec + float(get_instance_id() % 13) * 0.21, 2.8)
		if cyc < 0.62 and size.x > 16.0 and size.y > 12.0:
			var sf: float = cyc / 0.62
			var slant: float = minf(size.y * 0.42, 22.0)
			var bw: float = clampf(size.x * 0.18, 16.0, 32.0)
			var cx: float = lerpf(-bw - slant, size.x + bw, sf)
			var x_tl: float = clampf(cx, 2.0, size.x - 2.0)
			var x_tr: float = clampf(cx + bw, 2.0, size.x - 2.0)
			var x_br: float = clampf(cx + bw - slant, 2.0, size.x - 2.0)
			var x_bl: float = clampf(cx - slant, 2.0, size.x - 2.0)
			if x_tr > x_tl + 1.0 or x_br > x_bl + 1.0:
				var sa: float = sin(sf * PI) * 0.16
				var poly := PackedVector2Array([
					Vector2(x_tl, 2.0), Vector2(x_tr, 2.0),
					Vector2(x_br, size.y - 2.0), Vector2(x_bl, size.y - 2.0),
				])
				draw_colored_polygon(poly, Color(1.0, 0.98, 0.95, sa))


class BreakingBarFx extends Control:
	## Era-specific breaking-news light sweep over the top bar on major campaign milestones.
	var _t: float = 1.0
	var _dur: float = 1.15
	var _col: Color = Color(1.0, 0.3, 0.25)

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		clip_contents = true
		set_process(false)

	func trigger(col: Color) -> void:
		_col = col
		_t = 0.0
		_dur = 0.85 if bool(GameState.settings.get("reduced_motion", false)) else 1.20
		set_process(true)
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta / maxf(0.01, _dur)
		if _t >= 1.0:
			_t = 1.0
			set_process(false)
		queue_redraw()

	func _draw() -> void:
		if _t >= 1.0 or size.x < 10.0:
			return
		var w: float = size.x
		var h: float = size.y
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var fade: float = 1.0 - smoothstep(0.35, 1.0, _t)
		var sk: String = ThemeFactory._skin()
		if reduced:
			draw_rect(Rect2(0, 0, w, h), Color(_col.r, _col.g, _col.b, 0.11 * fade), true)
			draw_rect(Rect2(0, h - 2.0, w, 2.0), Color(_col.r, _col.g, _col.b, 0.78 * fade), true)
			return
		var ef: float = 1.0 - pow(1.0 - _t, 2.2)
		if sk == "e1919":
			# Telegraph bar double-rule ink/brass highlight stamp
			var wc: Color = Color(0.84, 0.60, 0.24) if _col.b < 0.6 else Color(0.35, 0.70, 0.66)
			draw_rect(Rect2(0, 0, w, h), Color(wc.r, wc.g, wc.b, 0.13 * fade), true)
			var rw: float = w * clampf(ef * 1.45, 0.0, 1.0)
			draw_rect(Rect2(0, 1.0, rw, 1.5), Color(wc.r, wc.g, wc.b, 0.72 * fade), true)
			draw_rect(Rect2(0, h - 3.5, rw, 1.5), Color(wc.r, wc.g, wc.b, 0.85 * fade), true)
			draw_rect(Rect2(0, h - 1.5, rw, 1.0), Color(_col.r, _col.g, _col.b, 0.65 * fade), true)
		elif sk == "e2019":
			# Broadcast cable-news angled breaking slash + chyron underline
			var bw: float = clampf(w * 0.20, 140.0, 280.0)
			var cx: float = lerpf(-bw - 30.0, w + 40.0, ef)
			var sl: float = 22.0
			var poly := PackedVector2Array([
				Vector2(cx, 0), Vector2(cx + bw, 0),
				Vector2(cx + bw - sl, h), Vector2(cx - sl, h),
			])
			draw_colored_polygon(poly, Color(_col.r, _col.g, _col.b, 0.22 * fade))
			draw_line(Vector2(cx + bw, 0), Vector2(cx + bw - sl, h), Color(1.0, 0.96, 0.92, 0.65 * fade), 2.2, true)
			draw_rect(Rect2(0, h - 2.5, w * clampf(ef * 1.35, 0.0, 1.0), 2.5), Color(_col.r, _col.g, _col.b, 0.88 * fade), true)
		else:
			# Modern sleek luminous sweep bloom + glowing bottom rail
			var bw2: float = clampf(w * 0.28, 200.0, 380.0)
			var cx2: float = lerpf(-bw2, w + bw2 * 0.2, ef)
			var c0 := Color(_col.r, _col.g, _col.b, 0.0)
			var c1 := Color(_col.r, _col.g, _col.b, 0.22 * fade)
			var c2 := Color(1.0, 0.97, 0.94, 0.16 * fade)
			var mid_x: float = cx2 + bw2 * 0.68
			draw_polygon(PackedVector2Array([Vector2(cx2, 0), Vector2(mid_x, 0), Vector2(mid_x, h), Vector2(cx2, h)]),
				PackedColorArray([c0, c1, c1, c0]))
			draw_polygon(PackedVector2Array([Vector2(mid_x, 0), Vector2(cx2 + bw2, 0), Vector2(cx2 + bw2, h), Vector2(mid_x, h)]),
				PackedColorArray([c2, c0, c0, c2]))
			draw_rect(Rect2(0, h - 2.0, w, 2.0), Color(_col.r, _col.g, _col.b, 0.85 * fade), true)


class TensionVignette extends Control:
	## Subtle breathing screen-edge endgame warning glow: surgical cyan (>70% Cure) and arterial
	## crimson (>45% dead), leaving the central world map 100% clear.
	var _cure_t: float = 0.0
	var _dead_t: float = 0.0
	var _cure_v: float = 0.0
	var _dead_v: float = 0.0
	var _t: float = 0.0
	var _rad_tex: GradientTexture2D = null
	var _edge_tex_l: GradientTexture2D = null
	var _edge_tex_r: GradientTexture2D = null

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func set_levels(cure_lvl: float, dead_lvl: float) -> void:
		_cure_t = clampf(cure_lvl, 0.0, 1.0)
		_dead_t = clampf(dead_lvl, 0.0, 1.0)
		if bool(GameState.settings.get("reduced_motion", false)):
			_cure_v = _cure_t
			_dead_v = _dead_t
		queue_redraw()

	func _ensure_textures() -> void:
		if _rad_tex == null:
			var g := Gradient.new()
			g.set_color(0, Color(1, 1, 1, 0.0))
			g.set_color(1, Color(1, 1, 1, 1.0))
			g.add_point(0.64, Color(1, 1, 1, 0.0))
			g.add_point(0.86, Color(1, 1, 1, 0.24))
			_rad_tex = GradientTexture2D.new()
			_rad_tex.gradient = g
			_rad_tex.fill = GradientTexture2D.FILL_RADIAL
			_rad_tex.fill_from = Vector2(0.5, 0.5)
			_rad_tex.fill_to = Vector2(1.0, 1.0)
			_rad_tex.width = 256
			_rad_tex.height = 256
		if _edge_tex_l == null:
			var g2 := Gradient.new()
			g2.set_color(0, Color(1, 1, 1, 1.0))
			g2.set_color(1, Color(1, 1, 1, 0.0))
			g2.add_point(0.35, Color(1, 1, 1, 0.20))
			_edge_tex_l = GradientTexture2D.new()
			_edge_tex_l.gradient = g2
			_edge_tex_l.fill = GradientTexture2D.FILL_LINEAR
			_edge_tex_l.fill_from = Vector2(0.0, 0.5)
			_edge_tex_l.fill_to = Vector2(1.0, 0.5)
			_edge_tex_l.width = 128
			_edge_tex_l.height = 8
			_edge_tex_r = GradientTexture2D.new()
			_edge_tex_r.gradient = g2
			_edge_tex_r.fill = GradientTexture2D.FILL_LINEAR
			_edge_tex_r.fill_from = Vector2(1.0, 0.5)
			_edge_tex_r.fill_to = Vector2(0.0, 0.5)
			_edge_tex_r.width = 128
			_edge_tex_r.height = 8

	func _process(delta: float) -> void:
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var k: float = clampf(delta * 3.5, 0.0, 1.0)
		var dirty: bool = false
		if absf(_cure_v - _cure_t) > 0.002:
			_cure_v = _cure_t if reduced else lerpf(_cure_v, _cure_t, k)
			dirty = true
		if absf(_dead_v - _dead_t) > 0.002:
			_dead_v = _dead_t if reduced else lerpf(_dead_v, _dead_t, k)
			dirty = true
		if (_cure_v > 0.01 or _dead_v > 0.01) and not reduced:
			_t += delta
			dirty = true
		if dirty and visible:
			queue_redraw()

	func _draw() -> void:
		if _cure_v <= 0.01 and _dead_v <= 0.01:
			return
		_ensure_textures()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var is_old: bool = EraStyle.is_1919()
		var cy: Color = ThemeFactory.cb_color(Color(0.32, 0.66, 0.62) if is_old else Color(0.24, 0.84, 1.0), Color(0.28, 0.86, 1.0))
		var cr: Color = ThemeFactory.cb_color(Color(0.76, 0.14, 0.12) if is_old else Color(0.92, 0.14, 0.16), Color(0.95, 0.34, 0.14))
		var rect := Rect2(Vector2.ZERO, size)
		var edge_w: float = clampf(size.x * 0.045, 36.0, 74.0)
		if _dead_v > 0.01:
			var db: float = 0.75 if reduced else (0.62 + 0.38 * (0.5 + 0.5 * sin(_t * 1.65)))
			var da: float = _dead_v * 0.10 * db
			draw_texture_rect(_rad_tex, rect, false, Color(cr.r, cr.g, cr.b, da))
			draw_texture_rect(_edge_tex_l, Rect2(0, 0, edge_w, size.y), false, Color(cr.r, cr.g, cr.b, da * 0.85))
		if _cure_v > 0.01:
			var cb: float = 0.75 if reduced else (0.58 + 0.42 * (0.5 + 0.5 * sin(_t * (2.2 + 2.4 * _cure_v))))
			var ca: float = _cure_v * 0.11 * cb
			draw_texture_rect(_rad_tex, rect, false, Color(cy.r, cy.g, cy.b, ca))
			draw_texture_rect(_edge_tex_r, Rect2(size.x - edge_w, 0, edge_w, size.y), false, Color(cy.r, cy.g, cy.b, ca * 0.90))
			# Crisp glowing hairline along top & bottom HUD rails so Cure alarm reads sharply without washing out the ocean
			draw_rect(Rect2(0, 48.0, size.x, 1.5), Color(cy.r, cy.g, cy.b, clampf(ca * 3.4, 0.0, 0.48)), true)
			draw_rect(Rect2(0, size.y - 112.0, size.x, 1.5), Color(cy.r, cy.g, cy.b, clampf(ca * 3.4, 0.0, 0.48)), true)


class AbilityTimerBar extends Control:
	## Luminous countdown progress rail & active-buff border drawn on the HUD ability button while active.
	var _frac: float = 0.0
	var _col: Color = Color(1.0, 0.72, 0.24)
	var _t: float = 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(false)
		visible = false

	func set_buff(frac: float, col: Color) -> void:
		_frac = clampf(frac, 0.0, 1.0)
		_col = col
		var on: bool = _frac > 0.001
		visible = on
		set_process(on and not bool(GameState.settings.get("reduced_motion", false)))
		queue_redraw()

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		if _frac <= 0.001 or size.x < 12.0:
			return
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		var pulse: float = 0.65 if reduced else (0.55 + 0.45 * (0.5 + 0.5 * sin(_t * 4.2)))
		# Soft background wash + pulsing perimeter border + crisp draining countdown rail along bottom edge
		draw_rect(Rect2(1, 1, size.x - 2.0, size.y - 2.0), Color(_col.r, _col.g, _col.b, 0.11 * pulse), true)
		draw_rect(Rect2(0.5, 0.5, size.x - 1.0, size.y - 1.0), Color(_col.r, _col.g, _col.b, 0.42 + 0.34 * pulse), false, 1.3)
		var bar_w: float = maxf(2.0, (size.x - 8.0) * _frac)
		draw_rect(Rect2(4.0, size.y - 4.0, size.x - 8.0, 2.5), Color(_col.r, _col.g, _col.b, 0.18), true)
		draw_rect(Rect2(4.0, size.y - 4.0, bar_w, 2.5), Color(_col.lightened(0.20), 0.94), true)


class EasePips extends Control:
	## 1-3 small bars: how connected a starting country is.
	var level: int = 1
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var cy: float = size.y * 0.5
		for i in range(3):
			var on: bool = i < level
			var c: Color = Color(0.47, 0.76, 0.54, 0.9) if level == 3 else (Color(0.90, 0.64, 0.25, 0.9) if level == 2 else Color(1.0, 0.34, 0.26, 0.9))
			draw_rect(Rect2(4.0 + float(i) * 7.0, cy - 4.0, 4.0, 8.0), c if on else Color(0.925, 0.900, 0.855, 0.12), true)


## A small key under the map-lens buttons: what the Spread, Reach and Cure colours mean. No box: a soft dark
## plate, the lens's own colour ramp as a row of ticks, and the two ends named.
class LensLegend extends Control:
	var follow: Control = null
	var mode: int = 0
	const KEYS := {
		3: ["SPREAD", "HOW FAST EACH FRONT MOVES", "HOLDING", "RACING",
			[Color(0.43, 0.25, 0.35), Color(0.95, 0.62, 0.20), Color(1.0, 0.36, 0.12)]],
		1: ["REACH", "SHARE OF EACH COUNTRY EVER INFECTED", "TOUCHED", "SWEPT",
			[Color(0.55, 0.40, 0.19), Color(0.90, 0.52, 0.17), Color(0.72, 0.13, 0.15)]],
		2: ["CURE", "HOW HARD EACH GOVERNMENT FIGHTS BACK", "NOTHING YET", "ALL-OUT",
			[Color(0.20, 0.30, 0.37), Color(0.13, 0.49, 0.60), Color(0.24, 0.70, 0.80)]],
	}
	# The same ramps in the colour-blind palettes (world_map.gdshader's cb_mode)
	const CB_RAMPS := {
		"rg": {3: [Color(0.24, 0.30, 0.50), Color(0.92, 0.80, 0.25), Color(1.0, 0.96, 0.62)],
			1: [Color(0.22, 0.30, 0.52), Color(0.16, 0.58, 0.62), Color(0.92, 0.86, 0.32)]},
		"by": {3: [Color(0.34, 0.34, 0.37), Color(0.95, 0.42, 0.50), Color(1.0, 0.20, 0.30)],
			1: [Color(0.45, 0.32, 0.36), Color(0.85, 0.35, 0.40), Color(0.78, 0.10, 0.16)],
			2: [Color(0.22, 0.24, 0.28), Color(0.50, 0.55, 0.62), Color(0.90, 0.92, 0.96)]},
	}
	var _cb_seen: String = ""

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size = Vector2(250, 46)

	func set_mode(m: int) -> void:
		mode = m
		visible = KEYS.has(m)
		queue_redraw()

	func _process(_dt: float) -> void:
		if not visible or follow == null or not is_instance_valid(follow):
			return
		var want: Vector2 = Vector2(follow.global_position.x, follow.global_position.y + follow.size.y + 16.0)
		if not want.is_equal_approx(global_position):
			global_position = want
		modulate.a = follow.modulate.a   # idles away with the buttons it explains
		var cbm: String = str(GameState.settings.get("cb_mode", "off"))
		if cbm != _cb_seen:
			_cb_seen = cbm
			queue_redraw()

	func _draw() -> void:
		if not KEYS.has(mode):
			return
		var k: Array = KEYS[mode]
		var f_caps: Font = ThemeFactory.font_caps()
		var f_mono: Font = ThemeFactory.font_mono()
		var w: float = maxf(follow.size.x if follow != null and is_instance_valid(follow) else 250.0, 230.0)
		var tw: float = f_caps.get_string_size(str(k[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
		var sub_w: float = f_caps.get_string_size(str(k[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
		w = maxf(w, tw + sub_w + 8.0)
		size = Vector2(w, 46.0)
		# a soft dark plate, no outline
		draw_rect(Rect2(Vector2(-8, -6), Vector2(w + 16, 56)), Color(ThemeFactory.COL_BG_DEEP, 0.74), true)
		var ramp: Array = k[4]
		var cb_r: Dictionary = CB_RAMPS.get(str(GameState.settings.get("cb_mode", "off")), {})
		if cb_r.has(mode):
			ramp = cb_r[mode]
		var acc: Color = ramp[2]
		draw_string(f_caps, Vector2(0, 9), str(k[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, acc.lightened(0.25))
		draw_string(f_caps, Vector2(tw + 8.0, 9), str(k[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT_MUTED, 0.95))
		var n: int = 18
		var gap: float = 2.0
		var seg: float = (w - gap * float(n - 1)) / float(n)
		for i in range(n):
			var f: float = float(i) / float(n - 1)
			var c: Color = (ramp[0] as Color).lerp(ramp[1], clampf(f * 2.0, 0.0, 1.0)) if f < 0.5 else (ramp[1] as Color).lerp(ramp[2], (f - 0.5) * 2.0)
			draw_rect(Rect2(Vector2(float(i) * (seg + gap), 17.0), Vector2(seg, 6.0)), c, true)
		draw_string(f_mono, Vector2(0, 38), str(k[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT_MUTED, 0.9))
		var ew: float = f_mono.get_string_size(str(k[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
		draw_string(f_mono, Vector2(w - ew, 38), str(k[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(ThemeFactory.COL_TEXT, 0.9))


class NewsPeek extends PanelContainer:
	## Rest the pointer on the headline and the last few reports drop down under the bar (click still opens the
	## World screen with the full feed). Read-only: it never takes the mouse.
	var anchor_btn: Control = null
	var hovering: bool = false
	var _held: float = 0.0
	var _list: VBoxContainer
	var _shown_n: int = -1

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		visible = false
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.035, 0.040, 0.050, 0.94) if ThemeFactory.skin != "e1919" else Color(0.07, 0.055, 0.04, 0.95)
		sb.set_corner_radius_all(4 if ThemeFactory.skin == "modern" else 0)
		sb.shadow_color = Color(0, 0, 0, 0.45)
		sb.shadow_size = 14
		sb.content_margin_left = 14
		sb.content_margin_right = 14
		sb.content_margin_top = 10
		sb.content_margin_bottom = 12
		if ThemeFactory.skin != "modern":
			sb.border_width_top = 2
			sb.border_color = Color(ThemeFactory.COL_CRIMSON, 0.8)
		add_theme_stylebox_override("panel", sb)
		var v := VBoxContainer.new()
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_theme_constant_override("separation", 6)
		var hd := Label.new()
		hd.text = "LATEST  ·  CLICK FOR THE WORLD SCREEN"
		hd.add_theme_font_override("font", ThemeFactory.font_caps())
		hd.add_theme_font_size_override("font_size", 10)
		hd.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		v.add_child(hd)
		_list = VBoxContainer.new()
		_list.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_list.add_theme_constant_override("separation", 5)
		v.add_child(_list)
		add_child(v)

	func tick(delta: float, st: SimState, blocked: bool) -> void:
		if blocked or not hovering or st == null:
			_held = 0.0
			if visible:
				visible = false
			return
		_held += delta
		if _held < 0.35:
			return
		if not visible or _shown_n != st.event_log.size():
			_fill(st)
		if anchor_btn != null:
			var r: Rect2 = anchor_btn.get_global_rect()
			var w: float = clampf(r.size.x, 380.0, 560.0)
			custom_minimum_size.x = w
			size = Vector2(w, 0)
			global_position = Vector2(r.position.x, r.end.y + 6.0)
		visible = true

	func _fill(st: SimState) -> void:
		_shown_n = st.event_log.size()
		for c in _list.get_children():
			c.queue_free()
		var picked: Array = []
		for i in range(st.event_log.size() - 1, -1, -1):
			var ev: Dictionary = st.event_log[i]
			var kind: String = str(ev.get("kind", ""))
			if kind == "ambient" and not (str(ev.get("tag", "")) in ["official", "joke"]):
				continue
			picked.append(ev)
			if picked.size() >= 6:
				break
		if picked.is_empty():
			var none := Label.new()
			none.text = "No news yet."
			none.add_theme_font_size_override("font_size", 12)
			none.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			_list.add_child(none)
			return
		var bal: Dictionary = SimData.get_shared().balance
		for k in range(picked.size()):
			_list.add_child(NewsStyle.build_row(picked[k], st, bal, 0.16 * float(k), true))
