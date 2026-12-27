extends SceneTree

const Lab = preload("res://tests/foundations/Lab.gd")

const Record = preload("res://src/sim/CampaignRecord.gd")
const Stories = preload("res://src/sim/StoryCampaign.gd")
const Library = preload("res://src/core/WorldLibrary.gd")
var failed := 0
var passed := 0


func _initialize():
    if not Lab.isolated():
        printerr("This regression test requires the isolated tests/run_foundations.py runner.")
        quit(1)
        return
    run.call_deferred()


func check(ok, key):
    if ok:
        passed += 1
    else:
        failed += 1
        printerr("FAIL ", key)


func run():

    var data := SimData.get_shared()
    for era in ["modern","e2019","e1919"]:
        var e := SimEngine.new(data)
        var cfg := {"era":era,"story_id":"world","starting_region_id":"deu","seed":1204}
        e.start_new_campaign(cfg)
        var st := e.state
        var lib := Library.new("user://test-" + era)
        check(lib.start_run(st,cfg).ok,"start")
        var first: Dictionary = st.record.events[0]
        check(first.get("tag") == "pz" and first.era_id == era and first.event_id == 1, "opening tags")
        var before := st.rng_state
        var fields := {"kind":"dispatch","region_id":"deu","title":"Édition du soir","text":"A second copy arrived.",
            "event_key":"night_train","source_id":"bureau","station_id":"lamp","witness_ids":["A", "B"],
            "reliability":"disputed","transcript":"The lock has changed."}
        var a := e.post_report(fields)
        var b := e.post_report(fields)
        check(a != b and a == 2 and b == 3, "same tick local IDs")
        fields.text = "An editor rewrote this description."
        check(Record.get_event(st,a).text == "A second copy arrived.", "save as filed")
        check(Record.attach_media(st,a,"ns_relay",{"frame":17}), "attach a clip")
        check(not Record.attach_media(st,a,"other"), "protect the recording")
        var clip := Record.get_event(st,a)
        clip.cue.frame = 0
        check(Record.get_event(st,a).cue.frame == 17 and not Record.get_event(st,b).has("tape"), "no accidental same-day match")
        check(Record.append(st,{"kind":"correction","corrects":1984}) == 0,"unknown source")
        var letter := e.post_report({"visibility":"private","text":"For the family"})
        check(Record.get_event(st,letter).is_empty() and Record.get_event(st,letter,true).text == "For the family","private letter")
        var delayed := e.post_report({"kind":"correction","corrects":b,"occurred_tick":0,"published_tick":6,
            "station_id":"lamp","region_id":"deu","title":"Correction","text":"It was the wrong key."})
        var lost := e.post_report({"published_tick":6,"station_id":"other","title":"Hold","live":true})
        check(Record.get_event(st,delayed).is_empty() and Record.reports(st,{"corrects":b}).is_empty(),"embargo")
        check(Record.change_station(st,"other",{"on_air":true},a),"relay active")
        check(Record.change_place(st,"deu",{"lights":"on","doors":{"hall":true}},a),"place active")
        check(not Record.change_place(st,"zzz",{"lights":"off"}),"outside atlas")
        check(before == st.rng_state, "no simulation RNG")
        e.step_tick()
        var earlier := e.post_report({"region_id":"deu","text":"Faster filing."})
        check(Record.change_station(st,"other",{"on_air":false},earlier),"relay closes")
        check(Record.change_place(st,"deu",{"lights":"off"},earlier),"power failure")
        check(Record.place(st,"deu",0).lights == "on" and Record.place(st,"deu").lights == "off","place lookup")
        check(Record.place(st,"deu").doors.hall,"local state persisted")
        check(Record.station(st,"other",0).on_air and not Record.station(st,"other",1).on_air,"past station")
        check(lib.checkpoint(st,"Before correction").ok,"chapter")
        check(lib.save_run(st).ok,"saved")
        var reread = lib.open_run(st.flavor.archive.id)
        check(reread.ok and reread.sim_state.record == st.record,"exact record round trip")
        var resumed := SimEngine.new(data)
        resumed.load_state(reread.sim_state)
        for i in 5:
            var events := e.step_tick()
            resumed.step_tick()
            check(e.state.record == resumed.state.record and e.state.rng_state == resumed.state.rng_state, "pending replay %d" % i)
            if i == 4:
                check(events.filter(func(ev): return ev.get("entry",{}).get("event_id") == delayed).size() == 1, "one live publication")
        check(Record.get_event(st,delayed).corrects == b and Record.get_event(st,delayed).published_tick == 6,"corrected original")
        check(Record.get_event(st,lost).is_empty() and Record.get_event(st,lost,true).withheld,"outage interruption")
        check(Record.reports(st,{"through_tick":5,"corrects":b}).is_empty(),"historical view")
        var release = Record.reports(st,{"region_id":"deu"}).map(func(x):return x.event_id)
        var actual = Record.reports(st,{"region_id":"deu","order":"occurred"}).map(func(x):return x.event_id)
        check(release.find(delayed) > release.find(earlier) and actual.find(delayed) < actual.find(earlier),"two chronologies")
        check(Record.get_event(st,delayed).stamp == st.get_date_string(data.balance), "era calendar")
        var chapter: Dictionary = lib.chapters_for(st)[0]
        check(chapter.ok, "verified chapter")
        var branch = lib.branch(st,chapter.point).sim_state
        check(branch.tick == 1 and branch.record.parent_cursor == earlier, "branch cursor")
        check(Record.get_event(branch,a) == Record.get_event(st,a),"inherited identity")
        check(Record.change_station(branch,"other",{"on_air":true},a),"alternative reopening")
        var alt := SimEngine.new(data)
        alt.load_state(branch)
        for i in 5: alt.step_tick()
        check(not Record.get_event(branch,lost).is_empty() and Record.get_event(st,lost).is_empty(), "separate outcomes")
        for i in 170:
            e.post_report({"title":"Edition", "text":str(i), "region_id":"deu"})
        check(st.event_log.size() == 140 and lib.reports_for(st).size() >= 175, "headless wire survives HUD")
        check(Record.get_event(st,a).witness_ids == ["A","B"],"named witnesses")
        e._conclude("victory","Synthetic recording test")
        check(not Record.station(st,"lamp").on_air,"terminal station")
        check(Record.station(st,"lamp",0).get("on_air",true),"archive station")
        var dead := e.post_report({"station_id":"lamp","live":true,"title":"Impossible call"})
        check(Record.get_event(st,dead).is_empty(), "no impossible live call")
        check(not Record.get_event(st,a).is_empty(), "recorded source survives")
        var newer: Dictionary = st.to_dict()
        newer.record.version = 999
        check(SaveManager._decode({"save_version":2,"sim_state":newer}).state == "future","future record protected")
        var missing: Dictionary = st.to_dict()
        missing.record.events.remove_at(1)
        check(not SaveManager._decode({"save_version":2,"sim_state":missing}).ok, "invalid event gap")
    var case := SimEngine.new(data)
    case.start_new_campaign({"era":"modern", "story_id":"night_shift", "starting_region_id":"deu", "archetype_id":"revenant"})
    check(Stories.decide(case,0),"story")
    var action: Dictionary = case.state.action_log.back()
    var item := Record.get_event(case.state,action.event_id)
    check(item.choice == action.choice and item.effect == action.effect and item.action_id == action.action_id,"choice separate from copy")
    var ticker: Dictionary = case.state.event_log.filter(func(row):return row.get("event_id") == action.event_id)[0]
    check(ticker.text == item.wire_text and item.text != item.wire_text,"published cut separate from full text")
    check(Library.new().full_report(case.state,ticker) == item, "event-based resolution")
    print("Statement checks ",passed," failures ",failed)
    quit(1 if failed else 0)
