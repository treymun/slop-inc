extends "res://src/broadcast/Furniture.gd"
## The cable set is a circle. Movable lens, tracking desk, monitor bridge,
## lit elliptical sweep and an open gallery across the back.
const CLOCK := Vector3(.966,.079,-1.79)
const SPHERE := Vector3(.778,-.071,-1.66)
const ROYAL := Color("244898")
const RIM := Color("6796ca")


func compose() -> void:
	# The gallery beyond the backlit acrylic piers.
	block(0,0,-4.67,10,7,.32,Color("132741"))
	for k in 10:
		var x := -3.41+k*.75
		block(x,-.18,-4.,.73,1.63,.07,dye(ROYAL),GLASS)
		block(x-.364,-.18,-3.91,.013,1.61,.054,STEEL,METAL)
		block(x,.521,-3.94,.582,.025,.013,RIM,LAMP)
		if k%3==1 or k in [6,8]: continue
		desk(x,-3.14)
	for i in 9:
		var x := (i-4.)*.76
		block(x,.663,-2.666,.618,.046,.422,COOL,LAMP)
		for j in 3: block(x,.631,-2.784+j*.113,.632,.024,.012,HIDE,METAL)
		for signum in [-1.,1.]:
			block(x+signum*.327,.731,-2.66,.027,.33,.188,STEEL,METAL)
	for i in 3:
		var y := -.477-i*.034
		block(0,y,-1.986,6.991,.012,.03,STEEL if i!=1 else MARK,METAL if i!=1 else SERVICE)
	bridge()
	wall()
	table()
	chair(INK,STEEL,-.118)
	notes(Vector3(.049,TABLE+.003,.359),.15,5)
	screen(Vector3(-.322,TABLE+.006,.346),.15)
	microphone()
	at(Vector3.ZERO)


func desk(x: float, z: float) -> void:
	at(Vector3(x,-.511,z),real(-.6,.7))
	block(0,.0,0,.624,.062,.528,Color("434855"))
	for n in [-1,1]:
		block(n*.141,.082,.017,.059,.141,.086,HIDE)
		block(n*.144,.189,0,.275,.201,.048,CARBON,METAL)
		front(n*.144,.192,.025,.254,.17,dye(COOL),NEON,real(.03,.97))
	block(.03,.229,-.401,.338,.453,.056,HIDE)
	at(Vector3.ZERO)


func arc(x: float, y: float, z: float, radius: float, thickness: float, tint: Color, material: int, span := 1.47, step := 54) -> void:
	var start := Vector3(x-sin(span)*radius,y,z-cos(span)*radius)
	for i in step:
		var th := lerpf(-span,span,float(i+1)/step)
		var end := Vector3(x+sin(th)*radius,y,z-cos(th)*radius)
		bar(start,end,thickness,tint,material)
		start=end


func bridge() -> void:
	for y in [.54,.186,-.177]:
		arc(.0,y,-.04,2.847,.038,RIM,METAL)
	for n in range(-6,7):
		var a := float(n)*.149
		at(Vector3(sin(a)*2.793,.186,-cos(a)*2.793),-a)
		for v in [-1,1]:
			block(0,v*.179,0,.405,.342,.047,HIDE,METAL)
			front(0,v*.179,.025,.392,.321,dye(ROYAL.lightened(.34)),NEON,real(.039,2.99))
	at(Vector3.ZERO)
	for y in [.413,.469,-.476,-.533]:
		arc(0,y,.332,2.483,.033,COOL,6)
	arc(.0,.369,.331,2.483,.045,MARK,SERVICE)
	arc(.0,-.322,.244,2.436,.022,RIM,LAMP)
	for n in [-3,-2,-1,1,2,3]:
		var a := (float(n)+.235)*.272
		var pos := Vector3(sin(a)*2.33,.0,.299-cos(a)*2.33)
		at(pos,-a)
		block(0,0,0,.135,2.43,.14,ROYAL,GLASS)
		block(-.041,0,.081,.026,2.42,.035,STEEL,METAL)
		block(.052,0,.073,.041,2.42,.012,RIM,LAMP)
	at(Vector3.ZERO)


