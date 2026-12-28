extends RefCounted

## Completed campaign receipts are the only writer. Reopening a world or
## taking a branch never grants another copy of an inherited delivery.
const Civic := preload("res://src/sim/CivicOffice.gd")
const Record := preload("res://src/sim/CampaignRecord.gd")
const DISTINCTIONS := {
	"receipt":["Under separate cover", "Receive a signed delivery on a duty you authorized."],
	"guarantee":["On their word", "Settle a regional hearing with another district’s guarantee."],
	"branch":["Pencil in the margin", "Finish a new timeline from a saved decision."],
	"return":["A seat for the journey home", "Negotiate an extended stay and bring the same crew home."],
	"pair":["The two originals", "Complete both public agreements with independent witnesses."],
	"circulation":["A hand in every port", "Collect receipts from three different field districts in one campaign."],
	"correction":["The erratum", "Correct an earlier account with a witnessed receipt."],
	"reopened":["Shutters up", "Reopen a private or withdrawn service with a home shift."],
	"community":["Poste restante", "Follow both clues in a community story."],
	"private":["The second copy", "Find evidence and reach a case conclusion in the same campaign."]
}
const SAMPLES := {
	"receipt":["A paper key","e1919"],
	"guarantee":["Clean feed","e2019"],
	"branch":["Time on loan","modern"]
}
const COUNTERS := ["signed","decisions","hearings","findings","returns","branches"]


static func observer(st: SimState) -> bool:
	var story: Dictionary = st.flavor.get("story",{})
	var cfg: Dictionary = st.flavor.get("archive",{}).get("config",{})
	return st.civic.get("observed",false) or st.civic.get("observer",false) or story.get("observed",false) \
		or story.get("observer",false) or cfg.get("observer",false) or cfg.get("case_observer",false) or cfg.get("civic_observer",false)


static func _card(st: SimState, row: Dictionary) -> Dictionary:
	var rid := str(row.get("region_id",""))
	var stamp := Civic.place(st,rid,int(row.tick))
	return {"title":row.get("title",""), "text":row.get("transcript",row.get("text","")),
		"source":row.get("source_id",""), "city":stamp.get("city",""), "rid":rid,
		"date":row.get("stamp",""), "event_id":row.event_id, "era":st.era_id,
		"slot":st.flavor.get("archive",{}).get("id",""), "day":row.day}


static func issue(st: SimState) -> Dictionary:
	if st.status=="ongoing" or st.is_tutorial or observer(st):
		return {}
	var archive: Dictionary = st.flavor.get("archive",{})
	var cursor := int(st.record.get("parent_cursor",0))
	var forms := {"version":1, "seals":[], "districts":{}, "counts":{}, "case":{},
		"slot":archive.get("id",""), "era":st.era_id, "date":st.get_date_string(SimData.get_shared().balance)}
	for k in COUNTERS: forms.counts[k]=0
	var marks := {}
	if archive.has("branch_label") and cursor>0:
		marks["branch"]=true
		forms.counts.branches=1
	var extended := {}
	for row in Civic.ledger(st):
		if row.event_id<=cursor or row.get("automatic",false):
			continue
		var chain := str(row.get("chain",""))
		match row.get("moment",""):
			"decision":
				forms.counts.decisions+=1
				if row.get("choice_id")=="extend":
					extended[chain]=true
				elif row.get("choice_id") in ["return","transfer","away"]:
					extended.erase(chain)
			"delivery":
				var source := Record.get_event(st,int(row.get("caused_by",0)),true)
				if source.get("automatic",false) or source.get("moment")!="decision": continue
				forms.counts.signed+=1
				marks["receipt"]=true
				if row.has("corrects"): marks["correction"]=true
				if chain not in ["hall","coast"] and not forms.districts.has(chain):
					forms.districts[chain]=_card(st,row)
				if row.get("duty")=="home":
					var old := Civic.place(st,row.region_id,maxi(0,int(row.tick)-1))
					if old.get("access") in ["company","licensed","withdrawn"]:
						marks["reopened"]=true
			"hearing":
				forms.counts.hearings+=1
				if row.get("result")=="shared": marks["guarantee"]=true
			"return":
				forms.counts.returns+=1
				if extended.has(chain):
					marks["return"]=true
				extended.erase(chain)
	if forms.districts.size()>=3: marks["circulation"]=true
	if st.civic.has("cases") and st.civic.cases.coast.agreement=="public" and st.civic.cases.hall.agreement=="public":
		if st.civic.jobs.any(func(x):return x.get("settled_event",0)>cursor and not x.automatic):
			marks["pair"]=true
	var s: Dictionary = st.flavor.get("story",{})
	var evidence := 0
	var outcome := false
	for row in s.get("history",[]):
		if int(row.get("event_id",0))<=cursor or row.get("automatic",false): continue
		if row.get("kind")=="evidence":
			evidence+=1
		elif row.get("kind")=="ending":
			outcome=true
	forms.counts.findings=evidence
	if s.get("id")=="community" and evidence>=2:
		marks["community"]=true
	elif outcome and s.get("ending_id","") not in ["","cut"] and s.get("id","") not in ["","community","world"]:
		forms["case"]={"id":s.id,"ending":s.ending_id,"title":s.get("ending",""),"edition":int(s.get("edition",7))}
		if evidence>0: marks["private"]=true
	for id in DISTINCTIONS:
		if marks.has(id):
			forms.seals.append(id)
	return forms


## Called within GameState's checked profile transaction, after deduplication.
static func credit(career: Dictionary, forms: Dictionary) -> void:
	if forms.get("version")!=1:
		return
	var book: Dictionary = career.get("recollections",{})
	for key in ["seals","districts","counts","cases"]:
		if not book.get(key) is Dictionary: book[key]={}
	for id in forms.get("seals",[]):
		if not DISTINCTIONS.has(id): continue
		var mark: Dictionary = book.seals.get(id,{"count":0,"slot":forms.slot,"era":forms.era,"date":forms.date})
		mark.count=int(mark.count)+1
		book.seals[id]=mark
	for id in forms.get("districts",{}):
		if not book.districts.has(id):
			book.districts[id]=forms.districts[id].duplicate(true)
	for k in COUNTERS:
		book.counts[k]=int(book.counts.get(k,0))+int(forms.get("counts",{}).get(k,0))
	var casefile: Dictionary = forms.get("case",{})
	if not casefile.is_empty():
		var key := "%s/%s" % [casefile.id,casefile.ending]
		book.cases[key]={"title":casefile.title,"slot":forms.slot,"edition":casefile.edition,"date":forms.date}
	career["recollections"]=book


static func unlocked(career: Dictionary, id: String) -> bool:
	return career.get("recollections",{}).get("seals",{}).has(id)


static func sample(career: Dictionary, id: String) -> Dictionary:
	if not SAMPLES.has(id) or not unlocked(career,id): return {}
	var examples: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/events/recovered_drafts.json"))
	var first: Dictionary = examples[id]
	first.merge({"version":1,"story_id":"community","civic":true,"cases":true,"title":SAMPLES[id][0],
		"era":SAMPLES[id][1],"archetype_id":"bacteria","difficulty_id":"standard","modifier_ids":[]})
	return first
