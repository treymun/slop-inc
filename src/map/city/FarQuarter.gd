extends "res://src/map/city/PlaceKit.gd"
## Only the nearest block needs doors, shop interiors and mouldings.
## Across the cut the silhouette and urban mass carry the location.
const INK:=Color("44464a")
const MORTAR:=Color("c8af88")
const SHALE:=Color("515964")
const BARK:=Color("644331")
const TERRA:=Color("8f4531")
const MOSS:=Color("294734")
const OAT:=Color("af894d")
const LAKE:=Color("437480")
const GLINTS:=Color("779aab")
const NB:=Color("5d5f5f")


func setup(data:Dictionary,detail:bool) -> void:
	scheme(data)
	fine=detail
	random.seed=data.seed+19274


func skyline() -> void:
	var count:=21 if fine else 14
	var rural:=quarter in ["cart","cliff","cove","jungle","jetty"]
	for ring in (2 if fine and not rural else 1):
		var width:float=(248.+61.*ring)/count
		for j in count:
			var x:float=(j-count*.5)*width
			if absf(x)<18.+width*.62: continue
			if harbour and x<.0:continue
			var z:=real(-108.,-91.)-ring*47.
			var h:=real(9.,18.82)+(4.41+rise*2.485)*ring
			if quarter=="tower":h*=real(1.1,2.18) if not historic else 1.29
			if quarter=="slab":h*=1.441
			if rural:h*=real(.39,.82)
			if historic:h*=.67
			at(Vector3(x,.0,z),real(-.18,.18))
			lot(width*.956,h,j,true)
	# Closing block at the threshold. The centre remains open, a
	# framed view to the landmark, not a tower planted on a roof.
	for i in range(-5,6):
		if i==0 or (harbour and i<1):continue
		var x:=i*10.82+signf(i)*2.94
		var h:float=real(5.817,12.27)*(.797 if historic else 1.)
		if rural:h*=.59
		if i in [-1,1]:h*=.773
		at(Vector3(x,.0,-69.81),signf(i)*-.4)
		lot(10.49,h,abs(i*2),false)
	at(Vector3.ZERO)


func distant_bank() -> void:
	var distance:float=preload("res://src/map/city/DistrictPlan.gd").waterfront_extent(info.layout,info.plan)
	var massive:=quarter in ["slab","tower","masonry","works"]
	var revetment:=Color("86715c") if not massive else Color("686867")
	block(-distance-57.,-.979,-32.,114.,2.201,197.,revetment)
	block(-distance-.19,.123,-32.,.787,.317,197.,CHALK)
	block(-.5*distance,-.9,-101.,distance+.716,2.4,54.,revetment)
	var span:=8.13 if quarter=="gables" else (16.56 if massive else 10.478)
	var count:=ceili(139./span)
	for i in count:
		var z:=53.-span*i
		var x:float= -distance-2.13-real(.0,setback_m*.79)
		var h:float=real(6.,12.9)+rise*1.3
		if massive:h*=real(1.25,2.41)
		if historic:h*=.631
		if quarter in ["cart","cliff","cove","jungle","jetty"]:h*=.594
		at(Vector3(x,.142,z),PI*.5)
		lot(span*.977,h,i,false)
		if i%3==0:
			for j in 3:post(j*1.536,1.272,-1.823,.097,.119,INK,STONE,6)
	if quarter not in ["tower","slab","gables"]:
		for i in range(4,ceili(distance/8.)+1):
			var x:= -i*8.
			at(Vector3(x,.0,-81.),.0)
			lot(8.,real(4.1,8.307),i,false)
	at(Vector3.ZERO)


