class_name NewsBroadcast
extends Control

## The end of a campaign told as a TV special report on SNN (the fictional Slop News Network), shown
## before the results screen:
##   1. a channel sting,
##   2. the whole pandemic replayed on the map with a lower third and live counters,
##   3. three newspaper front pages spinning in for its turning points,
##   4. one last found tape (the latest symptom the player evolved), when tapes are on,
##   5. a sign-off: "SIGNAL LOST" after an extinction, back to regular programming otherwise.
## Each era has its own show: 1919 is a cinema newsreel from THE SLOP GAZETTE through an old-film filter,
## 2019 is cable TV, and modern day is a live stream with a viewer count that falls as people die.
## Click, Space, Enter or Esc skips. Emits `finished` on a black frame; the owner fades it away.

signal finished

const MONTHS: Array[String] = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
const INTRO_END: float = 1.4
const REPLAY_END: float = 8.4
const PAPER_DUR: float = 3.8
const TAPE_DUR: float = 6.5
const SIGN_DUR: float = 2.4
const DIM_PAPERS: float = 0.30
const DIM_TAPE: float = 0.55

const RED := Color(0.78, 0.10, 0.10)
const INK := Color(0.10, 0.09, 0.08)
const PAPER := Color(0.92, 0.90, 0.84)

var st: SimState
var sd: SimData

var _t: float = 0.0
var _ended: bool = false
var _skipping: bool = false
var _skip_t: float = 0.0
var _map: WorldMapView
var _fx: Control
var _dim: ColorRect               # between the map and the tape: darkens the map under the papers and the tape
var _tape: TapeMonitor
var _tape_id: String = ""
var _tape_title: String = ""
var _tape_started: bool = false
var _tape_hidden: bool = false
var _papers: Array = []          # {mast, head, sub, date, rot, off}
var _papers_end: float = 0.0
var _tape_end: float = 0.0
var _sign_end: float = 0.0
var _head: String = ""
var _sub: String = ""
var _crawl: String = ""
var _crawl_w: float = 0.0
var _snap_idx: int = -1
var _snap_line: String = ""
var _snap_day: int = 0
var _noise: Array[ImageTexture] = []
var _played: Dictionary = {}
var _reduced: bool = false
var _origin_uv: Vector2 = Vector2(0.51, 0.44)
var _old: bool = false            # 1919: newsreel, not television
var _stream: bool = false         # modern day: a live stream
var _brand: String = "SNN"
var _film: ColorRect = null
var _reports: Array = []
var _clip_day: int = -1
var _paused := false
var _ducked := false


## True when the broadcast should play before the results (not in tests, not switched off).
static func wanted() -> bool:
	return DisplayServer.get_name() != "headless" and bool(GameState.settings.get("end_broadcast", true))


func setup(state: SimState) -> void:
	st = state


## The archive can inspect and draw individual editions without starting playback,
## touching the audio mixer or allocating another world map.
func prepare_editions(state: SimState) -> Array:
	st = state
	_clip_day = -1
	_tape_id = ""
	_tape_title = ""
	sd = SimData.get_shared()
	_old = float(sd.get_era(st.era_id).get("old_world", 0.0)) > 0.5
	_brand = "GAZETTE" if _old else "SNN"
	_stream = str(sd.get_era(st.era_id).get("broadcast", "cable")) == "stream"
	_papers.clear()
	_reports = GameState.library.reports_for(st)
	_build_story()
	return _papers


func draw_edition(canvas: Control, index: int) -> void:
	if index < 0 or index >= _papers.size():
		return
	var scale_factor := minf(canvas.size.x / 590.0, canvas.size.y / 390.0)
	_paint_paper(canvas, canvas.size * 0.5, 0, scale_factor, _papers[index], 1.0, 1.0)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_ALL
	_reduced = bool(GameState.settings.get("reduced_motion", false)) or bool(GameState.settings.get("reduce_flashing", false))
	prepare_editions(st)

	_map = WorldMapView.new()
	_map.replay_lift = 1.0   # the world usually ends dead: keep it readable (see world_map.gdshader)
	_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_map)
	_map.target_cam_center = _origin_uv
	_map.target_zoom = 2.8
	_map.cam_center = _origin_uv
	_map.zoom = 2.8
	if not st.snapshots.is_empty():
		_map.set_playback_snapshot(st.snapshots[0])

	_dim = ColorRect.new()
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dim.color = Color(0, 0, 0, 0)
	add_child(_dim)

	if _tape_id != "":
		_tape = TapeMonitor.new()
		_tape.premiere = true
		_tape.play_once = _tape_id.begins_with("ev_")   # the ending tapes end on their own (the tape runs out); don't loop them
		add_child(_tape)

	_fx = Control.new()
	_fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fx.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(_fx)
	_fx.draw.connect(_paint)
	if _old:
		# Process the surrounding period titles only. Exclude the print
		# inside the cabinet, which already has its own lamp and gate.
		var bbc := BackBufferCopy.new()
		bbc.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		add_child(bbc)
		_film = ColorRect.new()
		_film.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_film.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var fm := ShaderMaterial.new()
		fm.shader = load("res://assets/shaders/old_film.gdshader")
		fm.set_shader_parameter("motion", 0.0 if _reduced else 1.0)
		_film.material = fm
		add_child(_film)

	resized.connect(_on_resized)
	_make_noise()
	_papers_end = REPLAY_END + PAPER_DUR * float(_papers.size())
	_tape_end = _papers_end + (TAPE_DUR if _tape_id != "" else 0.0)
	_sign_end = _tape_end + SIGN_DUR
	AudioManager.duck_music(true)
	_ducked = true
	_sfx_once("sting", "news_sting")
	grab_focus.call_deferred()


# ---------------------------------------------------------------------------------------------- story

