extends "res://src/map/city/PlaceKit.gd"
## Local features are simplified scale models in the same perspective,
## lighting, weather and distribution network as the foreground.
const COPPER:=Color("42695c")
const GILT:=Color("c89040")
const IVORY:=Color("ebe0bd")
const CLAY:=Color("914e31")
const SHALE:=Color("495155")
const OXIDE:=Color("873727")
const SAND:=Color("c99c6d")
const CERULEAN:=Color("216079")
const SLATE:=Color("566776")
const ASH:=Color("827366")
const STONEWORK:=Color("ad9781")
const BRASS:=Color("a0783a")
const DARK_GLASS:=Color("2d465d")
const SEA_GLASS:=Color("527980")
const SIGNAL_RED:=Color("e04927")
const STEEL:=Color("8b9899")

var design: String


func make(profile:Dictionary,detail:bool) -> void:
	info=profile
	historic=profile.archive
	fine=detail
	design=profile.landmark
	random.seed=int(info.seed)+9044
	if design in ["television","nuuk","sugarloaf","coral"]:return
	# Keep the centreline of a distant structure open down the street.
	# Foreshore structures stand on a promontory with a separate sea wall.
	at(Vector3(-.31,.0,-94.64),-.14)
	var bridge:=design in ["howrah","porto","bridge","trestle","erasmus","swing","lagos"]
	if info.water:
		if bridge:
			crossing()
			return
		var x:float=-17.81 if info.layout!="canal" else -22.41
		if info.region=="dji":x=-39.11
		at(Vector3(x,.27,-78.67),.162)
		block(.0,-1.426,-3.,44.849,2.891,29.14,ASH)
		block(.0,.096,-3.,45.091,.371,29.494,STONEWORK)
		for j in 15:
			block(21.-j*3.,-.904,11.87,.347,2.03,.561,SHALE)
		if design not in ["dome","istanbul","shells","beacon","cranes","derrick","bastion","castle","salvo","cn","auckland","minato","shard"]:
			pier_head()
	elif bridge:
		viaduct()
		return
	match design:
		"eiffel":eiffel()
		"shells":shells()
		"pearl","cn","milad","auckland","skytree","cairo","namsan","lotus","hillbrow","nairotower":broadcast()
		"empire","woolworth","salvo","shard","taipei","petronas","twins","kingdom","minato","burj","flame":highrise()
		"clock","westminster","campanile","casablanca","spire","copper","needle","reykjavik":spire(design)
		"gothic","duomo","twintowers","station","monastery","parliament":stone_hall()
		"mosque","minarets","bluedome","istanbul","dome":court()
		"ringdome","onion","orthodox","helsinki","capitol":cupola()
		"acropolis","arch","gateway","goldgate","palace","castle","ridgefort","bastion":temple()
		"pagoda","stupa","prang":sanctuary()
		"cranes","gondola","switchyard","watertower","derrick":engineering()
		"torch","national","obelisk","windtower","beacon":monolith()
		_:push_warning("Unbuilt street feature "+design)


func wing(x:float,z:float,base:float,w:float,h:float,stone:Color,windows:bool=true,depth:float=7.8) -> void:
	block(x,h*.5+base,z-depth*.5,w,h,depth,stone)
	block(x,h+base,z-depth*.5,w+.296,.341,depth+.39,stone.lightened(.143))
	if windows:
		var bays:=clampi(roundi(w*.371),2,9)
		var levels:=clampi(roundi(h*.311),1,8)
		var step:=w*.839/bays
		var floor_h:=h*.891/levels
		for j in levels:
			var y:=base+h*.07+floor_h*(.5+j)
			for k in bays:
				var xx:=x+(k+.5-bays*.5)*step
				var slit:=design in ["castle","ridgefort","bastion"]
				var ww:=step*(.253 if slit else .671)
				var slot:=.1+fposmod(.09*(k+1.)+.151*(j+1.),.73)
				front(xx,y,z+.016,ww,floor_h*.641,DARK_GLASS,GLASS,slot)
			if not historic or j==0:
				block(x,y-.357*floor_h,z+.216,w*.861,.213,.38,stone.lightened(.191))
		for j in [-1.,1.]:block(x+w*.455*j,base+h*.51,z+.137,.372,h*.981,.329,stone.lightened(.074))


func lantern(x:float,y:float,z:float,r:float,colour:Color=GOLD) -> void:
	tube(Vector3(x,y,z),Vector3(x,y+.62*r,z),r,colour,LAMP,10,r,.107)


func octagon(center:Vector3,r:float,h:float,tint:Color,k:int=STONE,tip:float=-1.) -> void:
	tube(center,center+Vector3.UP*h,r,tint,k,8,tip,.123)


func jewel(p:Vector3,r:float,col:Color,window:bool=false) -> void:
	var n:=9
	for j in n:
		var a:=PI*(j/float(n)-.5)
		var b:=PI*((j+1.)/n-.5)
		var c:=p+Vector3.UP*r*sin(a)
		var d:=p+Vector3.UP*r*sin(b)
		var strip:=j==4 and window
		tube(c,d,maxf(r*cos(a),.013),DARK_GLASS if strip else col,METAL,13,maxf(.013,r*cos(b)))
	if window:
		for j in 13:
			var theta:=TAU*j/13.
			if j%3==0:continue
			var light:=p+Vector3(sin(theta),.0,cos(theta))*r*.981
			box(light,Vector3(.059,.168*r,.042),GOLD,LAMP,.172)


func bell(x:float,z:float,y:float,r:float,tint:Color,bulb:bool=false) -> void:
	var rise:=r*(1.861 if bulb else 1.073)
	var radii:Array=[.832,1.,.988,.821,.594,.344,.216,.122,.041] if bulb else [1.,.982,.947,.891,.82,.676,.523,.326,.094]
	for i in range(radii.size()-1):
		var h:=y+rise*i/8.
		post(x,z,h,h+rise/8.,r*radii[i],tint,METAL,13,r*radii[i+1])
	post(x,z,y+rise,y+rise+r*.491,maxf(.099,r*.078),BRASS,METAL,6,.046)
	lantern(x,y+rise+r*.393,z,.126)


func eiffel() -> void:
	var k:=Color("6c5141")
	var h:Array=[.0,8.3,13.41,18.14,26.1,35.64,43.]
	var r:Array=[8.02,5.191,3.904,2.573,1.436,.934,.598]
	for j in range(6):
		for s in [-1.,1.]:
			for v in [-1.,1.]:
				var a:=Vector3(s*r[j],h[j],v*r[j])
				var b:=Vector3(s*r[j+1],h[j+1],v*r[j+1])
				var rb:=maxf(.124,.889-j*.146)
				bar(a,b,rb,k)
				var near:=a.lerp(Vector3(-a.x,a.y,a.z),.073)
				var far:=b.lerp(Vector3(-b.x,b.y,b.z),.073)
				bar(near,far,.086,BRONZE)
				if j==0:continue
				for l in 3:
					var u:=a.lerp(b,l/3.)
					var w:=a.lerp(b,(l+1.)/3.)
					bar(u,Vector3(-w.x,w.y,w.z),.127-j*.006,k)
					bar(u,Vector3(u.x,u.y,-u.z),.087,BRONZE)
		if j in [1,3,5]:
			var span:float=r[j]*2.+1.721
			block(.0,h[j],.0,span,.893,span,k,METAL)
			for p in 8:
				block(span*(p-3.5)/8.,h[j]+.061,.5*span+.04,.371,.221,.116,GOLD,LAMP,.126+p*.036)
	# The scalloped lower arch is open, with no dark backing card.
	var prior:=Vector3(-6.517,3.101,6.53)
	for i in 15:
		var x:=13.034*(i+1.)/15.-6.517
		var p:=Vector3(x,3.101+4.686*sqrt(maxf(.0,1.-x*x/42.471)),6.53)
		bar(prior,p,.283,k)
		if i<14:bar(p,Vector3(x,8.37,5.126),.109,k)
		prior=p
	block(.0,42.564,.0,2.954,1.151,2.947,k,METAL)
	post(.0,.0,42.876,46.962,.387,IRON,METAL,7,.09)
	post(.0,.0,46.956,47.318,.204,SIGNAL_RED,BEACON,7)


