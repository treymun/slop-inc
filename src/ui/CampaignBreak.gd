extends "res://src/ui/EditionSheet.gd"

## The world is held by the same gate while settings or the manual are
## in front of this page. Do not change a player's selected speed on exit.
signal action(kind:String)
const Civic:=preload("res://src/sim/CivicOffice.gd")
const Story:=preload("res://src/sim/StoryCampaign.gd")
var engine:SimEngine
var observer:=false
var field:=false
var message:Label
var save:Button
var depart:Button
var options:Button
var guide:Button
var book:VBoxContainer
var pages:ScrollContainer
var _resume:Button
var _case:Button
var _bulletins:Button
var _station:Button
var _st:SimState


func _ready() -> void:
	_st=engine.state
	edition=_st.era_id
	extent=Vector2(1028,690)
	super._ready()
	exit_button.text="Resume    ·    Esc"
	var column:=P.col(margin,14,true)
	var frame:=P.row(column,24,true)
	frame.size_flags_vertical=SIZE_EXPAND_FILL
	var controls:=P.col(frame,8)
	controls.custom_minimum_size.x=240
	_resume=P.button(controls,"Return to map",close,"main",edition,17)
	_resume.custom_minimum_size.y=46
	if _st.has_live_story():
		_case=P.button(controls,GameState.map_hints("Case file     [{J}]"),_go.bind("case"),"quiet",edition)
	if Civic.enabled(_st):
		_station=P.button(controls,GameState.map_hints("Districts     [{C}]"),_go.bind("service"),"quiet",edition)
	_bulletins=P.button(controls,GameState.map_hints("Bulletins     [{B}]"),_go.bind("bulletin"),"quiet",edition)
	P.rule(controls,P.color("line"))
	guide=P.button(controls,"Field guide",_switch,"quiet",edition)
	options=P.button(controls,"Settings",action.emit.bind("options"),"quiet",edition)
	P.gap(controls)
	save=P.button(controls,"Save",action.emit.bind("save"),"quiet",edition)
	depart=P.button(controls,"Save and quit to menu",action.emit.bind("return"),"quiet",edition)
	P.rule(frame,P.color("line"),1,true)
	pages=scroll(frame)
	book=P.col(pages,12,true)
	message=P.text(column,"","strong",16,P.CALLOUT,edition,true)
	message.hide()
	_fill()
	_resume.grab_focus()


func _go(id:String) -> void:
	close()
	action.emit(id)


func _switch() -> void:
	field=not field
	_fill()


func _chapter(kicker:String,copy:String) -> void:
	P.text(book,GameState.map_hints(kicker),"strong",18,P.color("soft"),edition,true)
	P.text(book,GameState.map_hints(copy),"body",17,P.color("type"),edition,true)
	P.rule(book,P.color("line"))


