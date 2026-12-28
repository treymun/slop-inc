extends "res://src/map/city/PlaceKit.gd"
## Each position is anchored to a built part of the neighborhood. Coordinates
## belong to the street, so rain, intersection traffic and sight lines retain
## their scale on either camera. Forward on the main carriageway is -Z.
const WOOD:=30
const STUCCO:=33
const TEAK:=Color("815236")
const UMBER:=Color("543c31")
const COBALT:=Color("2f536a")
const RUST:=Color("994130")
const CORN:=Color("d49a38")
const SLATE:=Color("5c6067")
const IVORY:=Color("ecdabe")
const MOSS:=Color("466044")
const LEAF_GREEN:=Color("527041")
const BLUE:=Color("336479")
const RED_LINE:=Color("ae3a2c")

const InlandViews:=preload("res://src/map/city/InlandViews.gd")
const Approaches:=preload("res://src/map/city/InlandApproach.gd")
const WaterViews:=preload("res://src/map/city/WaterViews.gd")
const Landings:=preload("res://src/map/city/WaterApproach.gd")

# Address : built approach, optical centre, sight line, vertical field.
const PORTS:={
	"ind":["jetty",Vector3(-16.02,2.14,11.9),Vector3(-3.88,3.08,-6.),54.],
	"fin":["hall",Vector3(5.184,3.07,.337),Vector3(-8.37,3.718,-11.957),54.8],
	"nga":["watch",Vector3(-14.121,9.331,13.616),Vector3(-8.631,3.78,-4.189),56.12],
	"mli":["wash",Vector3(-13.213,1.09,7.361),Vector3(-1.884,2.311,-8.721),61.39],
	"rus":["cutter",Vector3(-22.146,2.736,8.04),Vector3(-12.816,3.829,-7.74),51.41],
	"prk":["belfry",Vector3(5.941,10.129,9.978),Vector3(-4.421,6.893,-10.171),56.31],
	"cub":["return",Vector3(-3.541,3.156,-15.316),Vector3(-.28,3.481,7.611),50.71],
	"swe":["balcony",Vector3(5.721,6.863,7.774),Vector3(-8.651,7.881,-5.413),51.71],
	"dji":["watch",Vector3(-10.656,8.064,14.47),Vector3(-2.77,3.328,-8.341),49.67],
	"tza":["hall",Vector3(3.771,3.151,.721),Vector3(-8.,3.362,-9.312),57.8],
	"tur":["drum",Vector3(-19.271,1.491,13.431),Vector3(-9.441,3.827,-10.127),52.34],
	"mar":["return",Vector3(2.177,3.714,-14.78),Vector3(-4.991,3.616,1.463),52.],
	"egy":["cutter",Vector3(-23.937,3.91,7.121),Vector3(-12.792,4.774,-11.341),52.],
}
const INLAND:={
	"tun":["souk",Vector3(-9.761,1.876,-4.194),Vector3(7.897,2.231,-8.913),58.76],
	"syr":["threshold",Vector3(-3.483,2.631,4.531),Vector3(.916,3.908,-11.41),62.48],
	"mda":["pool",Vector3(-11.44,3.141,-6.171),Vector3(-9.541,3.341,-19.34),54.],
	"aut":["court",Vector3(-15.441,4.142,6.731),Vector3(-1.271,3.946,-8.691),54.18],
	"bel":["court",Vector3(-11.781,1.891,5.817),Vector3(1.34,2.881,-5.41),57.],
	"kor":["passerelle",Vector3(-4.773,9.447,12.038),Vector3(3.693,4.062,-6.371),54.1],
}

