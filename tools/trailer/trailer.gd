extends Node

## Trailer director: stages a real campaign through a fixed shot list for Godot's movie writer.
## Record (scratch APPDATA so the player's saves are untouched):
##   godot --path . tools/trailer/trailer.tscn --write-movie art_src/trailer/raw/f.png --fixed-fps 30 --resolution 1920x1080
## The timeline is frame-exact (movie mode steps 1/30 s per frame), so tools/trailer/edit.py can lay the score on top.

const FPS: float = 30.0
const ORIGIN: String = "bra"
const STRATEGY: Array = ["virus", "virus_chaos"]

# Shot list: [start_s, end_s, id]. Cuts are placed on the score's hits (see edit.py / music envelope).
var SHOTS: Array = [
	[0.0, 3.0, "title"],      # title lands on the first hit (~1.0 s)
	[3.0, 9.0, "zero"],       # quiet build
	[9.0, 13.0, "spread"],    # hit at 9.0
	[13.0, 17.0, "evolve"],
	[17.0, 21.0, "routes"],   # big hit at 17.0: ships and planes on their lanes, close up
	[21.0, 26.6, "collapse"], # hit at 21.0, loudest stretch
	[26.6, 30.0, "end"],      # score rings out
]
# Extra sim ticks per frame on top of the session's own speed: a time-lapse so spread and deaths visibly bloom
var TIMELAPSE: Dictionary = {"zero": 3, "spread": 1, "routes": 0, "collapse": 1}
var _collapse_id: String = ""
var _tl_rng := RandomNumberGenerator.new()
var CAPTIONS: Dictionary = {
	"zero": "IT STARTS WITH ONE",
	"spread": "IT TRAVELS",
	"evolve": "IT EVOLVES",
	"routes": "NOWHERE IS SAFE",
	"collapse": "EIGHT BILLION HOSTS",
}

var gs: Node
var engine: SimEngine
var rng := RandomNumberGenerator.new()
var _frame: int = 0
var _shot: String = ""
var _layer: CanvasLayer
var _black: ColorRect
var _static: ColorRect
var _cap: Label
var _title_box: Control
var _t_slop: Label
var _t_inc: Label
var _t_sub: Label
var _t_genre: Label
var _day: Label
var _bar: ColorRect
var _shot_t0: float = 0.0


func _ready() -> void:
	GameState.pending_loaded_state = null
	GameState.settings["cinematics"] = false   # only the director's own cinematic (collapse shot) may move the camera
	GameState.settings["show_hover_tooltip"] = false
	GameState.settings["music_volume"] = 0.0
	GameState.settings["sfx_volume"] = 0.7
	GameState.settings["traffic"] = "full"
	GameState.settings["daynight"] = false   # the night-lights look everywhere, all trailer long
	AudioManager.apply_volumes()
	GameState.pending_campaign_config = {"strain_name": "SLOP-1", "archetype_id": STRATEGY[0], "difficulty_id": "standard", "seed": 2027, "skip_origin_picker": false}
	gs = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	_build_overlay()
	rng.seed = 17


func _build_overlay() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 250
	add_child(_layer)
	_black = ColorRect.new()
	_black.color = Color(0, 0, 0, 1)
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_black)
	# VHS static burst used on every cut (ties the trailer to the tapes)
	_static = ColorRect.new()
	_static.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_static.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform float amt = 0.0;
