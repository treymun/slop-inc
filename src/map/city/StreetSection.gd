extends "res://src/map/city/PlaceKit.gd"

## The next block. Long pieces run along the local carriageway.
## Ordinary road traffic has a protected swept path. The sides and
## overpasses retain their silhouette even at the lowest detail level.

const TILES := 31
const PLASTER := 33
const TIMBER := 30
const PINE := Color("85573b")
const SPRUCE := Color("aa7948")
const SHALE := Color("516168")
const COBALT := Color("345376")
const OAK := Color("493428")
const GARDEN := Color("476737")
const IVY := Color("678747")
const TERRACOTTA := Color("95422a")
const OCHRE := Color("be8345")
const PITCH := Color("303437")
const FLAX := Color("dfcc93")
const LACQUER := Color("972a26")

var apron:float
var iron:Color
var masonry:Color
var transit:=false


func build(profile:Dictionary,high:bool,curb:float,frontage:float) -> void:
	scheme(profile)
	fine=high
	boulevard=curb
	apron=frontage
	iron=PINE if historic else (VERDE if quarter in ["stone","gables","fort"] else IRON)
	masonry=Color("a28f79") if quarter in ["stone","fort","cliff"] else Color("978879")
	random.seed=info.seed+351
	transit=info.layout=="rail"
	if harbour:
		waterfront()
	else:
		inland()
	at(Vector3.ZERO)
	fittings()
	at(Vector3.ZERO)
	if not historic:
		municipal()


func roof(centre:Vector3,width:float,length:float,ridge:float,colour:Color) -> void:
	var a:=Vector3(-.5*width,0.,0.)
	var c:=Vector3(0.,0.,.5*length)
	var r:=Vector3.UP*ridge
	var h:=atan2(ridge,width*.5)
	for side in [-1.,1.]:
		var edge:Vector3=a*side
		box(centre+(r+edge)*.5,Vector3(edge.distance_to(r),.107,length),colour,TILES,.5,Basis(Vector3.BACK,h*side))
		if fine:
			bar(centre+edge+c,centre+r+c,.127,CHALK)
			bar(centre+edge-c,centre+r-c,.127,CHALK)
	bar(centre+r+c,centre+r-c,.148,colour.lightened(.18))


func inland() -> void:
	match section:
		"covered":vault()
		"bazaar":cloth()
		"mews":gatehouse()
		"sheds":shed()
		"median":central_island()
		"line":platform()
		"courtyard":loggia()
		"banks":landing()
		"sunken":basin()
		"mall":skyway()
		"axial":parterre()


func vault() -> void:
	# Two rows of shops face a covered market. A clerestory admits
	# raking sunlight down the middle of the arcade.
	var w:=boulevard+2.614
	var y:=5.816+rise*.509
	var start:=-12.6
	for side in [-1.,1.]:
		var x:float=w*side
		for i in 7:
			var z:=start-i*4.13
			post(x,z,.114,y,.122,iron,METAL,7)
			post(x,z,.113,.714,.246,masonry,STONE,7)
			var p:=Vector3(x,y-1.647,z)
			bar(p,Vector3(.731*x,y+.594,z),.126,iron)
			bar(p+Vector3.UP*.531,Vector3(x,y,z-1.576),.102,iron)
			if i<6:
				var n:float=1.36 if i%2 else 3.18
				var lamp:=Vector3(x*.624,y-.831,z)
				bar(Vector3(x*.624,y+n*.29,z),lamp,.061,iron)
				tube(lamp,lamp+Vector3.DOWN*.47,.229,GOLD,LAMP,7,.103,.411)
		var edge:=Vector3(x,y,start-12.428)
		for tier in 3:
			var k:=tier*.243
			var p:=edge+Vector3(-x*k,k*(3.731-1.84*k),0.)
			var b:float=k+.22
			var q:=edge+Vector3(-x*b,b*(3.731-1.84*b),0.)
			var rot:=Basis(Vector3.BACK,atan2(q.y-p.y,q.x-p.x))
			box((p+q)*.5,Vector3(p.distance_to(q),.131,25.807),dye(CHALK,.162) if fixture=="textiles" else iron, TIMBER,.5,rot)
			bar(p+Vector3.BACK*12.939,q+Vector3.BACK*12.939,.206,CHALK)
		block(x,y,-25.,.421,.574,26.34,iron,METAL)
		block(x*.291,y+1.727,-25.,.218,.296,25.97,iron,METAL)
	for n in 7:
		var z:=start-n*4.13
		var peak:=Vector3(.0,y+3.321,z)
		var left:=Vector3(w*.33,y+1.711,z)
		var right:=Vector3(-w*.33,y+1.711,z)
		bar(peak,left,.15,iron)
		bar(peak,right,.15,iron)
		bar(left,right,.137,iron)
		bar(peak,Vector3(.0,y+1.711,z),.091,iron)
	block(.0,y+3.321,-25.,.243,.34,26.27,iron,METAL)


func cloth() -> void:
	# Independent cloth sails. One side is tied off much lower.
	var r:=boulevard+2.11
	for n in 7:
		var z:float=-12.831-n*4.47
		var hue:Color=pick([FLAX,CHALK,TERRACOTTA,Color("c49154"),COBALT])
		if fixture=="awnings":hue=FLAX if n%2 else CHALK
		var flip:float=1. if n%2 else -1.
		var h:=5.934+real(.3,1.7)
		for j in [-1.,1.]:
			post(r*j,z,.112,h+.74,.064,iron,TIMBER,6)
			bar(Vector3(r*j,h+.49,z),Vector3(r*j,h-1.097,z-2.881),.043,iron)
		var len:=2.33 if fixture=="parasols" else 3.693
		for i in 11:
			var u:=i/5.5-1.
			var v:float=u+1./5.5
			var p:=Vector3(r*u,h+u*u*.834+.51*u*flip,z)
			var q:=Vector3(r*v,h+v*v*.834+.51*v*flip,z)
			var left:=p+Vector3(.0,-.61,-len*(1.-.34*u*flip))
			var right:=q+Vector3(.0,-.61,-len*(1.-.34*v*flip))
			var tint:=hue if i%3 else hue.lightened(.13)
			face(p,q,right,left,tint,SAIL)
			if fine:
				bar(p,q,.039,SPRUCE)
				face(p,q,q-Vector3.UP*.177,p-Vector3.UP*.177,hue.darkened(.216),SAIL)


func gatehouse() -> void:
	var r:=boulevard+2.061
	var y:=5.926
	var z:=-21.6
	var plaster:=dye(masonry,.23)
	for side in [-1.,1.]:
		var x:float=side*(r+.424)
		block(x,4.17,z,1.69,8.34,5.216,plaster,PLASTER)
		for k in 6:
			block(x,.571+k*.991,z,1.748,.118,5.376,CHALK)
		block(x,8.541,z,2.181,.909,5.616,masonry)
		block(x,9.101,z,2.442,.264,5.868,CHALK)
		for i in 9:
			var t:=i*PI/18.
			var p:=Vector3((r-.369+.21*cos(t))*side,5.97-1.27*sin(t),z)
			block(p.x,p.y,p.z,.412,.293,5.52,masonry)
	block(.0,y+1.061,z,r*2.041,2.312,5.011,masonry,PLASTER)
	front(.0,y+1.04,z+2.551,r*1.66,1.741,GLASSY,CITY,1.47)
	block(.0,y+2.341,z,r*2.18,.317,5.621,iron)
	roof(Vector3(.0,y+2.457,z),r*2.21,5.814,1.641,TERRACOTTA)
	for i in [-2.,-1.,.0,1.,2.]:
		block(i*r*.356,y+1.097,z+2.696,.103,2.19,.163,CHALK)


