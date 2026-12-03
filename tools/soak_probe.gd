extends Node

## Soak probe: plays whole campaigns through the real screens, in every era and with every pathogen, then a stretch
## of each scenario, and records every engine and script error or warning with the moment it happened, plus things
## that look broken without an error (NaN or unfilled text on screen, screens that never end, frozen clocks, hitches,
## node leaks). The game's own scenes run as the current scene; this node stays at the root and drives them, so the
## real scene changes (results, menu, resume) happen as they do for a player.
##
## User args (after --):
##   out=<abs dir>      report, screenshots (default user://soak)
##   games=<list>       era:arch[:diff[:origin]] comma-separated; "all" = 3 eras x 5 pathogens; "era=<id>" style
##                      shortcut: games=e1919 plays that era's five pathogens; "none"
##   scen=<list>        "all", "none", comma-separated indices into historical+original (0..16), "tut" = tutorial
##   scen_days=<n>      days to play each scenario (default 120)
##   ts=<f>             Engine.time_scale while a campaign is running (default 8)
##   shots=0|1          a few screenshots per run (default 1)
##   maxmin=<n>         real-time cap per run, minutes (default 14)
##   scale13=<arch>     that pathogen's games run at Interface Size 1.3 (default parasite; "none" for never)

const MENU := "res://src/scenes/MainMenu.tscn"
const SETUP := "res://src/scenes/CampaignSetup.tscn"
const SESSION := "res://src/scenes/GameSession.tscn"
const RESULT := "res://src/scenes/CampaignResultScreen.tscn"
const ARCHS: Array[String] = ["bacteria", "virus", "fungus", "parasite", "prion"]
const ERAS: Array[String] = ["e1919", "e2019", "modern"]
const DIFFS: Array[String] = ["casual", "standard", "casual", "standard", "tactical"]


class SoakLogger extends Logger:
	var mutex := Mutex.new()
	var entries: Array = []
	var phase: String = "boot"

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, script_backtraces: Array[ScriptBacktrace]) -> void:
		var bt: String = ""
		for sb in script_backtraces:
			if sb == null:
				continue
			for i in range(mini(sb.get_frame_count(), 5)):
				bt += "%s:%d %s() < " % [sb.get_frame_file(i).get_file(), sb.get_frame_line(i), sb.get_frame_function(i)]
		mutex.lock()
		entries.append({"phase": phase, "type": error_type, "func": function, "file": file, "line": line, "code": code, "why": rationale, "bt": bt, "ms": Time.get_ticks_msec()})
		mutex.unlock()

	func _log_message(message: String, error: bool) -> void:
		if not error:
			return
		mutex.lock()
		entries.append({"phase": phase, "type": 9, "func": "", "file": "", "line": 0, "code": message.strip_edges(), "why": "", "bt": "", "ms": Time.get_ticks_msec()})
		mutex.unlock()


var _log: SoakLogger
var _out: String = ""
var _ts: float = 8.0
var _shots: bool = true
var _max_ms: int = 14 * 60000
var _scen_days: int = 120
var _games: Array = []
var _scen: Array = []
var _scale13: String = "parasite"
var _anoms: Array = []
var _anom_keys: Dictionary = {}
var _runs: Array = []
var _run_label: String = "boot"
var _run_idx: int = 0
var _rng := RandomNumberGenerator.new()
var _last_us: int = 0
var _hitches: Array = []
var _re_bad: RegEx
var _re_tpl: RegEx
var _menu_visits: int = 0
var _seen_events: int = 0
var _did_options: bool = false
var _did_back_to_setup: bool = false
var _t_start: int = 0
var _bought: int = 0
var _lethal: bool = false   # this game tops up DNA mid-game and buys symptoms first, so the extinction branch gets played


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_log = SoakLogger.new()
	OS.add_logger(_log)
	_t_start = Time.get_ticks_msec()
	_rng.seed = 1234
	# "nan" not followed by an apostrophe: the British "my nan's" is in the flavour text on purpose
	_re_bad = RegEx.create_from_string("(?i)\\b(nan|-?inf)\\b(?!')|%[sdif]\\b|\\{[A-Za-z_]+\\}|<null>|\\bnull\\b|(?<![\\w])-\\d")
	_re_tpl = RegEx.create_from_string("(?i)\\{[^}]*\\}|%[sdif]\\b|\\bnan\\b(?!')|\\binf\\b|<null>")
	var games_arg: String = "all"
	var scen_arg: String = "none"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			_out = a.substr(4)
		elif a.begins_with("games="):
			games_arg = a.substr(6)
		elif a.begins_with("scen="):
			scen_arg = a.substr(5)
		elif a.begins_with("scen_days="):
			_scen_days = int(a.substr(10))
		elif a.begins_with("ts="):
			_ts = float(a.substr(3))
		elif a.begins_with("shots="):
			_shots = a.substr(6) != "0"
		elif a.begins_with("maxmin="):
			_max_ms = int(float(a.substr(7)) * 60000.0)
		elif a.begins_with("scale13="):
			_scale13 = a.substr(8)
	if _out == "":
		_out = OS.get_user_data_dir().path_join("soak")
	DirAccess.make_dir_recursive_absolute(_out)
	_parse_games(games_arg)
	_parse_scen(scen_arg)
	GameState.reset_settings_to_defaults()
	print("[SOAK] games=", _games.size(), " scen=", _scen, " ts=", _ts, " out=", _out)
	_main.call_deferred()


func _parse_games(s: String) -> void:
	if s == "none" or s == "":
		return
	if s == "all":
		for ei in range(ERAS.size()):
			for ai in range(ARCHS.size()):
				_games.append({"era": ERAS[ei], "arch": ARCHS[ai], "diff": DIFFS[(ai + ei) % DIFFS.size()], "origin": ""})
		return
	if s in ERAS:
		var ei2: int = ERAS.find(s)
		for ai in range(ARCHS.size()):
			_games.append({"era": s, "arch": ARCHS[ai], "diff": DIFFS[(ai + ei2) % DIFFS.size()], "origin": ""})
		return
	for item in s.split(","):
		var p: PackedStringArray = item.split(":")
		if p.size() < 2:
			continue
		_games.append({"era": p[0], "arch": p[1], "diff": p[2] if p.size() > 2 else "standard", "origin": p[3] if p.size() > 3 else ""})


func _parse_scen(s: String) -> void:
	if s == "none" or s == "":
		return
	if s == "all":
		for i in range(17):
			_scen.append(i)
		_scen.append("tut")
		return
	for item in s.split(","):
		if item == "tut":
			_scen.append("tut")
		elif item.is_valid_int():
			_scen.append(int(item))


# ------------------------------------------------------------------------------------------------ bookkeeping

func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_usec()
	if _last_us > 0:
		var ms: float = float(now - _last_us) / 1000.0
		if ms > 350.0:
			var h: Dictionary = {"phase": _log.phase, "ms": snappedf(ms, 1.0)}
			var cur: Node = get_tree().current_scene
			if cur != null and is_instance_valid(cur) and cur.scene_file_path == SESSION and cur.get("engine") != null:
				var eng: SimEngine = cur.engine
				if eng.state != null:
					h["day"] = eng.state.get_day()
					h["evlog"] = eng.state.event_log.size()
					h["pip"] = bool(cur.map_view._pip.visible)
					if not eng.state.event_log.is_empty():
						h["last_ev"] = str(eng.state.event_log[-1].get("text", "")).left(90)
			_hitches.append(h)
	_last_us = now


func _set_phase(sub: String) -> void:
	_log.phase = "%s | %s" % [_run_label, sub]


func _anom(kind: String, detail: String) -> void:
	var key: String = kind + "|" + _run_label + "|" + detail
	if _anom_keys.has(key):
		_anom_keys[key] = int(_anom_keys[key]) + 1
		return
	_anom_keys[key] = 1
	_anoms.append({"phase": _log.phase, "kind": kind, "detail": detail})
	print("[SOAK][ANOM] ", kind, " @ ", _log.phase, " :: ", detail)


func _alive(n: Variant) -> bool:
	return n != null and is_instance_valid(n) and (n as Node).is_inside_tree() and not (n as Node).is_queued_for_deletion()


func _frames(n: int) -> void:
	for _i in range(n):
		await get_tree().process_frame


func _wait_real(sec: float) -> void:
	var t0: int = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(sec * 1000.0):
		await get_tree().process_frame


func _wait_scene(path: String, timeout_s: float = 30.0) -> Node:
	var t0: int = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(timeout_s * 1000.0):
		var c: Node = get_tree().current_scene
		if c != null and is_instance_valid(c) and c.scene_file_path == path and c.is_node_ready() and not GameState._fading:
			await get_tree().process_frame
			return c
		await get_tree().process_frame
	var cur: Node = get_tree().current_scene
	_anom("scene_timeout", "never reached %s (current: %s)" % [path, cur.scene_file_path if cur != null else "null"])
	return null


