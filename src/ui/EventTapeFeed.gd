class_name EventTapeFeed
extends Control

## Event tapes. When one of the campaign's big moments happens (the first case abroad, the disease named, the
## first lockdown, the race for a Cure, overflowing hospitals, a riot, a fallen nation, mass graves, the Cure
## released) a short found tape about it slides in under the news ticker, plays once and switches off.
## 2019 and today play the 1997 camcorder tapes (assets/tapes/ev_*.ogv), 1919 the old films
## (assets/tapes_1919/ev_*.ogv); both are made by tools/tapes like the symptom tapes. Each plays at most once a
## campaign, bookkept in SimState.flavor["ev_tapes"] (never read by the sim) so a resumed save doesn't repeat
## them. The last one, ev_extinction, plays in the end broadcast instead (NewsBroadcast).
## Setting: event_tapes (Options > Gameplay). Left click opens the original report. Right click dismisses playback.

const DELAY: float = 1.2       # lets the event's own sting and announcer line land first
const GAP: float = 9.0         # quiet seconds between two tapes
const MAX_QUEUE: int = 2
const MARGIN_X: float = 14.0
const CAPTION_H: float = 24.0

## Every plague and news event tape, in story order (the ids the tape tools write). The real events of each era
## (hi_*) are listed with their dates in data/events/history_tapes.json.
const IDS: Array[String] = ["ev_spread", "ev_discovered", "ev_lockdown", "ev_research", "ev_hospitals",
	"ev_anarchy", "ev_collapse", "ev_graves", "ev_cure", "ev_extinction",
	"ev_first_death", "ev_all_infected", "ev_cure_half", "ev_half_dead"]

var st: SimState = null
signal open_report(item: Dictionary)
var blocked: bool = false      # GameSession sets this: an overlay covers the map, photo mode, the game is over
var top_y: float = 58.0        # where the tape hangs from: under the top bar, or under the tutorial panel

var _box: Control
var _mon: TapeMonitor
var _queue: Array = []         # [{id, headline, at}]
var _cur: String = ""
var _headline: String = ""
var _badge: String = ""
var _since: float = 999.0      # seconds since the last tape switched off
var _t: float = 0.0
var _w: float = 0.0
var _tw: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box = Control.new()
	_box.mouse_filter = Control.MOUSE_FILTER_STOP
	_box.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_box.tooltip_text = "Open this bulletin   •   Right-click to dismiss"
	_box.visible = false
	_box.gui_input.connect(_on_box_input)
	_box.draw.connect(_draw_caption)
	add_child(_box)
	_mon = TapeMonitor.new()
	_mon.play_once = true
	_mon.with_score = true    # each set's own score under the tape (music_bulletin, music_archive, music_newsreel...), ducking the game music
	_mon.finished_once.connect(_switch_off)
	_box.add_child(_mon)


## Days since 1 Jan 1970 for a Gregorian date (any year; 1919 works). Compares calendar dates.
static func day_number(y: int, m: int, d: int) -> int:
	var yy: int = y - (1 if m <= 2 else 0)
	var era: int = int(floor(float(yy) / 400.0))
	var yoe: int = yy - era * 400
	var mp: int = (m + 9) % 12
	var doy: int = int((153 * mp + 2) / 5) + d - 1
	var doe: int = yoe * 365 + int(yoe / 4) - int(yoe / 100) + doy
	return era * 146097 + doe - 719468


## True when this era has a tape for the event.
static func has_event_tape(ev_id: String) -> bool:
	return TapeMonitor.has_tape(ev_id)


## Queue the tape for an event (once a campaign). `headline` is the caption under the tape.
func trigger(ev_id: String, headline: String, report: Dictionary = {}) -> void:
	if st == null or not has_event_tape(ev_id):
		return
	# Accession and playback are independent. No footage is lost to the on-screen
	# queue, even at maximum speed or when autoplay is switched off.
	var clips: Dictionary = st.flavor.get("footage", {})
	if not clips.has(ev_id):
		var row := report.duplicate(true)
		row.merge({"tick": st.tick, "day": st.get_day(), "title": headline, "text": headline,
			"stamp": st.get_date_string(SimData.get_shared().balance), "kind": "milestone"})
		row["tape"] = ev_id
		clips[ev_id] = row
		st.flavor["footage"] = clips
	if not bool(GameState.settings.get("event_tapes", true)):
		return
	var played: Dictionary = st.flavor.get("ev_tapes", {})
	if played.has(ev_id) or ev_id == _cur:
		return
	for q in _queue:
		if str(q["id"]) == ev_id:
			return
	if _queue.size() >= MAX_QUEUE:
		return   # a burst of news at 10x speed: the rest stay unplayed and can come up another time
	_queue.append({"id": ev_id, "headline": headline, "at": _t + DELAY})


func is_playing() -> bool:
	return _cur != ""


func _process(delta: float) -> void:
	_t += delta
	if _cur != "":
		if blocked:
			_switch_off(true)
			return
		_place()
		return
	_since += delta
	if blocked or _queue.is_empty() or _since < GAP or float(_queue[0]["at"]) > _t:
		return
	var q: Dictionary = _queue.pop_front()
	_show(str(q["id"]), str(q["headline"]))


