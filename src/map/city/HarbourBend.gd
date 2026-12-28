extends "res://src/map/city/PlaceKit.gd"
## Looking back on the near shore, past the street. Local +X extends
## along the returning pier, +Z towards the observer. The land turns
## into the water at a different point on each harbour.
const WOOD:=30
const TILE:=31
const STUCCO:=33
const ROCK:=34
const CORAL:=Color("bb674b")
const SHELL:=Color("efdfbd")
const CLAY:=Color("ba9164")
const ROUGE:=Color("973e2a")
const PINE:=Color("895236")
const FIR:=Color("275b4c")
const REEF:=Color("286176")
const OLD_BRASS:=Color("c18732")
const CLIFF:=Color("67604f")
const BARK:=Color("4b382c")
const DARK_GREEN:=Color("3f5a32")
const CREAM:=Color("d2b888")
const SKY:=Color("76979c")
const SLATE:=Color("384651")


func build(profile:Dictionary,quality:bool) -> void:
	scheme(profile)
	fine=quality
	random.seed=info.seed+419
	at(Vector3(-5.,.0,53.),PI)
	block(-17.113,-.641,-11.663,36.373,1.274,41.661,CLIFF)
	for j in 4:
		post(.631,7.713-4.639*j,-1.53,.721,.281,PINE,WOOD,7)
		post(.631,7.713-4.639*j,.614,.743,.299,SLATE,METAL,7)
	match str(info.region):
		"aus":sandstone_sheds()
		"cbn":kingston()
		"civ":lagoon()
		"dnk":copenhagen()
		"gha":castle_hill()
		"gin":radio_shore()
		"gul":glass_quay()
		"guy":river_church()
		"lbn":east_port()
		"phl":fort()
		"sdn":confluence()
		"ssd":river_service()


func headland(x:float,z:float,r:float,h:float,tint:Color) -> void:
	for i in 6:
		var u:=i*1.207
		post(x+r*cos(u)*.42,z+r*sin(u)*.46,-3.,h*real(.437,1.),real(.496,.916)*r,dye(tint,.14),ROCK,8,r*real(.18,.36))


func quay(start:float,end:float,z:float,deep:float,tint:Color) -> void:
	block((start+end)*.5,-.823,z-deep*.5,end-start,1.979,deep,tint)
	block((start+end)*.5,.21,z,end-start,.413,.861,SHELL)
	var n:=maxi(3,ceili((end-start)/4.67))
	for j in n:
		var x:=lerpf(start,end,(j+.5)/n)
		block(x,-.576,z+.437,.473,2.41,.423,BARK,WOOD)
		post(x,z+.379,.637,.838,.32,IRON,METAL,7)


func pine_shed(x:float,z:float,h:float,w:float,body:Color,top:Color) -> void:
	var end:=h+w*.379
	block(x,h*.5,z-4.22,w,h,8.51,body,WOOD)
	var e:=Vector3(x,end,z+.481)
	var l:=e+Vector3.FORWARD*9.886
	face(Vector3(x-w*.5,h,z+.036),e,Vector3(x+w*.5,h,z+.036),Vector3(x+w*.5,h,z+.036),body,WOOD)
	bar(e,l,.24,top)
	for s in [-1.,1.]:
		var p:=Vector3(x+s*w*.552,h-.063,z+.472)
		var q:=p+Vector3.FORWARD*9.893
		face(e,l,q,p,top,TILE)
		bar(p,e,.154,SHELL)
		bar(p,q,.243,top)
		block(x+s*w*.457,h*.514,z+.133,.274,h,.376,SHELL)
		front(x+s*w*.249,h*.628,z+.091,w*.323,h*.54,DARK,CITY,1.13+floorf(h/4.))
	front(x,1.543,z+.193,w*.458,3.102,SLATE)
	block(x,3.213,z+.194,w*.507,.18,.375,SHELL)


