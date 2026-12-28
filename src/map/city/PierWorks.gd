extends "res://src/map/city/StreetCraft.gd"
## Boats are on timber stocks or slung outboard of the freight house.
## The passenger traffic uses a separate berth along the quay.


func pier() -> void:
	var h:=height
	match profile_name:
		"pearl":_pearl_market()
		"signal":_signal_yard()
		"customs":_customs_landing()
		"boom","pedestal","jib","travelling","gantry":_crane()
		"sail","scull","outriggers","raft","bows","drydock":_stocks()
		"drawbridge","bridge","ramp":_counterweight()
		"shrine":
			_passage()
		"steam":
			block(.0,.204,-.263,4.435,.408,2.313,ROCK)
			pipe(-1.568,1.214,-.461,1.296,1.214,-.461,.808,paint,METAL,12)
			for x in [-1.212,-.263,.719]:
				pipe(x,1.214,-.461,x+.093,1.214,-.461,.84,BRASS,METAL,12)
			for x in [-1.225,.871]:
				var top:=h if x<0. else h*.656
				post(x,-.521,1.62,top-.13,.394,IRON,METAL,10,.261)
				post(x,-.521,top-.47,top-.23,.341,paint,METAL,10,.363)
				post(x,-.521,top-.16,top,.337,IRON,METAL,10)
			block(.0,1.097,.593,3.451,.322,.183,IRON)
			for x in [-1.581,1.379]:
				pipe(x,.816,.192,x,.816,.759,.174,BRASS)
				_spokes(x,.816,.798,.827)
		"nets":
			for x in [-2.492,-.141,2.191]:
				beam(x,.0,.838,x,h,-.284,.112,PLANK)
				beam(x,.0,-1.514,x,h,-.284,.121,PLANK)
				if fine:beam(x,.0,-1.514,x,h*.266,.491,.071,PLANK)
			block(.0,h,-.284,5.891,.153,.167,PLANK)
			for n in 3:
				var y:=.934+n*(h-.873)/3.
				var z:=.891-.943*y/h
				block(.0,y,z,5.756,.081,.103,PLANK)
				for j in 13:
					var x:float=.384*(j-6)
					var hue:=PAPER.lerp(paint,.124+n*.149)
					post(x,z,y-.62,y-.067,.057,hue,STONE,5,.135)
					post(x,z,y-.087,y+.008,.108,hue,STONE,5,.026)
		"winch":
			for s in [-1.,1.]:
				var x:float=1.461*s
				for d in [-1.,1.]:
					beam(x,0.,d*1.041,x,h-.821,-.27,.224,PLANK)
					beam(x,0.,d*1.041,-x,h-.821,-.27,.1,IRON)
				pipe(x,h-.822,-.746,x,h-.822,.223,.742,paint,METAL,12)
				pipe(x,h-.822,.208,x,h-.822,.482,.162,IRON)
				for i in 2:wire(Vector3(x,h-.83,.256),Vector3(x+i*.114,1.421,.87),.188,.052,IRON)
			block(0.,h-.76,-.39,4.746,.252,.322,PLANK)
			pipe(-2.112,1.141,-.004,2.113,1.141,-.004,.491,PLANK,METAL,12)
			for j in range(-3,4):
				var xx:=j*.34
				pipe(xx,1.141,.0,xx+.233,1.141,.0,.554,BRONZE,METAL,12)
			_spokes(.0,1.455,.677,1.264)


func _spokes(x:float,y:float,z:float,r:float) -> void:
	band(x,y,z,r,.126,soot,true,16)
	for j in 8:
		var a:=PI*j/4.
		beam(x,y,z,x+cos(a)*r,y+sin(a)*r,z,.073,paint)
	pipe(x,y,z-.09,x,y,z+.091,r*.145,BRASS)


