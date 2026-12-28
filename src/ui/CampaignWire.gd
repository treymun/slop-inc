extends Node

## Dispatches campaign sounds, reports and the archive’s historical inserts.
## A news item must have a public source. Private mail and an empty place
## on the schedule are never substituted for something somebody said.
const Record:=preload("res://src/sim/CampaignRecord.gd")
signal headline(entry: Dictionary)
signal warning(title: String, body: String, accent: Color)
signal pause_requested
signal finished
signal flash(accent: Color)
signal disrupt
signal order_changed
var engine: SimEngine
var sim_data: SimData
var map_view: WorldMapView
var _event_tapes: EventTapeFeed
var _last_arrival_id:=""
var _campaign_ended_handled:=false
var _dead_frac_seen:=0.
var _horde_sfx_ms:=-100000
var _history:=[]
var _history_loaded:=false
var _history_day:=-1
var _history_hold_ms:=0
const HISTORY_HOLD_MS:=9000
var current: Dictionary
var _delayed: Dictionary
var _changed:=false
var _until:=0
var _contact_tick:=-100


func bind(sim: SimEngine, view: WorldMapView, tapes: EventTapeFeed) -> void:
	engine=sim
	sim_data=engine.data
	map_view=view
	_event_tapes=tapes
	var st:=sim.state
	tapes.st=st
	_dead_frac_seen=st.global_collapsed/maxf(1.,st.total_pop)
	for i in range(st.event_log.size()-1,-1,-1):
		var entry: Dictionary=st.event_log[i]
		if public_copy(entry):
			announce(entry,true)
			break


static func public_copy(entry:Dictionary) -> bool:
	return not entry.is_empty() and entry.get("visibility","public")=="public" and not (entry.get("kind","")=="outcome" and entry.get("title","")=="GAME OVER")


func announce(entry:Dictionary, force:=false) -> void:
	var kind:=str(entry.get("kind",""))
	if not public_copy(entry):return
	var low:=kind in ["ambient","world_event","economy","advert","letter","world"]
	var now:=Time.get_ticks_msec()
	if not force and low and now<maxi(_history_hold_ms,_until):
		_delayed=entry
		return
	_until=now+(4150 if not low else 2500)
	if kind=="civic": _until=now+5800
	current=entry
	_delayed={}
	_changed=true


func publish() -> void:
	if not _delayed.is_empty() and Time.get_ticks_msec()>=maxi(_history_hold_ms,_until):
		announce(_delayed)
	if _changed:
		_changed=false
		headline.emit(current)


func roll() -> void:
	_check_death_tapes()
	_check_history_tapes()


func _trigger_breaking_flash(c:Color) -> void:
	if not GameState.settings.get("reduce_flashing",false):
		flash.emit(c)


