extends RefCounted
## Work on a detached ending, never the current simulation. The desk stores
## only a claim ticket. Looking at it loads neither a poster nor a title.
const Ledger:=preload("res://src/core/CareerLedger.gd")
const Bench:=preload("res://src/ui/TapeBench.gd")
const Notes:=preload("res://src/ui/TapeNotes.gd")
var _slots:=[]
var _pending:=0
var _library:RefCounted
var _claims:={}
var worlds:=0
var tickets:Array[Dictionary]=[]


func start(library:RefCounted) -> void:
	_library=library
	_slots=_library.return_slots()
	worlds=0
	_pending=_slots.size()
	_claims.clear()
	tickets.clear()


func progress() -> float:
	if _slots.is_empty():return 1.
	return 1.-float(_pending)/float(_slots.size())


func _from_world(id:String) -> Dictionary:
	var data:Dictionary=_library.read_ending(id)
	if data.is_empty():return {}
	var st:SimState=data.sim_state
	if st.is_tutorial or st.status=="ongoing" or Ledger.observer(st) or not st.era_id in ["e1919","e2019","modern"]:return {}
	var filed:Dictionary=st.flavor.get("archive",{})
	var entries:Array=filed.get("footage",[])
	if entries.is_empty():entries=_library.footage(st)
	var film:=st.era_id=="e1919"
	var label:=str(filed.get("label","")).strip_edges()
	if label.is_empty():label=st.strain_name
	var matches:={}
	var book:=TapeMonitor.index_entries(film)
	for item in entries:
		if not item is Dictionary or not item.has_all(["day","tape"]):continue
		var day:=int(item.day)
		if day<0 or day>st.get_day():continue
		var asset:=TapeMonitor.recorded_id(str(item.tape),film)
		if asset.is_empty() or book[asset].has("case8"):continue
		var source:={"id":asset,"film":film}
		var key:=Bench.archive_key(source)
		if matches.has(key) or Notes.seen(source):continue
		var stamp:=st.get_date_string(SimData.get_shared().balance,day)
		matches[key]={"source":source,"key":key,"slot":id,"world":label,"day":day,"stamp":stamp,
			"saved":float(data.summary.saved_at),"generation":int(data.get("generation",0)),
			"era":st.era_id,"number":int(book[asset].no)}
	return {"claims":matches}


## Keep the latest copy when aliases, replays or branches duplicate it.
func advance() -> bool:
	if _pending>0:
		_pending-=1
		var item:=_from_world(_slots[_pending])
		if not item.is_empty():
			worlds+=1
			for key in item.claims:
				var offered:Dictionary=item.claims[key]
				if not _claims.has(key) or float(_claims[key].saved)<offered.saved:
					_claims[key]=offered
	if _pending>0:return false
	tickets.assign(_claims.values())
	tickets.sort_custom(_order)
	return true


static func _order(a:Dictionary,b:Dictionary) -> bool:
	if a.saved!=b.saved:return a.saved>b.saved
	if a.day!=b.day:return a.day<b.day
	return a.key<b.key


## Never claim a stale copy after an ending was replaced or removed.
func verify(ticket:Dictionary) -> bool:
	if ticket.is_empty() or not _claims.has(ticket.key):return false
	var current:=_from_world(ticket.slot)
	return current.get("claims",{}).get(ticket.key,{})==ticket
