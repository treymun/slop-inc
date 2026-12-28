extends Node

## Global persistent player profile, settings, unlock tracker, and active campaign handoff.

const Awards := preload("res://src/core/AwardJournal.gd")
const PROFILE_PATH: String = "user://profile.json"
const AUTOSAVE_PATH: String = "user://saves/autosave.json"

## Every setting and its default. `settings` starts as a copy, a saved profile overrides it key by key (so older
## profiles pick up new settings at their defaults), and Options resets single rows, pages or everything from here.
const DEFAULT_SETTINGS: Dictionary = {
	# Display
	"display_mode": "windowed", # "windowed", "borderless", "fullscreen"
	"resolution": "1600x900",   # "1280x720", "1600x900", "1920x1080", "2560x1440"
	"monitor": -1,              # screen index, -1 = wherever the window opens
	"vsync": true,
	"fullscreen": false,
	"max_fps": 0,               # 0 = no limit
	"bg_fps_saver": false,      # drop to 15 fps while another window has focus
	"msaa_2d": "off",           # "off", "2x", "4x": smooths lines, routes and outlines drawn on the map
	"show_fps": false,
	# Graphics
	"graphics_quality": "high",
	"map_detail": true,
	"bloom": true,
	"bloom_strength": 1.0,
	"daynight": true,
	"weather": true,
	"film_grain": true,
	"screen_vignette": true,
	"map_brightness": 1.0,
	"traffic": "full",
	"cinematics": true,
	# Audio
	"master_volume": 0.85,
	"music_volume": 0.65,
	"sfx_volume": 0.85,
	"voice_volume": 0.85,
	"ambience_volume": 1.0,
	"mute_unfocused": false,
	"tape_sound": true,
	"ambience": true,
	"announcer": true,
	# Gameplay
	"auto_pause_alerts": false,
	"auto_pause_mutations": false,
	"pause_unfocused": false,
	"auto_collect": false,
	"symptom_tapes": true,
	"event_tapes": true,
	"end_broadcast": true,
	"era_intro": true,
	# Map and camera
	"show_hover_tooltip": true,
	"show_port_badges": true,
	"news_peek": true,
	"map_labels": "all",        # "all", "major", "off"
	"label_scale": 1.0,
	"city_names": true,         # city names when zoomed in (needs Country Names on All)
	"camera_pan_speed": 1.0,
	"zoom_speed": 1.0,
	"invert_zoom": false,
	"edge_pan": false,
	# Accessibility
	"high_contrast": false,     # derived from cb_mode (kept for older saves and the many places that read it)
	"cb_mode": "off",           # colour-blind palette: "off", "rg" (red-green), "by" (blue-yellow)
	"reduced_motion": false,
	"reduce_flashing": false,
	"ui_scale": 1.0,
}

var settings: Dictionary = DEFAULT_SETTINGS.duplicate(true)

var career: Dictionary = {
	"campaigns_started": 0,
	"campaigns_completed": 0,
	"victories": 0,
	"defeats": 0,
	"best_score": 0,
	"victories_by_archetype": {"bacteria": 0, "virus": 0, "fungus": 0, "parasite": 0, "prion": 0, "revenant": 0},
	"victories_by_difficulty": {"casual": 0, "standard": 0, "tactical": 0, "apex": 0},
	"max_regions_reached": 0,
	"total_mp_collected": 0,
	"best_records": {}, # key "<arch>_<diff>" -> {score, rating, days}
	"unlocked_modifiers": ["cat_metabolic", "vec_maritime", "adp_cryophile"],
	"tutorial_completed": false,
	"feats": {}, # title -> times earned (SimFlavor.feats); older profiles simply lack it
}

# Transient handoff for scene transitions
var pending_campaign_config: Dictionary = {}
var pending_loaded_state: SimState = null
var pending_loaded_ui_state: Dictionary = {}
var suppress_era_intro: bool = false   # probes and screenshot runs skip the era title card
var last_completed_state: SimState = null
var newly_unlocked_modifiers: Array[String] = []
var last_feats: Array = []   # titles the last finished campaign earned: [{id, title, desc}]
var library := preload("res://src/core/WorldLibrary.gd").new()
var viewing_archive: bool = false
var archive_error: String = ""


