extends "res://src/map/city/PlaceKit.gd"
## Side halls run across the side-street entrance, with an uninterrupted
## public sidewalk in front. West courts are defined by a setback in lots().
## All coordinates in metres. Side halls use local +Z towards the street.
const Views:=preload("res://src/map/city/InlandViews.gd")
const WOOD:=30
const TILE:=31
const PLASTER:=33
const MONITOR:=35
const ROSE:=Color("9b3729")
const FIR:=Color("246552")
const TEAL:=Color("116a74")
const BRASS:=Color("ae7534")
const SAFFRON:=Color("da9328")
const PINE:=Color("976639")
const BARK:=Color("57372a")
const LIMESTONE:=Color("cfbf9f")
const MILK:=Color("f4e0bc")
const SLATE:=Color("48505a")
const AZURE:=Color("324f8c")
const PLUM:=Color("773454")
const CANVAS:=Color("e7cca1")
const GREEN:=Color("557539")
const JASMIN:=Color("e3b42c")
const PAPER:=Color("e8d5ad")

func build(profile:Dictionary,quality:bool,curb:float,walk:float,shot:Array) -> void:
	scheme(profile)
	fine=quality
	boulevard=curb
	sidewalk=walk
	random.seed=info.seed+82727
	var eye:Vector3=shot[1]
	var kind:String=shot[0]
	if kind in Views.SIDE_HALLS and kind!="souk":
		vestibule(kind,eye)
	elif kind in Views.SQUARES and kind!="court":
		square(kind,eye)
	elif kind=="viaduct":
		viaduct(eye)
	elif kind=="upper":
		upper_deck(eye)
	elif kind=="perron":
		upper_town(eye)
	elif kind=="loge":
		bay(eye)
	elif kind=="threshold" and info.region in ["mng","gbr","prt","fra","afg","lso","cze","esp"]:
		corner(eye)


func vestibule(kind:String,eye:Vector3) -> void:
	# Six distinct ways out onto the street, each with its own section.
	var base:=maxf(.153,eye.y-1.916)
	var treads:=ceili(base/.201)
	var front_x:=minf(-boulevard-2.359-.25*treads,eye.x+2.621)
	var depth:=front_x-eye.x+2.266
	var back:=eye.x-2.266
	var y:=base+3.683
	var tint:=BARK
	var trim:=MILK
	var walls:=LIMESTONE
	match kind:
		"ticket":
			tint=FIR if historic else (AZURE if info.region in ["srb","usa","bgr"] else ROSE)
			trim=BRASS if historic else CHALK
			walls=SLATE
		"temple":
			tint=ROSE if info.region!="mmr" else FIR
			trim=SAFFRON if info.region!="jpn" else BARK
			walls=PINE
		"tea","souq":
			tint=TEAL if info.region in ["uzb","irn","cyp","afg"] else PLUM
			trim=LIMESTONE
			walls=Color("be8962")
		"veranda":
			tint=FIR if info.region in ["ben","hti","zmb"] else BARK
			walls=BRASS if info.region=="mex" else MILK
	at(Vector3(back,.0,-5.98),PI*.5)
	block(.0,y*.52,-.271,7.971,y*1.057,.584,walls,PLASTER)
	block(.0,base*.5,depth*.5,7.895,base,depth,walls,PAVING)
	for i in treads:
		var h:=base*(treads-i)/treads
		block(.0,h*.5,depth+i*.25,6.467,h,.277,LIMESTONE)
	# Filtered light behind the counter, carved panels at the edges.
	for s in [-1.,1.]:
		for j in (2 if kind!="ticket" else 1):
			var z:=depth if j==0 else .548
			post(3.57*s,z,base,y+.014,.146,tint,WOOD if kind!="ticket" else METAL,8,.111)
			post(3.57*s,z,base,base+.278,.239,trim,STONE,8,.181)
			block(3.57*s,y-.123,z,.41,.29,.44,trim)
			bar(Vector3(3.57*s,y-1.394,z),Vector3(2.364*s,y,z),.119,tint)
		block(s*3.584,y-.184,depth*.5,.242,.319,depth+.748,tint,WOOD)
		if kind in ["tea","temple","souq"]:
			block(s*3.71,y*.47,depth*.5,.303,y,depth,walls,PLASTER)
			for j in 18:
				var z:=depth*(j+.51)/18.
				block(s*3.497,y*.5,z,.114,y-.493,.123,tint,WOOD)
			for k in [base+.411,y-.721]:
				block(s*3.462,k,depth*.496,.16,.152,depth,trim)
		else:
			block(s*3.593,base+.814,depth*.5,.119,.211,depth,tint,WOOD)
			for i in 12:
				post(s*3.59,depth*(i+.5)/12.,base,base+.844,.041,trim,WOOD,7)
	if kind=="ticket":
		resident(Vector3(-2.272,base,depth-.611),.094,"host",.327,3)
		ticket_booth(depth,y,tint,trim)
	elif kind=="temple":
		temple(depth,y,tint,trim)
	elif kind=="veranda":
		var seat_side:float=1. if eye.z> -5.97 else -1.
		resident(Vector3(seat_side*2.734,base+.427,depth*.51),-seat_side*1.344,"rest",.411,2)
		veranda(depth,y,tint)
	else:
		teahouse(depth,y,tint,kind=="souq")


