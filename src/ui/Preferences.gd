extends RefCounted

## All search, keyboard help, control dependencies and reset sets are
## derived from this table. The edition supplies the lettering and stock.
const TABS:={
	"display":"Display", "graphics":"Graphics", "map":"Map & streets",
	"audio":"Sound", "gameplay":"Campaign", "access":"Accessibility", "controls":"Controls"
}
const DISPLAY:=["monitor","display_mode","resolution"]

const QUALITY := {
	"low": {"bloom": false, "weather": false, "film_grain": false, "cinematics": true, "traffic": "light", "daynight": false, "map_detail": false},
	"medium": {"bloom": true, "weather": false, "film_grain": true, "cinematics": true, "traffic": "light", "daynight": true, "map_detail": true},
	"high": {"bloom": true, "weather": true, "film_grain": true, "cinematics": true, "traffic": "full", "daynight": true, "map_detail": true},
}

const GUIDE:=[
	["Space","Pause the clock or resume at the last speed"],
	["1 / 2 / 3 / 4","Run at 1×, 2.5×, 5× or 10× speed"],
	["5","Stop at the next major event. Hold Shift for a limit of one week."],
	["Tab","World figures, countries, news and economy"],
	["F1","Field guide and campaign details"],
	["Ctrl + Enter","Advance from setup or confirm the selected country"],
	["Arrows / WASD","Pan the map. Drag to move or turn it. Scroll to zoom."],
	["Pointer","Move over a token for full credit"],
	["E","Alternate key to open and close evolution"],
	["2 / I","At the news desk, press 2 for pictures and I to inspect a recording."],
	["N / B","In Inspect, N opens the sound log. B marks the current frame."],
	["F11 / F12","In photo mode, show or hide markers with F11 and save with F12."],
	["Esc","Return to the previous view or pause the campaign"]
]
const BOARD:=[
	["Tab / 1–5","Change branch. Hold Shift with Tab to go back."],
	["I / Ctrl + F","Switch diagram and index, or search this branch"],
	["Arrows","Select a trait or browse the ledger"],
	["Enter","Evolve a trait. Hold Shift with Enter to remove it."],
	["Space / M","Enlarge a recording or hold the picture. M mutes the expanded view."]
]
const PAD:=[
	["Right stick","Wake and move the pointer. Hold A to drag and press X for right click."],
	["LB / RB","Scroll or zoom while the pointer is on. View returns to button navigation."],
	["D-pad","Return to navigation, then move focus. A selects and B backs out."],
	["Start","Continue from campaign setup, or open the menu from the map"],
	["Evolution","Without the pointer, use LB and RB to change branch. A evolves, X removes, Y opens the recording and View opens the index."]
]


