extends SceneTree

## godot --headless --path . --script tests/test_live_channel.gd
## The player runs against synthetic news items. Tape lookups and the player
## are real. Mark fixture clips in memory to avoid saving to the user's profile.
const LEAD := {"tick": 12, "day": 2, "title": "The midnight train", "kind": "world", "region_id": "deu",
	"text": "Another train leaves Berlin at exactly midnight. The station clock stopped last Tuesday.",
	"tape": "ev_research"}
const FLASH := {"tick": 34, "day": 5, "title": "Station doors close", "kind": "alert",
	"text": "The last train has left. Our correspondent files this report from an empty platform.",
	"tape": "ev_lockdown"}
const LETTER := {"tick": 37, "day": 6, "title": "Postmarked Berlin", "kind": "letter",
	"text": "I left a postcard at the ticket office. Did you ever find it?", "region_id": "deu", "thread": "Mara"}
var _failed := false
var _closed := 0


func _initialize() -> void:
	_run.call_deferred()


func _check(ok: bool, message: String) -> void:
	if not ok:
		_failed = true
		push_error(message)


func _press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	Input.parse_input_event(event)
	await process_frame
	var release := InputEventKey.new()
	release.keycode = key
	Input.parse_input_event(release)
	await process_frame


func _run() -> void:
	var gs = root.get_node("GameState")
	gs.settings["reduced_motion"] = true
	gs.settings["reduce_flashing"] = true
	gs.settings["master_volume"] = 0.0
	gs.settings["announcer"] = true
	root.content_scale_factor = 1.30
	# With a graphical driver the real voice bus is available. The same test also
	# runs in CI without a device and checks routing against the recorded lines.
	var has_audio := DisplayServer.get_name() != "headless"
	gs.career["tapes_seen"] = {}
	gs.career["tape_dates"] = {}
	for prefix in ["film:", "tape:"]:
		for key in ["ev_research", "ev_lockdown"]:
			gs.career.tapes_seen[prefix + key] = true
			gs.career.tape_dates[prefix + key] = "MAY 21, 2019"
	var tv = load("res://src/ui/LiveChannel.gd").new()
	root.add_child(tv)
	tv.closed.connect(func(): _closed += 1)
	var sd := SimData.get_shared()
	var st := SimState.new()
	st.tick = 48
	for era in ["e1919", "e2019", "modern"]:
		sd.apply_era(era)
		st.era_id = era
		st.start_year = sd.era_start_year(era)
		st.event_log = [LEAD, FLASH, LETTER, {"day": 51, "tick": 306, "title": "Future news", "kind": "alert"}]
		st.flavor = {"footage": {"ev_lockdown": FLASH}}
		var original := st.to_dict().duplicate(true)
		tv.open_channel(st, LEAD)
		await process_frame
		_check(tv.visible and tv._monitor.visible and tv._monitor._vp.stream != null, "Play a real %s clip" % era)
		_check(tv._stage._locator._placed and not tv._stage._locator._caption.is_empty(), "Locate a public dispatch")
		_check(tv._lineup.size() == 4 and tv._lineup[0].title == LEAD.title, "Open selected item and suppress duplicate and future news")
		_check(tv._lineup[1].interrupt and tv._lineup[2].returning, "Alert breaks into the programme then resumes")
		_check(tv._lineup[1].title == FLASH.title and tv._lineup[2].title == LEAD.title, "Actual campaign headlines")
		_check(str(st.start_year) in tv._lineup[0].stamp and tv._stage.era == era, "Campaign year")
		_check((tv._lineup[0].chat.size() == 3) == (era == "modern"), "Only livestreams have chat")
		var presenter = tv._presenter.get_script()
		_check(presenter.clip_for(era, tv._lineup[0]) == "desk_%s_intro" % era, "Match station recording to lead caption")
		_check(presenter.clip_for(era, tv._lineup[1]).is_empty(), "An urgent interruption cannot play the station intro")
		_check(presenter.clip_for(era, tv._lineup[2]) == "desk_%s_return" % era, "Match returning presenter")
		if has_audio:
			_check(tv._presenter.playing and tv._presenter.stream.get_length() <= tv._lineup[0].cues[0].duration, "Spoken lead fits its caption")
		tv._toggle_play()
		for i in 4:
			await process_frame
		if has_audio:
			_check(tv._presenter.stream_paused, "Voice stays paused over multiple frames")
		_check(not tv._large and not tv._sheet.visible and tv._window.visible, "Start with a normal, uncovered film")
		var pos:float=tv._elapsed
		await _press(KEY_G)
		_check(tv._sheet.visible and tv._paused and tv._monitor._vp.paused,"Programme guide holds both clocks")
		await _press(KEY_PAGEUP)
		_check(tv._sheet._day==7 and tv._guide.tick==48,"Browsing the prior day does not change the station")
		await _press(KEY_ESCAPE)
		_check(not tv._sheet.visible and tv._paused and tv._elapsed==pos,"Guide preserves a viewer pause")
		await _press(KEY_F)
		_check(tv._large and not tv._studio.visible and tv._window.visible, "Enlarge the complete film without its portrait insert")
		tv._toggle_play()
		await _press(KEY_G)
		var held:float=tv._elapsed
		await process_frame
		_check(tv._elapsed==held,"Programme time suspended while browsing")
		await _press(KEY_G)
		_check(not tv._paused and not tv._sheet.visible, "Guide returns to a playing report")
		await _press(KEY_BRACKETLEFT)
		_check(tv._guide.tick==47 and tv._large and tv._scheduled,"Previous edition retains magnification")
		for clip in tv._lineup:
			_check(clip.published_tick<=47,"No future filing in an older edition")
		await _press(KEY_HOME)
		_check(tv._guide.tick==48 and tv._scheduled and tv._large,"Home follows the active edition")
		tv.dismiss()
		_check(not tv._sheet.visible and tv._library==null and tv._still._job==-1,"Release the guide, library and street worker")
		tv.open_channel(st,LEAD)
		_check(not tv._large and tv._studio.visible and tv._buttons.guide.visible, "Reopening clears the enlarged view")
		tv._toggle_play()
		var frozen: float = tv._elapsed
		tv._process(5.0)
		_check(tv._monitor._vp.paused and tv._elapsed == frozen, "Pause both footage and captions")
		tv._toggle_play()
		if has_audio:
			_check(tv._presenter.playing, "Voice resumes with original footage")
		var first_player: VideoStreamPlayer = tv._monitor._vp
		tv._process(tv._duration + 0.05)
		_check(tv._index == 1 and not tv._paused, "Autoplay advances to the flash")
		_check(not tv._stage._locator._placed and tv._stage._locator._caption.is_empty(), "An unlocated report clears the previous chart")
		_check(tv._monitor._vp != first_player and first_player.paused, "Flash holds the first reel")
		_check(presenter.cue_at(era, tv._lineup[1], 0) == "desk_%s_flash" % era, "A flash receives its own bulletin")
		if has_audio:
			_check(tv._presenter.current == "desk_%s_flash" % era and tv._presenter.playing, "Previous presenter hands over to the correct duty editor")
		tv._toggle_auto()
		tv._process(tv._duration + 0.05)
		_check(tv._ended and tv._paused and tv._index == 1, "Auto off holds the end frame")
		tv._toggle_auto()
		_check(tv._index == 2 and not tv._paused, "Auto resumes the interrupted story")
		_check(tv._monitor._vp == first_player and not first_player.paused, "Resume at the held frame")
		if has_audio:
			_check(tv._presenter.playing, "Presenter returns after a flash")
		tv._next()
		_check(tv._still.visible and not tv._monitor.visible, "No invented footage for a letter")
		tv._process(tv._duration + 0.05)
		_check(tv._ended and tv._index == 3, "Programme ends without looping emergencies")
		tv._toggle_play()
		_check(tv._index == 0, "Replay begins with selected report")
		tv._next()
		tv._previous()
		_check(tv._index == 0 and tv._monitor.visible, "Previous story restores media")
		tv.dismiss()
		_check(not tv.visible and not tv._monitor._vp.is_playing(), "Close stops playback")
		_check(not tv._presenter.playing, "Close stops presenter")
		tv.open_channel(st, LETTER)
		tv._next()
		await process_frame
		_check(presenter.clip_for(era, tv._lineup[1]) == "desk_%s_rewind" % era, "Dated retrospective gets the rewind recording")
		if has_audio:
			_check(tv._presenter.playing, "Earlier edition plays the correct presenter")
		tv.dismiss()
		_check(st.to_dict() == original, "Airing reports cannot modify the world")
	_check(_closed == 9, "Return to the desk exactly once per visit")
	st.event_log.clear()
	st.flavor = {}
	tv.open_channel(st)
	_check(tv._lineup.size() == 1 and tv._lineup[0].kind == "desk" and not tv._lineup[0].urgent, "Empty journal never invents alerts")
	tv.dismiss()
	var repeated := LETTER.duplicate()
	var second := LETTER.duplicate()
	repeated.id = "letter_a"
	second.id = "letter_b"
	st.flavor = {"story": {"history": [repeated, second]}}
	tv.open_channel(st, second)
	_check(tv._lineup.size() == 2 and tv._lineup[0].id.ends_with("letter_b"), "Repeated titles preserve the selected custom dispatch")
	tv.dismiss()
	var wire := LETTER.duplicate()
	wire.title = "MARA"
	wire.tag = "story"
	wire.story_kind = "letter"
	st.flavor.story.history = [repeated]
	tv.open_channel(st, wire)
	_check(tv._lineup.size() == 1 and tv._lineup[0].title == LETTER.title, "Restore an abbreviated ticker story without duplicating it")
	tv.dismiss()
	tv.queue_free()
	await process_frame
	var desk = load("res://src/ui/BulletinDesk.gd").new()
	root.add_child(desk)
	var raw := LEAD.duplicate()
	raw.erase("tape")
	st.event_log = [raw, FLASH, LETTER]
	st.flavor = {"footage": {"ev_research": LEAD, "ev_lockdown": FLASH}}
	desk.open_report(st, raw)
	_check(desk._reader_index==0 and desk._library._loading.is_empty(),"Paper opens before either portrait upload")
	desk.dismiss()
	_check(desk._library.era=="" and desk._library._loading.is_empty(),"Early close cancels portrait staging")
	desk.open_report(st, raw)
	# Advance the reader as if the map had stalled. Its loading budget
	# cannot dispatch both presenters on the first expensive frame.
	for frame in 7: desk._process(.24)
	_check(desk._reader_index==1 and desk._library._loading.size()==1, "Stage one presenter at a time")
	desk.dismiss()
	_check(desk._library.era=="" and desk._library._loading.is_empty(),"Release the incomplete cast")
	desk.open_report(st, raw)
	await process_frame
	desk._monitor.seek_transport(1.61,true)
	desk._frozen=true
	var previous_stream:VideoStream=desk._monitor._vp.stream
	var hold:float=desk._monitor.transport_time()
	await _press(KEY_W)
	_check(desk.visible and desk._channel.visible and not desk._frame.visible, "W opens the channel over the desk")
	_check(desk._channel._monitor.visible and not desk._monitor.visible, "Original wire resolves its separately filed film")
	await _press(KEY_C)
	_check(not desk._channel._cc, "Speaker captions toggle")
	await _press(KEY_SPACE)
	_check(desk._channel._paused, "Space pauses")
	await _press(KEY_RIGHT)
	_check(desk._channel._index == 1 and desk._current == 0, "Skip only affects the channel")
	await _press(KEY_ESCAPE)
	_check(desk.visible and desk._frame.visible and not desk._channel.visible, "Escape returns to the same article")
	_check(hold>1. and desk._monitor._vp.stream==previous_stream and desk._monitor._vp.paused and desk._monitor.transport_time()==hold,"Return to the exact held frame")
	_check(not desk._channel._spare._vp.is_playing(), "Closing during a flash stops the held frame")
	await _press(KEY_ESCAPE)
	_check(not desk.visible, "Second Escape leaves the desk")
	# Never admit a caller's private or not-yet-received item into an edition.
	var old=LETTER.duplicate()
	var newer=LETTER.duplicate()
	old.event_id=71
	old.title="Night train"
	newer.event_id=72
	newer.title="Revised timetable"
	newer.kind="correction"
	newer.corrects=71
	newer.tick=44
	newer.day=7
	var withheld=LETTER.duplicate()
	withheld.visibility="private"
	withheld.title="Private key"
	var future=LETTER.duplicate()
	future.tick=61
	future.title="Tomorrow"
	st.event_log=[raw,old,newer,withheld,future]
	st.flavor={}
	var journal:=st.to_dict().duplicate(true)
	desk.open_report(st,withheld)
	_check(desk._all.size()==3 and desk._file.headline==newer.title, "Only public stories can appear on the desk")
	_check(desk._buttons.compare.visible and desk._comparison.item.title==old.title,"Correction links the earlier copy")
	await _press(KEY_R)
	_check(desk._file.headline==old.title and not desk._buttons.history.disabled,"Read original filed text")
	await _press(KEY_BACKSPACE)
	_check(desk._file.headline==newer.title,"Back restores correction")
	await _press(KEY_2)
	_check(desk._current==-1 and not desk._monitor.visible and desk._watch.disabled,"Empty film section")
	await _press(KEY_3)
	_check(desk._rows.size()==1 and desk._selected().event_id==71,"Correspondence section")
	await _press(KEY_4)
	_check(desk._rows.size()==1 and desk._selected().event_id==72,"Update section")
	await _press(KEY_5)
	_check(desk._rows.size()==3,"Regional edition")
	await _press(KEY_T)
	_check(desk._channel._scheduled and desk._channel._sheet.visible and desk._channel._paused, "Desk schedule opens on guide")
	await _press(KEY_ESCAPE)
	await _press(KEY_ESCAPE)
	_check(desk._frame.visible and desk._current==2 and desk._filter_by=="local","Return from programme preserves selection")
	desk.dismiss()
	_check(desk._library.era=="" and desk._street._job==-1,"Desk releases cast and street")
	_check(st.to_dict()==journal,"Comparisons and browsing cannot mutate the journal")
	desk.queue_free()
	await process_frame
	if not _failed:
		print("Live channel checks passed.")
		# Exercise the same mixer drain as a player leaving during a flash.
		if has_audio:
			gs._exit.request()
			return
	quit(1 if _failed else 0)
