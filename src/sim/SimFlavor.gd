class_name SimFlavor
extends RefCounted

## News flavour for a campaign: who caught it first, the name the press gives it, a health official
## who escalates from denial to resignation, the scientist leading the Cure, dry jokes that react to the
## situation, period adverts, letters from ordinary people, border closures in character, crowd events,
## the last human alive, the titles earned at the end and a history-book epilogue.
##
## Determinism: nothing here draws from the simulation RNG (SimEngine.rng). Every choice is a hash of
## the campaign seed and a salt (tick, region, key), so balance and save/resume runs don't move. The one
## exception that touches gameplay is the crowd world event (see crowd_event), which SimEngine offers as
## one more candidate in its own world-event draw.
## Text lives in data/events/flavor_text.json (SimData.flavor). State lives in SimState.flavor and
## SimState.press_name, so it survives save/load.

const VERSION: int = 2
const Stories = preload("res://src/sim/StoryCampaign.gd")
const Cases = preload("res://src/sim/CaseCatalogue.gd")
const Wire = preload("res://src/sim/CivicWire.gd")
const QUIET_TICKS: int = 6        # at least a day between flavour lines
const JOKE_GAP_TICKS: int = 48    # eight days between situational jokes
const SWAP_PCT: int = 45          # share of later headlines that use the press nickname instead of the strain name
const AD_GAP_DAYS: int = 40       # at least this long between adverts
const AD_DAILY_PCT: int = 6       # then this chance a day (so roughly one every 55 days)
const LETTER_MIN_DAYS: int = 25   # a letter every 25-35 days once the disease is known
const LETTER_SPREAD_DAYS: int = 11
const BORDER_PCT: int = 40        # share of characterful countries whose closure headline is in character
const SCI_STAGES: Array = ["started", "q25", "q50", "q75", "ready"]
const SCI_AT: Array = [0.0, 25.0, 50.0, 75.0, 100.0]


# --------------------------------------------------------------------------------------------- picking

## FNV-1a hash of "<seed>|<salt>". Stable across runs and platforms; never touches SimEngine.rng.
static func roll(st: SimState, salt: String) -> int:
	var h: int = 2166136261
	for b in ("%d|%s" % [st.initial_seed, salt]).to_utf8_buffer():
		h = ((h ^ b) * 16777619) & 0xFFFFFFFF
	return h


static func pick(arr: Array, st: SimState, salt: String) -> String:
	if arr.is_empty():
		return ""
	return str(arr[roll(st, salt) % arr.size()])


static func _old(d: SimData) -> bool:
	return float(d.era.get("old_world", 0.0)) > 0.5


## Lines for the current era from {"e1919": [...], "e2019": [...], "modern": [...], "now": [...], "any": [...]}:
## the era's own, else "now" (2019 and today), else "any".
static func era_lines(block: Variant, d: SimData) -> Array:
	return _lines_for(block, d.era_id)


## The same for a named era (the epilogue reads the era the campaign was played in).
static func _lines_for(block: Variant, eid: String) -> Array:
	if typeof(block) != TYPE_DICTIONARY:
		return []
	var b: Dictionary = block
	if b.has(eid):
		return b[eid]
	if eid != "e1919" and b.has("now"):
		return b["now"]
	return b.get("any", [])


## True if `arr` holds the integer `v` (saved arrays come back from JSON as floats).
static func _has_int(arr: Array, v: int) -> bool:
	for x in arr:
		if int(x) == v:
			return true
	return false


static func _cap(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1) if s.length() > 0 else s


static func fill(t: String, vars: Dictionary) -> String:
	for k in vars.keys():
		t = t.replace("{" + str(k) + "}", str(vars[k]))
	return t


## [city, adjective] for a region in the current era ("Lisbon", "Portuguese"; 1919: "Petrograd", "Russian").
static func place(d: SimData, rid: String) -> Array:
	if _old(d):
		var p19: Dictionary = d.flavor.get("places_1919", {})
		if p19.has(rid):
			return p19[rid]
	var p: Dictionary = d.flavor.get("places", {})
	if p.has(rid):
		return p[rid]
	var nm: String = str(d.region_by_id.get(rid, {}).get("name", rid))
	return [nm, nm]


## Region traits for picking lines: climate (polar / arid / tropical), island or coast, rich or poor
## (GDP per head against this era's world average).
static func region_traits(d: SimData, rid: String) -> Array:
	var r: Dictionary = d.region_by_id.get(rid, {})
	var out: Array = []
	if r.is_empty():
		return out
	var clim: String = str(r.get("climate", ""))
	if clim in ["polar", "arid", "tropical"]:
		out.append(clim)
	if bool(r.get("is_island", false)):
		out.append("island")
	elif bool(r.get("has_sea_hub", false)):
		out.append("coast")
	var tot_g: float = 0.0
	var tot_p: float = 0.0
	for rr in d.regions:
		tot_g += float(rr.get("gdp_usd", 0.0))
		tot_p += float(rr.get("synthetic_pop", 0.0))
	var pop: float = float(r.get("synthetic_pop", 0.0))
	if tot_g > 0.0 and tot_p > 0.0 and pop > 0.0:
		var pc: float = float(r.get("gdp_usd", 0.0)) / pop
		var avg: float = tot_g / tot_p
		if pc >= avg * 2.0:
			out.append("rich")
		elif pc <= avg * 0.4:
			out.append("poor")
	return out


static func _vars(e: SimEngine, rid: String) -> Dictionary:
	var st: SimState = e.state
	var nm: String = e.data.news_name(rid)
	var press: String = st.press_name if st.press_name != "" else st.strain_name
	return {"strain": st.strain_name, "country": nm, "Country": _cap(nm), "city": str(place(e.data, rid)[0]),
		"press": press, "Press": _cap(press)}


# ------------------------------------------------------------------------------------------ lifecycle

## New campaign: fresh flavour state and the patient-zero story, the campaign's first news item.
static func open_campaign(e: SimEngine, story_id: String = "") -> void:
	var st: SimState = e.state
	st.press_name = ""
	st.flavor = {"v": VERSION, "official": {"stage": 0}}
	var line: String = patient_zero_line(e)
	var city: String = str(place(e.data, st.starting_region_id)[0])
	# The case introduction is private. The day-zero edition can be read
	# before consent, and survives any later amendment to the witness file.
	var leads: Dictionary = e.data.flavor.get("case_leads", {})
	if not st.is_tutorial and leads.has(story_id):
		var filing := Cases.listing(story_id)
		var cfg: Dictionary = filing.get("cfg", {})
		if cfg.get("era") == st.era_id and cfg.get("starting_region_id") == st.starting_region_id:
			city = str(filing.locality)
			line = str(leads[story_id])
	st.flavor["origin_city"] = city
	if line != "":
		st.flavor["pz"] = line   # kept here too: the news log only holds the last 140 stories
		e._add_news("milestone", "PATIENT ZERO", line, st.starting_region_id)
		st.event_log.back()["tag"] = "pz"
		st.event_log.back()["city"] = city


## Saves from before flavour: give them the state a campaign of that age would have, without replaying
## old headlines (the nickname is set quietly if the disease is already known).
static func migrate(e: SimEngine) -> void:
	var st: SimState = e.state
	var v: int = int(st.flavor.get("v", 0))
	if v >= VERSION:
		return
	if v < 1:
		var f1: Dictionary = {"v": 1, "cluster": st.tick, "official": {"stage": 0}}
		if st.research_discovered:
			if st.press_name == "":
				st.press_name = make_press_name(e)
			f1["nick_said"] = st.tick
			f1["official"] = {"stage": 2, "last": st.tick}
		st.flavor = f1
	# v2 (Cure scientist, adverts, letters): a loaded game picks them up from where it stands, quietly.
	var f: Dictionary = st.flavor
	if st.research_mobilized and not f.has("sci"):
		var stage: int = 1
		for k in range(1, SCI_STAGES.size()):
			if (st.research_deployed if k == 4 else st.research_progress >= float(SCI_AT[k])):
				stage = k + 1
		f["sci"] = {"stage": stage, "n": 0, "last": st.tick}
	if not f.has("ad_next"):
		f["ad_next"] = st.tick + 6 * 10
	if st.research_discovered and not f.has("letter_next"):
		f["letter_next"] = st.tick + 6 * 10
	if st.research_deployed and not f.has("cure_day"):
		f["cure_day"] = st.get_day()
	f["v"] = VERSION


## The disease has just been identified: the press picks its name now; the headline follows in a few days.
static func on_discovered(e: SimEngine) -> void:
	var st: SimState = e.state
	if st.flavor.is_empty():
		return
	if st.press_name == "":
		st.press_name = make_press_name(e)
	st.flavor["disc_reached"] = st.regions_reached
	st.flavor["nick_due"] = st.tick + 6 * (3 + roll(st, "nick_due") % 3)


