extends Node

## The display layer for resource pickups and campaign photography.
## Simulation speed and save decisions remain in the session.
signal collected
signal event(action:Array)
var map_view:WorldMapView
var engine:SimEngine
var _hud_layer:Control
var _btn_evolve:Control
var _bar_cure:Control
var _photo_mode:=false
var _photo_hint:Label
var _in_origin_pick:=false
var _fading:Tween
var _saving:=false


func configure(sim:SimEngine,view:WorldMapView,desk:Control,rack:Control) -> void:
	engine=sim
	map_view=view
	_hud_layer=desk
	_btn_evolve=rack.evolve
	_bar_cure=rack.response
	map_view.token_arrived.connect(_on_token_arrived)


func take(cid:int)->void:
	_on_map_collectible_clicked(cid,Vector2.ZERO)


func _on_map_collectible_clicked(cid: int, _screen_pos: Vector2) -> void:
	var res: Dictionary = engine.collect_bubble(cid)
	if res.is_empty(): return
	_spawn_collect_fx(engine.last_events)
	collected.emit()


## Options > Auto-Collect Tokens: each token is picked up for the full amount a beat after it shows up (it never
## vanishes the instant it spawns, so the player still sees where it was). No score cost.
var _auto_seen: Dictionary = {}   # collectible id -> seconds on screen

func _auto_collect_tick(delta: float, spd: float) -> void:
	if not bool(GameState.settings.get("auto_collect", false)) or _in_origin_pick:
		if not _auto_seen.is_empty():
			_auto_seen.clear()
		return
	var st: SimState = engine.state
	if st.collectibles.is_empty():
		_auto_seen.clear()
		return
	var wait: float = 0.7 / maxf(1.0, spd * 0.5)
	var live: Dictionary = {}
	var ready: Array[int] = []
	for c in st.collectibles:
		var cid: int = int(c["id"])
		var t: float = float(_auto_seen.get(cid, 0.0)) + delta
		live[cid] = t
		if t >= wait:
			ready.append(cid)
	_auto_seen = live
	if ready.is_empty():
		return
	var fx: Array = []
	for cid in ready:
		if not engine.collect_bubble(cid).is_empty():
			fx.append_array(engine.last_events)
		_auto_seen.erase(cid)
	if not fx.is_empty():
		_spawn_collect_fx(fx)
		collected.emit()


func _on_collect_all_pressed() -> void:
	var res: Dictionary = engine.collect_all_bubbles()
	if int(res.get("count", 0)) > 0:
		_spawn_collect_fx(engine.last_events)
		collected.emit()


func _update_fly_targets() -> void:
	if _btn_evolve != null and is_instance_valid(_btn_evolve):
		var r: Rect2 = _btn_evolve.get_global_rect()
		map_view.fly_target_dna = r.get_center() - map_view.get_global_rect().position
	if _bar_cure != null and is_instance_valid(_bar_cure):
		var r2: Rect2 = _bar_cure.get_global_rect()
		map_view.fly_target_cure = r2.get_center() - map_view.get_global_rect().position


func _spawn_collect_fx(events: Array) -> void:
	_update_fly_targets()
	var any_cure: bool = false
	var any_dna: bool = false
	var any_disrupt: bool = false
	for ev in events:
		var et: String = str(ev.get("type", ""))
		if et == "collected_group":
			if float(ev.get("disrupted", 0.0)) > 0.0:
				any_disrupt = true
			continue
		if et != "collected":
			continue
		var is_cure: bool = str(ev["kind"]) == "disruptor"
		any_cure = any_cure or is_cure
		any_dna = any_dna or not is_cure
		var txt: String = "+%d" % int(ev["mp"])
		if float(ev.get("disrupted", 0.0)) > 0.0:
			txt += "  CURE −"
			any_disrupt = true
		map_view.spawn_float_text(Vector2(float(ev["uv_x"]), float(ev["uv_y"])), txt, ThemeFactory.COL_CYAN if is_cure else ThemeFactory.COL_AMBER, int(ev["mp"]), is_cure)
	if any_dna: AudioManager.play_sfx("pop_dna", 0.08)
	if any_cure: AudioManager.play_sfx("pop_cure", 0.05)
	if any_disrupt:
		if map_view != null:
			map_view.trigger_cure_disrupt_fx()
		if _bar_cure != null:
			_bar_cure.trigger_disrupt()


var _tick_last_ms: int = 0

