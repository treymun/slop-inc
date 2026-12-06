extends Node

## Trailer v3 plate recorder (6.10: the Revenant). Each run stages ONE plate (a shot) of a real campaign and records
## it with Godot's movie writer; tools/trailer/edit3.py cuts the plates, tapes, specimens, captions and score together.
##   GODOT=<godot> sh tools/trailer/record3.sh <appdata> <plate ...>
## Plates: zero bloom e1919 e2019 etoday evolve rise horde globe cure collapse lastlight title
## The plate's own picture starts at frame HEAD (setup frames before it are black); edit2.py skips them.

const FPS: float = 30.0
const HEAD: int = 8
const SEED: int = 2040
const ORIGIN: String = "gbr"   # its first district is the English midlands: a lit city, not empty land

# plate -> seconds of picture (a little longer than it is used, for handles)
const DUR := {
	"zero": 4.4, "bloom": 3.4, "e1919": 1.6, "e2019": 1.6, "etoday": 1.6, "evolve": 3.4,
	"rise": 4.0, "horde": 3.6, "globe": 3.6, "cure": 3.6, "collapse": 3.4, "lastlight": 2.4, "title": 10.2,
}
const REV_SEED: int = 38919   # a Revenant game (China) the bot wins: the dead walk by day ~300

var plate: String = "zero"
var gs: Node = null
var engine: SimEngine = null
var _frame: int = 0
var _layer: CanvasLayer
var _black: ColorRect
var _bot_rng := RandomNumberGenerator.new()
var _strategy: String = "virus_chaos"
var _cam_keys: Array = []      # [[t, Vector2 uv, zoom], ...] eased between
var _timelapse: int = 0         # extra sim ticks per frame
var _globe_spin: float = 0.0
var _focus_rid: String = ""
var _title: Control = null


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	plate = args[0] if args.size() > 0 else "zero"
	# recorded at a 1920x1080 base (tools/trailer/record2.sh writes an override.cfg); the UI keeps its usual 1600x900 proportions
	get_tree().root.content_scale_factor = get_viewport().get_visible_rect().size.y / 900.0
	_bot_rng.seed = 5
	GameState.suppress_era_intro = true
	GameState.pending_loaded_state = null
	GameState.settings["cinematics"] = false
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["music_volume"] = 0.0
	GameState.settings["sfx_volume"] = 0.8
	GameState.settings["traffic"] = "full"
	GameState.settings["daynight"] = false
	GameState.settings["bloom"] = true
	GameState.settings["film_grain"] = false
	GameState.settings["weather"] = false   # its dark cloud bands read as smudges at trailer framing
	GameState.apply_settings()
	_layer = CanvasLayer.new()
	_layer.layer = 250
	add_child(_layer)
	_black = ColorRect.new()
	_black.color = Color(0, 0, 0, 1)
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_black)


func _process(_delta: float) -> void:
	if _frame == 1:
		_setup()
	elif _frame >= HEAD:
		var t: float = float(_frame - HEAD) / FPS
		if _frame == HEAD:
			_black.color.a = 0.0
		_tick(t)
		_log_stats()
		if t >= float(DUR.get(plate, 3.0)):
			_write_stats()
			get_tree().quit()
	_frame += 1


# Per-frame game figures for the trailer's live counter (edit2.py reads <plate>/stats.json)
var _stats: Array = []


func _log_stats() -> void:
	if engine == null:
		_stats.append({})
		return
	var st: SimState = engine.state
	_stats.append({"day": st.get_day(), "inf": st.global_active, "dead": st.global_collapsed + st.global_risen,
		"risen": st.global_risen, "reached": st.regions_reached,
		"cure": st.research_progress, "date": str(gs._date_lbl.text) if gs._date_lbl != null else ""})


func _write_stats() -> void:
	var path: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else ""
	if path == "":
		return
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(_stats))
	f.close()


