extends ColorRect
## A public dispatch may name only a region. The inset uses its existing
## map pin in that case. An archival reader must never reveal a later state.
const Shell := preload("res://assets/shaders/locator.gdshader")
const SURFACE := preload("res://assets/station/surface.res")
const Anchors := preload("res://src/map/city/CityAnchors.gd")
var sheet := ShaderMaterial.new()
var _pin := Vector2.ZERO
var _caption := ""
var _placed := false
var _tag := ""
var _stock := 0
var _area := Rect2()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.shader = Shell
	sheet.set_shader_parameter("relief", SURFACE)
	material = sheet
	hide()


func prepare(era: String, item: Dictionary) -> void:
	hide()
	_placed = false
	_caption = ""
	var code := str(item.get("region_id",""))
	if code == "" or item.get("role","") in ["signoff","standby"]: return
	var data := SimData.get_shared()
	if data.era_id != era or not data.region_by_id.has(code): return
	var region: Dictionary = data.region_by_id[code]
	var city := str(item.get("city",""))
	var country := data.news_name(code)
	var identified := Anchors.PLACES.has(city)
	_caption = country
	if identified and city.to_lower() != country.to_lower():
		_caption = city+"   /   "+country
	_pin = Anchors.at(city, region.uv_center)
	_placed = true
	_tag = "DAY %d" % int(item.get("day",0)) if item.get("disclaimer","").is_empty() else ""
	_stock = 0 if era=="e1919" else (1 if era=="e2019" else 2)
	sheet.set_shader_parameter("stock", _stock)
	sheet.set_shader_parameter("pin", _pin)
	sheet.set_shader_parameter("hdr", 1. if get_viewport().use_hdr_2d else .0)


func slot(rect: Rect2) -> void:
	if not _placed or rect.size.y<106.:
		hide()
		return
	var h := minf(218.,rect.size.y)
	_area = Rect2(rect.position.x,rect.end.y-h,rect.size.x,h)
	position = _area.position.round()
	size = _area.size.round()
	sheet.set_shader_parameter("paper_size", size)
	show()


func draw_caption(ink: Control, layer: Control) -> void:
	if not visible or not _placed: return
	var mark := position + size*Vector2(.434,.451)
	var edge := Color("553c29") if _stock==0 else (Color("9fc4f9") if _stock==1 else Color("83e4ce"))
	var p := Color("892322") if _stock==0 else (Color("f2564f") if _stock==1 else Color("7defca"))
	var base := Color("f2e7cdea") if _stock==0 else Color("071426ee")
	var letter := Color("251b11") if _stock==0 else Color("f3fbff")
	var rect := Rect2(position, size)
	var end := rect.end
	layer.draw_rect(rect,Color(edge,.66),false,1.7)
	if _stock==0:
		layer.draw_rect(rect.grow(-4),Color(edge,.61),false,1.)
	else:
		for side in [0.,1.]:
			var top := Vector2(rect.position.x+size.x*side,rect.position.y)
			layer.draw_line(top,top+Vector2(22.-44.*side,0),edge,2.5)
			layer.draw_line(top,top+Vector2(0,14.),edge,2.5)
	var foot := Rect2(position.x+8., end.y-35.,size.x-16.,28.)
	var attach := Vector2(end.x-30.,position.y+26.)
	layer.draw_line(attach-Vector2(6,-6),attach-Vector2(0,10),letter,1.8,true)
	layer.draw_line(attach-Vector2(0,10),attach+Vector2(6,6),letter,1.8,true)
	layer.draw_line(attach,attach+Vector2(0,12),letter,1.8,true)
	layer.draw_circle(mark,14.,Color(letter,.96),false,2.1,true)
	layer.draw_circle(mark,11.3,p,false,2.4,true)
	layer.draw_circle(mark,7.1,base,true,-1,true)
	layer.draw_circle(mark,4.6,p,true,-1,true)
	layer.draw_rect(foot,base)
	ink.single(layer,_caption,Rect2(foot.position+Vector2(8,0),foot.size-Vector2(106,0)),"strong",19,letter)
	ink.single(layer,_tag,Rect2(foot.end.x-93.,foot.position.y,84.,28.),"label",16,letter,HORIZONTAL_ALIGNMENT_RIGHT,14)