const ExitController:=preload("res://src/core/ExitController.gd")
var _exit:ExitController


func request_quit() -> void:
	_exit.request()


func _ready() -> void:
	_exit=ExitController.new()
	add_child(_exit)
	# The web build renders 2D without HDR (project.godot hdr_2d.web); shaders then skip their sRGB-to-linear step.
	# Ask the window, not ProjectSettings.get_setting: that returns the base value, without the .web override.
	if not get_tree().root.use_hdr_2d:
		RenderingServer.global_shader_parameter_set("hdr_2d", 0.0)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://saves"))
	_migrate_old_user_dir()
	set_process(false)
	load_profile()
	recover_awards()
	apply_settings()
	_setup_keyboard_nav()


# --- Keyboard navigation ----------------------------------------------------------------------------------------
# Menus can be driven from the keyboard: an arrow key (or Tab outside a campaign) with nothing focused puts focus on
# the first button of the open window, arrows then move between controls and Enter / Space presses them. A ring is
# drawn round the focused control while the keyboard is in use, and hidden again as soon as the mouse moves.
# Windows that should take keyboard focus inside a campaign join the "kb_nav_root" group (Options, the pause menu);
# with none open, the arrows keep panning the map.
var _kb_nav: bool = false
var _focus_layer: CanvasLayer = null


func _setup_keyboard_nav() -> void:
	_focus_layer = CanvasLayer.new()
	_focus_layer.layer = 126
	var ring := _FocusRing.new()
	ring.gs = self
	_focus_layer.add_child(ring)
	add_child(_focus_layer)


func keyboard_nav_active() -> bool:
	return _kb_nav


func _input(event: InputEvent) -> void:
	# Joypad navigation uses the same ring as keyboard navigation. Ignore
	# analogue drift and leave gameplay inputs alone when no panel is open.
	if event is InputEventJoypadButton and event.pressed:
		_kb_nav = true
		if event.button_index in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT] and get_viewport().gui_get_focus_owner() == null:
			var scope := _kb_nav_root()
			var target := _first_focusable(scope) if scope != null else null
			if target:
				target.grab_focus()
				get_viewport().set_input_as_handled()
		return
	if event is InputEventJoypadMotion and event.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y] and absf(event.axis_value) > 0.55:
		_kb_nav = true
		return
	if event is InputEventMouseMotion or event is InputEventMouseButton:
		if _kb_nav and (not (event is InputEventMouseMotion) or (event as InputEventMouseMotion).relative.length() > 2.0):
			_kb_nav = false
		return
	if not (event is InputEventKey) or not event.pressed:
		return
	var k: int = (event as InputEventKey).keycode
	var arrows: bool = k in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]
	if not arrows and k != KEY_TAB and k != KEY_ENTER and k != KEY_SPACE:
		return
	var vp: Viewport = get_viewport()
	var fo: Control = vp.gui_get_focus_owner()
	if fo != null and fo.is_visible_in_tree():
		if arrows or k == KEY_TAB:
			_kb_nav = true
		return
	var root: Node = _kb_nav_root()
	if root == null:
		return
	var in_campaign: bool = root != get_tree().current_scene or str(get_tree().current_scene.scene_file_path).ends_with("GameSession.tscn")
	if k == KEY_TAB and in_campaign:
		return   # Tab opens the World screen in a campaign
	if not arrows and k != KEY_TAB:
		return
	var first: Control = _first_focusable(root)
	if first != null:
		first.grab_focus()
		_kb_nav = true
		vp.set_input_as_handled()


