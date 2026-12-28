extends Control
## Fixed television safe area. Copy can shrink to a readable floor before
## ellipsis. The complete filed text also runs in captions and on the desk.
const P := preload("res://src/ui/Print.gd")
const WRAP := TextServer.BREAK_MANDATORY | TextServer.BREAK_WORD_BOUND | TextServer.BREAK_ADAPTIVE
const LEFT := HORIZONTAL_ALIGNMENT_LEFT
const CENTER := HORIZONTAL_ALIGNMENT_CENTER
const RIGHT := HORIZONTAL_ALIGNMENT_RIGHT
const MILK := Color("f9f7ef")
const DIM := Color("afc0be")
const CARMINE := Color("c41e32")
const COAL := Color("080d10")
const NAVY := Color("0b1a31")
const BLACK := Color("060809")
const MINT := Color("7ce0c3")
var era := "modern"
var paper := Color.WHITE
var ink := Color.BLACK
var key := Color.WHITE
var soft := Color.WHITE
var stock := Color.BLACK
var ground := Color.BLACK
var type := Color.WHITE
var faint := Color.WHITE
var rule := Color.WHITE
var old := false
var cable := false
var calm := false
var big := false
var _shorten: Dictionary = {}


func tune(id: String) -> void:
	era = id
	old = id=="e1919"
	cable = id=="e2019"
	calm = GameState.settings.get("reduced_motion",false) or GameState.settings.get("reduce_flashing",false)
	big = float(GameState.settings.get("ui_scale",1.)) >= 1.16
	paper = P.color("paper",id)
	ink = P.color("ink",id)
	key = P.color("key",id)
	soft = P.color("soft",id)
	stock = P.color("stock",id)
	ground = P.color("ground",id)
	type = P.color("type",id)
	faint = P.color("muted",id)
	rule = P.color("line",id)
	_shorten.clear()


func _cut(s: String, font: Font, px: int, w: float) -> String:
	var token := [s,font,px,w]
	if _shorten.has(token): return _shorten[token]
	var a := 0
	var b := s.length()
	while b>a+1:
		var n := (a+b)/2
		if font.get_string_size(s.left(n)+"…",LEFT,-1,px).x > w: b = n
		else: a = n
	var short := s.left(a).strip_edges()+"…"
	if _shorten.size()>256: _shorten.clear()
	_shorten[token]=short
	return short


func single(layer:Control, s:String, rect:Rect2, face:String, point:int, tone:Color, alignment:=LEFT, minimum:=17) -> void:
	if s=="" or rect.size.x<1.: return
	var font := P.font(face,era)
	var px := point
	var text := s.replace("\n"," ").strip_edges()
	var width := font.get_string_size(text,LEFT,-1,px).x
	if width > rect.size.x and point>minimum:
		px = clampi(floori(rect.size.x/width*point),minimum,point)
		width = font.get_string_size(text,LEFT,-1,px).x
	if width>rect.size.x:
		text = _cut(text,font,px,rect.size.x)
	var y := (rect.size.y-font.get_height(px))*.5+font.get_ascent(px)
	layer.draw_string(font,(rect.position+Vector2(0,y)).round(),text,alignment,rect.size.x+1.,px,tone)


func multi(layer:Control, text:String, rect:Rect2, face:String, px:int, low:int, tone:Color, center:=false, lines:=0) -> float:
	if text=="" or rect.size.y<1.: return .0
	var font := P.font(face,era)
	var alignment := CENTER if center else LEFT
	var width := rect.size.x
	var y := rect.size.y
	var n := px
	var h := font.get_multiline_string_size(text,alignment,width,n,-1,WRAP).y
	while n>low and h>y:
		n -= 1
		h = font.get_multiline_string_size(text,alignment,width,n,-1,WRAP).y
	var cap := maxi(1,floori((y+1.)/font.get_height(n)))
	if lines>0: cap = mini(cap,lines)
	if h>y+1. or h>cap*font.get_height(n)+1.:
		# Truncate at a measured line, not at a guessed number of letters.
		var maxim := mini(cap,floori(y/font.get_height(n))) * font.get_height(n) + 1.
		var a := 0
		var b := text.length()
		while b>a+1:
			var j := (a+b)/2
			var cut := text.left(j).strip_edges()+"…"
			if font.get_multiline_string_size(cut,alignment,width,n,-1,WRAP).y>maxim: b=j
			else: a=j
		text=text.left(a).strip_edges()+"…"
		h=font.get_multiline_string_size(text,alignment,width,n,-1,WRAP).y
	var top := (y-h)*.5 if center else .0
	var baseline := rect.position+Vector2(0,top+font.get_ascent(n))
	layer.draw_multiline_string(font,baseline.round(),text,alignment,width,n,cap,tone,WRAP)
	return h


func tag(layer:Control, txt:String, rect:Rect2, bg:Color, fg:Color, font:="label", point:=18) -> void:
	layer.draw_rect(rect,bg)
	single(layer,txt,rect.grow_individual(-8,0,-8,0),font,point,fg,CENTER,14)


func clock_string(value:float) -> String:
	var n := maxi(0,int(value))
	return "%02d:%02d" % [n/60,n%60]