uniform float seed = 0.0;
float h(vec2 p){ p = fract(p * vec2(443.9, 441.4) + seed); p += dot(p, p.yx + 19.19); return fract((p.x + p.y) * p.x); }
void fragment(){
	vec2 g = floor(FRAGCOORD.xy / vec2(3.0, 2.0));
	float n = h(g);
	float band = step(0.82, h(vec2(floor(FRAGCOORD.y / 9.0), seed)));
	vec3 c = vec3(n) * vec3(0.92, 0.96, 1.0);
	c = mix(c, vec3(1.0), band * 0.5);
	COLOR = vec4(c, amt * (0.65 + 0.35 * n));
}"""
	var m := ShaderMaterial.new()
	m.shader = sh
	_static.material = m
	_layer.add_child(_static)
	# lower-third caption
	_cap = Label.new()
	_cap.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_cap.add_theme_font_size_override("font_size", 54)
	_cap.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_cap.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_cap.add_theme_constant_override("outline_size", 10)
	_cap.anchor_left = 0.0
	_cap.anchor_top = 1.0
	_cap.anchor_bottom = 1.0
	_cap.offset_left = 70
	_cap.offset_top = -170
	_cap.offset_bottom = -100
	_cap.modulate.a = 0.0
	_layer.add_child(_cap)
	# title lockup
	_title_box = VBoxContainer.new()
	_title_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_title_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_title_box.grow_vertical = Control.GROW_DIRECTION_BOTH
	(_title_box as VBoxContainer).alignment = BoxContainer.ALIGNMENT_CENTER
	(_title_box as VBoxContainer).add_theme_constant_override("separation", 6)
	_layer.add_child(_title_box)
	var MM: GDScript = load("res://src/scenes/MainMenu.gd")
	var emb_cls = MM.get_script_constant_map().get("_CladeEmblem")
	if emb_cls != null:
		var emb: Control = emb_cls.new()
		emb.custom_minimum_size = Vector2(118, 118)
		emb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_title_box.add_child(emb)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 26)
	_title_box.add_child(row)
	_t_slop = Label.new()
	_t_slop.text = "SLOP"
	_t_inc = Label.new()
	_t_inc.text = "INC"
	for l in [_t_slop, _t_inc]:
		l.add_theme_font_override("font", ThemeFactory.font_display_bold())
		l.add_theme_font_size_override("font_size", 168)
		row.add_child(l)
	_t_slop.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	_t_inc.add_theme_color_override("font_color", ThemeFactory.COL_CRIMSON)
	_t_sub = Label.new()
	_t_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_sub.add_theme_font_override("font", ThemeFactory.font_caps())
	_t_sub.add_theme_font_size_override("font_size", 30)
	_t_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_title_box.add_child(_t_sub)
	_t_genre = Label.new()
	_t_genre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_t_genre.add_theme_font_override("font", ThemeFactory.font_mono())
	_t_genre.add_theme_font_size_override("font_size", 18)
	_t_genre.add_theme_color_override("font_color", Color(0.6, 0.58, 0.55, 0.8))
	_title_box.add_child(_t_genre)
	_title_box.modulate.a = 0.0
	# live day counter under each caption
	_day = Label.new()
	_day.add_theme_font_override("font", ThemeFactory.font_mono())
	_day.add_theme_font_size_override("font_size", 20)
	_day.add_theme_color_override("font_color", Color(0.95, 0.42, 0.36, 0.95))
	_day.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_day.add_theme_constant_override("outline_size", 6)
	_day.anchor_top = 1.0
	_day.anchor_bottom = 1.0
	_day.offset_left = 74
	_day.offset_top = -102
	_day.offset_bottom = -76
	_day.modulate.a = 0.0
	_layer.add_child(_day)
	_bar = ColorRect.new()
	_bar.color = ThemeFactory.COL_CRIMSON
	_bar.anchor_top = 1.0
	_bar.anchor_bottom = 1.0
	_bar.offset_left = 52
	_bar.offset_right = 58
	_bar.offset_top = -164
	_bar.offset_bottom = -78
	_bar.modulate.a = 0.0
	_layer.add_child(_bar)


# ------------------------------------------------------------------ simulation helpers
func _step_until(cond: Callable, max_days: int) -> void:
	var start_day: int = engine.state.get_day()
	var r := RandomNumberGenerator.new()
	r.seed = 5
	while engine.state.status == "ongoing" and not cond.call() and engine.state.get_day() - start_day < max_days:
		engine.step_tick()
		if engine.state.tick % 6 == 0:
			BalanceBot.click_bubbles(engine, r)
		if engine.state.tick % 12 == 0:
			BalanceBot.act(engine, STRATEGY[1])
	gs.map_view.refresh_gpu_state()
	gs._refresh_hud()


func _snap_cam(c: Vector2, z: float) -> void:
	var mv = gs.map_view
	mv.cam_center = c
	mv.target_cam_center = c
	mv.zoom = z
	mv.target_zoom = z


func _cut_static() -> void:
	(_static.material as ShaderMaterial).set_shader_parameter("amt", 1.0)


# ------------------------------------------------------------------ shots
func _enter(shot: String) -> void:
	_shot = shot
	_shot_t0 = float(_frame) / FPS
	_cut_static()
	_cap.text = CAPTIONS.get(shot, "")
	_cap.modulate.a = 0.0
	match shot:
		"title":
			_black.color.a = 1.0
			_t_sub.text = "ONE HOST IS ALL IT TAKES"
			_t_genre.text = ""
		"zero":
			_title_box.modulate.a = 0.0
			_black.color.a = 0.0
			gs._launch_campaign_with_origin(ORIGIN)
			engine = gs.engine
			gs._last_autosave_day = 1 << 30
			_step_until(func(): return float(engine.state.regions[ORIGIN]["active"]) >= 2500.0, 160)
			gs._hud_layer.visible = false
			var c: Dictionary = gs.sim_data.region_by_id[ORIGIN]
			var city: Array = c["districts"][0]
			_snap_cam(Vector2(float(city[0]), float(city[1])) + Vector2(0.01, -0.012), 5.4)
			gs.map_view.target_cam_center = Vector2(float(c["uv_center"][0]), float(c["uv_center"][1]))
			gs.map_view.target_zoom = 3.4
			gs._set_speed(4)
		"spread":
			_step_until(func(): return engine.state.regions_reached >= 45, 400)
			gs._hud_layer.visible = true
			_snap_cam(Vector2(0.50, 0.36), 2.7)
			gs.map_view.target_cam_center = Vector2(0.52, 0.42)
			gs.map_view.target_zoom = 1.12
			gs._set_speed(4)
		"evolve":
			gs._set_speed(0)
			gs.evolution_screen.open(engine, "symptoms")
		"routes":
			gs.evolution_screen.close()
			# Same moment as the evolution shot (lanes still busy, not yet drowned in red): Gibraltar to Italy, close
			_snap_cam(Vector2(0.488, 0.318), 5.2)
			gs.map_view.target_cam_center = Vector2(0.532, 0.300)
			gs.map_view.target_zoom = 4.6
			gs._set_speed(3)
		"collapse":
			_step_until(func(): return engine.state.global_collapsed >= engine.state.total_pop * 0.12, 400)
			_collapse_id = _burning_region()
			var d: Dictionary = gs.sim_data.region_by_id[_collapse_id]
			# Wide on the red-and-black world first; the "NATION COLLAPSED" cinematic then punches in
			_snap_cam(Vector2(0.56, 0.38), 1.35)
			gs.map_view.target_cam_center = Vector2(float(d["uv_center"][0]), float(d["uv_center"][1]))
			gs.map_view.target_zoom = 1.7
			gs._set_speed(4)
		"end":
			gs._set_speed(0)
			_t_sub.text = "EVOLVE.   SPREAD.   END IT."
			_t_genre.text = "A GLOBAL OUTBREAK STRATEGY GAME"


## A big country in the middle of collapsing: lots of sick AND lots of dead (fires, smoke, red fronts).
func _burning_region() -> String:
	var best: String = ORIGIN
	var best_v: float = -1.0
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = engine.state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var dead_r: float = float(rs["collapsed"]) / pop
		var sick_r: float = float(rs["active"]) / pop
		if rid == ORIGIN or dead_r < 0.08 or dead_r > 0.5 or sick_r < 0.25 or pop < 4.0e7:
			continue
		var v: float = sick_r * (0.2 + dead_r) * (1.5 if int(r_def["label_tier"]) == 1 else 1.0)
		if v > best_v:
			best_v = v
			best = rid
	return best if best_v > 0.0 else _most_dead_region()


func _most_dead_region() -> String:
	var best: String = ORIGIN
	var best_v: float = -1.0
	for r_def in gs.sim_data.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = engine.state.regions[rid]
		var pop: float = maxf(1.0, float(rs["pop"]))
		var v: float = float(rs["collapsed"]) / pop * (1.0 if float(rs["pop"]) > 2.0e7 else 0.3)
		if int(r_def["label_tier"]) == 1:
			v *= 1.4
		if v > best_v:
			best_v = v
			best = rid
	return best


func _process(_delta: float) -> void:
	var t: float = float(_frame) / FPS
	# which shot are we in?
	for s in SHOTS:
		if t >= float(s[0]) and t < float(s[1]) and str(s[2]) != _shot:
			if _frame > 2 or str(s[2]) == "title":
				_enter(str(s[2]))
			break
	var lt: float = t - _shot_t0
	var tl: int = int(TIMELAPSE.get(_shot, 0))
	if tl > 0 and engine != null and engine.state.status == "ongoing":
		for _k in range(tl):
			engine.step_tick()
			if engine.state.tick % 6 == 0:
				BalanceBot.click_bubbles(engine, _tl_rng)
		gs.map_view.refresh_gpu_state()
		gs._refresh_hud()
	# static burst decays over ~4 frames
	var sm: ShaderMaterial = _static.material
	sm.set_shader_parameter("amt", maxf(0.0, float(sm.get_shader_parameter("amt")) - 0.28))
	sm.set_shader_parameter("seed", fmod(t * 13.7, 97.0))
	# captions: slide/fade in, hold, fade out
	if CAPTIONS.has(_shot):
		var lift: float = 0.0 if _shot == "zero" else 150.0
		_cap.offset_top = -170.0 - lift
		_cap.offset_bottom = -100.0 - lift
		_day.offset_top = -102.0 - lift
		_day.offset_bottom = -76.0 - lift
		_bar.offset_top = -164.0 - lift
		_bar.offset_bottom = -78.0 - lift
		var dur: float = _shot_len(_shot)
		var a: float = smoothstep(0.25, 0.6, lt) * (1.0 - smoothstep(dur - 0.55, dur - 0.2, lt))
		_cap.modulate.a = a
		_cap.position.x = 70.0 + (1.0 - smoothstep(0.25, 0.8, lt)) * -24.0
		_bar.modulate.a = a
		_day.modulate.a = a * 0.95
		if engine != null:
			_day.text = "DAY %d   ·   %s INFECTED   ·   %s DEAD" % [engine.state.get_day(), FormatUtil.format_exact_short(engine.state.global_active), FormatUtil.format_exact_short(engine.state.global_collapsed)]
	else:
		_bar.modulate.a = 0.0
		_day.modulate.a = 0.0
	match _shot:
		"title", "end":
			var dur2: float = _shot_len(_shot)
			_black.color.a = 1.0
			var a2: float = (smoothstep(0.85, 1.15, lt) * (1.0 - smoothstep(dur2 - 0.5, dur2 - 0.1, lt))) if _shot == "title" else smoothstep(0.1, 0.7, lt)
			_title_box.modulate.a = a2
			_title_box.scale = Vector2.ONE * (1.0 + 0.04 * lt)
			_title_box.pivot_offset = _title_box.size * 0.5
			_t_inc.modulate = Color(1, 1, 1, 1) if fmod(t * 7.0, 1.0) > 0.06 or lt < 0.8 else Color(1.8, 0.8, 0.8, 1)
		"evolve":
			var ev: EvolutionScreen = gs.evolution_screen
			if _frame_in(0.35):
				_hover(ev, "sy_coughing")
			elif _frame_in(2.1):
				_hover(ev, "sy_seizures")
		"collapse":
			if _frame_in(1.6):
				var rid: String = _collapse_id
				gs.map_view._cine_last = -999.0
				GameState.settings["cinematics"] = true
				gs.map_view.play_cinematic(rid, "NATION COLLAPSED", "%s HAS FALLEN" % str(gs.sim_data.region_by_id[rid]["name"]).to_upper(), ThemeFactory.COL_CRIMSON_HOT, true)
	_frame += 1
	if t >= float(SHOTS[SHOTS.size() - 1][1]):
		get_tree().quit()


func _frame_in(at_s: float) -> bool:
	var lt_frames: int = _frame - int(round(_shot_t0 * FPS))
	return lt_frames == int(round(at_s * FPS))


func _shot_len(id: String) -> float:
	for s in SHOTS:
		if str(s[2]) == id:
			return float(s[1]) - float(s[0])
	return 1.0


func _hover(ev: EvolutionScreen, nid: String) -> void:
	ev._graph_canvas.hovered_id = nid
	ev.hovered_node_id = nid
	ev._update_tape(nid)
