class_name SaveManager
extends RefCounted

## Campaign saves remain ordinary JSON. The first line contains a compact directory entry,
## so listing a shelf of long campaigns never parses all their playback maps.
const SAVE_VERSION: int = 3
const MIN_SUPPORTED_VERSION: int = 1
const HEADER: String = "{\"summary\":"
const MAX_PAYLOAD: int = 128 << 20
static var _recovered: Dictionary = {}


static func save_campaign(path: String, sim_state: SimState, ui_state: Dictionary = {}) -> Dictionary:
	var story: Dictionary = sim_state.flavor.get("story", {})
	var world: Dictionary = sim_state.flavor.get("archive", {})
	var saved_at: float = Time.get_unix_time_from_system()
	var summary := {
		"strain_name": sim_state.strain_name, "archetype_id": sim_state.archetype_id,
		"difficulty_id": sim_state.difficulty_id, "day": sim_state.get_day(),
		"regions_reached": sim_state.regions_reached, "research_progress": snappedf(sim_state.research_progress, 0.1),
		"status": sim_state.status, "era_id": sim_state.era_id, "start_year": sim_state.start_year,
		"origin": sim_state.starting_region_id, "score": sim_state.final_score,
		"tutorial": sim_state.is_tutorial, "seed": sim_state.initial_seed, "saved_at": saved_at,
		"story": str(story.get("title", "")), "ending": str(story.get("ending", "")),
		"parent": str(world.get("parent", "")), "branch_day": int(world.get("branch_day", -1)),
		"branch_label": str(world.get("branch_label", "")),
	}
	# Long timelines repeat the same atlas hundreds of times. Store them compactly,
	# preserving exact integer ticks, RNG values and floats for playable forks.
	# var_to_bytes and bytes_to_var deliberately exclude object serialization.
	var data := var_to_bytes(sim_state.to_dict())
	if data.is_empty() or data.size() > MAX_PAYLOAD:
		return {"ok": false, "error": "This campaign exceeds the supported save size."}
	var packed := data.compress(FileAccess.COMPRESSION_ZSTD)
	if packed.is_empty():
		return {"ok": false, "error": "Could not pack this campaign."}
	var body := {
		"save_version": SAVE_VERSION, "saved_at_unix": int(saved_at),
		"ui_state": ui_state, "size": data.size(), "world_zstd": Marshalls.raw_to_base64(packed),
	}
	var json := HEADER + JSON.stringify(summary) + ",\n" + JSON.stringify(body, "", false, true).substr(1)
	return write_checked(path, json)


## The previous generation stays readable even if the process exits between renames.
## A failed write must never truncate a good run or allow Save and Quit to leave the map.
static func write_checked(path: String, content: String) -> Dictionary:
	var target := ProjectSettings.globalize_path(path)
	var dir_error := DirAccess.make_dir_recursive_absolute(target.get_base_dir())
	if dir_error != OK:
		return {"ok": false, "error": "Cannot create the save folder. " + error_string(dir_error)}
	var temp := target + ".writing"
	var backup := target + ".bak"
	var f := FileAccess.open(temp, FileAccess.WRITE)
	if f == null:
		return {"ok": false, "error": "Cannot open the save file. " + error_string(FileAccess.get_open_error())}
	var written := f.store_string(content)
	f.flush()
	var err := f.get_error()
	f.close()
	if not written or err != OK or FileAccess.get_file_as_string(temp) != content:
		DirAccess.remove_absolute(temp)
		return {"ok": false, "error": "Could not verify the save. Check available disk space."}
	var previous := target + ".damaged" if _recovered.has(target) else backup
	if FileAccess.file_exists(target):
		err = DirAccess.rename_absolute(target, previous)
		if err != OK:
			DirAccess.remove_absolute(temp)
			return {"ok": false, "error": "Cannot rotate the previous save. " + error_string(err)}
	err = DirAccess.rename_absolute(temp, target)
	if err != OK:
		if FileAccess.file_exists(previous):
			DirAccess.rename_absolute(previous, target)
		return {"ok": false, "error": "Could not install the new save. " + error_string(err)}
	_recovered.erase(target)
	return {"ok": true, "path": path}


static func read_json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(path)) != OK or not (parser.data is Dictionary):
		return {}
	return parser.data


