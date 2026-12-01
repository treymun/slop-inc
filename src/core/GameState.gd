extends Node

## Global persistent player profile, settings, unlock tracker, and active campaign handoff.

const PROFILE_PATH: String = "user://profile.json"
const AUTOSAVE_PATH: String = "user://saves/autosave.json"

var settings: Dictionary = {
	"master_volume": 0.85,
	"music_volume": 0.65,
	"sfx_volume": 0.85,
	"mute_unfocused": false,
	"reduced_motion": false,
	"high_contrast": false,
	"auto_pause_alerts": false,
	"auto_pause_mutations": false,
	"show_hover_tooltip": true,
	"show_port_badges": true,
	"camera_pan_speed": 1.0,
	"display_mode": "windowed", # "windowed", "borderless", "fullscreen"
	"resolution": "1600x900",   # "1280x720", "1600x900", "1920x1080", "2560x1440"
	"vsync": true,
	"fullscreen": false,
	"ui_scale": 1.0,
}

var career: Dictionary = {
	"campaigns_started": 0,
	"campaigns_completed": 0,
	"victories": 0,
	"defeats": 0,
	"best_score": 0,
	"victories_by_archetype": {"bacteria": 0, "virus": 0, "fungus": 0},
	"victories_by_difficulty": {"casual": 0, "standard": 0, "tactical": 0, "apex": 0},
	"max_regions_reached": 0,
	"total_mp_collected": 0,
	"best_records": {}, # key "<arch>_<diff>" -> {score, rating, days}
	"unlocked_modifiers": ["cat_metabolic", "vec_maritime", "adp_cryophile"],
	"tutorial_completed": false,
}

# Transient handoff for scene transitions
var pending_campaign_config: Dictionary = {}
var pending_loaded_state: SimState = null
var last_completed_state: SimState = null
var newly_unlocked_modifiers: Array[String] = []


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://saves"))
	load_profile()
	apply_settings()


func load_profile() -> void:
	if not FileAccess.file_exists(PROFILE_PATH):
		return
	var txt: String = FileAccess.get_file_as_string(PROFILE_PATH)
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	var d: Dictionary = parsed as Dictionary
	if d.has("settings") and typeof(d["settings"]) == TYPE_DICTIONARY:
		for k in (d["settings"] as Dictionary).keys():
			settings[k] = d["settings"][k]
	if d.has("career") and typeof(d["career"]) == TYPE_DICTIONARY:
		for k in (d["career"] as Dictionary).keys():
			career[k] = d["career"][k]


func save_profile() -> void:
	var payload: Dictionary = {
		"schema_version": 1,
		"settings": settings,
		"career": career,
	}
	var f: FileAccess = FileAccess.open(PROFILE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(payload, "\t"))
		f.close()


func reset_settings_to_defaults() -> void:
	settings = {
		"master_volume": 0.85,
		"music_volume": 0.65,
		"sfx_volume": 0.85,
		"mute_unfocused": false,
		"reduced_motion": false,
		"high_contrast": false,
		"auto_pause_alerts": false,
		"auto_pause_mutations": false,
		"show_hover_tooltip": true,
		"show_port_badges": true,
		"camera_pan_speed": 1.0,
		"display_mode": "windowed",
		"resolution": "1600x900",
		"vsync": true,
		"fullscreen": false,
		"ui_scale": 1.0,
	}
	apply_settings()
	save_profile()


func apply_settings() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var dmode: String = str(settings.get("display_mode", "fullscreen" if bool(settings.get("fullscreen", false)) else "windowed"))
	if dmode == "fullscreen":
		if DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN and DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
	elif dmode == "borderless":
		if DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_WINDOWED:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
		var scr_sz: Vector2i = DisplayServer.screen_get_size()
		DisplayServer.window_set_size(scr_sz)
		DisplayServer.window_set_position(Vector2i.ZERO)
	else:
		if DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_WINDOWED:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)

	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if bool(settings.get("vsync", true)) else DisplayServer.VSYNC_DISABLED)

	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").apply_volumes()


