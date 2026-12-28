extends Control
## Both pictures share a timeline in seconds. The selected deck supplies
## the playback clock and the frame grid, including in a mixed 18/30 pair.
## Its source time equals the common position plus its offset.

signal changed
signal ticked(at: float)
signal muted_changed(on: bool)
signal loop_changed(on: bool)
signal source_changed(slot: int)
signal reached_end

var decks: Array[TapeMonitor] = []
var sources: Array[Dictionary] = []
var active := 0
var split := true
var start := 0.0
var length := 0.0
var at := 0.0
var rate := 30.0
var paused := true
var muted := false
var looped := false
var ended := false
var enlarged := false
var _last_tick := -1
var _correction_after := 0
var _premiere := false
var _generation := 0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_make_deck(0)
	resized.connect(_fit)
	set_process(false)


func _make_deck(n: int) -> void:
	var deck := TapeMonitor.new()
	deck.name = "RecordA" if n == 0 else "RecordB"
	deck.play_once = true
	deck.inspection = true
	deck.external_captions = true
	deck.finished_once.connect(_finish.bind(n))
	decks.append(deck)
	add_child(deck)


static func valid(item: Dictionary) -> bool:
	var id := str(item.get("id", ""))
	var film := bool(item.get("film", false))
	if not TapeMonitor.index_entries(film).has(id):
		return false
	return ResourceLoader.exists((TapeMonitor.FILM_DIR if film else TapeMonitor.TAPE_DIR) + id + ".ogv")


static func archive_key(source: Dictionary) -> String:
	return ("film:" if source.get("film", false) else "tape:") + str(source.get("id", ""))


static func describe(item: Dictionary, for_playback := false) -> Dictionary:
	var id := str(item.get("id", ""))
	var film := bool(item.get("film", false))
	var info: Dictionary = TapeMonitor.index_entries(film).get(id, {})
	var scan: Dictionary = info.get("scan8", {})
	var medium := str(scan.get("medium", "film" if film else "vhs"))
	var trait_info: Dictionary = SimData.get_shared().upgrade_by_id.get(id, {})
	var fallback := str(trait_info.get("name", id.trim_prefix("sy_").replace("_", " ").capitalize()))
	var rec := {
		"id":id, "film":film, "no":int(info.get("no", 0)), "medium":medium,
		"title":str(info.get("title8", info.get("label", fallback))),
		"stamp":str(GameState.career.get("tape_dates", {}).get(archive_key(item), "")),
		"source":str(info.get("source8", "")), "date":str(info.get("date", "")),
		"receipt":str(info.get("receipt8","")),
		"seconds":float(scan.get("duration", info.get("seconds", 0.0))),
		"rate":int(scan.get("rate", 18 if film else 30)),
		"offset":0.0, "captions":info.get("captions", []), "case_id":info.get("case8","")
	}
	rec.merge(item, true)
	# The case reader supplies the actual receipt. Playing that source later
	# in a finished world needs the strip too, even if the operator only
	# read the paper copy. A locked sleeve never loads a transcript.
	var book := str(info.get("case8", ""))
	var readable := for_playback or bool(GameState.career.get("tapes_seen", {}).get(archive_key(item),false))
	if not readable:
		rec.captions = []
		rec.receipt = ""
		if book.is_empty():
			rec.source = ""
		return rec
	if not book.is_empty() and rec.captions.is_empty():
		rec.captions = preload("res://src/ui/RecordingCaption.gd").case_track(book,id)
	return rec


## Both the small player and the inspection screen follow the selected
## reel. A mark in the common timeline can refer to a different local time.
static func caption_at(row: Dictionary, at: float) -> String:
	return preload("res://src/ui/RecordingCaption.gd").line_at(row,at)


