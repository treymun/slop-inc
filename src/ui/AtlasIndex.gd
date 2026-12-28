extends Control

## The opening atlas and the in-play gazetteer share search, place aliases
## and keyboard navigation. A preview never starts or modifies a campaign.
const P:=preload("res://src/ui/Print.gd")
const Civic:=preload("res://src/sim/CivicOffice.gd")
const Street:=preload("res://src/ui/CityWindow.gd")
signal selected(rid:String,centre:bool)
signal accept(rid:String)
signal closed
var current:=""
var saved:=""
var origin:=false
var state:SimState
var data:SimData
var panel:PanelContainer
var search:LineEdit
var confirm:Button
var choose:Button
var back:Button
var results:VBoxContainer
var wheel:ScrollContainer
var _tabs:OptionButton
var _order:OptionButton
var _rows:=[]
var _buttons:={}
var _views:={}
var _matched:=[]
var _city:Street
var _name:Label
var _where:Label
var _primary:Label
var _links:Label
var _context:Label
var _count:Label
var _badge:Label
var _era:String
var _title:Label
var _help:Label
var _shadow:SimState
var _preview:PanelContainer
var _limited:=false
var _group:Label
var _quick:HBoxContainer
var _armed:=false
var _wait:=0.
var _stamp:=""
const REGIONS:=["All places","Europe","Asia","Oceania","Africa","Americas","Islands","District services"]


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter=MOUSE_FILTER_IGNORE if origin else MOUSE_FILTER_STOP
	data=SimData.get_shared()
	_era=data.era_id
	_shadow=SimState.new()
	_shadow.era_id=_era
	_shadow.start_year=data.era_start_year(_era)
	if not origin:
		var shade:=ColorRect.new()
		shade.mouse_filter=MOUSE_FILTER_IGNORE
		shade.color=Color(.01,.02,.02,.35)
		add_child(shade)
		shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_prepare()
	panel=P.panel(self,P.color("stock"),19,15)
	panel.set_anchors_and_offsets_preset(PRESET_RIGHT_WIDE)
	panel.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	panel.minimum_size_changed.connect(_frame,CONNECT_DEFERRED)
	panel.add_theme_stylebox_override("panel",_framing())
	var c:=P.col(panel,9,true)
	var top:=P.row(c,4)
	_primary=P.text(top,"","label",13,P.color("soft"),_era,true)
	back=P.button(top,"Back" if origin else "Close   ·   Esc",_exit,"link",_era,14)
	_title=P.text(c,"Where does it begin?" if origin else "Find a place","title",28,P.color("type"),_era)
	_help=P.text(c,"Choose a country here or on the map." if origin else "Select a place to see its streets and local figures.","body",16,P.color("muted"),_era,true)
	_preview=P.panel(c,P.color("ground"))
	_city=Street.new()
	_preview.add_child(_city)
	_city.add_child(_city.thumbnail)
	_city.thumbnail.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var place:=P.row(c,5)
	_name=P.text(place,"","head",23,P.color("type"),_era,true)
	_badge=P.text(place,"","number",16,P.color("soft"),_era)
	_where=P.text(c,"","body",16,P.color("soft"),_era,true)
	_links=P.text(c,"","body",15,P.color("muted"),_era,true)
	_context=P.text(c,"","strong",15,P.CALLOUT,_era,true)
	confirm=P.button(c,"",_go,"main",_era,17)
	confirm.custom_minimum_size.y=44
	confirm.tooltip_text="Ctrl + Enter   Start in the selected country" if origin else "Ctrl + Enter   Open the selected place"
	confirm.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	_quick=P.row(c,6)
	for entry in [["deu","Berlin"],["grl","Greenland"],["egy","Egypt"]]:
		if data.region_by_id.has(entry[0]):
			var btn:=P.button(_quick,entry[1],_focus.bind(entry[0]),"quiet",_era,14)
			btn.size_flags_horizontal=SIZE_EXPAND_FILL
	choose=P.button(_quick,"Random",_random,"quiet",_era,14)
	choose.size_flags_horizontal=SIZE_EXPAND_FILL
	choose.tooltip_text="Choose a different place from the current list. This never starts play."
	P.rule(c,P.color("line"))
	search=LineEdit.new()
	search.placeholder_text="Country, city or district"
	search.clear_button_enabled=true
	search.custom_minimum_size.y=35
	c.add_child(search)
	search.text_changed.connect(func(_s):_filter())
	search.text_submitted.connect(_submit)
	var opts:=P.row(c,6)
	_tabs=OptionButton.new()
	_tabs.size_flags_horizontal=SIZE_EXPAND_FILL
	for i in REGIONS.size():
		if i==7 and (origin or not state or not Civic.enabled(state)):continue
		_tabs.add_item(REGIONS[i])
	_tabs.item_selected.connect(func(_i):_filter())
	opts.add_child(_tabs)
	_order=OptionButton.new()
	for item in ["A to Z","Population","Connections"]:_order.add_item(item)
	_order.item_selected.connect(func(_i):_filter())
	opts.add_child(_order)
	_count=P.text(opts,"","number",13,P.color("soft"))
	wheel=ScrollContainer.new()
	wheel.size_flags_vertical=SIZE_EXPAND_FILL
	wheel.follow_focus=true
	wheel.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	c.add_child(wheel)
	results=P.col(wheel,2,true)
	resized.connect(_fit)
	_fit()
	_filter()
	if not data.region_by_id.has(current):current="egy" if data.region_by_id.has("egy") else data.regions[0].id
	pick(current,false)
	if not origin:search.grab_focus.call_deferred()
	else:confirm.grab_focus.call_deferred()
	ThemeFactory.pop_in(panel,.18)
	_armed=true


