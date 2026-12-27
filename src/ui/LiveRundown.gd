extends RefCounted

## A broadcast is an edit of this campaign's journal. Timing, presenters and viewer
## questions are scripted. Every headline, date, recorded choice and clip comes from
## a filed item. The running game owns the clock and is never advanced by the player.
const MAX_STORIES := 16
const PRESENTERS := {
	"e1919": ["E. Hart", "M. Bell"],
	"e2019": ["Nina Park", "Ravi Cole"],
	"modern": ["Jo Ellis", "Dee Morgan"],
}
const FLASHES := ["SPREAD ALERT", "DISEASE DISCOVERED", "WORLD MOBILISED", "CURE MOBILIZED",
	"LOCKDOWN", "GLOBAL ANARCHY", "NATION COLLAPSED", "NATIONS COLLAPSING", "NO SAFE HARBOURS"]

## Recurring viewers notice details in the actual dispatch. Only answer with a
## detail the player has already seen in this item, never one from a later branch.
const STREAM_REPLIES := {
	"night_shift/start": ["May 1997, four years before she was born",
		["kai.wav", "Hold on. Is the date at the top wrong? I’m seeing 1997."],
		["snn.verify", "May 1997 is the date on Mara’s tape. The top bar dates the post."],
		["lowlight", "Four years before she was born. I had to read that twice."]],
	"night_shift/tv": ["Mara calls the studio",
		["nocturne", "Is it the producer asking them to freeze the picture?"],
		["snn.verify", "That’s Mara on the studio line. She wants a closer look at her badge."],
		["lin", "Someone grab that frame, please."]],
	"night_shift/badge": ["14 March 2055",
		["lowlight", "I got 2025 on that badge. Did anyone get a sharper frame?"],
		["snn.verify", "The desk read it back. The badge says 14 March 2055."],
		["kai.wav", "Going to need a minute with that."]],
	"night_shift_alt/start": ["The kettle on its screen",
		["nocturne", "She uploaded it again?"],
		["snn.verify", "Mara turned off her phone. The picture is on the porter’s television."],
		["sunny_17", "What’s with the kettle?"]],
	"greenland_zero/start": ["one out at sea and one under the ferry terminal",
		["arlo", "People keep saying the call came from the ferry."],
		["snn.verify", "The call gave two positions. One at sea, one under the terminal."],
		["moss.mov", "Under it? I missed that word."]],
	"east_asian_drift/start": ["a street demolished in 1998",
		["sol.n", "So the destination board said 1998?"],
		["snn.verify", "1998 is when the street came down. We don’t have the date on the board."],
		["lea", "That makes the directions a bit tricky."]],
	"madagascar_spores/start": ["a sealed cargo container",
		["moss.mov", "Did anyone actually see the forest?"],
		["snn.verify", "The forest is listed on the manifest. Vola heard rain through the seal."],
		["arlo", "I’d love to read that shipping label."]],
	"silent_passengers/start": ["the names of her childhood friends",
		["lin", "So Bia met her friends at arrivals?"],
		["snn.verify", "Their names appeared on the board. We can’t place them in the hall."],
		["sunny_17", "Who’s calling the suitcase?"]],
	"layover/start": ["The other leaves last Sunday",
		["lea", "Autocorrect? Did you mean next Sunday?"],
		["snn.verify", "We checked the copy. It really does say last Sunday."],
		["sol.n", "And the same flight number. I’d miss them both."]],
}


static func story_key(item: Dictionary) -> String:
	return "%d|%s|%s|%s|%s" % [int(item.get("tick", item.get("day", 0) * 6)), item.get("title", ""),
		item.get("region_id", ""), item.get("text", ""), item.get("id", "")]


static func is_breaking(item: Dictionary) -> bool:
	return str(item.get("kind", "")) in ["alert", "collapse", "outcome"] \
		or str(item.get("title", "")).to_upper() in FLASHES or str(item.get("tag", "")) == "breaking"


static func _useful(e: Dictionary) -> bool:
	return str(e.get("title", "")).strip_edges() != "" or str(e.get("text", e.get("body", ""))).strip_edges() != ""


static func _insert(items: Dictionary, raw: Dictionary, st: SimState) -> void:
	if not _useful(raw) or int(raw.get("day", 0)) > st.get_day() or int(raw.get("tick", 0)) > st.tick:
		return
	var key := story_key(raw)
	if not items.has(key):
		items[key] = raw.duplicate(true)
		return
	# A press wire, an archive entry and a tape may all describe the same report.
	# Prefer the richest version of each field without adding a second broadcast.
	var kept: Dictionary = items[key]
	for field in ["title", "text", "region_id", "tape", "stamp", "choice", "effect"]:
		if str(kept.get(field, "")) == "" and raw.has(field):
			kept[field] = raw[field]


