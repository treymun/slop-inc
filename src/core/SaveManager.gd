class_name SaveManager
extends RefCounted

## Versioned campaign save/resume persistence with validation and UI metadata preservation.

const SAVE_VERSION: int = 1


static func save_campaign(path: String, sim_state: SimState, ui_state: Dictionary = {}) -> Dictionary:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path.get_base_dir()))
	var payload: Dictionary = {
		"save_version": SAVE_VERSION,
		"saved_at_unix": int(Time.get_unix_time_from_system()),
		"summary": {
			"strain_name": sim_state.strain_name,
			"archetype_id": sim_state.archetype_id,
			"difficulty_id": sim_state.difficulty_id,
			"day": sim_state.get_day(),
			"regions_reached": sim_state.regions_reached,
			"research_progress": snappedf(sim_state.research_progress, 0.1),
			"status": sim_state.status,
		},
		"ui_state": ui_state,
		"sim_state": sim_state.to_dict(),
	}
	var f: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return {"ok": false, "error": "Failed to open save file for writing: " + path}
	f.store_string(JSON.stringify(payload))
	f.close()
	return {"ok": true, "path": path}


static func load_campaign(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"ok": false, "error": "Save file does not exist"}
	var txt: String = FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		return {"ok": false, "error": "Corrupted save file (invalid JSON)"}
	var d: Dictionary = parsed as Dictionary
	var ver: int = int(d.get("save_version", 0))
	if ver != SAVE_VERSION:
		return {"ok": false, "error": "Unsupported save version: %d" % ver}
	if not d.has("sim_state") or typeof(d["sim_state"]) != TYPE_DICTIONARY:
		return {"ok": false, "error": "Missing simulation payload"}
	var sim_state: SimState = SimState.from_dict(d["sim_state"] as Dictionary)
	return {
		"ok": true,
		"sim_state": sim_state,
		"ui_state": d.get("ui_state", {}),
		"summary": d.get("summary", {}),
	}


static func read_summary(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var txt: String = FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		return {}
	return (parsed as Dictionary).get("summary", {})
