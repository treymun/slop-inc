extends SceneTree

const Lab = preload("res://tests/foundations/Lab.gd")

const Office = preload("res://src/sim/CivicOffice.gd")
const Record = preload("res://src/sim/CampaignRecord.gd")
const Story = preload("res://src/sim/StoryCampaign.gd")
const OPEN = {"hall/light":"relay", "hall/crew":"return", "hall/name":"name", "hall/custody":"trust",
    "coast/berth":"bunks", "coast/wages":"pay", "coast/register":"correct", "coast/charter":"union"}
const LEASE = {"hall/light":"hall", "hall/crew":"lease", "hall/name":"omit", "hall/custody":"city",
    "coast/berth":"cargo", "coast/wages":"credit", "coast/register":"merge", "coast/charter":"company"}
var checks := 0
var failed := 0
var file: FileAccess


func _initialize():
    if not Lab.isolated():
        printerr("This regression test requires the isolated tests/run_foundations.py runner.")
        quit(1)
        return
    run.call_deferred()


func verify(ok, key):
    checks += 1
    if not ok:
        failed += 1
        if failed < 15: printerr("FAIL ",key)


func write(entry):
    file.store_line(JSON.stringify(entry))
    file.flush()


func play(era, policy):
    var e := SimEngine.new(SimData.get_shared())
    var data := {"era":era,"story_id":"world","seed":7712,"starting_region_id":"egy","civic":true,"civic_pilots_only":true,
        "civic_observer":policy.is_empty(),"difficulty_id":"standard"}
    e.start_new_campaign(data)
    var st := e.state
    var mode := "observer" if policy.is_empty() else ("public" if policy == OPEN else "leased")
    var schedule := []
    var path := "user://office-" + mode + ".json"
    var manual := 0
    var done := false
    var last := 0
    var gap := 0
    var altered := false
    var began := Time.get_ticks_usec()
    while st.status == "ongoing" and st.get_day() <= 310:
        var events := e.step_tick()
        if not Story.pending(st).is_empty():
            if Story.pending(st).get("kind") == "ending": Story.acknowledge(st)
            else: verify(Story.decide(e,0), "story")
        if events.any(func(ev):return ev.type=="civic_offer"):
            var b := Office.brief(st)
            verify(not b.is_empty(),"brief visible")
            gap = maxi(gap,st.get_day()-last)
            last = st.get_day()
            var key: String = b.default if policy.is_empty() else policy[b.id]
            var view = Office.preview(st,b.id,key)
            var intended = key
            if not view.enabled:
                key = b.default
                altered = true
            var issued := {"id":b.id,"day":st.get_day(),"choice":key,"preferred":intended,
                "enabled":b.options.filter(func(x):return x.enabled).map(func(x):return x.id)}
            if not policy.is_empty():
                var decision := e.resolve_civic(b.id,key)
                verify(decision.ok,"active choice " + era + " " + b.id)
                manual += 1
            schedule.append(issued)
        if st.tick in [31, 76, 109]:
            var written := SaveManager.save_campaign(path,st)
            verify(written.ok,"save midstream")
            var after := SaveManager.load_campaign(path)
            verify(after.ok and after.sim_state.civic == st.civic and after.sim_state.record == st.record, "resume")
            e.load_state(after.sim_state)
            st=e.state
        if st.tick % 180 == 0:
            await process_frame
        if st.civic.cases.hall.finished and st.civic.cases.coast.finished:
            done = true
            break
    var receipt := Office.summary(st)
    var ledger := Office.ledger(st)
    var public := Record.reports(st,{"kind":"civic"})
    var outcome := {"era":era,"policy":mode, "seed":data.seed,"final_day":st.get_day(),"elapsed":snappedf((Time.get_ticks_usec()-began)*0.000001,0.01),
        "closed":done,"substituted":altered,"choices":schedule,"manual":manual,"gap":gap,
        "held":ledger.size(),"published":public.size(),"evidence":Office.evidence(st).size(),
        "rail":receipt.cases.hall.agreement,"ferry":receipt.cases.coast.agreement,
        "routes":Office.routes(st).filter(func(x):return x.open).map(func(x):return x.id),
        "occupancy":[Office.place(st,"deu").guests,Office.place(st,"cze").guests,Office.place(st,"isl").guests],
        "hearings":receipt.calendar.size(), "rng":str(st.rng_state)}
    verify(done and st.status=="ongoing","completed both arcs")
    verify(schedule.size() == 8 and manual == (0 if policy.is_empty() else 8),"decisions")
    verify(ledger.size() >= 32 and gap <= 40, "consequences and pace")
    print("TRACE ",era," ",mode," day ",st.get_day()," ",outcome.rail," ",outcome.ferry, " ",outcome.elapsed,"s")
    write(outcome)
    return outcome


func run():

    var dest:=Lab.output_path("live.jsonl")
    file = FileAccess.open(dest, FileAccess.WRITE)
    for era in ["modern","e1919","e2019"]:
        var a = await play(era,OPEN)
        var b = await play(era,LEASE)
        var c = await play(era,{})
        verify(a.rng==b.rng and a.rng==c.rng, "separate civic RNG")
        verify(a.routes!=b.routes and a.occupancy!=b.occupancy,"different places")
        verify(a.choices[4].enabled!=b.choices[4].enabled,"later agency")
        verify(a.rail!=b.rail and a.ferry!=b.ferry and a.rail!=c.rail, "three outcomes")
    file.close()
    print("Integrated checks ",checks," failures ",failed)
    quit(1 if failed else 0)
