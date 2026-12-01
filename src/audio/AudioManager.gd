extends Node

## Multi-layer audio controller for original atmospheric music and bio-lab SFX.
## Loads generated WAV/OGG assets gracefully and stays silent in headless test mode.

var _music_player: AudioStreamPlayer
var _sfx_players: Array[AudioStreamPlayer] = []
var _sfx_cache: Dictionary = {}
var _music_cache: Dictionary = {}
var _current_track: String = ""
var _sfx_idx: int = 0
var _window_focused: bool = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_window_focused = false
		apply_volumes()
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		_window_focused = true
		apply_volumes()


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		return
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "MusicPlayer"
	add_child(_music_player)
	for i in range(8):
		var p := AudioStreamPlayer.new()
		p.name = "SfxPlayer_%d" % i
		add_child(p)
		_sfx_players.append(p)
	apply_volumes()


func apply_volumes() -> void:
	if DisplayServer.get_name() == "headless" or _music_player == null:
		return
	var muted_bg: bool = (not _window_focused) and bool(GameState.settings.get("mute_unfocused", false))
	var master: float = 0.0 if muted_bg else float(GameState.settings.get("master_volume", 0.85))
	var music: float = float(GameState.settings.get("music_volume", 0.65))
	var sfx: float = float(GameState.settings.get("sfx_volume", 0.85))
	_music_player.volume_db = linear_to_db(maxf(0.0001, master * music))
	var sfx_db: float = linear_to_db(maxf(0.0001, master * sfx))
	for p in _sfx_players:
		p.volume_db = sfx_db


func play_music(track_name: String) -> void:
	if DisplayServer.get_name() == "headless" or _music_player == null:
		return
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
	_music_player.play()


func stop_music() -> void:
	if _music_player != null:
		_music_player.stop()
	_current_track = ""


func play_sfx(sfx_name: String, pitch_jitter: float = 0.04) -> void:
	if DisplayServer.get_name() == "headless" or _sfx_players.is_empty():
		return
	var stream: AudioStream = _load_stream("res://assets/audio/sfx/%s" % sfx_name, _sfx_cache)
	if stream == null:
		return
	var p: AudioStreamPlayer = _sfx_players[_sfx_idx]
	_sfx_idx = (_sfx_idx + 1) % _sfx_players.size()
	p.stream = stream
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter) if pitch_jitter > 0.0 else 1.0
	p.play()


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
