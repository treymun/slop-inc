extends SceneTree

const Lab = preload("res://tests/foundations/Lab.gd")

var passed := 0
var failed := 0
var lab := OS.get_environment("FOUNDATION").replace("\\", "/")
var gs
var shelf
var first: SimState
var second: SimState


func _initialize():
    if not Lab.isolated():
        printerr("This regression test requires the isolated tests/run_foundations.py runner.")
        quit(1)
        return
    check_all.call_deferred()


func check(ok, text):
    if ok:
        passed += 1
    else:
        failed += 1
        printerr("FAIL ", text)


func text(path, contents):
    var f := FileAccess.open(path,FileAccess.WRITE)
    assert(f != null)
    assert(f.store_string(contents))
    f.close()


func check_all():


    gs = root.get_node("GameState")
    gs.settings.reduced_motion = true
    gs.settings.master_volume = 0.0
    shelf = gs.library
    var e := SimEngine.new(SimData.get_shared())
    e.start_new_campaign({"story_id":"world", "seed":7979, "starting_region_id":"deu"})
    first = SimState.from_dict(e.state.to_dict())
    for n in 18:
        e.step_tick()
    second = e.state
    interruptions()
    profiles()
    management()
    two_copies()
    legacy_branch()
    await awards()
    print("Commit and receipt checks ", passed, " failures ", failed)
    quit(1 if failed else 0)


func interruptions():
    assert(SaveManager.save_campaign("user://new.json", second).ok)
    var content := FileAccess.get_file_as_string("user://new.json")
    for stage in ["opened", "flushed", "verified", "rotated", "installed", "quarantined", "promoted"]:
        var path := "user://interrupted_" + str(stage) + ".json"
        assert(SaveManager.save_campaign(path, first).ok)
        var prior := FileAccess.get_sha256(path)
        if stage == "quarantined":
            assert(SaveManager.save_campaign(path, second).ok)
            text(path, "{bad")
        elif stage == "promoted":
            assert(DirAccess.rename_absolute(ProjectSettings.globalize_path(path), ProjectSettings.globalize_path(path + ".writing")) == OK)
        var halt := func(step): return step != stage
        var op := SaveManager.Store.commit(path, content, SaveManager.inspect_campaign(path), SaveManager._read_campaign, halt)
        check(not op.ok, stage + " interrupted")
        var found := SaveManager.load_campaign(path)
        check(found.ok and found.sim_state.tick == (18 if stage == "installed" else 0), stage + " last committed data")
        check(FileAccess.get_sha256(path + ".bak" if stage in ["rotated","installed","quarantined","promoted"] else path) == prior, stage + " old generation survives")
        check(SaveManager.save_campaign(path, second).ok, stage + " retry")
        check(SaveManager.load_campaign(path).sim_state.tick == 18, stage + " reopened")
    var target := "user://torn.json"
    text(target, content.replace('"day":3,', '"day":8,'))
    var torn := SaveManager.load_campaign(target)
    check(not torn.ok and torn.state == "damaged", "edited v4 header fails integrity")
    check(not SaveManager.save_campaign(target, first).ok, "do not overwrite a lone damaged generation")
    var newer := "user://future.json"
    text(newer, '{"save_version":999}')
    text(newer + ".bak", content)
    var expected := FileAccess.get_sha256(newer)
    check(not SaveManager.save_campaign(newer, first).ok and expected == FileAccess.get_sha256(newer), "newer campaign protected on write")
    var invalid: Dictionary = first.to_dict()
    invalid.schema_version = 2000
    var loaded := SaveManager._decode({"save_version":2,"sim_state":invalid})
    check(not loaded.ok and loaded.state == "future", "newer state protected")


