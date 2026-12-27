class_name OptionsModal
extends Control

## Options, shared by the main menu and the pause menu. Every row is described once in `_schema()` (its page,
## section, kind, setting key and wording), and the pages, the search results, the "changed" marks, the per-row
## reset and the page reset are all built from that list. Changes apply at once and save a moment later.

signal closed

const TABS: Array = [
	{"id": "display", "name": "DISPLAY", "blurb": "Window, monitor, frame rate", "sub": "How the game sits on your screen and how fast it draws."},
	{"id": "graphics", "name": "GRAPHICS", "blurb": "Map detail, light, effects", "sub": "How the map looks. Lower settings run better on older graphics cards."},
	{"id": "map", "name": "MAP & CAMERA", "blurb": "Names, zoom, panning", "sub": "What the map tells you and how the camera moves."},
	{"id": "audio", "name": "AUDIO", "blurb": "Volumes and voices", "sub": "Volume for music, effects, the announcer and the sound of the era."},
	{"id": "gameplay", "name": "GAMEPLAY", "blurb": "Pauses, tokens, tapes", "sub": "Pauses, tokens, the found tapes and how a game ends."},
	{"id": "access", "name": "ACCESSIBILITY", "blurb": "Colour, motion, size", "sub": "Make the game easier to see, read and follow."},
	{"id": "controls", "name": "CONTROLS", "blurb": "Keys and mouse", "sub": "Keyboard and mouse. Ctrl+Tab moves between these pages, Ctrl+F searches them."},
]

const QUALITY := {
	"low": {"bloom": false, "weather": false, "film_grain": false, "cinematics": true, "traffic": "light", "daynight": false, "map_detail": false},
	"medium": {"bloom": true, "weather": false, "film_grain": true, "cinematics": true, "traffic": "light", "daynight": true, "map_detail": true},
	"high": {"bloom": true, "weather": true, "film_grain": true, "cinematics": true, "traffic": "full", "daynight": true, "map_detail": true},
}

const BINDS: Array = [
	["Q|E", "Open or close the Evolve screen"],
	["ARROWS|TAB", "In Evolution, move between traits or switch tabs. Number keys select tabs directly."],
	["ENTER", "Evolve the selected trait. Shift + Enter removes it if available."],
	["TAB", "View all countries, the news and the economy"],
	["J", "Read the case journal, find your next lead and follow a correspondent"],
	["B", "Open the bulletin desk to revisit footage. Press W there to watch the news."],
	["DRAG|WHEEL", "Turn the 3D specimen or change its magnification. Right-click to switch to the original slide."],
	["G", "Switch between the flat map and the globe"],
	["SPACE", "Pause or resume"],
	["1|2|3|4", "Game speed: 1×, 2.5×, 5× and 10×"],
	["WHEEL", "Zoom towards the pointer (speed and direction are in Map & Camera)"],
	["DRAG|WASD|ARROWS", "Move around the map"],
	["R", "Zoom back out to the whole world"],
	["H", "Photo mode: hide the interface"],
	["F12", "Save a picture in photo mode"],
	["POINT", "Collect DNA, or set the Cure back: move the pointer over a token"],
	["N", "Recent notices"],
	["ARROWS|ENTER", "Move between buttons in menus and press one"],
	["ESC", "Close what is open, or pause"],
	["CTRL+TAB", "Next page of Options (with Shift, the page before)"],
	["CTRL+F", "Search Options"],
]

var _active_tab: String = "display"
var _tab_btns: Dictionary = {}
var _body_box: VBoxContainer
var _scroll: ScrollContainer
var _tab_title: Label
var _tab_sub: Label
var _win: PanelContainer
var _search: LineEdit
var _saved_lbl: Label
var _saved_tw: Tween
var _btn_reset_page: Button
var _btn_reset_all: Button
var _confirm: String = ""      # which reset button is waiting for its second press
var _confirm_t: float = 0.0
var _save_t: float = -1.0      # seconds until the profile is written (sliders save once they settle)
var _pending_scale: bool = false
var _rows: Array = []          # {def, panel, dot, reset, ctrl}
var _hover_row: PanelContainer = null
var _sb_row: StyleBoxFlat
var _sb_row_hover: StyleBoxFlat


func _ready() -> void:
	add_to_group("kb_nav_root")
	theme = ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_sb_row = ThemeFactory.make_row_style(10, 11)
	_sb_row_hover = _sb_row.duplicate() as StyleBoxFlat
	_sb_row_hover.bg_color = Color(ThemeFactory.COL_TEXT, 0.035)
	_sb_row_hover.corner_radius_top_left = 4
	_sb_row_hover.corner_radius_top_right = 4
	_build_ui()
	get_viewport().size_changed.connect(_fit_window)
	visible = false


func _fit_window() -> void:
	if _win == null or not is_inside_tree():
		return
	var vp: Vector2 = size if size.x > 1.0 else get_viewport_rect().size
	_win.custom_minimum_size = Vector2(minf(1060.0, maxf(320.0, vp.x - 32.0)), minf(700.0, maxf(260.0, vp.y - 32.0)))


func open(initial_tab: String = "display") -> void:
	_fit_window()
	visible = true
	ThemeFactory.pop_in(self)
	AudioManager.play_sfx("ui_open")
	if _search != null:
		_search.text = ""
	_select_tab(initial_tab)


func close() -> void:
	if _save_t >= 0.0 or _pending_scale:
		_save_t = -1.0
		if _pending_scale:
			_pending_scale = false
			GameState.apply_settings()
		GameState.save_profile()
	visible = false
	AudioManager.play_sfx("ui_close")
	closed.emit()


# ---------------------------------------------------------------------------------------------------------
# The rows. kind: switch | slider | choice | action | section. `on` names the setting a row depends on (the row
# is dimmed while that is off, or while it is not `on_val`, or while it is `on_not`). `fmt` formats a slider's
# value: pct or x. `rebuild` redraws the page after a change (rows that other rows depend on).
# ---------------------------------------------------------------------------------------------------------