# A return to the main street can be a close study of a particular feature:
# line up a lantern with a cathedral, clear the hanging sign at the tram turn
# or reveal a harbour beyond the gantry instead of repeating the first view.
const REVERSE:={
	"aze":[Vector3(-.771,3.681,13.162),Vector3(-2.172,6.658,-11.451),55.31],
	"dji":[Vector3(-3.653,2.131,8.171),Vector3(-1.427,4.239,-10.437),58.71],
	"ecu":[Vector3(3.147,6.822,13.121),Vector3(-5.239,4.951,-8.176),52.091],
	"fin":[Vector3(-3.432,2.717,8.146),Vector3(-.717,4.263,-10.367),55.12],
	"gul":[Vector3(-2.863,4.289,13.437),Vector3(-1.982,7.489,-10.312),58.827],
	"hnd":[Vector3(-2.943,3.717,5.533),Vector3(4.416,4.037,-10.552),55.171],
	"hun":[Vector3(-2.733,4.421,7.754),Vector3(-1.836,4.947,-8.172),56.96],
	"kgz":[Vector3(2.671,8.816,16.211),Vector3(-2.417,5.568,-8.901),55.64],
	"lbn":[Vector3(3.028,7.432,19.171),Vector3(-3.191,3.605,-6.162),50.872],
	"mdg_side":[Vector3(2.889,4.076,11.997),Vector3(-5.313,4.837,-10.639),58.69],
	"ner":[Vector3(-2.791,4.166,6.414),Vector3(2.314,4.718,-8.221),51.14],
	"nld":[Vector3(-3.981,2.412,8.032),Vector3(.597,3.741,-7.447),53.54],
	"pan":[Vector3(-1.138,4.847,13.42),Vector3(.361,7.137,-10.436),57.12],
	"pol":[Vector3(.836,4.983,4.356),Vector3(-3.331,4.745,-10.522),58.37],
	"prt":[Vector3(-.107,3.743,-5.417),Vector3(5.817,3.857,-12.051),56.139],
	"rus":[Vector3(2.719,4.924,8.181),Vector3(-6.173,5.236,-10.457),56.37],
	"sle":[Vector3(-.899,3.716,6.771),Vector3(-2.613,5.367,-10.474),57.183],
	"ssd":[Vector3(1.477,4.151,5.148),Vector3(-6.811,3.357,-10.683),53.62],
	"tur":[Vector3(2.146,5.883,15.721),Vector3(-4.683,6.341,-7.146),52.54],
	"ury":[Vector3(-.251,3.817,8.709),Vector3(-.139,5.247,-10.284),56.373],
}
const OLD_REVERSE:={
	"ago":[Vector3(-3.427,2.471,7.145),Vector3(.583,2.756,-11.547),54.146],
	"cmr":[Vector3(3.221,4.111,1.37),Vector3(-5.647,4.29,-8.621),53.331],
	"fre":[Vector3(.843,3.321,9.291),Vector3(-4.743,4.227,-5.664),52.749],
	"grl_side":[Vector3(.316,6.922,14.563),Vector3(-2.437,3.656,-6.624),52.36],
	"jpn_side":[Vector3(3.28,3.793,8.639),Vector3(-7.318,4.319,-9.813),55.26],
	"mli":[Vector3(2.77,4.638,4.717),Vector3(-6.118,3.416,-8.937),57.11],
	"tcd":[Vector3(-3.384,2.832,7.137),Vector3(1.214,3.341,-9.329),57.157],
	"ury":[Vector3(3.387,5.421,9.577),Vector3(-6.631,2.337,-8.284),52.63],
	"vnm":[Vector3(2.919,3.766,13.914),Vector3(-2.562,5.773,-11.171),56.16],
}


static func reverse(data:Dictionary) -> Array:
	var rid:String=data.region
	if data.get("substation",false):rid+="_side"
	return (OLD_REVERSE if data.archive else REVERSE).get(rid,[])


static func view(data:Dictionary) -> Array:
	var rid:String=data.region
	if data.water:
		if data.get("substation",false) and WaterViews.SERVICE.has(rid):
			return WaterViews.SERVICE[rid]
		if data.archive and WaterViews.OLD_LANDINGS.has(rid):
			return WaterViews.OLD_LANDINGS[rid]
		if PORTS.has(rid):return PORTS[rid]
		return WaterViews.LANDINGS.get(rid,[])
	if data.get("substation",false) and InlandViews.SERVICE.has(rid):
		return InlandViews.SERVICE[rid]
	if data.archive and InlandViews.OLD_COURTS.has(rid):
		return InlandViews.OLD_COURTS[rid]
	if INLAND.has(rid):return INLAND[rid]
	return InlandViews.COURTS.get(rid,[])