func shed() -> void:
	var x:float=minf(-apron-setback_m*.481,-boulevard-7.34)
	var z:=-17.34
	var timber:=quarter in ["cart","jungle","jetty"]
	var frame:=PINE if timber else iron
	block(x,.356,z,8.91,.721,10.42,PINE if timber else GREY,TIMBER if timber else STONE)
	for side in [-1.,1.]:
		for i in 4:
			var local:float=z+4.674-i*3.17
			var corner:=Vector3(x+3.84*side,4.19,local)
			post(corner.x,local,.611,4.314,.087,frame,TIMBER,7)
			bar(corner-Vector3.UP,corner-Vector3.RIGHT*side*1.38,.083,frame)
			bar(corner,Vector3(x,5.483,local),.117,frame)
			for j in range(2+(i%2)):
				block(x+3.*side,1.189+j*.878,local,1.791,.865,1.664,dye(SPRUCE,.24),TIMBER)
				block(x+3.*side,1.119+j*.878,local,1.843,.058,1.72,OAK,TIMBER)
		block(x+3.84*side,4.19,z,.198,.184,11.09,frame,TIMBER)
	roof(Vector3(x,4.216,z),9.12,11.236,1.638,TERRACOTTA if timber else SHALE)
	for i in 3:
		block(x+4.72+i*.39,.51-i*.18,z,1.13,.19,2.917,CHALK)


func central_island() -> void:
	if boulevard < 5.: return
	var hedge:=fixture in ["flowers","boulevard","acacia","fountains"]
	var pointy:=fixture in ["cables","columns","walkways"]
	for i in [0,1]:
		var c:float=15.9 if i==0 else -31.
		var length:float=24.96 if i==0 else 33.96
		block(.0,.074,c,1.562,.17,length,CHALK)
		block(.0,.154,c,1.31,.111,length-.143,GARDEN if hedge else GREY)
		for end in [-1.,1.]:
			post(.0,c+end*length*.5,-.01,.153,.781,CHALK,STONE,8)
		for n in (4 if i==0 else 6):
			var z:float=c-length*.5+.857+n*5.884
			if hedge:
				for j in 4:
					var y:float=.56+.135*j
					post(.0,z,.196,y,.534,dye(IVY,.26),LEAF,7,.14)
					z+=.716
			elif pointy:
				post(.0,z,.126,1.287,.118,SHALE,METAL,6)
				post(.0,z,1.146,1.272,.156,CHALK,PAINT,6)
		if pointy:
			var y:=5.671
			post(.0,c,.115,y,.087,iron,METAL,6)
			for side in [-1.,1.]:
				var end:=Vector3(1.58*side,y,c)
				bar(Vector3(.0,y-.41,c),end,.094,iron)
				block(end.x,y-.14,c,1.12,.053,.173,GOLD,LAMP,.184)


func platform() -> void:
	# A cantilevered tram stop, with posts behind the walking line.
	var x:float=-boulevard-2.561
	var h:=3.67 if historic else 3.211
	var z:float=-18.72 if setback_m < 2. else -16.4
	var steel:=PINE if historic else iron
	for k in 4:
		var f:=z+3.9-2.6*k
		post(x,f,.138,h,.079,steel,METAL,6)
		bar(Vector3(x,h-.83,f),Vector3(x+1.346,h,f),.072,steel)
		bar(Vector3(x,h,f),Vector3(x+2.231,h,f),.079,steel)
		if k<3:
			block(x,h*.523,f-1.3,.059,h*.6,2.59,GLASSY,GLASS,.733+k*.061)
			block(x,.81,f-1.3,.113,.136,2.59,steel)
	block(x+.798,h+.054,z,2.926,.172,9.418,steel,METAL)
	block(x+2.134,h-.058,z,.198,.231,9.52,steel)
	block(x+2.171,h-.139,z,.161,.107,9.04,GOLD,LAMP,.752)
	for k in [-2.7,.0,2.7]:
		block(x+.437,.626,z+k,.53,.133,2.15,SPRUCE,TIMBER)
		for n in [-.72,.72]:
			post(x+.437,z+k+n,.112,.597,.064,iron,METAL,6)
	if historic:roof(Vector3(x+.628,h+.139,z),3.1,9.51,.748,SHALE)


func loggia() -> void:
	var x:float=-boulevard-2.681
	var z:=-11.037
	var h:=4.61+rise*.687
	var depth:float=maxf(3.4,apron+setback_m+1.933+x)
	var pier:=.42 if quarter in ["fort","stone"] else .291
	for i in 9:
		var a:=z-i*3.89
		post(x,a,.12,.667,pier*1.491,masonry,STONE,8)
		post(x,a,.634,h,pier,CHALK,STONE,9,pier*.781)
		block(x,h-.231,a,pier*2.461,.3,pier*2.461,masonry)
		if i == 8: continue
		var p:=Vector3(x,h-1.216,a)
		var q:=p
		for j in 9:
			var f:=PI*(j+1.)/9.
			var b:=p+Vector3(0.,1.071*sin(f),1.945*(cos(f)-1.))
			bar(q,b,.352,CHALK)
			q=b
		block(x-depth*.5,h+.061,a-1.945,depth+.636,.364,3.956,TERRACOTTA,TILES)
		block(x+.13,h-.916,a-1.945,.186,.47,.186,GOLD,LAMP,.45)
	block(x+.275,h+.247,z-15.561,.331,.229,32.1,CHALK)


func landing() -> void:
	var x:float=-apron-.237
	var y:=3.819+minf(1.07,setback_m*.44)
	var z:=-18.131
	var landing:float=-apron-setback_m-6.85
	block(landing,y*.5,z,7.731,y,11.4,masonry)
	for n in 21:
		var u:float=(n+1.)/21.
		var h:=y*u
		block(x+.516-(setback_m+3.841)*u,h*.5,z,1.026,h,8.882,dye(CHALK,.094))
		if n%4==0 and (fine or n%8==0 or n==20):
			for side in [-1.,1.]:
				post(x+.516-(setback_m+3.841)*u,z+side*4.01,h,h+.961,.059,iron,METAL,6)
	for side in [-1.,1.]:
		var run:float=setback_m+3.841
		var edge_z:float=z+4.01*side
		var edge_x:float=x+.516-run
		bar(Vector3(x+.516,.942,edge_z),Vector3(edge_x,y+.942,edge_z),.087,iron)
		bar(Vector3(edge_x,y+.942,edge_z),Vector3(landing-2.15,y+.942,edge_z),.087,iron)
		for j in range(1,13):
			var u:=j/12.
			var pos:=lerpf(edge_x,landing-2.15,u)
			post(pos,edge_z,y,y+.953,.038,iron,METAL,6)
		var w:float=landing+(.741 if info.region not in ["dza","col","rwa"] else -.941)
		var s:float=z+side*4.83
		if info.region=="tib":
			streamer(w,s,y,side)
		elif info.region=="ukr" or info.region=="bol" or info.region=="dza":
			baluster_lamp(w,s,y,side)
		else:
			loggia_lamp(w,s,y,side)
	block(landing-2.367,y+1.073,z,.812,2.27,11.89,CHALK)
	for k in 5:
		post(landing-2.33,z-4. +2.*k,y+2.02,y+2.49,.199,masonry,STONE,6,.142)