func _passage() -> void:
	for side in [-1.,1.]:
		for x in [-2.14,2.14]:
			post(x,side*1.137,.0,height*.66,.16,paint,STONE,8,.121)
			post(x,side*1.137,.0,.384,.292,ROCK,STONE,8,.203)
			post(x,side*1.137,height*.55,height*.66,.161,BRASS,STONE,8,.32)
	for j in 3:
		var y:=height*(.63+j*.112)
		var r:=2.921-j*.608
		var d:=1.544-j*.221
		var p:=Vector3(-r,y+.377,d)
		for k in range(1,13):
			var t:=k/6.-1.
			var q:=Vector3(t*r,y+.377*pow(t,4.),d)
			face(p,q,q-Vector3(0.,0.,2.*d),p-Vector3(0.,0.,2.*d),paint,EAVE)
			for z in [d,-d]:beam(p.x,p.y,z,q.x,q.y,z,.138,BRASS)
			p=q
		for s in [-1.,1.]:
			beam(-r,y+.371,s*d,-r-.13,y+.755,s*d,.124,BRASS)
			beam(r,y+.371,s*d,r+.13,y+.755,s*d,.124,BRASS)
		if j<2:block(.0,y+.351,.0,r*1.193,.72,d*1.533,soot)
	post(.0,.0,height*.85,height,.267,BRASS,METAL,8,.012)
	stairs(3.011,.454,3,1.07,.54,ROCK)
	square(.0,.0,.0,5.173,.441,2.426,PLANK)


func _crane() -> void:
	var h:=height
	var portal:=profile_name in ["travelling","gantry"]
	var derrick:=profile_name=="boom"
	var y:float=h*(.572 if portal else (.385 if derrick else .462))
	if portal:
		for z in [-1.12,.95]:
			block(0.,.078,z,6.063,.156,.146,IRON,METAL)
			for s in [-1.,1.]:
				beam(2.51*s,.191,z,1.679*s,y,z,.261,paint)
				block(2.511*s,.278,z,.791,.377,.347,soot,METAL)
		for s in [-1.,1.]:
			beam(2.421*s,.861,-1.12,2.421*s,.861,.95,.127,paint)
			beam(2.421*s,.861,-1.12,1.651*s,y,.95,.159,paint)
			beam(2.421*s,.861,.95,1.651*s,y,-1.12,.159,paint)
		block(.0,y,-.08,5.06,.467,2.795,paint,METAL)
		if profile_name=="gantry":
			for s in [-1.,1.]:
				beam(s*1.68,y,-1.,s*.614,h-.344,-.381,.236,paint)
				beam(s*1.68,y,.92,s*.614,h-.344,-.381,.236,paint)
			block(.0,h-.347,-.492,2.322,.527,.928,soot)
			_crane_room(-1.942,y+.17,.0,.93)
			pipe(.0,y-.44,-.839,.0,y-.44,.613,.171,IRON)
			for x in [-.144,.144]:beam(x,y-.389,.312,x,2.063,.316,.042,IRON)
			block(.0,2.,.313,.397,.376,.276,BRASS)
			crate(.0,.0,.0,PLANK,1.293)
			return
	else:
		square(0.,.0,-.3,2.351,.415,1.968,ROCK)
		if profile_name=="pedestal":
			post(0.,-.3,.394,y,.923,paint,METAL,11,.541)
			for k in 4:post(0.,-.3,.52+k*.571,.69+k*.571,.959-.091*k,soot,METAL,11)
		else:
			for x in [-.861,.861]:
				for z in [-1.029,.427]:beam(x,.39,z,x*.381,y,-.298+z*.49,.149,paint)
				beam(x,.44,-1.027,x*.474,y-.259,-.072,.11,soot)
			for z in [-.982,.344]:
				beam(-.861,.39,z,.43,y,z*.668,.129,paint)
				beam(.861,.39,z,-.43,y,z*.668,.129,paint)
	post(.0,-.267,y-.171,y+.279,.832,IRON,METAL,12)
	_crane_room(-1.18,y+.301,.226,.88)
	square(-1.322,y+.23,-.981,1.515,1.014,1.193,soot)
	var high:=h-.321
	var end:=Vector3(2.754,high-.646,-1.912)
	var start:=Vector3(.088,y+.421,-.427)
	if profile_name=="jib":end.y=y+(h-y)*.55
	for c in [-.25,.25]:
		var d:=Vector3(.199*c,0.,c)
		bar(start+d,end+d,.146,paint)
		bar(start+d+Vector3.UP*.429,end+d,.119,paint)
		if fine:
			for k in 7:
				var t:=float(k)/7.
				bar(start.lerp(end,t)+d+Vector3.UP*(.429*(1.-t)*(k%2)),start.lerp(end,t+.142)+d+Vector3.UP*(.429*(1.-t)*(1-k%2)),.053,paint)
	beam(-.533,y+.179,-1.189,-.61,high,-.747,.168,paint)
	beam(-.733,y+.171,.527,-.61,high,-.747,.132,paint)
	wire(Vector3(-.61,high,-.747),end,.149,.044,IRON)
	pipe(end.x,end.y,end.z-.279,end.x,end.y,end.z+.278,.249,soot)
	beam(end.x,end.y,end.z,end.x,2.84,end.z,.044,IRON)
	band(end.x,2.713,end.z,.141,.082,BRASS,true,8)
	if portal:railing(-1.894,1.267,2.141,1.267,.887,CHALK,6,y+.174)


