extends SceneTree

## godot --headless --path . --script res://tests/test_stories.gd
const Story = preload("res://src/sim/StoryCampaign.gd")
const Codes = preload("res://src/sim/ChallengeCode.gd")
var failures := 0
var routes := 0


func _initialize() -> void:
	_test.call_deferred()


func check(ok: bool, msg: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL  ", msg)


func _test() -> void:
	var data := SimData.get_shared()
	for id in Story.book().campaigns:
		var titles := {}
		var postscripts := {}
		for left in range(2):
			for right in range(2):
				var engine := SimEngine.new(data)
				var config := {"story_id": id, "starting_region_id": "deu", "seed": 8973, "archetype_id": "revenant" if id.begins_with("night_shift") else "bacteria"}
				engine.start_new_campaign(config)
				var witness: String = Story.book().campaigns[id].thread
				var first: Dictionary = engine.state.event_log[0]
				check(Story.pending(engine.state).get("thread") == witness, id + " missing private introduction")
				check(first.get("tag") == "pz" and first.text == engine.state.flavor.pz and not first.text.contains(witness), id + " public introduction")
				var prior := engine.state.rng_state
				check(Story.decide(engine, left), id + " opening")
				check(engine.state.rng_state == prior, "Opening spent RNG")
				# A JSON round-trip while waiting for the next episode.
				var fresh := SimEngine.new(data)
				fresh.load_state(SimState.from_dict(JSON.parse_string(JSON.stringify(engine.state.to_dict()))))
				for t in range(150):
					if not Story.pending(fresh.state).is_empty():
						break
					engine.step_tick()
					fresh.step_tick()
				check(fresh.state.rng_state == engine.state.rng_state, id + " RNG after resume")
				check(Story.pending(fresh.state).get("id") == Story.pending(engine.state).get("id"), id + " resume")
				check(Story.decide(fresh, right), id + " second choice")
				var st := fresh.state
				var s: Dictionary = st.flavor.story
				check(Story.pending(st).get("kind") == "ending", id + " missing ending")
				check(not Story.decide(fresh, 0), "Ending double-click")
				titles[s.ending] = true
				if id == "night_shift":
					check(st.global_risen == (9 if right == 0 else 0), "Uprising payoff")
					if s.ending_id == "blackout":
						for rid in ["deu", "aut", "cze"]:
							check(st.regions[rid].risen == 3, "No door in " + rid)
						check(st.regions_reached == 3, "Reach count")
					if s.ending_id == "loop":
						st.mp = 100
						st.ability_cooldown_ticks = 0
						check(fresh.use_active_ability() and st.global_risen == 18, "Camera 04 stopped working")
					check(is_equal_approx(st.global_unexposed + st.global_risen + st.global_active, st.total_pop), "Door broke population total")
				Story.acknowledge(st)
				check(Story.pending(st).is_empty(), "Ending not cleared")
				var points_before := st.mp
				for i in range(2):
					var lead := Story.clue(st)
					check(not lead.is_empty() and st.regions.has(lead.region_id), id + " invalid map lead")
					check(not Story.investigate(fresh, ""), "Empty country")
					check(Story.investigate(fresh, lead.region_id), "Trail dead end")
				check(st.mp == points_before + 4 and Story.clue(st).is_empty(), "Case reward")
				var postscript := str(s.get("postscript", ""))
				check(not postscript.is_empty() and s.history.back().text.contains(postscript), id + " postscript missing")
				postscripts[postscript] = true
				check(not Story.investigate(fresh, s.trail[1].region_id) and st.mp == points_before + 4, "Evidence paid twice")
				routes += 1
		check(titles.size() == 4, id + " does not have four unique endings")
		check(postscripts.size() == 4, id + " repeated a postscript")
	for era in ["modern", "e2019", "e1919"]:
		var engine := SimEngine.new(data)
		engine.start_new_campaign({"era": era, "story_id": "world"})
		for n in [1, 50, 100, 105, 230, 235]:
			engine.state.tick = n * 6
			Story.day(engine)
			if n in [100, 230]:
				check(Story.decide(engine, 0), era + " world bulletin")
		Story.conclude(engine, "defeat_countermeasure")
		var history: Array = engine.state.flavor.story.history
		check(history.back().id == "letter_return", era + " missing return")
		check(history.filter(func(it): return it.kind == "echo").size() == 2, era + " missing reply")
		if era == "e2019":
			check(history.back().text.contains("blue cardigan"), "Gran’s story missing")
	test_codes()
	print("Story test  ·  ", routes, " routes  ·  ", failures, " failures")
	quit(1 if failures > 0 else 0)


func test_codes() -> void:
	var raw := {"version": 1, "era": "modern", "seed": 123, "archetype_id": "bacteria", "difficulty_id": "standard",
		"strain_name": "Flywheel", "starting_region_id": "fra", "story_id": "community", "title": "A letter",
		"thread": "Rosé", "prompt": "What happens?", "left": "A", "right": "B", "first": "Blue", "second": "Gold"}
	var valid := Codes.decode(JSON.stringify(raw))
	check(valid.ok, "Valid import")
	if not valid.ok:
		return
	var code := Codes.encode(valid.cfg)
	var round_trip := Codes.decode(code)
	check(round_trip.ok and round_trip.cfg == valid.cfg, "Challenge not reversible")
	for seed_id in [-9007199254741217, -18, 0, 34123]:
		var copy: Dictionary = valid.cfg.duplicate(true)
		copy.seed = seed_id
		check(Codes.decode(Codes.encode(copy)).cfg.seed == seed_id, "Seed changed in challenge")
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign(round_trip.cfg)
	var before := e.state.mp
	check(Story.decide(e, 0) and e.state.mp == before + 3, "Imported reward")
	check(Story.pending(e.state).get("text") == "Blue", "Imported narrative ending")
	for bad in ["", "{}", "[]", "SLOP1-x", "null", "1".repeat(9000), "{\"version\":[]}", "{\"version\": {}}"]:
		check(not Codes.decode(bad).ok, "Invalid payload accepted")
	for k in ["version", "starting_region_id", "archetype_id", "difficulty_id", "seed", "title", "story_id", "modifier_ids"]:
		var bad := raw.duplicate(true)
		bad[k] = "not-a-valid-field".repeat(5)
		check(not Codes.decode(JSON.stringify(bad)).ok, "Invalid " + k)
	test_optional_fields(raw)


func test_optional_fields(raw: Dictionary) -> void:
	var branches := [
		{"left": "Open it", "right": "Post it", "first": "One", "second": "Two"},
		{"left": "Wait", "right": "Keep it", "first": "Three", "second": "Four"},
	]
	var trail := [
		{"title": "First stop", "region_id": "ita", "clue": "Rome", "text": "First evidence"},
		{"title": "Last stop", "region_id": "can", "clue": "Ottawa", "text": "Second evidence"},
	]
	for optional in [{"branches": branches}, {"trail": trail}, {"branches": branches, "trail": trail}]:
		var payload := raw.duplicate(true)
		payload.merge(optional)
		var decoded := Codes.decode(JSON.stringify(payload))
		check(decoded.ok, "Valid extended challenge rejected")
		if not decoded.ok:
			continue
		var cfg: Dictionary = decoded.cfg
		var code := Codes.encode(cfg)
		check(code.begins_with("SLOP1-") and code.length() <= Codes.LIMIT, "Wire format")
		check(Codes.decode(code).cfg == cfg, "Extended SLOP1 round-trip")
		check(Codes.decode(JSON.stringify(Codes.description(cfg))).cfg == cfg, "Extended JSON round-trip")
		if optional.size() == 2:
			advanced_playthrough(cfg)
	for bad in [{"branches": []}, {"branches": [branches[0]]}, {"branches": [1, 2]},
		{"trail": [trail[0], trail[0]]}, {"trail": [trail[0], "bad"]}, {"trail": {}},
		{"trail": [trail[0], {"clue": "A", "text": "B", "region_id": "bad-id", "title": "C"}]}]:
		var raw_bad := raw.duplicate(true)
		raw_bad.merge(bad)
		check(not Codes.decode(JSON.stringify(raw_bad)).ok, "Malformed optional fields accepted")
	var unicode := raw.duplicate(true)
	unicode["branches"] = branches
	unicode["trail"] = trail
	for opt in [unicode, branches[0], branches[1]]:
		opt.first = "🌍".repeat(200)
		opt.second = "🌎".repeat(200)
	unicode.prompt = "🌎".repeat(220)
	check(not Codes.decode(JSON.stringify(unicode)).ok, "Unshareable byte length accepted")


func advanced_playthrough(cfg: Dictionary) -> void:
	var lib := preload("res://src/core/WorldLibrary.gd").new()
	for a in range(2):
		for b in range(2):
			var e := SimEngine.new()
			e.start_new_campaign(cfg)
			check(Story.decide(e, a), "Community opening")
			check(Story.pending(e.state).is_empty(), "Follow-up should be delayed")
			e.state.tick = 6
			Story.day(e)
			e = _resume(e.state)
			e.state.tick = 24 * 6
			Story.day(e)
			check(Story.pending(e.state).get("kind") == "decision", "Missing second choice")
			check(Story.decide(e, b), "Community follow-up")
			check(Story.pending(e.state).text == ["One", "Two", "Three", "Four"][a * 2 + b], "Wrong ending")
			Story.acknowledge(e.state)
			check(Story.investigate(e, "ita"), "First map clue")
			e = _resume(e.state)
			check(Story.investigate(e, "can"), "Map clue did not survive load")
			for day in [36, 50, 100, 105, 230, 235]:
				e.state.tick = day * 6
				Story.day(e)
				if day == 100 or day == 230:
					check(Story.decide(e, a), "Community bulletin")
			Story.conclude(e, "defeat_countermeasure")
			# The rolling news wire may have overwritten every original item.
			e.state.event_log.clear()
			e = _resume(e.state)
			var reports := lib.reports_for(e.state)
			var history: Array = e.state.flavor.story.history
			# The simulation now retains the opening dispatch even without a HUD.
			check(reports.any(func(row): return row.get("tag") == "pz"), "Opening lost after wire cleared")
			var journal := reports.filter(func(row): return row.get("tag") in ["letter", "dispatch"])
			check(journal.size() == history.size(), "Lost a story in the archive")
			for row in history:
				var found := journal.filter(func(report): return report.event_id == row.event_id)
				check(found.size() == 1, "Archive missing or duplicating " + str(row.id))
				if found.size() == 1:
					for key in row:
						check(found[0].get(key) == row[key], "Published story changed " + str(row.id) + " " + key)
			check(journal.filter(func(row): return row.tag == "letter").size() >= 3, "Missing correspondence")
			check(lib.decision_log(e.state).size() == 4, "Wrong decision count for replay")
			var editions := lib.turning_points(e.state)
			check(editions.size() == 3 and editions[0].id == "start" and editions[1].kind == "decision" and editions[2].kind == "ending", "Replay editions lost the fork")
	print("Advanced community scenarios  ·  4 paths with maps and archived dispatches")


func _resume(st: SimState) -> SimEngine:
	var e := SimEngine.new()
	e.load_state(SimState.from_dict(JSON.parse_string(JSON.stringify(st.to_dict()))))
	return e
