extends "res://src/map/city/Facades.gd"

const Approach:=preload("res://src/map/city/Approaches.gd")
const Section:=preload("res://src/map/city/StreetSection.gd")
const Terrain:=preload("res://src/map/city/Landforms.gd")
const Landmark:=preload("res://src/map/city/Landmark.gd")

func compose(profile: Dictionary, detailed: bool) -> void:
	scheme(profile)
	plaza=info.layout=="square"
	hillside=info.layout=="steps"
	market=info.layout=="market"
	siding=info.layout=="rail"
	cool=info.frigid
	intimate=style in ["ice","fjord","chalet","sahel","veranda","tin"]
	turn_left=info.left
	tokyo = info.architecture == "tokyo"
	hall = info.architecture == "berlin"
	random.seed = info.seed
	fine = detailed
	sidewalk = boulevard+(5.213 if plaza or market else 2.98)
	if market and section in ["bazaar","covered"]:sidewalk-=.72
	if section in ["banks","sunken"]:sidewalk+=1.1
	skyline()
	road()
	if harbour: quay()
	lots()
	furniture()
	monument()
	disruption()
	streetside()
	var terrain:=Terrain.new()
	terrain.shape(info,fine)
	append_section(terrain)
	var craft:=Landmark.new()
	craft.make(info,fine)
	append_section(craft)
	if not hall and not tokyo:
		civic_lot()
		var frontage:=Section.new()
		frontage.build(info,fine,boulevard,sidewalk)
		append_section(frontage)
	var works:=preload("res://src/map/city/LocalWorks.gd").new()
	works.build(info,fine,boulevard,sidewalk)
	append_section(works)
	var relay:=preload("res://src/map/city/StreetPost.gd").new()
	relay.assemble(info,fine,boulevard)
	append_section(relay)
	var approach:=Approach.new()
	approach.compose(info,fine,boulevard,sidewalk)
	append_section(approach)


func civic_lot() -> void:
	# Level landing with a clear working face and a continuous footpath.
	# Origin of the local model is at the finished surface, y = 0.
	at(Vector3.ZERO)
	if not harbour:
		block(boulevard+5.048,-.108,-6.,6.293,.216,7.061,GREY,PAVING)
		for j in [1.952,8.103]:
			block(boulevard+j,-.032,-6.,.196,.082,7.087,CHALK)
		return
	var piling := Color("624937")
	var timber := Color("9d7853")
	for x in [-9.201,-5.179]:
		for z in [-6.048,-2.691,.731]:
			post(x,z,-1.81,-.068,.156,piling,WOOD,7)
			post(x,z,-.739,-.539,.172,IRON,METAL,7)
		block(x,-.237,-2.7,.245,.219,7.261,piling,WOOD)
	for i in 28:
		block(-7.041,-.091,.822-i*.261,4.859,.182,.254,dye(timber,.123),WOOD)
	block(-9.471,-.156,-2.695,.118,.262,7.28,IRON,METAL)
	for z in [-6.116,.714]:
		block(-7.136,-.171,z,4.86,.244,.171,piling,WOOD)
		post(-9.258,z,-.086,.641,.107,IRON,METAL,8)
		post(-9.258,z,.633,.741,.172,IRON,METAL,8)


func skyline() -> void:
	if not tokyo and not hall:
		var distant:=preload("res://src/map/city/FarQuarter.gd").new()
		distant.setup(info,fine)
		distant.skyline()
		append_section(distant)
		return
	# Different densities and actual roof ridges at each depth.
	for ring in 3:
		var count := 22 if fine else 16
		var breadth := 284.+ring*81.
		for j in count:
			var x := ((j+.32)/count-.5)*breadth
			var z := -94.-ring*48.+real(-13.,13.)
			var h := real(5.+ring*1.3,18.+ring*7.8)
			if harbour and x<2.:continue
			if intimate:h*=.422
			if market or hillside:h*=.676
			if tokyo:h*=real(1.,2.43)
			if style in ["loft","east","yokohama","concrete","shanghai"] and not historic:h*=real(1.096,2.627)
			if historic:h*=.59
			var w := real(.65,1.3)*breadth/count
			var facade := dye(Color("808585"),.419)
			if ring==0 and absf(x)-w*.5<9.31:continue
			block(x,h*.5,z,w,h,15.,facade)
			front(x,h*.55,z+7.51,w*.893,h*.801,dye(GLASSY),CITY,float(random.randi_range(4,9))+.015*j)
			if j%3==0 and not historic:
				block(x+.67,h+.929,z,w*.48,1.86,8.,IRON)
				post(x-.439,z,h,h+real(4.,9.),.063,IRON)
	# A stepped silhouette narrows the open end of the street.
	for i in range(-4,5):
		if harbour and i<1:continue
		var h:=real(7.,17.)*(.7 if historic else 1.)
		if intimate:h*=.42
		if i==0 and not hall and not tokyo:h*=.269
		block(i*9.,h*.5,-72.,8.98,h,8.,dye(CHALK,.31))
		front(i*9.,h*.51,-67.984,8.2,h*.94,GLASSY,CITY,6.+.023*i)
		block(i*9.,h,-72.,9.2,.373,8.38,IRON,EAVE)


func road() -> void:
	var edge:=boulevard
	var road_col := Color("69594a") if historic else Color("55555a")
	if harbour:
		block(39.95,-.853,-12.,90.,1.697,140.,road_col,ASPHALT)
	else:
		block(0,-.159,-12.,230.,.31,140.,road_col,ASPHALT)
	for side in [-1,1]:
		var j:=float(side)
		if harbour and j<0.: continue
		for pitch in [[-81.,-10.],[-2.,51.]]:
			var middle: float=(pitch[0]+pitch[1])*.5
			var depth: float=pitch[1]-pitch[0]
			block(j*(edge+18.),.042,middle,36.,.212,depth,Color("978f84"),PAVING)
			block(j*(edge+.077),.119,middle,.143,.084,depth,CHALK)
			for z in range(int(pitch[0])+1,int(pitch[1]),4):
				if fine:
					block(j*(edge+.078),.153,z,.166,.026,.026,IRON)
				if z%12==1:
					block(j*(edge-.167),.002,z,.233,.012,.464,IRON,METAL)
					for t in 6:block(j*(edge-.167),.012,z-.183+.068*t,.196,.011,.037,DARK)
	if historic:return
	var white_line:=Color("b5b0a1")
	for i in range(-70,40,6):
		if i in range(-13,2):continue
		block(0,.0001,i,.109,.009,2.616,white_line,PAINT)
		if boulevard>5.:
			for side in [-1,1]:
				block(side*4.16,.0001,i,.067,.009,4.4,white_line,PAINT)
	for crossing in [-10.87,-1.13]:
		var stripes:=roundi(edge/.51)
		for i in range(-stripes,stripes):
			block(i*.51+.258,.004,crossing,.277,.009,1.98,white_line,PAINT)
	block(-edge*.5,.001,1.22,edge*.9,.012,.276,white_line,PAINT)
	block(edge*.5,.001,-13.25,edge*.9,.012,.277,white_line,PAINT)
	if hall or siding and not tokyo:
		for side in [-1,1]:
			for r in [-.719,.719]:
				var x: float=2.11*side + r
				block(x,.004,-13.,.14,.012,126.,IRON)
				block(x,.011,-13.,.049,.009,126.,GREY,METAL)