static func use_street_axis(shot:Array) -> bool:
	if shot.is_empty():return false
	return not shot[0] in ["threshold","upper","island","return","offshore","quayside","promenade"]


static func gate(data:Dictionary) -> float:
	var shot:=view(data)
	if not shot.is_empty() and shot[0] in Landings.LANDINGS:
		return shot[1].z
	return -70.


static func opens_court(data:Dictionary) -> bool:
	var shot:=view(data)
	return not shot.is_empty() and shot[0] in InlandViews.SQUARES


func compose(profile:Dictionary,quality:bool,curb:float,walk:float) -> void:
	var shot:=view(profile)
	if shot.is_empty():return
	scheme(profile)
	fine=quality
	boulevard=curb
	sidewalk=walk
	random.seed=info.seed+7391
	var eye:Vector3=shot[1]
	var focus:Vector3=shot[2]
	if profile.water:
		var landing:=Landings.new()
		landing.build(profile,fine,curb,walk,shot)
		append_section(landing)
	else:
		var block_approach:=Approaches.new()
		block_approach.build(profile,fine,curb,walk,shot)
		append_section(block_approach)
	match str(shot[0]):
		"jetty","wash","watch":pier(eye,shot[0])
		"cutter","drum":deck(eye,focus)
		"souk":stall(eye,false)
	# Continue the lateral street out of sight, beyond the opposite shops.
	if not harbour:
		for side in [-1.,1.]:
			at(Vector3(side*56.,.042,-6.),-.5*PI*side)
			var tint:=COBALT if style in ["steppe","east"] else IVORY
			block(.0,3.761,-4.712,28.,7.521,9.526,tint)
			for k in range(8):
				var x:float=(k-3.5)*2.714
				front(x,2.911,.093,1.841,4.984,DARK,CITY,2.11)
				block(x,7.972,-2.611,1.412,.966,1.212,tint)
	at(Vector3.ZERO)
	match str(shot[0]):
		"return":backshore()
		"offshore":
			backshore()
			deck(eye,focus)
		"court":piazza()
		"passerelle":footway(eye)
		"balcony","belfry","gallery":gallery(eye)
	if profile.region=="fin":
		at(Vector3.ZERO)
		for j in 9:
			var x:float=-152.-2.1*abs(j-4)
			var z:float= -42.-j*17.
			post(x,z,-2.,real(1.1,2.711),16.367,SLATE,34,13,11.417)
			for i in 7:
				var a:=real(-.88,.88)
				var h:=real(3.17,8.826)
				post(x+2.*a,z+10.*a,.21,h,3.813,dye(MOSS,.351),LEAF,9,.291)
			if j%3==1:
				block(x+8.271,2.6,z+.13,4.741,4.632,7.612,RUST)
				post(x+8.271,z+.13,4.94,7.647,5.74,SLATE,STONE,4,.092)
				block(x+10.664,2.617,z+.163,.094,2.416,6.227,GLASSY,CITY)