static func rows() -> Array:
	var S: Array = []

	# DISPLAY
	S.append({"tab": "display", "kind": "section", "title": "Window"})
	var web: bool = OS.has_feature("web")
	if web:
		# a browser page: in the page or full screen (the browser leaves full screen on Esc), nothing else applies
		# The display owner supplies the current mode.
		S.append({"tab": "display", "kind": "choice", "key": "display_mode", "title": "Window Mode",
			"desc": "Play inside the browser page, or full screen. Esc leaves full screen.",
			"choices": [["windowed", "In the page"], ["fullscreen", "Fullscreen"]], "tags": "fullscreen"})
	else:
		S.append({"tab": "display", "kind": "choice", "key": "display_mode", "title": "Window Mode",
			"desc": "A window, a borderless window the size of your screen, or true full screen.",
			"choices": [["windowed", "Windowed"], ["borderless", "Borderless"], ["fullscreen", "Fullscreen"]], "tags": "fullscreen"})
		S.append({"tab": "display", "kind": "choice", "key": "resolution", "title": "Window Size",
			"desc": "Window size when not full screen. The interface scales to fit. You get 15 seconds to keep the change.", "on": "display_mode", "on_val": "windowed",
			"choices": [["1280x720", "720p"], ["1600x900", "900p"], ["1920x1080", "1080p"], ["2560x1440", "1440p"]], "tags": "resolution"})
		var screens: int = DisplayServer.get_screen_count() if DisplayServer.get_name() != "headless" else 1
		if screens > 1:
			var mch: Array = [[-1, "Auto"]]
			for i in range(mini(screens, 4)):
				mch.append([i, "SCREEN %d" % (i + 1)])
			S.append({"tab": "display", "kind": "choice", "key": "monitor", "title": "Monitor",
				"desc": "Which screen the game shows on. Auto leaves it wherever the window is.", "choices": mch, "tags": "screen display"})
	S.append({"tab": "display", "kind": "section", "title": "Frame rate"})
	if not web:
		S.append({"tab": "display", "kind": "switch", "key": "vsync", "title": "Vertical Sync",
			"desc": "Stops the picture tearing when you pan and zoom. Also holds the frame rate to your screen's refresh rate.", "tags": "fps tearing"})
	S.append({"tab": "display", "kind": "choice", "key": "max_fps", "title": "Frame Rate Limit",
		"desc": "A lower cap runs cooler and quieter on a laptop. Try 60 for the map.",
		"choices": [[0, "None"], [30, "30"], [60, "60"], [120, "120"], [144, "144"]], "tags": "fps cap performance battery"})
	if not web:
		S.append({"tab": "display", "kind": "switch", "key": "bg_fps_saver", "title": "Save Power in Background",
			"desc": "Drops to 15 frames a second while another window is in front.", "tags": "fps battery unfocused"})
	S.append({"tab": "display", "kind": "switch", "key": "show_fps", "title": "Show Frame Rate",
		"desc": "A small frames-per-second counter in the top-right corner of every screen.", "tags": "fps counter performance"})
	S.append({"tab": "display", "kind": "section", "title": "Smoothing"})
	S.append({"tab": "display", "kind": "choice", "key": "msaa_2d", "title": "Line Anti-Aliasing",
		"desc": "Smooths the edges of flight paths, routes, rings and outlines. 4× costs the most.",
		"choices": [["off", "Off"], ["2x", "2×"], ["4x", "4×"]], "tags": "msaa aliasing jagged"})

	# GRAPHICS
	S.append({"tab": "graphics", "kind": "choice", "key": "graphics_quality", "title": "Quality",
		"desc": "Sets detail, lighting, weather, grain and traffic together. Street quality follows this preset unless you choose another.",
		"choices": [["low", "Low"], ["medium", "Medium"], ["high", "High"]], "tags": "preset performance"})
	S.append({"tab": "graphics", "kind": "section", "title": "The map"})
	S.append({"tab": "graphics", "kind": "switch", "key": "map_detail", "title": "Close-Up Detail",
		"desc": "Adds fine relief and river detail, and smooths borders on the map. Turn this off if close views are slow.",
		"tags": "resolution quality terrain zoom texture hd"})
	S.append({"tab": "graphics", "kind": "slider", "key": "map_brightness", "title": "Map brightness", "min": 0.7, "max": 1.4, "step": 0.05, "fmt": "pct",
		"desc": "Lifts or darkens the map itself. The interface stays as it is.", "tags": "gamma dark bright"})
	S.append({"tab": "graphics", "kind": "section", "title": "Light and weather"})
	S.append({"tab": "graphics", "kind": "switch", "key": "bloom", "title": "Bloom",
		"desc": "City lights and outbreak fronts glow.", "tags": "glow"})
	S.append({"tab": "graphics", "kind": "slider", "key": "bloom_strength", "title": "Glow Strength", "min": 0.3, "max": 1.6, "step": 0.05, "fmt": "pct", "on": "bloom",
		"desc": "How far the glow spreads around lights and fronts.", "tags": "bloom"})
	S.append({"tab": "graphics", "kind": "switch", "key": "daynight", "title": "Day and Night",
		"desc": "Follow the sun across the map as time passes.", "tags": "sun"})
	S.append({"tab": "graphics", "kind": "switch", "key": "weather", "title": "Weather",
		"desc": "Seasonal clouds, cyclones, sea ice and snow cover.", "tags": "clouds snow"})
	S.append({"tab": "graphics", "kind": "switch", "key": "film_grain", "title": "Film Grain",
		"desc": "A fine grain over the whole screen, like printed film.", "tags": "noise"})
	S.append({"tab": "graphics", "kind": "switch", "key": "screen_vignette", "title": "Screen Vignette",
		"desc": "Darker corners on the map, and the glow at the screen's edge when the endgame gets tense.", "tags": "corners edge"})
	S.append({"tab": "graphics", "kind": "section", "title": "Map activity"})
	S.append({"tab": "graphics", "kind": "choice", "key": "traffic", "title": "Background Traffic",
		"desc": "Planes and ships going about their business. Infected and Cure flights always show.",
		"choices": [["full", "Full"], ["light", "Light"], ["off", "Off"]], "tags": "planes ships"})
	S.append({"tab": "graphics", "kind": "switch", "key": "cinematics", "title": "Event Cam",
		"desc": "Follow a major event in a live inset. Select it to move the camera there.", "tags": "inset camera"})

	S.append({"tab":"graphics","kind":"choice","key":"street_detail","title":"Street detail","tags":"city quality performance camera streets",
		"desc":"Choose the detail of street views separately. All settings keep country-specific buildings.",
		"choices":[["auto","Follow"],["low","Low"],["medium","Medium"],["high","High"]]})

	# MAP & CAMERA
	S.append({"tab": "map", "kind": "section", "title": "Country names"})
	S.append({"tab": "map", "kind": "choice", "key": "map_labels", "title": "Country Names",
		"desc": "Every country, only the large ones, or none. The country you select is always named.",
		"choices": [["all", "All"], ["major", "Large only"], ["off", "None"]], "tags": "labels text"})
	S.append({"tab": "map", "kind": "slider", "key": "label_scale", "title": "Name Size", "min": 0.8, "max": 1.5, "step": 0.05, "fmt": "pct", "on": "map_labels", "on_not": "off",
		"desc": "How big country and city names are drawn on the map.", "tags": "labels text font"})
	S.append({"tab": "map", "kind": "switch", "key": "city_names", "title": "City Names", "on": "map_labels", "on_val": "all",
		"desc": "Names the biggest cities as you zoom in, and more of them the closer you get. Capitals have a small square.", "tags": "labels text towns"})
	S.append({"tab": "map", "kind": "section", "title": "Information"})
	S.append({"tab": "map", "kind": "switch", "key": "show_hover_tooltip", "title": "Country Info on Hover",
		"desc": "Shows a small card with a country's numbers when you point at it.", "tags": "tooltip card"})
	S.append({"tab": "map", "kind": "switch", "key": "show_port_badges", "title": "Ports and Airports",
		"desc": "Marks each country's ports and airports when zoomed in, struck through when closed.", "tags": "badges icons"})
	S.append({"tab": "map", "kind": "switch", "key": "news_peek", "title": "News Preview on Hover",
		"desc": "Pointing at the news button shows the latest reports without opening the World screen.", "tags": "reports"})
	S.append({"tab": "map", "kind": "section", "title": "Camera"})
	S.append({"tab": "map", "kind": "slider", "key": "zoom_speed", "title": "Zoom Speed", "min": 0.5, "max": 2.0, "step": 0.1, "fmt": "x",
		"desc": "How far each turn of the scroll wheel zooms.", "tags": "wheel scroll mouse"})
	S.append({"tab": "map", "kind": "switch", "key": "invert_zoom", "title": "Invert Scroll Zoom",
		"desc": "Scroll up to zoom out instead of in.", "tags": "wheel mouse"})
	S.append({"tab": "map", "kind": "slider", "key": "camera_pan_speed", "title": "Keyboard Pan Speed", "min": 0.5, "max": 1.8, "step": 0.1, "fmt": "x",
		"desc": "How fast WASD and the arrow keys move the map.", "tags": "keys move"})
	S.append({"tab": "map", "kind": "switch", "key": "edge_pan", "title": "Edge Panning",
		"desc": "Rest the pointer at the edge of the window to move the map that way.", "tags": "mouse scroll move"})

	# AUDIO
	S.append({"tab": "audio", "kind": "section", "title": "Volume"})
	S.append({"tab": "audio", "kind": "slider", "key": "master_volume", "title": "Master Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "Everything at once.", "tags": "sound"})
	S.append({"tab": "audio", "kind": "slider", "key": "music_volume", "title": "Music", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "The soundtrack in menus and during a campaign.", "tags": "sound soundtrack"})
	S.append({"tab": "audio", "kind": "slider", "key": "sfx_volume", "title": "Sound Effects", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct",
		"desc": "Token pickups, evolving, mutations and Cure warnings.", "tags": "sound sfx"})
	S.append({"tab": "audio", "kind": "slider", "key": "voice_volume", "title": "Spoken Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct", "on": "announcer",
		"desc": "Dispatches, interviews and recorded voices.", "tags": "voice sound"})
	S.append({"tab": "audio", "kind": "slider", "key": "ambience_volume", "title": "Ambience Volume", "min": 0.0, "max": 1.0, "step": 0.05, "fmt": "pct", "on": "ambience",
		"desc": "The office and the streets heard beneath the score.", "tags": "sound background"})
	S.append({"tab": "audio", "kind": "section", "title": "Sounds"})
	S.append({"tab": "audio", "kind": "switch", "key": "classic_music", "title": "Classic Music",
		"desc": "Play the original three tracks. Off uses the new score, which changes with the world.", "tags": "classic score music adaptive soundtrack"})
	S.append({"tab": "audio", "kind": "switch", "key": "announcer", "title": "Announcer",
		"desc": "Spoken dispatches, interviews, witnesses and the narrator. Unvoiced reports still appear in print.", "tags": "voice"})
	S.append({"tab": "audio", "kind": "switch", "key": "ambience", "title": "Ambience",
		"desc": "Working offices, projected film, weak reception and the sound of each street.", "tags": "sound background"})
	S.append({"tab": "audio", "kind": "switch", "key": "tape_sound", "title": "Tape Sound",
		"desc": "Audio for recordings on the map, in evolution and in the final broadcast.", "tags": "voice"})
	S.append({"tab": "audio", "kind": "switch", "key": "mute_unfocused", "title": "Mute in Background",
		"desc": "Goes quiet when you switch to another window.", "tags": "sound focus"})
	S.append({"tab": "audio", "kind": "action", "title": "Test Sound", "desc": "Plays an evolve sound at the current volume.", "label": "Play", "action": "test_sound", "tags": "volume"})

	# GAMEPLAY
	S.append({"tab": "gameplay", "kind": "section", "title": "Time"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_pause_alerts", "title": "Pause When Discovered",
		"desc": "Stops the clock when doctors identify your disease.", "tags": "auto pause"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_pause_mutations", "title": "Pause on Mutations",
		"desc": "Stops the clock whenever your disease mutates on its own.", "tags": "auto pause"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "pause_unfocused", "title": "Pause When You Switch Away",
		"desc": "Stops the clock when another window comes to the front.", "tags": "auto pause focus alt tab"})
	S.append({"tab": "gameplay", "kind": "section", "title": "Tokens"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "auto_collect", "title": "Auto-Collect Tokens",
		"desc": "DNA and Cure tokens are picked up for you a moment after they appear, for the full amount. Nothing is taken off your score.",
		"tags": "dna bubbles pickups"})
	S.append({"tab": "gameplay", "kind": "section", "title": "Found tapes"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "symptom_tapes", "title": "Trait Tapes",
		"desc": "Preview a tape by hovering over a trait or moving to it with the arrow keys."})
	S.append({"tab": "gameplay", "kind": "switch", "key": "event_tapes", "title": "Event Tapes",
		"desc": "Play short tapes on the map at major events. Click to read the report or right-click to dismiss. The bulletin desk keeps the footage even when this is off."})
	S.append({"tab": "gameplay", "kind": "section", "title": "Ending"})
	S.append({"tab": "gameplay", "kind": "switch", "key": "end_broadcast", "title": "News Broadcast",
		"desc": "Watch a report on the campaign with a replay, front pages and one last tape. Click to skip it. The finished world stays in your library."})
	S.append({"tab": "gameplay", "kind": "switch", "key": "era_intro", "title": "Era Title Card",
		"desc": "Open a new campaign with a short introduction in the style of the era.", "tags": "intro"})

	# ACCESSIBILITY
	S.append({"tab": "access", "kind": "section", "title": "Seeing"})
	S.append({"tab": "access", "kind": "choice", "key": "cb_mode", "title": "Map palette",
		"desc": "Choose a map palette. The samples show the three map legends from low to high.",
		"choices": [["off", "Off"], ["rg", "Red-green"], ["by", "Blue-yellow"]], "tags": "color colour contrast deuteranopia protanopia tritanopia"})
	S.append({"tab":"access","kind":"switch","key":"contrast_text","title":"Extra contrast","tags":"high colour color text brightness",
		"desc":"Boost text, boundaries and map markers on the standard palette. Both alternate palettes already include extra contrast.","on":"cb_mode","on_val":"off"})
	S.append({"tab": "access", "kind": "slider", "key": "ui_scale", "title": "Interface Size", "min": 0.8, "max": 1.3, "step": 0.05, "fmt": "pct",
		"desc": "Makes every menu and panel bigger or smaller. Applies when you let go of the slider.", "tags": "text font scale zoom"})
	S.append({"tab":"access","kind":"switch","key":"recording_captions","title":"Campaign recording captions",
		"desc":"Describe sounds on campaign tapes and films, even with the volume down. The recording archive has its own CC button.", "tags":"hearing subtitles cc sound audio video"})
	S.append({"tab": "access", "kind": "section", "title": "Motion and light"})
	S.append({"tab": "access", "kind": "switch", "key": "reduced_motion", "title": "Reduced Motion",
		"desc": "Limits camera motion, stops automatic specimen rotation and lets you start story clips yourself.", "tags": "animation"})
	S.append({"tab": "access", "kind": "switch", "key": "reduce_flashing", "title": "Reduce Flashing",
		"desc": "Countries no longer flash bright when they are reached, closing borders don't snap bright and new outbreaks don't flicker.", "tags": "photosensitive epilepsy flash"})

	S.append({"tab":"access","kind":"switch","key":"recording_stills","title":"Listen with stills",
		"desc":"Show one still per recording, including in the archive. Sound, captions and the playback clock continue. Use this to avoid flashes in the footage.",
		"tags":"photo tape video recording film light flashes flicker motion audio"})

	S.append({"tab":"controls","kind":"section","title":"Controller pointer"})
	S.append({"tab":"controls","kind":"switch","key":"pad_cursor","title":"Right stick pointer","tags":"controller gamepad handheld cursor",
		"desc":"Move the right stick to point and click. Use the D-pad to go back to button navigation."})
	S.append({"tab":"controls","kind":"slider","key":"cursor_speed","title":"Pointer speed","tags":"gamepad cursor sensitivity","min":.45,"max":2.,"step":.05,"fmt":"x","on":"pad_cursor",
		"desc":"Sets how fast the pointer moves at full stick travel."})
	S.append({"tab":"controls","kind":"section","title":"Map shortcuts"})
	for original:String in GameState.MapKeys.NAMES:
		S.append({"tab":"controls","kind":"key","key":"map_keys","letter":original,
			"title":GameState.MapKeys.NAMES[original],"tags":"map keyboard action change binding remap shortcuts"})
	for section in [["Keyboard and mouse",GUIDE],["Evolution",BOARD],["Controller",PAD]]:
		S.append({"tab":"controls","kind":"section","title":section[0]})
		for hint in section[1]:
			S.append({"tab":"controls","kind":"guide","title":hint[1],"cap":hint[0],"tags":section[0]})
	return S


static func quality() -> String:
	for key in QUALITY:
		var match_all:=true
		for part in QUALITY[key]:
			if GameState.settings.get(part)!=QUALITY[key][part]:
				match_all=false
				break
		if match_all:return key
	return "custom"


static func enabled(row:Dictionary) -> bool:
	if not row.has("on"):return true
	var value:Variant=GameState.settings.get(row.on)
	if row.has("on_val"):return row.on_val==value
	if row.has("on_not"):return row.on_not!=value
	return bool(value)


static func changed(row:Dictionary) -> bool:
	if not row.has("key"):return false
	if row.kind=="key":return GameState.map_key(row.letter)!=row.letter
	if row.key=="graphics_quality":return quality()!="high"
	return not GameState.is_setting_default(row.key)


static func matches(item:Dictionary,query:String,section:String) -> bool:
	if query.is_empty():return true
	var search:="%s %s %s %s %s %s %s"%[TABS[item.tab],section,item.title,item.get("desc",""),item.get("tags",""),item.get("cap",""),item.get("key","")]
	if item.kind=="key":search+=" "+GameState.map_key(item.letter)
	for word in query.split(" ",false):
		if search.findn(word)<0:return false
	return true
