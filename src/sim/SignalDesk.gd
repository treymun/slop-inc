extends RefCounted

## Copy can be shortened for a strap. A reporter's words always air
## verbatim. Every reply below points at something on the public page.
const Clock := preload("res://src/sim/StationClock.gd")
const Edition := preload("res://src/sim/SignalEdition.gd")
const Interview := preload("res://src/sim/SignalInterview.gd")
const CREDIT := {"e1919": "Gazette office", "e2019": "World desk", "modern": "SNN desk"}


static func _short(text: String, size: int = 70) -> String:
	var line := text.replace("\n", " ").strip_edges()
	if line.length() <= size: return line
	var end := line.left(size).rfind(" ")
	return line.left(end if end > size / 2 else size).strip_edges() + "…"


static func _headline(title: String, text: String) -> String:
	if title.to_upper() not in ["", "NEWS", "WORLD", "WORLD DISPATCH", "ADVERT", "ECONOMY", "FROM THE LAB",
			"A LETTER HOME", "A TEXT MESSAGE", "A POST", "REGIONAL DESK", "SERVICE UPDATE", "LOCAL WIRE"]:
		return _short(title)
	var excerpt := text.get_slice(". ", 0).strip_edges()
	if excerpt.length() < 14: excerpt = text
	return _short(excerpt) if not excerpt.is_empty() else title


static func byline(st: SimState, row: Dictionary) -> Dictionary:
	var file_tick := Edition.published(row)
	var desk := str(row.get("station_id", ""))
	var reception := Clock.station(st, desk, file_tick)
	var city := str(row.get("city", reception.get("city", "")))
	var rid := str(row.get("region_id", ""))
	var source := str(row.get("source", row.get("thread", ""))).strip_edges()
	if source.is_empty():
		var data := SimData.get_shared()
		if not city.is_empty():
			source = city
		elif data.era_id == st.era_id and data.region_by_id.has(rid):
			source = data.news_name(rid)
		else:
			source = CREDIT.get(st.era_id, "World desk")
	var original := str(row.get("title", "")).strip_edges()
	var body := str(row.get("text", row.get("body", "")))
	# A delayed report may carry a separate date in its contents. The
	# clock above it always marks publication, never a private receipt.
	return {"event_id":int(row.get("event_id", 0)), "published_tick":file_tick,
		"occurred_tick":int(row.get("occurred_tick", file_tick)), "day":file_tick / 6,
		"stamp":Clock.stamp(st, file_tick), "time":Clock.time(file_tick),
		"source":source, "source_id":str(row.get("source_id", "")), "station_id":desk,
		"city":city, "region_id":rid, "original_title":original,
		"headline":_headline(original, body), "body":body, "signal":reception,
		"notice_kind":str(row.get("notice_kind", ""))}


static func tag(era: String, row: Dictionary, urgent: bool, first: bool, link: String, reply: Dictionary) -> String:
	var kind := str(row.get("kind", ""))
	if kind == "correction" or row.has("corrects"): return "correction"
	if kind == "advert": return "advert"
	if not reply.is_empty() or kind == "interview": return "interview"
	if urgent: return "flash"
	if link in ["service", "case", "caused_by", "bureau"]: return "update"
	if kind == "letter" or row.has("notice_key") or not Interview.reader(era, row).is_empty(): return "reaction"
	return "lead" if first else "report"


static func strap(era: String, item: Dictionary) -> String:
	var old := era == "e1919"
	var cable := era == "e2019"
	if item.returning: return "Reel resumed" if old else ("Back to the report" if cable else "Thread resumed")
	match item.role:
		"correction": return "Erratum" if old else ("Correction" if cable else "Corrected post")
		"interview": return "Interview in print" if old else "Recorded interview"
		"advert": return "Advertising pages" if old else "Advertisement"
		"update": return "Further particulars" if old else ("Follow-up report" if cable else "Follow-up")
		"signoff": return "End of reel" if old else "End of coverage"
		"standby": return "Awaiting copy" if old else "No reports"
	if item.notice_cue != "": return "Public notice" if old else "Recorded reading"
	if item.kind == "letter": return "Correspondence" if old else ("Personal account" if cable else "Public post")
	if item.archive: return "Earlier edition" if old else ("From the archive" if cable else "Earlier post")
	if item.urgent: return "Urgent wire" if old else ("News alert" if cable else "New filing")
	if item.live: return "By wire" if old else ("At the bureau" if cable else "At the desk")
	return "From the file" if old else ("In the news" if cable else "On record")


static func disclaimer(era: String, item: Dictionary) -> String:
	if item.role == "advert": return "Paid notice" if era == "e1919" else "Advertising copy"
	if item.role == "correction": return "Earlier report amended" if item.relation == "corrects" else "Correction on file"
	if item.reliability in ["unverified", "disputed", "rumour", "unconfirmed"]:
		return "Unconfirmed account"
	if item.relation == "disputes": return "Accounts differ"
	if item.role == "interview": return "On the record" if era == "e1919" else "Recorded with permission"
	if item.notice_cue != "": return "Read from the published notice"
	if item.tape != "": return "The date above belongs to the report"
	if item.occurred_tick < item.published_tick: return "Filed later"
	if item.archive: return "As filed on day %d" % item.day
	return ""


