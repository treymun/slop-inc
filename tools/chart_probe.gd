extends Node

## Manual check: the results chart hover card (user args: out_dir era). Sends pointer moves straight to the chart.

func _ready() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var era: String = OS.get_cmdline_user_args()[1] if OS.get_cmdline_user_args().size() > 1 else "modern"
	var sd: SimData = SimData.get_shared()
	var e := SimEngine.new(sd)
	e.start_new_campaign({"strain_name": "Probe", "archetype_id": "virus", "difficulty_id": "casual", "starting_region_id": "chn", "seed": 99, "era": era})
	for _i in range(900):
		e.step_tick()
		if e.state.tick % 30 == 0:
			e.collect_all_bubbles()
	e._conclude("victory", "Probe wiped out every last human.")
	GameState.settings["end_broadcast"] = false
	GameState.last_completed_state = e.state
	var scr: Node = (load("res://src/scenes/CampaignResultScreen.tscn") as PackedScene).instantiate()
	add_child(scr)
	await get_tree().create_timer(3.0).timeout
	var ch: TimelineChart = scr._chart
	if not ch.interactive:
		ch.interactive = true
		var evs: Array = []
		for ev in e.state.event_log:
			if str(ev.get("kind", "")) in ["milestone", "collapse", "research", "alert", "outcome", "mutation"]:
				evs.append(ev)
		ch.events = evs
	for f in [0.3, 0.8]:
		var mm := InputEventMouseMotion.new()
		mm.position = Vector2(TimelineChart.PAD_L + (ch.size.x - TimelineChart.PAD_L - TimelineChart.PAD_R) * f, ch.size.y * 0.5)
		ch._gui_input(mm)
		await get_tree().create_timer(0.4).timeout
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("chart_%d.png" % int(f * 100)))
	GameState.settings["end_broadcast"] = true
	get_tree().quit()
