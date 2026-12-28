extends Control

signal closed
signal choose(destination: String)

const P := preload("res://src/ui/Print.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const Ledger := preload("res://src/core/CareerLedger.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const Routes := preload("res://src/sim/FieldRoutes.gd")
const INDEX := {"record":"Career record","distinctions":"Distinctions","cases":"Case endings","services":"Receipts","unlocks":"Unlocks"}
const ERA := {"e1919":"1919","e2019":"2019","modern":"Today"}
const CONDITIONS := {
	"default":"Available from the start.", "complete_any_1":"Complete one campaign.",
	"win_any_1":"Win one campaign.", "reach_30_regions":"Reach 30 regions in one campaign.",
	"win_bacteria":"Win with Bacteria.", "win_virus":"Win with Virus.", "win_fungus":"Win with Fungus.",
	"win_tactical":"Win on Tactical or Apex.", "win_all_3":"Win with Bacteria, Virus and Fungus."
}
var _current := "record"
var _previous: Control
var _layer: CanvasLayer
var _buttons := {}
var _scroll: ScrollContainer
var _leaf: VBoxContainer
var _career: Dictionary
var _achieved: Dictionary
var _page_number: Label
var _heading: Label
var _era := ""
var _ink: Color
var _rubric: Color
var _shell: MarginContainer


static func open_book(host: Node, tab: String = "record") -> Control:
	var book = load("res://src/ui/CareerNotebook.gd").new()
	book._layer=CanvasLayer.new()
	book._layer.layer=90
	book._current=tab if INDEX.has(tab) else "record"
	book._previous=host.get_viewport().gui_get_focus_owner()
	host.add_child(book._layer)
	book._layer.add_child(book)
	return book


func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter=Control.MOUSE_FILTER_STOP
	_era=ThemeFactory._skin()
	_career=GameState.career
	_achieved=_career.get("recollections",{})
	_ink=P.color("ink")
	_rubric=P.color("mark")
	_shell=P.margin(self,0,0)
	_shell.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(_fit)
	_fit()
	var split := P.row(_shell,0)
	var binder := P.panel(split, P.color("stock"),24,24)
	binder.custom_minimum_size.x=274
	var left := P.col(binder,12,true)
	P.rule(left,P.color("key"),4)
	P.text(left,{"e1919":"THE REGISTER","e2019":"PERSONAL FILE","modern":"FIELD NOTES"}[_era],"label",15,P.color("soft"))
	P.text(left,"Notebook","title",35,P.color("type"))
	P.gap(left,5)
	for key in INDEX:
		var number := INDEX.keys().find(key)+1
		var tab := P.button(left,"%02d    %s" % [number,INDEX[key]],_select.bind(key))
		tab.alignment=HORIZONTAL_ALIGNMENT_LEFT
		tab.custom_minimum_size.y=43
		_buttons[key]=tab
	P.gap(left)
	P.text(left,"1–5   /   LB   RB","number",14,P.color("muted"))
	P.button(left,"Close notebook",close,"main")
	P.rule(split,P.color("key"),3,true)
	var right := Control.new()
	right.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	right.mouse_filter=Control.MOUSE_FILTER_IGNORE
	split.add_child(right)
	right.draw.connect(_draw_leaf.bind(right))
	right.resized.connect(right.queue_redraw)
	var frame := P.margin(right,36,20,25,16)
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var page := P.col(frame,10)
	var headline := P.row(page,14)
	_heading=P.text(headline,"","head",31,_ink)
	P.gap(headline)
	_page_number=P.text(headline,"","label",14,_rubric)
	P.rule(page,_rubric,2)
	_scroll=ScrollContainer.new()
	_scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus=true
	page.add_child(_scroll)
	var inset:=P.margin(_scroll,0,0,12,0)
	inset.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_leaf=P.col(inset,9,true)
	P.rule(page,Color(_ink,.45))
	P.text(page,"Local profile    /    Completed play only. Observed worlds remain in the archive.","body",15,_ink,"",true)
	_select(_current)


func _fit():
	var x := maxi(24,int((size.x-1550)/2.0))
	var y := maxi(21,int((size.y-1000)/2.0))
	for k in ["left","right"]: _shell.add_theme_constant_override("margin_"+k,x)
	for k in ["top","bottom"]: _shell.add_theme_constant_override("margin_"+k,y)
	queue_redraw()


func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color(P.color("ground"),0.97))


func _draw_leaf(page: Control):
	var area := Rect2(Vector2.ZERO,page.size)
	page.draw_rect(area,P.color("paper"))
	if _era=="e1919" and not ThemeFactory._high_contrast():
		Finish.paint(page,area,Finish.PAPER)
		for y in [45,page.size.y-45]:
			page.draw_circle(Vector2(12,y),6,Color("5d492b"))
			page.draw_circle(Vector2(12,y),4,Color("ba8e4a"))
			page.draw_circle(Vector2(12,y),2,Color("2a2010"))
	elif _era=="e2019":
		page.draw_rect(Rect2(0,0,12,page.size.y),P.color("mark"))
	else:
		for y in range(18,int(page.size.y),18):
			page.draw_line(Vector2(13,y),Vector2(21,y),Color(_ink,.25),1)
	for x in 10:
		page.draw_line(Vector2(x,0),Vector2(x,page.size.y),Color(Color.BLACK,.18-.017*x),1)


