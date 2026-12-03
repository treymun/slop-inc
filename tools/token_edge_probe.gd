extends Node

## Manual check: DNA and Cure tokens whose spots are off screen or under the country panel are pinned to the edge
## of the clear map without stacking (user args: out png). Zooms into Europe with a country open, plants tokens
## in far-off places and saves a frame; prints each token's screen spot.

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://token_edge.png"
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
	var proto: Dictionary = gs.engine.state.collectibles[0]
	# Far-off spots: east (Japan, Australia, NZ), west (USA, Brazil), and two under the right-hand panel (Russia)
	var spots: Array = [["jpn", "surge"], ["aus", "surge"], ["nzl", "disruptor"], ["usa", "surge"], ["bra", "surge"], ["kaz", "surge"], ["rus", "disruptor"], ["mng", "surge"]]
	var next_id: int = 900000
	for s in spots:
		var rd: Dictionary = gs.sim_data.region_by_id.get(s[0], {})
		if rd.is_empty():
			continue
		var c: Dictionary = proto.duplicate(true)
		next_id += 1
		c["id"] = next_id
		c["kind"] = s[1]
		c["uv_x"] = float(rd["uv_center"][0])
		c["uv_y"] = float(rd["uv_center"][1])
		c["expire_tick"] = gs.engine.state.tick + 5000
		gs.engine.state.collectibles.append(c)
	gs.map_view.focus_region("deu", 3.2)
	gs.map_view.selected_region_id = "deu"
	gs.country_inspector.visible = true
	gs.country_inspector.show_region("deu", gs.engine.state)
	for _i in range(90):
		await get_tree().process_frame
	var mv = gs.map_view
	print("insets ", mv.view_insets, " size ", mv.size)
	for c in gs.engine.state.collectibles:
		print("token %d %s -> %s" % [int(c["id"]), str(c["kind"]), str(mv._collectible_screen_pos(c))])
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	get_tree().quit()