func _build_story() -> void:
	var strain: String = st.strain_name
	var days: int = st.get_day()
	var dead_s: String = FormatUtil.format_exact_short(st.global_collapsed)
	if sd.region_by_id.has(st.starting_region_id):
		var od: Dictionary = sd.region_by_id[st.starting_region_id]
		_origin_uv = Vector2(float(od["uv_center"][0]), float(od["uv_center"][1]))
	# as it reads in a headline: "MYSTERY ILLNESS IN THE REPUBLIC OF CHINA"
	var origin_name: String = sd.news_name(st.starting_region_id) if sd.region_by_id.has(st.starting_region_id) else "a small town"
	match st.status:
		"victory":
			_head = "HUMANITY IS GONE"
			_sub = "%s has killed every last person on Earth after %d days." % [strain, days]
		"defeat_countermeasure":
			_head = "THE CURE WORKS"
			_sub = "%s is wiped out after %d days. %s dead. The world starts to rebuild." % [strain, days, dead_s]
		_:
			_head = "%s BURNS OUT" % strain.to_upper()
			_sub = "The plague died out on its own after %d days. %s dead." % [days, dead_s]
	# Each era words its own report, by the press nickname (flavor_text.json "broadcast"); the lines above are the fallback
	var press: String = st.press_name if st.press_name != "" else strain
	var grp: String = st.status if st.status in ["victory", "defeat_countermeasure"] else "defeat_burnout"
	var bv: Dictionary = {"strain": strain, "STRAIN": strain.to_upper(), "press": press, "Press": press.left(1).to_upper() + press.substr(1),
		"PRESS": press.to_upper(), "days": days, "dead": dead_s, "origin": origin_name, "ORIGIN": origin_name.to_upper()}
	_head = SimFlavor.broadcast_line(st, sd, grp, "head", bv, _head)
	_sub = SimFlavor.broadcast_line(st, sd, grp, "sub", bv, _sub)

	# Front pages: the outbreak, the turning point, the ending
	var first_day: int = 0
	for ev in _reports:
		if str(ev.get("title", "")) == "PATIENT ZERO":
			first_day = int(ev.get("day", 0))
			break
	# the first front page tells who caught it first (SimFlavor's patient-zero story)
	var pz: String = str(st.flavor.get("pz", ""))
	_papers.append({"mast": "THE DAILY SLOP", "head": SimFlavor.broadcast_line(st, sd, "first", "head", bv, "MYSTERY ILLNESS IN %s" % origin_name.to_upper()),
		"sub": pz if pz != "" else SimFlavor.broadcast_line(st, sd, "first", "sub", bv, "Doctors are puzzled by a cluster of strange cases. Officials say there is no cause for alarm."),
		"day": first_day, "rot": -0.07, "off": Vector2(-292, 24), "photo": "ill",
		"city": str(st.flavor.get("origin_city",SimFlavor.place(sd, st.starting_region_id)[0])) if sd.region_by_id.has(st.starting_region_id) else ""})
	var mid: Dictionary = {}
	for want in ["GLOBAL ANARCHY", "NATION COLLAPSED", "CURE MOBILIZED", "DISEASE DISCOVERED"]:
		for ev in _reports:
			if str(ev.get("title", "")) == want:
				mid = ev
				break
		if not mid.is_empty():
			break
	if not mid.is_empty():
		var rname: String = str(sd.region_by_id.get(str(mid.get("region_id", "")), {}).get("name", "")).to_upper()
		var mh: String = {"GLOBAL ANARCHY": "WORLD IN CHAOS", "NATION COLLAPSED": ("%s FALLS" % rname) if rname != "" else "A NATION FALLS",
			"CURE MOBILIZED": "RACE FOR A CURE", "DISEASE DISCOVERED": "%s IDENTIFIED" % strain.to_upper()}.get(str(mid["title"]), str(mid["title"]))
		if rname != "" or str(mid["title"]) != "NATION COLLAPSED":
			var mv: Dictionary = bv.duplicate()
			mv["REGION"] = rname
			mh = SimFlavor.broadcast_line(st, sd, "mid", str(mid["title"]), mv, mh)
		_papers.append({"mast": "SLOP CITY CHRONICLE", "head": mh, "sub": str(mid.get("text", "")),
			"day": int(mid.get("day", 0)), "rot": 0.06, "off": Vector2(292, -12),
			"photo": "lab" if str(mid["title"]) in ["CURE MOBILIZED", "DISEASE DISCOVERED"] else "chaos"})
	# the papers call it by its nickname by the end; after an extinction the last edition names who died last
	var last_head: String = "THE LAST EDITION" if st.status == "victory" else ("CURE ENDS %s" % press.to_upper() if st.status == "defeat_countermeasure" else "IT'S OVER")
	var last_sub: String = "There is no one left to read this." if st.status == "victory" else ("%s dead. Survivors pour into the streets." % dead_s if st.status == "defeat_countermeasure" else "%s has burned itself out. %s dead." % [strain, dead_s])
	if st.status == "victory":
		bv["last_line"] = str(SimFlavor.last_human(st, sd).get("line", ""))
		last_sub = "%s No one is left to read this." % str(bv["last_line"])
	last_head = SimFlavor.broadcast_line(st, sd, grp, "last_head", bv, last_head)
	last_sub = SimFlavor.broadcast_line(st, sd, grp, "last_sub", bv, last_sub)
	_papers.append({"mast": "THE SLOP GAZETTE" if _old else "THE GLOBAL SLOP", "head": last_head, "sub": last_sub, "day": days, "rot": -0.015, "off": Vector2(0, 30),
		"photo": "dead" if st.status == "victory" else ("cure" if st.status == "defeat_countermeasure" else "chaos")})

	var printed: Array = st.flavor.get("archive", {}).get("papers", [])
	if printed.is_empty():
		_apply_recorded_editions()
	else:
		_papers = printed.duplicate(true)
	# Each front page's column is real copy: the campaign's own reports from around that day (the last edition
	# looks back over the final weeks), not grey filler lines
	for pi in range(_papers.size()):
		var pd: Dictionary = _papers[pi]
		if pd.has("body"):
			continue
		var body := str(pd.get("report", ""))
		var nearby := _paper_body(st, int(pd["day"]), str(pd["sub"]) + body, pi == _papers.size() - 1)
		pd["body"] = body if body.length() >= 100 else (body + " " + nearby).strip_edges()
		# the first edition opens with a dateline from where it began, as wire copy does: "PARIS - ..."
		var city: String = str(pd.get("city", ""))
		if city != "" and str(pd["body"]) != "":
			pd["body"] = "%s — %s" % [city.to_upper(), str(pd["body"])]

	# Bottom crawl: the story's own headlines
	var parts: Array[String] = []
	for ev in _reports:
		if str(ev.get("kind", "")) in ["milestone", "collapse", "research", "alert", "outcome", "recovery", "mutation"] or str(ev.get("tag", "")) in ["official", "joke", "border"]:
			parts.append("%s  %s" % [EraStyle.title(str(ev.get("title", ""))), EraStyle.voice(str(ev.get("text", "")))])
	if parts.size() > 14:
		parts = parts.slice(parts.size() - 14)
	if parts.is_empty():
		parts.append(_sub)
	if _stream:
		parts.insert(0, "TRENDING  #%s" % (SimFlavor.hashtag(st.press_name).to_upper() if st.press_name != "" else strain.to_upper().replace(" ", "").replace("-", "")))
	_crawl = "      ■      ".join(parts) + "      ■      "
	_crawl_w = ThemeFactory.font_caps().get_string_size(_crawl, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x

	# The last tape: the ending's own event tape (the home where nobody is left, the Cure going into arms), else the
	# newest symptom the player evolved that has footage
	var end_ev: String = "ev_extinction" if st.status == "victory" else ("ev_cure" if st.status == "defeat_countermeasure" else "")
	# A witnessed moment from this story takes precedence over stock closing footage.
	if bool(GameState.settings.get("event_tapes", true)):
		for paper in _papers:
			var tape_key := str(paper.get("tape", ""))
			if tape_key != "" and TapeMonitor.has_tape(tape_key):
				_tape_id = tape_key
				_tape_title = paper.head
				_clip_day = int(paper.day)
	if _clip_day >= 0:
		return
	if end_ev != "" and bool(GameState.settings.get("event_tapes", true)) and TapeMonitor.has_tape(end_ev):
		_tape_id = end_ev
		_tape_title = str((TapeMonitor.index_entries(TapeMonitor.has_film(end_ev)).get(end_ev, {}) as Dictionary).get("label", "LAST TAPE"))
	elif bool(GameState.settings.get("symptom_tapes", true)):
		var best_tick: int = -1
		for nid in st.owned_upgrades.keys():
			var n_id: String = str(nid)
			if not TapeMonitor.has_tape(n_id):
				continue
			# symptoms first (they show the disease itself), then the newest trait
			var tk: int = int((st.owned_upgrades[nid] as Dictionary).get("tick", 0)) + (100000000 if n_id.begins_with("sy_") else 0)
			if tk >= best_tick:
				best_tick = tk
				_tape_id = n_id
		if _tape_id != "":
			_tape_title = str(sd.upgrade_by_id.get(_tape_id, {}).get("name", _tape_id))


func _apply_recorded_editions() -> void:
	var archive: Dictionary = st.flavor.get("archive", {})
	var points: Array = archive.get("editions", [])
	if points.is_empty():
		points = GameState.library.turning_points(st)
	if points.size() < 3:
		return # A very short run still has its opening and final editions.
	_papers.clear()
	var places := [Vector2(-292, 24), Vector2(292, -12), Vector2(0, 30)]
	var rotations := [-0.07, 0.06, -0.015]
	for i in range(3):
		var event: Dictionary = points[i]
		var title := str(event.get("title", "Dispatch"))
		var rid := str(event.get("region_id", ""))
		var choice := str(event.get("choice", ""))
		var photo := "lab" if event.get("kind") in ["research", "recovery"] else ("ill" if i == 0 else "chaos")
		var kicker := str(event.get("thread", ""))
		if kicker.is_empty() and sd.region_by_id.has(rid):
			kicker = sd.news_name(rid)
		var tape := str(event.get("tape", ""))
		var sub := str(event.get("text", ""))
		var report := ""
		if choice != "":
			report = sub
			sub = ("“%s”  %s" % [choice, str(event.get("effect", ""))]).strip_edges()
		_papers.append({"mast": ["THE DAILY SLOP", "SLOP CITY CHRONICLE", "THE SLOP GAZETTE" if _old else "THE GLOBAL SLOP"][i],
			"day": int(event.day), "head": title.to_upper(), "sub": sub, "photo": photo, "city": kicker,
			"report": report, "tape": tape, "choice": choice, "effect": str(event.get("effect", "")),
			"off": places[i], "rot": rotations[i]})


## Live-stream viewers: millions while the world is alive, falling with the dead, zero once nobody is left.
func _viewers(t: float) -> String:
	var dead: float = float(st.snapshots[_snap_idx].get("collapsed_pct", 0.0)) if (t < REPLAY_END and _snap_idx >= 0 and _snap_idx < st.snapshots.size()) else st.global_collapsed / maxf(1.0, st.total_pop)
	var v: float = 4.2e6 * clampf(1.0 - dead, 0.0, 1.0) * (1.0 + 0.04 * sin(t * 1.3))
	if st.status == "victory" and t >= REPLAY_END:
		v = maxf(1.0, 14.0 * exp(-(t - REPLAY_END) / 5.0)) # the last few watching, alone
	if v >= 1.0e6:
		return "%.1fM WATCHING" % (v / 1.0e6)
	if v >= 1.0e3:
		return "%dK WATCHING" % int(v / 1.0e3)
	return "%d WATCHING" % int(v)


func _date_for_day(day: int) -> String:
	var b: Dictionary = sd.balance
	var y: int = st.start_year if st != null and st.start_year > 0 else int(b.get("start_year", 2028))
	var m: int = int(b.get("start_month", 3)) - 1
	var d: int = int(b.get("start_day", 14)) + day
	var ml: Array[int] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
	while true:
		var l: int = ml[m] + (1 if (m == 1 and ((y % 4 == 0 and y % 100 != 0) or y % 400 == 0)) else 0)
		if d <= l:
			break
		d -= l
		m += 1
		if m >= 12:
			m = 0
			y += 1
	return "%s %d, %d" % [MONTHS[m], d, y]


const WEEKDAYS: Array[String] = ["Thursday", "Friday", "Saturday", "Sunday", "Monday", "Tuesday", "Wednesday"]
const MONTHS_LONG: Array[String] = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


## "Saturday, March 14, 2026": the real weekday of a day of the campaign.
func _long_date(day: int) -> String:
	var b: Dictionary = sd.balance
	var y: int = st.start_year if st != null and st.start_year > 0 else int(b.get("start_year", 2028))
	var dn: int = SimFlavor.day_number(y, int(b.get("start_month", 3)), int(b.get("start_day", 14))) + day
	var short: String = _date_for_day(day)   # "MAR 14, 2026"
	var mi: int = MONTHS.find(short.left(3))
	var wd: String = WEEKDAYS[posmod(dn, 7)]
	return "%s, %s%s" % [wd, MONTHS_LONG[maxi(0, mi)], short.substr(3)]


## A plausible running issue number for a masthead on a day (stable for the paper, rising day by day).
func _issue_no(mast: String, day: int) -> String:
	var base: int = 18000 + absi(mast.hash()) % 24000
	if _old:
		base = 9000 + absi(mast.hash()) % 12000
	var sy: int = st.start_year if st != null and st.start_year > 0 else 2026
	var n: int = base + (sy % 100) * 7 + day
	var s3: String = str(n)
	return s3.left(s3.length() - 3) + "," + s3.right(3)


## The masthead's ears: the weather (it follows the season and the state of the world) and the edition.
func _ears(day: int) -> Array:
	var doy: int = (72 + day) % 365
	var season: int = 0 if (doy <= 59 or doy >= 335) else (1 if doy <= 151 else (2 if doy <= 243 else 3))
	var dead: float = st.global_collapsed / maxf(1.0, st.total_pop) if day >= st.get_day() - 1 else 0.0
	var wx: Array = [["COLD", "Frost by night"], ["MILD", "Showers later"], ["WARM", "Sunny spells"], ["COOL", "Wind and rain"]][season]
	if _old:
		wx = [["COLD", "Fog in the city"], ["FAIR", "Showers later"], ["WARM", "Close and dry"], ["DULL", "Rain at times"]][season]
	if dead >= 0.5:
		wx = ["CALM", "No one to tell"]
	var ed: Array = ["LATE CITY", "Final edition"] if not _old else ["LATE EXTRA", "Final edition"]
	if _stream:
		ed = ["LIVE", "Updated hourly"]
	return [wx, ed]


func _make_noise() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	# Fine-grained analogue snow: 400x225, horizontal smear, a few brighter bands per frame
	var w: int = 400
	var h: int = 225
	for _k in range(4):
		var img := Image.create(w, h, false, Image.FORMAT_L8)
		var data := PackedByteArray()
		data.resize(w * h)
		for y in range(h):
			var band: int = 55 if rng.randf() < 0.05 else 0
			var prev: int = 0
			for x in range(w):
				var v: int = rng.randi_range(0, 210)
				v = (v * 2 + prev) / 3        # analogue smear along the scan line
				prev = v
				data[y * w + x] = clampi(v + band, 0, 255)
		img.set_data(w, h, false, Image.FORMAT_L8, data)
		_noise.append(ImageTexture.create_from_image(img))


func _sfx_once(key: String, sfx: String) -> void:
	if _played.has(key):
		return
	_played[key] = true
	AudioManager.play_sfx(sfx, 0.0)


# ------------------------------------------------------------------------------------------- timeline

func _layout_tape() -> void:
	if _tape == null:
		return
	var top_guard: float = 96.0
	var bot_guard: float = size.y - 186.0
	var avail_h: float = maxf(160.0, bot_guard - top_guard)
	var w: float = minf(560.0, size.x * 0.40)
	var h: float = TapeMonitor.height_for(w)
	if h > avail_h and h > 1.0:
		w = maxf(220.0, w * (avail_h / h))
		h = TapeMonitor.height_for(w)
	var y: float = clampf(size.y * 0.47 - h * 0.5, top_guard, maxf(top_guard, bot_guard - h))
	_tape.size = Vector2(w, h)
	_tape.position = Vector2((size.x - w) * 0.5, y)
	if _film != null and size.x > 0 and size.y > 0:
		var rect := _tape._screen_rect()
		var a := (_tape.position + rect.position) / size
		var b := (_tape.position + rect.end) / size
		(_film.material as ShaderMaterial).set_shader_parameter("projected_print", Vector4(a.x,a.y,b.x,b.y))


func _programme_finished() -> void:
	if not _tape_hidden and not _skipping:
		_tape_end = _t + 0.40
		_sign_end = _tape_end + SIGN_DUR


func _on_resized() -> void:
	if _tape != null and _tape_started and not _tape_hidden:
		_layout_tape()


func _process(delta: float) -> void:
	if _ended or _paused:
		return
	if not _skipping and _tape != null and _tape.intertitle_active():
		return
	_t += delta
	if _film != null:
		var fm: ShaderMaterial = _film.material as ShaderMaterial
		fm.set_shader_parameter("time_sec", _t)
		if _skipping:
			fm.set_shader_parameter("amount", 1.0 - clampf(_skip_t / 0.35, 0.0, 1.0))
		elif _t >= _tape_end:
			var u_f: float = clampf((_t - _tape_end) / SIGN_DUR, 0.0, 1.0)
			fm.set_shader_parameter("amount", 1.0 - smoothstep(0.72, 0.96, u_f))
	if _skipping:
		_skip_t += delta
		if _skip_t >= 0.35:
			_end()
		_fx.queue_redraw()
		return
	# Replay: the snapshots play from patient zero to the end while the camera pulls back to the world
	if _t >= INTRO_END * 0.6 and not st.snapshots.is_empty():
		var u: float = clampf((_t - INTRO_END) / (REPLAY_END - INTRO_END - 0.8), 0.0, 1.0)
		var e: float = u * u * (3.0 - 2.0 * u)
		var idx: int = int(round(e * float(st.snapshots.size() - 1)))
		if idx != _snap_idx:
			_snap_idx = idx
			var snap: Dictionary = st.snapshots[idx]
			_map.set_playback_snapshot(snap)
			var tot: float = maxf(1.0, st.total_pop)
			_snap_day = int(snap.get("day", 0))
			_snap_line = "DAY %d   ·   %s INFECTED   ·   %s DEAD   ·   %d COUNTRIES" % [_snap_day,
				FormatUtil.format_exact_short(float(snap.get("active_pct", 0.0)) * tot),
				FormatUtil.format_exact_short(float(snap.get("collapsed_pct", 0.0)) * tot), int(snap.get("regions_reached", 0))]
		var pull: float = clampf((_t - INTRO_END) / (REPLAY_END - INTRO_END), 0.0, 1.0)
		pull = 1.0 - pow(1.0 - pull, 2.0)
		_map.target_cam_center = _origin_uv.lerp(Vector2(0.51, 0.45), pull)
		_map.target_zoom = lerpf(2.8, 1.05, pull)
	# Newspapers
	for i in range(_papers.size()):
		if _t >= REPLAY_END + PAPER_DUR * float(i) + 0.45:
			_sfx_once("paper%d" % i, "news_paper")
	# The tape
	if _tape != null:
		if not _tape_started and _t >= _papers_end + 0.3:
			_tape_started = true
			_layout_tape()
			_tape.stamp = _date_for_day(_clip_day) if _clip_day >= 0 else st.get_date_string(sd.balance)
			var film := TapeMonitor.has_film(_tape_id)
			var key := TapeMonitor.film_for(_tape_id) if film else TapeMonitor.tape_for(_tape_id)
			var scan: Dictionary = TapeMonitor.index_entries(film).get(key, {}).get("scan8", {})
			if float(scan.get("duration", 0.0)) > 0.0:
				# Follow the final clapper, including an extended close or
				# end-of-tape damage. The timeout covers interrupted playback.
				_tape.play_once = true
				_tape.finished_once.connect(_programme_finished, CONNECT_ONE_SHOT)
				_tape_end = _t + float(scan.duration) + 1.4
				_sign_end = _tape_end + SIGN_DUR
			_tape.allow_discovery = TapeMonitor.can_collect(st)
			_tape.show_tape(_tape_id, _tape_title)
		if _tape_started and not _tape_hidden and _t >= _tape_end - 0.4:
			_tape_hidden = true
			_tape.hide_tape()
			if _film != null:
				(_film.material as ShaderMaterial).set_shader_parameter("projected_print", Vector4.ZERO)
	# Sign-off
	if _t >= _tape_end:
		_sfx_once("static", "news_static" if (st.status == "victory" and not _old and not _stream) else "news_sting")
	if _t >= _sign_end:
		_end()
	_fx.queue_redraw()


func _end() -> void:
	if _ended:
		return
	_ended = true
	if _film != null:
		(_film.material as ShaderMaterial).set_shader_parameter("amount", 0.0)
		_film.visible = false
	if _tape != null:
		_tape.hide_tape(true)
	_release_audio()
	_fx.queue_redraw()
	finished.emit()


func _exit_tree() -> void:
	_release_audio()


func _release_audio() -> void:
	if _ducked:
		_ducked = false
		AudioManager.duck_music(false)


func _toggle_pause() -> void:
	if _skipping or _ended:
		return
	_paused = not _paused
	_map.set_process(not _paused)
	if _tape != null and _tape_started and not _tape_hidden:
		_tape.set_transport_paused(_paused)
	_fx.queue_redraw()


func _skip() -> void:
	if _ended or _skipping:
		return
	if _paused:
		_toggle_pause()
	_skipping = true
	_skip_t = 0.0
	if _tape != null:
		_tape.hide_tape()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			_skip()
			accept_event()
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			_toggle_pause()
			accept_event()


func _input(event: InputEvent) -> void:
	if _ended or not is_visible_in_tree():
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_P: _toggle_pause()
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE: _skip()
			_: return
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_START: _toggle_pause()
			JOY_BUTTON_A, JOY_BUTTON_B: _skip()
			_: return
	else:
		return
	get_viewport().set_input_as_handled()


# -------------------------------------------------------------------------------------------- drawing

func _paint() -> void:
	var ci: Control = _fx
	var sz: Vector2 = ci.size
	if _ended:
		_dim.color = Color.BLACK
		ci.draw_rect(Rect2(Vector2.ZERO, sz), Color.BLACK)
		return
	var t: float = _t
	# Dim the map a little under the papers and the tape (the map stays the story: the papers and the tape carry
	# their own shadows), black only for the sign-off
	var dim: float = 0.0
	if t >= REPLAY_END - 0.3:
		dim = smoothstep(REPLAY_END - 0.3, REPLAY_END + 0.4, t) * DIM_PAPERS
	if _tape != null and t >= _papers_end:
		dim = maxf(dim, lerpf(DIM_PAPERS, DIM_TAPE, smoothstep(_papers_end, _papers_end + 0.5, t)))
	if t >= _tape_end:
		dim = maxf(dim, lerpf(DIM_TAPE if _tape != null else DIM_PAPERS, 1.0, smoothstep(_tape_end, _tape_end + 0.5, t)))
	_dim.color = Color(0, 0, 0, dim)

	if t < _tape_end:
		if t < _papers_end + 0.45:
			_paint_papers(ci, sz, t)
		if _tape_started and not _tape_hidden:
			# the tapes are dated 1997: today's broadcasts present them as old footage of the same thing, not live
			var cap: String
			if _clip_day >= 0:
				cap = "FROM THE ARCHIVE  ·  DAY %d" % _clip_day
			elif _tape_id.begins_with("hi_"):
				cap = "WORLD NEWSREEL" if _old else "ARCHIVE RECORDING"
			elif _old:
				cap = "THE LAST FILM EVER SHOT" if st.status == "victory" else "FILM FROM THE FRONT"
			else:
				cap = "THE TAPE NOBODY WATCHED" if st.status == "victory" else ("BREAKING TAPE  ·  THE CURE ARRIVES" if st.status == "defeat_countermeasure" else "ARCHIVE TAPE  ·  IT HAPPENED BEFORE")
			var ca: float = smoothstep(_papers_end + 0.6, _papers_end + 1.2, t)
			var f_caps: Font = ThemeFactory.font_caps()
			var cw: float = f_caps.get_string_size(cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
			ci.draw_string(f_caps, Vector2((sz.x - cw) * 0.5, _tape.position.y - 34.0), cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.92, 0.90, 0.84, ca))
		_paint_chrome(ci, sz, t)
	else:
		_paint_signoff(ci, sz, t)

	# Intro sting on top of everything
	if t < INTRO_END:
		_paint_intro(ci, sz, t)
	if t < _sign_end - 0.8 or _paused:
		var alpha := 1.0 if _paused else smoothstep(0.65, 1.15, t)
		var hint := "PAUSED    /    P TO RESUME" if _paused else "P   PAUSE     ·     CLICK TO SKIP"
		ci.draw_rect(Rect2(sz.x - 288, 12, 265, 30), Color(0.025, 0.03, 0.04, alpha * 0.86))
		ci.draw_string(ThemeFactory.font_caps(), Vector2(sz.x - 283.0, 32.0), hint, HORIZONTAL_ALIGNMENT_CENTER, 255, 13, Color(1, 1, 1, alpha))
	if _skipping:
		ci.draw_rect(Rect2(Vector2.ZERO, sz), Color(0, 0, 0, clampf(_skip_t / 0.35, 0.0, 1.0)))


func _paint_intro(ci: Control, sz: Vector2, t: float) -> void:
	var a: float = 1.0 - smoothstep(INTRO_END - 0.45, INTRO_END, t)
	ci.draw_rect(Rect2(Vector2.ZERO, sz), Color(0.02, 0.02, 0.03, a))
	var c: Vector2 = sz * 0.5
	var f_big: Font = ThemeFactory.font_display_bold()
	var s_in: float = 1.0 if _reduced else 1.0 - pow(1.0 - clampf(t / 0.45, 0.0, 1.0), 3.0)
	var fs: int = int(96.0 * lerpf(1.6, 1.0, s_in))
	var lw: float = f_big.get_string_size(_brand, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var box := Rect2(c.x - lw * 0.5 - 22.0, c.y - fs * 0.78, lw + 44.0, fs * 1.05)
	ci.draw_rect(box, Color(RED, a * s_in))
	ci.draw_string(f_big, Vector2(c.x - lw * 0.5, c.y + fs * 0.12), _brand, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 1, 1, a * s_in))
	var wipe: float = smoothstep(0.3, 0.75, t)
	var bar_w: float = 420.0 * wipe
	ci.draw_rect(Rect2(c.x - bar_w * 0.5, c.y + fs * 0.42, bar_w, 34.0), Color(0.96, 0.95, 0.92, a))
	if wipe > 0.6:
		var f_caps: Font = ThemeFactory.font_caps()
		var tx: String = "NEWSREEL" if _old else ("LIVE STREAM" if _stream else "SPECIAL REPORT")
		var tw: float = f_caps.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		ci.draw_string(f_caps, Vector2(c.x - tw * 0.5, c.y + fs * 0.42 + 24.0), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(INK, a * smoothstep(0.6, 1.0, wipe)))
	ci.draw_string(ThemeFactory.font_caps(), Vector2(c.x - 120.0, c.y + fs * 0.42 + 64.0), "THE SLOP GAZETTE  ·  PICTURE NEWS" if _old else ("SNN  ·  STREAMING NOW" if _stream else "SLOP NEWS NETWORK"), HORIZONTAL_ALIGNMENT_CENTER, 240, 12, Color(1, 1, 1, 0.6 * a * wipe))


## Channel bug, clock, lower third and the bottom crawl
func _paint_chrome(ci: Control, sz: Vector2, t: float) -> void:
	var a: float = smoothstep(INTRO_END - 0.2, INTRO_END + 0.4, t)
	if a <= 0.0:
		return
	var f_caps: Font = ThemeFactory.font_caps()
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_mono: Font = ThemeFactory.font_mono()
	# Bug: SNN ● LIVE
	var bug_w: float = f_big.get_string_size(_brand, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x + 16.0
	ci.draw_rect(Rect2(26, 22, bug_w, 32), Color(RED, 0.95 * a))
	ci.draw_string(f_big, Vector2(34, 47), _brand, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(1, 1, 1, a))
	if _old:
		ci.draw_string(f_caps, Vector2(26 + bug_w + 12.0, 43.5), "NEWSREEL", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 1, 1, 0.92 * a))
	else:
		var blink: float = 1.0 if fposmod(t, 1.2) < 0.8 else 0.3
		ci.draw_circle(Vector2(26 + bug_w + 14.0, 38), 5.0, Color(1.0, 0.18, 0.15, blink * a))
		ci.draw_string(f_caps, Vector2(26 + bug_w + 25.0, 43.5), "LIVE", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 1, 1, 0.92 * a))
		if _stream:
			# A pill with the viewer count, like a streaming player
			var vs: String = _viewers(t)
			var vx: float = 26 + bug_w + 68.0
			var vw: float = f_caps.get_string_size(vs, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 22.0
			ci.draw_rect(Rect2(vx, 26, vw, 24), Color(0, 0, 0, 0.55 * a))
			ci.draw_string(f_caps, Vector2(vx + 11.0, 42.5), vs, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(1, 1, 1, 0.85 * a))
	var day: int = _snap_day if t < REPLAY_END else st.get_day()
	var headline := _head
	var byline := _snap_line if t < REPLAY_END else _sub
	var page_index := int(floor((t - REPLAY_END) / PAPER_DUR))
	if page_index >= 0 and page_index < _papers.size():
		var page: Dictionary = _papers[page_index]
		day = int(page.day)
		headline = str(page.head)
		byline = str(page.sub)
		if str(page.get("choice", "")) != "":
			byline = "YOUR DECISION   /   %s    ·    %s" % [page.choice, page.effect]
	var date_s: String = "DAY %d  ·  %s" % [day, _date_for_day(day)]
	# A soft dark plate under the date, so map labels behind it (Canada sits right there) never cross it
	var date_w: float = f_mono.get_string_size(date_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	ci.draw_rect(Rect2(18, 61, date_w + 16.0, 21), Color(0, 0, 0, 0.45 * a))
	ci.draw_string(f_mono, Vector2(26, 76), date_s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.75 * a))

	# Lower third: red tag, the headline on a white bar, the live line under it
	var slide: float = 0.0 if _reduced else (1.0 - smoothstep(INTRO_END, INTRO_END + 0.5, t)) * 60.0
	var y0: float = sz.y - 176.0 + slide
	var tag: String = "NEWSREEL" if _old else ("BREAKING" if _stream else "SPECIAL REPORT")
	var tag_w: float = f_caps.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 30.0
	var max_bar_w: float = maxf(180.0, sz.x - 52.0 - tag_w)
	var hs: int = 38
	while hs > 22 and f_big.get_string_size(headline, HORIZONTAL_ALIGNMENT_LEFT, -1, hs).x + 48.0 > max_bar_w:
		hs -= 2
	var hw: float = f_big.get_string_size(headline, HORIZONTAL_ALIGNMENT_LEFT, -1, hs).x
	var bar_w: float = minf(max_bar_w, hw + 48.0)
	ci.draw_rect(Rect2(26, y0, tag_w, 56), Color(RED, a))
	ci.draw_string(f_caps, Vector2(41, y0 + 34), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 1, 1, a))
	ci.draw_rect(Rect2(26 + tag_w, y0, bar_w * smoothstep(INTRO_END, INTRO_END + 0.6, t), 56), Color(0.96, 0.95, 0.92, a))
	ci.draw_string(f_big, Vector2(26 + tag_w + 22, y0 + 43), headline, HORIZONTAL_ALIGNMENT_LEFT, bar_w - 30.0, hs, Color(INK, a * smoothstep(INTRO_END + 0.3, INTRO_END + 0.7, t)))
	var line := byline
	if f_mono.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x > sz.x - 88:
		while line.length() > 2 and f_mono.get_string_size(line + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x > sz.x - 88:
			line = line.left(-1)
		line = line.strip_edges() + "…"
	var lw: float = minf(sz.x - 52.0, maxf(tag_w + bar_w, f_mono.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 36.0))
	ci.draw_rect(Rect2(26, y0 + 56, lw, 36), Color(0.05, 0.06, 0.08, 0.92 * a))
	ci.draw_string(f_mono, Vector2(44, y0 + 80), line, HORIZONTAL_ALIGNMENT_LEFT, lw - 30.0, 15, Color(0.93, 0.92, 0.88, a))

	# Crawl along the bottom
	var cy: float = sz.y - 48.0
	ci.draw_rect(Rect2(0, cy, sz.x, 36), Color(0.03, 0.035, 0.05, 0.94 * a))
	var speed: float = 120.0
	var x0: float = sz.x - fposmod((t - INTRO_END) * speed, _crawl_w + sz.x)
	ci.draw_string(f_caps, Vector2(x0, cy + 24), _crawl, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.92, 0.90, 0.84, a))
	ci.draw_rect(Rect2(0, cy, 96, 36), Color(RED, a))
	ci.draw_string(f_caps, Vector2(18, cy + 24), _brand, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 1, 1, a))