# ------------------------------------------------------------------------------------------- setup
func _session(era: String, origin: String, difficulty: String = "casual", archetype: String = "virus", seed: int = SEED) -> void:
	GameState.pending_campaign_config = {"strain_name": "SLOP-1" if archetype != "revenant" else "LAZARUS", "archetype_id": archetype,
		"difficulty_id": difficulty, "seed": seed, "skip_origin_picker": false, "era": era}
	_strategy = "revenant_rise" if archetype == "revenant" else "virus_chaos"
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	gs._launch_campaign_with_origin(origin)
	engine = gs.engine
	gs._last_autosave_day = 1 << 30
	gs._hud_layer.visible = false
	engine.state.mp = 60


func _rev(origin: String = "chn") -> void:
	_session("modern", origin, "standard", "revenant", REV_SEED)


func _sim_until(cond: Callable, max_days: int) -> void:
	var start_day: int = engine.state.get_day()
	while engine.state.status == "ongoing" and not cond.call() and engine.state.get_day() - start_day < max_days:
		engine.step_tick()
		if engine.state.tick % 6 == 0:
			BalanceBot.click_bubbles(engine, _bot_rng)
		if engine.state.tick % 12 == 0:
			BalanceBot.act(engine, _strategy)
		if engine.state.tick % 6 == 0:
			gs.map_view.take_day_snapshot()
	engine.state.collectibles.clear()
	gs.map_view.sim_state = engine.state
	gs.map_view._last_bound_state = null   # snap the coverage to the staged day instead of growing it in on camera
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()


func _uv(lon: float, lat: float) -> Vector2:
	return Vector2((lon + 180.0) / 360.0, (82.5 - lat) / 139.0)


func _risen_frac() -> float:
	return engine.state.global_risen / maxf(1.0, engine.state.total_pop)


## The country where the most of the dead walk (big, lit countries preferred): the camera's mark for the horde shots.
func _horde_region() -> String:
	var best: String = "chn"
	var best_v: float = -1.0
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = engine.state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var v: float = float(rs.get("risen", 0.0)) / pop * sqrt(pop / 1.0e7) * (1.4 if int(r_def["label_tier"]) == 1 else 1.0)
		if v > best_v:
			best_v = v
			best = rid
	return best


func _region_uv(rid: String) -> Vector2:
	var d: Dictionary = gs.sim_data.region_by_id[rid]
	return Vector2(float(d["uv_center"][0]), float(d["uv_center"][1]))


