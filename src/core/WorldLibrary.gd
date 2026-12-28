extends RefCounted

const Record := preload("res://src/sim/CampaignRecord.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")

## A run owns one named save throughout its life. Its final write turns that same file
## into a replay. Other slots, including the tutorial, never need to be deleted or reused.
## Branches use independent copies of the actual game state, not map playback samples.
var root: String
var last_error: String = ""


func _init(folder: String = "user://saves") -> void:
	root = folder


func _slot_path(id: String) -> String:
	if id == "autosave":
		return root.path_join("autosave.json")
	if not id.is_valid_ascii_identifier() or not (id.begins_with("w_") or id.begins_with("t_")):
		return ""
	return root.path_join("worlds").path_join(id + ".json")


func _new_id(tutorial: bool) -> String:
	var id := ""
	while id == "" or FileAccess.file_exists(_slot_path(id)) or FileAccess.file_exists(_slot_path(id) + ".bak"):
		id = "%s_%d_%08x" % ["t" if tutorial else "w", int(Time.get_unix_time_from_system() * 1000000), randi()]
	return id


func _slot_ids() -> Array:
	var ids := {"autosave": true}
	var folder := root.path_join("worlds")
	if DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(folder)):
		for file in DirAccess.get_files_at(folder):
			var base := file.trim_suffix(".bak").trim_suffix(".writing")
			if base.ends_with(".json") and not _slot_path(base.get_basename()).is_empty():
				ids[base.get_basename()] = true
	return ids.keys()


## The three tabs must agree on the same checked set of generations.
## Read and verify a slot once, even if it belongs to two of those tabs.
func catalogue() -> Dictionary:
	var live := []
	var finished := []
	var problems := []
	for id in _slot_ids():
		var result := SaveManager.inspect_campaign(_slot_path(id))
		if result.ok and result.state != "staged":
			var summary: Dictionary = result.summary.duplicate()
			summary["id"] = id
			summary["recovered"] = result.recovered
			summary["state"] = result.state
			if summary.status == "ongoing":
				live.append(summary)
			else:
				finished.append(summary)
		if result.state in ["clean", "missing"]:
			continue
		var reason: String = result.error
		var actions := ["export"]
		if result.ok:
			reason = "A verified backup is available." if result.state == "backup" else "An interrupted save has a readable staged copy."
			actions.push_front("recover")
		problems.append({"id": id, "state": result.state, "reason": reason, "actions": actions,
			"summary": result.get("summary", {}), "saved_at": result.get("summary", {}).get("saved_at", 0)})
	for group in [live,finished,problems]:
		group.sort_custom(func(a, b): return float(a.saved_at) > float(b.saved_at))
	return {"live":live, "finished":finished, "problems":problems}


## The returns desk walks this list incrementally, one file per worker job.
## Keep path handling and verification in the same place as the library.
func return_slots() -> Array:
	return _slot_ids()


func read_ending(id: String) -> Dictionary:
	var path := _slot_path(id)
	if path.is_empty(): return {}
	if not FileAccess.file_exists(path): return {}
	var source := SaveManager.read_receipt(path)
	if not source.ok: return {}
	return source


func same_ending(id: String, digest: String) -> bool:
	var path := _slot_path(id)
	return path != "" and digest != "" and FileAccess.file_exists(path) and FileAccess.get_sha256(path) == digest


func list_runs(completed: bool) -> Array:
	return catalogue()["finished" if completed else "live"]


func list_problems() -> Array:
	return catalogue().problems


func recover_run(id: String) -> Dictionary:
	var result := open_run(id)
	if not result.ok or not result.get("recovered", false):
		return result
	var restored := SaveManager.save_campaign(_slot_path(id), result.sim_state, result.ui_state, result.summary.saved_at)
	if not restored.ok:
		return restored
	return open_run(id)


## Export exact generations to a fresh folder. Recovery never deletes the originals.
func export_problem(id: String, destination: String) -> Dictionary:
	var path := _slot_path(id)
	if path.is_empty() or destination.is_empty():
		return {"ok": false, "error": "Choose a save and destination."}
	var target := ProjectSettings.globalize_path(destination.path_join(id + "_recovery"))
	if DirAccess.dir_exists_absolute(target) or DirAccess.make_dir_recursive_absolute(target) != OK:
		return {"ok": false, "error": "Choose a new writable destination."}
	var count := 0
	for suffix in SaveManager.Store.SUFFIXES:
		var source := ProjectSettings.globalize_path(path + suffix)
		if not FileAccess.file_exists(source):
			continue
		var copy := target.path_join(source.get_file())
		if DirAccess.copy_absolute(source, copy) != OK or FileAccess.get_sha256(source) != FileAccess.get_sha256(copy):
			return {"ok": false, "error": "Could not verify the exported copy."}
		count += 1
	return {"ok": count > 0, "path": target, "count": count, "error": "" if count else "No copy found."}


