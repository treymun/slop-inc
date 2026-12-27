class_name TapeMonitor
extends Control

## A little CRT that plays the found-footage symptom tape (assets/tapes/<symptom_id>.ogv) while the
## player points at a symptom hex. The clips are camcorder footage of a low-poly patient showing the
## symptom; they loop with a tracking glitch at the seam. Swapping tapes shows channel-change static,
## showing and hiding uses the old power-on / power-off line.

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

var play_once: bool = false        # play the tape through once instead of looping it
var with_score: bool = true        # the tapes' own score (index "music") under the tape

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
	# The film pass reads the screen. Frosted backdrops read it earlier in the frame, so refresh the copy here,
	# after the video has drawn, or the film would show the backdrop instead of the tape.
	_bbc = BackBufferCopy.new()
	_bbc.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(_bbc)
	_film = ColorRect.new()
	_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_film.visible = false
	var fm := ShaderMaterial.new()
	fm.shader = load("res://assets/shaders/old_film.gdshader")
	_film.material = fm
	add_child(_film)
	_sticker = _Sticker.new()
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
	if _bbc != null:
		_bbc.rect = Rect2(r.position, r.size)
	_sticker.size = Vector2(minf(size.x * (0.86 if size.x < 380.0 else 0.74), 330.0), STICKER_H)   # small sets: room for the label
	_sticker.position = Vector2(PAD + 4.0, -STICKER_H * 0.38)
	_sticker.pivot_offset = _sticker.size * 0.5
	queue_redraw()


## The tape archive on the main menu lists every tape and film; the ones you've watched while playing are found.
static func mark_seen(key: String) -> void:
	var seen: Dictionary = GameState.career.get("tapes_seen", {})
	if seen.has(key):
		return
	seen[key] = true
	GameState.career["tapes_seen"] = seen
	GameState.save_profile()


## "JUL 20, 2019" (or "JUL 20 2019") -> ["JUL", 20, 2019]; [] if it doesn't parse.
static func stamp_parts(s: String) -> Array:
	var p: PackedStringArray = s.replace(",", " ").split(" ", false)
	if p.size() < 3 or p[0].length() != 3 or not p[1].is_valid_int() or not p[2].is_valid_int():
		return []
	return [p[0].to_upper(), int(p[1]), int(p[2])]