func _crane_room(x:float,y:float,z:float,size_factor:float) -> void:
	var w:=1.39*size_factor
	block(x,y+.835,z,w,1.67,w,paint)
	front(x,y+1.079,z+w*.504,w*.811,.673,GLASSY,GLASS,.69)
	for side in [-1.,1.]:block(x+side*w*.492,y+1.086,z,.04,.682,w*.814,GLASSY,GLASS,.69)
	block(x,y+1.703,z,w+.196,.099,w+.194,soot)


func _stocks() -> void:
	var h:=height
	for s in [-1.,1.]:
		square(s*1.12,.0,-.511,.313,.376,2.16,PLANK)
		for k in [-1.,1.]:
			beam(s*1.12,.21,-.493+k*.17,s*1.12,1.282,-.493+k*1.072,.157,PLANK)
	seat(Vector3(0.,0.,-.516))
	fish_boat(2.831,.926,.315,.943 if profile_name!="raft" else .556,paint,true)
	if profile_name=="outriggers":
		for i in [-1.09,1.09]:
			beam(i,1.073,-.21,i,.69,-1.5,.099,PLANK)
			beam(i,1.073,.21,i,.69,1.546,.099,PLANK)
		for z in [-1.514,1.521]:pipe(-2.117,.666,z,2.116,.666,z,.173,rim)
	if profile_name=="drydock":
		for x in [-2.228,2.228]:
			for z in [-1.433,1.43]:square(x,.0,z,.156,h,.145,IRON)
			block(x,h-.208,.0,.181,.416,3.36,paint)
			wire(Vector3(x,h-.312,.0),Vector3(x*.698,1.082,.27),.029,.054,IRON)
		for z in [-1.43,1.43]:
			beam(-2.228,h-.395,z,2.228,h-.395,z,.101,soot)
			beam(-2.228,h-.42,z,-1.19,h-1.763,z,.106,paint)
			beam(2.228,h-.42,z,1.19,h-1.763,z,.106,paint)
		square(.42,1.21,.0,1.87,1.26,1.397,CHALK)
		for z in [-.706,.706]:
			block(.42,1.991,z,1.55,.489,.061,GLASSY,GLASS)
			block(.42,1.993,z,.089,.58,.131,paint)
		block(.42,2.473,.0,2.067,.146,1.61,paint)
	elif profile_name in ["sail","bows"]:
		post(-.531,.0,.417,h,.102,PLANK,METAL,8,.054)
		beam(-.584,1.942,.0,2.391,2.062,.0,.078,PLANK)
		var a:=Vector3(-.438,h-.23,.0)
		var b:=Vector3(2.292,2.137,.0)
		var c:=Vector3(-.434,2.065,.0)
		var belly:=Vector3(.358,h*.485,.396)
		face(a,b,belly,a,PAPER,SAIL)
		face(b,c,belly,b,PAPER,SAIL)
		face(c,a,belly,c,CHALK,SAIL)
		wire(Vector3(-.53,h-.3,.0),Vector3(-2.341,1.321,.0),.088,.036,IRON)
		if profile_name=="sail":
			var point:=Vector3(-.611,h-.759,.0)
			face(point,Vector3(-2.228,1.767,.0),Vector3(-.724,2.318,.129),point,paint,SAIL)
	else:
		var woven:=profile_name=="scull"
		for x in [-1.463,1.463]:
			for z in [-.766,.766]:post(x,z,.731,h-.661,.058,PLANK)
		for k in 8:
			var d0:=k*.246-.984
			var d1:=d0+.246
			var y0:=h-.678*d0*d0 if woven else h-.132*(k%2)-.344
			var y1:=h-.678*d1*d1 if woven else h-.132*(1-k%2)-.344
			beam(-1.802,y0,d0,1.803,y0,d0,.09,PLANK)
			face(Vector3(-1.802,y0,d0),Vector3(1.802,y0,d0),Vector3(1.802,y1,d1),Vector3(-1.802,y1,d1),rim if k%3 else paint)
		if profile_name=="raft":
			for j in 7:pipe(-2.671,.44,j*.249-.758,2.671,.44,j*.249-.758,.128,PLANK)
		if profile_name=="outriggers":
			beam(1.137,1.102,-.668,2.458,2.878,-1.164,.08,PLANK)
	basis=centre


