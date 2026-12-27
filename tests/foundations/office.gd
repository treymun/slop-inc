extends SceneTree

const Lab = preload("res://tests/foundations/Lab.gd")

const Office = preload("res://src/sim/CivicOffice.gd")
const Record = preload("res://src/sim/CampaignRecord.gd")
const Library = preload("res://src/core/WorldLibrary.gd")
const OPEN = {"hall/light":"relay", "hall/crew":"return", "hall/name":"name", "hall/custody":"trust",
        "coast/berth":"bunks", "coast/wages":"pay", "coast/register":"correct", "coast/charter":"union"}
const EXCLUSIVE = {"hall/light":"hall", "hall/crew":"lease", "hall/name":"omit", "hall/custody":"city",
        "coast/berth":"cargo", "coast/wages":"credit", "coast/register":"merge", "coast/charter":"company"}
var checked := 0
var failed := 0
var used := {}
var nr := 0
var profile := ""


func _initialize():
    if not Lab.isolated():
        printerr("This regression test requires the isolated tests/run_foundations.py runner.")
        quit(1)
        return
    run.call_deferred()


func verify(condition, key):
    checked += 1
    if not condition:
        failed += 1
        if failed < 15: printerr("FAIL ", key)


func start(era: String, lead: String = "hall", observer: bool = false):
    var e := SimEngine.new(SimData.get_shared())
    var cfg := {"era":era,"seed":66613,"story_id":"world","civic":true,"civic_pilots_only":true,"civic_lead":lead,
        "civic_observer":observer,"starting_region_id":"deu" if lead == "hall" else "grl"}
    e.start_new_campaign(cfg)
    verify(Office.enabled(e.state), "enabled")
    verify(Office.stations(e.state).size() == 6, "station count")
    var lines = Office.routes(e.state)
    verify(lines.size() == 6 and lines.filter(func(x):return x.charted and x.open).size() == 6, "geographic links " + era)
    return e


func step(e: SimEngine):
    e.state.tick += 1
    e.last_events.clear()
    Office.step(e)


func to(e: SimEngine, tick: int):
    while e.state.tick < tick:
        step(e)


func resume(e: SimEngine):
    nr += 1
    var file := "user://continuation-%d.json" % nr
    var before = e.state
    var write := SaveManager.save_campaign(file,before)
    verify(write.ok,"write in flight")
    var fresh := SaveManager.load_campaign(file)
    verify(fresh.ok, "open in flight")
    var restored := SimEngine.new(SimData.get_shared())
    restored.load_state(fresh.sim_state)
    verify(restored.state.record == before.record and restored.state.civic == before.civic, "exact continuation")
    return restored


