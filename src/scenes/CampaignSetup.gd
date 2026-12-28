extends Control

## Build one set of instructions. Turning the dial changes the whole edition
## without changing the chosen slide, hand-edited seed, name or open page.
const P:=preload("res://src/ui/Print.gd")
const Post:=preload("res://src/ui/DeadLetters.gd")
const Tab:=preload("res://src/ui/EditionTab.gd")
const Slides:=preload("res://src/ui/SlideIndex.gd")
const Form:=preload("res://src/ui/RunForm.gd")
const RANDOM_NAMES:=[
	"Helix-7","Strata-Nine","Noctis Clade","Aether-04","Vespera","Cinder Vector",
	"Chitin Prime","Solstice-X","Pale Horizon","Marrow Drift","Kestrel Strain","Echo-12",
	"Office 33","Switchboard","Lacuna","Cinnabar","Lampblack","Glass Tide","Lost Property",
	"Old Signal","November House","Quiet Hours","Milk Tooth","Blue Ruin","Last Ferry"
]
const ORDER:=["casual","standard","tactical","apex"]
const ERAS:=["e1919","e2019","modern"]
const ERA_NOTES:={
	"e1919":"Troopships return. Mail travels by rail and sea. There are no flights.",
	"e2019":"The skies are full. The first warnings are slow to reach the evening news.",
	"modern":"A warning can reach every phone in minutes. Getting people to listen takes longer."
}
var sim_data:SimData
var selected_archetype:="bacteria"
var selected_difficulty:="standard"
var selected_era:="modern"
var selected_modifiers:={"catalyst":"","vector":"","adaptation":""}
var observer:=false
var compact:=false
var _edition_buttons:={}
var slides:Slides
var form:Form
var _go:Button
var _status:Label
var _posted:=false
var _rebuild_queued:=false
var _sheet:MarginContainer
var _campaign_name:=""
var _seed:=""
var _origin:=""
var _lead:=""
var _route:={}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	sim_data=SimData.get_shared()
	AudioManager.play_music("menu_ambient")
	_campaign_name=RANDOM_NAMES.pick_random()
	_seed=str(randi_range(10000,9999999))
	selected_era=str(GameState.career.get("last_era",sim_data.default_era_id()))
	var cfg:Dictionary=GameState.pending_campaign_config
	if GameState.has_meta("letter_lead"):
		var request:=str(GameState.get_meta("letter_lead"))
		GameState.remove_meta("letter_lead")
		var clue:=Post.route(request)
		if clue.has("era"):
			_route=clue
			_lead=request
			selected_era=clue.era
			if clue.role!="":selected_archetype=clue.role
	elif cfg.erase("return_from_map"):
		selected_era=str(cfg.get("era",selected_era))
		selected_archetype=str(cfg.get("archetype_id",selected_archetype))
		selected_difficulty=str(cfg.get("difficulty_id",selected_difficulty))
		_campaign_name=str(cfg.get("strain_name",_campaign_name))
		_seed=str(cfg.get("seed",_seed))
		_origin=str(cfg.get("starting_region_id",""))
		observer=bool(cfg.get("observer",false))
		for slot in selected_modifiers:
			for mod in sim_data.modifiers_by_slot[slot]:
				if mod.id in cfg.get("modifier_ids",[]) and GameState.is_modifier_unlocked(mod.id):
					selected_modifiers[slot]=mod.id
	if selected_era not in ERAS:selected_era=sim_data.default_era_id()
	if not sim_data.archetype_by_id.has(selected_archetype):selected_archetype="bacteria"
	if selected_difficulty not in ORDER:selected_difficulty="standard"
	_build()
	resized.connect(_resized)


func _small() -> bool:
	return size.y<882. or size.x<1400.


func _resized() -> void:
	if not is_instance_valid(_sheet):return
	_insets()
	if compact!=_small() and not _rebuild_queued:
		_rebuild_queued=true
		_build.call_deferred()


func _insets() -> void:
	var pad:=maxi(18 if compact else 32, floori((size.x-1940.)*.5))
	_sheet.add_theme_constant_override("margin_left",pad)
	_sheet.add_theme_constant_override("margin_right",pad)


