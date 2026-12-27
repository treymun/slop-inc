extends SceneTree

## Run with godot --headless --path . --script tests/test_world_library.gd
## Uses a unique scratch shelf, never reads or modifies the player's campaign slots.
const Library := preload("res://src/core/WorldLibrary.gd")
var _failed := false


func _check(value: bool, label: String) -> void:
	if not value:
		_failed = true
		push_error(label)


func _new_world(tutorial: bool = false) -> SimState:
	var s := SimState.new()
	s.strain_name = "Station 14"
	s.era_id = "e1919"
	s.start_year = 1919
	s.initial_seed = 21005
	s.starting_region_id = "deu"
	s.is_tutorial = tutorial
	s.regions = {"deu": {"id": "deu", "pop": 100, "history_active": [0, 1]}}
	s.event_log = [{"title": "THE WIRE", "text": "Berlin, midnight.", "day": 0, "tick": 0, "kind": "letter"}]
	s.flavor = {"story": {"id": "night_shift", "title": "Night Shift", "history": []}}
	s.snapshots = [{"day": 0, "tick": 0}]
	return s


func _initialize() -> void:
	var scratch := "user://tests/worlds_%d_%d" % [Time.get_ticks_usec(), randi()]
	var lib := Library.new(scratch)
	var first := _new_world()
	first.initial_seed = 9007199254741007
	_check(lib.start_run(first, {"story_id": "night_shift"}).ok, "Start campaign")
	var first_id: String = first.flavor.archive.id
	_check(lib.start_run(_new_world(true), {}).ok, "Tutorial has its own slot")
	_check(lib.start_run(_new_world(), {}).ok, "Same seed can start another campaign")
	_check(lib.list_runs(false).size() == 3, "Independent slots")
	var path := lib._slot_path(first_id)
	first.tick = 210
	first.rng_state = 4762
	first.mp = 117
	first.regions.deu.history_active.append(3)
	first.action_log = [{"tick": 200, "action": "evolve", "node_id": "ab_test"}]
	_check(lib.checkpoint(first, "Before the last train").ok, "Record chapter")
	_check(lib.checkpoint(first, "Before the last train").skipped, "No duplicate chapters")
	first.flavor.story.pending = {"id": "another_stop"}
	_check(lib.checkpoint(first, "Before the last train").ok and first.flavor.archive.bookmarks.size() == 2, "Same title and tick can point to a different decision")
	first.flavor.story.pending.clear()
	var bookmark: Dictionary = first.flavor.archive.bookmarks[0]
	first.tick = 330
	first.flavor.story.history.append({"kind": "decision", "tick": 214, "day": 35, "choice": "Keep the station open", "title": "Night train", "text": "A train leaves."})
	first.snapshots.append({"day": 55, "tick": 330})
	first.event_log.clear()
	first.mp = 1
	first.rng_state = 9999
	_check(lib.save_run(first, {"map_mode": 3}).ok, "Update slot")
	var opened := lib.open_run(first_id)
	_check(opened.ok and int(opened.ui_state.map_mode) == 3 and opened.sim_state.tick == 330, "Resume UI and game")
	_check(opened.sim_state.initial_seed == first.initial_seed, "Exact integer world identity")
	_check(lib.recap(opened.sim_state).size() == 2, "Recap retains news outside HUD buffer and story choices")
	var kinds := ["ambient", "advert", "response", "economy", "world_event", "world"]
	for index in 600:
		lib.note_news(first, {"kind": kinds[index % kinds.size()], "title": "Extra edition %d" % index, "tick": index})
	first.status = "victory"
	_check(lib.save_run(first).ok, "Finish world")
	_check(lib.list_runs(false).size() == 2 and lib.list_runs(true).size() == 1, "Only this slot changed")
	var archived := lib.latest_world()
	_check(archived.status == "victory" and archived.snapshots.size() == 2, "Replay archive")
	_check(lib.reports_for(archived).size() == 602, "Preserve every kind of news after the HUD rolls over")
	var retry := lib.retry_config(archived)
	_check(int(retry.seed) == first.initial_seed and retry.era == "e1919" and retry.story_id == "night_shift" and retry._retry == first_id, "Retry same world")
	var forked := lib.branch(archived, archived.flavor.archive.bookmarks[0])
	_check(forked.ok, "Load real checkpoint")
	var fork: SimState = forked.sim_state
	_check(fork.mp == 117 and fork.rng_state == 4762 and fork.tick == 210 and fork.action_log.size() == 1, "Resources, actions and day restored")
	_check(fork.flavor.story.history.is_empty() and fork.flavor.archive.parent == first_id, "Story rewound")
	_check(fork.flavor.archive.id != first_id and lib.open_run(first_id).sim_state.status == "victory", "Source preserved")
	_check(lib.list_runs(false).size() == 3, "New branch slot")
	var legacy := _new_world()
	var legacy_payload := {"save_version": 1, "sim_state": legacy.to_dict(), "summary": {"strain_name": legacy.strain_name, "status": "ongoing"}}
	_check(SaveManager.write_checked(scratch + "/autosave.json", JSON.stringify(legacy_payload)).ok, "Write legacy fixture")
	var v1 := lib.open_run("autosave")
	_check(v1.ok and v1.sim_state.flavor.archive.id == "autosave" and lib.list_runs(false).size() == 4, "Legacy campaigns kept")
	legacy_payload.save_version = 2
	legacy_payload.ui_state = {"map_mode": 2}
	_check(SaveManager.write_checked(scratch + "/autosave.json", JSON.stringify(legacy_payload)).ok, "Write v2 fixture")
	var v2 := lib.open_run("autosave")
	_check(v2.ok and int(v2.ui_state.map_mode) == 2, "Legacy v2 map preserved")
	_check(lib.save_run(v2.sim_state, v2.ui_state).ok and lib.list_runs(false).size() == 4, "Legacy upgrade keeps original slot")
	var migrated_path := lib._slot_path("autosave")
	var interrupted := ProjectSettings.globalize_path(migrated_path)
	_check(DirAccess.rename_absolute(interrupted, interrupted + ".bak") == OK, "Simulate interrupted rename")
	_check(lib.open_run("autosave").get("recovered", false) and lib.list_runs(false).size() == 4, "Find a prior generation without the primary")
	_check(lib.save_run(v2.sim_state, v2.ui_state).ok, "Restore interrupted save")
	_check(SaveManager.write_checked(migrated_path, JSON.stringify({"save_version": 999})).ok, "Future save fixture")
	_check(not lib.open_run("autosave").ok, "Do not silently downgrade a future save")
	_check(not lib.open_run("../profile").ok, "Reject unsafe identities")
	_check(not SaveManager.write_checked(path + "/invalid.json", "{}").ok, "Signal a failed write")
	_check(lib.open_run(first_id).sim_state.status == "victory", "Failure leaves original intact")
	var damaged := FileAccess.open(path, FileAccess.WRITE)
	damaged.store_string("{")
	damaged.close()
	var fallback := lib.open_run(first_id)
	_check(fallback.ok and fallback.get("recovered", false) and fallback.sim_state.tick == 330, "Last good save fallback")
	_check(lib.save_run(fallback.sim_state).ok and SaveManager.load_campaign(path + ".bak").ok, "Keep original backup when saving after recovery")
	var partial := FileAccess.open(path, FileAccess.READ).get_line()
	var broken := FileAccess.open(path, FileAccess.WRITE)
	broken.store_string(partial + "\n{\"save_version\":3")
	broken.close()
	_check(SaveManager.read_summary(path).get("recovered", false), "Intact header with a torn payload still lists the working copy")
	var legacy_path := scratch.path_join("legacy.json")
	legacy_payload.erase("summary")
	_check(SaveManager.write_checked(legacy_path, JSON.stringify(legacy_payload)).ok and SaveManager.read_summary(legacy_path).get("strain_name") == legacy.strain_name, "Older unindexed saves keep their identity")
	var wire := {"tick": 0, "day": 0, "kind": "world", "text": "The first train", "title": "Daily"}
	legacy.event_log = [wire]
	legacy.flavor.footage = {"ev_research": wire.merged({"tape": "ev_research"}), "ev_lockdown": {"tick": 0, "day": 0, "title": "Daily", "text": "A second train", "tape": "ev_lockdown"}}
	var paired := lib.reports_for(legacy)
	_check(paired.size() == 2 and paired[0].tape == "ev_research" and not wire.has("tape"), "Reattach the right clip without mutating same-day reports")
	_check(not SaveManager._decode({"save_version": 2, "sim_state": {}}).ok, "Reject incomplete saves")
	if not _failed:
		for folder in [scratch + "/worlds", scratch + "/checkpoints", scratch]:
			for name in DirAccess.get_files_at(folder):
				DirAccess.remove_absolute(ProjectSettings.globalize_path(folder.path_join(name)))
			DirAccess.remove_absolute(ProjectSettings.globalize_path(folder))
		print("World library checks passed.")
	quit(1 if _failed else 0)
