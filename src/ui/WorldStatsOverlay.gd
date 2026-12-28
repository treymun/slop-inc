class_name WorldStatsOverlay
extends Control

## A paused world can be read on three clocks. Global figures follow the
## surviving map observations. Routes and stations follow exact changes in
## service. A private decision belongs to its author, not the public wire.
signal closed
signal jump_to_region(region_id: String)

const P := preload("res://src/ui/Print.gd")
const Finish := preload("res://src/ui/ArchiveFinish.gd")
const Review := preload("res://src/ui/WorldReview.gd")
const Civic := preload("res://src/sim/CivicOffice.gd")
const Memory := preload("res://src/core/CampaignMemory.gd")
const NAV := ["Timeline","Countries","Services","Decisions","Economy"]
const Roster := preload("res://src/ui/WorldReportRow.gd")
const HEAD := {"modern":"World report", "e2019":"World desk", "e1919":"The world register"}
const RANGE := [0,90,30]
const PAGES := 26
var sim_state: SimState
var sim_data: SimData
var _review: Review
var _era := ""
var _sheet: PanelContainer
var _paper := false
var _compact := false
var _base: VBoxContainer
var _tab := 0
var _tabs := {}
var _pages := []
var _has_desks := false
var _body: VBoxContainer
var _strip: HBoxContainer
var _footer: Label
var _keys: Label
var _prior: Control
var _search_edit: LineEdit
var _primary: ScrollContainer
var _secondary: ScrollContainer
var _region_list: VBoxContainer
var _row_data: Dictionary={}
var _sort_btns: Dictionary={}
var _sort_mode := "active"
var _reverse := true
var _selected := ""
var _counts: Label
var _no_match: Label
var _pane: VBoxContainer
var _chart: TimelineChart
var _big := false
var _window := 0
var _scale_keys := []
var _history: Array=[]
var _slider: HSlider
var _stamp: Label
var _end: Button
var _zoom_action: Button
var _graph_label: Label
var _line := ""
var _pin := -1
var _values := []
var _measure: OptionButton
var _measures := []
var _mode := 0
var _network_index := -1
var _network_filter := false
var _list: VBoxContainer
var _rows := []
var _focus_key := ""
var _buttons := []
var _results := []
var _page := 0
var _newer: Button
var _older: Button
var _return: Button
var _destination: HBoxContainer
var _back: Dictionary={}
var _track: HBoxContainer


func _ready():
	sim_data=SimData.get_shared()
	theme=ThemeFactory.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	add_to_group("kb_nav_root")
	hide()


func open(state_ref: SimState, section := -1):
	if not visible: _prior=get_viewport().gui_get_focus_owner()
	if sim_state!=state_ref:
		_network_filter=false
		_tab=0
		_selected=""
		_window=0
		_line=""
	if section>=0: _tab=clampi(section,0,NAV.size()-1)
	sim_state=state_ref
	show()
	refresh()
	AudioManager.play_sfx("ui_open")


func close():
	if not visible: return
	hide()
	closed.emit()
	AudioManager.play_sfx("ui_close")
	if is_instance_valid(_prior) and _prior.is_visible_in_tree() and _prior.get_focus_mode_with_override()!=Control.FOCUS_NONE:
		_prior.grab_focus()
	_prior=null


func _jump(rid: String):
	if not sim_state.regions.has(rid): return
	close()
	jump_to_region.emit(rid)


func _color(key: String) -> Color:
	return P.color(key,_era)


func _ink() -> Color:
	return _color("ink" if _paper else "type")


func _mark() -> Color:
	return _color("mark" if _paper else "soft")


func _muted() -> Color:
	return Color(_ink(),.85) if _paper else _color("muted")


func _line_color() -> Color:
	return Color(_ink(),.32) if _paper else _color("line")


func _line_text(parent: Node, s: String, px := 16, kind := "body", extended := false) -> Label:
	var shade:=_mark() if kind=="label" else _ink()
	if kind=="muted": shade=_muted()
	return P.text(parent,s,"body" if kind=="muted" else kind,px,shade,_era,extended)


func _clip(label: Label) -> Label:
	label.clip_text=true
	label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	label.mouse_filter=Control.MOUSE_FILTER_PASS
	label.tooltip_text=label.text
	return label


func _action(parent: Control, text: String, fn: Callable, primary := false) -> Button:
	var b:=P.button(parent,text,fn,"main" if primary else ("paper" if _paper else "quiet"),_era,15)
	b.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	return b


func _select_style(b: Button, selected: bool, fs:=15):
	P.action(b,("main" if _paper else "chosen") if selected else ("paper" if _paper else "quiet"),_era,fs)


func _well(parent: Control, secondary:=false, gap:=8) -> VBoxContainer:
	var scroll:=ScrollContainer.new()
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.follow_focus=true
	if _paper:
		var bar:=scroll.get_v_scroll_bar()
		bar.custom_minimum_size.x=9
		bar.add_theme_stylebox_override("scroll",P.style(Color(_ink(),.09)))
		for key in ["grabber","grabber_highlight","grabber_pressed"]:
			bar.add_theme_stylebox_override(key,P.style(Color(_mark(),.58 if key=="grabber" else 1.),4,5))
	parent.add_child(scroll)
	if secondary: _secondary=scroll
	else: _primary=scroll
	var inner:=P.margin(scroll,1,3,10,4)
	inner.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	return P.col(inner,gap,true)


func _divider(parent: Control, vertical:=false):
	P.rule(parent,_line_color(),1,vertical)


func _draw_stock():
	if not is_instance_valid(_sheet) or ThemeFactory._high_contrast(): return
	var area:=Rect2(Vector2.ZERO,_sheet.size)
	if _paper:
		Finish.paint(_sheet,area,Finish.PAPER)
		_sheet.draw_rect(area.grow(-5),Color(_color("mark"),.62),false,1.)
		_sheet.draw_rect(area.grow(-8),Color(_color("ink"),.36),false,1.)
		for pt in [Vector2(8,8),Vector2(area.size.x-8,8),area.end-Vector2(8,8),Vector2(8,area.size.y-8)]:
			Finish.screw(_sheet,pt,true,.55,4.5)
	elif _era=="e2019":
		_sheet.draw_rect(Rect2(0,0,7,area.size.y),_color("action"))
	else:
		for x in range(18,int(area.size.x)-18,16):
			_sheet.draw_line(Vector2(x,2),Vector2(x,7 if x%64==18 else 4),_color("line"))