func _shot(tag: String) -> void:
	if not _shots:
		return
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	if img == null:
		return
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(_out.path_join("%02d_%s.png" % [_run_idx, tag.replace(" ", "_")]))


func _key(k: int, hold: int = 0) -> void:
	var ev := InputEventKey.new()
	ev.keycode = k
	ev.physical_keycode = k
	ev.pressed = true
	Input.parse_input_event(ev)
	await _frames(maxi(1, hold))
	var up := InputEventKey.new()
	up.keycode = k
	up.physical_keycode = k
	up.pressed = false
	Input.parse_input_event(up)
	await _frames(1)


func _mouse_move(p: Vector2, rel: Vector2 = Vector2.ZERO, mask: int = 0) -> void:
	var ev := InputEventMouseMotion.new()
	ev.position = p
	ev.global_position = p
	ev.relative = rel
	ev.button_mask = mask
	get_viewport().push_input(ev, true)


func _mouse_btn(p: Vector2, btn: int, pressed: bool, dbl: bool = false) -> void:
	var ev := InputEventMouseButton.new()
	ev.position = p
	ev.global_position = p
	ev.button_index = btn
	ev.pressed = pressed
	ev.double_click = dbl
	if btn == MOUSE_BUTTON_WHEEL_UP or btn == MOUSE_BUTTON_WHEEL_DOWN:
		ev.factor = 1.0
	get_viewport().push_input(ev, true)


func _click(p: Vector2) -> void:
	_mouse_move(p)
	_mouse_btn(p, MOUSE_BUTTON_LEFT, true)
	_mouse_btn(p, MOUSE_BUTTON_LEFT, false)


func _find_button(root: Node, text: String, exact: bool = true) -> Button:
	if root == null or not is_instance_valid(root):
		return null
	for n in root.find_children("*", "Button", true, false):
		var b := n as Button
		if b == null or b.is_queued_for_deletion():
			continue
		if (exact and b.text == text) or (not exact and b.text.begins_with(text)):
			return b
	return null


func _find_type(root: Node, script_class: Variant) -> Node:
	for n in root.find_children("*", "", true, false):
		if is_instance_of(n, script_class):
			return n
	return null


# --------------------------------------------------------------------------------------------- broken-look checks

## Every visible Label, Button and RichTextLabel under `root`: NaN/inf, unfilled templates, "null", negative counts.
func _scan(root: Node) -> void:
	if not _alive(root):
		return
	for n in root.find_children("*", "", true, false):
		var t: String = ""
		if n is Label:
			if not (n as Label).is_visible_in_tree():
				continue
			t = (n as Label).text
		elif n is Button:
			if not (n as Button).is_visible_in_tree():
				continue
			t = (n as Button).text
		elif n is RichTextLabel:
			if not (n as RichTextLabel).is_visible_in_tree():
				continue
			t = (n as RichTextLabel).get_parsed_text()
		else:
			continue
		if t == "":
			continue
		var m: RegExMatch = _re_bad.search(t)
		if m != null:
			var path: String = str(root.get_path_to(n))
			var rx := RegEx.create_from_string("@[A-Za-z]+@\\d+")
			path = rx.sub(path, "@", true)
			_anom("text", "%s [%s] '%s' (match '%s')" % [root.name, path.right(90), t.replace("\n", " / ").left(160), m.get_string()])


func _scan_str(where: String, s: String) -> void:
	var m: RegExMatch = _re_tpl.search(s)
	if m != null:
		_anom("text", "%s '%s' (match '%s')" % [where, s.replace("\n", " / ").left(200), m.get_string()])


## New news entries: unfilled templates or NaN in the story text.
func _check_events(st: SimState) -> void:
	if _seen_events > st.event_log.size():
		_seen_events = 0
	for i in range(_seen_events, st.event_log.size()):
		var ev: Dictionary = st.event_log[i]
		_scan_str("event_log %s" % str(ev.get("title", "")), "%s :: %s" % [str(ev.get("title", "")), str(ev.get("text", ""))])
	_seen_events = st.event_log.size()


## Simulation numbers: NaN, inf or negative counts.
func _check_data(st: SimState) -> void:
	for f in ["global_active", "global_collapsed", "global_recovered", "global_unexposed", "research_progress", "awareness", "total_pop"]:
		var v: float = float(st.get(f))
		if is_nan(v) or is_inf(v) or v < -0.5:
			_anom("data", "%s = %s on day %d" % [f, str(v), st.get_day()])
	if st.mp < 0:
		_anom("data", "mp = %d on day %d" % [st.mp, st.get_day()])
	for rid in st.regions.keys():
		var rs: Dictionary = st.regions[rid]
		for k in rs.keys():
			var val: Variant = rs[k]
			if typeof(val) == TYPE_FLOAT:
				var fv: float = float(val)
				if is_nan(fv) or is_inf(fv):
					_anom("data", "regions.%s.%s = %s" % [rid, k, str(fv)])
				elif fv < -0.5 and k in ["pop", "active", "collapsed", "recovered", "unexposed", "exposed"]:
					_anom("data", "regions.%s.%s = %s" % [rid, k, str(fv)])
		var tot: float = float(rs.get("unexposed", 0.0)) + float(rs.get("active", 0.0)) + float(rs.get("recovered", 0.0)) + float(rs.get("collapsed", 0.0))
		var pop: float = float(rs.get("pop", 0.0))
		if pop > 0.0 and absf(tot - pop) > maxf(2.0, pop * 0.01):
			_anom("data", "regions.%s compartments sum %.0f != pop %.0f" % [rid, tot, pop])


func _menu_stats(tag: String) -> void:
	var line: String = "[SOAK][MEM] %s nodes=%d orphans=%d objects=%d static_mb=%.1f vmem_mb=%.1f tex_mb=%.1f" % [tag,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0]
	print(line)
	_runs.append({"mem": line})


# ---------------------------------------------------------------------------------------------------------- main

func _main() -> void:
	if "perf" in OS.get_cmdline_user_args():
		await _perf()
		get_tree().quit()
		return
	# Hand the screen to the real main menu; this node stays at the root as the driver across scene changes
	_run_label = "boot"
	_set_phase("main menu")
	var mm: Node = (load(MENU) as PackedScene).instantiate()
	get_tree().root.add_child(mm)
	get_tree().current_scene = mm
	await _wait_real(2.0)
	mm = get_tree().current_scene
	for g in _games:
		_run_idx += 1
		mm = await _ensure_menu()
		if mm == null:
			break
		await _play_full_game(mm, g)
	for s in _scen:
		_run_idx += 1
		mm = await _ensure_menu()
		if mm == null:
			break
		await _play_scenario(mm, s)
	_run_label = "teardown"
	_set_phase("final menu")
	mm = await _ensure_menu()
	_menu_stats("final")
	_write_report()
	get_tree().quit()


## The main menu, wherever we are: recovers from a stuck screen by changing scene directly (and says so).
func _ensure_menu() -> Node:
	Engine.time_scale = 1.0
	var c: Node = get_tree().current_scene
	if c != null and is_instance_valid(c) and c.scene_file_path == MENU:
		return await _wait_scene(MENU, 10.0)
	_anom("recover", "forced back to the menu from %s" % (c.scene_file_path if c != null else "null"))
	GameState._fading = false
	get_tree().change_scene_to_file(MENU)
	return await _wait_scene(MENU, 20.0)


func _exercise_menu(mm: Node) -> void:
	_menu_visits += 1
	_set_phase("main menu")
	await _wait_real(1.0)
	if not _alive(mm):
		return
	_menu_stats("menu visit %d (%s)" % [_menu_visits, str(GameState.career.get("last_era", ""))])
	_scan(mm)
	mm._show_scenarios_modal("historical")
	await _frames(5)
	mm._modal_scroll.scroll_vertical = 100000
	await _frames(3)
	_scan(mm)
	mm._show_scenarios_modal("original")
	await _frames(5)
	mm._show_stats_modal()
	await _frames(5)
	mm._modal_scroll.scroll_vertical = 100000
	await _frames(3)
	_scan(mm)
	mm._show_unlocks_modal()
	await _frames(5)
	_scan(mm)
	mm._show_credits_modal()
	await _frames(4)
	await _key(KEY_ESCAPE)
	await _frames(2)
	if mm._modal_layer.visible:
		_anom("ui", "Esc did not close the main-menu modal")
		mm._modal_layer.visible = false
	if _menu_visits <= 3:
		_set_phase("main menu: tape archive")
		mm._show_tape_archive()
		await _wait_real(1.2)
		_scan(mm)
		await _key(KEY_ESCAPE)
		await _frames(3)
		_set_phase("main menu: options")
		mm._options_modal.open("display")
		await _frames(4)
		mm._options_modal.close()
		await _frames(2)


