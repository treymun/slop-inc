extends Control
## A physical proof of three independent exposures. Never decode a
## second movie to populate the strip. Each cell addresses a source frame.
signal chosen(index: int)

const UI:=preload("res://src/ui/TapeUI.gd")
const DB:="res://assets/tape_contacts/index.json"
static var _positions:={}
var picks: Array=[]
var buttons: Array[Button]=[]
var _print:Texture2D
var _rate:=30.
var _film:=false
var _ink:=Color("261e19")
var _accent:=Color("a66e37")


func _ready() -> void:
	mouse_filter=MOUSE_FILTER_IGNORE
	for i in 3:
		var b:=Button.new()
		b.flat=true
		b.mouse_default_cursor_shape=CURSOR_POINTING_HAND
		b.focus_mode=FOCUS_ALL
		for mode in ["normal","hover","pressed","focus"]:
			b.add_theme_stylebox_override(mode,StyleBoxEmpty.new())
		b.pressed.connect(_hold.bind(i))
		for s:Signal in [b.mouse_entered,b.mouse_exited,b.focus_entered,b.focus_exited]:
			s.connect(queue_redraw)
		add_child(b)
		buttons.append(b)
	resized.connect(_resize)


func _hold(i:int) -> void:
	if i<picks.size():chosen.emit(int(picks[i]))


func configure(item: Dictionary) -> void:
	if _positions.is_empty() and FileAccess.file_exists(DB):
		_positions=JSON.parse_string(FileAccess.get_file_as_string(DB))
	var key:=("film/" if item.film else "vhs/")+str(item.id)
	picks=_positions.get(key,{}).get("indices",[])
	_print=null
	_rate=float(item.rate)
	_film=bool(item.film)
	var path:="res://assets/tape_contacts/"+key+".jpg"
	if picks.size()==3 and ResourceLoader.exists(path):_print=load(path)
	if _print==null:
		hide()
		picks=[]
		return
	_accent=Color("84301d") if item.film else Color("164753")
	for i in 3:
		var t:=UI.stamp(float(picks[i])/_rate,_rate)
		var b:=buttons[i]
		b.tooltip_text="Hold at "+t
		b.accessibility_name=b.tooltip_text
	queue_redraw()


func _resize() -> void:
	var step:=floorf(size.x/3.)
	for i in buttons.size():
		UI.position(buttons[i],step*i,0.,step,size.y)
	queue_redraw()


func _draw() -> void:
	if not _print or buttons.size()!=3 or size.y<42.:return
	var step:=floorf(size.x/3.)
	var height:=floorf(minf((step-4.)*.75,size.y-32.))
	var w:=floorf(height*4./3.)
	var y:=5.
	draw_rect(Rect2(0,0,step*3.,height+10.),_ink)
	for i in 3:
		var b:=buttons[i]
		var active:=b.has_focus() or b.is_hovered()
		var x:=step*i+(step-w)*.5
		var r:=Rect2(x,y,w,height)
		draw_texture_rect_region(_print,r,Rect2(192.*i,0,192.,144.))
		if active:draw_rect(r.grow(1.),UI.GOLD,false,2.)
		var point:=13 if step>102. else 12
		var code:="%.2f s"%(float(picks[i])/_rate)
		draw_string(UI.NUMBER,Vector2(step*i,height+26.),code,HORIZONTAL_ALIGNMENT_CENTER,step,point,_accent)
		if active:draw_rect(Rect2(step*i+step*.26,height+29.,step*.48,2.),_accent)
		if not _film:
			draw_rect(Rect2(step*i+step*.5-8.,1.,16.,2.),Color("bd5d48") if i==0 else Color("718689"))
			continue
		for j in int(step/9.):
			var px:=step*i+3+j*9.
			for py in [1.,height+6.]:draw_rect(Rect2(px,py,4.,2.),Color("c6bc9f"))

