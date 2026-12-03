extends Node

## Manual check: the tape archive with a few tapes found. User args: out png, era of the skin, [film].

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "user://archive.png"
	var era: String = args[1] if args.size() > 1 else "modern"
	SimData.get_shared().apply_era(era)
	GameState.career["tapes_seen"] = {"tape:sy_coughing": true, "tape:sy_vomiting": true, "tape:tx_rodent": true, "tape:ab_hive": true,
		"film:sy_coughing": true, "film:tx_insect": true, "film:ab_hive": true, "tape:sy_seizures": true,
		"tape:ev_spread": true, "tape:ev_cure": true, "tape:hi_blackhole": true, "tape:hi_kickoff": true,
		"film:ev_spread": true, "film:ev_graves": true, "film:hi_versailles": true}
	var bg := ThemeFactory.make_backdrop()
	add_child(bg)
	var a := TapeArchive.new()
	add_child(a)
	await get_tree().process_frame
	if args.size() > 2 and args[2] == "film":
		a._film = true
		a._rebuild()
	await get_tree().create_timer(0.4).timeout
	a._player.show_tape("sy_coughing", "Coughing", 1 if a._film else 0)
	await get_tree().create_timer(1.4).timeout
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out)
	# scrolled to the bottom: the Events and History sections
	var sc: ScrollContainer = a._list.get_parent() as ScrollContainer
	sc.scroll_vertical = 100000
	await get_tree().create_timer(0.4).timeout
	await RenderingServer.frame_post_draw
	img = get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	img.linear_to_srgb()
	img.save_png(out.get_basename() + "_end.png")
	get_tree().quit()
