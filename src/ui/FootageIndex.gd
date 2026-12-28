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
var _job:Receipt
var _calendar:Dictionary
var worlds:=0
var tickets:Array[Dictionary]=[]


## Own the reader until the worker is reaped, even if the desk is dismissed
## or reopened in the meantime. Only small, detached records cross threads.
class Receipt extends RefCounted:
	const Library:=preload("res://src/core/WorldLibrary.gd")
	var handle:int
	var ready:=false
	var info:={}

	func begin(folder:String,id:String) -> void:
		handle=WorkerThreadPool.add_task(_read.bind(self,folder,id),false,"Lost and Found")

	func _read(_keep_alive:RefCounted,folder:String,id:String) -> void:
		info=_extract(folder,id)
		_finish.call_deferred(self)

	func _finish(_keep_alive:RefCounted) -> void:
		WorkerThreadPool.wait_for_task_completion(handle)
		ready=true

	func _extract(folder:String,id:String) -> Dictionary:
		var lib:=Library.new(folder)
		var data:=lib.read_ending(id)
		if data.is_empty():return {}
		var st:SimState=data.sim_state
		if Ledger.observer(st) or not st.era_id in ["e1919","e2019","modern"]:return {}
		var filed:Dictionary=st.flavor.get("archive",{})
		var entries:Variant=filed.get("footage",[])
		if not entries is Array:return {}
		if entries.is_empty():entries=lib.footage(st)
		var label:=str(filed.get("label","")).strip_edges()
		if label.is_empty():label=st.strain_name
		var clips:=[]
		for item in entries:
			if not item is Dictionary or not item.get("tape") is String:continue
			if typeof(item.get("day")) not in [TYPE_INT,TYPE_FLOAT]:continue
			var day:=int(item.day)
			if day>=0 and day<=st.get_day():clips.append({"tape":item.tape,"day":day})
		return {"slot":id,"label":label,"clips":clips,"year":st.start_year,"era":st.era_id,
			"saved":float(data.summary.saved_at),"generation":data.generation,"digest":data.digest}


func start(library:RefCounted) -> void:
	_job=null
	_library=library
	_slots=_library.return_slots()
	# Loading the shared simulation here would build a world atlas and
	# change the active menu skin just to print a calendar date.
	_calendar=SimData.new()._load_json("res://data/balance.json")
	worlds=0
	_pending=_slots.size()
	_claims.clear()
	tickets.clear()


func progress() -> float:
	if _slots.is_empty():return 1.
	return 1.-float(_pending)/float(_slots.size())


func _from_world(data:Dictionary) -> Dictionary:
	if data.is_empty():return {}
	var st:=SimState.new()
	st.start_year=data.year
	var film:bool=data.era=="e1919"
	var matches:={}
	var book:=TapeMonitor.index_entries(film)
	for item in data.clips:
		var day:=int(item.day)
		var asset:=TapeMonitor.recorded_id(str(item.tape),film)
		if asset.is_empty() or book[asset].has("case8"):continue
		var source:={"id":asset,"film":film}
		var key:=Bench.archive_key(source)
		if matches.has(key) or Notes.seen(source):continue
		var stamp:=st.get_date_string(_calendar,day)
		matches[key]={"source":source,"key":key,"slot":data.slot,"world":data.label,"day":day,"stamp":stamp,
			"saved":data.saved,"generation":data.generation,"digest":data.digest,
			"era":data.era,"number":int(book[asset].no)}
	return {"claims":matches}


## Keep the latest copy when aliases, replays or branches duplicate it.
func advance() -> bool:
	if _pending>0:
		if not _job:
			_job=Receipt.new()
			_job.begin(_library.root,_slots[_pending-1])
		if not _job.ready:return false
		_pending-=1
		var item:=_from_world(_job.info)
		_job=null
		if not item.is_empty():
			worlds+=1
			for key in item.claims:
				var offered:Dictionary=item.claims[key]
				if not _claims.has(key) or float(_claims[key].saved)<offered.saved:
					_claims[key]=offered
	if _pending>0:return false
	tickets.assign(_claims.values().duplicate(true))
	tickets.sort_custom(_order)
	return true


static func _order(a:Dictionary,b:Dictionary) -> bool:
	if a.saved!=b.saved:return a.saved>b.saved
	if a.day!=b.day:return a.day<b.day
	return a.key<b.key


## Never claim a stale copy after an ending was replaced or removed.
func verify(ticket:Dictionary) -> bool:
	if not ticket.has("key") or _claims.get(ticket.key,{})!=ticket:return false
	return not Notes.seen(ticket.source) and _library.same_ending(ticket.slot,ticket.digest)