func feed(events: Array) -> void:
	for ev in events:
		var etype: String = str(ev.get("type", ""))
		match etype:
			"case_delivery":
				if engine.state.tick>_contact_tick+18:
					_contact_tick=engine.state.tick
					AudioManager.play_sfx("private_post")
				order_changed.emit()
			"civic_offer","civic_change":
				order_changed.emit()
			"arrival":
				_last_arrival_id = str(ev["to_id"])
				var euv_arr: Array = ev.get("entry_uv", [])
				var euv: Vector2 = Vector2(float(euv_arr[0]), float(euv_arr[1])) if euv_arr.size() >= 2 else Vector2(-1.0, -1.0)
				map_view.trigger_arrival_fx(str(ev["to_id"]), str(ev["mode"]), str(ev.get("from_id", "")), euv)
				if bool(ev.get("first_time", false)): AudioManager.play_sfx("arrival_ping")
				# the dead arrive with a sound of their own (one at a time: a busy endgame lands dozens)
				if str(ev["mode"]) == "horde" and Time.get_ticks_msec() - _horde_sfx_ms > 5000:
					_horde_sfx_ms = Time.get_ticks_msec()
					AudioManager.play_sfx("ghost_ship" if bool(ev.get("by_sea", false)) else "horde_moan", 0.06)
			"mutated":
				AudioManager.play_sfx("mutation_shift")
				warning.emit("MUTATION", "%s mutated and gained %s." % [engine.state.strain_name, str(ev["name"])], ThemeFactory.COL_VIOLET)
				if bool(GameState.settings.get("auto_pause_mutations", false)): pause_requested.emit()
			"news":
				var entry_n: Dictionary = ev.get("entry", {})
				if not public_copy(entry_n): continue
				GameState.note_news(engine.state, entry_n)
				announce(entry_n)
				var title_n: String = str(entry_n.get("title", ""))
				var rid_n: String = str(entry_n.get("region_id", ""))
				if entry_n.get("story_kind","") in ["evidence","reward"]:
					warning.emit(title_n, str(entry_n.get("text", "")), ThemeFactory.COL_AMBER)
				if title_n == "SPREAD ALERT": AudioManager.play_voice("first_international")
				elif title_n == "GLOBAL ANARCHY": AudioManager.play_voice("global_anarchy")
				_event_tape_for_news(title_n, rid_n, entry_n)
				if title_n == "NAMED BY THE PRESS":
					warning.emit(EraStyle.title(title_n), EraStyle.voice(str(entry_n.get("text", ""))), ThemeFactory.COL_AMBER)
				# Cinematic moments for the turning points
				if title_n in ["SPREAD ALERT", "NATION COLLAPSED", "NATIONS COLLAPSING", "GLOBAL ANARCHY", "NO SAFE HARBOURS"]:
					_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
				elif title_n == "LOCKDOWN":
					_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				if title_n in ["NATION COLLAPSED", "NATIONS COLLAPSING"]:
					AudioManager.play_sfx("nation_fallen", 0.03)
				if title_n == "NATION COLLAPSED" and rid_n != "" and sim_data.region_by_id.has(rid_n) and int(sim_data.region_by_id[rid_n]["label_tier"]) == 1:
					map_view.play_cinematic(rid_n, "%s HAS FALLEN" % str(sim_data.region_by_id[rid_n]["name"]).to_upper(), "Its government, hospitals and labs have stopped working", ThemeFactory.COL_CRIMSON)
				elif title_n == "NO SAFE HARBOURS" and _last_arrival_id != "":
					map_view.play_cinematic(_last_arrival_id, "EVERY COUNTRY INFECTED", "%s has reached the last nation on Earth" % engine.state.strain_name, ThemeFactory.COL_CRIMSON)
			"combo_unlocked":
				AudioManager.play_sfx("evolve_purchase")
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				warning.emit("SYMPTOM COMBO", "%s  ·  %s" % [str(ev["name"]), str(ev["desc"])], ThemeFactory.COL_AMBER)
			"research_rollback":
				if map_view != null:
					map_view.trigger_cure_disrupt_fx()
				disrupt.emit()
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
			"ability_used":
				var aid: String = str(ev.get("id", ""))
				if map_view != null:
					map_view.trigger_ability_fx(aid)
				var ab_col: Color = ThemeFactory.COL_AMBER
				if aid == "stabilize_drift" or aid == "puppet_hosts":
					ab_col = ThemeFactory.COL_VIOLET
				elif aid == "dormancy":
					ab_col = Color(0.48, 0.78, 1.0)
				elif aid == "spore_volley":
					ab_col = ThemeFactory.COL_EMERALD
				_trigger_breaking_flash(ab_col)
				if aid == "stabilize_drift" and not engine.state.research_deployed and engine.state.research_progress > 0.0:
					if map_view != null:
						map_view.trigger_cure_disrupt_fx()
					disrupt.emit()
			"world_event":
				# Reported cleanly in top news ticker without cluttering the map with popups!
				pass
			"discovered":
				var hot_id: String = _most_infected_region()
				if hot_id != "":
					map_view.play_cinematic(hot_id, "%s IDENTIFIED" % engine.state.strain_name.to_upper(), EraStyle.get_s("discover_cine", "Doctors in %s have named the disease. The world is watching.") % sim_data.news_name(hot_id), ThemeFactory.COL_AMBER)
				AudioManager.play_sfx("alert_alarm")
				AudioManager.play_voice("discovered")
				_trigger_breaking_flash(ThemeFactory.COL_AMBER)
				_event_tapes.trigger("ev_discovered", "Disease named" if EraStyle.is_1919() else "New disease identified")
				warning.emit("DISEASE DISCOVERED", EraStyle.get_s("discover_toast", "Scientists have identified %s.") % engine.state.strain_name, ThemeFactory.COL_CRIMSON_HOT)
				if bool(GameState.settings.get("auto_pause_alerts", false)): pause_requested.emit()
			"research_started":
				AudioManager.play_voice("research_started")
				_trigger_breaking_flash(ThemeFactory.COL_CYAN)
				_event_tapes.trigger("ev_research", "The hunt for a serum" if EraStyle.is_1919() else "The race for a Cure")
				# Top news ticker announces Cure mobilization cleanly; avoid double popup right after Discovery
			"research_milestone":
				var pct: int = int(ev.get("percent", 0))
				if pct == 50 or pct == 90:
					AudioManager.play_sfx("alert_alarm")
					_trigger_breaking_flash(ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON_HOT)
					var c_body: String = EraStyle.get_s("cure_half_toast", "The Cure is half finished.") if pct == 50 else EraStyle.get_s("cure_late_toast", "The Cure is %d%% done. Time is running out.") % pct
					warning.emit(EraStyle.get_s("cure_toast_title", "CURE %d%%") % pct, c_body, ThemeFactory.COL_CYAN if pct < 90 else ThemeFactory.COL_CRIMSON_HOT)
				if pct == 50: AudioManager.play_voice("cure_50")
				elif pct == 90: AudioManager.play_voice("cure_90")
				elif pct == 100: AudioManager.play_voice("cure_released")
				if pct == 100:
					AudioManager.play_music("endgame_crisis")
					_trigger_breaking_flash(ThemeFactory.COL_CYAN)
					var lab_id_fx: String = _top_lab_region()
					if map_view != null:
						map_view.trigger_cure_release_fx(lab_id_fx)
				if pct == 100: _event_tapes.trigger("ev_cure", "The serum is ready" if EraStyle.is_1919() else "The Cure is out")
				if pct == 50: _event_tapes.trigger("ev_cure_half", "The serum is half made" if EraStyle.is_1919() else "The Cure is half done")
				if pct == 100:
					var lab_id: String = _top_lab_region()
					if lab_id != "":
						map_view.play_cinematic(lab_id, "THE SERUM IS READY" if EraStyle.is_1919() else "THE CURE IS OUT", "Doses are leaving labs in %s for every country" % sim_data.news_name(lab_id), ThemeFactory.COL_CYAN)
			"milestone_reward":
				AudioManager.play_sfx("collect_mp")
			"campaign_ended":
				if not _campaign_ended_handled:
					_campaign_ended_handled = true
					finished.emit()