func pier(eye:Vector3,kind:String) -> void:
	var centre:=Vector3(eye.x-.831,.0,eye.z)
	var span:=-centre.x-5.111
	var depth:=4.201 if kind=="wash" else 2.651
	var w:float=span/7.
	var wall:Color=Color("bb8960") if kind=="wash" else TEAK
	at(centre)
	for i in 7:
		var x:float=(i+.5)*w
		var level:=.0 if kind!="wash" else -.153*(6-i)
		var stone:=kind=="wash"
		if stone:
			block(x,-1.064+level*.5,.0,w+.017,2.169+level,depth,wall)
			block(x,.013+level,.0,w+.017,.094,depth+.021,IVORY)
		else:
			block(x,-.085,.0,w,.177,depth,wall,WOOD)
			for s in [-1.,1.]:
				post(x,s*(depth*.5-.08),-1.941,.46,.098,UMBER,WOOD,7)
				post(x,s*(depth*.5-.08),.139,.221,.112,IRON,METAL,7)
				if i<6 and (s>0. or (i>2 and kind=="watch")):
					wire(Vector3(x,.331,s*1.261),Vector3(x+w,.331,s*1.261),.172,.034,UMBER)
			for k in 7:
				block(x+(.5-k/7.)*w,.014,.0,.026,.017,depth,UMBER,WOOD)
		for s in [-1.,1.]:
			block(x,-.278+level,s*.786,w,.318,.211,UMBER,WOOD)
	if span>5.91 and kind!="wash":
		resident(Vector3(span-1.419,.017,.56),1.28,"view",.429,1)
	if kind=="watch":
		var y:=eye.y-2.678
		var tint:=RED_LINE if info.region=="dji" else COBALT
		block(.981,y-.081,.0,4.247,.231,4.313,SLATE,METAL)
		block(1.,-.148,.0,4.313,.287,4.477,SLATE,METAL)
		for s in [-1.,1.]:
			for q in [-1.,1.]:
				post(.981+s*1.941,q*1.981,-1.781,y+1.04,.123,tint,METAL,6)
				bar(Vector3(.981+s*1.941,.1,q*1.981),Vector3(.981-s*1.941,y,q*1.981),.128,tint)
				bar(Vector3(.981+s*1.941,.1,q*1.981),Vector3(.981+s*1.941,y,-q*1.981),.135,tint)
			for lift in [.477,1.031]:
				block(.98,y+lift,1.974*s,4.038,.077,.069,tint,METAL)
				block(.981+s*1.941,y+lift,.0,.071,.077,4.155,tint,METAL)
		for i in ceili(y/.292):
			block(2.981,.134+i*.292,.0,.083,.063,.562,CORN)
		for q in [-1.,1.]:
			post(2.983,q*.288,.0,y+1.039,.046,CORN,METAL,6)
	elif kind=="jetty":
		for s in [-1.,1.]:
			post(.0,1.23*s,-1.731,3.931,.133,TEAK,WOOD,8)
			post(span-.283,1.23*s,-1.731,3.39,.143,TEAK,WOOD,8)
			bar(Vector3(0.,3.507,s*1.23),Vector3(span-.283,3.081,s*1.23),.068,UMBER)
		for j in 16:
			var a:=float(j)/16.
			var b:=float(j+1)/16.
			var p:=Vector3(a*(span-.283),3.512-.431*a,-1.294)
			var q:=Vector3(b*(span-.283),3.512-.431*b,-1.294)
			face(p,q,q+Vector3.BACK*2.588,p+Vector3.BACK*2.588,RUST if j%2 else IVORY,23)
		block(span*.5,.287,1.097,span*.797,.493,.331,UMBER,WOOD)
	else:
		for i in 5:
			post(span*(i+.5)/5.,1.814,-1.171,.667,.131,TEAK,WOOD,6,.079)
		block(span*.5,.621,1.824,span,.11,.092,UMBER,WOOD)


func deck(eye:Vector3,focus:Vector3) -> void:
	var forward:=(focus-eye).normalized()
	var d:=eye.y-1.643
	at(Vector3(eye.x,d,eye.z),atan2(-forward.x,-forward.z))
	var timber:bool=info.region=="tur" or historic
	var trim:=TEAK if timber else COBALT
	var paint:=Color("d8cdb6")
	block(.0,-.087,1.614,5.834,.221,9.619,paint,WOOD if timber else METAL)
	block(.0,(-2.-d)*.5,1.613,5.697,d+2.,9.514,trim)
	for i in 7:
		var x:float=(i-3)*.961
		post(x,-3.102,-.041,.889,.048,paint,METAL,6)
	for y in [.38,.859]:block(.0,y,-3.101,5.931,.053 if y<.4 else .099,.083,trim)
	for side in [-1.,1.]:
		block(side*2.839,.44,1.824,.156,.974,9.837,paint)
		block(side*2.839,.934,1.824,.19,.053,9.834,trim)
	if info.region in ["rus","egy","cub","ssd","lbn","civ","gha","gul"]:
		resident(Vector3(-2.286,.03,-2.586),2.744,"view",.337,3)
	post(1.971,-2.471,.0,5.661,.064,trim,METAL,8,.046)
	bar(Vector3(1.971,4.038,-2.471),Vector3(2.796,.984,1.762),.041,UMBER)
	for k in [1.268,1.814]:
		var p:=Vector3(1.972,k,-2.471)
		var q:=p+Vector3(-.066,-.061,.649)
		face(p,q,q+Vector3.DOWN*.346,p+Vector3.DOWN*.351,RUST if k<1.47 else CORN,23)