func shells() -> void:
	# Ribbed, double-curvature concrete shells span separate halls.
	block(.0,1.8,.0,41.,3.51,19.,BRONZE)
	for i in 7:
		block(.0,3.197-i*.43,9.12+i*.458,31.+i*1.261,.41,.991,STONEWORK)
	for side in range(2):
		for row in 4:
			var x:=(-13.386+row*7.68)+side*4.016
			var z:=4.216-side*8.923
			var h:float=[6.73,13.417,17.236,10.733][row]*(1.-.137*side)
			var tilt:=4.471 if row<2 else -4.26
			for j in 9:
				var v:=j/9.
				var w:=(j+1.)/9.
				for q in 8:
					var a:=q/8.
					var b:=(q+1.)/8.
					var color:=IVORY.lightened(.14+float(q%2)*.051)
					face(sail(x,z,h,tilt,a,v),sail(x,z,h,tilt,b,v),sail(x,z,h,tilt,b,w),sail(x,z,h,tilt,a,w),color,PAINT)
			for q in range(9):
				bar(sail(x,z,h,tilt,q/9.,.0),sail(x,z,h,tilt,(q+1.)/9.,.0),.118,WHITE)
			var point:=sail(x,z,h,tilt,.5,1.)
			var shoulder:=sail(x,z,h,tilt,.0,.0)
			var edge:=sail(x,z,h,tilt,1.,.0)
			var tip:=Vector3(point.x,3.58,point.z)
			if row in [0,3]:face(tip,point,shoulder,edge,GLASSY,METAL)


func sail(x:float,z:float,h:float,tilt:float,u:float,v:float) -> Vector3:
	var width:=8.937*(1.-v*.993)
	var curve:=sin(PI*u)
	var lift:=sin(v*1.277)*h
	return Vector3(x+tilt*v*v+width*(u-.5),3.577+lift+curve*h*.343*(1.-v),z+(1.-v)*curve*3.99-v*3.631)



func broadcast() -> void:
	var shaft:=Color("adaba0")
	var roof:=Color("42545e")
	var deck:=27.
	var mast:=43.
	var tower:=false
	var dish:=3.06
	match design:
		"pearl":
			var red:=Color("aa4259")
			for k in 3:
				var a:=TAU*k/3.
				var axis:=Vector3(cos(a),.0,sin(a))
				tube(axis*.947,axis*.947+Vector3.UP*30.,.451,shaft,METAL,8)
				bar(axis*7.13,axis*1.326+Vector3.UP*9.431,.911,shaft)
			for i in 5:jewel(Vector3(.0,15.2+i*1.97,.0),1.204,red)
			jewel(Vector3(.0,9.74,.0),4.49,red,true)
			jewel(Vector3(.0,28.436,.0),3.942,red,true)
			post(.0,.0,30.821,39.15,.873,shaft,METAL,9,.391)
			jewel(Vector3(.0,36.928,.0),1.474,red,true)
			post(.0,.0,38.476,43.,.226,shaft,METAL,7,.063)
			lantern(.0,43.,.0,.223,RED)
			return
		"cn":
			shaft=Color("c5bba9")
			deck=26.911
			mast=43.7
			dish=2.89
			for k in 3:
				var a:=TAU*k/3.
				bar(Vector3(2.52*cos(a),.0,2.52*sin(a)),Vector3(.57*cos(a),26.,.57*sin(a)),.814,shaft)
		"milad":
			deck=31.219
			mast=49.14
			dish=3.721
		"skytree":
			mast=48.
			deck=28.673
			shaft=Color("b3cbce")
			dish=2.807
			for n in 9:
				var a:=TAU*n/9.
				var p:=Vector3(cos(a),.0,sin(a))
				var q:=Vector3(cos(a+.698),.0,sin(a+.698))
				bar(p*2.1,p*.678+Vector3.UP*39.,.152,shaft)
				for k in range(7):
					bar(p*(2.1-k*.16)+Vector3.UP*4.97*k,q*(1.94-k*.16)+Vector3.UP*4.97*(k+1),.097,shaft)
			post(.0,.0,35.1,36.16,1.68,GLINT,METAL,12,2.257)
			post(.0,.0,36.16,36.96,2.257,IRON,METAL,12,1.461)
		"auckland":
			deck=25.31
			mast=43.
			shaft=GREY
			roof=VERDE
			dish=3.241
		"namsan":
			deck=23.191
			mast=42.614
			dish=2.911
			tower=true
			for k in 3:
				var a:=k*2.094
				bar(Vector3(2.331*cos(a),.0,2.331*sin(a)),Vector3(.951*cos(a),17.,.951*sin(a)),.971,shaft)
		"cairo":
			deck=27.
			mast=34.
			dish=3.676
			shaft=Color("c8a37d")
			for j in 12:
				for s in [-1.,1.]:
					var a:=j*TAU/12.
					var previous:=Vector3(cos(a)*2.772,.0,sin(a)*2.772)
					for k in 7:
						var r:=2.78-.568*sin(PI*(k+1.)/7.)
						var t:float=a+s*(k+1)*.536
						var p:=Vector3(cos(t)*r,3.784*(k+1),sin(t)*r)
						bar(previous,p,.21,shaft)
						previous=p
		"lotus":
			var base:=Vector3(.0,21.466,.0)
			post(.0,.0,.0,22.96,1.457,Color("499367"),METAL,9,.621)
			for i in 10:
				var a:=i*TAU/10.
				var dir:=Vector3(cos(a),.0,sin(a))
				var belly:=base+dir*2.114+Vector3.UP*4.11
				tube(base+dir*.611,belly,.641,Color("953860"),METAL,7,1.27)
				tube(belly,base+dir*2.461+Vector3.UP*8.84,1.27,Color("b63f6f"),METAL,7,.018)
			post(.0,.0,26.822,39.181,.527,IVORY,METAL,7,.176)
			lantern(.0,39.181,.0,.221,RED)
			return
		"hillbrow":
			deck=28.113
			dish=3.261
			mast=43.231
			tower=true
		"nairotower":
			post(.0,.0,.0,28.,5.103,Color("925a41"),STONE,17)
			for j in 11:
				post(.0,.0,j*2.46+1.,j*2.46+2.101,5.136,GLASSY,METAL,17)
			post(.0,.0,28.,29.87,4.927,STONEWORK,STONE,15,7.916)
			post(.0,.0,29.88,30.817,7.93,DARK_GLASS,METAL,15)
			post(.0,.0,30.83,31.522,8.17,IVORY,METAL,15)
			post(.0,.0,31.479,36.771,.163,GREY,METAL,6)
			return
	post(.0,.0,.0,deck-.86,1.689,shaft,STONE,12,.743)
	post(.0,.0,deck-3.13,deck-.31,1.061,shaft,METAL,12,dish)
	post(.0,.0,deck-.38,deck+.456,dish,roof,METAL,14)
	post(.0,.0,deck+.455,deck+.608,dish,WHITE,LAMP,14,dish,.113)
	post(.0,.0,deck+.61,deck+1.412,dish,roof,METAL,14,dish-.114)
	post(.0,.0,deck+1.421,deck+2.726,dish-.089,shaft,STONE,13,.851)
	if tower:
		for i in 3:
			post(.0,.0,deck+3.126+i*1.124,deck+3.432+i*1.124,dish*.69,roof,METAL,11)
	post(.0,.0,deck+2.196,lerpf(deck,mast,.621),.812,shaft,METAL,9,.424)
	post(.0,.0,lerpf(deck,mast,.621),lerpf(deck,mast,.687),.914,roof,METAL,11)
	for i in 6:
		var y:=lerpf(deck,mast,.687+.052*i)
		post(.0,.0,y,y+.053*(mast-deck),.281-.027*i,RED if tower and i%2 else shaft,METAL,6)
	lantern(.0,mast,.0,.234,RED)