func refresh():
	if not sim_state: return
	_review=Review.new(sim_state)
	_era=sim_state.era_id
	_paper=_era=="e1919"
	_compact=get_viewport_rect().size.y<805.
	_network_index=_review.occasions.size()-1
	_pin=_review.samples.size()-1
	_big=false
	P.clear(self)
	_tabs.clear()
	_has_desks=sim_state.has_live_story() or Civic.enabled(sim_state)
	_pages=[0,1,2,3,4] if _has_desks else [0,1,3,4]
	var ground:=P.panel(self,_color("ground"))
	ground.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var frame:=P.margin(ground,18,12)
	_sheet=P.panel(frame,_color("paper" if _paper else "stock"),20,15 if _compact else 21)
	_sheet.draw.connect(_draw_stock)
	_sheet.resized.connect(_sheet.queue_redraw)
	_base=P.col(_sheet,9 if _compact else 14,true)
	var head:=P.row(_base,15)
	if _era=="e2019":
		var snn:=P.panel(head,_color("action"),14,2)
		P.text(snn,"SNN","title",29,Color.WHITE,_era)
	elif not _paper: P.rule(head,_color("key"),5,true)
	_line_text(head,HEAD[_era],32 if _compact else 38,"title")
	var title:=_clip(_line_text(head,sim_state.strain_name,19,"strong"))
	title.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_line_text(head,"DAY %d    /    %s" % [sim_state.get_day(),_review.date(sim_state.tick,true)],15,"label")
	_return=_action(head,"Back to map    Esc",close)
	P.rule(_base,_color("mark" if _paper else "key"),2 if _era!="e2019" else 5)
	_strip=P.row(_base,13)
	_figures()
	var track:=P.row(_base,5)
	_track=track
	for i in _pages:
		var caption:String="News" if i==3 and not _has_desks else NAV[i]
		var b:=_action(track,"%d    %s" % [_tabs.size()+1,caption],_section.bind(i))
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size",16)
		_tabs[i]=b
	_body=P.col(_base,10,true)
	_body.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_divider(_base)
	var foot:=P.row(_base,15)
	_footer=_clip(_line_text(foot,"",14,"muted"))
	_keys=_line_text(foot,"",14,"label")
	_section(_tab)


func _figures():
	var st:=sim_state
	var dead:=st.global_collapsed+st.global_risen
	var fields: Array=[
		["Infected",FormatUtil.format_pop(st.global_active),st.global_active],
		["All dead" if st.global_risen>0 else "Dead",FormatUtil.format_pop(dead),dead],
		["Recovered",FormatUtil.format_pop(st.global_recovered),st.global_recovered],
		[_cure(),"%.1f%%"%st.research_progress,-1],
		["Countries reached","%d / %d"%[st.regions_reached,st.regions.size()],-1],
		["World output",FormatUtil.format_money(st.global_gdp),st.global_gdp]]
	for i in fields.size():
		if i>0: _divider(_strip,true)
		var m: Array=fields[i]
		var box:=P.col(_strip,0,true)
		_line_text(box,m[0],15,"strong")
		var num:=_line_text(box,m[1],21 if _compact else 25,"number")
		if m[2]>=0:
			num.tooltip_text=("$" if i==5 else "")+FormatUtil.format_commas(float(m[2]))
			if i==1 and st.global_risen>0: num.tooltip_text+=" including "+FormatUtil.format_commas(st.global_risen)+" walking"
			num.mouse_filter=Control.MOUSE_FILTER_PASS


func _cure() -> String:
	return "Serum" if _paper else "Cure"


func _hint(text: String):
	_footer.text=text
	_footer.tooltip_text=text
	_keys.text="1–%d    /    LB  RB    /    Pages"%_pages.size()
	if is_instance_valid(_secondary) and not _big:
		_keys.text="Shift+PgUp/PgDn   Detail     ·     1–%d / LB RB   Pages"%_pages.size()


func _section(i: int):
	_tab=i if i in _pages else 0
	_back={}
	_track.show()
	_destination=null
	_big=false
	_mode=0
	_primary=null
	_secondary=null
	_search_edit=null
	_slider=null
	_chart=null
	_strip.show()
	P.clear(_body)
	for j in _pages:
		var b: Button=_tabs[j]
		_select_style(b,j==_tab,16)
		if not _paper:
			var box:StyleBoxFlat=b.get_theme_stylebox("normal")
			box.set_border_width_all(0)
			box.border_width_bottom=4 if j==_tab else 1
			box.border_color=_color("key" if j==_tab else "line")
	match _tab:
		0: _timeline()
		1: _countries()
		2: _network(0)
		3: _index(0 if _has_desks else 1)
		4: _economy()
	_tabs[_tab].grab_focus()


func _timeline():
	P.clear(_body)
	_strip.visible=not _big
	_track.visible=not _big
	var content:=P.row(_body,14,true)
	content.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var left:=P.col(content,9,true)
	left.size_flags_stretch_ratio=2.16
	var chooser:=P.row(left,6)
	_scale_keys=[]
	for i in RANGE.size():
		var label: String=["All days","90 days","30 days"][i]
		_scale_keys.append(_action(chooser,label,_period.bind(i)))
	P.gap(chooser)
	_measures=[""]
	_measure=OptionButton.new()
	_measure.fit_to_longest_item=false
	_measure.clip_text=true
	P.action(_measure,"paper" if _paper else "quiet",_era,15)
	_measure.custom_minimum_size.x=168
	_measure.add_item("All measures")
	var any_walk:=_review.samples.any(func(s):return s.get("risen_pct",0.)>0)
	_chart=TimelineChart.new()
	_chart.era=_era
	for i in TimelineChart.KEYS.size():
		if i==2 and not any_walk: continue
		_measure.add_item(_chart.label_for(i,any_walk))
		_measures.append(TimelineChart.KEYS[i])
	_measure.select(maxi(0,_measures.find(_line)))
	_measure.item_selected.connect(func(i:int): _chart.select_series(_measures[i]))
	chooser.add_child(_measure)
	_zoom_action=_action(chooser,"Restore" if _big else "Enlarge",_enlarge,true)
	_chart.interactive=true
	_chart.show_card=_big
	_chart.solo=_line
	_chart.size_flags_vertical=Control.SIZE_EXPAND_FILL
	_chart.custom_minimum_size.y=142
	left.add_child(_chart)
	_chart.scrubbed.connect(_read)
	_chart.picked.connect(_pin_index)
	_chart.scrub_released.connect(func():
		if is_instance_valid(_chart) and _tab==0: _read(_pin))
	_chart.series_selected.connect(func(key: String):
		_line=key
		_measure.select(maxi(0,_measures.find(key))))
	var tools:=P.row(left,7)
	_stamp=_line_text(tools,"",14,"number")
	_stamp.custom_minimum_size.x=114
	_stamp.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_slider=HSlider.new()
	_slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_slider.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_slider.min_value=0
	_slider.step=1
	_slider.value_changed.connect(func(v:float):_pin_index(_chart.index_for_time(v)))
	tools.add_child(_slider)
	_end=_action(tools,"Today",func():_pin_index(_history.size()-1))
	var readings:=P.row(left,10)
	_values=[]
	for i in TimelineChart.KEYS.size():
		if i==2 and not any_walk:
			_values.append(null)
			continue
		var box:=P.col(readings,3,true)
		var color:=_chart.series_color(i)
		if _paper and ThemeFactory._high_contrast(): color=_ink()
		P.rule(box,color,2)
		_line_text(box,_chart.label_for(i,any_walk),14,"strong")
		_values.append(_line_text(box,"",17,"number"))
	if not _big: _divider(content,true)
	var sidebar:=P.col(content,7,true)
	sidebar.visible=not _big
	_graph_label=_line_text(sidebar,"",15,"label")
	_divider(sidebar)
	_pane=_well(sidebar,true,7)
	_period(_window)
	_hint("Click a date to hold it. Select a line name to isolate it.    [F]  Restore" if _big else "Hold a date with a click. Select a name to isolate a line.    [F]  Enlarge")