func baluster_lamp(x:float,z:float,y:float,side:float) -> void:
	var cold:bool=info.region=="ukr"
	var body:=Color("3e4a46") if cold else OAK
	post(x,z,y,y+.621,.237,masonry,STONE,8,.141)
	post(x,z,y+.518,y+3.331,.117,body,METAL,8,.057)
	post(x,z,y+2.617,y+2.723,.163,OCHRE,METAL,8,.127)
	for j in (2 if cold else 1):
		var dx:=.38*(1.-2.*j) if cold else .0
		bar(Vector3(x,y+2.792,z),Vector3(x+dx,y+3.127,z),.06,body,METAL)
		post(x+dx,z,y+3.126,y+3.267,.107,body,METAL,8,.211)
		post(x+dx,z,y+3.263,y+3.714,.178,GOLD,LAMP,8,.241)
		post(x+dx,z,y+3.709,y+3.902,.291,body,METAL,8,.047)
		for i in 4:
			var radial:=Vector3(cos(i*PI*.5),.0,sin(i*PI*.5)*side)
			var c:=Vector3(x+dx,y+3.25,z)
			bar(c+radial*.181,c+radial*.252+Vector3.UP*.473,.027,body,METAL)


func loggia_lamp(x:float,z:float,y:float,side:float) -> void:
	var glass:=Color("f1d299") if historic else Color("f3eac7")
	var column:=iron if historic else Color("405863")
	post(x,z,y,y+.774,.248,column,METAL,8,.154)
	post(x,z,y+.756,y+3.576,.117,column,METAL,9,.077)
	var corner:=Vector3(x,y+3.487,z)
	var end:=corner+Vector3(.711,.0,-side*.181)
	bar(corner,end,.074,column,METAL)
	bar(corner-Vector3.UP*.781,end-Vector3.RIGHT*.154,.048,column,METAL)
	post(end.x,end.z,y+3.32,y+3.502,.352,column,METAL,9,.097)
	post(end.x,end.z,y+3.032,y+3.317,.132,glass,LAMP,9,.247)
	post(end.x,end.z,y+3.014,y+3.08,.059,column,METAL,9,.147)


func streamer(x:float,z:float,y:float,side:float) -> void:
	post(x,z,y,y+4.31,.067,OAK,TIMBER,6)
	var tints:=[COBALT,FLAX,LACQUER,Color("347051"),OCHRE]
	for j in 16:
		var u:=float(j)/16.
		var v:=float(j+1)/16.
		var a:=Vector3(x+6.1*u,y+4.21-1.326*u-.916*sin(u*PI),z)
		var b:=Vector3(x+6.1*v,y+4.21-1.326*v-.916*sin(v*PI),z)
		bar(a,b,.019,OAK)
		var sweep:=Vector3(.05,-.384,side*.19*sin(u*13.1))
		face(a,a+sweep,b+sweep,b,tints[j%5],SAIL)
	post(x+6.1,z,.0,y+2.905,.077,OAK,TIMBER,7)


const JET:=36
const RIPPLE:=37


func basin() -> void:
	# The water court is open to the western side street. Lift the tiled
	# lip above its pavement and leave the footway along the street clear.
	var x:float=minf(-apron-setback_m*.617,-boulevard-6.94)
	var z:=-17.1
	var restore:=basis
	at(Vector3(x,.0,z))
	match str(info.region):
		"arm":
			# Two ranks of jets along an elliptical apron, rose tufa coping.
			var tuff:=Color("b97b64")
			for i in 2:
				block(.0,.347+i*.243,.0,8.723-.651*i,.26,11.711-.671*i,tuff)
			block(.0,.752,.0,7.748,.193,10.677,CHALK)
			block(.0,.872,.0,7.46,.131,10.363,Color("30768c"),RIPPLE)
			for f in [-1.,1.]:
				for i in 7:
					var e:=.32+absf(i-3.)*.214
					var a:=Vector3((3.1-e)*f,1.044,(i-3)*1.384)
					var b:=a+Vector3(-f*1.92,-.124,.0)
					post(a.x,a.z,.863,1.048,.179,BRONZE,METAL,7,.067)
					jet(a,b,(1.22-e)*3.864,.044,i*.132)
			for i in 6:
				for s in [-1.,1.]:
					post(3.91*s,i*1.794-4.484,.751,.84,.103,GOLD,LAMP,7)
		"irn":
			# A tiled rill and eight-pointed star at one end. Two cypresses
			# flank the lower channel and stay under the rail soffit.
			var jade:=Color("14827d")
			block(.0,.329,.0,7.914,.388,10.514,Color("bf8a68"))
			block(.0,.533,.0,7.426,.093,9.876,CHALK)
			block(.0,.547,.0,1.713,.159,9.526,jade,TILES)
			block(.0,.623,.0,1.329,.083,9.466,jade,RIPPLE)
			for i in 2:
				box(Vector3(.0,.652,1.314),Vector3(4.781,.301,4.781),COBALT,TILES,.5,Basis(Vector3.UP,i*PI*.25))
				box(Vector3(.0,.813+.004*i,1.314),Vector3(4.44,.197,4.44),jade,RIPPLE,.5,Basis(Vector3.UP,i*PI*.25))
			for i in 8:
				var a:=Vector3(sin(PI*i*.25),.0,cos(PI*i*.25))
				var c:=Vector3(.0,.964,1.314)
				post(a.x*2.97,a.z*2.97+1.314,.831,1.012,.116,OCHRE,METAL,8)
				jet(c+a*2.97,c+a*.19,1.682,.044,.54)
			for s in [-1.,1.]:
				for i in 2:
					var px:float=2.511*s
					var pz:float=-1.854-i*1.941
					post(px,pz,.491,.829,.673,jade,TILES,8)
					post(px,pz,.754,1.271,.149,OAK,TIMBER,6)
					post(px,pz,1.031,1.546,.171,GARDEN,LEAF,8,.632)
					post(px,pz,1.514,4.386,.633,Color("304d32"),LEAF,9,.074)
		"zwe":
			# Balancing stones, a pair of shallow overflow pools and reeds.
			var clay:=Color("946447")
			var rock:=Color("887269")
			post(.0,.0,.166,.557,4.247,clay,STONE,11)
			post(.0,.0,.51,.637,3.973,Color("416654"),RIPPLE,11)
			for i in 3:
				var p:=Vector3(-.29+.426*(i%2),.497+i*1.097,-.381+.671*(i%2))
				var r:=1.514-i*.236
				var shale:=rock.darkened(.1*i)
				post(p.x,p.z,p.y,p.y+.248,r*.642,shale,STONE,7,r)
				post(p.x,p.z,p.y+.243,p.y+.941,r,shale,STONE,7,r*.901)
				post(p.x,p.z,p.y+.936,p.y+1.113,r*.901,shale,STONE,7,r*.53)
			for j in 9:
				var d:=Vector3(sin(j*TAU/9.),.0,cos(j*TAU/9.))
				jet(d*3.353+Vector3.UP*.693,d*1.471+Vector3.UP*.613,.759,.041,.69)
				post(d.x*3.353,d.z*3.353,.614,.734,.097,IRON,METAL,6)
			for k in 14:
				var u:=Vector3(-3.171+sin(k)*.577,.572,1.283+cos(k*1.573)*.764)
				bar(u,u+Vector3(sin(k)*.373,.783+cos(k*.77)*.474,.114),.067,GARDEN)
		"sau":
			# Folded bronze ribs meeting at a star above a limestone pool.
			var bronze:=Color("af803a")
			for i in 3:
				post(.0,.0,.156+i*.247,.419+i*.247,4.31-.347*i,CHALK,STONE,10)
			post(.0,.0,.91,.958,3.33,Color("17828e"),RIPPLE,10)
			for k in 5:
				var a:=Vector3(sin(k*TAU*.2),.0,cos(k*TAU*.2))
				var b:=Vector3(sin((k+.5)*TAU*.2),.0,cos((k+.5)*TAU*.2))
				var start:=a*1.996+Vector3.UP*.947
				var peak:=b*.017+Vector3.UP*5.493
				var centre:=b*1.318+Vector3.UP*3.211
				bar(start,centre,.187,bronze,METAL)
				bar(centre,peak,.181,bronze,METAL)
				bar(centre,a*1.316+Vector3.UP*3.211,.083,GOLD,LAMP)
				jet(centre,b*3.039+Vector3.UP*.916,.721,.043,.366)
		"mda":
			# A mosaic roundel under three standing rings.
			for i in 3:
				post(.0,.0,.139+i*.193,.353+i*.193,4.37-i*.319,masonry,STONE,19)
			post(.0,.0,.702,.789,3.316,Color("335d7c"),RIPPLE,23)
			for k in 3:
				var r:=2.365-.512*k
				var z0:=.797*(k-1)
				var c:=Vector3(.0,1.153,z0)
				for j in 21:
					var a:=PI*j/21.
					var b:=PI*(j+1)/21.
					bar(c+Vector3(cos(a),sin(a),.0)*r,c+Vector3(cos(b),sin(b),.0)*r,.169,VERDE if j%2 else COBALT,TILES)
				for f in [-1.,1.]:
					post(r*f,z0,.716,1.247,.172,IRON,METAL,8)
				jet(c+Vector3.UP*r,c+Vector3.DOWN*.428,.096,.051,.432)
			for i in 36:
				var a:=TAU*i/36.
				box(Vector3(sin(a)*3.479,.768,cos(a)*3.479),Vector3(.611,.057,.244),COBALT if i%2 else WHITE,TILES,.5,Basis(Vector3.UP,a))
		_:
			# The older iron fountain in San Salvador.
			var patina:=Color("285952")
			for i in 3:
				post(.0,.0,.149+.24*i,.399+.24*i,4.373-.51*i,masonry,STONE,14)
			post(.0,.0,.876,.945,3.134,Color("3d6f63"),RIPPLE,17)
			post(.0,.0,.94,1.81,1.33,CHALK,STONE,12,1.019)
			post(.0,.0,1.803,4.421,.592,patina,METAL,12,.231)
			for i in 2:
				var y:=2.661+i*1.441
				var r:=1.738-i*.681
				post(.0,.0,y-.347,y,.333,patina,METAL,16,r)
				post(.0,.0,y,y+.143,r,patina,METAL,16)
				for k in 8:
					var a:=Vector3(cos(k*TAU*.125),0.,sin(k*TAU*.125))
					jet(a*r+Vector3.UP*(y+.116),a*(r+.457)+Vector3.UP*(.937 if i==0 else 2.771),.311,.046,.379)
			post(.0,.0,4.389,4.581,.166,OCHRE,METAL,8,.093)
	basis=restore