static func load_campaign(path: String) -> Dictionary:
	var doc := read_json(path)
	var res := _decode(doc)
	if int(doc.get("save_version", 0)) > SAVE_VERSION:
		return res # Never silently overwrite a newer game's save with an older backup.
	if not res.ok and FileAccess.file_exists(path + ".bak"):
		var fallback := _decode(read_json(path + ".bak"))
		if fallback.ok:
			_recovered[ProjectSettings.globalize_path(path)] = true
			fallback["recovered"] = true
			return fallback
	return res


static func _decode(d: Dictionary) -> Dictionary:
	if d.is_empty():
		return {"ok": false, "error": "The save is missing or unreadable."}
	var ver := int(d.get("save_version", 0))
	if ver < MIN_SUPPORTED_VERSION or ver > SAVE_VERSION:
		return {"ok": false, "error": "Unsupported save version: %d" % ver}
	var raw: Dictionary
	if ver == 3:
		var expected := int(d.get("size", 0))
		if expected < 4 or expected > MAX_PAYLOAD or not d.get("world_zstd") is String:
			return {"ok": false, "error": "Invalid packed world."}
		var packed := Marshalls.base64_to_raw(d.world_zstd)
		if packed.is_empty():
			return {"ok": false, "error": "Missing packed world."}
		var unpacked := packed.decompress(expected, FileAccess.COMPRESSION_ZSTD)
		if unpacked.size() != expected:
			return {"ok": false, "error": "Truncated world data."}
		var decoded: Variant = bytes_to_var(unpacked)
		if not decoded is Dictionary:
			return {"ok": false, "error": "Invalid world contents."}
		raw = decoded
	else:
		if not d.get("sim_state") is Dictionary:
			return {"ok": false, "error": "Missing simulation payload."}
		raw = d.sim_state
	if not raw.get("regions") is Dictionary or raw.regions.is_empty() or not raw.has("tick"):
		return {"ok": false, "error": "The world data is incomplete."}
	for key in ["event_log", "action_log", "snapshots", "modifier_ids", "arrivals", "collectibles", "research_milestones_hit", "research_top_contributors", "unlocked_combos"]:
		if not raw.get(key, []) is Array:
			return {"ok": false, "error": "Invalid campaign history."}
	for key in ["flavor", "owned_upgrades", "stats", "active_world_event", "milestones_triggered"]:
		if not raw.get(key, {}) is Dictionary:
			return {"ok": false, "error": "Invalid campaign data."}
	return {
		"ok": true, "sim_state": SimState.from_dict(raw),
		"ui_state": d.get("ui_state", {}) if d.get("ui_state") is Dictionary else {},
		"summary": d.get("summary", {}) if d.get("summary") is Dictionary else {},
	}


static func read_summary(path: String) -> Dictionary:
	for file in [path, path + ".bak"]:
		if not FileAccess.file_exists(file):
			continue
		var f := FileAccess.open(file, FileAccess.READ)
		if f == null:
			continue
		var first := f.get_line()
		# A truncated payload may still have an intact header. Verify the closing
		# brace before presenting a completed game whose surviving copy is ongoing.
		var split_file := first.begins_with(HEADER) and first.ends_with(",")
		if split_file:
			f.seek_end(-mini(32, f.get_length()))
			if not f.get_buffer(32).get_string_from_ascii().strip_edges().ends_with("}"):
				f.close()
				continue
		f.close()
		var d: Dictionary
		if split_file:
			var parsed := JSON.new()
			if parsed.parse(first.trim_suffix(",") + "}") != OK or not parsed.data is Dictionary:
				continue
			d = parsed.data
		else:
			d = read_json(file)  # v1 and v2 single-line saves
		var summary: Dictionary = d.summary if d.get("summary") is Dictionary else {}
		if d.get("sim_state") is Dictionary:
			var legacy: Dictionary = d.sim_state
			for key in ["status", "strain_name", "start_year", "archetype_id", "regions_reached", "research_progress"]:
				if legacy.has(key) and not summary.has(key):
					summary[key] = legacy[key]
			summary["day"] = int(legacy.get("tick", 0) / 6)
			summary["score"] = int(legacy.get("final_score", 0))
			summary["tutorial"] = bool(legacy.get("is_tutorial", false))
		if summary.is_empty():
			continue
		if not summary.has("saved_at"):
			summary["saved_at"] = d.get("saved_at_unix", FileAccess.get_modified_time(file))
		summary["recovered"] = file != path
		return summary
	return {}
