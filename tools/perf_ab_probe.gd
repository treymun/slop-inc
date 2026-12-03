extends "res://tools/perf_probe.gd"

## A/B frame cost of the map shader: perf_probe, but with world_map.gdshader replaced by the copy named in the
## PERF_SHADER environment variable (e.g. an older version), so both run against the same simulation.
## Run: PERF_SHADER=<path> godot --path . tools/perf_ab_probe.tscn -- <same args as perf_probe>


func _ready() -> void:
	var p: String = OS.get_environment("PERF_SHADER")
	if p != "" and FileAccess.file_exists(p):
		var sh := Shader.new()
		sh.code = FileAccess.get_file_as_string(p)
		get_tree().node_added.connect(func(n: Node) -> void:
			if n is WorldMapView:
				n.ready.connect(func() -> void:
					(n as WorldMapView)._shader_mat.shader = sh
					print("perf A/B: map shader from ", p), CONNECT_ONE_SHOT))
	# If the campaign ends mid-run the game moves on to the result screen and frees this probe: report what
	# was measured and quit instead of sitting there until a timeout
	tree_exiting.connect(func() -> void:
		if not results.has("close_10x"):
			print("perf A/B: the game left the probe early (campaign ended?); partial: ", JSON.stringify(results))
			get_tree().quit())
	super._ready()