func _schema() -> Array:
	var S: Array = []
	var C_B: Color = ThemeFactory.COL_BONE
	var C_R: Color = ThemeFactory.COL_CRIMSON
	var C_A: Color = ThemeFactory.COL_AMBER

	# DISPLAY
	S.append({"tab": "display", "kind": "section", "title": "WINDOW"})
	var web: bool = OS.has_feature("web")
	if web:
		# a browser page: in the page or full screen (the browser leaves full screen on Esc), nothing else applies
		GameState.settings["display_mode"] = "fullscreen" if DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN] else "windowed"
		S.append({"tab": "display", "kind": "choice", "key": "display_mode", "title": "Window Mode",
			"desc": "Play inside the browser page, or full screen. Esc leaves full screen.",
			"choices": [["windowed", "IN THE PAGE"], ["fullscreen", "FULLSCREEN"]], "tags": "fullscreen"})
	else:
		S.append({"tab": "display", "kind": "choice", "key": "display_mode", "title": "Window Mode",
			"desc": "A window, a borderless window the size of your screen, or true full screen.",
			"choices": [["windowed", "WINDOWED"], ["borderless", "BORDERLESS"], ["fullscreen", "FULLSCREEN"]], "rebuild": true, "tags": "fullscreen"})
		S.append({"tab": "display", "kind": "choice", "key": "resolution", "title": "Window Size",
			"desc": "Window size when not full screen. The interface scales to fit.", "on": "display_mode", "on_val": "windowed",
			"choices": [["1280x720", "720P"], ["1600x900", "900P"], ["1920x1080", "1080P"], ["2560x1440", "1440P"]], "tags": "resolution"})
		var screens: int = DisplayServer.get_screen_count() if DisplayServer.get_name() != "headless" else 1
		if screens > 1:
			var mch: Array = [[-1, "AUTO"]]
			for i in range(mini(screens, 4)):
				mch.append([i, "SCREEN %d" % (i + 1)])
			S.append({"tab": "display", "kind": "choice", "key": "monitor", "title": "Monitor",
				"desc": "Which screen the game shows on. Auto leaves it wherever the window is.", "choices": mch, "tags": "screen display"})
	S.append({"tab": "display", "kind": "section", "title": "FRAME RATE"})
	if not web:
		S.append({"tab": "display", "kind": "switch", "key": "vsync", "title": "Vertical Sync", "accent": C_B,
			"desc": "Stops the picture tearing when you pan and zoom. Also holds the frame rate to your screen's refresh rate.", "tags": "fps tearing"})
	S.append({"tab": "display", "kind": "choice", "key": "max_fps", "title": "Frame Rate Limit",
		"desc": "A lower cap runs cooler and quieter on a laptop. The map is smooth from 60.",
		"choices": [[0, "NONE"], [30, "30"], [60, "60"], [120, "120"], [144, "144"]], "tags": "fps cap performance battery"})
	if not web:
		S.append({"tab": "display", "kind": "switch", "key": "bg_fps_saver", "title": "Save Power in Background", "accent": C_B,
			"desc": "Drops to 15 frames a second while another window is in front.", "tags": "fps battery unfocused"})
	S.append({"tab": "display", "kind": "switch", "key": "show_fps", "title": "Show Frame Rate", "accent": C_B,
		"desc": "A small frames-per-second counter in the top-right corner of every screen.", "tags": "fps counter performance"})
	S.append({"tab": "display", "kind": "section", "title": "SMOOTHING"})
	S.append({"tab": "display", "kind": "choice", "key": "msaa_2d", "title": "Line Anti-Aliasing",
		"desc": "Smooths the edges of flight paths, routes, rings and outlines. 4× costs the most.",
		"choices": [["off", "OFF"], ["2x", "2×"], ["4x", "4×"]], "tags": "msaa aliasing jagged"})

	# GRAPHICS
	S.append({"tab": "graphics", "kind": "choice", "key": "graphics_quality", "title": "Quality",
		"desc": "Sets the switches below at once. Change any of them and this shows Custom.",
		"choices": [["low", "LOW"], ["medium", "MEDIUM"], ["high", "HIGH"], ["custom", "CUSTOM"]], "rebuild": true, "tags": "preset performance"})
	S.append({"tab": "graphics", "kind": "section", "title": "THE MAP"})
	S.append({"tab": "graphics", "kind": "switch", "key": "map_detail", "title": "Close-Up Detail", "accent": C_B, "rebuild": true,
		"desc": "Zoomed in, the map shows real 2 km relief, crisp rivers and roads, and smooth borders and outbreak fronts. Turn it off if zooming in feels slow.",
		"tags": "resolution quality terrain zoom texture hd"})
	S.append({"tab": "graphics", "kind": "slider", "key": "map_brightness", "title": "Map Brightness", "min": 0.7, "max": 1.4, "step": 0.05, "fmt": "pct",
		"desc": "Lifts or darkens the map itself. The interface stays as it is.", "tags": "gamma dark bright"})
	S.append({"tab": "graphics", "kind": "section", "title": "LIGHT AND WEATHER"})
	S.append({"tab": "graphics", "kind": "switch", "key": "bloom", "title": "Bloom", "accent": C_B, "rebuild": true,
		"desc": "City lights and outbreak fronts glow.", "tags": "glow"})
	S.append({"tab": "graphics", "kind": "slider", "key": "bloom_strength", "title": "Glow Strength", "min": 0.3, "max": 1.6, "step": 0.05, "fmt": "pct", "on": "bloom",
		"desc": "How far the glow spreads around lights and fronts.", "tags": "bloom"})
	S.append({"tab": "graphics", "kind": "switch", "key": "daynight", "title": "Day and Night", "accent": C_B, "rebuild": true,
		"desc": "Sunlight sweeps across the map as time passes. Off keeps the map at night.", "tags": "sun"})
	S.append({"tab": "graphics", "kind": "switch", "key": "weather", "title": "Weather", "accent": C_B, "rebuild": true,
		"desc": "Seasonal clouds, cyclones, sea ice and snow cover.", "tags": "clouds snow"})
	S.append({"tab": "graphics", "kind": "switch", "key": "film_grain", "title": "Film Grain", "accent": C_B, "rebuild": true,
		"desc": "A fine grain over the whole screen, like printed film.", "tags": "noise"})
	S.append({"tab": "graphics", "kind": "switch", "key": "screen_vignette", "title": "Screen Vignette", "accent": C_B,
		"desc": "Darker corners on the map, and the glow at the screen's edge when the endgame gets tense.", "tags": "corners edge"})
	S.append({"tab": "graphics", "kind": "section", "title": "MAP ACTIVITY"})
	S.append({"tab": "graphics", "kind": "choice", "key": "traffic", "title": "Background Traffic", "rebuild": true,
		"desc": "Planes and ships going about their business. Infected and Cure flights always show.",
		"choices": [["full", "FULL"], ["light", "LIGHT"], ["off", "OFF"]], "tags": "planes ships"})
	S.append({"tab": "graphics", "kind": "switch", "key": "cinematics", "title": "Event Cam", "accent": C_B, "rebuild": true,
		"desc": "A small live inset shows turning points, like a nation falling. Click it to fly there.", "tags": "inset camera"})

	# MAP & CAMERA
	S.append({"tab": "map", "kind": "section", "title": "COUNTRY NAMES"})
	S.append({"tab": "map", "kind": "choice", "key": "map_labels", "title": "Country Names",
		"desc": "Every country, only the large ones, or none. The country you select is always named.",
		"choices": [["all", "ALL"], ["major", "LARGE ONLY"], ["off", "NONE"]], "rebuild": true, "tags": "labels text"})
	S.append({"tab": "map", "kind": "slider", "key": "label_scale", "title": "Name Size", "min": 0.8, "max": 1.5, "step": 0.05, "fmt": "pct", "on": "map_labels", "on_not": "off",
		"desc": "How big country and city names are drawn on the map.", "tags": "labels text font"})
	S.append({"tab": "map", "kind": "switch", "key": "city_names", "title": "City Names", "accent": C_B, "on": "map_labels", "on_val": "all",
		"desc": "Names the biggest cities as you zoom in, and more of them the closer you get. Capitals have a small square.", "tags": "labels text towns"})
	S.append({"tab": "map", "kind": "section", "title": "INFORMATION"})
	S.append({"tab": "map", "kind": "switch", "key": "show_hover_tooltip", "title": "Country Info on Hover", "accent": C_B,
		"desc": "Shows a small card with a country's numbers when you point at it.", "tags": "tooltip card"})
	S.append({"tab": "map", "kind": "switch", "key": "show_port_badges", "title": "Ports and Airports", "accent": C_B,
		"desc": "Marks each country's ports and airports when zoomed in, struck through when closed.", "tags": "badges icons"})
	S.append({"tab": "map", "kind": "switch", "key": "news_peek", "title": "News Preview on Hover", "accent": C_B,
		"desc": "Pointing at the news button shows the latest reports without opening the World screen.", "tags": "reports"})
	S.append({"tab": "map", "kind": "section", "title": "CAMERA"})
	S.append({"tab": "map", "kind": "slider", "key": "zoom_speed", "title": "Zoom Speed", "min": 0.5, "max": 2.0, "step": 0.1, "fmt": "x",
		"desc": "How far each turn of the scroll wheel zooms.", "tags": "wheel scroll mouse"})
	S.append({"tab": "map", "kind": "switch", "key": "invert_zoom", "title": "Invert Scroll Zoom", "accent": C_B,
		"desc": "Scroll up to zoom out instead of in.", "tags": "wheel mouse"})
	S.append({"tab": "map", "kind": "slider", "key": "camera_pan_speed", "title": "Keyboard Pan Speed", "min": 0.5, "max": 1.8, "step": 0.1, "fmt": "x",
		"desc": "How fast WASD and the arrow keys move the map.", "tags": "keys move"})
	S.append({"tab": "map", "kind": "switch", "key": "edge_pan", "title": "Edge Panning", "accent": C_B,
		"desc": "Rest the pointer at the edge of the window to move the map that way.", "tags": "mouse scroll move"})

	# AUDIO
	S.append({"tab": "audio", "kind": "section", "title": "VOLUME"})
	S.append({"tab": "audio", "kind": "slider", "key": "master_volume", "title": "Master Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "Everything at once.", "tags": "sound"})
	S.append({"tab": "audio", "kind": "slider", "key": "music_volume", "title": "Music", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "The soundtrack in menus and during a campaign.", "tags": "sound soundtrack"})
	S.append({"tab": "audio", "kind": "slider", "key": "sfx_volume", "title": "Sound Effects", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "Token pickups, evolving, mutations and Cure warnings.", "tags": "sound sfx"})
	S.append({"tab": "audio", "kind": "slider", "key": "voice_volume", "title": "Announcer Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct", "on": "announcer",
		"desc": "The news announcer who calls out big moments.", "tags": "voice sound"})
	S.append({"tab": "audio", "kind": "slider", "key": "ambience_volume", "title": "Ambience Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct", "on": "ambience",
		"desc": "The quiet sound of the era under the map.", "tags": "sound background"})
	S.append({"tab": "audio", "kind": "section", "title": "SOUNDS"})
	S.append({"tab": "audio", "kind": "switch", "key": "announcer", "title": "Announcer", "accent": C_B, "rebuild": true,
		"desc": "A news announcer calls out big moments, like the disease being discovered or the Cure being released.", "tags": "voice"})
	S.append({"tab": "audio", "kind": "switch", "key": "ambience", "title": "Ambience", "accent": C_B, "rebuild": true,
		"desc": "Telegraphs in 1919, a newsroom in 2019, the city today.", "tags": "sound background"})
	S.append({"tab": "audio", "kind": "switch", "key": "tape_sound", "title": "Tape Sound", "accent": C_R,
		"desc": "The sound on the found tapes: in the Evolve screen, on the map and in the end-of-game broadcast.", "tags": "voice"})
	S.append({"tab": "audio", "kind": "switch", "key": "mute_unfocused", "title": "Mute in Background", "accent": C_B,
		"desc": "Goes quiet when you switch to another window.", "tags": "sound focus"})
	S.append({"tab": "audio", "kind": "action", "title": "Test Sound", "desc": "Plays an evolve sound at the current volume.", "label": "PLAY", "action": "test_sound", "tags": "volume"})

	# GAMEPLAY
	S.append({"tab": "gameplay", "kind": "section", "title": "TIME"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_pause_alerts", "title": "Pause When Discovered", "accent": C_A,
		"desc": "Stops the clock when doctors identify your disease.", "tags": "auto pause"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_pause_mutations", "title": "Pause on Mutations", "accent": ThemeFactory.COL_VIOLET,
		"desc": "Stops the clock whenever your disease mutates on its own.", "tags": "auto pause"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "pause_unfocused", "title": "Pause When You Switch Away", "accent": C_A,
		"desc": "Stops the clock when another window comes to the front.", "tags": "auto pause focus alt tab"})
	S.append({"tab": "gameplay", "kind": "section", "title": "TOKENS"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_collect", "title": "Auto-Collect Tokens", "accent": C_A,
		"desc": "DNA and Cure tokens are picked up for you a moment after they appear, for the full amount. Nothing is taken off your score.",
		"warn": "Chasing tokens is a big part of how the game feels. With this on, a campaign can play itself and feel flat. Try it with this off first.",
		"tags": "dna bubbles pickups"})
	S.append({"tab": "gameplay", "kind": "section", "title": "FOUND TAPES"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "symptom_tapes", "title": "Trait Tapes", "accent": C_R,
		"desc": "Preview a tape by hovering over a trait or moving to it with the arrow keys."})
	S.append({"tab": "gameplay", "kind": "switch", "key": "event_tapes", "title": "Event Tapes", "accent": C_R,
		"desc": "Play short tapes on the map at major events. Click to read the report or right-click to dismiss. The bulletin desk keeps the footage even when this is off."})
	S.append({"tab": "gameplay", "kind": "section", "title": "ENDING"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "end_broadcast", "title": "News Broadcast", "accent": C_R,
		"desc": "Watch a report on the campaign with a replay, front pages and one last tape. Click to skip it. The finished world stays in your library."})
	S.append({"tab": "gameplay", "kind": "switch", "key": "era_intro", "title": "Era Title Card", "accent": C_B,
		"desc": "A new campaign opens with its era's title card: a 1919 intertitle, a 2019 news lower third or a phone notification today.", "tags": "intro"})

	# ACCESSIBILITY
	S.append({"tab": "access", "kind": "section", "title": "SEEING"})
	S.append({"tab": "access", "kind": "choice", "key": "cb_mode", "title": "Colourblind Mode",
		"desc": "Red-green: healthy towns glow paper-white instead of yellow and the Spread and Reach maps run blue to yellow. Blue-yellow: the Spread and Reach maps run grey to red and the Cure map grey to white.",
		"choices": [["off", "OFF"], ["rg", "RED-GREEN"], ["by", "BLUE-YELLOW"]], "rebuild": true, "tags": "color colour contrast deuteranopia protanopia tritanopia"})
	S.append({"tab": "access", "kind": "slider", "key": "ui_scale", "title": "Interface Size", "min": 0.8, "max": 1.3, "step": 0.05, "fmt": "pct",
		"desc": "Makes every menu and panel bigger or smaller. Applies when you let go of the slider.", "tags": "text font scale zoom"})
	S.append({"tab": "access", "kind": "section", "title": "MOTION AND LIGHT"})
	S.append({"tab": "access", "kind": "switch", "key": "reduced_motion", "title": "Reduced Motion", "accent": C_B,
		"desc": "Limits camera motion, stops automatic specimen rotation and lets you start story clips yourself.", "tags": "animation"})
	S.append({"tab": "access", "kind": "switch", "key": "reduce_flashing", "title": "Reduce Flashing", "accent": C_B,
		"desc": "Countries no longer flash bright when they are reached, closing borders don't snap bright and new outbreaks don't flicker.", "tags": "photosensitive epilepsy flash"})
	return S


# ---------------------------------------------------------------------------------------------------------

func _build_ui() -> void:
	var dim := ThemeFactory.make_frosted_backdrop(Color(0.42, 0.06, 0.09, 0.08), 0.62)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(dim)

	var ctr := CenterContainer.new()
	ctr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(ctr)

	var win := PanelContainer.new()
	_win = win
	win.custom_minimum_size = Vector2(1060, 700)
	win.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(ThemeFactory.COL_PANEL_SOLID, ThemeFactory.COL_BORDER_BRIGHT, 2, 1, 0, 0))
	ThemeFactory.decorate_panel(win)
	ctr.add_child(win)

	var root_v := VBoxContainer.new()
	root_v.add_theme_constant_override("separation", 0)
	win.add_child(root_v)

	# Title strip: the name on the left, search on the right
	var top_p := PanelContainer.new()
	top_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0, 0, 0, 0), ThemeFactory.COL_HAIRLINE, 0, 0, 24, 14))
	var top_h := HBoxContainer.new()
	top_h.add_theme_constant_override("separation", 14)
	var title := Label.new()
	title.text = "OPTIONS"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	title.add_theme_font_size_override("font_size", 24)
	top_h.add_child(title)
	_search = LineEdit.new()
	_search.placeholder_text = "Search settings  (Ctrl+F)"
	_search.custom_minimum_size = Vector2(280, 34)
	_search.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_search.clear_button_enabled = true
	_search.add_theme_font_size_override("font_size", 13)
	_search.text_changed.connect(func(_t: String): _rebuild_body())
	top_h.add_child(_search)
	top_p.add_child(top_h)
	root_v.add_child(top_p)
	root_v.add_child(ThemeFactory.make_divider(false))

	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 0)
	root_v.add_child(split)

	# Page list: each page's name over a one-line summary of what is on it
	var side_p := PanelContainer.new()
	side_p.custom_minimum_size = Vector2(224, 0)
	var side_sb := StyleBoxFlat.new()
	side_sb.bg_color = Color(0.036, 0.043, 0.056, 0.92) if ThemeFactory.skin == "modern" else ThemeFactory.COL_PANEL_WELL
	side_sb.content_margin_left = 10
	side_sb.content_margin_right = 10
	side_sb.content_margin_top = 14
	side_sb.content_margin_bottom = 14
	side_p.add_theme_stylebox_override("panel", side_sb)
	var side_v := VBoxContainer.new()
	side_v.add_theme_constant_override("separation", 4)
	for t_info in TABS:
		var tid: String = str(t_info["id"])
		var btn := Button.new()
		btn.text = ""
		btn.custom_minimum_size = Vector2(0, 52)
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			_select_tab(tid)
		)
		var lv := VBoxContainer.new()
		lv.name = "Lines"
		lv.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		lv.offset_left = 16
		lv.offset_right = -8
		lv.alignment = BoxContainer.ALIGNMENT_CENTER
		lv.add_theme_constant_override("separation", 1)
		lv.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var nl := Label.new()
		nl.name = "Name"
		nl.text = str(t_info["name"])
		nl.add_theme_font_override("font", ThemeFactory.font_caps())
		nl.add_theme_font_size_override("font_size", 13)
		lv.add_child(nl)
		var bl := Label.new()
		bl.text = "Window, frame rate" if OS.has_feature("web") and t_info["id"] == "display" else str(t_info["blurb"])
		bl.add_theme_font_size_override("font_size", 11)
		bl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
		bl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		lv.add_child(bl)
		btn.add_child(lv)
		_tab_btns[tid] = btn
		side_v.add_child(btn)
	side_p.add_child(side_v)
	split.add_child(side_p)
	split.add_child(ThemeFactory.make_divider(true))

	var right_m := MarginContainer.new()
	right_m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_m.add_theme_constant_override("margin_left", 22)
	right_m.add_theme_constant_override("margin_right", 12)
	right_m.add_theme_constant_override("margin_top", 16)
	right_m.add_theme_constant_override("margin_bottom", 8)
	split.add_child(right_m)

	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 4)
	right_m.add_child(rv)
	_tab_title = Label.new()
	_tab_title.add_theme_font_override("font", ThemeFactory.font_display_bold())
	_tab_title.add_theme_font_size_override("font_size", 18)
	_tab_title.add_theme_color_override("font_color", ThemeFactory.COL_TEXT)
	rv.add_child(_tab_title)
	_tab_sub = Label.new()
	_tab_sub.add_theme_font_size_override("font_size", 12)
	_tab_sub.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_tab_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rv.add_child(_tab_sub)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 6)
	rv.add_child(gap)

	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var body_m := MarginContainer.new()
	body_m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body_m.add_theme_constant_override("margin_right", 12)
	_body_box = VBoxContainer.new()
	_body_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body_box.add_theme_constant_override("separation", 0)
	body_m.add_child(_body_box)
	_scroll.add_child(body_m)
	rv.add_child(_scroll)

	# Footer: reset this page and reset everything (each asks for a second press), a "saved" note, Done
	root_v.add_child(ThemeFactory.make_divider(false))
	var foot_p := PanelContainer.new()
	foot_p.add_theme_stylebox_override("panel", ThemeFactory.make_panel_style(Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 0, 22, 12))
	var fh := HBoxContainer.new()
	fh.add_theme_constant_override("separation", 10)
	_btn_reset_page = Button.new()
	_btn_reset_page.custom_minimum_size = Vector2(176, 34)
	_btn_reset_page.pressed.connect(func(): _press_reset("page"))
	fh.add_child(_btn_reset_page)
	_btn_reset_all = Button.new()
	_btn_reset_all.custom_minimum_size = Vector2(176, 34)
	_btn_reset_all.pressed.connect(func(): _press_reset("all"))
	fh.add_child(_btn_reset_all)

	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fh.add_child(sp)
	_saved_lbl = Label.new()
	_saved_lbl.text = "✓  SAVED"
	_saved_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_saved_lbl.add_theme_font_override("font", ThemeFactory.font_mono())
	_saved_lbl.add_theme_font_size_override("font_size", 11)
	_saved_lbl.add_theme_color_override("font_color", ThemeFactory.COL_EMERALD)
	_saved_lbl.modulate.a = 0.0
	fh.add_child(_saved_lbl)
	var btn_done := Button.new()
	btn_done.text = "DONE"
	btn_done.custom_minimum_size = Vector2(124, 36)
	ThemeFactory.style_accent_button(btn_done, ThemeFactory.COL_CRIMSON, 14)
	btn_done.pressed.connect(close)
	fh.add_child(btn_done)
	foot_p.add_child(fh)
	root_v.add_child(foot_p)
	_style_reset_buttons()


