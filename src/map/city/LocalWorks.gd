extends "res://src/map/city/StreetBuildings.gd"
## One civic work at the intersection or on the landing. Shared joinery
## and a small footprint keep detail affordable on integrated graphics.
const Crossing:=preload("res://src/map/city/StreetCrossing.gd")
var plot_size:=0
const Plans:=preload("res://src/map/city/LocalPlans.gd")


func build(profile:Dictionary,high:bool,curb:float,frontage:float) -> void:
	var entry:=Plans.get_plan(profile)
	if entry.is_empty() or entry[0]=="bespoke":return
	prepare(entry,profile,high,curb,frontage)
	# Turn selected installations towards vessels coming up the channel.
	# The pier stays in the same place, so the equipment remains on
	# the traffic-facing apron even at the ports with transverse gates.
	var reference:=centre
	if harbour:
		var across:bool=entry[0] in ["gate","piece"] or profile_name in ["sail","bows","drawbridge","scull","lift","outriggers","folded","boom","shrine","customs","pearl"]
		if across:
			var tilt:=Basis(Vector3.UP,-PI*.5)*Basis.from_scale(Vector3(.691,1.,1.162))
			centre=reference*Transform3D(tilt,Vector3(.18,0.,-.148))
		elif info.region in ["caf","new","isl","bel","dji","guy","aze","phl","gnq","gin","hun"]:
			centre=reference*Transform3D(Basis(Vector3.UP,-.302)*Basis.from_scale(Vector3(.822,1.,.767)),Vector3(.0,.0,.061))
		basis=centre
	match entry[0]:
		"tower":tower()
		"port":pier()
		"cabin":cabin()
		"gate":gate()
		"market":_bazaar()
		"civic":_civic()
		"shell":_shell()
		"piece":_piece()
	centre=reference
	basis=centre
	station_detail()
	plot_size=vertices.size()
	if not harbour:
		var strip:=Crossing.new()
		strip.build(profile,high,curb,paint)
		append_section(strip)


func _civic() -> void:
	var h:=height
	var t:=profile_name
	if t=="pagoda":
		_passage()
		for s in [-1.,1.]:
			light(s*1.582,h*.558,1.143,.244)
			pipe(s*1.582,h*.558,1.143,s*1.582,h*.725,1.143,.034,BRASS)
		return
	if t in ["subway","metro","tube"]:
		_stairs_in()
		return
	if t in ["tram","iron","arcade"]:
		_platform(h,t)
		return
	seat(Vector3(.0,.0,-.148))
	var roof:float=h*(.606 if t=="melon" else .693)
	var count:=8 if fine else 6
	var r:=1.641
	var pool:=t in ["fountain","spring"]
	for i in 3:post(.0,.0,.132*i,.132*i+.142,2.117-.14*i,ROCK,STONE,12)
	for j in count:
		var a:=TAU*j/count
		var x:=cos(a)*r
		var z:=sin(a)*r
		var b:=TAU*(j+1)/count
		var u:=cos(b)*r
		var v:=sin(b)*r
		if pool and j%2==0:continue
		post(x,z,.396,roof,.108 if t=="gazebo" else .154,paint,STONE,8,.12)
		post(x,z,.396,.704,.196,soot,STONE,8,.125)
		post(x,z,roof-.468,roof,.124,rim,STONE,8,.261)
		if pool:continue
		beam(x,roof-.051,z,u,roof-.051,v,.119,rim)
		beam(x,roof-.794,z,(x+u)*.5,roof,(z+v)*.5,.09,paint)
		beam(u,roof-.794,v,(x+u)*.5,roof,(z+v)*.5,.09,paint)
		if z+v<1.881:railing(x,z,u,v,.748,rim,3,.418)
	if t in ["melon","rotunda"]:
		post(.0,.0,roof-.11,roof+.112,1.983,paint,STONE,12)
		_crown(.0,.0,roof+.11,h-roof-.11,1.941,paint)
		for j in 12:
			var a:=TAU*j/12.
			var x:=cos(a)
			var z:=sin(a)
			beam(x*1.781,roof+.28,z*1.781,x*1.959,roof+(h-roof)*.463,z*1.959,.062,BRASS)
			beam(x*1.959,roof+(h-roof)*.463,z*1.959,x*1.332,roof+(h-roof)*.731,z*1.332,.053,BRASS)
	else:
		canopy(.0,.0,roof,2.141,h-roof-.28,paint,8,paint if t!="gazebo" else paint.lightened(.174),.267,.079)
		sphere(.0,h-.137,.0,.181,BRASS)
	if pool:
		post(.0,.0,.389,.914,.96,CHALK,STONE,12,1.168)
		post(.0,.0,.914,.947,1.061,WATERLINE,METAL,12)
		for i in 2:
			var y:=.904+i*.76
			post(.0,.0,y,y+.484,.209,ROCK,STONE,8,.151)
			post(.0,.0,y+.484,y+.701,.147,CHALK,STONE,10,.767-.229*i)
			post(.0,.0,y+.701,y+.747,.781-.229*i,WATERLINE,METAL,10)
		sphere(.0,2.468,.0,.131,BRASS)
	elif t!="gazebo":
		post(.0,.0,.39,1.241,.732,PLANK,STONE,8)
		post(.0,.0,1.241,1.332,.898,rim,STONE,8)
	light(.0,roof-.282,.0,.333)
	basis=centre