## News headlines that have a found tape (EventTapeFeed plays each once a campaign).
func _event_tape_for_news(title_n: String, rid_n: String, report: Dictionary) -> void:
	var old: bool = EraStyle.is_1919()
	var place: String = sim_data.news_name(rid_n) if rid_n != "" and sim_data.region_by_id.has(rid_n) else ""
	match title_n:
		"SPREAD ALERT":
			_event_tapes.trigger("ev_spread", ("First case abroad  ·  " + place) if place != "" else "First case abroad", report)
		"LOCKDOWN":
			_event_tapes.trigger("ev_lockdown", ((place + " in quarantine") if old else (place + " shuts its borders")) if place != "" else "Borders closing", report)
		"ANARCHY", "GLOBAL ANARCHY":
			_event_tapes.trigger("ev_anarchy", ("Order breaks down  ·  " + place) if (place != "" and title_n == "ANARCHY") else "Order breaks down", report)
		"NATION COLLAPSED", "NATIONS COLLAPSING":
			_event_tapes.trigger("ev_collapse", (place + " has fallen") if place != "" else "Nations are falling", report)
		"WORLD MOBILISED":
			_event_tapes.trigger("ev_hospitals", "The sick fill the halls" if old else "Hospitals overwhelmed", report)
		"NO SAFE HARBOURS":
			_event_tapes.trigger("ev_all_infected", "Every nation has cases" if old else "Every country infected", report)


