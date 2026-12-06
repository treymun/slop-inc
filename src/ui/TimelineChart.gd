class_name TimelineChart
extends Control

## Precision multi-series campaign timeline chart with translucent area fills,
## subtle gridlines, live end-markers, and an integrated color-swatch legend.

## Interactive (the results screen): point at the chart to read that day: a cursor with every series' value
## and the day's biggest headline, and `scrubbed` so the replay map can jump there. A click pins that day.

signal scrubbed(index: int)
signal picked(index: int)
signal scrub_released

var snapshots: Array = []
var highlight_index: int = -1
var events: Array = []          # {day, title, text, kind}: the story's headlines, for the hover card
var interactive: bool = false:
	set(v):
		interactive = v
		mouse_filter = Control.MOUSE_FILTER_STOP if v else Control.MOUSE_FILTER_IGNORE
		mouse_default_cursor_shape = Control.CURSOR_CROSS if v else Control.CURSOR_ARROW
var _hover: int = -1

const PAD_L := 46.0
const PAD_R := 38.0
const PAD_T := 28.0
const PAD_B := 26.0


func _ready() -> void:
	if not interactive:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	mouse_exited.connect(func():
		if _hover >= 0:
			_hover = -1
			z_index = 0
			scrub_released.emit()
			queue_redraw())


func set_data(snaps: Array, hl_idx: int = -1) -> void:
	snapshots = snaps
	highlight_index = hl_idx
	queue_redraw()


func _plot_rect() -> Rect2:
	return Rect2(Vector2(PAD_L, PAD_T), Vector2(maxf(20.0, size.x - PAD_L - PAD_R), maxf(20.0, size.y - PAD_T - PAD_B)))


func _index_at(x: float) -> int:
	var plot: Rect2 = _plot_rect()
	var n: int = snapshots.size()
	return clampi(int(round((x - plot.position.x) / plot.size.x * float(n - 1))), 0, n - 1)


func _gui_input(event: InputEvent) -> void:
	if not interactive or snapshots.size() < 2:
		return
	if event is InputEventMouseMotion:
		var i: int = _index_at((event as InputEventMouseMotion).position.x)
		if i != _hover:
			_hover = i
			z_index = 10   # the hover card may reach past the chart; draw it over the panels around
			scrubbed.emit(i)
			queue_redraw()
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		picked.emit(_index_at((event as InputEventMouseButton).position.x))
		accept_event()