func _platform(h:float,t:String) -> void:
	# Curved metal over a passenger platform. Separate roof ribs are
	# visible in silhouette from the street and from the far bank.
	var spring:float=h*(.694 if t=="iron" else .74)
	var w:=2.67
	var d:=1.407
	var curve:float=h-.24-spring
	block(.0,.092,-.244,5.978,.184,3.544,ROCK)
	for s in [-1.,1.]:
		for q in [-1.,1.]:
			var x:float=w*s
			var z:float=-.244+q*d
			post(x,z,.065,spring,.102,paint,METAL,8,.077)
			post(x,z,.173,.515,.196,soot,METAL)
			beam(x,spring-.806,z,x*.728,spring+.081,z,.104,paint)
		block(.0,spring-.118,-.244+s*d,w*2.+.539,.238,.119,paint,METAL)
		if t=="arcade":
			for j in 3:
				var xx:float=j*1.78-1.78
				for k in range(8):
					var a:=PI*k/8.
					var b:=PI*(k+1)/8.
					var z:float=-.244+s*d
					beam(xx+.894*cos(a),spring-.834+sin(a)*.766,z,xx+.894*cos(b),spring-.834+sin(b)*.766,z,.074,BRASS)
				post(xx-.857,-.244+s*d,.173,spring,.071,paint)
		elif t=="iron":
			for i in 8:
				var x:float=-w+i*w/4.
				beam(x,spring,-.244+s*d,x+w/8.,spring-.33,-.244+s*d,.065,rim)
				beam(x+w/8.,spring-.33,-.244+s*d,x+w/4.,spring,-.244+s*d,.065,rim)
	for j in 10:
		var a:=j*.1*PI
		var b:=(j+1)*.1*PI
		var z:float=cos(a)*(d+.192)-.244
		var v:float=cos(b)*(d+.192)-.244
		var y:=sin(a)*curve+spring
		var k:=sin(b)*curve+spring
		var c:=Color("41656d") if t!="tram" else paint
		var kind:=EAVE if j in [0,9] or t=="tram" else GLASS
		var p:=Vector3(-w-.251,y,z)
		var q:=Vector3(w+.251,y,z)
		var s:=Vector3(-w-.251,k,v)
		var r:=Vector3(w+.251,k,v)
		face(p,q,r,s,c,kind,.751)
		face(s,r,q,p,c.darkened(.35))
		for n in (5 if fine else 3):
			var xx:float=w*(n*(.5 if fine else 1.)-1.)
			beam(xx,y,z,xx,k,v,.109,paint)
	if t=="tram":
		block(.0,1.451,-1.327,5.307,2.558,.124,paint)
		for j in range(-2,3):
			front(j*.997,1.768,-1.252,.921,1.494,GLASSY,GLASS,.624)
		bench(-.683,-.643,3.214,PLANK)
		block(.0,spring-.232,1.204,1.273,.466,.123,IRON)
		front(.0,spring-.229,1.276,1.073,.316,PAPER,LAMP,.491)
	else:
		bench(.0,-.681,3.542,PLANK,false)
		for x in [-1.325,1.325]:
			light(x,spring-.368,.0,.262)
			post(x,.0,spring-.368,h-.261,.043,IRON)


