extends Node

## Specimen-art check: shows the results screen with a forced ending so result_victory / result_defeat can be seen
## in place. User args: out_dir status=<victory|defeat_countermeasure>. Run with a scratch APPDATA.

func _ready() -> void:
	var out_dir: String = OS.get_user_data_dir()
	var want: String = "defeat_countermeasure"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("status="):
			want = a.substr(7)
		else:
			out_dir = a
	GameState.suppress_era_intro = true
	GameState.career["last_era"] = "modern"
	var e := SimEngine.new(SimData.get_shared())
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "starting_region_id": "chn", "seed": 77, "era": "modern"})
	for i in range(900):
		e.step_tick()
		if e.state.tick % 30 == 0:
			e.collect_all_bubbles()
	e.state.status = want
	GameState.settings["end_broadcast"] = false
	GameState.last_completed_state = e.state
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(2.5).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	var path: String = out_dir.path_join("result_art_%s.png" % want)
	img.save_png(path)
	print("saved ", path)
	get_tree().quit()
