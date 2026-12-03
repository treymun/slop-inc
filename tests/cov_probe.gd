extends SceneTree

## Manual check: how much land the map paints for a given infected share (not part of the suite).

func _init() -> void:
	var d := SimData.get_shared()
	for rid in ["fra", "swe", "deu", "esp", "ind", "bra", "egy", "usa"]:
		var line: String = rid
		for s in [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.95]:
			var a: float = lerpf(d.area_for_pop(rid, 0, minf(1.0, s * 1.12)), s, 0.3)
			line += "  %d%%->%.2f" % [int(s * 100.0), a]
		print(line)
	quit(0)