func _period(index: int):
	_window=index
	for i in _scale_keys.size(): _select_style(_scale_keys[i],index==i)
	var span:int=RANGE[_window]*6
	var t:=0 if span==0 else maxi(0,sim_state.tick-span)
	_history=_review.samples.filter(func(x):return TimelineChart.tick(x)>=t)
	_chart.events=_review.marks
	_chart.set_data(_history)
	_slider.set_block_signals(true)
	_slider.min_value=TimelineChart.tick(_history.front())
	_slider.max_value=TimelineChart.tick(_history.back())
	_slider.set_block_signals(false)
	_slider.editable=_history.size()>1
	_pin_index(_history.size()-1)


func _enlarge():
	if _tab!=0: return
	var was:=_big
	var prior:=_pin
	_big=not was
	_timeline()
	_pin_index(prior)
	if _slider.editable: _slider.grab_focus()
	else: _zoom_action.grab_focus()


func _pin_index(i: int):
	_pin=clampi(i,0,_history.size()-1)
	_slider.set_value_no_signal(TimelineChart.tick(_history[_pin]))
	_read(_pin)


func _read(index: int):
	if index<0 or index>=_history.size(): return
	var snap: Dictionary=_history[index]
	var t:=TimelineChart.tick(snap)
	_chart.set_cursor(index)
	_graph_label.text=_review.date(t,true)
	_stamp.text="DAY %d"%int(snap.day)
	if index!=_pin: _stamp.text+="   /   View"
	for k in _values.size():
		if _values[k]!=null:
			_values[k].text=TimelineChart.percentage(TimelineChart._series_value(snap,TimelineChart.KEYS[k]))
	if _big:
		_stamp.text="D%d    /    %s" % [snap.day,_review.date(t,true)]
		return
	P.clear(_pane)
	_secondary.scroll_vertical=0
	var now:=t==sim_state.tick
	_line_text(_pane,"Current reading" if now else "Saved reading",22,"head",true)
	var online:=_review.roll(t)
	var caption:="%d countries reached"%int(snap.get("regions_reached",0))
	if int(snap.get("regions_reached",0))==1: caption="1 country reached"
	_line_text(_pane,caption,16,"strong",true)
	if not online.routes.is_empty():
		_line_text(_pane,"%d of %d routes open"%[online.open,online.routes.size()],16,"body",true)
	if not online.stations.is_empty():
		var name:="wires" if _paper else "stations"
		_line_text(_pane,"%d of %d %s active"%[online.online,online.stations.size(),name],16,"body",true)
	if not now:
		_line_text(_pane,"Saved percentages are rounded. Small counts can read as zero.",14,"muted",true)
	var recent:=_review.headline(t,_review.marks)
	if recent.is_empty():recent=_review.headline(t,_review.reports)
	_timed_report("News",recent,t)
	_timed_report("Personal record",_review.headline(t,_review.moments),t)


func _timed_report(title: String, entry: Dictionary, through: int):
	if entry.is_empty():return
	var t:=TimelineChart.news_tick(entry) if title=="News" else TimelineChart.tick(entry)
	if t>through:return
	_divider(_pane)
	_line_text(_pane,"%s    /    DAY %d"%[title.to_upper(),int(t/6)],14,"label",true)
	if entry.get("title","") not in ["","NEWS"]:
		_line_text(_pane,str(entry.get("title","")),18,"head",true)
	if entry.get("choice","")!="":
		_line_text(_pane,str(entry.choice),16,"strong",true)
	var text:=str(entry.get("text",""))
	if text!="": _line_text(_pane,text,16,"body",true)


func _search(parent: Control, prompt: String, callback: Callable):
	_search_edit=LineEdit.new()
	_search_edit.placeholder_text=prompt
	_search_edit.clear_button_enabled=true
	_search_edit.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_search_edit.custom_minimum_size.y=37
	_search_edit.add_theme_font_override("font",P.font("body",_era))
	_search_edit.add_theme_font_size_override("font_size",16)
	if _paper:
		for mode in ["normal","focus"]:
			_search_edit.add_theme_stylebox_override(mode,P.style(Color(_ink(),.046),10,6,_mark() if mode=="focus" else _line_color(),1))
		for prop in ["font_color","caret_color","font_selected_color"]: _search_edit.add_theme_color_override(prop,_ink())
		_search_edit.add_theme_color_override("font_placeholder_color",_muted())
		_search_edit.add_theme_color_override("selection_color",Color(_mark(),.24))
	_search_edit.text_changed.connect(callback)
	parent.add_child(_search_edit)


func _prepare_list(custom: Control, ratio := 1.28):
	var split:=P.row(custom,16,true)
	split.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var listing:=P.col(split,5,true)
	listing.size_flags_stretch_ratio=ratio
	_list=_well(listing,false,3)
	_divider(split,true)
	var area:=P.col(split,8,true)
	_pane=_well(area,true,9)
	_destination=P.row(area,7,true)