func _style_reset_buttons() -> void:
	if _btn_reset_page == null:
		return
	for pair in [[_btn_reset_page, "page", "RESET THIS PAGE"], [_btn_reset_all, "all", "RESET EVERYTHING"]]:
		var b: Button = pair[0]
		var armed: bool = _confirm == str(pair[1])
		b.text = "PRESS AGAIN TO RESET" if armed else str(pair[2])
		if armed:
			ThemeFactory.style_accent_button(b, ThemeFactory.COL_AMBER, 11)
		else:
			ThemeFactory.style_ghost_button(b, 11)
	var searching: bool = _search != null and _search.text.strip_edges() != ""
	_btn_reset_page.visible = not searching and _active_tab != "controls"


func _press_reset(which: String) -> void:
	AudioManager.play_sfx("ui_click")
	if _confirm != which:
		_confirm = which
		_confirm_t = 3.0
		_style_reset_buttons()
		return
	_confirm = ""
	if which == "all":
		GameState.reset_settings_to_defaults()
	else:
		var keys: Array = []
		for d in _schema():
			if str(d.get("tab", "")) == _active_tab and d.has("key"):
				keys.append(str(d["key"]))
		if _active_tab == "graphics":
			keys.append_array((QUALITY["high"] as Dictionary).keys())
		GameState.reset_settings_keys(keys)
	_flash_saved()
	_rebuild_body()


