extends PanelContainer
## One focusable adjustment, kept alive when a dependent value changes.
signal picked(item:Dictionary,value:Variant)
signal restore(item:Dictionary)
signal listen(item:Dictionary)
signal dragged(done:bool)
const P:=preload("res://src/ui/Print.gd")
const Book:=preload("res://src/ui/Preferences.gd")
var item:Dictionary
var first:Control
var reset:Button
var slider:HSlider
var _mark:ColorRect
var _field:HBoxContainer
var _title:Label
var _desc:Label
var _px:=15
var _options:={}
var _readout:Label
var _default:StyleBoxFlat
var _over:StyleBoxFlat
var _cached:=""
var _tight:=false


func install(data:Dictionary,tight:bool) -> void:
	item=data
	_tight=tight
	_px=14 if tight else 16
	size_flags_horizontal=SIZE_EXPAND_FILL
	_default=P.style(Color.TRANSPARENT,0,6 if tight else 10)
	_over=P.style(P.color("stock"),0,6 if tight else 10)
	add_theme_stylebox_override("panel",_default)
	mouse_entered.connect(_roll.bind(true))
	mouse_exited.connect(_roll.bind(false))
	var line:=P.row(self,10 if tight else 14)
	_mark=P.rule(line,Color.TRANSPARENT,3,true)
	if item.kind=="guide":
		var cap:=P.text(line,item.cap,"number",_px,P.color("soft"))
		cap.custom_minimum_size.x=202 if tight else 232
		P.text(line,item.title,"body",_px+1,P.color("type"),"",true)
		return
	var column:=P.col(line,3,true)
	_title=P.text(column,item.title,"strong",17 if tight else 19,P.color("type"),"",true)
	_desc=P.text(column,item.get("desc",""),"body",14 if tight else 16,P.color("muted"),"",true)
	_desc.visible=not _desc.text.is_empty()
	column.size_flags_vertical=SIZE_SHRINK_CENTER
	reset=P.button(line,"Reset",func():restore.emit(item),"link","",14)
	reset.tooltip_text="Reset "+item.title
	reset.accessibility_name=reset.tooltip_text
	reset.size_flags_vertical=SIZE_SHRINK_CENTER
	_field=P.row(line,3)
	_field.size_flags_vertical=SIZE_SHRINK_CENTER
	match item.kind:
		"choice":
			for choice in item.choices:
				_make(choice[0],choice[1])
		"slider":
			_field.custom_minimum_size.x=280 if tight else 326
			slider=HSlider.new()
			slider.min_value=item.min
			slider.max_value=item.max
			slider.step=item.step
			slider.accessibility_name=item.title
			slider.accessibility_description=item.desc
			slider.size_flags_horizontal=SIZE_EXPAND_FILL
			slider.size_flags_vertical=SIZE_SHRINK_CENTER
			slider.custom_minimum_size.y=32
			slider.scrollable=false
			slider.mouse_default_cursor_shape=CURSOR_HSIZE
			_field.add_child(slider)
			first=slider
			slider.value_changed.connect(func(v):picked.emit(item,v))
			slider.drag_started.connect(func():dragged.emit(false))
			slider.drag_ended.connect(func(_change):dragged.emit(true))
			_readout=P.text(_field,"","number",_px,P.color("soft"))
			_readout.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
			_readout.custom_minimum_size.x=72 if tight else 82
			_readout.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		"switch":
			_make(false,"Off")
			_make(true,"On")
		"key":
			var key:=P.button(_field,"",func():listen.emit(item),"quiet","",_px)
			key.custom_minimum_size.x=126
			key.tooltip_text="Change "+item.title.to_lower()
			first=key
		"action":
			first=P.button(_field,item.label,func():picked.emit(item,true),"quiet","",_px)
			first.custom_minimum_size.x=108
	P.gap(line,1)
	refresh()


func _roll(over:bool) -> void:
	add_theme_stylebox_override("panel",_over if over else _default)


func _make(value:Variant,caption:String) -> void:
	var b:=P.button(_field,caption,_choose.bind(value),"quiet","",_px)
	b.accessibility_name=item.title+", "+caption
	b.accessibility_description=item.desc
	b.custom_minimum_size.x=66 if _tight else 75
	_options[value]=b
	if first==null:first=b


func _choose(value:Variant) -> void:
	picked.emit(item,value)


func refresh() -> void:
	if item.kind=="guide":return
	var mark:=Book.changed(item)
	var enabled:=Book.enabled(item)
	var val:Variant=GameState.settings.get(item.get("key",""))
	if item.kind=="key":val=GameState.map_key(item.letter)
	if item.get("key")=="graphics_quality":
		val=Book.quality()
		_title.text="Quality    /    Custom" if val=="custom" else "Quality"
	# An alternate palette supplies contrast itself. Show the effective
	# value without overwriting the user's standard palette preference.
	var included:bool=item.get("key")=="contrast_text" and not enabled
	if included:val=ThemeFactory._high_contrast()
	var memo:=str([val,enabled,mark,ThemeFactory._high_contrast()])
	if memo==_cached:return
	_cached=memo
	_mark.color=P.CALLOUT if mark else Color.TRANSPARENT
	reset.visible=mark
	_field.modulate.a=1. if enabled or included else .54
	if item.get("key")=="contrast_text":
		var saved:="On" if GameState.settings.get("contrast_text",false) else "Off"
		_desc.text="Included with this palette. Your standard palette setting is %s."%saved if included else item.desc
		reset.tooltip_text="Reset extra contrast for the standard palette"
		reset.accessibility_name=reset.tooltip_text
	_title.add_theme_color_override("font_color",P.color("type" if enabled else "muted"))
	_desc.add_theme_color_override("font_color",P.color("muted"))
	if item.kind=="key":
		var cap:Button=first
		cap.text=str(val)+"     Edit"
		cap.accessibility_name=item.title+", "+str(val)+", press to change"
		return
	if slider:
		var v:=float(val)
		slider.set_value_no_signal(v)
		_readout.text="%.2f×"%v if item.get("fmt")=="x" else "%d%%"%roundi(v*100.)
		slider.editable=enabled
		slider.focus_mode=FOCUS_ALL if enabled else FOCUS_NONE
		return
	for value in _options:
		var b:Button=_options[value]
		var same:bool=(is_equal_approx(float(value),float(val)) if value is int or value is float else value==val)
		P.action(b,"chosen" if same else "quiet","",_px)
		b.disabled=not enabled
		if same:
			first=b
			b.add_theme_stylebox_override("disabled",P.style(P.color("paper" if included else "line"),12,8))
			b.add_theme_color_override("font_disabled_color",P.color("ink" if included else "type"))
		b.accessibility_description=_desc.text+(" Selected." if same else "")