func lot(w:float,h:float,j:int,far:bool) -> void:
	if quarter in ["cliff","cove","jungle","jetty","cart"] and j%3!=1:
		copse(w,h,quarter=="cliff")
		return
	var tone:Color
	match quarter:
		"tower":tone=pick([GLINTS,NB,CHALK,LAKE])
		"slab":tone=pick([CHALK,GREY,Color("bb9879")])
		"masonry","works":tone=pick([TERRA,Color("a07458"),Color("79605b")])
		"gables":tone=pick([TERRA,Color("9d734e"),Color("345865"),CHALK])
		"fort","cart":tone=pick([OAT,MORTAR,Color("be7252")])
		_:tone=pick([CHALK,MORTAR,GREY])
	var depth:=w*1.02
	var col:=dye(tone,.171)
	block(0.,h*.5,-depth*.5,w-.128,h,depth,col)
	if quarter=="fort":
		var radius:=w*.171
		for i in range(5):
			block(w*(i*.218-.432),h+.537,-.264,w*.111,1.109,.556,col)
		if j%2==0:
			post(-w*.31,-.96,.0,h+2.36,radius,MORTAR,STONE,9,radius*.871)
			post(-w*.31,-.96,h+2.28,h+2.662,radius,OAT,STONE,9)
		return
	var floors:=clampi(roundi(h/3.32),1,10)
	var area:float=.941 if quarter=="tower" and not historic else .719
	front(.0,h*.521,.021,w*area,h*.81,GLASSY,CITY,float(floors)+.037*j)
	if quarter=="tower" and not historic:
		var slim:=j%2==1
		var tile:=Color("6d93ab")
		block(.0,h+.161,-depth*.5,w+.44,.408,depth+.41,CHALK)
		var a:=.763 if slim else .43
		var top:=h*real(.063,.363)
		block(.0,h+.5*top,-depth*.5,w*a,top,.879*depth,iron_or_glass(j))
		if slim:
			post(w*.21,-depth*.589,h+top-.159,h+top+3.471,.126,INK,METAL,6)
		else:
			block(.0,h+top,-depth*.5,w*(a+.051),.349,.906*depth,CHALK)
		if far:return
		for i in range(3 if slim else 5):
			var x:float=w*((.41 if slim else .207)*i-.41)
			block(x,h*.506,.138,.269,h,.244,tile,METAL)
	elif quarter=="slab":
		block(.0,h+.347,-depth*.5,w+.273,.714,depth+.22,masonry(j))
		if far:return
		for k in floors:
			if k%2 or k==0:
				block(.0,(k+.981)*h/floors,.17,w,.146,.926,CHALK)
		block(-.21*w,h*.512,.24,w*.139,h,.66,GREY)
	elif quarter=="works":
		if j%3==1:
			post(w*.247,-depth*.72,h*.47,h+9.44,.611,TERRA,STONE,7,.413)
			post(w*.247,-depth*.72,h+8.29,h+8.888,.541,CHALK,STONE,7)
		for s in [-1.,1.]:
			box(Vector3(w*s*.243,h+.927,-depth*.5),Vector3(w*.571,.132,depth+.186),SHALE,TIMBER_ID,.1,Basis(Vector3.BACK,.296))
		if not far:
			for i in 4:block(i*w*.256-w*.38,h*.507,.163,.477,h,.31,TERRA)
	else:
		var rural:=quarter in ["cove","jungle","cart","jetty","cliff"]
		var roof:Color=TERRA if quarter in ["masonry","stone","jungle"] else SHALE
		if quarter=="gables":roof=pick([SHALE,INK,TERRA])
		if not rural and quarter!="gables" and j%4==1:
			block(.0,h+.126,-depth*.5,w+.211,.376,depth+.191,roof)
			post(.0,-1.4,h,h+1.96,.311,masonry(j),STONE,6)
		else:
			var height:float=w*(.433 if quarter=="gables" else (.173 if rural else .247))
			gable(w+.134,h,h+height,depth+.183,col,roof,CHALK)
			if quarter=="gables" and not far:
				front(.0,h+height*.343,.237,1.13,1.041,GLASSY,GLASS,.337)
				block(.0,h+height,-depth*.5,.241,.248,depth+.38,INK)


const TIMBER_ID:=30


func masonry(idx:int) -> Color:
	return CHALK if idx%2==1 else MORTAR


func iron_or_glass(idx:int) -> Color:
	return GLINTS if idx%2 else SHALE


func copse(w:float,h:float,cold:bool) -> void:
	var tree:=quarter=="jungle" or quarter=="jetty"
	var r:=w*.61
	var foot:=Color("627153") if tree else (SHALE if cold else Color("a08561"))
	var y:=minf(h*.52,3.98)
	post(0.,-r,-.514,y,r,dye(foot,.36),34,9,r*.891)
	if cold:
		var tip:=Vector3(r*real(-.3,.3),h*1.41,-r)
		for k in 7:
			var a:=k*TAU/7.
			var b:float=(k+1.)*TAU/7.
			var p:=Vector3(cos(a)*r,-1.,sin(a)*r-r)
			var q:=Vector3(cos(b)*r,-1.,sin(b)*r-r)
			face(p,q,tip,tip,dye(SHALE,.297),34,.47)
	else:
		for k in 4:
			var x:float=(k-1.5)*w*.24
			var h1:=y+real(1.9,5.69)
			var tone:=MOSS if tree else Color("756b36")
			post(x,-r,y-.941,h1,.176,BARK,TIMBER_ID,5,.098)
			post(x,-r,h1-.324,h1+.874,w*.19,dye(tone,.283),LEAF,6,w*.063)