func _select(tab: String):
	_current=tab
	for key in _buttons: P.action(_buttons[key],"chosen" if key==tab else "quiet","",16)
	_heading.text=INDEX[tab]
	_page_number.text="FOLIO    %02d  /  05" % [INDEX.keys().find(tab)+1]
	P.clear(_leaf)
	_scroll.scroll_vertical=0
	match tab:
		"record": _record()
		"distinctions": _distinctions()
		"cases": _cases()
		"services": _services()
		"unlocks": _unlocks()
	_buttons[tab].grab_focus()


func _section(text: String):
	P.gap(_leaf,3)
	P.text(_leaf,text.to_upper(),"label",15,_rubric,"",true)


func _note(text: String):
	P.text(_leaf,text,"body",17,_ink,"",true)


func _entry(name: String, note: String, state: String, bright := false):
	var line := P.row(_leaf,20,true)
	var words := P.col(line,3,true)
	P.text(words,name,"head",20,_ink,"",true)
	if not note.is_empty(): P.text(words,note,"body",16,_ink,"",true)
	var tag := P.text(line,state,"number",15,_rubric if bright else Color(_ink,.85))
	tag.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	P.rule(_leaf,Color(_ink,.22))


func _stat(parent: Control, name: String, number: int):
	var box := P.col(parent,1,true)
	P.text(box,FormatUtil.format_commas(float(number)),"number",28,_ink)
	P.text(box,name,"strong",15,_rubric,"",true)


func _begin(destination: String):
	close()
	choose.emit(destination)


func _first_file():
	_section("First entry")
	P.text(_leaf,"What would you like to keep?","head",25,_ink,"",true)
	_note("Each world gets its own file. Even a defeat leaves a record you can revisit.")
	var routes := [
		["tutorial","Tutorial","Learn the controls","Play at your own pace in a separate save. Pause the clock to inspect a country."],
		["setup","New campaign","Collect a signed receipt","Choose Crews in District services (Service office in 1919). Authorize a home shift, then finish the campaign to keep the receipt here."],
		["stories","Scenarios","Follow a witness","Try Night Shift. Read a transcript or pause a recording to mark a detail. Decide what the public gets to hear."]
	]
	for route in routes:
		P.rule(_leaf,Color(_ink,.31))
		var row := P.row(_leaf,18,true)
		var words := P.col(row,3,true)
		P.text(words,route[2],"head",20,_ink,"",true)
		P.text(words,route[3],"body",16,_ink,"",true)
		var link := P.button(row,route[1],_begin.bind(route[0]),"paper",_era)
		link.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		link.custom_minimum_size.x=164
	P.rule(_leaf,Color(_ink,.31))
	_section("After the first campaign")
	_note("The Campaign library keeps your map, the decisions you faced and the newspaper archive. Branch from a saved decision to try another answer.")


func _record():
	var total := int(_career.get("campaigns_completed",0))
	if total==0:
		_first_file()
		return
	var top := P.row(_leaf,12,true)
	_stat(top,"Completed",total)
	_stat(top,"Victories",int(_career.get("victories",0)))
	_stat(top,"Defeats",int(_career.get("defeats",0)))
	_stat(top,"Best score",int(_career.get("best_score",0)))
	P.rule(_leaf,Color(_ink,.5))
	_section("By edition")
	for era in ERA:
		var played := int(_career.get("played_by_era",{}).get(era,0))
		var wins := int(_career.get("victories_by_era",{}).get(era,0))
		var entry := P.row(_leaf,12,true)
		P.text(entry,ERA[era],"head",20,_ink,"",true)
		P.text(entry,"%d completed" % played,"body",16,_ink,"",true)
		P.text(entry,"%d won" % wins,"number",15,_rubric if wins>0 else Color(_ink,.8))
		P.rule(_leaf,Color(_ink,.22))
	var count: Dictionary=_achieved.get("counts",{})
	_section("Field work   /   recorded since 8.0")
	var field := P.row(_leaf,12,true)
	_stat(field,"Orders",int(count.get("decisions",0)))
	_stat(field,"Receipts",int(count.get("signed",0)))
	_stat(field,"Hearings",int(count.get("hearings",0)))
	_stat(field,"Findings",int(count.get("findings",0)))
	_stat(field,"Branches",int(count.get("branches",0)))
	for sample in Ledger.SAMPLES:
		if not Ledger.unlocked(_career,sample):
			_section("A draft to recover")
			var note: String=Ledger.DISTINCTIONS[sample][1]
			_note(note+" Finish the campaign to open a new draft in Scenario workshop.")
			P.button(_leaf,"See unlocks",_select.bind("unlocks"),"paper",_era)
			break
	var best: Dictionary = _career.get("best_records",{})
	if best.is_empty(): return
	_section("Best victories")
	for id in best:
		var r: Dictionary=best[id]
		_entry(str(id).replace("_","    /    ").capitalize(),"%d days    ·    %s" % [int(r.days),str(r.rating)],"%d pts" % int(r.score),true)


