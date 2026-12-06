class_name SimData
extends RefCounted

## Data-driven loader for all Slop Inc JSON definitions (atlas, archetypes, upgrades, modifiers, events, balance).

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
	"undeath": [],
}

var modifiers: Array = []
var modifier_by_id: Dictionary = {}
var modifiers_by_slot: Dictionary = {
	"catalyst": [],
	"vector": [],
	"adaptation": [],
}

var news_templates: Dictionary = {}
# Real dated events of each era (SimFlavor._step_almanac)
var almanac: Dictionary = {}
# News flavour (press nicknames, patient zero, the health official, jokes, crowd events, last human, feats): SimFlavor.gd
var flavor: Dictionary = {}
# Per country, per entry layer: share of population inside the front when it covers k/32 of the area.
var popcurves: Dictionary = {}
# Regional blocs: pooled Cure research, coordinated closures, split when the lead country falls.
var blocs: Array = []
var bloc_of: Dictionary = {}

# Starting era (1919, 2019, modern day): swaps each country's population, GDP, healthcare, response and
# flights in place, so every reader of region_by_id sees the era's world. See apply_era().
var era_id: String = ""
var era: Dictionary = {}
# Today's world population. Head-count thresholds in the sim (DNA, detection, carriers) are scaled by
# ref_world_pop / campaign population, so a 1.8 billion world plays at the same tempo as 8 billion.
var ref_world_pop: float = 8.0e9
var _era_tables: Dictionary = {}
var _region_base: Dictionary = {}
# Each era can have its own map of countries ("atlas"): "" is today's world, "era_1919" the 1919 world with
# its own borders, regions, spread layers, sea lanes and blocs. Atlases load on first use and are swapped whole.
var atlas_id: String = ""
var _atlases: Dictionary = {}

static var _shared: SimData = null


static func get_shared() -> SimData:
	if _shared == null:
		_shared = SimData.new()
		_shared.load_all()
	return _shared


func load_all() -> void:
	balance = _load_json("res://data/balance.json")
	var arch_doc: Dictionary = _load_json("res://data/archetypes/archetypes.json")
	var upg_doc: Dictionary = _load_json("res://data/upgrades/evolution_tree.json")
	var mod_doc: Dictionary = _load_json("res://data/modifiers/starting_modifiers.json")
	news_templates = _load_json("res://data/events/news_templates.json")
	almanac = _load_json("res://data/events/almanac.json")
	flavor = _load_json("res://data/events/flavor_text.json")
	_era_tables = (_load_json("res://data/geo/eras.json") as Dictionary).get("eras", {})
	_use_atlas("")
	var ref_tbl: Dictionary = _era_tables.get(default_era_id(), {})
	ref_world_pop = 0.0
	for r in regions:
		ref_world_pop += float((ref_tbl.get(str(r["id"]), {}) as Dictionary).get("pop", r["synthetic_pop"]))
	era_id = ""
	apply_era(default_era_id())

	archetypes = arch_doc.get("archetypes", [])
	archetype_by_id.clear()
	for a in archetypes:
		archetype_by_id[a["id"]] = a

	upgrade_nodes = upg_doc.get("nodes", [])
	upgrade_by_id.clear()
	upgrades_by_category = {"transmission": [], "symptoms": [], "abilities": [], "undeath": []}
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


## Load an era's map of countries (once) and make it the current one: regions, lookups, spread curves, blocs.
func _use_atlas(aid: String) -> void:
	if not _atlases.has(aid):
		var geo: String = "res://data/geo/" + (aid + "/" if aid != "" else "")
		var a: Dictionary = {}
		a["world"] = _load_json(geo + "world_regions.json")
		a["popcurves"] = (_load_json(geo + "spread_popcurve.json") as Dictionary).get("curves", {})
		a["blocs"] = (_load_json(geo + "blocs.json") as Dictionary).get("blocs", [])
		var bo: Dictionary = {}
		for b in a["blocs"]:
			for m in b.get("members", []):
				bo[str(m)] = b
		a["bloc_of"] = bo
		var regs: Array = (a["world"] as Dictionary).get("regions", [])
		var by_id: Dictionary = {}
		var by_index: Array = []
		by_index.resize(regs.size())
		var base: Dictionary = {}
		for r in regs:
			by_id[r["id"]] = r
			by_index[int(r["index"])] = r
			base[str(r["id"])] = {
				"synthetic_pop": float(r["synthetic_pop"]),
				"infrastructure": float(r["infrastructure"]),
				"response_capacity": float(r["response_capacity"]),
				"has_air_hub": bool(r["has_air_hub"]),
				"air_links": (r["air_links"] as Array).duplicate(),
				"gdp_usd": float(r.get("gdp_usd", 0.0)),
				"gdp_year": int(r.get("gdp_year", 2024)),
				"name": str(r["name"]),
			}
		a["regions"] = regs
		a["by_id"] = by_id
		a["by_index"] = by_index
		a["base"] = base
		_atlases[aid] = a
	var at: Dictionary = _atlases[aid]
	atlas_id = aid
	world = at["world"]
	regions = at["regions"]
	region_by_id = at["by_id"]
	region_by_index = at["by_index"]
	popcurves = at["popcurves"]
	blocs = at["blocs"]
	bloc_of = at["bloc_of"]
	_region_base = at["base"]


const NAMES_WITH_THE := ["United Kingdom", "United States", "Netherlands", "Philippines", "Gulf States", "Caribbean Islands",
	"Pacific Islands", "West Indies", "Central African Rep.", "DR Congo", "Dominican Republic", "Republic of Congo",
	"Ottoman Empire", "British Raj", "Belgian Congo", "Republic of China", "Empire of Japan", "Dutch East Indies",
	"Anglo-Egyptian Sudan", "Trucial States", "Western Balkans", "Hejaz", "Gold Coast", "Kingdom of SCS"]