func _select_tab(tid: String) -> void:
	_active_tab = tid
	_confirm = ""
	if _search != null and _search.text != "":
		_search.text = ""
	_rebuild_body()


func _style_tabs(searching: bool) -> void:
	for k in _tab_btns.keys():
		var b: Button = _tab_btns[k]
		var on: bool = (k == _active_tab) and not searching
		ThemeFactory.style_nav_item(b, ThemeFactory.COL_CRIMSON, 13)
		if on:
			var act_sb := StyleBoxFlat.new()
			act_sb.bg_color = Color(ThemeFactory.COL_CRIMSON.r, ThemeFactory.COL_CRIMSON.g, ThemeFactory.COL_CRIMSON.b, 0.16)
			act_sb.border_color = ThemeFactory.COL_CRIMSON if ThemeFactory.skin != "e1919" else ThemeFactory.COL_AMBER
			act_sb.border_width_left = 3
			act_sb.corner_radius_top_right = 4
			act_sb.corner_radius_bottom_right = 4
			b.add_theme_stylebox_override("normal", act_sb)
			b.add_theme_stylebox_override("hover", act_sb)
		var nl := b.get_node_or_null("Lines/Name") as Label
		if nl != null:
			nl.add_theme_color_override("font_color", ThemeFactory.COL_BONE if on else Color(ThemeFactory.COL_TEXT, 0.80))