func profiles():
    var path := "user://other.json"
    text(path, '{"schema_version":1,"custom":"retained","settings":{"unknown":true},"career":{"victories":26}}')
    var target := {"career":{"victories":27}, "settings":{"unknown":true}}
    check(SaveManager.save_profile(path,target).ok, "old profile upgraded")
    var doc := SaveManager.read_json(path)
    check(doc.custom == "retained" and doc.schema_version == 2, "profile extras preserved")
    text(path, '{"career":[]}')
    var loaded := SaveManager.load_profile(path)
    check(loaded.ok and loaded.state == "backup" and loaded.document.career.victories == 26, "malformed career rejected")
    check(SaveManager.save_profile(path,target).ok, "repair malformed profile")
    var damaged := FileAccess.get_sha256(path + ".damaged")
    text(path, '{"settings":"gone"}')
    check(SaveManager.save_profile(path,target).ok, "second repair")
    check(FileAccess.file_exists(path + ".damaged.1") and damaged == FileAccess.get_sha256(path + ".damaged"), "separate quarantines")
    text(path, '{"schema_version":999,"settings":{}}')
    var handle := FileAccess.get_sha256(path)
    check(not SaveManager.load_profile(path).ok and not SaveManager.save_profile(path, target).ok, "future profile protected")
    check(handle == FileAccess.get_sha256(path), "future profile untouched")


func management():
    check(shelf.start_run(first, {}).ok, "management source")
    var id = first.flavor.archive.id
    var path = shelf._slot_path(id)
    var timestamp = SaveManager.read_summary(path).saved_at
    check(shelf.rename_run(id, "  Le dernier train  ").ok, "rename active world")
    var row = shelf.list_runs(false)[0]
    check(row.label == "Le dernier train" and abs(row.saved_at - timestamp) < 0.001, "label retained, order unchanged")
    check(not shelf.rename_run(id, "one\ntwo").ok, "one-line title")
    check(not shelf.rename_run("../profile", "bad").ok, "path rejected")
    check(not shelf.rename_run(id, "x".repeat(61)).ok, "long title rejected")
    text(path,"{bad")
    var backup := FileAccess.get_sha256(path + ".bak")
    check(shelf.list_problems()[0].state == "backup", "backup identified")
    var result = shelf.export_problem(id,"user://exports")
    check(result.ok and result.count == 2, "export all generations")
    check(not shelf.export_problem(id,"user://exports").ok, "existing export protected")
    check(shelf.recover_run(id).ok and shelf.list_problems().is_empty(), "restore verified backup")
    check(backup == FileAccess.get_sha256(path + ".bak"), "preserve readable backup")
    var previous = gs.library
    gs.library = load("res://src/core/WorldLibrary.gd").new("user://blocked")
    text("user://blocked","not a folder")
    var st := SimState.from_dict(first.to_dict())
    st.status = "victory"
    var wins = gs.career.victories
    gs.record_campaign_result(st)
    check(gs.career.victories == wins and gs.archive_error != "", "failed archive awards no progress")
    gs.library = previous


func two_copies():
    var e := SimEngine.new(SimData.get_shared())
    e.start_new_campaign({"story_id":"world", "seed":12345, "starting_region_id":"egy"})
    assert(shelf.start_run(e.state, {}).ok)
    var id = e.state.flavor.archive.id
    var path = shelf._slot_path(id)
    for title in ["Bay window", "End of the pier"]:
        check(shelf.rename_run(id, title).ok, "rename without advancing")
    for i in 2:
        e.step_tick()
        check(shelf.save_run(e.state).ok, "post-rename routine save")
        check(e.state.flavor.archive.id == id and e.state.flavor.archive.label == "End of the pier", "rename stays on one slot")
    var earlier = shelf.open_run(id).sim_state
    var other = shelf.open_run(id).sim_state
    e.step_tick()
    check(shelf.save_run(e.state).ok, "newer session moves")
    check(shelf.rename_run(id, "The pier").ok, "a rename cannot hide later play")
    var prior := FileAccess.get_sha256(path)
    check(shelf.save_run(earlier).ok, "older session can leave safely")
    var recovered = earlier.flavor.archive.id
    check(recovered != id and shelf.open_run(recovered).sim_state.tick == 2, "retain older session separately")
    check(SaveManager.read_summary(shelf._slot_path(recovered)).label.begins_with("Recovered copy"), "visible copy in the library")
    check(shelf.save_run(earlier).ok and earlier.flavor.archive.id == recovered, "stable copy id")
    check(shelf.checkpoint(other,"On the quay").ok and other.flavor.archive.id != id, "separate stale checkpoint")
    check(shelf.save_run(other).ok and shelf.chapters_for(other)[0].ok, "new chapter accessible")
    check(prior == FileAccess.get_sha256(path) and shelf.open_run(id).sim_state.tick == 3, "no rollback of newer session")


