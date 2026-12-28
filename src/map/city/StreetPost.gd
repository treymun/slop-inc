extends "res://src/map/city/PlaceKit.gd"
## Street-level delivery of a bulletin. Dispatch and power share the
## city's actual clock and circuit. The camera and street stay navigable.

const OAK:=Color("72412b")
const COPPER:=Color("96552e")
const LINEN:=Color("dfc9a3")
const HONEY:=Color("cc8428")
const GRAPHITE:=Color("203041")
const DUSK:=Color("16466c")
const IVORY:=Color("e8ddca")
const BLUE:=Color("2069a8")
const SIGNAL_RED:=Color("b73423")
const WOOD:=30
const MONITOR:=35


func assemble(address:Dictionary,high:bool,curb:float) -> void:
	scheme(address)
	fine=high
	boulevard=curb
	var lateral:float=1. if harbour else -1.
	if address.architecture in ["tokyo","berlin"]:
		lateral=-1.
	var yaw:= -lateral*.771
	var x:float=lateral*(curb+4.272)
	var z:float=-5.716
	random.seed=int(info.seed)+6513
	var path:=preload("res://src/map/city/Approaches.gd").view(address)
	if not path.is_empty() and path[0] in ["souk","shelter","window","arcade","tea","veranda","ticket","souq","temple"]:
		# The newspaper bay belongs to the side of the station where
		# this street opens into a hall. Keep the public passage clear.
		recess(path[1],str(path[0]))
		return
	at(Vector3(x,.011,z),yaw)
	if historic:
		if harbour and section in ["slips","steps","bulk","sand"]:scales()
		elif harbour and fixture=="sails":post_boxes()
		elif section in ["covered","bazaar","mews","axial","fingers","line","mall","terraces","median"]:
			editor()
		else:post_boxes()
	elif address.broadcast:
		var gal:bool=quarter in ["tower","slab","stone","gables","masonry","works"]
		if gal and rise>0:
			location_truck()
		elif section in ["sand","banks","steps","mews","reefs","covered","bazaar","lighters"]:
			interview()
		else:
			dish_cart()
	elif address.architecture not in ["tokyo","berlin"]:
		# Some districts put the screens in storefronts rather than at
		# the stop. These bays double as waiting areas during outages.
		if quarter in ["tower","slab"] and section not in ["covered","mall"]:
			network()
		elif info.service_site or section in ["median","axial","fingers","terraces","sunken","line"]:
			directory()
		else:parking()


func recess(eye:Vector3,kind:String) -> void:
	var side:=1. if eye.z< -5.95 else -1.
	var x:=eye.x-(1.211 if harbour else -1.231)
	var distance:=2.013 if kind=="souk" else 2.71
	var h:=.157 if harbour or kind=="souk" else maxf(.153,eye.y-1.916)
	at(Vector3(x,h,-5.98+distance*side),PI if side>0 else .0)
	var frame:=OAK if historic else GRAPHITE
	for s in [-1.,1.]:
		post(s*.483,.0,.0,2.344,.055,frame,WOOD if historic else METAL,6)
	block(.0,1.721,.0,1.019,1.176,.16,frame)
	block(.0,1.113,.084,1.131,.123,.483,frame)
	if historic:
		front(.0,1.731,.085,.919,1.026,LINEN)
		front(.0,2.042,.092,.73,.119,COPPER)
		for k in 6:
			front(.0,1.876-.084*k,.093,.69-k*.04,.042,frame)
		for k in 3:
			block(.089,1.182+k*.031,.131,.396,.037,.364,LINEN)
	else:
		front(.0,1.756,.091,.931,.86,BLUE,MONITOR,.34)
		block(-.248,1.241,.099,.272,.061,.076,GOLD,LAMP,.43)
		if info.broadcast:
			block(.19,2.453,-.044,.57,.316,.283,CHALK,METAL)
			tube(Vector3(.171,2.424,.081),Vector3(.171,2.424,.364),.111,GRAPHITE,METAL,9,.147)
			block(.366,2.629,.073,.077,.044,.076,SIGNAL_RED,BEACON,.313)


func wheel(x:float,y:float,z:float,r:float,wooden:bool) -> void:
	var hub:=Vector3(x,y,z)
	var side:=Vector3(.087,0.,0.)
	if wooden:
		for k in 14:
			var a:=hub+Vector3(.0,cos(k*TAU/14.),sin(k*TAU/14.))*r
			var b:=hub+Vector3(.0,cos((k+1.)*TAU/14.),sin((k+1.)*TAU/14.))*r
			bar(a,b,.064,IRON)
			bar(hub,a,.033,OAK)
	else:
		tube(hub-side,hub+side,r,DARK,METAL,11)
	tube(hub-side*1.21,hub+side*1.21,r*(.16 if wooden else .514),BRONZE if wooden else CHALK,METAL,8)


