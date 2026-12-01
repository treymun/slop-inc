class_name FormatUtil
extends RefCounted

## Crisp telemetry number formatting and color utilities.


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
	if pct > 0.0 and pct < 0.1:
		return "<0.1%"
	if pct >= 99.95 and pct < 100.0:
		return "99.9%"
	return "%.1f%%" % pct


static func climate_label(c: String) -> String:
	match c:
		"polar": return "Polar / Cold"
		"arid": return "Arid / Warm"
		"tropical": return "Tropical / Humid"
		"maritime": return "Maritime / Oceanic"
		_: return "Temperate"


static func stage_label(stage: String) -> String:
	match stage:
		"initial_hotspot": return "STAGE I • INITIAL HOTSPOT"
		"local_growth": return "STAGE II • LOCAL GROWTH"
		"international_arrival": return "STAGE III • INTERNATIONAL ARRIVAL"
		"global_wave": return "STAGE IV • GLOBAL WAVE"
		"decline_recovery": return "STAGE V • DECLINE & RECOVERY"
		_: return "MONITORING"


static func stage_color(stage: String) -> Color:
	match stage:
		"initial_hotspot": return ThemeFactory.COL_AMBER
		"local_growth": return Color(1.0, 0.48, 0.18)
		"international_arrival": return Color(1.0, 0.30, 0.22)
		"global_wave": return ThemeFactory.COL_CRIMSON
		"decline_recovery": return ThemeFactory.COL_CYAN
		_: return ThemeFactory.COL_TEXT_MUTED
