extends Control

## A mounted switchboard. Record time, cost and availability only change
## when bound. Pointer motion should never need to run the simulation.
signal node_selected(node_id:String)
signal node_hovered(node_id:String)
signal node_double_clicked(node_id:String)
const P:=preload("res://src/ui/Print.gd")
const Plan:=preload("res://src/ui/PlatePlan.gd")
const Copy:=preload("res://src/ui/TraitCopy.gd")
const CLOTH:=preload("res://assets/shaders/pinboard.gdshader")
var engine:SimEngine
var category:=""
var visible_nodes:Array=[]
var total_cat_count:=0
var selected_id:=""
var hovered_id:=""
var _all_nodes:Array=[]
var _icons:={}
var _positions:={}
var _contacts:={}
var _paths:=[]
var _route:={}
var _view:Control
var _icons_view:Control
var _lamp:ShaderMaterial
var _look:Tween
var _sight:=Vector2.ZERO
var _paper:bool
var _cable:bool
var _high:bool
var _unit:=22.
var _bounds:=Vector2.ZERO
var _title_font:Font
var _num:Font
var _size:=14
var _price:=13
var _foreground:Color
var _stock:Color
var _tone:Color
var _muted:Color
var _evidence:Color
var _focus:Color
var _quiet:bool
var _age:=0.
var _travel:=1.
var _burst:=""
var _new:={}
var _turn:=1.


func _ready() -> void:
	_paper=ThemeFactory._skin()=="e1919"
	_cable=ThemeFactory._skin()=="e2019"
	_high=ThemeFactory._high_contrast()
	_quiet=GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false)
	_title_font=P.font("strong")
	_num=P.font("number")
	_stock=P.color("paper") if _paper else P.color("ground").lerp(P.color("stock"),.59)
	_foreground=P.color("ink" if _paper else "type")
	_muted=_foreground.lerp(_stock,.2 if _high else .29)
	_evidence=Color("693a77") if _paper else Color("dfbdf5")
	_focus=P.color("mark" if _paper else "type")
	clip_contents=true
	focus_mode=FOCUS_CLICK
	mouse_filter=MOUSE_FILTER_STOP
	var board:=ColorRect.new()
	board.mouse_filter=MOUSE_FILTER_IGNORE
	_lamp=ShaderMaterial.new()
	_lamp.shader=CLOTH
	_lamp.set_shader_parameter("panel",_stock)
	_lamp.set_shader_parameter("ruling",_foreground)
	_lamp.set_shader_parameter("edition",1 if _paper else (2 if _cable else 0))
	_lamp.set_shader_parameter("amount",.31 if _high else (.45 if _paper else .76))
	board.material=_lamp
	add_child(board)
	board.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_view=Control.new()
	_view.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(_view)
	_view.draw.connect(_draw_field)
	_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_icons_view=Control.new()
	_icons_view.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(_icons_view)
	_icons_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var ink:=ShaderMaterial.new()
	ink.shader=preload("res://assets/shaders/contact_marks.gdshader")
	_icons_view.material=ink
	_icons_view.draw.connect(_draw_icons)
	resized.connect(_place)
	mouse_exited.connect(_hover.bind(""))
	visibility_changed.connect(_idle)
	set_process(false)


func _idle() -> void:
	if not is_visible_in_tree():
		_hover("")
		set_process(false)
		_burst=""
		_new.clear()
		_travel=1.
		_turn=1.


func _icon(id:String) -> Texture2D:
	if not _icons.has(id):
		var ref:="res://assets/icons/node_%s.png"%id
		_icons[id]=load(ref) if ResourceLoader.exists(ref) else load("res://assets/icons/node_dna.png")
	return _icons[id]


