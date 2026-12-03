class_name FormatUtil
extends RefCounted

## Number and label formatting shared by every screen.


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
	## Readable counts: exact below 10,000, then 3 significant digits (12.3K, 814K, 22.0M, 3.49B).
	var n: float = maxf(0.0, val)
	if n < 10_000.0:
		return format_commas(n)
	if n >= 999_500_000.0:
		return "%.2fB" % (n / 1_000_000_000.0)
	if n >= 999_500.0:
		var m: float = n / 1_000_000.0
		return ("%.0fM" % m) if m >= 100.0 else (("%.1fM" % m) if m >= 10.0 else "%.2fM" % m)
	var k: float = n / 1_000.0
	return ("%.0fK" % k) if k >= 100.0 else "%.1fK" % k


static func format_pop(val: float) -> String:
	return format_exact_short(val)


## US$ amounts: $29.3T, $812B, $14.5B, $640M.
static func format_money(usd: float) -> String:
	var n: float = maxf(0.0, usd)
	if n >= 999_500_000_000.0:
		return "$%.2fT" % (n / 1.0e12) if n < 1.0e13 else "$%.1fT" % (n / 1.0e12)
	if n >= 999_500_000.0:
		var b: float = n / 1.0e9
		return ("$%.0fB" % b) if b >= 100.0 else (("$%.1fB" % b) if b >= 10.0 else "$%.2fB" % b)
	if n >= 999_500.0:
		return "$%.0fM" % (n / 1.0e6)
	return "$%.0fK" % (n / 1.0e3)


## Signed change like "−12%" / "+3%" / "0%" (uses ASCII hyphen in 1919 serif where U+2212 renders extra wide).
static func format_change(ratio_now: float) -> String:
	var d: float = (ratio_now - 1.0) * 100.0
	if absf(d) < 0.5:
		return "0%"
	var minus_s: String = "-" if EraStyle.is_1919() else "−"
	return ("+%d%%" % int(round(d))) if d > 0.0 else ("%s%d%%" % [minus_s, int(round(-d))])


static func format_pct(ratio: float) -> String:
	## Whole percentages once they're meaningful; one decimal for small values.
	var pct: float = clampf(ratio * 100.0, 0.0, 100.0)
	if pct <= 0.0:
		return "0%"
	if pct < 0.1:
		return "<0.1%"
	if pct < 9.95:
		return "%.1f%%" % pct
	if pct >= 99.5 and pct < 100.0:
		return "99%"
	return "%d%%" % int(round(pct))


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
		"international_arrival": return "SPREADING ABROAD"
		"global_wave": return "GLOBAL OUTBREAK"
		"decline_recovery": return "CURE RELEASED"
		_: return "ACTIVE"


static func stage_color(stage: String) -> Color:
	match stage:
		"initial_hotspot": return ThemeFactory.COL_AMBER
		"local_growth": return Color(0.96, 0.42, 0.18)
		"international_arrival": return Color(0.95, 0.25, 0.22)
		"global_wave": return ThemeFactory.COL_CRIMSON
		"decline_recovery": return ThemeFactory.COL_CYAN
		_: return ThemeFactory.COL_TEXT_MUTED