func jet(outlet:Vector3,end:Vector3,height:float,diameter:float,phase:float) -> void:
	var p:=outlet
	var steps:=9 if fine else 5
	for i in steps:
		var u:float=(i+1.)/steps
		var q:=outlet.lerp(end,u)+Vector3.UP*(4.*u*(1.-u)*height)
		bar(p,q,diameter,GLINT,JET,phase)
		p=q


func skyway() -> void:
	if historic:
		gatehouse()
		return
	var span:=apron+maxf(1.73,setback_m+1.291)
	if section=="median":span=maxf(span,apron+2.56)
	var z:=-33.416 if info.region=="irn" else -21.287
	var h:=6.83
	for f in [-1.,1.]:
		var x:float=f*(boulevard+2.604)
		block(x,h*.5,z,.69,h,2.63,CHALK)
		block(x,h-.317,z,2.094,.518,2.91,masonry)
		for dz in [-1.061,1.061]:
			bar(Vector3(x,h-2.51,z+dz),Vector3(x-f*2.472,h-.23,z+dz),.273,iron,METAL)
		block(x-.46*f,h*.5,z+1.17,.257,h,.242,iron,METAL)
	block(0.,h,z,span*2.,.432,3.27,iron,METAL)
	block(0.,h+1.543,z,span*2.,2.727,2.67,GLASSY,CITY,1.3)
	block(0.,h+2.911,z,span*2.,.236,3.309,iron,METAL)
	for i in 16:
		var a:=Vector3(-span+i*span*.125,h+.07,z+1.473)
		var b:=a+Vector3(span*.125,2.828,.0)
		bar(a,b,.12,CHALK)
		bar(Vector3(a.x,b.y,a.z),Vector3(b.x,a.y,b.z),.119,CHALK)


func parterre() -> void:
	var depth:=maxf(1.65,setback_m*.692)
	# Give the sunken water court its own hard-surface apron.
	var first:=2 if fixture=="fountains" else 0
	for i in range(first,5):
		var x:float=-apron-depth*.416
		var z:float=-13.81-i*5.743
		block(x,.393,z,depth,.761,4.882,masonry)
		block(x,.78,z,depth+.12,.152,4.998,CHALK)
		block(x,1.014,z,depth*.861,.38,4.721,IVY.darkened(.33),33)
		block(x,1.084,z,depth*.887,.51,4.764,dye(IVY,.23),LEAF)
		if fixture in ["columns","fountains"]:
			post(x,z,.88,4.664,.358,CHALK,STONE,10,.286)
			post(x,z,4.616,4.843,.514,masonry,STONE,8)
			post(x,z,4.833,5.416,.281,GOLD,LAMP,9,.47)