func spire(x:float,z:float,h:float,diameter:float,wall:Color,top:Color) -> void:
	block(x,h*.5,z,diameter,h,diameter,wall)
	var r:=diameter*.5
	for u in [-1.,1.]:
		front(x+u*r*.47,h*.84,z+r+.031,diameter*.213,h*.198,SLATE)
		block(x+u*r*.96,h*.5,z+r,.164,h,.23,wall.lightened(.124))
	block(x,h,z,diameter*1.107,.476,diameter*1.107,SHELL)
	post(x,z,h+.213,h*1.311,r*1.527,top,METAL,4,r*.491)
	post(x,z,h*1.303,h*1.816,r*.611,top,METAL,7,.093)
	post(x,z,h*1.766,h*1.881,.093,OLD_BRASS,METAL,6)


func trees(x:float,z:float,n:int,broad:bool=false) -> void:
	for i in n:
		var q:=x+i*3.022
		var y:=real(4.731,10.413)
		var p:=Vector3(q,y,z+.721*sin(i*1.914))
		tube(Vector3(q,.0,z),p,.23,BARK,WOOD,6,.13)
		if broad:
			for j in 5:
				var b:=p+Vector3(real(-1.993,1.947),real(-1.31,.87),real(-.59,1.453))
				tube(b,b+Vector3.UP*real(1.13,2.527),real(1.743,2.63),dye(DARK_GREEN,.247),LEAF,6,.744)
		else:
			for j in 12:
				var a:=j*2.39996
				var dir:=Vector3(cos(a),.0,sin(a))
				var c:=p+dir*1.677+Vector3.UP*real(.577,1.551)
				var b:=p+dir*real(1.921,3.249)+Vector3.DOWN*real(.143,1.723)
				var s:=dir.cross(Vector3.UP)*.473
				face(p,c+s,b,c-s,dye(DARK_GREEN,.413),LEAF)


func crane(x:float,z:float,height:float,reach:float,tint:Color) -> void:
	var foot:=Vector3(x,.134,z)
	var head:=Vector3(x,height,z)
	var end:=head+Vector3(reach,.0,.0)
	var hook:=end.lerp(head,.274)
	var top:=head+Vector3.UP*5.141
	for i in 3:
		var d:=Vector3(cos(i*TAU/3.),.0,sin(i*TAU/3.))
		bar(foot+d*1.257,head+d*.817,.253,tint)
		bar(head+d*.816,top,.139,tint)
	for j in 8:
		var y:float=j*height/8.
		var p:=Vector3(x-.886,y,z+.253)
		var q:=p+Vector3(1.773,height/8.,.0)
		bar(p,q,.148,tint)
		bar(p+Vector3.RIGHT*1.773,q-Vector3.RIGHT*1.773,.126,tint)
		block(x,y,z,2.123,.139,1.876,tint)
	var counter:=head-Vector3.RIGHT*reach*.38
	bar(counter,end,.436,tint)
	bar(top,end,.106,IRON)
	bar(top,counter,.121,IRON)
	box(counter-Vector3.UP*.471,Vector3(2.391,1.944,2.166),SLATE)
	wire(hook,hook-Vector3.UP*(height*.61),.0,.094,IRON)
	box(hook-Vector3.UP*(height*.613),Vector3(1.176,.914,.972),ROUGE)


func skyline(x:float,z:float,height:float,width:float,tint:Color) -> void:
	block(x,height*.5,z-5.64,width,height,11.247,tint)
	block(x,height,z-5.64,width+.576,.791,11.476,SHELL)
	var floors:=clampf(floorf(height/3.374),2.,19.)
	front(x,height*.537,z+.031,width*.831,height*.86,GLASSY,CITY,floors+.561)
	for i in range(1,int(floors)):
		var y:=height*i/floors
		block(x,y,z+.13,width+.235,.196,.343,tint)
	block(x,height+.983,z-4.893,width*.44,1.991,6.604,SLATE)