func hand_cart() -> void:
	block(.0,.824,.0,1.696,.372,1.849,OAK,WOOD)
	for s in [-1.,1.]:
		wheel(.92*s,.556,.187,.546,true)
		block(.522*s,.651,.937,.086,.13,2.256,OAK,WOOD)
		post(.626*s,-.816,.0,.978,.062,IRON,METAL,6)
		block(.836*s,1.078,.0,.067,.497,1.878,OAK,WOOD)
	block(.0,.558,.187,1.97,.122,.119,IRON)


func scales() -> void:
	hand_cart()
	for i in 4:
		var x:=.471*(2*(i%2)-1)
		var z:=.431*(2*(i/2)-1)
		post(x,z,.96,1.864,.33,COPPER,WOOD,8,.381)
		for y in [1.23,1.737]:
			post(x,z,y,y+.086,.391,IRON,METAL,8)
	for i in 2:
		var x:=1.071+i*.829
		post(x,-.861,.0,2.368,.059,IRON,METAL)
	block(1.481,2.377,-.861,.947,.159,.132,IRON)
	post(1.482,-.859,1.196,2.367,.037,IRON,METAL)
	post(1.482,-.859,1.06,1.211,.241,BRONZE,METAL,8,.377)


func editor() -> void:
	hand_cart()
	for side in [-1.,1.]:
		post(.754*side,.421,.941,2.788,.052,OAK,WOOD)
		post(.754*side,-.797,.941,2.877,.052,OAK,WOOD)
		bar(Vector3(.748*side,1.943,.471),Vector3(.741*side,2.673,1.219),.087,OAK)
	block(.0,1.372,.658,1.671,.118,.728,BRONZE)
	for i in 7:
		var x:=(i-3.)*.357
		var tint:=LINEN if i%2 else (Color("883529") if info.warm else VERDE)
		box(Vector3(x,2.748,.0),Vector3(.363,.076,2.644),tint,SAIL,.5,Basis(Vector3.RIGHT,.063))
		block(x,2.562,1.319,.362,.239,.054,tint,SAIL)
	for k in 3:
		var x:float=.553*(k-1)
		var h:=real(.159,.427)
		block(x,1.419+.5*h,.672,.481,h,.588,LINEN)
		block(x,1.428+.5*h,.676,.091,h+.027,.591,OAK,WOOD)
		box(Vector3(x,1.717,-.311),Vector3(.516,.691,.036),IVORY,STONE,.47,Basis(Vector3.RIGHT,-.23))
		for j in 6:
			block(x,1.934-j*.064,-.219-j*.015,.349,.028 if j else .083,.016,IRON)
	block(-.661,2.213,.54,.259,.371,.217,GOLD,LAMP,.31)


func post_boxes() -> void:
	var tint:Color=SIGNAL_RED if info.left or info.region in ["jpn","can","nld","nor","prt","dnk"] else VERDE
	if quarter in ["masonry","slab","stone","gables"]:tint=Color("a9691c")
	if section in ["sheds","bulk","fingers","steps"]:tint=COPPER
	for j in (2 if rise>0 else 1):
		var x:=j*.841-.397
		post(x,.0,.0,.199,.439,IRON,METAL,9)
		post(x,.0,.182,1.776,.343,tint,METAL,10)
		post(x,.0,1.647,1.794,.419,tint,METAL,10,.437)
		post(x,.0,1.783,1.963,.416,tint,METAL,10,.113)
		block(x,1.323,.349,.395,.099,.049,DARK)
		block(x,1.428,.367,.481,.11,.136,tint,METAL)
		front(x,.841,.357,.291,.342,LINEN)
	post(-1.357,-.446,.0,3.174,.086,OAK,WOOD)
	block(-1.371,2.707,-.346,1.249,.812,.146,OAK,WOOD)
	front(-1.371,2.707,-.239,1.161,.742,LINEN)
	front(-1.371,2.862,-.236,.813,.117,IRON)
	for j in 3:front(-1.371,2.651-.087*j,-.232,.75-j*.096,.04,IRON)


