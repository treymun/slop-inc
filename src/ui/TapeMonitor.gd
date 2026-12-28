class_name TapeMonitor
extends Control

## Single playback path for previews, the archive and programme windows.
## Recording damage is in the transfer. Projection is driven by its transport.

# A monitor is reachable from GameState before the initial font import.
# Resolve physical faces when drawing through the common type cache.
const Press := preload("res://src/ui/Print.gd")
const TAPE_DIR: String = "res://assets/tapes/"
const INDEX_PATH: String = "res://assets/tapes/index.json"
# 1919 era: each symptom has its own newsreel film of a soldier in the trenches (tools/tapes/film.py)
const FILM_DIR: String = "res://assets/tapes_1919/"
const FILM_INDEX_PATH: String = "res://assets/tapes_1919/index.json"

const BODY_COL := Color(0.085, 0.082, 0.080, 0.98)
const RECESS_COL := Color(0.015, 0.016, 0.018, 1.0)
const LABEL_COL := Color(0.925, 0.885, 0.78, 1.0)
const INK_COL := Color(0.13, 0.15, 0.32, 1.0)

static var _index: Dictionary = {}
static var _alias: Dictionary = {}   # trait id -> shared tape id (Transmission / Abilities tapes list their traits)
static var _index_loaded: bool = false
static var _film_index: Dictionary = {}
static var _film_alias: Dictionary = {}   # 1919: trait id -> shared film id (Transmission / Abilities films list their traits)
static var _film_loaded: bool = false
static var _web_fetching: Dictionary = {}  # web build: cache path -> true while its download runs
static var _levels: Dictionary = {}     # "tapes/<id>" / "tapes_1919/<id>" -> playback gain dB (tools/tapes/level_tapes.py)

## Emitted when a tape shown with play_once reaches its end (the event tapes on the map play once, then switch off).
signal finished_once

var allow_discovery := true        # observer and teaching desks can view but never collect
var play_once: bool = false        # play the tape through once instead of looping it
var with_score: bool = true        # the tapes' own score (index "music") under the tape
var premiere := false              # full programme or archive, never a hover

const MEDIA := ["vhs", "film", "phone", "cctv", "stream"]
var _scan: Dictionary = {}
var _medium := "vhs"
var _reduced := false
var _transport_paused := false
var _photo := _ListeningCard.new()
var _photo_path := ""
var _transport_muted := false
var external_captions := false
var _sound_line := preload("res://src/ui/RecordingCaption.gd").new()
var inspection := false  # Immediate, stable presentation for frame examination.
var aperture_only := false:
	set(on):
		aperture_only = on
		if _sticker:
			_sticker.visible = not on
			_layout()
var _slate: _Intertitle
var _slate_left := 0.0
var _presented: Dictionary = {}
var _pending_music := ""
var _music_delay := 0.0
var _mix_key := Vector3(-1, -1, -1)

var _vp: VideoStreamPlayer
var _mat: ShaderMaterial
var _sticker: _Sticker
var _film: ColorRect              # 1919 era: the footage plays as old cinema film
var _bbc: BackBufferCopy
var _clip: bool = false            # modern day: a posted clip with a view count
var _film_mode: bool = false       # 1919: a walnut cabinet instead of a 90s portable TV
var _tape_id: String = ""
var _showing: bool = false
## The campaign date for an event tape ("JUL 20, 2019" from SimState.get_date_string), set before show_tape. Event
## tapes happen on the campaign's own date: it goes on the sticker and, on the camcorder tapes, in the clock the
## game draws over the picture (their own clock is left off). "" = no campaign (the archive uses the date it was seen).
var stamp: String = ""
var _osd_img: Image
var _osd_tex: ImageTexture
var _osd_on: bool = false
var _osd_date: String = ""         # "JUL 20 2019", or "" for time only
var _osd_secs: int = 0             # the tape's start time of day in seconds
var _osd_cuts: Array = []          # [[frame, seconds skipped], ...]
var _osd_shown: int = -1
var _power: float = 0.0
var _t: float = 0.0
var _anim: Tween
var _static_tw: Tween
# The tapes' own score (assets/tapes/music_*.ogg): two players so the lullaby and the dread piece crossfade
var _mus: Array[AudioStreamPlayer] = []
var _mus_track: String = ""
var _mus_idx: int = 0
var _mus_tw: Array = [null, null]
var _ducked: bool = false

const PAD: float = 12.0
## The camcorder's 5x7 date-stamp font (tools/tapes/vhs.py), drawn at 2x on the 480x360 tape.
const OSD_GLYPHS: Dictionary = {
	"0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
	"2": "01110 10001 00001 00010 00100 01000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
	"4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
	"6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
	"8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
	"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
	"C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
	"E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
	"G": "01110 10001 10000 10111 10001 10001 01111", "J": "00111 00010 00010 00010 00010 10010 01100",
	"L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
	"N": "10001 10001 11001 10101 10011 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
	"P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
	"S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
	"U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
	"Y": "10001 10001 10001 01010 00100 00100 00100", ":": "00000 01100 01100 00000 01100 01100 00000",
}
const STICKER_H: float = 34.0
const FOOT_H: float = 24.0


static func _load_index() -> void:
	if _index_loaded:
		return
	_index_loaded = true
	if FileAccess.file_exists(INDEX_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(INDEX_PATH))
		if parsed is Dictionary:
			_index = parsed
			for tid in _index.keys():
				for nid in (_index[tid] as Dictionary).get("for", []):
					_alias[str(nid)] = str(tid)


static func _load_film_index() -> void:
	if _film_loaded:
		return
	_film_loaded = true
	if FileAccess.file_exists(FILM_INDEX_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILM_INDEX_PATH))
		if parsed is Dictionary:
			_film_index = parsed
			for fid in _film_index.keys():
				for nid in (_film_index[fid] as Dictionary).get("for", []):
					_film_alias[str(nid)] = str(fid)


## True when the campaign is in 1919 and this symptom has its own trench film.
static func has_film(nid: String) -> bool:
	if float(SimData.get_shared().era.get("old_world", 0.0)) <= 0.5:
		return false
	_load_film_index()
	var fid: String = film_for(nid)
	return fid != "" and _ogv_exists(FILM_DIR + fid + ".ogv")


## 1919 film for a trait: its own (symptoms) or the shared one that lists it (Transmission / Abilities).
static func film_for(nid: String) -> String:
	_load_film_index()
	return nid if _film_index.has(nid) else str(_film_alias.get(nid, ""))


## The tape that plays for a trait: its own, or the shared tape that lists it.
static func tape_for(nid: String) -> String:
	_load_index()
	return nid if _index.has(nid) else str(_alias.get(nid, ""))