## The safety stop shares a result code with an ordinary recovery. The
## engine tests recovery first, even on the last day of the calendar.
## This also works for saved runs, without matching a translated reason.
static func unfinished_register(st: SimState) -> bool:
	if st.status != "defeat_countermeasure" or st.get_day() < 2200:
		return false
	return not st.research_deployed or st.global_active >= 0.5 or st.global_risen >= 0.5 or not st.arrivals.is_empty()


static func on_conclude(e: SimEngine, outcome: String) -> void:
	var st: SimState = e.state
	if st.has_live_story():
		Stories.conclude(e, "unfinished" if unfinished_register(st) else outcome)
	if outcome == "victory":
		st.flavor["last_human"] = _compute_last_human(st, e.data)


## Every tick, after the regular news. Cheap: each part runs on its own tick of the day.
static func step(e: SimEngine) -> void:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if f.is_empty():
		return
	# The doctors' first report, once the origin has a real cluster (patient zero opens the news on day 0)
	if not f.has("cluster"):
		var o: Dictionary = st.regions.get(st.starting_region_id, {})
		if st.tick >= 18 or (not o.is_empty() and float(o["active"]) + float(o["collapsed"]) >= 12.0):
			f["cluster"] = st.tick
			e._add_news("milestone", "FIRST CLUSTER", e._fmt_template("first_hotspot", {"region": e.data.news_name(st.starting_region_id)}), st.starting_region_id)
			if f.has("origin_city"): st.event_log.back()["city"] = f.origin_city
			f["quiet"] = st.tick + QUIET_TICKS
	if f.has("nick_due") and not f.has("nick_said") and st.tick >= int(f["nick_due"]) and st.tick >= int(f.get("quiet", 0)):
		_announce_press(e)
	if st.tick % 6 == 1:
		_step_almanac(e)
	if st.tick % 6 == 0 and st.has_live_story():
		Stories.day(e)
	match st.tick % 6:
		0:
			_step_letters(e)
		1:
			_step_official(e)
		2:
			_step_scientist(e)
		3:
			_step_jokes(e)
		4:
			_step_adverts(e)
		5:
			_step_tracking(e)


## Editorial choice only. The host keeps its existing draw and schedule.
## An occasional regional filing replaces an ordinary short. A filing
## never takes the place of a joke or a scheduled campaign announcement.
static func ambient(e: SimEngine, pool: Array, picked: String, phase: String, humour := false):
	var st := e.state
	var draw := roll(st, "circular|%d" % st.tick)
	if not humour and draw % 100 < 52:
		var notice := Wire.compose(st, e.data.news_templates.get("service_notes", {}), draw >> 7)
		if not notice.is_empty():
			e.post_report(notice)
			Wire.remember(st, notice)
			return
	var key := ("humour/" if humour else "news/") + phase
	e._add_news("ambient", "NEWS", fresh(st, key, pool, picked), "")


## A small index card for each edition and mood is saved with the world.
## Keep using the simulation's first choice where possible, then rotate
## through unread items. On the first draw after a cycle, avoid the last
## few stories. This also covers older saves without index cards.
static func fresh(st: SimState, key: String, pool: Array, picked: String) -> String:
	if pool.size() < 2: return picked
	var cards: Dictionary = st.flavor.get("editions", {})
	var used: Array = cards.get(key, [])
	if used.size() >= pool.size(): used = []
	var recent := {}
	for i in range(st.event_log.size() - 1, -1, -1):
		var item: Dictionary = st.event_log[i]
		if item.get("kind") != "ambient": continue
		recent[str(item.get("text", ""))] = true
		if recent.size() >= 8: break
	var start := maxi(0, pool.find(picked))
	var next := -1
	for i in pool.size():
		var index := (start + i) % pool.size()
		if _has_int(used, index): continue
		if next < 0: next = index
		if not recent.has(pool[index]):
			next = index
			break
	if next < 0: return picked
	used.append(next)
	cards[key] = used
	st.flavor["editions"] = cards
	return str(pool[next])


# ------------------------------------------------------------------------------------------ the almanac

## Real events of the era on their real dates (data/events/almanac.json), told the way the world would tell
## them right now: the Games open, or are postponed, or are cancelled. Parsed once per era. No RNG.
static var _almanac_cache: Dictionary = {}


static func _almanac_for(d: SimData, eid: String) -> Array:
	if _almanac_cache.has(eid):
		return _almanac_cache[eid]
	var out: Array = []
	for item in (d.almanac.get(eid, []) as Array):
		var p: PackedStringArray = str((item as Dictionary).get("date", "")).split("-")
		if p.size() == 3:
			var e2: Dictionary = (item as Dictionary).duplicate()
			e2["dn"] = day_number(int(p[0]), int(p[1]), int(p[2]))
			out.append(e2)
	_almanac_cache[eid] = out
	return out


## Days since 1970-01-01 for a calendar date (proleptic Gregorian).
static func day_number(y: int, m: int, dd: int) -> int:
	var yy: int = y - (1 if m <= 2 else 0)
	var era: int = int(floor(float(yy) / 400.0))
	var yoe: int = yy - era * 400
	var mp: int = (m + 9) % 12
	var doy: int = int((153 * mp + 2) / 5) + dd - 1
	var doe: int = yoe * 365 + int(yoe / 4) - int(yoe / 100) + doy
	return era * 146097 + doe - 719468


## The campaign's calendar day as a day number.
static func today_number(st: SimState, bal: Dictionary) -> int:
	var sy: int = st.start_year if st.start_year > 0 else int(bal.get("start_year", 2028))
	return day_number(sy, int(bal.get("start_month", 3)), int(bal.get("start_day", 14))) + st.get_day()


static func _step_almanac(e: SimEngine) -> void:
	var st: SimState = e.state
	var items: Array = _almanac_for(e.data, st.era_id if st.era_id != "" else "modern")
	if items.is_empty():
		return
	var today: int = today_number(st, e.data.balance)
	var phase: String = e._ambient_phase()
	var seen: Dictionary = st.flavor.get("almanac_seen", {})
	for it in items:
		if int(it["dn"]) != today or seen.has(str(it["date"])):
			continue
		var t: String = ""
		match phase:
			"", "cure":
				t = str(it.get("text", ""))
			"crisis":
				t = str(it.get("crisis", it.get("text", "")))
			_:
				t = str(it.get(phase, it.get("grim", "")))
				if t == "" and bool(it.get("always", false)):
					t = str(it.get("text", ""))
		if t == "":
			continue
		seen[str(it["date"])] = st.tick
		e._add_news("world", str(it.get("title", "WORLD")), t, "")
	st.flavor["almanac_seen"] = seen


# -------------------------------------------------------------------------------------- patient zero

static func patient_zero_line(e: SimEngine) -> String:
	var d: SimData = e.data
	var st: SimState = e.state
	var rid: String = st.starting_region_id
	var pz: Dictionary = d.flavor.get("patient_zero", {})
	# The address is the reporting city. A national port or an island
	# border says nothing about the street outside the newspaper office.
	# A locality file pairs its street setting with one unique dispatch.
	var pool: Dictionary = pz.get(d.era_id, {})
	var book: Dictionary = pz.get("local_e1919" if _old(d) else "local_now", {})
	var beat: Array = book.get(rid, [])
	var salt := "pz|%s|%s" % [d.era_id, rid]
	var r := roll(st, salt) % 100
	var t := ""
	if beat.size() == 2:
		if r < 27:
			t = str(beat[1])
		elif r < 64:
			t = pick(pool.get(beat[0], []), st, salt + "|street")
	if t.is_empty():
		t = pick(pool.get("any", []), st, salt + "|desk")
	return fill(t, _vars(e, rid))


# ----------------------------------------------------------------------------------------- the press

## The name the papers give it: the most visible symptom (or the plague type) and the origin, in the era's style.
## "the Lisbon Cough" today, "the Portuguese Lady" in 1919.
static func make_press_name(e: SimEngine) -> String:
	var d: SimData = e.data
	var st: SimState = e.state
	var nk: Dictionary = d.flavor.get("nickname", {})
	var noun: String = ""
	for sid in nk.get("symptom_order", []):
		if st.owned_upgrades.has(str(sid)):
			noun = str((nk.get("nouns", {}) as Dictionary).get(str(sid), ""))
			if noun != "":
				break
	if noun == "":
		var tn: Dictionary = (nk.get("type_nouns", {}) as Dictionary).get(st.archetype_id, {})
		noun = str(tn.get(d.era_id, tn.get("any", "Fever")))
	var pl: Array = place(d, st.starting_region_id)
	var pats: Array = (nk.get("patterns", {}) as Dictionary).get(d.era_id, ["the {city} {noun}"])
	var pat: String = pick(pats, st, "nick_pattern")
	if pat == "":
		pat = "the {city} {noun}"
	var city := str(st.flavor.get("origin_city", pl[0])).get_slice(",", 0)
	return pat.replace("{city}", city).replace("{adj}", str(pl[1])).replace("{noun}", noun)