func _list_button(caption: String, follow: Callable) -> Button:
	var b:=_action(_list,caption,follow)
	b.alignment=HORIZONTAL_ALIGNMENT_LEFT
	b.clip_text=true
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.tooltip_text=caption
	return b


func _head_card(kicker: String, name: String, desc := ""):
	P.clear(_pane)
	if is_instance_valid(_destination): P.clear(_destination)
	_secondary.scroll_vertical=0
	_line_text(_pane,kicker,14,"label",true)
	_divider(_pane)
	_line_text(_pane,name,25,"head",true)
	if desc!="": _line_text(_pane,desc,16,"body",true)


func _field(parent: Node,name: String, v: String):
	var row:=P.row(parent,10,true)
	_line_text(row,name,15,"muted",true)
	var rhs:=_line_text(row,v,15,"strong",true)
	rhs.size_flags_stretch_ratio=1.5
	rhs.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT


func _location_link(rid: String, title := ""):
	if not _review.by_id.has(rid): return
	var b:=_action(_destination,"Map    /    "+(_review.location(rid) if title=="" else title),_jump.bind(rid),true)
	b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	b.clip_text=true
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.tooltip_text="Go to "+_review.location(rid)


func _countries():
	var menu:=P.row(_body,12)
	_line_text(menu,"COUNTRIES",15,"label")
	_search(menu,"Search by country, code, service or local office",_filter_regions)
	_search_edit.text_submitted.connect(func(_text):
		if not _rows.is_empty(): _jump(_rows[0].id))
	_counts=_line_text(menu,"",15,"number")
	_counts.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	var split:=P.row(_body,15,true)
	split.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var matrix:=P.col(split,5,true)
	matrix.size_flags_stretch_ratio=2.18
	var header:=P.row(P.margin(matrix,1,0,18,0),0,true)
	_sort_btns={}
	for i in Roster.MODES.size():
		var id:String=Roster.MODES[i]
		var b:=_action(header,Roster.NAMES[i],_sort.bind(id))
		b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		b.size_flags_stretch_ratio=Roster.WIDTHS[i]
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT if i==0 else HORIZONTAL_ALIGNMENT_RIGHT
		b.clip_text=true
		b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		b.tooltip_text="Sort by "+Roster.NAMES[i].to_lower()+". Press again to reverse."
		_sort_btns[id]=b
	_divider(matrix)
	_region_list=_well(matrix,false,0)
	_divider(split,true)
	var details:=P.col(split,5,true)
	_pane=_well(details,true,8)
	_row_data={}
	for row in _review.countries:
		var b:=Roster.new()
		b.setup(row,_era)
		_region_list.add_child(b)
		b.focus_entered.connect(_explain.bind(row.id))
		b.mouse_entered.connect(_explain.bind(row.id))
		b.pressed.connect(_jump.bind(row.id))
		_row_data[row.id]=b
	_no_match=_line_text(_region_list,"No matching country. Clear the search or try another name.",17,"muted",true)
	_refresh_sort_btns()
	_filter_regions("")
	_hint("Select a row to go to the map. A square marks a leading lab.   [/]  Search")


func _sort(mode:String):
	_reverse=not _reverse if _sort_mode==mode else mode!="name"
	_sort_mode=mode
	_refresh_sort_btns()
	_filter_regions(_search_edit.text)


func _refresh_sort_btns():
	for i in Roster.MODES.size():
		var k:String=Roster.MODES[i]
		var b: Button=_sort_btns[k]
		var current:=k==_sort_mode
		_select_style(b,current,14)
		for variant in ["normal","pressed","hover","focus"]:
			var shape:StyleBoxFlat=b.get_theme_stylebox(variant)
			shape.content_margin_left=4.
			shape.content_margin_right=4.
		b.text=Roster.NAMES[i]+((" ↓" if _reverse else " ↑") if current else "")


func _filter_regions(value: String):
	_rows=_review.sorted_rows(_sort_mode,_reverse,value)
	for b in _row_data.values(): b.visible=false
	var j:=0
	for row in _rows:
		var b: Button=_row_data[row.id]
		_region_list.move_child(b,j)
		b.show()
		j+=1
	_no_match.visible=_rows.is_empty()
	_counts.text="%d / %d"%[_rows.size(),_review.countries.size()]
	_primary.scroll_vertical=0
	if _rows.is_empty(): P.clear(_pane)
	else: _explain(_rows[0].id,true)


func _explain(rid: String, force:=false):
	if _tab!=1 or (_selected==rid and not force):return
	if _row_data.has(_selected): _row_data[_selected].anchor=false
	_selected=rid
	_row_data[rid].anchor=true
	var row:Dictionary=_review.by_id[rid]
	var place:Dictionary=row.site
	var caption:=rid.to_upper()+"    /    "+FormatUtil.format_pop(row.pop)+" people"
	_head_card(caption,row.name)
	_field(_pane,"Infected",FormatUtil.format_commas(row.active))
	_field(_pane,"Dead",FormatUtil.format_commas(row.dead))
	if row.risen>0.:_field(_pane,"Of these, walking",FormatUtil.format_commas(row.risen))
	_field(_pane,"Recovered",FormatUtil.format_commas(row.well))
	var stages:=EraStyle.get_a("stage_short",["Calm","Watching","Hygiene","Quarantine","Air shut","Ports","Sealed","Anarchy"])
	_field(_pane,"Response",str(stages[row.stage]).capitalize())
	if row.share>0: _field(_pane,"Lab contribution",TimelineChart.percentage(row.share))
	_field(_pane,"Output change",FormatUtil.format_change(row.output))
	var borders: Array=[]
	for way in row.gates:
		borders.append(str(way).capitalize()+(" closed" if way in row.shut else " open"))
	if not borders.is_empty(): _line_text(_pane,"   ·   ".join(borders),15,"strong",true)
	if place.has("service"):
		_divider(_pane)
		_line_text(_pane,place.city+"    /    "+place.service,18,"head",true)
		_line_text(_pane,place.holder+"    /    "+str(place.access).capitalize(),16,"body",true)
		_line_text(_pane,_station(place.on_air),15,"label",true)


func _station(on: bool) -> String:
	if _paper:return "Wire open" if on else "Wire silent"
	return "On air" if on else "Silent"


