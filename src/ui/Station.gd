extends Control
const Mark := preload("res://src/ui/StationMark.gd")
const KeyRow := preload("res://src/ui/StationKey.gd")
const P := preload("res://src/ui/Print.gd")
const SUB := Color("a2b4ac")
var mark: Control
var keys: Array[Button] = []
var footer: Array[Button] = []
var nav := {}
var kicker: Label
var hint: Label
var edition: Label
var rule: ColorRect
var _hot: Button
var guide := ""
var compact := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	mark = Mark.new()
	add_child(mark)
	kicker = P.text(self,"","label",13,Color("ebe5d7"),"modern")
	rule=ColorRect.new()
	rule.mouse_filter=Control.MOUSE_FILTER_IGNORE
	rule.color=Color("4a5753")
	add_child(rule)
	hint = P.text(self,"","body",14,SUB,"modern",true)
	hint.max_lines_visible=2
	hint.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	hint.clip_text=true
	edition = P.text(self,"SLOP INC    /    8.0","mono",13,Color("dad7c7"),"modern")
	edition.add_theme_color_override("font_shadow_color",Color.BLACK)
	edition.add_theme_constant_override("shadow_offset_y",1)
	resized.connect(_fit)


func register(key: String, title: String, detail: String, action: Callable, foot:=false, tag:="", note:="") -> Button:
	var b:=KeyRow.new()
	b.name=key
	b.text=title.to_upper() if foot else title
	b.primary=keys.is_empty() and not foot
	b.featured=(key=="Stories" or (key=="New" and not b.primary))
	b.note=note
	b.small=foot
	b.control_id=key
	b.number=tag
	b.tooltip_text=note if note else ""
	b.accessibility_description=detail
	b.pressed.connect(action)
	b.focus_entered.connect(func():
		if b.is_visible_in_tree():
			_hot=b
			hint.text=b.accessibility_description)
	if foot:
		footer.append(b)
	else:
		keys.append(b)
	nav[key]=b
	add_child(b)
	return b


func begin() -> void:
	var sequence := keys + footer
	for i in range(sequence.size()):
		var b: Button=sequence[i]
		b.focus_neighbor_bottom=b.get_path_to(sequence[(i+1)%sequence.size()])
		b.focus_neighbor_top=b.get_path_to(sequence[posmod(i-1,sequence.size())])
		b.focus_next=b.focus_neighbor_bottom
		b.focus_previous=b.focus_neighbor_top
	for i in range(footer.size()):
		var b := footer[i]
		b.focus_neighbor_left=b.get_path_to(footer[posmod(i-1,footer.size())])
		b.focus_neighbor_right=b.get_path_to(footer[(i+1)%footer.size()])
	_fit()
	keys[0].grab_focus()
	if GameState.settings.get("reduced_motion",false) or DisplayServer.get_name()=="headless":
		return
	for i in range(sequence.size()):
		var b: Button=sequence[i]
		b.modulate.a=.06
		var tween:=b.create_tween()
		tween.tween_interval(.025*i)
		tween.tween_property(b,"modulate:a",1.,.27).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _fit() -> void:
	if not is_instance_valid(mark) or keys.size()<3:
		return
	var height:=size.y
	compact=height<762.
	var width:=clampf(minf(size.x*.294,height*.511),300.,482.)
	var x:=roundf(clampf(size.x*.071,54.,maxf(56.,size.x*.348-width)))
	var top:=roundf(height*.089) if not compact else 29.
	var cap:=clampf(height*.166,98.,168.)
	mark.position=Vector2(x-2.,top)
	mark.size=Vector2(width,cap)
	var y:=top+cap+clampf(height*.023,12.,34.)
	var end:=height-clampf(height*.081,48.,81.)
	var hint_space:=51. if compact else 68.
	var leading:=10. if compact else 14.
	var breaks:=19. if compact else 28.
	var extra:=21. if keys[0].get("note")!="" else 0.
	var lh:=floorf(minf(54.,(end-y-hint_space-leading-breaks-extra-11.)/keys.size()))
	var fs:=float(clampi(roundi(width*.044),14,17))
	var compact_gap:=9. if compact else 14.
	var start_break:=3 if nav.has("Continue") else 2
	for j in range(keys.size()):
		var b:=keys[j]
		if j==start_break:
			y+=breaks*.5
			rule.position=Vector2(x+1.,floorf(y))
			rule.size=Vector2(width-1.,1.)
			y+=breaks*.5
		var k:=lh
		if j==0:
			k+=leading+extra
		b.position=Vector2(x,roundf(y))
		b.size=Vector2(width,k)
		b.set("display_width",width)
		b.queue_redraw()
		y+=k
		if j==0:
			y+=compact_gap
	hint.add_theme_font_size_override("font_size",int(fs))
	hint.position=Vector2(x+1.,roundf(y+10.))
	hint.size=Vector2(width+10.,hint_space-5.)
	hint.visible=y+50.<end
	var step:=floorf(width/(footer.size()+.07))
	for i in range(footer.size()):
		var b:=footer[i]
		b.position=Vector2(x+step*i,end-4.)
		b.size=Vector2(step,36.)
		b.set("display_width",width)
		b.queue_redraw()
	edition.position=Vector2(size.x-edition.get_combined_minimum_size().x-34.,size.y-35.)


func lock(held: bool) -> void:
	for b in keys+footer:
		b.focus_mode=Control.FOCUS_NONE if held else Control.FOCUS_ALL
		b.mouse_filter=Control.MOUSE_FILTER_IGNORE if held else Control.MOUSE_FILTER_STOP
	if not held and is_instance_valid(_hot) and _hot.is_visible_in_tree():
		_restore.call_deferred()


func _restore() -> void:
	if is_instance_valid(_hot) and _hot.is_visible_in_tree() and _hot.focus_mode!=Control.FOCUS_NONE:
		_hot.grab_focus()

