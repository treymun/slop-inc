extends "res://src/broadcast/Furniture.gd"
## The downstairs stream. A glass stairwell, hand made acoustic treatment
## and a working boom elbow kept clear of the host's line to camera A.
const CLOCK := Vector3(-.306,.193,-1.146)
const CORAL := Color("ff654c")
const BLIND := Color("18292c")
const PLASTER := Color("504537")
const DUSK := Color("193849")
const TEA := Color("ad674a")


func compose() -> void:
	block(0,0,-3.812,6,3,.141,DUSK,6)
	street(14,-2.91)
	bay(.584,.028,-1.67,1.298,1.33,Color("8a6346"))
	block(-1.263,.016,-1.613,2.52,2.142,.078,BLIND)
	for j in 16:
		box(Vector3(.583,.547-j*.033,-1.596),Vector3(1.278,.021,.052),dye(HIDE),METAL,.5,Basis(Vector3.RIGHT,.68))
	for j in [0,1]:
		var x := .218+.759*float(j)
		post(x,-1.527,-.206,.635,.0031,CREAM)
		post(x,-1.527,-.221,-.196,.006,STEEL,METAL)
	for j in 2:
		block(.641,-.466+j*.12,-1.037,1.529,.117,.036,BLIND)
	block(.55,.044,-1.494,.049,1.441,.093,HIDE,METAL)
	wire(Vector3(.017,.301,-1.325),Vector3(1.158,.288,-1.149),.423,.005,CARBON)
	for j in 14:
		var u := (j+.5)/14.
		var x := .017+1.141*u
		var y := .3-.012*u-1.69*u*(1.-u)
		var z := -1.325+.176*u
		post(x,z,y-.031,y,.004,CARBON)
		post(x,z,y-.057,y-.031,.013,WARM if j%3 else CORAL,LAMP,8,.008)
	pinboard()
	shelves()
	listener()
	frontdesk()


func shelves() -> void:
	at(Vector3(-.776,-.316,-1.203),.123)
	for i in [-1.,1.]:
		block(i*.438,.08,0,.061,1.901,.257,OAK,ASPHALT)
		block(i*.427,.08,.137,.021,1.933,.013,CREAM,METAL)
	for i in 5:
		var y := -.418+i*.392
		block(.0,y,.016,.877,.047,.323,PLASTER,ASPHALT)
		if i==0:continue
		block(.0,y-.029,-.083,.819,.011,.02,CORAL,LAMP)
		block(.0,y-.061,.145,.866,.057,.093,Color("342619"),ASPHALT)
	block(-.337,.173,-.033,.113,.323,.164,Color("232327"))
	roll(Vector3(-.33,.187,.054),.053,.016,STEEL,METAL)
	roll(Vector3(-.33,.186,.065),.044,.016,HIDE)
	block(.013,.172,.0,.534,.258,.049,CARBON,METAL)
	front(.013,.172,.026,.503,.224,SEA,NEON,.484)
	block(.226,.0,.032,.112,.084,.144,HIDE,METAL)
	at(Vector3(-.63,.002,-1.054),.123)
	lettering_band("LISTEN",Vector3(0,.0,.0),.055,CARBON,WARM,.198)
	# Cassettes and a parcel for the courier.
	for j in 14:
		var x := -.527+j*.023
		block(x,.184,.024,.021,.19,.128,dye(pick([HIDE,CREAM,TEA])),ASPHALT)
		block(x,.236,.094,.017,.029,.002,CREAM,PAINT)
	block(.011,.171,.019,.288,.171,.162,TEA)
	front(.011,.171,.101,.084,.059,CREAM,PAINT)
	at(Vector3(-.764,-.708,-1.131),.123)
	library()
	at(Vector3.ZERO)
	clock(CLOCK,.111,false)


func pinboard() -> void:
	at(Vector3(-.123,-.035,-1.421),-.091)
	block(.0,.0,0,.587,.759,.061,OAK,ASPHALT)
	for j in 18:
		var p := Vector3(real(-.19,.207),real(-.25,.266),.035+j*.004)
		box(p,Vector3(.109,.151,.003),dye(CREAM,.216),PAINT,.5,Basis(Vector3.BACK,real(-.34,.39)))
		roll(p+Vector3(.0,.045,.003),.007,.009,MARK,METAL,7)
		if j%4==3: front(p.x,p.y,p.z+.002,.072,.079,dye(DUSK),CITY,real(.01,.98))
	at(Vector3.ZERO)


