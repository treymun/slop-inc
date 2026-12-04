class_name NewsStyle
extends RefCounted
## How a news story looks wherever it is listed (the news peek, the World screen) and on the ticker: the
## colour of its kind, its kicker (the story's own title, in the era's caps), its date and its text.

const MONTHS: Array[String] = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


## The colour that says what kind of story it is.
static func kind_color(kind: String) -> Color:
	match kind:
		"alert", "collapse", "outcome":
			return ThemeFactory.COL_CRIMSON_HOT
		"research", "recovery":
			return ThemeFactory.COL_CYAN
		"mutation", "ability", "combo":
			return ThemeFactory.COL_VIOLET
		"economy", "response":
			return ThemeFactory.COL_AMBER
		"milestone":
			return ThemeFactory.COL_BONE
		"world", "world_event":
			return Color(0.84, 0.76, 0.58)
		"advert":
			return Color(0.86, 0.78, 0.55)
		"letter":
			return Color(0.80, 0.78, 0.72)
	return Color(0.62, 0.60, 0.56)


## Stories that matter to the game (the strain, the Cure, nations falling) read brighter than filler.
static func is_major(kind: String) -> bool:
	return kind in ["collapse", "milestone", "outcome", "research", "alert", "recovery", "world"]


## The kicker over a story: its own title, unless it is plain filler ("NEWS").
static func kicker(ev: Dictionary) -> String:
	var t: String = str(ev.get("title", ""))
	if t == "" or t == "NEWS":
		return ""
	return EraStyle.title(t)


## "JUL 19" for a day of the campaign.
static func date_label(st: SimState, bal: Dictionary, day: int) -> String:
	var sy: int = st.start_year if st.start_year > 0 else int(bal.get("start_year", 2028))
	var dn: int = SimFlavor.day_number(sy, int(bal.get("start_month", 3)), int(bal.get("start_day", 14))) + day
	# civil date from a day number (Howard Hinnant's algorithm)
	var z: int = dn + 719468
	var era: int = int(floor(float(z) / 146097.0))
	var doe: int = z - era * 146097
	var yoe: int = int((doe - int(doe / 1460) + int(doe / 36524) - int(doe / 146096)) / 365)
	var doy: int = doe - (365 * yoe + int(yoe / 4) - int(yoe / 100))
	var mp: int = int((5 * doy + 2) / 153)
	var d: int = doy - int((153 * mp + 2) / 5) + 1
	var m: int = mp + 3 if mp < 10 else mp - 9
	return "%s %d" % [MONTHS[m - 1], d]


## Body text for a listed story. 1919 lists read as typed dispatches (sentence case in the typewriter face):
## a whole column of capitals and STOPs is hard going. The ticker and toasts keep the full telegram.
static func list_text(text: String) -> String:
	return text if not EraStyle.get_b("telegram") else text.replace("\"", "").replace("“", "").replace("”", "")


## One listed story: a coloured tick, the date, then the kicker over the text.
## fade (0 to 1) dims older rows; compact is the hover peek.
static func build_row(ev: Dictionary, st: SimState, bal: Dictionary, fade: float = 0.0, compact: bool = false) -> HBoxContainer:
	var kind: String = str(ev.get("kind", "ambient"))
	var kc: Color = kind_color(kind)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 8)
	var tk := ColorRect.new()
	tk.color = kc
	tk.custom_minimum_size = Vector2(3, 12)
	tk.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	tk.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(tk)
	var dl := Label.new()
	dl.text = date_label(st, bal, int(ev.get("day", 0))) if st != null else "D%d" % int(ev.get("day", 0))
	dl.custom_minimum_size = Vector2(46, 0)
	dl.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	dl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dl.add_theme_font_override("font", ThemeFactory.font_mono())
	dl.add_theme_font_size_override("font_size", 10 if compact else 11)
	dl.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT_MUTED, 1.0 - 0.4 * fade))
	dl.tooltip_text = "Day %d" % int(ev.get("day", 0))
	row.add_child(dl)
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 0)
	var kk: String = kicker(ev)
	if kk != "":
		var kl := Label.new()
		kl.text = kk
		kl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		kl.add_theme_font_override("font", ThemeFactory.font_caps())
		kl.add_theme_font_size_override("font_size", 9 if compact else 10)
		kl.add_theme_color_override("font_color", Color(kc, 1.0 - 0.45 * fade))
		col.add_child(kl)
	var l := Label.new()
	l.text = list_text(str(ev.get("text", "")))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", 12)
	if EraStyle.get_b("telegram"):
		l.add_theme_font_override("font", ThemeFactory.font_mono())
		l.add_theme_font_size_override("font_size", 12)
	var base: Color = Color(0.92, 0.90, 0.86) if is_major(kind) else Color(0.74, 0.72, 0.68)
	if ThemeFactory.skin == "e1919":
		base = Color(ThemeFactory.COL_TEXT, 1.0) if is_major(kind) else Color(0.80, 0.74, 0.63)
	l.add_theme_color_override("font_color", Color(base, 1.0 - 0.5 * fade))
	col.add_child(l)
	row.add_child(col)
	return row