## A saved world owns its edition even if another game is open behind it.
## Don't substitute a modern recording for a missing trench reel.
static func recorded_id(nid: String, film: bool) -> String:
	var reel := film_for(nid) if film else tape_for(nid)
	if reel.is_empty() or not _ogv_exists((FILM_DIR if film else TAPE_DIR) + reel + ".ogv"):
		return ""
	return reel


## True when a tape exists for this trait id.
static func has_tape(nid: String) -> bool:
	if has_film(nid):
		return true
	var tid: String = tape_for(nid)
	return tid != "" and _ogv_exists(TAPE_DIR + tid + ".ogv")


## The web build leaves the tapes out of its download (they are most of its size) and fetches each one the first
## time it plays, from tapes/ and tapes_1919/ next to the page (tools/build_web.sh copies them there). Every tape
## listed in an index has its .ogv (tools/tapes/build_indexes.py), so on the web the index alone says it exists.
static func _ogv_exists(path: String) -> bool:
	return OS.has_feature("web") or ResourceLoader.exists(path)


static func _web_cache_path(path: String) -> String:
	return "user://tape_cache/" + path.trim_prefix("res://assets/").replace("/", "_")


func _play_web(path: String, key: String) -> void:
	_vp.stop()
	_vp.stream = null
	var cache: String = _web_cache_path(path)
	if FileAccess.file_exists(cache):
		_start_web_stream(cache, key)
		return
	if _web_fetching.has(cache):
		return
	_web_fetching[cache] = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://tape_cache"))
	var req := HTTPRequest.new()
	# HTTPRequest reads one chunk per frame: big chunks keep a tape quick on a slow or background page
	req.download_chunk_size = 4 << 20
	add_child(req)
	req.request_completed.connect(func(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
		_web_fetching.erase(cache)
		req.queue_free()
		var saved: bool = false
		if result == HTTPRequest.RESULT_SUCCESS and code == 200 and body.size() > 0:
			var f := FileAccess.open(cache, FileAccess.WRITE)
			if f != null:
				f.store_buffer(body)
				f.close()
				saved = true
		if saved:
			if _tape_id == key and is_inside_tree():
				_start_web_stream(cache, key)
		else:
			push_warning("Tape download failed (%d / HTTP %d): %s" % [result, code, path])
			if _tape_id == key and play_once and _showing:
				finished_once.emit())
	var base: String = str(JavaScriptBridge.eval("new URL('.', location.href).href", true))
	if req.request(base + path.trim_prefix("res://assets/")) != OK:
		_web_fetching.erase(cache)
		req.queue_free()


func _start_web_stream(cache: String, key: String) -> void:
	if _tape_id != key:
		return
	var vs := VideoStreamTheora.new()
	vs.file = cache
	_vp.stream = vs
	_vp.play()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_vp = VideoStreamPlayer.new()
	_vp.expand = true
	_vp.loop = true
	_vp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vp.finished.connect(func():
		if play_once and _showing:
			finished_once.emit())
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://assets/shaders/crt_tape.gdshader")
	_vp.material = _mat
	add_child(_vp)
	# A single region copy is only required for a legacy recording standing
	# in for a lost print. Dedicated newsreels already contain their emulsion.
	_bbc = BackBufferCopy.new()
	_bbc.copy_mode = BackBufferCopy.COPY_MODE_DISABLED
	add_child(_bbc)
	_film = ColorRect.new()
	_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_film.visible = false
	var fm := ShaderMaterial.new()
	fm.shader = load("res://assets/shaders/old_film.gdshader")
	_film.material = fm
	add_child(_film)
	add_to_group("recording_screens")
	_photo.mouse_filter = MOUSE_FILTER_IGNORE
	_photo.hide()
	add_child(_photo)
	add_child(_sound_line)
	_slate = _Intertitle.new()
	_slate.mouse_filter = MOUSE_FILTER_IGNORE
	_slate.hide()
	add_child(_slate)
	_sticker = _Sticker.new()
	_sticker.visible = not aperture_only
	add_child(_sticker)
	for _i in range(2):
		var mp := AudioStreamPlayer.new()
		mp.volume_db = -80.0
		add_child(mp)
		_mus.append(mp)
	resized.connect(_layout)
	_layout()
	set_process(false)


## Height for a given width (4:3 picture plus the sticker and the bezel foot).
static func height_for(w: float) -> float:
	return STICKER_H * 0.6 + PAD + (w - PAD * 2.0) * 0.75 + FOOT_H


func _screen_rect() -> Rect2:
	if aperture_only:
		return Rect2(Vector2.ZERO,size)
	var w: float = size.x - PAD * 2.0
	return Rect2(Vector2(PAD, STICKER_H * 0.6 + PAD * 0.5), Vector2(w, w * 0.75))


func _layout() -> void:
	if _vp == null:
		return
	var r: Rect2 = _screen_rect()
	_vp.position = r.position
	_vp.size = r.size
	_film.position = r.position
	_film.size = r.size
	_slate.position = r.position
	_slate.size = r.size
	_photo.position = r.position
	_photo.size = r.size
	_sound_line.fit(r)
	if _bbc != null:
		_bbc.rect = Rect2(r.position, r.size)
	_sticker.size = Vector2(minf(size.x * (0.86 if size.x < 380.0 else 0.74), 330.0), STICKER_H)   # small sets: room for the label
	_sticker.position = Vector2(PAD + 4.0, -STICKER_H * 0.38)
	_sticker.pivot_offset = _sticker.size * 0.5
	queue_redraw()


static func can_collect(st: SimState) -> bool:
	return st != null and not st.is_tutorial and not preload("res://src/core/CareerLedger.gd").observer(st)


## A public broadcast may only add ordinary recordings. A case original
## needs a receipt from the case reader, even if an article shows it.
static func file_copy(st: SimState, item: Dictionary) -> void:
	if not can_collect(st) or item.is_empty(): return
	var film: bool = item.film
	var reel: String = item.id
	var info: Dictionary = index_entries(film).get(reel,{})
	if info.is_empty() or info.has("case8"): return
	var when: String = item.get("stamp","")
	var dated := _campaign_dated(reel,film) and not stamp_parts(when).is_empty()
	mark_seen(("film:" if film else "tape:") + reel, when if dated else "")


## Save discovery and its first dated receipt together. Older profiles
## may already know the recording without having its original date.
static func mark_seen(key: String, date: String = "") -> void:
	var seen: Dictionary = GameState.career.get("tapes_seen", {})
	var dates: Dictionary = GameState.career.get("tape_dates", {})
	var file_date := not date.is_empty() and not dates.has(key)
	if seen.get(key, false) and not file_date:
		return
	seen[key] = true
	GameState.career["tapes_seen"] = seen
	if file_date:
		dates[key] = date
		GameState.career["tape_dates"] = dates
	GameState.save_profile()


## "JUL 20, 2019" (or "JUL 20 2019") -> ["JUL", 20, 2019]; [] if it doesn't parse.
static func stamp_parts(s: String) -> Array:
	var p: PackedStringArray = s.replace(",", " ").split(" ", false)
	if p.size() < 3 or p[0].length() != 3 or not p[1].is_valid_int() or not p[2].is_valid_int():
		return []
	return [p[0].to_upper(), int(p[1]), int(p[2])]


## The trench detail films document the campaign, too. Historical news,
## evidence and old home videos carry their own independent dates.
static func _campaign_dated(id: String, film: bool) -> bool:
	return id.begins_with("ev_") or (film and (id.begins_with("sy_") or id.begins_with("ab_") or id.begins_with("tx_")))


static func index_entries(film: bool) -> Dictionary:
	_load_index()
	_load_film_index()
	return _film_index if film else _index


static func _level_db(folder: String, nid: String) -> float:
	if not _levels.has(folder):
		var path: String = "res://assets/%s/levels.json" % folder
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}
		_levels[folder] = parsed if typeof(parsed) == TYPE_DICTIONARY else {}
	return float((_levels[folder] as Dictionary).get(nid, 0.0))


