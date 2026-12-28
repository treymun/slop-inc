extends RefCounted

## Each item in the programme refers to one public filing, except the
## clearly marked blank, end card and replay of an interrupted item.
## Programme time is presentation time. This editor never advances play.
const Clock := preload("res://src/sim/StationClock.gd")
const Edition := preload("res://src/sim/SignalEdition.gd")
const Desk := preload("res://src/sim/SignalDesk.gd")
const Interview := preload("res://src/sim/SignalInterview.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const MAX_STORIES := 16
const PRESENTERS := {
	"e1919": ["E. Hart", "M. Bell"],
	"e2019": ["Nina Park", "Ravi Cole"],
	"modern": ["Jo Ellis", "Dee Morgan"],
}
const FLASHES := Edition.FLASHES


static func story_key(item: Dictionary) -> String:
	return Record.news_key(item)


static func is_breaking(item: Dictionary) -> bool:
	return Edition.alert(item)


## Compatibility entry point. Caller-supplied rows may be abbreviated,
## enriched or cached. The record, including its legacy adapter, is final.
static func build(st: SimState, _rows: Array, first: Dictionary = {}) -> Array:
	return programme(st, first).segments


static func programme(st: SimState, first: Dictionary = {}, through_tick := -1) -> Dictionary:
	var guide := Clock.guide(st, through_tick)
	var rows := Edition.reports(st, guide.tick)
	var selected := Edition.locate(rows, first)
	var order := Edition.choose(rows, guide, selected, MAX_STORIES)
	var list := []
	var cut_once := false
	var i := 0
	while i < order.size():
		var current: Dictionary = rows[order[i]]
		var next: Dictionary = rows[order[i+1]] if i + 1 < order.size() else {}
		var rewind := i > 0 and Edition.published(current) < Edition.published(rows[order[i - 1]])
		var item := _produce(st, rows, order[i], i, guide, rewind, false, selected < 0)
		# Recorded legacy editions can replay an original interruption. A
		# fresh bulletin may only cut in at the current publication tick.
		var flash := not next.is_empty() and is_breaking(next) and Edition.published(next) >= Edition.published(current)
		var current_flash := Edition.published(next) == int(guide.tick) or st.record.is_empty()
		if not cut_once and flash and current_flash and guide.live and not item.urgent and item.cues.size() >= 2 \
				and item.role not in ["interview", "advert"] and item.notice_cue == "":
			var interruption := _produce(st, rows, order[i+1], i+1, guide, false, true, false)
			interruption.interrupt = true
			var returning := _cut(item, guide.era)
			list.append_array([item, interruption, returning])
			cut_once = true
			i += 2
		else:
			list.append(item)
			i += 1
	if guide.closed:
		list.append(_card(st, guide))
	elif list.is_empty():
		list.append(_card(st, guide))
	elif selected < 0 and guide.live:
		# The regular close belongs to a surviving, staffed station only.
		# A lost transmission never produces a new spoken closing address.
		var final: Dictionary = list.back()
		if not final.urgent and not final.second and (guide.stations.is_empty() or guide.on_air > 0):
			_script(final.cues, Clock.cue_id(guide.era, "close"))
	return {"guide":guide, "segments":list}


static func _cut(item: Dictionary, era: String) -> Dictionary:
	var returning := item.duplicate(true)
	var split := maxi(1, int((item.cues.size() + 1) / 2))
	returning.cues = returning.cues.slice(split)
	var key := Clock.cue_id(era, "return") if not item.second else ""
	var lead := _cue(_return_line(era), "return", key)
	lead.speaker = returning.host
	returning.cues.push_front(lead)
	returning.voice_cue = key
	returning.returning = true
	returning.strap = Desk.strap(era, returning)
	if era == "modern": returning.chat = Desk.chat(returning, 0)
	item.cues = item.cues.slice(0, split)
	item["cut"] = true
	return returning


static func _return_line(era: String) -> String:
	match era:
		"e1919": return "The interruption is over. We return to our earlier reel."
		"e2019": return "Back to our earlier report. Here’s where we left off."
		_: return "Picking up the thread from before that update."


static func _introduction(era: String, name: String, interrupt: bool, rewind: bool, kind: String, report: Dictionary = {}, index: int = 0) -> String:
	if interrupt:
		match era:
			"e1919": return "Halt the projector. An urgent wire for the Gazette."
			"e2019": return "We interrupt World Report for this breaking bulletin."
			_: return "Let’s pause the feed. There’s a confirmed update at the desk."
	if rewind:
		match era:
			"e1919": return "We turn the reel back to an earlier edition."
			"e2019": return "For context, here’s the report as it first aired."
			_: return "I’m pulling up the earlier post. Check the date at the top."
	if is_breaking(report):
		match era:
			"e1919": return "%s with an urgent telegram for our readers." % name
			"e2019": return "%s at the news desk. Here’s what we can confirm." % name
			_: return "%s here. Let me put the original post on screen." % name
	if kind == "letter":
		var writer := str(report.get("thread", "")).strip_edges()
		if writer.is_empty() or writer.length() > 30:
			return "A letter from our files. These are the writer’s own words."
		return "A letter from %s, in their own words." % writer
	if kind == "decision":
		match era:
			"e1919": return "Our correspondent faced a choice. Here is the record."
			"e2019": return "Who made the call? Let’s look at the original account."
			_: return "You can see the choice in the log. I’ll read it out."
	if kind == "advert":
		return "From the advertising pages." if era == "e1919" else "And now, an advertisement from the archives."
	if index > 0 and str(report.get("tape", "")).begins_with("hi_"):
		match era:
			"e1919": return "Now showing, a scene from our world newsreel."
			"e2019": return "And now, the world in pictures."
			_: return "Let’s put that clip up. I’ll pin the date."
	if index > 0 and index % 3 == 1:
		match era:
			"e1919": return "From the day’s post, one item of particular note."
			"e2019": return "Elsewhere in this edition, a dispatch worth a closer look."
			_: return "One more from the desk. Here’s the full post."
	if index > 0:
		var day := int(report.get("day", 0))
		match era:
			"e1919": return "Day %d. The next dispatch reaches us by wire." % day
			"e2019": return "Back to %s for the next report." % name
			_: return "Scrolling to day %d. Here’s the entry in full." % day
	match era:
		"e1919": return "%s at the wire. Here is today’s dispatch." % name
		"e2019": return "This is %s with SNN World Report." % name
		_: return "You’re with %s. Let’s read the original report." % name


static func _cue(text: String, role := "caption", voice := "") -> Dictionary:
	var duration := clampf(0.6 + float(text.length()) / 15.0, 2.1, 6.0)
	return {"text":text, "duration":duration, "role":role, "voice_cue":voice, "voice_group":voice,
		"voice_text":text if not voice.is_empty() else "", "speaker":"", "part":0, "parts":1}


## The voice can span several caption cards. The complete verbatim line
## and its asset key occur on the first card only. Later cards keep its
## group key and speaker so the player can let the phrase finish.
static func _captions(out: Array, text: String, role := "caption", voice := "", speaker := "") -> void:
	var start := out.size()
	var beats: Array = Clock.cue(voice).get("beats", []) if voice != "" else []
	var rest := text
	for beat in beats:
		var at := rest.find(" " + str(beat.phrase))
		if at <= 0:
			out.resize(start)
			rest = text
			break
		out.append(_cue(rest.left(at), role))
		rest = rest.substr(at + 1)
	if out.size() > start:
		out.append(_cue(rest, role))
	else:
		var phrase := ""
		for word in text.replace("\n", " ").split(" ", false):
			if phrase.length() + word.length() > 71 and phrase != "":
				out.append(_cue(phrase, role))
				phrase = ""
			phrase = (phrase + " " + word).strip_edges()
			if phrase.length() >= 30 and word.right(1) in [".", "!", "?", "”", ",", ":"]:
				out.append(_cue(phrase, role))
				phrase = ""
		if not phrase.is_empty(): out.append(_cue(phrase, role))
	if not voice.is_empty() and Clock.cue(voice).get("text") != text: voice = ""
	for i in range(start, out.size()):
		var card: Dictionary = out[i]
		card.speaker = speaker
		if voice.is_empty(): continue
		card.voice_group = voice
		card.part = i - start
		card.parts = out.size() - start
		if i == start:
			card.voice_cue = voice
			card.voice_text = text


static func _script(cues: Array, id: String) -> void:
	var line := Clock.cue(id)
	if line.is_empty(): return
	var cue := _cue(line.text, line.role, id)
	cue.speaker = line.name
	cues.append(cue)


static func _open(item: Dictionary, guide: Dictionary, report: Dictionary, index: int, rewind: bool, automatic: bool) -> void:
	var era: String = guide.era
	var role := ""
	if not guide.live:
		if index == 0 or rewind: role = "rewind"
	elif item.interrupt:
		role = "flash"
	elif rewind:
		role = "rewind"
	elif automatic and index == 0 and (item.archive or not item.urgent):
		role = str(guide.now.id)
	elif item.role == "correction":
		role = "correction"
	elif not item.interview.is_empty():
		role = "interview"
	elif item.notice_cue != "":
		role = "reading"
	elif item.urgent and not item.archive:
		role = "alert"
	elif item.urgent and index == 0:
		role = "rewind"
	elif index == 0:
		role = "intro"
	elif item.tape != "" and not item.second:
		role = "recording"
	if not role.is_empty():
		var key := Clock.cue_id(era, role)
		_script(item.cues, key)
		var voice := Clock.cue(key)
		item.host = voice.name
		item.second = item.host == PRESENTERS[era][1]
	elif not guide.live or (item.archive and item.urgent):
		_captions(item.cues, "%s. %s." % [item.stamp, item.source], "archive")
	else:
		var text := Desk.local_lead(item, era)
		if text.is_empty(): text = _introduction(era, item.host, false, false, item.kind, report, index)
		_captions(item.cues, text, "lead")
	if role == str(guide.now.id):
		if not item.interview.is_empty(): _script(item.cues, Clock.cue_id(era, "interview"))
		elif item.notice_cue != "": _script(item.cues, Clock.cue_id(era, "reading"))
		elif item.role == "correction": _script(item.cues, Clock.cue_id(era, "correction"))
	if (index == 0 or rewind) and item.kind in ["advert","letter","decision"] and not item.urgent:
		item.cues.append(_cue(_introduction(era, item.host, false, false, item.kind, report, index), "source"))
	item.voice_cue = item.cues[0].voice_cue


## A one-off preview has the same verification boundary as the full edit.
static func make_segment(st: SimState, report: Dictionary, index: int, rewind: bool = false, interrupt: bool = false) -> Dictionary:
	var guide := Clock.guide(st)
	var rows := Edition.reports(st)
	var target := Edition.locate(rows, report)
	if target < 0: return _card(st, guide)
	var current := Edition.published(rows[target]) == int(guide.tick) or st.record.is_empty()
	return _produce(st, rows, target, index, guide, rewind, interrupt and current and guide.live and is_breaking(rows[target]), false)


static func _produce(st: SimState, rows: Array, target: int, index: int, guide: Dictionary, rewind: bool, interrupt: bool, automatic: bool) -> Dictionary:
	var raw: Dictionary = rows[target]
	var era: String = guide.era
	var item := Desk.byline(st, raw)
	var kind := str(raw.get("kind", "news"))
	var title := str(item.original_title)
	if title == "" or title == "NEWS": title = str(raw.get("thread", "World dispatch"))
	if SimData.get_shared().era_id == era: title = EraStyle.title(title)
	var tape := str(raw.get("tape", ""))
	if tape != "" and (not TapeMonitor.has_tape(tape) or (era == "e1919" and not TapeMonitor.has_film(tape))): tape = ""
	var urgent := is_breaking(raw)
	var second := urgent or (index % 4 == 2)
	var names: Array = PRESENTERS[era]
	var comparison := Edition.comparison(rows, target)
	var prior := Desk.byline(st, comparison.item) if not comparison.is_empty() else {}
	var relation := str(comparison.get("link", ""))
	var reply := Interview.excerpt(era, raw)
	var reader := Interview.reader(era, raw)
	var recorded := tape != "" or not reply.is_empty() or not reader.is_empty() or kind == "interview"
	var archive: bool = rewind or not guide.live or int(item.published_tick) < int(guide.tick)
	# Distinguish a live studio from the document it is reading. Only an
	# explicitly live source still on air can earn the field-live badge.
	var live: bool = not archive and not recorded and bool(raw.get("live", false))
	if item.station_id != "":
		live = live and bool(item.signal.get("on_air", false))
		if raw.get("outside", false): live = live and bool(item.signal.get("outside_live", false))
	item.merge({"id":story_key(raw), "title":title, "kind":kind, "tape":tape,
		"event_key":str(raw.get("event_key", "")), "choice":str(raw.get("choice", "")), "effect":str(raw.get("effect", "")),
		"cues":[], "host":names[1] if second else names[0], "second":second, "urgent":urgent, "chat":[],
		"archive":archive, "returning":false, "interrupt":interrupt, "live":live, "recorded":recorded,
		"signal_now":Clock.station(st, item.station_id, guide.tick), "reliability":str(raw.get("reliability", "unknown")),
		"role":Desk.tag(era, raw, urgent, index == 0, relation, reply), "interview":reply, "notice_cue":reader,
		"related_id":int(prior.get("event_id", 0)), "related":prior, "relation":relation, "voice_cue":""})
	item["strap"] = Desk.strap(era, item)
	item["disclaimer"] = Desk.disclaimer(era, item)
	_open(item, guide, raw, index, rewind, automatic)
	var summary := Desk.context(item, era)
	if summary != "": _captions(item.cues, summary, "context")
	_captions(item.cues, item.body if item.body.strip_edges() != "" else item.title, "notice" if reader != "" else "caption", reader, item.source if reader != "" else "")
	if item.choice != "": _captions(item.cues, "The decision was “%s”." % item.choice, "choice")
	if item.effect != "" and not item.body.contains(item.effect): _captions(item.cues, item.effect, "effect")
	if not reply.is_empty():
		_captions(item.cues, reply.question, "question", "", item.host)
		_captions(item.cues, reply.text, "answer", reply.voice_cue, reply.speaker)
	if era == "modern" and guide.live: item.chat = Desk.chat(item, index)
	return item


static func _card(st: SimState, guide: Dictionary) -> Dictionary:
	var closed := bool(guide.closed)
	var role := "signoff" if closed else "standby"
	var title := str(guide.signoff.get("title", "The world desk"))
	var text := str(guide.signoff.get("text", "No public dispatch is available for this edition."))
	var item := Desk.byline(st, {"tick":guide.tick, "title":title, "text":text})
	item.merge({"id":"station/%s/%d" % [role, guide.tick], "title":title, "kind":"signoff" if closed else "desk",
		"event_key":"", "tape":"", "choice":"", "effect":"", "cues":[_cue(text, role)], "host":"", "second":false,
		"urgent":false, "archive":not guide.live, "returning":false, "interrupt":false, "chat":[],
		"live":false, "recorded":false, "signal_now":{}, "reliability":"", "interview":{}, "notice_cue":"",
		"role":role, "related_id":0, "related":{}, "relation":"", "disclaimer":"", "voice_cue":""})
	item["strap"] = Desk.strap(guide.era, item)
	return item