static func hashtag(press: String) -> String:
	var s: String = press
	if s.begins_with("the "):
		s = s.substr(4)
	for ch in [" ", "'", "-", "."]:
		s = s.replace(ch, "")
	return s


static func _announce_press(e: SimEngine) -> void:
	var st: SimState = e.state
	var d: SimData = e.data
	var lines: Array = ((d.flavor.get("nickname", {}) as Dictionary).get("announce", {}) as Dictionary).get(d.era_id, [])
	var t: String = pick(lines, st, "nick_announce")
	st.flavor["nick_said"] = st.tick
	st.flavor["quiet"] = st.tick + QUIET_TICKS
	if t == "":
		return
	var v: Dictionary = _vars(e, st.starting_region_id)
	v["city"] = st.flavor.get("origin_city", v.city)
	v["hashtag"] = hashtag(st.press_name)
	e._add_news("milestone", "NAMED BY THE PRESS", fill(t, v), st.starting_region_id)
	st.event_log.back()["tag"] = "press"
	st.event_log.back()["city"] = v.city


## Called by SimEngine._add_news for every headline: once the press has named the disease, some later
## headlines use the nickname instead of the strain name. Also counts the stories feats need.
static func press_text(e: SimEngine, kind: String, title: String, text: String) -> String:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if f.is_empty():
		return text
	if title == "REOPENING":
		f["reopen_n"] = int(f.get("reopen_n", 0)) + 1
	if st.press_name == "" or not f.has("nick_said") or st.strain_name.length() < 3:
		return text
	if title == "NAMED BY THE PRESS" or kind in ["outcome", "mutation", "ability", "combo", "advert", "letter"]:
		return text
	if roll(st, "swap|%d|%s" % [st.tick, title]) % 100 >= SWAP_PCT:
		return text
	return _swap_word(text, st.strain_name, st.press_name)


static func _is_word_char(c: String) -> bool:
	return c.to_upper() != c.to_lower() or c.is_valid_int() or c == "_"


## Replace whole-word occurrences of `old` (so a strain called "Ash" leaves "Ashgabat" alone).
static func _swap_word(text: String, old: String, new_s: String) -> String:
	var out: String = ""
	var i: int = 0
	while true:
		var j: int = text.find(old, i)
		if j < 0:
			out += text.substr(i)
			break
		var k: int = j + old.length()
		var ok: bool = (j == 0 or not _is_word_char(text[j - 1])) and (k >= text.length() or not _is_word_char(text[k]))
		out += text.substr(i, j - i) + (new_s if ok else old)
		i = k
	return out


# --------------------------------------------------------------------------------------- the official

## The origin country's health official: "Dr Haddad" and "Dr Haddad, Egypt's Minister of Health".
static func official(e: SimEngine) -> Dictionary:
	return _official_of(e.state, e.data)


static func _official_of(st: SimState, d: SimData) -> Dictionary:
	var rid: String = st.starting_region_id
	var of: Dictionary = d.flavor.get("official", {})
	var names: Dictionary = of.get("surnames", {})
	var sur: String = pick(names.get(_name_group(d, rid), names.get("anglo", ["Pell"])), st, "official_name")
	var title: String = str((of.get("title_by_region", {}) as Dictionary).get(rid, ""))
	if title == "":
		title = pick((of.get("titles", {}) as Dictionary).get(d.era_id, ["Chief Medical Officer"]), st, "official_title")
	var who: String = "Dr " + sur
	var nm: String = d.news_name(rid)
	var poss: String = nm + ("'" if nm.ends_with("s") else "'s")
	return {"who": who, "full": "%s, %s %s" % [who, poss, title], "surname": sur}


## Which surname pool a country's people draw from (official.surnames in flavor_text.json).
static func _name_group(d: SimData, rid: String) -> String:
	var of: Dictionary = d.flavor.get("official", {})
	var grp: String = ""
	if _old(d):
		grp = str((of.get("group_of_1919", {}) as Dictionary).get(rid, ""))
	if grp == "":
		grp = str((of.get("group_of", {}) as Dictionary).get(rid, ""))
	if grp == "":
		grp = str((of.get("group_by_continent", {}) as Dictionary).get(str(d.region_by_id.get(rid, {}).get("continent", "")), "anglo"))
	return grp


static func _working_desk(st: SimState, rid: String) -> bool:
	var rs: Dictionary = st.regions.get(rid, {})
	return not rs.is_empty() and not rs.get("collapsed_announced", false) \
		and int(rs.get("govt_stage", 0)) < 7 and float(rs["collapsed"]) < 0.5 * maxf(1.0, float(rs["pop"]))


static func _step_official(e: SimEngine) -> void:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if st.tick < int(f.get("quiet", 0)):
		return
	var o: Dictionary = f.get("official", {})
	if o.is_empty():
		o = {"stage": 0}
		f["official"] = o
	var stage: int = int(o.get("stage", 0))
	if stage >= 4:
		return
	var ors: Dictionary = st.regions.get(st.starting_region_id, {})
	if ors.is_empty():
		return
	var last: int = int(o.get("last", -100000))
	var disc_t: int = int(st.milestones_triggered.get("discovered_tick", -1))
	var tot: float = maxf(1.0, st.total_pop)
	var dead_r: float = st.global_collapsed / tot
	var aff_r: float = (st.global_active + st.global_collapsed) / tot
	# A missing office cannot come back to claim credit or open a briefing.
	if not _working_desk(st, st.starting_region_id):
		o["stage"] = 4
		return
	var key: String = ""
	match stage:
		0:
			if st.research_discovered and st.tick > disc_t + 12:
				o["stage"] = 1   # too late to deny anything now
				return
			if st.get_day() >= 4 and (float(ors["active"]) + float(ors["collapsed"]) >= 150.0 or st.regions_reached >= 2 or st.research_discovered):
				key = "deny"
		1:
			if st.research_discovered and st.tick >= disc_t + 12 and st.tick >= last + 18:
				key = "calm"
		2:
			if st.research_deployed:
				key = "credit"
			elif st.tick >= last + 60 and (aff_r >= 0.02 or dead_r >= 0.005 or int(ors.get("govt_stage", 0)) >= 3 or st.regions_reached >= 25):
				key = "home"
		3:
			if st.research_deployed:
				key = "credit"
			elif st.tick >= last + 60 and dead_r >= 0.08:
				key = "gone"
	if key == "":
		return
	var stages: Dictionary = (e.data.flavor.get("official", {}) as Dictionary).get("stages", {})
	var sd: Dictionary = stages.get(key, {})
	var t: String = pick(era_lines(sd, e.data), st, "official_" + key)
	o["stage"] = 4 if key in ["gone", "credit"] else stage + 1
	o["last"] = st.tick
	f["quiet"] = st.tick + QUIET_TICKS
	if t == "":
		return
	var who: Dictionary = official(e)
	if not bool(o.get("intro", false)) and t.contains("{who}"):
		o["intro"] = true
		t = t.replace("{who},", str(who["full"]) + ",").replace("{who}", str(who["full"]) + ",")
	t = fill(t.replace("{who}", str(who["who"])), _vars(e, st.starting_region_id))
	e._add_news("response", str(sd.get("title", "HEALTH MINISTRY")), t, st.starting_region_id)
	st.event_log.back()["tag"] = "official"


# ------------------------------------------------------------------------------------- the scientist