static func build(st: SimState, rows: Array, first: Dictionary = {}) -> Array:
	var files := {}
	for e in rows:
		_insert(files, e, st)
	for e in st.flavor.get("footage", {}).values():
		_insert(files, e, st)
	_insert(files, first, st)
	if files.is_empty():
		# A fresh world or an older save may not have a filed headline yet.
		_insert(files, {"tick": st.tick, "day": st.get_day(), "kind": "desk", "title": "The world desk",
			"text": "The desk is open. No dispatch has been filed for this campaign yet."}, st)
	var lead := story_key(first) if not first.is_empty() else ""
	var rows_by_tick := {}
	for raw in files.values():
		var ticks := int(raw.get("tick", raw.get("day", 0) * 6))
		if not rows_by_tick.has(ticks):
			rows_by_tick[ticks] = []
		rows_by_tick[ticks].append(raw)
	var ticks := rows_by_tick.keys()
	ticks.sort()
	var ordered := []
	for t in ticks:
		ordered.append_array(rows_by_tick[t])
	var selected := []
	var limit := MAX_STORIES - int(files.has(lead))
	var extra := []
	# Lead with the item the player opened. Include recent clips and high-priority
	# reports first, then quiet features and correspondence in their original order.
	for i in range(ordered.size() - 1, -1, -1):
		var row: Dictionary = ordered[i]
		if story_key(row) == lead:
			continue
		if (is_breaking(row) or str(row.get("tape", "")) != "" or row.has("choice")) and selected.size() < 11:
			selected.append(i)
		else:
			extra.append(i)
	for i in extra:
		if selected.size() >= limit:
			break
		selected.append(i)
	selected.sort()
	var lineup := []
	if files.has(lead):
		lineup.append(files[lead])
	for i in selected:
		lineup.append(ordered[i])
	# A real flash cuts into an ordinary segment. Resume its second half after
	# the flash, explicitly marking the return to the earlier report.
	var aired := []
	var cut_once := false
	var i := 0
	while i < lineup.size():
		var current: Dictionary = lineup[i]
		var next: Dictionary = lineup[i + 1] if i + 1 < lineup.size() else {}
		var previous_day := int(lineup[i - 1].get("day", 0)) if i > 0 else 0
		var segment := make_segment(st, current, i, int(current.get("day", 0)) < previous_day)
		if not cut_once and not is_breaking(current) and is_breaking(next) \
				and int(next.get("day", 0)) >= int(current.get("day", 0)) and segment.cues.size() >= 2:
			var returning := segment.duplicate(true)
			var split := maxi(1, int((segment.cues.size() + 1) / 2))
			returning.cues = returning.cues.slice(split)
			returning.cues.push_front(_cue(_return_line(st.era_id)))
			returning["returning"] = true
			returning["archive"] = false
			if st.era_id == "modern":
				returning.chat = [
					["moss.mov", "Did I lose the stream? We were just on that story."],
					["snn.verify", "You’re caught up. We’ve gone back to the %s report." % returning.stamp],
					["kai.wav", "Okay, that’s where we left off."],
				]
			segment.cues = segment.cues.slice(0, split)
			segment["cut"] = true
			var interruption := make_segment(st, next, i + 1, false, true)
			interruption["interrupt"] = true
			aired.append_array([segment, interruption, returning])
			cut_once = true
			i += 2
		else:
			aired.append(segment)
			i += 1
	return aired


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


static func _cue(text: String) -> Dictionary:
	return {"text": text, "duration": clampf(0.6 + float(text.length()) / 15.0, 2.1, 6.0)}


## Speaker captions are timed in short phrases, separately from the original article.
static func _captions(out: Array, text: String) -> void:
	var phrase := ""
	for word in text.replace("\n", " ").split(" ", false):
		if phrase.length() + word.length() > 71 and phrase != "":
			out.append(_cue(phrase))
			phrase = ""
		phrase = (phrase + " " + word).strip_edges()
		if phrase.length() >= 30 and word.right(1) in [".", "!", "?", "”", ",", ":"]:
			out.append(_cue(phrase))
			phrase = ""
	if not phrase.is_empty():
		out.append(_cue(phrase))


