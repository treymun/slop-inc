extends RefCounted

## Map actions only. Existing saves start with the printed keys. Each value
## is a single unmodified letter so the cap in the HUD always fits.
const NAMES:={
	"Q":"Open evolution", "J":"Open case file", "C":"District services",
	"B":"Broadcasts and reports", "N":"Recent notices", "F":"Find a place",
	"L":"Map layers", "G":"Switch atlas and globe", "R":"Reset view",
	"X":"Collect tokens for half credit", "H":"Photo mode"
}
const RESERVED:="WASDEIM"


static func allowed(letter:String) -> bool:
	if letter.length()!=1 or RESERVED.contains(letter):return false
	return letter.unicode_at(0)>=KEY_A and letter.unicode_at(0)<=KEY_Z


static func labels(settings:Dictionary) -> Dictionary:
	var custom:Variant=settings.get("map_keys",{})
	var values:Dictionary={}
	for original:String in NAMES:
		var key:=str(custom.get(original,original)) if custom is Dictionary else original
		if not allowed(key) or values.values().has(key):
			# Never leave a duplicated or invalid key after manual edits.
			for k:String in NAMES:values[k]=k
			return values
		values[original]=key
	return values


static func binding(settings:Dictionary,original:String) -> String:
	var keys:Variant=settings.get("map_keys",{})
	return str(keys.get(original,original)) if keys is Dictionary else original


static func keycode(settings:Dictionary,original:String) -> int:
	return binding(settings,original).unicode_at(0)


static func action(settings:Dictionary,code:int) -> int:
	if code<KEY_A or code>KEY_Z:return code
	var custom:Variant=settings.get("map_keys",{})
	if not custom is Dictionary or custom.is_empty():return code
	var key:=String.chr(code)
	var source:Variant=custom.find_key(key)
	if source!=null:return str(source).unicode_at(0)
	return KEY_NONE if custom.has(key) else code


static func hints(settings:Dictionary,copy:String) -> String:
	return copy.format(labels(settings))


static func propose(settings:Dictionary,original:String,key:String) -> Dictionary:
	if not NAMES.has(original) or not allowed(key):return {}
	var set:=labels(settings)
	var exchange:Variant=set.find_key(key)
	if exchange!=null and exchange!=original:set[exchange]=set[original]
	set[original]=key
	return {"exchange":exchange if exchange!=original else null,"keys":changes(set)}


static func changes(values:Dictionary) -> Dictionary:
	var compact:={}
	for key:String in NAMES:
		if values.get(key,key)!=key:compact[key]=values[key]
	return compact