func bind(sim:SimEngine,cat:String,shown:Array,count:int,chosen:String) -> void:
	var fresh:=category!=cat or engine!=sim
	engine=sim
	category=cat
	_tone=Copy.tone(cat,_paper)
	visible_nodes=shown
	total_cat_count=count
	selected_id=chosen
	_contacts.clear()
	_paths.clear()
	_all_nodes=engine.data.get_nodes_for_archetype(cat,engine.state.archetype_id)
	if fresh:
		hovered_id=""
		_new.clear()
		_burst=""
		_travel=1.
	var on:Dictionary=engine.state.owned_upgrades
	for n in shown:
		var taken:bool=on.has(n.id)
		var signed:bool=taken and on[n.id].get("origin","")=="mutated"
		var cost:int=engine.get_node_cost(n.id)
		_contacts[n.id]={"hidden":false,"owned":taken,"free":not taken and cost<=engine.state.mp,"cost":cost,"auto":signed,"picture":_icon(str(n.get("icon","dna")))}
	for n in _all_nodes:
		for parent in n.get("prereqs",[]):
			if not _contacts.get(parent,{}).get("hidden",true) or not _contacts.get(n.id,{}).get("hidden",true):
				_paths.append([parent,n.id])
				if not _contacts.has(n.id):_contacts[n.id]={"hidden":true}
	for pair in _paths:
		if not _contacts.has(pair[0]):_contacts[pair[0]]={"hidden":true}
	if _contacts.get(hovered_id,{}).get("hidden",true):hovered_id=""
	var order:=["transmission","symptoms","abilities","undeath"]
	var remaining:=1.-shown.size()/float(maxi(count,1))
	if fresh:
		_lamp.set_shader_parameter("engraving",1+order.find(category))
		_lamp.set_shader_parameter("wash",_foreground.lerp(_tone,.36 if _paper else .50))
		if category=="transmission":
			var chart:="res://assets/map/"+("era_1919/" if _paper else "")+"boundaries.res"
			_lamp.set_shader_parameter("coast",load(chart))
			var uv:Array=sim.data.region_by_id.get(engine.state.starting_region_id,{}).get("uv_center",[.5,.424])
			_lamp.set_shader_parameter("origin",Vector2(TAU*(uv[0]-.5),deg_to_rad(82.5-uv[1]*139.)*.74))
	var depth:=.062+remaining*(.407 if _paper else .36)
	_lamp.set_shader_parameter("print_level",depth*(.23 if _high else 1.))
	select(chosen,fresh)
	_place()


func _rotate(pos:Vector2) -> void:
	_sight=pos
	_lamp.set_shader_parameter("sight",pos)


func select(id:String,fresh:=false) -> void:
	selected_id=id
	if engine and engine.data.upgrade_by_id.has(id):
		var item:Dictionary=engine.data.upgrade_by_id[id]
		var target:=Plan.point(item)/Vector2(3.,2.5)-Vector2.ONE
		if _look:_look.kill()
		if fresh or _quiet or not is_visible_in_tree() or _sight.is_equal_approx(target):
			_rotate(target)
		else:
			_look=create_tween()
			_look.tween_method(_rotate,_sight,target,.28).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		accessibility_name=str(item.name)+(", evolved" if engine.state.owned_upgrades.has(id) else ", %d DNA"%engine.get_node_cost(id))
	_view.queue_redraw()
	_icons_view.queue_redraw()


func _place() -> void:
	if not is_instance_valid(_view):return
	_lamp.set_shader_parameter("span",size)
	_positions.clear()
	_unit=clampf(floorf(minf(size.y/22.4,size.x/38.)),15.,36.)
	var unit:=_unit
	_size=clampi(int(size.x/64.),13,17)
	_price=clampi(int(size.x/71.),12,16)
	var left:=maxf(unit*2.12,56.)
	var right:=maxf(unit*2.35,56.)
	var top:=unit*1.63+4.
	var bottom:=unit*1.48+_size+15.
	_bounds=Vector2(left+right,top+bottom)
	var stride:=(size-_bounds)/Vector2(6.,5.)
	for n in _all_nodes:
		var xy:=Plan.point(n)
		_positions[n.id]=(Vector2(left,top)+stride*xy).round()
	_route.clear()
	for pair in _paths:
		if not _positions.has(pair[0]) or not _positions.has(pair[1]):continue
		var key:String=pair[0]+"/"+pair[1]
		var route:=PackedVector2Array([_positions[pair[0]]])
		for via:Vector2 in Plan.BRIDGES.get(key,[]):
			route.append((Vector2(left,top)+stride*via).round())
		route.append(_positions[pair[1]])
		_route[key]=route
	_view.queue_redraw()
	_icons_view.queue_redraw()


