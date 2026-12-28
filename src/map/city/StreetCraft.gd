extends "res://src/map/city/PlaceKit.gd"

## Units are metres above the pavement. Local +Z faces the street.
## The camera can walk around either flank of a landing.
const CRAFT := {
	"amber":"b76b29", "azure":"37799c", "black":"2c373c", "blue":"34567d",
	"brick":"964838", "cane":"ab7944", "chalk":"d7c8af", "clay":"ab6245",
	"copper":"538476", "cream":"e2c694", "crimson":"972530", "dark":"433c36",
	"fern":"527454", "forest":"224e3b", "gold":"c5902a", "green":"2b6654",
	"honey":"c18d4b", "indigo":"3f4f7b", "ink":"263a50", "ivory":"e1d8c5",
	"jade":"27786c", "lapis":"275795", "milk":"efebd6", "mint":"75a494",
	"ochre":"cc8338", "oxblood":"7c2824", "pine":"816443", "red":"b33b2a",
	"rose":"ba715f", "rust":"924f37", "saffron":"ce8a29", "sandstone":"c1986e",
	"slate":"526478", "stone":"998f87", "teal":"286e78", "terracotta":"be5d3b",
	"white":"e4dfd2"
}
const PLANK:=Color("866043")
const ROCK:=Color("988f83")
const TILE:=Color("b05937")
const BRASS:=Color("c39e58")
const WATERLINE:=Color("3d8193")
const PAPER:=Color("e4d5ae")
const NEAR:=.407
var paint:Color
var rim:Color
var soot:Color
var height:float
var profile_name:String
var accessory:String
var axis:float
var centre:Transform3D


func prepare(entry:Array,profile:Dictionary,high:bool,curb:float,frontage:float) -> void:
	info=profile
	historic=profile.archive
	harbour=profile.water
	fine=high
	sidewalk=frontage
	boulevard=curb
	random.seed=int(profile.seed)
	profile_name=entry[1]
	paint=Color(CRAFT[entry[2]])
	if historic:paint=paint.lerp(Color("7d674f"),.19)
	rim=IRON if paint.get_luminance()>.44 else PAPER
	soot=paint.darkened(.47)
	height=entry[3]
	accessory=entry[4]
	axis=-1. if harbour else 1.
	at(Vector3(-7.,0.,-2.7) if harbour else Vector3(curb+4.9,0.,-6.),-axis*PI*.5)
	centre=basis


func seat(p:Vector3,yaw:=0.) -> void:
	basis=centre*Transform3D(Basis(Vector3.UP,yaw),p)


func square(x:float,y:float,z:float,dx:float,dy:float,dz:float,c:Color,k:=STONE) -> void:
	block(x,y+dy*.5,z,dx,dy,dz,c,k)


func beam(x:float,y:float,z:float,xx:float,yy:float,zz:float,w:float,c:Color,k:=METAL) -> void:
	bar(Vector3(x,y,z),Vector3(xx,yy,zz),w,c,k)


func pipe(x:float,y:float,z:float,xx:float,yy:float,zz:float,w:float,c:Color,k:=METAL,n:=6) -> void:
	tube(Vector3(x,y,z),Vector3(xx,yy,zz),w,c,k,n)


func band(x:float,y:float,z:float,r:float,thick:float,c:Color,vertical:=true,n:=12) -> void:
	var start:=Vector3(x+r,y,z)
	for i in n:
		var a:=TAU*(i+1)/n
		var edge:=Vector3(x+r*cos(a),y+(r*sin(a) if vertical else 0.),z+(0. if vertical else r*sin(a)))
		bar(start,edge,thick,c,METAL)
		start=edge


func bench(x:float,z:float,length:float,wood:Color,backed:=true) -> void:
	for s in [-1.,1.]:
		block(x+s*length*.363,.233,z,.09,.466,.44,IRON,METAL)
		if backed:beam(x+s*length*.363,.313,z-.178,x+s*length*.363,.898,z-.269,.073,IRON)
	for j in 3:
		block(x,.484,z+.15*(j-1),length,.068,.139,wood)
	if backed:
		for j in 2:block(x,.695+j*.16,z-.244-.025*j,length,.132,.066,wood)


func stairs(w:float,y:float,n:int,z:float,reach:float,c:Color) -> void:
	for j in n:
		square(0.,0.,z+reach*(j+.5)/n,w+.08*j,y*(n-j)/n,reach/n+.012,c)