## The dead pile up: overflowing hospitals at 1% of the world dead, mass graves at a tenth.
func _check_death_tapes() -> void:
	var st: SimState = engine.state
	var frac: float = st.global_collapsed / maxf(1.0, st.total_pop)
	if frac <= _dead_frac_seen:
		return
	if frac > 0.0 and _dead_frac_seen <= 0.0:
		_event_tapes.trigger("ev_first_death", "The first death")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.01 and _dead_frac_seen < 0.01:
		_event_tapes.trigger("ev_hospitals", "The sick fill the halls" if EraStyle.is_1919() else "Hospitals overwhelmed")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.10 and _dead_frac_seen < 0.10:
		_event_tapes.trigger("ev_graves", "A tenth of mankind is dead" if EraStyle.is_1919() else "A tenth of the world is dead")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	if frac >= 0.50 and _dead_frac_seen < 0.50:
		_event_tapes.trigger("ev_half_dead", "Half of mankind is dead" if EraStyle.is_1919() else "Half the world is dead")
		_trigger_breaking_flash(ThemeFactory.COL_CRIMSON_HOT)
	_dead_frac_seen = frac



## Real events of the era on their dates (the treaty at Versailles, the Suez Canal blocked, the World Cup): the
## headline goes up in the news ticker and the event's tape plays. Checked once a game day; dates already behind
## the calendar when a campaign starts (or more than a few days behind when a save resumes) never play.
func _check_history_tapes() -> void:
	var st: SimState = engine.state
	var day: int = st.get_day()
	if day == _history_day:
		return
	_history_day = day
	if not _history_loaded:
		_history_loaded = true
		var path: String = "res://data/events/history_tapes.json"
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		if typeof(parsed) == TYPE_DICTIONARY:
			var tapes: Dictionary = (parsed as Dictionary).get("tapes", {})
			for id in tapes.keys():
				var e: Dictionary = tapes[id]
				var p: PackedStringArray = str(e.get("date", "")).split("-")
				if p.size() == 3:
					_history.append({"id": str(id), "year": int(p[0]), "month": int(p[1]), "day": int(p[2]),
						"dn": EventTapeFeed.day_number(int(p[0]), int(p[1]), int(p[2])),
						"title": str(e.get("title", "NEWS")), "text": str(e.get("text", "")), "headline": str(e.get("headline", ""))})
	if _history.is_empty():
		return
	var bal: Dictionary = sim_data.balance
	var sy: int = st.start_year if st.start_year > 0 else int(bal.get("start_year", 2028))
	var start_dn: int = EventTapeFeed.day_number(sy, int(bal.get("start_month", 3)), int(bal.get("start_day", 14)))
	var cur: int = start_dn + day
	var shift_y: int = maxi(0, sy - 2026) if st.era_id == "modern" else 0
	for h in _history:
		var hy: int = int(h.get("year", 0))
		if st.era_id == "e1919" and hy >= 1930:
			continue
		elif st.era_id == "e2019" and (hy < 2019 or hy >= 2026):
			continue
		elif st.era_id == "modern" and hy < 2026:
			continue
		var dn: int = int(h["dn"]) if shift_y == 0 else EventTapeFeed.day_number(hy + shift_y, int(h["month"]), int(h["day"]))
		if dn <= start_dn or dn > cur or cur - dn > 3:
			continue
		var seen: Dictionary = st.flavor.get("history_seen", {})
		if seen.has(h["id"]):
			continue
		seen[h["id"]] = day
		st.flavor["history_seen"] = seen
		var ref:={"day":day,"tick":st.tick,"kind":"world","title":h.title,"text":h.text,"tape":h.id,"stamp":st.get_date_string(bal),
			"source_id":"Calendar","event_key":"calendar/"+str(h.id)}
		var id:=Record.append(st,ref)
		var entry:=Record.get_event(st,id)
		if entry.is_empty():continue
		GameState.note_news(st,entry)
		announce(entry,true)
		_history_hold_ms = Time.get_ticks_msec() + HISTORY_HOLD_MS
		_event_tapes.trigger(str(h["id"]),str(h["headline"]),entry)


func _top_lab_region() -> String:
	var best: String = ""
	var best_v: float = -1.0
	for rid in engine.state.regions.keys():
		var v: float = float(engine.state.regions[rid].get("research_output", 0.0))
		if v > best_v:
			best_v = v
			best = str(rid)
	return best


func _most_infected_region() -> String:
	var best: String = ""
	var best_v: float = 0.0
	for rid in engine.state.regions.keys():
		var v: float = float(engine.state.regions[rid]["active"])
		if v > best_v:
			best_v = v
			best = str(rid)
	return best