## Each mote that reaches the counter ticks a little higher and nudges the button.
func _on_token_arrived(is_cure: bool, index: int) -> void:
	var now: int = Time.get_ticks_msec()
	if now - _tick_last_ms > 45:
		_tick_last_ms = now
		AudioManager.play_sfx_pitched("dna_tick", 1.0 + 0.06 * float(index) + (-0.15 if is_cure else 0.0))
	var target: Control = _bar_cure if is_cure else _btn_evolve
	if target == null or bool(GameState.settings.get("reduced_motion", false)):
		return
	target.pivot_offset = target.size * 0.5
	var tw := create_tween()
	tw.tween_property(target, "scale", Vector2.ONE * 1.05, 0.05)
	tw.tween_property(target, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	target.modulate = Color(1.25, 1.18, 1.05) if not is_cure else Color(1.05, 1.2, 1.3)
	tw.parallel().tween_property(target, "modulate", Color.WHITE, 0.25)


func _on_active_ability_pressed() -> void:
	if engine.use_active_ability():
		AudioManager.play_sfx("ability_" + engine.state.archetype_id, 0.02)
		if engine.state.archetype_id == "revenant":
			_uprising_flash()
		event.emit(engine.last_events)
		map_view.refresh_gpu_state()
		collected.emit()


## Revenant's Uprising: a sickly green surge closes in from the screen edges and ebbs away.
func _uprising_flash() -> void:
	if GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false):
		return
	var r := ColorRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = """shader_type canvas_item;
uniform float k = 1.0;
void fragment() {
	vec2 d = UV - 0.5;
	float v = smoothstep(0.18, 0.75, length(d * vec2(1.25, 1.0)));
	float n = fract(sin(dot(floor(UV * vec2(160.0, 90.0)), vec2(12.9898, 78.233))) * 43758.5453);
	COLOR = vec4(0.40, 0.78, 0.16, v * k * (0.55 + 0.25 * n));
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	r.material = mat
	_hud_layer.add_child(r)
	_hud_layer.move_child(r, 0)
	var tw := create_tween()
	tw.tween_method(func(v: float): mat.set_shader_parameter("k", v), 0.0, 1.0, 0.18)
	tw.tween_method(func(v: float): mat.set_shader_parameter("k", v), 1.0, 0.0, 1.4).set_ease(Tween.EASE_IN)
	tw.tween_callback(r.queue_free)


## Photo mode (H): the interface fades away and leaves the map, which still pans, zooms and plays on. F12 saves a
## picture to the user folder (photos/), H or Esc brings everything back.
func _set_photo_mode(on: bool) -> void:
	if on == _photo_mode:
		return
	if _fading:_fading.kill()
	_photo_mode = on
	if map_view != null:
		map_view.pip_suppressed = on
	AudioManager.play_sfx("ui_open" if on else "ui_close")
	var rm: bool = bool(GameState.settings.get("reduced_motion", false))
	if on:
		if rm:
			_hud_layer.visible = false
		else:
			_fading=create_tween()
			var tw:=_fading
			tw.tween_property(_hud_layer, "modulate:a", 0.0, 0.25)
			tw.tween_callback(func(): if _photo_mode: _hud_layer.visible = false)
		_show_photo_hint("PHOTO MODE   ·   H  SHOW THE INTERFACE   ·   F12  SAVE A PICTURE")
	else:
		_hud_layer.visible = true
		if rm:
			_hud_layer.modulate.a = 1.0
		else:
			_fading=create_tween()
			_fading.tween_property(_hud_layer, "modulate:a", 1.0, 0.22)
		if _photo_hint != null:
			_photo_hint.queue_free()
			_photo_hint = null


func _show_photo_hint(text: String) -> void:
	if _photo_hint != null:
		_photo_hint.queue_free()
	var l := Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", ThemeFactory.font_caps())
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", Color(ThemeFactory.COL_TEXT, 0.85))
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	l.add_theme_constant_override("outline_size", 5)
	l.anchor_left = 0.0
	l.anchor_right = 1.0
	l.anchor_top = 1.0
	l.anchor_bottom = 1.0
	l.offset_top = -44
	l.offset_bottom = -20
	add_child(l)
	_photo_hint = l
	# the hint shows long enough to read, then gets out of the picture
	var tw := l.create_tween()
	tw.tween_interval(2.6)
	tw.tween_property(l, "modulate:a", 0.0, 0.8)
	tw.tween_callback(func():
		if is_instance_valid(l):
			if _photo_hint == l:
				_photo_hint = null
			l.queue_free())


func _save_photo() -> void:
	if _saving or not _photo_mode or DisplayServer.get_name()=="headless":return
	_saving=true
	_hud_layer.hide()
	if _photo_hint != null:
		_photo_hint.visible = false
	await RenderingServer.frame_post_draw
	_saving=false
	if not _photo_mode or not is_inside_tree():
		return
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if get_viewport().use_hdr_2d:
		img.linear_to_srgb()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://photos"))
	var stamp: String = Time.get_datetime_string_from_system().replace(":", "").replace("-", "").replace("T", "_")
	var path: String = "user://photos/slopinc_%s_%d.png" % [stamp,Time.get_ticks_msec()]
	var ok: bool = img.save_png(path) == OK
	AudioManager.play_sfx("ui_click" if ok else "ui_close")
	# a shutter blink, then say where it went
	if not GameState.settings.get("reduce_flashing",false) and not GameState.settings.get("reduced_motion",false):
		var flash := ColorRect.new()
		flash.color = Color(1, 1, 1, 0.35)
		flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
		flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(flash)
		flash.create_tween().tween_property(flash, "color:a", 0.0, 0.35)
		get_tree().create_timer(0.4).timeout.connect(flash.queue_free)
	_show_photo_hint(("SAVED  ·  %s" % ProjectSettings.globalize_path(path)) if ok else "COULD NOT SAVE THE PICTURE")

