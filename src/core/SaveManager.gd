class_name SaveManager
extends RefCounted

## Campaign envelope, state and profile versions advance independently.
const Store := preload("res://src/core/GenerationStore.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const SAVE_VERSION := 4
const PROFILE_VERSION := 2
const MIN_SUPPORTED_VERSION := 1
const HEADER := "{\"summary\":"
const MAX_PAYLOAD := 128 << 20
const MAX_FILE := 2 * MAX_PAYLOAD
const MAX_PROFILE := 8 << 20
const SEAL := "\"integrity\":\""
static var _catalogue: Dictionary = {}
static var _defaults: Dictionary = {}


static func _summary(st: Variant, saved_at: float) -> Dictionary:
	var story: Dictionary = {} if st.flavor.get("desks_archived",false) else st.flavor.get("story", {})
	var world: Dictionary = st.flavor.get("archive", {})
	return {
		"strain_name": st.strain_name, "archetype_id": st.archetype_id,
		"difficulty_id": st.difficulty_id, "day": int(st.tick / 6),
		"regions_reached": st.regions_reached, "research_progress": snappedf(st.research_progress, 0.1),
		"status": st.status, "era_id": st.era_id, "start_year": st.start_year,
		"origin": st.starting_region_id, "score": st.final_score,
		"tutorial": st.is_tutorial, "seed": st.initial_seed, "saved_at": saved_at,
		"story": str(story.get("title", "")), "ending": str(story.get("ending", "")),
		"parent": str(world.get("parent", "")), "branch_day": int(world.get("branch_day", -1)),
		"branch_label": str(world.get("branch_label", "")), "label": str(world.get("label", "")),
	}


static func save_campaign(path: String, sim_state: SimState, ui_state: Dictionary = {}, preserve_time: float = -1.0) -> Dictionary:
	var current := inspect_campaign(path)
	if not current.ok and current.state != "missing":
		return current
	var saved_at := preserve_time if preserve_time >= 0.0 else Time.get_unix_time_from_system()
	# Packed Variant preserves integer seeds and floating-point playback data.
	# Object serialization and object decoding remain disabled.
	var raw := sim_state.to_dict()
	var valid := _validate(raw)
	if not valid.ok:
		return valid
	var data := var_to_bytes(raw)
	if data.is_empty() or data.size() > MAX_PAYLOAD:
		return {"ok": false, "error": "This campaign exceeds the supported save size."}
	var packed := data.compress(FileAccess.COMPRESSION_ZSTD)
	if packed.is_empty() or packed.decompress(data.size(), FileAccess.COMPRESSION_ZSTD) != data:
		return {"ok": false, "error": "Could not pack this campaign."}
	var generation := int(current.get("generation", 0)) + 1
	var summary := _summary(sim_state, saved_at)
	# A rename or validated repair advances the file generation but does
	# not create a second play session. Retain that distinction on disk.
	summary["play_generation"] = generation
	if preserve_time >= 0.0:
		summary.play_generation = int(current.get("summary",{}).get("play_generation",generation-1))
	var body := {
		"save_version": SAVE_VERSION, "generation": generation, "saved_at_unix": int(saved_at),
		"ui_state": ui_state, "size": data.size(), "world_zstd": Marshalls.raw_to_base64(packed),
	}
	# Bind both lines to the exact same generation. Do not reserialize loaded
	# numeric text to reconstruct the checksum.
	var index := summary.duplicate()
	index["seed"] = str(sim_state.initial_seed)
	index["generation"] = generation
	index["world_schema"] = SimState.SAVE_SCHEMA_VERSION
	index["record_version"] = Record.VERSION
	var first := HEADER + JSON.stringify(index, "", true, true) + ",\n"
	var last := JSON.stringify(body, "", false, true).substr(1)
	var content := first + SEAL + (first + last).sha256_text() + "\"," + last
	var result := Store.commit(path, content, current, _read_campaign.bind(true))
	if result.ok:
		var target := ProjectSettings.globalize_path(path)
		_catalogue[target] = {"digest": content.sha256_text(), "result": {
			"ok": true, "summary": summary, "generation": generation}}
		result["generation"] = generation
	return result


## For unversioned supporting documents. Player data uses the typed writers.
static func write_checked(path: String, content: String) -> Dictionary:
	var state := "clean" if FileAccess.file_exists(path) else "missing"
	return Store.commit(path, content, {"state": state}, Callable())


static func _read(path: String, limit: int) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {"ok": false, "state": "blocked", "error": "Cannot read this file. " + error_string(FileAccess.get_open_error())}
	if f.get_length() > limit:
		return {"ok": false, "error": "File exceeds the supported save size."}
	var text := f.get_as_text()
	f.close()
	var parser := JSON.new()
	if parser.parse(text) != OK or not parser.data is Dictionary:
		return {"ok": false, "error": "The saved copy is incomplete or unreadable."}
	return {"ok": true, "data": parser.data, "text": text}


static func read_json(path: String) -> Dictionary:
	return _read(path, MAX_FILE).get("data", {}) if FileAccess.file_exists(path) else {}


static func _number(value: Variant) -> bool:
	return typeof(value) in [TYPE_INT, TYPE_FLOAT] and is_finite(float(value))


static func _version(value: Variant) -> int:
	if not _number(value) or value < 0 or value > 2147483647 or int(value) != value:
		return -1
	return int(value)


## The v4 seal covers the exact directory entry and packed world. Verify it
## before accepting the index. Legacy generations still require a full decode.
static func _sealed_index(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() > MAX_FILE:
		return {}
	var first := file.get_line()
	if not first.begins_with(HEADER) or not first.ends_with(","):
		return {}
	var prefix := file.get_buffer(SEAL.length()).get_string_from_ascii()
	if prefix != SEAL:
		return {}
	var digest := file.get_buffer(64).get_string_from_ascii()
	if file.get_buffer(2).get_string_from_ascii() != "\",":
		return {}
	var body := file.get_buffer(file.get_length() - file.get_position()).get_string_from_utf8()
	if not body.begins_with("\"save_version\":4,") or (first + "\n" + body).sha256_text() != digest:
		return {}
	var json := JSON.new()
	if json.parse(first.trim_suffix(",") + "}") != OK or not json.data is Dictionary or not json.data.get("summary") is Dictionary:
		return {}
	var row: Dictionary = json.data.summary
	if row.get("world_schema") != SimState.SAVE_SCHEMA_VERSION or row.get("record_version") != Record.VERSION:
		return {}
	if not row.get("seed") is String or not row.seed.is_valid_int() or not _number(row.get("saved_at")):
		return {}
	var generation := _version(row.get("generation"))
	if generation < 1 or not row.get("status") is String:
		return {}
	row.seed = int(row.seed)
	row.erase("generation")
	row.erase("world_schema")
	row.erase("record_version")
	return {"ok": true, "summary": row, "generation": generation}


static func _read_campaign(path: String, preview: bool = false, receipt: bool = false) -> Dictionary:
	if preview:
		var compact := _sealed_index(path)
		if not compact.is_empty():
			return compact
	var input := _read(path, MAX_FILE)
	if not input.ok:
		return input
	var d: Dictionary = input.data
	var ver := _version(d.get("save_version"))
	if ver == SAVE_VERSION:
		var raw: String = input.text
		var split := raw.find("\n" + SEAL)
		var digest: Variant = d.get("integrity")
		var start := split + 1 + SEAL.length()
		if split < 0 or not digest is String or digest.length() != 64 or raw.substr(start, 66) != digest + "\",":
			return {"ok": false, "error": "The save is missing its integrity check."}
		if (raw.left(split + 1) + raw.substr(start + 66)).sha256_text() != digest:
			return {"ok": false, "error": "The world or its catalogue entry has changed on disk."}
	var result := _decode(d, preview, receipt)
	if receipt and result.ok:
		result["digest"] = input.text.sha256_text()
	if result.ok:
		var stamp: Variant = result.summary.get("saved_at", d.get("saved_at_unix", FileAccess.get_modified_time(path)))
		var saved_at := float(stamp) if _number(stamp) else float(FileAccess.get_modified_time(path))
		result.summary = _summary(result.sim_state, saved_at)
		result["generation"] = maxi(0, _version(d.get("generation", 0)))
	return result


static func _preview(path: String) -> Dictionary:
	# Time and length alone miss same-size edits in the same second.
	var target := ProjectSettings.globalize_path(path)
	var digest := FileAccess.get_sha256(path)
	var prior: Dictionary = _catalogue.get(target, {})
	if digest != "" and prior.get("digest") == digest:
		return prior.result.duplicate(true)
	var result := _read_campaign(path, true)
	result.erase("sim_state")
	result.erase("ui_state")
	if result.ok:
		_catalogue[target] = {"digest": digest, "result": result.duplicate(true)}
	return result


static func inspect_campaign(path: String) -> Dictionary:
	return Store.inspect(path, _preview)


static func load_campaign(path: String) -> Dictionary:
	return Store.inspect(path, _read_campaign)


static func read_summary(path: String) -> Dictionary:
	var result := inspect_campaign(path)
	if not result.ok:
		return {}
	var summary: Dictionary = result.summary
	summary["recovered"] = result.recovered
	return summary


## The returns desk accepts only a primary file. It must never pick up
## a staged write or quietly attribute a recording to an older backup.
## Check the whole envelope and payload, bypassing the shared menu cache.
static func read_receipt(path: String) -> Dictionary:
	return _read_campaign(path, false, true)


static func _decode(d: Dictionary, preview: bool = false, receipt: bool = false) -> Dictionary:
	var ver := _version(d.get("save_version"))
	if ver < MIN_SUPPORTED_VERSION or ver > SAVE_VERSION:
		return {"ok": false, "state": "future" if ver > SAVE_VERSION else "damaged",
			"error": "Unsupported save version: %d" % ver}
	var raw: Dictionary
	if ver >= 3:
		var expected := _version(d.get("size"))
		if expected < 4 or expected > MAX_PAYLOAD or not d.get("world_zstd") is String:
			return {"ok": false, "error": "Invalid packed world."}
		var encoded: String = d.world_zstd
		if encoded.length() < 8 or encoded.length() % 4 != 0:
			return {"ok": false, "error": "Missing packed world."}
		var packed := Marshalls.base64_to_raw(encoded)
		if packed.size() < 4 or packed.decode_u32(0) != 0xfd2fb528:
			return {"ok": false, "error": "Invalid world compression."}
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
	var validation := _validate(raw, SimState.new().to_dict() if receipt else {})
	if not validation.ok:
		return validation
	var state: Variant
	if receipt:
		# Don't rebuild the journal or retain a simulation on the UI thread.
		# Only the legacy fallback needs the action log and owned upgrades.
		if raw.get("is_tutorial", false) or raw.get("status", "ongoing") == "ongoing":
			return {"ok": false}
		var subset := {}
		for k in ["flavor", "strain_name", "status", "era_id", "start_year", "tick", "civic", "owned_upgrades", "action_log"]:
			if raw.has(k):
				subset[k] = raw[k]
		state = SimState.from_dict(subset)
	elif preview and ver >= 3 and raw.has_all(["flavor", "strain_name", "archetype_id", "difficulty_id",
		"regions_reached", "research_progress", "status", "era_id", "start_year", "starting_region_id",
		"final_score", "is_tutorial", "initial_seed"]):
		state = raw
	else:
		state = SimState.from_dict(raw)
		Record.restore(state)
	return {
		"ok": true, "sim_state": state,
		"ui_state": d.get("ui_state", {}) if d.get("ui_state") is Dictionary else {},
		"summary": d.get("summary", {}) if d.get("summary") is Dictionary else {},
	}


static func _validate(raw: Dictionary, defaults: Dictionary = {}) -> Dictionary:
	var schema := _version(raw.get("schema_version", 1))
	if schema > SimState.SAVE_SCHEMA_VERSION:
		return {"ok": false, "state": "future", "error": "Unsupported world version: %d" % schema}
	if schema < 1 or not raw.get("regions") is Dictionary or raw.regions.is_empty() or _version(raw.get("tick")) < 0:
		return {"ok": false, "error": "The world data is incomplete."}
	if defaults.is_empty():
		if _defaults.is_empty():
			_defaults = SimState.new().to_dict()
		defaults = _defaults
	for key in raw:
		if not defaults.has(key):
			continue
		var expected := typeof(defaults[key])
		if expected in [TYPE_INT, TYPE_FLOAT]:
			if not _number(raw[key]):
				return {"ok": false, "error": "Invalid numeric campaign value."}
		elif typeof(raw[key]) != expected:
			return {"ok": false, "error": "Invalid campaign field."}
	if raw.get("status", "ongoing") not in ["ongoing", "victory", "defeat_burnout", "defeat_countermeasure"]:
		return {"ok": false, "error": "Unknown campaign status."}
	for region in raw.regions.values():
		if not region is Dictionary:
			return {"ok": false, "error": "Invalid region data."}
	for key in ["event_log", "action_log", "snapshots", "modifier_ids", "arrivals", "collectibles", "research_milestones_hit", "research_top_contributors", "unlocked_combos"]:
		if not raw.get(key, []) is Array:
			return {"ok": false, "error": "Invalid campaign history."}
	for key in ["flavor", "owned_upgrades", "stats", "active_world_event", "milestones_triggered", "record"]:
		if not raw.get(key, {}) is Dictionary:
			return {"ok": false, "error": "Invalid campaign data."}
	var flavor: Dictionary = raw.get("flavor", {})
	for key in ["archive", "story", "footage", "ev_tapes", "history_seen", "airwaves"]:
		if not flavor.get(key, {}) is Dictionary:
			return {"ok": false, "error": "Invalid campaign archive."}
	if flavor.has("airwaves") and not SimEngine.RegionalPress.valid(flavor.airwaves):
		return {"ok": false, "error": "Invalid regional broadcast log."}
	var archive: Dictionary = flavor.get("archive", {})
	var story: Dictionary = flavor.get("story", {})
	for rows in [raw.get("event_log", []), raw.get("snapshots", []), raw.get("action_log", []),
			archive.get("bookmarks", []), archive.get("reports", []), story.get("history", [])]:
		if not rows is Array:
			return {"ok": false, "error": "Invalid history list."}
		for item in rows:
			if not item is Dictionary:
				return {"ok": false, "error": "Invalid history entry."}
	if not archive.get("config", {}) is Dictionary:
		return {"ok": false, "error": "Invalid campaign setup."}
	for clip in flavor.get("footage", {}).values():
		if not clip is Dictionary:
			return {"ok": false, "error": "Invalid footage reference."}
	var record := Record.validate(raw.get("record", {}))
	if not record.ok:
		return record
	if raw.has("civic"):
		var office := Civic.validate(raw.civic, raw.get("record", {}).get("events", []).size())
		if not office.ok:
			return office
	if not story.get("pending", {}) is Dictionary or not story.get("script", {}) is Dictionary:
		return {"ok": false, "error": "Invalid campaign chapter."}
	return {"ok": true}


static func _profile(path: String) -> Dictionary:
	var input := _read(path, MAX_PROFILE)
	if not input.ok:
		return input
	var d: Dictionary = input.data
	var schema := _version(d.get("schema_version", 1))
	if schema > PROFILE_VERSION:
		return {"ok": false, "state": "future", "error": "Unsupported profile version: %d" % schema}
	if schema < 1 or (not d.has("settings") and not d.has("career")):
		return {"ok": false, "error": "This profile has no settings or career."}
	if not d.get("settings", {}) is Dictionary or not d.get("career", {}) is Dictionary:
		return {"ok": false, "error": "Invalid profile data."}
	var settings: Dictionary = d.get("settings", {})
	for key in ["monitor", "max_fps", "bloom_strength", "map_brightness", "master_volume", "music_volume",
			"sfx_volume", "voice_volume", "ambience_volume", "label_scale", "camera_pan_speed", "zoom_speed", "ui_scale", "cursor_speed"]:
		if settings.has(key) and not _number(settings[key]):
			return {"ok": false, "error": "Invalid numeric profile setting."}
	var career: Dictionary = d.get("career", {})
	for key in ["played_by_era", "victories_by_era", "victories_by_archetype", "victories_by_difficulty",
		"best_records", "feats", "story_endings", "tapes_seen", "tape_dates", "viewing_shelf", "receipts"]:
		if not career.get(key, {}) is Dictionary:
			return {"ok": false, "error": "Invalid career record."}
	for key in ["community_codes", "unlocked_modifiers"]:
		if not career.get(key, []) is Array:
			return {"ok": false, "error": "Invalid career collection."}
	for key in ["victories", "defeats", "campaigns_started", "campaigns_completed", "best_score", "max_regions_reached", "total_mp_collected"]:
		if not _number(career.get(key, 0)):
			return {"ok": false, "error": "Invalid career total."}
	return {"ok": true, "document": d, "generation": maxi(0, _version(d.get("generation", 0)))}


static func load_profile(path: String) -> Dictionary:
	return Store.inspect(path, _profile)


static func save_profile(path: String, document: Dictionary) -> Dictionary:
	var current := load_profile(path)
	if not current.ok and current.state != "missing":
		return current
	var output: Dictionary = current.get("document", {}).duplicate(true)
	output.merge(document, true)
	output["schema_version"] = PROFILE_VERSION
	output["generation"] = int(current.get("generation", 0)) + 1
	return Store.commit(path, JSON.stringify(output, "\t"), current, _profile)