## The lead researcher in the country leading the Cure: {who: "Professor Brandt", full: "Professor Brandt,
## head of the serum laboratory in Berlin"}. `n` counts scientists lost so far (a successor gets a new name).
static func scientist(e: SimEngine, rid: String, n: int) -> Dictionary:
	var d: SimData = e.data
	var st: SimState = e.state
	var sc: Dictionary = d.flavor.get("scientist", {})
	var names: Dictionary = (d.flavor.get("official", {}) as Dictionary).get("surnames", {})
	var pool: Array = names.get(_name_group(d, rid), names.get("anglo", ["Pell"]))
	var idx: int = roll(st, "sci_name|%s|%d" % [rid, n]) % maxi(1, pool.size())
	var sur: String = str(pool[idx]) if not pool.is_empty() else "Pell"
	if pool.size() > 1 and sur == str(official(e).get("surname", "")):
		sur = str(pool[(idx + 1) % pool.size()])   # never the health official's own name
	var title: String = pick((sc.get("titles", {}) as Dictionary).get(d.era_id, ["Dr"]), st, "sci_title|%s|%d" % [rid, n])
	var who: String = "%s %s" % [title if title != "" else "Dr", sur]
	var role: String = ""
	if _old(d):
		role = str((sc.get("institutes_1919", {}) as Dictionary).get(rid, ""))
	if role == "":
		role = pick(era_lines(sc.get("roles", {}), d), st, "sci_role|%s|%d" % [rid, n])
	var pl: Array = place(d, rid)
	var nm: String = d.news_name(rid)
	role = fill(role, {"city": str(pl[0]), "adj": str(pl[1]), "country": nm, "Country": _cap(nm)})
	return {"who": who, "full": ("%s, %s" % [who, role]) if role != "" else who}


## Once per stage of the Cure (started, 25%, 50%, 75%, ready), a couple of days after the Cure headline, the
## lead scientist says something. If that country falls first, the lab goes quiet and a successor elsewhere
## carries on (at most two labs are lost before nobody is quoted again).
static func _step_scientist(e: SimEngine) -> void:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if not st.research_mobilized or st.tick < int(f.get("quiet", 0)):
		return
	var s: Dictionary = f.get("sci", {})
	if s.is_empty():
		s = {"stage": 0, "n": 0}
		f["sci"] = s
	var rid: String = str(s.get("rid", ""))
	var stage: int = int(s.get("stage", 0))
	if stage >= SCI_STAGES.size():
		return
	if rid != "" and not _working_desk(st, rid):
		_say_scientist(e, s, "quiet", rid)
		s["rid"] = ""
		s["intro"] = false
		s["n"] = int(s.get("n", 0)) + 1
		s.erase("due")
		# the old "lead lab has gone dark" joke would only say it again
		var fired: Dictionary = f.get("jokes", {})
		fired["cure_stall"] = st.get_day()
		f["jokes"] = fired
		return
	# the furthest stage reached now (a quick Cure can pass two at once: only the latest is quoted)
	var reach: int = -1
	for k in range(SCI_STAGES.size()):
		if (st.research_deployed if k == 4 else st.research_progress >= float(SCI_AT[k]) - 0.0001):
			reach = k
	if reach < stage:
		return
	if not s.has("due"):
		s["due"] = st.tick + 6 * (2 + roll(st, "sci_due|%d" % reach) % 3)
		return
	if st.tick < int(s["due"]):
		return
	s.erase("due")
	if rid == "":
		if int(s.get("n", 0)) >= 2:
			s["stage"] = SCI_STAGES.size()
			return
		# the first lab is the one the CURE MOBILIZED headline named; a successor works wherever the Cure is led now
		rid = str(f.get("sci_rid", "")) if int(s.get("n", 0)) == 0 else ""
		if not _working_desk(st, rid):
			rid = str(f.get("cure_lead", ""))
		if not _working_desk(st, rid):
			rid = ""
			for contributor in st.research_top_contributors:
				var candidate := str(contributor.region_id)
				if _working_desk(st, candidate):
					rid = candidate
					break
		if rid.is_empty(): return
		s["rid"] = rid
	_say_scientist(e, s, str(SCI_STAGES[reach]), rid)
	s["stage"] = reach + 1


static func _say_scientist(e: SimEngine, s: Dictionary, key: String, rid: String) -> void:
	var st: SimState = e.state
	var d: SimData = e.data
	var n: int = int(s.get("n", 0))
	var stages: Dictionary = (d.flavor.get("scientist", {}) as Dictionary).get("stages", {})
	var sd: Dictionary = stages.get(key, {})
	var lines: Array = era_lines(sd, d)
	# a successor's first words say whose work they are taking over
	if n > 0 and not bool(s.get("intro", false)) and key not in ["quiet", "ready"]:
		var succ: Array = era_lines(stages.get("successor", {}), d)
		if not succ.is_empty():
			lines = succ
	var t: String = pick(lines, st, "sci_%s|%d" % [key, n])
	s["last"] = st.tick
	st.flavor["quiet"] = st.tick + QUIET_TICKS
	if t == "":
		return
	var who: Dictionary = scientist(e, rid, n)
	if not bool(s.get("intro", false)) and t.contains("{who}"):
		s["intro"] = true
		t = t.replace("{who},", str(who["full"]) + ",").replace("{who}", str(who["full"]) + ",")
	var v: Dictionary = _vars(e, rid)
	var prev: String = str(s.get("prev_rid", ""))
	v["prev"] = e.data.news_name(prev) if prev != "" else "the old lead lab"
	t = fill(t.replace("{who}", str(who["who"])), v)
	if key == "quiet":
		s["prev_rid"] = rid
	var title := str(sd.get("title", "FROM THE LAB"))
	if _old(d) and key == "started": title = "THE SERUM COMMITTEE"
	e._add_news("research", title, t, rid)
	st.event_log.back()["city"] = v.city
	st.event_log.back()["tag"] = "scientist"


# ------------------------------------------------------------------------------------------- adverts

## Now and then, once the outbreak has a death or a name, an advert that parodies it: tonics and gauze in
## 1919, sanitiser and cheap flights in 2019, wellness apps and crypto cures today. Kind "advert", title
## "ADVERT", so the ticker can show it differently. Never two in a row, at least AD_GAP_DAYS apart.
static func _step_adverts(e: SimEngine) -> void:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if st.tick < int(f.get("quiet", 0)) or st.tick < int(f.get("ad_next", 0)):
		return
	if not st.research_discovered and st.global_collapsed < 1.0:
		return
	if not st.event_log.is_empty() and str(st.event_log.back().get("kind", "")) == "advert":
		return
	if roll(st, "ad|%d" % st.tick) % 100 >= AD_DAILY_PCT:
		return
	var pool: Array = era_lines(e.data.flavor.get("adverts", {}), e.data)
	if pool.is_empty():
		return
	var used: Array = f.get("ads", [])
	if used.size() >= pool.size():
		used = []
	var start: int = roll(st, "ad_pick|%d|%d" % [used.size(), st.tick]) % pool.size()
	var t: String = ""
	for k in range(pool.size()):
		var idx: int = (start + k) % pool.size()
		if _has_int(used, idx):
			continue
		var cand: String = str(pool[idx])
		if (cand.contains("{press}") or cand.contains("{Press}")) and not f.has("nick_said"):
			continue
		used.append(idx)
		t = cand
		break
	if t == "":
		return
	f["ads"] = used
	f["ad_next"] = st.tick + 6 * AD_GAP_DAYS
	f["quiet"] = st.tick + QUIET_TICKS
	e._add_news("advert", "ADVERT", fill(t, _vars(e, st.starting_region_id)), "")
	st.event_log.back()["tag"] = "advert"


# ------------------------------------------------------------------------------------------- letters

## How things are for the people of one country: early (uneasy), mid (frightened), late (grim), or cure
## (the Cure has reached them and they are still standing).
static func _letter_stage(st: SimState, rid: String) -> String:
	var rs: Dictionary = st.regions[rid]
	var pop: float = maxf(1.0, float(rs["pop"]))
	var dead: float = (float(rs["collapsed"]) + float(rs.get("risen", 0.0))) / pop
	var g: int = int(rs.get("govt_stage", 0))
	if st.research_deployed and (bool(rs.get("recovered_announced", false)) or (float(rs["recovered"]) > 0.0 and dead < 0.5)):
		return "cure"
	if dead >= 0.15 or (dead >= 0.01 and (g >= 7 or st.global_collapsed / maxf(1.0, st.total_pop) >= 0.4)):
		return "late"
	if dead >= 0.004 or g >= 3 or float(rs["active"]) / pop >= 0.10:
		return "mid"
	return "early"


