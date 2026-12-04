class_name EraStyle
extends RefCounted

## Per-era wording and styling for the UI, read from data/events/era_flavor.json for the era the shared
## world is in (SimData.era_id). Gameplay numbers stay in balance.json; this is only flavour.

static var _doc: Dictionary = {}


static func _flavor() -> Dictionary:
	if _doc.is_empty():
		var txt: String = FileAccess.get_file_as_string("res://data/events/era_flavor.json") if FileAccess.file_exists("res://data/events/era_flavor.json") else "{}"
		var parsed: Variant = JSON.parse_string(txt)
		_doc = (parsed as Dictionary).get("eras", {}) if typeof(parsed) == TYPE_DICTIONARY else {}
	var eid: String = SimData.get_shared().era_id
	return _doc.get(eid, _doc.get("modern", {}))


static func era_id() -> String:
	return SimData.get_shared().era_id


static func is_1919() -> bool:
	return float(SimData.get_shared().era.get("old_world", 0.0)) > 0.5


static func get_s(key: String, fallback: String = "") -> String:
	return str(_flavor().get(key, fallback))


static func get_a(key: String, fallback: Array = []) -> Array:
	var v: Variant = _flavor().get(key, fallback)
	return v if typeof(v) == TYPE_ARRAY else fallback


static func get_b(key: String) -> bool:
	return bool(_flavor().get(key, false))


static func accent() -> Color:
	return Color(get_s("accent", "#ff5742"))


## An era's colour without switching to it (era tiles, career record).
static func accent_of(eid: String) -> Color:
	_flavor()
	return Color(str((_doc.get(eid, {}) as Dictionary).get("accent", "#ff5742")))


## Trait and card text for an era without passenger flights (1919): planes become ships. The tree is shared
## by every era, so its wording is written for today and adjusted here (never claiming a ship bonus a trait lacks).
static func era_desc(text: String) -> String:
	if not EraStyle.is_1919():
		return text
	var s: String = text
	for pair in [["Survives aircraft air filters. Much better on long flights and", "Hangs on in stuffy, crowded rooms. Much better"],
			["Spreads better by plane and in", "Spreads better in"], ["by plane and ship", "by ship"]]:
		s = s.replace(str(pair[0]), str(pair[1]))
	return s


## A news title in this era's words ("LOCKDOWN" is a "QUARANTINE ORDER" in 1919). The event log keeps the original.
static func title(t: String) -> String:
	return str((_flavor().get("titles", {}) as Dictionary).get(t, t))


static func stage_name(stage: int) -> String:
	var names: Array = _flavor().get("stage_names", ["CALM", "ON WATCH", "HYGIENE DRIVE", "QUARANTINE", "LOCKDOWN", "LOCKDOWN", "LOCKDOWN", "ANARCHY"])
	return str(names[clampi(stage, 0, names.size() - 1)])


## 1919 telegrams: capitals, no full stops, STOP between sentences. Abbreviations (DR, ST, MR, NO) keep
## their place, percentages are spelled out and quotes and ellipses are dropped, as a telegraph clerk would.
static func telegram(text: String) -> String:
	if text.strip_edges() == "":
		return ""
	var s: String = " " + text.strip_edges().to_upper() + " "
	s = s.replace("…", "...").replace("...", " ").replace("\"", "").replace("“", "").replace("”", "")
	s = s.replace("‘", "'").replace("’", "'")   # apostrophes stay: GERMANY'S reads better than GERMANYS
	s = s.replace("%", " PER CENT").replace(" & ", " AND ").replace(" : ", " ").replace("; ", " STOP ").replace(": ", " STOP ")
	for ab in ["DR.", "MR.", "MRS.", "ST.", "NO.", "VS.", "E.G.", "I.E.", "U.S.", "U.K.", "ETC."]:
		s = s.replace(" " + ab + " ", " " + ab.replace(".", "") + " ")
	s = s.replace(". ", " STOP ").replace("! ", " STOP ").replace("? ", " STOP ")
	s = s.strip_edges()
	while s.ends_with(".") or s.ends_with("!") or s.ends_with("?") or s.ends_with(","):
		s = s.left(s.length() - 1).strip_edges()
	while s.contains("  "):
		s = s.replace("  ", " ")
	while s.contains("STOP STOP"):
		s = s.replace("STOP STOP", "STOP")
	if s.ends_with(" STOP") or s == "STOP":
		return s
	return s + " STOP"


## Body text for headlines and notices in this era's voice.
static func voice(text: String) -> String:
	return telegram(text) if get_b("telegram") else text