func ticket_booth(depth:float,y:float,tint:Color,trim:Color) -> void:
	var end:=depth+.68
	var steel:bool=info.region in ["usa","srb","nam"]
	block(.0,y,depth*.5,8.093,.241,depth+1.564,tint,METAL)
	for k in 7:
		var x:float=k*1.17-3.51
		block(x,y-.143,depth*.5,.138,.213,depth+1.571,IRON,METAL)
		if k%2==1:
			block(x,y-.29,depth*.51,.221,.092,2.452,WHITE,LAMP,.256)
	block(.0,y-.183,end,7.912,.258,.132,trim)
	if not steel:
		for s in [-1.,1.]:
			var x:float=s*2.387
			for j in 9:
				var d:=j*.147
				bar(Vector3(x,y-.292-d,end),Vector3(x+s*.973-d*s,y-.293,end),.039,tint)
			post(x,end,y-1.339,y-.293,.057,tint,METAL)
		# An enamel, two-sided station clock. Hands on the street side.
		var o:=Vector3(.836,y-.759,end-.037)
		bar(o,o+Vector3.UP*.649,.061,BRASS)
		tube(o-Vector3.BACK*.174,o+Vector3.BACK*.186,.476,tint,METAL,17)
		tube(o-Vector3.BACK*.191,o+Vector3.BACK*.199,.396,PAPER,STONE,21)
		for s in [-1.,1.]:
			var c:Vector3=o+Vector3.BACK*.219*s
			for j in 12:
				var p:=c+Vector3(cos(j*TAU/12.),sin(j*TAU/12.),.0)*.341
				box(p,Vector3(.039,.053,.03),BARK)
			bar(c,c+Vector3(s*.223,.117,.0),.041,BARK)
			bar(c,c+Vector3(-s*.116,.286,.0),.041,BARK)
	else:
		block(2.146,y-.652,end,2.406,.77,.178,IRON,METAL)
		front(2.146,y-.669,end+.108,2.237,.688,AZURE,MONITOR,.317)
		for k in 4:
			block(2.166,y-.876+.121*k,end-.099,1.842,.037,.029,GOLD if historic else GLINT,LAMP,.561)
	for s in [-1.,1.]:
		block(3.311*s,y-2.313,2.671,.97,2.741,1.631,tint,METAL)
		block(3.311*s,y-1.33,3.497,.811,.469,.076,trim)
		block(3.311*s,y-2.11,3.499,.74,.561,.081,DARK)
		if fine:
			for j in 8:
				block(3.311*s,y-3.071+.077*j,3.511,.643,.043,.066,trim)


func temple(depth:float,y:float,tint:Color,trim:Color) -> void:
	var flat:bool=info.region in ["btn","mng"]
	var ceiling:=BARK if not flat else ROSE
	var z:=depth+.53
	block(.0,y,depth*.5,8.274,.21,depth+1.174,ceiling,WOOD)
	for i in 13:
		var x:float=(i-6)*.617
		var end:=z+.239*absf(x)*.171
		block(x,y-.156,depth*.514,.131,.176,end+.413,tint,WOOD)
		block(x,y-.158,end-.043,.14,.151,.181,trim)
		block(x,y-.114,end+.067,.083,.073,.07,FIR)
		if flat:
			block(x,y-.394,end-.149,.582,.286,.113,tint,WOOD)
			block(x,y-.412,end-.202,.4,.175,.084,trim,WOOD)
			block(x,y-.412,end-.257,.277,.098,.053,TEAL)
		elif i==0:
			for s in [-1.,1.]:
				var a:=Vector3(3.842*s,y+.047,z-.713)
				bar(a,a+Vector3(.162*s,.61,.41),.123,trim)
	block(.0,y-.229,z-.291,8.112,.173,.177,trim,WOOD)
	if flat:
		for i in 3:
			var dz:=z+.337*i
			var h:=y-1.073+.091*i
			bar(Vector3(-3.391,h,dz),Vector3(3.391,h,dz),.019,BARK)
			for j in 22:
				var x:=.31*j-3.4
				var tone:Color=[PAPER,ROSE,SAFFRON,AZURE,FIR][(i*3+j)%5]
				face(Vector3(x,h,dz),Vector3(x+.291,h,dz),Vector3(x+.281,h-.231,dz+.186),Vector3(x,h-.216,dz+.178),tone,SAIL)
	else:
		for s in [-1.,1.]:
			var x:float=s*2.679
			post(x,z-.32,y-1.271,y-.18,.049,tint,WOOD)
			for i in 6:
				var a:=i*PI/6.
				var b:float=(i+1)*PI/6.
				post(x,z-.32,y-1.361+.113*i,y-1.239+.113*i,.171+sin(a)*.186,trim if i%2 else tint,LAMP,9,.171+sin(b)*.186)
	# A row of prayer wheels in the low parapet or paired railings.
	for s in [-1.,1.]:
		for h in [y-3.27,y-2.592]:
			block(s*3.2,h,depth*.461,.143,.122,depth*.797,tint,WOOD)
		for k in 7:
			var gate:=.413+depth*.107*k
			post(s*3.2,gate,y-3.27,y-2.592,.041,tint,METAL)
			post(s*3.2,gate,y-3.182,y-2.68,.207,BRASS if flat else trim,METAL,9)


func veranda(depth:float,y:float,tint:Color) -> void:
	var z:=depth+.52
	var iron:=FIR if tint!=FIR else BARK
	var wide:bool=info.region in ["ben","hti","zmb"]
	block(.0,y,depth*.5,8.093,.197,depth+1.117,iron,WOOD)
	block(.0,y-.139,z,8.171,.213,.239,CANVAS)
	for side in [-1.,1.]:
		for k in 5:
			var x:float=(2.717+k*.165)*side
			bar(Vector3(x,y-.191,z-.13),Vector3(3.571*side,y-1.281+.117*k,z-.13),.063,CANVAS)
	for k in 29:
		var x:float=(k-14)*.259
		var edge:float=(.321 if k%2 else .519) if wide else .41
		block(x,y-edge*.512-.121,z+.037,.249,edge,.064,CANVAS if wide or k%3 else tint,WOOD)
		if wide:
			post(x,z+.054,y-edge-.187,y-edge-.089,.062,iron,STONE,6)
	for s in [-1.,1.]:
		block(2.767*s,y-3.292,depth*.51,.631,.097,depth*.49,PINE,WOOD)
		for dz in [-.703,.703]:
			block(2.761*s,y-3.511,depth*.51+dz,.492,.383,.132,iron,WOOD)
		for j in 4:
			block(3.078*s,y-3.167+j*.122,depth*.51,.069,.097,depth*.506,tint,WOOD)