# ------------------------------------------------------------------------------------------------- one full game

func _play_full_game(mm: Node, g: Dictionary) -> void:
	var era: String = str(g["era"])
	var arch: String = str(g["arch"])
	var diff: String = str(g["diff"])
	_run_label = "game%02d %s/%s/%s" % [_run_idx, era, arch, diff]
	var rec: Dictionary = {"run": _run_label, "kind": "game", "errors_before": _log.entries.size(), "anoms_before": _anoms.size()}
	var t0: int = Time.get_ticks_msec()
	_lethal = (_run_idx + ERAS.find(era)) % 2 == 1 and not OS.get_cmdline_user_args().has("nolethal")
	rec["lethal"] = _lethal
	print("[SOAK] ==== ", _run_label, " (lethal strategy)" if _lethal else "")
	await _exercise_menu(mm)
	if not _alive(mm):
		mm = await _ensure_menu()
	var big: bool = arch == _scale13
	if big:
		GameState.settings["ui_scale"] = 1.3
		GameState.apply_settings()
	# New campaign -> setup -> origin picker
	_set_phase("menu -> setup")
	var b_new: Button = _find_button(mm, "NEW CAMPAIGN")
	if b_new == null:
		_anom("ui", "no NEW CAMPAIGN button")
		return
	b_new.pressed.emit()
	var cs: Node = await _wait_scene(SETUP)
	if cs == null:
		return
	await _setup_campaign(cs, era, arch, diff)
	var gs: Node = await _wait_scene(SESSION)
	if gs == null:
		return
	if not _did_back_to_setup:
		# once: back to setup from the origin picker, and forward again
		_did_back_to_setup = true
		_set_phase("origin picker -> back to setup")
		await _wait_real(0.8)
		var bb: Button = _find_button(gs, "← BACK TO SETUP")
		if bb != null:
			bb.pressed.emit()
			cs = await _wait_scene(SETUP)
			if cs == null:
				return
			await _setup_campaign(cs, era, arch, diff)
			gs = await _wait_scene(SESSION)
			if gs == null:
				return
	var origin: String = str(g.get("origin", ""))
	await _origin_pick(gs, origin)
	rec["origin"] = gs._selected_origin_id
	var res: String = await _drive(100000, true)
	rec["end"] = res
	var st_end: SimState = GameState.last_completed_state
	if res == "ended" and st_end != null:
		rec["status"] = st_end.status
		rec["day"] = st_end.get_day()
		rec["reached"] = st_end.regions_reached
		rec["score"] = st_end.final_score
		mm = await _finish(_run_idx % 3 == 2, _run_idx % 2 == 1)
	else:
		mm = await _quit_to_menu()
	if big:
		GameState.settings["ui_scale"] = 1.0
		GameState.apply_settings()
	rec["secs"] = (Time.get_ticks_msec() - t0) / 1000
	rec["errors"] = _log.entries.size() - int(rec["errors_before"])
	rec["anoms"] = _anoms.size() - int(rec["anoms_before"])
	_runs.append(rec)
	print("[SOAK] RUN ", JSON.stringify(rec))


func _setup_campaign(cs: Node, era: String, arch: String, diff: String) -> void:
	_set_phase("campaign setup")
	await _wait_real(0.6)
	if str(cs.selected_era) != era:
		var tile: Control = cs._era_tiles[era]["tile"]
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = true
		tile.gui_input.emit(ev)
		await _frames(8)
	cs._select_archetype(arch)
	await _frames(2)
	cs._select_difficulty(diff)
	await _frames(2)
	# one unlocked gene, in its slot
	var opts: Array = []
	for mid in cs._mod_buttons.keys():
		var info: Dictionary = cs._mod_buttons[mid]
		if not (info["btn"] as Button).disabled:
			opts.append([str(info["slot"]), str(mid)])
	if not opts.is_empty():
		var o: Array = opts[_rng.randi_range(0, opts.size() - 1)]
		cs._toggle_modifier(o[0], o[1])
	cs._seed_edit.text = str(100000 + _run_idx * 7919)
	await _frames(3)
	_scan(cs)
	if _run_idx <= 3:
		await _shot("setup")
	cs._on_proceed_pressed()


func _origin_pick(gs: Node, want: String) -> void:
	_set_phase("origin picker")
	await _wait_real(1.0)
	if not _alive(gs):
		return
	var sd: SimData = gs.sim_data
	var regs: Array = sd.regions
	for _k in range(3):
		gs._select_origin_region(str(regs[_rng.randi_range(0, regs.size() - 1)]["id"]))
		await _frames(3)
	gs._origin_search.text = "an"
	gs._origin_search.text_changed.emit("an")
	await _frames(3)
	var rows: Array = gs._origin_list.find_children("*", "Button", false, false)
	if rows.size() > 2:
		(rows[2] as Button).pressed.emit()
		await _frames(3)
	gs._origin_search.text = ""
	gs._origin_search.text_changed.emit("")
	await _frames(2)
	for f in gs._origin_filter_btns.keys():
		(gs._origin_filter_btns[f] as Button).pressed.emit()
		await _frames(2)
	(gs._origin_filter_btns["ALL"] as Button).pressed.emit()
	# quick picks
	var qp: Array = gs._origin_qp.find_children("*", "Button", false, false)
	if not qp.is_empty():
		(qp[_rng.randi_range(0, qp.size() - 1)] as Button).pressed.emit()
		await _frames(3)
	if want == "" or not sd.region_by_id.has(want):
		var pool: Array = []
		for r in regs:
			pool.append(str(r["id"]))
		want = pool[_rng.randi_range(0, pool.size() - 1)]
	# a real click on the map, in the picker
	gs._select_origin_region(want)
	await _frames(40)
	var mv: WorldMapView = gs.map_view
	var c: Array = sd.region_by_id[want]["uv_center"]
	var sp: Vector2 = mv.uv_to_screen(Vector2(float(c[0]), float(c[1]))) + mv.global_position
	_click(sp)
	await _frames(3)
	gs._select_origin_region(want)
	await _frames(3)
	_scan(gs)
	await _shot("origin")
	gs._btn_launch_origin.pressed.emit()
	await _frames(2)


# ------------------------------------------------------------------------------------------------------- driver