func satellite(axis:Vector3,r:float) -> void:
	var lens:=axis+Vector3(-.229,.63,.589)*r
	var ax:=Vector3(.917,.0,.266)
	var ay:=Vector3(.184,.697,-.649)
	var shell:=BLUE if quarter in ["tower","works","masonry"] else SIGNAL_RED
	for k in 20:
		var u:=k*TAU/20.
		var v:float=(k+1.)*TAU/20.
		var a:Vector3=axis+(ax*cos(u)+ay*sin(u))*r
		var b:Vector3=axis+(ax*cos(v)+ay*sin(v))*r
		var c:=axis-Vector3(-.047,.122,.143)*r
		if k%5==0:bar(lens,a,.047,IRON)
		bar(a,b,.051,shell)
		face(c,a,b,c,IVORY if k%5 else CHALK,METAL)
	tube(lens,lens+Vector3(-.043,.117,.184),.139,GRAPHITE,METAL,8)
	tube(axis-Vector3.UP*.616,axis,.081,IRON,METAL,6)


func portable_camera(p:Vector3) -> void:
	var y:=p+Vector3.UP*1.698
	for i in 3:
		var dir:=Vector3(sin(i*TAU/3.),.0,cos(i*TAU/3.))
		tube(p+dir*.441,y,.039,CHALK,METAL,6,.056)
	box(y,Vector3(.371,.372,.692),GRAPHITE)
	tube(y+Vector3.BACK*.242,y+Vector3.BACK*.535,.161,DARK,METAL,8,.198)
	tube(y+Vector3.BACK*.534,y+Vector3.BACK*.553,.132,BLUE,GLASS,8)
	box(y+Vector3(-.081,.214,.264),Vector3(.106,.098,.12),RED,BEACON,.273)
	box(y+Vector3(.211,.129,-.328),Vector3(.221,.193,.175),IRON,METAL)
	bar(y,y+Vector3(-.16,-.259,-.597),.046,IRON)


func interview() -> void:
	var tint:=BLUE if not info.palms else SIGNAL_RED
	block(-.331,1.373,-.649,2.924,2.655,.133,GRAPHITE)
	front(-.33,1.373,-.566,2.842,2.542,tint,MONITOR,.314)
	for s in [-1.,1.]:
		post(-.32+1.496*s,-.656,.0,2.814,.047,CHALK,METAL)
		block(-.32+1.496*s,.038,-.655,.291,.086,1.349,IRON,METAL)
		post(-.32+1.496*s,-.656,2.742,2.989,.188,GRAPHITE,METAL)
		block(-.32+1.496*s,2.931,-.489,.413,.231,.123,WHITE,LAMP,.34)
	desk(Vector3(-.637,.0,.214))
	portable_camera(Vector3(.947,.0,1.116))


func desk(p:Vector3) -> void:
	for s in [-1.,1.]:
		var k:=p+Vector3(s*.52,.0,.0)
		tube(k,k+Vector3.UP*.931,.043,CHALK,METAL)
	box(p+Vector3.UP*.983,Vector3(1.361,.162,.836),GRAPHITE)
	box(p+Vector3(0.,.646,.268),Vector3(1.169,.486,.184),BLUE)
	box(p+Vector3(0.,.715,.372),Vector3(1.134,.062,.038),WHITE,NEON,.637)
	box(p+Vector3(.31,1.268,.156),Vector3(.562,.391,.081),DUSK,METAL,.2,Basis(Vector3.RIGHT,-.214))
	bar(p+Vector3(-.472,1.,.176),p+Vector3(-.293,1.391,.174),.038,GRAPHITE)


func dish_cart() -> void:
	block(-.632,.588,.0,1.974,.786,1.531,CHALK,METAL)
	block(-.65,.577,.0,1.988,.296,1.545,BLUE)
	block(-.65,.991,.0,2.041,.144,1.681,GRAPHITE,METAL)
	post(-.697,.0,1.084,3.917,.074,IRON,METAL)
	satellite(Vector3(-.697,3.76,.0),1.313)
	for i in 2:
		wheel(-1.53+1.811*i,.191,.0,.209,false)
		post(-1.48+1.794*i,-.666,.0,.256,.054,IRON,METAL)
	for k in 4:
		block(-1.038,.611-k*.064,.781,.461,.032,.012,GRAPHITE)
	post(1.582,-.43,.0,2.886,.047,CHALK,METAL)
	block(1.581,2.333,-.417,1.671,1.087,.104,GRAPHITE)
	front(1.582,2.318,-.351,1.552,.944,BLUE,MONITOR,.12)
	portable_camera(Vector3(.939,.0,.618))