func teahouse(depth:float,y:float,tint:Color,market:bool) -> void:
	var z:=depth+.31
	var vault:=MILK if info.region!="afg" else LIMESTONE
	block(.0,y,depth*.516,8.091,.269,depth+.831,vault,PLASTER)
	for i in 25:
		var a:=PI*i/25.
		var b:float=PI*(i+1.)/25.
		var s:=Vector3(3.356*cos(a),y-2.154+1.891*sin(a),z)
		var q:=Vector3(3.356*cos(b),y-2.154+1.891*sin(b),z)
		var col:=tint if (i%3 if not market else i%2) else vault
		bar(s,q,.283,col,TILE)
		if fine:
			var u:=s+Vector3(s.x*.077,.161,.0)
			var v:=q+Vector3(q.x*.077,.161,.0)
			bar(u,v,.129,vault)
	for side in [-1.,1.]:
		var x:float=side*3.347
		post(x,z,y-3.664,y-2.021,.176,tint,TILE,9)
		post(x,z,y-2.221,y-2.031,.323,BRASS,METAL,9,.227)
		block(side*2.947,y-3.427,depth*.542,.849,.473,depth*.831,tint,TILE)
		for j in 4:
			box(Vector3(3.077*side,y-3.096,.841+j*.776),Vector3(.451,.216,.707),CANVAS if j%2 else ROSE,SAIL,.6,Basis(Vector3.FORWARD,-.193*side))
		if market:
			for k in 4:
				var zz:=depth*.241+.674*k
				post(x,zz,y-2.814,y-.269,.176,BRASS if k%2 else AZURE,SAIL,9)
				post(x,zz,y-2.766,y-2.629,.183,MILK,SAIL,9)
		else:
			var lamp:float=side*2.731
			post(lamp,z-.434,y-1.219,y-.087,.038,BRASS,METAL,6)
			post(lamp,z-.434,y-1.377,y-1.083,.27,GOLD,LAMP,8,.192)
			post(lamp,z-.434,y-1.566,y-1.369,.13,BRASS,METAL,8,.271)


func square(kind:String,eye:Vector3) -> void:
	# The side reaches the public pavement on the east and the
	# intersecting street on the north. Columns stand clear of both.
	var r:=-boulevard-2.573-eye.x
	var walk:=minf(r,7.768)
	var front:float=eye.z+1.659
	var deep:=front+8.94
	var tint:=LIMESTONE if kind in ["arc","tribune"] else Color("a7907b")
	if info.region in ["cyp","slv","esp","per","ven"]:tint=Color("be8661")
	at(Vector3(eye.x,.247,eye.z))
	block(walk*.5-2.197,-.063,4.47-front*.5,walk+4.394,.134,deep,tint,PAVING)
	# Edges of locally quarried stone and inlaid runs of tile.
	if kind in ["patio","gazebo","arc","tribune","vines"]:
		for k in 10:
			var x:float=-1.821+.928*k
			if x>walk-.141:break
			block(x,.012,4.47-front*.5,.081,.014,deep-.21,Color("7c6654"))
		for j in 13:
			var z:float=.51-front+j*1.157
			if z>8.63:break
			block(walk*.5-2.268,.013,z,walk+4.207,.019,.097,MILK)
	match kind:
		"tribune":tribune(eye,walk,front)
		"awning","shade","grain":produce_market(eye,kind,walk,front)
		"patio":patio(walk,front)
		"orchard":orchard(walk,front)
		"arc":arcade(front)
		"gazebo":gazebo()
		"vines":vineyard(walk,front)
	# The closer part of this court leads back into the high street.
	if kind in ["gazebo","patio","arc","vines"]:
		var edge:=minf(4.277,front*.62)
		var bench_x:=minf(walk-1.635,4.917)
		seat(Vector3(.0,.0,-edge-.272),bench_x,1.)
		if kind in ["vines","arc"]:
			resident(Vector3(bench_x+.457,.486,-edge-.257),-.217,"rest",.386,2)
		bush(Vector3(-3.838 if kind=="patio" else -2.745,.0,-edge-.27),.656,1.767)


func seat(p:Vector3,x:float,hand:float) -> void:
	var col:=PINE if info.region!="ltu" else FIR
	p.x=x
	for s in [-1.,1.]:
		var d:=p+Vector3(.791*s,.193,.0)
		box(d,Vector3(.167,.411,.568),SLATE,METAL)
		bar(d,d+Vector3(.0,.626,-.327*hand),.059,SLATE)
		bar(d+Vector3(.0,.439,-.234*hand),d+Vector3(.0,.439,.217*hand),.068,SLATE)
	for k in 4:
		var c:=p+Vector3(.0,.449,-.238+.156*k)
		box(c,Vector3(1.913,.074,.124),dye(col),WOOD)
	for k in 3:
		var d:=p+Vector3(.0,.613+.114*k,-(.163+.043*k)*hand)
		box(d,Vector3(1.929,.086,.041),col,WOOD)


func bush(p:Vector3,radius:float,height:float) -> void:
	var green:=Color("496937")
	var clay:=ROSE if info.region in ["grc","cyp","esp","per","syr"] else LIMESTONE
	var tip:=p+Vector3.UP*height
	tube(p,tip,radius*.48,green,LEAF,9,radius*.114)
	tube(p,p+Vector3.UP*(radius*.853),radius*.536,clay,TILE,9,radius*.771)
	tube(p+Vector3.UP*(radius*.852),p+Vector3.UP*(radius*.97),radius*.811,MILK,TILE,9)
	# Break up the silhouette with interleaved sprays.
	for i in (33 if fine else 12):
		var angle:=i*2.39996
		var u:=real(.026,.943)
		var dir:=Vector3(cos(angle),.0,sin(angle))
		var h:=radius*.96+(height-radius*.96)*u
		var b:=p+Vector3.UP*h
		var c:=b+dir*(1.-.62*u)*radius+Vector3.UP*real(.041,.34)
		var d:=dir.cross(Vector3.UP)*real(.126,.281)
		face(b,c+d,c+Vector3.UP*.214,c-d,dye(green,.292),LEAF)
		if fine and i%8==0:
			box(c,Vector3(.083,.078,.113),JASMIN)