## The headline for a day: the latest notable story on or before it.
func _headline_for(day: int) -> Dictionary:
	var best: Dictionary = {}
	for ev in events:
		if int(ev.get("day", 0)) <= day:
			best = ev
		else:
			break
	return best


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	draw_rect(rect, ThemeFactory.COL_PANEL_WELL, true)   # a recessed tone, no outline

	var pad_l: float = PAD_L
	var plot: Rect2 = _plot_rect()

	var f_mono: Font = ThemeFactory.font_mono()

	# Clean inline color-swatch legend inside top header bar of chart
	var inf_c: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
	var dead_c: Color = Color(0.58, 0.62, 0.68)
	var rec_c: Color = ThemeFactory.cb_color(Color(0.36, 0.86, 0.58), Color(0.74, 0.60, 1.0))
	var cure_c: Color = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.26, 0.78, 1.0))
	var eco_c: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.88, 0.28))
	var series := [
		["active_pct", inf_c, "INFECTED"],
		["collapsed_pct", dead_c, "DEAD"],
		["recovered_pct", rec_c, "CURED"],
		["research_pct", cure_c, "CURE %"],
		["gdp_pct", eco_c, "ECON. LOST"],
	]
	# Revenant: the walking dead get their own sickly green line (only when there ever were any)
	for sn in snapshots:
		if float(sn.get("risen_pct", 0.0)) > 0.0:
			series.insert(2, ["risen_pct", Color(0.62, 0.88, 0.24), "WALKING"])
			break
	# Every series is drawn as something that grows from zero (the economy as the share of it lost), so the chart
	# can scale to the biggest value so far: early in a game the lines no longer hug the floor of a 0-100% chart
	var y_top: float = _scale_top(series)
	var lx: float = pad_l
	var l_step: float = minf(82.0, maxf(58.0, plot.size.x / 5.0))
	for s_info in series:
		var col: Color = s_info[1]
		var lbl: String = str(s_info[2])
		draw_rect(Rect2(lx, 10.0, 10.0, 3.0), col, true)
		draw_string(f_mono, Vector2(lx + 15.0, 15.0), lbl, HORIZONTAL_ALIGNMENT_LEFT, int(l_step - 16.0), 10, ThemeFactory.COL_TEXT_MUTED)
		lx += l_step

	# Horizontal gridlines (0%..100%): quarters, or just halves when the chart is too short to label every quarter
	var steps: int = 4 if plot.size.y >= 64.0 else 2
	if is_equal_approx(y_top, 0.1) or is_equal_approx(y_top, 0.2):
		steps = 2   # whole-number labels (5%, 10%)
	if plot.size.y < 40.0:
		steps = 1   # a strip of a chart (big Interface Size): just the floor and the top
	for i in range(steps + 1):
		var frac: float = float(i) / float(steps)
		var y: float = floor(plot.position.y + plot.size.y * (1.0 - frac)) + 0.5
		if i == 0:
			draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Color(0.925, 0.900, 0.855, 0.22), 1.0)
		else:
			var gx: float = plot.position.x
			while gx < plot.end.x:
				draw_line(Vector2(gx, y), Vector2(minf(gx + 3.0, plot.end.x), y), Color(0.925, 0.900, 0.855, 0.09), 1.0)
				gx += 7.0
		var gv: float = frac * y_top * 100.0
		var g_s: String = ("%d%%" % int(round(gv))) if absf(gv - round(gv)) < 0.05 else ("%.1f%%" % gv)
		draw_string(f_mono, Vector2(6.0, y + 4.0), g_s, HORIZONTAL_ALIGNMENT_LEFT, 36, 10, Color(ThemeFactory.COL_TEXT_MUTED, 0.75))

	if snapshots.size() < 2:
		draw_string(ThemeFactory.font_body(), plot.position + Vector2(12, plot.size.y * 0.5), "The chart fills in as the days go by.", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, ThemeFactory.COL_TEXT_MUTED)
		return

	var n: int = snapshots.size()
	var ends: Array = []
	var all_pts: Array = []
	for s_info in series:
		var key: String = str(s_info[0])
		var col: Color = s_info[1]
		var pts := PackedVector2Array()
		for i in range(n):
			var x: float = plot.position.x + plot.size.x * (float(i) / float(n - 1))
			var v: float = _series_value(snapshots[i], key)
			var y: float = plot.position.y + plot.size.y * (1.0 - clampf(v / y_top, 0.0, 1.0))
			pts.append(Vector2(x, y))
		# Area under Infected and Cure fades from the line down to the axis
		if key == "active_pct" or key == "research_pct":
			for i in range(n - 1):
				var q := PackedVector2Array([pts[i], pts[i + 1], Vector2(pts[i + 1].x, plot.end.y), Vector2(pts[i].x, plot.end.y)])
				var top_c := Color(col.r, col.g, col.b, 0.22)
				var bot_c := Color(col.r, col.g, col.b, 0.0)
				draw_polygon(q, PackedColorArray([top_c, top_c, bot_c, bot_c]))
		# A faint wide stroke under the line reads as a soft glow
		draw_polyline(pts, Color(col.r, col.g, col.b, 0.14), 5.0, true)
		draw_polyline(pts, col, 1.8, true)
		all_pts.append([pts, col, key])
		var last_p: Vector2 = pts[pts.size() - 1]
		draw_circle(last_p, 4.5, Color(col.r, col.g, col.b, 0.25))
		draw_circle(last_p, 2.6, col)
		ends.append([last_p.y, col, _series_value(snapshots[n - 1], key)])

	# Current values at the right edge, deduplicating stacked 0% readouts and staying clear of D-axis labels
	var shown_ends: Array = []
	var drew_zero: bool = false
	for e in ends:
		var pct_i: int = int(round(float(e[2]) * 100.0))
		if pct_i == 0:
			if drew_zero:
				continue
			drew_zero = true
		shown_ends.append(e)
	shown_ends.sort_custom(func(a, b): return float(a[0]) < float(b[0]))
	var ys: Array = []
	for e in shown_ends:
		ys.append(float(e[0]))
	var gap: float = 12.0
	for i in range(1, ys.size()):
		ys[i] = maxf(ys[i], ys[i - 1] + gap)
	var floor_y: float = minf(plot.end.y + 2.0, rect.size.y - 24.0)
	if not ys.is_empty() and ys[ys.size() - 1] > floor_y:
		ys[ys.size() - 1] = floor_y
		for i in range(ys.size() - 2, -1, -1):
			ys[i] = minf(ys[i], ys[i + 1] - gap)
	for i in range(shown_ends.size()):
		var pct_i2: int = int(round(float(shown_ends[i][2]) * 100.0))
		var v_s: String = "%d%%" % pct_i2
		var c: Color = ThemeFactory.COL_TEXT_MUTED if pct_i2 == 0 else shown_ends[i][1]
		# a short leader from the line's end to its label when the label had to move
		if absf(ys[i] - float(shown_ends[i][0])) > 3.0:
			draw_line(Vector2(plot.end.x + 1.0, float(shown_ends[i][0])), Vector2(plot.end.x + 4.0, ys[i]), Color(c.r, c.g, c.b, 0.5), 1.0, true)
		draw_string(f_mono, Vector2(plot.end.x + 6.0, ys[i] + 4.0), v_s, HORIZONTAL_ALIGNMENT_LEFT, 40, 10, c)

	# Annotated turning-point milestone pins directly along the timeline
	_draw_milestones(plot, f_mono)

	# Vertical scrub cursor for historical playback
	if highlight_index >= 0 and highlight_index < n:
		var hx: float = plot.position.x + plot.size.x * (float(highlight_index) / float(max(1, n - 1)))
		draw_line(Vector2(hx, plot.position.y), Vector2(hx, plot.end.y), Color(1.0, 1.0, 1.0, 0.55), 1.0)
		# Small day tag positioned neatly along the lower cursor so it never collides with top milestone pills
		if _hover < 0:
			var dtag: String = "D%d" % int(snapshots[highlight_index].get("day", 0))
			var tw: float = f_mono.get_string_size(dtag, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 10.0
			var tx: float = clampf(hx - tw * 0.5, plot.position.x + 2.0, plot.end.x - tw - 2.0)
			var ty: float = plot.end.y - 18.0
			draw_rect(Rect2(tx, ty, tw, 14.0), Color(0.92, 0.91, 0.87, 0.94), true)
			draw_rect(Rect2(tx, ty, tw, 14.0), Color(0.06, 0.07, 0.09, 0.85), false, 1.0)
			draw_string(f_mono, Vector2(tx + 5.0, ty + 10.5), dtag, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(0.06, 0.07, 0.09))

	# X-axis day markers
	var max_day: int = int(snapshots.back().get("day", 0))
	for i in range(5):
		var frac: float = float(i) / 4.0
		var x: float = plot.position.x + plot.size.x * frac
		var d_lbl: String = "D%d" % int(round(float(max_day) * frac))
		var lx2: float = x - 14.0 if i < 4 else x - 30.0
		draw_string(f_mono, Vector2(lx2, rect.size.y - 8.0), d_lbl, HORIZONTAL_ALIGNMENT_LEFT if i < 4 else HORIZONTAL_ALIGNMENT_RIGHT, 42, 10, Color(ThemeFactory.COL_TEXT_MUTED, 0.75))

	if _hover >= 0 and _hover < n:
		_draw_hover(plot, all_pts, f_mono)


## A series' value on a snapshot, 0..1, as drawn: the economy as the share of it lost.
static func _series_value(snap: Dictionary, key: String) -> float:
	var v: float = clampf(float(snap.get(key, 0.0)), 0.0, 1.0)
	if key == "gdp_pct":
		return clampf(1.0 - float(snap.get(key, 1.0)), 0.0, 1.0)
	return v


## The chart's top: the smallest of 10, 20, 50 or 100% that holds every value so far.
func _scale_top(series: Array) -> float:
	var hi: float = 0.0
	for snap in snapshots:
		for s_info in series:
			hi = maxf(hi, _series_value(snap, str(s_info[0])))
	for top in [0.1, 0.2, 0.5]:
		if hi <= top * 0.96:
			return top
	return 1.0


func _draw_hover(plot: Rect2, all_pts: Array, f_mono: Font) -> void:
	var snap: Dictionary = snapshots[_hover]
	var hx: float = plot.position.x + plot.size.x * (float(_hover) / float(maxi(1, snapshots.size() - 1)))
	draw_line(Vector2(hx, plot.position.y), Vector2(hx, plot.end.y), Color(ThemeFactory.COL_TEXT, 0.8), 1.0)
	for sp in all_pts:
		var p: Vector2 = (sp[0] as PackedVector2Array)[_hover]
		var c: Color = sp[1]
		draw_circle(p, 5.0, Color(c.r, c.g, c.b, 0.28))
		draw_circle(p, 3.0, c)
	# the card: the day, the figures, and the day's headline
	var day: int = int(snap.get("day", 0))
	var ev: Dictionary = _headline_for(day)
	var w: float = 250.0
	var body: Font = ThemeFactory.font_mono() if EraStyle.get_b("telegram") else ThemeFactory.font_body()
	var bfs: int = 11 if EraStyle.get_b("telegram") else 12
	var head_s: String = EraStyle.voice(str(ev.get("text", ""))) if not ev.is_empty() else ""
	var head_h: float = body.get_multiline_string_size(head_s, HORIZONTAL_ALIGNMENT_LEFT, w - 20.0, bfs, 4).y if head_s != "" else 0.0
	var h: float = 50.0 + (head_h + 22.0 if head_s != "" else 0.0)
	var x: float = hx - 12.0 - w if (hx - plot.position.x > plot.size.x * 0.55 or hx + 12.0 + w > size.x - 4.0) else hx + 12.0
	x = clampf(x, 4.0, maxf(4.0, size.x - w - 4.0))
	var y: float = plot.position.y - 6.0
	var card := Rect2(x, y, w, h)
	draw_rect(Rect2(card.position + Vector2(0, 3), card.size), Color(0, 0, 0, 0.35))
	draw_rect(card, Color(ThemeFactory.COL_PANEL_SOLID, 1.0))
	draw_rect(card, Color(ThemeFactory.COL_TEXT, 0.14), false, 1.0)
	draw_rect(Rect2(card.position, Vector2(3, card.size.y)), ThemeFactory.COL_CRIMSON)
	draw_string(ThemeFactory.font_caps(), card.position + Vector2(12, 17), "DAY %d" % day, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, ThemeFactory.COL_TEXT)
	var figs: Array = [
		["INF", "active_pct", ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))],
		["DEAD", "collapsed_pct", Color(0.70, 0.73, 0.78)],
		["CURE", "research_pct", ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.26, 0.78, 1.0))],
	]
	var fx: float = card.position.x + 12.0
	for f in figs:
		var t: String = "%s %d%%" % [str(f[0]), int(round(clampf(float(snap.get(str(f[1]), 0.0)), 0.0, 1.0) * 100.0))]
		draw_string(f_mono, Vector2(fx, card.position.y + 36.0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, f[2])
		fx += f_mono.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + 14.0
	if head_s != "":
		var ty: float = card.position.y + 50.0
		draw_line(Vector2(card.position.x + 12.0, ty), Vector2(card.end.x - 10.0, ty), Color(ThemeFactory.COL_TEXT, 0.10), 1.0)
		var tag: String = "%s  ·  D%d" % [EraStyle.title(str(ev.get("title", "NEWS"))), int(ev.get("day", 0))]
		draw_string(ThemeFactory.font_caps(), Vector2(card.position.x + 12.0, ty + 14.0), tag, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, 10, ThemeFactory.COL_AMBER)
		draw_multiline_string(body, Vector2(card.position.x + 12.0, ty + 18.0 + body.get_ascent(bfs)), head_s, HORIZONTAL_ALIGNMENT_LEFT, w - 20.0, bfs, 4, Color(ThemeFactory.COL_TEXT, 0.9))


func _extract_milestones() -> Array:
	var out: Array = []
	if events.is_empty() or snapshots.size() < 2:
		return out
	var seen: Dictionary = {}
	var col_am: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.22))
	var col_cy: Color = ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.84, 1.0))
	var col_cr: Color = ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))
	var col_vi: Color = ThemeFactory.COL_VIOLET.lightened(0.20)
	for ev in events:
		var title: String = str(ev.get("title", "")).to_upper()
		var txt: String = str(ev.get("text", "")).to_lower()
		var kind: String = str(ev.get("kind", ""))
		var day: int = int(ev.get("day", 0))
		var key: String = ""
		var tag: String = ""
		var col: Color = col_am
		if (title.contains("DISCOVER") or title.contains("IDENTIF") or txt.contains("identified ")) and not seen.has("disc"):
			key = "disc"; tag = "DISC"; col = col_am
		elif (title.contains("50%") or txt.contains("half finished") or txt.contains("halfway")) and not seen.has("c50"):
			key = "c50"; tag = "CURE 50%"; col = col_cy
		elif (title.contains("CURE RELEASED") or title.contains("CURE IS OUT") or title.contains("SERUM READY") or txt.contains("cure is complete") or txt.contains("leaving labs") or txt.contains("doses")) and not seen.has("c100"):
			key = "c100"; tag = "CURE OUT"; col = col_cy
		elif (title == "GLOBAL ANARCHY" or title == "NATION COLLAPSED") and not seen.has("fall"):
			key = "fall"; tag = "FALL"; col = col_cr
		elif kind == "combo" and not seen.has("combo"):
			key = "combo"; tag = "COMBO"; col = col_vi
		elif title == "NO SAFE HARBOURS" and not seen.has("all"):
			key = "all"; tag = "100% MAP"; col = col_cr
		if key != "":
			seen[key] = true
			out.append({"day": day, "tag": tag, "col": col})
	# Fallback from snapshot inflection points if some milestones weren't in filtered events
	if not seen.has("c50"):
		for s in snapshots:
			if float(s.get("research_pct", 0.0)) >= 0.50:
				seen["c50"] = true
				out.append({"day": int(s.get("day", 0)), "tag": "CURE 50%", "col": col_cy})
				break
	if not seen.has("c100"):
		for s in snapshots:
			if float(s.get("research_pct", 0.0)) >= 0.995:
				seen["c100"] = true
				out.append({"day": int(s.get("day", 0)), "tag": "CURE OUT", "col": col_cy})
				break
	if not seen.has("fall"):
		for s in snapshots:
			if float(s.get("collapsed_pct", 0.0)) >= 0.10:
				seen["fall"] = true
				out.append({"day": int(s.get("day", 0)), "tag": "10% DEAD", "col": col_cr})
				break
	out.sort_custom(func(a, b): return int(a["day"]) < int(b["day"]))
	return out