func stall(eye:Vector3,quay:bool) -> void:
	var x:=sidewalk-1.016 if quay else eye.x
	var trim:=MOSS if quay else COBALT
	var lamp:=Color("f5a35b")
	at(Vector3(x,.153,-5.978),PI*.5*(-1 if quay else 1))
	block(.0,-.111,.0,7.327,.222,4.113,IVORY,PAVING)
	for s in [-1.,1.]:
		for t in [-1.,1.]:
			post(2.887*s,t*1.571,-.216,3.382,.097,trim,METAL)
			bar(Vector3(2.174*s,3.279,t*1.571),Vector3(2.887*s,2.511,t*1.571),.077,trim)
		block(2.873*s,.422,.0,.816,.799,3.776,TEAK,WOOD)
		block(2.847*s,.887,.0,1.199,.186,3.981,UMBER,WOOD)
		for k in 7:
			block(2.83*s,1.003,k*.551-1.661,.436,.087,.521,IVORY,WOOD)
			for i in range(3):
				post((2.816+(i-1)*.176)*s,k*.551-1.611,.994,1.292,.099,RUST if k%3 else BLUE,STONE,6,.116)
		for edge in [-1.3,1.3]:
			post(2.186*s,edge,2.588,3.358,.025,UMBER,WOOD)
			post(2.186*s,edge,2.419,2.592,.221,lamp,LAMP,9,.141)
	resident(Vector3(1.873,.0,-.576),1.166,"host",.261,2)
	block(.0,3.318,.0,6.211,.131,3.994,trim)
	if not quay:
		block(.0,3.68,-.018,6.854,.653,4.09,IVORY,STUCCO)
		for i in 17:
			block((i-8)*.363,3.061,1.941,.366,.412,.092,trim if i%2 else CORN)
		for j in 4:
			var a:=Vector3(-2.913+(j%2)*5.826,2.75-j*.181,1.121)
			bar(a,a+Vector3.BACK*1.713,.094,CORN)