func _build(turn:=false) -> void:
	if _posted or not is_inside_tree():return
	_rebuild_queued=false
	var genes:=false
	var notes:=false
	if is_instance_valid(form):
		_campaign_name=form.name_edit.text
		_seed=form.seed_edit.text
		genes=form.genes
		notes=slides.notes
	var had_focus:=is_ancestor_of(get_viewport().gui_get_focus_owner()) if get_viewport().gui_get_focus_owner()!=null else false
	P.clear(self)
	compact=_small()
	_edition_buttons.clear()
	sim_data.apply_era(selected_era)
	theme=ThemeFactory.get_theme()
	AudioManager.set_gramophone(sim_data.era.get("music","")=="gramophone")
	var bed:=ColorRect.new()
	bed.color=P.color("ground")
	bed.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(bed)
	_sheet=P.margin(self,0,12 if compact else 22)
	_sheet.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_insets()
	var page:=P.col(_sheet,8 if compact else 16)
	var row:=P.row(page,8)
	var banner:=P.col(row,0)
	var rail_w:=234 if compact else 274
	banner.custom_minimum_size.x=rail_w
	banner.alignment=BoxContainer.ALIGNMENT_CENTER
	P.text(banner,"SLOP INC    /    FREE PLAY","label",12 if compact else 13,P.color("key"))
	P.text(banner,"New campaign","title",29 if compact else 34,P.color("type"))
	for eid in ERAS:
		var tab:=Tab.new()
		tab.format(eid,sim_data.era_start_year(eid),eid==selected_era,compact)
		tab.tooltip_text=ERA_NOTES[eid]
		tab.pressed.connect(_select_era.bind(eid))
		row.add_child(tab)
		_edition_buttons[eid]=tab
	P.rule(page,P.color("line"))
	var bench:=P.row(page,14 if compact else 23)
	bench.size_flags_vertical=SIZE_EXPAND_FILL
	slides=Slides.new()
	slides.notes=notes
	slides.size_flags_horizontal=SIZE_EXPAND_FILL
	bench.add_child(slides)
	slides.assemble(self,rail_w)
	form=Form.new()
	form.genes=genes
	bench.add_child(form)
	form.assemble(self,_campaign_name,_seed)
	P.rule(page,P.color("line"))
	row=P.row(page,17 if compact else 26)
	var leave:=P.button(row,"Letters" if _lead!="" else "Main menu",_leave,"quiet","",16)
	leave.custom_minimum_size=Vector2(120 if compact else 160,43 if compact else 53)
	leave.tooltip_text="Esc   Back to the letter" if _lead!="" else "Esc   Return to the title screen"
	_status=P.text(row,"","body",16 if compact else 18,P.color("muted"),"",true)
	_go=P.button(row,"Choose country",_on_proceed_pressed,"main","",18 if compact else 20)
	_go.custom_minimum_size.x=241 if compact else 285
	_go.tooltip_text="Ctrl + Enter   Continue to the map"
	refresh()
	if turn or had_focus:_edition_buttons[selected_era].grab_focus()
	else:_go.grab_focus()
	if turn and not GameState.settings.get("reduced_motion",false):
		bench.modulate.a=.32
		bench.create_tween().tween_property(bench,"modulate:a",1.,.18)


func _select_era(id:String) -> void:
	if id==selected_era or _posted or id not in ERAS:return
	selected_era=id
	_build(true)


func _select_archetype(id:String) -> void:
	if not sim_data.archetype_by_id.has(id):return
	selected_archetype=id
	refresh()


func _select_difficulty(id:String) -> void:
	if id not in ORDER:return
	selected_difficulty=id
	refresh()


func _toggle_modifier(slot:String,id:String) -> void:
	if not selected_modifiers.has(slot) or sim_data.modifier_by_id.get(id,{}).get("slot","")!=slot:return
	if not GameState.is_modifier_unlocked(id):return
	selected_modifiers[slot]="" if selected_modifiers[slot]==id else id
	refresh()


