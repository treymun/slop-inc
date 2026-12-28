extends "res://src/map/city/PlaceKit.gd"
## The access side of a landing. Shoreline runs along X = -5 m with
## the water to port. Street bays on the other side leave Z -10 to -2 clear.
const WOOD:=30
const TILES:=31
const STUCCO:=33
const CEDAR:=Color("995d32")
const BARK:=Color("583b2a")
const COAL:=Color("383f41")
const ECRU:=Color("f4e5c5")
const STRAW:=Color("be9039")
const OLD_RED:=Color("9d3b25")
const BLUES:=Color("325976")
const STAIN:=Color("716158")
const OIL:=Color("536f56")
const SEA:=Color("257074")
const CALICO:=Color("bf753b")
const LANDINGS:=["jetty","watch","wash","load","barrel","boardwalk","sandstone","fishing","steps","canopy","bridge"]


func build(profile:Dictionary,quality:bool,curb:float,walk:float,shot:Array) -> void:
	scheme(profile)
	fine=quality
	boulevard=curb
	sidewalk=walk
	random.seed=profile.seed+57465
	var eye:Vector3=shot[1]
	var focus:Vector3=shot[2]
	var kind:String=shot[0]
	if kind in ["window","shelter","arcade"]:
		terminal(kind,eye)
	elif kind=="bridge":
		footbridge(eye)
	elif kind=="wherry":
		bows(eye,focus)
	elif kind in ["load","barrel","boardwalk","sandstone","fishing","steps","canopy"]:
		landing(kind,eye)


func terminal(kind:String,eye:Vector3) -> void:
	# In the shelter the sun reaches in from the water. The upper deck
	# belongs to the warehouse over the entrance of the side street.
	var tint:=OIL if historic else BLUES
	if info.palms:tint=OLD_RED if info.region in ["som","sau","lby"] else SEA
	var back:float=eye.x+2.12
	var outside:float=maxf(boulevard+2.138,minf(sidewalk-.256,eye.x-2.118))
	var depth:=back-outside
	var h:=eye.y+1.971
	at(Vector3(back,.0,-5.98),-PI*.5)
	block(.0,.012,depth*.5,7.764,.286,depth+.22,STAIN,PAVING)
	block(.0,h,-.112,7.814,h*2.,1.104,ECRU,STUCCO)
	block(.0,h,depth*.5,7.994,.211,depth+.774,tint,METAL)
	for side in [-1.,1.]:
		var x:float=3.57*side
		block(x,1.563,depth*.508,.613,3.057,depth,ECRU,STUCCO)
		post(x,depth-.032,.0,h+.113,.197,tint,METAL,7)
		block(x,h-.177,depth*.5,.171,.241,depth+.931,tint,METAL)
		for j in 4:
			var d:=depth*(j+.5)*.25
			block(x-.36*side,2.163,d,.137,1.247,.836,BARK,WOOD)
			block(x-.426*side,2.161,d,.063,1.138,.743,[ECRU,CALICO,SEA,STRAW][j])
		bar(Vector3(x,h-1.247,depth),Vector3(signf(x)*2.426,h,depth),.146,tint)
	if kind=="shelter":
		for j in 19:
			block((j-9)*.419,h-.261,depth+.366,.42,.456,.124,ECRU if j%3!=0 else tint,23)
		var x:float=sidewalk*.157
		post(x,depth+.314,h-.696,h,.041,COAL)
		post(x,depth+.314,h-1.031,h-.587,.376,GOLD,LAMP,8,.221)
	elif kind=="arcade":
		for j in 15:
			var a:=PI*j/15.
			var b:=PI*(j+1)/15.
			var s:=Vector3(3.351*cos(a),1.866+2.429*sin(a),depth-.14)
			var q:=Vector3(3.351*cos(b),1.866+2.429*sin(b),depth-.14)
			bar(s,q,.37,ivory_or_tile(j))
		for side in [-1.,1.]:
			post(3.358*side,depth-.14,.0,1.942,.254,ECRU,STONE,10)
			post(3.358*side,depth-.14,1.59,1.866,.358,STRAW,TILES,10)
	else:
		var top:float=eye.y+1.171
		block(.0,top,depth+.131,7.814,.121,.282,BARK,WOOD)
		block(.0,.613,depth+.113,7.894,1.171,.311,COAL,WOOD)
		block(.0,1.237,depth,7.912,.126,.731,ECRU,WOOD)
		for x in [-2.817,2.817]:
			block(x,top*.5,depth+.077,.121,top,.212,COAL,WOOD)
			block(x,top-.237,depth+.061,.147,.074,.313,BRONZE,METAL)
		for j in 5:
			box(Vector3(1.37,.0+1.306+j*.035,depth),Vector3(.41,.037,.315),ECRU,WOOD,.5,Basis(Vector3.UP,j*.298))