func _apply_volume() -> void:
	var on: bool = not _transport_muted and bool(GameState.settings.get("tape_sound", true))
	var master: float = float(GameState.settings.get("master_volume", 0.85))
	var sfx: float = float(GameState.settings.get("sfx_volume", 0.85))
	# Legacy files carry measured gain offsets. Applying these again to a
	# mastered transfer destroys the balance between camera, room and score.
	var lv := 0.0
	if int(_scan.get("revision", 0)) < 8:
		lv = _level_db("tapes_1919" if _tape_id.begins_with("film:") else "tapes", _tape_id.trim_prefix("film:"))
	_vp.volume_db = (linear_to_db(master * sfx * 0.55) + lv) if on and master * sfx > 0.0 else -80.0
	_mix_key = _mix_signature()
	if _music_db() <= -80.0:
		if _pending_music.is_empty():
			_pending_music = _mus_track
		for i in _mus.size():
			if _mus_tw[i] != null and (_mus_tw[i] as Tween).is_valid():
				(_mus_tw[i] as Tween).kill()
			_mus[i].stop()
		_mus_track = ""
		if _ducked and _mix_key.x * _mix_key.y <= 0.0:
			AudioManager.duck_music(false)
			_ducked = false


func _mix_signature() -> Vector3:
	if _transport_muted or not bool(GameState.settings.get("tape_sound", true)):
		return Vector3.ZERO
	var settings := GameState.settings
	return Vector3(float(settings.get("master_volume", 0.85)), float(settings.get("sfx_volume", 0.85)), float(settings.get("music_volume", 0.65)))


## The private cassette and both shelves run on the same playback head.
static func configure_signal(mat:ShaderMaterial, scan:Dictionary, medium:String, film:=false, old:=false) -> void:
	mat.set_shader_parameter("medium", MEDIA.find(medium))
	mat.set_shader_parameter("revision", float(scan.get("revision", 0)))
	mat.set_shader_parameter("print_seed", float(scan.get("seed", 0)) / 512.0)
	var head := Vector4(0.104, 0.32, 0.107, 0.184)
	var run_in: Array = scan.get("thread_map", [])
	if run_in.size() == 4:
		head = Vector4(float(run_in[0]), float(run_in[1]), maxf(0.01, run_in[2]), maxf(0.03, run_in[3]))
	mat.set_shader_parameter("thread_map", head)
	mat.set_shader_parameter("frame_rate", float(scan.get("rate", 18 if film else 30)))
	mat.set_shader_parameter("duration", float(scan.get("duration", 0)))
	mat.set_shader_parameter("handling", maxi(0, ["normal", "heat", "nausea", "insanity", "flash"].find(scan.get("mode", "normal"))))
	for cue in ["strain_at", "unravel_at", "grab_at", "loss_at", "flare_at", "kick_at"]:
		mat.set_shader_parameter(cue, float(scan.get(cue, -12.0)))
	# Press times are seconds. Joins are frame indices of the destination shot.
	for key in ["press_at", "joins"]:
		var cues: Array = scan.get(key, [])
		var pair := Vector2(float(cues[0]) if cues.size() else -12.0, float(cues[1]) if cues.size() > 1 else -12.0)
		mat.set_shader_parameter("print_joins" if key == "joins" else "press_at", pair)
		if key == "joins":
			mat.set_shader_parameter("extra_joins", Vector2(float(cues[2]) if cues.size() > 2 else -12.0, float(cues[3]) if cues.size() > 3 else -12.0))
	mat.set_shader_parameter("pickup", clampf(float(scan.get("pickup", 0.0)), 0.0, 1.25))
	mat.set_shader_parameter("wear", clampf(float(scan.get("wear", 1.0)), 0.0, 1.34))
	mat.set_shader_parameter("edge_flare", clampf(float(scan.get("edge_flare", 0.85)), 0.0, 2.0))
	mat.set_shader_parameter("crop", 0.4 if old and not film else 0.0)


func _configure_deck(info: Dictionary, nid: String, film: bool, old: bool) -> void:
	_scan = info.get("scan8", {})
	# Cabinets used by the proof room may open a pilot before the catalogue
	# is replaced. Never infer damage timings or gain correction by era.
	var fallback := "film" if old else ("phone" if nid == "hi_notredame" else "vhs")
	_medium = str(_scan.get("medium", fallback)) if not (old and not film) else "film"
	if _medium not in MEDIA:
		_medium = fallback
	configure_signal(_mat,_scan,_medium,film,old)
	_film_mode = old
	_film.visible = old and not film
	_bbc.copy_mode = BackBufferCopy.COPY_MODE_RECT if _film.visible else BackBufferCopy.COPY_MODE_DISABLED
	(_film.material as ShaderMaterial).set_shader_parameter("amount", 0.66)
	_set_reduced(_safety_on())


func _safety_on() -> bool:
	return bool(GameState.settings.get("recording_stills",false)) or bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing", false))


func _set_reduced(on: bool) -> void:
	_reduced = on
	_mat.set_shader_parameter("motion", 0.0 if on else 1.0)
	_mat.set_shader_parameter("scan", 0.0 if on else 1.0)
	(_film.material as ShaderMaterial).set_shader_parameter("motion", 0.0 if on else 1.0)
	if on or _medium != "vhs":
		if _static_tw:
			_static_tw.kill()
		_mat.set_shader_parameter("static_amt", 0.0)