func backshore() -> void:
	at(Vector3.ZERO)
	var wall:=Color("b08c66")
	var dove:=Color("ded8b9")
	var warm:bool=info.region=="cub"
	# The land opens out beyond the warehouses. A second civil square
	# closes the road behind us when we look back from the terminal.
	block(11.91,-.416,62.731,33.715,.761,52.611,wall,PAVING)
	if info.region not in ["cub","mar"]:
		var bend:=preload("res://src/map/city/HarbourBend.gd").new()
		bend.build(info,fine)
		append_section(bend)
		return
	for i in 6:
		at(Vector3(20.921-4.29*i,.043,48.541),PI)
		var tint:=dove if i%2 else Color("c48753")
		if warm and i%2==0:tint=[Color("b77569"),Color("66b299"),Color("dca854")][int(i/2)]
		var levels:float=3.+(i%3)*.41
		block(.0,levels*1.42,-5.,4.23,levels*2.84,10.,tint,STUCCO)
		block(.0,levels*2.84,-5.,4.539,.314,10.352,dove)
		for floor_id in 3:
			var y:=floor_id*2.749+1.781
			for k in [-1.,1.]:
				front(k*.991,y,.047,1.38,2.194,GLASSY,CITY,1.383)
				block(k*.991,y+1.084,.11,1.662,.164,.321,dove)
			block(.0,y-1.046,.41,4.23,.154,.931,dove)
			if floor_id>0:
				for j in 19:
					post((j-9)*.227,.848,y-1.,y-.161,.033,IRON,METAL,4)
				block(.0,y-.161,.838,4.198,.061,.071,IRON)
	at(Vector3.ZERO)
	for i in range(6):
		block(-5.,-.697,43.37+i*3.,.761,1.561,3.067,wall)
		post(-5.,43.37+i*3.,.0,1.041,.281,dove,STONE)
	block(-8.412,-.631,42.28,7.676,.857,6.679,TEAK,WOOD)
	for s in [-1.,1.]:
		block(-10.+s*1.733,-.978,38.,2.737,.249,18.611,TEAK,WOOD)
		for j in range(4):
			post(-10.+s*1.733,31.382+j*4.11,-2.671,.241,.114,UMBER,WOOD)
	# Looking back at the port, the rising ground is behind the
	# exchange. A white seaside medina, or Havana's city wall.
	for j in 16:
		var a:=j/15.
		var x:float=24.-a*62.8
		var z:=66.113+8.71*sin(a*5.88)
		var span:=real(3.72,5.815)
		var height:=real(8.871,17.417)+(sin(a*8.461)*4.831 if warm else a*3.861)
		var body:Color=pick([IVORY,CORN,Color("b56441"),VERDE]) if warm else dye(IVORY,.144)
		block(x,height*.5,z,span,height,9.11,body)
		block(x,height,z,span+.11,.387,9.681,CHALK)
		front(x,height*.522,z-4.671,span*.816,height*.763,DARK,CITY,roundf(height/3.741)+.18)
		if j%3==0:
			block(x,height+.712,z,span*.712,1.49,5.437,body)
	if not warm:
		block(-4.32,7.512,59.538,5.417,15.29,4.437,IVORY)
		block(-4.32,16.341,59.538,3.669,5.147,3.669,IVORY)
		post(-4.32,59.538,18.812,20.756,2.64,MOSS,METAL,4,.268)
		front(-4.32,13.292,57.239,3.871,2.679,COBALT)
	# A navigation tower on the point.
	var tint:=RED_LINE if warm else MOSS
	for i in 12:
		var x:float=-4.217-i*7.463
		var z:float=98.614-2.376*i
		var h:float=real(3.72,14.16) if warm else real(2.116,7.54)
		block(x,-.066,z,8.118,4.2,25.074,SLATE)
		block(x,.5*h+.614,z-3.661,7.44,h,8.317,dye(wall,.174))
		block(x,h+.574,z-3.661,7.547,.48,8.513,dove)
		front(x,h*.5+1.177,z-7.859,5.971,h*.618,GLASSY,CITY,h/2.986)
	# The far breakwater stops the white sea reflection bleeding
	# behind the terminal walls as it turns towards the sun.
	for i in 6:
		post(-48.-9.371*i,46.+3.418*i,-2.,real(1.166,2.082),9.071,SLATE,STONE,8,6.627)
	block(-15.,-.781,47.84,16.211,1.816,14.163,SLATE)
	post(-17.,47.832,.0,16.151,3.481,dove,STONE,12,2.044)
	for y in [5.641,12.245]:
		var r:float=3.622-.091*y
		post(-17.,47.832,y,y+1.378,r,tint,STONE,12,r-.124)
	post(-17.,47.832,15.971,16.646,2.641,IRON,STONE,12)
	post(-17.,47.832,16.644,18.871,1.273,GOLD,BEACON,12)
	post(-17.,47.832,18.866,20.611,1.636,tint,METAL,12,.086)


