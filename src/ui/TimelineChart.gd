class_name TimelineChart
extends Control

## High-precision multi-series campaign timeline chart (Active, Collapsed, Recovered, Research).

var snapshots: Array = []
var highlight_index: int = -1


func set_data(snaps: Array, hl_idx: int = -1) -> void:
	snapshots = snaps
	highlight_index = hl_idx
	queue_redraw()


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	draw_rect(rect, Color(0.032, 0.060, 0.088, 0.94), true)
	draw_rect(rect, ThemeFactory.COL_BORDER, false, 1.0)

	var pad_l: float = 46.0
	var pad_r: float = 16.0
	var pad_t: float = 18.0
	var pad_b: float = 28.0
	var plot := Rect2(Vector2(pad_l, pad_t), Vector2(maxf(20.0, size.x - pad_l - pad_r), maxf(20.0, size.y - pad_t - pad_b)))

	var f_mono: Font = ThemeFactory.font_mono()
	# Grid lines (0%, 25%, 50%, 75%, 100%)
	for i in range(5):
		var frac: float = float(i) / 4.0
		var y: float = plot.position.y + plot.size.y * (1.0 - frac)
		draw_line(Vector2(plot.position.x, y), Vector2(plot.end.x, y), Color(0.18, 0.30, 0.40, 0.35), 1.0)
		draw_string(f_mono, Vector2(6.0, y + 4.0), "%d%%" % int(frac * 100), HORIZONTAL_ALIGNMENT_LEFT, 38, 11, ThemeFactory.COL_TEXT_MUTED)

	if snapshots.size() < 2:
		draw_string(ThemeFactory.font_body(), plot.position + Vector2(12, plot.size.y * 0.5), "Collecting campaign telemetry...", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, ThemeFactory.COL_TEXT_MUTED)
		return

	var series := [
		["active_pct", ThemeFactory.COL_AMBER, "Active"],
		["collapsed_pct", ThemeFactory.COL_CRIMSON, "Collapsed"],
		["recovered_pct", Color(0.42, 0.68, 0.92), "Recovered"],
		["research_pct", ThemeFactory.COL_CYAN, "Countermeasure"],
	]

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
		draw_polyline(pts, col, 2.2, true)

	# Highlight vertical scrub cursor (for historical playback!)
	if highlight_index >= 0 and highlight_index < n:
		var hx: float = plot.position.x + plot.size.x * (float(highlight_index) / float(max(1, n - 1)))
		draw_line(Vector2(hx, plot.position.y), Vector2(hx, plot.end.y), Color(1.0, 1.0, 1.0, 0.78), 1.5)

	# X-axis day markers
	var max_day: int = int(snapshots.back().get("day", 0))
	for i in range(5):
		var frac: float = float(i) / 4.0
		var x: float = plot.position.x + plot.size.x * frac
		var d_lbl: String = "D%d" % int(round(float(max_day) * frac))
		draw_string(f_mono, Vector2(x - 14.0, rect.size.y - 8.0), d_lbl, HORIZONTAL_ALIGNMENT_LEFT, 40, 11, ThemeFactory.COL_TEXT_MUTED)