func lots() -> void:
	for side in [-1.,1.]:
		if harbour and side<0:continue
		var j:=0
		var strips:= [[-58.,-10.1],[-1.9,34.]]
		if not hall and not tokyo:
			if (section in ["sheds","banks","sunken"] or fixture=="fountains") and side < .0:
				strips=[[-58.,-24.],[-1.9,34.]]
			elif section == "mews" and side<0.:
				strips=[[-58.,-11.],[-1.97,33.]]
			elif section == "axial" and not harbour:
				strips=[[-58.,-32.3],[-27.7,-10.1],[-1.9,34.]]
		if tokyo: strips=[[-58.,-27.4],[-19.15,-10.1],[-1.91,34.]]
		for strip in strips:
			var z: float=strip[0]
			while z<float(strip[1])-.1:
				var w:=real(5.8,9.) if tokyo else real(9.3,14.1)
				if style in TIMBER:w=real(6.121,8.419)
				if style in EAST:w=real(6.471,10.297)
				if side>0. and z<0 and z>-3 and hall:w=18.9
				if z+w+5.8 > float(strip[1]):w=strip[1]-z
				var setback:=real(.036,.61)
				var street_z:=z+w*.5
				if not hall and not tokyo:
					if side < .0:
						setback+=setback_m
						if street_z>-.9 and Approach.opens_court(info):
							setback+=10.71
						if section=="banks":setback+=3.09
						if section=="courtyard":setback+=2.153
					elif street_z < -10.:
						if harbour:setback+=setback_m*minf(1.,-street_z*.035)
						elif section=="axial":setback+=setback_m*.46
						elif section in ["mall","median"]:setback+=1.3
					elif plaza and z> -3. and z<1.:setback+=2.31+setback_m*.61
					elif harbour:setback+=setback_m*.198
				var lift:=.0
				if hillside:
					lift=clampf(.3-street_z*.046,.0,2.081)
					if side<.0:lift+=1.4+minf(1.3,setback_m*.394)
				at(Vector3(float(side)*(sidewalk+setback),.146+lift,street_z),-PI*.5*side)
				if lift>.0:
					block(.0,-lift*.5,-3.325,w,lift+.037,7.31,Color("736458"))
					var steps:=ceili(lift/.194)
					for k in steps:
						var rise:=lift*(steps-k)/steps
						block(.0,rise*.5-lift,.214*(k+1),w,rise,.261,Color("baa994"))
				if setback>1. and lift<=.0:
					block(.0,.046,setback*.5,w-.011,.092,setback,Color("967558"),PAVING)
					block(.0,.032,setback+.081,w-.014,.064,.18,CHALK)
				if hall and side>0. and z<0 and z>-3:
					station(w)
				elif style=="swahili":
					warehouse(w,j)
				elif hall or tokyo:
					var levels:=random.randi_range(4,6)
					if tokyo:levels=random.randi_range(4,10)
					apartment(w,levels,j,z>-39.)
				else:
					frontage(w,j,z> -31. and z<21.,side>0. and z> -3. and z<1.)
				z+=w
				j+=1
	# Closing the two streets perpendicular to ours makes the camera
	# reveal a real second block through the intersection.
	if not harbour:
		for k in [-1.,1.]:
			for j in 6:
				var x: float=k*(sidewalk+11.+j*9.+(setback_m if k < 0. else .0))
				# The upper landing is wider than a shopfront. Continue
				# the cross street behind the stone retaining wall.
				if k<.0 and section in ["banks","sunken","sheds"]:x-=4.753
				at(Vector3(x,.146,-10.212),0.)
				if not hall and not tokyo:afar(8.94,j)
				else:apartment(8.94,random.randi_range(3,5),j,false)
	at(Vector3.ZERO)


func apartment(w: float, floors: int, serial: int, detail: bool) -> void:
	var h:=3.751+floors*3.134
	var pal: Array = [Color("ac8773"),Color("d2bf9e"),Color("a79b89"),Color("a29885"),Color("96705e")]
	if tokyo:pal=[Color("989d9e"),Color("648289"),Color("c7b594"),Color("85736e"),Color("9e9d9e")]
	var wall: Color = pick(pal)
	var coping:=wall.darkened(.24)
	block(0,h*.5,-5.,w-.078,h,9.99,wall)
	block(0,h,-5.,w+.03,.36,10.61,coping)
	block(0,1.799,.031,w-.1,3.577,.16,coping)
	block(0,3.64,.131,w+.05,.234,.376,wall.lightened(.083))
	if detail and absf(basis.origin.z+w*.5+10.1)<.1:
		var initial:=basis
		var side:float=signf(basis.origin.x)
		at(initial*Vector3(w*.5*side,0.,-4.999),0.)
		corner(h,floors,wall)
		basis=initial
	if not detail:
		front(0,(h+3.45)*.5,.032,w*.868,h-4.11,GLASSY,CITY,float(floors)+.093*serial)
		front(0,1.833,.116,w*.907,2.846,GLASSY,CITY,2.04+.022*serial)
		return
	var bays:=maxi(2,int(w/2.517))
	var ww:=w/bays
	var glass:=dye(GLASSY,.261)
	for j in floors:
		var yy:=5.351+3.134*j
		if tokyo or j%2==0:block(0.,yy-1.553,.078,w-.037,.149,.22,coping)
		for i in bays:
			var x:=w*-.5+ww*(.5+i)
			var slot:=real(0.,1.)
			var win:=ww*(.807 if tokyo else .541)
			front(x,yy,.018,win+.161,2.064,IRON)
			front(x,yy,.034,win,1.886,glass,GLASS,slot)
			if fine:block(x,yy-.973,.12,win+.311,.142,.326,CHALK)
			if fine and not tokyo:
				if j==0:
					block(x,yy+1.143,.146,win+.514,.146,.31,wall.lightened(.19))
					for s in [-1.,1.]:block(x+s*win*.473,yy+1.012,.123,.146,.271,.197,coping)
				front(x,yy-1.251,.016,win*.872,.328,coping)
				front(x,yy-1.251,.024,win*.782,.266,wall)
			if fine and tokyo and (i==bays-1 and j%2==1):
				block(x,yy-.669,.278,.813,.557,.427,IRON)
				block(x,yy-.669,.291,.774,.536,.441,Color("aea99c"))
				tube(Vector3(x+.117,yy-.66,.512),Vector3(x+.117,yy-.66,.543),.208,GREY,METAL,9)
				for k in range(4):
					block(x+.12,yy-.801+k*.087,.547,.323,.041,.031,IRON)
				bar(Vector3(x-.319,yy-.696,.431),Vector3(x-.639,yy-.756,.077),.061,GREY)
			if (tokyo and i==0) or (not tokyo and i==bays-2 and j%2==1):
				block(x,yy-1.16,.4,ww,.182,.86,coping)
				block(x,yy-.664,.805,ww,.07,.056,IRON,METAL)
				for p in 5:
					block(x+ww*(p*.239-.48),yy-.934,.79,.048,.515,.059,IRON,METAL)
	if tokyo:
		block(.19,h+1.832,-4.,w*.57,3.604,4.,coping)
		block(-.43,h+2.571,-3.,.064,7.2,.064,IRON)
		block(-.43,h+5.967,-3.,2.41,.045,.045,IRON)
	else:
		var pitch:=2.14+serial%3
		for s in [-1.,1.]:
			var e: float=-5.+s*5.2
			face(Vector3(-w*.5,h,e),Vector3(w*.5,h,e),Vector3(w*.5,h+pitch,-5.),Vector3(-w*.5,h+pitch,-5.),IRON,EAVE)
		block(w*.38,h+1.445,-3.41,.764,4.032,.63,wall)
		for k in bays:
			if k%2==0:
				var x:=w*-.5+ww*(.5+k)
				block(x,h+.644,-1.942,1.632,1.537,2.155,coping)
				front(x,h+.716,-.852,1.124,1.109,glass,GLASS,real(.0,.92))
	for i in bays:
		var x:=w*-.5+ww*(.5+i)
		block(x,1.392,.163,ww-.22,2.617,.092,IRON)
		front(x,1.352,.218,ww-.323,2.424,glass,GLASS,real(.0,.753))
		block(x-ww*.331,1.396,.249,.068,2.529,.072,IRON)
		front(x,1.379,.303,ww-.166,2.671,Color("69665e"),SHUTTER,.118+.133*float((3*i+serial)%6))
	var awning: Color=pick([Color("834737"),VERDE,Color("34576c"),Color("543b35")])
	if tokyo:
		var ink: Color=pick([GLINT,RED,GOLD,Color("ee647c")])
		var ckt:=real(.049,.57)
		block(0,3.026,.276,w-.376,.736,.291,DARK)
		front(0,2.728,.428,w-.526,.066,ink,NEON,ckt)
		front(0,3.29,.428,w-.526,.066,ink,NEON,ckt)
		var no:=serial%4
		lettering(["S E I K A   /   08","H I K A R I","R A I L   /   24","K I O S K"][no],Vector3(0,3.01,.443),.392,ink,true)
		blade_sign(w*.33,real(4.97,6.93),ink,ckt)
	else:
		box(Vector3(0.,2.818,.612),Vector3(w-.297,.11,1.169),awning,STONE,.5,Basis(Vector3.RIGHT,.28))
		block(0,2.628,1.172,w-.297,.311,.11,awning)
		lettering(["APOTHEKE","CAFE","HOF","KIOSK"][serial%4],Vector3(.0,2.644,1.239),.219,WHITE,true)
	post(-.475*w,.212,.0,h,.061,IRON,METAL,5)