## A country's name as it reads inside a sentence: "the United Kingdom", "the Ottoman Empire", "France".
## (News text capitalises its first letter, so "The United Kingdom has closed its ports" reads right.)
func news_name(rid: String) -> String:
	var n: String = str(region_by_id.get(rid, {}).get("name", rid))
	return ("the " + n) if n in NAMES_WITH_THE else n


## A map or geo file for the current era's atlas, if it has its own copy ("res://assets/map/world_base.png" ->
## "res://assets/map/era_1919/world_base.png" in 1919); otherwise the shared file.
func atlas_path(path: String) -> String:
	if atlas_id == "":
		return path
	var alt: String = path.get_base_dir() + "/" + atlas_id + "/" + path.get_file()
	return alt if (ResourceLoader.exists(alt) or FileAccess.file_exists(alt)) else path


## The country portrait for a region in the current era's atlas ("" if it has none).
func portrait_path(rid: String, suffix: String = ".jpg") -> String:
	var dir: String = "res://assets/art/countries/" + (atlas_id + "/" if atlas_id != "" else "")
	var p: String = dir + rid + suffix
	return p if ResourceLoader.exists(p) else ""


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


## Share of a country's population inside an infection front covering `area_frac` of its land.
func pop_reached(region_id: String, layer: int, area_frac: float) -> float:
	var curves: Array = popcurves.get(region_id, [])
	if layer < 0 or layer >= curves.size():
		return clampf(area_frac, 0.0, 1.0)
	var c: Array = curves[layer]
	var x: float = clampf(area_frac, 0.0, 1.0) * float(c.size() - 1)
	var i: int = mini(int(floor(x)), c.size() - 2)
	return lerpf(float(c[i]), float(c[i + 1]), x - float(i))


## Inverse of pop_reached: how much land a front must cover to hold `pop_frac` of the population.
func area_for_pop(region_id: String, layer: int, pop_frac: float) -> float:
	var curves: Array = popcurves.get(region_id, [])
	var p: float = clampf(pop_frac, 0.0, 1.0)
	if layer < 0 or layer >= curves.size():
		return p
	var c: Array = curves[layer]
	for i in range(1, c.size()):
		if float(c[i]) >= p:
			var lo: float = float(c[i - 1])
			var hi: float = float(c[i])
			var t: float = 0.0 if hi <= lo else (p - lo) / (hi - lo)
			return (float(i - 1) + t) / float(c.size() - 1)
	return 1.0


func default_era_id() -> String:
	return str(balance.get("default_era", "modern"))


func era_order() -> Array:
	return balance.get("era_order", ["modern"])


func get_era(id: String) -> Dictionary:
	var eras: Dictionary = balance.get("eras", {})
	if eras.has(id):
		return eras[id]
	return eras.get(default_era_id(), {})


## The year an era's campaigns start in; modern day is whatever year it is now.
func era_start_year(id: String) -> int:
	var y: int = int(get_era(id).get("start_year", 0))
	return y if y > 0 else int(Time.get_date_dict_from_system().get("year", 2026))


## Switch the shared world to an era. Region dictionaries are edited in place (never replaced), so maps,
## panels and engines holding references see the change. Calling it with the current era does nothing.
func apply_era(id: String) -> void:
	var eras: Dictionary = balance.get("eras", {})
	if not eras.has(id):
		id = default_era_id()
	if id == era_id:
		return
	era_id = id
	era = get_era(id)
	ThemeFactory.set_skin(id)   # the UI wears the era's skin: screens built from now on use it
	var aid: String = str(era.get("atlas", ""))
	if aid != "" and not FileAccess.file_exists("res://data/geo/" + aid + "/world_regions.json"):
		aid = ""
	if aid != atlas_id:
		_use_atlas(aid)
	# Per-country era tables only apply to today's map; an era with its own atlas carries its own figures
	var tbl: Dictionary = _era_tables.get(id, {}) if atlas_id == "" else {}
	var flights: bool = bool(era.get("flights", true))
	var i_scale: float = float(era.get("infra_scale", 1.0))
	var i_add: float = float(era.get("infra_add", 0.0))
	var r_mult: float = float(era.get("response_mult", 1.0))
	for r in regions:
		var rid: String = str(r["id"])
		var b: Dictionary = _region_base[rid]
		var row: Dictionary = tbl.get(rid, {})
		r["synthetic_pop"] = float(row.get("pop", b["synthetic_pop"]))
		r["gdp_usd"] = float(row.get("gdp", b["gdp_usd"]))
		r["gdp_year"] = int(era.get("gdp_year", b["gdp_year"]))
		r["infrastructure"] = clampf(float(b["infrastructure"]) * i_scale + i_add, 0.02, 1.0)
		r["response_capacity"] = clampf(float(b["response_capacity"]) * r_mult, 0.05, 1.0)
		r["has_air_hub"] = bool(b["has_air_hub"]) and flights
		r["air_links"] = (b["air_links"] as Array).duplicate() if flights else []
		# Official names of the time (Turkey became Türkiye at the UN in 2022)
		r["name"] = str((era.get("names", {}) as Dictionary).get(rid, b["name"]))


func get_difficulty(diff_id: String) -> Dictionary:
	var diffs: Dictionary = balance.get("difficulties", {})
	if diffs.has(diff_id):
		return diffs[diff_id]
	return diffs.get("standard", {})