func highrise() -> void:
	match design:
		"petronas":
			for s in [-1.,1.]:
				var x:float=s*5.058
				for j in 6:
					var y:=j*5.734
					var r:=3.947-j*.421
					post(x,.0,y,y+5.757,r,SEA_GLASS,METAL,11)
					for v in 4:
						var f:=y+1.387*v
						post(x,.0,f,f+.276,r+.161,STEEL,METAL,11)
						post(x,.0,f+.62,f+.734,r+.098,GLINT,LAMP,11,r+.116,.123+j*.044)
				post(x,.0,33.916,39.623,1.976,STEEL,METAL,9,.282)
				post(x,.0,39.621,46.441,.181,STEEL,METAL,6,.027)
				lantern(x,46.44,.0,.123,RED)
				bar(Vector3(.0,19.771,.0),Vector3(x,13.7,.0),.381,STEEL)
			block(.0,20.16,.0,7.896,1.143,.764,STEEL,METAL)
		"taipei":
			wing(.0,4.,.0,10.67,8.876,SEA_GLASS)
			for i in 8:
				var y:=8.712+3.991*i
				post(.0,.0,y,y+3.872,4.139,Color("357277"),METAL,4,5.617)
				post(.0,.0,y+3.862,y+4.139,5.793,VERDE,METAL,4,5.728)
				block(.0,y+3.778,5.617,.281,.231,.222,GLINT,LAMP,.227)
			post(.0,.0,40.617,42.957,2.13,STEEL,METAL,6)
			post(.0,.0,42.891,48.1,.211,STEEL,METAL,5,.053)
			lantern(.0,48.1,.0,.198,RED)
		"burj":
			for j in 14:
				var y:=j*2.814
				var r:=5.81-j*.361
				for p in range(3):
					var a:=TAU*p/3.+floorf(j/3.)*.479
					var x:=cos(a)*r*.629
					var z:=sin(a)*r*.629
					post(x,z,y,y+2.825,r*.535,SEA_GLASS if j%3 else STEEL,METAL,7)
					post(x,z,y+2.442,y+2.693,r*.547,STEEL,METAL,7)
				post(.0,.0,y,y+2.828,r*.621,STEEL,METAL,8)
			post(.0,.0,38.74,43.654,.914,STEEL,METAL,8,.341)
			post(.0,.0,43.651,48.33,.161,STEEL,METAL,6,.03)
		"flame":
			for j in 3:
				var x:=10.31*(j-1)
				var h:float=[26.,37.,31.][j]
				for i in 17:
					var t:=i/17.
					var u:=(i+1.)/17.
					var p:=Vector3(x+6.843*t*t,h*t,j*3.)
					var q:=Vector3(x+6.843*u*u,h*u,j*3.)
					tube(p,q,5.973*sqrt(1.-t*t),SEA_GLASS if i%3 else STEEL,METAL,9,maxf(.129,5.973*sqrt(1.-u*u)))
		"shard":
			for j in 4:
				var p:=Vector3(2.781,.0,.0)
				var angle:=j*PI*.5+.31
				var dir:=Vector3(cos(angle),.0,sin(angle))
				var side:=dir.cross(Vector3.UP)
				var top:=Vector3(dir*.835)+Vector3.UP*(41.+j*1.3)
				var tint:=dye(Color("53788a"),.281)
				face(dir*6.-side*6.,dir*6.+side*6.,top+side*.83,top-side*.821,tint,METAL)
				bar(dir*6.-side*6.,top-side*.821,.184,STEEL)
		"kingdom":
			wing(.0,4.791,.0,12.486,18.762,SEA_GLASS)
			for s in [-1.,1.]:
				var a:=Vector3(.0,17.762,3.921)
				for j in 12:
					var u:=(j+1.)/12.
					var p:=Vector3(s*4.926*sqrt(u),17.762+23.*u,3.921)
					var b:=Vector3(s*6.32,a.y,3.921)
					var c:=Vector3(s*6.32,p.y,3.921)
					face(a,p,c,b,SEA_GLASS,METAL)
					bar(a,p,.343,STEEL)
					a=p
			block(.0,40.821,2.594,12.851,1.021,3.39,STEEL,METAL)
			front(.0,40.709,4.3,10.26,.438,GLINT,LAMP,.126)
		"minato":
			wing(.0,3.93,.0,11.913,29.342,STEEL)
			for s in [-1.,1.]:
				bar(Vector3(6.*s,.0,4.),Vector3(4.913*s,31.419,4.),1.043,STEEL)
			block(.0,30.431,.564,9.941,2.114,7.57,IRON,METAL)
			wheel(Vector3(14.727,9.827,.0),7.442)
		"twins":
			for s in [-1.,1.]:
				wing(5.631*s,3.64,.0,8.441,33.823,Color("5d7780"))
				post(5.631*s,.0,33.9,37.3,.121,TRIM_STEEL,METAL,6)
				for k in 15:block(s*5.631,1.991+2.14*k,3.79,8.23,.116,.24,STEEL)
		_:
			var empire:=design=="empire"
			var salvo:=design=="salvo"
			var tint:=Color("beaa83") if salvo else Color("cebfaa")
			var step:=5.47 if empire else 4.241
			var width:=18.467
			wing(.0,7.363,.0,width,step*1.965,tint)
			for i in 5:
				var w:=12.866-1.332*i
				var y:=step*(1.867+i)
				wing(.0,w*.47,y,w,step+.213,tint,true,w*.91)
				for j in range(-2,3):
					block(j*w*.198,y+step*.5,w*.481,.217,step+.133,.241,tint)
			if salvo:
				bell(.0,.0,step*6.892,3.219,IRON)
				for k in 4:
					block(3.36*cos(k*PI*.5),31.78,3.36*sin(k*PI*.5),1.64,4.3,1.719,tint)
			elif empire:
				wing(.0,1.635,36.1,3.78,4.49,IVORY)
				post(.0,.0,40.,44.33,.827,STEEL,METAL,7,.463)
				post(.0,.0,44.319,48.03,.117,STEEL,METAL,6)
			else:
				post(.0,.0,28.917,42.,4.111,COPPER,METAL,4,.219)
				for s in [-1.,1.]:
					post(3.14*s,.0,27.96,33.48,.968,tint,STONE,5,.073)


const TRIM_STEEL:=Color("7a8185")
func wheel(p:Vector3,r:float) -> void:
	var prev:=p+Vector3.RIGHT*r
	for i in 28:
		var a:=(i+1.)*TAU/28.
		var q:=p+Vector3(cos(a),sin(a),.0)*r
		bar(prev,q,.136,IVORY)
		bar(p,q,.077,STEEL)
		box(q,Vector3(.74,.891,.886),RED if i%2==0 else GOLD,LAMP,.217)
		prev=q
	for s in [-1.,1.]:bar(p,p+Vector3(2.131*s,-p.y,.0),.311,STEEL)



func dial(x:float,y:float,z:float,r:float) -> void:
	var center:=Vector3(x,y,z)
	tube(center,center+Vector3.BACK*.193,r,IRON,METAL,19)
	tube(center+Vector3.BACK*.194,center+Vector3.BACK*.229,r*.869,GOLD,LAMP,19,-1.,.163)
	for i in 12:
		var a:=TAU*i/12.
		var d:=Vector3(cos(a),sin(a),.0)
		var p:=center+Vector3.BACK*.24
		bar(p+.78*r*d,p+.616*r*d,.161,IRON)
	var pivot:=center+Vector3.BACK*.27
	bar(pivot,pivot+Vector3(.22,.59,.0)*r,.167,IRON)
	bar(pivot,pivot+Vector3(-.469,.127,.0)*r,.177,IRON)


