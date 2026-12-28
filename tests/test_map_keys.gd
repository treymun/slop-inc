extends SceneTree
## Exercise keyboard remapping and the controller pointer without needing a
## connected controller. No input is sent to any other app.
const Keys:=preload("res://src/core/MapBindings.gd")
var checks:=0
var failures:=0
var presses:=0
var held:=false
var scrolls:=0


func _initialize() -> void:
	run.call_deferred()


func expect(ok:bool,why:String) -> void:
	checks+=1
	if ok:return
	failures+=1
	if failures<16:printerr("FAIL    ",why)


func _move(v:float) -> void:
	var e:=InputEventJoypadMotion.new()
	e.axis=JOY_AXIS_RIGHT_X
	e.axis_value=v
	root.push_input(e,true)


func _key(k:int,pushed:bool) -> void:
	var e:=InputEventJoypadButton.new()
	e.button_index=k
	e.pressed=pushed
	root.push_input(e,true)


func _read(event:InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT:held=event.pressed
		if event.button_index==MOUSE_BUTTON_WHEEL_UP and event.pressed:scrolls+=1


func run() -> void:
	for original:String in Keys.NAMES:
		for i in range(KEY_A,KEY_Z+1):
			var k:=String.chr(i)
			var proposal:=Keys.propose({},original,k)
			if not Keys.allowed(k):
				expect(proposal.is_empty(),"Reserved "+k)
				continue
			var s:={"map_keys":proposal.keys}
			expect(Keys.binding(s,original)==k,"Set "+k)
			if k!=original and not Keys.NAMES.has(k):
				expect(Keys.action(s,original.unicode_at(0))==KEY_NONE,"Vacated "+original)
			for key:String in Keys.NAMES:
				var code:=Keys.keycode(s,key)
				expect(Keys.action(s,code)==key.unicode_at(0),"Round trip "+key+" after "+k)
				expect(Keys.hints(s,"{"+key+"}")==String.chr(code),"Hint "+key)
			var restored:=Keys.propose(s,original,original)
			var cleared:Dictionary=restored.keys
			expect(cleared.is_empty(),"Restore "+original)
	expect(Keys.labels({"map_keys":{"F":"G"}})==Keys.labels({}),"Damaged unswapped profile")
	expect(Keys.labels({"map_keys":{"F":55}})==Keys.labels({}),"Damaged field")
	var gs=root.get_node("GameState")
	root.size=Vector2i(1600,900)
	gs.settings.pad_cursor=true
	var test:=Button.new()
	test.text="Point here"
	test.pressed.connect(func():presses+=1)
	test.gui_input.connect(_read)
	root.add_child(test)
	test.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	current_scene=test
	for i in 5:await process_frame
	var p=gs._pointer
	p._ready_for_input=true
	p._scene_changed()
	_move(.19)
	expect(not p.active,"Ignore stick drift")
	_move(.89)
	expect(p.active,"Activate")
	var first:Vector2=p.cursor
	p._process(.04)
	_move(0.)
	expect(first.x<p.cursor.x,"Movement")
	_key(JOY_BUTTON_A,true)
	expect(held and p._held==MOUSE_BUTTON_LEFT,"Drag")
	_key(JOY_BUTTON_A,false)
	expect(not held and presses==1,"Single click")
	_key(JOY_BUTTON_RIGHT_SHOULDER,true)
	_key(JOY_BUTTON_RIGHT_SHOULDER,false)
	expect(scrolls==1 and p._repeat==0,"One wheel step")
	_key(JOY_BUTTON_BACK,true)
	_key(JOY_BUTTON_BACK,false)
	expect(not p.active,"View exits")
	gs.settings.pad_cursor=false
	_move(.84)
	expect(not p.active,"Disabled")
	print("Input    %d checks    %d failures"%[checks,failures])
	quit(1 if failures else 0)

