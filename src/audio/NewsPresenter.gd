extends AudioStreamPlayer

## Programme clock owns this deck. A cut discards the previous take. Verify
## the complete exchange before consulting the sound bank, including every
## later caption that would otherwise play under the same spoken line.
const Rundown := preload("res://src/ui/LiveRundown.gd")
const Clock := preload("res://src/sim/StationClock.gd")
const BOOTH := "res://assets/audio/voice/"
var _clips: Dictionary = {}
var current := ""
var _heard := false


func _ready() -> void:
	set_process(false)


static func clip_for(era: String, item: Dictionary) -> String:
	# The three legacy single-caption links. Flash cues have their own voice.
	if item.get("urgent", false) or not Rundown.PRESENTERS.has(era): return ""
	var key := cue_at(era, item, 0)
	for role in ["intro","return","rewind"]:
		if key == Clock.cue_id(era, role): return key
	return ""


static func cue_at(era: String, item: Dictionary, i: int) -> String:
	var cards: Array = item.get("cues", [])
	if i < 0 or i >= cards.size() or item.get("role") in ["signoff", "standby"]: return ""
	var first: Dictionary = cards[i]
	var key := str(first.get("voice_cue", ""))
	if key.is_empty(): return ""
	var entry := Clock.cue(key)
	if entry.get("era") != era or entry.get("text") != first.get("voice_text"): return ""
	var speaker := str(entry.name)
	var parts := int(first.get("parts", 0))
	if parts < 1 or parts > cards.size() - i: return ""
	var words := PackedStringArray()
	for n in parts:
		var card: Dictionary = cards[i + n]
		if card.get("part") != n or card.get("parts") != parts or card.get("speaker") != speaker: return ""
		if card.get("voice_group") != key or card.get("role") != first.role: return ""
		if n and (card.get("voice_cue") != "" or card.get("voice_text") != ""): return ""
		words.append(str(card.get("text", "")))
	if " ".join(words) != entry.text: return ""
	match first.role:
		"answer":
			var answer: Dictionary = item.get("interview", {})
			if entry.role != "interview" or not entry.has("route") or answer.get("voice_cue") != key: return ""
			if item.get("event_key") != "service_notice" or answer.get("speaker") != speaker: return ""
			for field in ["question", "text", "position"]:
				if answer.get(field) != entry[field]: return ""
		"notice":
			if entry.role != "notice" or item.get("notice_cue") != key or item.get("source") != speaker: return ""
			if item.get("event_key") != entry.event_key or item.get("original_title") != entry.title or item.get("body") != entry.text: return ""
		_:
			if first.role != entry.role or entry.has("route") or item.get("host") != speaker: return ""
			if i == 0 and item.get("voice_cue") != key: return ""
			if first.role == "return" and not item.get("returning", false): return ""
			if first.role == "flash" and not item.get("interrupt", false): return ""
			if first.role == "alert" and not item.get("urgent", false): return ""
	return key


func _take(key: String) -> AudioStream:
	if key.is_empty(): return null
	return AudioManager._load_stream(BOOTH + key, _clips)


## Attach timings to the local edit, never to the campaign. One clip may span
## several phrases. Use the marked breath between thoughts where available.
func time_item(era: String, item: Dictionary) -> float:
	var cards: Array = item.cues
	var total := 0.0
	for i in cards.size():
		var key := cue_at(era, item, i)
		var clip := _take(key)
		if clip == null: continue
		var count := int(cards[i].parts)
		var letters := 0.0
		var reading := 0.0
		for n in count:
			var c: Dictionary = cards[i+n]
			if not c.has("reading"): c.reading = c.duration
			reading += float(c.reading)
			letters += c.text.length()
		var period := maxf(clip.get_length() + 0.16, reading)
		var marks: Array = Clock.cue(key).get("beats", [])
		var prior := 0.0
		var progress := 0.0
		for n in count:
			var c: Dictionary = cards[i+n]
			progress += c.text.length()
			var end := period * progress / maxf(1.0, letters)
			if marks.size() == count - 1 and n < count-1: end = float(marks[n].at)
			c.duration = maxf(end - prior, 0.3)
			prior = end
	for card in cards: total += float(card.duration)
	return total


func enter(era: String, item: Dictionary, i := 0) -> void:
	var card: Dictionary = item.cues[i]
	if int(card.get("part", 0)) > 0 and card.get("voice_group") == current: return
	clear()
	var key := cue_at(era, item, i)
	if key.is_empty() or not _voice_enabled(): return
	var take := _take(key)
	if take == null: return
	current = key
	stream = take
	volume_db = AudioManager._voice_player.volume_db
	play()
	_heard = playing
	set_process(true)


func clear() -> void:
	stop()
	current = ""
	_heard = false
	stream_paused = false
	set_process(false)


func show_line(card: Dictionary, cc: bool) -> bool:
	# A printed question, silent emergency or missing performance must be
	# readable even when the listener normally hides subtitled speech.
	return cc or not _heard or current.is_empty() or current != card.get("voice_group") or volume_db < -65.0


func _voice_enabled() -> bool:
	var announcer := AudioManager._voice_player
	return announcer != null and not announcer.playing and bool(GameState.settings.get("announcer", true))


func _process(_delta: float) -> void:
	if stream_paused: return
	if not _voice_enabled():
		clear()
	elif not playing:
		set_process(false)
	else:
		volume_db = AudioManager._voice_player.volume_db