func corner(h:float,floors:int,wall:Color) -> void:
	# The side street is in sight past the last door on both corners.
	# Exposed utilities run down the party wall to a pair of meters.
	for i in floors:
		var y:=5.321+3.134*i
		block(.0,y-1.522,.068,10.084,.167,.129,wall.darkened(.219))
		for j in [-3.14,.0,3.14]:
			var pane:=1.74 if tokyo else 1.463
			front(j,y,.021,pane+.17,2.086,IRON)
			front(j,y,.031,pane,1.89,GLASSY,GLASS,.091+fposmod(.134*float(j)+i*.345,.83))
			block(j,y-.994,.076,pane+.274,.166,.276,CHALK)
		if tokyo and i<4:
			block(.0,y-1.039,.707,2.41,.134,1.427,TRIM_TONE,METAL)
			block(.0,y-.158,1.329,2.364,.086,.067,IRON,METAL)
			for k in range(-4,5):
				block(.277*k,y-.611,1.33,.037,.883,.061,IRON,METAL)
			for s in [-1.,1.]:
				bar(Vector3(s*.99,y-.171,.0),Vector3(s*.99,y-.171,1.324),.076,IRON)
			bar(Vector3(-1.379,y-1.121,.733),Vector3(.933,y+1.977,.733),.163,IRON)
	for j in [-1.62,4.782]:
		post(j,.162,.413,h,.076,IRON,METAL,6)
		for y in range(1,int(h),3):block(j,y,.144,.347,.067,.25,GREY,METAL)
	for i in 4:
		block(-2.741+.691*i,1.153,.176,.663,.773,.278,IRON)
		block(-2.741+.691*i,1.153,.184,.559,.697,.291,GREY)
		for k in range(4):block(-2.741+.691*i,1.399-.066*k,.351,.46,.022,.019,DARK)
	block(1.84,1.241,.084,2.54,2.484,.156,DARK)
	front(1.84,1.244,.17,2.38,2.338,GLASSY,GLASS,.271)
	front(1.84,1.247,.183,2.43,2.419,IRON,SHUTTER,.09)
	block(1.84,1.153,.191,.082,2.324,.081,IRON)
	block(1.84,2.641,.71,2.813,.137,1.453,Color("4e605c"))
	block(-1.481,2.987,.364,1.876,.34,.126,Color("265576"))
	lettering("EAST  03" if tokyo else "OST  3",Vector3(-1.48,2.992,.44),.232,WHITE,false)


func station(w: float) -> void:
	var brick:=Color("9e6351")
	var stone:=Color("c1b08a")
	var trim:=Color("6d5945")
	block(0,5.438,-7.,w,10.88,14.,brick)
	block(0,.526,.067,w,1.036,.23,trim)
	for h in [1.128,4.14,9.687,10.48]:
		block(0,h,.17,w+.196,.186,.374,stone)
	for j in range(-2,3):
		var x:=j*3.573
		for edge in [-1,1]:
			block(x+edge*1.684,5.031,.177,.289,10.057,.436,stone)
		front(x,6.311,.05,2.863,3.921,GLASSY,SERVICE,.221+j*.087)
		for k in 8:
			var a:=PI*k/8.
			var b:=PI*(k+1.)/8.
			var center:=Vector3(x,8.257,.011)
			var p:=Vector3(cos(a),sin(a),0)*1.448
			var q:=Vector3(cos(b),sin(b),0)*1.448
			face(center,center+p,center+q,center,GLASSY,SERVICE)
			bar(center+p,center+q,.192,stone)
			bar(center,center+p,.067,IRON)
		for k in range(-1,2):block(x+k*.708,6.255,.12,.062,3.981,.058,IRON)
		block(x,2.029,.11,3.,4.053,.214,IRON)
		front(x,1.772,.233,2.771,3.41,GLASSY,SERVICE,.681+j*.056)
		front(x,1.749,.312,2.92,3.441,Color("536464"),SHUTTER,-.1)
		for edge in [-1,1]:
			block(x+edge*.444,1.679,.258,.092,3.441,.052,DARK)
	block(0.,3.726,1.364,w-.431,.279,2.746,VERDE,METAL)
	block(0.,3.614,2.647,w-.42,.456,.262,VERDE,METAL)
	for j in 4:
		var x: float=(j-1.5)*4.89
		post(x,2.307,.0,3.687,.069,VERDE,METAL)
		bar(Vector3(x,2.126,2.307),Vector3(x+.787,3.589,2.307),.074,VERDE)
		block(x,3.527,1.726,1.281,.083,.146,WHITE,GARAGE)
	# A real clock with brass numerals and an illuminated face.
	tube(Vector3(.0,8.496,.064),Vector3(.0,8.496,.432),1.071,IRON,METAL,32)
	tube(Vector3(.0,8.496,.432),Vector3(.0,8.496,.474),.902,GOLD,GARAGE,32)
	for i in 12:
		box(Vector3(.0,8.496,.49)+Vector3(sin(i*PI/6.),cos(i*PI/6.),0)*.781,Vector3(.079,.141,.041),IRON,STONE,.5,Basis(Vector3.BACK,-i*PI/6.))
	# The hands are driven by the common solar time in the live scene.
	block(0.,4.456,.619,9.717,1.117,.36,IRON)
	clock_base = Transform3D(basis.basis, basis*Vector3(.0,8.496,.552))
	lettering(info.sign,Vector3(.0,4.49,.814),.791,GOLD,true,true)
	block(0.,11.,-6.,w+.354,.422,13.53,trim)
	for k in range(5):
		block(-7.13+3.52*k,11.652,-1.096,.811,1.462,.91,brick)


