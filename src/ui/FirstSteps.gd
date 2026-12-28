extends PanelContainer
const P:=preload("res://src/ui/Print.gd")
const STEPS:=[
	["Collect the first token","Move over the orange token by the starting marker. Each one adds DNA. Space pauses time while you look around."],
	["Choose an evolution","Press {Q} or select Evolve at the bottom. Choose a trait you can afford and confirm it. The date holds while you read."],
	["Visit a street","Select a country or press {F} to find one. Its street changes as people leave and the lights go out."],
	["Follow the reports","Open a headline or press {B} for the bulletin archive. It tells you what people know about your world."],
	["Read the world","Tab opens the world figures. Watch the research estimate and follow a country’s history on the timeline."],
	["Set your pace","Space pauses. Use 1 to 4 for speed, or 5 to wait for the next event. The full game adds time-sensitive stories and crews. Keep playing this world or start a new one."]
]
var position_index:=0
var stowed:=false
var _title:Label
var _copy:Label
var _index:Label
var _next:Button
var _back:Button


func _ready() -> void:
	var style:=P.style(P.color("stock"),16,12,P.color("line"),1)
	style.border_width_left=3
	style.border_color=P.color("soft")
	add_theme_stylebox_override("panel",style)
	var col:=P.col(self,7,true)
	var top:=P.row(col,8)
	_index=P.text(top,"","label",13,P.color("soft"))
	P.gap(top)
	P.button(top,"Hide",_exit,"link","",13)
	_title=P.text(col,"","head",22,P.color("type"),"",true)
	_copy=P.text(col,"","body",16,P.color("type"),"",true)
	var nav:=P.row(col)
	_back=P.button(nav,"Back",advance.bind(-1),"link","",14)
	P.gap(nav)
	_next=P.button(nav,"Next",advance.bind(1),"quiet","",14)
	set_anchors_preset(PRESET_BOTTOM_LEFT)
	grow_vertical=GROW_DIRECTION_BEGIN
	offset_left=14
	offset_right=376
	offset_bottom=-114
	offset_top=-312
	# The first layout has no wrapped line widths yet. A measurement
	# taken there can put the entire first prompt above the window.
	minimum_size_changed.connect(_fit_prompt, CONNECT_DEFERRED)
	refresh()


func _fit_prompt() -> void:
	if not is_visible_in_tree(): return
	var height:=ceilf(get_combined_minimum_size().y)
	if height<=0.:return
	offset_bottom=-114
	offset_top=-114-height
	pivot_offset=size*.5


func advance(amount:=1) -> void:
	if position_index+amount>=STEPS.size():
		_exit()
		return
	position_index=clampi(position_index+amount,0,STEPS.size()-1)
	refresh()


func _exit() -> void:
	stowed=true
	hide()


func refresh() -> void:
	visible=not stowed
	_index.text="TRAINING    %02d / %02d"%[position_index+1,STEPS.size()]
	_title.text=STEPS[position_index][0]
	_copy.text=GameState.map_hints(STEPS[position_index][1])
	_next.text="Finish" if position_index==STEPS.size()-1 else "Next"
	_back.disabled=position_index==0
	if visible:
		_fit_prompt.call_deferred()
		ThemeFactory.pop_in(self,.14)

