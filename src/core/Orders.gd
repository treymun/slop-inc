extends RefCounted

## Session clock and single-step delivery. A deadline lives in simulation
## ticks. Opening an inspector never consumes it. A request can be set
## aside and brought back from the map. It reopens once on a fresh load.
const Clock:=preload("res://src/core/SessionClock.gd")
const Story:=preload("res://src/sim/StoryCampaign.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const WEEK:=42
const MAX_GO:=186
const LAST_WATCH:=180*6
var clock:=Clock.new()
var engine: SimEngine
var stop_at:=-1
var stop_title:=""
var last_offer:=""
var observer:=false
var _pending:=false
var _has_cases:=false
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
	cancel()
	last_offer=""
	_present=poll
	_events=dispatch
	_enabled=running
	_reached=reached
	var st:=engine.state
	observer=Civic.observing(st) or Story.observing(st) or bool(st.flavor.get("archive",{}).get("config",{}).get("observer",false))
	_pending=not observer and not Civic.brief(st).is_empty()
	_has_cases=not observer and st.has_live_story()
	_check_case=_has_cases
	_seen_day=st.get_day()
	clock.reset()


func next_date() -> Dictionary:
	var st:=engine.state
	var until:=st.tick+MAX_GO
	var reason:="One month"
	var calls:=[Civic.next_tick(st), Story.next_tick(st)]
	# The last office can close hundreds of days before the final report.
	# Keep the usual horizon for recoverable outages and unfinished work.
	if calls[0]<0 and calls[1]<0 and _last_watch(st):
		reason="180 days"
		until=st.tick+LAST_WATCH
	for i in calls.size():
		var tick:=int(calls[i])
		if tick>st.tick and tick<=until:
			reason="District service" if i==0 else "Case file"
			until=tick
	return {"tick":until,"date":st.get_date_string(engine.data.balance,until/6),"reason":reason}


static func _last_watch(st: SimState) -> bool:
	if st.status!="ongoing" or st.is_tutorial or not Civic.enabled(st):
		return false
	if not st.civic.pending.is_empty() or not Story.pending(st).is_empty():
		return false
	var story: Dictionary=st.flavor.get("story",{})
	if not story.is_empty() and not story.get("completed",false):
		return false
	if not story.get("jobs",[]).is_empty() or not story.get("post",{}).get("question",{}).is_empty():
		return false
	if not st.civic.get("field",{}).get("pending",{}).is_empty():
		return false
	var places: Dictionary=st.civic.sites
	return not places.is_empty() and places.values().all(func(site):return site.lost)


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
			"case_delivery": _check_case=_has_cases
			"campaign_ended","research_milestone","research_started","discovered","civic_change":
				if stop_at>=0:
					_stop_event={"campaign_ended":"World closed","research_milestone":"Research update","research_started":"Research started","discovered":"First identification","civic_change":"District update"}[event.type]
			"news":
				if stop_at>=0 and str(event.entry.get("title","")) in ["NATION COLLAPSED","NATIONS COLLAPSING","GLOBAL ANARCHY","NO SAFE HARBOURS","SPREAD ALERT"]:
					_stop_event=event.entry.title


func deliver() -> bool:
	if observer or engine.state.status!="ongoing":return false
	if _has_cases and (_check_case or not Story.pending(engine.state).is_empty()):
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
		_check_case=_has_cases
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