func cycle(era:String, plan:Dictionary, lead:String = "hall", observer:bool=false):
    var e = start(era, lead, observer)
    var st: SimState = e.state
    var seen := {}
    var last_day = 0
    var max_gap = 0
    var rng = st.rng_state
    for t in 2400:
        step(e)
        if not st.civic.pending.is_empty() and not seen.has(st.civic.pending.id):
            var brief := Office.brief(st)
            seen[brief.id] = true
            max_gap = maxi(max_gap, st.get_day()-last_day)
            last_day = st.get_day()
            var previous := st.to_dict()
            verify(brief.speaker != "" and brief.role != "" and brief.text.length() > 50 and not brief.text.contains("{"), "source")
            verify(brief.options.size() == 3 and brief.deadline_tick > st.tick and brief.remaining_ticks > 0, "deadline and alternate")
            verify(brief.options.filter(func(x):return x.default).size() == 1,"one default")
            for option in brief.options:
                verify(not option.has("reply") and not option.has("settlement") and not option.now.contains("{"),"no spoiler")
                verify(Office.preview(st, brief.id, option.id,option.destination) == option, "preview reproducible")
                verify(Office.preview(st, brief.id, option.id,"wrong").is_empty(), "invalid destination")
                if not option.enabled:
                    verify(option.reason != "" and not e.resolve_civic(brief.id,option.id).ok, "disabled action")
            verify(previous == st.to_dict(),"inspection has no side effects")
            if observer:
                verify(not e.resolve_civic(brief.id,brief.default).ok,"observer blocks manual decisions")
                continue
            var choice: String = plan[brief.id]
            var preview = Office.preview(st,brief.id,choice)
            var action: Dictionary = e.resolve_civic(brief.id, choice, preview.destination)
            verify(action.ok, era + " " + brief.id + " " + choice + " " + str(action.error))
            if action.ok:
                used[choice] = true
                var row := Record.get_event(st,action.event_id,true)
                verify(row.choice_id == choice and row.action_id == st.action_log.size(), "choice issued once")
                verify(not e.resolve_civic(brief.id,choice).ok, "double submission")
                verify(not action.events.is_empty() and action.events.back().type=="civic_change", "host events")
        if st.civic.cases.hall.finished and st.civic.cases.coast.finished:
            break
    var digest = Office.summary(st)
    verify(seen.size() == 8, "eight requests")
    verify(st.civic.jobs.size()==8 and digest.commitments.is_empty(), "eight settled duties")
    verify(Office.evidence(st).size()==8, "eight receipts")
    verify(st.civic.calendar.size() >= 7, "monthly reconciliation")
    verify(st.rng_state == rng and max_gap <= 40, "pacing & independent rng")
    verify(Office.next_tick(st) == -1, "idle after last")
    verify(st.action_log.size() == (0 if observer else 8), "player actions count")
    for row in digest.calendar:
        var date = st.date_parts(e.data.balance, int(row.tick / 6))
        verify(date.day == 1, "first day of calendar month")
    var headlines = {}
    for row in Office.ledger(st):
        verify(not row.text.contains("{") and (not row.has("caused_by") or row.caused_by < row.event_id),"causal link")
        headlines[row.event_id] = row
    for job in st.civic.jobs:
        verify(headlines[job.reply_event].caused_by == job.event_id and headlines[job.settled_event].caused_by == job.reply_event,"paired arrival and hearing")
        verify(job.automatic == observer, "default identified")
        if observer: verify(not headlines[job.event_id].has("action_id"), "no fictitious action")
    print("Office ",era, " ",lead," ", "observer" if observer else "active"," max_gap ",max_gap,
        " final ",st.get_day()," ",digest.cases.hall.agreement," ",digest.cases.coast.agreement)
    return e


func failed_route():
    var e = start("modern")
    var st:SimState = e.state
    to(e,30)
    var order = Office.brief(st)
    verify(Office.place(st,"deu").open, "original hall")
    st.regions.cze.land_open=false
    verify(not e.resolve_civic(order.id,"relay").ok, "revalidate at click")
    st.regions.cze.land_open=true
    verify(e.resolve_civic(order.id,"relay").ok, "can issue after re-opening")
    var job = st.civic.jobs[0]
    verify(not Office.place(st,"deu").open and Office.place(st,"deu",29).open,"past hall still open")
    st.regions.cze.land_open=false
    to(e,job.arrival_tick)
    verify(job.status=="missed" and Office.evidence(st).is_empty(), "no fabricated arrival")
    verify(Office.place(st,"cze").guests == 0, "no phantom passengers")
    var failure := Record.get_event(st,job.reply_event,true)
    verify(failure.moment =="failure" and not failure.has("witness_ids"), "absent witness")
    to(e,job.hearing_tick)
    verify(st.civic.cases.hall.workers=="withdrawn" and job.status=="failed", "institutional response")
    verify(Office.routes(st).filter(func(x):return x.id=="rail")[0].charter=="withdrawn", "labour withdrawn")
    st.regions.cze.land_open=true
    step(e)
    verify(not Office.routes(st).filter(func(x):return x.id=="rail")[0].open, "policy survives physical reopening")