func _network(mode:int):
	_mode=mode
	_buttons=[]
	_primary=null
	_secondary=null
	_focus_key=""
	P.clear(_body)
	var header:=P.row(_body,6)
	for i in 3:
		var caption:String=["Routes","Wire offices" if _paper else "Stations","Local services"][i]
		var b:=_action(header,caption,_network.bind(i))
		_select_style(b,mode==i)
		_buttons.append(b)
	P.gap(header)
	if not _back.is_empty(): _action(header,"Back to filing",_go_back,true)
	_counts=_line_text(header,"",15,"label")
	_counts.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_end=_action(header,"",_network_restrict)
	_status_filter()
	var navigation:=P.row(_body,11)
	_stamp=_line_text(navigation,"",15,"number")
	_stamp.custom_minimum_size.x=265
	_stamp.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_action(navigation,"Opening",func():_network_at(0))
	_slider=HSlider.new()
	_slider.min_value=0
	_slider.max_value=maxi(0,_review.occasions.size()-1)
	_slider.step=1
	_slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	_slider.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	_slider.editable=_review.occasions.size()>1
	_slider.value_changed.connect(func(v:float):_network_at(int(v)))
	navigation.add_child(_slider)
	_action(navigation,"Today",func():_network_at(_review.occasions.size()-1))
	_prepare_list(_body,1.35)
	_network_at(_network_index)
	_buttons[mode].grab_focus()
	_hint("Move between changes.    [Shift + Left / Right]  Earlier or later    ·    [X]  Map")


func _status_filter():
	_end.text="Show all" if _network_filter else ["Closed only","Silent only","Restricted only"][_mode]
	_select_style(_end,_network_filter)


func _network_restrict():
	_network_filter=not _network_filter
	_status_filter()
	_network_at(_network_index)


func _network_at(index:int):
	_network_index=clampi(index,0,_review.occasions.size()-1)
	_slider.set_value_no_signal(_network_index)
	var t:int=_review.occasions[_network_index]
	_stamp.text="D%d    /    %s"%[int(t/6),_review.date(t,true)]
	var sheet:=_review.roll(t)
	var set_name: String=["routes","stations","services"][_mode]
	var source: Array=sheet[set_name]
	var hold:int=_primary.scroll_vertical
	var owner:=get_viewport().gui_get_focus_owner()
	var follow:=owner!=null and _list.is_ancestor_of(owner)
	P.clear(_list)
	P.clear(_pane)
	P.clear(_destination)
	_rows=[]
	_row_data={}
	var n:=0
	var focus:Dictionary={}
	for row in source:
		var id:=str(row.get("id",row.get("region_id","")))
		var rid:=str(row.get("from_id",row.get("region_id","")))
		var name:=str(row.get("city",_review.location(rid)))
		var tag:=""
		var blocked:=false
		if _mode==0:
			name=_review.location(rid)+"   /   "+_review.location(row.to_id)
			tag="Open" if row.open else "Closed"
			blocked=not row.open
		elif _mode==1:
			tag=_station(row.on_air)
			blocked=not row.on_air
		else:
			name+="   /   "+str(row.service)
			tag=str(row.access).capitalize()
			blocked=not row.open or row.access!="public"
		if blocked:n+=1
		if _network_filter and not blocked:continue
		var item:={"id":id,"rid":rid,"source":row,"name":name,"tag":tag,"tick":t}
		_rows.append(item)
		if id==_focus_key or focus.is_empty(): focus=item
		var b:=_list_button("",_service_card.bind(item))
		b.custom_minimum_size.y=42
		b.focus_entered.connect(_service_card.bind(item))
		b.accessibility_name=name+", "+tag
		b.tooltip_text=name+"    /    "+tag
		_row_data[id]=b
		var pad:=P.margin(b,13,7)
		pad.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		pad.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var line:=P.row(pad,12)
		line.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var label:=_clip(_line_text(line,name,16,"strong"))
		var badge:=_line_text(line,tag,15,"number")
		label.mouse_filter=Control.MOUSE_FILTER_IGNORE
		b.set_meta("name_text",label)
		b.set_meta("tag_text",badge)
		b.set_meta("blocked",blocked)
		_badge(b,false)
	_counts.text="%d / %d %s" % [n,source.size(),["closed","silent","restricted"][_mode]]
	if not focus.is_empty():
		_service_card(focus)
		_primary.scroll_vertical=hold
		if follow:_row_data[_focus_key].grab_focus()
		_show_row(_row_data[_focus_key])
	else:
		if follow:_end.grab_focus()
		var empty:="No offices are listed in this campaign." if source.is_empty() else "No entries match this filter at the selected date."
		_line_text(_list,empty,17,"strong",true)
		_line_text(_list,"Try another date or show every entry." if not source.is_empty() else "The country table still shows current border access.",16,"muted",true)


func _badge(b:Button,selected:bool):
	# Child labels follow the material under them, including the hover and
	# pressed surfaces, instead of relying on a platform default text color.
	P.action(b,"paper" if _paper else "quiet",_era,15)
	var edge:=_mark() if selected else Color(_ink(),.17)
	var fill:=Color(_mark(),.13 if selected else .02)
	for state in ["normal","hover","pressed"]:
		var box:=P.style(fill if state=="normal" else Color(_mark(),.2),8,4,edge,0)
		box.border_width_left=4 if selected else 0
		box.border_width_bottom=1
		b.add_theme_stylebox_override(state,box)
	var mark: Label=b.get_meta("tag_text")
	mark.add_theme_color_override("font_color",_color("mark" if _paper else "key") if b.get_meta("blocked") else _mark())


