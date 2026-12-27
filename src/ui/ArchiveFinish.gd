extends RefCounted
## Inexpensive, deterministic materials for the recording room. Static
## 256-pixel grain samples are shared by every visible sleeve and plinth.
const UI := preload("res://src/ui/TapeUI.gd")
const PAPER := 0
const WOOD := 1
const CLOTH := 2
const STEEL := 3
const VULCANITE := 4
const BRASS := 5
const LABEL := 6
const OXIDE := Color("802f20")
const INK := Color("362616")
const GILT := Color("ebc784")
const IVORY := Color("f6e6bf")
const STENCIL := Color("cfd9dd")
const EDGE := Color("738088")
const TUNGSTEN := Color("ffc468")
const DEPTH := Color("080d10")
const RESIN := Color("1d252a")
const BASE := [Color("e7d3a9"),Color("4a2c1c"),Color("786044"),Color("303b43"),Color("1d2429"),Color("b28948"),Color("dedacd")]
static var _surfaces := {}


static func stock(index: int) -> Texture2D:
	if _surfaces.has(index):return _surfaces[index]
	var seed := RandomNumberGenerator.new()
	seed.seed=790+index*77
	var img:=Image.create(256,128,false,Image.FORMAT_RGB8)
	var base:Color=BASE[index]
	# Grain follows the cutting or rolling direction. Match the repeat
	# across the board ends, including the long undulations of the oak.
	var wave:=PackedFloat32Array()
	for x in 256:
		wave.append(sin(x*TAU/256.)*.97 + .38*sin(x*TAU/128.))
	for y in 128:
		var hair:=seed.randfn(0.,.007)
		var boost:=.006*sin(y*TAU/64.)
		for x in 256:
			var tone:=seed.randfn(0.,.016)
			match index:
				WOOD:
					var grain:=float(y)+wave[x]*.72
					tone+=.012*sin(grain*TAU/8.)+.023*sin(grain*TAU/32.)+.012*cos(grain*TAU/4.)
					tone+=.007*cos(grain*TAU/64.+wave[x]*2.)+hair+boost
				PAPER, LABEL:
					tone+=boost+.004*cos(x*.09817+y*.2454)+hair*.25
					if x%11==0 and y%3==0:tone+=.010
				CLOTH:
					tone+=(.032 if (x+y)%3==0 else -.008) + (.015 if x%4==0 else 0.)
				STEEL, BRASS:
					tone=hair*1.46+tone*.48+.006*wave[x]+boost
				VULCANITE:
					tone*=.77
			img.set_pixel(x,y,Color(base.r+tone,base.g+tone*.92,base.b+tone*.86))
	var texture:=ImageTexture.create_from_image(img)
	_surfaces[index]=texture
	return texture


static func paint(c: CanvasItem, rect: Rect2, stock_id: int, tone := Color.WHITE) -> void:
	c.draw_texture_rect(stock(stock_id),rect,true,tone)


static func bevel(c: CanvasItem, r: Rect2, top: Color, bottom: Color, width := 1.) -> void:
	var q:=r.grow(-width*.5)
	c.draw_polyline(PackedVector2Array([Vector2(q.position.x,q.end.y),q.position,Vector2(q.end.x,q.position.y)]),top,width)
	c.draw_polyline(PackedVector2Array([Vector2(q.position.x,q.end.y),q.end,Vector2(q.end.x,q.position.y)]),bottom,width)


static func screw(c: CanvasItem, pt: Vector2, brass: bool, slant:=.64, radius:=4.) -> void:
	var light:=Color("e1bc72") if brass else Color("8998a1")
	var middle:=Color("92652f") if brass else Color("45525b")
	var shade:=Color("392012") if brass else Color("0c1318")
	c.draw_circle(pt+Vector2(0,.9),radius+1.1,Color(0,0,0,.55),true,-1.,true)
	c.draw_circle(pt,radius,middle,true,-1.,true)
	c.draw_arc(pt,radius-.55,-2.8,-.24,12,light,1.,true)
	var tip:=Vector2.RIGHT.rotated(slant)*(radius*.72)
	c.draw_line(pt-tip,pt+tip,shade,1.4,true)


static func groove(c: CanvasItem, box: Rect2, film: bool) -> void:
	# A full-width lip and a narrow undercut mark the edge of a shelf.
	if film:
		paint(c,box,WOOD)
		bevel(c,box,Color("9e6c42"),Color("22150e"))
		c.draw_rect(Rect2(box.position+Vector2(0,2),Vector2(box.size.x,2)),Color("b2844c"))
	else:
		paint(c,box,STEEL)
		bevel(c,box,Color("68737d"),Color("060b0f"))
		c.draw_rect(Rect2(box.position+Vector2(0,2),Vector2(box.size.x,2)),Color("1c272d"))


static func cap(c: Control, film: bool, lit: bool, sunken: bool, over: bool, focus: bool, disabled: bool) -> Color:
	var r:=Rect2(Vector2.ZERO,c.size)
	var face:=r.grow(-1.)
	var colour:=INK if film else STENCIL
	if sunken: face.position.y+=1.
	c.draw_rect(r,Color("160f0a") if film else Color("080d10"))
	if film:
		if lit:
			paint(c,face,BRASS,Color("fff3de"))
			c.draw_rect(face,Color(Color("f6cf79"),.45))
		else:
			paint(c,face,WOOD,Color("e6cbba"))
			colour=IVORY
		bevel(c,face,Color("e7c285"),Color("51371c"),1.)
		c.draw_rect(face.grow(-3),Color(Color("694925"),.8) if lit else Color(Color("9c7950"),.7),false,1.)
	else:
		var tone:=Color("c8cdd0") if not disabled else Color("93999b")
		paint(c,face,VULCANITE if sunken else STEEL,tone)
		bevel(c,face,Color("7e8e97"),Color("161d21"),1.)
		c.draw_rect(Rect2(2,r.size.y-4,r.size.x-4,2),Color("11191d"))
		if lit:
			colour=TUNGSTEN
			var w:=minf(38.,face.size.x*.56)
			c.draw_rect(Rect2(floorf((r.size.x-w)*.5),2,w,2),TUNGSTEN)
			c.draw_rect(Rect2(floorf((r.size.x-w)*.5),4,w,2),Color(TUNGSTEN,.16))
	if over and not disabled:
		c.draw_rect(face,Color(1,1,1,.12))
	if focus:
		c.draw_rect(r.grow(1.),UI.BONE,false,2.)
	if disabled:
		c.draw_rect(r,Color(0,0,0,.30))
		return Color("a59e91") if film else Color("9eabb1")
	return colour