## Every 25-35 days once the disease is known, a one-line note from someone in a country that has it:
## a letter home in 1919, a text in 2019, a post today. Bigger countries write more often.
static func _step_letters(e: SimEngine) -> void:
	var st: SimState = e.state
	var d: SimData = e.data
	var f: Dictionary = st.flavor
	if not st.research_discovered or st.tick < int(f.get("quiet", 0)):
		return
	if not f.has("letter_next"):
		f["letter_next"] = st.tick + 6 * (8 + roll(st, "letter_first") % 10)
		return
	if st.tick < int(f["letter_next"]):
		return
	var last: String = str(f.get("letter_rid", ""))
	var cands: Array = []
	var weights: Array = []
	var total: float = 0.0
	for r_def in d.regions:
		var rid: String = str(r_def["id"])
		var rs: Dictionary = st.regions[rid]
		var alive: float = float(rs["unexposed"]) + float(rs["active"]) + float(rs["recovered"])
		var affected := float(rs["active"]) + float(rs["collapsed"]) + float(rs.get("risen", 0))
		if st.research_deployed: affected += float(rs["recovered"])
		if rid == last or alive < 500.0 or affected < 50.0 or rs.get("collapsed_announced", false):
			continue
		# Don't receive new post from a location that has been cut off.
		var site: Dictionary = st.civic.get("sites", {}).get(rid, {})
		var id := str(st.flavor.get("airwaves",{}).get("desks",{}).get(rid,{}).get("id",site.get("station_id","")))
		if not id.is_empty():
			var station := e.Record.station(st, id)
			if not station.get("on_air", false) or not station.get("outside_live", true): continue
		var w: float = sqrt(maxf(1.0, float(rs["pop"])))
		cands.append(rid)
		weights.append(w)
		total += w
	if cands.is_empty():
		f["letter_next"] = st.tick + 6 * 5
		return
	var at: float = float(roll(st, "letter_rid|%d" % st.tick) % 100000) / 100000.0 * total
	var rid_w: String = str(cands[0])
	for k in range(cands.size()):
		at -= float(weights[k])
		if at <= 0.0:
			rid_w = str(cands[k])
			break
	var stage: String = _letter_stage(st, rid_w)
	var lt: Dictionary = d.flavor.get("letters", {})
	var pools: Dictionary = lt.get(d.era_id, lt.get("modern", {}))
	var pool: Array = pools.get(stage, [])
	if pool.is_empty():
		pool = pools.get("mid", [])
	# Gran's messages have a recurring sender and an order in story campaigns.
	if st.has_live_story() and d.era_id == "e2019":
		pool = pool.filter(func(line): return not str(line).begins_with("Gran,"))
	f["letter_next"] = st.tick + 6 * (LETTER_MIN_DAYS + roll(st, "letter_gap|%d" % st.tick) % LETTER_SPREAD_DAYS)
	if pool.is_empty():
		return
	var used_all: Dictionary = f.get("letters_used", {})
	var used: Array = used_all.get(stage, [])
	if used.size() >= pool.size():
		used = []
	var idx: int = roll(st, "letter|%s|%d" % [stage, st.tick]) % pool.size()
	while _has_int(used, idx):
		idx = (idx + 1) % pool.size()
	used.append(idx)
	used_all[stage] = used
	f["letters_used"] = used_all
	f["letter_rid"] = rid_w
	f["quiet"] = st.tick + QUIET_TICKS
	var title: String = str((lt.get("titles", {}) as Dictionary).get(d.era_id, "A LETTER HOME"))
	e._add_news("letter", title, fill(str(pool[idx]), _vars(e, rid_w)), rid_w)
	st.event_log.back()["tag"] = "letter"
	if "{city}" in pool[idx]: st.event_log.back()["city"] = place(d, rid_w)[0]


# -------------------------------------------------------------------------------------- border lines

## A big country closing its ports, airports or borders, in character ("Japan closes its ports, with
## apologies."), for about BORDER_PCT of the countries that have lines; "" for the rest (SimEngine then runs
## the plain headline, tagged so the World screen can fold runs of them).
static func border_line(e: SimEngine, rid: String, mode: String) -> String:
	var st: SimState = e.state
	if st.flavor.is_empty():
		return ""
	var lines: Array = era_lines((e.data.flavor.get("border_lines", {}) as Dictionary).get(rid, {}), e.data)
	if lines.is_empty() or roll(st, "border|" + rid) % 100 >= BORDER_PCT:
		return ""
	var v: Dictionary = _vars(e, rid)
	v["mode"] = mode
	return fill(pick(lines, st, "border_line|" + rid), v)


# -------------------------------------------------------------------------------------- world events

## A world event's description in the era's words, a different wording each time it comes round (news_templates.json
## "world_events", taken in turn from a hashed start). Falls back to the description SimEngine wrote. Text only:
## the event itself is unchanged.
static func world_event_text(e: SimEngine, ev: Dictionary) -> String:
	var id: String = str(ev.get("id", ""))
	var lines: Array = era_lines((e.data.news_templates.get("world_events", {}) as Dictionary).get(id, {}), e.data)
	if lines.is_empty():
		return str(ev.get("desc", ""))
	var host: String = str(ev.get("region_id", ""))
	var hn: String = e.data.news_name(host) if host != "" else ""
	if host.is_empty() or not e.data.region_by_id.has(host):
		lines = lines.filter(func(l): return not ("{host}" in str(l) or "{Host}" in str(l) or "{city}" in str(l)))
		if lines.is_empty():
			return str(ev.get("desc", ""))
	var days: int = maxi(1, (int(ev.get("end_tick", e.state.tick)) - e.state.tick) / 6)
	var v: Dictionary = {"strain": e.state.strain_name, "host": hn, "Host": _cap(hn), "days": days,
		"city": str(place(e.data, host)[0]) if host != "" else ""}
	var seen: Dictionary = e.state.flavor.get("wev", {})
	var n: int = int(seen.get(id, 0))
	if not e.state.flavor.is_empty():
		seen[id] = n + 1
		e.state.flavor["wev"] = seen
	return fill(str(lines[(roll(e.state, "wev|" + id) + n) % lines.size()]), v)


# ---------------------------------------------------------------------------------------------- jokes

static func _step_jokes(e: SimEngine) -> void:
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	if st.tick < int(f.get("joke_next", 0)) or st.tick < int(f.get("quiet", 0)):
		return
	var jk: Dictionary = e.data.flavor.get("jokes", {})
	var fired: Dictionary = f.get("jokes", {})
	f["jokes"] = fired
	var always: Array = jk.get("always", [])
	for id in jk.get("order", []):
		var jid: String = str(id)
		if fired.has(jid):
			continue
		# each campaign gets its own mix: most jokes sit out a given game (hash of the seed, not RNG)
		if not (jid in always) and roll(st, "joke_on|" + jid) % 100 >= int(jk.get("share_pct", 60)):
			continue
		var res: Dictionary = _joke(e, jid, jk)
		if res.is_empty():
			continue
		e._add_news("ambient", "NEWS", str(res["text"]), str(res.get("rid", "")))
		st.event_log.back()["tag"] = "joke"
		fired[jid] = st.get_day()
		f["joke_next"] = st.tick + JOKE_GAP_TICKS
		f["quiet"] = st.tick + QUIET_TICKS
		return


## The joke `id` if its condition holds right now and the era has a line for it; else {}.
static func _joke(e: SimEngine, id: String, jk: Dictionary) -> Dictionary:
	var d: SimData = e.data
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	var tot: float = maxf(1.0, st.total_pop)
	var rid: String = ""
	var lines: Array = []
	if id == "last_clean":
		var n: int = 0
		for r_def in d.regions:
			if int(st.regions[str(r_def["id"])]["first_exposed_tick"]) < 0:
				n += 1
				rid = str(r_def["id"])
				if n > 1:
					return {}
		if n != 1:
			return {}
		var blk: Dictionary = jk.get("last_clean", {})
		lines = era_lines(blk.get(rid, {}), d)
		if lines.is_empty():
			# famous holdouts (Greenland, Madagascar, New Zealand, Iceland) always get their line; anyone else sometimes
			if roll(st, "joke_on|last_clean_any") % 100 >= int(jk.get("share_pct", 60)):
				return {}
			lines = era_lines(blk.get("default", {}), d)
	else:
		lines = era_lines(jk.get(id, {}), d)
		if lines.is_empty():
			return {}
		var ok: bool = false
		match id:
			"cure_stall":
				rid = str(f.get("cure_lead_fell", ""))
				ok = rid != "" and st.research_mobilized and not st.research_deployed and st.research_progress < 95.0
			"first_cured":
				rid = str(f.get("first_cured", ""))
				ok = _working_desk(st, rid) and bool(st.regions[rid].get("recovered_announced", false))
			"origin_fallen":
				rid = st.starting_region_id
				ok = bool(st.regions.get(rid, {}).get("collapsed_announced", false))
			"undiscovered_300":
				ok = st.get_day() >= 300 and not st.research_discovered and st.regions_reached >= 5
			"silent_majority":
				ok = not st.research_discovered and st.global_active >= tot * 0.4
			"all_ports":
				ok = f.has("ports_shut_day") and not d.regions.any(func(h): return h.has_sea_hub and st.regions[h.id].sea_open)
			"all_airports":
				ok = f.has("air_shut_day") and not d.regions.any(func(h): return h.has_air_hub and st.regions[h.id].air_open)
			"half_dead":
				ok = st.global_collapsed >= tot * 0.5
			"cure_close":
				ok = st.research_progress >= 90.0 and not st.research_deployed and st.global_collapsed >= tot * 0.25
			"markets":
				ok = st.global_gdp_base > 0.0 and st.global_gdp / st.global_gdp_base <= 0.7
			"conspiracy":
				ok = str(st.active_world_event.get("id", "")) == "viral_conspiracy"
			"nickname_merch":
				ok = f.has("nick_said") and st.tick >= int(f["nick_said"]) + 6 * 20
			"cruise":
				if st.research_discovered:
					var shut: int = 0
					for r_def in d.regions:
						if bool(r_def["has_sea_hub"]) and not bool(st.regions[str(r_def["id"])]["sea_open"]):
							shut += 1
					ok = shut >= 20
			"trenches":
				ok = st.research_discovered and st.global_collapsed >= tot * 0.02
			"telegraph":
				ok = st.regions_collapsed >= 15
			"influencer":
				ok = st.research_discovered and (st.global_active + st.global_collapsed) >= tot * 0.05
			"experts":
				ok = st.research_discovered and st.regions_reached >= 55
		if not ok:
			return {}
	var t: String = pick(lines, st, "joke_" + id)
	if t == "":
		return {}
	var v: Dictionary = _vars(e, rid if rid != "" else st.starting_region_id)
	return {"text": fill(t, v), "rid": rid}