func tribune(eye:Vector3,walk:float,front:float) -> void:
	var height:=eye.y-2.18
	var risers:=ceili(height/.213)
	var run:=minf(4.079,risers*.269)
	var x0:=.77
	var z0:=-.676
	var side:=7.527
	var back:=5.877
	var wall:=Color("ad8b7b") if info.region=="mex" else LIMESTONE
	var side_tone:=ROSE if info.region in ["mex","bgr"] else SLATE
	# Two flights joining at a diagonal chamfer. Frontage faces both
	# streets and blends into the return platform at the same height.
	for i in risers:
		var u:=float(i)/(risers-1)
		var y:=height*(1.-.911*u)
		var w:=side+run*u
		var d:=back+run*u
		block(x0-w*.5+run*u,y*.5,z0+back*.5-u*run*.5,w,y,d,dye(wall,.075))
		block(x0-w*.5+run*u,y,z0-run*u,w,.047,.143,MILK)
		block(x0+run*u,y,z0+back*.5-u*run*.5,.145,.047,d,MILK)
	resident(Vector3(-2.089,height+.013,2.471),1.214,"talk",.373,2)
	resident(Vector3(-1.162,height+.013,2.832),-2.19,"view",.374,3)
	if info.region in ["tkm","bgr","rou"]:
		for s in [-1.,1.]:
			var k:float=3.484*s
			for j in 3:
				var z:float=1.163+1.939*j
				post(k,z,.0,height+.131,.578,MILK,STONE,11)
				post(k,z,height,height+5.068,.406,MILK,STONE,11,.361)
				post(k,z,height+4.791,height+5.191,.556,BRASS,STONE,10)
			block(k,height+5.183,3.099,1.42,.338,5.017,MILK)
		block(.0,height+5.527,3.143,9.443,.411,5.886,MILK)
	# Festival standards and lanterns at the foot of the steps.
	var edge:=minf(walk-1.386,x0+run+1.569)
	for j in 3:
		var p:=Vector3(edge,.0,2.919+j*1.499)
		tube(p,p+Vector3.UP*(height+4.916),.071,BRASS,METAL,7,.058)
		var a:=p+Vector3.UP*(height+4.772)
		var b:=a+Vector3(-.31,-.212,1.292)
		face(a,b,b-Vector3.UP*.863,a-Vector3.UP*.876,side_tone,SAIL)
		tube(a,a+Vector3.UP*.386,.151,JASMIN,METAL,7,.023)
	for j in 3:
		var x:float=-2.216-j*1.694
		var z:=maxf(z0-run-1.261,.816-front)
		post(x,z,.0,.876,.22,wall,STONE,8)
		post(x,z,.837,1.22,.26,WHITE,LAMP,8,.318)
		post(x,z,1.173,1.387,.327,side_tone,METAL,8,.116)


func produce_market(eye:Vector3,kind:String,walk:float,front:float) -> void:
	# The outdoor market is a pair of curving rows opening onto the
	# square rather than a street of stalls facing into the road.
	var accent:Color=FIR
	match str(info.region):
		"bfa","sen":accent=SAFFRON
		"ltu","swz","gtm","lso":accent=ROSE
		"mwi","gha","eth","est":accent=AZURE
		"tgo","cog":accent=TEAL
		"zmb","uga":accent=PLUM
	var left:float= -2.377
	var far:float= minf(3.971,front-1.147)
	var open:float= minf(4.516,walk-1.467)
	var level:=eye.y+1.587
	var corner:Vector3=Vector3(-1.975,level,-far)
	var right:Vector3=Vector3(open,level+.419,1.943)
	for i in 2:
		var u:float=left if i==0 else open
		var z:float=-far if i==0 else 1.876
		board(Vector3(u,.0,z),accent,i==1,kind=="grain",i==0)
	if kind=="grain":
		# Grain carriers fill clay storage jars on the edge of the apron.
		for j in 4:
			var x:=.67*j-1.019
			var z:=2.135+.561*sin(j*1.76)
			var r:=real(.236,.387)
			var col:=dye(Color("bc6539"),.18)
			post(x,z,.0,.66,r*.714,col,TILE,10,r)
			post(x,z,.649,.793,r,col,TILE,10,r*.812)
			post(x,z,.792,.848,r*.867,col,TILE,10)
			post(x,z,.84,.979,r*.766,CANVAS,STONE,8,.031)
		var h:=2.74
		for j in 3:
			var x:=open-.323+j*.373
			var z:float= -far-1.413*j
			post(x,z,.0,h,.053,PINE,WOOD,7)
			var cover:Color=accent if j%2 else CANVAS
			if info.region=="eth":cover=FIR if j%2==0 else SAFFRON
			elif info.region=="lso":cover=ROSE if j%2==0 else MILK
			if info.region=="mwi":
				box(Vector3(x,h-.181,z),Vector3(2.473,.096,1.451),cover,SAIL,.5,Basis(Vector3.BACK,.117))
				block(x-1.215,h-.423,z,.061,.278,1.427,cover)
			else:
				post(x,z,h-.62,h+.217,1.721,cover,SAIL,8 if info.region=="eth" else 13,.182)
			block(x,h-1.284,z,.942,.047,1.184,BARK,WOOD)
			for a in [-.433,.433]:
				post(x+a,z,.0,h-1.22,.067,PINE,WOOD)
	elif kind=="awning":
		for s in [-1.,1.]:
			for x in [-2.624,open]:
				post(x,s*2.421,.0,level,.064,BARK,WOOD)
			block(.271,level,2.421*s,open+3.787,.096,.087,BARK,WOOD)
		for i in 21:
			var x:=i*.381-2.923
			var y:=level-.437+.043*cos(i*.31)
			var a:=Vector3(x,level,-2.613)
			var b:=Vector3(x,y,.0)
			var c:=Vector3(x,level,2.613)
			var tone:=accent if i%3 else CANVAS
			var dx:=Vector3(.387,.0,.0)
			face(a,b,b+dx,a+dx,tone,SAIL)
			face(b,c,c+dx,b+dx,tone,SAIL)
			face(a,a+dx,a+dx+Vector3.DOWN*.241,a+Vector3.DOWN*.261,tone,SAIL)
	else:
		for p in [corner,right]:
			tube(Vector3(p.x,.0,p.z),p,.057,FIR,METAL,6)
		var a:=Vector3(-2.681,level+.131,1.883)
		tube(a-Vector3.UP*a.y,a,.077,PINE,WOOD,6)
		for i in 7:
			var u:=float(i)/7.
			var v:=float(i+1)/7.
			var p:=corner.lerp(right,u)-Vector3.UP*(u*(1.-u)*1.079)
			var q:=corner.lerp(right,v)-Vector3.UP*(v*(1.-v)*1.079)
			face(a,p,q,a,accent if i%3 else CANVAS,SAIL)
			bar(p,q,.052,PINE)
			face(p,q,q+Vector3.DOWN*.223,p+Vector3.DOWN*.223,accent,SAIL)
		if info.region in ["cog","uga","ltu"]:
			bush(Vector3(2.741,.0,-far-.761),.473,1.427)


