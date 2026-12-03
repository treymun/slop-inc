extends Node

## Trailer v2 plate recorder. Each run stages ONE plate (a shot) of a real campaign and records it with Godot's
## movie writer; tools/trailer/edit2.py cuts the plates, the symptom tapes, captions and the score together.
##   godot --path . res://tools/trailer/trailer2.tscn --write-movie art_src/trailer/v2/<plate>/f.png \
##         --fixed-fps 30 --resolution 1920x1080 -- <plate>
## Plates: zero bloom routes e1919 e2019 etoday evolve globe cure collapse lastlight title
## The plate's own picture starts at frame HEAD (setup frames before it are black); edit2.py skips them.

const FPS: float = 30.0
const HEAD: int = 8
const SEED: int = 2040
const ORIGIN: String = "gbr"   # its first district is the English midlands: a lit city, not empty land

# plate -> seconds of picture (a little longer than it is used, for handles)
const DUR := {
	"zero": 4.4, "bloom": 3.0, "routes": 2.8, "e1919": 2.0, "e2019": 2.0, "etoday": 2.0, "evolve": 3.2,
	"globe": 3.6, "cure": 3.4, "collapse": 5.4, "lastlight": 2.4, "title": 7.6,
}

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
	_stats.append({"day": st.get_day(), "inf": st.global_active, "dead": st.global_collapsed, "reached": st.regions_reached,
		"cure": st.research_progress, "date": str(gs._date_lbl.text) if gs._date_lbl != null else ""})


func _write_stats() -> void:
	var path: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else ""
	if path == "":
		return
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(_stats))
	f.close()


# ------------------------------------------------------------------------------------------- setup
func _session(era: String, origin: String, difficulty: String = "casual", archetype: String = "virus") -> void:
	GameState.pending_campaign_config = {"strain_name": "SLOP-1", "archetype_id": archetype, "difficulty_id": difficulty,
		"seed": SEED, "skip_origin_picker": false, "era": era}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	gs._launch_campaign_with_origin(origin)
	engine = gs.engine
	gs._last_autosave_day = 1 << 30
	gs._hud_layer.visible = false
	engine.state.mp = 60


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
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()


func _uv(lon: float, lat: float) -> Vector2:
	return Vector2((lon + 180.0) / 360.0, (82.5 - lat) / 139.0)


func _setup() -> void:
	match plate:
		"zero":
			_session("modern", ORIGIN)
			_sim_until(func(): return float(engine.state.regions[ORIGIN]["active"]) >= 40.0, 200)
			# as close as the map holds up (past ~8x its procedural street grid shows as squares): one town
			var e0: Vector2 = Vector2(0.49456, 0.20252)
			_cam_keys = [[0.0, e0 + Vector2(0.006, 0.004), 6.8], [4.4, e0 + Vector2(0.0, 0.001), 8.0]]
			_timelapse = 3
			gs.map_view.label_clip_left = 1.0e9   # no country names over the first town
		"bloom":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.regions_reached >= 3, 400)
			_cam_keys = [[0.0, _uv(-1.5, 53.0), 4.6], [3.0, _uv(6.0, 49.0), 2.2]]
			_timelapse = 6
		"routes":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.regions_reached >= 13, 600)   # between the bloom and evolve shots, so the trailer's day counter only climbs
			_cam_keys = [[0.0, _uv(8.0, 38.5), 4.8], [2.8, _uv(17.0, 37.0), 5.2]]
			gs._set_speed(4)
		"e1919":
			_session("e1919", "fra")
			_sim_until(func(): return engine.state.regions_reached >= 7, 500)
			_cam_keys = [[0.0, _uv(6.0, 47.0), 2.55], [2.0, _uv(11.0, 47.0), 2.7]]
			gs._set_speed(4)
		"e2019":
			_session("e2019", "usa")
			_sim_until(func(): return engine.state.regions_reached >= 6, 500)
			_cam_keys = [[0.0, _uv(-92.0, 38.0), 2.45], [2.0, _uv(-86.0, 38.5), 2.6]]
			gs._set_speed(4)
		"etoday":
			_session("modern", "chn")
			_sim_until(func(): return engine.state.regions_reached >= 12, 500)
			_cam_keys = [[0.0, _uv(98.0, 31.0), 2.6], [2.0, _uv(103.0, 31.5), 2.75]]   # China right of centre, clear of the year
			gs._set_speed(4)
		"evolve":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.regions_reached >= 18, 600)
			engine.state.mp = 140
			gs._set_speed(0)
			gs.evolution_screen.open(engine, "symptoms")
		"globe":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.global_active >= engine.state.total_pop * 0.35, 900)
			gs._toggle_globe()
			gs.globe_view.face_uv(_uv(42.0, 24.0), false)
			gs._set_speed(4)
		"cure":
			# the Cure goes out while the plague still holds most of the world (staged: deployed early, as the
			# screenshot tool does), so its cyan fronts visibly eat into the red
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.global_active >= engine.state.total_pop * 0.30, 900)
			engine.state.research_discovered = true
			engine.state.research_mobilized = true
			engine.state.research_progress = 100.0
			engine.state.research_points = engine.state.cure_requirement
			engine.state.research_deployed = true
			engine.state.cure_deploy_ticks = 0
			_sim_until(func(): return false, 6)
			_cam_keys = [[0.0, _uv(5.0, 30.0), 1.3], [3.4, _uv(12.0, 31.0), 1.42]]
			_timelapse = 2
		"collapse":
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.global_collapsed >= engine.state.total_pop * 0.14, 1600)
			_focus_rid = _burning_region()
			var d: Dictionary = gs.sim_data.region_by_id[_focus_rid]
			var c := Vector2(float(d["uv_center"][0]), float(d["uv_center"][1]))
			# a slow push into a burning country while its towns go out (no title card: the trailer's own text leads)
			_cam_keys = [[0.0, c + Vector2(-0.03, -0.012), 2.1], [5.4, c, 3.0]]
			_timelapse = 1
			gs._set_speed(4)
		"lastlight":
			# the world going dark: wide, while the death fronts sweep the last lit countries
			_session("modern", ORIGIN)
			_sim_until(func(): return engine.state.global_collapsed >= engine.state.total_pop * 0.22, 2200)
			_cam_keys = [[0.0, _uv(60.0, 28.0), 1.75], [2.4, _uv(66.0, 27.0), 1.6]]
			_timelapse = 18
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
			if _at(t, 0.9):
				_hover(ev, "sy_coughing")
			elif _at(t, 2.0):
				_hover(ev, "sy_seizures")
		"globe":
			gs.globe_view._t_yaw -= 0.0035
			gs.globe_view._t_dist = lerpf(3.25, 2.55, clampf(t / 3.6, 0.0, 1.0))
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
	_t_eras.text = "1919   ·   2019   ·   TODAY"
	_t_eras.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_eras.add_theme_font_override("font", ThemeFactory.font_mono())
	_t_eras.add_theme_font_size_override("font_size", 22)
	_t_eras.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON_HOT)
	_title.add_child(_t_eras)
	_t_genre = Label.new()
	_t_genre.text = "A GLOBAL OUTBREAK STRATEGY GAME"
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
	_black.color.a = smoothstep(6.7, 7.5, t)