func _stairs_in() -> void:
	var h:=height
	var t:=profile_name
	# Stone parapets mask the vanishing steps at the back of a covered
	# underpass. The darker end is sealed on all four sides.
	square(.0,.0,-.271,4.033,.186,3.177,ROCK)
	block(.0,.236,-.117,3.386,.126,2.882,DARK)
	for s in [-1.,1.]:
		square(1.713*s,.194,-.263,.467,.437,3.022,ROCK)
		railing(s*1.713,1.189,s*1.713,-1.706,.787,paint,5,.61)
	for i in 6:
		var y:=.65-.071*i
		block(.0,y,1.053-i*.327,2.947,.078,.33,ROCK.darkened(.13*i))
	stairs(2.871,.671,4,1.124,.514,ROCK)
	square(.0,.174,-1.475,3.485,.871,.363,IRON)
	for s in [-1.,1.]:
		for z in [-1.506,.938]:
			var top:float=h*(.786 if t=="metro" else .661)
			_staff(1.844*s,z,top,.11)
			if t=="metro":
				beam(1.844*s,top-.967,z,2.419*s,top,z,.093,paint)
				light(2.398*s,top+.027,z,.217,RED)
			elif t=="subway":
				sphere(1.844*s,top,z,.298,VERDE if s<0. else RED,LAMP)
		beam(1.845*s,.744,-1.491,1.845*s,h*.655,-1.491,.136,paint)
	if t=="subway":
		block(0.,h*.664,-1.39,4.247,.783,.294,paint)
		for k in range(-2,3):
			pipe(.572*k,h*.664,-1.271,.572*k,h*.664,-1.19,.221,BRASS if k%2 else RED,STONE,10)
		for x in [-1.68,1.68]:post(x,-1.487,h*.628,h,.073,IRON)
		block(.0,h-.104,-1.487,3.579,.133,.129,IRON)
		return
	if t=="tube":
		# A platform clock on an enamel fascia.
		block(.0,h*.639,.0,4.468,.222,3.318,paint)
		block(.0,h*.68,1.414,4.086,.638,.191,rim)
		var previous:=basis
		for i in 2:
			basis=previous*Transform3D(Basis(Vector3.UP,i*PI*.5),Vector3.ZERO)
			dial(.0,h*.807,1.182,h*.137)
		basis=previous
		square(.0,h*.654,.0,2.181,h*.323,2.173,paint)
		block(.0,h,.0,2.511,.201,2.492,soot)
		return
	for x in [-1.852,.0,1.852]:
		beam(x,h*.797,-1.55,x,h*.859,.0,.086,paint)
		beam(x,h*.859,.0,x,h*.819,1.255,.092,paint)
	for i in 12:
		var u:=i/6.-1.
		var v:=(i+1)/6.-1.
		var a:=Vector3(2.164*u,h*(.99-.224*u*u),1.294)
		var b:=Vector3(2.164*v,h*(.99-.224*v*v),1.294)
		var d:=Vector3(0.,-.26,-3.211)
		face(a,b,b+d,a+d,GLASSY,GLASS,.71)
		face(a+d,b+d,b,a,VERDE)
		bar(a,a+d,.065,paint)
		bar(a,b,.115,paint)
		bar(a+d,b+d,.114,paint)
	block(.0,h*.79,1.156,2.373,.388,.181,paint)
	front(.0,h*.79,1.259,2.141,.224,CHALK,LAMP,.336)