func _draw_milestones(plot: Rect2, f_mono: Font) -> void:
	var pins: Array = _extract_milestones()
	if pins.is_empty():
		return
	var max_day: float = maxf(1.0, float(int(snapshots.back().get("day", 1))))
	var last_lbl_x: Array[float] = [-999.0, -999.0]
	for pin in pins:
		var day_f: float = clampf(float(int(pin["day"])) / max_day, 0.0, 1.0)
		var px: float = plot.position.x + plot.size.x * day_f
		var col: Color = pin["col"]
		# Subtle vertical dashed milestone stem
		var py: float = plot.position.y + 14.0
		while py < plot.end.y:
			draw_line(Vector2(px, py), Vector2(px, minf(py + 3.0, plot.end.y)), Color(col.r, col.g, col.b, 0.24), 1.0)
			py += 7.0
		# Crisp diamond marker right on the bottom baseline
		var by: float = plot.end.y
		var diam := PackedVector2Array([Vector2(px, by - 4.0), Vector2(px + 4.0, by), Vector2(px, by + 4.0), Vector2(px - 4.0, by)])
		draw_colored_polygon(diam, col)
		# Compact staggered micro-pill near top of plot (only if space is clean!)
		var tag_s: String = str(pin["tag"])
		var tw: float = f_mono.get_string_size(tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x + 8.0
		var tx: float = clampf(px - tw * 0.5, plot.position.x + 2.0, plot.end.x - tw - 2.0)
		var row_i: int = -1
		for r in range(2):
			if tx >= last_lbl_x[r] + 4.0:
				row_i = r
				break
		if row_i >= 0 and plot.size.y >= 72.0:
			last_lbl_x[row_i] = tx + tw
			var ty: float = plot.position.y + 3.0 + float(row_i) * 14.0
			var box := Rect2(tx, ty, tw, 12.0)
			draw_rect(box, Color(0.04, 0.045, 0.055, 0.86), true)
			draw_rect(Rect2(box.position, Vector2(2.0, box.size.y)), col, true)   # a coloured tab, not a frame
			draw_string(f_mono, Vector2(tx + 4.0, ty + 9.2), tag_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, col.lightened(0.24))