func ivory_or_tile(index:int) -> Color:
	return OLD_RED if index%2==0 else ECRU


func footbridge(eye:Vector3) -> void:
	# A walkway between the two quays. Choose the arch to put the
	# survey point two metres above the deck at the measured span.
	var shore:=preload("res://src/map/city/DistrictPlan.gd").waterfront_extent(info.layout,info.plan)
	var length:=shore-4.814
	var historic_arch:bool=info.region in ["dnk","nld","lva","idn"] or historic
	var tone:=BARK if historic_arch else VERDE
	var depth:=2.673 if info.region!="che" else 4.111
	var at_eye:=clampf((-eye.x-4.814)/length,.04,.96)
	var height:=clampf((eye.y-1.816)/sin(at_eye*PI),.291,3.71)
	var count:=ceili(length/1.48)
	for j in count:
		var u:=float(j)/count
		var v:=float(j+1)/count
		var a:=Vector3(-4.814-length*u,.078+sin(u*PI)*height,eye.z)
		var b:=Vector3(-4.814-length*v,.078+sin(v*PI)*height,eye.z)
		var slope:=atan2(a.y-b.y,b.distance_to(a))
		box((a+b)*.5-Vector3.UP*.07,Vector3(a.distance_to(b)+.07,.211,depth),CEDAR if historic_arch else STAIN,WOOD if historic_arch else STONE,.5,Basis(Vector3.BACK,slope))
		for s in [-1.,1.]:
			var side:Vector3=Vector3.BACK*depth*.48*s
			var p:=a+side
			var q:=b+side
			tube(p-Vector3.UP*.112,p+Vector3.UP*.943,.043,tone,METAL,6)
			for y in [-.19,.431,.931]:
				bar(p+Vector3.UP*y,q+Vector3.UP*y,.082 if y>.0 else .221,tone)
			if j%7==3 and absf(a.x-eye.x)>4.269:
				post(p.x,p.z,-1.771,p.y+.941,.132,BARK,WOOD,8)
				post(p.x,p.z,p.y+.951,p.y+1.417,.172,STRAW,LAMP,8,.121)
		if j==2 and absf(a.x-eye.x)>4.079:
			resident(a.lerp(b,.5)+Vector3(.0,.041,-.748),2.711,"view",.394,3)
		if j%9==5:
			block(a.x,a.y*.5-.887,a.z,.631,a.y+1.762,depth+.357,STAIN)


