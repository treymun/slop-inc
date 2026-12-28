extends Node

## Music, sound effects, the era soundscape under the map, and announcer voice. Silent in headless test runs.

var _stopping:=false
var _music_player: AudioStreamPlayer
var _sfx_players: Array[AudioStreamPlayer] = []
var _sfx_cache: Dictionary = {}
var _music_cache: Dictionary = {}
var _current_track: String = ""
var _sfx_idx: int = 0
var _window_focused: bool = true
# --- SFX pool. Era variants: play_sfx("ui_click") plays ui_click_e1919.wav while the 1919 skin is on, falling back
# to ui_click.wav (tools/make_ui_sounds.py). Quick repeats (Grab All's motes) are capped per sound: past the cap a new
# copy restarts the oldest one, and every copy fired within SFX_STACK_MS beyond the first SFX_STACK_FREE plays
# SFX_STACK_DB quieter (down to -SFX_STACK_MAX_DB), so a burst stays a soft patter instead of piling into noise.
const SFX_POOL := 12
const SFX_VOICES := {"dna_tick": 3, "pop_dna": 2, "pop_cure": 2, "collect_mp": 3, "ui_click": 3,
	"ui_open": 2, "ui_close": 2, "desk_open": 1, "story_choice": 1, "checkpoint": 1, "specimen_open": 1}
const FOLEY_SECONDS := {"desk_open": 0.31, "story_choice": 0.24, "checkpoint": 0.19, "specimen_open": 0.39}
const FOLEY_RATE := 24000
const SFX_DEFAULT_VOICES := 4
const SFX_MAX_PITCH := {"dna_tick": 1.6}
const SFX_STACK_MS := 350
const SFX_STACK_FREE := 2
const SFX_STACK_DB := 1.5
const SFX_STACK_MAX_DB := 9.0
var _sfx_db: float = 0.0
var _sfx_names: Array[String] = []
var _sfx_gain_db: Array[float] = []
var _sfx_started: Array[int] = []
var _sfx_recent: Dictionary = {}     # name -> trigger times (ms) inside SFX_STACK_MS
var _sfx_resolved: Dictionary = {}   # "name|era" -> AudioStream (or null when neither file exists)
# --- Era soundscape (assets/audio/ambience/, tools/make_ambience.py): a quiet bed loops under the gameplay music,
# fading in when a gameplay track starts and out when a menu track starts, a stinger plays, or the GameSession scene
# goes away (results, menus). It follows the SFX volume (setting "ambience", default on, can switch it off).
# Beds are mastered to -30 LUFS; at the default mix (music 0.65, SFX 0.85) this trim puts them ~21 dB under
# gameplay_tension (-19.9 LUFS) and ~22 dB under endgame_crisis (-18.7 LUFS).
const AMBIENCE_TRIM_DB := -13.0
const AMBIENCE_DIR := "res://assets/audio/ambience/"
const AMBIENCE_TRACKS := ["gameplay_tension", "endgame_crisis"]
const AMBIENCE_SCENE := "res://src/scenes/GameSession.tscn"
const AMBIENCE_FADE_IN := 4.0
const AMBIENCE_FADE_OUT := 1.6
const AMBIENCE_DUCK_DB := -9.0
# seconds between accents (telegraph bursts, a phone pinging in another room); eras without accent files have none
const AMBIENCE_ACCENT_GAP := {"e1919": Vector2(8.0, 22.0), "e2019": Vector2(20.0, 50.0), "modern": Vector2(18.0, 45.0)}
var _amb_player: AudioStreamPlayer
var _amb_accent: AudioStreamPlayer
var _amb_timer: Timer
var _amb_cache: Dictionary = {}
var _amb_accents: Dictionary = {}    # era -> Array of accent streams
var _amb_era: String = ""
var _amb_on: bool = false
var _amb_fade: float = 0.0
var _amb_duck_db: float = 0.0
var _amb_accent_db: float = 0.0
var _amb_last_accent: int = -1
var _amb_tween: Tween
var _amb_duck_tween: Tween
var _amb_watch: float = 0.0
var _amb_setting: bool = true
var _voice_player: AudioStreamPlayer
var _voice_queue: Array[String] = []
var _voice_cache: Dictionary = {}
var _duck_tween: Tween
var _voice_duck: bool = false
var _duck_count: int = 0
# 1919: music on its own bus through a gramophone horn (band-limited, a little grit) with record crackle
var _music_bus: int = -1
var _crackle: AudioStreamPlayer
var _gramophone: bool = false
var _gram_amp: AudioEffectAmplify = null
# How much each track loses through the gramophone band-pass (measured with ffmpeg ebur128, tools/eras): made up
# per track so 1919 music plays as loud as it does today. Bass-heavy tracks lose the most.
const GRAMOPHONE_MAKEUP_DB := {"gameplay_tension": 14.4, "menu_ambient": 4.3, "endgame_crisis": 1.6}


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_window_focused = false
		apply_volumes()
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		_window_focused = true
		apply_volumes()