func _framing() -> StyleBoxFlat:
	var style:=P.style(P.color("stock"),20,13,P.color("line"),1)
	style.border_width_top=3
	style.shadow_size=18
	style.shadow_color=Color(0,0,0,.56)
	return style


func _prepare() -> void:
	for row in data.regions:
		var site:=Civic.place(state,row.id) if state else {}
		var city:=str(site.get("city",SimFlavor.place(data,row.id)[0]))
		var address:=Street.locality(data,row.id)
		var district:=str(address.get("district",""))
		var field:=_plain(" ".join([row.name,city,district,row.id,row.continent,site.get("holder",""),site.get("service",""),address.get("city","")]))
		_views[row.id]={"city":city,"site":site,"district":district,"country":row.name}
		_rows.append({"id":row.id,"name":row.name,"index":field,"city":city,"continent":str(row.continent).to_lower(),"island":row.is_island,"site":not site.is_empty(),"pop":row.synthetic_pop,"routes":row.land_links.size()+int(row.has_air_hub)*3+int(row.has_sea_hub)*2})
		_shadow.regions[row.id]={"pop":row.synthetic_pop,"land_open":not row.land_links.is_empty(),"air_open":row.has_air_hub,"sea_open":row.has_sea_hub}


static func _plain(s:String) -> String:
	var txt:=s.to_lower().strip_edges()
	for group in ["aáàãäåâă","iíìïî","oóòôöøõ","uúùüû","sśš","zźž","cçćč","eëéèêę","nñń","lł","dđ","yý"]:
		for i in range(1,group.length()):txt=txt.replace(group[i],group[0])
	return txt.replace("’","'").replace("-"," ")


func _matches(row:Dictionary,query:String) -> bool:
	if query!="" and not row.index.contains(query):return false
	var code:=_tabs.selected
	if code==0:return true
	if code==6:return row.island
	if code==7:return row.site
	if code==5:return row.continent.contains("america")
	return row.continent.contains(str(REGIONS[code]).to_lower())


func _filter() -> void:
	var query:=_plain(search.text)
	var sort_idx:=_order.selected
	_matched=_rows.filter(func(row):return _matches(row,query))
	_matched.sort_custom(func(a,b):
		if query!="":
			var start:bool=str(a.name).to_lower().begins_with(query)
			if start!=str(b.name).to_lower().begins_with(query):return start
		if sort_idx==1 and a.pop!=b.pop:return a.pop>b.pop
		if sort_idx==2 and a.routes!=b.routes:return a.routes>b.routes
		return str(a.name).naturalnocasecmp_to(str(b.name))<0)
	_count.text=str(_matched.size())
	choose.disabled=_matched.is_empty()
	if _buttons.is_empty():
		for rec in _rows:
			var b:=P.button(results,"",_focus.bind(str(rec.id)),"link",_era,14)
			b.alignment=HORIZONTAL_ALIGNMENT_LEFT
			b.clip_text=true
			b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			b.custom_minimum_size.y=34
			_buttons[rec.id]=b
		_group=P.text(results,"Nothing matches. Try another place or region.","body",16,P.color("muted"),_era,true)
	for b in _buttons.values():b.hide()
	for i in _matched.size():
		var item:Dictionary=_matched[i]
		var extra:=str(item.city)
		if sort_idx==1:extra=FormatUtil.format_pop(item.pop)
		if sort_idx==2:extra="Many links" if item.routes>=7 else ("Several links" if item.routes>=4 else "Few links")
		var b:Button=_buttons[item.id]
		b.text=str(item.name)+"    /    "+extra
		b.tooltip_text=b.text
		b.show()
		results.move_child(b,i)
	_group.visible=_matched.is_empty()
	wheel.scroll_vertical=0


func _fit() -> void:
	_limited=size.y<795.
	var short:=size.y<732.
	_frame()
	_city.custom_minimum_size.y=107 if short else (137 if _limited else clampf(size.y*.205,155.,261.))
	_quick.visible=origin and not short
	_help.visible=not _limited
	_title.add_theme_font_size_override("font_size",24 if short else 29)
	_name.add_theme_font_size_override("font_size",20 if _limited else 25)
	_primary.text=("FIRST REPORT" if origin else "ATLAS")+"     /     "+str(data.era_start_year(_era) if origin or state==null else state.date_parts(data.balance).year)
	_city.show_thumbnail(true)
	_frame()


