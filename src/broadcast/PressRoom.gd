extends "res://src/broadcast/Furniture.gd"
## An editor works under a pool of green light in the projection room.
## A brass Morse sounder and the wire feed share the outer end of the desk.
const CLOCK := Vector3(.69,.118,-.971)
const REEL := Vector3(-.684,.111,-.686)
const WIRE := Vector3(.433,TABLE+.121,.233)


func compose() -> void:
	block(0,-.33,-1.857,6.4,3.42,.15,Color("293b36"))
	for i in 6:
		var x := (i-2.5)*.776
		block(x,.016,-1.594,.735,1.29,.014,Color("647986"),6)
		for j in 7: block(x-.36+j*.12,.016,-1.572,.012,1.256,.035,HIDE,METAL)
		for j in 8:
			block(x,.65-j*.18,-1.563,.746,.016,.025,Color("383f3a"),METAL)
		for j in 5:
			if random.randf()>.49:
				block(x-.238+j*.122,real(-.22,.23),-1.58,.103,.161,.004,Color("738c97"),6)
		for j in [-1.,1.]:
			block(x+.384*j,0,-1.561,.03,1.375,.067,dye(OAK),ASPHALT)
	for n in 34:
		var x := (n-16.5)*.141
		block(x,-.872,-1.102,.139,1.312,.098,dye(OAK,.26),ASPHALT)
		block(x-.069,-.872,-1.042,.011,1.288,.018,dye(OAK),ASPHALT)
	for y in [-.222,-.277]:
		block(0,y,-1.066,4.96,.037,.138,OAK,ASPHALT)
	block(0,-.237,-.992,4.96,.005,.016,GILT,METAL)
	for x in [-1.18,-.325,.326,1.123]:
		block(x,.216,-1.089,.122,1.322,.171,OAK,ASPHALT)
		for k in 7:
			block(x+float(k-3)*.014,.219,-.997,.008,1.32,.017,Color("8b5c32"),ASPHALT)
		for y in [-.158,.437]:
			block(x,y,-1.063,.191,.055,.172,GILT,METAL)
	# Tacks, receipts and angular shadows along the printer's wall.
	at(Vector3(.791,-.314,-.953),-.17)
	block(0,0,0,.722,.371,.046,Color("754d34"),ASPHALT)
	for i in 6:
		var x := -.264 + (i%3)*.239
		var y := -.066 if i>2 else .06
		box(Vector3(x,y,.03+i*.006),Vector3(.218,.146,.01),dye(CREAM,.27),PAINT,.5,Basis(Vector3.BACK,real(-.16,.14)))
		roll(Vector3(x,y+.044,.043+i*.006),.008,.006,GILT,METAL,8)
	at(Vector3.ZERO)
	clock(CLOCK,.215,true)
	projector()
	chair(Color("432e24"),OAK,.058)
	block(0,TABLE-.051,.416,2.47,.096,.631,OAK,ASPHALT)
	block(0,TABLE-.079,.749,2.47,.026,.073,Color("532c22"),ASPHALT)
	block(0,TABLE-.114,.753,2.47,.012,.04,GILT,METAL)
	block(.027,TABLE-.001,.347,.667,.002,.391,GILT,METAL)
	block(.027,TABLE,.347,.656,.003,.379,Color("2e3f35"))
	notes(Vector3(.069,TABLE+.002,.38),-.176,13)
	notes(Vector3(.408,TABLE+.002,.488),.19,11)
	mug(Vector3(-.384,TABLE,.435),CREAM,VERDE)
	lamp()
	receiver()
	sounder()