func _ready() -> void:
	set_process(false)   # only runs while the era soundscape plays (it watches for the game scene going away)
	if DisplayServer.get_name() == "headless":
		return
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "MusicPlayer"
	add_child(_music_player)
	_setup_music_bus()
	_voice_player = AudioStreamPlayer.new()
	_voice_player.name = "VoicePlayer"
	add_child(_voice_player)
	_voice_player.finished.connect(_on_voice_finished)
	for i in range(SFX_POOL):
		var p := AudioStreamPlayer.new()
		p.name = "SfxPlayer_%d" % i
		add_child(p)
		_sfx_players.append(p)
		_sfx_names.append("")
		_sfx_gain_db.append(0.0)
		_sfx_started.append(0)
	_amb_player = AudioStreamPlayer.new()
	_amb_player.name = "AmbiencePlayer"
	add_child(_amb_player)
	_amb_accent = AudioStreamPlayer.new()
	_amb_accent.name = "AmbienceAccent"
	add_child(_amb_accent)
	_amb_timer = Timer.new()
	_amb_timer.name = "AmbienceAccentTimer"
	_amb_timer.one_shot = true
	add_child(_amb_timer)
	_amb_timer.timeout.connect(_on_ambience_accent)
	_amb_setting = _ambience_enabled()
	apply_volumes()


func apply_volumes() -> void:
	if _stopping:return
	if DisplayServer.get_name() == "headless" or _music_player == null:
		return
	if _duck_tween != null and _duck_tween.is_valid():
		_duck_tween.kill()
	if _amb_duck_tween != null and _amb_duck_tween.is_valid():
		_amb_duck_tween.kill()
	# Turning narration off during a sentence must silence the live clip and
	# any queued announcements, without releasing a tape or dialogue's duck.
	if _voice_player != null and not bool(GameState.settings.get("announcer", true)):
		_voice_player.stop()
		_voice_queue.clear()
		_voice_duck = false
	var muted_bg: bool = (not _window_focused) and bool(GameState.settings.get("mute_unfocused", false))
	var master: float = 0.0 if muted_bg else float(GameState.settings.get("master_volume", 0.85))
	var music: float = float(GameState.settings.get("music_volume", 0.65))
	var sfx: float = float(GameState.settings.get("sfx_volume", 0.85))
	var duck_db: float = -9.0 if _is_ducked() else 0.0
	_music_player.volume_db = linear_to_db(maxf(0.0001, master * music)) + duck_db
	if _crackle != null:
		_crackle.volume_db = linear_to_db(maxf(0.0001, master * music * 0.30)) + duck_db
	_amb_duck_db = AMBIENCE_DUCK_DB if _is_ducked() else 0.0
	_sfx_db = linear_to_db(maxf(0.0001, master * sfx))
	for i in range(_sfx_players.size()):
		_sfx_players[i].volume_db = _sfx_db + _sfx_gain_db[i]
	if _voice_player != null:
		_voice_player.volume_db = linear_to_db(maxf(0.0001, master * clampf(float(GameState.settings.get("voice_volume", 0.85)), 0.0, 1.0))) + 1.5
	_apply_ambience_volume()
	# the soundscape switch (if Options grows one) takes effect at once
	var amb: bool = _ambience_enabled()
	if amb != _amb_setting:
		_amb_setting = amb
		if not amb:
			_ambience_stop()
		elif AMBIENCE_TRACKS.has(_current_track) and _in_game_scene():
			_ambience_start()