func sandstone_sheds() -> void:
	quay(-1.,14.231,-1.853,21.767,CLIFF)
	for j in 6:
		pine_shed(-23.312+6.061*j,-3.281,6.417+.819*(j%2),6.066,dye(CREAM),SLATE)
	headland(14.,-84.,56.,30.457,Color("485952"))
	trees(14.221,-42.121,9,true)
	if historic:
		post(10.732,-5.531,.0,22.944,.372,PINE,WOOD,8,.109)
		block(10.732,19.711,-5.524,9.119,.173,.184,SLATE)
		for i in 8:
			var p:=Vector3(7.417+.967*i,19.683,-5.51)
			bar(p,p-Vector3.UP*5.87,.041,IRON)
			var q:=p-Vector3.UP*(1.3+.321*(i%4))
			face(q,q+Vector3.RIGHT*.826,q+Vector3(.67,-.819,.271),q-Vector3.UP*.831,ROUGE if i%3 else REEF,SAIL)
	else:
		crane(-13.442,-9.346,18.71,21.721,ROUGE)
		crane(9.263,-4.67,14.136,12.671,OLD_BRASS)
		spire(-3.631,-21.11,11.61,3.657,SHELL,FIR)


func kingston() -> void:
	headland(23.,-81.,57.,32.,Color("536369"))
	quay(-4.,19.,-4.,21.,CLAY)
	for i in 5:
		pine_shed(-22.+i*6.031,1.921,5.681+i*.471,6.023,[CORAL,REEF,SHELL,CREAM,FIR][i],ROUGE)
	trees(3.16,-9.321,5)
	# Clock turret above the market.
	block(-4.61,10.914,-5.279,4.737,12.641,4.737,CREAM)
	block(-4.61,16.871,-5.279,5.437,.412,5.423,SHELL)
	post(-4.61,-5.279,17.032,20.041,3.71,SLATE,STONE,4,.473)
	tube(Vector3(-4.61,14.331,-2.974),Vector3(-4.61,14.331,-2.71),1.821,Color("eee3c8"),STONE,17)
	bar(Vector3(-4.61,14.331,-2.467),Vector3(-5.21,13.89,-2.467),.14,DARK)
	bar(Vector3(-4.61,14.331,-2.467),Vector3(-4.379,15.42,-2.467),.149,DARK)


func lagoon() -> void:
	quay(-4.,14.,-2.,28.,GREY)
	for i in 6:
		var h:=real(11.831,26.131)
		skyline(-26.682+i*7.131,-5.712-real(.0,7.813),h,7.121,dye(SHELL))
	# Low continuous bridge, rising through the centre on paired piers.
	for i in 11:
		var u:=i*.1
		var p:=Vector3(7.+i*9.961,4.77+sin(u*PI)*4.396,-4.-i*2.871)
		var q:=Vector3(7.+(i+1)*9.961,4.77+sin((u+.1)*PI)*4.396,-6.871-i*2.871)
		bar(p,q,1.343,Color("bcb9ae"))
		bar(p+Vector3.UP*.883,q+Vector3.UP*.883,.136,SLATE)
		block(p.x,p.y*.5-.871,p.z,.877,p.y+1.819,3.148,GREY)
		var tip:=p+Vector3.UP*3.834
		bar(p,tip,.079,IRON)
		box(tip,Vector3(.781,.176,.321),GLINT,LAMP,.414)
	headland(57.,-67.,47.,7.47,DARK_GREEN)
	trees(22.141,-45.,16,true)


func copenhagen() -> void:
	quay(-8.,29.,-4.,16.,CLIFF)
	for i in 8:
		var h:=real(9.114,13.333)
		pine_shed(-23.873+6.487*i,-5.271,h,6.462,[CORAL,SHELL,FIR,OLD_BRASS,REEF,CLAY,ROUGE,CREAM][i],SLATE)
	spire(3.077,-12.619,18.394,5.871,CLAY,FIR)
	# Moored sailing masts with topsails struck.
	for i in 3:
		var a:=Vector3(7.432+i*5.641,.617,5.31-.817*i)
		var b:=a+Vector3(.319*i,13.417+3.413*i,-.171)
		tube(a-Vector3.UP*2.211,b,.149,BARK,WOOD,8,.067)
		wire(b,a-Vector3.RIGHT*5.371,.239,.058,SLATE)
		wire(b,a+Vector3.RIGHT*5.314,.24,.058,SLATE)
		for k in 3:
			var c:=b-Vector3.UP*(1.972+k*3.712)
			var end:=Vector3(2.131+.482*k,.0,.48)
			bar(c-end,c+end,.133,BARK)
			bar(c-end+Vector3.UP*.163,c+end+Vector3.UP*.153,.279,CREAM,SAIL)
	block(12.731,-.171,4.563,24.113,2.371,5.321,BARK,WOOD)
	block(12.731,.874,4.563,24.441,.212,5.649,SHELL)