func rename_run(id: String, label: String) -> Dictionary:
	var name := label.strip_edges()
	if name.length() > 60 or name.contains("\n") or name.contains("\r") or name.contains("\t"):
		return {"ok": false, "error": "Use a single line of up to 60 characters."}
	var result := open_run(id)
	if not result.ok:
		return result
	if result.recovered:
		return {"ok": false, "error": "Recover this save before renaming it."}
	result.sim_state.flavor.archive["label"] = name
	return SaveManager.save_campaign(_slot_path(id), result.sim_state, result.ui_state, result.summary.saved_at)


func open_run(id: String) -> Dictionary:
	var path := _slot_path(id)
	if path.is_empty():
		return {"ok": false, "error": "Unknown campaign."}
	var res := SaveManager.load_campaign(path)
	if res.ok:
		if res.summary.is_empty():
			res.summary = SaveManager.read_summary(path)
		# Disk location takes precedence over embedded metadata, including copied saves.
		var st: SimState = res.sim_state
		var archive: Dictionary = st.flavor.get("archive", {})
		archive["id"] = id
		st.flavor["archive"] = archive
		ensure_run(st)
		_remember(st,res)
	return res


## Keep the generation on the loaded object only. A chapter, a new slot
## and a restored backup each have their own unrelated history on disk.
func _remember(st: SimState, result: Dictionary) -> void:
	if st.status=="ongoing" and result.ok:
		st.set_meta(&"loaded_slot",{"path":_slot_path(st.flavor.archive.id),"generation":int(result.get("generation",0))})
	elif result.ok and st.has_meta(&"loaded_slot"):
		st.remove_meta(&"loaded_slot")


func protect_session(st: SimState) -> void:
	if not st.has_meta(&"loaded_slot"):
		return
	var known: Dictionary = st.get_meta(&"loaded_slot")
	var archive: Dictionary = st.flavor.archive
	var path := _slot_path(archive.id)
	if known.path != path:
		return
	var disk := SaveManager.inspect_campaign(path)
	if not disk.ok or disk.state!="clean" or int(disk.generation)<=int(known.generation):
		return
	if st.status!="ongoing" and disk.summary.status!="ongoing":
		return # An already archived ending cannot earn a second receipt.
	if int(disk.summary.get("play_generation",disk.generation))<=int(known.generation):
		archive["label"] = str(disk.summary.get("label",""))
		known.generation = disk.generation
		return
	# Another open copy actually wrote progress. Keep both timelines
	# without awarding a branch distinction or reusing its checkpoint names.
	var label := str(archive.get("label",""))
	if label.is_empty():
		label = st.strain_name
	archive["label"] = ("Recovered copy   /   " + label.trim_prefix("Recovered copy   /   ")).left(60)
	archive["id"] = _new_id(st.is_tutorial)
	st.remove_meta(&"loaded_slot")


func latest_world() -> SimState:
	for row in list_runs(true):
		if row.get("tutorial", false):
			continue
		var result := open_run(row.id)
		if result.ok and result.sim_state.status != "ongoing":
			return result.sim_state
	return null


func _config(st: SimState) -> Dictionary:
	return {
		"seed": st.initial_seed, "era": st.era_id, "strain_name": st.strain_name, "is_tutorial": st.is_tutorial,
		"archetype_id": st.archetype_id, "difficulty_id": st.difficulty_id, "modifier_ids": st.modifier_ids.duplicate(),
		"starting_region_id": st.starting_region_id, "skip_origin_picker": true,
	}


func start_run(st: SimState, cfg: Dictionary) -> Dictionary:
	var config := cfg.duplicate(true)
	config.merge(_config(st), true)
	var parent := str(config.get("_retry", ""))
	config.erase("_retry")
	st.flavor["archive"] = {
		"id": _new_id(st.is_tutorial), "config": config, "parent": parent,
		"branch_day": 0 if parent != "" else -1, "bookmarks": [], "reports": [],
	}
	last_error = ""
	return save_run(st)


func ensure_run(st: SimState) -> void:
	var archive: Dictionary = st.flavor.get("archive", {})
	if _slot_path(str(archive.get("id", ""))) == "":
		archive["id"] = _new_id(st.is_tutorial)
	if not archive.has("config"):
		archive["config"] = _config(st)
	if not archive.has("bookmarks"):
		archive["bookmarks"] = []
	if not archive.has("reports"):
		archive["reports"] = []
	st.flavor["archive"] = archive
	Record.sync_sources(st)


