extends RefCounted
## An issue of the paper can prepare the local presenters while the reader
## looks at the lead. No stage, animation, light or extra viewport until W.
const ROOT := "res://assets/station/on_air/"
const DESKS := {"e1919":["hart","bell"], "e2019":["park","cole"], "modern":["ellis","morgan"]}
var era := ""
var _loading: Dictionary = {}
var _models: Dictionary = {}


func warm(id: String, immediate := true) -> void:
	if era==id: return
	clear()
	era = id
	if immediate:
		for i in 2: prepare(i)


func prepare(index: int) -> void:
	var names: Array = DESKS.get(era,[])
	if index >= names.size(): return
	var who := str(names[index])
	if _loading.has(who) or _models.has(who): return
	var path := ROOT + who + ".scn"
	if ResourceLoader.load_threaded_request(path,"PackedScene")==OK:
		_loading[who] = path


func model(who: String) -> PackedScene:
	if not _models.has(who):
		if _loading.has(who):
			_models[who] = ResourceLoader.load_threaded_get(_loading[who])
			_loading.erase(who)
		else:
			_models[who] = load(ROOT+who+".scn")
	return _models[who]


func clear() -> void:
	# Match each request with a get, even when the player closes the
	# paper without tuning in. The loader keeps uncollected jobs alive.
	for path in _loading.values():
		ResourceLoader.load_threaded_get(path)
	_loading.clear()
	_models.clear()
	era = ""