func warehouse(w: float, j: int) -> void:
	# A projecting timber gallery. The sea face has real lattice work,
	# shutters, projecting lintels, corbels and turned balustrades.
	var sand: Color=pick([Color("dfc399"),Color("fbebcc"),Color("c18853"),Color("e8c88c")])
	var teak:=Color("6d3b26")
	var coral:=Color("a66d44")
	var varnish:=Color("337978") if j%3==0 else Color("6d3e26")
	var hull:=Color("773922")
	var bays:=maxi(3,roundi(w/2.96))
	var bw:=w/bays
	var levels:=2+j%2
	var h:=3.44*levels+.37
	var customs:=basis.origin.z> -1. and basis.origin.z<11.
	var close:=basis.origin.z> -21.
	block(0.,h*.5,-6.,w-.028,h,12.,sand)
	block(0.,.24,.09,w,.48,.235,coral)
	block(0.,h-.17,.131,w+.09,.22,.31,coral)
	block(0.,h+.08,-6.,w+.191,.234,12.64,sand)
	for k in range(1,levels):
		var y:=k*3.44+.133
		var deep:=1.423 if k==1 else .628
		block(0.,y-.08,deep*.478,w-.12,.178,deep,teak)
		block(0.,y+.032,deep,w-.062,.119,.132,varnish)
		block(0.,y+.957,deep,w-.064,.096,.113,varnish)
		for i in bays:
			var x:=bw*(i+.5-bays*.5)
			block(x,y+1.274,.079,bw*.582,2.49,.157,teak)
			front(x,y+1.28,.168,bw*.509,2.215,GLASSY,GLASS,real(.02,.827))
			for s in [-1.,1.]:
				block(x+bw*.377*s,y+1.259,.081,bw*.19,2.357,.169,varnish)
				if close and fine:
					for l in 7:
						block(x+bw*.377*s,y+.46+.258*l,.169,bw*.176,.075,.037,teak)
				var col:float=x+bw*.466*s
				block(col,y+1.491,deep,.116,3.142,.119,teak)
				bar(Vector3(col,y+2.176,deep),Vector3(col+.449*s,y+2.881,deep),.084,teak)
				bar(Vector3(col,y-.6,.0),Vector3(col,y-.074,deep*.931),.123,teak)
			for n in (11 if close else 4):
				var p:=x+bw*((n+.5)/(11. if close else 4.)-.5)*.926
				block(p,y+.446,deep,.056,.938,.063,varnish)
				if fine and close:block(p,y+.532,deep,.094,.242,.093,teak)
		box(Vector3(.0,y+3.082,.523*deep),Vector3(w,.127,deep*1.146),hull,EAVE,.43,Basis(Vector3.RIGHT,.233))
	for i in bays:
		var x:=bw*(i+.5-bays*.5)
		block(x,1.332,.157,bw*.833,2.622,.227,teak)
		var center:=Vector3(x,2.232,.286)
		for k in 9:
			var p:=center+Vector3(cos(PI*k/9.),sin(PI*k/9.)*.643,0.)*bw*.406
			var q:=center+Vector3(cos(PI*(k+1)/9.),sin(PI*(k+1)/9.)*.643,0.)*bw*.406
			face(center,p,q,center,teak)
			bar(p,q,.132,coral)
			if close and fine:bar(center,p,.046,IRON)
		for s in [-1.,1.]:
			block(x+s*bw*.407,1.087,.248,.154,2.19,.18,coral)
			block(x+s*.11,1.172,.299,.067,.267,.108,BRONZE,METAL)
		if customs and i==1:
			front(x,1.104,.281,bw*.718,2.157,GLASSY,SERVICE)
			front(x,1.142,.316,bw*.756,2.221,teak,SHUTTER,-.1)
			block(x,1.147,.295,.112,2.291,.072,DARK)
		else:
			block(x,1.116,.253,bw*.746,2.212,.073,varnish)
			for k in range(1,7):
				block(x+bw*.103*(k-3.5),1.137,.294,.018,2.214,.018,teak)
	if customs:
		block(.0,3.305,1.597,7.616,.844,.138,varnish)
		lettering(info.sign,Vector3(.0,3.318,1.678),.492,WHITE,false,true)
		block(w*.292,2.116,1.515,1.587,.329,.148,CHALK)
		lettering(info.mark,Vector3(w*.292,2.119,1.602),.223,DARK,false)
		for side in [-2.47,.0,2.47]:
			post(side,1.337,2.426,3.497,.024,IRON,METAL)
			post(side,1.337,2.291,2.783,.136,GOLD,GARAGE,7,.067)
			post(side,1.337,2.721,2.856,.198,BRONZE,METAL,7,.014)
		lamps_neon.append([basis*Vector3(.0,2.373,1.663),GOLD,.121])


func furniture() -> void:
	var approach:=Approach.view(info)
	if hall or siding and not tokyo:
		catenary()
	if tokyo:wires()
	if not historic and not harbour and not intimate: signals()
	for side in [-1.,1.]:
		if side<0. and harbour:continue
		for index in 6:
			var z: float=-46.+(11. if not tokyo else 12.)*index
			if z>-13. and z<1.:continue
			var x: float=side*(boulevard+.348)
			if (z < 1.0 or side < 0.) and not (tokyo and z>0.):lamppost(x,z,side,real(.04,.67))
			if not historic and not intimate and (fine or index%2==1):
				at(Vector3(x,.155,z+1.219),.5*PI*side)
				post(0.,-.103,0.,1.032,.164,IRON,METAL,10)
				post(0.,-.103,.662,.964,.226,dye(VERDE),STONE,10)
				post(0.,-.103,.885,.946,.241,IRON,METAL,10)
				block(.0,.816,.129,.152,.07,.047,DARK)
				at(Vector3.ZERO)
		if harbour:continue
		if not tokyo and not (market or hillside):
			for zz in [-35.6,-20.7,2.,8.62,22.56]:
				if side>0. and zz>0. and hall:continue
				if style=="ice" or info.terrain in ["arid","desert"]:continue
				if side<0. and zz>6. and zz<11.:continue
				var tree_z:float=zz
				if hall and side<0. and zz>19.:tree_z+=4.172
				# Leave the stand clear where a bus pulls up or a loge
				# projects over the footpath. Plant beyond it in the row.
				if zz>.0 and zz<10. and not approach.is_empty() and approach[0] in ["loge","balcony","upper","viaduct"]:
					var eye:Vector3=approach[1]
					if side*eye.x>.0 and absf(zz-eye.z)<6.411:tree_z+=11.783
				if info.palms:palm(side*(boulevard+.566),tree_z,real(5.411,8.7))
				elif cool:fir(side*(boulevard+.664),tree_z)
				elif not plaza or tree_z<.0:tree(side*(boulevard+.612),tree_z)
		for i in 9:
			if hall and side>0:continue
			post(side*(boulevard+.177),2.2*i+.594,.1,.853,.068,IRON,METAL,6)
			post(side*(boulevard+.177),2.2*i+.594,.681,.754,.074,CHALK,METAL,6)
	if hall:
		at(Vector3(sidewalk-1.028,.149,1.097),-PI*.5)
		for side in [-.38,.38]:
			post(side,0.,.0,2.3,.047,IRON,METAL)
		block(0.,1.657,0.,.88,1.374,.138,IRON)
		front(0.,1.724,.079,.771,1.136,CHALK)
		for j in 13:
			front(-.036,2.127-j*.081,.083,.61,.029,IRON)
		tube(Vector3(0.,2.686,-.08),Vector3(0.,2.686,.087),.41,Color("eec541"),SERVICE,22)
		lettering("H",Vector3(.0,2.686,.102),.534,VERDE,false)
		at(Vector3.ZERO)
		for x in [2.07,6.872,12.13]:
			var y:=.661
			var col:=Color("8f5a32")
			for z in [x,x+1.482]:
				block(5.954,.414,z,.086,.563,.068,IRON,METAL)
				block(6.264,.414,z,.086,.563,.068,IRON,METAL)
			for j in 4:
				block(5.951+j*.099,y,x+.744,.083,.083,1.914,col)
				block(6.313,.804+j*.104,x+.744,.077,.078,1.914,col)


