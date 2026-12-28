extends RefCounted

## Session clock and single-step delivery. A deadline lives in simulation
## ticks. Opening an inspector never consumes it. A request can be set
## aside and brought back from the map. It reopens once on a fresh load.
const Clock:=preload("res://src/core/SessionClock.gd")
const Story:=preload("res://src/sim/StoryCampaign.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const WEEK:=42
const MAX_GO:=186
var clock:=Clock.new()
var engine: SimEngine
var stop_at:=-1
var stop_title:=""
var last_offer:=""
var observer:=false
var _pending:=false
var _check_case:=false
var _seen_day:=-1
var _target_day:=-1
var _stop_event:=""
var _present:Callable
var _events:Callable
var _enabled:Callable
var _reached:Callable


func setup(sim: SimEngine, poll:Callable, dispatch:Callable, running:Callable, reached:Callable) -> void:
	engine=sim
	_present=poll
	_events=dispatch
	_enabled=running
	_reached=reached
	var st:=engine.state
	observer=Civic.observing(st) or Story.observing(st) or bool(st.flavor.get("archive",{}).get("config",{}).get("observer",false))
	_pending=not observer and not Civic.brief(st).is_empty()
	_check_case=not observer
	_seen_day=st.get_day()
	clock.reset()


func next_date() -> Dictionary:
	var st:=engine.state
	var until:=st.tick+MAX_GO
	var reason:="One month"
	var calls:=[Civic.next_tick(st), Story.next_tick(st)]
	for i in calls.size():
		var tick:=int(calls[i])
		if tick>st.tick and tick<=until:
			reason="District service" if i==0 else "Case file"
			until=tick
	return {"tick":until,"date":st.get_date_string(engine.data.balance,until/6),"reason":reason}


func cancel() -> void:
	stop_at=-1
	stop_title=""
	_stop_event=""


func advance_to_next(weekly:=false) -> void:
	var st:=engine.state
	cancel()
	var next:=next_date()
	stop_at=next.tick
	stop_title=next.reason
	if weekly and st.tick+WEEK<stop_at:
		stop_at=st.tick+WEEK
		stop_title="One week"
	_target_day=stop_at/6


func preview() -> String:
	if stop_at<0:return ""
	return stop_title+"    /    "+engine.state.get_date_string(engine.data.balance,_target_day)


func watch(events:Array) -> void:
	for event in events:
		match event.get("type",""):
			"civic_offer": _pending=not observer
			"case_delivery": _check_case=not observer
			"campaign_ended","research_milestone","research_started","discovered","civic_change":
				if stop_at>=0:
					_stop_event={"campaign_ended":"World closed","research_milestone":"Research update","research_started":"Research started","discovered":"First identification","civic_change":"District update"}[event.type]
			"news":
				if stop_at>=0 and str(event.entry.get("title","")) in ["NATION COLLAPSED","NATIONS COLLAPSING","GLOBAL ANARCHY","NO SAFE HARBOURS","SPREAD ALERT"]:
					_stop_event=event.entry.title


func deliver() -> bool:
	if observer or engine.state.status!="ongoing":return false
	if _check_case or not Story.pending(engine.state).is_empty():
		_check_case=false
		if _present.call("case",""):return true
	if _pending:
		_pending=false
		var order:=Civic.brief(engine.state)
		if not order.is_empty() and str(order.id)!=last_offer:
			last_offer=order.id
			if _present.call("service",last_offer):return true
	return false


func _step() -> bool:
	var st:=engine.state
	var events:=engine.step_tick()
	if not events.is_empty():
		watch(events)
		_events.call(events)
	if st.status!="ongoing":return false
	if st.get_day()!=_seen_day:
		_seen_day=st.get_day()
		_check_case=not observer
	if deliver():
		if stop_at>=0:_arrive()
		return false
	if stop_at>=0 and (st.tick>=stop_at or not _stop_event.is_empty()):
		_arrive()
		return false
	return _enabled.call()


func _arrive() -> void:
	var at:=stop_title if _stop_event=="" else _stop_event
	cancel()
	_reached.call(at)


func advance(delta:float,rate:float,blocked:bool) -> int:
	return clock.advance(delta,rate,blocked,_step,12)