func receiver() -> void:
	at(Vector3(-.242,TABLE,.313),-.18)
	for i in 3:
		post(0,0,i*.006,(i+1)*.006,.061-.006*i,HIDE if i!=2 else GILT,METAL,28)
	post(0,0,.018,.191,.009,GILT,METAL,16)
	post(0,0,.045,.09,.014,HIDE,METAL,12)
	for i in 6:post(0,0,.027+.023*i,.031+.023*i,.012,GILT,METAL,12)
	loop(Vector3(0,.255,0),Vector3(.066,0,0),Vector3(0,.066,0),.0055,GILT)
	for i in 8:
		var a := i*PI*.25
		var v := Vector3(cos(a),sin(a),0)
		tube(Vector3(0,.255,0)+.046*v,Vector3(0,.255,0)+.066*v,.002,HIDE,METAL)
	roll(Vector3(0,.255,0),.047,.03,HIDE,METAL)
	roll(Vector3(0,.255,.015),.044,.005,GILT,METAL)
	for i in range(-5,6):
		var w := sqrt(.037*.037-pow(i*.006,2.))
		block(0,.255+i*.006,.0189,w*2.,.004,.002,CARBON,METAL)
	block(.0,.255,.02,.011,.083,.003,GILT,METAL)
	roll(Vector3(0,.255,.021),.012,.002,HIDE)
	cable([Vector3(.028,.016,0),Vector3(.09,.004,-.059),Vector3(-.071,.004,-.125),Vector3(-.287,.001,-.122)],.0031,CARBON)
	at(Vector3.ZERO)


func lamp() -> void:
	at(Vector3(-.489,TABLE,.175),.27)
	post(0,0,0,.019,.101,GILT,METAL,21,.087)
	post(0,0,.019,.032,.075,HIDE,METAL,21,.046)
	post(0,-.027,.016,.343,.013,GILT,METAL,12)
	for side in [-1.,1.]:
		tube(Vector3(0,.274,-.027),Vector3(side*.112,.323,-.027),.006,GILT,METAL)
		tube(Vector3(side*.112,.323,-.027),Vector3(side*.112,.392,.029),.006,GILT,METAL)
		roll(Vector3(side*.112,.392,.027),.014,.026,GILT,METAL)
	# A rolled enamel shade around a long white bulb.
	for i in 20:
		var angle := i*.154-.01
		box(Vector3(.0,.382+sin(angle)*.073,.035+cos(angle)*.073),Vector3(.211,.009,.014),Color("197153"),GLASS,.5,Basis(Vector3.RIGHT,-angle))
	tube(Vector3(-.099,.383,.038),Vector3(.099,.383,.038),.019,WARM,LAMP,18)
	tube(Vector3(.065,.418,.022),Vector3(.065,.264,.023),.0018,GILT,METAL)
	post(.065,.023,.249,.268,.005,GILT,METAL,7)
	at(Vector3.ZERO)


func projector() -> void:
	at(REEL)
	block(.096,-.517,-.046,.811,.044,.544,OAK,ASPHALT)
	block(.023,-.301,-.031,.219,.383,.169,Color("232522"),METAL)
	block(.099,-.112,-.058,.15,.106,.115,Color("292824"),METAL)
	block(-.093,-.359,.017,.073,.132,.135,GILT,METAL)
	for n in 10:
		block(-.092,-.309-n*.011,.09,.062,.004,.015,HIDE,METAL)
	for c in [Vector3.ZERO,Vector3(.307,-.105,.0)]:
		bar(Vector3(0,-.294,-.12),c+Vector3(0,0,-.08),.046,HIDE,METAL)
		roll(c-Vector3(0,0,.03),.125,.041,Color("27221c"),METAL,32)
		roll(c,.141,.021,Color("937247"),METAL,36)
		roll(c+Vector3(0,0,.012),.133,.004,HIDE,METAL,36)
		roll(c+Vector3(0,0,.019),.022,.029,GILT,METAL,18)
		roll(c+Vector3(0,0,.039),.009,.018,CARBON,METAL,12)
	# Thread the projector. Two short loops go around the paired
	# rollers at the gate between the feed and take-up spools.
	var feed := [Vector3(.125,.049,-.018),Vector3(.161,-.043,-.018),Vector3(.118,-.092,-.018),
		Vector3(.119,-.157,-.018),Vector3(.186,-.221,-.018),Vector3(.242,-.211,-.018)]
	for i in range(1,feed.size()):
		var v: Vector3 = feed[i]-feed[i-1]
		var mid: Vector3 = (feed[i]+feed[i-1])*.5
		box(mid,Vector3(v.length(),.002,.032),Color("4c3521"),0,.5,Basis(Vector3.BACK,atan2(v.y,v.x)))
		if i in [1,3,4]:
			roll(feed[i],.019,.056,HIDE,METAL,16)
			roll(feed[i]+Vector3(0,0,.029),.009,.009,GILT,METAL,12)
			block(feed[i].x-.037,feed[i].y,-.043,.083,.024,.032,Color("383334"),METAL)
	meter(Vector3(.015,-.396,.058),.154,.097,GILT)
	tube(Vector3(.106,-.226,-.011),Vector3(.241,-.226,-.011),.046,GILT,METAL,18)
	block(.274,-.462,.041,.185,.073,.198,OAK,ASPHALT)
	for i in 3:
		post(.197,.045,-.415+i*.015,-.401+i*.015,.109,STEEL,METAL,21)
	at(Vector3.ZERO)