func refresh() -> void:
	var arch:Dictionary=sim_data.archetype_by_id[selected_archetype]
	var diff:Dictionary=sim_data.get_difficulty(selected_difficulty)
	var initial:=int(arch.base_stats.starting_mp)+int(diff.starting_mp_bonus)
	var cooldown:=float(arch.active_ability_cooldown_days)
	for id in selected_modifiers.values():
		if id=="":continue
		var effects:Dictionary=sim_data.modifier_by_id[id].effects
		initial+=int(effects.get("starting_mp",0))
		cooldown*=float(effects.get("ability_cooldown_mult",1.))
	var wait:=ceili(maxi(24,roundi(cooldown*6.))/6.)
	slides.refresh(arch,wait)
	form.refresh(diff,initial)
	_status.text=ERA_NOTES[selected_era] if not observer else "Observer mode follows local decisions. You can watch, change the speed and save. No career rewards."
	if not _lead.is_empty() and not observer:
		var fits_era:bool=(selected_era=="e1919")==(_route.era=="e1919")
		var fits_role:bool=_route.role=="" or selected_archetype==_route.role
		if fits_role and fits_era:
			_status.text=_route.title+"    /    "+Post.ROUTES[_lead]
		else:
			var role:=" as "+str(sim_data.archetype_by_id[_route.role].name) if _route.role!="" else ""
			var period:="in 1919" if _route.era=="e1919" else "after 1919"
			_status.text="To follow the letter, play %s%s. You can also start a different game."%[period,role]
	_go.text="Choose country" if not observer else "Choose where to watch"
	_go.disabled=not form.valid_seed()


# Control + Enter must also work while a focused choice would consume
# the ordinary Enter key. The campaign still validates name and seed.
func _input(event:InputEvent) -> void:
	if _posted or GameState._fading or not is_visible_in_tree():return
	var shortcut:bool=event is InputEventKey and event.pressed and not event.echo and event.ctrl_pressed and event.keycode in [KEY_ENTER,KEY_KP_ENTER]
	var pad:bool=event is InputEventJoypadButton and event.pressed and event.button_index==JOY_BUTTON_START
	if shortcut or pad:
		get_viewport().set_input_as_handled()
		_on_proceed_pressed()


func _unhandled_input(event:InputEvent) -> void:
	if _posted:return
	if event.is_action_pressed("ui_cancel"):
		if form.genes:form.show_genes(false)
		elif slides.notes:slides.show_notes(false)
		else:
			get_viewport().set_input_as_handled()
			_leave()
			return
	elif event is InputEventKey and event.pressed and not event.echo and not event.ctrl_pressed and not event.alt_pressed:
		if get_viewport().gui_get_focus_owner() is LineEdit:return
		if event.keycode>=KEY_1 and event.keycode<=KEY_6:
			var pick:String=sim_data.archetypes[event.keycode-KEY_1].id
			_select_archetype(pick)
			slides.rows[pick].grab_focus()
		elif event.keycode==KEY_G:form.show_genes(not form.genes)
		elif event.keycode==KEY_F:slides.show_notes(not slides.notes)
		else:return
	elif event is InputEventJoypadButton and event.pressed and event.button_index in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:
		_select_era(ERAS[posmod(ERAS.find(selected_era)+(1 if event.button_index==JOY_BUTTON_RIGHT_SHOULDER else -1),ERAS.size())])
	else:return
	get_viewport().set_input_as_handled()


func _leave() -> void:
	if _posted:return
	_posted=true
	AudioManager.play_sfx("ui_close")
	if _lead!="":GameState.set_meta("return_letter",_lead)
	GameState.goto_scene("res://src/scenes/MainMenu.tscn")


func _configuration() -> Dictionary:
	var chosen:Array[String]=[]
	for slot in selected_modifiers:
		var id:String=selected_modifiers[slot]
		if id!="" and GameState.is_modifier_unlocked(id):chosen.append(id)
	var designation:=form.name_edit.text.strip_edges()
	if designation=="":designation=RANDOM_NAMES.pick_random()
	var digits:=form.seed_edit.text.strip_edges()
	var number:=int(digits) if not digits.is_empty() else randi_range(10000,9999999)
	var cfg:={"era":selected_era,"strain_name":designation,"archetype_id":selected_archetype,
		"difficulty_id":selected_difficulty,"modifier_ids":chosen,"seed":number,"observer":observer,
		"civic":true,"cases":true,"is_tutorial":false,"skip_origin_picker":false}
	if sim_data.region_by_id.has(_origin):cfg.starting_region_id=_origin
	return cfg


func _on_proceed_pressed() -> void:
	if _posted:return
	if not form.valid_seed():
		form.show_genes(false)
		form.seed_edit.grab_focus()
		return
	_posted=true
	AudioManager.play_sfx("ui_open")
	GameState.pending_loaded_state=null
	GameState.career["last_era"]=selected_era
	GameState.save_profile()
	GameState.pending_campaign_config=_configuration()
	GameState.goto_scene("res://src/scenes/GameSession.tscn")