func waterfront() -> void:
	# These ports have a recognisable opposing shoreline even in the
	# reverse view, where the main street falls behind the camera.
	if info.region=="swe": _islands()
	if info.region=="cub": _harbour_mouth()
	if info.region=="sur": _river_estates()
	if info.region=="dji": _causeway()
	at(Vector3.ZERO)
	# A mooring for small craft is kept clear at x -7.6 by z -15.
	# The civic pier nearest the lens belongs to the local office.
	match section:
		"fingers":
			for i in 3:
				var length:float=11.89+5.81*(i%2)+setback_m
				jetty(-4.98,-26.02-11.034*i,length,3.091)
				if i!=1:
					at(Vector3(-3.-length,.0,-26.02-11.034*i))
					ferry_shelter(2.181,2.384,2.19)
			at(Vector3.ZERO)
		"reefs":
			for j in 12:
				var x:=real(-32.,-15.)
				var z:=real(-42.,-26.)
				var q:=real(.69,2.841)
				post(x,z,-1.94,.0,q,dye(SHALE,.214),34,6,q*.42,.27)
			for j in 4:
				at(Vector3(-14.482-j*3.95,-.617,-28.-j*1.44),.39)
				stilts(3.84,6.411,2.13)
			at(Vector3.ZERO)
			jetty(-4.91,-23.898,12.71,2.3)
		"terraces":
			for j in 5:
				var tier:float=.302*j
				block(-11.11+.927*j,-.751-tier,-41.,14.8,maxf(.13,2.217-2.*tier),35.477,CHALK)
			for j in 9:
				post(-17.081,-25.11-4.*j,.2,1.492,.13,iron,METAL,7)
			block(-17.081,1.443,-41.1,.15,.128,32.293,iron)
			for j in 9:
				block(-9.,.067-.148*j,-23.+.51*j,8.,.241,.617,CHALK)
			for j in 3:
				post(-14.,-28.-12.*j,-1.431,5.49,.122,IRON,METAL)
				post(-14.,-28.-12.*j,5.476,6.061,.371,GOLD,LAMP,7,.176)
		"lace":
			# Low bow bridge over an inner canal. Stone arches flank a
			# steeper timber centre. The pedestrian way runs on the crown.
			var bank:=22. if info.layout=="canal" else 38.
			if info.layout!="canal":bank=41.
			lock_bridge(-33.871,bank)
		"bulk":
			var length:float=13.81+setback_m
			jetty(-4.96,-37.31,length,21.341)
			if historic:
				for i in 3:
					var x:float=-17.02+i*4.493
					block(x,1.482,-41.,4.346,2.974,10.571,SPRUCE,TIMBER)
					roof(Vector3(x,2.939,-41.),4.646,10.963,1.28,SHALE)
					front(x,1.257,-35.681,2.731,2.489,OAK)
					for j in 3:
						post(x-1.47+j*1.41,-35.437,.0,2.963,.079,LACQUER,STONE,7)
				for j in 3:
					at(Vector3(-11.28+5.*cos(j*1.56),.0,-29.804),.79+j*.2)
					harbour_arm()
				at(Vector3.ZERO)
			else:
				for r in 4:
					for j in 2:
						var top:=1+(r+j)%3 if j==1 else 1
						for i in top:
							crate(Vector3(-8.42-6.61*j,.0+i*2.38,-31.-r*3.19),r+2*j+i)
		"slips":
			if info.region=="jpn":
				_bonded_wharf()
			for i in (0 if info.region=="jpn" else (1 if info.region=="swe" else 2)):
				var z:float=-31.-14.38*i
				var x:float=-13.462
				jetty(-4.9,z,13.713,11.55)
				at(Vector3(x,.0,z),PI*.5)
				ferry_shelter(9.71,8.9,4.4)
			at(Vector3.ZERO)
			for s in ([] if info.region=="jpn" else [-1.,1.]):
				var high:=Vector3(-15.67,.42,-24.324+s*2.013)
				var end:=Vector3(-25.4,-1.411,high.z)
				bar(high,end,.294,PINE)
		"steps":
			for i in 13:
				var x:float=-4.83-.521*i
				var y:float=-.116*i
				block(x,y-.141,-36.434,.623,.276,26.109,dye(masonry,.147))
			for j in [0.,1.,2.,3.]:
				post(-11.42,-23.481-j*8.73,-1.9,.282,.149,PINE,TIMBER,8)
			jetty(-4.873,-19.754,9.112,2.169)
			if fixture in ["cables","ferries"]:
				jetty(-14.,-27.681,4.12,18.42)
		"sand":
			var tint:=Color("cba669") if info.warm else Color("ccba97")
			for j in 38:
				var z:float=-24.-.984*j
				var width:float=7.042+2.516*cos(.33*j)+1.784*sin(.762*j)
				var edge:=Vector3(-5.-width,-1.417,z)
				var near:=Vector3(-5.,-.311,z)
				box((edge+near)*.5,Vector3(width+.12,.361,1.071),dye(tint,.036),34,.09,Basis(Vector3.BACK,.137))
				if j%4==0:
					block(-5.-width,-1.373,z,1.013,.24,.84,Color("83b1b8"),WATER)
			for j in 5:
				var here:=Vector3(-9.31-j%2,-.734,-25.92-j*5.308)
				umbrella(here,1.466,2.836,j)
		"lighters":
			jetty(-5.,-29.771,15.61,4.747)
			for k in 8:
				var x:float=-7.-1.641*k
				var c:float=1.+k%3
				for j in int(c):
					block(x,.428+j*.861,-28.591,1.46,.838,1.46,dye(SPRUCE,.247),TIMBER)
					block(x,.369+j*.861,-28.591,1.529,.076,1.534,iron)
			for j in 2:
				var z:float=-36.62-6.37*j
				tube(Vector3(-25.,-1.411,z),Vector3(-10.,-1.411,z),1.281,PINE,TIMBER,9,.97)
				for k in 5:
					post(-23.36+k*2.442,z,-.2,.92,.689,OCHRE,TIMBER,8)
		"seawall":
			for z in [-26.,-34.,-42.,-50.]:
				post(-10.,z,-1.91,2.191,5.01,masonry,STONE,12,4.398)
				post(-10.,z,2.13,2.371,4.524,CHALK,STONE,12)
				for i in 12:
					var p:=Vector3(-10.+cos(i*PI/6.)*4.21,2.74,z+sin(i*PI/6.)*4.21)
					box(p,Vector3(.861,.861,.862),masonry)
			block(-7.451,.416,-52.,5.013,3.589,42.111,masonry)
	if fixture=="ferries" and info.layout!="canal":
		# A twin-deck passenger ferry, separate from the long-distance
		# packet route. Landing open at the stern, awning on top.
		at(Vector3(-26.,-1.352,-16.763),.861)
		for s in [-1.,1.]:
			tube(Vector3(1.74*s,.294,-7.373),Vector3(1.74*s,.326,8.063),.871,iron,METAL,8,.619)
		block(.0,1.146,-.133,5.482,.473,16.853,CHALK)
		for j in 2:
			var y:=1.316+2.544*j
			var length:=13.12-j*3.431
			block(.0,y+1.221,.0,4.136,2.457,length,CHALK)
			block(.0,y+1.403,.0,4.271,1.349,length+.117,GLASSY,GLASS,.113+j*.174)
			block(.0,y+2.452,.0,5.221,.226,length+1.23,COBALT,METAL)
			for s in [-1.,1.]:
				for i in 9:
					var z:=length*(i/8.-.5)
					block(2.171*s,y+1.296,z,.136,1.941,.137,CHALK)
				for x in [-1.318,.0,1.318]:
					block(x,y+1.183,(length*.5+.058)*s,.099,2.062,.144,CHALK)
		post(.0,2.277,6.422,8.728,.581,COBALT,METAL,9,.428)
		post(.0,2.277,7.567,7.927,.53,GOLD,LAMP,10,.513,.27)
		at(Vector3.ZERO)
	elif fixture=="sails" and info.layout!="canal":
		var fleet:=2 if quarter in ["cove","cliff","gables"] else (1 if quarter=="fort" else 3)
		for j in fleet:moor(-16.118-6.211*j,-6.11-4.321*j,j)
	elif fixture=="reeds":
		for j in 58:
			var p:=Vector3(real(-12.,-8.),-1.62,real(-39.,-19.))
			var tip:=p+Vector3(real(-.44,.47),real(.613,2.611),.21)
			bar(p,tip,.128,dye(GARDEN,.27))
			if j%4:bar(tip,tip+Vector3.UP*.363,.112,PINE)
	elif fixture=="cranes":
		at(Vector3(-12.531,.11,-23.24),-.69)
		harbour_arm()
		at(Vector3.ZERO)


func jetty(x:float,z:float,w:float,d:float) -> void:
	at(Vector3.ZERO)
	var joints:=maxi(2,int(w/2.79))
	block(x-.5*w,-.196,z,w,.391,d,PINE,TIMBER)
	for s in [-1.,1.]:
		var f:float=z+s*(d*.5-.122)
		block(x-.5*w,-.04,f,w,.212,.169,iron)
		for j in range(joints+1):
			var u:float=x-.11-(w-.22)*float(j)/joints
			post(u,f,-1.891,.46,.149,OAK,TIMBER,6)
			post(u,f,.429,.569,.165,SPRUCE,TIMBER,6)
	if fine:
		for j in int(w/.427):block(x-j*.427,-.004,z,.031,.021,d-.24,OAK)