## Daily bookkeeping for jokes and feats: when the world was fully reached, when every port or airport was
## shut, the first country cured, and the country leading the Cure (and whether it has fallen).
static func _step_tracking(e: SimEngine) -> void:
	var d: SimData = e.data
	var st: SimState = e.state
	var f: Dictionary = st.flavor
	var day: int = st.get_day()
	if not f.has("reach_all_day") and st.regions_reached >= d.regions.size():
		f["reach_all_day"] = day
	var ports: int = 0
	var ports_shut: int = 0
	var air: int = 0
	var air_shut: int = 0
	for r_def in d.regions:
		var rs: Dictionary = st.regions[str(r_def["id"])]
		if bool(r_def["has_sea_hub"]):
			ports += 1
			if not bool(rs["sea_open"]):
				ports_shut += 1
		if bool(r_def["has_air_hub"]):
			air += 1
			if not bool(rs["air_open"]):
				air_shut += 1
		if not f.has("first_cured") and bool(rs.get("recovered_announced", false)):
			f["first_cured"] = str(r_def["id"])
		# the first great nation to fall (the epilogue's turning point)
		if not f.has("first_fall") and int(r_def.get("label_tier", 0)) == 1 and bool(rs.get("collapsed_announced", false)):
			f["first_fall"] = str(r_def["id"])
			f["first_fall_day"] = day
	if st.research_deployed and not f.has("cure_day"):
		f["cure_day"] = day
	var dead_pct: int = int(floor(st.global_collapsed / maxf(1.0, st.total_pop) * 100.0))
	if ports >= 10 and ports_shut == ports and not f.has("ports_shut_day"):
		f["ports_shut_day"] = day
		f["ports_shut_dead"] = dead_pct
	if air >= 10 and air_shut == air and not f.has("air_shut_day"):
		f["air_shut_day"] = day
		f["air_shut_dead"] = dead_pct
	if st.research_mobilized and not st.research_deployed:
		var lead: String = str(f.get("cure_lead", ""))
		if lead != "":
			var lrs: Dictionary = st.regions.get(lead, {})
			if lrs.is_empty() or int(lrs.get("govt_stage", 0)) >= 7 or float(lrs["collapsed"]) / maxf(1.0, float(lrs["pop"])) >= 0.5:
				if not f.has("cure_lead_fell"):
					f["cure_lead_fell"] = lead
				f.erase("cure_lead")
				lead = ""
		if lead == "" and not st.research_top_contributors.is_empty():
			f["cure_lead"] = str(st.research_top_contributors[0]["region_id"])


# --------------------------------------------------------------------------------------- crowd events

## An era crowd event that could start now (a victory parade, a cup final, a stadium tour...), or {}.
## Only once the disease is known (the crowds gather anyway), so the hidden early game is unchanged.
## Its host must be calm (no quarantine yet, few dead); hosts that already have cases are preferred, and
## each event runs once per campaign. The returned dictionary is a ready world event for SimEngine.
static func crowd_event(e: SimEngine) -> Dictionary:
	var d: SimData = e.data
	var st: SimState = e.state
	if st.flavor.is_empty() or not st.research_discovered:
		return {}
	var used: Array = st.flavor.get("crowds", [])
	var lst: Array = (d.flavor.get("crowd_events", {}) as Dictionary).get(d.era_id, [])
	var options: Array = []
	for ce in lst:
		var key: String = str(ce.get("key", ""))
		if key in used:
			continue
		var hosts: Array = ce.get("hosts", [])
		if hosts.is_empty():
			if st.global_collapsed / maxf(1.0, st.total_pop) < 0.10:
				options.append([ce, ""])
			continue
		var ok: Array = []
		var ok_active: Array = []
		for h in hosts:
			var hid: String = str(h)
			if not d.region_by_id.has(hid) or not st.regions.has(hid):
				continue
			var rs: Dictionary = st.regions[hid]
			if int(rs.get("govt_stage", 0)) >= 3 or float(rs["collapsed"]) / maxf(1.0, float(rs["pop"])) >= 0.2:
				continue
			ok.append(hid)
			if float(rs["active"]) >= 1.0:
				ok_active.append(hid)
		var use: Array = ok_active if not ok_active.is_empty() else ok
		if use.is_empty():
			continue
		options.append([ce, pick(use, st, "crowd_host|%d|%s" % [st.tick, key])])
	if options.is_empty():
		return {}
	var ch: Array = options[roll(st, "crowd|%d" % st.tick) % options.size()]
	var c: Dictionary = ch[0]
	var host: String = str(ch[1])
	var days: int = int(c.get("days", 25))
	var hn: String = d.news_name(host) if host != "" else ""
	var desc: String = str(c.get("desc", "")).replace("{days}", str(days)).replace("{host}", hn).replace("{Host}", _cap(hn))
	return {"id": "crowd", "key": str(c.get("key", "")), "title": str(c.get("title", "CROWDS")), "desc": desc, "region_id": host,
		"end_tick": st.tick + days * 6, "spread": float(c.get("spread", 1.0)), "emit": float(c.get("emit", 1.0))}


static func crowd_started(e: SimEngine, ev: Dictionary) -> void:
	var used: Array = e.state.flavor.get("crowds", [])
	used.append(str(ev.get("key", "")))
	e.state.flavor["crowds"] = used
	# remembered for the epilogue: what it was and where
	if not e.state.flavor.has("crowd_first"):
		e.state.flavor["crowd_first"] = {"key": str(ev.get("key", "")), "rid": str(ev.get("region_id", "")), "day": e.state.get_day()}


# --------------------------------------------------------------------------------------- last human

## Who died last, after an extinction: {rid, who, line}. Stored at the end of the campaign; worked out from
## the state for older saves and probes.
static func last_human(st: SimState, d: SimData) -> Dictionary:
	var lh: Variant = st.flavor.get("last_human", null)
	if typeof(lh) == TYPE_DICTIONARY and not (lh as Dictionary).is_empty():
		return lh
	return _compute_last_human(st, d)


static func _compute_last_human(st: SimState, d: SimData) -> Dictionary:
	var rid: String = str(st.flavor.get("last_alive", ""))
	if rid == "" or not d.region_by_id.has(rid):
		# no record: the country with the most people left, else the origin
		var best: float = -1.0
		rid = st.starting_region_id
		for r_def in d.regions:
			var rs: Dictionary = st.regions.get(str(r_def["id"]), {})
			if rs.is_empty():
				continue
			var alive: float = float(rs["unexposed"]) + float(rs["active"]) + float(rs["recovered"])
			if alive > best:
				best = alive
				rid = str(r_def["id"])
	var lh: Dictionary = d.flavor.get("last_human", {})
	var lines: Array = era_lines((lh.get("named", {}) as Dictionary).get(rid, {}), d)
	if lines.is_empty():
		var tr: Array = region_traits(d, rid)
		for t in ["polar", "island", "arid", "tropical", "rich", "poor", "coast", "default"]:
			if t != "default" and not (t in tr):
				continue
			lines = era_lines((lh.get("traits", {}) as Dictionary).get(t, {}), d)
			if not lines.is_empty():
				break
	var nm: String = d.news_name(rid)
	var who: String = fill(pick(lines, st, "last_human|" + rid), {"country": nm, "Country": _cap(nm)})
	if who == "":
		who = "somebody in " + nm
	return {"rid": rid, "who": who, "line": "The last human on Earth was %s." % who}