func intertitle_active() -> bool:
	return _slate_left > 0.0


## Pausing an intertitle must not start the film early on resume.
func set_transport_paused(on: bool) -> void:
	_transport_paused = on
	_vp.paused = on or intertitle_active()
	for p in _mus:
		p.stream_paused = on
	set_process(visible and not on)
	queue_redraw()


## Local controls never change the user's global levels. Recompute now even
## if the deck is paused, so toggling audio while holding a frame works.
func set_transport_muted(on: bool) -> void:
	if _transport_muted == on:
		return
	_transport_muted = on
	if _vp != null:
		_apply_volume()


func transport_rate() -> int:
	return maxi(1, int(_scan.get("rate", 18 if _film_mode else 30)))


func transport_length() -> float:
	var seconds := float(_scan.get("duration", 0.0))
	if seconds <= 0.0 and _vp.stream != null and _vp.has_method("get_stream_length"):
		seconds = float(_vp.call("get_stream_length"))
	return maxf(0.0, seconds)


func transport_time() -> float:
	if intertitle_active():
		return 0.0
	return _t if _transport_paused or not _vp.is_playing() else _vp.stream_position


func seek_transport(seconds: float, hold := true) -> void:
	if _vp.stream == null or not _showing:
		return
	_presented[_tape_id] = true
	_slate_left = 0.0
	_slate.hide()
	if _anim:
		_anim.kill()
	if _static_tw:
		_static_tw.kill()
	_mat.set_shader_parameter("static_amt", 0.0)
	modulate.a = 1.0
	_set_power(1.0)
	var rate := float(transport_rate())
	var length := transport_length()
	var last := maxf(0.0, length - 1.0 / rate) if length > 0.0 else maxf(0.0, seconds)
	_t = floorf(clampf(seconds, 0.0, last) * rate + 0.001) / rate
	_vp.paused = true
	if not _vp.is_playing():
		_vp.play()
	# Avoid floating-point truncation onto a preceding frame boundary.
	_vp.stream_position = _t + 0.0001
	_mat.set_shader_parameter("cue_time", _t)
	if _osd_on:
		_update_osd()
	set_transport_paused(hold)
	_sync_captions()


## Use an opaque card and also hide the live image. Playback, the end
## signal, the score and both caption clocks still follow the Theora file.
func refresh_presentation() -> void:
	var on := bool(GameState.settings.get("recording_stills",false))
	_vp.self_modulate.a = 0.0 if on else 1.0
	_photo.present(_photo_path if on else "", _medium)
	_photo.margin = on and not external_captions and bool(GameState.settings.get("recording_captions",false))
	_photo.queue_redraw()
	_sound_line.still = on
	_set_reduced(_safety_on())
	if on:
		_slate.hide()
		_slate_left = 0.0
		_vp.paused = _transport_paused
		if _showing:
			if _anim:
				_anim.kill()
			modulate.a = 1.0
			_set_power(1.0)
	_sync_captions()
	queue_redraw()


func _sync_captions() -> void:
	if external_captions: return
	var running:= _showing and not intertitle_active() and (_transport_paused or _vp.is_playing())
	_sound_line.cue(_t,running and bool(GameState.settings.get("recording_captions",false)))


func _begin_programme(key: String, info: Dictionary, film: bool) -> void:
	var track_info:Dictionary = {} if external_captions else info
	if track_info.has("case8") and not track_info.has("captions"):
		track_info = track_info.duplicate()
		track_info.captions = preload("res://src/ui/RecordingCaption.gd").case_track(str(info.case8),key.trim_prefix("film:"))
	_sound_line.load_track(track_info,_medium)
	_t = 0.0
	_mat.set_shader_parameter("cue_time", _t)
	_slate_left = 0.0
	_slate.hide()
	_transport_paused = false
	if film and premiere and not _presented.has(key) and not _reduced:
		_slate_left = 1.12
		var print_date := str(_scan.get("print_date", _sticker._date))
		_slate.present(_sticker._title, print_date, int(info.get("no", 0)))
	_vp.paused = intertitle_active()
	for p in _mus:
		p.stream_paused = false
	if not with_score:
		return
	var track := str(info.get("music", ""))
	# Contemporary transfers retain only their on-location sound. A pianist
	# accompanies the silent programme. Both respect the player's music mix.
	if not film and int(_scan.get("revision", 0)) >= 8:
		track = ""
	if _mus_track != track:
		_stop_music()
	_pending_music = track
	_music_delay = 0.2 if premiere else 0.55


## Only the dossier and the documentary supply records from a finished
## campaign. A shelf preview has no campaign and case files need a receipt.
func show_recorded(st: SimState, trait_id: String, title: String) -> void:
	var film := st.era_id == "e1919"
	var reel := recorded_id(trait_id, film)
	if reel.is_empty():
		hide_tape(true)
		return
	show_tape(reel, title, int(film))
	if not _showing or _vp.stream == null or st.status == "ongoing" or st.is_tutorial:
		return
	file_copy(st,{"film":film,"id":reel,"stamp":stamp})