func _bazaar() -> void:
	var t:=profile_name
	var h:=height
	if t in ["iron","arcade"]:
		_platform(h,t)
	elif t=="sails":
		_shade(h,false)
	elif t in ["flower","cones"]:
		for j in 3:
			var x:float=(j-1)*1.538
			var y:float=h*(.76 if j==1 else (.492 if j==0 else .611))
			var z:float=-.581 if j==1 else .093
			post(x,z,.0,y,.09,PLANK)
			canopy(x,z,y,1.437,h*.221,paint,8,paint.lightened(.189) if t=="cones" else rim,.172,.055)
			post(x,z,y,y+h*.257,.054,PLANK)
	else:
		for s in [-1.,1.]:
			post(2.367*s,-1.517,.0,h,.091,PLANK)
			post(2.367*s,1.043,.0,h-.91,.109,PLANK)
			beam(2.374*s,h,-1.674,2.377*s,h-.94,1.272,.126,PLANK)
		for k in 12:
			var x:=k*.452-2.712
			var cc:=paint if k%3!=0 else rim
			var a:=Vector3(x,h,-1.692)
			var b:=Vector3(x,h-.94,1.276)
			var p:=Vector3(.456,0.,.0)
			face(a,a+p,b+p,b,cc)
			face(b,b+p,a+p,a,cc)
			block(x+.224,h-1.073,1.276,.456,.296,.044,cc)
	block(.0,.571,.552,4.143,1.112,1.096,PLANK)
	block(.0,1.137,.552,4.27,.089,1.197,paint)
	for i in 5:
		var x:float=.806*(i-2)
		block(x,1.251,.648,.768,.194,.863,CHALK)
		if t=="flower":
			for k in 3:
				var xx:=x+.23*(k-1)
				var yy:=real(1.694,1.998)
				post(xx,.74,1.27,yy,.097,VERDE,LEAF,5,.143)
				post(xx,.74,yy-.061,yy+.073,.107,pick([GOLD,RED,PAPER]),STONE,5)
		elif t=="cones":
			post(x,.623,1.263,1.714,.341,BRASS if i%2 else TILE,STONE,9,.124)
		else:
			for k in 3:
				post(x+.225*(k-1),.66,1.337,1.543,.118,pick([GOLD,RED,VERDE]),STONE,5,.072)
			if t=="stall":
				block(x,1.152,-1.276,.616,2.112,.266,pick([paint,BRASS,rim,RED]))


func _shade(h:float,modern:bool) -> void:
	for j in 4:
		var x:float=-2.474 if j<2 else 2.474
		var z:float=1.114 if j%2 else -1.649
		var y:float=(.673 if j in [0,3] else .983)*h
		post(x,z,.0,y,.111,IRON if modern else PLANK,METAL,8,.068)
		sphere(x,y,z,.094,BRASS)
	var n:=8 if fine else 4
	for i in n:
		var t:=i*1./n
		var u:=t+1./n
		var a:=Vector3(-2.474+4.948*t,h*(.66+.31*t),-1.649)
		var b:=Vector3(-2.474+4.948*t,h*(.97-.31*t),1.114)
		var c:=Vector3(-2.474+4.948*u,h*(.97-.31*u),1.114)
		var d:=Vector3(-2.474+4.948*u,h*(.66+.31*u),-1.649)
		face(a,b,c,d,paint,EAVE)
		face(d,c,b,a,paint.lightened(.15))
		bar(a,b,.033 if modern else .059,rim)
		bar(a,d,.079,rim)
		bar(b,c,.079,rim)
	if modern:
		seat(Vector3(.0,.0,-.681))
		bench(-.047,.0,3.249,PLANK)
		basis=centre


func _piece() -> void:
	var h:=height
	var t:=profile_name
	seat(Vector3(.0,.0,-.268))
	post(.0,.0,.0,.367,1.812,ROCK,STONE,10,1.639)
	post(.0,.0,.368,.793,1.44,soot,STONE,10,1.326)
	if t=="star":
		post(.0,.0,.773,h*.54,.711,paint,METAL,6,.314)
		_star(.0,h*.686,.0,h*.29,5,BRASS)
	elif t=="torch":
		for k in 4:
			var r:=pow(-1.,k)*(.272 if k<2 else .656)
			beam(r,.78,.0,r*.458,h*.631,.0,.263,paint)
		post(.0,.0,h*.542,h*.688,.488,paint,METAL,8,1.102)
		for i in range(-2,3):
			post(i*.23,.0,h*.663,h*(1.-abs(i)*.081),.302,BRASS if i%2 else RED,METAL,6,.017)
	elif t=="needles":
		for i in range(-2,3):
			var v:=Vector3(i*.294,.746,.0)
			tube(v,Vector3(i*1.116,h*(1.-.139*abs(i)),-.197*i),.325,paint if i%2 else BRASS,METAL,4,.023)
	else:
		for j in 4:
			var old:=Vector3(-1.52,.58,.698-.44*j)
			for i in range(1,16):
				var a:=i/15.
				var p:=Vector3(-1.52+3.145*a, .723+sin(a*PI)*(h-.953-j*.539),.698-.44*j+.279*sin(a*PI))
				bar(old,p,.245,paint if j%2 else BRASS,METAL)
				old=p
	basis=centre