func spire(kind:String,x:float=.0,z:float=.0,h:float=26.141,w:float=6.263,col:Color=SAND) -> void:
	if kind=="reykjavik":
		for i in range(-8,9):
			var u:=absf(i)/8.
			var rise:=7.421+21.*pow(1.-u,2.21)
			post(i*1.16,z,.0,rise,.643,Color("c1bbb1"),STONE,6,.63)
			post(i*1.16,z,rise,rise+2.2,.643,Color("c1bbb1"),STONE,6,.084)
		wing(x,z+1.961,.0,4.221,25.983,IVORY)
		for j in [-1.,1.]:
			front(x+.678*j,21.18,z+1.981,.777,5.119,SHALE)
		dial(x,25.189,z+1.97,1.13)
		bar(Vector3(x,29.916,z),Vector3(x,34.452,z),.178,IVORY)
		block(x,33.068,z,1.763,.184,.117,IVORY)
		return
	if kind=="needle":
		post(x,z,.0,h*.903,w*.228,IVORY,STONE,11,w*.173)
		for i in [1,2,3]:
			var y:float=h*(.469+i*.119)
			post(x,z,y,y+.614,w*.312,col,STONE,10,w*.371)
			post(x,z,y+.611,y+.849,w*.373,WHITE,LAMP,10,w*.373,.129)
		post(x,z,h*.83,h*1.327,w*.204,SHALE,METAL,9,.061)
		return
	var ornate:=kind=="westminster"
	if ornate:
		w=7.126
		h=31.781
		col=Color("bba37c")
	if kind=="campanile":
		w=5.216
		col=Color("af6241")
	if kind=="casablanca":
		w=6.61
		h=32.381
		col=Color("d4c2a7")
	var roof:=COPPER if kind in ["westminster","copper","campanile","casablanca"] else SHALE
	var face_z:=z+w*.5
	wing(x,face_z,.0,w,h,col,false,w)
	for s in [-1.,1.]:
		block(x+w*.424*s,h*.5,face_z+.117,.423,h,.343,col.lightened(.169))
		block(x+w*.343*s,h*.449,face_z+.162,.112,h*.879,.371,BRONZE)
		if ornate or kind=="spire":
			post(x+w*.451*s,face_z-.047,h-.331,h+2.827,.441,col,STONE,4,.03)
	for j in range(6 if ornate else 3):
		var wj:float=w/(8.711 if ornate else 6.31)
		var xj:float=x+(j-(2.5 if ornate else 1.))*(wj if ornate else wj*1.46)
		front(xj,h*.441,face_z+.141,wj*.61,h*.59,DARK_GLASS,CITY,2.04)
	for y in [.15,.34,.631,.721,.781,.966]:
		block(x,h*y,z,w+.317,.29,w+.437,col.lightened(.151))
	if kind in ["clock","westminster"]:
		dial(x,h-w*.533,face_z+.141,w*.417)
	else:
		for j in range(-1,2):
			var xx:=x+j*w*.228
			front(xx,h*.868,face_z+.114,w*.133,h*.123,DARK)
			arch(xx,h*.924,face_z+.124,w*.067,.626,col,DARK,STONE)
	if kind=="casablanca":
		front(x,h*.707,face_z+.157,w*.751,.629,COPPER,31)
		post(x,z,h,h+2.336,w*.519,COPPER,STONE,4,w*.236)
		wing(x,z+1.194,h+2.,2.401,2.337,col,false,2.465)
		post(x,z,h+4.31,h+5.89,1.817,COPPER,STONE,4,.037)
		return
	if kind in ["spire","campanile"]:
		post(x,z,h,h+11.21,w*.704,roof,METAL,4,.097)
	elif kind=="copper":
		post(x,z,h,h+4.81,w*.511,COPPER,METAL,7,w*.251)
		jewel(Vector3(x,h+5.86,z),1.818,COPPER)
		post(x,z,h+7.,h+13.49,w*.214,COPPER,METAL,7,.041)
	else:
		post(x,z,h,h+4.269,w*.711,roof,METAL,4,w*.374)
		post(x,z,h+4.226,h+5.627,w*.39,col,STONE,5)
		post(x,z,h+5.612,h+11.268,w*.418,roof,METAL,4,.084)
	lantern(x,h+11.5,z,.138,WHITE)


func stone_hall() -> void:
	var station:=design=="station"
	var manor:=design=="parliament"
	var stone:=Color("b6aa93")
	wing(.0,4.317,.0,31.,11.46,stone)
	wing(.0,5.33,8.,15.471,7.431,stone)
	if station:
		wing(.0,5.847,.0,14.521,16.821,stone)
		arch(.0,14.737,5.908,5.812,4.831,BRONZE,GLASSY,GLASS,.086,.454,true)
		front(.0,10.3,5.927,11.616,8.964,GLASSY,CITY,5.621)
		bell(.0,.0,16.121,6.827,COPPER)
		for s in [-1.,1.]:
			spire("clock",12.22*s,.0,14.144,3.417,stone)
		return
	if manor:
		post(.0,.0,13.738,19.243,7.787,stone,STONE,14)
		bell(.0,.0,19.214,7.956,Color("974632"))
		post(.0,.0,27.697,31.272,.543,GILT,METAL,9,.051)
	if design=="duomo":
		for i in range(-6,7):
			var y:=23.468-absf(i)*1.767
			wing(i*2.14,5.021,.0,2.23,y,IVORY)
			post(i*2.131,4.872,y-.943,y+real(3.,5.),.798,IVORY,STONE,5,.117)
		post(.0,1.311,22.331,33.574,2.329,IVORY,STONE,8,.269)
		jewel(Vector3(.0,33.47,1.311),.47,GILT)
		return
	var height:=17.971 if manor else 24.627
	for s in [-1.,1.]:
		var x:float=s*(9.54 if manor else 5.19)
		var tint:=Color("a59a82") if design!="monastery" else Color("c89657")
		spire("spire" if design!="monastery" else "campanile",x,3.021,height,4.074,tint)
		for i in 4:
			var t:float=x+s*i*2.87
			bar(Vector3(t,11.,4.412),Vector3(t,16.023-i*.913,4.412),.243,IVORY)
		if design=="gothic":
			for side in [-1.,1.]:
				post(x+side*1.759,4.482,height-1.14,height+5.961,.517,stone,STONE,4,.044)
	if not manor:
		face(Vector3(-5.921,14.321,5.437),Vector3(.0,22.673,5.437),Vector3(5.921,14.321,5.437),Vector3(-5.927,14.321,5.437),stone)
		arch(.0,13.843,5.471,2.72,4.34,SAND,DARK_GLASS,GLASS,.174,.27,true)
		front(.0,10.96,5.47,5.448,6.163,GLASSY,GLASS,.129)


func court() -> void:
	if design=="dome" and info.region=="irq":
		shrine()
		return
	if design=="istanbul":
		terraces()
		return
	var blue:=design=="bluedome"
	var oxide:=design=="mosque"
	var height:=11.741
	var stone:=Color("c7a071") if not oxide else Color("a47247")
	wing(.0,5.,.0,26.148,height,stone)
	post(.0,.0,height,height+3.545,6.992,stone,STONE,14)
	var tint:=COPPER if not blue else Color("1c8ba1")
	bell(.0,.0,height+3.493,7.923,tint,blue)
	if design=="dome":
		for s in [-1.,1.]:bell(s*9.613,1.031,11.793,2.176,GILT,true)
	else:
		for s in [-1.,1.]:
			spire("needle",s*12.719,.931,25.2 if not oxide else 19.47,5.336 if blue else 4.673,stone)
		if blue:
			block(.0,11.727,5.379,12.77,19.643,1.246,CERULEAN,31)
			arch(.0,13.761,6.061,4.216,5.196,WHITE,DARK,STONE,.266,.222)
			front(.0,8.351,6.044,8.419,10.831,DARK)
		else:
			for i in range(-3,4):
				arch(i*3.167,6.261,5.128,1.031,2.017,IVORY,DARK,STONE,.213,.163)


func cupola() -> void:
	if design=="helsinki":
		for j in 8:
			block(.0,.271+j*.279,4.931-.468*j,26.917-j*.119,.371,12.612-j*.238,ASH.lightened(.219))
		wing(.0,4.679,2.341,17.36,9.19,IVORY,false)
		for s in [-1.,1.]:
			var q:float=s*8.902
			block(q,5.472,-1.121,6.238,7.521,11.621,IVORY)
			block(q,9.481,-1.131,6.526,.791,12.112,CHALK)
			post(q,.0,9.771,11.312,2.861,IVORY,STONE,12)
			bell(q,.0,11.261,2.857,COPPER)
			for z in [-3.261,2.319]:
				post(q,z,9.76,12.313,.817,IVORY,STONE,8)
				bell(q,z,12.291,.876,COPPER)
			for j in 3:
				front(q-1.781+j*1.781,5.832,4.743,.821,3.881,GLASSY,GLASS,.612)
		block(.0,6.811,5.03,10.392,8.219,2.631,IVORY)
		front(.0,5.716,6.371,3.623,6.59,DARK_GLASS,GLASS,.661)
		for i in 6:
			var xx:=i*1.853-4.631
			post(xx,7.821,2.326,10.481,.447,WHITE,STONE,8,.319)
			post(xx,7.821,10.251,10.544,.58,WHITE,STONE,8)
		block(.0,10.821,5.138,10.941,.714,6.792,IVORY)
		face(Vector3(-5.719,11.046,8.61),Vector3(5.719,11.046,8.61),Vector3(.01,13.227,8.61),Vector3(-.01,13.227,8.61),IVORY)
		for s in [-1.,1.]:
			bar(Vector3(5.79*s,11.034,8.67),Vector3(.0,13.317,8.67),.296,WHITE)
		post(.0,.0,11.211,16.477,4.531,IVORY,STONE,16)
		post(.0,.0,16.176,16.781,4.789,CHALK,STONE,16)
		for j in 11:
			var p:=Vector3(cos(j*TAU/11.),.0,sin(j*TAU/11.))*4.462
			box(p+Vector3.UP*14.013,Vector3(.774,2.638,.774),GLASSY,GLASS,.526)
		bell(.0,.0,16.677,4.987,COPPER)
		return
	var onion:=design=="onion"
	var orthodox:=design=="orthodox"
	var col:=Color("994e37") if onion else IVORY
	var tint:=GILT if orthodox else (COPPER if design!="capitol" else Color("bebdaf"))
	wing(.0,5.921,.0,27.234,13.817,col)
	var rise:=18.337
	var radius:=6.447
	if onion or orthodox:
		for i in range(6):
			var x:=cos(i*PI/3.)*7.44
			var z:=sin(i*PI/3.)*6.936
			var y:=17.384+1.61*sin(i*2.094)
			var roof:Color=GILT if orthodox else [Color("416e45"),Color("ac4527"),Color("468187")][i%3]
			post(x,z,9.5,y,2.735,col,STONE,8,2.322)
			post(x,z,y-.788,y,2.631,IVORY,STONE,8)
			bell(x,z,y,2.903,roof,true)
		rise=24.128
		radius=3.596
		tint=GILT
	elif design=="ringdome":
		for s in [-1.,1.]:
			wing(10.126*s,4.617,13.397,4.284,3.257,col)
			post(s*10.126,1.523,16.467,20.327,3.44,VERDE,METAL,4,.416)
	else:rise=21.168
	post(.0,.0,13.617,rise,radius,col,STONE,16,radius*.944)
	for i in 13:
		var x:=cos(i*TAU/13.)*radius*.97
		var z:=sin(i*TAU/13.)*radius*.97
		post(x,z,14.,rise,.217,col.lightened(.251),STONE,6)
	post(.0,.0,rise-.61,rise+.013,radius*1.061,col,STONE,16)
	bell(.0,.0,rise,radius,tint,onion or orthodox)
	for i in range(-4,5):post(i*1.561,6.661,.0,13.877,.327,col,STONE,6)