func load_sources(a: Dictionary, b := {}, options := {}) -> bool:
	clear()
	if not valid(a) or (not b.is_empty() and not valid(b)):
		return false
	active = 1 if not b.is_empty() and options.get("active", 0) == 1 else 0
	split = bool(options.get("split", true))
	looped = bool(options.get("loop", false))
	muted = bool(options.get("muted", false))
	_premiere = b.is_empty() and bool(options.get("premiere", false))
	sources.append(describe(a,true))
	if not b.is_empty():
		sources.append(describe(b,true))
		if decks.size() == 1:
			_make_deck(1)
	start = 0.0
	length = INF
	rate = float(sources[active].rate)
	for i in sources.size():
		var source := sources[i]
		var deck := decks[i]
		deck.premiere = _premiere
		deck.stamp = str(source.stamp)
		deck.with_score = sources.size() == 1 and bool(options.get("score", true))
		deck.set_transport_muted(muted or i != active)
		deck.show_tape(source.id, source.title, int(source.film))
		if not deck.visible or deck._vp.stream == null:
			clear()
			return false
		var seconds: float = maxf(deck.transport_length(), float(source.seconds))
		if seconds <= 0.0:
			# Older indexes have no duration. The underlying pre-8 files
			# report it through the decoder in the desktop build.
			clear()
			return false
		source.seconds = seconds
		source.offset = float(source.offset)
		start = maxf(start, -source.offset)
		length = minf(length, seconds - source.offset)
	if length <= start:
		clear()
		return false
	paused = bool(options.get("paused", false))
	var target := float(options.get("at", start))
	if target > 0.0 or paused or sources.size() > 1 or float(sources[0].offset) != 0.0:
		seek(target, paused, not bool(options.get("restore_pair",false)))
	else:
		at = start
		_refresh(true)
	set_process(true)
	_fit()
	return true


func clear() -> void:
	_generation += 1
	set_process(false)
	for deck in decks:
		deck.hide_tape(true)
		deck.modulate.a = 1.0
	sources.clear()
	start = 0.0
	length = 0.0
	at = 0.0
	_last_tick = -1
	paused = true
	ended = false
	queue_redraw()


func enlarge(on: bool) -> void:
	enlarged = on
	for deck in decks:
		deck.aperture_only = on
	_fit()


func _fit() -> void:
	if sources.is_empty() or size.x < 30.0 or size.y < 60.0:
		return
	var cols := 2 if split and sources.size() == 2 else 1
	var cell := size.x / float(cols)
	var w := floorf(minf(cell - (12.0 if cols == 2 else 2.0), (size.y - 16.0 - TapeMonitor.height_for(0.0)) / 0.75))
	w = maxf(100.0, w)
	if enlarged:
		w = floorf(minf(cell-(10.0 if cols==2 else 0.0),size.y/.75))
	var h := w*.75 if enlarged else TapeMonitor.height_for(w)
	for i in sources.size():
		var d := decks[i]
		var x := cell * float(i) if cols == 2 else 0.0
		d.size = Vector2(w, h)
		d.position = Vector2(floorf(x + (cell-w)*0.5), floorf((size.y-h)*0.5)+(0.0 if enlarged else 6.0))
		d.modulate.a = 1.0 if cols == 2 or i == active else 0.0
	queue_redraw()


func _draw() -> void:
	if sources.size() == 2 and split:
		var d := decks[active]
		var r := Rect2(d.position,d.size).grow(3.0)
		draw_rect(r, Color(ThemeFactory.COL_AMBER,.68),false,2.0)


func _gui_input(e: InputEvent) -> void:
	if sources.is_empty():
		return
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		if split and sources.size() == 2:
			var side := 1 if e.position.x > size.x/2.0 else 0
			if side != active:
				choose(side, true)
			elif e.double_click:
				choose(side, false)
			else:
				toggle_play()
		elif e.double_click and sources.size()==2:
			choose(active, true)
		else:
			toggle_play()
		accept_event()