## Plays the live campaign at top speed until it ends ("ended"), reaches `max_day` ("max_day"), runs over the
## real-time cap ("timeout") or the session disappears ("lost"). Exercises the screens on a schedule.
func _drive(max_day: int, full: bool) -> String:
	var gs: Node = get_tree().current_scene
	if not _alive(gs) or gs.scene_file_path != SESSION:
		return "lost"
	_seen_events = 0
	Engine.time_scale = _ts
	await _wait_real(0.6)
	await _key(KEY_4)
	var sched: Dictionary = {"inspector": 6, "modes": 12, "stats": 18, "globe": 24, "camera": 30, "pause": 36, "photo": 44,
		"speeds": 52, "evotabs": 60, "devolve": 75, "ability": 30, "grab": 14, "data": 5, "shot": 90}
	var period: Dictionary = {"inspector": 60, "modes": 110, "stats": 75, "globe": 130, "camera": 120, "pause": 170,
		"speeds": 260, "evotabs": 140, "ability": 35, "grab": 25, "data": 25, "shot": 260}
	if full:
		sched["save_reload"] = 95
	var once: Array = ["photo", "devolve", "save_reload"]
	var evolve_next: int = 1
	var t0: int = Time.get_ticks_msec()
	var frame: int = 0
	var last_day: int = -1
	var last_day_ms: int = Time.get_ticks_msec()
	var halted_ms: int = Time.get_ticks_msec()
	var result: String = "lost"
	var bigshot: bool = false
	var st_ref: SimState = null
	var next_status: int = 0
	_bought = 0
	while true:
		await get_tree().process_frame
		frame += 1
		gs = get_tree().current_scene
		if not _alive(gs) or gs.scene_file_path != SESSION:
			# the game ended in the middle of an action and the results screen took over
			result = "ended" if (st_ref != null and st_ref.status != "ongoing") else "lost"
			break
		var eng: SimEngine = gs.engine
		var st: SimState = eng.state
		st_ref = st
		if st.status != "ongoing":
			result = "ended"
			break
		var day: int = st.get_day()
		if day >= max_day:
			result = "max_day"
			break
		if Time.get_ticks_msec() - t0 > _max_ms:
			_anom("stuck", "run over its real-time cap on day %d (reached %d, cure %.0f%%, active %.0f)" % [day, st.regions_reached, st.research_progress, st.global_active])
			result = "timeout"
			break
		var halted: bool = gs.evolution_screen.visible or gs.stats_overlay.visible or gs._pause_modal.visible or gs._options_modal.visible
		if not halted:
			halted_ms = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - halted_ms > 30000:
			# a screen that stops the clock has been left open between actions (the probe's doing): close it, say so
			_anom("probe", "clock-stopping screen left open on day %d (evo %s, world %s, pause %s, options %s)" % [day, gs.evolution_screen.visible, gs.stats_overlay.visible, gs._pause_modal.visible, gs._options_modal.visible])
			if gs._options_modal.visible: gs._options_modal.visible = false
			if gs._pause_modal.visible: gs._toggle_pause_modal()
			if gs.stats_overlay.visible: gs.stats_overlay.close()
			if gs.evolution_screen.visible: gs.evolution_screen.close()
			halted_ms = Time.get_ticks_msec()
		if day != last_day:
			last_day = day
			last_day_ms = Time.get_ticks_msec()
		elif not halted and gs.speed_index > 0 and Time.get_ticks_msec() - last_day_ms > 20000:
			_anom("stuck", "game clock frozen on day %d for 20 s (speed %d)" % [day, gs.speed_index])
			last_day_ms = Time.get_ticks_msec()
		_set_phase("play d%d" % day)
		if day >= next_status:
			next_status = day + 100
			print("[SOAK] d%d reached %d owned %d mp %d bought %d cure %.0f%% inf %.0f dead %.0f bubbles %d speed %d" % [day, st.regions_reached, st.owned_upgrades.size(), st.mp, _bought, st.research_progress, st.global_active, st.global_collapsed, st.collectibles.size(), gs.speed_index])
		if frame % 3 == 0:
			_sweep_bubbles(gs)
		if frame % 45 == 0:
			_scan(gs)
			_check_events(st)
		if not halted and gs.speed_index != 4 and frame % 20 == 0:
			await _key(KEY_4)
		if day >= evolve_next:
			evolve_next = day + 12
			await _evolve_session(gs)
			if not _alive(gs):
				continue
		for key in sched.keys():
			if not _alive(gs) or gs.engine.state.status != "ongoing":
				break
			if gs.engine.state.get_day() < int(sched[key]):
				continue
			sched[key] = 1000000 if key in once else gs.engine.state.get_day() + int(period.get(key, 100))
			var slow: bool = key in ["inspector", "modes", "globe", "camera", "photo"]
			if slow:
				await _key(KEY_1)   # a player looking around runs the clock at 1x; at 10x the game would be over
			match key:
				"inspector": await _act_inspector(gs)
				"modes": await _act_modes(gs)
				"stats": await _act_stats(gs)
				"globe": await _act_globe(gs)
				"camera": await _act_camera(gs)
				"pause": await _act_pause(gs)
				"photo": await _act_photo(gs)
				"speeds": await _act_speeds(gs)
				"evotabs": await _act_evotabs(gs)
				"devolve": await _act_devolve(gs)
				"ability": _act_ability(gs)
				"grab": _act_grab(gs)
				"data": _check_data(gs.engine.state)
				"shot":
					if not bigshot or _shots:
						bigshot = true
						await _shot("play_d%d" % gs.engine.state.get_day())
				"save_reload":
					await _act_save_reload(gs)
					gs = get_tree().current_scene
					break
			if slow and _alive(gs):
				await _key(KEY_4)
	if result == "ended" and st_ref != null:
		_check_data(st_ref)
		_check_events(st_ref)
		print("[SOAK] game over: %s day %d reached %d dead %.0f cure %.1f%% owned %d :: %s" % [st_ref.status, st_ref.get_day(), st_ref.regions_reached, st_ref.global_collapsed, st_ref.research_progress, st_ref.owned_upgrades.size(), st_ref.end_reason])
		# population bookkeeping at the end: compartments per country against its population, and the world total
		var sum_pop: float = 0.0
		var sum_comp: float = 0.0
		var worst: String = ""
		var worst_d: float = 0.0
		for rid in st_ref.regions.keys():
			var rs: Dictionary = st_ref.regions[rid]
			var comp: float = float(rs.get("unexposed", 0.0)) + float(rs.get("active", 0.0)) + float(rs.get("recovered", 0.0)) + float(rs.get("collapsed", 0.0))
			sum_pop += float(rs.get("pop", 0.0))
			sum_comp += comp
			var dd: float = comp - float(rs.get("pop", 0.0))
			if absf(dd) > absf(worst_d):
				worst_d = dd
				worst = str(rid)
		print("[SOAK] population: total_pop %.0f sum(pop) %.0f sum(compartments) %.0f dead/total %.5f alive %.0f worst %s %+.0f" % [st_ref.total_pop, sum_pop, sum_comp, st_ref.global_collapsed / maxf(1.0, st_ref.total_pop), st_ref.global_unexposed + st_ref.global_active + st_ref.global_recovered, worst, worst_d])
	return result


func _sweep_bubbles(gs: Node) -> void:
	if gs.globe_view.active or gs._photo_mode:
		return
	var st: SimState = gs.engine.state
	if st.collectibles.is_empty():
		return
	var mv: WorldMapView = gs.map_view
	var cs: Array = st.collectibles.duplicate()
	for i in range(mini(cs.size(), 6)):
		var p: Vector2 = mv._collectible_screen_pos(cs[i]) + Vector2(0.0, -10.0) + mv.global_position
		_mouse_move(p)


func _evolve_session(gs: Node) -> void:
	var eng: SimEngine = gs.engine
	var st: SimState = eng.state
	var sd: SimData = gs.sim_data
	var late: bool = st.regions_reached >= int(sd.regions.size() * 0.65) or st.research_progress >= 20.0 or st.get_day() >= 320
	var cats: Array = ["transmission", "abilities"]
	if late:
		cats.append("symptoms")
	if _lethal and (st.regions_reached >= int(sd.regions.size() * 0.4) or st.get_day() >= 200):
		st.mp = maxi(st.mp, 45)   # probe top-up (not player play): reach high lethality so the extinction path runs
		cats = ["symptoms", "transmission", "abilities"]
	if _next_buy(eng, sd, cats).is_empty():
		return
	_set_phase("evolve d%d" % st.get_day())
	await _key(KEY_Q)
	await _frames(2)
	if not _alive(gs):
		return
	var es: EvolutionScreen = gs.evolution_screen
	if not es.visible:
		_anom("ui", "Q did not open the Evolve screen (day %d)" % st.get_day())
		es.open(eng)
		await _frames(2)
	var bought: int = 0
	for _guard in range(24):
		if not _alive(gs) or not es.visible:
			break
		var pick: Array = _next_buy(eng, sd, cats)
		if pick.is_empty():
			break
		var cat: String = pick[0]
		var nid: String = pick[1]
		if es.current_tab != cat:
			(es._tab_buttons[cat]["btn"] as Button).pressed.emit()
			await _frames(2)
		var canvas: Control = es._graph_canvas
		var gp: Vector2 = canvas.get_global_transform() * canvas._node_pos(sd.upgrade_by_id[nid])
		_mouse_move(gp)
		await _frames(1)
		if bought % 4 == 3:
			_mouse_btn(gp, MOUSE_BUTTON_LEFT, true, true)
			_mouse_btn(gp, MOUSE_BUTTON_LEFT, false)
			await _frames(1)
		else:
			_mouse_btn(gp, MOUSE_BUTTON_LEFT, true)
			_mouse_btn(gp, MOUSE_BUTTON_LEFT, false)
			await _frames(1)
			if es.selected_node_id != nid:
				es._on_node_selected(nid)   # the hex was under something else; select as a click would
			es._btn_evolve.pressed.emit()
		await _frames(1)
		if not st.owned_upgrades.has(nid):
			if es.selected_node_id != nid:
				es._on_node_selected(nid)
			es._btn_evolve.pressed.emit()
			await _frames(1)
			if not st.owned_upgrades.has(nid):
				_anom("ui", "could not evolve %s although can_evolve said ok" % nid)
				break
		bought += 1
		_bought += 1
	await _frames(4)
	_scan(es)
	await _key(KEY_Q)
	await _frames(1)
	if _alive(gs) and es.visible:
		_anom("ui", "Q did not close the Evolve screen")
		es.close()