func _rebuild_body(keep_scroll: bool = false) -> void:
	var scroll_v: int = _scroll.scroll_vertical if keep_scroll and _scroll != null else 0
	for ch in _body_box.get_children():
		_body_box.remove_child(ch)
		ch.queue_free()
	_rows.clear()
	_hover_row = null
	var q: String = _search.text.strip_edges().to_lower() if _search != null else ""
	_style_tabs(q != "")
	_style_reset_buttons()

	if q != "":
		_tab_title.text = "SEARCH"
		var hits: int = 0
		var schema: Array = _schema()
		for t_info in TABS:
			var tid: String = str(t_info["id"])
			var first: bool = true
			for d in schema:
				if str(d.get("tab", "")) != tid or str(d.get("kind", "")) == "section":
					continue
				var hay: String = (str(d.get("title", "")) + " " + str(d.get("desc", "")) + " " + str(d.get("tags", "")) + " " + str(t_info["name"])).to_lower()
				if not _matches(hay, q):
					continue
				if first:
					_add_section(str(t_info["name"]), hits == 0)
					first = false
				_build_row(d)
				hits += 1
			if tid == "controls":
				for b in BINDS:
					if _matches((str(b[0]) + " " + str(b[1]) + " controls keys").to_lower(), q):
						if first:
							_add_section("CONTROLS", hits == 0)
							first = false
						_add_bind_row(b)
						hits += 1
		if hits > 0:
			_tab_sub.text = "%d setting%s match." % [hits, "" if hits == 1 else "s"]
		else:
			_tab_sub.text = "Nothing matches \"%s\"." % _search.text.strip_edges()
	else:
		for t_info in TABS:
			if str(t_info["id"]) == _active_tab:
				_tab_title.text = str(t_info["name"])
				_tab_sub.text = str(t_info["sub"])
		if _active_tab == "controls":
			for b in BINDS:
				_add_bind_row(b)
		else:
			if _active_tab == "graphics":
				GameState.settings["graphics_quality"] = _current_quality()
			var first_sec: bool = true
			for d in _schema():
				if str(d.get("tab", "")) != _active_tab:
					continue
				if str(d.get("kind", "")) == "section":
					_add_section(str(d["title"]), first_sec)
					first_sec = false
				else:
					_build_row(d)
					first_sec = false
	_refresh_rows()
	if keep_scroll:
		_restore_scroll.call_deferred(scroll_v)