static func make_segment(st: SimState, report: Dictionary, index: int, rewind: bool = false, interrupt: bool = false) -> Dictionary:
	var urgent := is_breaking(report)
	var kind := str(report.get("kind", "news"))
	var names: Array = PRESENTERS.get(st.era_id, PRESENTERS.modern)
	var second := urgent or (index % 4 == 2)
	var host := str(names[1] if second else names[0])
	var day := int(report.get("day", int(report.get("tick", 0)) / 6))
	var calendar := SimState.new()
	calendar.start_year = st.start_year
	calendar.tick = day * 6
	var sd := SimData.get_shared()
	var stamp := str(report.get("stamp", ""))
	if TapeMonitor.stamp_parts(stamp).is_empty():
		stamp = calendar.get_date_string(sd.balance)
	var title := str(report.get("title", "")).strip_edges()
	if title == "" or title == "NEWS":
		title = str(report.get("thread", "World dispatch"))
	title = EraStyle.title(title)
	var body := str(report.get("text", report.get("body", ""))).strip_edges()
	var choice := str(report.get("choice", ""))
	var effect := str(report.get("effect", ""))
	var place := str(report.get("region_id", ""))
	var place_name := sd.news_name(place) if sd.region_by_id.has(place) else ""
	var source := str(report.get("thread", ""))
	if source.is_empty():
		source = place_name if place_name != "" else "World desk"
	var tape := str(report.get("tape", ""))
	if tape != "" and (not TapeMonitor.has_tape(tape) or (st.era_id == "e1919" and not TapeMonitor.has_film(tape))):
		tape = ""
	var opening := _introduction(st.era_id, host, interrupt, rewind, kind, report, index)
	var cues := [_cue(opening)]
	if index == 0 and not urgent and not rewind and kind in ["letter", "decision", "advert"]:
		cues.push_front(_cue(_introduction(st.era_id, host, false, false, "news")))
	_captions(cues, body if not body.is_empty() else title)
	if choice != "":
		_captions(cues, "The decision was “%s”." % choice)
	if not effect.is_empty() and not body.contains(effect):
		_captions(cues, effect)
	var chat := []
	if st.era_id == "modern":
		var key := str(st.flavor.get("story", {}).get("id", "")) + "/" + str(report.get("id", ""))
		var discussion: Array = STREAM_REPLIES.get(key, [])
		if not discussion.is_empty() and body.contains(discussion[0]):
			chat = discussion.slice(1)
		else:
			chat = _responses(day, stamp, kind, tape, index, source, choice)
	return {"id": story_key(report), "title": title, "body": body, "choice": choice, "effect": effect, "source": source,
		"day": day, "stamp": stamp, "kind": kind, "region_id": place, "tape": tape, "cues": cues, "host": host,
		"second": second, "urgent": urgent, "archive": rewind, "returning": false, "interrupt": false,
		"chat": chat}


static func _responses(day: int, date: String, kind: String, tape: String, index: int, source: String, choice: String) -> Array:
	# Questions refer only to the current caption, source and date. The desk avoids
	# pretending that a report's posting date proves when its pictures were taken.
	var lines := [
		["moss.mov", "Is that the original upload or a repost?"],
		["snn.verify", "The desk filed this on %s. That’s the report date." % date],
		["kai.wav", "Pin the date, please. The replays look just like the live feed."],
	]
	if choice != "" and choice.length() < 56:
		lines = [
			["nocturne", "Are we still voting on this one?"],
			["snn.verify", "The decision is already on file. “%s”" % choice],
			["lea", "I’d love to see how the other choice played out."],
		]
	elif kind == "letter":
		lines = [
			["sol.n", "Did that come from the newsroom?"],
			["snn.verify", "It’s a personal letter, filed on day %d." % day],
			["lea", "Glad we got to hear it in their own words."],
		]
	elif kind == "advert":
		lines = [
			["cabler", "Is this an official announcement?"],
			["snn.verify", "This item ran in the advertising section on %s." % date],
			["sol.n", "Ah. I missed the label."],
		]
	elif source != "World desk" and source.length() <= 32 and index % 2 == 1:
		lines = [
			["newsroomcat", "The screenshot I saw cut off the source."],
			["snn.verify", "The original file reads “%s” and is dated %s." % [source, date]],
			["moss.mov", "Leaving this here so I can find the original again."],
		]
	elif tape != "" and index % 2 == 0:
		lines = [
			["lowlight", "Wait. Is that happening on camera right now?"],
			["snn.verify", "That’s recorded footage. The date on our report is %s." % date],
			["sunny_17", "The timestamp was throwing me off. Thanks."],
		]
	elif tape == "" and index % 2 == 0:
		lines = [
			["lin", "Is that a camera feed?"],
			["snn.verify", "It’s an illustration. We have a written report for day %d." % day],
			["arlo", "Keeping captions on for this."],
		]
	elif index % 3 == 0:
		lines = [
			["kiwi", "Which day did this come through?"],
			["snn.verify", "Day %d. The full entry is in the bulletin desk." % day],
			["sam_here", "Saving that. Hard to keep the dates straight."],
		]
	return lines