func legacy_branch():
    # A sparse pre-receipt profile with an older single-slot campaign.
    text(gs.PROFILE_PATH, '{"schema_version":1,"career":{"campaigns_completed":7}}')
    gs.load_profile()
    check(gs.career.campaigns_completed == 7 and gs.save_profile().ok, "older profile upgraded in place")
    var path = shelf._slot_path("autosave")
    text(path, JSON.stringify({"save_version":2,"sim_state":second.to_dict()}))
    var parent = shelf.open_run("autosave").sim_state
    check(shelf.checkpoint(parent,"Waiting room").ok, "checkpoint an older save")
    check(shelf.save_run(parent).ok and parent.flavor.archive.id == "autosave", "upgrade original slot")
    var mark = parent.flavor.archive.bookmarks[0]
    var original := FileAccess.get_sha256(path)
    var fork = shelf.branch(parent, mark).sim_state
    var id = fork.flavor.archive.id
    var target = shelf._slot_path(id)
    check(id != "autosave" and fork.flavor.archive.parent == "autosave", "legacy checkpoint branch")
    assert(shelf.save_run(fork).ok)
    text(target, "{bad")
    var backup = shelf.open_run(id)
    check(backup.recovered and shelf.recover_run(id).ok, "repair a branch from the last verified generation")
    fork = backup.sim_state
    check(shelf.save_run(fork).ok and fork.flavor.archive.id == id, "repair is not a second session")
    var duplicate = shelf.open_run(id).sim_state
    for play in [fork, duplicate, fork]:
        play.status = "victory"
        play.end_tick = play.tick
        gs.record_campaign_result(play)
        check(play.flavor.archive.id == id and gs.career.campaigns_completed == 8, "same branch awards once")
    gs.load_profile()
    check(gs.career.campaigns_completed == 8 and gs.career.receipts.has(id), "one lasting receipt")
    check(original == FileAccess.get_sha256(path), "older original still intact after branch")


func awards():
    var total = gs.career.campaigns_completed
    for outcome in ["victory", "defeat_countermeasure", "defeat_burnout"]:
        var st := SimState.from_dict(second.to_dict())
        assert(shelf.start_run(st, {}).ok)
        st.status = outcome
        st.end_tick = st.tick
        st.final_score = 500
        var token = gs.Awards.key(st)
        if outcome == "defeat_countermeasure":
            # A complete world written just before the profile update.
            st.flavor.archive["completion_id"] = token
            check(gs.Awards.stage(shelf.root, st).ok, "intent prepared")
            check(shelf.save_run(st).ok, "world committed")
            gs.recover_awards()
            gs.recover_awards()
        else:
            gs.record_campaign_result(st)
        total += 1
        check(gs.career.campaigns_completed == total and gs.career.receipts.has(token), outcome + " award once")
        var earned = gs.career.duplicate(true)
        gs.record_campaign_result(st)
        check(gs.career == earned, outcome + " repeated completion")
        var reload = shelf.open_run(st.flavor.archive.id)
        check(reload.ok and reload.sim_state.status == outcome, "recorded outcome")
        for n in 2:
            gs.replay_run(reload.sim_state)
            await scene_changed
            for i in 3: await process_frame
            check(gs.career == earned and gs.newly_unlocked_modifiers.is_empty(), outcome + " read-only replay")
        gs.viewing_archive = false
    var extra := SimState.from_dict(second.to_dict())
    assert(shelf.start_run(extra, {}).ok)
    extra.status = "victory"
    extra.end_tick = extra.tick
    var old := FileAccess.get_file_as_string(gs.PROFILE_PATH)
    text(gs.PROFILE_PATH, '{"schema_version":999,"settings":{}}')
    gs.record_campaign_result(extra)
    check(gs.career.campaigns_completed == total and gs.archive_error != "", "profile refusal rolls back awards")
    text(gs.PROFILE_PATH, old)
    gs.load_profile()
    gs.recover_awards()
    check(gs.career.campaigns_completed == total + 1, "missed award recovered from paired intent")
    check(gs.Awards.pending(shelf.root).is_empty(), "no residual receipts")
