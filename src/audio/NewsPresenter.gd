extends AudioStreamPlayer

## Short spoken leads belong to the programme clock. Keep them out of the
## gameplay announcer queue so skipping or closing a story stops it instantly.
const Rundown := preload("res://src/ui/LiveRundown.gd")
var _clips: Dictionary = {}


func _ready() -> void:
	set_process(false)


static func clip_for(era: String, item: Dictionary) -> String:
	if not Rundown.PRESENTERS.has(era) or item.get("cues", []).is_empty():
		return ""
	var lead: String = Rundown.PRESENTERS[era][0]
	if item.get("host", "") != lead or item.get("urgent", false):
		return ""
	# A letter, advert or alternate presenter can have the same story type.
	# Only play a recording for the exact caption on the air.
	var line: String = item.cues[0].text
	if line == Rundown._return_line(era):
		return "desk_%s_return" % era
	if line == Rundown._introduction(era, lead, false, true, "news"):
		return "desk_%s_rewind" % era
	if line == Rundown._introduction(era, lead, false, false, "news"):
		return "desk_%s_intro" % era
	return ""


func start(era: String, item: Dictionary) -> void:
	stop()
	set_process(false)
	stream_paused = false
	var cue := clip_for(era, item)
	if cue.is_empty() or not _voice_enabled():
		return
	var clip := AudioManager._load_stream("res://assets/audio/voice/" + cue, _clips)
	if clip == null:
		return
	stream = clip
	volume_db = AudioManager._voice_player.volume_db
	play()
	set_process(true)


func _voice_enabled() -> bool:
	var announcer := AudioManager._voice_player
	return announcer != null and not announcer.playing and bool(GameState.settings.get("announcer", true))


func _process(_delta: float) -> void:
	if stream_paused:
		return
	if not playing or not _voice_enabled():
		stop()
		set_process(false)
		return
	# Includes master, announcer volume and mute-when-unfocused.
	volume_db = AudioManager._voice_player.volume_db
