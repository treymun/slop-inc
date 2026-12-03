extends SceneTree

## Checks the UI sounds, era variants, the repeat cap and the era soundscape in a real (windowed) audio context.
##   Godot --path . -s tools/audio_probe.gd       (prints PROBE lines, quits by itself; not for --headless: audio is off there)

var am: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	am = root.get_node("AudioManager")
	var sd: SimData = SimData.get_shared()
	var ok := true
	for era in ["e1919", "e2019", "modern"]:
		sd.apply_era(era)
		for n in ["ui_click", "ui_open", "ui_close", "pop_dna", "pop_cure", "dna_tick", "collect_mp", "evolve_purchase"]:
			var s: AudioStream = am._sfx_stream(n)
			if s == null:
				ok = false
				print("PROBE missing ", n, " in ", era)
			elif n.begins_with("ui_"):
				print("PROBE ", era, " ", n, " -> ", s.resource_path.get_file())
		am.play_sfx("ui_click")
		await create_timer(0.25).timeout
	# Grab All: 30 motes ticking every 45 ms at rising pitch
	var most := 0
	var quietest := 0.0
	for i in range(30):
		am.play_sfx_pitched("dna_tick", 1.0 + 0.06 * float(i % 8))
		var c := 0
		for k in range(am._sfx_players.size()):
			if am._sfx_players[k].playing and am._sfx_names[k] == "dna_tick":
				c += 1
				quietest = minf(quietest, am._sfx_gain_db[k])
		most = maxi(most, c)
		await create_timer(0.045).timeout
	print("PROBE dna_tick burst: at most %d copies at once, quietest %.1f dB" % [most, quietest])
	ok = ok and most <= 3
	# Era soundscape
	for era in ["e1919", "e2019", "modern"]:
		sd.apply_era(era)
		am.play_music("gameplay_tension")
		await create_timer(4.5).timeout
		var p: AudioStreamPlayer = am._amb_player
		var w := p.stream as AudioStreamWAV
		print("PROBE ambience %s: playing=%s stream=%s loop=%d/%d fade=%.2f bed %.1f dB vs music %.1f dB" % [
			era, p.playing, p.stream.resource_path.get_file() if p.stream else "-", w.loop_mode if w else -1,
			w.loop_end if w else -1, am._amb_fade, p.volume_db, am._music_player.volume_db])
		ok = ok and p.playing and am._amb_fade > 0.99
		am._on_ambience_accent()
		await create_timer(0.2).timeout
		print("PROBE accent %s: playing=%s %s" % [era, am._amb_accent.playing,
			am._amb_accent.stream.resource_path.get_file() if am._amb_accent.stream else "(none for this era)"])
		am.play_music("menu_ambient")
		await create_timer(2.2).timeout
		print("PROBE after menu music: ambience on=%s playing=%s" % [am._amb_on, p.playing])
		ok = ok and not p.playing
	am.play_music("gameplay_tension")
	await create_timer(0.5).timeout
	am.play_sfx("victory_stinger", 0.0)
	await create_timer(3.0).timeout
	print("PROBE after stinger: ambience playing=%s" % am._amb_player.playing)
	ok = ok and not am._amb_player.playing
	print("PROBE RESULT ", "OK" if ok else "FAIL")
	quit(0 if ok else 1)
