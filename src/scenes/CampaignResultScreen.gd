extends Control

## One map, one campaign and one permanent register. The documentary and
## personal files suspend the underlying replay until the reader returns.

var sim_state: SimState
var sim_data: SimData

var _playback_map: WorldMapView
var _replay_hud: _ReplayHudOverlay = null
var _chart: TimelineChart
var _scrub: HSlider
var _btn_play: Button
var _lbl_frame: Label
var _playing: bool = true
var _scrub_resume: int = -1   # while the pointer reads the chart: 1 = resume playing after, 0 = stay paused
var _play_accum: float = 0.0
var _frame_idx: int = 0
var _btn_card: Button
var _lbl_card: Label
var _card_path: String = ""
# Short windows keep the controls visible beside a scrolling register.
var _compact: bool = false
var _archive_open := false
var _broadcast_active := false
var _content: Control
var _taking_card := false
const Dossier := preload("res://src/ui/WorldDossier.gd")


func _ready() -> void:
	sim_data = SimData.get_shared()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sim_state = GameState.last_completed_state
	if sim_state == null:
		var e := SimEngine.new(sim_data)
		e.start_new_campaign({"strain_name": "Demo", "archetype_id": "bacteria", "starting_region_id": "egy"})
		sim_state = e.state
	sim_data.apply_era(sim_state.era_id)
	theme = ThemeFactory.get_theme()
	AudioManager.set_gramophone(str(sim_data.era.get("music", "")) == "gramophone")
	AudioManager.play_music("record")
	if NewsBroadcast.wanted() and not GameState.viewing_archive:
		_play_documentary(true)
		return
	_build_ui()
	_set_frame(0)
	set_process(true)


func _play_documentary(first: bool = false, return_to: Control = null) -> void:
	if _broadcast_active or _taking_card:
		return
	_broadcast_active = true
	var saved_focus := get_viewport().gui_get_focus_owner()
	if _content:
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
	set_process(false)
	var nb := preload("res://src/ui/Retrospective.gd").new()
	nb.setup(sim_state)
	add_child(nb)
	nb.finished.connect(func():
		if first:
			_build_ui()
			_set_frame(0)
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED
		set_process(true)
		move_child(nb, -1)
		nb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		nb.focus_mode = Control.FOCUS_NONE
		nb.set_process_input(false)
		if bool(GameState.settings.get("reduced_motion", false)):
			nb.queue_free()
		else:
			var tw := create_tween()
			tw.tween_property(nb, "modulate:a", 0.0, 0.35)
			tw.tween_callback(nb.queue_free)
		_broadcast_active = false
		if is_instance_valid(return_to):
			set_process(false)
			_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
			return_to.restore_after_film()
		elif is_instance_valid(saved_focus) and saved_focus.is_visible_in_tree():
			saved_focus.grab_focus()
		else:
			(_btn_card if _btn_play.disabled else _btn_play).grab_focus()
	, CONNECT_ONE_SHOT)


func _open_dossier(tab: int = 0) -> void:
	if _archive_open or _broadcast_active or _taking_card:
		return
	var saved_focus := get_viewport().gui_get_focus_owner()
	_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
	_archive_open = true
	set_process(false)
	var archive := Dossier.new()
	archive.state = sim_state
	archive.initial_tab = tab
	archive.closed.connect(func():
		_archive_open = false
		_content.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED
		if is_instance_valid(saved_focus) and saved_focus.is_visible_in_tree():
			saved_focus.grab_focus()
		else:
			(_btn_card if _btn_play.disabled else _btn_play).grab_focus()
		set_process(true))
	archive.watch.connect(_play_documentary.bind(false, archive))
	archive.jump.connect(_jump_to_day)
	archive.jump_tick.connect(_jump_to_tick)
	archive.forked.connect(func(result: Dictionary):
		GameState.career["campaigns_started"] = int(GameState.career.get("campaigns_started", 0)) + 1
		GameState.save_profile()
		GameState.continue_run(result))
	add_child(archive)
	ThemeFactory.pop_in(archive)