func _tape_width() -> float:
	return clampf(get_viewport_rect().size.x * 0.217, 246.0, 376.0)


func _place() -> void:
	var w: float = _tape_width()
	if not is_equal_approx(w, _w):
		_w = w
		var h: float = TapeMonitor.height_for(w)
		_mon.size = Vector2(w, h)
		_mon.position = Vector2(0, 16)
		_box.size = Vector2(w, 16 + h + 4 + CAPTION_H)
		_box.queue_redraw()
	_box.position.y = top_y


func _show(ev_id: String, headline: String) -> void:
	_cur = ev_id
	_headline = headline.to_upper()
	_badge = "NEWSREEL" if EraStyle.is_1919() else ("LIVE" if EraStyle.get_s("ticker_badge") == "LIVE" else "BREAKING")
	_w = 0.0
	_place()
	_box.visible = true
	var info: Dictionary = TapeMonitor.index_entries(TapeMonitor.has_film(ev_id)).get(ev_id, {})
	var played: Dictionary = st.flavor.get("ev_tapes", {})
	var record: Dictionary = st.flavor.get("footage", {}).get(ev_id, {})
	played[ev_id] = record.get("day", st.get_day())
	st.flavor["ev_tapes"] = played
	_mon.stamp = str(record.get("stamp", st.get_date_string(SimData.get_shared().balance)))
	# Allow a first-run title for a scheduled historical newsreel. A
	# time-sensitive bulletin must show its evidence immediately.
	_mon.premiere = ev_id.begins_with("hi_")
	_mon.allow_discovery = TapeMonitor.can_collect(st)
	_mon.show_tape(ev_id, str(info.get("label", headline)))
	if _tw:
		_tw.kill()
	if bool(GameState.settings.get("reduced_motion", false)):
		_box.position.x = MARGIN_X
		_box.modulate.a = 1.0
	else:
		_box.position.x = -_box.size.x - 24.0
		_box.modulate.a = 1.0
		_tw = create_tween()
		_tw.tween_property(_box, "position:x", MARGIN_X, 0.42).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_box.queue_redraw()


## The tape has played (or was clicked, or an overlay opened): power the set off and slide it away.
func _switch_off(instant: bool = false) -> void:
	if _cur == "":
		return
	_cur = ""
	_since = 0.0
	_mon.hide_tape(instant)
	if _tw:
		_tw.kill()
	if instant or bool(GameState.settings.get("reduced_motion", false)):
		_box.visible = false
		return
	_tw = create_tween()
	_tw.tween_interval(0.18)
	_tw.tween_property(_box, "position:x", -_box.size.x - 24.0, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_tw.tween_callback(func(): _box.visible = false)


func _on_box_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		AudioManager.play_sfx("ui_click")
		var record: Dictionary = st.flavor.get("footage", {}).get(_cur, {})
		_switch_off(true)
		if ev.button_index == MOUSE_BUTTON_LEFT and not record.is_empty():
			open_report.emit(record)
		accept_event()


## The caption under the set: a badge block and the headline, solid shapes in the era's colours.
func _draw_caption() -> void:
	if _headline == "" or _mon == null:
		return
	var y: float = _mon.position.y + _mon.size.y + 4.0
	var w: float = _box.size.x
	var old: bool = EraStyle.is_1919()
	var bg: Color = Color(0.16, 0.12, 0.08, 0.94) if old else Color(0.07, 0.07, 0.08, 0.94)
	_box.draw_rect(Rect2(Vector2(0, y), Vector2(w, CAPTION_H)), bg)
	var f_caps: Font = ThemeFactory.font_caps()
	var f_mono: Font = ThemeFactory.font_mono()
	var f_badge: Font = f_caps if old else f_mono   # the 1919 typewriter face is too thin to read reversed out
	var bfs: int = 11 if old else 10
	var bw: float = f_badge.get_string_size(_badge, HORIZONTAL_ALIGNMENT_LEFT, -1, bfs).x + 16.0
	var badge_col: Color = Color(0.82, 0.68, 0.44, 1.0) if old else Color(0.86, 0.17, 0.15, 1.0)   # news red in 2019 and today
	_box.draw_rect(Rect2(Vector2(0, y), Vector2(bw, CAPTION_H)), badge_col)
	_box.draw_string(f_badge, Vector2(8.0, y + CAPTION_H * 0.5 + 4.0), _badge, HORIZONTAL_ALIGNMENT_LEFT, -1, bfs,
		Color(0.12, 0.08, 0.04) if old else Color(1, 1, 1, 0.96))
	# long country names: a smaller size first, then an ellipsis
	var room: float = w - bw - 16.0
	var fs: int = 13
	while fs > 10 and f_caps.get_string_size(_headline, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
		fs -= 1
	var txt: String = _headline
	while txt.length() > 4 and f_caps.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
		txt = txt.left(txt.length() - 2).strip_edges() + "…"
	_box.draw_string(f_caps, Vector2(bw + 8.0, y + CAPTION_H * 0.5 + 5.0), txt, HORIZONTAL_ALIGNMENT_LEFT,
		-1, fs, Color(0.93, 0.88, 0.76) if old else Color(0.94, 0.94, 0.95))
