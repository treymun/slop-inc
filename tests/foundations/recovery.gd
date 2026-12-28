extends SceneTree
## Use tests/run_foundations.py. This intentionally writes test profiles.
const Lab:=preload("res://tests/foundations/Lab.gd")
var gs
var failed:=0
var count:=0


func _initialize() -> void:
	if not Lab.isolated():
		printerr("Use the isolated tests/run_foundations.py runner")
		quit(2)
		return
	run.call_deferred()


func check(ok:bool,what:String) -> void:
	count+=1
	if not ok:
		printerr("FAIL   ",what)
		failed+=1


func settle() -> void:
	for i in 5:await process_frame


func click(button: Button) -> void:
	check(button.is_visible_in_tree() and not button.disabled,"Visible action")
	button.pressed.emit()
	await settle()


func run() -> void:
	gs = root.get_node("GameState")
	root.size = Vector2i(1280,720)
	root.content_scale_factor = 1.30
	gs.settings.reduced_motion = true
	gs.settings.reduce_flashing = true
	gs.settings.master_volume = 0.0
	var now=gs.career.duplicate(true)
	gs.career.tapes_seen={}
	var main=load("res://src/scenes/MainMenu.tscn").instantiate()
	root.add_child(main)
	await settle()
	for route in [1,2,0]:
		main._show_tape_archive()
		var archive=main._modal_layer
		await settle()
		if route:await click(archive._tabs[route])
		check(archive._found.is_empty(),"vacant")
		check(archive._start.visible and not archive._start.disabled,"entry point")
		if route==0:
			archive._search.text="absurd missing"
			archive._rebuild()
			check(archive._offer=="clear","offer clear")
			await click(archive._start)
			check(archive._search.text=="" and archive._offer=="setup" and not archive._tiles.is_empty(),"return collection")
			await click(archive._tabs[3])
			await click(archive._start)
			check(archive._tab==0,"vacant saved returns")
			gs.career.tapes_seen={"tape:sy_nausea":true}
			archive._rebuild()
			await settle()
			check(archive._found.size()==1 and archive._start.visible,"one recovery")
			archive._play("sy_coughing")
			check(archive._leader.cover==null and archive._start.text=="Show first recovery","refuse unlocked preview behind locked sleeve")
			await click(archive._start)
			check(archive._leader.cover!=null and archive._candidate.is_empty() and not archive._bench.visible,"first sleeve before playback")
			await click(archive._start)
			check(archive._candidate.id=="sy_nausea" and archive._bench.visible,"start unlocked")
			await click(archive._unload)
			main._modal_layer.close()
			await settle()
			check(main._modal_layer==null,"back to menu")
			continue
		await click(archive._start)
		var shelf=main._modal_layer
		check(shelf and shelf.has_method("_choose"), "story shelf")
		if shelf and shelf.has_method("_choose"):
			check(shelf.rows[shelf.selected].id==("homeward_bound" if route==1 else "night_shift"),"planned story")
		main._modal_layer.close()
		await settle()
		check(main._modal_layer==null,"archive transition returns")
	gs.career=now
	main.queue_free()
	await settle()
	var guide = load("res://src/ui/FirstSteps.gd").new()
	root.add_child(guide)
	for step in guide.STEPS.size():
		await settle()
		var box: Rect2 = guide.get_global_rect()
		check(guide.visible and box.position.y>=72. and box.end.y<=root.get_visible_rect().end.y-100.,"Prompt clear of clock and bottom bar")
		check(box.encloses(guide._copy.get_global_rect()) and box.encloses(guide._next.get_global_rect()),"Prompt copy and next action visible")
		check(guide._title.text==guide.STEPS[step][0],"Tutorial step")
		await click(guide._next)
	check(guide.stowed and not guide.visible,"Stow tutorial after step six")
	guide.queue_free()
	await settle()
	print("Recovery   ",count," checks   failures ",failed)
	quit(1 if failed else 0)