func castle_hill() -> void:
	# Coast fort on a red stone bluff, the boat ramp below the wall.
	headland(13.161,-21.416,25.344,5.563,Color("964f37"))
	block(9.431,6.92,-12.611,34.861,9.224,13.217,SHELL,STUCCO)
	for s in [-1.,1.]:
		var x:float=9.431+15.311*s
		post(x,-6.713,1.677,12.388,4.832,SHELL,STONE,7,3.891)
		post(x,-6.713,12.357,13.247,4.127,CREAM,STONE,7)
	for i in range(9):
		var x:=9.431+2.39*(i-4)
		front(x,9.879,-5.971,.656,1.113,DARK)
		block(x,11.941,-6.211,1.572,1.241,.873,SHELL)
	block(14.617,13.661,-13.831,7.431,4.671,5.244,SHELL)
	block(14.617,15.77,-13.831,8.591,.783,5.641,ROUGE,TILE)
	trees(-17.623,-12.411,4)
	for i in 7:
		var k:=i*1.17
		block(-2.17+k,-2.11+.614*i,1.744-k*.814,4.637,4.391,3.519,CLIFF)
	for i in 4:pine_shed(-24.327+6.147*i,1.887,4.131,6.134,CLAY,SLATE)


func radio_shore() -> void:
	quay(-6.,11.,-3.,18.,CLAY)
	trees(1.117,-7.413,7)
	headland(26.674,-32.881,27.611,6.187,DARK_GREEN)
	trees(12.887,-26.763,9,true)
	for i in 5:
		var x:float=-23.329+i*6.614
		pine_shed(x,-6.47,real(4.,8.),6.627,CREAM if i%2 else CORAL,ROUGE if i%3 else FIR)
		for s in [-1.,1.]:
			post(x+3.11*s,-3.167,.0,3.374,.113,SHELL,WOOD,7)
		block(x,3.484,-4.41,6.718,.217,3.476,CREAM,WOOD)
	var a:=Vector3(-6.213,3.081,-17.69)
	var b:=a+Vector3.UP*37.711
	for s in [-1.,1.]:
		var foot:Vector3=a+Vector3.RIGHT*(2.619*s)
		tube(foot,b,.217,SLATE,METAL,6,.056)
		wire(foot-Vector3.RIGHT*16.332*s,b,.351,.068,SLATE)
		for i in 7:
			var u:=i*.133
			var p:=foot.lerp(b,u)
			var q:Vector3=(a-Vector3.RIGHT*(2.619*s)).lerp(b,u+.131)
			bar(p,q,.167,ROUGE if i%2 else SHELL)
	for n in 4:
		var p:=b-Vector3.UP*(3.477+n*3.711)
		tube(p,p+Vector3(.786,.44,1.718),.344,SHELL,METAL,10,1.453)
	post(b.x,b.z,b.y-.233,b.y+.317,.33,RED,BEACON,8)