# A wrapped heading can report its unwrapped height while the columns
# are first being laid out. Retain the margins as the label settles.
func _frame() -> void:
	if not is_instance_valid(panel) or not is_inside_tree():return
	var gap:=10. if _limited else 18.
	var width:=minf(507.,maxf(423.,size.x*.3))
	panel.offset_left=-gap-width
	panel.offset_right=-gap
	panel.offset_top=gap
	panel.offset_bottom=-gap


func _submit(_q:String) -> void:
	if not _matched.is_empty():
		_focus(_matched[0].id)
		confirm.grab_focus.call_deferred()


func _random() -> void:
	if _matched.is_empty():return
	var index:=randi_range(0,_matched.size()-1)
	if _matched[index].id==current:index=(index+1)%_matched.size()
	_focus(_matched[index].id)


func _focus(id:String) -> void:
	pick(id,true)


func pick(id:String,centre:bool=false) -> void:
	if not _views.has(id):return
	if _buttons.has(current):P.action(_buttons[current],"link",_era,14)
	current=id
	var b:Button=_buttons[current]
	P.action(b,"chosen",_era,14)
	if b.visible:
		wheel.ensure_control_visible.call_deferred(b)
	var def:Dictionary=data.region_by_id[id]
	var view:Dictionary=_views[id]
	var links:int=def.land_links.size() if def.land_links is Array else 0
	var ways:=[]
	if def.has_air_hub:ways.append(EraStyle.get_s("hub_air","airport").capitalize())
	if def.has_sea_hub:ways.append(EraStyle.get_s("hub_sea","seaport").capitalize())
	if links>0:
		var kind:="crossing" if def.is_island else "border"
		ways.append("%d %s%s"%[links,kind,"s" if links!=1 else ""])
	_name.text=def.name
	_badge.text=FormatUtil.format_pop(def.synthetic_pop)
	_where.text=view.city+"    /    "+str(def.continent)+"    /    "+FormatUtil.climate_label(def.climate)
	_links.text="    ·    ".join(ways) if not ways.is_empty() else "No listed through service"
	var density:=links+3*int(def.has_air_hub)+2*int(def.has_sea_hub)
	if origin:
		_context.text="Many connections" if density>=7 else ("Several connections" if density>=4 else "Isolated start")
		if GameState.pending_campaign_config.get("is_tutorial",false):_context.text="Tutorial    /    A guide will follow you into play."
	else:
		var place:Dictionary=view.site
		_context.text=str(place.get("service",view.district))
		if not place.is_empty():_context.text+="    /    "+str(place.holder)
	confirm.text=("Start in " if origin else "Inspect ")+str(def.name)
	_stamp=id
	_wait=.09 if _armed else 0.
	set_process(true)
	if _armed:AudioManager.play_sfx("ui_click")
	selected.emit(id,centre)


func _process(delta:float) -> void:
	_wait-=delta
	if _wait>0:return
	set_process(false)
	var st:=state if state!=null else _shadow
	var r:Dictionary=st.regions[_stamp]
	var pop:=maxf(1.,float(r.pop))
	var risen:=float(r.get("risen",0))/pop
	_city.update_view(data,st,_stamp,float(r.get("collapsed",0))/pop+risen,float(r.get("active",0))/pop,float(r.get("recovered",0))/pop,risen)
	if _era=="e1919" or GameState.settings.get("reduced_motion",false):_city.set_still(_views[_stamp].site)


func _go() -> void:
	if not _armed:return
	_armed=false
	accept.emit(current)


func _exit() -> void:
	if not _armed:return
	_armed=false
	closed.emit()


func _gui_input(event:InputEvent) -> void:
	if not origin and event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT and not panel.get_global_rect().has_point(get_global_mouse_position()):
		accept_event()
		_exit()


func _input(event:InputEvent) -> void:
	if not is_visible_in_tree() or not _armed or GameState._fading:return
	if event is InputEventKey and event.pressed and not event.echo and event.ctrl_pressed and event.keycode in [KEY_ENTER,KEY_KP_ENTER]:
		if search.has_focus() and not search.text.is_empty():
			if _matched.is_empty():return
			if _matched.size()>1 or _matched[0].id!=current:
				get_viewport().set_input_as_handled()
				_submit(search.text)
				return
		get_viewport().set_input_as_handled()
		_go()
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if search.has_focus() and search.text!="":
			search.clear()
			_filter()
		else:_exit()
	elif event is InputEventKey and event.pressed and event.keycode==KEY_F and event.ctrl_pressed:
		search.grab_focus()
		search.select_all()
		get_viewport().set_input_as_handled()

