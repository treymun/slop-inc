extends Control

const P := preload("res://src/ui/Print.gd")
const Sheet := preload("res://src/ui/EditionSheet.gd")
const Cases := preload("res://src/sim/CaseCatalogue.gd")
const Post := preload("res://src/ui/DeadLetters.gd")
const Station := preload("res://src/ui/Station.gd")
const Room := preload("res://src/ui/ControlRoom.gd")
const Library := preload("res://src/ui/SaveShelf.gd")
const CaseShelf := preload("res://src/ui/CaseShelf.gd")
var _station: Station
var _room: Room
var _archive_world: SimState
var _options_modal: OptionsModal
var _modal_layer: Control
var _resume_id := ""
var _return_item := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var data:=SimData.get_shared()
	var era:String=GameState.career.get("last_era",data.default_era_id())
	_archive_world=GameState.latest_world()
	if _archive_world:
		if _archive_world.regions.is_empty() or not data.balance.eras.has(_archive_world.era_id):
			_archive_world=null
		else:
			era=_archive_world.era_id
	if not data.balance.eras.has(era):
		era=data.default_era_id()
	data.apply_era(era)
	theme=ThemeFactory.get_theme()
	AudioManager.set_gramophone(str(data.era.get("music",""))=="gramophone")
	_room=Room.new()
	_room.st=_archive_world
	_room.name="Booth"
	add_child(_room)
	_station=Station.new()
	_station.name="Station"
	add_child(_station)
	_build_ui()
	_options_modal=OptionsModal.new()
	add_child(_options_modal)
	_options_modal.closed.connect(_release)
	AudioManager.play_music("menu_ambient")
	if GameState.has_meta("return_letter"):
		var source:=str(GameState.get_meta("return_letter"))
		GameState.remove_meta("return_letter")
		_return_to_post.call_deferred(source)
	elif GameState.has_meta("return_world"):
		_return_item=str(GameState.get_meta("return_world"))
		GameState.remove_meta("return_world")
		_show_library.call_deferred(true,_return_item)


func _build_ui() -> void:
	var items:=GameState.library.list_runs(false)
	if not items.is_empty():
		var newest:Dictionary=items.front()
		for item in items:
			if not item.get("tutorial",false):
				newest=item
				break
		_resume_id=newest.id
		var sub := "DAY %d  /  %s" % [newest.get("day",0),str(newest.get("strain_name","")).to_upper().left(22)]
		_station.register("Continue","Continue tutorial" if newest.get("tutorial",false) else "Continue",
			"Read your last dispatches before the clock starts.",_on_continue_pressed,false,"",sub)
	_station.register("New","New campaign","Choose a year, evolve your strain and race the Cure.",_new)
	_station.register("Stories","Scenarios","Play a story with choices, change history or write your own.",_show_scenarios_modal,false,"")
	_station.register("Library","Campaign library","Load a save or revisit a finished world.",_show_library,false,str(items.size()) if not items.is_empty() else "")
	_station.register("Archive","Tape archive",Post.archive_hint(),_show_tape_archive)
	_refresh_post()
	_station.register("Career","Career record","See the people you helped, distinctions and case endings.",_show_stats_modal)
	_station.register("Genes","Genes","Check your unlocked starting modifiers.",_show_unlocks_modal)
	_station.register("Guide","Tutorial","Learn the controls in a separate, guided campaign.",_on_tutorial_pressed)
	_station.register("Options","Options","Display, sound, controls, accessibility and gameplay.",_show_options_modal,true)
	_station.register("Credits","Credits","People, tools and sources.",_show_credits_modal,true)
	_station.register("Exit","Quit","Exit to Windows.",_quit,true)
	_station.begin()


func _refresh_post() -> void:
	var item:Button=_station.nav["Archive"]
	var waiting:=Post.count_waiting()
	item.set("number",str(waiting) if waiting>0 else "")
	item.accessibility_description=Post.archive_hint()
	item.tooltip_text=item.accessibility_description
	item.queue_redraw()


func _new() -> void:
	AudioManager.play_sfx("ui_click")
	GameState.pending_loaded_state=null
	GameState.goto_scene("res://src/scenes/CampaignSetup.tscn")


func _mount(control: Control, add := true) -> void:
	if is_instance_valid(_modal_layer) and _modal_layer!=control and _modal_layer.visible:
		if _modal_layer.has_method("close"):
			_modal_layer.call("close")
		else:
			_modal_layer.queue_free()
	_modal_layer=control
	_room.monitor(false)
	_station.lock(true)
	if control!=_options_modal:
		control.connect("closed",_release,CONNECT_ONE_SHOT)
	if add:
		add_child(control)


func _release() -> void:
	_modal_layer=null
	if not is_inside_tree():
		return
	_refresh_post()
	_station.lock(false)
	_room.monitor(true)
	_room.configure()


