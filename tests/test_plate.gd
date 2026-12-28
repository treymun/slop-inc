extends SceneTree

## Real input, fixture-only full discovery and the same hit boxes used by
## the renderer. Use --headless with a throwaway profile.
var errors:=0
var checks:=0
var emitted:=0
var placed:={}


func _initialize() -> void:
	_run.call_deferred()
	create_timer(65.).timeout.connect(func():quit(94))


func check(valid:bool,detail:String) -> void:
	checks+=1
	if valid:return
	if errors<18:printerr("FAIL   "+detail)
	errors+=1


func _wait(n:=3) -> void:
	for i in n:await process_frame


func key(k:int,pad:=-1,ctrl:=false) -> void:
	for press in [true,false]:
		var e:InputEvent
		if pad>=0:
			e=InputEventJoypadButton.new()
			e.button_index=pad
		else:
			e=InputEventKey.new()
			e.keycode=k
			e.ctrl_pressed=ctrl
		e.pressed=press
		root.push_input(e,true)
		await process_frame


func _check_layout(board,cat:String,all:bool) -> void:
	var expected:=0
	for n in board._all_nodes:
		for parent in n.get("prereqs",[]):
			if not board._contacts.get(parent,{}).get("hidden",true) or not board._contacts.get(n.id,{}).get("hidden",true):
				check([parent,n.id] in board._paths,"Missing trace to "+str(n.id))
				expected+=1
	check(expected>0 and expected==board._paths.size(),cat+" count")
	check(board._positions.size()==board.total_cat_count,cat+" sockets")
	check(board._route.size()==expected,cat+" routed count")
	for name:String in board._route:
		var path:PackedVector2Array=board._route[name]
		for id:String in board._positions:
			if name.begins_with(id+"/") or name.ends_with("/"+id):continue
			var pt:Vector2=board._positions[id]
			for k in range(1,path.size()):
				var here:=Geometry2D.get_closest_point_to_segment(pt,path[k-1],path[k])
				check(pt.distance_to(here)>board._unit+2.,name+" ran through "+id)
	var extent:=Rect2(Vector2.ZERO,board.size)
	for item in board.visible_nodes:
		var id:String=item.id
		placed[id]=true
		check(not board._contacts[id].get("hidden",true),"Visible in "+cat+"   "+id)
		check(board._pick_node(board._positions[id])==id,"Select "+id)
		check(extent.encloses(board.cell(item)),"Bounds "+id)
		if not all:continue
		var other:String=""
		var nearest:=INF
		for b in board.visible_nodes:
			if b.id==item.id:continue
			var d:float=board._positions[item.id].distance_to(board._positions[b.id])
			if d<nearest:
				nearest=d
				other=b.id
		check(nearest>board._unit*2.+6.,id+" covers "+other)


func _controls(screen,sim:SimEngine) -> void:
	screen.state_changed.connect(func():emitted+=1)
	var first:String=screen.selected_node_id
	var before:=sim.state.mp
	var cost:=sim.get_node_cost(first)
	await key(0,JOY_BUTTON_A)
	check(emitted==1 and sim.state.mp==before-cost,"One purchase")
	await key(KEY_ENTER)
	check(emitted==1,"Enter never refunds")
	await key(KEY_1)
	await key(0,JOY_BUTTON_DPAD_RIGHT)
	check(screen._review._past,"Controller opens ledger")
	await key(0,JOY_BUTTON_DPAD_LEFT)
	await key(0,JOY_BUTTON_DPAD_DOWN)
	await key(0,JOY_BUTTON_A)
	check(screen.selected_node_id==first and screen._graph_canvas.is_visible_in_tree(),"Return from active traits")
	await key(KEY_F,-1,true)
	var index=screen._directory
	check(index.visible and index.search.has_focus(),"Search shortcut")
	index.search.text="???"
	index.search.text_changed.emit(index.search.text)
	await _wait()
	check(index.keys.is_empty() and not screen._card.visible,"No orphan purchase on empty results")
	await key(KEY_E)
	await key(KEY_1)
	check(screen.visible and screen._body.visible,"Search captures shortcuts")
	await key(KEY_ESCAPE)
	check(index.keys.size()>1 and screen._card.visible,"Escape clears search")
	var second:String=index.keys[1]
	index.search.text=sim.data.upgrade_by_id[second].name
	index.search.text_changed.emit(index.search.text)
	await _wait()
	check(screen.selected_node_id==second,"Best match")
	await key(KEY_ENTER)
	check(not index.search.has_focus() and emitted==1,"Submit search")
	index.reset()
	index._filter(2)
	await _wait()
	check(index.keys==[first] and screen.selected_node_id==first,"Held filter")
	if not screen._ready_again:await create_timer(.2).timeout
	var credit:=sim.get_devolve_delta(first)
	await key(0,JOY_BUTTON_X)
	check(not sim.state.owned_upgrades.has(first) and emitted==2 and sim.state.mp==before-cost+credit,"Refund")
	check(index.keys.is_empty() and not screen._card.visible,"Filter after change")
	await key(0,JOY_BUTTON_BACK)
	check(screen._card.visible and screen._graph_canvas.visible,"Return to diagram")
	await key(0,JOY_BUTTON_B)
	check(not screen.visible,"Return to map")
	screen.open(sim)
	await _wait()


func _run() -> void:
	await _wait()
	var state=root.get_node("GameState")
	state.settings.symptom_tapes=false
	state.settings.reduced_motion=true
	root.size=Vector2i(1280,720)
	root.content_scale_factor=1.3
	var data:=SimData.get_shared()
	for era in ["modern","e1919","e2019"]:
		for role in data.archetypes:
			if era!="modern" and role.id not in ["fungus","virus"]:continue
			var sim:=SimEngine.new(data)
			sim.start_new_campaign({"era":era,"archetype_id":role.id,"seed":3647,"starting_region_id":"deu"})
			var screen=load("res://src/ui/EvolutionScreen.gd").new()
			root.add_child(screen)
			screen.open(sim,"symptoms")
			await _wait(5)
			if emitted==0:await _controls(screen,sim)
			for cat in screen._order:
				if cat=="disease":continue
				screen._select_tab(cat)
				await _wait()
				_check_layout(screen._graph_canvas,cat,false)
				for n in data.get_nodes_for_archetype(cat,role.id):
					sim.state.owned_upgrades[n.id]={"tick":0,"origin":"purchased","cost_paid":0}
				sim.recompute_stats()
				screen._select_tab(cat)
				await _wait()
				_check_layout(screen._graph_canvas,cat,true)
			screen.queue_free()
			await _wait()
	check(placed.size()==data.upgrade_nodes.size(),"Covered all contacts")
	print("Plate    %d checks    %d traits    %d failures"%[checks,placed.size(),errors])
	quit(1 if errors else 0)