func _restore_scroll(v: int) -> void:
	if _scroll != null:
		_scroll.scroll_vertical = v


func _matches(hay: String, q: String) -> bool:
	for w in q.split(" ", false):
		if hay.find(w) < 0:
			return false
	return true


func _add_section(title_s: String, first: bool = false) -> void:
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 2 if first else 18)
	_body_box.add_child(gap)
	_body_box.add_child(ThemeFactory.make_section_header(title_s, ThemeFactory.COL_TEXT_MUTED))
	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 2)
	_body_box.add_child(gap2)


# --- rows ------------------------------------------------------------------------------------------------

func _build_row(d: Dictionary) -> void:
	var kind: String = str(d.get("kind", ""))
	var key: String = str(d.get("key", ""))
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _sb_row)
	panel.mouse_filter = Control.MOUSE_FILTER_PASS
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	panel.add_child(h)

	# changed mark: a small amber dot beside the name while the setting is not at its default
	var dot := _Dot.new()
	dot.custom_minimum_size = Vector2(8, 0)
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(dot)

	var lv := VBoxContainer.new()
	lv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lv.add_theme_constant_override("separation", 2)
	var tl := Label.new()
	tl.text = str(d.get("title", ""))
	tl.add_theme_font_override("font", ThemeFactory.font_body_semi())
	tl.add_theme_font_size_override("font_size", 14)
	lv.add_child(tl)
	var dl := Label.new()
	dl.text = str(d.get("desc", ""))
	dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dl.add_theme_font_size_override("font_size", 12)
	dl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	lv.add_child(dl)
	if d.has("warn"):
		var wl := Label.new()
		wl.text = "⚠  " + str(d["warn"])
		wl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		wl.add_theme_font_size_override("font_size", 12)
		wl.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		lv.add_child(wl)
	h.add_child(lv)

	# per-row reset, shown while the row is changed
	var rst := Button.new()
	rst.text = "↺"
	rst.tooltip_text = "Back to the default"
	rst.flat = true
	rst.custom_minimum_size = Vector2(28, 28)
	rst.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rst.focus_mode = Control.FOCUS_NONE
	rst.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	rst.add_theme_font_size_override("font_size", 16)
	rst.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	rst.add_theme_color_override("font_hover_color", ThemeFactory.COL_AMBER)
	rst.visible = false
	if key != "" and kind != "action":
		rst.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			var keys: Array = [key]
			if key == "graphics_quality":
				keys.append_array((QUALITY["high"] as Dictionary).keys())
			GameState.reset_settings_keys(keys)
			_flash_saved()
			_rebuild_body(true)
		)
	h.add_child(rst)

	var ctrl: Control = null
	match kind:
		"switch": ctrl = _make_switch(d)
		"slider": ctrl = _make_slider(d)
		"choice": ctrl = _make_choice(d)
		"action": ctrl = _make_action(d)
	if ctrl != null:
		ctrl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(ctrl)
	_body_box.add_child(panel)
	_rows.append({"def": d, "panel": panel, "dot": dot, "reset": rst, "ctrl": ctrl})