func temple() -> void:
	if design=="bastion" and info.region=="sur":
		# Low brick rampart and the white-painted gables above it.
		var rust:=Color("89412a")
		for i in range(-2,3):
			var x:=i*7.788
			wing(x,7.617,.0,7.861,4.392,rust,false,16.971)
			if i%2==0:
				post(x,5.141,.0,4.896,5.074,rust,STONE,5,4.436)
				post(x,5.141,4.537,5.152,4.647,CLAY,STONE,5)
				front(x,3.883,9.32,1.115,.664,DARK)
			else:
				wing(x,4.722,4.26,7.461,6.832,IVORY)
				for side in [-1.,1.]:
					var eave:float=x+4.136*side
					face(Vector3(eave,11.012,5.28),Vector3(x,14.136,5.28),Vector3(x,14.136,-4.11),Vector3(eave,11.012,-4.11),OXIDE,EAVE)
				face(Vector3(x-3.651,10.914,4.91),Vector3(x+3.651,10.914,4.91),Vector3(x+.02,14.12,4.91),Vector3(x-.02,14.12,4.91),IVORY)
				front(x,12.114,4.937,1.48,1.32,SHALE)
		post(.0,3.021,4.114,16.471,.139,IVORY,METAL,6)
		return
	if historic and info.region=="grc":
		# Cylindrical White Tower above Salonika's seaward path.
		post(.0,.0,.0,2.34,10.26,ASH,STONE,23,9.32)
		post(.0,.0,2.33,21.74,7.54,IVORY,STONE,24,6.91)
		for y in [2.91,13.38,20.81]:
			post(.0,.0,y,y+.478,7.636,STONEWORK,STONE,24)
		post(.0,.0,21.73,25.18,4.73,IVORY,STONE,18)
		for i in 21:
			var t:=i*TAU/21.
			var radial:=Vector3(cos(t),.0,sin(t))
			box(radial*6.647+Vector3.UP*22.29,Vector3(.956,1.195,.98),IVORY)
			box(radial*4.62+Vector3.UP*25.53,Vector3(.731,.798,.75),STONEWORK)
			if i%2==0:
				for j in 4:
					box(radial*(7.557-.155*j)+Vector3.UP*(4.714+4.351*j),Vector3(.576,1.867,.769),DARK)
		for s in [-1.,1.]:
			wing(s*13.19,-.5,.0,11.01,4.48,IVORY)
		return
	var fortress:=design in ["castle","ridgefort","bastion","palace"]
	if fortress:
		var col:=SAND if design!="palace" else CHALK
		var roof:=CLAY if design=="castle" else COPPER
		var base:=12.311 if design=="bastion" else 15.27
		var high:=21.476 if design=="ridgefort" else 16.41
		if design=="ridgefort":
			outcrop(14.438,29.88,Color("87533d"),true)
			base+=5.71
		if design=="castle":
			base=17.921
			high=23.116
			col=IVORY
		if design=="palace":
			base=18.683
			high=21.44
		wing(.0,4.591,.0,27.331,base,col)
		if design=="palace":
			wing(.0,4.31,base,13.114,5.884,col)
			post(.0,.0,base+5.841,base+10.177,9.817,roof,METAL,4,.292)
			lantern(.0,base+10.34,.0,.249)
		else:
			for i in 14:
				block(i*1.928-13.,base+.692,4.192,.956,1.674,.972,col)
		for s in [-1.,1.]:
			var x:float=s*11.491
			var torus:=design in ["bastion","ridgefort"]
			if torus:
				post(x,3.,.02,high,4.641,col,STONE,9,3.196)
				post(x,3.,high-.627,high,3.61,BRONZE,STONE,9)
				for i in range(7):
					block(x+2.731*cos(TAU*i/7.),high+.587,3.+2.731*sin(TAU*i/7.),.968,1.397,1.136,col)
			else:
				wing(x,6.39,.0,5.1,high,col)
				post(x,3.211,high,high+6.147,4.31,roof,METAL,4,.412)
				post(x,3.211,high+5.879,high+8.922,.121,GILT,METAL,6,.041)
		return
	var col:=Color("cbc3a8")
	if design=="acropolis":
		outcrop(15.826,31.12,Color("93836f"),false)
		block(.0,15.513,.0,28.,1.81,13.,col)
		for i in 12:
			var x:=2.012*(i-5.5)
			post(x,5.491,15.957,22.987,.438,col,STONE,7,.362)
			block(x,22.675,5.49,1.24,.561,1.36,col)
			if i%3==0:post(x,-3.,16.,22.93,.461,col,STONE,6)
		block(.0,23.56,.432,26.171,1.467,12.491,col)
		face(Vector3(-13.,24.141,6.826),Vector3(.0,27.186,6.826),Vector3(13.,24.141,6.826),Vector3(-13.,24.141,6.826),col)
		return
	var gold:=design=="goldgate"
	var port:=design=="gateway"
	if gold:col=GILT
	if port:col=Color("bf9061")
	for s in [-1.,1.]:
		var x:float=7.413*s
		wing(x,4.437,.0,5.321,19.224,col,false)
		if port or gold:
			post(x,.0,18.,23.28,2.476,col,STONE,9)
			bell(x,.0,23.,2.19,GILT if gold else col)
		for j in 3:
			block(x,4.14+j*3.801,4.536,5.613,.47,.481,col.lightened(.21))
	wing(.0,4.32,18.944,21.118,3.416,col,false)
	for n in 15:
		var a:=PI*n/15.
		var b:=PI*(n+1)/15.
		var p:=Vector3(4.641*cos(a),11.99+6.93*sin(a),4.487)
		var q:=Vector3(4.641*cos(b),11.99+6.93*sin(b),4.487)
		face(p,q,Vector3(q.x,19.,q.z),Vector3(p.x,19.,p.z),col)
		bar(p,q,.241,col.darkened(.11))
	if gold:sanctuary_roof(.0,22.11,4.766,1.613,GILT)


func sanctuary() -> void:
	if design=="pagoda":
		var roof:=Color("a44021") if info.region in ["npl","btn"] else SHALE
		wing(.0,6.417,.0,12.819,8.437,OXIDE)
		for i in 5:
			var r:=8.411-i*.923
			var h:=8.464+i*4.821
			var w:=r*1.119
			wing(.0,w*.5,h-.119,w,3.246,OXIDE,true,w)
			sanctuary_roof(.0,h+2.934,r,2.216,roof)
		post(.0,.0,31.918,40.413,.211,BRASS,METAL,6)
		for i in range(8):post(.0,.0,33.41+.743*i,33.63+.743*i,.923-.083*i,GILT,METAL,7)
		return
	var tint:=GILT if design=="stupa" else IVORY
	var y:=4.14
	for i in range(5):
		post(.0,.0,y-5.11,y+1.267,14.-i*1.57,tint,STONE,10,13.96-i*1.57)
		y+=1.281
	if design=="stupa":
		bell(.0,.0,y,7.273,GILT)
		post(.0,.0,y+7.126,y+23.916,3.989,GILT,METAL,13,.061)
		for k in 11:
			post(.0,.0,y+7.156+k*1.267,y+7.481+k*1.267,4.661-.341*k,GILT,METAL,13)
	else:
		for i in range(13):
			var r:=5.77-.378*i
			var h:=y+i*1.663
			post(.0,.0,h,h+1.641,r,tint,STONE,9,r-.272)
			post(.0,.0,h+.135,h+.493,r+.763,CLAY if i%2 else GILT,METAL,9,r+.674)
		post(.0,.0,31.241,34.96,1.376,GILT,METAL,7,.081)
	for s in [-1.,1.]:
		post(s*12.,.0,.0,11.921,2.49,IVORY,STONE,8,1.311)
		post(s*12.,.0,12.,18.945,2.021,tint,METAL,9,.043)