func location_truck() -> void:
	at(Vector3(basis.origin.x,.011,-5.847),-1.388 if harbour else 1.388)
	block(.0,.41,.0,1.873,.341,5.014,GRAPHITE,METAL)
	block(.0,1.39,-.796,1.946,1.844,3.319,IVORY,PAINT)
	block(.0,1.24,1.511,1.894,1.573,1.622,IVORY,PAINT)
	block(.0,1.626,1.587,1.949,.712,1.668,GRAPHITE,METAL)
	block(.0,2.066,1.486,1.971,.191,1.963,CHALK,PAINT)
	block(.0,1.007,2.432,1.941,.447,.488,BLUE,PAINT)
	for s in [-1.,1.]:
		for z in [-1.457,1.394]:wheel(s*.951,.374,z,.363,false)
		block(.961*s,1.684,2.13,.078,.868,.086,CHALK)
		block(.984*s,1.291,-.573,.046,.463,3.738,BLUE,PAINT)
		block(.966*s,1.637,-.762,.053,.113,3.441,SIGNAL_RED)
		block(.963*s,.776,2.59,.414,.284,.182,IVORY,LAMP,.313)
		for z in [-1.843,1.984]:post(s*1.067,z,.0,.711,.067,IRON,METAL)
	block(.0,2.357,-.721,1.741,.169,2.748,GRAPHITE,METAL)
	post(.0,-1.116,2.37,4.887,.132,IRON,METAL)
	satellite(Vector3(.0,4.513,-1.116),1.217)
	post(.677,.343,2.326,4.011,.047,CHALK,METAL)
	block(.677,4.367,.343,.473,.664,.144,BLUE,METAL)
	for k in 4:block(.677,4.182+.121*k,.44,.369,.068,.049,IVORY,GARAGE)
	portable_camera(Vector3(-1.651,.0,-.581))


func network() -> void:
	var edge:=Color("294257")
	for i in 3:
		post(-1.717+i*1.716,-.431,.0,3.211,.053,IRON,METAL)
		if i==2:continue
		block(-.863+1.722*i,.441,-.41,1.626,.117,.677,edge,METAL)
		for j in 2:
			block(-.863+1.722*i,.662+j*.253,-.717,1.593,.135,.043,IRON)
	block(.0,3.131,.117,4.819,.123,2.463,edge,METAL)
	block(.0,3.011,1.337,4.829,.126,.046,GLINT,NEON,.631)
	block(.82,1.853,-.58,1.692,1.171,.122,GRAPHITE)
	front(.822,1.846,-.481,1.573,1.037,BLUE,MONITOR,.676)
	for j in 5:
		block(1.723,1.361+j*.107,.0,.278,.048,.612,IVORY)
	post(2.341,.0,.0,4.166,.056,CHALK,METAL)
	for y in [3.571,3.947]:
		post(2.341,.0,y,y+.316,.176,edge,METAL,9)
		post(2.341,.0,y+.022,y+.061,.181,GLINT,LAMP,9,.186,.563)


func directory() -> void:
	var slim:=quarter in ["cove","cliff","jetty","cart"]
	var shade:=VERDE if slim else Color("166183")
	block(.0,1.342,.0,1.186,2.683,.312,shade,METAL)
	front(.0,1.621,.179,.972,1.673,GREY,MONITOR,.381)
	block(.0,.63,.188,.882,.169,.161,IRON,METAL)
	for s in [-1.,1.]:
		post(1.18*s,.0,.0,.851,.078,IRON,METAL)
		post(1.18*s,.0,.687,.796,.081,WHITE)


func parking() -> void:
	for index in 3:
		var x:=index-1
		post(x,-.382,.0,.813,.037,IRON,METAL,6)
		post(x,.382,.0,.813,.037,IRON,METAL,6)
		block(x,.831,.0,.091,.071,.816,IRON,METAL)
	for j in (2 if rise else 1):
		var x:=j-.734
		var tint:=Color("963921") if j else BLUE
		wheel(x,.331,-.632,.332,true)
		wheel(x,.331,.61,.332,true)
		var stem:=Vector3(x,1.04,.639)
		var pedal:=Vector3(x,.352,.0)
		var seat:=Vector3(x,.938,-.277)
		bar(Vector3(x,.344,-.631),pedal,.046,tint)
		bar(Vector3(x,.344,-.631),seat,.046,tint)
		bar(pedal,seat,.061,tint)
		bar(pedal,stem,.059,tint)
		bar(seat,stem,.051,tint)
		bar(Vector3(x,.344,.629),stem,.058,GRAPHITE)
		block(x,1.047,.689,.476,.049,.071,IRON)
		block(x,.977,-.277,.179,.126,.281,GRAPHITE)