func _next_buy(eng: SimEngine, sd: SimData, cats: Array) -> Array:
	var st: SimState = eng.state
	for cat in cats:
		for n in sd.get_nodes_for_archetype(cat, st.archetype_id):
			var nid: String = str(n["id"])
			if st.owned_upgrades.has(nid) or not eng.is_node_revealed(nid):
				continue
			if bool(eng.can_evolve(nid)["ok"]):
				return [cat, nid]
	return []


func _act_inspector(gs: Node) -> void:
	_set_phase("country inspector")
	var mv: WorldMapView = gs.map_view
	var st: SimState = gs.engine.state
	var sd: SimData = gs.sim_data
	var picks: Array = [st.starting_region_id]
	var most_dead: String = ""
	var md: float = -1.0
	for rid in st.regions.keys():
		var v: float = float(st.regions[rid]["collapsed"]) / maxf(1.0, float(st.regions[rid]["pop"]))
		if v > md:
			md = v
			most_dead = str(rid)
	picks.append(most_dead)
	for _k in range(2):
		picks.append(str(sd.regions[_rng.randi_range(0, sd.regions.size() - 1)]["id"]))
	for i in range(picks.size()):
		if not _alive(gs):
			return
		var rid: String = picks[i]
		if not sd.region_by_id.has(rid):
			continue
		mv.focus_region(rid, 2.4)
		await _frames(18)
		if not _alive(gs):
			return
		var c: Array = sd.region_by_id[rid]["uv_center"]
		var p: Vector2 = mv.uv_to_screen(Vector2(float(c[0]), float(c[1]))) + mv.global_position
		_mouse_move(p)
		await _frames(10)   # hover card
		if not _alive(gs):
			return
		_click(p)
		await _frames(2)
		if not _alive(gs):
			return
		if i == 0:
			gs._btn_inspect_scope.pressed.emit()   # DETAILS (with no country selected it opens the World screen)
			await _frames(4)
			if _alive(gs) and gs.stats_overlay.visible:
				_scan(gs.stats_overlay)
				gs.stats_overlay.close()
				await _frames(2)
		elif i == 1 and gs.country_inspector.visible:
			var bc: Button = _find_button(gs.country_inspector, "CENTER")
			if bc != null:
				bc.pressed.emit()
			await _frames(6)
		if not _alive(gs):
			return
		if gs.country_inspector.visible:
			_scan(gs.country_inspector)
	if not _alive(gs):
		return
	await _frames(10)
	if not _alive(gs):
		return
	var bx: Button = _find_button(gs.country_inspector, "✕")
	if bx != null and gs.country_inspector.visible:
		bx.pressed.emit()
	await _frames(2)
	if _alive(gs) and gs._btn_world_scope.visible:
		gs._btn_world_scope.pressed.emit()
	_mouse_move(Vector2(800, 450))


func _act_modes(gs: Node) -> void:
	_set_phase("map modes")
	for i in range(gs._mode_btns.size()):
		if not _alive(gs):
			return
		(gs._mode_btns[i] as Button).pressed.emit()
		await _frames(8)
	if _alive(gs):
		(gs._mode_btns[0] as Button).pressed.emit()


func _act_stats(gs: Node) -> void:
	_set_phase("world stats (Tab)")
	await _key(KEY_TAB)
	await _frames(3)
	if not _alive(gs):
		return
	var so: WorldStatsOverlay = gs.stats_overlay
	if not so.visible:
		_anom("ui", "Tab did not open the World screen")
		so.open(gs.engine.state)
		await _frames(2)
	for k in so._sort_btns.keys():
		(so._sort_btns[k] as Button).pressed.emit()
		await _frames(3)
	so._search_edit.text = "ia"
	so._search_edit.text_changed.emit("ia")
	await _frames(3)
	_scan(so)
	so._search_edit.text = ""
	so._search_edit.text_changed.emit("")
	await _frames(3)
	_scan(so)
	var rows: Array = []
	for ch in so._region_list.get_children():
		if ch is Button and not ch.is_queued_for_deletion():
			rows.append(ch)
	if rows.size() > 3:
		(rows[3] as Button).pressed.emit()   # closes and jumps to the country
		await _frames(12)
		if _alive(gs) and gs.country_inspector.visible:
			_scan(gs.country_inspector)
	else:
		_anom("ui", "World screen country list has %d rows" % rows.size())
	if not _alive(gs):
		return
	await _key(KEY_TAB)
	await _frames(3)
	await _key(KEY_TAB)
	await _frames(2)
	if _alive(gs) and so.visible:
		_anom("ui", "Tab did not close the World screen")
		so.close()
	if _alive(gs) and gs.country_inspector.visible:
		var bx: Button = _find_button(gs.country_inspector, "✕")
		if bx != null:
			bx.pressed.emit()


func _act_globe(gs: Node) -> void:
	_set_phase("globe (G)")
	await _key(KEY_G)
	await _frames(8)
	if not _alive(gs):
		return
	var gv: GlobeView = gs.globe_view
	if not gv.active:
		_anom("ui", "G did not switch to the globe")
		return
	var c: Vector2 = gv.global_position + gv.size * 0.5
	_mouse_btn(c, MOUSE_BUTTON_RIGHT, true)
	for k in range(24):
		_mouse_move(c + Vector2(k * 18, k * 5), Vector2(18, 5), MOUSE_BUTTON_MASK_RIGHT)
		await _frames(1)
	_mouse_btn(c + Vector2(24 * 18, 24 * 5), MOUSE_BUTTON_RIGHT, false)
	for _k in range(6):
		_mouse_btn(c, MOUSE_BUTTON_WHEEL_UP, true)
		await _frames(1)
	await _frames(10)
	_click(c)
	await _frames(4)
	for k in range(8):
		_mouse_move(c + Vector2(-200 + k * 50, -100 + k * 25))
		await _frames(2)
	for _k in range(10):
		_mouse_btn(c, MOUSE_BUTTON_WHEEL_DOWN, true)
		await _frames(1)
	await _frames(10)
	if not _alive(gs):
		return
	if gs.country_inspector.visible:
		_scan(gs.country_inspector)
	if _run_idx <= 15 and _rng.randf() < 0.3:
		await _shot("globe")
	await _key(KEY_G)
	await _frames(4)
	if _alive(gs) and gv.active:
		_anom("ui", "G did not switch back to the flat map")
		gs._toggle_globe()


func _act_camera(gs: Node) -> void:
	_set_phase("camera pan/zoom")
	var mv: WorldMapView = gs.map_view
	var c: Vector2 = mv.global_position + mv.size * 0.5
	for _k in range(16):
		_mouse_btn(c, MOUSE_BUTTON_WHEEL_UP, true)
		await _frames(1)
	await _frames(40)
	if not _alive(gs):
		return
	if absf(mv.zoom - WorldMapView.MAX_ZOOM) > 0.3:
		_anom("camera", "wheel zoom reached %.2f, not %.1f" % [mv.zoom, WorldMapView.MAX_ZOOM])
	# drag far one way, then far the other, past both edges of the map
	await _drag_pan(mv, c, Vector2(90, 0), 45)
	if not _alive(gs):
		return
	await _drag_pan(mv, c, Vector2(-90, 0), 90)
	if not _alive(gs):
		return
	for _k in range(16):
		_mouse_btn(c, MOUSE_BUTTON_WHEEL_DOWN, true)
		await _frames(1)
	await _frames(20)
	if not _alive(gs):
		return
	# zoomed right out: drag past the east and west ends (the wrap strips)
	await _drag_pan(mv, c, Vector2(120, 10), 30)
	if not _alive(gs):
		return
	await _drag_pan(mv, c, Vector2(-120, -10), 60)
	if not _alive(gs):
		return
	await _key(KEY_A, 40)
	await _key(KEY_D, 80)
	await _key(KEY_W, 15)
	await _key(KEY_S, 15)
	if not _alive(gs):
		return
	for v in [mv.cam_center.x, mv.cam_center.y, mv.zoom, mv.target_cam_center.x, mv.target_cam_center.y]:
		if is_nan(float(v)) or is_inf(float(v)):
			_anom("camera", "camera value %s" % str(v))
	await _key(KEY_R)
	await _frames(10)


func _drag_pan(mv: WorldMapView, c: Vector2, step: Vector2, n: int) -> void:
	_mouse_btn(c, MOUSE_BUTTON_RIGHT, true)
	var p: Vector2 = c
	for _k in range(n):
		p += step
		# keep the pointer on the map: wrap it back to the centre when it would leave the window
		if p.x > mv.size.x - 20.0 or p.x < 20.0:
			_mouse_btn(p, MOUSE_BUTTON_RIGHT, false)
			p = c
			_mouse_btn(p, MOUSE_BUTTON_RIGHT, true)
		_mouse_move(p, step, MOUSE_BUTTON_MASK_RIGHT)
		await _frames(1)
		if not _alive(mv):
			return
	_mouse_btn(p, MOUSE_BUTTON_RIGHT, false)
	await _frames(6)