func sanctuary_roof(x:float,y:float,r:float,h:float,tint:Color) -> void:
	for i in 4:
		var u:=Vector3(cos(i*PI*.5),.0,sin(i*PI*.5))
		var v:=u.cross(Vector3.UP)
		var middle:=Vector3(x,y,.0)
		var peak:=middle+Vector3.UP*h
		for n in 12:
			var a:=n/6.-1.
			var b:=(n+1.)/6.-1.
			var p:=middle+u*r+v*r*a+Vector3.UP*h*.437*pow(absf(a),3.)
			var q:=middle+u*r+v*r*b+Vector3.UP*h*.437*pow(absf(b),3.)
			face(p,q,peak,p,tint,EAVE)
			bar(p,q,.123,GILT)


func crossing() -> void:
	var span:float=preload("res://src/map/city/DistrictPlan.gd").waterfront_extent(info.layout,info.plan)-3.621
	var h:=6.18
	var y:=h+.58
	var x0:float=-5.131
	at(Vector3(x0-span*.5,.0,-42.181))
	if design=="erasmus":
		h=6.821
		y=h+.61
	block(.0,h,.0,span+.941,.873,4.397,IRON,METAL)
	block(.0,h-.381,2.17,span+.96,.166,.418,CHALK)
	# The deck continues over the esplanade towards the inland road.
	# A retaining wall and pier sit beyond the shoulder on both sides.
	var extension:float=21.61
	var start:float=span*.5
	block(start+.5*extension,h,.0,extension+.09,.871,4.382,IRON,METAL)
	block(start+.5*extension,h-.381,2.17,extension+.071,.154,.419,CHALK)
	for z in [-2.119,2.119]:
		block(start+extension*.5,y+.973,z,extension+.084,.121,.119,STEEL)
		for j in 9:
			block(start+extension*(j+.5)/9.,y+.409,z,.113,1.158,.128,STEEL)
		for k in 3:
			var x:=start+k*6.881
			post(x,z,y-.23,y+3.141,.068,STEEL,METAL,5)
			lantern(x,y+3.082,z,.261)
	var pier:float=start+float(info.plan[0])+6.983
	block(pier,h*.477,.0,.921,h*.931,4.111,STONEWORK)
	for j in [-1.,1.]:
		bar(Vector3(pier,h-2.392,.0),Vector3(pier+j*3.091,h-.411,.0),.618,STONEWORK)
	block(-start,-.631,.0,4.786,1.977,7.331,STONEWORK)
	for s in [-1.,1.]:
		var edge:=span*.481
		var x:float=s*edge
		block(x,2.161,.0,2.364,h+.763,5.236,STONEWORK)
		bar(Vector3(.0,y+.972,s*2.1),Vector3(x,y+.972,s*2.1),.127,STEEL)
		if design not in ["erasmus","lagos"] and span>40.:
			post(x*.538,.0,-1.426,h,.943,STONEWORK,STONE,8,1.056)
	for i in range(27):
		var x:=span*(i/26.-.5)
		block(x,y+.523,2.131,.099,1.046,.116,STEEL)
		if i%4==0:
			post(x,1.976,y,y+3.121,.083,IRON,METAL,5)
			lantern(x,y+3.12,1.976,.211)
	if design in ["porto","bridge"]:
		for side in [-1.,1.]:
			var z:float=side*1.727
			var prior:=Vector3(-span*.493,.017,z)
			for i in range(31):
				var a:=PI*(i+1.)/31.
				var q:=Vector3(-cos(a)*span*.493,sin(a)*(h-.141),z)
				bar(prior,q,.37,STEEL)
				if i%2==1:bar(q,Vector3(q.x,h,z),.146,STEEL)
				if design=="porto":bar(q,Vector3(q.x,13.43,z),.166,IRON)
				prior=q
		if design=="porto":
			block(.0,13.246,.0,span*1.016,.728,3.823,STEEL)
			for j in 18:
				var x:=span*((j+.5)/18.-.5)
				bar(Vector3(x-span/36.,6.,1.792),Vector3(x+span/36.,13.,1.79),.216,IRON)
	elif design=="erasmus" or design=="lagos":
		var lagos:=design=="lagos"
		var high:=Vector3(-span*.178,31.31 if lagos else 24.72,.0)
		for s in [-1.,1.]:
			var foot:=Vector3(-span*.349,-1.608,3.121*s)
			bar(foot,high,1.49,CHALK)
		for j in 19:
			var x:=span*(.437-j*.031)
			var base:=high.lerp(Vector3(-span*.349,-1.608,.0),.017*j)
			bar(base,Vector3(x,y,.0),.114,WHITE)
	else:
		var truss:=design=="howrah"
		for side in [-1.,1.]:
			var z:float=1.846*side
			var previous:=Vector3(-span*.5,h+1.,z)
			for j in range(21):
				var u:=(j+1.)/21.
				var lift:=1.+(7.051 if truss else 2.447)*(1.-absf(2.*absf(2.*u-1.)-1.))
				var q:=Vector3(span*(u-.5),h+lift,z)
				bar(previous,q,.241,IRON)
				bar(q,Vector3(previous.x,h,z),.179,STEEL)
				bar(q,Vector3(q.x,h,z),.134,STEEL)
				previous=q


func viaduct() -> void:
	at(Vector3(.0,.0,-56.216))
	block(.0,8.186,.0,73.,1.317,3.427,SHALE,METAL)
	for i in range(-2,2):
		var x:=14.65*(i+.5)
		block(x,3.716,.0,1.117,7.531,1.227,STONEWORK)
		for s in [-1.,1.]:
			bar(Vector3(x,4.216,.0),Vector3(x+2.618*s,7.812,.0),.421,SHALE)
	for k in 23:
		var x:=(k-11)*2.234
		block(x,9.51,1.511,.141,1.616,.181,SHALE)
		if k%3==0:block(x,10.387,1.511,.427,.137,.236,GOLD,LAMP,.127)
	block(.0,10.347,1.511,52.938,.119,.133,SHALE)