func _service_card(item:Dictionary):
	if _row_data.has(_focus_key):_badge(_row_data[_focus_key],false)
	_focus_key=item.id
	_badge(_row_data[_focus_key],true)
	var row: Dictionary=item.source
	var t:int=item.tick
	var rid:String=item.rid
	var site:=Civic.place(sim_state,rid,t)
	var stamp:="%s    /    %s"%[str(item.tag).to_upper(),_review.date(t)]
	if _mode==0:
		_head_card(stamp,row.name)
		_line_text(_pane,_review.location(rid)+" to "+_review.location(row.to_id),17,"strong",true)
		_field(_pane,"By",str(row.mode).capitalize())
		_field(_pane,"Charter",str(row.charter).capitalize())
		if row.get("terrain","")!="":_field(_pane,"Terrain",str(row.terrain).capitalize())
		if row.get("capacity",0)>0:_field(_pane,"Seats",str(row.capacity))
		if row.get("reason","")!="": _line_text(_pane,row.reason,16,"strong",true)
		if row.get("cargo","")!="" and t>=row.depart_tick and t<row.arrival_tick:
			_line_text(_pane,"In transit    /    "+str(row.cargo),16,"body",true)
			_field(_pane,"Due",_review.date(row.arrival_tick))
		var other:=Civic.place(sim_state,row.to_id,t)
		if not other.is_empty(): _field(_pane,"Receiving desk",str(other.get("holder","")))
	else:
		_head_card(stamp,item.name)
		var holder:=str(row.get("holder",site.get("holder","")))
		var owner:=str(row.get("owner",site.get("institution","")))
		if holder!="":_field(_pane,"Keeper",holder)
		if owner!="":_field(_pane,"Authority",owner)
		if _mode==1:
			if row.has("outside_live"):_field(_pane,"Outside feed","Live" if row.outside_live else "Unavailable")
			if row.get("silence_reason","")!="": _line_text(_pane,row.silence_reason,16,"strong",true)
			if row.get("offline_until",0)>t:_field(_pane,"Due back",_review.date(row.offline_until))
		else:
			_field(_pane,"Service","Available" if row.open else "Closed")
			_field(_pane,"Transmitter",_station(row.get("on_air",false)))
			if row.get("guests",0)>0:_field(_pane,"Sheltering",FormatUtil.format_commas(row.guests))
			if row.has("power"):_field(_pane,"Power","On" if row.power else "Off")
	_divider(_pane)
	var change:=_review.change_for(_mode,item)
	if not change.is_empty():
		var date:="Since opening" if change.tick==0 else _review.date(change.tick,true)
		_field(_pane,"Last change",date)
	var event: Dictionary=change.get("source",{})
	var linked:=not event.is_empty()
	if not linked:event=_review.latest(item.rid,t)
	if not event.is_empty():
		var kind := "FILED WITH CHANGE" if linked else "LOCAL RECORD"
		_line_text(_pane,"%s    /    DAY %d"%[kind,int(event.get("day",0))],14,"label",true)
		_line_text(_pane,event.get("title",""),18,"head",true)
		_line_text(_pane,str(event.get("text","")),16,"body",true)
	_location_link(rid)
	if _mode==0: _location_link(row.to_id)


func _index(mode: int):
	_mode=mode
	P.clear(_body)
	var head:=P.row(_body,6)
	_buttons=[]
	for i in (4 if _has_desks else 0):
		var caption:String=["Decisions","News","Hearings","Case file"][i]
		var b:=_action(head,caption,_index.bind(i))
		_select_style(b,mode==i)
		_buttons.append(b)
	_search(head,"Search by title, place or source",_find)
	_search_edit.text_submitted.connect(func(_term):
		if not _list.get_children().is_empty() and _list.get_child(0) is Button: _list.get_child(0).grab_focus())
	_newer=_action(head,"Newer",_turn.bind(-1))
	_older=_action(head,"Older",_turn.bind(1))
	_counts=_line_text(head,"",14,"number")
	_counts.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	_prepare_list(_body,1.1)
	match mode:
		0: _rows=_review.decisions.filter(func(x):return x.get("choice","")!="")
		1: _rows=_review.reports.duplicate()
		2: _rows=_review.decisions.filter(func(x):return x.get("moment",x.get("kind","")) in ["delivery","hearing","interrupted","return"])
		3: _rows=_review.decisions.filter(func(x):return x.get("kind")!="civic")
	_rows.reverse()
	_find("")
	if _has_desks:_buttons[mode].grab_focus()
	_hint("The public wire carries only issued reports." if mode==1 else "Private file including local decisions.   [/] Search   [PgUp / PgDn] Pages")


func _find(term: String):
	var q:=term.strip_edges().to_lower()
	_results=[]
	for e in _rows:
		if q!="":
			var place: Dictionary=_review.by_id.get(e.get("region_id",""),{})
			var searchable:="%s %s %s %s %s %s %s" % [e.get("title",""),e.get("text",""),e.get("thread",""),
				e.get("choice",""),e.get("effect",""),place.get("query",""),e.get("source","")]
			if not searchable.to_lower().contains(q):continue
		_results.append(e)
	_page=0
	_turn(0)


func _turn(step:int):
	_page=clampi(_page+step,0,maxi(0,int((_results.size()-1)/PAGES)))
	var start:=_page*PAGES
	var end:=mini(start+PAGES,_results.size())
	_counts.text="%d–%d / %d"%[start+1,end,_results.size()] if end>0 else "0 results"
	_newer.disabled=start==0
	_older.disabled=end==_results.size()
	var owner:=get_viewport().gui_get_focus_owner()
	var follow:=owner!=null and _list.is_ancestor_of(owner)
	P.clear(_list)
	P.clear(_pane)
	P.clear(_destination)
	_primary.scroll_vertical=0
	_focus_key=""
	_row_data={}
	if start==end:
		var copy: String=["No decisions have been entered yet.","No reports have been filed yet.","No receipt or hearing is on file yet.","No correspondence has arrived yet."][_mode]
		if not _rows.is_empty():copy="No entries matched. Clear the search or try another word."
		_line_text(_list,copy,17,"strong",true)
		return
	for i in range(start,end):
		var row:Dictionary=_results[i]
		var t:=TimelineChart.news_tick(row) if _mode==1 else TimelineChart.tick(row)
		var name:=str(row.get("title",""))
		if name=="NEWS" or name.is_empty():name=str(row.get("text","")).replace("\n"," ")
		var title:="Day %d   /   %s" % [int(t/6),name]
		var b:=_list_button(title,_record_card.bind(i))
		_row_data[str(i)]=b
		b.focus_entered.connect(_record_card.bind(i))
	_record_card(start)
	if follow:
		_row_data[_focus_key].grab_focus()
		_show_row(_row_data[_focus_key])