## The window the keyboard should land in: the last open "kb_nav_root", else the screen itself outside a campaign.
func _kb_nav_root() -> Node:
	var best: Node = null
	for n in get_tree().get_nodes_in_group("kb_nav_root"):
		if n is CanvasItem and (n as CanvasItem).is_visible_in_tree():
			best = n
	if best != null:
		return best
	var cs: Node = get_tree().current_scene
	if cs == null or str(cs.scene_file_path).ends_with("GameSession.tscn"):
		return null
	return cs


func _first_focusable(n: Node) -> Control:
	for ch in n.get_children():
		if ch is CanvasItem and not (ch as CanvasItem).visible:
			continue
		if ch is BaseButton and (ch as Control).focus_mode != Control.FOCUS_NONE and not (ch as BaseButton).disabled and (ch as Control).is_visible_in_tree():
			return ch as Control
		var deeper: Control = _first_focusable(ch)
		if deeper != null:
			return deeper
	return null


class _FocusRing extends Control:
	var gs: Node = null
	var _rect: Rect2 = Rect2()
	var _shown: float = 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func _process(delta: float) -> void:
		var fo: Control = get_viewport().gui_get_focus_owner()
		var want: bool = gs != null and gs.keyboard_nav_active() and fo != null and fo.is_visible_in_tree() and not (fo is LineEdit) and not (fo is TextEdit)
		if want:
			var r: Rect2 = fo.get_global_rect()
			# eases from control to control instead of jumping
			_rect = r if _shown < 0.01 else Rect2(_rect.position.lerp(r.position, clampf(delta * 22.0, 0.0, 1.0)), _rect.size.lerp(r.size, clampf(delta * 22.0, 0.0, 1.0)))
		_shown = move_toward(_shown, 1.0 if want else 0.0, delta * 8.0)
		if _shown > 0.0 or want:
			queue_redraw()

	func _draw() -> void:
		if _shown <= 0.0:
			return
		var r: Rect2 = _rect.grow(3.0)
		var c: Color = Color(ThemeFactory.COL_AMBER, 0.95 * _shown)
		var sb := StyleBoxFlat.new()
		sb.draw_center = false
		sb.set_border_width_all(2)
		sb.border_color = c
		sb.set_corner_radius_all(4)
		sb.anti_aliasing = true
		draw_style_box(sb, r)
		var g := sb.duplicate() as StyleBoxFlat
		g.border_color = Color(c, 0.22 * _shown)
		g.set_border_width_all(5)
		draw_style_box(g, r.grow(2.0))


## The game was called Clade Zero before; its profile and autosave lived in a folder of that name.
## Copy them across once so career progress and an unfinished campaign survive the rename.
func _migrate_old_user_dir() -> void:
	var new_dir: String = OS.get_user_data_dir()
	var old_dir: String = new_dir.get_base_dir().path_join("Clade Zero")
	if not DirAccess.dir_exists_absolute(old_dir):
		return
	# Once: only while the new folder has no profile yet. Copying whenever the autosave was missing brought the old
	# folder's stale campaign back as "Continue" every time a game finished.
	for suffix in SaveManager.Store.SUFFIXES:
		if FileAccess.file_exists(new_dir.path_join("profile.json") + suffix):
			return
	for rel in ["profile.json", "saves/autosave.json"]:
		var src: String = old_dir.path_join(rel)
		var dst: String = new_dir.path_join(rel)
		if not FileAccess.file_exists(src):
			continue
		var found := false
		for suffix in SaveManager.Store.SUFFIXES:
			found = found or FileAccess.file_exists(dst + suffix)
		if not found:
			DirAccess.copy_absolute(src, dst)


var profile_error := ""
var profile_state := "missing"


func load_profile() -> void:
	var result := SaveManager.load_profile(PROFILE_PATH)
	profile_state = result.state
	profile_error = result.error if not result.ok and result.state != "missing" else ""
	var d: Dictionary = result.get("document", {})
	if d.has("settings") and typeof(d["settings"]) == TYPE_DICTIONARY:
		for k in (d["settings"] as Dictionary).keys():
			settings[k] = d["settings"][k]
		# Older profiles had a single Colourblind Mode switch, made for red-green colour blindness
		if not (d["settings"] as Dictionary).has("cb_mode") and bool(settings.get("high_contrast", false)):
			settings["cb_mode"] = "rg"
		settings["high_contrast"] = str(settings.get("cb_mode", "off")) != "off"
	if d.has("career") and typeof(d["career"]) == TYPE_DICTIONARY:
		for k in (d["career"] as Dictionary).keys():
			career[k] = d["career"][k]