func sounder() -> void:
	at(WIRE)
	block(0,-.098,0,.206,.046,.171,OAK,ASPHALT)
	block(0,-.073,0,.181,.008,.152,GILT,METAL)
	for j in range(-1,2):
		var x := j*.067
		post(x,.015,-.071,-.018,.023,HIDE,METAL,14)
		for i in 10:
			var y := -.067+i*.0046
			post(x,.015,y,y+.003,.0246,Color("ac6936"),METAL,12)
		post(x,.015,-.016,-.012,.028,GILT,METAL,18)
		post(x,.015,-.013,.005,.006,CARBON,METAL)
	block(.067,-.022,-.033,.012,.091,.018,GILT,METAL)
	block(.037,.03,-.05,.192,.012,.043,CARBON,METAL)
	block(.037,.029,.007,.187,.007,.031,CREAM)
	# Paper tape feed, guide rolls and clockwork winding key.
	for z in [.035,-.075]:
		roll(Vector3(-.061,.107,z),.094,.011,GILT,METAL)
		for i in 5:
			var d := Vector3(cos(i*TAU/5.),sin(i*TAU/5.),0)
			var die := Vector3(-.061,.107,z+.006)+.059*d
			roll(die,.022,.003,Color("50402b"),METAL,28)
			loop(die+Vector3(0,0,.002),Vector3(.023,.0,.0),Vector3(.0,.023,.0),.0022,STEEL,METAL,24)
			roll(Vector3(-.061,.107,z+.007)+.033*d,.0022,.004,STEEL,METAL,8)
		for radius in [.027,.087,.091]:
			loop(Vector3(-.061,.107,z+.0055),Vector3(radius,0,0),Vector3(0,radius,0),.002,Color("927043"),METAL,44)
	bar(Vector3(-.061,.107,.046),Vector3(-.013,.139,.055),.008,GILT,METAL)
	roll(Vector3(-.013,.139,.066),.006,.029,Color("582b19"),ASPHALT,12)
	block(-.055,.107,.06,.017,.002,.002,GILT,METAL)
	var path := [Vector3(.003,.144,-.021),Vector3(.051,.052,-.021),Vector3(.057,.038,-.021),Vector3(.141,.031,-.021)]
	for i in range(1,path.size()):
		var direction: Vector3 = path[i]-path[i-1]
		box((path[i]+path[i-1])*.5,Vector3(direction.length(),.001,.046),CREAM,PAINT,.5,Basis(Vector3.BACK,atan2(direction.y,direction.x)))
	for x in [.054,.116]:
		roll(Vector3(x,.027,-.017),.011,.083,Color("503f2b"),METAL)
	roll(Vector3(-.061,.107,-.02),.079,.086,CREAM)
	roll(Vector3(-.061,.107,.047),.014,.023,CARBON,METAL)
	for j in 6:
		var x := -.089+j*.035
		post(x,.062,-.062,-.041,.007,CREAM,METAL,9)
	at(Vector3.ZERO)


func spokes() -> void:
	for i in 5:
		var v := Vector3(cos(i*TAU/5.),sin(i*TAU/5.),0)
		bar(v*.013,v*.138,.021,Color("b3935e"),METAL)
		roll(v*.115+Vector3(0,0,.012),.005,.005,STEEL,METAL,7)
	loop(Vector3.ZERO,Vector3(.135,0,0),Vector3(0,.135,0),.015,GILT,METAL)