func wall() -> void:
	at(Vector3(-.617,.022,-1.392),.217)
	block(0,0,0,1.053,.658,.137,CARBON,METAL)
	front(.0,.0,.077,1.019,.616,INK,6)
	for j in 11:
		var track := -.31+.052*j
		front(.0,track,.078,1.013,.002,RIM,6)
	for j in range(-7,8):front(.067*j,.0,.079,.001,.613,COOL,6)
	for i in 6:
		loop(Vector3(-.37,.21,.08),Vector3(.36+i*.047,0,0),Vector3(.0,.311+i*.041,0),.003,RIM,LIGHT,19,-1.11,1.227)
	block(-.108,.021,.093,.495,.287,.052,MARK,LIGHT)
	lettering("SNN",Vector3(-.11,.042,.122),.217,Color.WHITE)
	lettering("WORLD  REPORT",Vector3(-.107,-.196,.131),.059,COOL)
	block(-.107,-.269,.091,.921,.021,.022,RIM,LAMP)
	for offset in [-.33,-.016,.259]:
		box(Vector3(.23+offset*.181,.286,.081),Vector3(.013,.088,.011),MARK,SERVICE,.5,Basis(Vector3.BACK,-.48))
	at(Vector3.ZERO)
	# The mechanical longitude arcs pass behind the moving globe.
	for i in 6:
		var rx := .383+.021*i
		loop(SPHERE,Vector3(rx,.17,.08),Vector3(.06,-.34-.034*i,.034),.009,RIM if i%2 else STEEL,6 if i%2 else METAL,64)
	for y in [-.368,-.421]:
		block(.894,y,-1.231,1.374,.023,.045,COOL,6)


func table() -> void:
	for i in 24:
		var a := (i-11.5)*.064
		at(Vector3(sin(a)*1.458,.0,cos(a)*1.458-.939),a)
		block(0,TABLE-.18,-.034,.099,.287,.055,ROYAL,GLASS)
		block(0,TABLE-.037,0,.098,.045,.065,STEEL,METAL)
		block(0,TABLE-.006,.012,.098,.014,.061,COOL,LAMP)
		block(0,TABLE-.089,-.001,.098,.047,.019,MARK,SERVICE)
	at(Vector3.ZERO)
	block(0,TABLE-.021,.289,1.258,.044,.338,Color("547198"),GLASS)
	block(0,TABLE,.264,1.039,.006,.301,Color("304c70"),GLASS)
	for i in [-1.,1.]:
		block(i*.467,TABLE+.003,.294,.025,.009,.278,STEEL,METAL)


func screen(p: Vector3, yaw: float) -> void:
	at(p,yaw)
	block(0,.009,-.069,.254,.013,.154,STEEL,METAL)
	block(0,.013,-.067,.248,.011,.134,CARBON,GLASS)
	var axis := Basis(Vector3.RIGHT,.232)
	box(Vector3(.0,.09,.018),Vector3(.264,.163,.009),Color("374359"),METAL,.5,axis)
	box(Vector3(.0,.089,.025),Vector3(.082,.037,.003),INK,GLASS,.5,axis)
	lettering("SNN",Vector3(.0,.091,.029),.029,COOL)
	at(Vector3.ZERO)


func microphone() -> void:
	at(Vector3(.304,TABLE+.002,.227),.26)
	block(.0,.014,.0,.084,.019,.096,HIDE,METAL)
	block(.0,.025,.00,.045,.006,.008,MARK,SERVICE)
	var end := Vector3(-.154,.195,-.019)
	cable([Vector3(.0,.019,.0),Vector3(-.022,.116,.0),end],.0043,CARBON)
	tube(end,end+Vector3(-.031,.007,-.014),.008,HIDE,0,12,.011)
	tube(end,end+Vector3(-.005,.001,-.002),.009,MARK,SERVICE,12)
	at(Vector3.ZERO)