func board(p:Vector3,accent:Color,second:bool,grain:bool,across:bool) -> void:
	var old:=basis
	basis=old*Transform3D(Basis(Vector3.UP,1.341 if across else -2.983),p)
	for s in [-1.,1.]:
		block(1.021*s,.397,.0,.128,.812,.846,BARK,WOOD)
	block(.0,.817,.0,2.62,.104,1.277,PINE,WOOD)
	block(.0,.456,.53,2.359,.677,.053,accent,SAIL)
	for j in 4:
		var x:=.618*(j-1.5)
		if grain:
			var h:=.985+.194*float((j+int(second))%3)
			post(x,.0,.859,h,.231,CANVAS if j%2 else LIMESTONE,SAIL,9,.281)
			post(x,.0,h-.023,h+.166,.229,SAFFRON if j%2 else MILK,STONE,9,.067)
		else:
			block(x,.937,.0,.573,.16,1.071,CANVAS,WOOD)
			var tint:Color=[ROSE,SAFFRON,GREEN,PLUM][(j+int(second))%4]
			for k in (9 if fine else 4):
				var a:float=x-.167+k%3*.162
				var b:float=(int(k/3)-1.)*.274
				post(a,b,1.021,1.161,.08,dye(tint),STONE,7,.059)
	if across:
		resident(Vector3(.62,.0,-1.043),.162,"host",.183,1)
		resident(Vector3(.326,.0,.996),2.877,"view",.616,3)
	else:
		resident(Vector3(-.368,.0,-1.161),-.497,"host",.321,2)
	basis=old


func patio(walk:float,front:float) -> void:
	var local_wood:=BARK if info.region!="svk" else FIR
	var p:=Vector3(minf(walk-1.686,4.741),.0,1.713)
	for j in 3:
		var centre:=p
		if j==1:centre=Vector3(-1.744,.0,-minf(3.277,front-.92))
		elif j==2:centre=Vector3(-1.976,.0,3.437)
		tube(centre,centre+Vector3.UP*.822,.113,local_wood,WOOD,7)
		tube(centre+Vector3.UP*.792,centre+Vector3.UP*.903,.862,local_wood,WOOD,13)
		for k in 4:
			var a:=k*PI*.5-.638
			var d:=Vector3(cos(a),.0,sin(a))
			var edge:=centre+d*1.147
			if (j==0 and k==0) or (j==1 and k==3):
				resident(edge+Vector3.UP*.516-d*.041,atan2(-d.x,-d.z),"rest",.342,2)
			tube(edge,edge+Vector3.UP*.44,.197,IRON,METAL,8,.118)
			tube(edge+Vector3.UP*.428,edge+Vector3.UP*.547,.317,local_wood,WOOD,10)
			bar(edge+Vector3.UP*.467+d*.271,edge+Vector3.UP*.944+d*.31,.077,local_wood,WOOD)
			tube(centre+Vector3.UP*.903+d*.481,centre+Vector3.UP*1.039+d*.481,.054,MILK,STONE,7,.057)
		var tint:=PLUM if info.region=="pol" else (ROSE if info.region in ["per","cyp"] else FIR)
		tube(centre+Vector3.UP*.839,centre+Vector3.UP*3.171,.049,BRASS,METAL,7)
		for k in 12:
			var a:=k*PI/6.
			var b:float=(k+1)*PI/6.
			var peak:=centre+Vector3.UP*3.124
			var c:=peak+Vector3(cos(a)*1.946,-.432,sin(a)*1.946)
			var d:=peak+Vector3(cos(b)*1.946,-.432,sin(b)*1.946)
			face(peak,c,d,peak,tint if k%2 else CANVAS,SAIL)
			face(c,d,d-Vector3.UP*.173,c-Vector3.UP*.171,tint,SAIL)


func orchard(walk:float,front:float) -> void:
	# A shaded side path along a line of trees. Dry locations use a
	# flat crown above head height, upland locations use upright poplars.
	var dry:bool=info.region in ["bwa","zwe","mex"]
	var crown:=Color("798140") if dry else Color("446b39")
	for j in 2:
		var x:float=minf(5.487,walk-1.111) if j==0 else -2.134
		var z:float=2.823 if j==0 else 1.61-front
		var u:=Vector3(x,.0,z)
		tube(u,u+Vector3.UP*.291,1.017,LIMESTONE,STONE,13)
		tube(u+Vector3.UP*.29,u+Vector3.UP*.344,.892,SLATE,STONE,13)
		var a:=u+Vector3.UP*(3.017 if dry else 2.216)
		tube(u,a,.186,BARK,WOOD,9,.113)
		for k in (16 if fine else 9):
			var phi:=k*2.39996
			var r:=real(.7,3.142) if dry else real(.313,1.28)
			var height:=real(.48,2.01) if dry else real(.813,4.067)
			var b:=a+Vector3(cos(phi)*r,height,sin(phi)*r)
			var e:=a.lerp(b,.487)-Vector3.UP*.217
			bar(a,e,.113,BARK,WOOD)
			bar(e,b,.061,BARK,WOOD)
			for t in (15 if fine else 7):
				var offset:=Vector3(real(-.521,.52),real(-.391,.47),real(-.51,.648))
				var p:=b+offset
				var size:=real(.342,.811)
				var across:=Vector3(cos(phi+t),real(-.23,.47),sin(phi+t))*size
				var end:=across.cross(Vector3.UP)*.83 if dry else Vector3.UP*size
				var color:=dye(crown,.367)
				face(p-across,p+end,p+across,p-end,color,LEAF)
				face(p-end,p+across,p+end,p-across,color,LEAF)
	var z0:=2.882-front
	var dx:=minf(3.696,walk-1.337)
	seat(Vector3(.0,.0,1.182),dx,-1.)
	resident(Vector3(dx+.416,.484,1.113),-2.87,"rest",.393,2)
	var p:=Vector3(dx,.0,z0)
	for s in [-1.,1.]:
		tube(p+Vector3(s*.668,.0,.0),p+Vector3(s*.668,.584,.0),.086,BARK,WOOD,8)
	box(p+Vector3.UP*.137,Vector3(2.161,.223,1.371),LIMESTONE)
	for i in 7:
		var h:=real(.337,.609)
		var tone:=dye(crown,.391)
		block(dx+.278*(i-3),h,z0,.348,h,.721,tone,LEAF)
		if fine:
			for k in 4:
				var u:=Vector3(dx+.278*(i-3)+real(-.113,.166),h*1.527,z0+real(-.316,.317))
				box(u,Vector3(.081,.119,.104),MILK if k%2 else JASMIN)