func stilts(w:float,d:float,h:float) -> void:
	for s in [-1.,1.]:
		for j in [-1.,1.]:
			post(s*(w*.5-.321),j*(d*.5-.416),-1.481,.421,.108,OAK,TIMBER,6)
	block(0.,.193,0.,w,.286,d,PINE,TIMBER)
	block(0.,.363+h*.5,0.,w-.27,h,d-.621,dye(SPRUCE,.18),TIMBER)
	front(0.,.534+h*.5,d*.5-.264,.81*w,h*.58,GLASSY,CITY,2.04)
	roof(Vector3(.0,h+.39,.0),w+.57,d+.42,h*.54,TERRACOTTA)


func ferry_shelter(w:float,d:float,h:float) -> void:
	for side in [-1.,1.]:
		block(side*.448*w,h*.5,.0,w*.09,h,d,iron,TIMBER)
		block(side*.421*w,h+.073,.0,w*.117,.242,d+.26,SPRUCE,TIMBER)
	block(0.,h*.5,-d*.476,w,h,d*.061,PINE,TIMBER)
	block(0.,h-.412,d*.5,w,.826,.312,dye(iron))
	if w>4.:
		block(.0,(h-.75)*.5,d*.5,w*.81,h-.75,.096,GLASSY,GARAGE,.42)
		front(.0,h-.41,d*.5+.158,w*.721,.44,GOLD,GLASS,.26)
	roof(Vector3(.0,h,.0),w*1.14,d*1.19,w*.247,iron)


func lock_bridge(z:float,span:float) -> void:
	var width:float=.5*span
	for i in 25:
		var u:=float(i)/25.
		var v:float=(i+1.)/25.
		var a:=Vector3(-5.-u*span,3.8*sin(PI*u),z)
		var b:=Vector3(-5.-v*span,3.8*sin(PI*v),z)
		var rot:=Basis(Vector3.BACK,atan2(b.y-a.y,b.x-a.x))
		box((a+b)*.5,Vector3(1.1*a.distance_to(b),.428,3.991),iron,TIMBER,.5,rot)
		for sign_z in [-1.,1.]:
			var edge:=Vector3(0.,1.11,sign_z*1.926)
			bar(a+edge,b+edge,.106,iron)
			if i%2:
				bar(a+edge,a+edge-Vector3.UP*1.1,.084,iron)
	for end in [-1.,1.]:
		post(-5.-width+width*.58*end,z,-1.97,2.17,1.36,masonry,STONE,8,1.143)


func moor(x:float,z:float,id:int) -> void:
	at(Vector3(x,-1.353,z),.132*id+.41)
	var wood:=historic or quarter in ["cove","cliff","jungle"]
	post(0.,.0,-.73,.116,1.086,OAK,TIMBER,9,1.231)
	block(.0,.241,.0,1.798,.631,6.341,PINE if wood else CHALK,TIMBER)
	for j in [-1.,1.]:
		bar(Vector3(.81*j,.506,2.7),Vector3(.0,.623,4.43),.481,iron)
		block(.884*j,.534,-.04,.146,.251,5.97,PITCH)
	var h:float=6.83+id*1.871+(3.132 if quarter in ["fort","gables"] else .0)
	post(.0,-.052,.46,h,.052,OAK if wood else IRON,TIMBER,6,.021)
	var tint:Color=[CHALK,FLAX,TERRACOTTA][id]
	if quarter in ["cliff","fort","masonry"]:tint=[TERRACOTTA,SPRUCE,CHALK][id]
	var a:=Vector3(.01,1.464,.0)
	var b:=Vector3(.01,h-.29,.0)
	var d:=Vector3(.01,1.768,-3.77)
	var lo:=a
	var hi:=b
	for k in 5:
		var p:=a.lerp(d,(k+1.)/5.)
		var q:=b.lerp(d,(k+1.)/5.)
		p.x+=.187*sin(PI*(k+1.)/5.)
		q.x+=.451*sin(PI*(k+1.)/5.)
		face(lo,hi,q,p,tint,SAIL)
		lo=p
		hi=q
	bar(a,d,.071,OAK)
	bar(b,Vector3(.0,.59,3.89),.019,SHALE)
	at(Vector3.ZERO)


func crate(p:Vector3,id:int) -> void:
	var tint:Color=[TERRACOTTA,COBALT,VERDE,OCHRE][id%4]
	if historic:tint=SPRUCE
	box(p+Vector3.UP*1.192,Vector3(6.386,2.34,2.563),tint,TIMBER if historic else METAL)
	for k in range(16 if fine else 6):
		var x:float=-3.017+k*(.401 if fine else 1.18)
		box(p+Vector3(x,1.223,1.329),Vector3(.068,2.289,.091),tint.darkened(.18),METAL)
	for y in [.129,2.241]:
		box(p+Vector3(0.,y,.0),Vector3(6.463,.131,2.682),iron,METAL)


func harbour_arm() -> void:
	post(.0,.0,-1.611,3.2,.836,PITCH,METAL,8,.471)
	block(.0,3.813,.0,1.966,1.342,2.67,iron)
	front(.0,3.917,1.351,1.351,.66,GLASSY,GLASS,.411)
	var boom:=Vector3(.0,9.771,6.492)
	var crown:=Vector3(.0,7.267,-1.39)
	bar(Vector3(.0,3.756,.641),boom,.234,iron)
	bar(Vector3(.0,4.113,-1.014),crown,.178,iron)
	bar(crown,boom,.06,PITCH)
	bar(boom,Vector3(.0,2.516,boom.z),.053,PITCH)
	block(.0,2.311,boom.z,.432,.463,.424,OCHRE)


func fittings() -> void:
	match fixture:
		"prayer","textiles","lanterns","cables","flowers":
			overhead()
		"parasols","umbrellas","awnings":
			for i in 6:
				var x:float=-boulevard-2.644-(i%2)*1.15
				var z:float= -13.814-i*4.143
				if section=="sheds" and z> -23.:continue
				if harbour:x=boulevard+2.303
				umbrella(Vector3(x,.156,z),1.336+.18*(i%2),2.473+.374*(i%2),i)
		"boulevard","willows","pergola","arcades","arches":
			pergola()
		"fountains":
			if section!="sunken":basin()
		"columns":
			if section!="axial" and section!="courtyard":
				colonnade()
		"acacia":
			acacias()
		"walkways":
			if not harbour and section!="mall" and not transit:skyway()
		"shelters":
			if section!="line":platform()
		"palms":
			if harbour:
				for j in 9:
					var p:=Vector3(-4.391,.074,-28.-j*3.441)
					for k in 3:
						box(p+Vector3(1.-.834*k,.287,.0),Vector3(.34,.573,1.713),dye(PINE),TIMBER)


func umbrella(p:Vector3,r:float,h:float,i:int) -> void:
	var hub:=p+Vector3.UP*h
	var edge:=hub+Vector3.RIGHT*r-Vector3.UP*.531
	tube(p,hub,.047,iron,TIMBER,6)
	var colour:Color=[OCHRE,VERDE,LACQUER,COBALT][i%4]
	for k in 10:
		var a:=TAU*(k+1.)/10.
		var end:=hub+Vector3(r*cos(a),-.531,r*sin(a))
		var tint:=colour if k%2 else FLAX
		face(hub,hub,edge,end,tint,SAIL)
		face(edge,end,end-Vector3.UP*.174,edge-Vector3.UP*.174,tint,SAIL)
		edge=end
	tube(p+Vector3.UP*.826,p+Vector3.UP*.921,.638,PINE,TIMBER,9)


