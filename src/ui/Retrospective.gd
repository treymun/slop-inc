extends Control

## The retrospective never airs a message, marks recordings as seen or
## advances a simulation. Every selected source belongs to this campaign.
signal finished
const P := preload("res://src/ui/Print.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const Street := preload("res://src/ui/ArchiveStreet.gd")
const Anchors := preload("res://src/map/city/CityAnchors.gd")
const Ink := preload("res://src/ui/ArchiveFinish.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const PRESENTERS := {"e1919":"E. Hart","e2019":"Nina Park","modern":"Jo Ellis"}
var st: SimState
var _t := 0.
var _paused := false
var _running := false
var _ducked := false
var _voice_ok := true
var _voice := AudioStreamPlayer.new()
var _leads := {}
var _narrate_at := -1.
var _duration := 0.
var _chapters := []
var _index := -1
var _era := ""
var _motion := false
var _tabs := []
var _deck: Control
var _frame: Label
var _counter: Label
var _document: PanelContainer
var _copy: VBoxContainer
var _scroll: ScrollContainer
var _progress: ProgressBar
var _map: WorldMapView
var _street: VBoxContainer
var _overview := false
var _centre := Vector2(.5,.5)
var _closing_chart: TimelineChart
var _tape: TapeMonitor
var _caption: Label
var _speaker: Label
var _keys: Label
var _prev: Button
var _play: Button
var _next: Button
var _narrator: Button


func setup(state: SimState):
	st=state
	_era=state.era_id
	_chapters=Memory.read(st)


func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	add_to_group("kb_nav_root")
	_motion=not (GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false))
	_voice_ok=bool(GameState.settings.get("announcer",true))
	add_child(_voice)
	AudioManager.duck_music(true)
	_ducked=true
	_build()
	_running=true
	_open(0)
	_play.grab_focus()


func _color(id: String) -> Color:
	return P.color(id,_era)


func _build():
	var background := P.panel(self,_color("ground"))
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var main := P.col(P.margin(background,32,20),11,true)
	var header := P.row(main,14)
	P.rule(header,_color("key"),4,true)
	var strand: String = {"e1919":"PRIVATE PRINT","e2019":"SNN   /   REVIEW","modern":"PERSONAL ARCHIVE"}[_era]
	P.text(header,strand,"label",15,_color("soft"),_era)
	var title := P.text(header,st.strain_name,"head",24,_color("type"),_era)
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	title.clip_text=true
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	title.tooltip_text=st.strain_name
	title.mouse_filter=Control.MOUSE_FILTER_PASS
	_counter=P.text(header,"","number",15,_color("type"),_era)
	P.button(header,"Finish    Esc",_finish,"quiet",_era)
	P.rule(main,_color("line"))
	var body := P.row(main,16,true)
	body.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var image := P.col(body,5,true)
	image.size_flags_stretch_ratio=1.49
	_deck=Control.new()
	_deck.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_deck.clip_contents=true
	image.add_child(_deck)
	_map=WorldMapView.new()
	_map.replay_lift=1.0
	_deck.add_child(_map)
	_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_map.mouse_filter=Control.MOUSE_FILTER_IGNORE
	_map.keyboard_locked=true
	_closing_chart=TimelineChart.new()
	_closing_chart.era=_era
	_closing_chart.mouse_filter=Control.MOUSE_FILTER_IGNORE
	_closing_chart.hide()
	_deck.add_child(_closing_chart)
	_street=Street.new()
	_deck.add_child(_street)
	_street.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tape=TapeMonitor.new()
	_tape.with_score=false
	_tape.play_once=true
	_tape.aperture_only=true
	_tape.inspection=true
	_deck.add_child(_tape)
	_deck.resized.connect(_fit_tape)
	_fit_tape()
	_tape.set_transport_muted(true)
	var lower := P.row(image,0)
	P.rule(lower,_color("key"),6,true)
	var strip := P.panel(lower,_color("raised"),12,7)
	strip.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_frame=P.text(strip,"","label",14,_color("type"),_era,true)
	var stock := _color("paper") if _era=="e1919" else _color("stock")
	_document=P.panel(body,stock,0,0)
	_document.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	if _era=="e1919":
		_document.draw.connect(_paper)
		_document.resized.connect(_document.queue_redraw)
	var margin := P.margin(_document,24,20,15,18)
	var text_pane := P.col(margin,8,true)
	_scroll=ScrollContainer.new()
	_scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	text_pane.add_child(_scroll)
	var pad := P.margin(_scroll,0,0,7,0)
	pad.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	pad.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_copy=P.col(pad,11,true)
	var subs := P.row(main,12)
	subs.custom_minimum_size.y=28
	P.gap(subs)
	_speaker=P.text(subs,"","label",14,_color("soft"),_era)
	_speaker.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_caption=P.text(subs,"","strong",18,_color("type"),_era)
	_caption.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	P.gap(subs)
	var index := P.row(main,4)
	for i in _chapters.size():
		var chapter: Dictionary=_chapters[i]
		var label := "%02d   /   D%d" % [i+1,chapter.day] if _chapters.size()<8 else "%02d / D%d"%[i+1,chapter.day]
		var mark := P.button(index,label,_seek.bind(i),"quiet",_era,14)
		mark.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		mark.tooltip_text="%s    /    %s    /    %s" % [chapter.date,chapter.role,chapter.title]
		mark.resized.connect(_tab_label.bind(mark,i))
		mark.clip_text=true
		_tabs.append(mark)
	_progress=ProgressBar.new()
	_progress.max_value=1.
	_progress.step=0.001
	_progress.show_percentage=false
	_progress.custom_minimum_size.y=4
	_progress.add_theme_stylebox_override("background",P.style(_color("line")))
	_progress.add_theme_stylebox_override("fill",P.style(_color("key")))
	main.add_child(_progress)
	var controls := P.row(main,8)
	_prev=P.button(controls,"Previous",_relative.bind(-1),"quiet",_era)
	_play=P.button(controls,"Pause",_toggle,"main",_era)
	_play.custom_minimum_size.x=125
	_next=P.button(controls,"Next",_relative.bind(1),"quiet",_era)
	P.button(controls,"Replay chapter",_restart,"quiet",_era)
	P.gap(controls)
	_keys=P.text(controls,"Space    /    Pause       PgUp   PgDn    /    Chapters","number",14,_color("muted"),_era)
	_narrator=P.button(controls,"Narrator on",_mute,"quiet",_era)
	_narrator.disabled=not GameState.settings.get("announcer",true)
	_narrator.text="Narrator on" if _voice_ok else "Narrator off"


func _tab_label(mark: Button, i: int):
	var detailed := "%02d / D%d" % [i+1,_chapters[i].day]
	var font := mark.get_theme_font("font")
	var label_width := font.get_string_size(detailed,HORIZONTAL_ALIGNMENT_LEFT,-1,mark.get_theme_font_size("font_size")).x
	mark.text=detailed if label_width+mark.get_theme_stylebox("normal").get_minimum_size().x+3<=mark.size.x else "%02d" % (i+1)


func _compose_frame():
	if not _map.visible or _map.playback_snapshot.is_empty():return
	var room := _deck.size
	var extent := room
	if _overview:
		extent.x=minf(room.x,room.y*WorldMapView.MAP_ASPECT)
		extent.y=extent.x/WorldMapView.MAP_ASPECT
	var footer := room.y-extent.y-9.
	var close: bool = _index>=0 and _chapters[_index].role=="Final record"
	_closing_chart.visible=close and footer>=142. and st.snapshots.size()>1
	if _closing_chart.visible:
		_closing_chart.position=Vector2(0,extent.y+9.)
		_closing_chart.size=Vector2(room.x,footer)
		_closing_chart.set_data(st.snapshots,st.snapshots.size()-1)
	_map.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_map.size=extent
	_map.position=Vector2((room.x-extent.x)*.5,0 if _closing_chart.visible else (room.y-extent.y)*.5)
	_map.frame_snapshot(_centre,1.0 if _overview else 2.3)


func _fit_tape():
	var h := minf(_deck.size.y,_deck.size.x*.75)
	_tape.size=Vector2(h*4./3.,h)
	_tape.position=(_deck.size-_tape.size)*.5
	_compose_frame()


func _paper():
	if not ThemeFactory._high_contrast():
		Ink.paint(_document,Rect2(Vector2.ZERO,_document.size),Ink.PAPER)
	_document.draw_rect(Rect2(Vector2.ZERO,_document.size).grow(-8),Color(_color("mark"),.5),false,1)


func _open(i: int):
	if i<0 or i>=_chapters.size():
		_finish()
		return
	_index=i
	_t=0.
	_progress.value=0.
	_voice.stop()
	_narrate_at=-1.
	_caption.text=""
	_speaker.text=""
	var row: Dictionary=_chapters[i]
	_counter.text="CHAPTER    %02d  /  %02d" % [i+1,_chapters.size()]
	_prev.disabled=i==0
	_next.text="Finish" if i+1==_chapters.size() else "Next"
	for pos in _tabs.size(): P.action(_tabs[pos],"chosen" if pos==i else "quiet",_era,14)
	P.clear(_copy)
	_scroll.scroll_vertical=0
	var ink := _color("ink" if _era=="e1919" else "type")
	var color := _color("mark" if _era=="e1919" else "soft")
	var rule := _color("mark" if _era=="e1919" else "key")
	P.text(_copy,str(row.role).to_upper()+"    /    "+str(row.date),"label",15,color,_era,true)
	P.rule(_copy,rule,4 if _era=="e2019" else 1)
	P.text(_copy,row.title,"title",31 if str(row.title).length()<50 else 24,ink,_era,true)
	var credit := str(row.credit)
	if row.place!="": credit+=("    /    " if credit!="" else "")+str(row.place)
	if credit!="": P.text(_copy,credit,"strong",17,color,_era,true)
	var count := str(row.copy).length()+str(row.effect).length()+str(row.action).length()
	var body_size := 20 if count<210 else 17
	if row.copy!="": P.text(_copy,row.copy,"body",body_size,ink,_era,true)
	if row.action!="":
		P.rule(_copy,Color(color,.5))
		P.text(_copy,row.action,"strong",18,color,_era,true)
	if row.effect!="":
		P.text(_copy,row.effect,"body",17,ink,_era,true)
	_context(row,color,ink)
	_duration=clampf(3.2+float(count)*.049,5.8,23.)
	if row.cue!="" and Memory.LEADS.has(row.cue):
		_speaker.text=PRESENTERS[_era].to_upper()+"   /"
		_caption.text=Memory.LEADS[row.cue]
		_narrate_at=.32
	_show_image(row)
	if _motion and not _paused:
		_copy.modulate.a=.43
		create_tween().tween_property(_copy,"modulate:a",1.,.28)


func _context(row: Dictionary, mark: Color, ink: Color):
	var line := ""
	var details := ""
	if row.role in ["Opening","Final record"] and Civic.enabled(st):
		var tick := int(row.tick)
		var services := Civic.routes(st,tick).filter(func(x):return x.open).size()
		var desks := Civic.stations(st,tick).filter(func(x):return x.on_air).size()
		var period := "OPENING" if row.role=="Opening" else "CLOSING"
		line=period+" NETWORK"
		var posts := "wire offices" if _era=="e1919" else "stations"
		details="%d open routes    /    %d %s" % [services,desks,posts]
	elif row.role=="The hearing" and row.region_id!="":
		if not str(row.get("earlier_choice","")).is_empty():
			P.rule(_copy,Color(mark,.5))
			P.text(_copy,"DAY %d    /    %s" % [int(row.earlier_tick/6),row.earlier_choice],"strong",16,mark,_era,true)
		var site := Civic.place(st,row.region_id,row.tick)
		if site.has("service"):
			line="AFTER THE HEARING"
			var status := "On air" if site.on_air else "Silent"
			if _era=="e1919": status="Wire open" if site.on_air else "Wire silent"
			details="%s    /    %s    /    %s" % [site.service,str(site.access).capitalize(),status]
	elif row.role=="Personal effects" and not str(row.get("earlier_title","")).is_empty():
		line="FIRST MESSAGE    /    "+st.get_date_string(SimData.get_shared().balance,int(row.earlier_tick/6))
		details=row.earlier_title
	elif row.role=="Recorded insert":
		var key := str(row.tape)
		var film := TapeMonitor.has_film(key)
		var info: Dictionary=TapeMonitor.index_entries(film).get(TapeMonitor.film_for(key) if film else TapeMonitor.tape_for(key),{})
		if info.has("no"):
			line=("REEL    %02d" if film else "RECORDING    %02d") % int(info.no)
			details=info.get("label","")
	if line!="" and details!="":
		P.rule(_copy,Color(mark,.5))
		P.text(_copy,line,"label",14,mark,_era,true)
		P.text(_copy,details,"strong",16,ink,_era,true)


func _show_image(row: Dictionary):
	_tape.hide_tape(true)
	_tape.visible=false
	_street.hide()
	_closing_chart.hide()
	_map.hide()
	_map.set_process(false)
	var rid := str(row.region_id)
	var tape := str(row.tape)
	var filmed := tape!="" and TapeMonitor.has_film(tape)
	if tape!="" and (filmed or (_era!="e1919" and TapeMonitor.has_tape(tape))):
		_tape.visible=true
		_tape.stamp=row.date
		_tape.show_tape(tape,row.title,1 if filmed else 0)
		_duration=maxf(_duration,_tape.transport_length())
		_tape.set_transport_muted(true)
		# A newly opened Theora stream has no picture until its first update.
		# Decode frame zero explicitly when changing chapters while paused.
		if _paused: _tape.seek_transport(0.0, true)
		else: _tape.set_transport_paused(false)
		_frame.text="ARCHIVE COPY    /    DAY %d" % row.day
		return
	var at := Memory.snapshot(st,row.tick)
	if rid!="" and row.role in ["The hearing","Afterword","Missing reply","Case closed","Personal effects"] and _street.show_pair(st,rid,row.tick,int(row.get("earlier_tick",0))):
		_street.show()
		_frame.text="STREET RECONSTRUCTION    /    SAVED CONDITIONS"
		return
	if at<0:
		_frame.text="NO EARLIER MAP SURVIVES"
		return
	var data := SimData.get_shared()
	var region: Dictionary=data.region_by_id.get(rid,{})
	_overview=region.is_empty() or row.role=="Final record"
	_centre=Vector2(.5,.5)
	if not _overview and region.has("uv_center"):
		var city := str(Civic.place(st,rid,row.tick).get("city",""))
		_centre=Anchors.at(city,region.uv_center)
	_map.show()
	_map.set_process(not _paused)
	_map.set_playback_snapshot(st.snapshots[at])
	_map.selected_region_id=rid
	_compose_frame()
	_frame.text="SAVED MAP    /    DAY %d" % int(st.snapshots[at].day)
	if row.place!="" and not _overview: _frame.text+="    /    "+str(row.place)


func _say():
	_narrate_at=-1.
	var cue: String=_chapters[_index].cue
	if not _voice_ok or not Memory.LEADS.has(cue): return
	var clip := AudioManager._load_stream("res://assets/audio/retrospective/"+_era+"_"+cue,_leads)
	if clip==null or not AudioManager._voice_player: return
	if AudioManager._voice_player.playing:
		# Let a closing game announcement land before the first sentence.
		if _t<2.8: _narrate_at=_t+.15
		return
	_voice.stream=clip
	_duration=maxf(_duration,_t+clip.get_length()+.8)
	_voice.volume_db=AudioManager._voice_player.volume_db
	_voice.stream_paused=false
	_voice.play()


func _mute():
	_voice_ok=not _voice_ok
	_narrator.text="Narrator on" if _voice_ok else "Narrator off"
	if not _voice_ok: _voice.stop()
	elif _t<1.0: _narrate_at=_t


func _seek(index: int):
	if _running: _open(index)


func _relative(step: int):
	_seek(maxi(0,_index+step))


func _restart():
	_seek(_index)


func _toggle():
	_paused=not _paused
	_map.set_process(_map.visible and not _paused)
	_voice.stream_paused=_paused
	if _tape.visible:
		if _paused and _t==0.0: _tape.seek_transport(0.0, true)
		else: _tape.set_transport_paused(_paused)
	_play.text="Resume" if _paused else "Pause"


func _input(event: InputEvent):
	if not _running: return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE: _finish()
			KEY_PAGEUP: _relative(-1)
			KEY_PAGEDOWN: _relative(1)
			KEY_SPACE: _toggle()
			KEY_R: _restart()
			KEY_UP,KEY_DOWN:
				if not _scroll.get_v_scroll_bar().visible: return
				if not _paused: _toggle()
				_scroll.scroll_vertical+=(-95 if event.keycode==KEY_UP else 95)
			KEY_HOME: _seek(0)
			KEY_END: _seek(_chapters.size()-1)
			_: return
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_START: _toggle()
			JOY_BUTTON_LEFT_SHOULDER: _relative(-1)
			JOY_BUTTON_RIGHT_SHOULDER: _relative(1)
			JOY_BUTTON_B: _finish()
			_: return
	elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_DOWN,MOUSE_BUTTON_WHEEL_UP]:
		if not _paused and _scroll.get_global_rect().has_point(event.position): _toggle()
		return
	else: return
	get_viewport().set_input_as_handled()