func glass_quay() -> void:
	quay(-9.,24.,-3.,37.,SLATE)
	for i in 13:
		var x:= -32.223+i*6.771
		var h:=real(15.137,38.711)
		var tint:=SKY if i%3==1 else CREAM
		skyline(x,-27.641-real(.0,5.171),h,6.638,dye(tint,.317))
	for i in 3:
		var x:= -21.631+16.933*i
		var stages:int=[5,9,7][i]
		for n in stages:
			var size:=13.487-.972*n
			var h:=9.71*n+.121
			var z:= -16.761+.281*n
			post(x,z,h,h+9.845,size*.511,REEF if i%2 else GLASSY,GLASS,11,size*.497,.361)
			post(x,z,h+9.614,h+9.986,size*.528,SHELL,METAL,11,size*.521)
			for k in 6:
				var phi:=PI*k/5.
				post(x+cos(phi)*size*.496,z+sin(phi)*size*.493,h,h+9.762,.161,SKY,METAL,6)
		post(x,-16.761+.281*stages,9.71*stages,9.71*stages+14.173,1.518,CHALK,METAL,9,.043)
	trees(-18.4,-4.61,12)
	# Sloping pale roof over the launch steps.
	for j in 9:
		var x:=4.362+j*1.736
		var p:=Vector3(x,6.347,-3.971)
		var q:=p+Vector3(3.927,-.732,4.1)
		face(p,q,q+Vector3.RIGHT*1.849,p+Vector3.RIGHT*1.849,SHELL,SAIL)
		post(x,-3.991,.0,p.y+.216,.138,SLATE,METAL,8)


func river_church() -> void:
	quay(-4.,21.,-6.,27.,CLIFF)
	for i in 6:
		var x:float=-19.091+i*6.214
		var h:float=6.39+1.431*(i%3)
		pine_shed(x,-10.117,h,6.199,[SKY,SHELL,CLAY,CORAL,FIR,SKY][i],ROUGE)
		for j in 2:
			var y:float=2.813+j*2.741
			block(x,y,-8.304,6.341,.237,3.65,SHELL,WOOD)
			for k in 7:
				post(x+(k-3)*1.03,-6.676,y-2.747,y+.047,.066,FIR,WOOD,7)
	trees(15.871,-13.814,7)
	pine_shed(-4.983,-26.441,13.241,18.712,SHELL,SLATE)
	spire(-4.983,-24.674,18.231,5.43,SHELL,SLATE)
	for side in [-1.,1.]:spire(-4.983+7.47*side,-23.761,9.621,2.271,SHELL,SLATE)
	# A timber store with paired broad arches at the end of the wharf.
	block(6.176,.184,1.473,16.11,.413,6.176,BARK,WOOD)
	for j in 7:
		post(.0+j*2.328,4.31,-1.931,.87,.214,PINE,WOOD,7)
	block(6.31,4.389,1.421,15.477,.358,5.749,FIR,TILE)
	for j in 5:
		post(-.91+j*3.572,4.093,.274,4.281,.177,BARK,WOOD,8)
		if j!=4:
			arch(.86+j*3.572,3.283,4.139,1.813,.897,BARK,CREAM,WOOD,.44,.123,true)


func east_port() -> void:
	quay(-2.,13.,-8.,29.,CREAM)
	headland(28.143,-97.141,73.117,47.689,Color("837462"))
	for j in 15:
		var x:float=-31.428+j*6.554
		var z:float=-38.637-j*.733
		var h:float=real(10.761,22.416)+1.16*j
		skyline(x,z,h,6.741,dye(CREAM,.21))
	for j in 5:
		var x:float=-21.017+6.183*j
		var h:float=real(8.312,15.734)
		skyline(x,-14.445,h,6.197,CORAL if j%2 else SHELL)
		post(x,-20.08,h-.03,h+2.627,5.052,ROUGE,TILE,4,.074)
	block(7.416,5.816,-20.348,12.883,11.651,13.281,CREAM)
	for j in 8:
		var a:=PI*.5*j/8.
		var b:float=PI*.5*(j+1)/8.
		post(7.416,-20.348,11.631+4.638*sin(a),11.631+4.638*sin(b),5.64*cos(a),Color("356888"),TILE,15,maxf(.053,5.64*cos(b)))
	for x in [1.231,13.533]:
		post(x,-14.64,.0,22.171,.877,CREAM,STONE,10,.593)
		post(x,-14.64,21.944,27.841,.718,SLATE,METAL,10,.037)
		for y in [13.212,17.191,21.364]:post(x,-14.64,y,y+.719,1.121,SHELL,STONE,11)
	crane(27.316,-37.617,22.621,-24.681,ROUGE)