## Announcer line from assets/audio/voice/. Lines queue instead of talking over each other,
## and the music dips while the announcer speaks.
func play_voice(line: String) -> void:
	if _stopping:return
	if DisplayServer.get_name() == "headless" or _voice_player == null:
		return
	if not bool(GameState.settings.get("announcer", true)):
		return
	if _voice_player.playing:
		if _voice_queue.size() < 3 and not _voice_queue.has(line):
			_voice_queue.append(line)
		return
	var stream: AudioStream = _load_stream("res://assets/audio/voice/%s" % line, _voice_cache)
	if stream == null:
		return
	_voice_player.stream = stream
	_voice_player.play()
	_voice_duck = true
	_update_duck(true)


func _on_voice_finished() -> void:
	if _stopping:return
	# A queued line can become unavailable if the player switches off the
	# announcer mid-sentence. Always release the mix at the end of the queue.
	while not _voice_queue.is_empty():
		play_voice(_voice_queue.pop_front())
		if _voice_player.playing:
			return
	_voice_duck = false
	_update_duck(false)


func _is_ducked() -> bool:
	return _voice_duck or _duck_count > 0


## Pull the game music down (e.g. while a symptom tape plays its own score) or bring it back.
## Reference-counted so overlapping voice lines and tapes don't cut each other off.
func duck_music(on: bool) -> void:
	_duck_count = maxi(0, _duck_count + (1 if on else -1))
	_update_duck(on)


## Call after presenting a major decision. Reusing the panel is safe,
## including during a tape or a transition away from a paused session.
func duck_for_dialog(dialog: CanvasItem) -> void:
	if _music_player == null or not is_instance_valid(dialog) or not dialog.is_visible_in_tree():
		return
	var release := _end_dialog_duck.bind(dialog)
	if dialog.tree_exiting.is_connected(release):
		return
	dialog.visibility_changed.connect(release)
	dialog.tree_exiting.connect(release)
	duck_music(true)


func _end_dialog_duck(dialog: CanvasItem) -> void:
	var release := _end_dialog_duck.bind(dialog)
	dialog.visibility_changed.disconnect(release)
	dialog.tree_exiting.disconnect(release)
	duck_music(false)


func _update_duck(fast: bool) -> void:
	var on: bool = _is_ducked()
	_duck_music(on, fast)
	if _amb_player == null:
		return
	if _amb_duck_tween != null and _amb_duck_tween.is_valid():
		_amb_duck_tween.kill()
	_amb_duck_tween = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_amb_duck_tween.tween_method(_set_ambience_duck, _amb_duck_db, AMBIENCE_DUCK_DB if on else 0.0, 0.35 if on else 1.2)


func _set_ambience_duck(v: float) -> void:
	_amb_duck_db = v
	_apply_ambience_volume()


func _duck_music(on: bool, fast: bool = true) -> void:
	if _music_player == null:
		return
	if _duck_tween != null and _duck_tween.is_valid():
		_duck_tween.kill()
	var muted_bg: bool = (not _window_focused) and bool(GameState.settings.get("mute_unfocused", false))
	var master: float = 0.0 if muted_bg else float(GameState.settings.get("master_volume", 0.85))
	var music: float = float(GameState.settings.get("music_volume", 0.65))
	var duck_db: float = -9.0 if on else 0.0
	var target: float = linear_to_db(maxf(0.0001, master * music)) + duck_db
	var dur: float = 0.35 if (on and fast) else 1.2
	_duck_tween = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_duck_tween.tween_property(_music_player, "volume_db", target, dur)
	if _crackle != null:
		var c_target: float = linear_to_db(maxf(0.0001, master * music * 0.30)) + duck_db
		_duck_tween.parallel().tween_property(_crackle, "volume_db", c_target, dur)


