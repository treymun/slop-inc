extends RefCounted

## Portability boundary. A challenge is a small JSON description of a starting
## position and optional story text. Never deserialize Godot objects, paths or code.
const Story = preload("res://src/sim/StoryCampaign.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const PREFIX := "SLOP1-"
const LIMIT := 8192
const CHOICE_LIMITS := {"left": 28, "right": 28, "first": 200, "second": 200}
const LEAD_LIMITS := {"region_id": 12, "title": 36, "clue": 134, "text": 180}
## The workshop exposes only authored, finite contracts. Shared presets never
## supply arbitrary action dictionaries, scripts or unrestricted rewards.
const TERMS := {
	"advance":{"detail":"+3 DNA now", "dna":3},
	"retainer":{"detail":"+2 DNA now", "dna":2},
	"collect":{"detail":"Collect three tokens in 30 days for +6 DNA.",
		"contract":{"when":"collect","target":3,"days":30,"reward":6,"goal":"Collect three tokens"}},
	"wait":{"detail":"Wait 12 days for +5 DNA.",
		"contract":{"when":"days","target":12,"days":12,"reward":5,"goal":"Wait 12 days"}},
	"watch":{"detail":"Collect one token in 7 days for +4 DNA.",
		"contract":{"when":"collect","target":1,"days":7,"reward":4,"goal":"Collect one token"}},
	"quiet":{"detail":"Keep the account on file. No reward."}
}
const DEFAULT_TERMS := ["advance","collect","retainer","wait","retainer","wait"]
static var _atlases := {}


static func countries(era: String) -> Dictionary:
	var atlas := "era_1919/" if era == "e1919" else ""
	if not _atlases.has(atlas):
		var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/geo/" + atlas + "world_regions.json"))
		var items := {}
		for r in rows.regions:
			items[str(r.id)] = str(r.name)
		_atlases[atlas] = items
	return _atlases[atlas]


static func _safe(v: Variant, limit: int) -> bool:
	if not v is String or v.strip_edges() == "" or v.length() > limit:
		return false
	for i in range(v.length()):
		var code: int = v.unicode_at(i)
		if code < 32 or code in [127, 8232, 8233] or (code >= 8234 and code <= 8238):
			return false
	return true


static func _error(message: String) -> Dictionary:
	return {"ok": false, "error": message}


static func _pair(raw: Dictionary, key: String, limits: Dictionary) -> Dictionary:
	var rows: Variant = raw.get(key)
	if not rows is Array or rows.size() != 2:
		return _error("Expected two entries for " + key + ".")
	var pair := []
	for i in range(2):
		if not rows[i] is Dictionary:
			return _error("Check entry %d in %s." % [i + 1, key])
		var clean := {}
		for k in limits:
			if not _safe(rows[i].get(k), limits[k]):
				return _error("Check %s %d, %s (1–%d characters)." % [key, i + 1, k, limits[k]])
			clean[k] = rows[i][k].strip_edges()
		pair.append(clean)
	return {"ok": true, "rows": pair}


static func _validate(raw: Dictionary) -> Dictionary:
	if typeof(raw.get("version")) not in [TYPE_INT, TYPE_FLOAT] or raw.version != 1:
		return _error("Expected a version 1 challenge.")
	var data := SimData.get_shared()
	var fields := {"era": 12, "strain_name": 96, "archetype_id": 16, "difficulty_id": 16, "starting_region_id": 12, "story_id": 32}
	var cfg := {"skip_origin_picker": true}
	for k in fields:
		if not _safe(raw.get(k), fields[k]):
			return _error("Missing or invalid field  ·  " + k)
		cfg[k] = raw[k].strip_edges()
	if not data.balance.eras.has(cfg.era) or not countries(cfg.era).has(cfg.starting_region_id):
		return _error("That country is not on this era’s map.")
	if not data.archetype_by_id.has(cfg.archetype_id) or not data.balance.difficulties.has(cfg.difficulty_id):
		return _error("Unknown pathogen or difficulty.")
	var seed_value: Variant = raw.get("seed")
	if seed_value is String:
		if seed_value.length() > 20 or not seed_value.is_valid_int() or str(int(seed_value)) != seed_value:
			return _error("Use a whole number for the seed.")
	elif typeof(seed_value) not in [TYPE_INT, TYPE_FLOAT] or not is_finite(float(seed_value)) or absf(float(seed_value)) > 9007199254740991.0 or int(seed_value) != seed_value:
		return _error("Use a whole number for the seed.")
	cfg.seed = int(seed_value)
	var ids: Variant = raw.get("modifier_ids", [])
	if not ids is Array or ids.size() > 3:
		return _error("Use up to three genes.")
	var slots := []
	cfg.modifier_ids = []
	for id in ids:
		if not id is String or not data.modifier_by_id.has(id):
			return _error("Unknown gene.")
		var slot: String = data.modifier_by_id[id].slot
		if slots.has(slot):
			return _error("Use at most one gene from each group.")
		slots.append(slot)
		cfg.modifier_ids.append(id)
	for option in ["civic","cases"]:
		if raw.has(option) and not raw[option] is bool:
			return _error("Use true or false for " + option + ".")
	cfg["civic"] = raw.get("civic", false)
	cfg["cases"] = raw.get("cases", cfg.civic)
	if raw.has("civic_lead"):
		if raw.civic_lead not in ["hall","coast"]:
			return _error("Choose a civic opening in Berlin or the North Atlantic.")
		cfg["civic_lead"] = raw.civic_lead
	if raw.has("tape02"):
		if cfg.story_id != "night_shift_alt" or raw.tape02 not in Cases.WARDS:
			return _error("Invalid Tape 02 handover.")
		cfg["tape02"] = raw.tape02
	if cfg.story_id == "community":
		var limits := {"title": 40, "thread": 28, "prompt": 220}
		limits.merge(CHOICE_LIMITS)
		var text := {}
		for k in limits:
			if not _safe(raw.get(k), limits[k]):
				return _error("Check %s (1–%d characters)." % [k, limits[k]])
			text[k] = raw[k].strip_edges()
		if text.left == text.right or text.first == text.second:
			return _error("Use different choices and consequences for A and B.")
		if raw.has("branches"):
			var branches := _pair(raw, "branches", CHOICE_LIMITS)
			if not branches.ok:
				return branches
			for row in branches.rows:
				if row.left == row.right or row.first == row.second:
					return _error("Give each follow-up two different choices and outcomes.")
			text["branches"] = branches.rows
		if raw.has("trail"):
			var trail := _pair(raw, "trail", LEAD_LIMITS)
			if not trail.ok:
				return trail
			for row in trail.rows:
				if not countries(cfg.era).has(row.region_id):
					return _error("A clue points outside this era’s map.")
			if trail.rows[0].region_id == trail.rows[1].region_id:
				return _error("Choose a different country for each map clue.")
			text["trail"] = trail.rows
		if raw.has("workshop"):
			var design: Variant = raw.workshop
			if not design is Dictionary or not design.get("terms") is Array:
				return _error("Check the workshop terms.")
			var with_branches := text.has("branches")
			if design.terms.size() != (6 if with_branches else 2):
				return _error("Choose one term for each decision.")
			for term in design.terms:
				if not term is String or not TERMS.has(term):
					return _error("Unknown decision term.")
			var terms := {"terms":design.terms.duplicate()}
			if with_branches:
				var dates: Variant = design.get("days",[24,24])
				if not dates is Array or dates.size()!=2:
					return _error("Choose two follow-up dates.")
				terms["days"] = []
				for day in dates:
					if typeof(day) not in [TYPE_INT,TYPE_FLOAT] or not is_finite(float(day)) or day < 1 or day > 90 or int(day) != day:
						return _error("Follow-ups must be 1–90 days after the first choice.")
					terms.days.append(int(day))
			text["workshop"] = terms
		cfg.story_script = _script(text)
		# Check the canonical code too. Text within all field limits can still exceed
		# the byte limit when it contains many four-byte characters.
		if _pack(description(cfg)).length() > LIMIT:
			return _error("The share code exceeds 8192 characters. Shorten the story and try again.")
	elif cfg.story_id != "world":
		var catalogue := Cases.listing(cfg.story_id)
		var prior: bool = Story.book().campaigns.has(cfg.story_id)
		if catalogue.is_empty() and not prior:
			return _error("Unknown story. Check the game version.")
		if cfg.story_id.begins_with("night_shift") and (cfg.era != "modern" or cfg.archetype_id != "revenant" or cfg.starting_region_id != "deu"):
			return _error("Night Shift needs a modern Berlin start with the Revenant.")
		if not catalogue.is_empty():
			var base: Dictionary = catalogue.cfg
			if cfg.era != base.era or cfg.starting_region_id != base.starting_region_id:
				if not prior or cfg.cases:
					return _error("This case requires the original era and starting location.")
				cfg.cases = false
			elif not prior:
				cfg.cases = true
	else:
		# Older shared regular campaigns carried both switches by default.
		cfg.civic = false
		cfg.cases = false
		cfg.erase("civic_lead")
	return {"ok": true, "cfg": cfg, "error": ""}


static func _script(t: Dictionary) -> Dictionary:
	var options := [
		{"next": "first", "label": t.left, "detail": "+3 DNA now", "dna": 3},
		{"next": "second", "label": t.right, "detail": "Collect three tokens within 30 days for +6 DNA.",
			"contract": {"when": "collect", "target": 3, "days": 30, "reward": 6, "goal": "Collect three tokens"}}
	]
	var script := {"title": t.title, "thread": t.thread, "nodes": {
		"start": {"title": t.title, "text": t.prompt, "choices": options, "tape": "ev_discovered", "stamp": "Community  /  Opening"},
		"first": {"title": t.left, "text": t.first, "effect": options[0].detail, "tape": "ev_spread", "stamp": "Community  /  Edition A"},
		"second": {"title": t.right, "text": t.second, "effect": options[1].detail, "tape": "ev_lockdown", "stamp": "Community  /  Edition B"}
	}}
	if t.has("branches"):
		for i in range(2):
			var source: Dictionary = t.branches[i]
			var key := str(options[i].next)
			options[i]["delay"] = 24
			var scene: Dictionary = script.nodes[key]
			scene["stamp"] = "Community  /  Day 24"
			scene.erase("effect")
			var follow := [
				{"next": key + "_a", "label": source.left, "detail": "+2 DNA now", "dna": 2},
				{"next": key + "_b", "label": source.right, "detail": "Wait 12 days for +5 DNA.",
					"contract": {"when": "days", "target": 12, "days": 12, "reward": 5, "goal": "Wait 12 days"}}
			]
			scene["choices"] = follow
			for j in range(2):
				var outcome: Dictionary = follow[j]
				script.nodes[outcome.next] = {"title": outcome.label,
					"text": source.first if j == 0 else source.second, "effect": outcome.detail,
					"tape": "ev_research" if j == 0 else "ev_hospitals",
					"stamp": "Community  /  Edition " + ["A", "B"][i] + str(j + 1)}
	if t.has("workshop"):
		var edit: Dictionary = t.workshop
		script["workshop"] = edit.duplicate(true)
		for i in edit.terms.size():
			var section: String = ["start","first","second"][int(i/2)]
			var route: Dictionary = script.nodes[section].choices[i%2]
			route.erase("contract")
			route.erase("dna")
			route.merge(TERMS[edit.terms[i]].duplicate(true), true)
			var dest: Dictionary = script.nodes[route.next]
			if dest.has("choices"):
				route["delay"] = edit.days[i]
				dest["stamp"] = "Community  /  Day %d" % int(route.delay)
			else:
				dest.effect = route.detail
	if t.has("trail"):
		script["trail"] = t.trail
	return script


static func description(cfg: Dictionary) -> Dictionary:
	var raw := {"version": 1, "era": cfg.get("era", "modern"), "story_id": cfg.get("story_id", "world")}
	for key in ["strain_name", "archetype_id", "difficulty_id", "starting_region_id", "modifier_ids", "seed", "cases", "civic", "civic_lead", "tape02"]:
		if cfg.has(key):
			raw[key] = cfg[key]
	# Godot reads JSON numbers as floats. Preserve long seeds as signed decimal text.
	if raw.has("seed") and absf(float(raw.seed)) > 9007199254740991.0:
		raw.seed = str(raw.seed)
	if raw.story_id == "community":
		var data: Dictionary = cfg.get("story_script", {})
		var nodes: Dictionary = data.get("nodes", {})
		if nodes.has("start") and nodes.has("first") and nodes.has("second"):
			raw.merge({"title": data.title, "thread": data.thread, "prompt": nodes.start.text,
				"left": nodes.first.title, "right": nodes.second.title, "first": nodes.first.text, "second": nodes.second.text})
			if nodes.first.has("choices"):
				raw["branches"] = []
				for key in ["first", "second"]:
					var a: Dictionary = nodes.get(key + "_a", {})
					var b: Dictionary = nodes.get(key + "_b", {})
					if a.is_empty() or b.is_empty():
						return {}
					raw.branches.append({"left": a.title, "right": b.title, "first": a.text, "second": b.text})
			if data.has("workshop"):
				raw["workshop"] = data.workshop.duplicate(true)
			if data.has("trail"):
				raw["trail"] = data.trail.duplicate(true)
	return raw


static func encode(cfg: Dictionary) -> String:
	var raw := description(cfg)
	if not _validate(raw).ok:
		return ""
	return _pack(raw)


static func _pack(raw: Dictionary) -> String:
	# Legacy challenges did not carry feature flags. Preserve their exact
	# bytes, including near-limit authored stories with long signed seeds.
	if not raw.get("civic",false) and not raw.get("cases",false):
		raw.erase("civic")
		raw.erase("cases")
	return PREFIX + Marshalls.utf8_to_base64(JSON.stringify(raw))


static func decode(input: String) -> Dictionary:
	if input.length() > LIMIT or input.strip_edges().is_empty():
		return _error("Paste a challenge code or a short JSON description.")
	var payload := input.strip_edges()
	if payload.begins_with(PREFIX):
		payload = payload.substr(PREFIX.length())
		if payload.length() % 4 != 0 or payload.contains(" "):
			return _error("Incomplete challenge code.")
		for character in payload.trim_suffix("=").trim_suffix("="):
			if not "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".contains(character):
				return _error("Invalid challenge code.")
		var bytes := Marshalls.base64_to_raw(payload)
		if bytes.is_empty() or Marshalls.raw_to_base64(bytes) != payload:
			return _error("Invalid challenge code.")
		payload = bytes.get_string_from_utf8()
	var parser := JSON.new()
	if parser.parse(payload) != OK or not parser.data is Dictionary:
		return _error("Use a SLOP1 code or valid challenge JSON.")
	return _validate(parser.data)