## Play the tape for `nid`. `title` is the symptom's display name. `force_film` (the tape archive): -1 picks by
## the current era, 0 plays the 1997 tape, 1 the 1919 film.
func show_tape(trait_id: String, title: String, force_film: int = -1) -> void:
	_load_index()
	_load_film_index()
	var film: bool = has_film(trait_id) if force_film < 0 else force_film == 1
	if force_film < 0 and not has_tape(trait_id):
		hide_tape()
		return
	var nid: String = film_for(trait_id) if film else tape_for(trait_id)
	if nid == "":
		hide_tape()
		return
	var info: Dictionary = _film_index.get(nid, {}) if film else _index.get(nid, {})
	var old: bool = float(SimData.get_shared().era.get("old_world", 0.0)) > 0.5 if force_film < 0 else film
	_clip = (EraStyle.get_s("ticker_badge") == "LIVE") if force_film < 0 else false
	var archive_id := ("film:" if film else "tape:") + nid
	var ev := nid.begins_with("ev_")
	var dated := _campaign_dated(nid, film)
	var sp: Array = stamp_parts(stamp) if dated else []
	if force_film < 0 and allow_discovery and not info.has("case8"):
		mark_seen(archive_id, stamp if not sp.is_empty() else "")
	if dated and sp.is_empty():
		sp = stamp_parts(str((GameState.career.get("tape_dates", {}) as Dictionary).get(archive_id, "")))
	var ev_short: String = ("%s %d '%02d" % [sp[0], sp[1], int(sp[2]) % 100]) if not sp.is_empty() else ""
	_sticker.period = old
	var carrier := str(info.get("scan8", {}).get("medium", ""))
	_sticker.digital = carrier in ["phone", "stream", "cctv"] or nid == "hi_notredame"
	if inspection and _sticker.digital:
		var kind := str({"phone":"CLIP","cctv":"CAM","stream":"FEED"}.get(carrier,"CLIP"))
		_sticker.set_text("%s %02d" % [kind, int(info.get("no",0))], title.to_upper(), ev_short if ev else str(info.get("date","")))
	elif film:
		var issued := ("%s %d" % [sp[0], sp[2]]) if not sp.is_empty() else str(info.get("date", "1919"))
		_sticker.set_text("REEL %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), issued)
	elif old:
		_sticker.set_text("REEL %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), "1919")
	elif ev:
		# just the date: "POSTED MAY 13 '26" left the label too little room on the small set ("CORRIDO…")
		_sticker.set_text(("CLIP %02d" if _clip else "TAPE %02d") % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), ev_short)
	elif _clip:
		# Modern day: the same found tape, digitised and posted online
		# (a real event of the era is dated by the event itself, not the year it went online)
		var posted: String = str(info.get("date", "")) if nid.begins_with("hi_") and str(info.get("date", "")) != "" else "POSTED %d" % SimData.get_shared().era_start_year("modern")
		_sticker.set_text("CLIP %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), posted)
	else:
		_sticker.set_text("TAPE %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), str(info.get("date", "")))
	_configure_deck(info, nid, film, old)
	_photo_path = "res://assets/tape_thumbs/%s/%s.jpg" % ["film" if film else "vhs",nid]
	refresh_presentation()
	# the camcorder clock for a tape that has none of its own (index "clock": its start time of day)
	var clock: String = "" if (film or old or _medium in ["stream", "phone"]) else str(info.get("clock", ""))
	_osd_on = clock != ""
	if _osd_on:
		var hm: PackedStringArray = clock.split(" ")[0].split(":")
		var pm: bool = clock.ends_with("PM")
		_osd_secs = (int(hm[0]) % 12) * 3600 + int(hm[1]) * 60 + (int(hm[2]) if hm.size() > 2 else 0) + (43200 if pm else 0)
		_osd_cuts = info.get("cuts", [])
		_osd_date = ("%s %02d %d" % [sp[0], sp[1], sp[2]]) if not sp.is_empty() else ""
		_osd_shown = -1
	_mat.set_shader_parameter("osd_on", 1.0 if _osd_on else 0.0)
	var key: String = ("film:" if film else "") + nid
	_vp.loop = not play_once
	if key != _tape_id:
		_tape_id = key
		_begin_programme(key, info, film)
		# Source changes also resume the intertitle clock after a held
		# frame. A visible set bypasses the normal power-on path below.
		set_process(true)
		_apply_volume()
		var ogv: String = (FILM_DIR if film else TAPE_DIR) + nid + ".ogv"
		if OS.has_feature("web"):
			_play_web(ogv, key)
		else:
			_vp.stream = load(ogv)
			_vp.play()
		if _osd_on:
			_update_osd()
		if _showing:
			_channel_static()
	elif not _vp.is_playing() and _vp.stream != null:
		_vp.play()
	_vp.paused = _transport_paused or intertitle_active()
	if _showing:
		return
	_showing = true
	visible = true
	set_process(true)
	if _anim:
		_anim.kill()
	if inspection:
		_set_power(1.0)
		modulate.a = 1.0
		return
	_anim = create_tween()
	if _reduced or _medium != "vhs":
		_set_power(1.0)
		modulate.a = 0.0
		_anim.tween_property(self, "modulate:a", 1.0, 0.12)
	else:
		modulate.a = 1.0
		_set_power(0.0)
		_anim.tween_method(_set_power, 0.0, 1.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_channel_static(0.35)


## Power the monitor off. `instant` skips the animation (closing the screen, switching tabs).
func hide_tape(instant: bool = false) -> void:
	if not _showing and not visible:
		return
	_showing = false
	_sound_line.cue(0.,false)
	if _anim:
		_anim.kill()
	if instant or _safety_on() or _medium != "vhs":
		_finish_hide()
		return
	_anim = create_tween()
	_anim.tween_method(_set_power, _power, 0.0, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_anim.tween_callback(_finish_hide)


func _music_db() -> float:
	if _transport_muted or not bool(GameState.settings.get("tape_sound", true)):
		return -80.0
	var master: float = float(GameState.settings.get("master_volume", 0.85))
	var music: float = float(GameState.settings.get("music_volume", 0.65))
	return linear_to_db(master * music) - 14.0 if master * music > 0.0 else -80.0


func _fade(i: int, to_db: float, dur: float, stop_after: bool) -> void:
	if _mus_tw[i] != null and (_mus_tw[i] as Tween).is_valid():
		(_mus_tw[i] as Tween).kill()
	var tw := create_tween()
	tw.tween_property(_mus[i], "volume_db", to_db, dur).set_trans(Tween.TRANS_SINE)
	if stop_after:
		var p: AudioStreamPlayer = _mus[i]
		tw.tween_callback(func(): p.stop())
	_mus_tw[i] = tw


## Start (or crossfade to) the tape score, and duck the game's own music underneath it.
func _play_music(track: String, dir: String = TAPE_DIR) -> void:
	if DisplayServer.get_name() == "headless" or _mus.is_empty():
		return
	var path: String = dir + "music_%s.ogg" % track
	if not ResourceLoader.exists(path):
		return
	var target: float = _music_db()
	if target <= -80.0:
		return
	if track == _mus_track and _mus[_mus_idx].playing:
		_fade(_mus_idx, target, 0.5, false)
		return
	var old: int = _mus_idx
	_mus_idx = 1 - _mus_idx
	var p: AudioStreamPlayer = _mus[_mus_idx]
	var st: AudioStream = load(path)
	if st is AudioStreamOggVorbis:
		(st as AudioStreamOggVorbis).loop = true
	p.stream = st
	p.volume_db = minf(-48.0, target)
	p.play()
	_fade(_mus_idx, target, 0.9, false)
	if _mus[old].playing:
		_fade(old, -80.0, 0.45, true)
	if not _ducked:
		AudioManager.duck_music(true)
		_ducked = true
	_mus_track = track


func _stop_music() -> void:
	if _mus_track == "" and not _ducked:
		return
	for i in range(_mus.size()):
		if _mus[i].stream_paused:
			_mus[i].stop()
		elif _mus[i].playing:
			if is_inside_tree():
				_fade(i, -80.0, 0.38, true)
			else:
				_mus[i].stop()
	_mus_track = ""
	if _ducked:
		AudioManager.duck_music(false)
		_ducked = false


func _exit_tree() -> void:
	_stop_music()


func _finish_hide() -> void:
	if _showing:
		return
	visible = false
	set_process(false)
	_vp.stop()
	_photo_path = ""
	_photo.present("",_medium)
	_slate.hide()
	_slate_left = 0.0
	_transport_paused = false
	_vp.paused = false
	_pending_music = ""
	_tape_id = ""
	_stop_music()


func _set_power(v: float) -> void:
	_power = v
	_mat.set_shader_parameter("power", v)
	_sticker.modulate.a = clampf(v * 1.6, 0.0, 1.0)
	queue_redraw()


func _channel_static(strength: float = 1.0) -> void:
	if inspection or _medium != "vhs" or _reduced:
		return
	strength *= 0.14 if int(_scan.get("revision", 0)) >= 8 else 0.25
	if _static_tw:
		_static_tw.kill()
	_mat.set_shader_parameter("static_amt", strength)
	_static_tw = create_tween()
	_static_tw.tween_method(func(v: float): _mat.set_shader_parameter("static_amt", v), strength, 0.0, 0.14)


func _process(delta: float) -> void:
	if _transport_paused:
		return
	if _reduced != _safety_on():
		_set_reduced(not _reduced)
		if _reduced and _showing:
			if _anim:
				_anim.kill()
			modulate.a = 1.0
			_set_power(1.0)
	if _mix_key != _mix_signature():
		_apply_volume()
		if not _mus_track.is_empty():
			_fade(_mus_idx, _music_db(), 0.08, false)
	if with_score and _showing:
		_music_delay -= delta
		if _music_delay <= 0.0:
			if not _ducked and _mix_key.x * _mix_key.y > 0.0 and DisplayServer.get_name() != "headless":
				AudioManager.duck_music(true)
				_ducked = true
			if not _pending_music.is_empty() and _music_db() > -80.0:
				_play_music(_pending_music, FILM_DIR if _film_mode else TAPE_DIR)
				_pending_music = ""
	if intertitle_active():
		_slate_left = maxf(0.0, _slate_left - delta) if not _reduced else 0.0
		_slate.modulate.a = smoothstep(0.0, 0.14, _slate_left)
		if intertitle_active():
			return
		_presented[_tape_id] = true
		_slate.hide()
		_vp.paused = false
	if _vp.is_playing():
		_t = _vp.stream_position
		_mat.set_shader_parameter("cue_time", _t)
	_sync_captions()
	if _osd_on:
		_update_osd()
	if _film.visible:
		(_film.material as ShaderMaterial).set_shader_parameter("time_sec", _t)
	queue_redraw()


## Redraws the camcorder clock when its second changes: the campaign date over the tape's own time of day,
## ticking with the playback (and jumping where the tape was paused, "cuts").
func _update_osd() -> void:
	var pos: float = _vp.stream_position if _vp.is_playing() else _t
	var secs: int = _osd_secs + int(pos)
	for c in _osd_cuts:
		if int(pos * 30.0) >= int(c[0]):
			secs += int(c[1])
	secs = posmod(secs, 86400)
	if secs == _osd_shown and _osd_tex != null:
		return
	_osd_shown = secs
	if _osd_img == null:
		_osd_img = Image.create(480, 360, false, Image.FORMAT_RGBA8)
	_osd_img.fill(Color(0, 0, 0, 0))
	var col := Color8(235, 235, 235)
	if _osd_date != "":
		_osd_text(24, 360 - 64, _osd_date, col)
	var h24: int = secs / 3600
	_osd_text(24, 360 - 42, "%d:%02d:%02d %s" % [h24 % 12 if h24 % 12 != 0 else 12, (secs / 60) % 60, secs % 60, "AM" if h24 < 12 else "PM"], col)
	if _osd_tex == null:
		_osd_tex = ImageTexture.create_from_image(_osd_img)
		_mat.set_shader_parameter("osd_tex", _osd_tex)
	else:
		_osd_tex.update(_osd_img)


## The 5x7 font at 2x with a 1-pixel shadow, as vhs.py burns it in.
func _osd_text(x: int, y: int, text: String, col: Color) -> void:
	var cx: int = x
	for ch in text.to_upper():
		var g: String = str(OSD_GLYPHS.get(ch, ""))
		if g != "":
			var rows: PackedStringArray = g.split(" ")
			for ry in range(rows.size()):
				for rx in range(rows[ry].length()):
					if rows[ry][rx] == "1":
						var px: int = cx + rx * 2
						var py: int = y + ry * 2
						_osd_img.fill_rect(Rect2i(px + 1, py + 1, 2, 2), Color(0, 0, 0, 1))
						_osd_img.fill_rect(Rect2i(px, py, 2, 2), col)
		cx += 12


func _draw() -> void:
	if aperture_only:
		return
	var body := Rect2(Vector2.ZERO, size)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.17, 0.11, 0.07, 0.98) if _film_mode else BODY_COL
	sb.border_color = Color(0.925, 0.900, 0.855, 0.16)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(7)
	sb.shadow_color = Color(0, 0, 0, 0.55)
	sb.shadow_size = 14
	sb.shadow_offset = Vector2(0, 6)
	draw_style_box(sb, body)
	# top sheen + a few moulding lines, like a cheap 90s portable
	draw_rect(Rect2(Vector2(3, 3), Vector2(size.x - 6, 2)), Color(1, 1, 1, 0.05))
	var sr: Rect2 = _screen_rect()
	var recess := sr.grow(5.0)
	var rs := StyleBoxFlat.new()
	rs.bg_color = RECESS_COL
	rs.set_corner_radius_all(10)
	rs.border_color = Color(0, 0, 0, 0.9)
	rs.set_border_width_all(2)
	draw_style_box(rs, recess)
	# Foot controls and counter lie outside the exposed image.
	var fy: float = sr.end.y + 9.0
	if inspection:
		_draw_transport_case(fy, sr)
		return
	for k in range(7):
		var x: float = size.x - PAD - 8.0 - float(k) * 7.0
		draw_rect(Rect2(Vector2(x, fy + 2.0), Vector2(3.0, FOOT_H - 12.0)), Color(0, 0, 0, 0.6))
	var f: Font = ThemeFactory.font_mono()
	var playing: bool = _showing and (_vp.is_playing() or _transport_paused or intertitle_active())
	var foot_s: String = "PLAY" if playing else "STOP"
	if _clip and playing:
		var views: float = 180000.0 + float(abs(hash(_tape_id)) % 3200000) + _t * 37.0
		foot_s = "PLAYING  ·  %.1fM VIEWS" % (views / 1.0e6) if views >= 1.0e6 else "PLAYING  ·  %dK VIEWS" % int(views / 1000.0)
	elif _film_mode and playing:
		foot_s = "PROJECTING"
		f = Press.face("OldStandard-Bold")
	if _photo.visible and playing:
		foot_s = "STILL"
	if _transport_paused:
		foot_s = "PAUSED"
	var point := 12 if size.x >= 294.0 else 10
	draw_string(f, Vector2(PAD + 18.0, fy + 11.0), foot_s, HORIZONTAL_ALIGNMENT_LEFT, -1, point,
		Color(0.925, 0.900, 0.855, 0.83))
	if _film_mode:
		draw_rect(Rect2(PAD + 2.0, fy + 4.0, 9.0, 5.0), Color("edba6b") if playing else Color("715a36"))
		return
	var led_on: bool = playing and (_reduced or _transport_paused or fmod(_t, 1.0) < 0.62)
	draw_circle(Vector2(PAD + 7.0, fy + 7.0), 3.2, Color(0.95, 0.18, 0.12, 1.0) if led_on else Color(0.3, 0.06, 0.05, 1.0))
	if led_on:
		draw_circle(Vector2(PAD + 7.0, fy + 7.0), 6.0, Color(1.0, 0.2, 0.1, 0.18))


func _draw_transport_case(y: float, aperture: Rect2) -> void:
	var face := Press.face("IBMPlexMono-Medium")
	var accent := Color("83d9b8")
	var digital := _medium in ["phone","cctv","stream"]
	var head := "SP   /   VHS"
	var rate := transport_rate()
	var number := maxi(0, floori(_t*rate + .001))
	var counter := "%02d:%02d:%02d" % [number / (rate*60), number / rate % 60, number % rate]
	if _film_mode:
		head = "18   FPS"
		accent = Color("ebc57b")
		counter = "FRAME  %03d" % [number+1]
		# Inlaid lines, brass screws and fluted rails of the hand-wound gate.
		for side in [6.,size.x-6.]:
			for dx in [-2.,2.]:
				draw_line(Vector2(side+dx,11),Vector2(side+dx,y-3.),Color(accent,.26),1.)
			for py in [8.,y+6.]:
				draw_circle(Vector2(side,py),2.4,Color("a27a48"),true,-1.,true)
				draw_line(Vector2(side-1.,py+1.),Vector2(side+1.,py-1.),Color("402914"),1.1,true)
		draw_line(Vector2(13,y+14),Vector2(size.x-13,y+14),Color(accent,.48),1.)
	elif digital:
		head = str({"phone":"MOBILE","stream":"FEED","cctv":"MONITOR"}[_medium])
		accent = Color("80dbee")
		draw_line(Vector2(12,y-3.),Vector2(size.x-12.,y-3.),Color(accent,.33),1.)
		for i in 4:
			draw_rect(Rect2(size.x-38.+i*5.,y+11.-(i+1)*2.6,3.,(i+1)*2.6),accent)
	else:
		# Moulded ribs and speaker slots of a portable tape deck.
		for i in 6:
			var x := size.x - PAD - 4. - i*6.
			draw_rect(Rect2(x+1.,y+2.,3.,11.),Color("4c4947"))
			draw_rect(Rect2(x,y+1.,3.,11.),Color("080a0b"))
		for side in [5.,size.x-5.]:
			for i in 8:
				var py := aperture.get_center().y+float(i-4)*5.
				draw_line(Vector2(side-2.,py),Vector2(side+2.,py),Color.BLACK,1.)
	var state := "HOLD" if _transport_paused else ("TITLE" if intertitle_active() else "PLAY")
	if _transport_muted:
		state += "  MUTE"
	var dot := Color("f1c56c") if _transport_paused else accent
	draw_circle(Vector2(18,y+6.),3.,dot,true,-1.,true)
	draw_string(face,Vector2(29.,y+10.),state,HORIZONTAL_ALIGNMENT_LEFT,-1,12,dot)
	if _photo.visible:
		head = "STILL"
	if size.x>=309.:
		draw_string(face,Vector2(109.,y+10.),head,HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color("c6bfb2"))
	var counter_w := face.get_string_size(counter,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x
	var px := size.x-counter_w-(24. if _film_mode else 60.)
	if px>101.:
		draw_rect(Rect2(px-6.,y-2.,counter_w+12.,16.),Color("080c0f"))
		draw_string(face,Vector2(px,y+10.),counter,HORIZONTAL_ALIGNMENT_LEFT,-1,12,accent)


class _ListeningCard extends Control:
	var cover: Texture2D
	var source_path := ""
	var period := false
	var margin := false

	func present(asset: String, medium: String) -> void:
		if source_path == asset:
			return
		period = medium == "film"
		source_path = asset
		visible = not asset.is_empty()
		cover = load(asset) if visible and ResourceLoader.exists(asset) else null
		queue_redraw()

	func _draw() -> void:
		var area := Rect2(Vector2.ZERO,size)
		# This remains opaque if a cover is unavailable during import.
		draw_rect(area, Color("181410" if period else "0b1014"))
		var ink := Color("e5c793" if period else "a8c8cd")
		var inset := maxf(1.0, floorf(size.x*.012))
		var field := size
		if margin and field.y > 94.:
			field.y -= minf(38.+field.y*.062,field.y*.34)
		var w := minf(660.0, minf(field.x-2.*inset,(field.y-2.*inset)*4./3.))
		if w < 8.0:
			return
		var extent := Vector2(w,roundf(w*.75))
		var print_rect := Rect2(((field-extent)*.5).round(),extent)
		if cover:
			draw_texture_rect(cover,print_rect,false)
		draw_rect(print_rect.grow(1.),Color(ink,.49),false,1.)


## A short, hand-set leader. Use the film type even when the archive has
## been opened in a present-day skin. The plate underneath stays on frame 1.
class _Intertitle extends Control:
	const INK := Color("f1dfb9")
	const RULE := Color("b4a079")
	const MONTHS := ["January","February","March","April","May","June","July","August","September","October","November","December"]
	var on_air := false
	var _head := ""
	var _issue := ""
	var _date := ""

	func present(head: String, date: String, issue: int) -> void:
		_head = head
		_issue = "Reel No. %d" % issue if issue > 0 else "News Reel"
		_date = date
		var parts := date.split("-")
		if parts.size() == 3 and int(parts[1]) in range(1,13):
			_date = "%d %s, %s" % [int(parts[2]), MONTHS[int(parts[1])-1], parts[0]]
		else:
			for month in MONTHS:
				if _date.begins_with(month.left(3).to_upper() + " "):
					_date = month + ", " + date.substr(4)
		modulate.a = 1.0
		show()
		queue_redraw()

	func _type(face: Font, text: String, place: float, point: float) -> void:
		var fs := maxi(12, roundi(point * size.x))
		while fs > 11 and face.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > size.x * 0.78:
			fs -= 1
		draw_string(face, Vector2(0, place * size.y + fs * 0.33), text, HORIZONTAL_ALIGNMENT_CENTER, size.x, fs, INK)

	func _draw() -> void:
		if size.x < 40.0:
			return
		var unit := size.x / 640.0
		var center := size * 0.5
		var base := Rect2(Vector2.ZERO, size)
		draw_rect(base, Color("171612"))
		for i in range(34):
			draw_rect(base.grow(-i * unit), Color(0.33, 0.28, 0.22, 0.028), false, unit)
		var inner := base.grow(-34.0 * unit)
		if on_air:
			# The station identifier and caption strip sit above and below
			# this picture. Set the upper and lower ornaments inside them.
			inner = inner.grow_individual(0.0, -size.y * 0.112, 0.0, -size.y * 0.112)
		draw_rect(inner.grow(6.0 * unit), RULE, false, maxf(1.0, 2.3 * unit), true)
		draw_rect(inner, RULE, false, maxf(1.0, unit), true)
		for x in [-1.0, 1.0]:
			for y in [-1.0, 1.0]:
				var where := center + Vector2(x, y) * inner.size * 0.5
				# A mitred corner, two engraved leaves and a rosette.
				draw_circle(where, unit * 13.0, Color("171612"))
				draw_circle(where, unit * 10.0, RULE, false, 1.6 * unit, true)
				draw_circle(where, unit * 3.5, INK, true, -1, true)
				for axis: Vector2 in [Vector2(-x,0.0), Vector2(0.0,-y)]:
					var side := Vector2(-x,-y) - axis
					var stem := where + axis * unit * 16.0
					draw_colored_polygon(PackedVector2Array([stem, stem + unit * (axis * 16.0 + side * 8.0), stem + unit * (axis * 64.0 + side * 4.0)]), RULE)
				var origin := center + Vector2(0, y * size.y * 0.127)
				draw_line(origin + Vector2(x * 13.0, 0) * unit, origin + Vector2(x * 88.0, 0) * unit, RULE, maxf(1.0, unit), true)
				draw_circle(origin + Vector2(x * 101.0, 0) * unit, 2.2 * unit, RULE, true, -1, true)
				if x > 0:
					draw_colored_polygon(PackedVector2Array([origin - Vector2(8,0)*unit, origin - Vector2(0,5)*unit, origin + Vector2(8,0)*unit, origin + Vector2(0,5)*unit]), INK)
		_type(Press.face("OldStandard-Regular"), _issue, 0.263, 0.045)
		_type(Press.face("OldStandard-Bold"), _head, 0.50, 0.071)
		_type(Press.face("OldStandard-Regular"), _date, 0.735, 0.049)


## The handwritten-label sticker on top of the monitor.
class _Sticker extends Control:
	var period := false
	var digital := false
	var _no: String = ""
	var _title: String = ""
	var _date: String = ""

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		rotation = deg_to_rad(-1.4)

	func set_text(no: String, title: String, date: String) -> void:
		_no = no.replace("TAPE", "CLIP") if digital else no
		rotation = 0.0 if period or digital else deg_to_rad(-1.4)
		_title = title
		_date = date
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0, 0, 0, 0.35))
		var ink := TapeMonitor.INK_COL
		if period:
			draw_rect(r, Color("cfb583"))
			draw_rect(r.grow(-3.0), Color("604b31"), false)
			for x in [6.5, size.x - 6.5]:
				draw_circle(Vector2(x, size.y * 0.5), 1.7, Color("53402b"))
			ink = Color("3c271d")
		elif digital:
			draw_rect(r, Color("1c2737"))
			draw_rect(r, Color("486176"), false)
			draw_rect(Rect2(0, 0, 3.0, size.y), Color("72becd"))
			ink = Color("e0f0ff")
		else:
			draw_rect(r, TapeMonitor.LABEL_COL)
			for k in range(1, 3):
				draw_line(Vector2(0, size.y * k / 3.0), Vector2(size.x, size.y * k / 3.0), Color(0.45, 0.55, 0.75, 0.25), 1.0)
			draw_line(Vector2(10, 0), Vector2(10, size.y), Color(0.85, 0.25, 0.25, 0.45), 1.0)
		var fb: Font = Press.face("OldStandard-Bold") if period else ThemeFactory.font_display_bold()
		var fm: Font = Press.face("OldStandard-Bold") if period else ThemeFactory.font_mono()
		var x: float = 16.0
		var small:=size.x<185.
		var printed_no:=_no.get_slice(" ",1) if small and " " in _no else _no
		var px:=14 if small else 17
		draw_string(fb, Vector2(x, size.y * 0.5 + 6.0), printed_no, HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink)
		x += fb.get_string_size(printed_no, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + 9.0
		var date_size := (13 if period else 12) if size.x > 260.0 else 11
		var inset := 15.0 if period else 10.0
		var date_w := fm.get_string_size(_date, HORIZONTAL_ALIGNMENT_LEFT, -1, date_size).x
		var title_w := size.x - x - date_w - inset - 5.0
		var show_date := not small and title_w >= 48.0
		if not show_date:
			title_w += date_w
		# a long label ("EMERGENCY WARD") on a small set: smaller writing first, then an ellipsis, never a cut-off word
		var fs: int = 16 if period else 14
		while fs > 10 and fb.get_string_size(_title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > title_w:
			fs -= 1
		var t: String = _title
		while t.length() > 3 and fb.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > title_w:
			t = t.left(t.length() - 2).strip_edges() + "…"
		draw_string(fb, Vector2(x, size.y * 0.5 + 6.0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs,
			Color(ink, 0.92))
		if show_date:
			draw_string(fm, Vector2(size.x - date_w - inset, size.y * 0.5 + 5.0), _date, HORIZONTAL_ALIGNMENT_LEFT, -1, date_size,
				Color("9eccda") if digital else Color("601d16"))
		if period or digital:
			return
		# a strip of clear tape holding the label on
		draw_rect(Rect2(Vector2(size.x * 0.42, -4.0), Vector2(36.0, 10.0)), Color(1, 1, 1, 0.22))
