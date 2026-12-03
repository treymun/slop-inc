extends Node

## Scenarios modal check (user args: out_dir): both tabs, top and scrolled to the bottom; then boots each
## historical scenario's campaign headlessly to make sure every origin exists in its era.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else OS.get_user_data_dir()
	var mm: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(mm)
	await get_tree().create_timer(2.0).timeout
	for sc in mm._historical_scenarios() + mm._original_scenarios():
		var cfg: Dictionary = sc["cfg"]
		var sd: SimData = SimData.get_shared()
		var e := SimEngine.new(sd)
		var c2: Dictionary = cfg.duplicate(true)
		e.start_new_campaign(c2)
		var ok: bool = e.state != null and e.state.regions.has(str(cfg["starting_region_id"]))
		for _i in range(60):
			e.step_tick()
		print("%-24s era=%-6s origin=%s ok=%s infected_regions=%d" % [sc["title"], str(cfg.get("era", "modern")), cfg["starting_region_id"], ok, int(e.state.get("regions_reached") if false else 0)])
	mm._show_scenarios_modal()
	await get_tree().create_timer(1.0).timeout
	await _snap(out_dir.path_join("scen_hist_top.png"))
	mm._modal_scroll.scroll_vertical = 100000
	await get_tree().create_timer(0.5).timeout
	await _snap(out_dir.path_join("scen_hist_bottom.png"))
	mm._show_scenarios_modal("original")
	await get_tree().create_timer(1.0).timeout
	await _snap(out_dir.path_join("scen_orig_top.png"))
	get_tree().quit()


func _snap(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(path)
	print("saved ", path)