func railing(x1:float,z1:float,x2:float,z2:float,h:float,c:Color,n:=4,y:=0.) -> void:
	for i in n+1:
		var f:=float(i)/n
		var x:=lerpf(x1,x2,f)
		var z:=lerpf(z1,z2,f)
		square(x,y,z,.061,h,.061,c,METAL)
	for k in [.46,1.]:beam(x1,y+h*k,z1,x2,y+h*k,z2,.068,c)


func light(x:float,y:float,z:float,r:float,tone:=GOLD) -> void:
	post(x,z,y-.71*r,y+1.12*r,r*.59,tone,LAMP,6,r,.293)
	post(x,z,y+1.12*r,y+1.97*r,r*1.33,IRON,METAL,6,r*.24)
	post(x,z,y-r,y-r*.62,r*.48,IRON,METAL,6,r*.83)


func sphere(x:float,y:float,z:float,r:float,c:Color,kind:=STONE) -> void:
	var n:=4 if fine else 3
	for j in n:
		var a:=PI*float(j)/n-PI*.5
		var b:=PI*float(j+1)/n-PI*.5
		post(x,z,y+r*sin(a),y+r*sin(b),maxf(.001,r*cos(a)),c,kind,8,maxf(.001,r*cos(b)))


func canopy(x:float,z:float,y:float,r:float,rise:float,c:Color,edges:int,second:Color,lip:=.196,tip:=.083) -> void:
	for i in edges:
		var angle:=TAU*(i-.5)/edges
		var a:=Vector3(cos(angle),0.,sin(angle))
		var b:=Vector3(cos(angle+TAU/edges),0.,sin(angle+TAU/edges))
		var center:=Vector3(x,y,z)
		var top:=center+Vector3.UP*rise
		var left:=center+a*r
		var right:=center+b*r
		var colour:=c if i%2==0 else second
		face(left,right,top+tip*b,top+tip*a,colour,EAVE)
		face(top+tip*a,top+tip*b,right,left,colour.darkened(.23))
		face(left-Vector3.UP*lip,right-Vector3.UP*lip,right,left,colour)
		if fine:bar(left,top+a*tip,.055,colour.darkened(.34))


func pitched(y:float,rise:float,w:float,d:float,cover:Color,ends:Color,bevel:=.14) -> void:
	for s in [-1.,1.]:
		for edge in [-1.,1.]:
			beam(0.,y+rise,d*edge,s*w,y,d*edge,bevel,rim)
		var a:=Vector3(s*w,y,d)
		var b:=Vector3(0.,y+rise,d)
		var c:=Vector3(0.,y+rise,-d)
		var e:=Vector3(s*w,y,-d)
		face(a,b,c,e,cover,EAVE)
		face(e,c,b,a,cover.darkened(.3))
		block(w*s,y,-.01,.13,.177,d*2.,rim)
	for side in [-1.,1.]:
		var z:float=(d-.14)*side
		face(Vector3(-w*side,y,z),Vector3(0.,y+rise,z),Vector3(w*side,y,z),Vector3(-w*side,y,z),ends)
	block(0.,y+rise,0.,.186,.186,d*2.+.158,cover.darkened(.28))


func dial(x:float,y:float,z:float,r:float) -> void:
	pipe(x,y,z-.048,x,y,z+.052,r*1.146,IRON,METAL,16)
	pipe(x,y,z+.047,x,y,z+.073,r,PAPER,LAMP,16)
	for j in (12 if fine else 4):
		var t:=TAU*j/(12. if fine else 4.)
		beam(x+r*.721*sin(t),y+r*.721*cos(t),z+.09,x+r*.884*sin(t),y+r*.884*cos(t),z+.09,.046,IRON)
	beam(x,y,z+.092,x-r*.38,y+.27*r,z+.092,.072,DARK)
	beam(x,y,z+.101,x+r*.22,y+.71*r,z+.101,.05,DARK)


func crate(x:float,z:float,y:float,colour:Color,w:=.734) -> void:
	block(x,y+w*.39,z,w,w*.78,w*.813,colour)
	for e in [-1.,1.]:
		block(x,y+w*.39,z+w*.412*e,w,.068,.045,IRON)
		block(x+e*w*.418,y+w*.39,z,.051,w*.828,w*.868,colour.lightened(.11))
	if fine:beam(x-w*.43,y+.05,z+w*.436,x+w*.43,y+w*.73,z+w*.436,.064,CHALK)