func monument() -> void:
	if info.landmark=="television":
		at(Vector3(-1.931,0.,-114.56))
		post(0.,0.,.0,26.68,1.357,GREY,METAL,15,.567)
		for i in 14:
			var h: float=-2.207+i*.315
			var r:=sqrt(maxf(.001,5.104-h*h))
			var t:=sqrt(maxf(.001,5.104-(h+.315)*(h+.315)))
			post(0.,0.,26.461+h,26.776+h,r,IRON if i in [6,7] else CHALK,METAL,19,t)
		post(0.,0.,28.266,37.566,.448,CHALK,METAL,8,.179)
		for i in 11:
			post(0.,0.,32.+i*1.283,33.291+i*1.283,.248,RED if i%2 else WHITE,PAINT,6)
		post(0.,0.,45.683,46.761,.178,RED,BEACON)
		at(Vector3.ZERO)
	if tokyo: viaduct()


func quay() -> void:
	# Keep the water separate from the roadbed. Wind is evaluated on
	# the same world-space grid at both sides of every joint.
	var divisions:=2 if fine else 4
	var far := [-294.,-148.,-87.,-64.,-51.,-44.]
	var cuts := [-278.,-191.,-132.,-93.,-72.]
	for x in range(-40,-4,divisions):far.append(float(x))
	for z in range(-64,43,divisions):cuts.append(float(z))
	cuts.append_array([48.,58.,73.,104.,173.,253.])
	far.append(-4.83)
	for j in range(1,far.size()):
		var a:float=far[j-1]
		var b:float=far[j]
		for k in range(1,cuts.size()):
			var n:float=cuts[k-1]
			var m:float=cuts[k]
			face(Vector3(a,-1.342,n),Vector3(b,-1.342,n),Vector3(b,-1.342,m),Vector3(a,-1.342,m),Color("257678"),WATER)
	# Leave a gate in the fixed railing in front of a new landing.
	var boarding:=Approach.gate(info)
	for i in range(-77,47,3):
		block(-4.936,-.721,i,.497,1.504,2.972,dye(CHALK,.16))
		if i < -6.31 or i > .85:
			block(-4.883,.036,i,.619,.148,2.972,CHALK)
		if i%2==0 and (i < -6.31 or i > .85) and absf(i-boarding)>1.127:
			post(-4.617,i,.01,.457,.147,IRON,METAL,8,.117)
			post(-4.617,i,.417,.502,.215,IRON,METAL,8)
	# Cargo stays on the working apron. Public quays have mooring
	# chains, colonnades or a fenced drop, depending on the district.
	if section in ["bulk","lighters","fingers","slips"] or fixture in ["cranes","bonded"]:
		for k in range(5):
			var z:float=-22.767-k*4.821
			at(Vector3(-4.074,.01,z),real(-.046,.063))
			for j in random.randi_range(1,2):
				slat_crate(Vector3(.0,j*.671+.329,.0))
		at(Vector3.ZERO)
		for i in 4:
			var zz:=2.713+i*3.14
			if absf(zz-boarding)<1.34:continue
			if section in ["bulk","slips"]:
				post(-4.121,zz,.0,.888,.318,Color("72513a"),WOOD,11,.309)
				for y in [.148,.716]:post(-4.121,zz,y,y+.079,.347,IRON,METAL,11)
			else:
				block(-4.444,.471,zz,.191,.946,.187,IRON,METAL)
				post(-4.444,zz,.937,1.093,.141,GOLD,LAMP,8,.116,.751)
				if i<3 and absf(zz+1.57-boarding)>2.912:wire(Vector3(-4.444,.859,zz),Vector3(-4.444,.859,zz+3.14),.281,.053,IRON)
	elif section=="seawall" or fixture in ["arches","columns","pergola","boulevard"]:
		for i in 6:
			var z:float=1.238+2.441*i
			if absf(z-boarding)<1.186:continue
			block(-4.628,.424,z,.581,.844,.621,GREY)
			block(-4.628,.872,z,.673,.163,.686,CHALK)
			if i%2==0:
				post(-4.628,z,.961,1.431,.252,dye(Color("98412f"),.192),STONE,8,.422)
				for k in 4:
					var q:=Vector3(-4.628,1.323,z)
					var b:=q+Vector3(real(-.41,.422),real(.196,.647),real(-.47,.537))
					tube(q,b,.256,dye(Color("5a6c36"),.37),LEAF,6,.103)
			if i>0 and absf(z-1.22-boarding)>2.41:
				block(-4.628,.676,z-1.219,.263,.161,2.472,CHALK)
				for k in 5:post(-4.631,z-.57-.324*k,.127,.631,.088,CHALK,STONE,6,.042)
	elif section in ["lace","terraces","steps","reefs"] or cool:
		var enamel:=VERDE if not cool else Color("99413e")
		for i in 6:
			var z:float=1.266+i*2.991
			if absf(z-boarding)<1.128:continue
			post(-4.631,z,.073,1.117,.064,enamel,METAL,6)
			if i==5 or absf(z+1.496-boarding)<2.644:continue
			for h in [.391,.711,1.011]:block(-4.636,h,z+1.496,.041,.073,3.029,enamel,METAL)
			if i==1 or i==3:
				for j in 14:
					var p:=Vector3(-4.53,.727,z)
					var a:=Vector3(0.,sin(j*TAU/14.),cos(j*TAU/14.))
					var b:=Vector3(0.,sin((j+1)*TAU/14.),cos((j+1)*TAU/14.))
					bar(p+a*.357,p+b*.357,.11,Color("d9471e") if j%4 else WHITE)
	elif section=="sand":
		for j in 3:
			var p:=Vector3(-4.381,.783,2.35+3.62*j)
			if absf(p.z-boarding)<1.484:continue
			post(p.x,p.z,.0,1.883,.074,IRON,METAL)
			var flap:=p+Vector3.UP*.869
			face(flap,flap+Vector3(.0,-.154,.69),flap+Vector3(.0,-.548,.67),flap-Vector3.UP*.468,GOLD,SAIL)
	if info.palms:
		var count:=3 if fixture=="sheds" or section in ["bulk","lace"] else (7 if fixture=="palms" else 5)
		for i in count:
			var z:float= -46.56+57.*i/count
			if z> -11.9 and z<.731:continue
			palm(boulevard+.483,z,real(5.811,9.76))
		if section not in ["bulk","lace","slips","fingers","seawall","lighters"]:
			for z in [-28.1,-13.5,2.269]:palm(-4.269,z,real(4.787,8.692))
		elif fixture=="palms":
			for z in [-33.,-21.,5.61]:palm(-4.248,z,real(4.5,6.726))
	if info.landmark=="coral":
		at(Vector3(-19.86,-1.69,-85.),.183)
		var coral:=Color("c78659")
		block(0.,4.18,0.,47.,8.36,18.,coral)
		block(0.,8.341,.0,47.58,.813,18.512,Color("884e3a"))
		for x in [-20.,20.]:
			post(x,6.,.0,11.,7.981,coral,STONE,7,6.418)
			post(x,6.,10.43,11.082,6.718,Color("915433"),STONE,7,6.637)
			for i in 16:
				var a:=TAU*i/16.
				block(x+cos(a)*5.78,11.649,6.+sin(a)*5.79,1.487,1.33,1.027,coral)
		for x in range(-12,13,3):
			front(x,5.834,9.012,.92,1.029,DARK)
			block(x,8.949,8.813,1.726,.993,.898,coral)
		at(Vector3.ZERO)
		for i in 10:
			palm(real(-47.,-9.),-96.,real(11.,16.))
	if info.layout!="quay":return
	# Breakwater light and port arm.
	block(-58.,-.982,-129.,148.,2.39,14.,Color("827360"))
	post(-54.,-115.,.0,9.471,1.733,CHALK,STONE,11,.879)
	post(-54.,-115.,8.948,9.721,1.328,IRON,METAL,11)
	post(-54.,-115.,9.698,11.06,.81,GOLD,BEACON,10)
	post(-54.,-115.,11.,11.94,1.021,RED,METAL,9,.117)