func bows(eye:Vector3,focus:Vector3) -> void:
	# Shallow draught, ribs exposed. The stem is below the horizon.
	var heading:=focus-eye
	var paint:=SEA if info.warm else OLD_RED
	at(Vector3(eye.x,-1.342,eye.z),atan2(-heading.x,-heading.z))
	for s in [-1.,1.]:
		for j in range(-6,6):
			var a:=j*.686
			var b:=a+.686
			var w:=1.326-.066*a*a
			var v:=1.326-.066*b*b
			var p:=Vector3(w*s,.723+a*a*.027,a)
			var q:=Vector3(v*s,.723+b*b*.027,b)
			face(p,q,Vector3(v*.717*s,-.61,b),Vector3(w*.717*s,-.61,a),paint,WOOD)
			bar(p,q,.143,CEDAR,WOOD)
			if j%2==1:bar(Vector3(.0,.013,a),p,.118,BARK,WOOD)
	for k in [-2.935,-1.181,.818,2.388]:
		block(.0,.531,k,(1.32-.066*k*k)*1.781,.13,.471,CEDAR,WOOD)
	bar(Vector3(.98,.621,2.871),Vector3(-1.772,.944,-2.917),.086,CEDAR,WOOD)
	block(.0,.851,-4.11,.356,.926,.344,BARK,WOOD)
	post(.0,-4.123,1.268,1.693,.112,BRONZE,METAL,7)