func _fill() -> void:
	var calendar:=_st.get_date_string(engine.data.balance)
	var title:="Field guide" if field else ("Observer" if observer else _st.strain_name)
	caption(title,"PAUSED    /    %s    /    DAY %d"%[calendar,_st.get_day()])
	P.clear(book)
	pages.scroll_vertical=0
	guide.text="Campaign details" if field else "Field guide"
	if field:
		var next:="Press 5 to run to the next major event or advance up to 31 days."
		if _st.has_live_story() or Civic.enabled(_st):
			next="Press 5 to run to the next decision, arrival or major change, up to 31 days. After the last office and case close, the limit can reach 180 days."
		_chapter("Time    /    Space, 1–4, 5","Space pauses or resumes play. Keys 1–4 set speed. "+next+" Shift + 5 limits the trip to one week. Press again to stop.")
		if not observer:
			_chapter("Evolution    /    {Q}","Use DNA to change your fictional strain. Move over tokens to collect their full value. {X} takes the whole group for half credit. You can automate collection in Gameplay. Each campaign also has a special ability.")
		_chapter("The map    /    {G}, {L}, {F}","{G} switches projection. Drag to move and turn the wheel to zoom. {R} resets the view. {L} shows weather, traffic and local signals. {F} searches for a country or city. Select a country to inspect its street.")
		if _st.has_live_story():
			_chapter("People    /    {J}","Read private mail, compare two copies or follow a lead. The date stops while you read. Returning to the map without answering leaves the matter open until its deadline. A witness may act in your place.")
		if Civic.enabled(_st):
			_chapter("Districts    /    {C}","A crew at home can reopen a local desk. Sending the crew across a border puts a witness there and leaves a service behind. Compare each proposal, including the cost, before signing. Two permits cover the entire field network.")
			_chapter("The first of the month","A signed receipt can settle a district claim for 45 days. Calling someone back early can invalidate it. A guarantee lets another district ask for shared terms. The Record links each decision to what followed.")
		_chapter("Bulletins    /    {B}, {N}","{B} opens public reports in the order they reached the desk. {N} recalls the last thirty personal notices. A public report can be corrected. A silent transmitter cannot send a new account.")
		_chapter("Your record    /    Tab","Tab opens world statistics. {H} opens photo mode. Use {G} for the globe, F11 for markers and F12 to save a picture. Your campaign has its own save slot. After the ending you can start a separate run from a saved checkpoint.")
		return
	var format:=str(engine.data.get_difficulty(_st.difficulty_id).get("name",_st.difficulty_id)).capitalize()
	var home:=str(engine.data.region_by_id.get(_st.starting_region_id,{}).get("name",""))
	P.text(book,"%s     /     %s     /     %s"%[_st.archetype_id.capitalize(),format,home],"head",22,P.color("type"),edition,true)
	if observer:_chapter("Observing this world","You can adjust the speed, explore the map and save. This run does not award career progress.")
	var region:=P.row(book,15,true)
	for item in [["Active",FormatUtil.format_exact_short(_st.global_active)],["Dead",FormatUtil.format_exact_short(_st.global_collapsed+_st.global_risen)],["Cure","%d%%"%int(_st.research_progress)]]:
		var group:=P.col(region,4,true)
		P.text(group,str(item[0]).to_upper(),"label",13,P.color("muted"),edition)
		P.text(group,item[1],"number",25,P.color("type"),edition)
	P.rule(book,P.color("line"))
	var mail:=Story.brief(_st)
	if not mail.is_empty():
		var body:=str(mail.get("objective",""))
		if body.is_empty():body="Return to the private file to read your correspondence."
		_chapter(mail.title,body)
	var duty:=Civic.brief(_st)
	if not duty.is_empty():
		_chapter(duty.title,"%s    /    %s    /    Reply by %s\n%s"%[duty.speaker,duty.city,duty.deadline,duty.text])
	elif Civic.enabled(_st):
		var roster:=Civic.roster(_st)
		if not roster.is_empty():
			_chapter("Civil service","%d of %d permits available. Open Districts to assign a crew or inspect a return journey."%[roster[0].available,roster[0].limit])
	elif _st.is_tutorial:
		_chapter("Guided campaign","This world has its own save. Start a new campaign whenever you’re ready.")
		P.button(book,"Show the guide again",_go.bind("tutorial"),"quiet",edition)
	P.text(book,"SEED    "+str(_st.initial_seed),"mono",13,P.color("muted"),edition,true)


func notify(text:String) -> void:
	message.text=text
	message.visible=not text.is_empty()

func sync_shortcuts() -> void:
	if _case:_case.text=GameState.map_hints("Case file     [{J}]")
	if _station:_station.text=GameState.map_hints("Districts     [{C}]")
	_bulletins.text=GameState.map_hints("Bulletins     [{B}]")
	if field:_fill()


func _unhandled_input(event:InputEvent) -> void:
	if closing or not visible or GameState._kb_nav_root()!=self:return
	if event is InputEventKey and event.pressed and not event.echo and not event.is_command_or_control_pressed() and not event.alt_pressed:
		var key:=GameState.MapKeys.action(GameState.settings,event.keycode)
		if key==KEY_B or (key==KEY_J and _case) or (key==KEY_C and _station):
			get_viewport().set_input_as_handled()
			_go({KEY_B:"bulletin",KEY_C:"service",KEY_J:"case"}[key])
			return
	super._unhandled_input(event)
