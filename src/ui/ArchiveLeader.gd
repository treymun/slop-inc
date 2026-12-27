extends Control
## A service card on an unloaded screen. No invented picture of an
## undiscovered record. On a loaded shelf the card holds its actual print.
const UI := preload("res://src/ui/TapeUI.gd")
var film := false
var cover: Texture2D


func set_card(source: Dictionary, period: bool) -> void:
	film = period
	cover = null
	if not source.is_empty():
		var path := "res://assets/tape_thumbs/" + ("film/" if source.film else "vhs/") + str(source.id) + ".jpg"
		if ResourceLoader.exists(path):
			cover = load(path)
	queue_redraw()


func _draw() -> void:
	var w := floorf(minf(size.x-2.,size.y*4./3.))
	var h := w*.75
	var offset := Vector2(roundf((size.x-w)*.5),roundf((size.y-h)*.5))
	draw_set_transform(offset)
	var card:=Rect2(0,0,w,h)
	draw_rect(card,UI.GLASS)
	if cover:
		draw_texture_rect(cover,card,false)
	elif film:
		draw_rect(card,Color("b59361"))
		draw_rect(card.grow(-6.),Color("32291e"))
		var centre:=card.get_center()
		for j in [1.,.77]:
			draw_arc(centre,h*.39*j,0,TAU,64,Color("c1aa7d"),1.,true)
		draw_line(Vector2(w*.5,8.),Vector2(w*.5,h-8.),Color("c1aa7d"),1.)
		draw_line(Vector2(8.,h*.5),Vector2(w-8,h*.5),Color("c1aa7d"),1.)
		draw_circle(centre,h*.18,Color("32291e"))
		draw_string(UI.STOCK,centre+Vector2(-h*.17,h*.09),"0",HORIZONTAL_ALIGNMENT_CENTER,h*.34,roundi(h*.28),Color("f0d6a7"))
	else:
		var bars:=[Color("d2cfc1"),Color("bca455"),Color("76a8a5"),Color("72905d"),Color("906284"),Color("a9544b"),Color("414e7b")]
		for i in bars.size():
			var x:=float(i)/7.*w
			var bw:=w/7.+.5
			draw_rect(Rect2(x,0,bw,h*.61),bars[i])
			draw_rect(Rect2(x,h*.61,bw,h*.084),bars[6-i] if i%2==0 else UI.GLASS)
			draw_rect(Rect2(x,h*.70,bw,h*.30),Color("232932") if i%2==0 else Color("151a20"))
		draw_rect(Rect2(w*.16,h*.772,w*.68,h*.17),UI.GLASS)
		var px:=clampi(roundi(h*.10),9,17)
		draw_string(UI.NUMBER,Vector2(w*.16,h*.856+px*.37),"STANDBY",HORIZONTAL_ALIGNMENT_CENTER,w*.68,px,UI.BONE)
	draw_rect(card.grow(-1.),Color(UI.BONE,.32),false,1.)
	for side:float in [-1.,1.]:
		var x0:=w*.5+side*(w*.5+10.)
		var x1:=w*.5+side*(size.x*.48)
		if absf(x1-x0)>30.:
			for i in 3:
				draw_line(Vector2(x0,h*.5+float(i-1)*5.),Vector2(x1,h*.5+float(i-1)*5.), Color(UI.GOLD,.31 if film else .15),1.)
	draw_set_transform(Vector2.ZERO)

