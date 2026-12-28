extends RefCounted
## Archive preferences, saved frame positions and personal collection.
## Story findings belong to the host case. Only a numeric timestamp
## survives here, never the host's investigation text or unseen titles.
const Bench := preload("res://src/ui/TapeBench.gd")


static func _shelf() -> Dictionary:
	return GameState.career.get("viewing_shelf",{})


static func _store(data: Dictionary) -> void:
	GameState.career["viewing_shelf"] = data
	GameState.save_profile()


static func get_pref(key: String, fallback: Variant = null) -> Variant:
	return _shelf().get(key,fallback)


static func set_pref(key: String, value: Variant) -> void:
	var shelf := _shelf()
	if shelf.get(key) == value:
		return
	shelf[key] = value
	_store(shelf)


# Desk props share the ordinary Effects control. Nothing from either
# machine should intrude on a silent inspection.
static func desk(cue:String) -> void:
	if bool(get_pref("muted",false)):return
	if cue in ["spool","deck"] and not GameState.settings.get("tape_sound",true):return
	AudioManager.play_sfx("desk_"+cue,.08 if cue=="fold" else .026)


static func seen(source: Dictionary) -> bool:
	return bool(GameState.career.get("tapes_seen",{}).get(Bench.archive_key(source),false))


static func pinned(source: Dictionary) -> bool:
	return seen(source) and _shelf().get("pinned",{}).has(Bench.archive_key(source))


static func toggle_pin(source: Dictionary) -> bool:
	if not seen(source):
		return false
	var shelf := _shelf()
	var pins: Dictionary = shelf.get("pinned",{})
	var key := Bench.archive_key(source)
	if pins.has(key):
		pins.erase(key)
	else:
		pins[key]=true
	shelf["pinned"]=pins
	_store(shelf)
	return pins.has(key)


static func marks(source: Dictionary) -> Array:
	if not seen(source):
		return []
	return _shelf().get("marks",{}).get(Bench.archive_key(source),[]).duplicate()


static func set_mark(source: Dictionary, seconds: float, add: bool) -> void:
	if not seen(source):
		return
	var shelf := _shelf()
	var records: Dictionary = shelf.get("marks",{})
	var key := Bench.archive_key(source)
	var times := marks(source)
	var frame := snappedf(seconds,.00001)
	for old in times.duplicate():
		if absf(float(old)-frame)<.010:
			times.erase(old)
	if add:
		times.append(frame)
		while times.size()>48:
			times.pop_front()
	if times.is_empty():
		records.erase(key)
	else:
		records[key]=times
	shelf["marks"]=records
	_store(shelf)