func fort() -> void:
	quay(-8.,32.,-7.,32.,CLIFF)
	headland(26.,-36.,31.,6.71,DARK_GREEN)
	trees(15.034,-24.324,6)
	var brick:=Color("a98a61")
	block(3.391,3.094,-13.748,48.614,6.614,9.537,brick)
	for i in 15:
		block(-17.421+3.173*i,6.944,-9.669,2.421,1.331,1.824,brick)
		front(-17.451+3.173*i,5.116,-8.932,.948,.58,SLATE)
	for x in [-16.11,.0,24.617]:
		post(x,-9.671,.17,8.179,4.237,brick,STONE,7,3.281)
		post(x,-9.671,8.112,8.693,3.781,CREAM,STONE,7)
		post(x,-9.671,8.68,12.752,3.99,ROUGE,TILE,7,.069)
	# Paired belfries above the wall.
	pine_shed(-6.771,-26.14,12.624,14.238,SHELL,ROUGE)
	for x in [-13.201,-.337]:
		for i in 3:
			var y:float=5.071*i+6.31
			var w:float=5.103-i*.740
			block(x,y,-23.647,w,5.113,w,CREAM)
			front(x,y,-23.607+w*.5,w*.371,2.371,SLATE)
			block(x,y+2.517,-23.647,w+.418,.312,w+.427,SHELL)
		post(x,-23.647,18.949,22.637,2.326,ROUGE,TILE,8,.112)


func confluence() -> void:
	headland(25.631,-72.617,65.41,8.817,Color("b68759"))
	quay(-5.,14.,-7.,26.,CLAY)
	for i in 7:
		var x:= -23.773+i*5.316
		var h:=real(5.337,11.43)
		block(x,h*.5,-19.287,5.311,h,9.871,dye(CLAY),STUCCO)
		front(x,h*.52,-14.29,4.327,h*.739,DARK,CITY,3.217)
		block(x,h,-19.287,5.498,.381,10.271,SHELL)
		if i%3==0:
			post(x,-19.287,h,h+2.11,2.521,SHELL,STONE,12,1.89)
			post(x,-19.287,h+2.091,h+2.99,1.871,SHELL,STONE,12,.212)
	trees(-11.324,-9.031,6)
	# Steel river crossing on masonry caissons.
	for j in range(-2,17):
		var x:float=8.211+j*5.731
		var z:float=-5.513-j*1.41
		var p:=Vector3(x,5.831,z)
		var q:=p+Vector3(5.731,.0,-1.41)
		var arm:=Vector3.UP*4.339
		bar(p,q,.621,CLIFF)
		bar(p+arm,q+arm,.331,FIR)
		bar(p,(p+q)*.5+arm,.297,FIR)
		bar(q,(p+q)*.5+arm,.294,FIR)
		if j%3==0:post(x,z,-2.,5.718,1.38,CREAM,STONE,7,1.11)


func river_service() -> void:
	headland(28.,-41.,38.,6.311,Color("83653d"))
	quay(-6.,16.,-6.,16.,CLAY)
	trees(6.761,-16.442,10,true)
	for i in 5:
		var x:= -17.286+7.81*i
		pine_shed(x,-10.184,4.616,7.628,dye(CLAY),FIR if i%2 else SLATE)
	var tint:=Color("ac7738")
	block(10.467,-.341,1.413,8.328,.897,16.493,BARK,WOOD)
	for x in [6.567,14.443]:
		for i in 5:
			post(x,9.113-3.621*i,-2.137,.974,.188,PINE,WOOD,8)
		for z in [.0,-5.411]:
			block(x,4.317,z,.337,8.794,.433,tint,METAL)
			bar(Vector3(x,.167,z),Vector3(x,8.487,-5.411-z),.277,tint,METAL)
	block(10.494,8.683,.0,8.396,.537,.667,tint,METAL)
	block(10.494,8.683,-5.411,8.396,.537,.667,tint,METAL)
	block(10.494,9.042,-.573,3.432,.361,13.917,CLIFF,METAL)
	wire(Vector3(10.491,8.873,5.394),Vector3(10.491,4.25,5.394),.0,.114,SLATE)
	for j in 5:
		block(7.329,.739,6.317-1.33*j,1.112,1.204,1.137,dye(PINE),WOOD)