func _make_switch(d: Dictionary) -> Control:
	var key: String = str(d["key"])
	var accent: Color = d.get("accent", ThemeFactory.COL_BONE)
	var btn: Button = ThemeFactory.make_switch_button(bool(GameState.settings.get(key, false)), "ON", "OFF", accent)
	btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		var nv: bool = not bool(GameState.settings.get(key, false))
		GameState.settings[key] = nv
		ThemeFactory.update_switch_button(btn, nv, "ON", "OFF", accent)
		_after_change(d)
	)
	return btn


func _fmt_value(d: Dictionary, v: float) -> String:
	if str(d.get("fmt", "pct")) == "x":
		return "%.1f×" % v
	return "%d%%" % int(round(v * 100.0))


func _make_slider(d: Dictionary) -> Control:
	var key: String = str(d["key"])
	var ctrl_h := HBoxContainer.new()
	ctrl_h.custom_minimum_size = Vector2(250, 0)
	ctrl_h.add_theme_constant_override("separation", 10)
	var sl := HSlider.new()
	sl.min_value = float(d.get("min", 0.0))
	sl.max_value = float(d.get("max", 1.0))
	sl.step = float(d.get("step", 0.05))
	sl.value = float(GameState.settings.get(key, GameState.DEFAULT_SETTINGS.get(key, 1.0)))
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var vl := Label.new()
	vl.text = _fmt_value(d, sl.value)
	vl.custom_minimum_size = Vector2(50, 0)
	vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vl.add_theme_font_override("font", ThemeFactory.font_mono())
	vl.add_theme_font_size_override("font_size", 12)
	vl.add_theme_color_override("font_color", ThemeFactory.COL_BONE)
	sl.value_changed.connect(func(v: float):
		GameState.settings[key] = v
		vl.text = _fmt_value(d, v)
		_after_change(d, true)
	)
	ctrl_h.add_child(sl)
	ctrl_h.add_child(vl)
	return ctrl_h


func _same_val(a: Variant, b: Variant) -> bool:
	var na: bool = typeof(a) == TYPE_INT or typeof(a) == TYPE_FLOAT
	var nb: bool = typeof(b) == TYPE_INT or typeof(b) == TYPE_FLOAT
	if na and nb:
		return absf(float(a) - float(b)) < 0.001
	return str(a) == str(b)


func _make_choice(d: Dictionary) -> Control:
	var key: String = str(d["key"])
	var choices: Array = d["choices"]
	var seg_h := HBoxContainer.new()
	seg_h.add_theme_constant_override("separation", 4)
	var btns: Array = []
	var cur: Variant = GameState.settings.get(key, choices[0][0])
	for ch in choices:
		var val: Variant = ch[0]
		var b := Button.new()
		b.text = str(ch[1])
		b.custom_minimum_size = Vector2(0, 30)
		b.set_meta("val", val)
		btns.append(b)
		b.pressed.connect(func():
			AudioManager.play_sfx("ui_click")
			for bb in btns:
				ThemeFactory.style_choice(bb, _same_val((bb as Button).get_meta("val"), val), ThemeFactory.COL_BONE, 11)
			_pick_choice(d, val)
		)
		seg_h.add_child(b)
	for b in btns:   # styled once the row is complete, so its ends round off
		ThemeFactory.style_choice(b, _same_val((b as Button).get_meta("val"), cur), ThemeFactory.COL_BONE, 11)
	return seg_h


func _make_action(d: Dictionary) -> Control:
	var b := Button.new()
	b.text = str(d.get("label", "GO"))
	b.custom_minimum_size = Vector2(120, 32)
	ThemeFactory.style_ghost_button(b, 12)
	b.pressed.connect(func():
		match str(d.get("action", "")):
			"test_sound":
				AudioManager.play_sfx("evolve_purchase")
	)
	return b


func _pick_choice(d: Dictionary, val: Variant) -> void:
	var key: String = str(d["key"])
	match key:
		"display_mode":
			GameState.settings["display_mode"] = val
			GameState.settings["fullscreen"] = (str(val) == "fullscreen")
		"resolution":
			GameState.apply_window_resolution(str(val))
		"graphics_quality":
			if QUALITY.has(val):
				for k in (QUALITY[val] as Dictionary).keys():
					GameState.settings[k] = QUALITY[val][k]
			GameState.settings["graphics_quality"] = val
		"cb_mode":
			GameState.settings["cb_mode"] = val
			GameState.settings["high_contrast"] = str(val) != "off"
		_:
			GameState.settings[key] = val
	_after_change(d)


## Apply now; write the profile a moment later (a dragged slider would otherwise write it every frame).
func _after_change(d: Dictionary, from_slider: bool = false) -> void:
	var key: String = str(d.get("key", ""))
	if key == "ui_scale" and from_slider:
		_pending_scale = true   # rescaling the whole interface mid-drag moves the slider out from under the pointer
	else:
		GameState.apply_settings()
	_save_t = 0.4
	if bool(d.get("rebuild", false)):
		_rebuild_body.call_deferred(true)
	else:
		_refresh_rows()