func _setup() -> void:
	match plate:
		"zero":
			_session("modern", ORIGIN)
			_sim_until(func(): return float(engine.state.regions[ORIGIN]["active"]) >= 40.0, 200)
			var e0: Vector2 = Vector2(0.49456, 0.20252)
			_cam_keys = [[0.0, e0 + Vector2(0.006, 0.004), 6.8], [4.4, e0 + Vector2(0.0, 0.001), 8.0]]
			_timelapse = 3
			gs.map_view.label_clip_left = 1.0e9
		"bloom":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.regions_reached >= 3, 400)
			_cam_keys = [[0.0, _uv(-1.5, 53.0), 4.6], [3.4, _uv(7.0, 48.5), 2.0]]
			_timelapse = 6
		"e1919":
			_session("e1919", "fra")
			_sim_until(func(): return engine.state.regions_reached >= 7, 500)
			_cam_keys = [[0.0, _uv(6.0, 47.0), 2.55], [1.6, _uv(10.0, 47.0), 2.7]]
			gs._set_speed(4)
		"e2019":
			_session("e2019", "usa")
			_sim_until(func(): return engine.state.regions_reached >= 6, 500)
			_cam_keys = [[0.0, _uv(-92.0, 38.0), 2.45], [1.6, _uv(-87.0, 38.5), 2.6]]
			gs._set_speed(4)
		"etoday":
			_session("modern", "chn")
			_sim_until(func(): return engine.state.regions_reached >= 12, 500)
			_cam_keys = [[0.0, _uv(98.0, 31.0), 2.6], [1.6, _uv(102.0, 31.5), 2.75]]
			gs._set_speed(4)
		"evolve":
			# the Revenant's own UNDEATH tree, its trait tapes playing in the monitor
			_rev()
			_sim_until(func(): return engine.state.regions_reached >= 30, 600)
			# most of the tree evolved (in prerequisite order, cheapest lines first), the capstone still to buy
			for nid in ["ab_rev_hunger_1", "ab_rev_hunger_2", "ab_rev_frenzy", "ab_rev_carrier_bite", "ab_rev_restless",
					"ab_rev_quickening", "ab_rev_unquiet_graves", "ab_rev_mass_graves", "ab_rev_rigor", "ab_rev_ironbone",
					"ab_rev_embalmed", "ab_rev_horde", "ab_rev_pack", "ab_rev_ghost_ships"]:
				engine.state.mp = 999
				engine.evolve(nid)
			engine.state.mp = 160
			gs._set_speed(0)
			gs.evolution_screen.open(engine, "undeath")
		"rise":
			# close over the country where the dead walk thickest: the green swarm crawls over the ash
			_rev()
			_sim_until(func(): return _risen_frac() >= 0.006, 900)
			var c: Vector2 = _region_uv(_horde_region())
			_cam_keys = [[0.0, c + Vector2(-0.012, -0.006), 2.5], [4.0, c + Vector2(0.004, 0.0), 3.2]]
			_timelapse = 1
			gs._set_speed(4)
		"horde":
			# wide: hordes marching over borders and ghost ships drifting across the sea lanes
			_rev()
			_sim_until(func(): return _risen_frac() >= 0.16, 1200)
			var c2: Vector2 = _region_uv(_horde_region())
			_cam_keys = [[0.0, c2 + Vector2(0.03, 0.01), 1.7], [3.6, c2 + Vector2(0.05, 0.012), 1.85]]
			_timelapse = 0
			gs._set_speed(2)   # the Uprising's peak passes in days: hold it, let the hordes and ships move
		"globe":
			_rev()
			_sim_until(func(): return _risen_frac() >= 0.20, 1200)
			gs._toggle_globe()
			gs.globe_view.face_uv(_region_uv(_horde_region()), false)
			_timelapse = 1
			gs._set_speed(4)
		"cure":
			# the Cure goes out and sweeps the living cyan: the green dead walk on through it
			_rev()
			_sim_until(func(): return _risen_frac() >= 0.10, 1200)
			engine.state.research_discovered = true
			engine.state.research_mobilized = true
			engine.state.research_progress = 100.0
			engine.state.research_points = engine.state.cure_requirement
			engine.state.research_deployed = true
			engine.state.cure_deploy_ticks = 0
			_sim_until(func(): return false, 5)
			var c3: Vector2 = _region_uv(_horde_region())
			_cam_keys = [[0.0, c3 + Vector2(-0.02, 0.0), 2.3], [3.6, c3 + Vector2(0.0, 0.004), 2.6]]
			_timelapse = 0
			gs._set_speed(2)
		"collapse":
			# down at street level over Beijing at the Uprising's peak: the dead crawl the city as its lights go out
			_rev()
			_sim_until(func(): return _risen_frac() >= 0.16, 1200)
			var bj: Vector2 = _uv(116.40, 39.90)
			_cam_keys = [[0.0, bj + Vector2(-0.004, 0.003), 5.2], [3.4, bj + Vector2(0.0, 0.001), 6.4]]
			_timelapse = 0
			gs._set_speed(2)
			gs.map_view.label_clip_left = 1.0e9
		"lastlight":
			_rev()
			_sim_until(func(): return engine.state.global_collapsed + engine.state.global_risen >= engine.state.total_pop * 0.80, 2200)
			_cam_keys = [[0.0, _uv(70.0, 30.0), 1.75], [2.4, _uv(78.0, 29.0), 1.6]]
			_timelapse = 14
		"title":
			_session("modern", ORIGIN)
			_build_title()
	if not _cam_keys.is_empty():
		_apply_cam(0.0)