func _process(delta: float):
	if not _running: return
	var extra := _scroll.get_v_scroll_bar().visible
	_keys.text="Up   Down    /    Read       PgUp   PgDn    /    Chapters" if extra else "Space    /    Pause       PgUp   PgDn    /    Chapters"
	if _voice.playing and AudioManager._voice_player:
		_voice.volume_db=AudioManager._voice_player.volume_db
	if _paused:
		for id in Input.get_connected_joypads():
			var axis := Input.get_joy_axis(id,JOY_AXIS_RIGHT_Y)
			if absf(axis)>.22: _scroll.scroll_vertical+=roundi(axis*620.*delta)
		return
	_t+=delta
	_progress.value=_t/_duration
	if _narrate_at>=0 and _t>=_narrate_at: _say()
	if _t>3.7 and _narrate_at<0 and not _voice.playing:
		_caption.text=""
		_speaker.text=""
	if extra and _motion:
		_scroll.scroll_vertical=int(maxf(0.,_scroll.get_v_scroll_bar().max_value-_scroll.size.y)*smoothstep(.23,.85,_progress.value))
	if _t>=_duration: _relative(1)


func _finish():
	if not _running: return
	_running=false
	set_process(false)
	set_process_input(false)
	_voice.stop()
	_tape.hide_tape(true)
	focus_behavior_recursive=Control.FOCUS_BEHAVIOR_DISABLED
	_release()
	finished.emit()


func _release():
	if _ducked:
		AudioManager.duck_music(false)
		_ducked=false


func _exit_tree():
	_release()