func slat_crate(center: Vector3) -> void:
	var tint:=Color("a97145")
	box(center,Vector3(1.025,.667,.828),dye(tint))
	for i in [-.413,.413]:
		box(center+Vector3(i,0.,.0),Vector3(.09,.691,.897),Color("604128"))
	for s in [-1.,1.]:
		bar(center+Vector3(s*.521,-.281,-.398),center+Vector3(s*.521,.291,.381),.098,tint)
		box(center+Vector3(s*.518,.121,.042),Vector3(.017,.143,.221),CHALK)


func palm(x: float,z: float,height: float) -> void:
	var crest:=Vector3(x,.0,z)
	var dx:float=-signf(x)*real(.1,.788)
	for n in 11:
		var lift:=height/11.
		var next:=crest+Vector3(dx*lift*.077,lift,.094*sin(n*.38))
		tube(crest,next,.173-.006*n,Color("775239"),STONE,6,.152-.006*n)
		crest=next
	for i in 14:
		var theta:=i*2.39996
		var dir:=Vector3(cos(theta),0.,sin(theta))
		var side:=dir.cross(Vector3.UP)
		var distance:=real(1.843,3.117)
		var rise:=real(1.13,3.41)
		var arc:=real(2.33,3.14)
		var green:=dye(Color("3d633b"),.411)
		var prev:=crest
		var width:=.023
		for k in 7:
			var u:=(k+1.)/7.
			var p:=crest+dir*distance*u+Vector3.UP*(rise*u-arc*u*u)
			var w:=.272*pow(sin(PI*u*.995),.531)
			for s in [-1.,1.]:
				var lateral:Vector3=side*s+dir*.386-Vector3.UP*.573
				face(prev,p,p+lateral*w,prev+lateral*width,green,LEAF,.04)
			prev=p
			width=w


func tree(x: float,z: float) -> void:
	var root:=Vector3(x,.156,z)
	var tint:=Color("604b38")
	var green:=Color("687143")
	var height:=real(3.61,5.367)
	box(root,Vector3(.738,.04,.884),IRON,METAL)
	tube(root,root+Vector3(.093,height,.061),.134,tint,STONE,6,.059)
	for i in 12:
		var a:=i*2.39996
		var radius:=real(.71,1.476)
		var crown:=root+Vector3(radius*cos(a),height*.86+real(-1.,1.451),radius*sin(a))
		var start:=root+Vector3(0.,crown.y*.571,.0)
		var elbow:=start.lerp(crown,.621)+Vector3(.078,.363,-.06)
		bar(start,elbow,.077,tint)
		bar(elbow,crown,.039,tint)
		for j in (11 if fine else 5):
			var u:=crown+Vector3(real(-.579,.579),real(-.596,.553),real(-.587,.548))
			var x1:=Vector3(real(.156,.621),real(-.128,.16),real(-.328,.321))
			var up:=Vector3(.0,real(.268,.479),real(-.311,.321))
			var n:=Vector3(.0,.0,.527)
			var shade:=green.lerp(Color("284033"),real(.0,1.))
			face(u+up,u+x1,u-up,u-x1,dye(shade,.24),LEAF)
			face(u+up,u+n,u-up,u-n,dye(shade,.214),LEAF)
			face(u+x1,u+n,u-x1,u-n,dye(shade,.216),LEAF)


func lamppost(x: float,z: float,side: float,ckt: float) -> void:
	var heritage:=historic or quarter in ["fort","stone","gables"] and section in ["courtyard","mews","axial","steps","sunken"]
	var shade:Color=VERDE if heritage else IRON
	var residential:=quarter in ["cart","jungle","cliff","jetty","cove"]
	var glasshouse:=quarter=="tower" and not historic and not hall
	var utility:=quarter=="works" or fixture in ["cables","sheds","bonded"]
	var height:=4.07 if heritage else (4.126 if residential else 5.876)
	if tokyo or hall:height=4.07 if historic else 5.876
	post(x,z,.153,height,.097,IRON,METAL,8,.052)
	post(x,z,.146,1.33,.165,VERDE,METAL,9,.11)
	post(x,z,.741,.789,.156,BRONZE,METAL)
	if heritage and fixture in ["columns","sails","fountains","flowers","arcades","canal","bays","arches","boulevard"]:
		for j in [-1.,1.]:
			var xx:=x-.431*side
			var base:=Vector3(x,height-.646,z)
			var point:=Vector3(xx,height-.076,z+.492*j)
			bar(base,point,.074,shade)
			bar(point,Vector3(x,height-.127,z),.057,shade)
			post(xx,point.z,height-.176,height+.014,.125,BRONZE,STONE,6,.173)
			post(xx,point.z,height+.004,height+.377,.193,GOLD,LAMP,7,.217,ckt)
			post(xx,point.z,height+.363,height+.579,.244,IRON,METAL,8,.039)
		post(x,z,height-.153,height+.142,.079,BRONZE,METAL,7,.067)
		lamp_points.append([Vector3(x-.417*side,height+.177,z),ckt])
		return
	if heritage:
		post(x,z,height,height+.549,.192,GOLD,LAMP,6,.26)
		post(x,z,height+.543,height+.768,.317,IRON,METAL,6,.041)
		for k in 4:
			bar(Vector3(x+.182*sin(k*PI*.5),height,z+.182*cos(k*PI*.5)),Vector3(x+.246*sin(k*PI*.5),height+.56,z+.246*cos(k*PI*.5)),.024,IRON)
		lamp_points.append([Vector3(x,height+.293,z),ckt])
		return
	if glasshouse:
		var point:=Vector3(x-1.478*side,height+.921,z)
		var foot:=Vector3(x,height-.536,z)
		bar(foot,point,.142,shade,METAL)
		bar(foot+Vector3.UP*.463,point+Vector3.UP*.073,.069,CHALK)
		box(point,Vector3(1.019,.107,.217),shade,METAL)
		box(point-Vector3.UP*.067,Vector3(.952,.071,.197),GLINT,LAMP,ckt)
		if fine:
			for y in [1.92,2.49,3.06]:
				block(x,y,z,.146,.102,.152,GLINT,NEON,ckt)
		lamp_points.append([point-Vector3.UP*.163,ckt])
		return
	if utility:
		var x1:=x-1.157*side
		tube(Vector3(x,height-.542,z),Vector3(x1,height+.641,z),.057,shade,METAL)
		block((x+x1)*.5,height+.639,z,1.424,.111,.117,IRON)
		post(x1,z,height+.111,height+.644,.037,shade,METAL,6)
		post(x1,z,height+.074,height+.261,.483,shade,METAL,8,.121)
		post(x1,z,height-.103,height+.074,.14,GOLD,LAMP,8,.277,ckt)
		lamp_points.append([Vector3(x1,height-.211,z),ckt])
		return
	if residential:
		post(x,z,height-.346,height-.143,.169,shade,METAL,9,.231)
		post(x,z,height-.187,height+.321,.254,GOLD,LAMP,8,.289,ckt)
		post(x,z,height+.317,height+.546,.534,shade,METAL,8,.042)
		lamp_points.append([Vector3(x,height+.02,z),ckt])
		return
	var point:=Vector3(x-.976*side,height+.29,z)
	tube(Vector3(x,height-.127,z),point,.063,VERDE,METAL)
	box(point,Vector3(.743,.148,.373),IRON,METAL)
	box(point-Vector3.UP*.081,Vector3(.687,.051,.316),GOLD,LAMP,ckt)
	lamp_points.append([point-Vector3.UP*.212,ckt])