func save_profile() -> Dictionary:
	var result := SaveManager.save_profile(PROFILE_PATH, {"settings": settings, "career": career})
	profile_state = result.state
	profile_error = str(result.get("error", ""))
	if not result.ok:
		push_warning("Could not save player profile. " + profile_error)
	return result


func reset_settings_to_defaults() -> void:
	settings = DEFAULT_SETTINGS.duplicate(true)
	apply_settings()
	save_profile()


## Put the given settings back to their defaults (one row, or one page of Options).
func reset_settings_keys(keys: Array) -> void:
	for k in keys:
		if DEFAULT_SETTINGS.has(k):
			settings[k] = DEFAULT_SETTINGS[k]
	if keys.has("display_mode"):
		settings["fullscreen"] = false
	apply_settings()
	save_profile()


func is_setting_default(key: String) -> bool:
	if not DEFAULT_SETTINGS.has(key):
		return true
	var a: Variant = settings.get(key, DEFAULT_SETTINGS[key])
	var b: Variant = DEFAULT_SETTINGS[key]
	if typeof(b) == TYPE_FLOAT or typeof(a) == TYPE_FLOAT:
		return absf(float(a) - float(b)) < 0.001
	if typeof(b) == TYPE_INT:
		return int(a) == int(b)
	return a == b


func apply_settings() -> void:
	settings["high_contrast"] = str(settings.get("cb_mode", "off")) != "off"
	if DisplayServer.get_name() == "headless":
		return
	if OS.has_feature("web"):
		_apply_web_display()
	else:
		_apply_desktop_display()

	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").apply_volumes()
	_apply_bloom()
	_apply_grain()
	_apply_frame_rate()
	get_tree().root.msaa_2d = {"2x": Viewport.MSAA_2X, "4x": Viewport.MSAA_4X}.get(str(settings.get("msaa_2d", "off")), Viewport.MSAA_DISABLED)
	_apply_fps_overlay()
	get_tree().root.content_scale_factor = clampf(float(settings.get("ui_scale", 1.0)), 0.8, 1.3)


## In a browser the page owns the window: no sizes, monitors or vsync, and full screen only on the player's click
## (Options), never at start-up, where the browser would refuse it.
var _web_booted: bool = false

func _apply_web_display() -> void:
	var is_full: bool = DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	if not _web_booted:
		_web_booted = true
		settings["display_mode"] = "fullscreen" if is_full else "windowed"
		return
	var want_full: bool = str(settings.get("display_mode", "windowed")) == "fullscreen"
	if want_full != is_full:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if want_full else DisplayServer.WINDOW_MODE_WINDOWED)


## Web build: hand a file the game wrote to user:// to the browser as a download (user:// is hidden page storage).
func web_download(path: String, mime: String = "image/png") -> bool:
	if not OS.has_feature("web") or not FileAccess.file_exists(path):
		return false
	JavaScriptBridge.download_buffer(FileAccess.get_file_as_bytes(path), path.get_file(), mime)
	return true


func _apply_desktop_display() -> void:
	var mon: int = int(settings.get("monitor", -1))
	if mon >= 0 and mon < DisplayServer.get_screen_count() and DisplayServer.window_get_current_screen() != mon:
		var was_full: bool = DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN or DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN
		if was_full:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_current_screen(mon)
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
		DisplayServer.window_set_position(DisplayServer.screen_get_position())
	else:
		if DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_WINDOWED:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
		apply_window_resolution(str(settings.get("resolution", "1600x900")))

	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if bool(settings.get("vsync", true)) else DisplayServer.VSYNC_DISABLED)