func recovery():
    var e = start("e2019")
    var shelf = Library.new("user://family")
    verify(shelf.start_run(e.state,{"civic":true}).ok,"save origin")
    to(e,30)
    var st:SimState = e.state
    verify(shelf.checkpoint(st, "Before the hall").ok, "checkpoint")
    var pending = resume(e)
    verify(Office.brief(st)==Office.brief(pending.state),"predecision resume")
    var point = st.flavor.archive.bookmarks.back()
    verify(e.resolve_civic("hall/light","relay").ok,"initial choice")
    verify(not Record.station(st,"berlin_hall").outside_live, "outside truck unavailable")
    var blank = e.post_report({"kind":"dispatch","outside":true,"station_id":"berlin_hall","text":"A missing truck"})
    verify(Record.get_event(st,blank).is_empty(), "truck limits live handover")
    var rolling = resume(e)
    var job = st.civic.jobs[0]
    to(e,job.arrival_tick)
    to(rolling,job.arrival_tick)
    verify(rolling.state.civic==st.civic and rolling.state.record==st.record, "in-transit resume")
    verify(Record.station(st,"berlin_hall").outside_live, "truck returned")
    var hearing = resume(e)
    to(e,job.hearing_tick)
    to(hearing,job.hearing_tick)
    verify(st.civic==hearing.state.civic and st.record==hearing.state.record, "hearing resume")
    verify(shelf.save_run(st).ok, "save actual outcome")
    var branch = shelf.branch(st,point)
    verify(branch.ok and branch.sim_state.tick==30,"branch pending")
    var fork := SimEngine.new(e.data)
    fork.load_state(branch.sim_state)
    verify(fork.resolve_civic("hall/light","hall").ok,"alternate choice")
    to(fork,job.hearing_tick)
    verify(Office.place(st,"cze").guests == 12 and Office.place(fork.state,"cze").guests==0, "fork geographic difference")
    verify(Record.station(st,"vienna").on_air and not Record.station(fork.state,"vienna").on_air,"fork receiver difference")
    verify(shelf.open_run(st.flavor.archive.id).sim_state.civic==st.civic,"parent unchanged")
    var loss = start("modern")
    to(loss,30)
    loss.state.regions.deu.collapsed_announced=true
    to(loss,36)
    verify(Office.brief(loss.state).is_empty() and Office.place(loss.state,"deu").lost, "dead issuer")
    loss.state.regions.deu.collapsed_announced=false
    to(loss,48)
    verify(Office.place(loss.state,"deu").lost, "no resurrection")
    var lost_after = start("modern")
    to(lost_after,30)
    verify(lost_after.resolve_civic("hall/light","relay").ok,"issued before loss")
    var delivered = lost_after.state.civic.jobs[0]
    to(lost_after,delivered.arrival_tick)
    lost_after.state.regions.cze.collapsed_announced=true
    to(lost_after,delivered.hearing_tick)
    verify(delivered.status=="interrupted" and Office.evidence(lost_after.state).size()==1, "keep receipt for an interrupted hearing")
    var broken = lost_after.state.to_dict()
    broken.civic.cases.erase("hall")
    verify(not SaveManager._decode({"save_version":2,"sim_state":broken}).ok, "broken office")
    var newer = lost_after.state.to_dict()
    newer.civic.version=999
    verify(SaveManager._decode({"save_version":2,"sim_state":newer}).get("state")=="future","newer service ledger")
    var interrupted = start("modern","coast")
    to(interrupted,30)
    verify(interrupted.resolve_civic("coast/berth","bunks").ok,"journey begun")
    interrupted._conclude("victory","Synthetic closure")
    verify(interrupted.state.civic.jobs[0].status=="interrupted","unfinished delivery")
    verify(Office.stations(interrupted.state).all(func(x):return not x.on_air),"terminal silence")
    verify(Office.routes(interrupted.state).all(func(x):return not x.open),"terminal crossings")
    verify(Office.stations(interrupted.state,1).all(func(x):return x.on_air),"previous station state")
    var copy = resume(interrupted)
    verify(Office.next_tick(copy.state)==-1 and Office.evidence(copy.state).is_empty(),"no posthumous work")


func run():

    for era in ["modern","e2019","e1919"]:
        var a = cycle(era,OPEN)
        var b = cycle(era,EXCLUSIVE,"coast")
        cycle(era,{},"hall",true)
        verify(a.state.civic.cases.hall.agreement=="public" and a.state.civic.cases.coast.agreement=="public","two public services")
        verify(b.state.civic.cases.hall.agreement=="private" and b.state.civic.cases.coast.agreement=="private","two private services")
    var shared = OPEN.duplicate()
    shared["hall/crew"]="joint"
    cycle("modern",shared)
    shared = OPEN.duplicate()
    shared["hall/light"]="reserve"
    cycle("modern",shared,"coast")
    shared = OPEN.duplicate()
    shared["hall/light"]="hall"
    shared["coast/berth"]="lighter"
    shared["coast/wages"]="bond"
    cycle("modern",shared)
    shared = OPEN.duplicate()
    shared.merge({"hall/name":"seal","hall/custody":"cabinet","coast/register":"keep","coast/charter":"quay"},true)
    cycle("modern",shared)
    verify(used.size()==24,"all options reachable")
    failed_route()
    recovery()
    print("Authored choices ",used.size()," checks ",checked," failures ",failed)
    quit(1 if failed else 0)