func _shell() -> void:
	var t:=profile_name
	var h:=height
	if t=="sails":
		_shade(h,true)
		return
	if t=="needles":
		_piece()
		return
	var y:=h*.687
	var w:=2.641
	block(0.,.116,-.389,5.603,.231,3.293,ROCK)
	if t in ["petrol","terrace","spire"]:
		var tiers:=3 if t=="spire" else (2 if t=="terrace" else 1)
		for i in tiers:
			var high:=h/tiers
			var dy:=i*high
			var rw:float=w-i*.314
			var center:float=.419 if i%2==0 else -.376
			square(center,dy+.116,-.693,2.713-i*.307,high-.249,1.924,paint)
			block(center,dy+high*.581,-.684,2.741-i*.305,high*.462,1.951,GLASSY,GLASS,.341)
			for k in [-1,0,1]:
				block(center+k*.733,dy+high*.581,.304,.089,high*.529,.087,rim)
			block(0.,dy+high-.174,-.227,2.*rw,.237,3.294,paint,EAVE)
			block(.0,dy+high-.303,-.23,2.*rw,.043,3.29,rim)
			if t=="petrol":
				for s in [-1.,1.]:
					beam(.0,high*.454,-.683,2.916*s,h,-.253,.207,paint)
					block(2.347*s,high*.554,-.217,.089,high*.882,.097,IRON)
	elif t in ["arc","truss"]:
		for z in [-1.656,1.117]:
			for i in 12:
				var a:=PI*i/12.
				var b:=PI*(i+1)/12.
				beam(w*cos(a),.12+(h-.267)*sin(a),z,w*cos(b),.12+(h-.267)*sin(b),z,.219,paint)
				if z<0:
					beam(w*cos(a),.12+(h-.267)*sin(a),z,w*cos(a),.12+(h-.267)*sin(a),1.123,.123,paint)
					if t=="truss":beam(w*cos(a),.12+(h-.267)*sin(a),z,w*cos(b),.12+(h-.267)*sin(b),1.123,.093,soot)
					elif i>1 and i<10:
						var u:=Vector3(w*cos(a),.12+(h-.267)*sin(a),z)
						var v:=Vector3(w*cos(b),.12+(h-.267)*sin(b),z)
						face(u,v,v+Vector3.BACK*2.78,u+Vector3.BACK*2.78,GLASSY,GLASS,.682)
		bench(.0,-.737,3.25,PLANK)
	elif t in ["wings","folded","facets"]:
		for x in [-1.36,1.36]:
			for z in [.72,-1.224]:
				beam(x*.443,.198,z,x,y,z,.184,IRON)
				beam(x*.61,1.251,z,x*1.694,y+.67,z,.183,paint)
		for j in 6:
			var a:=j*.951-2.853
			var b:=a+.951
			var u:=h-absf(j-3)*.361
			var v:=h-absf(j-2)*.361
			if t=="folded":
				u=y+(j%2)*1.119
				v=y+(1-j%2)*1.119
			elif t=="wings":
				u=y+absf(a)*(h-y)*.342
				v=y+absf(b)*(h-y)*.342
			var p:=Vector3(a,u,1.313)
			var q:=Vector3(b,v,1.313)
			var d:=Vector3(a,u-.722,-1.981)
			var c:=Vector3(b,v-.722,-1.981)
			face(p,q,c,d,paint,EAVE)
			face(d,c,q,p,paint.darkened(.166))
			bar(p,d,.109,IRON)
			bar(p,q,.151,rim)
			if t=="facets":
				face(p,q,Vector3(.0,y,.33),p,rim)
				beam(a,u-.722,-1.981,.0,.861,-.671,.117,paint)
		bench(.0,-.137,2.894,PLANK)
	elif t=="petals":
		for i in range(-1,2):
			var x:=1.539*i
			var z:=.181 if i%2!=0 else -.841
			var high:float=h*(1.-.212*absi(i))
			post(x,z,.164,high*.685,.187,IRON,METAL,8,.103)
			post(x,z,high*.641,high,.123,paint,EAVE,8,1.405)
			post(x,z,high-.138,high,1.374,rim,METAL,8,1.429)
		bench(.0,.294,2.334,PLANK)

