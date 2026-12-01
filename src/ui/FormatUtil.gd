class_name FormatUtil
extends RefCounted

## Crisp Plague Inc-inspired population & telemetry formatters.


static func format_commas(val: float) -> String:
	var n: int = maxi(0, int(round(val)))
	if val >= 0.5 and n == 0:
		n = 1
	var s: String = str(n)
	var out: String = ""
	var count: int = 0
	for i in range(s.length() - 1, -1, -1):
		if count > 0 and count % 3 == 0:
			out = "," + out
		out = s[i] + out
		count += 1
	return out


static func format_exact_short(val: float) -> String:
	var n: float = maxf(0.0, val)
	if n < 100_000.0:
		return format_commas(n)
	if n >= 1_000_000_000.0:
		return "%.2fB" % (n / 1_000_000_000.0)
	if n >= 1_000_000.0:
		return "%.2fM" % (n / 1_000_000.0)
	return "%.1fK" % (n / 1_000.0)


static func format_pop(val: float) -> String:
	var n: float = maxf(0.0, val)
	if n >= 1_000_000_000.0:
		return "%.2fB" % (n / 1_000_000_000.0)
	if n >= 1_000_000.0:
		return "%.2fM" % (n / 1_000_000.0)
	if n >= 1_000.0:
		return "%.1fK" % (n / 1_000.0)
	return "%d" % int(round(n))


static func format_pct(ratio: float) -> String:
	var pct: float = clampf(ratio * 100.0, 0.0, 100.0)
	if pct > 0.0 and pct < 0.01:
		return "<0.01%"
	if pct > 0.0 and pct < 0.1:
		return "%.2f%%" % pct
	if pct >= 99.95 and pct < 100.0:
		return "99.9%"
	return "%.1f%%" % pct


static func climate_label(c: String) -> String:
	match c:
		"polar": return "Cold / Polar"
		"arid": return "Hot / Arid"
		"tropical": return "Humid / Tropical"
		"maritime": return "Maritime / Coastal"
		_: return "Temperate"


static func stage_label(stage: String) -> String:
	match stage:
		"initial_hotspot": return "PATIENT ZERO"
		"local_growth": return "LOCAL OUTBREAK"
		"international_arrival": return "CROSS-BORDER SPREAD"
		"global_wave": return "GLOBAL PANDEMIC"
		"decline_recovery": return "CURE ROLLOUT"
		_: return "ACTIVE"


static func stage_color(stage: String) -> Color:
	match stage:
		"initial_hotspot": return ThemeFactory.COL_AMBER
		"local_growth": return Color(0.96, 0.42, 0.18)
		"international_arrival": return Color(0.95, 0.25, 0.22)
		"global_wave": return ThemeFactory.COL_CRIMSON
		"decline_recovery": return ThemeFactory.COL_CYAN
		_: return ThemeFactory.COL_TEXT_MUTED