func _record_card(index: int):
	if _tab!=3 or not _row_data.has(str(index)):return
	if _row_data.has(_focus_key):_select_style(_row_data[_focus_key],false)
	_focus_key=str(index)
	_select_style(_row_data[_focus_key],true)
	var entry:Dictionary=_results[index]
	var t:=TimelineChart.news_tick(entry) if _mode==1 else TimelineChart.tick(entry)
	var rid:=str(entry.get("region_id",""))
	var credit:=Memory.witness(sim_state,entry)
	if credit!="" and rid!="":credit+="    /    "
	if rid!="":credit+=_review.location(rid)
	var kind:=str(entry.get("moment",entry.get("kind","Record"))).to_upper()
	if _mode==1:kind="PUBLISHED"
	var heading := str(entry.get("title",""))
	if heading=="NEWS" or heading.is_empty():heading="Wire brief" if _paper else "News brief"
	_head_card("%s    /    %s" % [kind,_review.date(t,true)],heading)
	if credit!="":_line_text(_pane,credit,16,"strong",true)
	if entry.get("text","")!="":_line_text(_pane,entry.text,17,"body",true)
	if _mode!=1:
		if entry.get("choice","")!="":
			var by:="Local choice" if entry.get("automatic",false) else "Your choice"
			_line_text(_pane,by+"    /    "+str(entry.choice),17,"strong",true)
		for field in ["effect","forecast","cost"]:
			var message:=str(entry.get(field,""))
			if message!="":_line_text(_pane,field.capitalize()+"    /    "+message,16,"body",true)
		var source:=_review.cause(entry)
		if source.get("choice","")!="":
			_divider(_pane)
			_line_text(_pane,"ORIGINAL ORDER    /    DAY %d"%int(source.day),14,"label",true)
			_line_text(_pane,source.choice,16,"strong",true)
			if source.get("forecast","")!="":_line_text(_pane,source.forecast,16,"body",true)
		var next:=_review.follow_up(entry)
		if not next.is_empty() and next.get("text","")!="":
			_divider(_pane)
			_line_text(_pane,"FOLLOW-UP    /    DAY %d"%int(next.day),14,"label",true)
			_line_text(_pane,next.text,16,"body",true)
	if _mode!=1 and sim_state.civic.get("sites",{}).has(rid):
		_action(_destination,"Service on this date",_linked_service.bind(index,rid,t))
	_location_link(rid)


func _linked_service(index:int,rid:String,t:int):
	var link:={"mode":_mode,"index":index,"query":_search_edit.text,"page":_page,"scroll":_primary.scroll_vertical}
	_section(2)
	_back=link
	_network_filter=false
	_network_index=_review.include_time(t)
	_network(2)
	_focus_key=rid
	_network_at(_network_index)
	if _row_data.has(rid): _row_data[rid].grab_focus()


func _go_back():
	var link:=_back
	if link.is_empty():return
	_section(3)
	_index(link.mode)
	_search_edit.text=link.query
	_find(link.query)
	_turn(link.page)
	_record_card(link.index)
	if _row_data.has(str(link.index)):
		_row_data[str(link.index)].grab_focus()
		_show_row(_row_data[str(link.index)],link.scroll)


func _show_row(button: Button, restored_scroll := -1):
	# A newly mounted list has zero height until its parent has sorted it.
	# Ignore stale requests from scrubbing or closing in the same frame.
	await get_tree().process_frame
	if not is_inside_tree(): return
	await get_tree().process_frame
	if not is_visible_in_tree() or not is_instance_valid(button) or not is_instance_valid(_primary): return
	if _row_data.get(_focus_key)!=button or not _primary.is_ancestor_of(button): return
	var y:=button.global_position.y-_primary.global_position.y+_primary.scroll_vertical
	var scroll:=restored_scroll if restored_scroll>=0 else _primary.scroll_vertical
	if y<scroll or y+button.size.y>scroll+_primary.size.y:
		scroll=roundi(y+button.size.y*.5-_primary.size.y*.5)
	_primary.scroll_vertical=maxi(0,scroll)


func _economy():
	var split:=P.row(_body,18,true)
	split.size_flags_vertical=Control.SIZE_EXPAND_FILL
	var left:=P.col(split,8,true)
	var tools:=P.row(left,10)
	_line_text(tools,"Output",24,"head",true)
	var top:=_action(tools,"Largest",_rank.bind(true))
	var losses:=_action(tools,"Fell furthest",_rank.bind(false))
	_buttons=[top,losses]
	_divider(left)
	_list=_well(left,false,7)
	_divider(split,true)
	var content:=P.col(split,8,true)
	_line_text(content,"Research",24,"head",true)
	_divider(content)
	_pane=_well(content,true,8)
	_field(_pane,_cure()+" progress","%.1f%%"%sim_state.research_progress)
	var labs:=sim_state.research_top_contributors
	if labs.is_empty():
		_line_text(_pane,"No laboratories have reported a research share.",17,"body",true)
	else:
		var high:=maxf(.001,float(labs[0].share))
		var share:=0.
		for lab in labs:
			_ranked(_pane,lab.name,TimelineChart.percentage(lab.share),lab.share/high,lab.region_id)
			share+=lab.share
		_line_text(_pane,"These laboratories account for about %.1f%% of the recorded research effort."%minf(100.,100.*share),16,"muted",true)
	if sim_state.global_gdp_base>0:
		_divider(_pane)
		_field(_pane,"Initial output",FormatUtil.format_money(sim_state.global_gdp_base))
		_field(_pane,"Change",FormatUtil.format_change(sim_state.global_gdp/sim_state.global_gdp_base))
	_rank(true)
	_hint("Change since day one. Bars show each share of the highest figure in its column.")


func _rank(top:bool):
	_select_style(_buttons[0],top)
	_select_style(_buttons[1],not top)
	_primary.scroll_vertical=0
	P.clear(_list)
	var rows:=_review.sorted_rows("gdp" if top else "output",top)
	if not top:rows=rows.filter(func(r):return r.output<.9995)
	if rows.is_empty():
		_line_text(_list,"No decline has been recorded.",17,"body",true)
		return
	var max_amount:=maxf(.001,rows[0].gdp if top else 1.-rows[0].output)
	for row in rows.slice(0,16):
		var measure:float=row.gdp if top else 1.-row.output
		var amount:=FormatUtil.format_money(row.gdp)
		var delta:float=row.output-1.0
		var sign:="+" if delta>0. else ""
		var change:="    /    "+sign+"%.1f%%"%(delta*100.) if absf(delta)>=.0005 else ""
		_ranked(_list,row.name,amount+change,measure/max_amount,row.id)