# ---------------------------------------------------------------------------------------------- feats

## Every feat the game knows: [{id, title, about, desc, era?}] (GameState.career_feats lists them).
static func catalogue(d: SimData) -> Array:
	return d.flavor.get("feats", [])


## Titles this campaign earned, each with a one-line reason: [{id, title, desc}].
static func feats(st: SimState, d: SimData) -> Array:
	var out: Array = []
	for fd in catalogue(d):
		var era_req: String = str(fd.get("era", ""))
		if era_req != "" and era_req != st.era_id:
			continue
		var v: Variant = _feat_vars(st, d, str(fd.get("id", "")))
		if v == null:
			continue
		var vars: Dictionary = v
		var desc: String = str(fd.get("desc_never", fd.get("desc", ""))) if bool(vars.get("never", false)) else str(fd.get("desc", ""))
		out.append({"id": str(fd["id"]), "title": str(fd.get("title", "")), "desc": fill(desc, vars)})
	return out


static func _feat_vars(st: SimState, d: SimData, id: String) -> Variant:
	var won: bool = st.status == "victory"
	var day: int = st.get_day()
	var f: Dictionary = st.flavor
	var tot: float = maxf(1.0, st.total_pop)
	var cure: int = int(floor(st.research_progress))
	match id:
		"nobody_noticed":
			var disc_t: int = int(st.milestones_triggered.get("discovered_tick", -1))
			if disc_t < 0:
				return {"never": true} if day >= 365 else null
			return {"day": disc_t / 6} if disc_t / 6 >= 365 else null
		"long_way_round":
			if st.regions_reached < d.regions.size():
				return null
			var last_t: int = -1
			for r_def in d.regions:
				last_t = maxi(last_t, int(st.regions.get(str(r_def["id"]), {}).get("first_exposed_tick", -1)))
			for r_def in d.regions:
				if int(st.regions.get(str(r_def["id"]), {}).get("first_exposed_tick", -1)) == last_t and bool(r_def["is_island"]):
					var nm: String = d.news_name(str(r_def["id"]))
					return {"country": nm, "Country": _cap(nm)}
			return null
		"blitz":
			return {"days": day} if won and day < 450 else null
		"against_the_odds":
			return {} if won and st.difficulty_id == "apex" else null
		"photo_finish":
			return {"cure": cure} if won and st.research_progress >= 90.0 else null
		"untouchable":
			return {"cure": cure} if won and st.research_progress < 25.0 else null
		"home_turf":
			if not won:
				return null
			if str(last_human(st, d).get("rid", "")) != st.starting_region_id:
				return null
			var nm2: String = d.news_name(st.starting_region_id)
			return {"country": nm2, "Country": _cap(nm2)}
		"so_close":
			var dead: float = st.global_collapsed / tot
			return {"dead": int(floor(dead * 100.0))} if not won and dead >= 0.95 else null
		"shut_out":
			# every port shut while most of humanity was still alive (they all close at the very end anyway)
			return {"dead": int(f["ports_shut_dead"])} if won and f.has("ports_shut_day") and int(f.get("ports_shut_dead", 100)) < 34 else null
		"slow_burn":
			return {"days": day} if won and day >= 900 else null
		"spanish_lady":
			return {} if won and st.starting_region_id == "esp" else null
		"steam_and_rail":
			return {"day": int(f["reach_all_day"])} if f.has("reach_all_day") and int(f["reach_all_day"]) <= 500 else null
		"nobody_was_ready":
			var n: int = int(f.get("disc_reached", -1))
			if n < 0 and not st.research_discovered:
				n = st.regions_reached
			return {"n": n} if n >= 55 else null
		"grounded":
			return {"day": int(f["air_shut_day"])} if won and f.has("air_shut_day") and int(f.get("air_shut_dead", 100)) < 34 else null
		"gone_viral":
			return {"day": int(f["reach_all_day"])} if f.has("reach_all_day") and int(f["reach_all_day"]) <= 300 else null
		"lockdown_fatigue":
			var r: int = int(f.get("reopen_n", 0))
			return {"n": r} if won and r >= 3 else null
	return null


# --------------------------------------------------------------------------------- end-of-game broadcast

## One line of the end-of-game special report (NewsBroadcast) from flavor_text.json "broadcast", in the
## campaign's era, picked by hash and filled with `vars`; `fallback` if the data has none. Pure (no RNG).
static func broadcast_line(st: SimState, d: SimData, group: String, key: String, vars: Dictionary, fallback: String) -> String:
	var g: Dictionary = (d.flavor.get("broadcast", {}) as Dictionary).get(group, {})
	var eid: String = st.era_id if st.era_id != "" else d.era_id
	var t: String = pick(_lines_for(g.get(key, {}), eid), st, "bc|%s|%s" % [group, key])
	return fill(t, vars) if t != "" else fallback


# ------------------------------------------------------------------------------------------ epilogue

## A short excerpt from a history of this outbreak written years later, and its citation in the era's
## style: {"text": "...", "cite": "From 'The Long Winter: A History of the Spanish Lady' (1934)"}.
## Uses the press nickname, the origin, the length, the death toll, the Cure and one notable event.
## Pure (state and data only, no RNG), so the results screen can call it at any time.
static func epilogue(st: SimState, d: SimData) -> Dictionary:
	var ep: Dictionary = d.flavor.get("epilogue", {})
	var eid: String = st.era_id if st.era_id != "" else d.era_id
	var outcome: String = "win" if st.status == "victory" else ("cure" if st.status == "defeat_countermeasure" else "burnout")
	var blk: Dictionary = ep.get(outcome, {})
	var v: Dictionary = _epilogue_vars(st, d, eid, outcome)
	# Two paths through a named start share a seed. Let the closing edition
	# reflect the file that survived, without quoting private correspondence.
	var story: Dictionary = st.flavor.get("story", {})
	var volume := str(story.get("volume", ""))
	var salt := ""
	var local := ""
	if story.get("completed", false) and ep.get("local", {}).has(volume):
		var key := volume + "/" + str(story.ending_id)
		salt = "|" + key
		local = str(ep.local.get(key, ep.local[volume]))
	var tpl: String = pick(_lines_for(blk.get("text", {}), eid), st, "ep_text" + salt)
	var unfinished := unfinished_register(st)
	if unfinished:
		tpl = "The record of {press} closes after {span}. {toll} {cure_line} There were still reports coming in from the field."
		if roundi(st.global_collapsed) > 1:
			v["toll"] = "The returns to date list {dead} deaths."
		v["cure_line"] = _closed_research(st, eid, v)
	elif outcome in ["cure", "burnout"] and not local.is_empty():
		tpl = pick(_lines_for(ep.get("local_close", {}), eid), st, "local_close" + salt)
		v["local"] = local
		if outcome == "burnout":
			v["cure_line"] = _closed_research(st, eid, v)
	elif outcome == "burnout":
		tpl = _last_register(st, eid)
		v["cure_line"] = _closed_research(st, eid, v)
	elif st.global_collapsed < 1.5:
		tpl = _no_dead(tpl, st.global_collapsed >= 0.5)
	var body: String = fill(fill(tpl, v), v)
	v["title"] = fill(pick(_lines_for(blk.get("titles", {}), eid), st, "ep_title" + salt), v)
	var cite: String = fill(pick(_lines_for(blk.get("cite", {}), eid), st, "ep_cite" + salt), v)
	if unfinished:
		cite = "From the unfinished register of %s (%d)" % [v.city, v.end_year]
	return {"text": body.strip_edges(), "cite": cite.strip_edges()}


## A final count cannot establish why the last case ended, who survived
## it or how long an institution took to respond. Keep the account local.
static func _last_register(st: SimState, era: String) -> String:
	var deaths := roundi(st.global_collapsed)
	if deaths < 2:
		var line := "There were no recorded deaths." if deaths == 0 else "One death was recorded."
		match era:
			"e1919":
				return "The ledger for {press} covers {span}, beginning in {origin}. " + line + " {cure_line} The clerk used the last page to try out a new pen."
			"e2019":
				return "The last bulletin on {press} ran for nine seconds. The story had lasted {span}. " + line + " {cure_line}"
			_:
				return "The final update on {press} came after {span}. " + line + " {cure_line} A copy of the first message from {origin} is still pinned above it."
	match era:
		"e1919":
			return "The final return on {press} was filed after {span}. The clerk ruled a line beneath the count of {dead} deaths. {cure_line}"
		"e2019":
			return "The newsroom kept both dates on the caption strip. Between the first report from {origin} and the last one, {span} had passed. {dead} people died. {cure_line}"
		_:
			return "The last entry in the file on {press} gives a count of {dead} deaths over {span}. {cure_line} Below it the reader is invited to turn on notifications."


