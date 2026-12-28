extends Control

## Give a foreground task one owner for keyboard focus and clock suspension.
## Never re-parent a paused reader when an embedded tool opens.
const P := preload("res://src/ui/Print.gd")
signal closed
var face: PanelContainer
var spine: VBoxContainer
var title_box: VBoxContainer
var heading: Label
var issue: Label
var exit_button: Button
var toolbar: HBoxContainer
var margin: MarginContainer
var closing := false
var _origin: WeakRef
var edition := ""
var extent := Vector2(1234,770)
var frame: ColorRect
var cover := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_to_group("kb_nav_root")
	mouse_filter=Control.MOUSE_FILTER_STOP
	_origin=weakref(get_viewport().gui_get_focus_owner()) if get_viewport().gui_get_focus_owner() else null
	frame=ColorRect.new()
	frame.color=Color(.007,.012,.011,.91 if cover else .736)
	add_child(frame)
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	face=P.panel(self,P.color("stock",edition))
	var style:=P.style(P.color("stock",edition),0,0,P.color("line",edition),1)
	style.shadow_color=Color(0,0,0,.53)
	style.shadow_size=24
	face.add_theme_stylebox_override("panel",style)
	spine=P.col(face,0,true)
	P.rule(spine,P.color("key",edition),3)
	var rail:=P.margin(spine,30,18,26,17)
	toolbar=P.row(rail,16)
	title_box=P.col(toolbar,5,true)
	issue=P.text(title_box,"","label",13,P.color("soft",edition),edition)
	heading=P.text(title_box,"","title",32,P.color("type",edition),edition)
	for l in [issue,heading]:
		l.clip_text=true
		l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	exit_button=P.button(toolbar,"Close   ·   Esc",close,"quiet",edition,14)
	exit_button.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	exit_button.custom_minimum_size.y=37
	P.rule(spine,P.color("line",edition))
	margin=P.margin(spine,30,17,27,23)
	margin.size_flags_vertical=Control.SIZE_EXPAND_FILL
	resized.connect(_lay)
	_lay()
	AudioManager.play_sfx("ui_open")
	ThemeFactory.pop_in(face,.154)
	exit_button.grab_focus()


func caption(title: String, subtitle: String = "") -> void:
	heading.text=title
	issue.text=subtitle
	issue.visible=subtitle!=""

func _lay() -> void:
	if not face:
		return
	var w:=Vector2(28,28) if size.y<729 else Vector2(64,64)
	var wanted:=extent.min((size-w).max(Vector2(160,160)))
	face.size=wanted.floor()
	face.position=((size-face.size)*.5).floor()

func _unhandled_input(event: InputEvent) -> void:
	if not closing and is_visible_in_tree() and event.is_action_pressed("ui_cancel"):
		if GameState._kb_nav_root() == self:
			get_viewport().set_input_as_handled()
			close()

func close() -> void:
	if closing:
		return
	closing=true
	AudioManager.play_sfx("ui_close")
	hide()
	closed.emit()
	var prior: Control=_origin.get_ref() as Control if _origin else null
	if prior and prior.is_visible_in_tree() and prior.focus_mode!=Control.FOCUS_NONE:
		prior.grab_focus.call_deferred()
	queue_free()


func scroll(host: Node) -> ScrollContainer:
	var sc:=ScrollContainer.new()
	sc.follow_focus=true
	sc.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	sc.size_flags_vertical=Control.SIZE_EXPAND_FILL
	host.add_child(sc)
	return sc