func _ranked(parent: Control, name: String, value:String, amount:float, rid:String):
	var line:=P.col(parent,3,true)
	var b:=_action(line,"",_jump.bind(rid))
	b.custom_minimum_size.y=36
	b.tooltip_text="Go to "+name
	b.accessibility_name=name+", "+value
	b.add_theme_stylebox_override("normal",P.style(Color.TRANSPARENT))
	var inset:=P.margin(b,8,4)
	inset.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	inset.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var pair:=P.row(inset,10)
	pair.mouse_filter=Control.MOUSE_FILTER_IGNORE
	_clip(_line_text(pair,name,16,"strong")).mouse_filter=Control.MOUSE_FILTER_IGNORE
	_line_text(pair,value,15,"number")
	var band:=ProgressBar.new()
	band.custom_minimum_size.y=5
	band.show_percentage=false
	band.mouse_filter=Control.MOUSE_FILTER_IGNORE
	band.step=.01
	band.value=100.*clampf(amount,0.,1.)
	band.add_theme_stylebox_override("background",P.style(Color(_ink(),.12)))
	band.add_theme_stylebox_override("fill",P.style(_mark() if parent==_pane else _color("mark" if _paper else "key")))
	line.add_child(band)


func _move(step: int):
	if _tab==0: _pin_index(_pin+step)
	elif _tab==2: _network_at(_network_index+step)


func _first_or_last(last: bool):
	match _tab:
		0: _pin_index(_history.size()-1 if last else 0)
		2: _network_at(_review.occasions.size()-1 if last else 0)
		_:
			if is_instance_valid(_primary):
				_primary.scroll_vertical=roundi(_primary.get_v_scroll_bar().max_value) if last else 0


func _page_by(step: int):
	if _tab==3: _turn(step)
	elif _tab in [0,2]: _move(6*step)
	elif is_instance_valid(_primary): _primary.scroll_vertical+=roundi(_primary.size.y*.8*step)


func _cancel():
	if is_instance_valid(_search_edit) and _search_edit.has_focus():
		_search_edit.clear()
		if _tab==1:_filter_regions("")
		if _tab==3:_find("")
		_tabs[_tab].grab_focus()
	elif not _back.is_empty(): _go_back()
	elif _big:_enlarge()
	else:close()


func _input(event: InputEvent):
	if not is_visible_in_tree():return
	var input:=is_instance_valid(_search_edit) and _search_edit.has_focus()
	if event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_B: _cancel()
			JOY_BUTTON_LEFT_SHOULDER: _section(_pages[_pages.find(_tab)-1])
			JOY_BUTTON_RIGHT_SHOULDER: _section(_pages[(_pages.find(_tab)+1)%_pages.size()])
			JOY_BUTTON_Y:
				if _tab==0: _enlarge()
				elif is_instance_valid(_search_edit):_search_edit.grab_focus()
				elif _tab==2:_network_restrict()
				else:return
			JOY_BUTTON_X:
				if _tab==2 and _rows.size()>0:
					for row in _rows:
						if row.id==_focus_key:
							_jump(row.rid)
							break
				elif _tab==0:_pin_index(_history.size()-1)
				else:return
			JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_RIGHT:
				if not is_instance_valid(_slider) or not _slider.has_focus():return
				_move(-1 if event.button_index==JOY_BUTTON_DPAD_LEFT else 1)
			_:return
	elif event is InputEventKey and event.pressed:
		var code:int=event.keycode
		if input and code!=KEY_ESCAPE: return
		if event.echo and code not in [KEY_LEFT,KEY_RIGHT,KEY_PAGEUP,KEY_PAGEDOWN]:return
		if code>=KEY_1 and code<KEY_1+_pages.size():
			_section(_pages[code-KEY_1])
		elif code==KEY_SLASH or (code==KEY_F and event.ctrl_pressed):
			if not is_instance_valid(_search_edit):_section(1)
			_search_edit.grab_focus()
			_search_edit.select_all()
		elif code==KEY_F and _tab==0:_enlarge()
		elif code in [KEY_LEFT,KEY_RIGHT] and _tab in [0,2] and (_slider.has_focus() or event.shift_pressed):
			_move(-1 if code==KEY_LEFT else 1)
		elif code==KEY_X and _tab==2:
			for row in _rows:
				if row.id==_focus_key:
					_jump(row.rid)
					break
		elif code in [KEY_HOME,KEY_END]: _first_or_last(code==KEY_END)
		elif code in [KEY_PAGEUP,KEY_PAGEDOWN]:
			var direction:=-1 if code==KEY_PAGEUP else 1
			if event.shift_pressed and is_instance_valid(_secondary) and not _big:
				_secondary.scroll_vertical+=roundi(_secondary.size.y*.76*direction)
			else: _page_by(direction)
		elif code==KEY_ESCAPE: _cancel()
		else:return
	else:return
	get_viewport().set_input_as_handled()


func _process(delta: float):
	if not is_visible_in_tree() or not is_instance_valid(_secondary):return
	for id in Input.get_connected_joypads():
		var y:=Input.get_joy_axis(id,JOY_AXIS_RIGHT_Y)
		if absf(y)>.24:
			_secondary.scroll_vertical+=roundi(delta*670.*y)
			break


## Compatibility for earlier callers grouping consecutive closure notices.
## Keep separate release dates and separate kinds of closure distinct.


static func _folded_news(entries: Array, max_rows: int) -> Array:
	var out: Array = []
	var i: int = entries.size() - 1
	while i >= 0 and out.size() < max_rows:
		var ev: Dictionary = entries[i]
		var fd: Dictionary = ev.get("fold", {})
		if fd.is_empty():
			out.append(ev)
			i -= 1
			continue
		var who: Array = []
		var j: int = i
		while j >= 0:
			var fj: Dictionary = (entries[j] as Dictionary).get("fold", {})
			if fj.is_empty() or entries[j].get("day")!=ev.get("day") or str(fj.get("mode", "")) != str(fd.get("mode", "")):
				break
			who.append(str(fj.get("who", "")))
			j -= 1
		if who.size() < 2:
			out.append(ev)
		else:
			var names: Array = []
			for k in range(who.size()):
				var w: String = who[k]
				names.append(("the" + w.substr(3)) if w.begins_with("The ") else w)
			var shown: Array = names.slice(0, 5 if names.size() > 6 else 6)   # never "and 1 more": just name it
			var list_s: String
			if names.size() > 6:
				list_s = ", ".join(shown) + " and %d more" % (names.size() - 5)
			else:
				list_s = ", ".join(shown.slice(0, shown.size() - 1)) + " and " + str(shown.back())
			var e2: Dictionary = ev.duplicate()
			var line: String = "%s have closed their %s to slow %s." % [list_s, str(fd.get("mode", "borders")), str(fd.get("strain", ""))]
			e2["text"] = line.left(1).to_upper() + line.substr(1)
			out.append(e2)
		i = j
	return out
