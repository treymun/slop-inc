class_name TapeArchive
extends Control
## A private record collection. Reading the catalogue never changes a finding.
## Time marks and shelf pins live in the profile, separately from story outcomes.
signal closed
signal browse(request: String)

const UI := preload("res://src/ui/TapeUI.gd")
const Tile := preload("res://src/ui/ArchiveTile.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const Switch := preload("res://src/ui/ArchiveKey.gd")
const Notes := preload("res://src/ui/TapeNotes.gd")
const Bench := preload("res://src/ui/TapeBench.gd")
const Controls := preload("res://src/ui/TapeControls.gd")
const Inspector := preload("res://src/ui/TapeInspector.gd")
const Screening := preload("res://src/ui/TapeScreening.gd")
const Post := preload("res://src/ui/DeadLetters.gd")
const Mail := preload("res://src/ui/MailBag.gd")
const CATALOGUE := ["Video", "1919 films", "Case files", "Saved"]
const GAP := 11
var _player: TapeMonitor
var _bench := Bench.new()
var _deck := Controls.new()
var _restore: Control
var _film := false
var _tab := 0
var _found_only := false
var _found: Array[String] = []
var _tiles := {}
var _now := ""
var _candidate := {}
var _pending_pair := {}
var _list := VBoxContainer.new()
var _grids: Array[GridContainer] = []
var _scroller := ScrollContainer.new()
var _title: Label
var _count: Label
var _tabs: Array[Button] = []
var _search := LineEdit.new()
var _filter: Button
var _continuous:Button
var _screening:Control
var _continue_preview:=false
var _close: Button
var _sealed: Button
var _mail: Button
var _bag: Control
var _returns:Button
var _intake:Control
var _idle: PanelContainer
var _leader := preload("res://src/ui/ArchiveLeader.gd").new()
var _idle_title: Label
var _guide: Label
var _start: Button
var _offer := ""
var _screen_title: Label
var _screen_data: Label
var _previous: Button
var _next: Button
var _unload: Button
var _save: Button
var _compare: Button
var _readout: Label
var _cc: Button
var _show_cc := true
var _readout_until := 0
const HELP := "Space  Play    , .  Step    F  Inspect    [ ]  Browse"
var _separator: ColorRect
var _subline: ColorRect
var _left_bg: ColorRect
var _shelf_title: Label
var _counts: Label
var _inspector
var _rebuilding := false
var _cols := 3
var _tile_width := 168
var _filtered_count := 0
var _scanline_y := 0.
var _last_hover := ""
var _current_heading := ""
var _hint_sticky := false
var _stamp_x := 0.
var _stamp_y := 0.
var _wells: Array[Control] = []
var _screen := Rect2()
var _tint := UI.GOLD


func _ready() -> void:
	_restore = get_viewport().gui_get_focus_owner()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter = Control.MOUSE_FILTER_STOP
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_left_bg = UI.backdrop(self, Color("11171c"))
	_left_bg.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_separator = UI.backdrop(self,UI.LINE)
	_separator.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_subline = UI.backdrop(self,UI.LINE)
	_subline.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	for surface in [_left_bg,_separator,_subline]:
		surface.hide()
	_title = UI.label(self,"Recording archive",27,UI.HEAD)
	_count = UI.label(self,"",13,UI.NUMBER,UI.SUB)
	for i in CATALOGUE.size():
		_tabs.append(Switch.build(self,CATALOGUE[i],_select_tab.bind(i),"",15))
	if GameState.career.get("story_endings",{}).has("night_shift/badge"):
		_sealed=Switch.build(self,"Sealed reel",_show_2055,"Mara Weiss    /    Berlin    /    March 2055")
	_mail=Switch.build(self,"Letters",_read_mail,"Look for correspondence between two recordings    D")
	_close=Switch.build(self,"Close",close,"Return to the menu    Esc",15)
	_shelf_title = UI.label(self,"",18,UI.condensed())
	_counts = UI.label(self,"",12,UI.NUMBER,UI.SUB)
	_counts.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_build_catalogue()
	_build_monitor()
	resized.connect(_fit_width)
	_fit_width()
	_rebuild()
	_tabs[_tab].grab_focus()


func _build_catalogue() -> void:
	_search.placeholder_text = "Find title, number or sound"
	_search.tooltip_text = "Search recovered titles, sources and captions. Select a sound to hold its frame."
	_search.clear_button_enabled = true
	_search.add_theme_font_override("font",UI.BODY)
	_search.add_theme_font_size_override("font_size",15)
	_search.add_theme_color_override("font_color",UI.BONE)
	_search.add_theme_color_override("font_placeholder_color",UI.FOOT)
	_search.add_theme_stylebox_override("normal",UI.plate(UI.GLASS,UI.LINE,4,8))
	_search.add_theme_stylebox_override("focus",UI.plate(UI.GLASS,UI.GOLD,4,8))
	_search.text_changed.connect(func(_text): _rebuild(true))
	_search.text_submitted.connect(func(_text):
		if not _found.is_empty():
			_tiles[_found.front()].grab_focus()
			_play(_found.front()))
	add_child(_search)
	_filter = Switch.build(self,"Found only",_toggle_filter,"Filter out unrecovered sleeves")
	_returns=Switch.build(self,"Lost & found",_look_back,"Find recordings you missed in completed campaigns    U",14)
	_continuous=Switch.build(self,"Play shelf",_screen_all,"Watch recovered titles in this view from the beginning    R")
	_scroller.follow_focus = true
	# The prior grid's minimum width can survive a viewport resize until
	# layout catches up. Clip to the cabinet throughout that transition.
	_scroller.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	add_child(_scroller)
	_list.size_flags_horizontal = SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation",GAP)
	_scroller.add_child(_list)


func _build_monitor() -> void:
	_screen_title=UI.label(self,"",21,UI.HEAD)
	_screen_data=UI.label(self,"",12,UI.NUMBER,UI.SUB)
	add_child(_bench)
	_player=_bench.decks[0]
	add_child(_deck)
	_deck.bind(_bench,true)
	_deck.inspect_requested.connect(_inspect)
	_bench.muted_changed.connect(func(on): Notes.set_pref("muted",on))
	_bench.loop_changed.connect(func(on): Notes.set_pref("loop",on))
	_previous=Switch.build(self,"Previous",_step.bind(-1),"Previous recovered recording    [")
	_next=Switch.build(self,"Next",_step.bind(1),"Next recovered recording    ]")
	_unload=Switch.build(self,"Eject",_eject)
	_save=Switch.build(self,"Pin",_pin,"Keep in Saved")
	_compare=Switch.build(self,"Compare",_pair,"Compare two recovered sources side by side")
	_wells=[_previous,_next,_save,_compare,_unload]
	_readout=UI.label(self,"",14,UI.BODY,UI.SUB)
	_readout.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_readout.mouse_filter=Control.MOUSE_FILTER_PASS
	_cc=Switch.build(self,"CC",_toggle_captions,"Captions    C")
	_cc.hide()
	_bench.ticked.connect(_caption)
	_bench.reached_end.connect(_caption.bind(-1.))
	_idle=PanelContainer.new()
	_idle.add_theme_stylebox_override("panel",UI.plate(Color("141c23"),UI.LINE,6,18))
	add_child(_idle)
	var v:=VBoxContainer.new()
	v.alignment=BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation",13)
	_idle.add_child(v)
	v.add_child(_leader)
	_leader.custom_minimum_size.y=134.
	_idle_title=UI.label(v,"",24,UI.HEAD,UI.GOLD)
	_idle_title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_guide=UI.label(v,"",17,UI.BODY,UI.BONE)
	_guide.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_guide.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_guide.max_lines_visible=6
	_guide.clip_text=false
	_guide.text_overrun_behavior=TextServer.OVERRUN_NO_TRIMMING
	_guide.custom_minimum_size.y=57.
	_start=Switch.build(v,"Play first recording",_first,"Start with the first recovered recording",16)
	_start.custom_minimum_size=Vector2(201.,39.)
	_start.size_flags_horizontal=SIZE_SHRINK_CENTER
	_start.size_flags_vertical=SIZE_SHRINK_CENTER
	_start.face(false,true)


func _fit_width() -> void:
	if not is_node_ready() or _idle==null: return
	var w:=size.x
	var h:=size.y
	var mx:=roundf(clampf(w*.027,18.,60.))
	var right:=w-mx
	var top:=75.0 if h>680.0 else 67.0
	var footer:=h-14.
	var compact:=w<1070.
	var tab_w:=87. if compact else clampf(w*.089,96.,128.)
	var bar_h:=36.
	var bar_y:=roundf((top-bar_h)/2.)
	UI.position(_close,right-82.,bar_y,82.,bar_h)
	right-=95.
	UI.position(_mail,right-95.,bar_y,95.,bar_h)
	right-=103.
	if _sealed:
		UI.position(_sealed,right-91.,bar_y,91.,bar_h)
		right-=99.
	for i in range(_tabs.size()-1,-1,-1):
		right-=tab_w
		UI.position(_tabs[i],right,top-52.,tab_w,50.)
		right-=5.
	_stamp_x=mx
	_stamp_y=top*.5
	_title.text="Film archive" if _film else ("Recordings" if right-mx-55.<215. else "Recording archive")
	UI.position(_title,mx+50.,6.,right-mx-55.,34.)
	UI.position(_count,mx+50.,top-29.,right-mx-55.,20.)
	var x:=roundf(w*clampf(.47+.11*(w-1000.)/1400.,.445,.585))
	x=clampf(x,320.,maxf(340.,w-418.))
	var col_w:=x-mx*1.65
	var body_w:=w-x-1.7*mx
	var left:=x+.7*mx
	var y:=top+9.
	_scanline_y=top
	UI.position(_left_bg,0.,top,x,h-top)
	UI.position(_separator,x,top,1.,h-top)
	UI.position(_subline,0.,top-1,w,1.)
	var play_width:=clampf(roundf(col_w*.205),87.,119.)
	var filter_width:=clampf(roundf(col_w*.218),91.,114.)
	var space:=play_width+filter_width+14.
	UI.position(_search,mx,y,col_w-space,37.)
	UI.position(_filter,mx+col_w-space+7.,y,filter_width,37.)
	UI.position(_continuous,mx+col_w-play_width,y,play_width,37.)
	_search.placeholder_text="Find title, number or sound" if col_w-space>210. else "Search"
	UI.position(_shelf_title,mx,y+46.,col_w-221.,23.)
	UI.position(_counts,mx+col_w-218.,y+46.,83.,22.)
	UI.position(_returns,mx+col_w-123.,y+43.,123.,29.)
	UI.position(_scroller,mx,y+79.,col_w,footer-y-79.)
	_cols=clampi(floori((col_w-17.+GAP)/(148.+GAP)),1,6)
	_tile_width=floori((col_w-18.-GAP*float(_cols-1))/float(_cols))
	for grid in _grids: _size_grid(grid)
	var key_h:=33.
	var data_y:=footer-key_h-24.
	var deck_h:=92.
	var heading_w:=body_w-(58. if _cc.visible else 0.)
	UI.position(_screen_title,left,y,heading_w,26.)
	UI.position(_screen_data,left,y+26.,heading_w,19.)
	UI.position(_cc,left+body_w-48.,y+5.,48.,35.)
	_leader.custom_minimum_size.y=clampf((h-360.)*.53,96.,236.)
	_screen=Rect2(left,y+51.,body_w,data_y-deck_h-y-60.)
	_bench.position=_screen.position
	_bench.size=_screen.size
	UI.position(_idle,left,y+55.,body_w,maxf(120.,data_y-y-68.))
	UI.position(_deck,left,data_y-deck_h,body_w,deck_h)
	UI.position(_readout,left,footer-22.,body_w,22.)
	var next_x:=left
	var units:=[1.10, .89, .86, 1.19, .84]
	for i in _wells.size():
		var span:float=(body_w-20.)*float(units[i])/4.88
		UI.position(_wells[i],next_x,data_y+1.,span,key_h)
		next_x+=span+5.
	queue_redraw()


func _size_grid(g: GridContainer) -> void:
	g.columns=_cols
	var tile_h:=roundi((_tile_width-12.)*.75)+67
	for child in g.get_children():
		child.custom_minimum_size=Vector2(_tile_width,tile_h)


func _draw() -> void:
	if _scanline_y<=0. or not _left_bg:return
	var top:=_scanline_y
	var x:=_separator.position.x
	var bottom:=size.y
	var bg:=Rect2(Vector2.ZERO,size)
	draw_rect(bg,UI.GLASS)
	var shelf:=Rect2(Vector2(0,top),Vector2(x,bottom-top))
	var panel:=Rect2(Vector2(x,top),Vector2(size.x-x,bottom-top))
	if _film:
		Finish.paint(self,Rect2(0,0,size.x,top),Finish.WOOD)
		Finish.paint(self,shelf,Finish.CLOTH,Color("8e8278"))
		Finish.paint(self,shelf.grow(-8.),Finish.PAPER,Color("ded5c2"))
		Finish.bevel(self,shelf.grow(-8.),Color("f5e1b5"),Color("573419"),2.)
		Finish.paint(self,panel,Finish.WOOD,Color("c6bab0"))
		Finish.paint(self,panel.grow(-8.),Finish.VULCANITE,Color("ddd0bc"))
		Finish.bevel(self,panel.grow(-8.),Color("120c07"),Color("be9755"),2.)
		for y in [top+16.,bottom-16.]:
			for sx in [16.,x-16.,x+16.,size.x-16.]:
				Finish.screw(self,Vector2(sx,y),true,float(sx)*.073,4.)
		draw_line(Vector2(_stamp_x-8.,top+10.),Vector2(_stamp_x-8.,bottom-10.),Color(Finish.OXIDE,.38),1.)
		draw_line(Vector2(0,top-3.),Vector2(size.x,top-3.),Color("d4a969"),2.)
		draw_line(Vector2(0,top+1.),Vector2(size.x,top+1.),Color("815122"),2.)
	else:
		Finish.paint(self,Rect2(0,0,size.x,top),Finish.STEEL,Color("aeaeb2"))
		Finish.paint(self,shelf,Finish.VULCANITE,Color("bfc6ca"))
		Finish.paint(self,panel,Finish.VULCANITE,Color("65636c"))
		var edge:=Rect2(x-5.,top,10.,bottom-top)
		Finish.paint(self,edge,Finish.STEEL)
		Finish.bevel(self,edge,Color("566068"),Color("030405"))
		for y in [top+14.,bottom-18.]:
			Finish.screw(self, Vector2(x,y),false,y*.06,3.2)
		for y in range(int(top)+42,int(bottom)-39,29):
			draw_rect(Rect2(x-2.,y,4.,10.),Color("05080c"))
		Finish.groove(self,Rect2(0,top-4.,size.x,6.),false)
		for dx in range(8,73,7):
			var px:=_title.position.x+_title.get_theme_font("font").get_string_size(_title.text,HORIZONTAL_ALIGNMENT_LEFT,-1,27).x+dx+12.
			if px<_tabs.front().position.x-12:
				draw_rect(Rect2(px,top*.5-10,3.,20.),Color("101518"))
				draw_line(Vector2(px+3,top*.5-10),Vector2(px+3,top*.5+10),Color("495961"),1.)
	var p:=Vector2(_stamp_x+18.,_stamp_y)
	if _film:
		draw_arc(p,17.,0,TAU,36,_tint,1.6,true)
		draw_circle(p,3.,_tint)
		for i in 5:
			draw_circle(p+Vector2.UP.rotated(float(i)*TAU/5.)*10.2,3.35,_tint)
		draw_line(p+Vector2(0,17),p+Vector2(24,17),_tint,1.7,true)
	else:
		var case_box:=Rect2(p-Vector2(20,13),Vector2(40,26))
		draw_rect(case_box,Finish.DEPTH)
		Finish.bevel(self,case_box,Finish.EDGE,Color("020406"))
		draw_rect(Rect2(p-Vector2(17,10),Vector2(34.,5.)),Color("e4dfcf"))
		draw_rect(Rect2(p-Vector2(17,10),Vector2(9.,5.)),Color("df5436"))
		for dx in [-9,9]:
			draw_circle(p+Vector2(dx,3),5.,Color("9eacaf"),true,-1.,true)
			draw_circle(p+Vector2(dx,3),2.5,Finish.DEPTH)


func _screen_all() -> void:
	if _found.is_empty() or is_instance_valid(_screening):return
	var programme:Array[Dictionary]=[]
	for key in _found:
		var card:Tile=_tiles[key]
		if card.recovered:
			programme.append(card.row)
	if not _pending_pair.is_empty():_cancel_pair()
	_continue_preview=not _candidate.is_empty() and not _bench.paused
	_bench.pause()
	_screening=Screening.new()
	add_child(_screening)
	_screening.closed.connect(_shelve_programme)
	_screening.screen(programme,_continuous)


func _shelve_programme() -> void:
	_screening=null
	var muted:=bool(Notes.get_pref("muted",false))
	if not _candidate.is_empty() and _bench.muted!=muted:_bench.toggle_mute()
	if _continue_preview and _bench.paused:_bench.toggle_play()
	_continue_preview=false
	if _tab==3:
		_rebuild(true)
	else:
		_refresh_card()
		_order()


func _look_back() -> void:
	if is_instance_valid(_intake):return
	if not _pending_pair.is_empty():_cancel_pair()
	_continue_preview=not _candidate.is_empty() and not _bench.paused
	_bench.pause()
	_intake=preload("res://src/ui/ReturnsDesk.gd").new()
	_intake.closed.connect(_return_to_shelf)
	add_child(_intake)


func _return_to_shelf(changed:bool) -> void:
	_intake=null
	_resume_shelf(changed)
	_returns.grab_focus()


func _read_mail() -> void:
	if is_instance_valid(_bag):return
	if not _pending_pair.is_empty():_cancel_pair()
	_continue_preview=not _candidate.is_empty() and not _bench.paused
	_bench.pause()
	_bag=Mail.new()
	_bag.can_browse=not browse.get_connections().is_empty()
	_bag.browse.connect(_follow_letter)
	add_child(_bag)
	_bag.closed.connect(_return_from_mail)


func _follow_letter(request:String) -> void:
	if browse.get_connections().is_empty() or not is_instance_valid(_bag):return
	_continue_preview=false
	_bag.dismiss()
	close()
	browse.emit(request)


func _postmark() -> void:
	var waiting:=Post.count_waiting()
	_mail.text="Letters %d"%waiting if waiting>0 else "Letters"
	_mail.face(_film,waiting>0)
	_mail.tooltip_text="Dead letters    /    %d ready to compare    D"%waiting


func _return_from_mail() -> void:
	var changed:bool=_bag.recovered
	_bag=null
	_resume_shelf(changed)
	_mail.grab_focus()


func _resume_shelf(changed:bool) -> void:
	if changed:_rebuild(true)
	_postmark()
	if not _candidate.is_empty():
		var muted:=bool(Notes.get_pref("muted",false))
		if _bench.muted!=muted:_bench.toggle_mute()
		_bench.looped=bool(Notes.get_pref("loop",false))
		if _continue_preview and _bench.paused:_bench.toggle_play()
		_refresh_card()
	_continue_preview=false
	_order()


func _show_2055() -> void:
	_eject()
	preload("res://src/ui/StoryDirector.gd").show_reel(self)


func close() -> void:
	if is_queued_for_deletion():return
	Notes.desk("file")
	_bench.clear()
	hide()
	if is_instance_valid(_restore) and _restore.is_visible_in_tree(): _restore.grab_focus()
	closed.emit()
	queue_free()


func _input(event: InputEvent) -> void:
	if not UI.topmost(self): return
	if _search.has_focus():
		if event.is_action_pressed("ui_cancel"):
			if not _search.text.is_empty():
				_search.clear()
				_rebuild(true)
			_tabs[_tab].grab_focus()
			get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_cancel"):
		if not _pending_pair.is_empty():
			_cancel_pair()
		elif not _search.text.is_empty():
			_search.clear()
			_rebuild(true)
		else:
			close()
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_SLASH:
		_search.grab_focus()
		_search.select_all()
	elif event.is_action_pressed("ui_page_down") or event.is_action_pressed("ui_page_up"):
		var amount:=roundi(_scroller.size.y*.82)
		_scroller.scroll_vertical+=amount if event.is_action_pressed("ui_page_down") else -amount
	elif event is InputEventKey and event.pressed and event.keycode in [KEY_BRACKETLEFT,KEY_BRACKETRIGHT]:
		_step(-1 if event.keycode==KEY_BRACKETLEFT else 1)
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_R and not event.ctrl_pressed and not event.alt_pressed:
		_screen_all()
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_U and not event.ctrl_pressed and not event.alt_pressed:
		_look_back()
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_D and not event.ctrl_pressed and not event.alt_pressed:
		_read_mail()
	elif _cc.visible and event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_C:
		_toggle_captions()
	elif _deck.visible and _deck.shortcut(event):
		pass
	else:
		return
	get_viewport().set_input_as_handled()


func _select_tab(which: int) -> void:
	if _tab==which:return
	Notes.desk("index")
	_tab=which
	_film=which==1
	_search.clear()
	_found_only=false
	_hint_sticky=false
	_rebuild(not _pending_pair.is_empty())


func _toggle_filter() -> void:
	_found_only=not _found_only
	_rebuild(true)


func _key(item: Dictionary) -> String:
	return Bench.archive_key(item) if _tab>=2 else str(item.id)


func _first() -> void:
	match _offer:
		"clear":
			_search.clear()
			_rebuild(true)
			_search.grab_focus()
			return
		"back":
			_set_panel(false)
			_start.grab_focus()
			return
		"browse":
			_select_tab(0)
			_tabs[0].grab_focus()
			return
		"setup","homeward_bound","night_shift":
			if not browse.get_connections().is_empty():
				var destination := _offer
				close()
				browse.emit(destination)
			return
	if _found.is_empty():return
	var key:=_found.front() as String
	_play(key)
	if _tiles.has(key):_tiles[key].grab_focus()


func _eject() -> void:
	if _tiles.has(_now):
		_tiles[_now].chosen=false
		_tiles[_now].queue_redraw()
	_pending_pair={}
	_now=""
	_candidate={}
	_bench.clear()
	_deck.scale_bar.cancel_scrub()
	_set_panel(false)
	_order()


func _step(direction: int) -> void:
	if _found.is_empty():return
	if not _pending_pair.is_empty(): _cancel_pair()
	var i:=_found.find(_now)
	if i<0:i=-1 if direction>0 else 0
	var key:=_found[posmod(i+direction,_found.size())] as String
	_play(key)


func _play(key: String) -> void:
	if not _tiles.has(key):return
	var card: Tile=_tiles[key]
	if not card.recovered:
		_locked(card)
		return
	var source:=card.row
	if not _pending_pair.is_empty():
		if Bench.archive_key(_pending_pair)==Bench.archive_key(source):
			_readout.text="Select a different recovered recording for B."
			return
		_inspect(source)
		return
	if _tiles.has(_now):
		_tiles[_now].chosen=false
		_tiles[_now].queue_redraw()
	Notes.desk("spool" if source.film else "deck")
	var already := not _candidate.is_empty() and Bench.archive_key(source)==Bench.archive_key(_candidate)
	_candidate=source
	_now=key
	card.chosen=true
	card.queue_redraw()
	_scroller.ensure_control_visible(card)
	_ensure_playing_visible.call_deferred(key)
	var hit:=_lookup(source)
	if already:
		_bench.seek(0.,false)
	elif not _bench.load_sources(source,{},{"premiere":true,"muted":Notes.get_pref("muted",false),"loop":Notes.get_pref("loop",false)}):
		_eject()
		_guide.text="The source could not be opened. Choose another recording."
		return
	if hit.has("at"):
		_bench.seek(float(hit.at),true)
	_set_panel(true)
	_order()


func _ensure_playing_visible(key: String) -> void:
	await get_tree().process_frame
	if is_inside_tree() and _now==key and _tiles.has(key):
		_scroller.ensure_control_visible(_tiles[key])


func _refresh_card() -> void:
	if _candidate.is_empty():return
	var item:=_candidate
	var pinned:=Notes.pinned(item)
	var marks:=Notes.marks(item)
	var places:=[]
	for timestamp in marks:places.append({"at":float(timestamp)})
	_deck.set_marks(places)
	_save.text="Unpin" if pinned else "Pin"
	_save.face(_film,pinned)
	_screen_title.text=str(item.title)
	_screen_title.add_theme_font_override("font",UI.STOCK if item.film else UI.HEAD)
	var date:=str(item.stamp if item.stamp else item.date)
	var caption:=str(item.source)
	var flags:PackedStringArray=["%s   /   %03d" % [UI.stock(item.medium),item.no]]
	if not date.is_empty():flags.append(date)
	if not caption.is_empty():flags.append(caption)
	if not marks.is_empty():flags.append("%d MARKS"%marks.size())
	_screen_data.text="    •    ".join(flags)
	_readout_until=0
	_cc.visible=not item.get("captions",[]).is_empty()
	_show_cc=bool(Notes.get_pref("cc",true))
	_update_cc()
	_caption(_bench.at)
	_fit_width()
	_screen_data.add_theme_color_override("font_color",UI.accent(item.medium))
	for card: Tile in _tiles.values():
		if Bench.archive_key(card.row)==Bench.archive_key(item):
			card.pinned=pinned
			card.marked=not marks.is_empty()
			card.queue_redraw()
	_pair_button()


func _toggle_captions() -> void:
	if not _cc.visible:return
	_show_cc=not _show_cc
	Notes.set_pref("cc",_show_cc)
	_update_cc()
	_readout_until=0
	_caption(_bench.at)


func _update_cc() -> void:
	_cc.face(_film,_show_cc)
	_cc.accessibility_name="Captions on" if _show_cc else "Captions off"
	_cc.tooltip_text=("Hide sound captions" if _show_cc else "Show sound captions")+"    C"


func _caption(at: float) -> void:
	if not _pending_pair.is_empty() or _candidate.is_empty() or Time.get_ticks_msec()<_readout_until:
		return
	var line:=""
	if _show_cc and at>=0. and not _bench.ended and not _player.intertitle_active():
		line=Bench.caption_at(_candidate,at)
	var help:=HELP if _readout.size.x>=383. else "Space  Play    F  Inspect    [ ]  Browse"
	var content:=line if not line.is_empty() else help
	if _readout.text==content:return
	_readout.text=content
	_readout.tooltip_text=help if line.is_empty() else line+"    /    F  Inspect"
	_readout.add_theme_color_override("font_color",UI.SUB if line.is_empty() else UI.BONE)


func _pin() -> void:
	if _candidate.is_empty():return
	Notes.desk("clip")
	Notes.toggle_pin(_candidate)
	_refresh_card()
	if _tab==3: _rebuild(true)


func _pair_button() -> void:
	if not _pending_pair.is_empty():
		_compare.text="Cancel"
		_compare.face(_film,true)
		_readout.text="Choose another recovered recording from any shelf."
	else:
		_compare.text="Compare"
		_compare.face(_film)


func _pair() -> void:
	if not _pending_pair.is_empty():
		_cancel_pair()
		return
	if _candidate.is_empty():return
	Notes.desk("clip")
	_pending_pair=_candidate.duplicate()
	_bench.pause()
	_pair_button()


func _cancel_pair() -> void:
	_pending_pair={}
	_refresh_card()
	_pair_button()


func _inspect(second: Dictionary = {}) -> void:
	if _candidate.is_empty() or is_instance_valid(_inspector):return
	_cancel_pair()
	var held:=_bench.paused
	_bench.pause()
	_inspector=Inspector.new()
	add_child(_inspector)
	_inspector.closed.connect(_return_to_preview)
	var paired:=not second.is_empty()
	var options:={"at":_bench.at,"paused":held or paired,"case_id":str(_candidate.get("case_id",""))}
	_inspector.open_recording(_candidate,second,options)


func _return_to_preview() -> void:
	var state:Dictionary=_inspector.last_state
	_inspector=null
	if _candidate.is_empty():return
	_bench.looped=bool(state.get("loop",false))
	if _bench.muted!=bool(state.get("muted",false)):_bench.toggle_mute()
	_bench.seek(float(state.get("at",_bench.at)),bool(state.get("paused",true)))
	_refresh_card()
	if _tab==3: _rebuild(true)
	_order()


func _locked(card: Tile) -> void:
	Notes.desk("index")
	var item:=card.row
	var msg:=_recovery(item)
	if _candidate.is_empty():
		# A locked sleeve must never offer to play an unrelated first
		# recovery or leave its picture under this catalogue number.
		_leader.set_card({},bool(item.film))
		_idle_title.text=("Film %03d" if item.film else "Recording %03d")%int(item.no)
		_guide.text=msg
		if not _found.is_empty():
			_offer="back"
			_start.text="Show first recovery"
			_start.tooltip_text="Return to the first recovered title on this shelf"
	else:
		_readout_until=Time.get_ticks_msec()+3600
		_readout.text=msg
		_readout.tooltip_text=msg


func _recovery(item: Dictionary) -> String:
	if not str(item.case_id).is_empty():
		return "Follow the case and review evidence when a source arrives."
	var id:=str(item.id)
	if id.begins_with("ev_"):
		return "Open campaign bulletins when an event is recorded."
	if id.begins_with("hi_"):
		return "Follow historical reports as the calendar advances."
	return "Preview a trait in a 1919 campaign." if item.film else "Preview a trait on the evolution screen."


func _set_panel(playing: bool) -> void:
	_bench.visible=playing
	_idle.visible=not playing
	_deck.visible=playing
	_readout.visible=playing
	_cc.visible=playing and not _candidate.get("captions",[]).is_empty()
	for button in _wells:
		button.visible=playing
	_previous.disabled=_found.size()<2
	_next.disabled=_found.size()<2
	if playing:
		_refresh_card()
		return
	_screen_title.text="Viewing table"
	_screen_title.add_theme_font_override("font",UI.HEAD)
	_screen_data.text="SYNCHRONIZED PLAYBACK    /    FRAME INSPECTION"
	_screen_data.add_theme_color_override("font_color",UI.SUB)
	_offer=""
	_start.visible=true
	_start.tooltip_text="Start with the first recovered recording"
	_idle_title.add_theme_font_override("font", UI.STOCK if _film else UI.HEAD)
	if _found.is_empty():
		_leader.set_card({},_film)
		_idle_title.text=["No video recovered","No films recovered","No case files yet","No saved recordings"][_tab]
		_guide.text=[
			"Open Evolve and preview a trait in any modern campaign. News reports may bring more recordings.",
			"Start Homeward Bound or another 1919 campaign. Look for a film in Evolve or the newspapers.",
			"Open the ward inventory in Night Shift. Recordings you inspect stay here between campaigns.",
			"Open any recovered recording. Pin it here or choose Inspect to save a particular frame."
		][_tab]
		_offer=["setup","homeward_bound","night_shift","browse"][_tab]
		_start.text=["Set up a campaign","Find Homeward Bound","Find Night Shift","Browse recordings"][_tab]
		_start.tooltip_text="Browse the video collection" if _tab==3 else "Choose a campaign. It will only start when you confirm it."
		_start.visible=_tab==3 or not browse.get_connections().is_empty()
		if not _search.text.is_empty():
			_offer="clear"
			_start.visible=true
			_start.text="Clear search"
			_start.tooltip_text="Show the collection again"
			_idle_title.text="No matching titles"
			_guide.text="Search recovered footage by title, source, number or sound."
	else:
		var item: Dictionary=_tiles[_found.front()].row
		_leader.set_card(item,_film)
		_idle_title.text=str(item.title)
		_guide.text="Select a recovered recording or start here. Inspect any frame, save a mark or compare two sources."
		_start.text="Play this film" if item.film else "Play this recording"
		var hit:=_lookup(item)
		if hit.has("at"):
			_guide.text=str(hit.text)
			_start.text="Hold at "+UI.stamp(float(hit.at),float(item.rate))
			_start.tooltip_text="Open this recording at the matching sound"
	_start.face(_film,true)
	_idle_title.add_theme_color_override("font_color",_tint)


func _section(item: Dictionary) -> String:
	var id:=str(item.id)
	if _tab==2:
		if not Notes.seen(item): return "Undiscovered"
		return str(item.case_id).replace("_"," ").capitalize()
	if _tab==3:
		return "Pinned" if Notes.pinned(item) else "Marked frames"
	if id.begins_with("ev_"): return "Bulletins"
	if id.begins_with("hi_"): return "History"
	if id.begins_with("tx_"):return "Transmission"
	if id.begins_with("ab_"):return "Abilities"
	return "Field footage" if not item.film else "Field reels"


func _all_rows() -> Array[Dictionary]:
	var records:Array[Dictionary]=[]
	for film: bool in [false,true]:
		if _tab<2 and film!=_film:continue
		var idx:=TapeMonitor.index_entries(film)
		for id in idx.keys():
			var is_case:=not str(idx[id].get("case8","")).is_empty()
			if (_tab<2 and is_case) or (_tab==2 and not is_case):continue
			var source:={"id":str(id),"film":film}
			if _tab==3 and not Notes.pinned(source) and Notes.marks(source).is_empty():continue
			records.append(Bench.describe(source))
	records.sort_custom(func(a,b):
		if a.film!=b.film:return not a.film
		return int(a.no)<int(b.no))
	return records


# A catalogue hit still plays from the beginning. Additional words can
# identify a single cue, even when the same sound appears in other copies.
func _lookup(item: Dictionary) -> Dictionary:
	var target:=("%s  %03d  %s  %s  %s  %s" % [item.title,item.no,item.stamp,item.date,item.source,UI.stock(item.medium)]).to_lower()
	var needed:=PackedStringArray()
	for word in _search.text.strip_edges().to_lower().split(" ",false):
		if not word in target:needed.append(word)
	if needed.is_empty():return {"shelf":true}
	for line in item.get("captions",[]):
		var detail:=str(line.get("text","")).to_lower()
		var found:=true
		for word in needed:
			if not word in detail:
				found=false
				break
		if found:return line
	return {}


func _matches(item: Dictionary,got: bool) -> bool:
	var empty:=_search.text.strip_edges().is_empty()
	if not got:return not _found_only and empty
	return empty or not _lookup(item).is_empty()


func _add_section(section: String, rows: Array, count:int, total:int) -> void:
	var heading:=UI.label(_list,"    %s    /    %d of %d" % [section,count,total],16,UI.STOCK if _film else UI.BODY,Finish.INK if _film else UI.BONE)
	heading.custom_minimum_size.y=28.
	var shelf:=UI.plate(Color("ecdaad") if _film else Color("25323a"),Finish.INK if _film else Color("556774"),0,1)
	shelf.border_width_bottom=2
	shelf.border_width_top=0
	shelf.border_width_right=0
	shelf.border_width_left=4
	heading.add_theme_stylebox_override("normal",shelf)
	var g:=GridContainer.new()
	g.size_flags_horizontal=SIZE_EXPAND_FILL
	# Lead with the recovered portion so an unlocked reel never opens on
	# several scrolls of blank sleeves. Catalogue numbers stay attached.
	var ordered := rows.filter(Notes.seen)
	ordered.append_array(rows.filter(func(r):return not Notes.seen(r)))
	g.add_theme_constant_override("h_separation",GAP)
	g.add_theme_constant_override("v_separation",GAP)
	for row in ordered:
		var got:=Notes.seen(row)
		var card:=Tile.new()
		card.configure(row,got,_recovery(row))
		card.pinned=Notes.pinned(row)
		card.marked=not Notes.marks(row).is_empty()
		var key:=_key(row)
		_tiles[key]=card
		if got:
			_found.append(key)
			if not _candidate.is_empty() and Bench.archive_key(_candidate)==Bench.archive_key(row):
				_now=key
				card.chosen=true
		card.pressed.connect(_play.bind(key))
		g.add_child(card)
	_size_grid(g)
	_list.add_child(g)
	_grids.append(g)


func _rebuild(keep_playing := false) -> void:
	if _rebuilding:return
	_rebuilding=true
	var restore_y:=_scroller.scroll_vertical
	if _tab<2:_tab=1 if _film else 0
	if not keep_playing:_eject()
	_now=""
	for ch in _list.get_children():
		_list.remove_child(ch)
		ch.queue_free()
	_grids.clear()
	_tiles.clear()
	_found.clear()
	_tint=UI.accent("film" if _film else ("phone" if _tab==2 else "vhs"))
	_left_bg.color=Color("191611") if _film else Color("11171c")
	_title.add_theme_font_override("font",UI.STOCK if _film else UI.HEAD)
	_idle.add_theme_stylebox_override("panel",UI.plate(Color("211d18") if _film else Color("141c23"),UI.LINE,6,18))
	var rows:=_all_rows()
	var groups:={}
	var totals:={}
	var counts:={}
	var recovered:=0
	for row in rows:
		var section:=_section(row)
		var got:=Notes.seen(row)
		if got:recovered+=1
		totals[section]=int(totals.get(section,0))+1
		counts[section]=int(counts.get(section,0))+int(got)
		if not _matches(row,got):continue
		if not groups.has(section):groups[section]=[]
		groups[section].append(row)
	if _tab==3:
		for group in ["Pinned","Marked frames"]:
			if groups.has(group): _add_section(group,groups[group],counts[group],totals[group])
	else:
		for group in groups:
			if group!="Undiscovered": _add_section(group,groups[group],counts[group],totals[group])
		if groups.has("Undiscovered"):
			_add_section("Undiscovered",groups.Undiscovered,0,totals.Undiscovered)
	if _tiles.is_empty():
		var empty:=UI.label(_list,"",17,UI.BODY,UI.SUB)
		empty.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		empty.text="Nothing matches this search." if not _search.text.is_empty() else ("Pin a recording or mark a frame to keep it here." if _tab==3 else "No recordings to display.")
		empty.custom_minimum_size.y=75.
	var era:=["VIDEO COLLECTION","FILM COLLECTION","CASE FILES","PERSONAL SHELF"][_tab] as String
	_shelf_title.text=era
	_shelf_title.add_theme_color_override("font_color",Finish.INK if _film else _tint)
	_shelf_title.add_theme_font_override("font",UI.STOCK if _film else UI.condensed())
	_counts.add_theme_color_override("font_color", Finish.INK if _film else UI.SUB)
	_title.text="Film archive" if _film else "Recording archive"
	_count.add_theme_color_override("font_color",Finish.IVORY if _film else UI.SUB)
	_search.add_theme_font_override("font",UI.TYPE if _film else UI.BODY)
	_search.add_theme_color_override("font_color",Finish.INK if _film else UI.BONE)
	_search.add_theme_color_override("caret_color",Finish.INK if _film else UI.BONE)
	_search.add_theme_color_override("font_placeholder_color",Color("56412f") if _film else UI.SUB)
	var fill:=Color("ecdcb7") if _film else Finish.DEPTH
	_search.add_theme_stylebox_override("normal",UI.plate(fill,Color("927453") if _film else Finish.EDGE,0,8))
	_search.add_theme_stylebox_override("focus",UI.plate(fill,Finish.OXIDE if _film else Finish.TUNGSTEN,0,8))
	for control in _wells+[_close]:
		control.face(_film)
	if _sealed:_sealed.face(_film,true)
	_postmark()
	_count.text="%d of %d recovered" % [recovered,rows.size()] if _tab!=3 else "%d saved recordings" % [recovered]
	_counts.text="%d shown" % [_tiles.size()]
	for i in _tabs.size():
		_tabs[i].face(_film,i==_tab,i)
	_filter.disabled=recovered==0 or _tab==3
	_filter.text="Show all" if _found_only else "Found only"
	_filter.face(_film,_found_only)
	_continuous.disabled=_found.is_empty()
	_continuous.face(_film,not _continuous.disabled)
	_returns.face(_film)
	_continuous.tooltip_text="Recover a recording to play this shelf." if _continuous.disabled else "Watch all %d recovered titles in this view    R"%_found.size()
	_set_panel(not _candidate.is_empty())
	_fit_width()
	_order()
	if keep_playing and _search.text.is_empty() and not _now.is_empty():
		_scroller.set_deferred("scroll_vertical",restore_y)
	else:
		_scroller.scroll_vertical=0
	_rebuilding=false
	queue_redraw()


func _order() -> void:
	var links: Array=[]
	links.append_array(_tabs)
	links.append_array([_sealed,_mail,_close,_search,_filter,_continuous,_returns])
	if _deck.visible:
		if _cc.visible:links.append(_cc)
		links.append_array(_deck.focus_list())
		links.append_array(_wells)
	elif _start.visible:links.append(_start)
	for item in _found:links.append(_tiles[item])
	UI.tab_cycle(links)