func _paint_papers(ci: Control, sz: Vector2, t: float) -> void:
	var base_sc: float = clampf(sz.y * 0.40 / 360.0, 0.55, 1.15)
	var center := Vector2(sz.x * 0.5, sz.y * 0.40)
	for i in range(_papers.size()):
		var t0: float = REPLAY_END + PAPER_DUR * float(i)
		if t < t0:
			break
		var pp: Dictionary = _papers[i]
		var u: float = clampf((t - t0) / 0.55, 0.0, 1.0)
		var e: float = 1.0 - pow(1.0 - u, 3.0)
		var rot: float = float(pp["rot"]) + (0.0 if _reduced else (1.0 - e) * TAU * 2.0)
		var sc: float = base_sc * (1.0 if _reduced else lerpf(0.08, 1.0, e))
		var alpha: float = smoothstep(0.0, 0.25, u) if _reduced else 1.0
		# Older papers sink back as new ones land on top
		var age: float = clampf((t - t0 - PAPER_DUR) / 0.6, 0.0, 1.0) if i < _papers.size() - 1 else 0.0
		var pos: Vector2 = center + (pp["off"] as Vector2) * base_sc
		# The whole stack is swept off the desk when the tape comes on
		var gone: float = smoothstep(_papers_end, _papers_end + 0.45, t)
		pos += Vector2(0.0, gone * gone * sz.y * 0.9)
		alpha *= 1.0 - gone
		_paint_paper(ci, pos, rot + gone * 0.2, sc, pp, alpha, 1.0 - 0.35 * age)