## The date an event tape was first seen in a campaign, for the archive (career "tape_dates").
static func _remember_date(key: String, date: String) -> void:
	var dates: Dictionary = GameState.career.get("tape_dates", {})
	if dates.has(key):
		return
	dates[key] = date
	GameState.career["tape_dates"] = dates
	GameState.save_profile()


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
	var on: bool = bool(GameState.settings.get("tape_sound", true))
	var master: float = float(GameState.settings.get("master_volume", 0.85))
	var sfx: float = float(GameState.settings.get("sfx_volume", 0.85))
	# each tape's measured level correction keeps quiet and loud tapes close together
	var lv: float = _level_db("tapes_1919" if _tape_id.begins_with("film:") else "tapes", _tape_id.trim_prefix("film:"))
	_vp.volume_db = (linear_to_db(maxf(0.0001, master * sfx * 0.55)) + lv) if on else -80.0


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
	if force_film < 0:
		mark_seen(("film:" if film else "tape:") + nid)
	_clip = (EraStyle.get_s("ticker_badge") == "LIVE") if force_film < 0 else false
	# an event tape is dated by the campaign (or, in the archive, by the campaign it was seen in)
	var ev: bool = nid.begins_with("ev_")
	var sp: Array = stamp_parts(stamp) if ev else []
	if ev and sp.is_empty():
		sp = stamp_parts(str((GameState.career.get("tape_dates", {}) as Dictionary).get(("film:" if film else "tape:") + nid, "")))
	elif ev and force_film < 0:
		_remember_date(("film:" if film else "tape:") + nid, stamp)
	var ev_short: String = ("%s %d '%02d" % [sp[0], sp[1], int(sp[2]) % 100]) if not sp.is_empty() else ""
	if film and ev:
		_sticker.set_text("REEL %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), ("%s %d" % [sp[0], sp[2]]) if not sp.is_empty() else "")
	elif film:
		_sticker.set_text("REEL %02d" % int(info.get("no", 0)), str(info.get("label", title)).to_upper(), str(info.get("date", "1919")))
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
	_apply_volume()
	var reduced: bool = (bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing",false)))
	_mat.set_shader_parameter("motion", 0.0 if reduced else 1.0)
	_film.visible = old
	# the trench films have the old-film look baked in and no date stamp: no crop, a light extra pass, no TV lines
	_mat.set_shader_parameter("crop", 0.0 if film else (0.40 if old else 0.0))
	_mat.set_shader_parameter("scan", 0.0 if old or reduced else .42)
	_mat.set_shader_parameter("curve", 0.009 if old else 0.042)
	(_film.material as ShaderMaterial).set_shader_parameter("motion", 0.0 if reduced else 1.0)
	(_film.material as ShaderMaterial).set_shader_parameter("amount", 0.16 if film else 0.66)
	_film_mode = old
	# the camcorder clock for a tape that has none of its own (index "clock": its start time of day)
	var clock: String = "" if (film or old) else str(info.get("clock", ""))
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
	if with_score:
		_play_music(str(info.get("music", "lullaby")), FILM_DIR if film else TAPE_DIR)
	if _showing:
		return
	_showing = true
	visible = true
	set_process(true)
	if _anim:
		_anim.kill()
	_anim = create_tween()
	if reduced:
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
	if _anim:
		_anim.kill()
	if instant or (bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing",false))):
		_finish_hide()
		return
	_anim = create_tween()
	_anim.tween_method(_set_power, _power, 0.0, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_anim.tween_callback(_finish_hide)


func _music_db() -> float:
	if not bool(GameState.settings.get("tape_sound", true)):
		return -80.0
	var master: float = float(GameState.settings.get("master_volume", 0.85))
	var music: float = float(GameState.settings.get("music_volume", 0.65))
	# 10 dB under: the score files are mastered ~6 dB hotter than the tapes' own sound, which they used to cover
	return linear_to_db(maxf(0.0001, master * maxf(music, 0.35) * 0.95)) - 10.0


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
	p.volume_db = -40.0
	p.play(randf() * maxf(0.0, st.get_length() - 8.0))
	_fade(_mus_idx, target, 0.9, false)
	if _mus[old].playing:
		_fade(old, -50.0, 0.9, true)
	if not _ducked:
		AudioManager.duck_music(true)
		_ducked = true
	_mus_track = track


func _stop_music() -> void:
	if _mus_track == "" and not _ducked:
		return
	for i in range(_mus.size()):
		if _mus[i].playing:
			if is_inside_tree():
				_fade(i, -50.0, 0.6, true)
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
	_tape_id = ""
	_stop_music()


func _set_power(v: float) -> void:
	_power = v
	_mat.set_shader_parameter("power", v)
	_sticker.modulate.a = clampf(v * 1.6, 0.0, 1.0)
	queue_redraw()


func _channel_static(strength: float = 1.0) -> void:
	if GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false):
		_mat.set_shader_parameter("static_amt",0.)
		return
	strength *= .38
	if _static_tw:
		_static_tw.kill()
	_mat.set_shader_parameter("static_amt", strength)
	_static_tw = create_tween()
	_static_tw.tween_method(func(v: float): _mat.set_shader_parameter("static_amt", v), strength, 0.0, 0.24)
	if strength >= 0.34:
		AudioManager.play_sfx_pitched("dna_tick", 0.55)


func _process(delta: float) -> void:
	_t += delta
	if _osd_on:
		_update_osd()
	if _film.visible:
		(_film.material as ShaderMaterial).set_shader_parameter("time_sec", _t)
	queue_redraw()


## Redraws the camcorder clock when its second changes: the campaign date over the tape's own time of day,
## ticking with the playback (and jumping where the tape was paused, "cuts").
func _update_osd() -> void:
	var pos: float = _vp.stream_position if _vp.is_playing() else 0.0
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
	# foot: speaker slots, a PLAY readout and the LED
	var fy: float = sr.end.y + 9.0
	for k in range(7):
		var x: float = size.x - PAD - 8.0 - float(k) * 7.0
		draw_rect(Rect2(Vector2(x, fy + 2.0), Vector2(3.0, FOOT_H - 12.0)), Color(0, 0, 0, 0.6))
	var f: Font = ThemeFactory.font_mono()
	var playing: bool = _showing and _vp.is_playing()
	var foot_s: String = "PLAY" if playing else "STOP"
	if _clip and playing:
		var views: float = 180000.0 + float(abs(hash(_tape_id)) % 3200000) + _t * 37.0
		foot_s = "PLAYING  ·  %.1fM VIEWS" % (views / 1.0e6) if views >= 1.0e6 else "PLAYING  ·  %dK VIEWS" % int(views / 1000.0)
	elif _film_mode and playing:
		foot_s = "PROJECTING"
	draw_string(f, Vector2(PAD + 18.0, fy + 11.0), foot_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10,
		Color(0.925, 0.900, 0.855, 0.55))
	var led_on: bool = playing and fmod(_t, 1.0) < 0.62
	draw_circle(Vector2(PAD + 7.0, fy + 7.0), 3.2, Color(0.95, 0.18, 0.12, 1.0) if led_on else Color(0.3, 0.06, 0.05, 1.0))
	if led_on:
		draw_circle(Vector2(PAD + 7.0, fy + 7.0), 6.0, Color(1.0, 0.2, 0.1, 0.18))


## The handwritten-label sticker on top of the monitor.
class _Sticker extends Control:
	var _no: String = ""
	var _title: String = ""
	var _date: String = ""

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		rotation = deg_to_rad(-1.4)

	func set_text(no: String, title: String, date: String) -> void:
		_no = no
		_title = title
		_date = date
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(Rect2(r.position + Vector2(2, 3), r.size), Color(0, 0, 0, 0.35))
		draw_rect(r, TapeMonitor.LABEL_COL)
		# ruled lines and a red margin, like a real VHS label
		for k in range(1, 3):
			draw_line(Vector2(0, size.y * k / 3.0), Vector2(size.x, size.y * k / 3.0), Color(0.45, 0.55, 0.75, 0.25), 1.0)
		draw_line(Vector2(10, 0), Vector2(10, size.y), Color(0.85, 0.25, 0.25, 0.45), 1.0)
		var fb: Font = ThemeFactory.font_display_bold()
		var fm: Font = ThemeFactory.font_mono()
		var x: float = 16.0
		draw_string(fb, Vector2(x, size.y * 0.5 + 7.0), _no, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, TapeMonitor.INK_COL)
		x += fb.get_string_size(_no, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 9.0
		var date_w: float = fm.get_string_size(_date, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		var title_w: float = size.x - x - date_w - 14.0
		# a long label ("EMERGENCY WARD") on a small set: smaller writing first, then an ellipsis, never a cut-off word
		var fs: int = 14
		while fs > 10 and fb.get_string_size(_title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > title_w:
			fs -= 1
		var t: String = _title
		while t.length() > 3 and fb.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > title_w:
			t = t.left(t.length() - 2).strip_edges() + "…"
		draw_string(fb, Vector2(x, size.y * 0.5 + 6.0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs,
			Color(TapeMonitor.INK_COL, 0.92))
		draw_string(fm, Vector2(size.x - date_w - 8.0, size.y * 0.5 + 5.0), _date, HORIZONTAL_ALIGNMENT_LEFT, -1, 11,
			Color(0.55, 0.12, 0.12, 0.9))
		# a strip of clear tape holding the label on
		draw_rect(Rect2(Vector2(size.x * 0.42, -4.0), Vector2(36.0, 10.0)), Color(1, 1, 1, 0.22))
