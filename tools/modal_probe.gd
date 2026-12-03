extends Node

## Manual check: each main-menu window (Scenarios, Genes, Career Record, Credits) fits the screen. Run it at
## Interface Size 1.3 too (a profile with ui_scale 1.3). User args: out_dir, era=<id>. Prints each card's rect.

func _ready() -> void:
	GameState.suppress_era_intro = true
	var out_dir: String = OS.get_user_data_dir()
	var era: String = "modern"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("era="):
			era = a.substr(4)
		else:
			out_dir = a
	GameState.career["last_era"] = era
	var mm: Node = (load("res://src/scenes/MainMenu.tscn") as PackedScene).instantiate()
	add_child(mm)
	await get_tree().create_timer(1.5).timeout
	for k in [["scenarios", "_show_scenarios_modal"], ["genes", "_show_unlocks_modal"], ["career", "_show_stats_modal"], ["credits", "_show_credits_modal"]]:
		mm.call(str(k[1]))
		await get_tree().create_timer(0.8).timeout
		await RenderingServer.frame_post_draw
		var card: Control = mm._modal_card
		var vp: Vector2 = mm.get_viewport_rect().size
		var r: Rect2 = card.get_global_rect()
		print("MODAL %s rect %s screen %s fits=%s" % [k[0], str(r), str(vp), str(r.position.y >= 0.0 and r.end.y <= vp.y + 0.5)])
		var img: Image = get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		img.linear_to_srgb()
		img.save_png(out_dir.path_join("modal_%s_%s.png" % [k[0], era]))
		mm._modal_layer.visible = false
	get_tree().quit()
