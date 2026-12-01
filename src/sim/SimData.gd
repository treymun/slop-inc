class_name SimData
extends RefCounted

## Data-driven loader for all Clade Zero JSON definitions (atlas, archetypes, upgrades, modifiers, events, balance).

var balance: Dictionary = {}
var world: Dictionary = {}
var regions: Array = []
var region_by_id: Dictionary = {}
var region_by_index: Array = []

var archetypes: Array = []
var archetype_by_id: Dictionary = {}

var upgrade_nodes: Array = []
var upgrade_by_id: Dictionary = {}
var upgrades_by_category: Dictionary = {
	"transmission": [],
	"symptoms": [],
	"abilities": [],
}

var modifiers: Array = []
var modifier_by_id: Dictionary = {}
var modifiers_by_slot: Dictionary = {
	"catalyst": [],
	"vector": [],
	"adaptation": [],
}

var news_templates: Dictionary = {}

static var _shared: SimData = null


static func get_shared() -> SimData:
	if _shared == null:
		_shared = SimData.new()
		_shared.load_all()
	return _shared


func load_all() -> void:
	balance = _load_json("res://data/balance.json")
	world = _load_json("res://data/geo/world_regions.json")
	var arch_doc: Dictionary = _load_json("res://data/archetypes/archetypes.json")
	var upg_doc: Dictionary = _load_json("res://data/upgrades/evolution_tree.json")
	var mod_doc: Dictionary = _load_json("res://data/modifiers/starting_modifiers.json")
	news_templates = _load_json("res://data/events/news_templates.json")

	regions = world.get("regions", [])
	region_by_id.clear()
	region_by_index.resize(regions.size())
	for r in regions:
		region_by_id[r["id"]] = r
		region_by_index[int(r["index"])] = r

	archetypes = arch_doc.get("archetypes", [])
	archetype_by_id.clear()
	for a in archetypes:
		archetype_by_id[a["id"]] = a

	upgrade_nodes = upg_doc.get("nodes", [])
	upgrade_by_id.clear()
	upgrades_by_category = {"transmission": [], "symptoms": [], "abilities": []}
	for n in upgrade_nodes:
		upgrade_by_id[n["id"]] = n
		var cat: String = str(n.get("category", "abilities"))
		if upgrades_by_category.has(cat):
			upgrades_by_category[cat].append(n)

	modifiers = mod_doc.get("modifiers", [])
	modifier_by_id.clear()
	modifiers_by_slot = {"catalyst": [], "vector": [], "adaptation": []}
	for m in modifiers:
		modifier_by_id[m["id"]] = m
		var slot: String = str(m.get("slot", "catalyst"))
		if modifiers_by_slot.has(slot):
			modifiers_by_slot[slot].append(m)


func _load_json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		push_error("SimData: Missing required data file: " + path)
		return {}
	var txt: String = FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("SimData: Invalid JSON object in: " + path)
		return {}
	return parsed as Dictionary


func get_nodes_for_archetype(category: String, archetype_id: String) -> Array:
	var out: Array = []
	for n in upgrades_by_category.get(category, []):
		var only: String = str(n.get("archetype_only", ""))
		if only == "" or only == archetype_id:
			out.append(n)
	return out


func get_difficulty(diff_id: String) -> Dictionary:
	var diffs: Dictionary = balance.get("difficulties", {})
	if diffs.has(diff_id):
		return diffs[diff_id]
	return diffs.get("standard", {})