var _app_focused: bool = true

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_app_focused = false
		_apply_frame_rate()
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		_app_focused = true
		_apply_frame_rate()


## Frame rate cap from Options; while another window has focus, "Save Power in Background" drops it to 15.
func _apply_frame_rate() -> void:
	var cap: int = maxi(0, int(settings.get("max_fps", 0)))
	if not _app_focused and bool(settings.get("bg_fps_saver", false)):
		cap = 15 if cap == 0 else mini(cap, 15)
	Engine.max_fps = cap


var _fps_layer: CanvasLayer = null
var _fps_label: Label = null
var _fps_t: float = 0.0

## A small frame counter in the top-right corner of every screen.
func _apply_fps_overlay() -> void:
	var on: bool = bool(settings.get("show_fps", false))
	if on and _fps_layer == null:
		_fps_layer = CanvasLayer.new()
		_fps_layer.name = "FpsCounter"
		_fps_layer.layer = 120
		_fps_label = Label.new()
		_fps_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		_fps_label.offset_left = -96.0
		_fps_label.offset_right = -10.0
		_fps_label.offset_top = 6.0
		_fps_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_fps_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fps_label.add_theme_font_override("font", ThemeFactory.font_mono())
		_fps_label.add_theme_font_size_override("font_size", 11)
		_fps_label.add_theme_color_override("font_color", Color(0.86, 0.92, 0.80, 0.85))
		_fps_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
		_fps_label.add_theme_constant_override("outline_size", 4)
		_fps_layer.add_child(_fps_label)
		get_tree().root.add_child.call_deferred(_fps_layer)
	if _fps_layer != null:
		_fps_layer.visible = on
	set_process(on)


func _process(delta: float) -> void:
	if _fps_label == null:
		return
	_fps_t -= delta
	if _fps_t <= 0.0:
		_fps_t = 0.25
		_fps_label.text = "%d FPS" % int(Engine.get_frames_per_second())


var _world_env: WorldEnvironment = null

## Real bloom: 2D renders in HDR (project setting), and this environment makes anything brighter
## than white glow. Only the map shader goes past white (lights, fronts), so the UI stays crisp.
func _apply_bloom() -> void:
	if _world_env == null:
		_world_env = WorldEnvironment.new()
		_world_env.name = "BloomEnvironment"
		var env := Environment.new()
		env.background_mode = Environment.BG_CANVAS
		env.glow_enabled = true
		env.glow_normalized = false
		env.glow_intensity = 0.65
		env.glow_strength = 1.0
		env.glow_bloom = 0.0
		env.glow_hdr_threshold = 1.0
		env.glow_hdr_scale = 2.0
		env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
		env.set_glow_level(0, 0.0)
		env.set_glow_level(1, 0.6)
		env.set_glow_level(2, 1.0)
		env.set_glow_level(3, 0.8)
		env.set_glow_level(4, 0.3)
		env.set_glow_level(5, 0.0)
		_world_env.environment = env
		get_tree().root.add_child.call_deferred(_world_env)
	_world_env.environment.glow_enabled = bool(settings.get("bloom", true))
	_world_env.environment.glow_intensity = 0.65 * clampf(float(settings.get("bloom_strength", 1.0)), 0.3, 1.6)


var _grain_layer: CanvasLayer = null
var _grain_rect: ColorRect = null

func _apply_grain() -> void:
	if _grain_layer == null:
		_grain_layer = CanvasLayer.new()
		_grain_layer.name = "FilmGrain"
		_grain_layer.layer = 100
		_grain_rect = ColorRect.new()
		_grain_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_grain_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var mat := ShaderMaterial.new()
		mat.shader = load("res://assets/shaders/film_grain.gdshader")
		_grain_rect.material = mat
		_grain_layer.add_child(_grain_rect)
		get_tree().root.add_child.call_deferred(_grain_layer)
		# Every shadowed panel built anywhere gets dossier corner ticks
		get_tree().node_added.connect(func(n: Node):
			if n is PanelContainer:
				ThemeFactory.decorate_panel.call_deferred(n)
			elif n is BaseButton:
				ThemeFactory.add_button_feel.call_deferred(n)
		)
	_grain_layer.visible = bool(settings.get("film_grain", true))
	(_grain_rect.material as ShaderMaterial).set_shader_parameter("motion", 0.0 if bool(settings.get("reduced_motion", false)) else 1.0)