static func _closed_research(st: SimState, era: String, values: Dictionary) -> String:
	if st.research_deployed:
		return "A release was logged on day %d." % int(values.cure_day)
	if st.research_mobilized:
		return "The laboratory return stood at %d per cent." % int(values.cure_pct) if era == "e1919" else "Work on the Cure stood at %d%%." % int(values.cure_pct)
	return "No work on a serum was commissioned." if era == "e1919" else "The Cure programme never opened."


## A plague that killed nobody (a harmless strain the Cure caught) must not read "killed 0 people":
## the death phrases in the history-book templates are rewritten before the numbers go in.
static func _no_dead(tpl: String, one: bool) -> String:
	var who: String = "one person" if one else "nobody"
	for r in [
		["killed {dead} people, {dead_pct}% of humanity", "killed " + who],
		["{dead} dead, {dead_pct} per cent of mankind", "one death" if one else "not a single death"],
		["killed {dead} people", "killed " + who],
		["killing {dead}", "killing " + who],
		["killed {dead}", "killed " + who],
		["at a cost of {dead} lives", "at a cost of one life" if one else "without a single death"],
		["{dead} deaths", "one death" if one else "no deaths"],
		["{dead} dead in", "one death in" if one else "no deaths in"],
		["{dead} died in", "One person died in" if one else "Nobody died in"],
	]:
		tpl = tpl.replace(str(r[0]), str(r[1]))
	return tpl


static func _epilogue_vars(st: SimState, d: SimData, eid: String, outcome: String) -> Dictionary:
	var ep: Dictionary = d.flavor.get("epilogue", {})
	var f: Dictionary = st.flavor
	var days: int = st.get_day()
	var tot: float = maxf(1.0, st.total_pop)
	var rid: String = st.starting_region_id
	var press: String = st.press_name if st.press_name != "" else st.strain_name
	var pl: Array = place(d, rid)
	var origin: String = d.news_name(rid)
	var start_y: int = st.start_year if st.start_year > 0 else 2026
	var v: Dictionary = {"press": press, "Press": _cap(press), "strain": st.strain_name, "origin": origin, "Origin": _cap(origin),
		"city": str(st.flavor.get("origin_city", pl[0])), "adj": str(pl[1]), "days": days, "span": _span_words(days),
		"dead": _count_words(st.global_collapsed), "dead_pct": int(round(st.global_collapsed / tot * 100.0)),
		"survivors": _count_words(st.global_unexposed + st.global_recovered), "cure_pct": int(floor(st.research_progress)),
		"cure_day": int(f.get("cure_day", days)),
		"year": start_y + days / 365 + 6 + roll(st, "ep_year") % 22, "end_year": int(st.date_parts(d.balance).year)}
	var deaths := roundi(st.global_collapsed)
	v["toll"] = "The final count was %s deaths." % v.dead
	if deaths < 2:
		v.toll = "There were no recorded deaths." if deaths == 0 else "One death was recorded."
	# who died last, after an extinction
	if outcome == "win":
		var lh: Dictionary = last_human(st, d)
		var lrid: String = str(lh.get("rid", rid))
		v["last"] = str(lh.get("who", "somebody"))
		v["last_place"] = d.news_name(lrid)
		v["last_city"] = str(place(d, lrid)[0])
	# how far the Cure got, in one sentence
	var ck: String = ""
	match outcome:
		"win":
			ck = "win_started" if st.research_mobilized else ("win_never" if st.research_discovered else "win_unseen")
		"cure":
			ck = "cure"
		_:
			ck = "burn_started" if st.research_mobilized else "burn_never"
	v["cure_line"] = fill(pick(_lines_for((ep.get("cure_lines", {}) as Dictionary).get(ck, {}), eid), st, "ep_cure"), v)
	v["notable"] = _notable(st, d, eid)
	return v


## One notable event from this campaign, as a phrase ("the fall of India on day 403"), chosen by hash among
## the ones that happened.
static func _notable(st: SimState, d: SimData, eid: String) -> String:
	var nb: Dictionary = (d.flavor.get("epilogue", {}) as Dictionary).get("notable", {})
	var f: Dictionary = st.flavor
	var cands: Array = []   # [key, vars]
	var cf: Dictionary = f.get("crowd_first", {})
	if not cf.is_empty() and nb.has("crowd_" + str(cf.get("key", ""))):
		var hr: String = str(cf.get("rid", ""))
		cands.append(["crowd_" + str(cf["key"]), {"host": d.news_name(hr) if hr != "" else "", "Host": _cap(d.news_name(hr)) if hr != "" else "", "day": int(cf.get("day", 0))}])
	if f.has("cure_lead_fell"):
		cands.append(["lab_fell", {"country": d.news_name(str(f["cure_lead_fell"]))}])
	if f.has("first_fall"):
		cands.append(["first_fall", {"country": d.news_name(str(f["first_fall"])), "day": int(f.get("first_fall_day", 0))}])
	# A desk can close without an announcement. Silence alone does not
	# establish a resignation or even that the office issued a bulletin.
	var office: Dictionary = f.get("official", {})
	if int(office.get("stage", 0)) >= 4 and office.has("last") and not st.research_deployed:
		cands.append(["official", {"country": d.news_name(st.starting_region_id)}])
	if f.has("ports_shut_day"):
		cands.append(["ports", {"day": int(f["ports_shut_day"])}])
	if f.has("air_shut_day") and eid != "e1919":
		cands.append(["air", {"day": int(f["air_shut_day"])}])
	var disc_t: int = int(st.milestones_triggered.get("discovered_tick", -1))
	# No discovery timestamp is not proof that an entire long campaign
	# went unnoticed. Keep this retrospective for a recorded late discovery.
	if disc_t / 6 >= 300:
		cands.append(["unseen", {"day": disc_t / 6}])
	if f.has("reach_all_day"):
		cands.append(["reach_all", {"day": int(f["reach_all_day"])}])
	if st.milestones_triggered.has("global_anarchy"):
		cands.append(["anarchy", {}])
	if st.milestones_triggered.has("world_mobilised"):
		cands.append(["mobilised", {"day": int(st.milestones_triggered["world_mobilised"]) / 6}])
	var options: Array = []
	for c in cands:
		if not _lines_for(nb.get(str(c[0]), {}), eid).is_empty():
			options.append(c)
	if options.is_empty():
		return str(pick(_lines_for(nb.get("default", {}), eid), st, "ep_notable_def"))
	var ch: Array = options[roll(st, "ep_notable") % options.size()]
	return fill(pick(_lines_for(nb.get(str(ch[0]), {}), eid), st, "ep_notable|" + str(ch[0])), ch[1])


const NUM_WORDS: Array = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
	"thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


static func _num_word(n: int) -> String:
	return str(NUM_WORDS[n]) if n >= 0 and n < NUM_WORDS.size() else str(n)


## "212 days", "seven months", "a year and five months", "two years".
static func _span_words(days: int) -> String:
	if days == 1:
		return "one day"
	if days < 45:
		return "%d days" % days
	var months: int = int(round(float(days) / 30.44))
	if months < 12:
		return "a month" if months <= 1 else "%s months" % _num_word(months)
	var years: int = months / 12
	var rem: int = months % 12
	var ys: String = "a year" if years == 1 else "%s years" % _num_word(years)
	if rem == 0:
		return ys
	return "%s and %s" % [ys, "a month" if rem == 1 else "%s months" % _num_word(rem)]


## A head count as a historian would write it: "2.1 billion", "640 million", "12.5 million", "85,000".
static func _count_words(v: float) -> String:
	if v >= 1.0e9:
		var b: String = "%.1f" % (v / 1.0e9)
		return (b.trim_suffix(".0")) + " billion"
	if v >= 1.0e8:
		return "%d million" % int(round(v / 1.0e6))
	if v >= 1.0e6:
		return ("%.1f" % (v / 1.0e6)).trim_suffix(".0") + " million"
	if v >= 1000.0:
		# to the nearest thousand (hundred below 10,000), with a thousands comma
		var n: int = int(round(v / 1000.0)) * 1000 if v >= 1.0e4 else int(round(v / 100.0)) * 100
		if n >= 1000000:
			return "a million"
		return "%d,%03d" % [n / 1000, n % 1000]
	return str(int(round(v)))
