extends SceneTree

const Lab = preload("res://tests/foundations/Lab.gd")

const Clock = preload("res://src/core/SessionClock.gd")
var ticks := 0
var stop := -1
var checks := 0


func _initialize():
    if not Lab.isolated():
        printerr("This regression test requires the isolated tests/run_foundations.py runner.")
        quit(1)
        return
    run.call_deferred()


func step():
    ticks += 1
    return ticks != stop


func check(ok):
    assert(ok)
    checks += 1


func last_watch():
    var orders := preload("res://src/core/Orders.gd").new()
    var e := SimEngine.new(SimData.get_shared())
    e.start_new_campaign({"seed":34,"era":"modern","civic":true,"cases":false})
    var st := e.state
    var stops := []
    orders.setup(e,func(_kind,_id):return false,func(_events):pass,func():return true,func(reason):stops.append(reason))
    check(orders.next_date().tick <= st.tick+186)
    st.civic.next_offer = -1
    for location in st.civic.sites.values():
        location.lost=true
    st.civic.sites.deu.lost=false
    st.civic.sites.deu.on_air=false
    check(orders.next_date().tick==st.tick+186)
    st.civic.sites.deu.lost=true
    check(orders.next_date().tick==st.tick+1080)
    orders.advance_to_next(true)
    check(orders.stop_at==st.tick+42 and orders.preview().begins_with("One week"))
    orders.advance_to_next()
    check(orders.preview().begins_with("180 days"))
    orders.cancel()
    check(orders.stop_at==-1 and orders.preview()=="")
    var engine_before:=int(st.tick)
    st.civic.observer=true
    orders.setup(e,func(_kind,_id):return false,func(_events):pass,func():return true,func(reason):stops.append(reason))
    orders.advance_to_next()
    check(orders.observer and orders.stop_at==engine_before+1080)
    orders.watch([{"type":"research_milestone"}])
    check(orders.advance(.1,40,true)==0 and st.tick==engine_before)
    check(orders.advance(.1,40,false)==1 and stops==["Research update"])
    check(orders.stop_at==-1 and orders.preview()=="")
    st.flavor["story"]={"pending":{},"completed":true,"jobs":[{}]}
    check(orders.next_date().tick==st.tick+186)
    st.flavor["story"]={"pending":{},"completed":false}
    check(orders.next_date().tick==st.tick+186)


func run():

    for hz in [15,30,60,120,144]:
        for speed in [0.0,1.0,2.2,4.5,9.0]:
            ticks = 0
            var clock := Clock.new()
            var rate: float = 4.2 * speed
            for frame in hz * 10:
                clock.advance(1.0/hz, rate, false, step)
            check(ticks == int(floor(rate * 10 + 1.0e-9)))
            var prior = clock.fraction
            var frozen = ticks
            for frame in 10:
                check(clock.advance(1234.0, rate, true, step) == 0)
            check(ticks == frozen and clock.fraction == prior)
            check(clock.advance(0,rate,false,step) == 0)
            clock.reset()
            check(clock.fraction == 0)
    var clock := Clock.new()
    ticks = 0
    stop = 3
    check(clock.advance(0.4,40,false,step) == 3)
    check(ticks == 3 and clock.fraction == 0)
    stop = -1
    check(clock.advance(0.01,40,false,step) == 0)
    check(clock.advance(0.015,40,false,step) == 1)
    check(clock.advance(7.0,40,false,step) == 12)
    check(clock.advance(0.01,40,false,step) == 0)
    check(clock.advance(INF,40,false,step) == 0)
    check(clock.advance(0.1,NAN,false,step) == 0)
    check(clock.advance(2.0,42,false,step,2) == 2)
    check(clock.advance(12.0,42,false,Callable()) == 0)
    last_watch()
    print("Clock checks ", checks, " failures 0")
    quit()