func catenary() -> void:
	var cable:=Color("292928")
	var start:=-53.28
	for j in 5:
		var z:=start+j*16.36
		if j<4:
			for s in [-2.11,2.11]:
				wire(Vector3(s,5.395,z),Vector3(s,5.395,z+16.36),.013,.024,cable)
				wire(Vector3(s,5.986,z),Vector3(s,5.986,z+16.36),.338,.017,cable)
				for t in [3.77,8.18,12.59]:
					bar(Vector3(s,5.39,z+t),Vector3(s,5.676,z+t),.014,cable)
		bar(Vector3(-sidewalk,6.289,z),Vector3(-2.11,5.991,z),.031,cable)
		bar(Vector3(2.11,5.991,z),Vector3(sidewalk,6.289,z),.031,cable)
		block(.0,5.991,z,4.326,.047,.048,cable,METAL)
		for s in [-2.11,2.11]:
			post(s,z,5.39,5.96,.023,IRON,METAL,4)
			post(s,z,5.529,5.679,.081,IRON,METAL)


func signals() -> void:
	for j in [-1.,1.]:
		var z: float=-6.-j*5.921
		var x: float=-j*(boulevard+.389)
		at(Vector3(x,.15,z),PI*.5*(1.-j))
		post(0.,0.,.0,4.118,.083,IRON,METAL)
		block(.983,3.881,0.,2.091,.093,.101,IRON,METAL)
		block(1.839,3.68,.093,.432,1.21,.267,DARK)
		for i in 3:
			var tint: Color=[RED,GOLD,Color("48ffc0")][i]
			tube(Vector3(1.839,4.061-i*.39,.181),Vector3(1.839,4.061-i*.39,.252),
				.145,tint,SIGNAL,10,.143,i)
		block(0.,2.383,.108,.278,.61,.28,DARK)
		front(0.,2.507,.251,.137,.127,RED,SIGNAL,3.)
		front(0.,2.253,.251,.137,.127,Color("48ffc0"),SIGNAL,4.)
		at(Vector3.ZERO)


func viaduct() -> void:
	const GIRDER := Color("425e61")
	for x in [-13.,-5.03,5.03,13.]:
		if absf(x)>6.:continue
		for z in [-24.831,-21.71]:
			post(x,z,.146,5.263,.369,GREY,STONE,12)
			post(x,z,4.62,5.16,.38,GREY,STONE,12,.611)
			bar(Vector3(x,2.947,z),Vector3(x*.634,5.173,z),.251,GIRDER)
	block(0.,5.526,-23.27,37.,.676,4.437,GIRDER,METAL)
	for i in 23:
		var x:float=(i-11)*1.63
		block(x,5.497,-21.007,.106,.794,.173,GREY,METAL)
		bar(Vector3(x,5.124,-21.026),Vector3(x+1.63,5.854,-21.028),.106,IRON)
		block(x,6.416,-21.016,.069,1.37,.081,IRON)
	block(0,7.04,-21.017,39.,.072,.091,IRON)
	block(0,6.541,-21.017,39.,.061,.091,IRON)
	for x in [-4.162,4.162]:
		post(x,-23.,5.83,11.04,.08,IRON,METAL)
	block(0.,10.789,-23.,10.11,.148,.187,IRON)
	block(0.,5.326,-20.81,3.986,.56,.231,IRON)
	lettering("EAST     4.8 m",Vector3(0.,5.346,-20.673),.291,GOLD)
	for x in [-4.,4.]:
		block(x,5.052,-21.345,.881,.126,.358,WHITE,LAMP,.057)


# Three-dimensional enamel and neon typography. Each pair is a point
# on a ten-unit grid. Strokes are tube segments, readable from the end
# of a street even in a build with no East Asian fonts installed.
const GLYPHS := {
	"東":["1191","5059","2373","2383","23268683","2585","5619","5699"],
	"口":["1282882812"],
	"古":["5054","1393","2585882825"],
	"本":["5059","1393","5318","5398","3777"],
	"日":["2181882821","2585"],
	"大":["5053462919","1393","536689"],
	"山":["5057","13188883"],
	"田":["1181881811","1585","5158"],
	"京":["5051","1292","3484862424","565948","3719","7799"],
	"中":["1282871712","5059"],
	"川":["212529","5158","8189"],
}


func character(glyph: String, center: Vector3, w: float, colour: Color, ckt: float) -> void:
	for path in GLYPHS[glyph]:
		var prev:=Vector3.ZERO
		for k in range(0,path.length(),2):
			var x:=float(path.substr(k,1))
			var y:=float(path.substr(k+1,1))
			var next:=center+Vector3(x-5.,4.5-y,0.)*w*.098
			if k>0:bar(prev,next,w*.076,colour,NEON,ckt)
			prev=next


func blade_sign(x:float,y:float,ink:Color,ckt:float) -> void:
	var old:=basis
	neon_count+=1
	var id:=neon_count%8
	var words: String=["東口","古本","東京","本日","山田","大山","田中","川田"][id]
	var w:=real(.731,1.134)
	var h:=w*2.509
	if id in [1,4,7]:h*=1.288
	var point:=Vector3(x,y,.371+w*.5)
	var sides:=.158
	box(point,Vector3(sides*2.,h,w),Color("45252b") if id%2==0 else DARK,METAL)
	for edge in [-1.,1.]:
		block(x,y+edge*h*.382,.291,.123,.107,.72,TRIM_TONE,METAL)
		basis=old*Transform3D(Basis(Vector3.UP,edge*.5*PI),point+Vector3(edge*sides,0.,0.))
		block(0.,0.,.021,w+.018,.034,.031,DARK)
		for s in [-1.,1.]:
			block(0.,h*.473*s,.014,w*.96,.052,.036,ink,NEON,ckt)
			block(w*.475*s,0.,.014,.057,h*.966,.044,ink,NEON,ckt)
		for j in 2:
			character(words[j],Vector3(.0,h*(.224-.448*j),.032),w*.87,ink,ckt)
		basis=old
	if absf(basis.origin.z)<23.:
		lamps_neon.append([basis*Vector3(x,3.61,1.413),ink,ckt])
	if id%3!=0:
		# A staggered second row of paper lanterns down the side alleys.
		for k in 6:
			var xx:float=x-1.245-.436*k
			post(xx,.616,2.471,2.827,.152,RED if k%3 else GOLD,NEON,8,.136)
			post(xx,.616,2.824,2.919,.087,IRON,METAL,6)
			post(xx,.616,2.421,2.471,.084,IRON,METAL,6)
		block(x-2.21,2.918,.436,3.27,.092,.674,IRON)


