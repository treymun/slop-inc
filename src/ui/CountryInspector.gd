class_name CountryInspector
extends PanelContainer

## A street, a set of neighbours and the public record for the same place.
## These reports are published material. Witnesses and pending requests
## belong in the private readers.
signal closed
signal focus_requested(region_id:String)
signal action(what:String,value:Variant)

const P:=preload("res://src/ui/Print.gd")
const Keycap:=preload("res://src/ui/MapKey.gd")
const Trend:=preload("res://src/ui/LocalTrend.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const Record:=preload("res://src/sim/CampaignRecord.gd")
var current_region_id:=""
var sim_data:SimData
var _state:SimState
var _skyline:=preload("res://src/ui/CityWindow.gd").new()
var _plate:=ShaderMaterial.new()
var _photo:=TextureRect.new()
var _frame:Control
var _swap:Button
var _expand:Button
var _atlas_selected:=false
var _view:Button
var _title:Label
var _city:Label
var _status:Label
var _pages:=[ "People","Routes","Reports","Trends" ]
var _tabs:Array[Button]=[]
var _page:=0
var _scroll:ScrollContainer
var _copy:VBoxContainer
var _figures:=[]
var _numbers:=[]
var _trend:Trend
var _compare:Label
var _economy:Label
var _government:Label
var _care:Label
var _service:Button
var _bar:Control
var _hub:Array[Button]=[]
var _routes:VBoxContainer
var _geo:Label
var _trace:=[]
var _edition:=""
var _flags:=[]
var _ratios:=[]
var _plate_id:=""
var _short:=false
var _event_count:=-1
var _reception:=-1
var _part:=0
var _route_count:Label
var _sheet:=""


func _ready() -> void:
	hide()
	sim_data=SimData.get_shared()
	_edition=sim_data.era_id
	add_theme_stylebox_override("panel",P.style(P.color("stock"),0,0,P.color("line"),1))
	var stack:=P.col(self,0,true)
	var top:=P.row(P.margin(stack,11,6),5,true)
	_title=P.text(top,"","head",23,P.color("type"))
	_title.size_flags_horizontal=SIZE_EXPAND_FILL
	_title.clip_text=true
	var centre:Keycap=Keycap.add(top,"Locate","target",35,34,_locate,"","","","only")
	centre.tooltip_text="Pause and centre this country"
	var leave:Keycap=Keycap.add(top,"Close","close",35,34,closed.emit,"","","","only")
	leave.tooltip_text="Close local report    [Esc]"
	_frame=Control.new()
	_frame.custom_minimum_size.y=158
	_frame.mouse_filter=MOUSE_FILTER_IGNORE
	stack.add_child(_frame)
	_frame.add_child(_skyline.thumbnail)
	_frame.add_child(_photo)
	_photo.hide()
	_photo.mouse_filter=MOUSE_FILTER_IGNORE
	_photo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_photo.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	_photo.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_plate.shader=preload("res://assets/shaders/country_portrait.gdshader")
	_photo.material=_plate
	_view=Button.new()
	_view.flat=true
	_view.focus_mode=FOCUS_NONE
	_view.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	_view.pressed.connect(_panorama)
	_frame.add_child(_view)
	_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for slot in ["normal","hover","pressed","disabled"]:_view.add_theme_stylebox_override(slot,StyleBoxEmpty.new())
	var strip:=P.row(P.margin(stack,9,3),3,true)
	_city=P.text(strip,"","strong",15,P.color("type"))
	_city.size_flags_horizontal=SIZE_EXPAND_FILL
	_city.clip_text=true
	_city.mouse_filter=MOUSE_FILTER_PASS
	_swap=P.button(strip,"Atlas",_swap_view,"link",_edition,14)
	_swap.tooltip_text="Change between the reconstructed street and the regional plate"
	_expand=P.button(strip,"Expand",_panorama,"quiet",_edition,14)
	_status=P.text(P.margin(stack,12,0,10,7),"","mono",12,P.color("soft"),_edition,true)
	_status.max_lines_visible=2
	var selectors:=P.row(stack,2,true)
	for i in _pages.size():
		var b:=P.button(selectors,_pages[i],_page_to.bind(i),"quiet",_edition,15)
		b.size_flags_horizontal=SIZE_EXPAND_FILL
		_tabs.append(b)
	_scroll=ScrollContainer.new()
	_scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical=SIZE_EXPAND_FILL
	_scroll.follow_focus=true
	stack.add_child(_scroll)
	var bounds:=P.margin(_scroll,12,8,12,9)
	bounds.size_flags_horizontal=SIZE_EXPAND_FILL
	bounds.size_flags_vertical=SIZE_EXPAND_FILL
	_copy=P.col(bounds,7,true)
	_service=P.button(stack,"",_serve,"chosen",_edition,14)
	_service.hide()
	add_child(_skyline)
	_skyline.z_index=2
	_skyline._window.visibility_changed.connect(_street_changed)
	visibility_changed.connect(_visibility)
	_page_to(0)


func _street_changed() -> void:
	_present_view()
	if _skyline._window.is_visible_in_tree():
		_skyline._view.grab_focus()
	elif _expand.is_visible_in_tree():
		_expand.grab_focus()


func _present_view() -> void:
	# Keep the region beside the enlarged street. A temporary change here
	# should never replace the player's preferred view after closing it.
	var expanded:=_skyline._window.visible
	var has_plate:=_photo.texture!=null
	_photo.visible=has_plate and (expanded or _atlas_selected)
	_swap.visible=has_plate and not expanded
	_swap.text="Street" if _atlas_selected else "Atlas"
	_frame.visible=has_plate or not expanded
	_skyline.thumbnail.visible=not expanded and not _photo.visible
	_expand.text="Reduce" if expanded else "Expand"
	_expand.tooltip_text="Close the enlarged street    [Esc]" if expanded else "Inspect the street at full size"
	_view.tooltip_text=_expand.tooltip_text
	_view.accessibility_name=_expand.text+" street view in "+_skyline.city


func _visibility() -> void:
	set_process(is_visible_in_tree())


func _locate() -> void:
	focus_requested.emit(current_region_id)


func _serve() -> void:
	if _state==null:return
	action.emit("station",current_region_id)


func _settings() -> Array:
	var opt:=GameState.settings
	return [opt.get("graphics_quality","high"),opt.get("street_detail","auto"),opt.get("reduced_motion"),opt.get("reduce_flashing"),opt.get("weather"),opt.get("daynight"),opt.get("high_contrast"),opt.get("bloom"),opt.get("bloom_strength")]


func _process(_delta:float) -> void:
	if is_visible_in_tree() and _state and _settings()!=_flags:refresh(_state)


func _panorama() -> void:
	_skyline.toggle_panorama()


func _swap_view() -> void:
	_atlas_selected=not _atlas_selected
	_present_view()


func _page_to(idx:int) -> void:
	_page=idx
	_trace.clear()
	_event_count=-1
	_sheet=""
	_scroll.scroll_vertical=0
	P.clear(_copy)
	for i in _tabs.size():
		P.action(_tabs[i],"chosen" if i==idx else "quiet",_edition,15)
	match idx:
		0:_people_page()
		1:_routes_page()
		3:
			_make_chart()
			P.text(_copy,"Inspect a day to compare active cases with the change in local output.","body",14,P.color("muted"),_edition,true)
	if _state and visible:refresh(_state)


func _people_page() -> void:
	_figures.clear()
	_numbers.clear()
	var top:=P.row(_copy,4,true)
	for title in ["Active","Lost","Recovered","Population"]:
		var cell:=P.col(top,1,true)
		_figures.append(P.text(cell,title,"strong",13,P.color("muted")))
		var value:=P.text(cell,"0","number",17,P.color("key") if title=="Active" else P.color("type"))
		value.clip_text=true
		value.mouse_filter=MOUSE_FILTER_PASS
		_numbers.append(value)
	_bar=Control.new()
	_bar.custom_minimum_size.y=5
	_bar.draw.connect(_distribution)
	_bar.mouse_filter=MOUSE_FILTER_PASS
	_copy.add_child(_bar)
	_compare=P.text(_copy,"","body",14,P.color("muted"),_edition,true)
	_government=P.text(_copy,"","strong",15,P.color("type"),_edition,true)
	_care=P.text(_copy,"","body",14,P.color("soft"),_edition,true)
	P.rule(_copy,P.color("line"))
	_economy=P.text(_copy,"","strong",14,P.color("type"),_edition,true)
	_economy.mouse_filter=MOUSE_FILTER_PASS
	_make_chart()
	_trend.visible=not _short


func _make_chart() -> void:
	_trend=Trend.new()
	_trend.size_flags_vertical=SIZE_EXPAND_FILL
	_copy.add_child(_trend)


func _distribution() -> void:
	if _ratios.is_empty():return
	var colours:=[P.color("key"),P.color("muted"),P.color("soft"),P.color("line")]
	var x:=0.
	for i in _ratios.size():
		var w:=minf(_bar.size.x-x,maxf(0.,_ratios[i])*_bar.size.x)
		if w>0.:_bar.draw_rect(Rect2(x,0.,w,_bar.size.y),colours[i])
		x+=w


func _people(site:Dictionary,r:Dictionary,pop:float,act:float,lost:float,rec:float,walk:float) -> void:
	var tracked:=float(r.get("confirmed_reports",act))
	var totals:=[act,lost,rec,pop]
	for i in totals.size():
		var count:=FormatUtil.format_exact_short(totals[i]) if i!=3 else FormatUtil.format_pop(pop)
		var l:Label=_numbers[i]
		l.text=count
		l.tooltip_text="%s    /    %s"%[_figures[i].text,FormatUtil.format_pct(totals[i]/pop)]
		var px:=18
		var f:=l.get_theme_font("font")
		while px>13 and f.get_string_size(count,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x>81.:px-=1
		l.add_theme_font_size_override("font_size",px)
	var free:=maxf(0.,pop-act-lost-rec)
	_ratios=[act/pop,lost/pop,rec/pop,free/pop]
	_bar.queue_redraw()
	_bar.tooltip_text="Active, dead, recovered and untouched    /    %s untouched"%FormatUtil.format_pop(free)
	var notes:Array[String]=[]
	if act>=1. and tracked<act*.9:notes.append(FormatUtil.format_exact_short(tracked)+" on record")
	if walk>=1.:notes.append(FormatUtil.format_exact_short(walk)+" of the dead walking")
	_compare.visible=not notes.is_empty()
	_compare.text="    /    ".join(notes)
	var stage:=int(r.govt_stage)
	var joined:=roundi(clampf(float(r.response_level),0.,1.)*100.)
	var status:=EraStyle.stage_name(stage).capitalize()
	var beds:=float(r.get("overflow",0.))
	var health:="Wards overwhelmed" if beds>=1. else ("Wards full" if beds>0. else "Beds available")
	if lost>=pop-.5:health="No survivors"
	_government.text="%s    /    %s"%[status,health]
	var response:="Response    %d%%"%joined
	var lab:="Serum" if _edition=="e1919" else "Cure"
	if _state.research_mobilized and lost/pop<.88 and stage<7:
		if float(r.get("research_output",0.))>.01:response+="    /    "+lab+" research"
		for rank in _state.research_top_contributors.size():
			var lab_record:Dictionary=_state.research_top_contributors[rank]
			if lab_record.region_id==current_region_id:
				response="%s lab #%d    /    %d%% of research    /    %d%% response"%[lab,rank+1,roundi(float(lab_record.share)*100.),joined]
				break
	_care.text=response
	var base:=float(site.get("gdp_usd",0.))
	var idx:=float(r.get("eco_idx",1.))
	_economy.text="Output    %s    /    %s from opening"%[FormatUtil.format_money(base*idx),FormatUtil.format_change(idx)]
	_economy.tooltip_text="Reference GDP    /    %s (%d)"%[FormatUtil.format_money(base),int(site.get("gdp_year",2024))]
	_trend.feed(_state,current_region_id,pop)


func _routes_page() -> void:
	_geo=P.text(_copy,"","body",15,P.color("muted"),_edition,true)
	var hubs:=P.row(_copy,5,true)
	_hub.clear()
	for idx in 3:
		var b:=P.button(hubs,"",_choose_group.bind(idx),"quiet",_edition,14)
		b.size_flags_horizontal=SIZE_EXPAND_FILL
		_hub.append(b)
	_route_count=P.text(_copy,"","mono",13,P.color("soft"),_edition,true)
	_routes=P.col(_copy,4,true)


func _choose_group(idx:int) -> void:
	_part=idx
	_trace.clear()
	refresh(_state)


func _access(site:Dictionary,r:Dictionary) -> void:
	var score:=roundi(float(site.infrastructure)*100.)
	var tiers:=EraStyle.get_a("tiers",["Wealthy","Balanced","Developing"])
	var thresholds:=EraStyle.get_a("tier_cut",[72,42])
	var tier:=str(tiers[0 if score>=int(thresholds[0]) else (1 if score>=int(thresholds[1]) else 2)])
	var group:Dictionary=sim_data.bloc_of.get(current_region_id,{})
	var tags:=[str(site.continent),FormatUtil.climate_label(site.climate),tier]
	if site.is_island:tags.append("Island")
	if group.has("name"):tags.append(group.name)
	_geo.text="    /    ".join(tags)
	if site.has("member_names"):_geo.text+="\n"+", ".join(site.member_names)
	var modes:=["land","sea","air"]
	var titles:=["Land","By sea","By air"]
	var exists:=[not site.land_links.is_empty(),site.has_sea_hub,site.has_air_hub and bool(sim_data.era.get("flights",true))]
	if not exists[_part]:_part=maxi(0,exists.find(true))
	var active:=bool(r[modes[_part]+"_open"])
	var links:Array=site.get(modes[_part]+"_links",[]) if exists[_part] else []
	var flags:=[current_region_id,_part,active]
	for id in links:
		if _state.regions.has(id):flags.append(_state.regions[id][modes[_part]+"_open"])
	if _trace==flags:return
	_trace=flags
	for i in 3:
		var b:=_hub[i]
		b.visible=i!=2 or bool(sim_data.era.get("flights",true))
		b.disabled=not exists[i]
		b.text=titles[i]+"    "+("—" if b.disabled else ("Open" if r[modes[i]+"_open"] else "Shut"))
		b.tooltip_text="No listed connection" if b.disabled else "Browse "+titles[i].to_lower()+" connections"
		P.action(b,"chosen" if i==_part else "quiet",_edition,14)
	P.clear(_routes)
	_route_count.text="LISTED CONNECTIONS    /    %d"%links.size()
	if links.is_empty():
		P.text(_routes,"No listed through route here.","body",15,P.color("muted"),_edition,true)
	for id in links:
		if not _state.regions.has(id):continue
		var open:=active and bool(_state.regions[id][modes[_part]+"_open"])
		var label:=str(sim_data.region_by_id[id].name)
		var link:=P.button(_routes,label+"    /    "+("Open" if open else "Closed"),focus_requested.emit.bind(id),"quiet",_edition,15)
		link.alignment=HORIZONTAL_ALIGNMENT_LEFT
		link.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		link.tooltip_text="Pause and locate "+label



func _reports() -> void:
	var count:int=_state.record.get("events",_state.event_log).size()
	var desk:Dictionary=_state.flavor.get("airwaves",{}).get("desks",{}).get(current_region_id,{})
	var level:=int(desk.get("level",-1))
	if _sheet==current_region_id and _event_count==count and _reception==level:return
	_reception=level
	_sheet=current_region_id
	_event_count=count
	var placed:=_scroll.scroll_vertical
	var reports:=Record.reports(_state,{"region_id":current_region_id,"through_tick":_state.tick})
	reports.reverse()
	P.clear(_copy)
	if level>=0:
		var place:=str(desk.city).to_upper()
		var stamp:=_state.get_date_string(sim_data.balance,int(desk.since)/6)
		P.text(_copy,place+"   /   "+SimEngine.RegionalPress.caption(_edition,level),"label",14,P.color("soft"),_edition,true)
		P.text(_copy,"Since "+stamp,"body",15,P.color("muted"),_edition,true)
		P.rule(_copy,P.color("line"))
	var limit:=0
	for row in reports:
		if row.get("region_id","")!=current_region_id:continue
		var line:=str(row.get("text","")).strip_edges()
		var head:=str(row.get("title","")).strip_edges()
		if line.is_empty() and head.is_empty():continue
		var time:=int(row.get("published_tick",row.get("tick",0)))
		var date:=_state.get_date_string(sim_data.balance,maxi(0,time/6))
		var kicker:=date+"    /    "+head.to_upper() if head!="" else date
		var b:=P.button(_copy,kicker,action.emit.bind("edition",row),"link",_edition,14)
		b.alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		b.tooltip_text="Read in the bulletin archive"
		if line!="" and line!=head:P.text(_copy,line,"body",15,P.color("type"),_edition,true)
		P.rule(_copy,P.color("line"))
		limit+=1
		if limit==12:break
	if limit==0:
		P.text(_copy,"No public report has been filed from this country.","body",16,P.color("muted"),_edition,true)
	P.button(_copy,GameState.map_hints("All bulletins    [{B}]"),action.emit.bind("bulletin",null),"quiet",_edition)
	_scroll.set_deferred("scroll_vertical",placed)


func _portrait(r:Dictionary,act:float,dead:float,rec:float) -> void:
	if _plate_id!=current_region_id:
		_plate_id=current_region_id
		var path:=sim_data.portrait_path(current_region_id)
		_photo.texture=load(path) if path!="" else null
		_present_view()
		var mask:=sim_data.portrait_path(current_region_id,"_lights.png")
		_plate.set_shader_parameter("lights_tex",load(mask) if mask!="" else null)
		_plate.set_shader_parameter("has_mask",1. if mask!="" else 0.)
	_plate.set_shader_parameter("infected",clampf(log(1.+act*300.)/log(301.),0.,1.) if r.active>=1. else 0.)
	_plate.set_shader_parameter("dead",dead)
	_plate.set_shader_parameter("cured",rec)
	_plate.set_shader_parameter("anarchy",1. if int(r.govt_stage)>=7 else 0.)
	var still:=bool(GameState.settings.get("reduced_motion",false)) or bool(GameState.settings.get("reduce_flashing",false))
	_plate.set_shader_parameter("motion",0. if still else 1.)
	_plate.set_shader_parameter("old_world",float(sim_data.era.get("old_world",0.)))


func show_region(rid:String,st:SimState) -> void:
	if rid.is_empty() or not st.regions.has(rid) or not sim_data.region_by_id.has(rid):
		hide()
		return
	if current_region_id!=rid:
		_scroll.scroll_vertical=0
		_trace.clear()
		_sheet=""
	current_region_id=rid
	if not visible:
		show()
		if not GameState.settings.get("reduced_motion",false):
			modulate.a=.15
			create_tween().tween_property(self,"modulate:a",1.,.14)
	refresh(st)


func refresh(st:SimState) -> void:
	if not visible or st==null or not st.regions.has(current_region_id):return
	_state=st
	_flags=_settings()
	var site:Dictionary=sim_data.region_by_id[current_region_id]
	var r:Dictionary=st.regions[current_region_id]
	var pop:=maxf(1.,r.pop)
	var act:=float(r.active)
	var walk:=float(r.get("risen",0.))
	var lost:=float(r.collapsed)+walk
	var rec:=float(r.recovered)
	var saved:=rec/pop if st.research_deployed else 0.
	_skyline.update_view(sim_data,st,current_region_id,lost/pop,act/pop,saved,walk/pop)
	_portrait(r,act/pop,lost/pop,saved)
	var c:=_skyline.street_summary()
	var area:=str(site.name)
	_title.text=area
	var px:=24
	var f:=_title.get_theme_font("font")
	while px>13 and f.get_string_size(area,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x>278.:px-=1
	_title.add_theme_font_size_override("font_size",px)
	var city:=str(c.get("city",area))
	var status:="No active cases"
	if lost/pop>.5:status="Fallen"
	elif st.research_deployed and rec>act and rec>=1.:status="Recovering"
	elif act>=1.:status="Outbreak"
	_city.text=city+"   /   "+status
	_city.tooltip_text=_city.text+"   /   "+str(c.get("district",""))
	var current:=float(c.get("grid",1.))
	var power:="Blackout" if current<.124 else ("Power cuts" if current<.75 else ("Lamplight" if _edition=="e1919" else "Grid online"))
	if c.get("vacant",false):power="Empty streets"
	_status.text="  /  ".join([str(c.get("season","")).capitalize(),str(c.get("weather","")).capitalize(),str(c.get("light","")).capitalize(),power])
	var post:Dictionary=c.get("station",{})
	_service.visible=Civic.enabled(st) and post.has("service")
	if _service.visible:
		_service.text=str(post.service)+"    /    "+("Open" if post.get("open",false) else "Closed")+"    /    "+("On air" if post.get("on_air",false) else "Off air")
		_service.tooltip_text="Inspect service routes    /    "+_service.text
		_service.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	match _page:
		0:_people(site,r,pop,act,lost,rec,walk)
		1:_access(site,r)
		2:_reports()
		3:_trend.feed(st,current_region_id,pop)


func fit_height(avail:float) -> void:
	if not is_instance_valid(_frame):return
	_short=avail<650.
	_tabs[3].visible=_short
	if _page==3 and not _short:_page_to(0)
	if _page==0:_trend.visible=not _short
	_frame.custom_minimum_size.y=clampf(roundf(avail*(.292 if _short else .278)),112.,216.)
	_copy.add_theme_constant_override("separation",5 if _short else 8)