func overhead() -> void:
	var r:=boulevard+2.174
	var interval:=5.33 if fixture!="cables" else 8.742
	var first:= -12.451 if not harbour else -27.495
	var height:=8.06 if transit else 6.772
	if section=="covered":height=5.796
	for n in range(5 if not harbour else 3):
		var z:=first-n*interval
		var y:float=height+n*.309+sin(n*1.63)*.72
		var stop:float=-r if not harbour else -4.15
		var start:=Vector3(stop,y+.563,z)
		var end:=Vector3(r,y,z-.46)
		for p in [start,end]:
			tube(Vector3(p.x,.0,p.z),p+Vector3.UP*.363,.087,iron,TIMBER,6,.058)
			block(p.x,p.y,p.z,1.731 if fixture=="cables" else .23,.131,.116,iron)
		if fixture=="cables":
			for k in 3:
				var height2:float=height+(n+.983)*.309+sin((n+1)*1.63)*.72
				var x:=r-.616+k*.608
				var mid:=Vector3(x,(y+height2)*.5-.647,z-interval*.5)
				bar(Vector3(x,y,z),mid,.038,DARK)
				bar(mid,Vector3(x,height2,z-interval),.038,DARK)
		var old:=start
		for j in 18:
			var u:float=(j+1.)/18.
			var p:=start.lerp(end,u)-Vector3.UP*sin(u*PI)*.872
			bar(old,p,.037,DARK)
			if fixture in ["lanterns","flowers"] and j%3==1:
				var dyeing:=LACQUER if fixture=="lanterns" else GARDEN
				post(p.x,p.z,p.y-.691,p.y-.122,.32,dyeing,TIMBER,7,.24)
				post(p.x,p.z,p.y-.11,p.y+.03,.153,IRON,METAL,7)
				post(p.x,p.z,p.y-.616,p.y-.562,.336,GOLD,LAMP,7,.329,.34)
			elif fixture in ["prayer","textiles"]:
				var cloth:Color=[LACQUER,FLAX,COBALT,Color("db9d21"),VERDE,WHITE][(j+n)%6]
				var length:=.327 if fixture=="prayer" else .621
				var drop:=Vector3(.08,-length,.142)
				face(old,p,p+drop,old+drop,cloth,SAIL)
			old=p


func colonnade() -> void:
	var x:float=boulevard+2.58 if harbour else -boulevard-2.58
	for i in 8:
		var z:float=-13.8-i*3.924
		block(x,.557,z,1.02,.842,1.02,masonry)
		post(x,z,.946,4.67,.283,CHALK,STONE,8,.241)
		block(x,4.863,z,.881,.432,.881,masonry)
		post(x,z,5.087,5.704,.218,GOLD,LAMP,8,.391)
		post(x,z,5.694,5.936,.427,iron,METAL,8,.064)


func pergola() -> void:
	var span:float=clampf(setback_m+1.931,2.477,6.117)
	var x:float=boulevard+2.13 if harbour else -boulevard-2.521
	var side:=1. if harbour else -1.
	var h:=3.926 if fixture in ["arcades","arches"] else 3.141
	var tint:=dye(VERDE,.221)
	var z:float=-20.384 if quarter=="stone" else -16.72
	for i in 7:
		var d:float=z-i*3.337
		post(x,d,.14,h,.143 if fixture!="arcades" else .236,CHALK if fixture in ["arcades","arches"] else iron,TIMBER,7)
		block(x,h,d,.45,.31,.45,masonry)
		if i<6:
			block(x,h+.131,d-1.66,.216,.286,3.381,dye(iron,.074))
			if fixture in ["arcades","arches"]:
				var last:=Vector3(x,h-1.13,d)
				for k in 7:
					var theta:=PI*(k+1.)/7.
					var b:=Vector3(x,h-1.13+1.211*sin(theta),d-1.67*(1.-cos(theta)))
					bar(last,b,.247,CHALK)
					last=b
				block(x+.5*span*side,h+.129,d-1.66,span,.241,3.437,TERRACOTTA,TILES)
			else:
				for j in 4:
					var delta:=d-.836*j
					block(x+.5*span*side,h+.281,delta,span+.41,.149,.138,iron,TIMBER)
					if j%2:
						var a:=Vector3(x,h+.291,delta)
						box(a,Vector3(1.38,.413,1.379),dye(tint,.29),LEAF)


func acacias() -> void:
	for j in 4:
		var x:float=-boulevard-3.13-setback_m*.518
		var z:float=-24.102-7.711*j
		if section=="banks":x-=2.18
		var h:=real(4.414,7.197)
		var trunk:=Vector3(x,h,z)
		tube(Vector3(x,.081,z),trunk,.276,OAK,TIMBER,7,.131)
		for k in 8:
			var theta:=k*TAU/8.
			var r:=real(1.8,3.3)
			var crown:=trunk+Vector3(cos(theta)*r,real(.811,1.774),sin(theta)*r)
			tube(trunk-Vector3.UP*.96,crown,.113,PINE,TIMBER,6,.047)
			var a:=crown+Vector3.UP*real(.16,.573)
			tube(crown,a,1.918,dye(IVY,.262),LEAF,7,1.371)
			tube(a,a+Vector3.UP*.374,1.371,dye(GARDEN,.251),LEAF,7,.411)


func municipal() -> void:
	if info.broadcast:
		# In the 2019 edition a microwave relay and outside-broadcast
		# lines occupy the roof. Cross-braced construction casts a real
		# lattice shadow, the small dishes have independent pitch.
		var x:=apron+6.78
		var y:=6.12 if quarter in ["jetty","cart","cove","jungle"] else 11.87
		if quarter in ["slab","tower"]:y+=6.22
		var base:=Vector3(x,y,-14.541)
		var top:=base+Vector3.UP*8.23
		post(x,base.z,.0,y+.17,.206,IRON,METAL,6)
		for k in 3:
			var theta:=k*TAU/3.
			var next:float=theta+TAU/3.
			var a:=Vector3(cos(theta),.0,sin(theta))*.717
			var b:=Vector3(cos(next),.0,sin(next))*.717
			bar(base+a,top+a*.39,.066,iron)
			for j in 7:
				var u:=j/7.
				var v:float=u+1./7.
				var left:Vector3=base.lerp(top,u)+(a if j%2 else b)*(1.-u*.61)
				var right:Vector3=base.lerp(top,v)+(b if j%2 else a)*(1.-v*.61)
				bar(left,right,.047,iron)
		for k in 3:
			var a:=top-Vector3.UP*(.862+1.814*k)
			var b:=a+Vector3(-.471,.21,.607)
			tube(a,b,.177,CHALK,METAL,8,.761)
			tube(b,b+Vector3.UP*.061,.754,GLASSY,METAL,8,.671)
		for j in 5:
			post(x,base.z,y+7.91+.547*j,y+8.487+.547*j,.121,CHALK if j%2 else LACQUER,METAL,5)
	elif quarter in ["tower","slab","stone","works","masonry"]:
		# Modern island. Angled photovoltaic shelter, controller and cable.
		var x:=boulevard+2.406
		var z:=12.661
		if section=="line":z=-46.71
		for k in 2:
			var d:=z-k*3.077
			post(x,d,.145,3.416,.061,iron,METAL)
			bar(Vector3(x,.361+2.321,d),Vector3(x-.791,3.241,d),.084,iron)
			box(Vector3(x,3.384,d),Vector3(2.316,.109,3.058),COBALT,METAL,.0,Basis(Vector3.BACK,.17))
			for j in [-1.,.0,1.]:
				block(x+j*.762,3.459+j*.13,d,.046,.088,3.134,CHALK)
			block(x-.56,.976,d,.39,1.626,.444,CHALK)
			block(x-.631,1.164,d+.233,.27,.421,.077,DARK)
			block(x-.631,1.331,d+.296,.197,.079,.034,GLINT,LAMP,.26)