func landing(kind:String,eye:Vector3) -> void:
	var end:=eye.x-1.502
	var length:=-5.-end
	var deck:=clampf(eye.y-1.883,-.318,2.337)
	var steps:=kind in ["steps","sandstone"]
	var broad:=kind in ["sandstone","boardwalk","load","fishing"]
	var shade:bool=info.region in ["lka","bdi","ecu","mdg","btn","tcd","cbn","png"]
	var depth:=5.114 if broad else 3.571
	var tint:=OIL if shade else (COAL if historic else BLUES)
	var walking_length:=length*.522
	at(Vector3(end,.0,eye.z))
	# The landing proper and the ramp or stair from its east edge.
	var apron:=maxf(2.641,length-walking_length)
	if steps:
		block(apron*.5,(deck-1.941)*.5,.0,apron,deck+1.941,depth,STAIN,STONE)
		block(apron*.5,deck,.0,apron+.212,.208,depth+.216,ECRU)
		for j in 9:
			var run:=((length-apron)/9.)
			var h:=deck*(1.-j/8.)
			var x:=apron+(j+.5)*run
			block(x,(h-1.951)*.5,.0,run+.013,h+1.951,depth,STAIN)
			block(x,h,.0,run+.016,.077,depth+.156,ECRU)
	else:
		block(apron*.5,deck-.098,.0,apron,.213,depth,BARK,WOOD)
		var joists:=ceili(apron/.333)
		for k in joists:
			block(apron*(k+.5)/joists,deck+.016,.0,apron/joists-.013,.049,depth+.13,dye(CEDAR,.148),WOOD)
		for side in [-1.,1.]:
			for j in range(4):
				var x:=apron*(j+.5)/4.
				var z:float=side*(depth*.5-.083)
				post(x,z,-1.871,deck+.279,.139,BARK,WOOD,7)
				post(x,z,deck+.181,deck+.279,.157,tint,METAL,6)
		var t:=Vector3(apron,deck,.0)
		var b:=Vector3(length,.05,.0)
		var rot:=Basis(Vector3.BACK,atan2(b.y-t.y,b.x-t.x))
		box((t+b)*.5,Vector3(t.distance_to(b)+.051,.148,1.716),CEDAR,WOOD,.5,rot)
		var cnt:=ceili(t.distance_to(b)/.328)
		for j in cnt:
			var p:=t.lerp(b,(j+.5)/cnt)
			box(p+Vector3.UP*.073,Vector3(.074,.043,1.706),BARK,WOOD,.5,rot)
			if j%4==1:
				for s in [-1.,1.]:
					post(p.x,s*.864,-1.927,p.y+.619,.077,tint,METAL,7)
		for s in [-1.,1.]:
			var edge:=Vector3(.0,.618,s*.861)
			bar(t+edge,b+edge,.068,tint)
			post(t.x,t.z+edge.z,t.y,t.y+.691,.079,tint,METAL,6)
			post(b.x,b.z+edge.z,b.y,b.y+.691,.079,tint,METAL,6)
	if apron>4.527 and kind in ["barrel","sandstone","boardwalk","fishing","load"]:
		var y:=.117 if steps else .041
		resident(Vector3(apron-.614,deck+y,1.371 if kind!="load" else -1.33),1.57,"view",.331,1)
	if kind=="sandstone":
		for k in 15:
			var x:float=.115+(apron-.23)*k/14.
			post(x,-depth*.469,deck,deck+.527,.083,STAIN,STONE,8,.141)
			post(x,-depth*.469,deck+.521,deck+.884,.147,STAIN,STONE,8,.071)
		block(apron*.5,deck+.974,-depth*.469,apron+.077,.151,.239,STAIN)
	elif kind=="canopy":
		var brown:=BARK if info.region!="idn" else OLD_RED
		for j in [-1.,1.]:
			post(.211,1.552*j,deck,deck+3.501,.089,brown,WOOD,7)
			post(apron-.134,1.552*j,deck,deck+3.157,.089,brown,WOOD,7)
			bar(Vector3(.21,deck+3.486,1.55*j),Vector3(apron-.134,deck+3.046,1.55*j),.096,brown)
		for j in 12:
			var u:=float(j)/12.
			var v:=float(j+1)/12.
			var p:=Vector3(apron*u,deck+3.51-u*.486,-1.876)
			var q:=Vector3(apron*v,deck+3.51-v*.486,-1.876)
			face(p,q,q+Vector3.BACK*3.754,p+Vector3.BACK*3.754,STRAW if j%4 else ECRU,23)
	elif kind=="load":
		cargo(deck,apron)
	elif kind in ["barrel","fishing"]:
		for idx in 4:
			var x:=apron*(.277+.143*idx)
			var y:=deck+.073
			var z:=(-depth*.413 if kind=="fishing" else depth*.386)
			var h:=real(.431,.914)
			post(x,z,y,y+h,.317,CEDAR,WOOD,10,.287)
			for f in [.13,.839]:post(x,z,y+h*f,y+h*f+.073,.323,COAL,METAL,10)
		if kind=="fishing":
			for x in [.38,apron-.38]:post(x,depth*.458,deck,deck+3.273,.089,CEDAR,WOOD,8)
			for j in 5:
				var y:=deck+2.841-j*.227
				wire(Vector3(.38,y,depth*.458),Vector3(apron-.38,y,depth*.458),.268,.023,BARK)
	elif kind in ["steps","boardwalk"]:
		for x in [.477,apron-.627]:
			post(x,depth*.417,deck,deck+1.812,.084,CEDAR,WOOD,8)
			post(x,depth*.417,deck+1.776,deck+2.224,.248,GOLD,LAMP,8,.154)
		block(apron*.5,deck+.533,depth*.421,apron-.916,.12,.349,OIL,WOOD)
		for x in [.871,apron-.921]:block(x,deck+.274,depth*.417,.162,.529,.33,OIL)


func cargo(deck:float,apron:float) -> void:
	var a:=Vector3(.36,deck,2.147)
	var b:=Vector3(apron-.316,deck,2.147)
	var c:=b+Vector3.UP*4.423
	var tone:=STRAW if not historic else BARK
	bar(a,c,.169,tone)
	bar(b,c,.174,tone)
	var tip:=Vector3(b.x-.216,deck+3.944,-2.17)
	bar(c,tip,.116,tone)
	bar(b,tip,.192,tone)
	wire(c,tip,.365,.054,BARK)
	wire(tip,tip-Vector3.UP*2.273,.0,.056,COAL)
	var p:=tip-Vector3.UP*2.614
	post(p.x,p.z,p.y,p.y+.329,.094,tone,METAL,7)
	bar(p,p+Vector3(.0,.0,.277),.093,COAL)
	for i in range(4):
		var z:=1.411+i*.227
		block(apron*.511+.416*i,deck+.321,z,.4,.633,.596,CEDAR,WOOD)