func _act_pause(gs: Node) -> void:
	_set_phase("pause menu (Esc)")
	await _key(KEY_ESCAPE)
	await _frames(3)
	if not _alive(gs):
		return
	if not gs._pause_modal.visible:
		_anom("ui", "Esc did not open the pause menu")
		gs._toggle_pause_modal()
		await _frames(2)
	_scan(gs._pause_modal)
	if not _did_options or _rng.randf() < 0.25:
		_did_options = true
		var bo: Button = _find_button(gs._pause_modal, "OPTIONS")
		bo.pressed.emit()
		await _frames(4)
		await _exercise_options(gs._options_modal)
		if not _alive(gs):
			return
	var br: Button = _find_button(gs._pause_modal, "RESUME")
	br.pressed.emit()
	await _frames(3)
	if _alive(gs) and gs._pause_modal.visible:
		_anom("ui", "RESUME left the pause menu open")
		gs._toggle_pause_modal()


func _exercise_options(om: OptionsModal) -> void:
	for tab in ["display", "graphics", "gameplay", "audio", "access", "controls"]:
		if not _alive(om):
			return
		_set_phase("options: %s" % tab)
		(om._tab_btns[tab] as Button).pressed.emit()
		await _frames(3)
		_scan(om)
		# every switch twice (so the setting ends where it was)
		var n: int = _switches(om).size()
		for i in range(n):
			var sw: Array = _switches(om)
			if i >= sw.size():
				break
			(sw[i] as Button).pressed.emit()
			await _frames(3)
			sw = _switches(om)
			if i < sw.size():
				(sw[i] as Button).pressed.emit()
			await _frames(3)
		if tab == "graphics":
			for q in ["LOW", "MEDIUM", "HIGH"]:
				var qb: Button = _find_button(om._body_box, q)
				if qb != null:
					qb.pressed.emit()
				await _frames(8)
			for tq in ["LIGHT", "OFF", "FULL"]:
				var tb: Button = _find_button(om._body_box, tq)
				if tb != null:
					tb.pressed.emit()
				await _frames(4)
		if tab == "audio":
			for sl in om._body_box.find_children("*", "HSlider", true, false):
				var s := sl as HSlider
				var v0: float = s.value
				s.value = s.min_value
				await _frames(2)
				s.value = v0
		if tab == "access":
			for sl in om._body_box.find_children("*", "HSlider", true, false):
				var s2 := sl as HSlider
				if s2.max_value >= 1.29 and s2.min_value >= 0.79:
					var v1: float = s2.value
					s2.value = 1.3
					await _frames(12)
					_scan(om)
					s2.value = 0.8
					await _frames(12)
					s2.value = v1
					await _frames(6)
	if _alive(om):
		var bd: Button = _find_button(om, "DONE")
		if bd != null:
			bd.pressed.emit()
		await _frames(3)


func _switches(om: OptionsModal) -> Array:
	var out: Array = []
	for b in om._body_box.find_children("*", "Button", true, false):
		var bb := b as Button
		if bb.is_queued_for_deletion():
			continue
		if bb.text == "ON" or bb.text == "OFF":
			out.append(bb)
	return out


func _act_photo(gs: Node) -> void:
	_set_phase("photo mode (H, F12)")
	await _key(KEY_H)
	await _frames(20)
	await _key(KEY_F12)
	await _frames(20)
	await _key(KEY_H)
	await _frames(6)
	if _alive(gs) and gs._photo_mode:
		_anom("ui", "H did not leave photo mode")
		gs._set_photo_mode(false)


func _act_speeds(gs: Node) -> void:
	_set_phase("speed keys")
	for k in [KEY_1, KEY_2, KEY_3]:
		await _key(k)
		await _frames(6)
	await _key(KEY_SPACE)
	if not _alive(gs):
		return
	var d0: int = gs.engine.state.tick
	await _frames(15)
	if not _alive(gs):
		return
	if gs.engine.state.tick != d0 and gs.engine.state.status == "ongoing":
		_anom("ui", "Space did not pause (ticks went %d -> %d, speed %d)" % [d0, gs.engine.state.tick, gs.speed_index])
	await _key(KEY_SPACE)
	await _key(KEY_4)


func _act_evotabs(gs: Node) -> void:
	_set_phase("evolve tabs")
	await _key(KEY_E)
	await _frames(3)
	if not _alive(gs):
		return
	var es: EvolutionScreen = gs.evolution_screen
	if not es.visible:
		_anom("ui", "E did not open the Evolve screen")
		return
	for tab in ["disease", "transmission", "symptoms", "abilities"]:
		_set_phase("evolve tab %s" % tab)
		(es._tab_buttons[tab]["btn"] as Button).pressed.emit()
		await _frames(4)
		if tab != "disease":
			var nodes: Array = es._get_revealed_nodes(tab)
			for i in range(mini(nodes.size(), 3)):
				var canvas: Control = es._graph_canvas
				var gp: Vector2 = canvas.get_global_transform() * canvas._node_pos(nodes[i])
				_mouse_move(gp)
				await _frames(14)   # the tape starts and grows
			_mouse_move(Vector2(5, 5))
			await _frames(3)
		else:
			if _run_idx <= 15 and _shots and _rng.randf() < 0.35:
				await _shot("evo_disease")
		_scan(es)
	await _key(KEY_ESCAPE)
	await _frames(3)
	if _alive(gs) and es.visible:
		_anom("ui", "Esc did not close the Evolve screen")
		es.close()


func _act_devolve(gs: Node) -> void:
	var st: SimState = gs.engine.state
	var target: String = ""
	for nid in st.owned_upgrades.keys():
		if str((st.owned_upgrades[nid] as Dictionary).get("origin", "")) != "mutated" and bool(gs.engine.can_devolve(str(nid))["ok"]):
			target = str(nid)
			break
	if target == "":
		return
	_set_phase("devolve %s" % target)
	var es: EvolutionScreen = gs.evolution_screen
	var cat: String = str(gs.sim_data.upgrade_by_id[target]["category"])
	es.open(gs.engine, cat)
	await _frames(3)
	es._on_node_selected(target)
	await _frames(2)
	if not es._btn_devolve.disabled:
		es._btn_devolve.pressed.emit()
	await _frames(3)
	if st.owned_upgrades.has(target):
		_anom("ui", "REMOVE did not devolve %s" % target)
	es.close()
	await _frames(2)


func _act_ability(gs: Node) -> void:
	if bool(gs.engine.can_use_active_ability()["ok"]):
		_set_phase("active ability")
		gs._btn_ability.pressed.emit()


func _act_grab(gs: Node) -> void:
	if gs._btn_collect_all.visible:
		_set_phase("grab all")
		gs._btn_collect_all.pressed.emit()