func waiting_table(x:float,z:float,col:Color) -> void:
	post(x,z,0.,.08,.32,IRON,METAL,8,.19)
	post(x,z,.042,.78,.059,IRON,METAL)
	post(x,z,.77,.86,.48,col,STONE,12)
	for j in 2:
		post(x-.22+.412*j,z,.86,.99,.071,WHITE)
	for s in [-1.,1.]:
		var a:float=x+.68*s
		block(a,.26,z,.28,.52,.39,IRON)
		block(a,.497,z,.39,.084,.4,col)
		block(a+s*.166,.761,z,.064,.468,.392,col)


func fish_boat(length:float,beam_width:float,lo:float,depth:float,hull:Color,paddle:=false) -> void:
	for s in [-1.,1.]:
		var old_a:=Vector3.ZERO
		var old_b:=Vector3.ZERO
		for i in 11:
			var t:float=(i-5.)/5.
			var d:float=(.038+pow(1.-t*t,.72)*.962)*beam_width*s
			var a:=Vector3(length*t,lo+depth*(1.+.41*pow(t,4)),d)
			var b:=Vector3(length*t*.848,lo+.12*depth*t*t,.52*d)
			if i>0:
				face(old_a,a,b,old_b,hull)
				face(old_b,b,a,old_a,hull.darkened(.29))
				bar(a,old_a,.08,rim)
			old_a=a
			old_b=b
	for i in range(-1,2):
		block(i*.38*length,lo+depth*.827,.0,.196,.063,beam_width*(1.63 if i!=0 else 1.846),PLANK)
	if paddle:
		beam(-length*.79,lo+1.13*depth,-beam_width*.47,length*.78,lo+1.13*depth,beam_width*.42,.068,PLANK)
		block(-length*.641,lo+1.13*depth,-beam_width*.404,.614,.033,.203,rim)


func _staff(x:float,z:float,y:float,r:float) -> void:
	post(x,z,.0,y,r,IRON,METAL,8,r*.56)
	post(x,z,.0,.41,r*1.96,soot,METAL,8,r*1.41)
	post(x,z,.36,.469,r*1.6,BRASS,METAL,8)