# ------------------------------------------------------------------------------------------- per frame
func _tick(t: float) -> void:
	if engine != null and _timelapse > 0 and engine.state.status == "ongoing":
		for _k in range(_timelapse):
			engine.step_tick()
			if engine.state.tick % 6 == 0:
				BalanceBot.click_bubbles(engine, _bot_rng)
			if engine.state.tick % 12 == 0:
				BalanceBot.act(engine, _strategy)
		engine.state.collectibles.clear()
		gs.map_view.refresh_gpu_state()
		gs._refresh_hud()
	if not _cam_keys.is_empty():
		_apply_cam(t)
	match plate:
		"evolve":
			var ev: EvolutionScreen = gs.evolution_screen
			if _at(t, 0.5):
				_hover(ev, "ab_rev_hunger_1")
			elif _at(t, 1.6):
				_hover(ev, "ab_rev_ghost_ships")
			elif _at(t, 2.6):
				_hover(ev, "ab_rev_dead_tide")
		"globe":
			gs.globe_view._t_yaw -= 0.0035
			gs.globe_view._t_dist = lerpf(3.25, 2.45, clampf(t / 3.6, 0.0, 1.0))
		"collapse":
			pass
		"title":
			_animate_title(t)


func _at(t: float, at_s: float) -> bool:
	return absf(t - at_s) < 0.5 / FPS


func _apply_cam(t: float) -> void:
	var a: Array = _cam_keys[0]
	var b: Array = _cam_keys[_cam_keys.size() - 1]
	for i in range(_cam_keys.size() - 1):
		if t >= float(_cam_keys[i][0]) and t <= float(_cam_keys[i + 1][0]):
			a = _cam_keys[i]
			b = _cam_keys[i + 1]
			break
	var span: float = maxf(0.001, float(b[0]) - float(a[0]))
	var u: float = clampf((t - float(a[0])) / span, 0.0, 1.0)
	u = u * u * (3.0 - 2.0 * u)
	var mv = gs.map_view
	var c: Vector2 = (a[1] as Vector2).lerp(b[1], u)
	var z: float = lerpf(float(a[2]), float(b[2]), u)
	if mv.cinematic_active():
		return
	mv.cam_center = c
	mv.target_cam_center = c
	mv.zoom = z
	mv.target_zoom = z


func _hover(ev: EvolutionScreen, nid: String) -> void:
	ev._graph_canvas.hovered_id = nid
	ev.hovered_node_id = nid
	ev._update_tape(nid)


func _burning_region() -> String:
	var best: String = ORIGIN
	var best_v: float = -1.0
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = engine.state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var dead_r: float = float(rs["collapsed"]) / pop
		var sick_r: float = float(rs["active"]) / pop
		if rid == ORIGIN or dead_r < 0.06 or dead_r > 0.5 or sick_r < 0.2 or pop < 3.5e7:
			continue
		var v: float = sick_r * (0.2 + dead_r) * (1.6 if int(r_def["label_tier"]) == 1 else 1.0)
		if v > best_v:
			best_v = v
			best = rid
	return best


## A big, well-lit country most of the way to dead: its last lights go out on camera.
func _dying_city_region() -> String:
	var best: String = ORIGIN
	var best_v: float = -1.0
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = engine.state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var dead_r: float = float(rs["collapsed"]) / pop
		if dead_r < 0.45 or dead_r > 0.93 or pop < 2.0e7:
			continue
		var v: float = dead_r * (1.5 if int(r_def["label_tier"]) == 1 else 1.0) * float(r_def.get("infrastructure", 0.5))
		if v > best_v:
			best_v = v
			best = rid
	return best


# ------------------------------------------------------------------------------------------- title
var _t_row: HBoxContainer
var _t_slop: Label
var _t_inc: Label
var _t_sub: Label
var _t_eras: Label
var _t_genre: Label
var _emb: Control