static var _photos: Dictionary = {}


## A few of the campaign's own reports near `day`, as one paragraph of newsprint copy.
func _paper_body(st: SimState, day: int, skip: String, look_back: bool) -> String:
	var lo: int = day - 45 if look_back else day
	var hi: int = day if look_back else day + 40
	var picked: Array[String] = []
	for ev in _reports:
		var d: int = int(ev.get("day", 0))
		if d < lo or d > hi:
			continue
		if not (str(ev.get("kind", "")) in ["milestone", "collapse", "research", "alert", "response", "world_event", "economy"]):
			continue
		var tx: String = str(ev.get("text", "")).strip_edges()
		if tx == "" or tx == skip or skip.contains(tx) or picked.has(tx):
			continue
		picked.append(tx)
	if look_back and picked.size() > 5:
		picked = picked.slice(picked.size() - 5)
	elif picked.size() > 5:
		picked = picked.slice(0, 5)
	if picked.is_empty():
		return _paper_body_from_figures(st, hi if not look_back else day)
	return " ".join(picked)


## The event log only keeps its last 140 reports, so an early edition can find none left. Write its copy from
## the campaign's own figures instead (snapshots cover the whole run).
func _paper_body_from_figures(st: SimState, day: int) -> String:
	if st.snapshots.is_empty():
		return ""
	var snap: Dictionary = st.snapshots[0]
	for s in st.snapshots:
		if int(s.get("day", 0)) > day:
			break
		snap = s
	var d: int = int(snap.get("day", day))
	var pop: float = maxf(1.0, st.total_pop)
	var inf: float = float(snap.get("active_pct", 0.0)) * pop
	var dead: float = float(snap.get("collapsed_pct", 0.0)) * pop
	var n_reached: int = int(snap.get("regions_reached", 1))
	var cure: float = float(snap.get("research_pct", 0.0))
	var gdp: float = float(snap.get("gdp_pct", 1.0))
	var lines: Array[String] = []
	if n_reached <= 1:
		lines.append("By day %d there is still only one country with cases, and officials say there is no cause for alarm." % d)
	else:
		lines.append("By day %d %s had been found in %d countries." % [d, st.strain_name, n_reached])
	if inf >= 1000.0:
		lines.append("Doctors count %s people infected." % FormatUtil.format_pop(inf))
	else:
		lines.append("Doctors say only a handful of people are ill, and most of them feel fine.")
	if dead >= 1.0:
		lines.append("%s have died." % FormatUtil.format_pop(dead))
	if cure >= 0.01:
		lines.append("The Cure is %s done." % FormatUtil.format_pct(cure))
	else:
		lines.append("Nobody is working on a cure yet.")
	if gdp < 0.97:
		lines.append("World markets are down %d%%." % int(round((1.0 - gdp) * 100.0)))
	else:
		lines.append("The exchanges shrug. Gentlemen of the press ask the public to keep calm and carry on." if EraStyle.is_1919() else "Markets shrug. Experts on television ask everyone to stay calm and keep shopping.")
	return " ".join(lines)