const P := preload("res://src/ui/Print.gd")
const Ledger := preload("res://src/core/CareerLedger.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
var _panel: ScrollContainer
var _service_status: Label
var _lenses := []
var _service_frames := {}


func _color(name: String) -> Color:
	return P.color(name,sim_state.era_id)


func _result_button(parent: Control, caption: String, fn: Callable, primary: bool = false) -> Button:
	return P.button(parent,caption,fn,"main" if primary else "quiet",sim_state.era_id,15)


func _build_ui() -> void:
	var era := sim_state.era_id
	_compact=get_viewport_rect().size.y<840
	var base := P.panel(self,_color("ground"))
	base.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_content=base
	var root := P.col(P.margin(base,24,14 if _compact else 22),9 if _compact else 14)
	var head := P.row(root,18)
	var rule := P.rule(head,_color("key"),6,true)
	if era=="e2019": rule.color=_color("action")
	var h := P.col(head,1,true)
	var line := "ARCHIVE" if GameState.viewing_archive else "CAMPAIGN COMPLETE"
	if Ledger.observer(sim_state): line="OBSERVER RECORD"
	var article := "%s   /   %s   /   %s" % [line,EraStyle.get_s("result_line","Modern day").to_upper(),sim_state.difficulty_id.to_upper()]
	P.text(h,article,"label",14,_color("soft"),era,true)
	var verdict: String = Memory.verdict(sim_state)[1]
	var result := "Victory" if sim_state.status=="victory" else "Defeat"
	P.text(h,result+"    /    "+verdict,"title",31 if _compact else 41,_color("type"),era)
	var start := Memory.label(sim_state,sim_state.starting_region_id,0)
	var details := P.text(h,sim_state.strain_name+"    ·    "+sim_state.archetype_id.capitalize()+"    ·    "+start,"body",16,_color("muted"),era)
	details.clip_text=true
	details.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	details.mouse_filter=Control.MOUSE_FILTER_PASS
	details.tooltip_text=details.text+"\n"+sim_state.end_reason
	var score := P.col(head,1)
	score.alignment=BoxContainer.ALIGNMENT_CENTER
	P.text(score,"RATING    %d OF 5" % int(sim_state.final_rating),"label",14,_color("soft"),era).horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	P.text(score,FormatUtil.format_commas(float(sim_state.final_score))+" pts","number",31,_color("type"),era).horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	P.rule(root,_color("line"))
	var body := P.row(root,18)
	body.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var pbv := P.col(body,7,true)
	pbv.size_flags_stretch_ratio=1.75
	var controls := P.row(pbv,6)
	P.text(controls,"PLAYBACK","label",14,_color("soft"),era)
	P.gap(controls)
	var names := ["Activity","Reach","Serum" if era=="e1919" else "Cure"]
	for i in names.size():
		var option := P.button(controls,names[i],_lens.bind(i),"chosen" if i==0 else "quiet",era,14)
		_lenses.append(option)
	_playback_map = WorldMapView.new()
	_playback_map.replay_lift = 1.0 # a won game ends with the world dead: keep it readable
	_playback_map.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_playback_map.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pbv.add_child(_playback_map)
	_replay_hud = _ReplayHudOverlay.new()
	_replay_hud.map_view = _playback_map
	if sim_data.region_by_id.has(sim_state.starting_region_id):
		var sr_o: Dictionary = sim_data.region_by_id[sim_state.starting_region_id]
		_replay_hud.origin_uv = Vector2(float(sr_o["uv_center"][0]), float(sr_o["uv_center"][1]))
		_replay_hud.origin_name = str(sr_o["name"]).to_upper()
	_replay_hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_replay_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_playback_map.add_child(_replay_hud)

	var ctrl_h := P.row(pbv,10)
	_btn_play=P.button(ctrl_h,"Pause",_toggle_play,"main",era)
	_btn_play.custom_minimum_size.x=90
	_btn_play.disabled=sim_state.snapshots.size()<2
	if _btn_play.disabled or bool(GameState.settings.get("reduced_motion",false)):
		_stop_replay()
	_scrub=HSlider.new()
	_scrub.min_value=0
	_scrub.max_value=maxi(0,sim_state.snapshots.size()-1)
	_scrub.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_scrub.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_scrub.value_changed.connect(func(value: float):
		_stop_replay()
		_set_frame(int(value)))
	ctrl_h.add_child(_scrub)
	_lbl_frame=P.text(ctrl_h,"","number",14,_color("type"),era)
	_lbl_frame.custom_minimum_size.x=245
	_lbl_frame.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_chart=TimelineChart.new()
	_chart.custom_minimum_size.y=106 if _compact else 142
	_chart.interactive = true
	_chart.tooltip_text = ""
	var notable: Array = []
	var reports := GameState.library.reports_for(sim_state)
	for ev in reports:
		if str(ev.get("kind", "")) in ["decision", "ending", "milestone", "collapse", "research", "alert", "outcome", "mutation", "recovery", "combo"] or str(ev.get("tag", "")) in ["official", "scientist", "letter", "joke"]:
			notable.append(ev)
	_chart.events = notable
	_chart.scrubbed.connect(func(i: int):
		if _scrub_resume < 0:
			_scrub_resume = 1 if _playing else 0
		_playing = false
		_set_frame(i))
	_chart.scrub_released.connect(func():
		if _scrub_resume == 1:
			_playing = true
		_scrub_resume = -1)
	_chart.picked.connect(func(i: int):
		_scrub_resume = 0
		_playing = false
		_btn_play.text = "Play"
		AudioManager.play_sfx("ui_click")
		_set_frame(i))
	pbv.add_child(_chart)
	_build_register(body)
	P.rule(root,_color("line"))
	if GameState.archive_error != "":
		var failed := HBoxContainer.new()
		var note := Label.new()
		note.text = "SAVE NOTICE    /    " + GameState.archive_error
		note.add_theme_color_override("font_color", ThemeFactory.COL_AMBER)
		note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		failed.add_child(note)
		_result_button(failed, "RETRY SAVE", func():
			if GameState.archive_run(sim_state):
				failed.queue_free()
			else:
				note.text = "SAVE NOTICE    /    " + GameState.archive_error)
		root.add_child(failed)
	var bot := P.row(root,7)
	_btn_card=_result_button(bot,"Save card",_save_card)
	_btn_card.tooltip_text="Save a shareable image of this world."
	# where the card went: the path, trimmed to the space there is (full path in the tooltip); click opens the folder
	_lbl_card = Label.new()
	_lbl_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lbl_card.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_lbl_card.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_lbl_card.mouse_filter = Control.MOUSE_FILTER_STOP
	_lbl_card.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_lbl_card.add_theme_font_override("font", ThemeFactory.font_mono())
	_lbl_card.add_theme_font_size_override("font_size", 14)
	_lbl_card.add_theme_color_override("font_color", ThemeFactory.COL_TEXT_MUTED)
	_lbl_card.gui_input.connect(func(ev: InputEvent):
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and _card_path != "":
			if not GameState.web_download(_card_path):
				OS.shell_open(ProjectSettings.globalize_path(_card_path.get_base_dir())))
	bot.add_child(_lbl_card)

	_lbl_card.clip_text=true
	_result_button(bot,"Documentary",_play_documentary).tooltip_text="Play the personal retrospective    [F]"
	_result_button(bot,"Campaign file",_open_dossier).tooltip_text="Read the newspapers, follow the timeline or examine recordings    [P]"
	_result_button(bot,"Compare",_open_dossier.bind(3))
	if not sim_state.flavor.get("archive",{}).get("bookmarks",[]).is_empty():
		_result_button(bot,"Branch",_open_dossier.bind(2))
	_result_button(bot,"Retry world",GameState.retry_world.bind(sim_state),true).tooltip_text="Same era, seed and starting place. The current world stays in the archive."
	_result_button(bot,"New campaign",GameState.goto_scene.bind("res://src/scenes/CampaignSetup.tscn"))
	_result_button(bot,"Library" if GameState.viewing_archive else "Main menu",_leave_results)
	(_btn_card if _btn_play.disabled else _btn_play).grab_focus.call_deferred()


func _lens(index: int):
	_playback_map.set_map_mode(index)
	for i in _lenses.size():
		P.action(_lenses[i],"chosen" if index==i else "quiet",sim_state.era_id,14)


func _build_register(parent: Control):
	var era := sim_state.era_id
	var paper := era=="e1919"
	var ink := _color("ink" if paper else "type")
	var muted := Color(ink,.85) if paper else _color("muted")
	var mark := _color("mark" if paper else "soft")
	var wrap := P.panel(parent,_color("paper" if paper else "stock"),16,14)
	wrap.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var v := P.col(wrap,8,true)
	P.text(v,"FINAL REGISTER" if paper else "FINAL RECORD","label",15,mark,era)
	P.rule(v,_color("mark" if paper else "key"),2)
	var strips := [["Duration","1 day" if sim_state.get_day()==1 else "%d days" % sim_state.get_day()],["Countries","%d / %d" % [sim_state.regions_reached,sim_data.regions.size()]],
		["Dead",FormatUtil.format_exact_short(sim_state.global_collapsed)],["Serum" if paper else "Cure","%.1f%%" % sim_state.research_progress],
		["Traits (mutated)","%d   (%d)" % [sim_state.owned_upgrades.size(),sim_state.mutation_count]],["DNA spent","%d / %d" % [sim_state.total_mp_spent,sim_state.total_mp_earned]]]
	for j in 2:
		var row := P.row(v,9)
		for k in 3:
			var value: Array = strips[3*j+k]
			var cell := P.col(row,0,true)
			P.text(cell,value[0],"body",15,muted,era)
			P.text(cell,value[1],"number",16,ink,era,true)
	P.rule(v,Color(mark,.48))
	_service_status=P.text(v,"","number",14,mark,era,true)
	_service_status.visible=Civic.enabled(sim_state)
	_panel=ScrollContainer.new()
	_panel.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_panel.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_panel.follow_focus=true
	v.add_child(_panel)
	var gutter:=P.margin(_panel,0,0,9,0)
	gutter.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var col := P.col(gutter,8,true)
	var meta: Dictionary=sim_state.flavor.get("archive",{})
	var story: Dictionary=sim_state.flavor.get("story",{})
	if story.get("ending","")!="":
		P.text(col,story.ending,"head",22,ink,era,true)
	if sim_state.press_name!="":
		P.text(col,"Known in the press as "+sim_state.press_name,"body",16,muted,era,true)
	if sim_state.status=="victory":
		var last := str(SimFlavor.last_human(sim_state,sim_data).get("line",""))
		if last!="": P.text(col,last,"body",16,ink,era,true)
	var awards := []
	for id in meta.get("ledger",{}).get("seals",[]):
		if Ledger.DISTINCTIONS.has(id): awards.append(Ledger.DISTINCTIONS[id][0])
	for feat in meta.get("feats",GameState.last_feats): awards.append(str(feat.title))
	if not awards.is_empty():
		P.text(col,"Distinctions    /    "+", ".join(awards),"strong",16,mark,era,true)
	var genes := []
	for gene in ([] if GameState.viewing_archive else GameState.newly_unlocked_modifiers):
		genes.append(str(sim_data.modifier_by_id.get(gene,{}).get("name",gene)))
	if not genes.is_empty():
		P.text(col,"Unlocked    /    "+", ".join(genes),"strong",16,mark,era,true)
	var ep := SimFlavor.epilogue(sim_state,sim_data)
	if ep.get("text","")!="":
		P.text(col,ep.text,"body",17,ink,era,true)
		P.text(col,ep.get("cite",""),"strong",14,mark,era,true)
	P.rule(col,Color(mark,.48))
	if sim_state.end_reason!="":
		P.text(col,"CAMPAIGN REVIEW","label",14,mark,era)
		P.text(col,sim_state.end_reason,"body",16,ink,era,true)
		P.rule(col,Color(mark,.48))
	P.text(col,"MOMENTS ON THE MAP","label",14,mark,era)
	for moment in Memory.read(sim_state):
		var label: String=moment.title
		if moment.role=="The hearing": label="Hearing    /    "+label
		var link := P.button(col,"Day %d    /    %s" % [moment.day,label],_jump_to_tick.bind(int(moment.tick)),"paper" if paper else "quiet",era)
		link.alignment=HORIZONTAL_ALIGNMENT_LEFT
		link.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		link.tooltip_text=str(moment.copy)
	P.button(v,"Decisions and local records" if sim_state.in_scenario() else "Local records",_open_dossier.bind(5),"paper" if paper else "quiet",era)


func _leave_results() -> void:
	if GameState.viewing_archive:
		GameState.set_meta("return_world", sim_state.flavor.get("archive", {}).get("id", ""))
	GameState.goto_scene("res://src/scenes/MainMenu.tscn")


func _stop_replay() -> void:
	_scrub_resume = -1
	_playing = false
	_btn_play.text = "Still" if _btn_play.disabled else "Play"


func _toggle_play() -> void:
	if _btn_play.disabled or _taking_card:
		return
	_playing = not _playing
	_scrub_resume = -1
	_btn_play.text = "Pause" if _playing else "Play"


func _input(event: InputEvent) -> void:
	if _archive_open or _broadcast_active or not is_visible_in_tree():
		return
	if _taking_card:
		if event is InputEventMouseButton or event is InputEventKey or event is InputEventJoypadButton:
			get_viewport().set_input_as_handled()
		return
	var viewport := get_viewport()
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_SPACE: _toggle_play()
			KEY_F: _play_documentary()
			KEY_P: _open_dossier()
			KEY_ESCAPE: _leave_results()
			KEY_HOME, KEY_END:
				_stop_replay()
				_set_frame(0 if event.keycode == KEY_HOME else sim_state.snapshots.size() - 1)
			_: return
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_START: _toggle_play()
			JOY_BUTTON_X: _open_dossier()
			JOY_BUTTON_Y: _play_documentary()
			JOY_BUTTON_B: _leave_results()
			JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER:
				_stop_replay()
				_set_frame(_frame_idx + (1 if event.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1))
			_: return
	else:
		return
	viewport.set_input_as_handled()


func _jump_to_day(day: int) -> void:
	_jump_to_tick(day*6)


func _jump_to_tick(tick: int):
	if sim_state.snapshots.is_empty(): return
	_stop_replay()
	_set_frame(maxi(0,Memory.snapshot(sim_state,tick)))


func _set_frame(idx: int) -> void:
	if sim_state.snapshots.is_empty():
		return
	_frame_idx = clampi(idx, 0, sim_state.snapshots.size() - 1)
	var snap: Dictionary = sim_state.snapshots[_frame_idx]
	_playback_map.set_playback_snapshot(snap)
	if Civic.enabled(sim_state):
		var tick := Memory._tick(snap)
		if not _service_frames.has(tick):
			var open := Civic.routes(sim_state,tick).filter(func(x):return x.open).size()
			var live := Civic.stations(sim_state,tick).filter(func(x):return x.on_air).size()
			var venue := "wire offices" if sim_state.era_id=="e1919" else "stations"
			_service_frames[tick]="Day %d    /    %d routes    ·    %d %s" % [snap.day,open,live,venue]
		_service_status.text=_service_frames[tick]
	if _replay_hud != null:
		_replay_hud.set_snapshot(snap)
	_chart.set_data(sim_state.snapshots, _frame_idx)
	_scrub.set_value_no_signal(_frame_idx)
	_lbl_frame.text = "DAY %d  ·  %d/%d  ·  %s %d%%" % [
		int(snap.get("day", 0)),
		int(snap.get("regions_reached", 0)),
		sim_data.regions.size(),
		"SERUM" if sim_state.era_id=="e1919" else "CURE",
		int(round(float(snap.get("research_pct", 0.0)) * 100.0)),
	]


func _process(delta: float) -> void:
	if not _playing or _taking_card or sim_state.snapshots.size() <= 1:
		return
	# Leave short runs on screen long enough to read, even with just two samples.
	_play_accum += delta * clampf(float(sim_state.snapshots.size()) / 24.0, 0.6, 30.0)
	if _play_accum >= 1.0:
		var nxt: int = (_frame_idx + int(_play_accum)) % sim_state.snapshots.size()
		_play_accum = fmod(_play_accum, 1.0)
		_set_frame(nxt)


## SAVE CARD: show the final frame of the replay, let the map's fronts settle, grab that part of the screen
## and hand it to OutbreakCard, which lays out the shareable PNG in user://cards/.
func _save_card() -> void:
	if _btn_card == null or _btn_card.disabled:
		return
	AudioManager.play_sfx("ui_click")
	_lbl_card.text = ""
	_btn_card.disabled = true
	_btn_card.text = "SAVING…"
	_taking_card = true
	var old_frame := _frame_idx
	_chart.interactive = false
	var was_playing: bool = _playing
	_playing = false
	_btn_play.text = "Play"
	_set_frame(sim_state.snapshots.size() - 1)
	# no hover or selection outline on the picture
	var old_filter: Control.MouseFilter = _playback_map.mouse_filter
	var old_sel: String = _playback_map.selected_region_id
	_playback_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_playback_map.hovered_region_id = ""
	_playback_map.selected_region_id = ""
	if _replay_hud != null:
		_replay_hud.visible = false
	_playback_map.refresh_gpu_state()
	await get_tree().create_timer(1.4).timeout   # displayed coverage eases toward the frame (~1 s)
	if not is_inside_tree():
		return
	await RenderingServer.frame_post_draw
	if not is_inside_tree():
		return
	var vp: Viewport = get_viewport()
	var shot: Image = vp.get_texture().get_image()
	if _replay_hud != null:
		_replay_hud.visible = true
	_playback_map.mouse_filter = old_filter
	_playback_map.selected_region_id = old_sel
	_playback_map.refresh_gpu_state()
	var xf: Transform2D = vp.get_final_transform() * _playback_map.get_global_transform_with_canvas()
	var r := Rect2(xf.origin, _playback_map.size * xf.get_scale()).intersection(Rect2(Vector2.ZERO, Vector2(shot.get_size())))
	var map_img: Image = null
	if r.size.x > 16.0 and r.size.y > 16.0:
		# keep the card's 16:9 window: trim the map's long side around its centre
		var want: float = 16.0 / 9.0
		if r.size.x / r.size.y > want:
			var nw: float = r.size.y * want
			r = Rect2(r.position.x + (r.size.x - nw) * 0.5, r.position.y, nw, r.size.y)
		else:
			var nh: float = r.size.x / want
			r = Rect2(r.position.x, r.position.y + (r.size.y - nh) * 0.5, r.size.x, nh)
		map_img = shot.get_region(Rect2i(r))
	var linear: bool = bool(ProjectSettings.get_setting("rendering/viewport/hdr_2d", false))
	_card_path = await OutbreakCard.save(self, sim_state, map_img, linear)
	if not is_inside_tree():
		return
	_btn_card.disabled = false
	_btn_card.text = "Save card"
	_taking_card = false
	_chart.interactive = true
	_set_frame(old_frame)
	_playing = was_playing
	_btn_play.text = "Still" if _btn_play.disabled else ("Pause" if _playing else "Play")
	if _card_path != "":
		AudioManager.play_sfx("collect_mp")
		# file name first, then the folder, so a narrow window trims the folder rather than the name
		var full: String = ProjectSettings.globalize_path(_card_path)
		if GameState.web_download(_card_path):
			_lbl_card.text = "Downloaded %s" % full.get_file()
			_lbl_card.tooltip_text = "Click to download it again"
		else:
			_lbl_card.text = "Saved %s  to  %s" % [full.get_file(), full.get_base_dir()]
			_lbl_card.tooltip_text = full + "\n(click to open the folder)"
	else:
		_lbl_card.text = "Could not save the card."
		_lbl_card.tooltip_text = ""


class _ReplayHudOverlay extends Control:
	## Documentary overlay on the Results playback map: Origin Zero pin + live bottom-left replay readout.
	var map_view: WorldMapView = null
	var origin_uv: Vector2 = Vector2(-1.0, -1.0)
	var origin_name: String = ""
	var _day: int = 0
	var _inf_pct: float = 0.0
	var _dead_pct: float = 0.0
	var _cure_pct: float = 0.0
	var _t: float = 0.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(true)

	func set_snapshot(snap: Dictionary) -> void:
		_day = int(snap.get("day", 0))
		_inf_pct = clampf(float(snap.get("active_pct", 0.0)) * 100.0, 0.0, 100.0)
		_dead_pct = clampf(float(snap.get("collapsed_pct", 0.0)) * 100.0, 0.0, 100.0)
		_cure_pct = clampf(float(snap.get("research_pct", 0.0)) * 100.0, 0.0, 100.0)
		queue_redraw()

	func _process(delta: float) -> void:
		if not bool(GameState.settings.get("reduced_motion", false)):
			_t += delta
			queue_redraw()

	func _draw() -> void:
		if map_view == null or size.x < 120.0:
			return
		var f_mono: Font = ThemeFactory.font_mono()
		var f_caps: Font = ThemeFactory.font_caps()
		var reduced: bool = bool(GameState.settings.get("reduced_motion", false))
		# 1. Pulsing Origin Zero reticle pinned on Patient Zero's starting country
		if origin_uv.x >= 0.0:
			var op: Vector2 = map_view.uv_to_screen(origin_uv)
			if op.x > 16.0 and op.x < size.x - 16.0 and op.y > 16.0 and op.y < size.y - 36.0:
				var cr: Color = ThemeFactory.cb_color(ThemeFactory.COL_AMBER, Color(1.0, 0.86, 0.22))
				var ring_f: float = 0.45 if reduced else fposmod(_t * 0.55, 1.0)
				draw_arc(op, lerpf(6.0, 22.0, ring_f), 0.0, TAU, 28, Color(cr.r, cr.g, cr.b, (1.0 - ring_f) * 0.78), 1.5, true)
				draw_arc(op, 7.0, 0.0, TAU, 20, Color(cr.r, cr.g, cr.b, 0.88), 1.3, true)
				draw_line(op + Vector2(-10.0, 0), op + Vector2(-4.0, 0), cr, 1.2)
				draw_line(op + Vector2(4.0, 0), op + Vector2(10.0, 0), cr, 1.2)
				draw_line(op + Vector2(0, -10.0), op + Vector2(0, -4.0), cr, 1.2)
				draw_line(op + Vector2(0, 4.0), op + Vector2(0, 10.0), cr, 1.2)
				draw_circle(op, 2.2, Color(1.0, 0.96, 0.82))
				var otxt: String = "ORIGIN  ·  %s" % origin_name if origin_name != "" else "ORIGIN ZERO"
				var otw: float = f_caps.get_string_size(otxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x + 10.0
				var obox := Rect2(clampf(op.x - otw * 0.5, 8.0, size.x - otw - 8.0), maxf(8.0, op.y - 26.0), otw, 13.0)
				# country names on the map step around the reticle and this tag (same coordinates: this layer covers the map)
				var want: Array[Rect2] = [obox.grow(2.0), Rect2(op - Vector2(12, 12), Vector2(24, 24))]
				if map_view.extra_marker_rects != want:
					map_view.extra_marker_rects = want
					map_view.queue_redraw()
				draw_rect(obox, Color(0.04, 0.04, 0.05, 0.86), true)
				draw_rect(Rect2(obox.position, Vector2(2.0, obox.size.y)), cr, true)
				draw_string(f_caps, Vector2(obox.position.x + 5.0, obox.position.y + 9.5), otxt, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, cr.lightened(0.25))
		# 2. Translucent documentary telemetry pill in the bottom-left corner of the replay map
		var parts: Array = [
			["DAY %d" % _day, ThemeFactory.COL_BONE],
			["INF %d%%" % int(round(_inf_pct)), ThemeFactory.cb_color(ThemeFactory.COL_CRIMSON_HOT, Color(1.0, 0.36, 0.16))],
			["DEAD %d%%" % int(round(_dead_pct)), Color(0.76, 0.80, 0.86)],
			[("SERUM %d%%" if map_view.sim_data.era_id=="e1919" else "CURE %d%%") % int(round(_cure_pct)), ThemeFactory.cb_color(ThemeFactory.COL_CYAN, Color(0.28, 0.86, 1.0))],
		]
		var total_w: float = 16.0
		for pr in parts:
			total_w += f_mono.get_string_size(str(pr[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 14.0
		var pill := Rect2(10.0, size.y - 30.0, total_w, 20.0)
		draw_rect(pill, Color(0.03, 0.035, 0.045, 0.84), true)
		draw_rect(pill, Color(ThemeFactory.COL_TEXT, 0.16), false, 1.0)
		var cx: float = pill.position.x + 10.0
		for pi in range(parts.size()):
			var s_p: String = str(parts[pi][0])
			var c_p: Color = parts[pi][1]
			draw_string(f_mono, Vector2(cx, pill.position.y + 13.5), s_p, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, c_p)
			cx += f_mono.get_string_size(s_p, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + 14.0
			if pi < parts.size() - 1:
				draw_line(Vector2(cx - 7.0, pill.position.y + 4.5), Vector2(cx - 7.0, pill.end.y - 4.5), Color(ThemeFactory.COL_TEXT, 0.18), 1.0)