func _build_title() -> void:
	gs.visible = false
	var bg := ThemeFactory.make_backdrop(Color(0.45, 0.06, 0.09, 0.16))
	_layer.add_child(bg)
	_layer.move_child(bg, 0)
	_title = VBoxContainer.new()
	_title.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_title.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_title.grow_vertical = Control.GROW_DIRECTION_BOTH
	(_title as VBoxContainer).alignment = BoxContainer.ALIGNMENT_CENTER
	(_title as VBoxContainer).add_theme_constant_override("separation", 10)
	_layer.add_child(_title)
	var MM: GDScript = load("res://src/scenes/MainMenu.gd")
	var emb_cls = MM.get_script_constant_map().get("_CladeEmblem")
	if emb_cls != null:
		_emb = emb_cls.new()
		_emb.custom_minimum_size = Vector2(120, 120)
		_emb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_title.add_child(_emb)
	_t_row = HBoxContainer.new()
	_t_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_t_row.add_theme_constant_override("separation", 30)
	_title.add_child(_t_row)
	_t_slop = Label.new()
	_t_slop.text = "SLOP"
	_t_inc = Label.new()
	_t_inc.text = "INC"
	for l in [_t_slop, _t_inc]:
		l.add_theme_font_override("font", ThemeFactory.font_display_bold())
		l.add_theme_font_size_override("font_size", 176)
		_t_row.add_child(l)
	_t_slop.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_t_inc.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON)
	_t_sub = Label.new()
	_t_sub.text = "EVOLVE.    SPREAD.    END IT."
	_t_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_sub.add_theme_font_override("font", ThemeFactory.font_caps())
	_t_sub.add_theme_font_size_override("font_size", 30)
	_t_sub.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.8))
	_title.add_child(_t_sub)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 18)
	_title.add_child(gap)
	_t_eras = Label.new()
	_t_eras.text = "SIX PATHOGENS   ·   THREE ERAS   ·   NOW WITH THE REVENANT"
	_t_eras.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_eras.add_theme_font_override("font", ThemeFactory.font_mono())
	_t_eras.add_theme_font_size_override("font_size", 22)
	_t_eras.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	_title.add_child(_t_eras)
	_t_genre = Label.new()
	_t_genre.text = "FREE ON WINDOWS AND IN YOUR BROWSER   ·   TREYMUN.GITHUB.IO/SLOP-INC"
	_t_genre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_genre.add_theme_font_override("font", ThemeFactory.font_mono())
	_t_genre.add_theme_font_size_override("font_size", 17)
	_t_genre.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT_MUTED, 0.9))
	_title.add_child(_t_genre)
	for c in [_emb, _t_row, _t_sub, _t_eras, _t_genre]:
		if c != null:
			c.modulate.a = 0.0


func _animate_title(t: float) -> void:
	_title.pivot_offset = _title.size * 0.5
	# the logo lands on the final hit: in from 112% with a flash, then a slow push
	var land: float = clampf(t / 0.22, 0.0, 1.0)
	var s: float = lerpf(1.12, 1.0, 1.0 - pow(1.0 - land, 3.0)) + 0.012 * t
	_title.scale = Vector2(s, s)
	_t_row.modulate.a = land
	if _emb != null:
		_emb.modulate.a = land
	# the INC glitches red for a few frames now and then
	var g: bool = (t > 0.25 and t < 0.32) or (t > 2.6 and t < 2.65) or (t > 4.9 and t < 4.95)
	_t_inc.modulate = Color(2.0, 0.7, 0.7, 1.0) if g else Color.WHITE
	_t_row.position.x = (8.0 if g else 0.0)
	_t_sub.modulate.a = smoothstep(1.1, 1.7, t)
	_t_eras.modulate.a = smoothstep(2.4, 3.0, t)
	_t_genre.modulate.a = smoothstep(2.8, 3.4, t)
	# fade to black at the very end
	_black.color.a = smoothstep(9.4, 10.2, t)