func station_detail() -> void:
	# The camera sees the inland objects from the east side of the lot,
	# but approaches the pier from its west. Keep equipment on the near apron.
	seat(Vector3(.33*axis,0.,1.67))
	match accessory:
		"clock":
			_staff(1.77,0.,3.293,.079)
			dial(1.77,3.425,0.,.438)
		"lamp","lantern":
			_staff(1.927,0.,3.137,.078)
			beam(1.383,3.08,0.,2.45,3.08,0.,.07,IRON)
			light(2.341,2.744,0.,.19)
			light(1.487,2.744,0.,.19)
			if accessory=="lantern":
				for i in 5:
					var x:=.69*i-1.524
					var y:=3.081-.53*sin(PI*i/4.)
					post(x,.105,y-.371,y+.003,.163,RED,LAMP,8)
					block(x,y,.105,.244,.056,.268,DARK)
					block(x,y-.375,.105,.247,.072,.27,GOLD)
				wire(Vector3(-1.56,3.093,.105),Vector3(1.466,3.093,.105),.513,.042,DARK)
				_staff(-1.56,.105,3.274,.045)
		"flower","tulips","planter":
			for j in 2:
				var cx:float=(j*2.-1.)*1.361
				block(cx,.286,.002,1.644,.571,.645,PLANK)
				block(cx,.411,.002,1.69,.085,.683,IRON)
				for i in 6:
					var xx:=cx+(i-2.5)*.242
					var y:=real(.68,1.194)
					post(xx,.0,.49,y,.158,Color("426032"),LEAF,5,.065)
					if accessory!="planter":post(xx,.0,y-.083,y+.13,.09,RED if i%2==1 else GOLD,STONE,6,.132)
		"net","rig","pennants","sails":
			var y:=3.773 if accessory=="sails" else 2.627
			for s in [-1.,1.]:_staff(s*2.52,0.,y+.313,.055)
			wire(Vector3(-2.52,y,0.),Vector3(2.52,y,0.),.516,.03,IRON)
			if accessory=="sails":
				# Canvas is tied off against the outrigger. Keep a line of sight
				# through the boom, especially from the quay camera.
				var x:=1.745 if profile_name=="jib" else 1.267
				var a:=Vector3(2.511,y-.022,.0)
				var b:=Vector3(x,1.346,.124)
				var c:=Vector3(2.507,.748,.0)
				face(a,b,c,a,PAPER,SAIL)
				bar(a,b,.045,PLANK)
				wire(b,Vector3(-2.524,1.015,.0),.148,.018,IRON)
				if fine:
					for f in [.55,.67]:
						var l:=a.lerp(b,f)
						var r:=a.lerp(c,f)
						bar(l,r,.076,RED if profile_name=="bows" else paint,SAIL)
			elif accessory=="pennants":
				for i in 12:
					var xx:=-2.296+i*.418
					var top:=y-.515*(1.-xx*xx/6.35)
					var a:=Vector3(xx-.162,top,.0)
					face(a,Vector3(xx+.16,top,.0),Vector3(xx,top-.389,.116),a,pick([GOLD,RED,VERDE]))
			else:
				for i in range(-4,5):
					var xx:=i*.431
					var top:=y-.515*(1.-xx*xx/6.35)
					beam(xx,top,0.,xx-.432,.394,.12,.019,PLANK)
					beam(xx,top,0.,xx+.432,.394,.12,.019,PLANK)
				for i in 4:wire(Vector3(-2.125,.73+.397*i,.03),Vector3(2.104,.73+.397*i,.03),.245,.022,IRON)
		"bench":bench(-.41,0.,2.874,PLANK)
		"cafe":
			waiting_table(-1.18,.0,paint)
			waiting_table(1.16,.0,paint)
		"crate","crates","parcels":
			for j in 4:
				crate(-1.96+j*.81,0.,0.,PLANK if j%2==0 else CHALK)
				if j==1 or accessory!="parcels" and j==0:crate(-1.96+j*.81,0.,.588,paint)
		"baskets","basket","pots","metal","kegs":
			var colour:=IRON if accessory=="metal" else (TILE if accessory=="pots" else PLANK)
			for k in 5:
				var x:=.674*(k-2)
				var y:=real(.58,.956)
				post(x,.0,.0,y*.512,.25,colour,STONE,9,.322)
				post(x,.0,y*.512,y,.322,colour,STONE,9,.298 if accessory in ["kegs","baskets"] else .128)
				for lane in [.21,.73]:
					post(x,.0,y*lane,y*lane+.057,.307,IRON if accessory!="pots" else PAPER,STONE,9)
				if accessory=="baskets":post(x,.0,y,y+.14,.255,GOLD if k%2 else RED,STONE,8,.093)
		"kayak","canoe":
			for s in [-1.,1.]:square(s,0.,0.,.273,.284,.74,PLANK)
			fish_boat(2.38,.411,.247,.384,RED if accessory=="kayak" else PLANK,true)
		"tyres","buoys","belt":
			railing(-2.26,.0,1.907,.0,1.161,IRON)
			for k in range(-1,2):
				var col:=DARK if accessory=="tyres" else (RED if k%2==0 else GOLD)
				band(1.31*k,.713,.118,.392,.172,col)
				if accessory=="belt":
					for s in [-1.,1.]:
						block(1.31*k+.387*s,.713,.118,.187,.22,.196,CHALK)
						block(1.31*k,.713+.387*s,.118,.22,.193,.196,CHALK)
		"anchor":
			railing(-2.379,0.,2.14,0.,.953,IRON)
			pipe(0.,.374,.14,0.,2.14,.14,.096,IRON)
			band(.0,2.321,.141,.213,.101,IRON)
			block(.0,1.827,.14,1.245,.113,.137,IRON)
			for s in [-1.,1.]:
				beam(.0,.329,.139,s*.635,.638,.14,.162,IRON)
				beam(.635*s,.638,.14,s*.847,1.05,.14,.162,IRON)
				block(s*.847,1.05,.14,.355,.142,.225,IRON)
		"cycle":
			railing(-2.39,0.,2.04,.0,.835,IRON)
			for k in [-1.,1.]:
				var cx:float=k*1.046
				for s in [-1.,1.]:
					band(cx+.577*s,.35,.175,.348,.052,DARK)
					beam(cx+.577*s,.35,.175,cx+.268*s,.872,.175,.053,paint)
					beam(cx+.577*s,.35,.175,cx,.316,.175,.052,IRON)
					beam(cx,.316,.175,cx+.268*s,.872,.175,.045,paint)
				block(cx,.739,.174,.649,.04,.049,rim)
				block(cx-.258,.911,.174,.233,.063,.141,DARK)
				block(cx+.313,.927,.174,.086,.064,.422,IRON)
		"pipe","rails":
			railing(-2.286,.0,2.211,.0,1.02,IRON,6)
			if accessory=="pipe":
				for i in 3:pipe(-1.27,.124+i*.281,-.19,1.633,.124+i*.281,-.19,.13,paint,METAL,8)
		"box","news","poster","timetable","meter","books":
			_booth()
		"tile","fabric","surf":
			for k in 6:
				var x:float=.537*(k-2.5)
				var h:=real(1.435,2.031) if accessory!="tile" else .781
				var c:Color=pick([paint,BRASS,rim,RED,VERDE])
				if accessory=="surf":
					post(x,0.,.07,h,.235,c,STONE,8,.199)
					post(x,0.,h,h+.329,.199,c,STONE,8,.018)
				else:
					block(x,h*.5,.0,.517,h,.109,c)
					for j in 3:block(x,h*(j*.317+.164),.056,.418,.105,.028,PAPER if k%2 else IRON)
			if accessory=="fabric":
				for s in [-1.,1.]:_staff(1.773*s,.0,2.364,.047)
				block(.0,2.249,0.,3.566,.086,.102,PLANK)
				for k in 6:block(.537*(k-2.5),1.733,-.043,.517,1.019,.066,PLANK)
		"fountain","bell":
			post(0.,0.,0.,.331,.488,ROCK,STONE,10,.622)
			post(0.,0.,.331,1.266,.192,paint,STONE,8,.154)
			post(0.,0.,1.04,1.301,.111,BRASS,METAL,10,.484)
			post(0.,0.,1.307,1.386,.499,BRASS,METAL,10)
			sphere(0.,1.5,.0,.147,BRASS)
		"trolley":
			block(.0,.46,0.,2.74,.139,.752,PLANK)
			for x in [-.922,.922]:
				for s in [-1.,1.]:
					pipe(x,.244,.28*s,x,.244,.38*s,.224,IRON,METAL,8)
				crate(x,0.,.517,paint)
			beam(1.241,.462,.0,1.816,1.321,.0,.087,IRON)
	basis=centre