func arcade(front:float) -> void:
	# Open outward from a masonry colonnade. The contour follows an
	# elliptical arch with alternating local stone and brick voussoirs.
	var tint:=MILK
	var stripe:=ROSE
	var dark:bool=info.region in ["syr","jor"]
	var roof:=LIMESTONE
	if info.region in ["per","gnb","dom","ven"]:
		stripe=LIMESTONE
		roof=ROSE if info.region in ["ven","gnb"] else MILK
	elif dark:
		tint=Color("c29e78")
		stripe=BARK if info.region=="syr" else MILK
	var height:=4.627 if dark else 5.026
	var initial:=basis
	var start:=-minf(front-.791,4.427)
	# Front facade angled along the long edge of the square.
	basis=initial*Transform3D(Basis(Vector3.UP,-.741),Vector3(minf(1.833,front-3.14),.0,-2.31))
	for i in 2:
		var x:=i*6.82-3.411
		post(x,.0,.0,.392,.573,stripe,STONE,9,.474)
		post(x,.0,.377,height-1.784,.353,tint,STONE,11,.274)
		block(x,height-1.798,.0,.931,.281,.957,stripe)
		block(x,height-1.631,.0,1.16,.12,1.11,tint)
		if i==1:break
		for j in 21:
			var a:=PI*(1.-float(j)/21.)
			var b:=PI*(1.-float(j+1)/21.)
			var p:=Vector3(x+3.411+3.41*cos(a),height-1.564+1.356*sin(a),.0)
			var q:=Vector3(x+3.411+3.41*cos(b),height-1.564+1.356*sin(b),.0)
			var col:=stripe if j%2 else tint
			bar(p,q,.456,col)
			for s in [-1.,1.]:
				var u:Vector3=p+Vector3.BACK*.144*s
				var v:Vector3=q+Vector3.BACK*.144*s
				face(u,v,Vector3(v.x,height,v.z),Vector3(u.x,height,u.z),tint,PLASTER)
	block(.0,height+.247,1.237,8.243,.442,3.436,roof,PLASTER)
	if dark:
		for j in 18:
			block(-3.854+j*.454,height+.727,-.383,.311,.758,.316,tint)
	# Return under the wing of the adjacent residence.
	basis=initial
	for j in 3:
		post(-1.893,start+.313+j*3.247,.0,height+.12,.294,tint,STONE,10)
	block(-3.562,height+.381,start+3.427,4.438,.719,9.276,roof,PLASTER)


func gazebo() -> void:
	var green:=FIR if info.region=="idn" else SLATE
	var cap:=ROSE if info.region=="idn" else TEAL
	for i in 3:
		post(.0,.0,.171*i,.173*(i+1),4.761-i*.426,LIMESTONE,STONE,8)
	const H:=4.429
	for i in 8:
		var a:=i*PI*.25+(.549 if info.region=="ven" else .617)
		var b:=a+PI*.25
		var p:=Vector3(cos(a),.0,sin(a))*3.627
		var q:=Vector3(cos(b),.0,sin(b))*3.627
		tube(p,p+Vector3.UP*H,.117,green,WOOD,8,.131)
		tube(p,p+Vector3.UP*.924,.32,LIMESTONE,STONE,7,.237)
		bar(p+Vector3.UP*(H-.382),q+Vector3.UP*(H-.382),.183,green)
		bar(p+Vector3.UP*(H-1.181),p.lerp(q,.33)+Vector3.UP*(H-.383),.096,green)
		var lo:=p*1.311+Vector3.UP*(H-.217)
		var hi:=q*1.311+Vector3.UP*(H-.217)
		face(lo,hi,q*.462+Vector3.UP*(H+.792),p*.462+Vector3.UP*(H+.792),cap,TILE)
		bar(lo,hi,.121,BRASS)
		if i%2==0:
			var u:=p.lerp(q,.5)
			tube(u+Vector3.UP*(H-.436),u+Vector3.UP*(H-.896),.076,IRON,METAL)
			tube(u+Vector3.UP*(H-.936),u+Vector3.UP*(H-1.221),.18,GOLD,LAMP,8,.128)
	post(.0,.0,H+.713,H+.837,1.814,green,WOOD,8)
	post(.0,.0,H+.826,H+1.471,1.841,cap,TILE,8,.047)


func vineyard(walk:float,front:float) -> void:
	var blue:bool=info.region in ["grc","srb"]
	var wood:=MILK if blue else BARK
	var twine:=AZURE if blue else ROSE
	var width:=minf(4.243,walk-.213)
	var right:=width
	var left:=-3.182
	var length:=width-left
	var forward:=-minf(front-.581,3.948)
	var room:=3.676-forward
	for side in [right,left]:
		for j in 3:
			var z:float=forward+room*j*.5
			post(side,z,.0,3.565,.116,wood,WOOD,6)
			post(side,z,.0,.719,.194,LIMESTONE,STONE,8)
			for h in [.81,2.414]:
				post(side,z,h,h+.091,.149,twine,TILE,8)
		block(side,3.431,forward+room*.5,.196,.23,room+.286,wood,WOOD)
	for i in 17:
		var z:=forward+room*i*.0625
		block(right-length*.5,3.562,z,length+.53,.169,.131,wood,WOOD)
		if i%2==0:
			for j in (18 if fine else 8):
				var p:=Vector3(real(left,right),real(3.492,3.65),z+.115)
				var u:=Vector3(real(.154,.487),real(-.226,.16),real(-.244,.23))
				var v:=u.cross(Vector3.UP)
				face(p-u,p+v,p+u,p-v,dye(GREEN,.531),LEAF)
		if fine and i%3==1:
			post(right-.193,z,2.789,3.472,.035,BARK,WOOD,6)
			post(right-.193,z,2.637,2.889,.168,JASMIN if blue else PLUM,LEAF,7,.117)
	bush(Vector3(right-.126,.0,1.173),.63,1.789)