func _setup_music_bus() -> void:
	_music_bus = AudioServer.get_bus_index("Music")
	if _music_bus < 0:
		AudioServer.add_bus()
		_music_bus = AudioServer.bus_count - 1
		AudioServer.set_bus_name(_music_bus, "Music")
		AudioServer.set_bus_send(_music_bus, "Master")
		var hp := AudioEffectHighPassFilter.new()
		hp.cutoff_hz = 380.0
		var lp := AudioEffectLowPassFilter.new()
		lp.cutoff_hz = 3200.0
		lp.resonance = 0.9
		var dist := AudioEffectDistortion.new()
		dist.mode = AudioEffectDistortion.MODE_OVERDRIVE
		dist.drive = 0.18
		dist.post_gain = -2.0
		var amp := AudioEffectAmplify.new()
		amp.volume_db = 2.5 # the band-pass takes a lot of energy out (plus a per-track makeup, see _gramophone_gain)
		var lim := AudioEffectHardLimiter.new()
		lim.ceiling_db = -1.0   # a safety net only: compensated peaks measure below -4 dBFS
		for fx in [hp, lp, dist, amp, lim]:
			AudioServer.add_bus_effect(_music_bus, fx)
	for i in range(AudioServer.get_bus_effect_count(_music_bus)):
		AudioServer.set_bus_effect_enabled(_music_bus, i, false)
		if AudioServer.get_bus_effect(_music_bus, i) is AudioEffectAmplify:
			_gram_amp = AudioServer.get_bus_effect(_music_bus, i)
	_music_player.bus = "Music"
	_crackle = AudioStreamPlayer.new()
	_crackle.name = "Crackle"
	add_child(_crackle)