func _show_options_modal() -> void:
	_mount(_options_modal,false)
	_options_modal.open("display")


func _show_tape_archive() -> void:
	AudioManager.play_sfx("ui_open")
	var shelf:=TapeArchive.new()
	shelf.browse.connect(_archive_offer)
	_mount(shelf)


func _return_to_post(source:String) -> void:
	if Post.find_letter(source)==-1:return
	_station.nav.Archive.grab_focus()
	_show_tape_archive()
	_modal_layer._read_mail()
	if is_instance_valid(_modal_layer._bag):_modal_layer._bag.follow(source)


func _archive_offer(request:String) -> void:
	if Post.route(request).has("era"):
		GameState.set_meta("letter_lead",request)
		_new()
		return
	if request=="setup":
		_new()
		return
	var browse:=CaseShelf.new()
	browse.suggested=request
	_mount(browse)


func _show_library(completed := false, focus_id := "") -> void:
	var shelf:=Library.new()
	shelf.current_id=focus_id
	shelf.completed=completed
	shelf.campaign.connect(_new)
	shelf.stories.connect(_show_scenarios_modal)
	shelf.workshop.connect(_show_scenarios_modal.bind("community"))
	_mount(shelf)


func _open_world(id: String) -> void:
	var shelf:=Library.new()
	shelf.current_id=id
	shelf.direct=true
	shelf.campaign.connect(_new)
	shelf.stories.connect(_show_scenarios_modal)
	shelf.workshop.connect(_show_scenarios_modal.bind("community"))
	_mount(shelf)


func _on_continue_pressed() -> void:
	_open_world(_resume_id)


func _show_scenarios_modal(tab: String = "original") -> void:
	var browse:=CaseShelf.new()
	browse.tab=tab
	_mount(browse)


func _original_scenarios() -> Array:
	return Cases.originals(GameState.career)


func _historical_scenarios() -> Array:
	return Cases.history(GameState.career)


func _show_unlocks_modal() -> void:
	_book("unlocks")


func _show_stats_modal() -> void:
	_book("record")


func _book(section: String) -> void:
	var module: Script=preload("res://src/ui/CareerNotebook.gd")
	var book: Control=module.open_book(self,section)
	book.connect("choose",_career_offer)
	_mount(book,false)


func _career_offer(request: String) -> void:
	match request:
		"stories": _show_scenarios_modal()
		"tutorial": _on_tutorial_pressed()
		"setup": _new()


func _show_credits_modal() -> void:
	var sheet:=Sheet.new()
	sheet.extent=Vector2(1050,685)
	_mount(sheet)
	sheet.caption("Slop Inc","CREDITS     /     8.0     /     WINDOWS")
	var v:=P.col(sheet.scroll(sheet.margin),13,true)
	var runtime:=Engine.get_version_info()
	for line in [
		["Production","Created by treymun. Built in Godot %d.%d with editorial, programming and art assistance from generative AI. All presenters, networks, witnesses and stations are fictional."%[runtime.major,runtime.minor]],
		["The listening room","Original 3D scenes, lighting and instruments built in Blender. Recordings use Meshy rigs and new MPFB and MakeHuman cast assets. Period films, consumer tape and digital signals have separate projection paths."],
		["Sound","Original performances, effects and score generated with OpenAI Sound. The returning sound library includes works made with ElevenLabs. The radio treatments, ambient mixes and live instrument sounds are made for Slop Inc."],
		["The atlas","Boundaries derived from Natural Earth 1:50m vector data (public domain). Economic figures include World Bank GDP data (CC BY 4.0) and estimates. NASA night lights and relief. The historical atlas uses A. Ourednik’s historical-basemaps (GPL-3.0). Population figures are estimates. The scenarios are alternate histories."],
		["Type and tools","Barlow, IBM Plex Mono, Inter, Old Standard TT and Oswald (SIL Open Font License 1.1). Special Elite (Apache 2.0). Map sources, asset acknowledgements and license texts accompany the source repository."]]:
		P.text(v,line[0],"head",21,P.color("soft"))
		P.text(v,line[1],"body",17,P.color("type"),"",true)
		P.rule(v,P.color("line"))
	sheet._lay.call_deferred()


func _quit() -> void:
	GameState.request_quit()

func _on_tutorial_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	GameState.pending_loaded_state = null
	GameState.pending_campaign_config = {
		"strain_name": "PAX-Zero",
		"archetype_id": "bacteria",
		"difficulty_id": "casual",
		"modifier_ids": ["cat_metabolic"],
		"seed": 20280314,
		"is_tutorial": true,
		"skip_origin_picker": false,
	}
	GameState.goto_scene("res://src/scenes/GameSession.tscn")