func piazza() -> void:
	var left:=-boulevard-4.156
	var x:=left-4.227
	var stone:=Color("cabc9d")
	var cold:bool=info.region=="bel"
	at(Vector3(x,.143,11.232))
	block(.0,.061,.0,9.67,.112,18.566,stone,PAVING)
	if not cold:
		for k in 8:
			var h:=.238+k*.257
			block(.0,h*.5,8.113+k*.13,9.804,h,19.331-k*.539,stone)
		for sign in [-1.,1.]:
			bar(Vector3(sign*4.4,.976,-1.29),Vector3(sign*4.4,2.982,1.944),.099,BRONZE)
			for j in range(8):
				post(sign*4.4,-1.29+j*.438,.0,.986+j*.27,.121,stone,STONE,8,.091)
		for sign in [-1.,1.]:
			post(sign*3.81,-2.426,.0,.547,1.021,stone,STONE,10,.876)
			post(sign*3.81,-2.426,.537,.811,.967,IVORY,STONE,10,.88)
			post(sign*3.81,-2.426,.8,1.525,.859,MOSS,LEAF,9,.556)
			post(sign*3.81,-2.426,1.412,2.06,.561,LEAF_GREEN,LEAF,9,.072)
	else:
		for i in range(4):
			var x0:float=(i%2)*7.91-3.94
			var z0:float=-6.047+int(i/2)*6.841
			post(x0,z0,.081,2.777,.061,TEAK,WOOD,7)
			post(x0,z0,2.541,3.072,1.871,CORN if i%2 else RUST,23,10,.073)
			post(x0,z0,.771,.869,.979,UMBER,WOOD,14)
			for j in range(3):
				var p:=Vector3(x0+cos(j*2.094)*1.231,.441,z0+sin(j*2.094)*1.231)
				box(p,Vector3(.611,.138,.493),TEAK)
				box(p-Vector3.UP*.184,Vector3(.391,.451,.277),SLATE)


func footway(eye:Vector3) -> void:
	var edge:=boulevard+2.553
	var pivot:=Vector3(.0,maxf(6.983 if info.layout=="rail" else 5.973,eye.y-2.431),eye.z-.717)
	if harbour:
		edge=(4.812+sidewalk-.46)*.5
		pivot.x=edge-4.812
	var tint:=Color("376476")
	at(pivot)
	block(.0,-.273,.0,edge*2.,.589,3.411,SLATE)
	for sign in [-1.,1.]:
		post(edge*sign,.0,-pivot.y,-.243,.412,tint,METAL,10)
		for j in range(5):
			var x:float=edge*(j-2)*.49
			if j==0 or j==4:post(x,1.416*sign,.0,3.47,.074,tint,METAL,6)
			if j>0:
				block(x-edge*.245,.589,1.416*sign,edge*.491,1.134,.095,GLASSY,GLASS)
		block(.0,1.132,1.414*sign,edge*2.,.113,.179,CHALK)
	var x:float= -signf(eye.x)*(edge-1.373)
	resident(Vector3(x,.024,-.877),PI,"view",.247,2)
	block(.0,3.477,.0,2.*edge,.183,3.721,tint)
	block(.0,3.376,.0,1.962*edge,.111,.23,WHITE,LAMP)


func gallery(eye:Vector3) -> void:
	var trim:=UMBER if historic else VERDE
	var tower:bool=info.region=="prk"
	var z:=eye.z-.287
	var u:=maxf(2.846,eye.x-1.219)
	var y:=eye.y-2.342
	at(Vector3(u,y,z))
	var wide:=sidewalk-u+1.173
	block(wide*.5,-.081,.0,wide,.211,4.582,IVORY,STONE)
	for j in 5:
		var z0:=j-2.
		post(.0,z0,.012,.916,.058,trim,METAL,7)
		if j<4:
			for k in 4:
				block(.0,.48,z0+.21*k+.181,.047,.843,.023,trim,METAL)
	for h in [.21,.895]:
		block(.0,h,.0,.12,.094,4.471,trim)
		for s in [-1.,1.]:
			block(wide*.5,h,2.188*s,wide,.093,.097,trim)
	for s in [-1.,1.]:
		bar(Vector3(.0,-.062,s*1.84),Vector3(wide,-2.741,s*1.84),.221,trim)
		if tower:post(wide*.93,s*2.057,.0,3.651,.191,CHALK,STONE)
	if tower:block(wide*.758,3.491,.0,wide*.49,.294,5.717,CHALK)