func _act_save_reload(gs: Node) -> void:
	_set_phase("save (pause menu)")
	var st: SimState = gs.engine.state
	await _key(KEY_ESCAPE)
	await _frames(3)
	if not _alive(gs) or not gs._pause_modal.visible:
		return
	_find_button(gs._pause_modal, "SAVE").pressed.emit()
	await _frames(4)
	if not FileAccess.file_exists(GameState.AUTOSAVE_PATH):
		_anom("save", "no autosave after SAVE")
	await _key(KEY_ESCAPE)
	await _frames(3)
	if not _alive(gs) or not gs._pause_modal.visible:
		return
	# the clock is stopped behind the pause menu: this is what SAVE AND QUIT writes
	var snap: Dictionary = {"tick": st.tick, "reached": st.regions_reached, "owned": st.owned_upgrades.size(), "mp": st.mp,
		"active": st.global_active, "dead": st.global_collapsed, "cure": st.research_progress, "colls": st.collectibles.size(), "arch": st.archetype_id, "era": st.era_id}
	_set_phase("save and quit to menu")
	var bq: Button = _find_button(gs._pause_modal, "SAVE AND QUIT TO MENU")
	bq.pressed.emit()
	Engine.time_scale = 1.0
	var mm: Node = await _wait_scene(MENU)
	if mm == null:
		return
	_set_phase("menu with resume card")
	await _wait_real(1.2)
	if not mm._continue_card.visible:
		_anom("save", "menu shows no resume card after save and quit")
		return
	_scan(mm)
	_menu_stats("menu (mid-game resume)")
	mm._btn_continue.pressed.emit()
	var g2: Node = await _wait_scene(SESSION)
	if g2 == null:
		return
	_set_phase("after reload")
	var s2: SimState = g2.engine.state
	var diffs: Array = []
	# a resumed game starts at 1x and keeps running under the fade-in, so a few ticks may already have passed
	var dt: int = s2.tick - int(snap["tick"])
	if dt < 0 or dt > 12: diffs.append("tick %d->%d" % [snap["tick"], s2.tick])
	if s2.regions_reached < int(snap["reached"]) or (dt == 0 and s2.regions_reached != int(snap["reached"])): diffs.append("reached %d->%d" % [snap["reached"], s2.regions_reached])
	if s2.owned_upgrades.size() != int(snap["owned"]): diffs.append("owned %d->%d" % [snap["owned"], s2.owned_upgrades.size()])
	if s2.mp < int(snap["mp"]) or (dt == 0 and s2.mp != int(snap["mp"])): diffs.append("mp %d->%d" % [snap["mp"], s2.mp])
	if dt == 0:
		if absf(s2.global_active - float(snap["active"])) > 1.0: diffs.append("active %.0f->%.0f" % [snap["active"], s2.global_active])
		if absf(s2.global_collapsed - float(snap["dead"])) > 1.0: diffs.append("dead %.0f->%.0f" % [snap["dead"], s2.global_collapsed])
		if absf(s2.research_progress - float(snap["cure"])) > 0.01: diffs.append("cure %.2f->%.2f" % [snap["cure"], s2.research_progress])
		if s2.collectibles.size() != int(snap["colls"]): diffs.append("bubbles %d->%d" % [snap["colls"], s2.collectibles.size()])
	elif absf(s2.research_progress - float(snap["cure"])) > 2.0:
		diffs.append("cure %.2f->%.2f" % [snap["cure"], s2.research_progress])
	if s2.era_id != str(snap["era"]) or s2.archetype_id != str(snap["arch"]): diffs.append("era/arch changed")
	if not diffs.is_empty():
		_anom("save", "state differs after resume: " + ", ".join(diffs))
	_scan(g2)
	Engine.time_scale = _ts
	await _wait_real(0.5)
	await _key(KEY_4)


# -------------------------------------------------------------------------------------------------- end of game

## Through the broadcast and the results screen, then MAIN MENU. Returns the menu.
func _finish(skip_broadcast: bool, save_card: bool) -> Node:
	Engine.time_scale = 1.0
	_set_phase("game over -> results")
	var rs: Node = await _wait_scene(RESULT, 40.0)
	if rs == null:
		return await _ensure_menu()
	_set_phase("news broadcast")
	var nb: Node = _find_type(rs, NewsBroadcast)
	if nb == null and NewsBroadcast.wanted():
		_anom("ui", "no news broadcast although it is switched on")
	if nb != null:
		_scan_str("broadcast head", str(nb._head))
		_scan_str("broadcast sub", str(nb._sub))
		_scan_str("broadcast crawl", str(nb._crawl))
		for pp in nb._papers:
			_scan_str("broadcast paper", "%s :: %s" % [str(pp.get("head", "")), str(pp.get("sub", ""))])
		var t0: int = Time.get_ticks_msec()
		var shot_at: Array = [4.0, 11.0, 19.5]
		var skipped: bool = false
		while _alive(nb) and not nb._ended:
			var el: float = (Time.get_ticks_msec() - t0) / 1000.0
			if skip_broadcast and not skipped and el > 5.0:
				skipped = true
				_set_phase("news broadcast (skipped)")
				await _key(KEY_SPACE)
			if not shot_at.is_empty() and el >= float(shot_at[0]):
				shot_at.pop_front()
				await _shot("broadcast_%02d" % int(el))
			if el > 75.0:
				_anom("stuck", "news broadcast still running after 75 s (t=%.1f, ends %.1f)" % [float(nb._t), float(nb._sign_end)])
				nb._skip()
				await _wait_real(1.0)
				break
			await get_tree().process_frame
	_set_phase("results screen")
	var t1: int = Time.get_ticks_msec()
	while _alive(rs) and rs._btn_play == null and Time.get_ticks_msec() - t1 < 15000:
		await get_tree().process_frame
	if not _alive(rs) or rs._btn_play == null:
		_anom("stuck", "results screen never built")
		return await _ensure_menu()
	await _wait_real(3.5)
	if not _alive(rs):
		return await _ensure_menu()
	_scan(rs)
	await _shot("results")
	# scrub, the chart, play/pause
	rs._scrub.value = rs._scrub.max_value * 0.5
	await _frames(6)
	var cr: Rect2 = (rs._chart as Control).get_global_rect()
	for k in range(10):
		_mouse_move(cr.position + Vector2(cr.size.x * (0.05 + 0.09 * k), cr.size.y * 0.5))
		await _frames(2)
	_mouse_move(Vector2(5, 5))
	await _frames(4)
	var pr: Rect2 = (rs._playback_map as Control).get_global_rect()
	_mouse_move(pr.get_center())
	await _frames(6)
	rs._btn_play.pressed.emit()
	await _frames(10)
	rs._btn_play.pressed.emit()
	await _frames(4)
	if save_card:
		_set_phase("results: save card")
		rs._btn_card.pressed.emit()
		var t2: int = Time.get_ticks_msec()
		await _frames(2)
		while _alive(rs) and rs._btn_card.disabled and Time.get_ticks_msec() - t2 < 20000:
			await get_tree().process_frame
		if _alive(rs):
			if rs._btn_card.disabled:
				_anom("stuck", "SAVE CARD never finished")
			elif str(rs._card_path) == "":
				_anom("ui", "SAVE CARD reported no file")
			_scan(rs)
	if not _alive(rs):
		return await _ensure_menu()
	_set_phase("results -> main menu")
	var bm: Button = _find_button(rs, "MAIN MENU")
	if bm == null:
		_anom("ui", "no MAIN MENU button on results")
		return await _ensure_menu()
	bm.pressed.emit()
	return await _wait_scene(MENU)


func _quit_to_menu() -> Node:
	Engine.time_scale = 1.0
	var gs: Node = get_tree().current_scene
	if _alive(gs) and gs.scene_file_path == SESSION and gs.engine.state.status == "ongoing":
		_set_phase("quit to menu")
		if not gs._pause_modal.visible:
			await _key(KEY_ESCAPE)
			await _frames(3)
		if _alive(gs) and gs._pause_modal.visible:
			_find_button(gs._pause_modal, "SAVE AND QUIT TO MENU").pressed.emit()
			return await _wait_scene(MENU)
	if _alive(gs) and gs.scene_file_path == SESSION and gs.engine.state.status != "ongoing":
		return await _finish(true, false)
	return await _ensure_menu()


# ----------------------------------------------------------------------------------------------------- scenarios

func _play_scenario(mm: Node, which: Variant) -> void:
	var t0: int = Time.get_ticks_msec()
	_lethal = false
	var hist: Array = mm._historical_scenarios()
	var orig: Array = mm._original_scenarios()
	var rec: Dictionary = {"kind": "scenario", "errors_before": _log.entries.size(), "anoms_before": _anoms.size()}
	if typeof(which) == TYPE_STRING and str(which) == "tut":
		_run_label = "scen-tutorial"
		rec["run"] = _run_label
		print("[SOAK] ==== ", _run_label)
		await _exercise_menu(mm)
		_set_phase("menu -> tutorial")
		mm._on_tutorial_pressed()
		var gst: Node = await _wait_scene(SESSION)
		if gst == null:
			return
		await _origin_pick(gst, "egy")
	else:
		var idx: int = int(which)
		var all: Array = hist + orig
		if idx < 0 or idx >= all.size():
			return
		var sc: Dictionary = all[idx]
		var cfg: Dictionary = sc["cfg"]
		_run_label = "scen%02d %s (%s %s %s)" % [idx, str(sc["title"]), str(cfg.get("era", "modern")), str(cfg["archetype_id"]), str(cfg["difficulty_id"])]
		rec["run"] = _run_label
		print("[SOAK] ==== ", _run_label)
		await _exercise_menu(mm)
		if not _alive(mm):
			mm = await _ensure_menu()
		var tab: String = "historical" if idx < hist.size() else "original"
		_set_phase("scenarios modal (%s)" % tab)
		mm._show_scenarios_modal(tab)
		await _frames(4)
		var deploys: Array = []
		for b in mm._modal_content.find_children("*", "Button", true, false):
			if (b as Button).text.begins_with("DEPLOY") and not (b as Node).is_queued_for_deletion():
				deploys.append(b)
		var local: int = idx if tab == "historical" else idx - hist.size()
		if local >= deploys.size():
			_anom("ui", "scenario %d has no DEPLOY button (%d found)" % [idx, deploys.size()])
			return
		(deploys[local] as Button).pressed.emit()
		var gs: Node = await _wait_scene(SESSION)
		if gs == null:
			return
		var st: SimState = gs.engine.state
		if st.era_id != str(cfg.get("era", "modern")) or st.archetype_id != str(cfg["archetype_id"]) or st.starting_region_id != str(cfg["starting_region_id"]):
			_anom("scenario", "started as %s/%s/%s, config says %s/%s/%s" % [st.era_id, st.archetype_id, st.starting_region_id, str(cfg.get("era", "modern")), cfg["archetype_id"], cfg["starting_region_id"]])
		if gs._in_origin_pick:
			_anom("scenario", "scenario opened the origin picker")
	var res: String = await _drive(_scen_days, false)
	rec["end"] = res
	var cur: Node = get_tree().current_scene
	if _alive(cur) and cur.scene_file_path == SESSION:
		var s3: SimState = cur.engine.state
		rec["status"] = s3.status
		rec["day"] = s3.get_day()
		rec["reached"] = s3.regions_reached
	if res == "ended":
		var sl: SimState = GameState.last_completed_state
		if sl != null:
			rec["status"] = sl.status
			rec["day"] = sl.get_day()
		await _finish(true, false)
	else:
		await _quit_to_menu()
	rec["secs"] = (Time.get_ticks_msec() - t0) / 1000
	rec["errors"] = _log.entries.size() - int(rec["errors_before"])
	rec["anoms"] = _anoms.size() - int(rec["anoms_before"])
	_runs.append(rec)
	print("[SOAK] RUN ", JSON.stringify(rec))


