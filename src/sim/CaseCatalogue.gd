extends RefCounted

## Menu, challenge import and simulation share a list of stable case identities.
## Descriptors are literal, safe to show before the first filing. An unopened
## case never exposes its choices, ending labels or witness statements here.
const PATH := "res://data/events/cases/catalogue.json"
const ACCENT := {"modern": Color("a2d7c6"), "e2019": Color("78ccff"), "e1919": Color("f3b961")}
const WARDS := ["key", "reply", "badge"]
static var _catalogue: Dictionary = {}


static func _source() -> Dictionary:
	if _catalogue.is_empty():
		var rows: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if rows is Dictionary:
			_catalogue = rows
	return _catalogue


static func listing(id: String, career: Dictionary = {}) -> Dictionary:
	var base: Dictionary = _source().get(id, {})
	if base.is_empty():
		return {}
	var row := base.duplicate(true)
	var seen: Dictionary = career.get("story_endings", {})
	var found := 0
	for key in seen:
		if str(key).begins_with(id + "/") and not str(key).ends_with("/cut"):
			found += 1
	if id == "night_shift_alt":
		var carry := str(career.get("tape02", "key"))
		row.cfg["tape02"] = carry if carry in WARDS else "key"
	row["accent"] = ACCENT[row.era]
	row["story_banner"] = "%s    /    %s" % [str(row.witness).to_upper(), str(row.item).to_upper()]
	row["discovered"] = found
	row["endings"] = 4
	row["historical"] = id.begins_with("hist_")
	return row


static func originals(career: Dictionary = {}) -> Array:
	var rows := []
	for id in _source():
		if str(id).begins_with("hist_"):
			continue
		if id == "night_shift_alt" and not career.get("story_endings", {}).has("night_shift/original"):
			continue
		rows.append(listing(id, career))
	return rows


static func history(career: Dictionary = {}) -> Array:
	var rows := []
	for id in _source():
		if str(id).begins_with("hist_"):
			rows.append(listing(id, career))
	return rows