func save_run(st: SimState, ui: Dictionary = {}) -> Dictionary:
	ensure_run(st)
	if st.status=="ongoing":
		protect_session(st)
	var result := SaveManager.save_campaign(_slot_path(st.flavor.archive.id), st, ui)
	_remember(st,result)
	last_error = str(result.get("error", ""))
	return result


func retry_config(st: SimState) -> Dictionary:
	var archive: Dictionary = st.flavor.get("archive", {})
	var cfg: Dictionary = archive.get("config", {}).duplicate(true)
	cfg.merge(_config(st), true)
	var story: Dictionary = st.flavor.get("story", {})
	cfg["story_id"] = story.get("id", cfg.get("story_id", "world"))
	if story.has("script"):
		cfg["story_script"] = story.script.duplicate(true)
	cfg["civic"] = Civic.enabled(st)
	cfg["cases"] = cfg.get("cases",story.get("edition",0)==8)
	if Civic.enabled(st):
		cfg["civic_lead"] = st.civic.get("lead","hall")
	cfg["_retry"] = str(archive.get("id", ""))
	return SimState.play_config(cfg)


func _checkpoint_path(id: String, tick: int, index: int) -> String:
	if _slot_path(id) == "" or tick < 0 or index < 0:
		return ""
	return root.path_join("checkpoints").path_join("%s_%d_%d.json" % [id, tick, index])


func checkpoint(st: SimState, label: String = "") -> Dictionary:
	if st.status != "ongoing" or st.is_tutorial:
		return {"ok": true, "skipped": true}
	ensure_run(st)
	protect_session(st)
	var archive: Dictionary = st.flavor.archive
	var bookmarks: Array = archive.bookmarks
	var story := label != ""
	var pending: Dictionary = st.flavor.get("story", {}).get("pending", {})
	var decision := str(pending.get("id", "")) if story else ""
	var civic_id := ""
	if story and Civic.enabled(st):
		var order := Civic.brief(st)
		if not order.is_empty() and (label.ends_with(order.id) or label == order.title):
			civic_id=order.id
		else:
			for crew in Civic.roster(st):
				if label.ends_with(crew.id):
					civic_id=crew.id
					break
		if civic_id!="": decision=""
	var last_auto := 0
	for item in bookmarks:
		# Custom stories may intentionally repeat a chapter name at the same tick.
		if int(item.tick) == st.tick and item.label == label and str(item.get("decision", "")) == decision:
			return {"ok": true, "skipped": true}
		if not item.story:
			last_auto = int(item.day)
	# A few evenly spaced early saves, increasingly sparse farther in. Decisions always qualify.
	if not story:
		if st.get_day() < maxi(35, last_auto * 2):
			return {"ok": true, "skipped": true}
		label = "World on day %d" % st.get_day()
	var key := bookmarks.size()
	var path := _checkpoint_path(archive.id, st.tick, key)
	var result := SaveManager.save_campaign(path, st)
	if result.ok:
		bookmarks.append({"tick": st.tick, "day": st.get_day(), "label": label, "story": story,
			"decision": decision, "civic_id":civic_id, "owner": archive.id, "index": key})
	else:
		last_error = result.error
	return result


## The private checkpoint key remains a lookup field. Older labels may
## carry it after the authored title to disambiguate simultaneous requests.
func chapter_label(point: Dictionary) -> String:
	var title := str(point.get("label","")).strip_edges()
	var civic_id := str(point.get("civic_id",""))
	if civic_id!="" and title.ends_with(civic_id):
		title=title.trim_suffix(civic_id).strip_edges()
		for delimiter in ["/","·","–","—","[","("]:
			title=title.trim_suffix(delimiter).strip_edges()
	if title.is_empty(): return "Field office    /    Day %d" % int(point.get("day",0))
	return title


func _chapter(point: Dictionary) -> Dictionary:
	var path := _checkpoint_path(str(point.get("owner", "")), SaveManager._version(point.get("tick")), SaveManager._version(point.get("index")))
	if path.is_empty() or not point.get("label") is String:
		return {"ok": false, "error": "Invalid chapter."}
	var loaded := SaveManager.load_campaign(path)
	if not loaded.ok:
		return loaded
	var fork: SimState = loaded.sim_state
	var meta: Dictionary = fork.flavor.get("archive", {})
	if fork.status != "ongoing" or fork.tick != int(point.tick) or meta.get("id") != point.owner or meta.get("bookmarks", []).size() != int(point.index):
		return {"ok": false, "error": "The chapter no longer matches the campaign."}
	if point.get("decision", "") != "" and point.decision != fork.flavor.get("story", {}).get("pending", {}).get("id"):
		return {"ok": false, "error": "The chapter contains a different decision."}
	if point.get("civic_id","")!="" and Civic.brief(fork,point.civic_id).is_empty():
		return {"ok":false,"error":"The duty assignment has changed since this chapter."}
	return loaded