# ---------------------------------------------------------------------------------------------------------- perf

## `perf`: times the screens that hitched in the soak (World screen, Evolve, country panel, autosave, globe) on a
## mid-game state, as the call itself and as the frame that follows it (layout and drawing land there).
func _perf() -> void:
	_run_label = "perf"
	_set_phase("perf setup")
	var era: String = "modern"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("perf_era="):
			era = a.substr(9)
	GameState.suppress_era_intro = true
	GameState.career["last_era"] = era
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Perf", "archetype_id": "bacteria", "difficulty_id": "casual", "seed": 4242, "skip_origin_picker": true, "starting_region_id": "chn", "era": era}
	var gs: Node = (load(SESSION) as PackedScene).instantiate()
	get_tree().root.add_child(gs)
	get_tree().current_scene = gs
	await _wait_real(1.5)
	gs._set_speed(0)
	var e: SimEngine = gs.engine
	for nid in ["tr_air_1", "tr_water_1", "tr_air_2", "tr_water_2", "tr_bird_1", "ab_cold_1", "ab_heat_1", "ab_drug_1"]:
		e.state.mp = maxi(e.state.mp, 200)
		e.evolve(nid)
	for _t in range(6 * 320):
		e.step_tick()
		if e.state.tick % 30 == 0:
			e.collect_all_bubbles()
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()
	await _frames(10)
	print("[PERF] state day %d reached %d events %d snapshots %d" % [e.state.get_day(), e.state.regions_reached, e.state.event_log.size(), e.state.snapshots.size()])
	# HUD rolling counters: does the odometer's per-character width agree with the label's shaped width?
	for lbl_name in ["_lbl_infected_big", "_lbl_dead_big"]:
		for txt in ["1.41B DEAD", "7.70B DEAD", "999.9M DEAD", "14.8K INFECTED  ·  <0.1%", "12,345 DEAD"]:
			var lbl: Label = gs.get(lbl_name)
			var od: Control = lbl.get_node_or_null("Odometer")
			if od == null:
				continue
			var fnt: Font = od.font
			var fs: int = od.font_size
			var sum_w: float = 0.0
			for i in range(txt.length()):
				sum_w += fnt.get_char_size(txt.unicode_at(i), fs).x
			var str_w: float = fnt.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			var lab_w: float = lbl.get_theme_font("font").get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, lbl.get_theme_font_size("font_size")).x
			print("[PERF] odometer %s fs=%d label_fs=%d '%s': per-char %.1f  string %.1f  label-font string %.1f" % [lbl_name, fs, lbl.get_theme_font_size("font_size"), txt, sum_w, str_w, lab_w])
		var lbl2: Label = gs.get(lbl_name)
		print("[PERF] %s text '%s' size %.1f min %.1f" % [lbl_name, lbl2.text, lbl2.size.x, lbl2.get_minimum_size().x])
	for k in range(3):
		await _time_op("stats_overlay.open (Tab)", func(): gs.stats_overlay.open(e.state))
		await _time_op("stats_overlay sort INFECTED->DEAD", func(): (gs.stats_overlay._sort_btns["collapsed"] as Button).pressed.emit())
		await _time_op("stats_overlay.close", func(): gs.stats_overlay.close())
	for k in range(2):
		await _time_op("evolution_screen.open", func(): gs.evolution_screen.open(e, "symptoms"))
		await _time_op("evolution tab disease", func(): (gs.evolution_screen._tab_buttons["disease"]["btn"] as Button).pressed.emit())
		await _time_op("evolution_screen.close", func(): gs.evolution_screen.close())
	await _time_op("country_inspector.show_region(chn)", func(): gs.country_inspector.show_region("chn", e.state))
	await _time_op("country_inspector.show_region(usa)", func(): gs.country_inspector.show_region("usa", e.state))
	await _time_op("_save_autosave", func(): gs._save_autosave())
	await _time_op("_toggle_globe on", func(): gs._toggle_globe())
	await _time_op("_toggle_globe off", func(): gs._toggle_globe())
	await _time_op("_toggle_pause_modal", func(): gs._toggle_pause_modal())
	await _time_op("_toggle_pause_modal", func(): gs._toggle_pause_modal())
	await _time_op("map mode SPREAD", func(): gs._set_map_mode(3))


func _time_op(label: String, f: Callable) -> void:
	await get_tree().process_frame
	var t0: int = Time.get_ticks_usec()
	f.call()
	var t1: int = Time.get_ticks_usec()
	await get_tree().process_frame
	var t2: int = Time.get_ticks_usec()
	await get_tree().process_frame
	var t3: int = Time.get_ticks_usec()
	print("[PERF] %-40s call %6.1f ms   next frame %6.1f ms   frame after %6.1f ms" % [label, (t1 - t0) / 1000.0, (t2 - t1) / 1000.0, (t3 - t2) / 1000.0])


# -------------------------------------------------------------------------------------------------------- report

func _write_report() -> void:
	_log.mutex.lock()
	var entries: Array = _log.entries.duplicate()
	_log.mutex.unlock()
	var groups: Dictionary = {}
	for e in entries:
		var key: String = "%d|%s|%s|%s:%d|%s" % [int(e["type"]), str(e["code"]), str(e["why"]), str(e["file"]), int(e["line"]), str(e["bt"]).get_slice(" < ", 0)]
		if not groups.has(key):
			groups[key] = {"type": e["type"], "code": e["code"], "why": e["why"], "file": e["file"], "line": e["line"], "func": e["func"], "bt": e["bt"], "count": 0, "phases": {}}
		groups[key]["count"] = int(groups[key]["count"]) + 1
		var ph: Dictionary = groups[key]["phases"]
		ph[str(e["phase"])] = int(ph.get(str(e["phase"]), 0)) + 1
	var glist: Array = groups.values()
	glist.sort_custom(func(a, b): return int(a["count"]) > int(b["count"]))
	var rep: Dictionary = {"runs": _runs, "errors": glist, "anomalies": _anoms, "anom_counts": _anom_keys, "hitches": _hitches,
		"total_error_entries": entries.size(), "real_minutes": (Time.get_ticks_msec() - _t_start) / 60000.0}
	var f := FileAccess.open(_out.path_join("soak_report.json"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(rep, "  "))
		f.close()
	print("[SOAK] ======== REPORT  (%d error/warning entries, %d groups, %d anomalies, %d hitches)" % [entries.size(), glist.size(), _anoms.size(), _hitches.size()])
	for g in glist:
		var phs: Array = (g["phases"] as Dictionary).keys()
		print("[SOAK][ERR] x%d type=%d %s %s @ %s:%d %s\n      bt: %s\n      phases: %s" % [int(g["count"]), int(g["type"]), str(g["code"]), str(g["why"]), str(g["file"]), int(g["line"]), str(g["func"]), str(g["bt"]), ", ".join(PackedStringArray(phs.slice(0, 8)))])
	for a in _anoms:
		print("[SOAK][ANOM] ", a["kind"], " @ ", a["phase"], " :: ", a["detail"])
	for r in _runs:
		print("[SOAK][RUNS] ", JSON.stringify(r))
	print("[SOAK] report written to ", _out.path_join("soak_report.json"))