func apply_window_resolution(res_str: String) -> void:
	settings["resolution"] = res_str
	if DisplayServer.get_name() == "headless":
		return
	if str(settings.get("display_mode", "windowed")) != "windowed":
		return
	var parts: PackedStringArray = res_str.split("x")
	if parts.size() == 2 and parts[0].is_valid_int() and parts[1].is_valid_int():
		var w: int = clampi(int(parts[0]), 960, 3840)
		var h: int = clampi(int(parts[1]), 540, 2160)
		var scr: Vector2i = DisplayServer.screen_get_size()
		var target := Vector2i(mini(w, scr.x), mini(h, scr.y))
		DisplayServer.window_set_size(target)
		DisplayServer.window_set_position((scr - target) / 2)


func has_continue_save() -> bool:
	return FileAccess.file_exists(AUTOSAVE_PATH)


func is_modifier_unlocked(mod_id: String) -> bool:
	var list: Array = career.get("unlocked_modifiers", [])
	return list.has(mod_id)


func record_campaign_result(sim_state: SimState) -> Array[String]:
	newly_unlocked_modifiers.clear()
	career["campaigns_completed"] = int(career.get("campaigns_completed", 0)) + 1
	career["max_regions_reached"] = maxi(int(career.get("max_regions_reached", 0)), sim_state.regions_reached)
	career["total_mp_collected"] = int(career.get("total_mp_collected", 0)) + sim_state.total_mp_earned
	career["best_score"] = maxi(int(career.get("best_score", 0)), sim_state.final_score)
	if sim_state.is_tutorial:
		career["tutorial_completed"] = true

	if sim_state.status == "victory":
		career["victories"] = int(career.get("victories", 0)) + 1
		var va: Dictionary = career.get("victories_by_archetype", {})
		va[sim_state.archetype_id] = int(va.get(sim_state.archetype_id, 0)) + 1
		career["victories_by_archetype"] = va
		var vd: Dictionary = career.get("victories_by_difficulty", {})
		vd[sim_state.difficulty_id] = int(vd.get(sim_state.difficulty_id, 0)) + 1
		career["victories_by_difficulty"] = vd

		var key: String = "%s_%s" % [sim_state.archetype_id, sim_state.difficulty_id]
		var recs: Dictionary = career.get("best_records", {})
		var prev: Dictionary = recs.get(key, {})
		if prev.is_empty() or sim_state.final_score > int(prev.get("score", 0)):
			recs[key] = {
				"score": sim_state.final_score,
				"rating": sim_state.final_rating,
				"days": sim_state.get_day(),
			}
			career["best_records"] = recs
	else:
		career["defeats"] = int(career.get("defeats", 0)) + 1

	# Evaluate modifier unlocks
	var sdata: SimData = SimData.get_shared()
	var unlocked: Array = career.get("unlocked_modifiers", [])
	for mod in sdata.modifiers:
		var mid: String = str(mod["id"])
		if unlocked.has(mid):
			continue
		var cond: String = str(mod.get("unlock_condition", ""))
		if _check_unlock(cond):
			unlocked.append(mid)
			newly_unlocked_modifiers.append(mid)
	career["unlocked_modifiers"] = unlocked
	save_profile()
	return newly_unlocked_modifiers


func _check_unlock(cond: String) -> bool:
	var va: Dictionary = career.get("victories_by_archetype", {})
	var vd: Dictionary = career.get("victories_by_difficulty", {})
	match cond:
		"default":
			return true
		"complete_any_1":
			return int(career.get("campaigns_completed", 0)) >= 1
		"win_any_1":
			return int(career.get("victories", 0)) >= 1
		"reach_30_regions":
			return int(career.get("max_regions_reached", 0)) >= 30
		"win_bacteria":
			return int(va.get("bacteria", 0)) >= 1
		"win_virus":
			return int(va.get("virus", 0)) >= 1
		"win_fungus":
			return int(va.get("fungus", 0)) >= 1
		"win_tactical":
			return (int(vd.get("tactical", 0)) + int(vd.get("apex", 0))) >= 1
		"win_all_3":
			return int(va.get("bacteria", 0)) >= 1 and int(va.get("virus", 0)) >= 1 and int(va.get("fungus", 0)) >= 1
		_:
			return false