func chapters_for(st: SimState) -> Array:
	var chapters := []
	for point in st.flavor.get("archive", {}).get("bookmarks", []):
		var result := _chapter(point)
		chapters.append({"point": point, "ok": result.ok, "error": result.get("error", ""),
			"recovered": result.get("recovered", false)})
	return chapters


func branch(st: SimState, point: Dictionary) -> Dictionary:
	var archive: Dictionary = st.flavor.get("archive", {})
	if not archive.get("bookmarks", []).has(point):
		return {"ok": false, "error": "This chapter is not in this campaign."}
	var loaded := _chapter(point)
	if not loaded.ok:
		return loaded
	var fork: SimState = loaded.sim_state
	var meta: Dictionary = fork.flavor.archive
	meta["id"] = _new_id(false)
	meta.erase("label")
	meta.erase("completion_id")
	Record.sync_sources(fork)
	fork.record["parent_cursor"] = fork.record.events.size()
	meta["parent"] = archive.id
	meta["branch_day"] = fork.get_day()
	meta["branch_label"] = chapter_label(point)
	meta["bookmarks"].append(point.duplicate(true))
	var written := save_run(fork)
	if not written.ok:
		return written
	return {"ok": true, "sim_state": fork, "ui_state": {}}


## Keep durable reports independently of the rolling HUD log. All campaign choices are
## also recorded by the story director, and those originals always win over ticker text.
func note_news(st: SimState, entry: Dictionary) -> void:
	if entry.is_empty() or not st.flavor.has("archive"):
		return
	if entry.get("tag") == "story" or entry.has("event_id"):
		return
	Record.restore(st)
	if not entry.has("event_id"):
		entry["event_id"] = Record.append(st, entry)


## StoryCampaign writes a short headline to the ticker and keeps the complete
## dispatch in its journal. Restore that original when the player clicks the wire.
func full_report(st: SimState, item: Dictionary) -> Dictionary:
	if item.has("event_id"):
		var event := Record.get_event(st, int(item.event_id))
		if not event.is_empty():
			return event
	if item.get("tag") != "story":
		return item
	var history: Array = st.flavor.get("story", {}).get("history", [])
	var matches := []
	for record in history:
		if record.get("tick") != item.get("tick") or record.get("kind") != item.get("story_kind"):
			continue
		var heading := str(record.get("thread" if record.kind == "letter" else "title", ""))
		if heading.to_upper() != str(item.get("title", "")).to_upper() or record.get("region_id") != item.get("region_id"):
			continue
		matches.append(record)
		var copy := str(record.get("text", ""))
		if record.get("choice", "") != "":
			copy = "%s. %s" % [record.choice, record.get("effect", "")]
		if copy.strip_edges().nocasecmp_to(str(item.get("text", "")).strip_edges()) == 0:
			return record
	return matches[0] if matches.size() == 1 else item


func reports_for(st: SimState) -> Array:
	return Record.reports(st)


func recap(st: SimState) -> Array:
	var rows := reports_for(st)
	var latest := []
	for i in range(rows.size() - 1, -1, -1):
		var ev: Dictionary = rows[i]
		if str(ev.get("kind", "")) in ["ambient", "advert", "response", "economy"]:
			continue
		latest.push_front(ev)
		if latest.size() == 3:
			break
	return latest