var _fade_layer: CanvasLayer = null
var _fade_rect: ColorRect = null
var _fading: bool = false

## Change scene behind a short fade to ink, then fade the new screen up. Every screen change in the
## game goes through here so moving between menus feels like one continuous piece.
func goto_scene(path: String) -> void:
	if _fading:
		return
	if DisplayServer.get_name() == "headless" or bool(settings.get("reduced_motion", false)):
		get_tree().change_scene_to_file(path)
		return
	_fading = true
	if _fade_layer == null:
		_fade_layer = CanvasLayer.new()
		_fade_layer.layer = 90
		_fade_rect = ColorRect.new()
		_fade_rect.color = Color(0.020, 0.020, 0.024, 1.0)
		_fade_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fade_layer.add_child(_fade_rect)
		get_tree().root.add_child(_fade_layer)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_STOP
	# Each era moves between screens its own way (scene_transition.gdshader): an iris in 1919, a chyron wipe
	# in 2019, a blur into ink today. Without the shader it is a plain fade to ink.
	var mat: ShaderMaterial = _transition_material()
	var t := create_tween()
	if mat == null:
		_fade_rect.material = null
		_fade_rect.modulate.a = 0.0
		t.tween_property(_fade_rect, "modulate:a", 1.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t.tween_callback(func(): get_tree().change_scene_to_file(path))
		t.tween_interval(0.08)
		t.tween_property(_fade_rect, "modulate:a", 0.0, 0.38).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	else:
		_fade_rect.material = mat
		_fade_rect.modulate.a = 1.0
		var mode: int = int(mat.get_shader_parameter("mode"))
		var t_out: float = [0.30, 0.34, 0.46][mode]
		var t_in: float = [0.42, 0.40, 0.62][mode]
		mat.set_shader_parameter("leaving", true)
		mat.set_shader_parameter("progress", 0.0)
		t.tween_method(func(v: float): mat.set_shader_parameter("progress", v), 0.0, 1.0, t_out)
		t.tween_callback(func():
			mat.set_shader_parameter("leaving", false)
			get_tree().change_scene_to_file(path))
		t.tween_interval(0.10)
		t.tween_method(func(v: float): mat.set_shader_parameter("progress", v), 1.0, 0.0, t_in)
	t.tween_callback(func():
		_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fading = false)


var _transition_mat: ShaderMaterial = null

func _transition_material() -> ShaderMaterial:
	if not ResourceLoader.exists("res://assets/shaders/scene_transition.gdshader"):
		return null
	if _transition_mat == null:
		_transition_mat = ShaderMaterial.new()
		_transition_mat.shader = load("res://assets/shaders/scene_transition.gdshader")
	var sk: String = ThemeFactory.skin
	var mode: int = 2 if sk == "e1919" else (1 if sk == "e2019" else 0)
	_transition_mat.set_shader_parameter("mode", mode)
	_transition_mat.set_shader_parameter("ink", [Color(0.020, 0.020, 0.024), Color(0.018, 0.024, 0.050), Color(0.045, 0.034, 0.024)][mode])
	_transition_mat.set_shader_parameter("edge_col", ThemeFactory.COL_CRIMSON)
	var vs: Vector2 = get_viewport().get_visible_rect().size
	_transition_mat.set_shader_parameter("aspect", Vector2(vs.x / maxf(1.0, vs.y), 1.0))
	return _transition_mat


func emissive_gain() -> float:
	return 1.5 if bool(settings.get("bloom", true)) else 1.0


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
		if DisplayServer.window_get_size() == target:
			return   # already that size: don't snap a window the player moved back to the centre
		DisplayServer.window_set_size(target)
		DisplayServer.window_set_position(DisplayServer.screen_get_position() + (scr - target) / 2)


func has_continue_save() -> bool:
	return not library.list_runs(false).is_empty()


func latest_world() -> SimState:
	return library.latest_world()


func start_run(st: SimState, cfg: Dictionary) -> Dictionary:
	viewing_archive = false
	return library.start_run(st, cfg)


func resume_run(st: SimState) -> void:
	viewing_archive = false
	library.ensure_run(st)
	pending_campaign_config = st.flavor.archive.config.duplicate(true)


func save_run(st: SimState, ui: Dictionary = {}) -> Dictionary:
	return library.save_run(st, ui)


func checkpoint(st: SimState, label: String = "") -> Dictionary:
	var result := library.checkpoint(st, label)
	if not result.ok:
		push_warning("Could not keep this chapter. " + str(result.error))
	return result


func note_news(st: SimState, entry: Dictionary) -> void:
	library.note_news(st, entry)


func continue_run(result: Dictionary) -> void:
	var state: SimState = result.sim_state
	pending_loaded_state = state
	pending_loaded_ui_state = result.get("ui_state", {})
	resume_run(state)
	goto_scene("res://src/scenes/GameSession.tscn")


func replay_run(st: SimState) -> void:
	# A reread never awards titles, unlocks or career wins a second time.
	viewing_archive = true
	archive_error = ""
	pending_loaded_state = null
	pending_loaded_ui_state = {}
	last_completed_state = st
	newly_unlocked_modifiers.clear()
	last_feats = st.flavor.get("archive", {}).get("feats", [])
	goto_scene("res://src/scenes/CampaignResultScreen.tscn")


func retry_world(st: SimState) -> void:
	pending_loaded_state = null
	pending_loaded_ui_state = {}
	pending_campaign_config = library.retry_config(st)
	goto_scene("res://src/scenes/GameSession.tscn")


const Ledger := preload("res://src/core/CareerLedger.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
var _finishing_slot := ""


func archive_run(st: SimState) -> bool:
	library.ensure_run(st)
	var award: bool = _finishing_slot == st.flavor.archive.id and not Ledger.observer(st)
	if award:
		var staged := Awards.stage(library.root, st)
		if not staged.ok:
			archive_error = str(staged.error)
			return false
		st.flavor.archive["completion_id"] = Awards.key(st)
	st.flavor.archive["feats"] = last_feats.duplicate(true)
	st.flavor.archive["editions"] = library.turning_points(st)
	st.flavor.archive["footage"] = library.footage(st)
	st.flavor.archive["retrospective"] = Memory.compose(st)
	if award: st.flavor.archive["ledger"] = Ledger.issue(st)
	# A personal letter is never a front page. Pre-existing editions keep
	# their original type and copy, even with the broadcast turned off.
	if library.private_record(st):
		st.flavor.archive["press_verified"] = true
		st.flavor.archive["papers"] = Memory.papers(st,st.flavor.archive.editions)
	else:
		var press := NewsBroadcast.new()
		st.flavor.archive["papers"] = press.prepare_editions(st).duplicate(true)
		press.free()
	var result := library.save_run(st)
	archive_error = str(result.get("error", ""))
	if not result.ok or not award:
		return result.ok
	return _credit(st)


## Only a locally issued receipt paired with the exact committed ending may
## be retried. Merely opening or copying a completed world never earns credit.
func recover_awards() -> void:
	if profile_error != "":
		return
	for intent in Awards.pending(library.root):
		if career.get("receipts", {}).has(intent.token):
			Awards.clear(library.root, intent.token)
			continue
		var result := library.open_run(intent.slot)
		if not result.ok or result.get("state") == "staged":
			continue
		var st: SimState = result.sim_state
		if st.status == "ongoing" or st.flavor.archive.get("completion_id") != intent.token:
			continue
		if st.end_tick != intent.get("end") or st.status != intent.get("status") or Awards.key(st) != intent.token:
			continue
		last_feats = st.flavor.archive.get("feats", []).duplicate(true)
		_credit(st)
	last_feats = []
	newly_unlocked_modifiers.clear()


func is_modifier_unlocked(mod_id: String) -> bool:
	var list: Array = career.get("unlocked_modifiers", [])
	return list.has(mod_id)


func record_campaign_result(sim_state: SimState) -> Array[String]:
	newly_unlocked_modifiers.clear()
	if sim_state.status == "ongoing" or viewing_archive:
		return newly_unlocked_modifiers
	library.ensure_run(sim_state)
	var archive: Dictionary = sim_state.flavor.archive
	if _finishing_slot != archive.id:
		# Also protect archives created before receipts existed.
		var previous := SaveManager.inspect_campaign(library._slot_path(archive.id))
		if archive.has("completion_id") or (previous.ok and previous.summary.status != "ongoing"):
			return newly_unlocked_modifiers
		_finishing_slot = archive.id
	if Ledger.observer(sim_state):
		_finishing_slot = ""
		last_feats = []
		archive_run(sim_state)
		return newly_unlocked_modifiers
	last_feats = SimFlavor.feats(sim_state, SimData.get_shared())
	archive_run(sim_state)
	return newly_unlocked_modifiers


func _credit(sim_state: SimState) -> bool:
	var token := Awards.key(sim_state)
	if career.get("receipts", {}).has(token):
		Awards.clear(library.root, token)
		_finishing_slot = ""
		return true
	var before := career.duplicate(true)
	var receipts: Dictionary = career.get("receipts", {})
	receipts[token] = true
	career["receipts"] = receipts
	career["campaigns_completed"] = int(career.get("campaigns_completed", 0)) + 1
	career["max_regions_reached"] = maxi(int(career.get("max_regions_reached", 0)), sim_state.regions_reached)
	career["total_mp_collected"] = int(career.get("total_mp_collected", 0)) + sim_state.total_mp_earned
	career["best_score"] = maxi(int(career.get("best_score", 0)), sim_state.final_score)
	if sim_state.is_tutorial:
		career["tutorial_completed"] = true

	var pe: Dictionary = career.get("played_by_era", {})
	pe[sim_state.era_id] = int(pe.get(sim_state.era_id, 0)) + 1
	career["played_by_era"] = pe
	if sim_state.status == "victory":
		var ve: Dictionary = career.get("victories_by_era", {})
		ve[sim_state.era_id] = int(ve.get(sim_state.era_id, 0)) + 1
		career["victories_by_era"] = ve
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

	# Titles earned this campaign ("Nobody Noticed", "Blitz"...), counted by title in the career record
	var fc: Dictionary = career.get("feats", {}) if typeof(career.get("feats", {})) == TYPE_DICTIONARY else {}
	for ft in last_feats:
		var t: String = str(ft.get("title", ""))
		fc[t] = int(fc.get(t, 0)) + 1
	career["feats"] = fc
	Ledger.credit(career,sim_state.flavor.get("archive",{}).get("ledger",{}))
	var result := save_profile()
	if not result.ok:
		career = before
		newly_unlocked_modifiers.clear()
		archive_error = "World saved. Career update pending. " + profile_error
		return false
	Awards.clear(library.root, token)
	_finishing_slot = ""
	return true


## Every title the game awards, in catalogue order, with how often this profile has earned it:
## [{id, title, desc, era, count}]. `desc` says how to earn it; `era` is "" or the era it belongs to.
## For the main menu's career panel; titles never earned have count 0.
func career_feats() -> Array:
	var fc: Dictionary = career.get("feats", {}) if typeof(career.get("feats", {})) == TYPE_DICTIONARY else {}
	var out: Array = []
	for fd in SimFlavor.catalogue(SimData.get_shared()):
		var t: String = str(fd.get("title", ""))
		out.append({"id": str(fd.get("id", "")), "title": t, "desc": str(fd.get("about", "")), "era": str(fd.get("era", "")), "count": int(fc.get(t, 0))})
	return out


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