func _distinctions():
	var seals: Dictionary=_achieved.get("seals",{})
	_section("Field distinctions   /   %d of %d" % [seals.size(),Ledger.DISTINCTIONS.size()])
	for id in Ledger.DISTINCTIONS:
		var entry: Array=Ledger.DISTINCTIONS[id]
		var owned: Dictionary=seals.get(id,{})
		var info: String=entry[1]
		if not owned.is_empty(): info+="    ·    First recorded "+str(owned.date)
		_entry(entry[0],info,("%d earned" % int(owned.count)) if not owned.is_empty() else "Open",not owned.is_empty())
	_section("Campaign titles")
	for row in GameState.career_feats():
		_entry(row.title,row.desc,("%d earned" % int(row.count)) if row.count>0 else "Open",row.count>0)


func _cases():
	_note("Each case has four conclusions. The register keeps their titles once reached. A file interrupted by the end of the world remains in that campaign’s archive.")
	var catalogues := [Cases.originals(_career),Cases.history(_career)]
	for i in 2:
		_section("Original cases" if i==0 else "Historical cases")
		for row in catalogues[i]:
			var outcomes := {}
			for key in _achieved.get("cases",{}):
				if str(key).begins_with(row.id+"/"):
					outcomes[key]=str(_achieved.cases[key].title)
			for key in _career.get("story_endings",{}):
				if str(key).begins_with(row.id+"/") and not str(key).ends_with("/cut") and not outcomes.has(key):
					var title: Variant = _career.story_endings[key]
					outcomes[key]=title if title is String else ""
			var names := outcomes.values().filter(func(value):return value!="")
			var summary := str(row.witness) + "    ·    " + str(row.locality)
			if not names.is_empty(): summary+="\n"+"    /    ".join(names)
			_entry(row.title,summary,"%d / 4" % mini(4,outcomes.size()),not outcomes.is_empty())


func _services():
	var cards: Dictionary=_achieved.get("districts",{})
	_section("First signed delivery   /   %d of %d districts" % [cards.size(),Routes.book().size()])
	_note("Open District services (Service office in 1919). Choose Crews and authorize a shift at home or abroad. Its first signed account stays here after you finish that campaign.")
	for id in Routes.book():
		var region: Dictionary=Routes.book()[id]
		var card: Dictionary=cards.get(id,{})
		var heading := "%s    /    %s" % [region.home[1],region.away[1]]
		if card.is_empty():
			_entry(heading,region.team,"Awaiting copy")
		else:
			_entry(heading,"%s\n%s    ·    %s    ·    %s" % [card.text,card.source,card.city,card.date],ERA.get(card.era,"Filed"),true)


func _unlocks():
	_section("Recovered drafts")
	_note("Open these stories in Scenarios under Scenario workshop. Edit a copy, change its terms or play the recovered version as written.")
	for id in Ledger.SAMPLES:
		var known := Ledger.unlocked(_career,id)
		var sample: Array=Ledger.SAMPLES[id]
		_entry(sample[0] if known else "Sealed draft    /    "+ERA[sample[1]],Ledger.DISTINCTIONS[id][1],"Recovered" if known else "Locked",known)
	_section("Genes")
	for gene in SimData.get_shared().modifiers:
		var known := GameState.is_modifier_unlocked(gene.id)
		_entry(gene.name,str(CONDITIONS.get(gene.get("unlock_condition",""),"Earn through campaign play.")),"Ready" if known else "Locked",known)


func _input(event: InputEvent):
	if not is_visible_in_tree() or is_queued_for_deletion(): return
	var step := 0
	var key := -1
	if event.is_action_pressed("ui_cancel"):
		close()
	elif event is InputEventKey and event.pressed:
		if event.keycode>=KEY_1 and event.keycode<=KEY_5:
			key=event.keycode-KEY_1
		elif event.keycode in [KEY_PAGEUP,KEY_PAGEDOWN]:
			_scroll.scroll_vertical+=int(_scroll.size.y*.8)*(-1 if event.keycode==KEY_PAGEUP else 1)
		else: return
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_LEFT_SHOULDER: step=-1
			JOY_BUTTON_RIGHT_SHOULDER: step=1
			JOY_BUTTON_B: close()
			_: return
	else: return
	if step!=0: key=posmod(INDEX.keys().find(_current)+step,INDEX.size())
	if key>=0: _select(INDEX.keys()[key])
	get_viewport().set_input_as_handled()


func _process(delta: float):
	for id in Input.get_connected_joypads():
		var axis := Input.get_joy_axis(id,JOY_AXIS_RIGHT_Y)
		if absf(axis)>.22:
			_scroll.scroll_vertical+=roundi(axis*620.*delta)
			break


func close():
	if not visible: return
	hide()
	set_process(false)
	closed.emit()
	if is_instance_valid(_previous) and _previous.is_visible_in_tree() and _previous.get_focus_mode_with_override()!=Control.FOCUS_NONE:
		_previous.grab_focus()
	if is_instance_valid(_layer): _layer.queue_free()
	else: queue_free()