func engineering() -> void:
	if design=="watertower":
		for i in 8:
			var theta:=TAU*i/8.
			var a:=Vector3(cos(theta)*5.,.0,sin(theta)*5.)
			var b:=Vector3(cos(theta+.7854)*5.,.0,sin(theta+.7854)*5.)
			bar(a,a+Vector3.UP*21.,.468,IRON)
			for k in range(4):
				bar(a+Vector3.UP*k*4.911,b+Vector3.UP*(k+1)*4.911,.193,IRON)
		post(.0,.0,18.81,21.3,2.081,IRON,METAL,13,6.181)
		post(.0,.0,21.3,26.126,6.181,Color("895537"),30,13)
		for k in range(3):post(.0,.0,21.317+k*2.27,21.617+k*2.27,6.247,IRON,METAL,13)
		post(.0,.0,26.117,28.871,6.393,IRON,METAL,13,.483)
		return
	if design=="gondola":
		for s in [-1.,1.]:
			var start:=Vector3(-12.,19.,-47.+s*.684)
			var end:=Vector3(12.,22.,-47.+s*.684)
			wire(start,end,1.746,.111,IRON)
			bar(start,Vector3(-13.5,.0,start.z),.277,IRON)
			bar(end,Vector3(13.5,.0,end.z),.277,IRON)
			var x:float=3.471*s
			var y:float=15.673+s*.413
			post(x,start.z,y,y+3.167,.113,IRON,METAL,5)
			block(x,y,start.z,2.113,1.963,1.274,SIGNAL_RED if s<.0 else GILT)
			block(x,y+.171,start.z,2.124,1.136,1.336,DARK_GLASS,METAL)
			front(x,y+.269,start.z+.689,1.731,.614,GOLD,LAMP,.154)
		return
	if design=="switchyard":
		viaduct()
		for s in [-1.,1.]:
			var x:float=8.917*s
			post(x,.0,.0,17.127,.387,IRON,METAL,8)
			block(x,17.261,.0,3.836,.419,.674,IRON)
			for i in 4:
				var cx:float=x+(i-1.5)*.873
				lantern(cx,17.641,.0,.318,RED if i==1 else GOLD)
			wing(x*2.,1.241,.0,9.216,21.,SAND)
			post(x*2.,-1.131,20.,24.,1.713,STEEL,METAL,7)
		return
	var tone:=IRON if historic else Color("ba532c")
	for j in 3:
		var x:float=(j-1)*13.
		var h:=18.738+j*2.941
		var z:=j*3.823
		var tip:=Vector3(x,h,z)
		for s in [-1.,1.]:
			var foot:=Vector3(x+s*4.397,.0,z)
			bar(foot,tip,.614,tone)
			for i in range(7):
				var a:=foot.lerp(tip,i/7.)
				var b:=foot.lerp(tip,(i+1.)/7.)
				bar(a,Vector3(x*2.-b.x,b.y,b.z),.162,IRON)
		block(x,h,z,2.461,1.983,2.471,tone)
		if design=="cranes":
			var nose:=tip+Vector3(-11.,8.766,.0)
			var back:=tip+Vector3(4.167,-3.372,.0)
			var peak:=tip+Vector3(.0,6.421,.0)
			bar(back,nose,.48,tone)
			bar(tip,peak,.326,tone)
			bar(back,peak,.167,IRON)
			bar(peak,nose,.171,IRON)
			bar(nose,nose+Vector3.DOWN*10.716,.137,DARK)
			box(back,Vector3(2.191,2.743,2.416),IRON)
			box(tip-Vector3.RIGHT*1.341,Vector3(2.91,1.174,2.893),DARK_GLASS,METAL)
		lantern(x,h+1.231,z,.261,RED)


func monolith() -> void:
	if info.region=="prk":
		# Three inclined wings over a stepped podium. Keep the torch
		# sculpture on the working pier as its own silhouette.
		var blue:=Color("355569")
		block(.0,1.191,.0,34.63,2.441,15.727,STONEWORK)
		for j in 3:
			var a:=TAU*j/3.+.513
			var axis:=Vector3(cos(a),.0,sin(a))
			var side:=Vector3(-axis.z,.0,axis.x)
			for s in [-1.,1.]:
				var seat:Vector3=side*s*2.233
				var low:=axis*14.371+seat+Vector3.UP*2.371
				var cap:=axis*2.141+seat*.771+Vector3.UP*31.819
				face(seat+Vector3.UP*2.371,low,cap,seat*.771+Vector3.UP*31.819,GLASSY,GLASS,.914)
				bar(low,cap,.349,IVORY)
			for i in range(34):
				var u:=float(i)/34.
				var h:=2.371+29.448*u
				var p:=Vector3.UP*h+axis*(14.371-12.23*u)
				var edge:=side*(2.179-.456*u)
				bar(p+edge,p-edge,.774,blue if i%3 else SLATE)
				for s in [-1.,1.]:
					var rim:Vector3=s*edge*1.031
					bar(rim+Vector3.UP*h,rim+p,.091,IVORY)
		post(.0,.0,29.128,33.766,3.017,SLATE,STONE,10,2.771)
		for h in [29.937,31.16,32.33,33.614]:post(.0,.0,h,h+.184,3.024,IVORY,STONE,10)
		post(.0,.0,33.748,35.894,2.533,blue,METAL,8,.184)
		return
	if design=="windtower":
		wing(.0,4.826,.0,17.617,11.183,SAND)
		for s in [-1.,1.]:
			var x:float=5.12*s
			wing(x,3.,8.,5.92,16.,SAND,false)
			front(x,19.27,3.022,4.877,7.373,BRONZE)
			for k in [-1.,1.]:bar(Vector3(x+k*2.312,15.6,3.089),Vector3(x-k*2.312,22.87,3.089),.347,SAND)
			block(x,24.,.0,6.611,.319,7.312,SAND)
		return
	if design=="beacon":
		if info.region=="dji":
			pilot_beacon()
			return
		post(.0,.0,.0,19.247,3.511,IVORY,STONE,13,1.97)
		post(.0,.0,7.613,12.63,2.976,OXIDE,STONE,13,2.579)
		post(.0,.0,19.141,20.181,3.001,IRON,METAL,13)
		post(.0,.0,20.11,22.634,1.86,GOLD,LAMP,12,1.79,.071)
		for j in 8:post(cos(j*PI*.25)*1.824,sin(j*PI*.25)*1.824,20.11,22.671,.096,IRON,METAL,4)
		post(.0,.0,22.661,24.831,2.331,OXIDE,STONE,11,.167)
		return
	var plain:=design=="obelisk"
	var h:=35.221 if plain else 29.364
	wing(.0,7.,.0,15.912,5.641,STONEWORK,false)
	post(.0,.0,5.621,8.926,8.921,IVORY,STONE,4,4.771)
	post(.0,.0,8.881,h,3.561,IVORY,STONE,4,1.971)
	if plain:
		post(.0,.0,h,h+6.362,1.967,IVORY,STONE,4,.013)
	else:
		post(.0,.0,h-.479,h+.679,3.186,CLAY,STONE,4,3.291)
		post(.0,.0,h+.641,h+1.536,3.687,IVORY,STONE,4,3.684)
		tube(Vector3(.0,h+1.63,.0),Vector3(.531,h+3.897,.0),1.447,RED if design=="torch" else GILT,NEON,7,1.867,.17)
		tube(Vector3(.531,h+3.89,.0),Vector3(-.413,h+7.856,.0),1.871,RED if design=="torch" else GILT,NEON,8,.021,.17)



func outcrop(y:float,r:float,tint:Color,dry:bool) -> void:
	var faces:=41 if fine else 27
	var rng:=RandomNumberGenerator.new()
	rng.seed=info.seed+9224
	var last:PackedVector3Array
	var initial:PackedVector3Array
	for i in range(faces+1):
		var theta:=TAU*i/faces
		var d:=Vector3(sin(theta),.0,cos(theta))
		var bottom:=d*r*(.97+.069*sin(5.*theta)+.13*cos(3.*theta))+Vector3.DOWN*2.14
		var shelf:=d*r*(.779+.118*sin(5.*theta+.4)+rng.randf_range(-.071,.093))+Vector3.UP*y*rng.randf_range(.28,.55)
		var lip:=d*r*(.612+.032*sin(7.*theta)+.084*cos(theta))+Vector3.UP*(y+rng.randf_range(-1.51,.07))
		var q:=PackedVector3Array([bottom,shelf,lip,Vector3(0.,y-.426,.0)])
		if i==0:initial=q
		if i==faces:q=initial
		if i>0:
			var color:=dye(tint,.207)
			var olive:=Color("65603c") if dry else Color("405331")
			face(last[0],last[1],q[1],q[0],dye(color,.139),34,.21 if not dry else .433)
			face(last[1],last[2],q[2],q[1],color,34,.393)
			face(last[2],last[3],q[3],q[2],color,34,.39)
			var offset:=.4 if dry else .636
			if rng.randf()<offset:
				for k in 3:
					var drift:=rng.randf_range(.19,.88)
					var tree:=shelf.lerp(lip,drift)+d*.477
					var w:=rng.randf_range(.89,1.681)
					tube(tree-Vector3.UP*.784,tree+Vector3.UP*(2.191-.59*k),w,dye(olive,.286),LEAF,6,w*.73)
			if i%4==1:
				var home:=bottom.lerp(shelf,.62)+d*1.14
				var h:=rng.randf_range(2.31,4.037)
				box(home,Vector3(4.27,h,4.762),dye(IVORY,.23))
				box(home+Vector3.UP*.51*h,Vector3(4.711,.386,4.97),CLAY if not dry else SHALE)
				for j in [-1.,1.]:
					box(home+Vector3(.971*j,.614,2.395),Vector3(.831,.93,.076),DARK_GLASS,GLASS,.18)
		last=q



