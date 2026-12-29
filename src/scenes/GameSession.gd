extends Control

## Campaign host. Widgets consume a single state. Orders owns simulation
## time, the wire routes public statements and the display owns layout.
const Display:=preload("res://src/ui/FieldDisplay.gd")
const Orders:=preload("res://src/core/Orders.gd")
const Wire:=preload("res://src/ui/CampaignWire.gd")
const Effects:=preload("res://src/ui/FieldEffects.gd")
const Index:=preload("res://src/ui/AtlasIndex.gd")
const Services:=preload("res://src/ui/CivicDesk.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const Story:=preload("res://src/sim/StoryCampaign.gd")
const Director:=preload("res://src/ui/StoryDirector.gd")
const Press:=preload("res://src/ui/BulletinDesk.gd")
const Break:=preload("res://src/ui/CampaignBreak.gd")
const Sheet:=preload("res://src/ui/EditionSheet.gd")
var sim_data:SimData
var engine:SimEngine
var map_view:WorldMapView
var globe_view:GlobeView
var country_inspector:CountryInspector
var stats_overlay:WorldStatsOverlay
var evolution_screen:EvolutionScreen
var speed_index:=1
var _previous_speed:=1
var _last_autosave_day:=0
var _in_origin_pick:=false
var _selected_origin_id:=""
var _index:Index
var _hud_layer:Display
var _effects:Effects
var _wire:Wire
var _clock:=Orders.new()
var _stories:Director
var _desk:Press
var _next_mix:=.0
var _office:Services
var _pause_modal:Break
var _options_modal:OptionsModal
var _log:Sheet
var _era_intro:EraIntro
var _event_tapes:EventTapeFeed
var _blocked:=true
var _launched:=false
var _ending:=false
var _changed:=false
var _issue:=""
var _cooldown:=0.
var _saving:=false
var _multipliers:Array
var _base_speed:=4.2
var _last_day:=-1
var _booted:=false
var _held:=""
var _last_layout:=Vector2.ZERO
var _seek_rate:=20.


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	sim_data=SimData.get_shared()
	var resume:=GameState.pending_loaded_state!=null
	var cfg:Dictionary=GameState.pending_campaign_config
	if not resume and cfg.is_empty():
		cfg={"strain_name":"PAX-Zero","archetype_id":"bacteria","difficulty_id":"standard","modifier_ids":["cat_metabolic"],"seed":randi_range(100000,999999)}
		GameState.pending_campaign_config=cfg
	sim_data.apply_era(GameState.pending_loaded_state.era_id if resume else str(cfg.get("era",sim_data.default_era_id())))
	AudioManager.set_gramophone(str(sim_data.era.get("music",""))=="gramophone")
	theme=ThemeFactory.get_theme()
	engine=SimEngine.new(sim_data)
	map_view=WorldMapView.new()
	map_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	map_view.region_selected.connect(_on_map_region_selected)
	map_view.collectible_clicked.connect(_collect)
	add_child(map_view)
	globe_view=GlobeView.new()
	globe_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(globe_view)
	globe_view.setup(map_view)
	map_view.globe=globe_view
	map_view.world_speed=0.
	if resume:
		engine.load_state(GameState.pending_loaded_state)
		GameState.resume_run(engine.state)
		SimEngine.RegionalPress.connect_world(engine.state,sim_data)
		GameState.pending_loaded_state=null
		_enter_live_campaign(true)
	elif cfg.get("skip_origin_picker",false):
		_launch_campaign_with_origin(str(cfg.get("starting_region_id","egy")))
	else:
		_enter_origin_selection()
	_booted=true


func _enter_origin_selection() -> void:
	_in_origin_pick=true
	map_view.origin_selection_mode=true
	AudioManager.play_music("gameplay_tension")
	_open_index(true)


func _open_index(origin:=false) -> void:
	if _up(_index):return
	_index=Index.new()
	_index.origin=origin
	_index.current=str(GameState.pending_campaign_config.get("starting_region_id","egy")) if origin else map_view.selected_region_id
	_index.saved=map_view.selected_region_id
	_index.state=null if origin else engine.state
	_index.closed.connect(_return_to_setup if origin else _cancel_index)
	_index.accept.connect(_launch_campaign_with_origin if origin else _inspect)
	_index.selected.connect(_preview)
	add_child(_index)
	if origin:
		map_view.view_insets=Vector4(0.,0.,_index.panel.size.x+24.,0.)
		map_view.label_clip_right=_index.panel.size.x+24.
		map_view.tooltip_avoid_right=map_view.label_clip_right


func _preview(rid:String,centre:bool) -> void:
	if _in_origin_pick:
		_selected_origin_id=rid
		map_view.selected_region_id=rid
		map_view.refresh_gpu_state()
		if centre:map_view.focus_region(rid,maxf(1.9,map_view.target_zoom))


func _inspect(id:String) -> void:
	_cancel_index()
	_focus_report(id)


func _cancel_index() -> void:
	if is_instance_valid(_index):
		_index.hide()
		_index.queue_free()
		_index=null


func _return_to_setup() -> void:
	if GameState.pending_campaign_config.get("is_tutorial",false):
		GameState.goto_scene("res://src/scenes/MainMenu.tscn")
	else:
		GameState.pending_campaign_config.return_from_map=true
		GameState.pending_campaign_config.starting_region_id=_selected_origin_id
		GameState.goto_scene("res://src/scenes/CampaignSetup.tscn")


func _launch_campaign_with_origin(region_id:String) -> void:
	if _launched:return
	_cancel_index()
	var cfg:=SimState.play_config(GameState.pending_campaign_config)
	cfg.starting_region_id=region_id
	var teaching:=bool(cfg.get("is_tutorial",false))
	var observing:=bool(cfg.get("observer",false)) and not teaching
	if observing:
		cfg.case_observer=true
		cfg.civic_observer=true
	GameState.pending_campaign_config=cfg
	GameState.pending_loaded_ui_state={}
	engine.start_new_campaign(cfg)
	SimEngine.RegionalPress.connect_world(engine.state,sim_data)
	_check_save(GameState.start_run(engine.state,cfg))
	if not observing and not teaching:
		GameState.career.campaigns_started=int(GameState.career.get("campaigns_started",0))+1
		GameState.save_profile()
	_enter_live_campaign(false)
	map_view.focus_region(engine.state.starting_region_id,2.24)


func _enter_live_campaign(resume:bool) -> void:
	_launched=true
	_in_origin_pick=false
	map_view.origin_selection_mode=false
	map_view.selected_region_id=""
	map_view.bind_state(engine.state)
	_last_autosave_day=engine.state.get_day()
	_multipliers=sim_data.balance.get("speed_multipliers",[0.,1.,2.5,5.,10.])
	_base_speed=float(sim_data.balance.get("base_ticks_per_second",4.2))
	var ui:Dictionary=GameState.pending_loaded_ui_state
	GameState.pending_loaded_ui_state={}
	_previous_speed=clampi(int(ui.get("speed",1)),1,4)
	speed_index=0 if resume else _previous_speed
	_clock.setup(engine,_present,_handle_sim_events,_running,_stop_at_event)
	_wire=Wire.new()
	add_child(_wire)
	_wire.finished.connect(_on_campaign_ended)
	_hud_layer=Display.new()
	add_child(_hud_layer)
	_hud_layer.command.connect(_command)
	map_view.cinematic_changed.connect(_hud_layer.cinematic)
	_hud_layer.bind(map_view,globe_view,engine,_clock,_wire,ui)
	country_inspector=_hud_layer.country
	_effects=Effects.new()
	add_child(_effects)
	_effects.configure(engine,map_view,_hud_layer,_hud_layer.gauges)
	_effects.collected.connect(_after_collect)
	_effects.event.connect(_handle_sim_events)
	_event_tapes=EventTapeFeed.new()
	add_child(_event_tapes)
	_event_tapes.open_report.connect(_show_report)
	_wire.bind(engine,map_view,_event_tapes)
	_wire.publish()
	_stories=Director.new()
	add_child(_stories)
	_stories.focus_region.connect(_focus_report)
	_stories.changed.connect(_on_story_changed)
	_stories.closed.connect(_leave_reader)
	_stories.configure(engine)
	AudioManager.play_music("endgame_crisis" if engine.state.research_deployed else "gameplay_tension")
	AudioManager.listen(engine.state)
	if not resume and not engine.state.is_tutorial and DisplayServer.get_name()!="headless" and GameState.settings.get("era_intro",true) and not GameState.suppress_era_intro:
		_era_intro=EraIntro.new()
		add_child(_era_intro)
	_refresh_hud(true)
	if _issue!="":_warn(_issue)
	_set_hold(true)
	_cooldown=.1 if DisplayServer.get_name()!="headless" else 0.


func _leave_reader() -> void:
	_cooldown=.09
	_refresh_hud(true)


static func _up(item:Variant) -> bool:
	return is_instance_valid(item) and item.is_visible_in_tree() and not item.is_queued_for_deletion()


func _reading() -> bool:
	return _up(_stories) or _up(_desk) or _up(_office) or _up(_log) or _up(_index)


func _modal() -> bool:
	return _reading() or _up(evolution_screen) or _up(stats_overlay) or _up(_options_modal) or _up(_pause_modal) or _up(_era_intro)


func _panorama() -> bool:
	if not _up(country_inspector):return false
	return country_inspector._skyline._window.is_visible_in_tree()


func _is_held() -> bool:
	return _ending or _modal() or GameState._fading or _cooldown>0. or _hud_layer.tray.layers.visible or _panorama()


func _set_hold(lock:bool) -> void:
	_blocked=lock
	map_view.keyboard_locked=lock
	globe_view.keyboard_locked=lock
	map_view.world_speed=0. if lock else _rate()


func _rate() -> float:
	if _clock.stop_at>=0:return _seek_rate
	return float(_multipliers[clampi(speed_index,0,_multipliers.size()-1)])


func _running() -> bool:
	return not _is_held() and (speed_index>0 or _clock.stop_at>=0) and engine.state.status=="ongoing"


func _process(delta:float) -> void:
	if not _booted or _ending:return
	if _in_origin_pick:
		if is_instance_valid(_index):
			var room:=_index.panel.size.x+24.
			map_view.view_insets=Vector4(0.,0.,room,0.)
			map_view.label_clip_right=room
			map_view.tooltip_avoid_right=room
		return
	_next_mix-=delta
	if _next_mix<=.0 and DisplayServer.get_name()!="headless":
		_next_mix=.2
		if _panorama():
			var view:=country_inspector._skyline
			AudioManager.listen(engine.state,view._street,view._angle)
		else:
			AudioManager.listen(engine.state)
	var held:=_is_held()
	_cooldown=maxf(0.,_cooldown-delta)
	if not held and _clock.deliver():held=true
	var release:=_blocked and not held
	_set_hold(held)
	var live:bool=not held and not release and _rate()>0.
	if live and not _clock.observer:_effects._auto_collect_tick(delta,_rate())
	var before:=engine.state.tick
	var ticks:=_clock.advance(delta,_base_speed*_rate(),not live)
	if _ending or not is_inside_tree():return
	map_view.tick_frac=_clock.clock.fraction
	if ticks>0:
		map_view.refresh_gpu_state()
		_wire.roll()
		var day:=engine.state.get_day()
		if day>=_last_autosave_day+35:
			var check:=GameState.checkpoint(engine.state)
			if not check.ok:_warn("Branch copy failed. "+str(check.error))
			if _save_autosave():AudioManager.play_sfx("checkpoint")
			_last_autosave_day=day
		_refresh_hud()
	elif _changed:_refresh_hud(true)
	if held!=_is_held() or before!=engine.state.tick:_set_hold(_is_held())
	_hud_layer.frame(delta,speed_index,_blocked,_effects._photo_mode,_event_tapes)


func _present(kind:String,id:String) -> bool:
	if _clock.observer or _ending or _modal():return false
	if kind=="case":
		if Story.pending(engine.state).is_empty():return false
		_camera_down()
		_stories.poll()
		return _up(_stories)
	if kind=="service":
		_camera_down()
		_open_office("requests",id)
		return _up(_office)
	return false


func _set_speed(index:int) -> void:
	_clock.cancel()
	speed_index=clampi(index,0,4)
	if speed_index>0:_previous_speed=speed_index
	if _launched:
		_hud_layer.update_clock(speed_index,_is_held())
		_set_hold(_is_held())


func _toggle_time() -> void:
	_set_speed(0 if speed_index>0 or _clock.stop_at>=0 else _previous_speed)


func _next(weekly:=false) -> void:
	if _clock.stop_at>=0:
		_set_speed(0)
		return
	if not _clock.observer:
		if not Story.pending(engine.state).is_empty():
			_show_journal()
			return
		if not Civic.brief(engine.state).is_empty():
			_open_office("requests")
			return
	_clock.advance_to_next(weekly)
	_hud_layer.update_clock(speed_index,false)


func _stop_at_event(reason:String) -> void:
	_set_speed(0)
	if not _modal():_hud_layer.notices.push("TIME HELD",reason,ThemeFactory.COL_AMBER)


func _refresh_hud(force:=false) -> void:
	_changed=false
	if not is_instance_valid(_hud_layer) or _ending:return
	_hud_layer.refresh(speed_index,force)


func _handle_sim_events(events:Array) -> void:
	_wire.feed(events)
	_changed=true


func _on_story_changed() -> void:
	_handle_sim_events(engine.last_events)
	map_view.refresh_gpu_state()
	_refresh_hud(true)
	_save_autosave()



func _open_office(page:="",highlight:="") -> void:
	if not Civic.enabled(engine.state) or _up(_office):return
	_office=Services.new()
	_office.engine=engine
	_office.start_tab=page
	_office.highlight=highlight
	_office.filed.connect(_on_filed)
	_office.locate.connect(_find_service)
	_office.closed.connect(_leave_reader)
	add_child(_office)


func _on_filed(result:Dictionary) -> void:
	_handle_sim_events(result.events)
	map_view.refresh_gpu_state()
	_refresh_hud(true)
	if not _save_autosave() and _up(_office):_office.report_problem(_issue)


func _find_service(rid:String,show_services:bool) -> void:
	if show_services:_hud_layer.layers(map_view.map_mode,"services")
	_focus_report(rid)


func _show_journal() -> void:
	if not engine.state.has_live_story():return
	_stories.open_journal()


func _show_report(item:Dictionary={}) -> void:
	if not is_instance_valid(_desk):
		_desk=Press.new()
		_desk.focus_region.connect(_focus_report)
		add_child(_desk)
	_desk.open_report(engine.state,item if not item.is_empty() else _wire.current)
	_hud_layer.teach(3)


func _show_desk() -> void:
	_show_report()


func _show_stats(section:=0) -> void:
	if not is_instance_valid(stats_overlay):
		stats_overlay=WorldStatsOverlay.new()
		stats_overlay.jump_to_region.connect(_focus_report)
		stats_overlay.closed.connect(_leave_reader)
		add_child(stats_overlay)
	stats_overlay.open(engine.state,section)
	_hud_layer.teach(4)


func _show_evolution() -> void:
	if _clock.observer:
		_show_stats(3)
		return
	if not is_instance_valid(evolution_screen):
		evolution_screen=EvolutionScreen.new()
		evolution_screen.closed.connect(_leave_reader)
		evolution_screen.state_changed.connect(_upgraded)
		add_child(evolution_screen)
	evolution_screen.open(engine)


func _upgraded() -> void:
	_handle_sim_events(engine.last_events)
	map_view.refresh_gpu_state()
	_refresh_hud(true)
	if not engine.state.owned_upgrades.is_empty():_hud_layer.teach(1)


func _options() -> void:
	if not is_instance_valid(_options_modal):
		_options_modal=OptionsModal.new()
		_options_modal.closed.connect(_preferences_closed)
		add_child(_options_modal)
	_options_modal.open("display")


func _preferences_closed() -> void:
	_hud_layer.sync_shortcuts()
	if _up(_pause_modal):_pause_modal.sync_shortcuts()
	_leave_reader()


func _toggle_pause_modal(guide:=false) -> void:
	if _up(_pause_modal):
		_pause_modal.close()
		return
	_pause_modal=Break.new()
	_pause_modal.engine=engine
	_pause_modal.observer=_clock.observer
	_pause_modal.field=guide
	_pause_modal.action.connect(_pause_action)
	_pause_modal.closed.connect(_leave_reader)
	add_child(_pause_modal)


func _pause_action(kind:String) -> void:
	match kind:
		"save","return":
			if not _save_autosave():
				_pause_modal.notify(_issue)
				return
			AudioManager.play_sfx("checkpoint")
			if kind=="return":
				_ending=true
				_set_hold(true)
				GameState.goto_scene("res://src/scenes/MainMenu.tscn")
			else:_pause_modal.notify("Campaign saved    /    Day %d"%engine.state.get_day())
		"options":_options()
		"tutorial":
			if _hud_layer.tutor:
				_hud_layer.tutor.stowed=false
				_hud_layer.tutor.refresh()
		_:_command(kind)


func _command(action:String,value:Variant=null) -> void:
	if _ending or not _launched:return
	if action=="speed":
		_set_speed(int(value))
		return
	if _modal():return
	if action=="case" and not engine.state.has_live_story():return
	if action in ["station","service"] and not Civic.enabled(engine.state):return
	# An explicit command from the visible inspector or clock should
	# dismiss the large view before acting, just as Escape would.
	if _panorama():country_inspector._skyline._window.hide()
	if action not in ["globe","reset"]:_camera_down()
	if action!="layers":_hud_layer.tray.dismiss()
	match action:
		"bulletin":_show_desk()
		"edition":_show_report(value)
		"station":_open_office("lines",str(value))
		"evolution":_show_evolution()
		"stats":_show_stats(int(value) if value!=null else 0)
		"menu":_toggle_pause_modal()
		"guide":_toggle_pause_modal(true)
		"case":_show_journal()
		"service":_open_office(str(value) if value else "")
		"find":_open_index()
		"notices":
			_log=_hud_layer.notices.open(self)
			_log.closed.connect(_leave_reader)
		"deselect":_clear_country()
		"centre":_focus_report(str(value))
		"ability":
			if not _clock.observer:_effects._on_active_ability_pressed()
		"collect":
			if not _clock.observer:_effects._on_collect_all_pressed()
		"next":_next(bool(value))
		"layers":_hud_layer.layers(value[0],value[1])
		"globe":
			AudioManager.play_sfx("ui_close" if globe_view.active else "ui_open")
			_hud_layer.projection()
		"reset":
			if globe_view.active:globe_view.reset_camera()
			else:map_view.reset_camera()
	_set_hold(_is_held())


func _on_map_region_selected(rid:String) -> void:
	if _in_origin_pick:
		if _up(_index) and rid!="":_index.pick(rid,false)
		return
	if not _launched or _ending or _modal() or _panorama() or _effects._photo_mode:return
	if _hud_layer.tray.layers.visible:
		_hud_layer.tray.dismiss()
		return
	_hud_layer.country_select(rid,false)
	_refresh_hud(true)


func _focus_report(rid:String) -> void:
	if not engine.state.regions.has(rid):return
	_set_speed(0)
	_hud_layer.country_select(rid,true)
	_refresh_hud(true)


func _clear_country() -> void:
	_hud_layer.country_select("",false)
	_refresh_hud(true)


func _collect(cid:int,_position:Vector2) -> void:
	if not _launched or _clock.observer or _is_held() or _effects._photo_mode:return
	_effects.take(cid)


func _after_collect() -> void:
	_hud_layer.teach(0)
	_refresh_hud()


func _camera_down() -> void:
	if _effects._photo_mode:
		_effects._set_photo_mode(false)
		_event_tapes.show()


func _warn(message:String) -> void:
	_hud_layer.notices.push("SAVE FAILED",message,ThemeFactory.COL_CRIMSON_HOT)


func _check_save(result:Dictionary) -> bool:
	var ok:=bool(result.get("ok",false))
	_issue="" if ok else "Could not save. "+str(result.get("error","Please try again."))
	if not ok and _launched:_warn(_issue)
	return ok


func _save_autosave() -> bool:
	if not _launched or _ending or _saving or engine.state.status!="ongoing":return false
	_saving=true
	var ui:=_hud_layer.snapshot()
	ui.speed=_previous_speed
	var result:=GameState.save_run(engine.state,ui)
	_saving=false
	return _check_save(result)


func save_for_exit() -> Dictionary:
	if not _booted or not _launched or _ending or engine.state.status!="ongoing":return {"ok":true}
	return {"ok":_save_autosave(),"error":_issue}


func _notification(what:int) -> void:
	if not _booted or not _launched or _ending:return
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and GameState.settings.get("pause_unfocused",false):
		_set_speed(0)


func _on_campaign_ended() -> void:
	if _ending:return
	_ending=true
	_set_hold(true)
	GameState.last_completed_state=engine.state
	GameState.record_campaign_result(engine.state)
	AudioManager.play_sfx("victory_stinger" if engine.state.status=="victory" else "defeat_stinger")
	match engine.state.status:
		"victory":AudioManager.play_voice("victory")
		"defeat_countermeasure":AudioManager.play_voice("defeat_cure")
		_:AudioManager.play_voice("defeat_burnout")
	GameState.goto_scene("res://src/scenes/CampaignResultScreen.tscn")


func _input(ev:InputEvent) -> void:
	if not _booted or not _launched or _ending or GameState._fading:return
	if _panorama() and ev.is_action_pressed("ui_cancel"):
		country_inspector._skyline._window.hide()
		get_viewport().set_input_as_handled()
		return
	if not ev is InputEventKey or not ev.pressed or ev.echo or ev.alt_pressed or ev.ctrl_pressed:return
	if _panorama() or _reading() or _up(_options_modal) or _up(_era_intro) or _up(_pause_modal) or _up(evolution_screen):return
	match ev.keycode:
		KEY_TAB:
			if _up(stats_overlay):stats_overlay.close()
			else:_command("stats")
		KEY_SPACE:
			if _modal() or _hud_layer.tray.layers.visible:return
			_toggle_time()
		KEY_W,KEY_A,KEY_S,KEY_D:
			if not _modal():get_viewport().gui_release_focus()
			return
		_:return
	get_viewport().set_input_as_handled()


func _unhandled_input(ev:InputEvent) -> void:
	if not _booted or not _launched or _ending or GameState._fading:return
	if _modal() or _panorama():return
	if ev.is_action_pressed("ui_cancel"):
		if _effects._photo_mode:_camera_down()
		elif _hud_layer.tray.layers.visible:_hud_layer.tray.dismiss()
		elif country_inspector.visible:_clear_country()
		else:_command("menu")
	elif ev is InputEventJoypadButton and ev.pressed and ev.button_index==JOY_BUTTON_START:
		_command("menu")
	elif ev is InputEventKey and ev.pressed and not ev.echo and not ev.alt_pressed and not ev.ctrl_pressed:
		match GameState.MapKeys.action(GameState.settings,ev.keycode):
			KEY_Q,KEY_E:_command("evolution")
			KEY_J:_command("case")
			KEY_B:_command("bulletin")
			KEY_C:_command("service")
			KEY_N:_command("notices")
			KEY_F:_command("find")
			KEY_G:_command("globe")
			KEY_R:_command("reset")
			KEY_L:
				_camera_down()
				_hud_layer.tray.toggle()
			KEY_X:_command("collect")
			KEY_1,KEY_2,KEY_3,KEY_4:_set_speed(ev.keycode-KEY_1+1)
			KEY_5:_command("next",ev.shift_pressed)
			KEY_F1:_command("guide")
			KEY_H:
				_hud_layer.tray.dismiss()
				if country_inspector.visible:_clear_country()
				_effects._set_photo_mode(not _effects._photo_mode)
				_event_tapes.visible = not _effects._photo_mode
			KEY_F11:
				if not _effects._photo_mode:return
				_effects._toggle_markers()
			KEY_F12:
				if not _effects._photo_mode:return
				_effects._save_photo()
			_:return
	else:return
	get_viewport().set_input_as_handled()