func _node_pos(n:Dictionary) -> Vector2:
	return _positions.get(n.id,Vector2.ZERO)


func cell(n:Dictionary) -> Rect2:
	var k:=_node_pos(n)
	var w:=minf(maxf(45.,_unit*2.04),(size.x-_bounds.x)/12.)
	return Rect2(k-Vector2(w,_unit+5.),Vector2(2.*w,_unit*2.+_size+15.))


func _pick_node(pos:Vector2) -> String:
	var t:=""
	var best:=INF
	for n in visible_nodes:
		if not cell(n).has_point(pos):continue
		var dist:=_node_pos(n).distance_to(pos)
		if dist<best:
			t=n.id
			best=dist
	return t


func neighbor(direction:Vector2) -> String:
	if visible_nodes.is_empty():return ""
	if not _positions.has(selected_id):return str(visible_nodes.front().id)
	var origin:Vector2=_positions[selected_id]
	var best:=INF
	var key:=""
	for n in visible_nodes:
		var arrow:=_node_pos(n)-origin
		var advance:=arrow.dot(direction)
		if advance<5.:continue
		var d:=arrow.length()+absf(arrow.cross(direction))*2.4
		if d<best:
			best=d
			key=n.id
	return key


func _hover(id:String) -> void:
	if id==hovered_id:return
	hovered_id=id
	mouse_default_cursor_shape=CURSOR_POINTING_HAND if id!="" else CURSOR_ARROW
	node_hovered.emit(id)
	_view.queue_redraw()
	_icons_view.queue_redraw()


func _gui_input(e:InputEvent) -> void:
	if e is InputEventMouseMotion:
		_hover(_pick_node(e.position))
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT and e.pressed:
		var hit:=_pick_node(e.position)
		if hit!="":
			accept_event()
			if hit==selected_id and e.double_click:node_double_clicked.emit(hit)
			else:node_selected.emit(hit)


func trigger_purchase_burst(id:String,from_corner:=Vector2.ZERO) -> void:
	if _quiet or not is_visible_in_tree():return
	_burst=id
	_travel=.0 if from_corner!=Vector2.ZERO else .14
	set_process(true)


func trigger_reveal_pop(id:String) -> void:
	if _quiet or not is_visible_in_tree():return
	_new[id]=0.
	set_process(true)


func cascade_in() -> void:
	if _quiet or not is_visible_in_tree():return
	_turn=.0
	set_process(true)


func _process(delta:float) -> void:
	_age+=delta
	_travel+=delta
	_turn+=delta
	if _travel>.73:_burst=""
	for k in _new.keys():
		_new[k]+=delta
		if _new[k]>.65:_new.erase(k)
	_view.queue_redraw()
	_icons_view.queue_redraw()
	if _burst=="" and _new.is_empty() and _turn>.34:set_process(false)


func _direct(id:String) -> bool:
	return id==selected_id or id==hovered_id


func _draw_field() -> void:
	if size.x<200. or size.y<120.:return
	_registration()
	for hot in [false,true]:
		for pair in _paths:
			if hot!=(_direct(pair[0]) or _direct(pair[1])):continue
			var key:String=pair[0]+"/"+pair[1]
			if _route.has(key):_wire(pair[0],pair[1],_route[key])
	for n in _all_nodes:
		if _direct(n.id):continue
		_pin(n)
	if selected_id!="" and _positions.has(selected_id):_pin(engine.data.upgrade_by_id[selected_id])
	if hovered_id!="" and hovered_id!=selected_id and _positions.has(hovered_id):_pin(engine.data.upgrade_by_id[hovered_id])


