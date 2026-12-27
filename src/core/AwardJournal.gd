extends RefCounted

## A world and its profile are separate atomic files. An intent is local to
## this save directory, so importing someone else's archive never earns credit.
static func key(st: SimState) -> String:
	var id: String = st.flavor.archive.id
	if id == "autosave":
		# Several older campaigns may pass through the legacy singleton slot.
		var origin := [st.campaign_id, str(st.initial_seed), st.start_year, st.starting_region_id, st.strain_name]
		return "legacy_" + JSON.stringify(origin).sha256_text().left(24)
	return id


static func _path(folder: String, id: String) -> String:
	return folder.path_join("awards").path_join(id + ".json")


static func stage(folder: String, st: SimState) -> Dictionary:
	var id := key(st)
	if not id.is_valid_ascii_identifier():
		return {"ok": false, "error": "Invalid campaign identity."}
	var payload := {"token": id, "slot": st.flavor.archive.id, "end": st.end_tick, "status": st.status}
	var path := _path(folder, id)
	if SaveManager.read_json(path) == payload:
		return {"ok": true}
	return SaveManager.write_checked(path, JSON.stringify(payload))


static func pending(folder: String) -> Array:
	var dir := folder.path_join("awards")
	var intents := []
	if not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(dir)):
		return intents
	for file in DirAccess.get_files_at(dir):
		if not file.ends_with(".json") or not file.get_basename().is_valid_ascii_identifier():
			continue
		var entry := SaveManager.read_json(dir.path_join(file))
		if entry.get("token") == file.get_basename() and entry.get("slot") is String:
			intents.append(entry)
	return intents


static func clear(folder: String, id: String) -> void:
	if not id.is_valid_ascii_identifier():
		return
	var path := ProjectSettings.globalize_path(_path(folder, id))
	for suffix in [".bak", ""]:
		if FileAccess.file_exists(path + suffix):
			DirAccess.remove_absolute(path + suffix)