## A shot list of the real events, actions and epilogue from this run. No video files
## are duplicated in a save. TapeMonitor resolves each key to the correct era's footage.
func footage(st: SimState) -> Array:
	var reels := {}
	for e in st.flavor.get("story", {}).get("history", []):
		var tape := str(e.get("tape", ""))
		if tape != "" and not reels.has(tape):
			reels[tape] = {"tape": tape, "day": int(e.get("day", 0)), "tick":Memory._tick(e), "title": e.get("title", ""), "text": e.get("text", "")}
	for record in st.flavor.get("footage", {}).values():
		if record.has("tape") and not reels.has(record.tape):
			reels[record.tape] = record.duplicate(true)
	for key in ["ev_tapes", "history_seen"]:
		var days: Dictionary = st.flavor.get(key, {})
		for tape in days:
			if not reels.has(tape):
				reels[tape] = {"tape": tape, "day": int(days[tape])}
	for action in st.action_log:
		if action.get("action") == "evolve" and not reels.has(action.node_id):
			reels[action.node_id] = {"tape": action.node_id, "day": int(action.tick / 6)}
	for node_id in st.owned_upgrades:
		if not reels.has(node_id):
			reels[node_id] = {"tape": node_id, "day": int(st.owned_upgrades[node_id].get("tick", 0) / 6)}
	if st.status == "victory":
		reels["ev_extinction"] = {"tape": "ev_extinction", "day": st.get_day()}
	elif st.status == "defeat_countermeasure" and not reels.has("ev_cure"):
		reels["ev_cure"] = {"tape": "ev_cure", "day": st.get_day()}
	var ordered := reels.values()
	ordered.sort_custom(func(a, b): return int(a.day) < int(b.day))
	return ordered


## Preserve the three editions even after the live ticker rolls past its oldest items.
## Choose the opening decision, the fork and the story outcome. In free play, fill
## missing editions from the world's recorded news, never a fabricated player action.
func private_record(st: SimState) -> bool:
	return Civic.enabled(st) or st.flavor.get("story",{}).get("edition")==8 or st.flavor.get("archive",{}).get("config",{}).get("cases",false)


func turning_points(st: SimState) -> Array:
	if private_record(st): return Memory.public_points(st)
	var decisions := []
	var ending := {}
	var secondary := []
	var story: Dictionary = st.flavor.get("story", {})
	for item in story.get("history", []):
		match str(item.get("kind", "")):
			"decision":
				decisions.append(item)
			"world":
				secondary.append(item)
			"ending":
				ending = item
	if decisions.is_empty():
		decisions = secondary
	var selected := []
	if not decisions.is_empty():
		selected.append(decisions.front())
		if decisions.size() >= 2:
			selected.append(decisions.back())
		if decisions.size() >= 3 and ending.is_empty():
			selected.insert(1, decisions[int(decisions.size() / 2)])
	if not ending.is_empty():
		selected.append(ending)
	if selected.size() < 3:
		var reports := reports_for(st)
		for title in ["PATIENT ZERO", "GLOBAL ANARCHY", "NATION COLLAPSED", "CURE MOBILIZED", "DISEASE DISCOVERED", "SPREAD ALERT"]:
			if selected.size() == 3:
				break
			for item in reports:
				if item.get("title") == title and not item in selected:
					selected.append(item)
					break
		if selected.size() < 3:
			for item in reports:
				if item.get("kind") in ["outcome", "milestone", "alert", "research", "collapse", "recovery", "letter"] and not item in selected:
					selected.append(item)
					if selected.size() == 3:
						break
	selected.sort_custom(func(a, b): return int(a.get("tick", 0)) < int(b.get("tick", 0)))
	return selected.duplicate(true)


func decision_log(st: SimState) -> Array:
	var items := []
	for entry in st.flavor.get("story", {}).get("history", []):
		if str(entry.get("choice", "")) != "":
			items.append(entry)
	for e in Civic.ledger(st):
		if e.get("moment")=="decision":
			var copy: Dictionary=e.duplicate(true)
			copy["id"]=e.get("order_id","")
			items.append(copy)
	items.sort_custom(Memory._by_date)
	return items


## Include gameplay choices even when two related worlds later diverged in
## the civic or case file. Delaying the same order can also change its result.
func first_difference(a: SimState, b: SimState) -> Array:
	var left := decision_log(a)
	var right := decision_log(b)
	left.append_array(_action_choices(a))
	right.append_array(_action_choices(b))
	left.sort_custom(Memory._by_date)
	right.sort_custom(Memory._by_date)
	for i in range(maxi(left.size(), right.size())):
		var one: Dictionary = left[i] if i < left.size() else {}
		var two: Dictionary = right[i] if i < right.size() else {}
		if one.is_empty() or two.is_empty() or Memory._tick(one)!=Memory._tick(two):
			return [one,two]
		for field in ["id","action_id","choice","automatic","destination"]:
			if one.get(field,false)!=two.get(field,false):
				return [one,two]
	return []


func _action_choices(st: SimState) -> Array:
	var items := []
	for event in st.action_log:
		var kind := str(event.get("action", ""))
		if kind in ["evolve", "devolve", "ability"]:
			var what := str(event.get("node_id", event.get("id", "")))
			items.append({"day": int(event.tick / 6), "tick": int(event.tick), "title": kind.capitalize(), "choice": what.capitalize(), "action_id": what})
	return items
