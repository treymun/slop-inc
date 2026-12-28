extends SceneTree
## Check that the real packed cast and timed cues survive the runtime loader.
## All state is transient. No simulation, user campaign, or video is needed.
var total := 0
var failed := 0


func _initialize() -> void:
	run.call_deferred()


func verify(ok: bool, detail: String) -> void:
	total += 1
	if ok: return
	failed += 1
	push_error(detail)


func run() -> void:
	var director = load("res://src/broadcast/StudioFeed.gd").new()
	root.add_child(director)
	director.size = Vector2(924,516)
	var clock = load("res://src/sim/StationClock.gd")
	var library = load("res://src/broadcast/StudioLibrary.gd").new()
	for era in ["e1919","e2019","modern"]:
		var from := Time.get_ticks_msec()
		library.warm(era)
		SimData.get_shared().apply_era(era)
		director.build(era,library)
		var guide := {"quality":.67, "silent":true,"now":{"time":"20:00"}}
		for slot in ["morning","flash","morning","signoff","standby"]:
			var label := "desk_%s_%s" % [era,slot]
			var speaker: String = clock.cue(label).get("name","")
			var empty: bool = slot in ["standby","signoff"]
			var story := {"id":label,"role":slot,"second":slot=="flash","urgent":slot=="flash",
				"interrupt":slot=="flash","host":speaker,"returning":false,"archive":false,"signal":{},"region_id":"arg"}
			director.display(story,guide,3)
			var studio = director.studio
			var reader = studio.reader
			verify(reader.visible != empty,"Only present a staffed segment")
			verify(is_equal_approx(studio._received,.0 if slot=="signoff" else .67),"Use the signal envelope")
			if empty: continue
			var notes: Array = reader.take(label)
			verify(not notes.is_empty() and notes.size()%5==0,label)
			var peak := .0
			var cue := .0
			var pos := Transform3D()
			for i in range(251):
				var t := float(i)/30.
				director.expose(t,label,t,false,true)
				if i==7: pos = reader._head.transform
				var part: float = reader._voice.get("Part",.0)
				peak = maxf(peak,part)
				cue = maxf(cue,reader._voice.Cue)
				verify(reader._head.transform.is_finite() and part>=0. and part<=1.,"Stable facial transforms")
			verify(peak>.18 and cue>.013,"Jaw and arm channels for "+label)
			director.expose(7./30.,label,7./30.,false,true)
			verify(reader._head.transform.is_equal_approx(pos),"Absolute pose after rewind")
			director.expose(7.,"",.0,true,true)
			verify(reader._voice.get("Part",.0)==0.,"No residual speech between recordings")
			verify(reader._parts.size() >= 5 and reader._name == reader.NAMES[speaker],"Dress the right editor")
			verify(library._models.size()<=2,"Only keep local roles")
		print("Studio ",era," tested in ",Time.get_ticks_msec()-from," ms")
		director.shut()
		verify(director.texture == null and director.port == null and director.studio == null,"Release stage")
		library.clear()
		await process_frame
	library.warm("modern")
	library.clear()
	verify(library._loading.is_empty(),"No worker retained on early close")
	director.queue_free()
	await process_frame
	print("Studio checks ",total," failures ", failed)
	quit(1 if failed else 0)