func terraces() -> void:
	# Descending hemidomes, lead roof and a wall of arcades on the strait.
	var stone:=Color("c6b397")
	var lead:=Color("566373")
	wing(.0,5.326,.0,22.78,8.71,stone)
	post(.0,.0,5.,18.962,8.13,stone,STONE,16,7.771)
	post(.0,.0,18.749,19.087,8.332,stone.lightened(.18),STONE,16)
	bell(.0,.0,19.061,8.127,lead)
	for i in 19:
		var d:=Vector3(cos(i*TAU/19.),0.,sin(i*TAU/19.))*7.79
		box(d+Vector3.UP*17.391,Vector3(.643,1.901,.633),DARK,CITY)
	for side in [-1.,1.]:
		for j in 2:
			var x:float=side*(11.337+2.691*j)
			var z:float=6.21-13.628*j
			var h:float=28.384+5.717*j
			post(x,z,.0,h,1.071,stone,STONE,10,.667)
			for y in [h-11.61,h-6.713,h-1.936]:
				post(x,z,y-.794,y,.85,IVORY,STONE,10,1.306)
				post(x,z,y,y+.289,1.303,IVORY,STONE,10)
			post(x,z,h,h+5.941,.861,lead,METAL,10,.071)
			post(x,z,h+5.894,h+6.574,.118,BRASS,METAL,6)
		for level in 2:
			var x:float=(7.542+level*4.614)*side
			var h:=13.612-level*5.21
			var z:=level*1.65
			var radius:=5.711-level*1.828
			post(x,z,.0,h,radius,stone,STONE,14)
			post(x,z,h-.314,h,radius*1.05,IVORY,STONE,14)
			bell(x,z,h,radius,lead)
		for row in 4:
			var y:=7.292-1.42*row
			var x:float=side*(6.241+row*3.369)
			wing(x,8.12,.0,3.667,y,stone,false)
			bell(x,6.981,y,1.587,lead)
	wing(.0,9.716,.0,19.27,5.382,stone,false)
	for j in range(-3,4):
		var x:=j*2.566
		front(x,1.618,9.765,1.817,3.181,DARK)
		arch(x,3.118,9.813,.935,1.307,IVORY,DARK,STONE,.23,.14)


func shrine() -> void:
	# Twin gilded drums and a recessed tiled iwan over the riverfront.
	var glaze:=Color("0f6471")
	var stone:=Color("d2a367")
	var gold:=Color("e6a238")
	wing(.0,5.766,.0,27.316,8.253,stone,false)
	for sign in [-1.,1.]:
		var x:float=5.576*sign
		post(x,-1.351,8.,14.381,4.848,stone,STONE,16)
		post(x,-1.351,10.622,11.773,4.987,glaze,STONE,16)
		post(x,-1.351,13.051,14.426,5.158,glaze,STONE,16)
		bell(x,-1.351,14.236,5.363,gold,true)
		for j in 2:
			var px:float=sign*(11.084+2.152*j)
			var z:=4.279-j*9.721
			var h:=21.916-j*2.531
			post(px,z,.0,h,1.187,stone,STONE,12,.926)
			post(px,z,h-5.,h-1.8,1.04,glaze,STONE,12)
			post(px,z,h-3.621,h-2.737,1.13,gold,METAL,12,1.771)
			post(px,z,h-2.734,h-2.267,1.771,glaze,STONE,12)
			bell(px,z,h,1.472,gold,true)
		for j in 4:
			var pos:float=(5.421+j*3.913)*sign
			wing(pos,7.53,.0,3.887,6.669,stone,false)
			front(pos,1.912,7.573,2.57,3.929,DARK)
			arch(pos,3.843,7.626,1.289,1.731,glaze,DARK,STONE,.27,.24)
	block(.0,5.981,6.47,8.354,11.996,3.724,glaze,31)
	front(.0,3.247,8.461,5.491,6.428,DARK)
	arch(.0,6.43,8.49,2.746,3.941,IVORY,DARK,STONE,.28,.26)
	for j in 11:
		block((j-5.)*.709,11.326,8.411,.399,.391,.212,gold,METAL)



func pier_head() -> void:
	# Completion of the promenade at the focal point. Keep a clear
	# apron in front of the actual monument. Vary the edge of the
	# promontory by what meets the water in the surrounding district.
	var rid:String=info.region
	if rid in ["fin","swe","tza","ind","rus","prk","tha","idn","che","dnk","hun","vnm","lva","sle","tls","guy","egy","moz","khm","ury","lka","nic"]:
		var baltic:=rid in ["fin","swe","rus","prk","dnk","che","hun","lva"]
		var harbour_stone:=Color("897164") if baltic else Color("c4a468")
		for i in range(4):
			block(.0,.147+i*.201,10.771-i*.42,39.631-i*.271,.247,1.911,harbour_stone)
		for j in [-1.,1.]:
			for k in 3:
				var x:float=j*(14.272+k*2.84)
				var z:float=4.71-k*3.37
				var h:float=real(3.8,9.26)
				if baltic:
					var tint:=GILT if rid=="rus" else SLATE
					var width:=real(3.477,5.716)
					block(x,h*.5,z,width,h,width*1.151,OXIDE if rid=="rus" else dye(IVORY,.226))
					post(x,z,h-.128,h+.29,width*.757,STONEWORK,STONE,4)
					post(x,z,h+.23,h+real(2.,4.24),width*.751,tint,METAL,4,.083)
					front(x,h*.489,z+width*.58,width*.71,h*.716,GLASSY,CITY,2.211)
				else:
					var p:=Vector3(x,.014,z)
					var top:=p+Vector3(j*.874,h+1.41,1.71)
					tube(p,top,.218,BRONZE,STONE,6,.118)
					for leaf_index in (10 if fine else 5):
						var rad:=leaf_index*2.3813
						var axis:=Vector3(cos(rad),.0,sin(rad))
						var side:=axis.cross(Vector3.UP)*.61
						var end:=top+axis*real(2.18,3.577)+Vector3.UP*real(-1.7,.876)
						var fold:=end.lerp(top,.58)+Vector3.UP*.652
						face(top,fold+side,end,fold-side,dye(Color("436f43"),.351),LEAF)
	elif rid in ["arg","cod","cmr","gin","isl","lbr","cbn","lao","ken","mdg","ner","som","zaf","aus","nzl"]:
		# A row of uneven corrugated sheds in the industrial ports.
		for j in 4:
			var x:=10.294*(j-1.5)
			var h:=real(2.74,5.835)
			var tint:=CLAY if j%3!=0 else SLATE
			block(x,h*.5,-5.738,9.651,h,7.631,tint)
			front(x,h*.484,-1.899,8.414,h*.736,SHALE)
			for side in [-1.,1.]:
				box(Vector3(x+side*2.443,h+.871,-5.731),Vector3(5.511,.26,8.34),STONEWORK,EAVE,.1,Basis(Vector3.BACK,-side*.341))
	else:
		for i in range(7):
			var x:float= -18.69+i*6.128
			if absf(x)<7.813:continue
			var h:float=real(4.73,11.727)
			var tint:Color=pick([CLAY,SAND,COPPER,IVORY])
			block(x,h*.5,-6.147,6.045,h,8.174,tint)
			block(x,h,-6.284,6.271,.282,8.921,IVORY)
			front(x,h*.536,-2.038,4.937,h*.741,SLATE,CITY,roundf(h*.33)+.121)
			for r in [-1.,1.]:
				block(x+2.334*r,h+1.311,-6.021,.271,2.817,.16,ASH)
	if rid in ["fin","mar","dnk","hun","cub","swe","prk","tza","som","ind","rus"]:
		for t in range(9):
			var x:=4.131*(t-4)
			var y:=5.719 if t%3==1 else 2.437
			post(x,8.164,.0,y,.117,ASH,METAL,6)
			post(x,8.164,y-.114,y+.613,.326,GOLD,LAMP,7,.179)


func pilot_beacon() -> void:
	# Steel-laced signal mast on the headland. Keep a broad gap
	# between the box of lanterns and the ground-level daymark.
	for a in [-1.,1.]:
		for b in [-1.,1.]:
			for k in range(6):
				var y:float=k*3.221
				var width:=4.137-.509*k
				var upper:=width-.509
				var foot:=Vector3(a*width,y,b*width)
				var top:=Vector3(a*upper,y+3.221,b*upper)
				bar(foot,top,.491,OXIDE)
				bar(foot,Vector3(-top.x,top.y,top.z),.215,IVORY)
				bar(foot,Vector3(top.x,top.y,-top.z),.215,IVORY)
				bar(foot,Vector3(-foot.x,foot.y,foot.z),.176,OXIDE)
	block(.0,19.187,.0,4.412,.517,4.412,SLATE)
	post(.0,.0,19.271,20.936,1.303,GOLD,LAMP,9)
	post(.0,.0,20.824,22.547,1.816,OXIDE,METAL,10,.111)

