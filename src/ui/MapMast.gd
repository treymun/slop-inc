extends PanelContainer

## Read the paper, set time, or stop on the next dated change.
signal command(action:String,value:Variant)
const P:=preload("res://src/ui/Print.gd")
const Switch:=preload("res://src/ui/MapKey.gd")
const Dashboard:=preload("res://src/ui/MapDashboard.gd")
const HEIGHT:=64
var _era: String
var version: Switch
var news: Button
var tag: Label
var ticker: NewsTicker
var _date_clip: Control
var _date_lbl: Label
var _day: Label
var _month:=""
var _speed: Array[Switch]=[]
var next: Switch
var menu: Switch
var peek: Dashboard.NewsPeek
var flash: Dashboard.BreakingBarFx
var _marker: ColorRect
var _bar: HBoxContainer
var _last_tick:=-1
var _summary:=""


func _ready() -> void:
	_era=P.T._skin()
	set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	offset_bottom=HEIGHT
	var line:=P.style(P.color("ground"),0,0,P.color("line"))
	line.border_width_bottom=1
	line.shadow_color=Color(0.,0.,0.,.51)
	line.shadow_size=6
	add_theme_stylebox_override("panel",line)
	_bar=P.row(self,0)
	version=Switch.add(_bar,"Broadcast","news",114,HEIGHT-1,_open,"Broadcasts","","","emblem")
	version.tooltip_text=GameState.map_hints("Open broadcasts   [{B}]")
	news=Button.new()
	news.name="Headline"
	news.size_flags_horizontal=SIZE_EXPAND_FILL
	news.focus_mode=FOCUS_ALL
	news.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	news.clip_contents=true
	var normal:=P.style(P.color("stock"))
	var over:=P.style(P.color("raised"))
	news.add_theme_stylebox_override("normal",normal)
	news.add_theme_stylebox_override("hover",over)
	news.add_theme_stylebox_override("pressed",over)
	news.add_theme_stylebox_override("focus",P.style(Color.TRANSPARENT,0,0,P.color("soft"),1))
	_bar.add_child(news)
	var copy:=VBoxContainer.new()
	copy.add_theme_constant_override("separation",0)
	copy.alignment=BoxContainer.ALIGNMENT_CENTER
	copy.mouse_filter=MOUSE_FILTER_IGNORE
	news.add_child(copy)
	copy.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	copy.offset_left=17
	copy.offset_right=-14
	tag=P.text(copy,"WORLD SERVICE","label",14,P.color("soft"),_era)
	tag.clip_text=true
	tag.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	ticker=NewsTicker.new()
	ticker.mode=_era
	ticker.font=P.font("mono" if _era=="e1919" else "body",_era)
	ticker.font_size=14 if _era=="e1919" else 16
	ticker.color=P.color("type")
	ticker.accent=P.color("key")
	copy.add_child(ticker)
	ticker.custom_minimum_size.y=26
	ticker.set_headline("Waiting for a dispatch")
	news.pressed.connect(_open)
	news.mouse_entered.connect(func():peek.hovering=bool(GameState.settings.get("news_peek",true)))
	news.mouse_exited.connect(func():peek.hovering=false)
	_marker=P.rule(_bar,P.color("key"),3,true)
	_date_clip=P.col(_bar,0)
	_date_clip.alignment=BoxContainer.ALIGNMENT_CENTER
	_date_clip.custom_minimum_size.x=172
	_date_clip.clip_contents=true
	_date_lbl=P.text(_date_clip,"","number",18,P.color("type"),_era)
	_date_lbl.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	_day=P.text(_date_clip,"","mono",13,P.color("soft"),_era)
	_day.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var speeds:=P.row(_bar,2)
	speeds.size_flags_vertical=SIZE_SHRINK_CENTER
	for i in 5:
		var action_name:String=["Pause","Normal","Fast","Faster","Fastest"][i]
		var label:String=["Pause","Play","2.5×","5×","10×"][i]
		var symb:String=["pause","run","","",""][i]
		var b:Switch=Switch.add(speeds,action_name,symb,56 if i==2 else 47,42,_run.bind(i),label,"","","only")
		b.tooltip_text="Hold here    [Space]" if i==0 else "%s    [%d]"%[label,i]
		_speed.append(b)
	P.gap(speeds,4)
	next=Switch.add(speeds,"Advance","skip",108,42,_advance,"Next","","5","tool")
	P.gap(speeds,10)
	menu=Switch.add(_bar,"Menu","menu",101,HEIGHT-1,command.emit.bind("menu",null),"Menu")
	menu.tooltip_text="Pause menu and settings    [Esc]"
	resized.connect(_fit)
	_fit()


func attach(layer:Control) -> void:
	flash=Dashboard.BreakingBarFx.new()
	layer.add_child(flash)
	flash.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	flash.offset_bottom=HEIGHT
	flash.mouse_filter=MOUSE_FILTER_IGNORE
	peek=Dashboard.NewsPeek.new()
	peek.anchor_btn=news
	layer.add_child(peek)


func _open() -> void:
	peek.hovering=false
	command.emit("bulletin",null)


func _fit() -> void:
	var tight:=size.x<1350.
	if not is_instance_valid(menu):return
	menu.custom_minimum_size.x=58 if tight else 101
	menu.copy("" if tight else "Menu")
	menu.accessibility_name="Pause menu"
	next.custom_minimum_size.x=128 if tight else 132
	_date_clip.custom_minimum_size.x=152 if tight else 176
	version.custom_minimum_size.x=108 if tight else 120


func _run(i:int) -> void:
	command.emit("speed",i)


func _advance() -> void:
	command.emit("next",false)