func viaduct(eye:Vector3) -> void:
	# The urban railway takes a separate level above the trolley wire.
	# The surveyor stands on the service path, behind a waist-high rail.
	var side:=boulevard+2.544
	var floor:=maxf(6.976,eye.y-2.344)
	var iron:bool=historic or info.region in ["usa","bel"]
	var shade:=Color("66433b") if iron else SLATE
	if info.region=="bel":shade=FIR
	if info.region=="mys":shade=AZURE
	at(Vector3(.0,floor,eye.z+.251))
	var width:=side*2.+.741
	block(.0,-.272,.0,width,.521,4.654,shade if iron else GREY,METAL)
	for s in [-1.,1.]:
		var x:float=side*s
		for z in [-1.794,1.794]:
			if iron:
				block(x,-.5*floor,z,.361,floor,.462,shade,METAL)
				for dz in [-.213,.213]:
					block(x,-.5*floor,z+dz,.592,floor,.082,shade,METAL)
				bar(Vector3(x,-3.156,z),Vector3(x-3.18*s,-.384,z),.193,shade,METAL)
			else:
				post(x,z,-floor,-.322,.446,LIMESTONE,STONE,10,.51)
				post(x,z,-1.721,-.328,.456,GREY,STONE,9,1.242)
		block(x,-.372,.0,.826,.621,5.317,shade)
		block(.0,.0,2.28*s,width,.211,.244,MILK)
		block(.0,.967,2.29*s,width,.086,.101,shade)
		for j in 21:
			var x1:=width*(j/20.-.5)
			post(x1,2.29*s,.0,1.017,.041,shade,METAL,6)
			if j%4==0 and s>0.:
				post(x1,2.27*s,.0,3.737,.089,shade,METAL,6)
				block(x1,3.647,1.116,.073,.13,2.546,shade)
				block(x1,3.531,.114,.313,.082,.42,MILK,LAMP,.431)
	# Two running rails, separate from the outer pedestrian apron.
	for i in 26:
		var u:=width*((i+.5)/26.-.5)
		block(u,.056,.956,.176,.082,1.947,BARK,WOOD)
	for dz in [.261,1.67]:
		block(.0,.174,dz,width,.16,.096,IRON,METAL)
	if not iron:
		for i in 6:
			block(-width*.427+i*width*.17,3.816,1.183,width*.166,.116,2.973,shade)
	var commuter:float= -signf(eye.x)*(side-1.714)
	resident(Vector3(commuter,.016,-1.743),PI,"view",.293,3)
	if info.region=="usa":
		# Fire escape on the right. Landings sit outside the apartments.
		for i in 4:
			var v:float=-4.473+i*3.073
			block(side-.614,v,-6.317,1.619,.134,3.974,IRON,METAL)
			for j in 10:
				post(side-1.387,-8.011+j*.383,v,v+.914,.043,IRON,METAL,6)
			block(side-1.387,v+.887,-6.302,.082,.076,4.013,IRON)
			for k in 11:
				block(side-.613,v+.293*k,-7.874+.28*k,.797,.073,.296,IRON,METAL)


func upper_deck(eye:Vector3) -> void:
	# Parked viewing bus, broadside to the curb. Clear of the moving
	# lanes, including the widened spacing around a planted median.
	var x:float=signf(eye.x)*(boulevard-1.164)
	var tint:=ROSE if info.region=="gbr" else AZURE
	var cream:=MILK if info.region=="gbr" else SAFFRON
	var y:=eye.y-1.731
	var height:=y
	at(Vector3(x,.0,eye.z+2.341))
	block(.0,.512,.0,1.936,.41,9.741,IRON,METAL)
	block(.0,.891,.0,2.196,.574,9.871,tint,METAL)
	block(.0,height,.0,2.193,.313,9.789,cream)
	var h:=height-1.124
	block(.0,1.081+.491*h,.0,2.071,h,9.771,SLATE,METAL)
	for j in 9:
		var u:=1.183*j-4.721
		block(.0,1.113+h*.5,u,2.183,h,.106,tint,METAL)
	for s in [-1.,1.]:
		var a:float=s*1.061
		for z in [-3.137,3.144]:
			tube(Vector3(a*.797,.486,z),Vector3(a*1.016,.486,z),.471,DARK,METAL,13)
			tube(Vector3(a*.97,.486,z),Vector3(a*1.034,.486,z),.189,SLATE,METAL,11)
		block(a,height+.486,.0,.083,.787,9.857,tint,METAL)
		block(a,height+.914,.0,.103,.082,9.887,cream)
		for j in 5:
			var z:=j*1.081-.134
			block(a*.643,height+.541,z,.617,.167,.673,SLATE)
			block(a*.643,height+.816,z+.289,.617,.619,.117,SLATE)
		block(a,height+1.05,-4.726,.081,1.67,.148,tint,METAL)
		block(a,1.583,-4.138,.236,.391,.314,SLATE,METAL)
	block(.0,height+.513,-4.857,2.148,.857,.167,tint,METAL)
	block(.0,height+.982,-4.857,2.157,.113,.186,cream)
	if fine:
		for side in [-1.,1.]:
			block(side*.93,height+1.371,-4.831,.223,.673,.042,GLASSY,GLASS,.68)