## Front-page photo for a story kind, the 1919 print in 1919 (falls back to another 1919 picture, never a modern one).
func _news_photo(kind: String) -> Texture2D:
	if kind == "":
		return null
	var tries: Array = [kind + "_1919", "cure_1919", "ill_1919"] if _old else [kind]
	for k in tries:
		var path: String = "res://assets/news/photo_%s.png" % k
		if not _photos.has(path):
			_photos[path] = load(path) if ResourceLoader.exists(path) else null
		if _photos[path] != null:
			return _photos[path]
	return null


func _photo_caption(kind: String) -> String:
	var c: Dictionary = {"ill": "One of the first cases.", "lab": "Scientists at work on a cure.", "chaos": "Panic spreads.",
		"dead": "The last picture.", "cure": "The first patients recover."}
	if _old:
		c = {"ill": "One of the first cases.", "lab": "Doctors at work on a serum.", "chaos": "Panic spreads.",
			"dead": "The last photograph.", "cure": "The first men recover."}
	return str(c.get(kind, "")).to_upper()


func _paint_paper(ci: Control, pos: Vector2, rot: float, sc: float, pp: Dictionary, alpha: float, bright: float) -> void:
	var W: float = 560.0
	var H: float = 360.0
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	var f_body: Font = ThemeFactory.font_body()
	var ink := Color(INK.r, INK.g, INK.b, alpha)
	# Shadow first (unrotated offset so it reads as height above the desk)
	ci.draw_set_transform(pos + Vector2(10, 14) * sc, rot, Vector2(sc, sc))
	ci.draw_rect(Rect2(-W * 0.5, -H * 0.5, W, H), Color(0, 0, 0, 0.45 * alpha))
	ci.draw_set_transform(pos, rot, Vector2(sc, sc))
	# Paper stock by era: yellowed newsprint in 1919, bright white today
	var paper: Color = Color(EraStyle.get_s("paper_tint", "#ebe6d6"))
	var pc := Color(paper.r * bright, paper.g * bright, paper.b * 0.97 * bright, alpha)
	var pe := Color(paper.r * 0.86 * bright, paper.g * 0.83 * bright, paper.b * 0.74 * bright, alpha)
	ci.draw_polygon(PackedVector2Array([Vector2(-W * 0.5, -H * 0.5), Vector2(W * 0.5, -H * 0.5), Vector2(W * 0.5, H * 0.5), Vector2(-W * 0.5, H * 0.5)]),
		PackedColorArray([pc, pe, pc, pe]))
	var x0: float = -W * 0.5 + 22.0
	var inner: float = W - 44.0
	# Masthead and its rules
	var mast: String = str(pp["mast"])
	var mw: float = f_big.get_string_size(mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
	ci.draw_string(f_big, Vector2(-mw * 0.5, -H * 0.5 + 46.0), mast, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, ink)
	# the ears: small boxes either side of the masthead (weather on the left, the edition on the right)
	var ear_w: float = (inner - mw) * 0.5 - 14.0
	if ear_w >= 56.0:
		var ears: Array = _ears(int(pp["day"]))
		for ei in range(2):
			var ex: float = x0 if ei == 0 else x0 + inner - ear_w
			ci.draw_rect(Rect2(ex, -H * 0.5 + 20.0, ear_w, 30.0), Color(ink, 0.55 * alpha), false, 1.0)
			ci.draw_string(f_caps, Vector2(ex, -H * 0.5 + 32.0), str(ears[ei][0]), HORIZONTAL_ALIGNMENT_CENTER, ear_w, 8, Color(ink, 0.85 * alpha))
			ci.draw_string(f_caps, Vector2(ex, -H * 0.5 + 44.0), str(ears[ei][1]), HORIZONTAL_ALIGNMENT_CENTER, ear_w, 7, Color(ink, 0.6 * alpha))
	ci.draw_line(Vector2(x0, -H * 0.5 + 58.0), Vector2(x0 + inner, -H * 0.5 + 58.0), ink, 2.0)
	var dline: String = "NO. %s  ·  %s  ·  %s" % [_issue_no(mast, int(pp["day"])), _long_date(int(pp["day"])).to_upper(), EraStyle.get_s("paper_price", "50¢")]
	ci.draw_string(f_caps, Vector2(x0, -H * 0.5 + 72.0), dline, HORIZONTAL_ALIGNMENT_CENTER, inner, 10, Color(ink, 0.85 * alpha))
	ci.draw_line(Vector2(x0, -H * 0.5 + 78.0), Vector2(x0 + inner, -H * 0.5 + 78.0), ink, 1.0)
	# Headline (one or two lines, as big as fits)
	var head: String = str(pp["head"])
	var hs: int = 52
	while hs > 30 and f_big.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, hs).x > inner:
		hs -= 2
	var two: bool = f_big.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, hs).x > inner
	ci.draw_multiline_string(f_big, Vector2(x0, -H * 0.5 + 86.0 + hs * 0.95), head, HORIZONTAL_ALIGNMENT_CENTER, inner, hs, 2, ink)
	var y_body: float = -H * 0.5 + 100.0 + hs * (2.0 if two else 1.0)
	# Photo with a halftone, and its caption
	var ph := Rect2(x0, y_body, inner * 0.46, H * 0.5 - 18.0 - y_body)
	var photo: Texture2D = _news_photo(str(pp.get("photo", "")))
	var caption := _photo_caption(str(pp.get("photo", "")))
	var tid := str(pp.get("tape", ""))
	if tid != "":
		var key := TapeMonitor.film_for(tid) if _old else TapeMonitor.tape_for(tid)
		var thumbnail := "res://assets/tape_thumbs/%s/%s.jpg" % ["film" if _old else "vhs", key]
		if key != "" and ResourceLoader.exists(thumbnail):
			# Canvas draw commands keep a rendering handle only. Keep the source
			# texture alive until the newspaper has actually reached the screen.
			if not _photos.has(thumbnail):
				_photos[thumbnail] = load(thumbnail)
			photo = _photos[thumbnail]
			caption = "ARCHIVE FRAME   /   DAY %d" % int(pp.day)
	if photo != null:
		# a real picture from the outbreak, printed as newsprint halftone (tools/make_news_photos.py), cropped to fit
		var tw0: float = float(photo.get_width())
		var th0: float = float(photo.get_height())
		var src := Rect2(0, 0, tw0, th0)
		if tw0 / th0 > ph.size.x / ph.size.y:
			src.size.x = th0 * ph.size.x / ph.size.y
			src.position.x = (tw0 - src.size.x) * 0.5
		else:
			src.size.y = tw0 * ph.size.y / ph.size.x
			src.position.y = (th0 - src.size.y) * 0.5
		ci.draw_texture_rect_region(photo, ph, src, Color(pc.r, pc.g, pc.b, alpha))
		ci.draw_rect(ph, Color(ink, 0.75 * alpha), false, 1.0)
		ci.draw_string(f_caps, Vector2(ph.position.x, ph.end.y + 11.0), caption, HORIZONTAL_ALIGNMENT_LEFT, ph.size.x, 8, Color(ink, 0.6 * alpha))
	var step: float = 7.0 if photo == null else 1.0e9
	if photo == null:
		ci.draw_rect(ph, Color(0.30 * bright, 0.29 * bright, 0.28 * bright, alpha))
	var yy: float = ph.position.y + step * 0.5
	var k: int = 0
	while yy < ph.end.y - 2.0:
		var xx: float = ph.position.x + step * 0.5 + (step * 0.5 if k % 2 == 1 else 0.0)
		while xx < ph.end.x - 2.0:
			var v: float = 0.5 + 0.5 * sin(xx * 0.045 + float(int(pp["day"])) * 0.3) * cos(yy * 0.06 - xx * 0.01)
			ci.draw_circle(Vector2(xx, yy), 0.6 + 2.4 * v, Color(0.80 * bright, 0.78 * bright, 0.72 * bright, 0.55 * alpha))
			xx += step
		yy += step
		k += 1
	# Sub-head and a column of text lines beside the photo
	var tx: float = ph.end.x + 14.0
	var tw: float = x0 + inner - tx
	# longer stories (patient zero, the last human) get a smaller size and more lines; the column fills in below
	var sub_s: String = str(pp["sub"])
	var sub_fs: int = 14
	var sub_h: float = f_body.get_multiline_string_size(sub_s, HORIZONTAL_ALIGNMENT_LEFT, tw, sub_fs, 7).y
	if sub_h > (H * 0.5 - 34.0) - y_body:
		sub_fs = 12
		sub_h = f_body.get_multiline_string_size(sub_s, HORIZONTAL_ALIGNMENT_LEFT, tw, sub_fs, 7).y
	ci.draw_multiline_string(f_body, Vector2(tx, y_body + 14.0), sub_s, HORIZONTAL_ALIGNMENT_LEFT, tw, sub_fs, 7, Color(ink, 0.9 * alpha))
	var ly: float = maxf(y_body + 40.0, y_body + 12.0 + sub_h)
	var body_s: String = str(pp.get("body", ""))
	# the copy is set as large as the column allows (10 to 12 pt), so a short story fills its page instead of
	# huddling at the top in 9 pt; long copy drops to 9 and runs off the foot, continued inside
	var body_fs: int = 9
	var avail_h: float = H * 0.5 - 22.0 - ly - (30.0 if EraStyle.get_s("paper_footer", "") != "" else 0.0)   # clear of the QR code
	for fs_try in [12, 11, 10]:
		if f_body.get_multiline_string_size(body_s, HORIZONTAL_ALIGNMENT_LEFT, tw, fs_try).y <= avail_h:
			body_fs = fs_try
			break
	var line_h: float = f_body.get_height(body_fs)
	var max_lines: int = int(floor(avail_h / line_h))
	if body_s != "" and max_lines >= 1:
		# justified newsprint copy, cut off at the foot of the page like a story continued inside
		ci.draw_multiline_string(f_body, Vector2(tx, ly + f_body.get_ascent(body_fs)), body_s, HORIZONTAL_ALIGNMENT_FILL, tw, body_fs, max_lines,
			Color(ink, 0.74 * alpha), TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND, TextServer.JUSTIFICATION_WORD_BOUND | TextServer.JUSTIFICATION_KASHIDA | TextServer.JUSTIFICATION_SKIP_LAST_LINE)
	else:
		var n: int = 0
		while ly < H * 0.5 - 20.0 and n < 6:
			var lw: float = tw * (0.62 if n % 5 == 4 else 0.97)
			ci.draw_rect(Rect2(tx, ly, lw, 2.2), Color(ink, 0.28 * alpha))
			ly += 7.0
			n += 1
	# 1919 papers shout EXTRA! across the corner; today's print the website along the foot
	var banner: String = EraStyle.get_s("paper_banner", "")
	if banner != "":
		ci.draw_set_transform(pos + Vector2(W * 0.5 - 40.0, -H * 0.5 + 20.0).rotated(rot) * sc, rot + 0.62, Vector2(sc, sc))
		ci.draw_rect(Rect2(-52, -11, 104, 22), Color(0.72, 0.10, 0.08, 0.92 * alpha))
		ci.draw_string(f_big, Vector2(-52, 7), banner, HORIZONTAL_ALIGNMENT_CENTER, 104, 17, Color(0.98, 0.95, 0.88, alpha))
	var footer: String = EraStyle.get_s("paper_footer", "")
	if footer != "":
		ci.draw_set_transform(pos, rot, Vector2(sc, sc))
		ci.draw_string(f_caps, Vector2(x0, H * 0.5 - 7.0), footer + "  ·  SCAN FOR LIVE UPDATES", HORIZONTAL_ALIGNMENT_RIGHT, inner - 34.0, 9, Color(ink, 0.6 * alpha))
		var qr := Vector2(x0 + inner - 18.0, H * 0.5 - 40.0)
		ci.draw_rect(Rect2(qr - Vector2(4, 4), Vector2(26, 26)), pc)
		for qy in range(5):
			for qx in range(5):
				if (qx * 7 + qy * 3 + qx * qy) % 3 != 0 or (qx == 0 and qy == 0) or (qx == 4 and qy == 0) or (qx == 0 and qy == 4):
					ci.draw_rect(Rect2(qr + Vector2(qx, qy) * 3.6, Vector2(3.4, 3.4)), Color(ink, 0.8 * alpha))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _paint_signoff(ci: Control, sz: Vector2, t: float) -> void:
	var u: float = clampf((t - _tape_end) / SIGN_DUR, 0.0, 1.0)
	var f_big: Font = ThemeFactory.font_display_bold()
	var f_caps: Font = ThemeFactory.font_caps()
	if _old:
		# 1919: the reel runs out. Dark leader, a ruled intertitle card, then black
		var ka: float = smoothstep(0.0, 0.18, u)
		ci.draw_rect(Rect2(Vector2.ZERO, sz), Color(0.03, 0.025, 0.02, ka))
		var ca: float = smoothstep(0.12, 0.32, u) * (1.0 - smoothstep(0.80, 0.95, u))
		var tx: String = "THE END"
		var tw: float = f_big.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 76).x
		var card := Rect2((sz.x - tw) * 0.5 - 70.0, sz.y * 0.5 - 92.0, tw + 140.0, 170.0)
		var ink := Color(0.93, 0.89, 0.80, ca)
		ci.draw_rect(card, Color(ink, 0.9 * ca), false, 2.0)
		ci.draw_rect(card.grow(-7.0), Color(ink, 0.55 * ca), false, 1.0)
		ci.draw_string(f_big, Vector2((sz.x - tw) * 0.5, sz.y * 0.5 + 6.0), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 76, ink)
		var sub_s: String = "NO ONE IS LEFT TO PRINT THE GAZETTE" if st.status == "victory" else "A SLOP GAZETTE NEWSREEL"
		ci.draw_line(Vector2(sz.x * 0.5 - 90.0, sz.y * 0.5 + 26.0), Vector2(sz.x * 0.5 + 90.0, sz.y * 0.5 + 26.0), Color(ink, 0.6 * ca), 1.0)
		ci.draw_string(f_caps, Vector2(0, sz.y * 0.5 + 54.0), sub_s, HORIZONTAL_ALIGNMENT_CENTER, sz.x, 14, Color(ink, 0.85 * ca))
	elif _stream and st.status == "victory":
		# The stream dies: it buffers, then ends with nobody watching
		var ba: float = smoothstep(0.0, 0.12, u)
		ci.draw_rect(Rect2(Vector2.ZERO, sz), Color(0.0, 0.0, 0.0, 0.88 * ba))
		var c := Vector2(sz.x * 0.5, sz.y * 0.5 - 60.0)
		var spin: float = 0.0 if _reduced else t * 5.0
		var sa: float = ba * (1.0 - smoothstep(0.35, 0.5, u))
		ci.draw_arc(c, 26.0, spin, spin + TAU * 0.72, 40, Color(1, 1, 1, 0.85 * sa), 4.0, true)
		ci.draw_string(f_caps, Vector2(0, c.y + 62.0), "RECONNECTING...", HORIZONTAL_ALIGNMENT_CENTER, sz.x, 14, Color(1, 1, 1, 0.7 * sa))
		var ca: float = smoothstep(0.42, 0.55, u) * (1.0 - smoothstep(0.80, 0.95, u))
		var tx: String = "STREAM ENDED"
		var tw: float = f_big.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 60).x
		ci.draw_string(f_big, Vector2((sz.x - tw) * 0.5, sz.y * 0.5), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 60, Color(0.95, 0.95, 0.95, ca))
		ci.draw_string(f_caps, Vector2(0, sz.y * 0.5 + 40.0), "SNN  ·  0 WATCHING", HORIZONTAL_ALIGNMENT_CENTER, sz.x, 14, Color(1, 1, 1, 0.75 * ca))
	elif st.status == "victory":
		# The feed dies: static, a dead-air card, then black
		var na: float = (1.0 - smoothstep(0.55, 0.9, u)) * (0.0 if _reduced else 1.0)
		if na > 0.0 and not _noise.is_empty():
			var tex: ImageTexture = _noise[int(t * 30.0) % _noise.size()]
			ci.draw_texture_rect(tex, Rect2(Vector2.ZERO, sz), false, Color(1, 1, 1, na))
		var ca: float = smoothstep(0.1, 0.3, u) * (1.0 - smoothstep(0.78, 0.95, u))
		var tx: String = "THE END" if _old else "SIGNAL LOST"
		var tw: float = f_big.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x
		ci.draw_rect(Rect2((sz.x - tw) * 0.5 - 28.0, sz.y * 0.5 - 62.0, tw + 56.0, 88.0), Color(0, 0, 0, 0.85 * ca))
		ci.draw_string(f_big, Vector2((sz.x - tw) * 0.5, sz.y * 0.5), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 64, Color(0.95, 0.95, 0.95, ca))
		ci.draw_rect(Rect2((sz.x - 300.0) * 0.5, sz.y * 0.5 + 24.0, 300.0, 26.0), Color(0, 0, 0, 0.85 * ca))
		ci.draw_string(f_caps, Vector2(0, sz.y * 0.5 + 42.0), "THE GAZETTE  ·  NO ONE IS LEFT TO PRINT IT" if _old else "SNN  ·  NO ONE IS BROADCASTING", HORIZONTAL_ALIGNMENT_CENTER, sz.x, 13, Color(1, 1, 1, 0.85 * ca))
	else:
		# Back to regular programming, which there is again
		var ca: float = smoothstep(0.05, 0.25, u) * (1.0 - smoothstep(0.75, 0.95, u))
		var lw: float = f_big.get_string_size(_brand, HORIZONTAL_ALIGNMENT_LEFT, -1, 50).x
		ci.draw_rect(Rect2((sz.x - lw) * 0.5 - 26.0, sz.y * 0.5 - 92.0, lw + 52.0, 64.0), Color(RED, ca))
		ci.draw_string(f_big, Vector2((sz.x - lw) * 0.5, sz.y * 0.5 - 42.0), _brand, HORIZONTAL_ALIGNMENT_LEFT, -1, 50, Color(1, 1, 1, ca))
		var bye: String = "THE END  ·  NOW, ON WITH THE PICTURE" if _old else ("THANKS FOR WATCHING  ·  BACK TO YOUR FEED" if _stream else "WE NOW RETURN YOU TO YOUR REGULAR PROGRAMMING")
		ci.draw_string(f_caps, Vector2(0, sz.y * 0.5 + 10.0), bye, HORIZONTAL_ALIGNMENT_CENTER, sz.x, 18, Color(0.95, 0.94, 0.90, ca))
	ci.draw_rect(Rect2(Vector2.ZERO, sz), Color(0, 0, 0, smoothstep(0.82, 1.0, u)))
