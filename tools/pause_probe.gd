extends Node

## Manual check: ambient vehicles stop while paused and move faster at higher game speeds.

func _ready() -> void:
	GameState.suppress_era_intro = true
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "bacteria", "difficulty_id": "standard", "seed": 5, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	for speed in [0, 1, 4]:
		gs._set_speed(speed)
		await get_tree().process_frame
		var a: float = _sum_phases(gs.map_view)
		var vt0: float = gs.map_view._veh_t
		await get_tree().create_timer(1.0).timeout
		print("speed index %d: vehicle clock +%.2f s, route progress moved %.3f" % [speed, gs.map_view._veh_t - vt0, absf(_sum_phases(gs.map_view) - a)])
	get_tree().quit()


func _sum_phases(mv) -> float:
	var t: float = 0.0
	for tr in mv._ambient_traffic:
		for p in tr["phases"]:
			t += float(p)
	return t