static func local_lead(item: Dictionary, era: String) -> String:
	var source := str(item.source)
	if source.is_empty() or source.length() > 34: return ""
	if item.kind == "case":
		match era:
			"e1919": return "From the notice book. Signed, %s." % source
			"e2019": return "This statement came to us from %s." % source
			_: return "Look at the byline on this one. It’s from %s." % source
	if item.kind == "civic" and item.city != "":
		match era:
			"e1919": return "From our %s office, by wire." % item.city
			"e2019": return "Over to the %s desk for the local account." % item.city
			_: return "Here’s the post from %s. Day %d." % [item.city, item.day]
	if item.notice_kind != "" and item.city != "":
		match era:
			"e1919": return "Notice to callers at %s." % item.city
			"e2019": return "A service bulletin from %s." % item.city
			_: return "%s, day %d. This is the notice as filed." % [item.city, item.day]
	return ""


static func _status(key: String) -> String:
	match key:
		"closed": return "the office was closed"
		"restored": return "the office admitted the public"
		"limited": return "entry to the office was restricted"
		"line_back": return "public bookings were open"
		"reserved": return "only company bookings were taken"
		"strike": return "the crew had withdrawn"
		"suspended": return "the service was suspended"
	return ""


static func context(item: Dictionary, era: String) -> String:
	var prior: Dictionary = item.related
	if prior.is_empty(): return ""
	match item.relation:
		"corrects":
			return "This amends the notice of %s." % prior.stamp if era == "e1919" else "This corrects the report filed on %s." % prior.stamp
		"disputes":
			return "This account differs from the one filed on %s." % prior.stamp
		"service":
			var condition := _status(prior.notice_kind)
			if condition == "": return ""
			match era:
				"e1919": return "At the date of our last circular, %s, %s." % [prior.stamp,condition]
				"e2019": return "In the bulletin on day %d, %s. Here’s the update." % [prior.day,condition]
				_: return "On day %d, %s. Check the newer post." % [prior.day,condition]
		"case":
			if prior.source == item.source: return "An earlier statement from this desk ran on day %d." % prior.day
	return ""


static func chat(item: Dictionary, index: int) -> Array:
	var date := str(item.stamp)
	var source := _short(item.source, 32)
	var stamp := "Day %d" % item.day
	if item.returning:
		return [["moss.mov", "Weren’t we in the middle of another post?"], ["snn.verify", "Yes. Back to the %s report." % date], ["kai.wav", "I’ve got my place now, thanks."]]
	if item.role == "correction" and item.relation == "corrects":
		return [["lin", "Which post are they correcting?"], ["snn.verify", "The one filed on %s." % item.related.stamp], ["kiwi", "Going to send this with the old screenshot."]]
	if item.relation == "disputes":
		return [["nocturne", "These two don’t agree."], ["snn.verify", "They’re separate accounts. Compare the sources."], ["sol.n", "Leaving both dates in my notes."]]
	if not item.interview.is_empty():
		return [["arlo", "Is the booking desk on here right now?"], ["snn.verify", "It’s a recorded answer from %s." % item.interview.city], ["kai.wav", "That’s the bit I needed. Thanks."]]
	if item.notice_cue != "":
		return [["moss.mov", "Was that a call or a written notice?"], ["snn.verify", "A reading of the notice from %s." % source], ["lea", "The attribution’s useful."]]
	if item.reliability in ["unverified","unconfirmed","rumour","disputed"]:
		return [["sol.n", "Has that been confirmed?"], ["snn.verify", "We don’t have confirmation in this filing."], ["kiwi", "I’ll wait before passing it on."]]
	if item.kind == "advert":
		return [["cabler", "Is this an official announcement?"], ["snn.verify", "No. It ran in the advertising section."], ["sol.n", "Missed the label. Thanks."]]
	if item.relation == "service":
		return [["sunny_17", "I saved a different notice for this one."], ["snn.verify", "Check the date. The previous filing was on %s." % item.related.stamp], ["moss.mov", "I’ll pin both, in order."]]
	if item.notice_kind != "":
		var was := _status(item.notice_kind)
		if was != "":
			return [["moss.mov", "Does that apply everywhere?"], ["snn.verify", "%s says %s on day %d." % [source,was,item.day]], ["lea", "I’ll keep the name on this one."]]
	if item.occurred_tick < item.published_tick:
		return [["lin", "Which date are we looking at?"], ["snn.verify", "Publication. It reached the public file on %s." % date], ["lea", "I thought that was when it happened."]]
	if item.kind == "letter":
		return [["sol.n", "Did that come from the newsroom?"], ["snn.verify", "It’s a personal account filed on day %d." % item.day], ["lea", "Glad we got it in their words."]]
	if item.tape != "":
		return [["lowlight", "Are we seeing that happen now?"], ["snn.verify", "Recorded footage. The date belongs to the post."], ["kai.wav", "The clock on the picture threw me."]]
	match index % 4:
		0: return [["newsroomcat", "My screenshot cropped the byline."], ["snn.verify", "From %s, %s." % [source,date]], ["moss.mov", "Keeping this one with the date."]]
		1: return [["kiwi", "Which day did this come through?"], ["snn.verify", "%s. The full entry is in the bulletin desk." % stamp], ["sam_here", "Saved. I’d lost track."]]
		2: return [["lea", "Is this the whole story?"], ["snn.verify", "It’s the filing we have for %s." % date], ["sol.n", "I’ll look in the archive."]]
		_: return [["sunny_17", "Was this sent in writing?"], ["snn.verify", "We’re reading the filed report."], ["arlo", "Leaving captions on."]]

