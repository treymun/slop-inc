extends SceneTree
## Use tests/run_foundations.py. This intentionally writes test profiles.
const Lab:=preload("res://tests/foundations/Lab.gd")
var gs
var ui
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


func key(code:int,control:=false) -> void:
	for down in [true,false]:
		var k:=InputEventKey.new()
		k.ctrl_pressed=control
		k.keycode=code
		k.pressed=down
		root.push_input(k,true)
		await process_frame


func row(name:String):
	for line in ui._rows:
		if name==line.item.get("letter",line.item.get("key","")):return line
	check(false,"Missing option "+name)
	return null


func choose(page:String) -> void:
	ui._tab_btns[page].pressed.emit()
	await settle()
	check(ui._active_tab==page,"Opened "+page)
	check(ui._win.size.x<=ui.size.x and ui._win.size.y<=ui.size.y,"Frame "+page)
	for line in ui._rows:
		check(line.size.x<=ui._scroll.size.x+1.,"Fit "+line.item.title)


func run() -> void:
	gs=root.get_node("GameState")
	root.size=Vector2i(1280,720)
	root.content_scale_factor=1.30
	ui=load("res://src/ui/OptionsModal.gd").new()
	root.add_child(ui)
	current_scene=ui
	ui.open()
	await settle()
	for page in ui.Book.TABS:await choose(page)
	await choose("controls")
	row("Q").first.pressed.emit()
	await key(KEY_W)
	check(ui._ask.visible and ui._ask.capture,"Reserved")
	await key(KEY_C)
	check(ui._ask.visible and not ui._ask.capture,"Conflict")
	await key(KEY_ESCAPE)
	check(gs.map_key("C")=="C","Decline swap")
	row("Q").first.pressed.emit()
	await key(KEY_C)
	ui._ask._yes.pressed.emit()
	check(gs.map_hints("{Q}/{C}")=="C/Q","Swap hints")
	await choose("audio")
	var fader=row("music_volume").slider
	fader.drag_started.emit()
	for v in [.4,.1,.35]:fader.value=v
	fader.drag_ended.emit(true)
	check(is_equal_approx(gs.settings.music_volume,.35),"Set music")
	await key(KEY_Z,true)
	check(is_equal_approx(gs.settings.music_volume,.65),"Coalesced drag undo")
	row("announcer")._options[false].pressed.emit()
	check(not row("voice_volume").slider.editable,"Voice control dependency")
	await key(KEY_F,true)
	check(ui._search.has_focus(),"Find shortcut")
	ui._search.text="zzzz"
	ui._search.text_changed.emit(ui._search.text)
	check(ui._rows.is_empty(),"Empty result")
	await key(KEY_ESCAPE)
	check(ui.visible and ui._search.text.is_empty(),"Clear before close")
	await choose("graphics")
	row("graphics_quality")._options.low.pressed.emit()
	row("street_detail")._options.high.pressed.emit()
	check(not gs.settings.weather and gs.settings.street_detail=="high","Street override")
	await choose("access")
	row("cb_mode")._options.by.pressed.emit()
	await settle()
	check(gs.settings.high_contrast,"Palette derives contrast")
	ui._btn_reset_page.pressed.emit()
	ui._ask._yes.pressed.emit()
	await settle()
	check(not gs.settings.high_contrast and gs.map_key("C")=="Q","Page reset")
	await choose("display")
	row("resolution")._options["1280x720"].pressed.emit()
	check(ui._ask.visible and gs.settings.resolution=="1600x900","Unconfirmed window")
	var result=gs.save_profile()
	var saved=load("res://src/core/SaveManager.gd").load_profile(gs.PROFILE_PATH)
	check(result.ok and saved.document.settings.resolution=="1600x900","Trial never written")
	ui._ask._process(15.1)
	check(not ui._ask.visible and gs.settings.resolution=="1600x900","Timeout")
	row("resolution")._options["1280x720"].pressed.emit()
	ui._ask._yes.pressed.emit()
	check(gs.settings.resolution=="1280x720","Confirmed")
	ui._undo.pressed.emit()
	ui._ask._yes.pressed.emit()
	check(gs.settings.resolution=="1600x900","Undo resolution")
	ui.close()
	gs.load_profile()
	check(gs.map_key("Q")=="C" and not gs.settings.announcer and gs.settings.street_detail=="high","Persistence")
	ui.open("map")
	ui._btn_reset_all.pressed.emit()
	ui._ask._yes.pressed.emit()
	await settle()
	check(gs.map_key("Q")=="Q" and gs.settings.announcer and gs.settings.street_detail=="auto","Reset all")
	check(ui.prepare_exit().ok,"Flush pending profile")
	print("Preferences   ",count," checks   failures ",failed)
	quit(1 if failed else 0)

