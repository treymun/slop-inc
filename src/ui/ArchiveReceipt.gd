extends MarginContainer
## The contact print and the witness note fit together on the paper sleeve.
## Constructed only inside an open recording, never in the locked catalogue.

const Finish := preload("res://src/ui/ArchiveFinish.gd")
const UI := preload("res://src/ui/TapeUI.gd")
var _film := false
var _proof: Control
var _picture: Texture2D
var _ink: Color
var _tag: Color


func configure(source: Dictionary) -> void:
	_film=bool(source.film)
	_ink=Finish.INK if _film else Color("16252d")
	_tag=Finish.OXIDE if _film else Color("354d56")
	var path := "res://assets/tape_thumbs/" + ("film/" if _film else "vhs/") + str(source.id)+".jpg"
	if ResourceLoader.exists(path):
		_picture=load(path)
	texture_repeat=CanvasItem.TEXTURE_REPEAT_ENABLED
	size_flags_horizontal=SIZE_EXPAND_FILL
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("margin_top",17)
	add_theme_constant_override("margin_bottom",17)
	add_theme_constant_override("margin_left",31)
	add_theme_constant_override("margin_right",22)
	var row:=HBoxContainer.new()
	row.add_theme_constant_override("separation",25)
	add_child(row)
	_proof=Control.new()
	_proof.mouse_filter=MOUSE_FILTER_IGNORE
	_proof.custom_minimum_size=Vector2(224,168)
	_proof.size_flags_vertical=SIZE_SHRINK_CENTER
	_proof.visible=_picture!=null
	row.add_child(_proof)
	var notes:=VBoxContainer.new()
	notes.add_theme_constant_override("separation",6)
	notes.size_flags_horizontal=SIZE_EXPAND_FILL
	notes.size_flags_vertical=SIZE_SHRINK_CENTER
	row.add_child(notes)
	var code:="%s    /    %03d    /    %s" % [UI.stock(source.medium),int(source.no),str(source.stamp if source.stamp else source.date).to_upper()]
	UI.label(notes,code,14,UI.NUMBER,_tag)
	var title:=UI.label(notes,str(source.title),28,UI.STOCK if _film else UI.HEAD,_ink)
	var line:=ColorRect.new()
	line.color=Color(_tag,.68)
	line.mouse_filter=Control.MOUSE_FILTER_IGNORE
	line.custom_minimum_size.y=1
	notes.add_child(line)
	var sender:=UI.label(notes,str(source.source),18,UI.BODY,_tag)
	var slip:=UI.label(notes,str(source.receipt),17,UI.BODY,_ink)
	for label in [title,sender,slip]:
		label.clip_text=false
		label.text_overrun_behavior=TextServer.OVERRUN_NO_TRIMMING
		label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		label.size_flags_horizontal=SIZE_EXPAND_FILL
	_proof.item_rect_changed.connect(queue_redraw)
	resized.connect(_arrange)


func _arrange() -> void:
	_proof.visible=_picture!=null and size.x>550.
	_proof.custom_minimum_size=Vector2(172,129) if size.x<705. else Vector2(224,168)
	queue_redraw()


func _draw() -> void:
	var paper:=Rect2(Vector2(0,0),size)
	Finish.paint(self,paper,Finish.PAPER if _film else Finish.LABEL)
	Finish.bevel(self,paper,Color.WHITE.darkened(.055),_ink)
	draw_line(Vector2(19,0),Vector2(19,size.y),Color(_tag,.4))
	for y in [25.,size.y-25.]:
		draw_circle(Vector2(10,y),4.6,Color.WHITE.darkened(.14),true,-1.,true)
		draw_circle(Vector2(10,y-.7),4.1,Color("1e2226"),true,-1.,true)
	if not is_instance_valid(_proof) or not _proof.visible:return
	var r:=Rect2((_proof.global_position-global_position).round(),_proof.size)
	draw_rect(Rect2(r.position+Vector2(2,3),r.size).grow(7),Color(_ink,.28))
	draw_rect(r.grow(7.),Finish.IVORY if _film else Color("f9f6ee"))
	draw_texture_rect(_picture,r,false)
	draw_rect(r.grow(-.5),Color(_ink,.68),false,1.)
	for corner in [r.position,r.end]:
		var sign_f:=1. if corner==r.position else -1.
		if _film:
			var s:=Vector2.ONE*sign_f
			var u:Vector2=corner-s*7.
			draw_colored_polygon(PackedVector2Array([u,u+Vector2(29,0)*s,u+Vector2(0,29)*s]),_ink)
		else:
			draw_set_transform(corner,-.69)
			draw_rect(Rect2(-22,-8,44,16),Color("c1ad80b0"))
			draw_line(Vector2(-22,-8),Vector2(22,-8),Color.WHITE.darkened(.17))
			draw_set_transform(Vector2.ZERO)