func _registration() -> void:
	var line:=Color(_foreground,.29)
	if _paper:
		_view.draw_rect(Rect2(Vector2(7.,7.),size-Vector2(14.,14.)),line,false,1.)
	for point in [Vector2(.0,.0),Vector2(.0,1.),Vector2(1.,.0),Vector2(1.,1.)]:
		var sign:Vector2=Vector2.ONE-2.*point
		var corner:Vector2=size*point+Vector2(11.,11.)*sign
		if _paper:
			_view.draw_circle(corner+sign*3.,3.67,Color(_foreground,.61))
		elif _cable:
			_view.draw_line(corner,corner+Vector2(16.*sign.x,0.),line,2.)
			_view.draw_line(corner,corner+Vector2(0.,16.*sign.y),line,2.)
		else:
			_view.draw_arc(corner,4.65,.0,TAU,18,line,1.,true)
			_view.draw_line(corner-Vector2(2.5,1.5),corner+Vector2(2.5,1.5),line,1.3,true)


func _wire(left:String,right:String,path:PackedVector2Array) -> void:
	var a:=path[-2]
	var b:=path[-1]
	var dir:Vector2=a.direction_to(b)
	var source:Dictionary=_contacts.get(left,{})
	var target:Dictionary=_contacts.get(right,{})
	var live:bool=source.get("owned",false)
	var hot:=_direct(left) or _direct(right)
	var hidden:bool=not live and (source.get("hidden",false) or target.get("hidden",false))
	# Completed boards have very little negative space. The chosen
	# connection must survive crossings in the monochrome edition too.
	var dense:=visible_nodes.size()>16
	var focus:=hot and (left==selected_id or right==selected_id)
	var quiet:=.47 if dense and _high else (.4 if dense else .61)
	var col:=Color(_tone,1. if hot else quiet) if live else Color(_foreground,.8 if hot else .32)
	var width:=2.3 if live else 1.16
	if _high:width+=.65
	if focus and dense:
		col=_foreground
		width+=1.28
	elif hot:width+=.63
	if not hidden:
		_view.draw_polyline(path,Color(_stock,.9),width+4.,true)
		_view.draw_polyline(path,col,width,true)
	else:
		for k in range(1,path.size()):
			_view.draw_dashed_line(path[k-1],path[k],col,width,5.,true,true)
	if b.distance_to(a)>2.39*_unit and (hot or live):
		var side:=Vector2(-dir.y,dir.x)
		var mid:=b-dir*minf(maxf(_unit*1.69,27.),a.distance_to(b)*.51)
		if focus and dense:
			var tip:=mid+dir*6.
			var base:=mid-dir*7.
			var arrow:=PackedVector2Array([base-side*7.,tip,base+side*7.])
			_view.draw_colored_polygon(arrow,_stock)
			_view.draw_polyline(PackedVector2Array([arrow[0],arrow[1],arrow[2],arrow[0]]),_stock,2.6,true)
			_view.draw_colored_polygon(arrow,_tone if live else col)
		else:
			_view.draw_polyline(PackedVector2Array([mid-dir*6.-side*4.,mid,mid-dir*6.+side*4.]),col,width,true)
	if _burst==left or _burst==right:
		var t:=clampf((_travel-.12)/.435,.0,1.)
		var through:=(t if _burst==left else 1.-t)*(path.size()-1)
		var index:=mini(int(through),path.size()-2)
		var pos:=path[index].lerp(path[index+1],through-index)
		_view.draw_circle(pos,6.-2.*t,Color(_tone,(1.-t)*.42))
		_view.draw_circle(pos,2.73,Color(_focus,1.-t))