func choose(slot: int, together: bool) -> void:
	if sources.size() != 2:
		return
	active = clampi(slot, 0, 1)
	rate = float(sources[active].rate)
	split = together
	for i in sources.size():
		decks[i].set_transport_muted(muted or i != active)
	_fit()
	# Preserve the shared instant. Snapping on each A/B switch would
	# walk the held pictures back one frame every other switch.
	source_changed.emit(active)
	_refresh(true)


func toggle_mute() -> void:
	muted = not muted
	for i in sources.size():
		decks[i].set_transport_muted(muted or active != i)
	muted_changed.emit(muted)
	changed.emit()


func toggle_loop() -> void:
	looped = not looped
	loop_changed.emit(looped)
	changed.emit()


func duration() -> float:
	return length - start


func _offset() -> float:
	return float(sources[active].offset) if not sources.is_empty() else 0.0


func _first_frame() -> int:
	return floori((start+_offset())*rate+.001)


func frame_count() -> int:
	# A frame partly inside the shared interval still has a picture.
	return maxi(1,ceili((length+_offset())*rate-.001)-_first_frame())


func last() -> float:
	return to_time(frame_count()-1)


func _frame_at(seconds: float) -> int:
	return clampi(floori((seconds+_offset())*rate+.001)-_first_frame(),0,frame_count()-1)


func frame_index() -> int:
	return _frame_at(at)


func to_time(frame: int) -> float:
	var local := _first_frame()+clampi(frame,0,frame_count()-1)
	return maxf(start,float(local)/rate-_offset())


func at_or_after(seconds: float) -> float:
	if seconds<=start: return start
	return to_time(ceili((seconds+_offset())*rate-.001)-_first_frame())


func _refresh(force := false) -> void:
	var current := frame_index()
	if current != _last_tick or force:
		_last_tick = current
		ticked.emit(at)
	if force:
		changed.emit()


func seek(target: float, hold := true, snap := true) -> void:
	if sources.is_empty():
		return
	_generation += 1
	ended = false
	paused = hold
	# An A/B switch can leave an 18 Hz pair on a frame held by the
	# 30 Hz head. Reopening the same pair must not move either picture.
	at = to_time(_frame_at(target)) if snap else clampf(target,start,last())
	for i in sources.size():
		decks[i].seek_transport(at + float(sources[i].offset), paused)
	_correction_after = Time.get_ticks_msec()+120
	_refresh(true)


func step_frame(by: int) -> void:
	seek(to_time(frame_index()+by))


func jump(by: float) -> void:
	seek(at + by, paused)


func toggle_play() -> void:
	if sources.is_empty():
		return
	if not paused:
		pause()
	elif ended or at >= last() - 0.0001:
		seek(start,false)
	else:
		paused = false
		for i in sources.size():
			decks[i].set_transport_paused(false)
		changed.emit()


func pause() -> void:
	if paused or sources.is_empty():
		return
	if decks[active].intertitle_active():
		decks[active].set_transport_paused(true)
		paused = true
		changed.emit()
	else:
		seek(decks[active].transport_time() - _offset(), true)


func _finish(slot: int) -> void:
	if paused or slot >= sources.size():
		return
	_complete.call_deferred(_generation)


func _complete(gen: int) -> void:
	if paused or gen != _generation or sources.is_empty():
		return
	if looped:
		seek(start, false)
	else:
		seek(last(), true)
		ended = true
		changed.emit()
		reached_end.emit()


func _process(_dt: float) -> void:
	if paused or sources.is_empty() or decks[active].intertitle_active():
		return
	var primary := decks[active].transport_time() - _offset()
	if primary >= length:
		_complete(_generation)
		return
	at = clampf(primary,start,last())
	if sources.size() == 2 and Time.get_ticks_msec() > _correction_after:
		var other := 1-active
		var follower := decks[other]
		var aim := primary + float(sources[other].offset)
		if absf(follower.transport_time()-aim) > 1.25 / minf(rate,float(sources[other].rate)):
			follower.seek_transport(aim,false)
			_correction_after = Time.get_ticks_msec()+120
	_refresh()

