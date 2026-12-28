extends Control
## Synchronized playback surface. The primary picture is the master clock,
## and both pictures use the same compact or expanded transport. An offset
## shifts a recording within the shared timeline in seconds.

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
		var pages: Dictionary = preload("res://src/sim/CaseFile.gd").source(book).get("documents", {})
		for page in pages.values():
			if page.get("tape", "") == id and page.has("captions"):
				rec.captions = page.captions.duplicate(true)
				break
	return rec


## Both the small player and the inspection screen follow the selected
## reel. A mark in the common timeline can refer to a different local time.
static func caption_at(row: Dictionary, at: float) -> String:
	var lines = row.get("captions",[])
	if not lines is Array:
		return ""
	var time := at + float(row.get("offset",0.))
	for n in lines.size():
		var entry: Dictionary = lines[n]
		var next := float(lines[n+1].at) if n+1<lines.size() else float(row.seconds)
		if time+.0001>=float(entry.at) and time<float(entry.get("until",next))-.0001:
			return str(entry.get("text",""))
	return ""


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
	rate = float(sources[0].rate)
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
		seek(target, paused)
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
	split = together
	for i in sources.size():
		decks[i].set_transport_muted(muted or i != active)
	_fit()
	source_changed.emit(active)
	changed.emit()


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


func last() -> float:
	return maxf(start,length-1.0/rate)


func frame_index() -> int:
	return maxi(0,floori((at-start)*rate+.001))


func to_time(frame: int) -> float:
	return clampf(start + float(frame)/rate, start, last())


func _refresh(force := false) -> void:
	var current := frame_index()
	if current != _last_tick or force:
		_last_tick = current
		ticked.emit(at)
	if force:
		changed.emit()


func seek(target: float, hold := true) -> void:
	if sources.is_empty():
		return
	_generation += 1
	ended = false
	paused = hold
	at = to_time(floori((target-start)*rate+.001))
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
	if decks[0].intertitle_active():
		decks[0].set_transport_paused(true)
		paused = true
		changed.emit()
	else:
		seek(decks[0].transport_time() - float(sources[0].offset), true)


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
	if paused or sources.is_empty() or decks[0].intertitle_active():
		return
	var primary := decks[0].transport_time() - float(sources[0].offset)
	if primary >= length:
		_complete(_generation)
		return
	at = clampf(primary,start,last())
	if sources.size() == 2 and Time.get_ticks_msec() > _correction_after:
		var follower := decks[1]
		var aim := primary + float(sources[1].offset)
		if absf(follower.transport_time()-aim) > 1.25 / minf(rate,float(sources[1].rate)):
			follower.seek_transport(aim,false)
			_correction_after = Time.get_ticks_msec()+120
	_refresh()

