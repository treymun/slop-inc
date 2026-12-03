extends Node

## Manual check: sweeping the pointer over a DNA bubble collects it (no click). Prints before/after.

func _ready() -> void:
	GameState.suppress_era_intro = true
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "seed": 31, "skip_origin_picker": false}
	var gs: Node = (load("res://src/scenes/GameSession.tscn") as PackedScene).instantiate()
	add_child(gs)
	for _i in range(6):
		await get_tree().process_frame
	gs._launch_campaign_with_origin("fra")
	var n: int = 0
	while gs.engine.state.collectibles.is_empty() and n < 3000:
		gs.engine.step_tick()
		n += 1
	gs._set_speed(0)
	gs.map_view.refresh_gpu_state()
	for _i in range(4):
		await get_tree().process_frame
	var c: Dictionary = gs.engine.state.collectibles[0]
	var pos: Vector2 = gs.map_view._collectible_screen_pos(c) + Vector2(0, -10)
	var mp_before: int = gs.engine.state.mp
	var ev := InputEventMouseMotion.new()
	ev.position = pos + Vector2(-60, 0)
	gs.map_view._gui_input(ev)
	var still: bool = not gs.engine.state.collectibles.is_empty() and int(gs.engine.state.collectibles[0]["id"]) == int(c["id"])
	ev = InputEventMouseMotion.new()
	ev.position = pos
	gs.map_view._gui_input(ev)
	var gone: bool = true
	for c2 in gs.engine.state.collectibles:
		if int(c2["id"]) == int(c["id"]):
			gone = false
	print("HOVER_COLLECT far_untouched=%s collected=%s dna %d -> %d" % [still, gone, mp_before, gs.engine.state.mp])
	get_tree().quit()