func listener() -> void:
	at(Vector3(.664,-.425,-.838),-.37)
	# CRT return and a stack of empty cases by the shade.
	block(.0,.0,.0,.827,.061,.464,OAK,ASPHALT)
	block(-.132,.211,.0,.394,.381,.289,Color("383333"),GLASS)
	block(-.136,.247,.142,.363,.253,.082,CARBON,METAL)
	front(-.136,.247,.184,.342,.234,Color("a9c499"),NEON,.216)
	for r in range(8):front(-.157,.065+.005*r,.145,.143,.002,CARBON)
	for x in [-.037,.006]:
		roll(Vector3(x,.087,.15),.016,.021,STEEL,METAL,12)
	for i in 4:
		box(Vector3(.209,.049+i*.034,.106),Vector3(.197,.032,.139),dye(TEA,.7),0,.5,Basis(UP,real(-.22,.34)))
		block(.198,.049+i*.034,.19,.106,.012,.003,CREAM,PAINT)
	post(.222,-.017,.018,.469,.011,STEEL,METAL)
	post(.222,-.017,.028,.066,.118,STEEL,METAL,24,.046)
	post(.222,-.017,.315,.498,.121,WARM,LAMP,24,.081)
	for y in [.312,.496]:
		post(.222,-.017,y,y+.009,.125 if y<.46 else .086,HIDE,METAL,24)
	at(Vector3.ZERO)


func frontdesk() -> void:
	chair(Color("153535"),CARBON,.0)
	block(.0,TABLE-.029,.372,2.03,.047,.504,Color("613b2e"),ASPHALT)
	block(.0,TABLE-.003,.301,1.002,.007,.332,BLIND)
	notes(Vector3(.128,TABLE+.0005,.374),.197,4)
	mug(Vector3(.414,TABLE,.216),TEA,CREAM)
	at(Vector3(.247,TABLE,.294),-.216)
	block(.0,.005,.0,.114,.01,.121,CARBON,METAL)
	block(.0,.069,-.003,.021,.121,.008,STEEL,METAL)
	var tilt := Basis(Vector3.RIGHT,-.154)
	box(Vector3(.0,.142,.0),Vector3(.089,.171,.012),SEA,GLASS,.5,tilt)
	box(Vector3(.0,.142,.005),Vector3(.084,.162,.014),HIDE,METAL,.5,tilt)
	for i in 2: roll(Vector3(.025,.182+i*.021,.016-i*.003),.009,.006,INK,GLASS,11)
	for i in 3:
		box(Vector3(-.017,.128-.008*i,.016),Vector3(.03,.004,.002),WARM if i%2 else SEA,LAMP,.5,tilt)
	at(Vector3(-.272,TABLE+.01,.392),.21)
	block(.0,.004,.0,.214,.019,.148,HIDE,METAL)
	for j in 5:
		for i in 5:
			var x := i*.034-.074
			var z := j*.026-.056
			block(x,.016,z,.027,.012,.018,pick([CREAM,CARBON,STEEL,TEA]),GLASS)
			if (i+j)%4==1:block(x,.024,z,.016,.004,.009,SEA,LAMP)
	at(Vector3.ZERO)
	microphone()


func microphone() -> void:
	var root := Vector3(-.623,TABLE,.221)
	var joint := Vector3(-.468,.032,.251)
	var tip := Vector3(-.196,-.159,.246)
	for dz in [-.009,.009]:
		var offset := Vector3(0,0,dz)
		for h in [-.009,.009]:
			var above := offset+Vector3(h,.8*h,.0)
			bar(root+above,joint+above,.007,HIDE,METAL)
			bar(joint+above,tip+above,.008,CARBON,METAL)
		bar(root+offset,joint+offset,.004,STEEL,METAL)
		for p in [root,joint,tip]:
			roll(p,.019,.023,HIDE,METAL,16)
			roll(p+Vector3(.0,.0,.015),.008,.005,STEEL,METAL,10)
	wire(joint,tip,.056,.0042,HIDE)
	wire(root,joint,.082,.005,HIDE)
	var aim := Vector3(.311,.602,-.312).normalized()
	tube(tip-aim*.043,tip+aim*.089,.033,HIDE,METAL,18)
	tube(tip+aim*.057,tip+aim*.119,.035,CARBON,STONE,21,.029)
	tube(tip+aim*.115,tip+aim*.128,.031,HIDE,STONE,19,.014)
	for j in 5:
		var h := .045+.004*j
		tube(tip+aim*h,tip+aim*(h+.002),.035,SEA if j==1 else STEEL,LAMP if j==1 else METAL,20)
	tube(tip-aim*.051,tip-aim*.041,.026,CORAL,SERVICE,16)
	cable([tip-aim*.051,tip-aim*.086,Vector3(-.287,-.221,.2),Vector3(-.352,-.049,.27)],.005,CARBON)