const TRIM_TONE := Color("6b777e")
func wires() -> void:
	for side in [-1.,1.]:
		for index in 6:
			var z:float=-38.+index*12.673+side*1.27
			if index==1:continue
			var x:float=side*(boulevard+.314)
			post(x,z,.0,9.636,.155,GREY,STONE,9,.113)
			post(x,z,6.831,7.627,.373,IRON,METAL,10)
			block(x,8.226,z,1.948,.143,.119,IRON,METAL)
			block(x,9.168,z,2.414,.118,.121,IRON,METAL)
			for h in [8.281,9.264]:
				for q in [-.812,.024,.791]:
					post(x+q,z,h,h+.185,.063,CHALK,PAINT,5)
					if index<5:
						var n:float=z+(25.346 if index==0 else 12.673)
						wire(Vector3(x+q,h+.161,z),Vector3(x+q,h+.161,n),real(.047,.381),.024,DARK)
			if index%2==0:
				wire(Vector3(x,8.34,z),Vector3(-x,8.34,z-side*2.54),.616,.029,DARK)



func disruption() -> void:
	# Each object is tied to a threshold. An emergency cordon can go away.
	# Permanent loss leaves the same debris in the same place on a reload.
	var tape:=Color("efb858")
	var sack:=Color("2a3031")
	var paper:=Color("c2ba9f")
	for side in [-1.,1.]:
		if harbour and side<0.:continue
		for k in 8:
			var x:float=side*(boulevard+real(.068,.566))
			var z:=real(-32.,18.)
			if z> -11. and z<.0:continue
			var condition:=real(.08,.67)
			for n in range(random.randi_range(1,4)):
				var p:=Vector3(x+real(-.11,.11),.169,z+.366*n)
				var h:=real(.391,.647)
				tube(p,p+Vector3(-.039,h,.022),.237,sack,RUBBLE,6,.128,condition)
				tube(p+Vector3(-.036,h,.02),p+Vector3(-.044,h+.087,.022),.028,sack,RUBBLE,6,.082,condition)
				bar(p+Vector3(.056,.071,.012),p+Vector3(.074,h,.092),.042,IRON,RUBBLE,condition)
	for n in range(97 if fine else 41):
		var x:=real(-boulevard+.013,boulevard-.012)
		var p:=Vector3(x,.019,real(-23.,19.))
		var condition:=real(.016,.781)
		var rotation:=Basis(Vector3.UP,real(-PI,PI))
		var tint: Color=pick([Color("79523b"),Color("6c644b"),paper,Color("a28758"),IRON])
		if n%5:
			box(p,Vector3(real(.101,.247),.007,real(.124,.359)),dye(tint,.176),FLYER,condition,rotation)
		else:
			var h:=real(.104,.298)
			box(p+Vector3.UP*h*.5,Vector3(.377,h,.312),tint,RUBBLE,condition,rotation)
			box(p+Vector3.UP*h,Vector3(.377,.031,.088),paper,RUBBLE,condition,rotation)
	for i in range(3):
		var center:=Vector3(boulevard+.236,.196,2.296+i*2.236)
		var orientation:=Basis(Vector3.UP,real(-.048,.073))
		for j in [-.913,.913]:
			var p:=center+Vector3(.0,.0,j)
			box(p,Vector3(.376,.071,.319),IRON,CORDON,.19,orientation)
			box(p+Vector3.UP*.511,Vector3(.063,1.027,.056),IRON,CORDON,.19,orientation)
		for n in range(11):
			var c:=tape if n%2 else IRON
			box(center+Vector3(0.,.861,-.871+n*.1742),Vector3(.037,.124,.179),c,CORDON,.19)
		for k in [-.229,.229]:
			box(center+Vector3(.0,.597+k*.434,.0),Vector3(.036,.06,1.826),CHALK,CORDON,.19)
		if i==0:box(center+Vector3(.0,.551,.0),Vector3(.168,.381,.691),RED,CORDON,.19)



func fir(x:float,z:float) -> void:
	post(x,z,.167,5.426,.132,PINE,STONE,7,.066)
	for j in 6:
		var y:=.913+j*.711
		post(x,z,y,y+2.11,1.212-j*.121,dye(Color("375445"),.186),LEAF,9,.041)


func streetside() -> void:
	if market and section not in ["covered","mews","courtyard"]:
		for edge in [-1.,1.]:
			for index in range(6):
				var z:float=-27.34+6.776*index+.498*edge
				if z> -11. and z<.991:continue
				if edge<.0 and z>.0 and Approach.opens_court(info):continue
				at(Vector3(edge*(boulevard+3.19),.15,z),-PI*.5*edge)
				var canvas:Color=pick([PLUM,MOSS,NAVY,LINEN,OXIDE])
				for s in [-1.,1.]:
					post(s*1.871,.31,.0,2.634,.058,IRON,METAL,5)
					post(s*1.871,-.847,.0,2.934,.058,IRON,METAL,5)
				for j in 9:
					var x:float=.482*(j-4)
					var col:=canvas if j%3 else MILK
					box(Vector3(x,2.675,-.117),Vector3(.483,.084,2.083),col,WOOD,.0,Basis(Vector3.RIGHT,.16))
					block(x,2.387,.899,.483,.242,.069,col,WOOD)
				block(.0,.432,.131,3.841,.827,.94,PINE,WOOD)
				for k in 5:
					var x:=.729*(k-2)
					block(x,.856,.157,.682,.171,.892,CHALK,WOOD)
					block(x,.972,.153,.621,.081,.799,Color("b86838") if k%2 else MOSS,WOOD)
					if fine:
						for l in 3:post(x+(l-1)*.169,.286,1.002,1.143,.094,GOLD if k%2 else VERDE,STONE,6,.048)
				at(Vector3.ZERO)
	if plaza:
		at(Vector3(boulevard+3.217,.159,7.95))
		post(.0,.0,.0,.379,1.099,GREY,STONE,13)
		post(.0,.0,.379,.613,.926,CHALK,STONE,13)
		post(.0,.0,.613,2.91,.184,IRON,METAL,11,.132)
		for j in 4:
			var theta:=j*PI*.5
			var x:=sin(theta)*1.127
			var z:=cos(theta)*1.127
			bar(Vector3(.0,2.181,.0),Vector3(x,3.017,z),.087,VERDE)
			post(x,z,3.002,3.611,.231,GOLD,LAMP,6,.319)
			post(x,z,3.607,3.851,.347,IRON,METAL,6,.047)
		lamp_points.append([basis*Vector3(.0,3.333,.0),.19])
		at(Vector3.ZERO)
	if style in ["loft","london","east"] and not historic:
		for s in [-1.,1.]:
			var x:float=(boulevard+.719)*s
			for j in 3:
				var z:float=-14.96-j*1.26
				var col:=Color("aa2323") if style=="london" else VERDE
				block(x,1.311,z,.842,2.395,.831,col,METAL)
				block(x+.432,1.42,z,.06,1.453,.719,GLASSY,GLASS,.162)
				front(x,1.391,z+.421,.637,1.538,GLASSY,GLASS,.112)
				block(x,2.524,z,.967,.154,.939,col)
				front(x,2.327,z+.427,.663,.157,CHALK)