func _refresh_rows() -> void:
	for r in _rows:
		var d: Dictionary = r["def"]
		if d.is_empty():
			continue
		var key: String = str(d.get("key", ""))
		var changed: bool = key != "" and str(d.get("kind", "")) != "action" and not GameState.is_setting_default(key)
		if key == "graphics_quality":
			changed = _current_quality() != "high"
		(r["dot"] as _Dot).on = changed
		(r["reset"] as Button).visible = changed
		var enabled: bool = true
		if d.has("on"):
			var dep: Variant = GameState.settings.get(str(d["on"]), GameState.DEFAULT_SETTINGS.get(str(d["on"]), true))
			if d.has("on_val"):
				enabled = str(dep) == str(d["on_val"])
			elif d.has("on_not"):
				enabled = str(dep) != str(d["on_not"])
			else:
				enabled = bool(dep)
		var ctrl: Control = r["ctrl"]
		if ctrl != null:
			_set_ctrl_enabled(ctrl, enabled)
		(r["panel"] as Control).modulate = Color(1, 1, 1, 1.0 if enabled else 0.45)


func _set_ctrl_enabled(c: Node, en: bool) -> void:
	if c is BaseButton:
		(c as BaseButton).disabled = not en
		(c as Control).mouse_filter = Control.MOUSE_FILTER_STOP if en else Control.MOUSE_FILTER_IGNORE
	elif c is Range:
		(c as Range).editable = en
		(c as Control).mouse_filter = Control.MOUSE_FILTER_STOP if en else Control.MOUSE_FILTER_IGNORE
	for ch in c.get_children():
		_set_ctrl_enabled(ch, en)


func _current_quality() -> String:
	for q in ["high", "medium", "low"]:
		var ok: bool = true
		for k in (QUALITY[q] as Dictionary).keys():
			if GameState.settings.get(k, QUALITY["high"][k]) != QUALITY[q][k]: # settings older saves lack count as the default
				ok = false
				break
		if ok:
			return q
	return "custom"


func _add_bind_row(b: Array) -> void:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _sb_row)
	panel.mouse_filter = Control.MOUSE_FILTER_PASS
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	var keys_h := HBoxContainer.new()
	keys_h.custom_minimum_size = Vector2(200, 0)
	keys_h.add_theme_constant_override("separation", 5)
	var parts: PackedStringArray = str(b[0]).split("|")
	for i in range(parts.size()):
		if i > 0:
			var orl := Label.new()
			orl.text = "/"
			orl.add_theme_font_size_override("font_size", 11)
			orl.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
			keys_h.add_child(orl)
		keys_h.add_child(_keycap(parts[i]))
	h.add_child(keys_h)
	var dl := Label.new()
	dl.text = str(b[1])
	dl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dl.add_theme_font_size_override("font_size", 13)
	dl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	h.add_child(dl)
	panel.add_child(h)
	_body_box.add_child(panel)
	_rows.append({"def": {}, "panel": panel, "dot": null, "reset": null, "ctrl": null})


## A key drawn as a small rounded cap.
func _keycap(t: String) -> Control:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(ThemeFactory.COL_TEXT, 0.07)
	sb.border_color = Color(ThemeFactory.COL_TEXT, 0.16)
	sb.border_width_bottom = 2
	sb.corner_radius_top_left = 4
	sb.corner_radius_top_right = 4
	sb.corner_radius_bottom_left = 4
	sb.corner_radius_bottom_right = 4
	sb.content_margin_left = 7
	sb.content_margin_right = 7
	sb.content_margin_top = 2
	sb.content_margin_bottom = 3
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", ThemeFactory.font_mono())
	l.add_theme_font_size_override("font_size", 11)
	l.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
	p.add_child(l)
	return p


func _flash_saved() -> void:
	if _saved_lbl == null:
		return
	if _saved_tw != null and _saved_tw.is_valid():
		_saved_tw.kill()
	_saved_lbl.modulate.a = 1.0
	_saved_tw = create_tween()
	_saved_tw.tween_interval(1.1)
	_saved_tw.tween_property(_saved_lbl, "modulate:a", 0.0, 0.6)


func _process(delta: float) -> void:
	if not visible:
		return
	if _save_t >= 0.0:
		_save_t -= delta
		if _save_t < 0.0:
			if _pending_scale and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
				_save_t = 0.1   # still dragging the Interface Size slider
			else:
				if _pending_scale:
					_pending_scale = false
					GameState.apply_settings()
				GameState.save_profile()
				_flash_saved()
	if _confirm != "":
		_confirm_t -= delta
		if _confirm_t <= 0.0:
			_confirm = ""
			_style_reset_buttons()
	# a soft highlight on the row under the pointer
	var mp: Vector2 = get_global_mouse_position()
	var hit: PanelContainer = null
	if _scroll != null and _scroll.get_global_rect().has_point(mp):
		for r in _rows:
			var p: PanelContainer = r["panel"]
			if is_instance_valid(p) and p.get_global_rect().has_point(mp):
				hit = p
				break
	if hit != _hover_row:
		if _hover_row != null and is_instance_valid(_hover_row):
			_hover_row.add_theme_stylebox_override("panel", _sb_row)
		_hover_row = hit
		if hit != null:
			hit.add_theme_stylebox_override("panel", _sb_row_hover)


func _input(event: InputEvent) -> void:
	if not visible or not (event is InputEventKey) or not event.is_pressed():
		return
	var k: InputEventKey = event as InputEventKey
	if k.keycode == KEY_TAB and k.ctrl_pressed:
		var idx: int = 0
		for i in range(TABS.size()):
			if str(TABS[i]["id"]) == _active_tab:
				idx = i
		idx = (idx + (TABS.size() - 1 if k.shift_pressed else 1)) % TABS.size()
		AudioManager.play_sfx("ui_click")
		_select_tab(str(TABS[idx]["id"]))
		get_viewport().set_input_as_handled()
	elif k.keycode == KEY_F and k.ctrl_pressed and _search != null:
		_search.grab_focus()
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		if _search != null and _search.text != "":
			_search.text = ""
			_rebuild_body()
		else:
			close()
		get_viewport().set_input_as_handled()


## The amber "changed" mark beside a row's name.
class _Dot extends Control:
	var on: bool = false:
		set(v):
			if v != on:
				on = v
				queue_redraw()

	func _draw() -> void:
		if on:
			draw_circle(Vector2(size.x * 0.5, 11.0), 3.0, ThemeFactory.COL_AMBER)