func _counterweight() -> void:
	var h:=height
	# A shore-end hoist, gate and balance arms. The moving boats
	# pass beyond this fitting.
	for s in [-1.,1.]:
		var x:float=s*1.862
		square(x,0.,-.35,.89,.718,2.41,ROCK)
		for z in [-1.132,.469]:
			beam(x,.481,z,x,h-.429,-.48,.26,paint)
		for k in 6:
			var t:=k/6.
			var side:=1. if k%2==0 else -1.
			beam(x,.744+(h-1.19)*t,-.341+.768*(1.-t)*side,x,.744+(h-1.19)*(t+.166),-.341-.768*(.834-t)*side,.096,soot)
		if profile_name=="drawbridge":
			beam(x,h-.876,-2.137,x,h+.13,1.103,.242,paint)
			block(x,h-.967,-1.779,.718,.671,.69,soot,METAL)
			beam(x,h+.033,1.029,x,.939,1.224,.052,DARK)
		else:
			pipe(x-.262,h-.407,-.373,x+.262,h-.407,-.373,.342,soot)
			beam(x,h-.416,-.36,x,.421,1.069,.076,IRON)
		light(x,h-.112,-.377,.164)
	block(.0,h-.652,-.314,4.572,.266,.292,paint)
	block(.0,h-1.325,-.314,3.83,.142,.168,paint)
	for i in range(-3,4):
		var x:float=i*.48
		beam(x-.24,h-1.32,-.302,x,h-.65,-.302,.089,paint)
		beam(x+.24,h-1.32,-.302,x,h-.65,-.302,.089,paint)
	var angle:=.677 if profile_name=="ramp" else .205
	for j in 8:
		var step:float=j*.299
		box(Vector3(0.,.243+step*sin(angle),.895-step*cos(angle)),Vector3(3.104,.143,.286),PLANK,STONE,.4,Basis(Vector3.RIGHT,angle))
	for s in [-1.,1.]:
		var x:float=s*1.567
		for u in [0.,.94]:
			beam(x,.27+u,.916,x,.27+u+2.17*sin(angle),.915-2.17*cos(angle),.107,paint)
		for i in 4:post(x,.879-.653*i*cos(angle),.289+.653*i*sin(angle),1.199+.653*i*sin(angle),.045,IRON)


## A former weighing house. Two hammered shells swing from the roof.
func _pearl_market() -> void:
	var top:=height*.574
	square(.0,.0,-.2,5.442,.186,3.987,PLANK)
	for x in [-2.13,2.13]:
		for z in [-1.58,1.]:
			post(x,z,.18,.871,.272,ROCK,STONE,8,.339)
			post(x,z,.82,top,.139,paint,STONE,8,.104)
			post(x,z,top-.55,top,.133,GOLD,METAL,8,.473)
			beam(x*.704,top,z,x,top-.957,z,.158,paint)
			beam(x,top,z*.604,x,top-1.051,z,.158,paint)
	for j in 3:
		var d:=j*.677
		block(.0,top+j*.162,-.22,5.961-d,.119,3.841-.621*d,paint if j%2==0 else BRASS)
	canopy(.0,-.243,top+.297,1.39,1.035,paint,12,soot,.097,.236)
	post(.0,-.243,top+1.22,height,.094,BRASS,METAL,6,.054)
	sphere(.0,height-.296,-.243,.311,WHITE)
	sphere(.0,height-1.11,-.243,.489,WHITE)
	for x in [-1.03,1.03]:
		for z in [-.721,.86]:
			var pivot:=Vector3(x,top-.193,z)
			bar(pivot,Vector3(x,top,z),.041,IRON)
			var point:=Vector3(x,top-1.867,z)
			for j in 12:
				var a:=j*TAU/12.
				var b:=a+TAU/12.
				var p:=point+Vector3(.834*cos(a),.294,.507*sin(a))
				var q:=point+Vector3(.834*cos(b),.294,.507*sin(b))
				face(point,p,q,point,BRASS,METAL)
				if j%4==0:bar(p,pivot,.026,BRASS)
			sphere(x,point.y+.311,z,.377,WHITE)
		crate(x,.342,.178,PLANK,.824)
		bench(x,-.91,1.37,paint,false)


