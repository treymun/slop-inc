class_name TimelineChart
extends Control

## Precision multi-series campaign timeline chart with translucent area fills,
## subtle gridlines, live end-markers, and an integrated color-swatch legend.

var snapshots: Array = []
var highlight_index: int = -1


func set_data(snaps: Array, hl_idx: int = -1) -> void:
	snapshots = snaps
	highlight_index = hl_idx
	queue_redraw()


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	draw_rect(rect, ThemeFactory.COL_PANEL_WELL, true)
	draw_rect(rect, ThemeFactory.COL_BORDER, false, 1.0)

	var pad_l: float = 46.0
	var pad_r: float = 16.0
	var pad_t: float = 28.0
	var pad_b: float = 26.0
	var plot := Rect2(Vector2(pad_l, pad_t), Vector2(maxf(20.0, size.x - pad_l - pad_r), maxf(20.0, size.y - pad_t - pad_b)))

	var f_mono: Font = ThemeFactory.font_mono()

	# Clean inline color-swatch legend inside top header bar of chart
	var series := [
		["active_pct", ThemeFactory.COL_CRIMSON_HOT, "INFECTED"],
		["collapsed_pct", Color(0.58, 0.62, 0.68), "DEAD"],
		["recovered_pct", Color(0.32, 0.80, 0.96), "CURED"],
		["research_pct", ThemeFactory.COL_CYAN, "CURE %"],
	]
	var lx: float = pad_l
	for s_info in series:
		var col: Color = s_info[1]
		var lbl: String = str(s_info[2])
		draw_rect(Rect2(lx, 10.0, 10.0, 3.0), col, true)
		draw_string(f_mono, Vector2(lx + 15.0, 15.0), lbl, HORIZONTAL_ALIGNMENT_LEFT, 72, 10, ThemeFactory.COL_TEXT_MUTED)
		lx += 82.0

	# Horizontal gridlines (0%..100%)
	for i in range(5):
		var frac: float = float(i) / 4.0
		var y: float = plot.position.y + plot.size.y * (1.0 - frac)
		draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Color(0.24, 0.27, 0.32, 0.30), 1.0)
		draw_string(f_mono, Vector2(6.0, y + 4.0), "%d%%" % int(frac * 100), HORIZONTAL_ALIGNMENT_LEFT, 36, 10, ThemeFactory.COL_TEXT_MUTED)

	if snapshots.size() < 2:
		draw_string(ThemeFactory.font_body(), plot.position + Vector2(12, plot.size.y * 0.5), "Recording global outbreak telemetry...", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, ThemeFactory.COL_TEXT_MUTED)
		return

	var n: int = snapshots.size()
	for s_info in series:
		var key: String = str(s_info[0])
		var col: Color = s_info[1]
		var pts := PackedVector2Array()
		for i in range(n):
			var x: float = plot.position.x + plot.size.x * (float(i) / float(n - 1))
			var v: float = clampf(float(snapshots[i].get(key, 0.0)), 0.0, 1.0)
			var y: float = plot.position.y + plot.size.y * (1.0 - v)
			pts.append(Vector2(x, y))
		# Soft translucent area fill under Infected and Cure lines for modern visual depth
		if key == "active_pct" or key == "research_pct":
			var poly := PackedVector2Array()
			poly.append(Vector2(pts[0].x, plot.end.y))
			for pt in pts:
				poly.append(pt)
			poly.append(Vector2(pts[pts.size() - 1].x, plot.end.y))
			draw_colored_polygon(poly, Color(col.r, col.g, col.b, 0.11))
		draw_polyline(pts, col, 2.2, true)
		var last_p: Vector2 = pts[pts.size() - 1]
		draw_circle(last_p, 3.0, col)

	# Vertical scrub cursor for historical playback
	if highlight_index >= 0 and highlight_index < n:
		var hx: float = plot.position.x + plot.size.x * (float(highlight_index) / float(max(1, n - 1)))
		draw_line(Vector2(hx, plot.position.y), Vector2(hx, plot.end.y), Color(1.0, 1.0, 1.0, 0.80), 1.5)

	# X-axis day markers
	var max_day: int = int(snapshots.back().get("day", 0))
	for i in range(5):
		var frac: float = float(i) / 4.0
		var x: float = plot.position.x + plot.size.x * frac
		var d_lbl: String = "D%d" % int(round(float(max_day) * frac))
		draw_string(f_mono, Vector2(x - 14.0, rect.size.y - 8.0), d_lbl, HORIZONTAL_ALIGNMENT_LEFT, 42, 10, ThemeFactory.COL_TEXT_MUTED)
