extends "res://src/map/city/BlockMesh.gd"
## Shared machine shop. All geometry in metres, tabletop at y = TABLE.
## Keep rigid groups batched. Only things with moving parts become nodes.
const TABLE := -.403
const STEEL := Color("a6b6bc")
const HIDE := Color("141c20")
const CREAM := Color("dbd2bb")
const CARBON := Color("0d1112")
const OAK := Color("75412a")
const GILT := Color("d39b57")
const PORCELAIN := Color("efe8d5")
const WARM := Color("ffd08d")
const VERDE := Color("377668")
const SEA := Color("57ccc1")
const INK := Color("132d48")
const COOL := Color("b8d8f8")
const MARK := Color("de3243")
const UP := Vector3.UP


func roll(p: Vector3, radius: float, depth: float, tone: Color, what := 0, sides := 24) -> void:
	tube(p - Vector3.BACK*depth*.5,p+Vector3.BACK*depth*.5,radius,tone,what,sides)


func loop(center: Vector3, x: Vector3, y: Vector3, r: float, tint: Color, mode := METAL, sides := 32, start := 0., arc := TAU) -> void:
	var prev := center + x*cos(start)+y*sin(start)
	for n in sides:
		var t := start + arc*(n+1)/sides
		var dest := center + x*cos(t)+y*sin(t)
		bar(prev,dest,r,tint,mode)
		prev=dest


func cable(points: PackedVector3Array, r: float, col: Color) -> void:
	var prev := points[0]
	for i in range(1,points.size()):
		bar(prev,points[i],r,col)
		prev = points[i]


func library() -> void:
	# The spines are boards of different widths, bound with foil bands.
	var x := -.62
	for i in 47:
		var h := real(.146,.257)
		var w := real(.014,.074)
		var d := real(.13,.216)
		var c: Color = pick([OAK,VERDE,CREAM,INK,HIDE,Color("632635")])
		block(x+w*.5,h*.5,0,w-.002,h,d,dye(c,.15),ASPHALT)
		for y in [.033,h-.038]:
			block(x+w*.5,y,d*.5,w-.004,.006,.002,dye(GILT),METAL)
		x += w
		if x > .61: break


func notes(pos: Vector3, angle: float, copies := 6) -> void:
	var old := basis
	basis = old * Transform3D(Basis(UP,angle),pos)
	# All three tables share the same hand rest height. Keep the
	# thickness of the packet below the fingertips, regardless of count.
	var top := TABLE+.006-pos.y
	block(0,top*.28,0,.268,top*.56,.197,HIDE,ASPHALT)
	var leaf := top*.44/copies
	for i in copies:
		var rot := angle*.02 + real(-.082,.067)
		box(Vector3(-.012,top-(copies-i-.5)*leaf,.001),Vector3(.251,leaf,.171),dye(CREAM,.09),PAINT,.5,Basis(UP,rot))
	# Lay the pencil on the far edge, clear of the hand on the page.
	var a := Vector3(-.069,top+.00352,.078)
	var b := a+Vector3(.118,.0,.002)
	tube(a,b,.0036,CARBON,METAL,9)
	tube(a,a.lerp(b,.08),.0039,GILT,METAL,9)
	tube(b,b+(b-a)*.086,.0037,GILT,METAL,9,.00027)
	basis=old


func mug(p: Vector3, enamel: Color, band_color: Color) -> void:
	var old := basis
	basis = old * Transform3D(Basis(UP,.33),p)
	post(.0,.0,.0,.084,.038,enamel,GLASS,28,.041)
	post(.0,.0,.084,.087,.042,CREAM,GLASS,28,.042)
	post(.0,.0,.087,.088,.036,Color("30211c"),GLASS,28)
	post(.0,.0,.049,.055,.041,band_color,GLASS,28)
	loop(Vector3(.039,.043,0), Vector3(.025,0,0),Vector3(0,.027,0),.008,enamel,GLASS,18,-1.61,3.22)
	basis=old


func chair(leather: Color, frame: Color, high := .032) -> void:
	var h := high+.51
	var middle := Vector3(0,high-h*.5,-.189)
	var tilt := Basis(Vector3.RIGHT,-.10)
	box(middle,Vector3(.405,h,.09),leather,0,.5,tilt)
	for signum in [-1.,1.]:
		var a := middle + Vector3(signum*.196,-h*.47,.019)
		var b := middle + Vector3(signum*.215,h*.45,-.023)
		tube(a,b,.032,leather,0,11)
		tube(a+Vector3(0,0,-.049),b-Vector3(0,0,.044),.017,frame,METAL,9)
	for i in 5:
		box(middle+Vector3(-.158+i*.079,.0,.041),Vector3(.074,h*.97,.016),dye(leather),0,.5,tilt)


func clock(p: Vector3, radius: float, period: bool) -> void:
	roll(p,radius,.038,GILT if period else STEEL,METAL,56)
	roll(p+Vector3(0,0,.021),radius*.94,.013,Color("222622"),0,48)
	roll(p+Vector3(0,0,.032),radius*.90,.009,CREAM if period else Color("edfafd"),6,48)
	for i in 60:
		var angle := i*TAU/60.
		var x := Vector3(sin(angle),cos(angle),.0)
		bar(p+x*(.83*radius)+Vector3(0,0,.04),p+x*radius*(.68 if i%5==0 else .765)+Vector3(0,0,.04),
			radius*(.044 if i%5==0 else .014),CARBON,0)
	roll(p+Vector3(0,0,.051),.032*radius,.017,HIDE,METAL)


func meter(p: Vector3, w: float, h: float, brass: Color) -> void:
	box(p,Vector3(w,h,.036),HIDE,METAL)
	var mid := p+Vector3(0,-h*.18,.021)
	box(p+Vector3(0,0,.018),Vector3(w*.907,h*.87,.004),WARM,LIGHT)
	for j in 17:
		var theta := (j-8.)*.117
		var d := Vector3(sin(theta),cos(theta),0)*h*.52
		bar(mid+d*.93,mid+d, .0022 if j%4==0 else .001, HIDE if j<13 else MARK)
	bar(mid+Vector3(0,0,.002),mid+Vector3(w*real(-.21,.26),h*.413,.003),.0018,HIDE)
	roll(mid+Vector3(0,0,.004),h*.059,.003,brass,METAL,12)


func street(panes: int, distance: float) -> void:
	for j in panes:
		var x := (j-float(panes-1)*.5)*.379
		var y := real(-.24,.44)
		block(x,y-.86,distance+real(-.73,.3),real(.27,.61),1.72,.202,dye(INK),CITY,real(1.,48.))
		if j%3==1:
			post(x,distance+.18,y-.002,y+.127,.011,STEEL,METAL)
			post(x,distance+.18,y+.134,y+.147,.01,MARK,LAMP)


func bay(x: float, y: float, z: float, w: float, h: float, tint: Color) -> void:
	for i in 4:
		block(x+w*(i/3.-.5),y,z,.022,h,.058,HIDE,METAL)
		if i==1 or i==2: continue
		block(x,y+h*(.5-i/6.),z,w,.028,.043,HIDE,METAL)
	block(x,y-h*.5,z,w+.13,.052,.17,tint,ASPHALT)


func lettering_band(title: String, p: Vector3, type_size: float, bg: Color, fore: Color, half: float) -> void:
	box(p, Vector3(half*2.,type_size*1.42,.021),bg,6)
	lettering(title,p+Vector3(.0,.0,.012),type_size,fore,true)