func _signal_yard() -> void:
	# A post-war observation deck carries the old dock signals.
	var y:=height*.746
	block(.0,.13,-.237,4.812,.26,3.252,ROCK)
	for x in [-1.,1.]:
		for z in [-1.,1.]:
			var a:=Vector3(1.522*x,.196,1.285*z-.124)
			var b:=Vector3(.641*x,y,.628*z-.124)
			bar(a,b,.187,paint,METAL)
			var last:=a
			for j in 5:
				var p:=a.lerp(b,(j+1)/5.)
				var tone:=paint if j%2==0 else WHITE
				bar(last,Vector3(p.x,p.y,-p.z-.248),.123,tone,METAL)
				bar(last,Vector3(-p.x,p.y,p.z),.096,tone,METAL)
				bar(p,Vector3(-p.x,p.y,p.z),.053,BRASS,METAL)
				last=p
	block(.0,y,-.111,3.221,.154,2.728,paint)
	block(.0,y+.65,-.111,2.132,1.247,1.968,GLASSY,GLASS)
	for i in range(-2,3):
		for z in [-1.151,.931]:block(i*.521,y+.652,z,.087,1.3,.082,WHITE)
	block(.0,y+1.36,-.111,2.629,.266,2.297,paint)
	post(.0,-.117,y+1.411,height,.092,IRON)
	light(.0,height,-.117,.174,RED)
	beam(-2.813,y+.119,-.117,2.821,y+.119,-.117,.145,IRON)
	for s in [-1.,1.]:
		beam(.711*s,y-.411,-.117,2.039*s,y+.12,-.117,.099,paint)
		beam(1.76*s,y,-.117,1.76*s,y-1.371,-.117,.039,IRON)
		for i in 3:
			light((1.971+.191*i)*s,y-.183-i*.426,-.12,.174,RED if i!=2 else VERDE)


func _customs_landing() -> void:
	# The Yokohama counting house is still on timber shoes in 1919.
	var y:=height*.656
	for x in [-2.234,0.,2.234]:
		for z in [-1.42,1.004]:
			square(x,.0,z,.327,y,.339,PLANK)
			square(x,.0,z,.491,.534,.49,ROCK)
			beam(x,y-1.2,z,x*.684,y,z,.208,paint)
			beam(x,y-.95,z,x,y,z*.368,.181,paint)
	block(.0,.611,-.23,5.566,.263,3.197,PLANK)
	stairs(2.597,.742,4,1.339,.685,ROCK)
	block(.0,2.163,-1.227,4.829,2.911,.573,paint)
	for i in range(-4,5):
		var c:=PAPER if i%3==1 else CHALK
		block(.507*i,2.478,-.881,.444,1.861,.081,c,GLASS)
		block(.507*i,2.327,-.82,.529,.076,.094,PLANK)
	bench(.0,-.459,3.392,paint)
	for tier in 2:
		var depth:=1.692-.59*tier
		var width:=3.033-.914*tier
		var low:=y-.614+1.532*tier
		for side in [-1.,1.]:
			for i in 18:
				var x:float=(i/9.-1.)*width
				var xx:float=((i+1)/9.-1.)*width
				var p:=Vector3(x,low+.521*pow(x/width,4.),-.149+depth*side)
				var q:=Vector3(xx,low+.521*pow(xx/width,4.),-.149+depth*side)
				var a:=Vector3(x*.77,low+1.333,-.149)
				var b:=Vector3(xx*.77,low+1.333,-.149)
				face(p,q,b,a,paint,EAVE)
				face(a,b,q,p,PLANK)
				bar(p,q,.166,rim)
				if fine:bar(p,a,.054,soot)
		beam(-width*.893,low+1.342,-.149,width*.893,low+1.342,-.149,.188,paint)
		if tier==0:block(.0,low+1.161,-.149,3.011,1.172,1.439,RED)
	for i in [-2,-1,0,1,2]:
		var x:float=i*.713
		block(x,y-1.239,1.112,.618,1.011,.087,RED if i%2==0 else paint)
		block(x,y-1.272,1.167,.106,.627,.03,WHITE)
