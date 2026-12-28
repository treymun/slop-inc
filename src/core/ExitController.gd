extends Node
## Coordinate the Windows close button and the menu. Keep the active
## campaign alive on a failed save until the player chooses what to do.
var leaving:=false
var question:ConfirmationDialog
var _was_paused:=false


func _ready() -> void:
	process_mode=PROCESS_MODE_ALWAYS
	if DisplayServer.get_name()=="headless" or OS.has_feature("web"):return
	get_tree().auto_accept_quit=false
	get_tree().root.close_requested.connect(request)


func request() -> void:
	if leaving or is_instance_valid(question):return
	var issues:=PackedStringArray()
	for item in get_tree().get_nodes_in_group("user_preferences"):
		var saved:Dictionary=item.prepare_exit()
		if not saved.get("ok",false):issues.append("Settings. "+str(saved.get("error","Check the profile folder.")))
	var scene:=get_tree().current_scene
	if is_instance_valid(scene) and scene.has_method("save_for_exit"):
		var result:Dictionary=scene.save_for_exit()
		if not result.get("ok",false):issues.append(str(result.get("error","The last changes could not be saved.")))
	if issues.is_empty():_finish()
	else:_ask("\n".join(issues))


func _ask(reason:String) -> void:
	_was_paused=get_tree().paused
	get_tree().paused=true
	question=ConfirmationDialog.new()
	question.title="Some changes could not be saved"
	question.dialog_text=reason+"\n\nStay in the game to try again, or quit and lose the latest changes."
	question.ok_button_text="Quit without saving"
	question.cancel_button_text="Stay in game"
	question.confirmed.connect(_finish)
	question.canceled.connect(_stay)
	question.exclusive=true
	question.unresizable=false
	add_child(question)
	question.popup_centered(Vector2i(524,184))
	question.get_cancel_button().grab_focus()


func _stay() -> void:
	if leaving:return
	get_tree().paused=_was_paused
	if is_instance_valid(question):question.queue_free()
	question=null


func _finish() -> void:
	if leaving:return
	leaving=true
	var tree:=get_tree()
	tree.root.gui_disable_input=true
	# Drain the mixer before the scene, players and cached resources go
	# away together. This path must also work while the game is paused.
	var mixer:=get_node_or_null("/root/AudioManager")
	if mixer:mixer.begin_shutdown()
	for kind in ["AudioStreamPlayer","AudioStreamPlayer2D","AudioStreamPlayer3D","VideoStreamPlayer"]:
		for player in tree.root.find_children("*",kind,true,false):
			player.stop()
			if not player is VideoStreamPlayer:player.stream=null
	tree.paused=true
	var drain:=clampf(.096+AudioServer.get_time_to_next_mix()+AudioServer.get_output_latency(),.14,.31)
	await tree.create_timer(drain,true,false,true).timeout
	tree.quit()