## Turn the 1919 gramophone sound on or off (bus filters plus surface crackle under the music).
func set_gramophone(on: bool) -> void:
	if _stopping:return
	if DisplayServer.get_name() == "headless" or _music_bus < 0:
		return
	_gramophone = on
	for i in range(AudioServer.get_bus_effect_count(_music_bus)):
		AudioServer.set_bus_effect_enabled(_music_bus, i, on)
	if on:
		if not _crackle.playing:
			var s: AudioStream = _load_stream("res://assets/audio/sfx/gramophone_crackle", _sfx_cache)
			if s is AudioStreamWAV:
				(s as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
				(s as AudioStreamWAV).loop_end = int((s as AudioStreamWAV).get_length() * (s as AudioStreamWAV).mix_rate)
			_crackle.stream = s
			if s != null:
				_crackle.play()
	else:
		_crackle.stop()
	_gramophone_gain()
	apply_volumes()


func _gramophone_gain() -> void:
	if _gram_amp != null:
		_gram_amp.volume_db = 2.5 + float(GRAMOPHONE_MAKEUP_DB.get(_current_track, 4.0))


func play_music(track_name: String) -> void:
	if _stopping:return
	if DisplayServer.get_name() == "headless" or _music_player == null:
		return
	# gameplay tracks bring the era soundscape in under them; any other track (the menus) takes it away
	if AMBIENCE_TRACKS.has(track_name):
		_ambience_start()
	else:
		_ambience_stop()
	if _current_track == track_name and _music_player.playing:
		return
	var stream: AudioStream = _load_stream("res://assets/audio/music/%s" % track_name, _music_cache)
	if stream == null:
		return
	_current_track = track_name
	if stream is AudioStreamWAV:
		(stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
		(stream as AudioStreamWAV).loop_end = int((stream as AudioStreamWAV).get_length() * (stream as AudioStreamWAV).mix_rate)
	elif stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	_music_player.stream = stream
	_gramophone_gain()
	_music_player.play()


func stop_music() -> void:
	if _music_player != null:
		_music_player.stop()
	_current_track = ""
	_ambience_stop()


func play_sfx(sfx_name: String, pitch_jitter: float = 0.04) -> void:
	_play_sfx(sfx_name, 1.0 + randf_range(-pitch_jitter, pitch_jitter) if pitch_jitter > 0.0 else 1.0)


func play_sfx_pitched(sfx_name: String, pitch: float) -> void:
	_play_sfx(sfx_name, clampf(pitch, 0.5, float(SFX_MAX_PITCH.get(sfx_name, 2.0))))


func _play_sfx(sfx_name: String, pitch: float) -> void:
	if _stopping:return
	if DisplayServer.get_name() == "headless" or _sfx_players.is_empty():
		return
	if sfx_name.ends_with("_stinger"):   # the campaign is over: the world goes quiet under the verdict
		_ambience_stop(2.5)
	var stream: AudioStream = _sfx_stream(sfx_name)
	if stream == null:
		return
	var now: int = Time.get_ticks_msec()
	var recent: Array = _sfx_recent.get(sfx_name, [])
	while not recent.is_empty() and now - int(recent[0]) > SFX_STACK_MS:
		recent.pop_front()
	recent.append(now)
	_sfx_recent[sfx_name] = recent
	var gain: float = -minf(SFX_STACK_MAX_DB, float(maxi(0, recent.size() - SFX_STACK_FREE)) * SFX_STACK_DB)
	var i: int = _pick_sfx_player(sfx_name)
	var p: AudioStreamPlayer = _sfx_players[i]
	p.stream = stream
	p.pitch_scale = pitch
	_sfx_names[i] = sfx_name
	_sfx_gain_db[i] = gain
	_sfx_started[i] = now
	p.volume_db = _sfx_db + gain
	p.play()


## A free player; past a sound's voice cap, its oldest copy; with every player busy, the oldest sound overall.
func _pick_sfx_player(sfx_name: String) -> int:
	var cap: int = int(SFX_VOICES.get(sfx_name, SFX_DEFAULT_VOICES))
	var same: int = 0
	var oldest_same: int = -1
	for i in range(_sfx_players.size()):
		if _sfx_players[i].playing and _sfx_names[i] == sfx_name:
			same += 1
			if oldest_same < 0 or _sfx_started[i] < _sfx_started[oldest_same]:
				oldest_same = i
	if same >= cap:
		return oldest_same
	var n: int = _sfx_players.size()
	for k in range(n):
		var i: int = (_sfx_idx + k) % n
		if not _sfx_players[i].playing:
			_sfx_idx = (i + 1) % n
			return i
	var oldest: int = 0
	for i in range(n):
		if _sfx_started[i] < _sfx_started[oldest]:
			oldest = i
	return oldest


## "<name>_<era>" (ui_click_e1919, ui_open_e2019 ...) while that era's skin is on, else "<name>". Resolved once per era.
func _sfx_stream(sfx_name: String) -> AudioStream:
	var era: String = ThemeFactory.skin if ThemeFactory.skin != "" else "modern"
	var key: String = sfx_name + "|" + era
	if _sfx_resolved.has(key):
		return _sfx_resolved[key]
	var s: AudioStream = _load_stream("res://assets/audio/sfx/%s_%s" % [sfx_name, era], _sfx_cache)
	if s == null:
		s = _load_stream("res://assets/audio/sfx/%s" % sfx_name, _sfx_cache)
	if s == null and FOLEY_SECONDS.has(sfx_name):
		s = _render_foley(sfx_name, era)
	_sfx_resolved[key] = s
	return s


## Short, dry mechanical sounds. Render once per era into the normal effect
## pool so the user's effect, master and mute controls work identically.
func _render_foley(cue: String, era: String) -> AudioStreamWAV:
	var rng := RandomNumberGenerator.new()
	rng.seed = (cue + era).hash()
	var duration: float = FOLEY_SECONDS[cue]
	var frames := int(FOLEY_RATE * duration)
	var samples := PackedFloat32Array()
	samples.resize(frames)
	var old := era == "e1919"
	var timbre := 0.77 if old else (0.94 if era == "e2019" else 1.0)
	var low := 0.0
	var mid := 0.0
	var peak := 0.0001
	for i in frames:
		var t := float(i) / FOLEY_RATE
		var noise := rng.randf_range(-1.0,1.0)
		low += 0.055 * (noise-low)
		mid += (0.29 if old else 0.43) * (noise-mid)
		var paper := (mid-low)*1.7 + (noise-mid)*0.32
		var s := 0.0
		match cue:
			"desk_open":
				# A file slides off a stack. Short edges catch as the pages fan.
				var slip := smoothstep(0.0,0.067,t)*(1.0-smoothstep(0.087,0.247,t))
				var edge := pow(absf(sin(64.0*t+201.0*t*t)),8.0)
				s = paper*slip*(0.29+edge*0.34)
				s += _impact(t,197.0*timbre,0.019,mid)*0.48
				s += _impact(t-0.205,103.0*timbre,0.028,low)*0.73
			"story_choice":
				# A heavy stamp and the much lighter return of the spring.
				s = _impact(t,420.0*timbre,0.009,paper)*0.48
				s += _impact(t-0.024,113.0*timbre,0.034,mid)
				s += _impact(t-0.029,243.0*timbre,0.014,noise)*0.69
				s += _impact(t-0.114,538.0*timbre,0.011,paper)*0.22
			"checkpoint":
				# A recorder latch closes around a short ratchet.
				s = _impact(t,764.0*timbre,0.007,noise)*0.76
				if t<0.074:
					s += paper*pow(absf(sin(245.0*t)),6.0)*0.28
				s += _impact(t-0.071,334.0*timbre,0.016,mid)
				s += _impact(t-0.087,877.0*timbre,0.005,noise)*0.31
			"specimen_open":
				# A glass catch, pressure equalising and a soft stop.
				s = _impact(t,1437.0*timbre,0.013,noise)*0.63
				s += _impact(t-0.013,651.0*timbre,0.025,paper)*0.46
				var vent := smoothstep(0.007,0.046,t)*exp(-t*7.3)
				s += (paper*0.66 + low*1.8)*vent
				s += _impact(t-0.256,97.0*timbre,0.035,low)*0.52
		s *= smoothstep(0.0,0.0008,t)*(1.0-smoothstep(duration-0.018,duration,t))
		peak = maxf(peak, absf(s))
		samples[i] = s
	var bytes := PackedByteArray()
	bytes.resize(frames*2)
	var gain := (0.17 if cue=="checkpoint" else 0.235)*32767.0 / peak
	for i in frames:
		bytes.encode_s16(i*2,roundi(samples[i]*gain))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = FOLEY_RATE
	stream.stereo = false
	stream.data = bytes
	return stream


func _impact(t: float, resonance: float, decay: float, noise: float) -> float:
	if t < 0.0 or t > decay*6.0:
		return 0.0
	var ring := TAU*resonance*t
	var body := sin(ring+0.6*sin(ring*0.412)) + 0.31*sin(ring*2.74)
	return (body+noise*1.09)*smoothstep(0.0,0.0005,t)*exp(-t/decay)


# ---------------------------------------------------------------- era soundscape

func _ambience_enabled() -> bool:
	return bool(GameState.settings.get("ambience", true))


func _in_game_scene() -> bool:
	var scene: Node = get_tree().current_scene
	return scene != null and scene.scene_file_path == AMBIENCE_SCENE


func _ambience_start() -> void:
	if _stopping:return
	if _amb_player == null or not _ambience_enabled():
		return
	var era: String = SimData.get_shared().era_id
	if era == "":
		era = "modern"
	if not (_amb_era == era and _amb_player.playing):   # (a bed still fading out just fades back in)
		var s: AudioStream = _load_stream(AMBIENCE_DIR + "bed_" + era, _amb_cache)
		if s == null:
			return
		if s is AudioStreamWAV:
			var w := s as AudioStreamWAV
			w.loop_mode = AudioStreamWAV.LOOP_FORWARD
			w.loop_begin = 0
			w.loop_end = int(round(w.get_length() * w.mix_rate))
		elif s is AudioStreamOggVorbis:
			(s as AudioStreamOggVorbis).loop = true
		_amb_era = era
		_amb_fade = 0.0
		_amb_player.stream = s
		_apply_ambience_volume()
		_amb_player.play(randf() * s.get_length() * 0.9)   # enter the loop somewhere new each time
		_amb_timer.stop()
	_amb_on = true
	if _amb_timer.is_stopped():
		_schedule_ambience_accent(0.5)
	_ambience_fade_to(1.0, AMBIENCE_FADE_IN)
	_amb_watch = 0.0
	set_process(true)


func _ambience_stop(secs: float = AMBIENCE_FADE_OUT) -> void:
	if not _amb_on:
		return
	_amb_on = false
	if _amb_timer != null:
		_amb_timer.stop()
	_ambience_fade_to(0.0, secs)


func _ambience_fade_to(target: float, secs: float) -> void:
	if _amb_tween != null and _amb_tween.is_valid():
		_amb_tween.kill()
	_amb_tween = create_tween()
	var tw := _amb_tween.tween_method(_set_ambience_fade, _amb_fade, target, secs)
	if target > 0.0:
		tw.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)   # a slow, unnoticed arrival
	else:
		_amb_tween.tween_callback(_on_ambience_faded_out)


func _on_ambience_faded_out() -> void:
	if not _amb_on:
		_amb_player.stop()
		_amb_accent.stop()
		set_process(false)


func _set_ambience_fade(v: float) -> void:
	_amb_fade = v
	_apply_ambience_volume()


func _apply_ambience_volume() -> void:
	if _amb_player == null:
		return
	var db: float = _sfx_db + AMBIENCE_TRIM_DB + _amb_duck_db + linear_to_db(maxf(0.0001, _amb_fade * clampf(float(GameState.settings.get("ambience_volume", 1.0)), 0.0, 1.0)))
	_amb_player.volume_db = db
	_amb_accent.volume_db = db + _amb_accent_db


func _ambience_accent_list(era: String) -> Array:
	if not _amb_accents.has(era):
		var list: Array = []
		for i in range(1, 9):
			var s: AudioStream = _load_stream(AMBIENCE_DIR + "accent_%s_%d" % [era, i], _amb_cache)
			if s == null:
				break
			list.append(s)
		_amb_accents[era] = list
	return _amb_accents[era]


func _schedule_ambience_accent(scale: float = 1.0) -> void:
	var gap: Vector2 = AMBIENCE_ACCENT_GAP.get(_amb_era, Vector2.ZERO)
	if gap == Vector2.ZERO or _ambience_accent_list(_amb_era).is_empty():
		_amb_timer.stop()
		return
	_amb_timer.start(randf_range(gap.x, gap.y) * scale)


func _on_ambience_accent() -> void:
	if not _amb_on:
		return
	var list: Array = _ambience_accent_list(_amb_era)
	if not list.is_empty() and _amb_fade > 0.6 and not _amb_accent.playing:
		var k: int = randi() % list.size()
		if k == _amb_last_accent and list.size() > 1:
			k = (k + 1 + randi() % (list.size() - 1)) % list.size()
		_amb_last_accent = k
		_amb_accent.stream = list[k]
		_amb_accent.pitch_scale = randf_range(0.97, 1.03)
		_amb_accent_db = randf_range(-4.0, 0.0)
		_apply_ambience_volume()
		_amb_accent.play()
	_schedule_ambience_accent()


## While the soundscape plays: fade it out once the game scene is gone (results, menus, setup).
func _process(delta: float) -> void:
	_amb_watch -= delta
	if _amb_watch > 0.0:
		return
	_amb_watch = 0.25
	if _amb_on and get_tree().current_scene != null and not _in_game_scene():
		_ambience_stop()


func _load_stream(base_path: String, cache: Dictionary) -> AudioStream:
	if cache.has(base_path):
		return cache[base_path]
	for ext in [".ogg", ".wav"]:
		var full: String = base_path + ext
		if ResourceLoader.exists(full):
			var res: Resource = ResourceLoader.load(full)
			if res is AudioStream:
				cache[base_path] = res
				return res as AudioStream
	return null

func begin_shutdown() -> void:
	_stopping=true
	set_process(false)
	_amb_on=false
	_voice_queue.clear()
	if _amb_timer:_amb_timer.stop()
	for transition in [_duck_tween,_amb_tween,_amb_duck_tween]:
		if transition:transition.kill()