func _pin(n:Dictionary) -> void:
	var id:String=n.id
	var pos:Vector2=_positions[id]
	var state:Dictionary=_contacts.get(id,{})
	if state.is_empty():
		_view.draw_arc(pos,5.,.0,TAU,16,Color(_muted,.21),1.,true)
		_view.draw_circle(pos,1.6,Color(_muted,.19),true,-1.,true)
		return
	if state.get("hidden",false):
		_view.draw_circle(pos,_unit*.579,_stock,true,-1.,true)
		_view.draw_arc(pos,_unit*.561,.0,TAU,32,Color(_foreground,.48 if _paper or _high else .29),1.27,true)
		_view.draw_string(_num,pos+Vector2(-10.,4.8),"?",HORIZONTAL_ALIGNMENT_CENTER,20,14,Color(_foreground,.71 if _high or _paper else .45))
		return
	var owned:bool=state.owned
	var active:bool=id==selected_id
	var hover:bool=id==hovered_id
	var c:Color=_evidence if state.auto else _tone
	var fill:=c if owned else _stock.lerp(c,.116 if state.free else .03)
	var edge:=c if owned or state.free else Color(_muted,.55)
	var rad:=_radius(pos,id)
	var border:=1.6 if state.free or owned else 1.1
	if active or hover:
		_view.draw_circle(pos,rad+7.,Color(c,.156),true,-1.,true)
	_view.draw_circle(pos,rad+2.5,_stock,true,-1.,true)
	_view.draw_circle(pos,rad,fill,true,-1.,true)
	_view.draw_arc(pos,rad,0.,TAU,56,edge,border,true)
	if owned:
		_view.draw_arc(pos,rad-3.,0.,TAU,48,Color(_stock,.53),1.,true)
	if active:
		for i in 4:
			var a:=i*PI*.5
			_view.draw_arc(pos,rad+5.,a-.603,a+.603,13,_focus,2.0,true)
	elif hover:_view.draw_arc(pos,rad+4.,0.,TAU,64,_focus,1.55,true)
	if id==_burst and _travel<.52:
		var t:=_travel/.52
		_view.draw_arc(pos,rad+6.+t*17.,0.,TAU,48,Color(c,1.-t),2.14,true)
	_caption(n,pos,rad,c,owned,state)


func _radius(pos:Vector2,id:String) -> float:
	var k:=clampf((_turn-.121*(pos.x/size.x))/.142,.0,1.)
	if _new.has(id):k=clampf((_new[id]-.096)/.236,.0,1.)
	return _unit*(1.-.36*pow(1.-k,3.))


func _draw_icons() -> void:
	if size.x<200. or size.y<120.:return
	for n in visible_nodes:
		var item:Dictionary=_contacts[n.id]
		var pos:Vector2=_positions[n.id]
		var side:=roundf(_radius(pos,n.id)*1.382)
		var rect:=Rect2((pos-Vector2.ONE*side*.5).round(),Vector2.ONE*side)
		var c:=_stock if item.owned else (_foreground if item.free else _muted)
		_icons_view.draw_texture_rect(item.picture,rect,false,c)


func _caption(n:Dictionary,pos:Vector2,r:float,c:Color,owned:bool,state:Dictionary) -> void:
	var value:="M" if state.auto else ("+" if owned else str(state.cost))
	var w:=maxf(_price*1.627,_num.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,_price).x+9.)
	var box:=Rect2((pos+Vector2(r*.63,-r*.935)).round(),Vector2(w,_price+6.))
	var back:=_stock.lerp(c,.17)
	var clear:bool=owned or state.free
	_view.draw_rect(box.grow(1.),_stock)
	_view.draw_rect(box,c if clear else back)
	_view.draw_string(_num,box.position+Vector2(0.,_price+1.),value,HORIZONTAL_ALIGNMENT_CENTER,int(w),_price,_stock if clear else _foreground)
	var label:=str(n.get("short",n.name))
	var fs:=_size
	var limit:=maxf(78.,(size.x-_bounds.x)/6.-6.)
	while _title_font.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x>limit and fs>12:fs-=1
	var wide:=ceilf(_title_font.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x+8.)
	var plate:=Rect2(roundf(pos.x-wide*.5),pos.y+_unit+8.,wide,fs+7.)
	_view.draw_rect(plate,_stock)
	var direct:=_direct(n.id)
	if n.id==selected_id:_view.draw_rect(plate,_foreground)
	var ink:=_stock if n.id==selected_id else (c if direct else (_foreground if clear else _muted))
	_view.draw_string(_title_font,plate.position+Vector2(.0,fs+2.),label,HORIZONTAL_ALIGNMENT_CENTER,int(wide),fs,ink)