func _islands() -> void:
	# A second quay across the sound. Narrow ochre gables cluster
	# around a patinated spire with an open lantern.
	var copper:=Color("436e68")
	var stones:=[Color("d49755"),Color("b96033"),Color("b88360"),Color("dcab67"),Color("dcceaf")]
	for i in 14:
		var z:=20.-8.032*i
		var x:= -92.+.13*z
		at(Vector3(x,.24,z),1.429)
		block(.0,-1.03,-8.,8.31,2.09,22.745,GREY)
		block(.0,.02,2.719,8.38,.33,.43,CHALK)
		var h:=float([9.,16.,13.,11.,13.,15.,16.,12.,16.,20.,17.,12.,13.,11.][i])*.91
		var tint:Color=stones[(i+i/3)%stones.size()]
		block(0.,h*.5,-5.43,8.12,h,10.58,tint,PLASTER)
		block(0.,h,-5.43,8.457,.31,11.,CHALK)
		var top:=copper if i%3!=1 else TERRACOTTA
		roof(Vector3(.0,h+.17,-5.38),8.625,11.43,2.916,top)
		face(Vector3(-4.01,h,.097),Vector3(4.01,h,.097),Vector3(.07,h+2.964,.097),Vector3(-.07,h+2.964,.097),tint)
		if i%2==1: block(-1.88,h+1.186,-2.113,.627,3.34,.816,tint)
		for j in range(3):
			if fine or i%2==0:
				for k in int(h/3.15):
					front(-2.532+j*2.532,1.271+3.182*k,-.117,1.13,1.736,DARK,CITY,2.1)
	at(Vector3(-108.,.0,-32.89))
	block(.0,12.,.0,10.,24.,10.,Color("8c4333"))
	for y in [22.35,24.]:block(.0,y,.0,10.791,.42,10.791,copper)
	post(0.,.0,24.,30.,6.717,copper,STONE,8,2.75)
	for i in 8:
		var a:=TAU*i/8.
		post(cos(a)*2.32,sin(a)*2.32,29.9,34.26,.256,IRON,METAL,6)
	post(.0,.0,34.1,37.,3.232,copper,STONE,8,2.22)
	post(.0,.0,36.947,51.,2.283,copper,STONE,8,.126)
	post(.0,.0,50.1,52.41,.136,GOLD,METAL,6)
	at(Vector3.ZERO)


func _bonded_wharf() -> void:
	# Red brick bonded warehouses. Stone ties, wood loading doors and
	# timber hoist rails above the galleries survive the change of era.
	jetty(-4.99,-39.,19.86,27.571)
	at(Vector3(-15.,.0,-39.))
	var wall:=Color("a3482c")
	block(.0,4.118,.0,15.232,8.22,22.324,wall,STONE)
	roof(Vector3(.0,8.232,.0),15.81,22.933,2.126,SHALE)
	face(Vector3(-7.67,8.183,11.182),Vector3(7.67,8.183,11.182),Vector3(.028,10.243,11.182),Vector3(-.028,10.243,11.182),wall,STONE)
	for f in range(2):
		var y:=4.042*f
		block(.0,y+.293,11.08,15.488,.282,.617,CHALK)
		for j in range(-2,3):
			var x:=j*2.954
			front(x,y+2.08,11.181,1.634,2.74,PITCH)
			front(x,y+1.832,11.212,1.472,2.158,OAK,TIMBER)
			block(x,y+3.519,11.237,1.816,.246,.286,CHALK)
			block(x-1.386,y+2.,11.24,.468,4.29,.468,wall.darkened(.061),STONE)
		for s in [-1.,1.]:
			for k in range(7):
				block(7.7*s,y+2.,-9.+k*3.,.416,3.72,.592,wall)
				block(7.648*s,y+2.,-7.5+k*3.,.18,2.361,1.179,PITCH)
	block(.0,8.616,11.803,.287,.351,4.391,IRON)
	wire(Vector3(.0,8.548,13.947),Vector3(.0,3.712,13.947),.114,.049,DARK)
	for j in 2:
		at(Vector3(-24.,.0,-31.-17.*j),-.673)
		if historic:
			harbour_arm()
		else:
			for s in [-1.,1.]:
				post(s*1.6,-.72,-1.876,12.3,.337,LACQUER,METAL,8)
			block(.0,11.89,.0,3.731,1.979,3.761,LACQUER)
			block(.0,13.476,7.,.613,.877,23.11,LACQUER)
			post(.0,-.72,12.,18.731,.338,CHALK,METAL)
			for s in [-1.,1.]:
				wire(Vector3(.0,18.62,-.72),Vector3(.0,13.571,7.+s*10.),.746,.109,DARK)
			wire(Vector3(.0,13.381,17.73),Vector3(.0,6.287,17.73),.2,.058,DARK)
	at(Vector3.ZERO)


func _harbour_mouth() -> void:
	# The fort on the rocky point opposite the seafront.
	at(Vector3(-102.,-.27,-63.),.785)
	var sandstone:=Color("b59562")
	block(-22.,-1.,-2.,94.,3.78,33.028,sandstone.darkened(.278))
	for j in 11:
		post(19.-6.*j,14.+4.27*sin(1.721*j),-1.37,1.071+1.428*cos(.737*j),7.,GREY,STONE,7,3.721)
	block(.0,4.07,.0,44.,7.16,22.,sandstone)
	for k in range(-4,5):
		front(k*4.789,5.726,11.024,1.533,.93,DARK)
		block(k*4.789,8.183,10.31,3.452,1.227,1.56,sandstone)
	for x in [-19.,19.]:
		post(x,8.,.83,9.576,7.48,sandstone,STONE,7,5.291)
		post(x,8.,9.534,10.232,5.66,CHALK,STONE,7)
	post(6.48,4.16,7.432,25.9,3.144,CHALK,STONE,13,2.437)
	post(6.48,4.16,25.39,26.61,3.167,IRON,METAL,13)
	post(6.48,4.16,26.562,29.018,2.009,GOLD,BEACON,13,1.997)
	post(6.48,4.16,28.976,31.03,2.563,RED,METAL,13,.273)
	at(Vector3.ZERO)


func _river_estates() -> void:
	# Timber houses standing above the high water mark.
	for i in 7:
		var z:=.462-8.973*i
		at(Vector3(-48.,.441,z),PI*.5)
		var wall:=Color("dad8be") if i%2 else Color("c6b38a")
		var h:=6.777+(i%3)*1.738
		block(.0,h*.5,-6.,8.942,h,11.3,wall,TIMBER)
		roof(Vector3(.0,h,-5.348),9.029,13.432,4.64,PITCH)
		face(Vector3(-4.42,h,.733),Vector3(4.42,h,.733),Vector3(.036,h+4.49,.733),Vector3(-.036,h+4.49,.733),wall,TIMBER)
		for j in [-1.,.0,1.]:
			for y in [2.173,5.422]:front(j*2.863,y,-.326,1.483,2.234,VERDE)
			block(j*3.812,3.281,1.427,.167,6.476,.203,CHALK)
		block(.0,3.614,.472,8.521,.279,2.326,CHALK)
		block(.0,6.421,.472,8.521,.277,2.326,PITCH)
	at(Vector3.ZERO)


func _causeway() -> void:
	# A line of breakers and a second service wharf in the distance.
	block(-56.,-1.08,-106.,92.,2.742,11.8,Color("a08b73"))
	for j in 7:
		var x:float= -47.-j*7.
		post(x,-102.,-1.946,1.71+cos(j),5.526,GREY,STONE,6,2.147)
		block(x,2.398,-106.,5.764,4.164,6.91,CHALK)
		roof(Vector3(x,4.538,-106.),6.03,7.64,1.643,Color("847457"))

