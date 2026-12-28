extends SceneTree
## A damaged save directory must not silently cost the last moves on quit.
## Use an injected refusing host so this probe does not touch player saves.
class Desk extends Control:
	var attempts:=0
	var writable:=false

	func save_for_exit() -> Dictionary:
		attempts+=1
		return {"ok":writable,"error":"Fixture slot is read only."}


func _initialize() -> void:
	run.call_deferred()
	create_timer(12.,true).timeout.connect(func():quit(94))


func run() -> void:
	var state=root.get_node("GameState")
	var host:=Desk.new()
	root.add_child(host)
	current_scene=host
	for n in 3:
		paused=(n==1)
		state.request_quit()
		await process_frame
		var q=state._exit.question
		if not paused or not is_instance_valid(q) or not q.visible:
			printerr("FAIL   No warning")
			quit(1)
			return
		state.request_quit()
		if host.attempts!=n+1 or state._exit.question!=q:
			printerr("FAIL   Duplicate close")
			quit(2)
			return
		q.canceled.emit()
		await process_frame
		if paused!=(n==1) or state._exit.leaving:
			printerr("FAIL   Resume")
			quit(3)
			return
	host.writable=true
	state.request_quit()
	state.request_quit()
	if not state._exit.leaving or host.attempts!=4:
		printerr("FAIL   Repeated final write")
		quit(4)
		return
	print("Closed once after three failed writes, including from pause")