func _booth() -> void:
	if accessory=="box":
		block(1.48,1.184,-.022,.853,2.368,.817,RED)
		post(1.48,-.022,2.36,2.516,.628,RED,STONE,4,.392)
		for j in 6:
			for k in 3:
				front(1.48+(k-1)*.214,.539+j*.253,.401,.169,.211,GLASSY,GLASS)
		front(1.48,2.068,.413,.697,.163,WHITE,LAMP)
		return
	if accessory in ["poster","timetable","meter"]:
		_staff(-1.835,0.,2.63,.083)
		block(-1.835,1.96,0.,.864,1.251,.163,IRON)
		front(-1.835,1.962,.095,.746,1.103,CHALK)
		for j in 8:front(-1.835,1.595+j*.112,.104,.617,.029,paint)
		if accessory=="meter":
			block(.58,.869,.0,.716,1.736,.442,paint)
			block(.58,1.326,.0,.751,.579,.487,WHITE)
			dial(.58,1.329,.269,.25)
			wire(Vector3(.96,1.49,.0),Vector3(1.176,1.2,.0),1.137,.061,IRON)
		return
	for i in 2:
		var x:=1.343*(i-.5)
		block(x,.571,.0,1.186,1.142,.567,paint)
		block(x,1.159,.0,1.251,.087,.613,PLANK)
		for j in 8:
			var h:=real(.232,.434)
			block(x+(j-3.5)*.129,1.196+h*.5,.051,.105,h,.241,pick([RED,CHALK,BRASS,IRON,VERDE]))


func _star(x:float,y:float,z:float,r:float,count:int,c:Color) -> void:
	var mid:=Vector3(x,y,z)
	var prior:=mid+Vector3.UP*r
	for i in range(1,count*2+1):
		var a:=PI*i/count
		var p:=mid+Vector3(sin(a),cos(a),0.)*r*(.436 if i%2 else 1.)
		face(mid+Vector3.BACK*.239,prior,p,mid+Vector3.BACK*.239,c,METAL)
		face(mid+Vector3.FORWARD*.236,p,prior,mid+Vector3.FORWARD*.236,c,METAL)
		prior=p