func headline(item:Dictionary) -> void:
	if item.is_empty():return
	var title:=str(item.get("title",""))
	var body:=str(item.get("text",""))
	var kind:=str(item.get("kind",""))
	if kind not in ["story","civic"]:
		title=EraStyle.title(title)
		body=EraStyle.voice(body)
	var source:=str(item.get("source_id","")) if kind in ["story","civic"] else ""
	var ident:="     /     "+source.to_upper() if source!="" else ""
	tag.text=title.to_upper()+ident
	tag.add_theme_color_override("font_color",P.color("key") if kind in ["alert","collapse"] else P.color("soft"))
	ticker.set_headline(body)
	news.tooltip_text=title+"\n"+body+GameState.map_hints("\n\nOpen report    [{B}]")
	news.accessibility_name=title+". "+body


func time(st:SimState, sim:SimData, speed:int, running:bool, held:bool, target:String, observer:bool) -> void:
	if _last_tick!=st.tick:
		_last_tick=st.tick
		var date:=st.get_date_string(sim.balance)
		if _month!="" and _month!=date.left(3):
			_flip_calendar(_date_lbl.text)
		_month=date.left(3)
		_date_lbl.text=date
	var line:="Day %d"%st.get_day()
	if running and not held:line+="   /   Seeking"
	elif held or speed==0:line+="   /   Paused"
	elif observer:line+="   /   Watching"
	else:line+="   /   "+["","1×","2.5×","5×","10×"][speed]
	_day.text=line
	_marker.color=P.color("key") if speed==0 or held else P.color("soft")
	for i in _speed.size():_speed[i].select(not running and (i==speed and not held or i==0 and held))
	next.select(running)
	next.copy("Stop" if running else "Next","","5")
	if _summary!=target:
		_summary=target
		var action:="Stop at the next decision, delivery or major change" if st.has_live_story() else "Advance up to 31 days or until a major event"
		next.tooltip_text=action+"    [5]\n"+target+"\nUp to one week    [Shift + 5]"


func frame(dt:float,st:SimState,blocked:bool) -> void:
	peek.tick(dt,st,blocked)



func _flip_calendar(old_text: String) -> void:
	if bool(GameState.settings.get("reduced_motion", false)) or not _date_lbl.is_visible_in_tree():
		return
	var sk: String = ThemeFactory.skin
	# The old date is a card: in 1919 a page off the desk calendar, in 2019 a flap of the board. It is opaque,
	# so it hides the new date until it has gone; the modern one is just the text.
	var ghost := PanelContainer.new()
	ghost.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var gsb := StyleBoxFlat.new()
	if sk == "e1919":
		gsb.bg_color = ThemeFactory.COL_PANEL_SOLID.lightened(0.06)
		gsb.border_color = Color(ThemeFactory.COL_BORDER_BRIGHT, 0.55)
		gsb.border_width_top = 1
		gsb.border_width_bottom = 1
		gsb.shadow_color = Color(0, 0, 0, 0.45)
		gsb.shadow_size = 4
		gsb.shadow_offset = Vector2(0, 2)
	elif sk == "e2019":
		gsb.bg_color = Color(ThemeFactory.COL_PANEL_SOLID, 1.0)
	else:
		gsb.bg_color = Color(0, 0, 0, 0)
	ghost.add_theme_stylebox_override("panel", gsb)
	var gl := Label.new()
	gl.text = old_text
	gl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	gl.add_theme_font_override("font", ThemeFactory.font_mono())
	gl.add_theme_font_size_override("font_size", 18)
	gl.add_theme_color_override("font_color", _date_lbl.get_theme_color("font_color"))
	ghost.add_child(gl)
	var holder: Control = self
	ghost.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	add_sibling(ghost)
	holder=get_parent()
	var pad := Vector2(6, 3)
	ghost.size = _date_lbl.size + pad * 2.0
	ghost.position = (_date_lbl.global_position - holder.global_position) - pad
	_date_lbl.pivot_offset = _date_lbl.size * 0.5
	var tw := ghost.create_tween()
	if sk == "e1919":
		# the torn page: hinged at its top right, it swings, drops and fades
		ghost.pivot_offset = Vector2(ghost.size.x, 0)
		tw.set_parallel(true)
		tw.tween_property(ghost, "rotation", 0.25, 0.49).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_property(ghost, "position:y", ghost.position.y + 27.0, 0.49).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_property(ghost, "modulate:a", 0.0, 0.27).set_delay(0.22)
		_date_lbl.modulate.a=0.
		create_tween().tween_property(_date_lbl,"modulate:a",1.,.17).set_delay(.26)
	elif sk == "e2019":
		# split flap: the old card folds down, the new one folds up into place
		ghost.pivot_offset = ghost.size * 0.5
		tw.tween_property(ghost, "scale:y", 0.0, 0.11).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		_date_lbl.scale.y = 0.0
		var t2 := create_tween()
		t2.tween_interval(0.11)
		t2.tween_property(_date_lbl, "scale:y", 1.0, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		tw.set_parallel(true)
		tw.tween_property(ghost, "position:y", ghost.position.y - 14.0, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_property(ghost, "modulate:a", 0.0, 0.32)
		_date_lbl.modulate.a = 0.0
		var t3 := create_tween()
		t3.tween_property(_date_lbl, "modulate:a", 1.0, 0.3).set_delay(0.08)
	tw.chain().tween_callback(ghost.queue_free)

func sync_shortcuts() -> void:
	version.tooltip_text=GameState.map_hints("Open broadcasts   [{B}]")
	version.queue_redraw()
	if not news.tooltip_text.is_empty():
		news.tooltip_text=news.tooltip_text.get_slice("\n\nOpen report",0)+GameState.map_hints("\n\nOpen report    [{B}]")