func upper_town(eye:Vector3) -> void:
	# The rearward view from the stair needs the opposite district and
	# the hillside beyond it, not an unbounded road behind the camera.
	var dwellings:=16 if fine else 11
	var ridge:Color=Color("7c7656") if info.region in ["bol","dza","tib"] else Color("526544")
	var atmosphere:Color=Color("515764")
	at(Vector3.ZERO)
	for j in range(dwellings):
		var x:float=-87.+j*174./(dwellings-1.)
		var z:=real(74.,103.)
		var h:=real(24.,47.)+14.*cos(x*.11)
		var tone:=dye(ridge,.236)
		post(x,z,-1.73,h,37.371,tone,34,8,6.938)
		post(x,102.+z,-4.,h+real(22.,58.),116.,dye(atmosphere,.31),34,7,4.03)
		for k in 4:
			var n:float=x+real(-7.1,7.1)
			var u:float=z-28.17+k*9.11
			var roof:=real(5.,9.641)+h*k*.129
			var base:Color=pick([MILK,SAFFRON,LIMESTONE,Color("be8863")])
			block(n,roof*.5,u,8.11,roof,7.71,base)
			block(n,roof,u,8.37,.427,8.239,ROSE if info.region in ["col","geo","dza"] else CHALK)
			front(n,roof-2.841,u-4.021,6.441,3.711,GLASSY,CITY,1.831)
	# A low opposing range of shops fills the far end of both the
	# avenue and the side street, without blocking the civic corner.
	for i in range(7):
		var x:float=(i-3)*7.441
		var h:=real(7.11,12.34)
		var tint:=MILK if info.region in ["dza","tib","rwa"] else (ROSE if i%2 else PINE)
		at(Vector3(x,.014,47.71),PI)
		block(.0,h*.5,-4.41,7.464,h,8.817,tint,PLASTER)
		block(.0,h,-4.41,7.619,.27,9.341,SLATE)
		front(.0,h*.63,.019,6.826,h*.627,GLASSY,CITY,2.13+.031*i)
		front(.0,1.416,.114,6.978,2.741,IRON,CITY,1.147)
	# Stone balustrade behind the stair landing.
	at(Vector3(eye.x-1.617,eye.y-2.431,-18.14))
	for j in 5:
		post(.0,-3.211+j*1.616,-.15,.946,.1,LIMESTONE,STONE,9)
	block(.0,1.,.0,.241,.11,6.672,LIMESTONE)


func bay(eye:Vector3) -> void:
	# Loges step out towards the intersection. A projecting beam,
	# thin balusters and embroidered line of tiles identify the house.
	var east:bool=info.region in ["geo","bol","per","mdg"]
	var modern:bool=not historic and info.region in ["ukr","slv"]
	var trim:=TEAL if east else (SLATE if modern else BARK)
	if info.region=="mdg":trim=Color("9b4619")
	if info.region=="geo":trim=Color("305682")
	var fascia:=MILK if info.region in ["mdg","per","slv","fra"] else (ROSE if east else FIR)
	var edge:=maxf(boulevard+.13,eye.x-1.542)
	var rear:=sidewalk+.756
	if info.layout=="square":
		rear=sidewalk+3.616+setback_m*.61
	var width:=maxf(2.314,rear-edge)
	var outside:=3.461
	var base:=eye.y-2.23
	at(Vector3(edge,base,eye.z+.287))
	block(width*.5,-.126,.0,width,.247,outside*2.07,fascia,WOOD)
	for s in [-1.,1.]:
		if not modern:
			post(.055 if s>.0 else width*.782,s*outside,.0,3.411,.094,trim,WOOD,8)
		bar(Vector3(-.047,.0,s*outside),Vector3(width,-1.723,s*outside),.14,trim)
		block(width*.5,.097,s*outside,width,.173,.126,trim,WOOD)
		block(width*.5,.863,s*outside,width,.137,.173,trim,WOOD)
		for j in 7:
			var x:float=(j+.5)*width/7.
			post(x,s*outside,.164,.791,.034,trim,METAL,5)
	block(.0,.131,.0,.133,.264,outside*2.08,trim)
	block(.0,.848,.0,.194,.133,outside*2.08,trim)
	for i in 30:
		var z:float=(i-14.5)*.23
		post(.013,z,.256,.827,.034,trim,METAL,6)
		if east:
			block(.0,.414,z,.131,.213,.228,fascia)
			box(Vector3(-.081,.54,z),Vector3(.04,.146,.151),BRASS,TILE,.5,Basis(Vector3.RIGHT,PI*.25))
		if i%6==0:
			box(Vector3(.0,-.222,z),Vector3(.387,.317,.231),BARK,WOOD)
	if modern:
		block(.0,.593,.0,.074,.673,outside*2.04,GLASSY,GLASS,.217)
	else:
		block(width*.491,3.434,.0,width+.646,.187,outside*2.134,fascia,WOOD)
		for j in 11:
			block(-.211,3.271,.628*(j-5),.612,.144,.199,trim,WOOD)
		for s in [-1.,1.]:
			var joist:float=.038 if s>.0 else width*.782
			bar(Vector3(joist,2.353,s*outside),Vector3(joist,3.342,s*(outside-.98)),.106,trim)


func corner(eye:Vector3) -> void:
	# Some squares are best seen from the curb. Keep a tactile piece
	# of the near side in the foreground, outside the traffic envelope.
	var side:=signf(eye.x)
	if info.region=="mng":side=-1.
	var x:=side*(boulevard+2.466)
	var z:=maxf(.561,eye.z-3.371)
	at(Vector3(x,.157,z),-PI*.5*side)
	if info.region=="afg":
		for i in 2:
			var c:=SAFFRON if i else ROSE
			post(1.481+i*.43,.0,.0,3.371,.098,BARK,WOOD,6)
			block(1.497+i*.433,1.897,.0,.409,2.731,.207,c,SAIL)
			for k in 7:
				block(1.497+i*.433,.841+k*.286,.116,.406,.087,.043,MILK,SAIL)
	elif info.region in ["prt","cze","gbr"]:
		var rim:=ROSE if info.region=="gbr" else FIR
		post(.0,.0,.0,4.027,.073,IRON,METAL,9)
		block(.0,1.937,.0,1.11,1.413,.132,rim)
		front(.0,1.982,.088,.961,1.17,PAPER)
		for k in 9:
			block(.0,2.431-k*.113,.103,.741,.049,.047,rim)
		post(.0,.0,3.279,3.631,.269,GOLD,LAMP,9,.322)
		post(.0,.0,3.623,3.869,.442,rim,METAL,11,.068)
	elif info.region=="fra":
		post(.0,.0,.0,.361,.719,FIR,METAL,13)
		post(.0,.0,.36,2.914,.641,FIR,METAL,13)
		for j in 7:
			var theta:=TAU*j/7.
			var p:=Vector3(sin(theta)*.644,1.587,cos(theta)*.644)
			box(p,Vector3(.519,1.83,.053),PAPER if j%2 else ROSE,STONE,.5,Basis(Vector3.UP,theta))
		post(.0,.0,2.883,3.196,.897,FIR,METAL,13,.831)
		post(.0,.0,3.197,3.841,.817,FIR,METAL,13,.071)
	else:
		bush(Vector3.ZERO,.494,1.713)
		seat(Vector3(.0,.0,-.211),-1.617,-1.)

