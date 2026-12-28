extends "res://src/map/city/PlaceKit.gd"
## Frontages are built in local coordinates to fit the actual plot and grade.
## Far rows retain the roof profile and materials, with fewer fittings.
const TIMBER:=["ice","fjord","bryggen","chalet","flanders","copper","canal"]
const DRY:=["adobe","sahel","courtyard","persia","maghreb","tuff","gulf","cairo","levant","balkan","mesa"]
const EAST:=["machiya","shophouse","siam","newar","dzong","trade","bengal","raj"]
const PORCH:=["islands","tin","veranda","highland"]
const URBAN:=["brick","london","loft","sandstone","shanghai","deco","concrete","steppe","marble","east","yokohama"]
const WOOD:=30
const CERAMIC:=31
const THATCH:=32
const PLASTER:=33
const MILK:=Color("e6d7ac")
const TAR:=Color("383c41")
const PINE:=Color("75523a")
const RUSSET:=Color("8d3822")
const CAP:=Color("40585e")
const MOSS:=Color("346956")
const NAVY:=Color("193646")
const OXIDE:=Color("96472e")
const PLUM:=Color("733b36")
const LINEN:=Color("ebe5c6")


func frontage(w:float,serial:int,detail:bool,hero:bool) -> void:
	address_count+=1
	if not detail:
		afar(w,serial)
	elif style in TIMBER:
		timber(w,serial,hero)
	elif style in DRY:
		courtyard(w,serial,hero)
	elif style in EAST:
		eastern(w,serial,hero)
	elif info.region=="png" and (serial%3!=1 or hero):
		stilt_house(w,serial,hero)
	elif style in PORCH:
		veranda(w,serial,hero)
	elif style=="east" and info.region=="kor" and not historic:
		curtain_block(w,serial,hero)
	elif style in URBAN:
		industrial(w,serial,hero)
	else:
		arcade(w,serial,hero)


func afar(w:float,serial:int) -> void:
	var cold:=style in TIMBER
	var flat:=style in DRY
	var low:=style in PORCH or cold or historic
	var h:=real(4.9,8.71) if low else real(7.167,16.67)
	if style in ["ice","tin","sahel"]:h*=.581
	if style in URBAN and not historic and not harbour:h*=1.633
	var col:=Color("ad9584") if not flat else Color("beaa8a")
	if cold:col=pick([Color("964a34"),CHALK,Color("ba8041")])
	var roof:Color=pick([IRON,VERDE,PINE])
	block(0.,h*.5,-3.92,w-.067,h,7.829,dye(col,.22),WOOD if cold else STONE)
	var floors:=maxi(1,roundi(h/3.14))
	if absf(basis.origin.x)<33. and basis.origin.z> -36.:
		outside(w,w-.067,h,7.829,floors,col,roof,serial==0 and absf(basis.origin.z+10.212)<.01)
		for j in floors:
			var y:=h*(.5+j)/floors
			for k in 4:
				var x:float=(k-1.5)*w*.23
				var slot:=fposmod(.23*k+.097*j+.042*serial,.81)
				front(x,y,.021,w*.127,h*.561/floors,GLASSY,GLASS,slot)
				if fine:block(x,y-.293*h/floors,.09,w*.143,.143,.226,CHALK)
			if j>0:block(.0,y-h*.48/floors,.068,w,.164,.267,col.lightened(.15))
	else:front(.0,h*.561,.021,w*.916,h*.768,GLASSY,CITY,floors+.017*serial)
	if cold:
		gable(w+.036,h,h+minf(w*.4,3.47),8.,col,roof,MILK)
	else:
		block(.0,h,-4.,w+.179,.183,8.7,roof)
	if not flat and not cold:
		block(w*.285,h+.666,-3.,w*.356,1.31,3.287,roof)
		post(w*.285,-3.,h+1.3,h+3.61,.081,IRON,METAL,5)


func timber(w:float,serial:int,hero:bool) -> void:
	var ice:=style=="ice"
	var wood:=style in ["ice","fjord","bryggen","chalet"]
	var steep:=style in ["bryggen","flanders","canal"]
	var palette: Array=[Color("a13127"),Color("255665"),Color("d1933e"),Color("8c4031"),Color("c7c2ae")]
	var shine:Color=pick(palette)
	var trim:=MILK
	var roof:=Color("3e4346")
	var floors:=2
	var ridge:=3.423
	match style:
		"ice":
			floors=1 if serial%3 else 2
			shine=[Color("20738a"),Color("b74424"),Color("dab335"),Color("517355")][serial%4]
			ridge=2.383
		"fjord":
			floors=2+serial%2
			roof=pick([IRON,RUSSET,GREY])
		"bryggen":
			floors=3
			shine=[Color("962c20"),Color("a4412b"),Color("d18b2b"),Color("d8c3a1")][serial%4]
			roof=RUSSET
		"chalet":
			floors=2+serial%2
			shine=Color("714d39")
			roof=Color("5c473b")
			trim=Color("d9c79c")
			ridge=2.113
		"canal","flanders":
			floors=3+serial%2
			shine=pick([Color("6a392f"),Color("7d563e"),Color("494242")])
			ridge=2.481
		"copper":
			floors=3+serial%2
			shine=pick([Color("c69156"),Color("a96b4c"),Color("b7a897")])
			roof=VERDE
	var floor_h:=2.84 if wood else 3.139
	var top:=floors*floor_h+.296
	var width:=w*(.847 if ice else .98)
	var depth:=8.173
	var tint:=dye(shine,.134)
	outside(w,width,top,depth,floors,tint,trim)
	block(.0,top*.5,-depth*.5,width,top,depth,tint,WOOD if wood else STONE)
	block(.0,.264,.069,width+.04,.528,.166,Color("635951"))
	block(.0,top-.14,.107,width+.136,.156,.293,trim)
	gable(width+.277,top-.023,top+ridge,depth+.773,tint,roof,trim,.507 if wood else .213)
	for side in [-1.,1.]:
		block(side*width*.483,top*.5,.071,.134,top,.172,trim)
		if not wood or not ice:post(side*width*.455,.191,.24,top,.052,IRON,METAL,5)
		if style=="flanders" or (style=="canal" and serial%2):
			for k in 4:
				var rise:=ridge*(k+1)*.232
				block(side*width*(.427-.114*k),top+.5*rise,.146,width*.127,rise,.337,tint)
				block(side*width*(.427-.114*k),top+rise,.148,width*.134,.153,.396,trim)
	block(.0,top+.737,.232,1.048,1.215,.16,trim)
	front(.0,top+.736,.322,.862,1.063,GLASSY,GLASS,.083+(serial%4)*.163)
	if steep:
		block(.0,top+ridge*.647,.84,.189,.177,1.632,IRON)
		post(.0,1.49,top+.931,top+ridge*.666,.032,IRON,METAL,5)
	if not steep or serial%2==1:
		block(.246*width,top+ridge*.608,-4.,.611,ridge+.447,.628,IRON)
	var count:=maxi(2,roundi(width/2.284))
	var pitch:=width/count
	for f in floors:
		var y:=f*floor_h+1.557
		if f>0:
			block(0.,f*floor_h,.097,width,.133,.204,trim if wood else tint.lightened(.22))
		for i in count:
			var x:=pitch*(i+.5-count*.5)
			if f==0 and i==int(count*.5):
				entrance(x,pitch*.742,2.542,shine.darkened(.13),trim,hero)
				continue
			var h:=1.241 if wood else 1.947
			var ww:=pitch*(.563 if wood else .621)
			block(x,y,.084,ww+.167,h+.151,.174,trim)
			signal_glass(x,y,.181,ww,h,hero and f==0,real(.071,.712))
			block(x,y-h*.5,.184,ww+.259,.112,.162,trim)
			if wood:
				block(x,y,.198,.041,h,.052,trim)
				block(x,y,.198,ww,.059,.049,trim)
			if style=="chalet":
				for s in [-1.,1.]:
					block(x+s*ww*.697,y,.184,ww*.268,h,.108,MOSS,WOOD)
		if style=="chalet" and f>0:balcony(.0,f*floor_h+.14,width*.896,1.036,shine,true)
	if hero:
		var sign_width:=minf(width*.91,6.547)
		plaque(info.sign,.0,2.841,.327,sign_width,NAVY,LINEN)
		if wood:
			box(Vector3(.0,3.272,.906),Vector3(width*.924,.156,1.897),roof,EAVE,.5,Basis(Vector3.RIGHT,.134))
			for s in [-1.,1.]:
				post(s*width*.421,1.639,.0,3.17,.079,trim,STONE,6)
				bar(Vector3(s*width*.42,1.98,1.651),Vector3(s*width*.282,3.113,1.648),.086,trim)
			block(.0,3.061,1.134,1.427,.073,.226,GOLD,GARAGE)
			lamps_neon.append([basis*Vector3(.0,2.852,1.439),GOLD,-.1])


func balcony(x:float,y:float,w:float,d:float,trim:Color,wood:bool=false) -> void:
	block(x,y,d*.5,w,.132,d,trim)
	block(x,y+.943,d,w,.063,.067,trim)
	var n:=maxi(4,int(w/(.193 if fine else .338)))
	for j in n:
		var xx:=x+w*((j+.5)/n-.5)
		block(xx,y+.456,d,.107 if wood else .051,.929,.061,trim,WOOD if wood else METAL)
	for s in [-1.,1.]:
		block(x+w*.489*s,y+.943,d*.5,.067,.071,d,trim)
		block(x+w*.489*s,y+.472,d*.516,.062,.932,.06,trim)
		bar(Vector3(x+w*.374*s,y-.616,.0),Vector3(x+w*.374*s,y-.074,d*.848),.096,trim)



func courtyard(w:float,serial:int,hero:bool) -> void:
	var low:=style in ["adobe","sahel","mesa"]
	var ivory:=style in ["maghreb","levant","gulf"]
	var pebble:=style in ["tuff","cairo","balkan"]
	var color:=Color("b98053")
	var trim:=Color("663d2c")
	var tile:=Color("28665e")
	var floors:=2+serial%2
	if ivory:
		color=Color("e1d8bc")
		trim=Color("826447")
		tile=Color("285979")
	if style=="adobe":color=Color("aa7543")
	if style=="sahel":color=Color("a8512d")
	if style=="tuff":color=Color("ba8a78")
	if style=="cairo":color=Color("baa287")
	if style=="balkan":color=Color("cfbea1")
	if style=="persia":tile=Color("2487a1")
	if style=="mesa":
		color=Color("ce9857")
		tile=Color("45776b")
	if low:floors=1+serial%2
	if not historic and style in ["levant","cairo","tuff"]:floors+=2
	var y:=floors*3.223+.37
	var plaster:=dye(color,.174)
	outside(w,w-.067,y,8.,floors,plaster,trim)
	block(0.,y*.5,-4.,w-.067,y,7.996,plaster,PLASTER)
	block(0.,.421,.061,w-.064,.842,.146,plaster.darkened(.305))
	block(0.,y,-4.,w+.216,.271,8.517,plaster.darkened(.166))
	for edge in [-1.,1.]:
		block(edge*w*.47,y+.289,-4.,.331,.819,8.136,plaster,PLASTER)
	block(0.,y+.29,-.299,w-.07,.841,.383,plaster)
	if style=="sahel" or style=="adobe":
		for i in 5:
			var x:float=(i-2.)*w*.226
			var a:=Vector3(x,.0,.04)
			tube(a,a+Vector3.UP*(y+.996),.451,plaster,PLASTER,6,.181)
		for j in 12:
			block((j-5.5)*w*.079,y-.461,.337,.11,.114,.881,trim)
		block(0.,y+.098,.149,w,.183,.217,Color("f2ce8c"))
	elif style=="gulf" and serial%3==0:
		var x:=w*.221
		block(x,y+1.91,-2.032,2.813,3.962,2.813,plaster)
		block(x,y+3.93,-2.032,3.036,.157,3.03,plaster.darkened(.141))
		front(x,y+2.636,-.596,2.317,2.181,trim)
		for s in [-1.,1.]:
			bar(Vector3(x-1.128*s,y+1.561,-.576),Vector3(x+1.127*s,y+3.664,-.575),.142,plaster)
	elif style=="mesa":
		for k in range(5):block((k-2)*w*.211,y+.694,-.351,.227,.271,.276,plaster)
	else:
		var count:=maxi(4,int(w/.611))
		for j in count:
			block(w*((j+.5)/count-.5),y+.801,-.251,.251,.311,.272,plaster)
	if pebble and not historic:
		post(w*-.297,-2.511,y+.44,y+2.427,.844,GREY,METAL,10)
		block(w*-.297,y+.398,-2.511,1.901,.974,1.814,plaster)
		post(w*.277,-2.141,y+.147,y+4.931,.023,TAR,METAL,4)
		for j in range(3):block(w*.277,y+3.942+j*.41,-2.141,1.14-.25*j,.034,.029,IRON)
	var bays:=maxi(2,roundi(w/2.973))
	var step:=w/bays
	for j in floors:
		var bottom:=j*3.223
		var h:=1.653 if j==0 else 1.278
		var head:=bottom+h+.368
		if info.region=="irq" and j>0:
			oriel(w,bays,bottom,trim,serial+j)
			continue
		if j>0:block(.0,bottom,.063,w,.148,.184,trim if style=="balkan" else plaster.lightened(.256))
		for i in bays:
			var x:float=(i+.5-bays*.5)*step
			var width:=step*(.671 if j==0 else (.37 if low else .481))
			var primary:=j==0 and hero and i==int(bays*.5)
			var gate:=real(.071,.728)
			if j==0:
				entrance(x,width,2.312,tile if i%2 else trim,trim,primary)
			else:
				block(x,head-h*.513,.082,width+.146,h+.117,.169,trim)
				signal_glass(x,head-h*.5,.177,width,h,false,gate)
				if not low and fine and j==1:
					for l in range(5):
						block(x+width*(l-2)*.178,head-h*.5,.211,.041,h*.976,.055,trim)
				if style=="maghreb":
					for s in [-1.,1.]:block(x+width*s*.723,head-h*.5,.119,width*.29,h,.099,tile,WOOD)
			if not low and j<3 and not pebble:
				arch(x,head+.126,.211,width*.5,.689,trim,GLASSY,GLASS,gate,.121,fine and j==0)
			if j>0 and (pebble or style=="courtyard") and i%2==0:
				balcony(x,bottom+.164,step*.811,.79,trim,style=="balkan")
			if j==0 and not low:
				for s in [-1.,1.]:
					block(x+step*.415*s,1.46,.148,.157,2.81,.322,plaster.lightened(.11))
					block(x+step*.415*s,2.546,.253,.269,.16,.446,tile,CERAMIC)
	if hero:
		plaque(info.sign,.0,3.196,.328,minf(w*.897,7.239),tile,WHITE)
		if not low and info.region!="irq":
			block(.0,3.751,.722,w-.241,.13,1.491,tile,CERAMIC)
		for x in [-2.396,2.396]:
			post(x,.531,1.867,2.281,.137,GOLD,GARAGE,6,.093)
			post(x,.531,2.277,2.437,.116,IRON,METAL,6,.067)
			bar(Vector3(x,2.411,.531),Vector3(x,2.59,.026),.064,BRONZE)
		lamps_neon.append([basis*Vector3(.0,2.418,1.184),GOLD,-.1])
	elif market:
		awning(w*.963,2.686,real(.849,1.941),pick([RUSSET,TAR,MOSS,trim]),serial%2==0)


func awning(w:float,y:float,d:float,tint:Color,stripes:bool=true) -> void:
	var n:=maxi(3,int(w/.511)) if stripes else 1
	for i in n:
		var x:=w*((i+.5)/n-.5)
		var tone:=tint if i%2==0 else LINEN
		box(Vector3(x,y,d*.51),Vector3(w/n,.093,d*1.077),tone,WOOD,.5,Basis(Vector3.RIGHT,.241))
		block(x,y-.144-.108*d,d,w/n,.256,.042,tone,WOOD)
	for s in [-1.,1.]:
		bar(Vector3(s*w*.451,y-.797,.0),Vector3(w*.451*s,y-d*.131,d*.929),.048,IRON)


func eastern(w:float,serial:int,hero:bool) -> void:
	var ridge:=style in ["newar","dzong"]
	var tiled:=style in ["machiya","siam"] or ridge
	var south:=style in ["raj","bengal"]
	var rails:=style in ["shophouse","trade","raj","bengal"]
	var teak:=Color("754631")
	var roof:=Color("3c4a52")
	var plaster:=Color("d9caac")
	var trim:=dye(teak)
	var n:=2+serial%2
	var stone:=false
	if style=="machiya":
		plaster=Color("795444")
		n=2
	if style=="siam":roof=Color("a34c29")
	if style=="newar":
		roof=Color("8f412b")
		plaster=Color("a3593c")
		stone=true
	if style=="dzong":
		roof=Color("955328")
		plaster=Color("d5cab2")
	if style in ["shophouse","trade"]:
		plaster=pick([Color("d0c29e"),Color("5d9e8a"),Color("c08754"),Color("cebb93")])
		trim=Color("256c59")
		roof=RUSSET
	if south:
		plaster=Color("c3a56f") if style=="raj" else Color("ba8f6d")
		trim=Color("444d36") if style=="raj" else Color("476977")
		stone=true
		if not historic:n+=1
	plaster=dye(plaster,.126)
	var top:=3.326*n
	outside(w,w-.044,top,9.713,n,plaster,trim)
	block(.0,top*.5,-4.861,w-.044,top,9.713,plaster,STONE if stone else PLASTER)
	if tiled:
		for s in [-1.,1.]:
			box(Vector3(.0,top+.814,-4.712+2.747*s),Vector3(w+.31,.188,6.076),roof,EAVE,.0,Basis(Vector3.RIGHT,.36*s))
		block(.0,top+1.976,-4.701,w+.293,.218,.337,roof)
		for j in range(1,4):
			block(0.,top-.188*j,.042+.093*j,w,.084,.14,trim)
	else:
		block(0.,top,-4.726,w+.224,.218,10.47,trim)
		block(0.,top+.431,-.149,w-.017,.839,.289,plaster)
		for k in 5:block((k-2)*w*.227,top+.548,-.096,.166,1.303,.292,trim)
	var bays:=maxi(2,roundi(w/2.37))
	var pitch:=w/bays
	for f in n:
		var y:=f*3.326
		if f>0:
			block(.0,y,.187,w,.169,.554,trim)
			if rails or style=="siam":balcony(.0,y,w-.113,1.331,trim,true)
		for i in bays:
			var x:=(i+.5-bays*.5)*pitch
			var primary:=f==0 and hero and i==int(bays*.5)
			var ww:=pitch*(.717 if f==0 else .632)
			var gate:=real(.021,.768)
			if f==0:
				entrance(x,ww,2.58,trim,trim,primary)
				if rails:
					var xx:=x-pitch*.47
					block(xx,1.618,1.181,.191,3.327,.262,plaster)
					block(xx,2.866,1.181,.351,.364,.356,trim)
					if south:
						arch(x,2.403,.314,ww*.514,.552,trim,GLASSY,GLASS,gate,.107)
			else:
				block(x,y+1.738,.08,ww+.214,1.781,.189,trim)
				signal_glass(x,y+1.671,.189,ww,1.589,false,gate)
				if tiled and fine:
					for k in 6:block(x+(k-2.5)*ww*.162,y+1.677,.216,.042,1.573,.064,trim)
					block(x,y+2.63,.211,ww+.294,.186,.401,trim)
				else:
					for s in [-1.,1.]:
						block(x+s*ww*.671,y+1.671,.091,ww*.19,1.632,.146,trim,WOOD)
		if tiled:
			box(Vector3(0.,y+3.025,.589),Vector3(w+.217,.143,1.653),roof,EAVE,.43,Basis(Vector3.RIGHT,.29))
			for k in range(maxi(2,int(w/.663))):
				block(-w*.5+.229+k*.663,y+2.908,.642,.139,.16,1.048,trim)
			if ridge:
				for s in [-1.,1.]:
					bar(Vector3(w*.5*s,y+2.776,1.336),Vector3((w*.5+.188)*s,y+3.124,1.336),.106,trim)
	if hero:
		plaque(info.sign,.0,3.136,1.501,minf(w*.921,7.331),PLUM,WHITE,not historic)
		for j in range(5):
			var xx:=.742*(j-2)
			post(xx,1.28,2.067,2.612,.171,GOLD if j==2 else RED,GARAGE,8,.156)
			post(xx,1.28,2.611,2.971,.037,IRON,METAL,5)
		lamps_neon.append([basis*Vector3(.0,2.256,1.759),Color("f18851"),-.1])
	elif not tiled:awning(w-.153,2.81,1.541,trim,serial%2==0)



func veranda(w:float,serial:int,hero:bool) -> void:
	var timber_tone:=dye(Color("79523a"))
	var wall:Color=pick([Color("e0cf9f"),Color("5c9686"),Color("b66f49"),Color("9f9b81")])
	var roof:Color=pick([Color("804e3a"),Color("7c8b91"),Color("50636c"),Color("956048")])
	var trim:=dye(LINEN)
	var depth:=7.28
	var levels:=1+serial%2
	if style=="tin":
		levels=1
		trim=timber_tone
		wall=dye(Color("99603e"),.237)
	elif style=="highland":
		levels=2+serial%2
		trim=timber_tone
		roof=RUSSET
		wall=dye(Color("ac603c"),.163)
	elif style=="islands":
		levels=2
		roof=pick([Color("22716b"),OXIDE,IRON])
	var height:=levels*2.957+.422
	var pitch:=real(.227,.436)
	var span:=depth*.332
	var width:=w*.931
	outside(w,width,height,depth,levels,wall,trim)
	block(.0,height*.5,-depth*.5,width,height,depth,wall,WOOD if style!="highland" else STONE)
	block(.0,.229,.867,width,.467,1.773,timber_tone)
	block(.0,.117,1.921,width,.231,.337,IRON)
	for s in [-1.,1.]:
		var end:float=-depth*.5+span*s+.566
		box(Vector3(.0,height+sin(pitch)*span,end),Vector3(w,.149,span*2.293),roof,EAVE,.47,Basis(Vector3.RIGHT,pitch*s))
		var gable_x:float=width*.499*s
		var end_piece:=Vector3(gable_x,height,-depth*.5+.566)
		face(end_piece-Vector3.BACK*4.716,end_piece+Vector3.UP*(2.*sin(pitch)*span),end_piece+Vector3.BACK*4.716,end_piece,wall,WOOD)
	block(.0,height,-3.327,w,.192,10.692,trim)
	var count:=maxi(3,int(width/2.537))
	var inc:=width/count
	for f in levels:
		var y:=f*2.957+.431
		if f>0:
			balcony(.0,y-.114,width,1.476,trim,true)
			awning(width,y-.144,1.551,roof,false)
		for i in count:
			var x:=inc*(i+.5-count*.5)
			var primary:=i==int(count*.5)
			if f==0 and primary:
				entrance(x,inc*.693,2.684,timber_tone,trim,hero)
			else:
				var tone:=timber_tone if style=="islands" else trim
				block(x,y+1.469,.079,inc*.63,1.482,.177,tone)
				signal_glass(x,y+1.491,.176,inc*.551,1.302,hero and f==0,real(.07,.64))
				for s in [-1.,1.]:
					block(x+inc*.381*s,y+1.479,.118,inc*.143,1.459,.134,timber_tone,WOOD)
			block(x,y+2.332,.163,inc*.712,.142,.314,trim)
		for i in range(count+1):
			var x:=width*(float(i)/count-.5)*.973
			block(x,y+1.336,1.476,.136,2.971,.139,trim)
			for side in [-1.,1.]:
				if i==0 and side<0. or i==count and side>0.:continue
				bar(Vector3(x,y+1.976,1.479),Vector3(x+side*.643,y+2.663,1.477),.081,trim)
		block(.0,y+2.539,1.475,width,.19,.134,trim)
	if hero:
		plaque(info.sign,.0,3.074,1.858,minf(width*.888,6.869),MOSS,WHITE)
		lamps_neon.append([basis*Vector3(.0,2.316,1.786),GOLD,-.1])
	elif style=="tin":
		for j in count:
			var x:=inc*(j+.5-count*.5)
			block(x,.876,1.043,.914,.771,.842,timber_tone,WOOD)
			block(x,1.193,1.049,1.116,.121,.925,wall,WOOD)


func industrial(w:float,serial:int,hero:bool) -> void:
	var district:=style in ["london","brick","sandstone","mesa"]
	var tower:=style in ["loft","shanghai","yokohama","east","concrete"]
	var brick:=style in ["brick","loft","london","sandstone","shanghai"]
	var levels:=3+serial%2
	if style=="brick":levels=2+serial%2
	if tower:levels=(3+serial%2) if historic else (4+serial%5)
	if style=="steppe" or style=="marble":levels=5+serial%3
	var floor_h:=3.016
	var top:=levels*floor_h+3.496
	var ash:=Color("817c73")
	var wall:Color=pick([Color("858884"),Color("c4c1b3"),Color("aca99e")])
	var trim:=Color("505661")
	var glass:=Color("395569")
	if brick:wall=pick([Color("9c5a42"),Color("755144"),Color("926042")])
	match style:
		"london":wall=pick([Color("a69270"),Color("79493a")])
		"shanghai","sandstone":wall=Color("b6a27a")
		"marble":wall=Color("ebe6d5")
		"deco":wall=pick([Color("a9c8bb"),Color("d9c8a6"),Color("c68d72")])
		"yokohama","east":wall=pick([Color("92a0a4"),Color("b3aca7"),Color("7c7769")])
	var warsaw:bool=info.region=="pol" and not historic
	if warsaw:
		wall=[Color("c9b391"),Color("7b887d"),Color("daab88"),Color("ad7651")][serial%4]
		trim=Color("695952")
		district=true
		brick=false
		levels=3+serial%3
		top=levels*floor_h+3.496
	wall=dye(wall,.131)
	if district:trim=wall.lightened(.29)
	var casing:=wall.lightened(.191)
	var n:=maxi(2,int(w/(2.113 if brick else 2.791)))
	var inc:=w/n
	outside(w,w-.036,top,11.978,levels+1,wall,casing)
	block(.0,top*.5,-6.,w-.036,top,11.978,wall)
	block(.0,top,-6.,w+.266,.231,12.411,trim)
	block(.0,top-.43,.123,w,.277,.277,casing)
	block(.0,1.641,.063,w,3.276,.167,wall.darkened(.247))
	block(.0,3.308,.123,w+.134,.181,.454,casing)
	if district:
		for s in [-1.,1.]:
			var e:float=-6.+s*6.19
			face(Vector3(-w*.5,top,e),Vector3(w*.5,top,e),Vector3(w*.5,top+2.863,-6.),Vector3(-w*.5,top+2.863,-6.),IRON,EAVE)
		for k in [0,1]:
			block(w*(k-.5)*.779,top+2.164,-4.1,.827,3.268,.72,wall)
			for j in range(2):post(w*(k-.5)*.779+.337*(j-.5),-4.18,top+3.801,top+4.31,.144,RUSSET,STONE,6)
	elif style=="loft" and serial%2==0:
		for s in [-1.,1.]:
			for t in [-1.,1.]:block(s*1.333,top+1.401,-3.6+t*1.24,.134,2.966,.153,IRON)
		post(.0,-3.62,top+2.419,top+5.681,2.013,PINE,WOOD,11)
		for y in [2.74,3.618,4.76,5.472]:
			post(.0,-3.62,top+y,top+y+.089,2.109,IRON,METAL,11)
		post(.0,-3.62,top+5.676,top+6.993,2.231,IRON,METAL,11,.124)
	else:
		block(.0,top+.827,-4.,w*.526,1.61,5.643,wall)
		if not historic:
			post(w*.217,-4.,top+1.387,top+5.973,.057,IRON,METAL,5)
			block(w*.217,top+5.416,-4.,2.283,.061,.082,IRON)
	for f in levels:
		var y:=5.031+f*floor_h
		if not district and style!="loft":block(.0,y-1.313,.069,w,.148,.168,casing)
		for i in n:
			var x:=inc*(i+.5-n*.5)
			var ww:=inc*(.576 if district else .763)
			var gate:=real(.068,.781)
			block(x,y,.054,ww+.142,2.067,.144,trim)
			signal_glass(x,y,.139,ww,1.86,false,gate,glass)
			if brick:
				block(x,y-1.067,.122,ww+.294,.173,.217,casing)
				if fine:block(x,y+1.069,.061,ww+.328,.134,.189,trim)
			elif style in ["deco","concrete","steppe","east"] and (i+serial)%3==1:
				balcony(x,y-1.18,inc*.984,.871,ash)
			if warsaw:
				if f==0 or (f==2 and i==floori(n*.5)):
					balcony(x,y-1.063,ww+.592,.711,casing)
				block(x,y+1.16,.136,ww+.531,.227,.31,casing)
			elif style=="loft" and i==n-1 and f<4:
				block(x,y-1.147,.579,inc,.138,1.242,TAR,METAL)
				block(x,y-.313,1.189,inc,.054,.067,IRON)
				for k in 6:block(x+(k-2.5)*inc*.179,y-.717,1.192,.044,.779,.044,IRON)
				for s in [-1.,1.]:
					block(x+s*.333,y-1.591,1.431,.073,3.143,.068,IRON)
				for k in 8:block(x,y-3.069+k*.411,1.441,.712,.044,.043,IRON)
	for i in n:
		var x:=inc*(i+.5-n*.5)
		if i==0 and not hero and style in ["brick","sandstone","loft"]:loading(x,2.839,.258,inc*.887,trim)
		else:entrance(x,inc*.882,2.947,trim,IRON,hero and i==int(n*.5),.248)
		if style in ["shanghai","deco","marble"]:block(x-inc*.473,top*.5,.22,.279,top,.476,casing)
	var awn:Color=pick([PLUM,VERDE,NAVY])
	if hero:
		plaque(info.sign,.0,3.287,.559,minf(w*.864,7.211),NAVY,GOLD,not historic)
		block(.0,2.797,.947,w-.648,.124,1.933,awn)
		for j in range(3):
			block((j-1)*1.381,2.714,1.696,.88,.069,.218,WHITE,GARAGE)
		lamps_neon.append([basis*Vector3(.0,2.474,1.811),WHITE,-.1])
	elif serial%3!=0:
		awning(w*.893,2.791,1.113,awn,serial%2==1)
	if style in ["yokohama","east"] or (style=="loft" and not historic):
		var billboard:=-.382*w
		var tone:Color=pick([GLINT,RED,Color("f89481")])
		block(billboard,5.727,.874,.489,3.938,1.034,NAVY,METAL)
		for i in 6:
			block(billboard,4.23+.59*i,.943,.509,.283,.803,tone,NEON,.198+.031*i)
		lamps_neon.append([basis*Vector3(billboard,4.032,1.468),tone,.22])



func arcade(w:float,serial:int,hero:bool) -> void:
	var tile:=style=="azulejo"
	var ironwork:=style in ["paris","ring","prague"]
	var shade:Color=pick([Color("ceac73"),Color("cfb083"),Color("c18c6a"),Color("a65f49")])
	var trim:=dye(Color("e3cfab"))
	var rail:=Color("3d4c50")
	var coating:=IRON
	var rows:=2+serial%2
	var roof:=RUSSET
	if ironwork:
		rows=4+serial%2 if style=="paris" else 3+serial%2
		shade=pick([Color("c2b298"),Color("c9baa2"),Color("b79877"),Color("aea995")])
		roof=Color("515c64") if style=="paris" else Color("984332")
	if style=="prague":
		shade=pick([Color("dfa27b"),Color("d4bd88"),Color("ccb8ac")])
	if style=="barrio":
		rows=1+serial%3
		shade=pick([Color("ad5a37"),Color("d19836"),Color("9c3a33"),Color("4f807d")])
		trim=Color("cfbd8a")
	if tile:
		shade=pick([Color("578199"),Color("566a8a"),Color("667f72"),Color("be9856")])
		trim=LINEN
		coating=MOSS
	var top:=3.58+rows*3.13
	var cols:=maxi(2,roundi(w/2.99))
	var bay:=w/cols
	var color:=dye(shade,.127)
	outside(w,w-.056,top,9.657,rows+1,color,trim)
	block(.0,top*.5,-4.844,w-.056,top,9.657,color,CERAMIC if tile else PLASTER)
	block(.0,top,-4.78,w+.284,.286,10.31,trim)
	block(.0,top-.373,.128,w,.137,.272,trim)
	block(.0,3.386,.176,w,.213,.414,trim)
	block(.0,1.603,.141,w-.026,3.194,.357,shade.darkened(.26))
	if ironwork and style!="prague":
		var t:=top+2.48
		face(Vector3(-w*.5,top,.25),Vector3(w*.5,top,.25),Vector3(w*.5,t,-1.23),Vector3(-w*.5,t,-1.23),roof,EAVE)
		block(.0,t,-4.876,w,.126,7.438,roof)
	else:
		for s in [-1.,1.]:
			var z:float=-4.626+5.16*s
			face(Vector3(-w*.5,top,z),Vector3(w*.5,top,z),Vector3(w*.5,top+2.331,-4.626),Vector3(-w*.5,top+2.331,-4.626),roof,EAVE)
	if not tile and style!="barrio":
		block(w*.36,top+2.05,-3.62,.701,3.474,.83,shade.darkened(.07))
		post(w*.36,-3.62,top+3.776,top+4.463,.21,OXIDE,STONE,7,.17)
	for f in rows:
		var y:=5.157+f*3.13
		var band:=ironwork and (f==0 or f==rows-1)
		if band:balcony(0.,y-1.309,w-.231,.742,rail)
		for i in cols:
			var x:=bay*(i+.5-cols*.5)
			var ww:=bay*(.569 if ironwork else .512)
			var gate:=real(.044,.779)
			block(x,y,.043,ww+.261,2.213,.141,trim)
			signal_glass(x,y,.121,ww,2.032,false,gate)
			block(x,y-1.103,.157,ww+.336,.137,.331,trim)
			block(x,y+1.086,.093,ww+.384,.113,.276,trim)
			if not band and (tile or i%2==0) and fine:balcony(x,y-1.131,ww+.46,.451,rail)
			if ironwork and f==0:
				for s in [-1.,1.]:
					bar(Vector3(x+.64*s,y+1.201,.126),Vector3(x,y+1.513,.126),.136,trim)
			if not ironwork:
				for s in [-1.,1.]:
					block(x+ww*.693*s,y,.109,ww*.211,1.989,.127,coating,WOOD)
	for i in cols:
		var x:=bay*(i+.5-cols*.5)
		var primary:=hero and i==int(cols*.5)
		entrance(x,bay*.758,2.664,rail,IRON,primary,.429)
		arch(x,2.531,.593,bay*.373,.619,trim,GLASSY,GLASS,real(.12,.705),.156,false)
		if ironwork:
			block(x,top+1.149,-1.17,1.571,1.904,2.071,trim)
			front(x,top+1.222,-.125,1.217,1.291,GLASSY,GLASS,real(.13,.78))
			block(x,top+2.126,-1.123,1.793,.214,2.371,roof)
	for i in range(cols+1):
		var x:=w*(float(i)/cols-.5)*.984
		var depth:=.856 if style in ["stucco","plaza"] else .441
		block(x,1.583,depth,.277,3.329,.434,trim)
		block(x,2.477,depth,.438,.214,.553,trim.lightened(.071))
		block(x,.241,depth,.479,.497,.647,trim.darkened(.191))
	if hero:
		var board:=MOSS if tile else PLUM
		plaque(info.sign,.0,3.33,.812,minf(w*.887,7.416),board,WHITE,not historic)
		block(.0,2.815,1.043,w-.356,.141,2.177,board)
		lamps_neon.append([basis*Vector3(.0,2.457,1.438),GOLD,-.1])
	elif style!="prague":
		awning(w*.941,2.802,1.74,pick([PLUM,VERDE,NAVY]),serial%2==0)
	if fine:post(w*.449,.292,.0,top,.067,IRON,METAL,6)



func curtain_block(w:float,serial:int,hero:bool) -> void:
	# Seoul, office district above a station entrance. The vertical
	# mullions return around each corner in the same blue curtain wall.
	var levels:=7+serial%4
	var h:=3.272*levels+4.681
	var glass:Color=[Color("205076"),Color("0b6075"),Color("325766"),Color("184466")][serial%4]
	var enamel:Color=[Color("178993"),Color("355d89"),Color("b02f23")][serial%3]
	var edge:=Color("b7c5cc")
	var bronze:=Color("925a32")
	block(.0,h*.5,-5.414,w-.037,h,10.821,glass.darkened(.47),METAL)
	block(.0,h,-5.41,w+.28,.361,11.11,edge,METAL)
	block(.0,h+1.11,-5.41,w*.67,2.31,5.1,IRON,METAL)
	block(.0,2.113,-2.109,w,4.214,4.412,Color("374958"),METAL)
	var cols:=maxi(3,roundi(w/1.327))
	var run:=w/cols
	for i in cols:
		var x:=run*(i+.5-.5*cols)
		var fin:=i%3==0
		var tone:=dye(glass,.29)
		block(x-run*.5,(h+3.641)*.5,.116,.088,h-3.614,.416 if fin else .222,edge,METAL)
		for j in levels:
			var v:=4.617+j*3.272
			var tint:=tone if (j+serial)%4 else tone.lightened(.093)
			var slot:=real(.04,.81)
			front(x,v+1.693,.043,run-.034,2.794,tint,GLASS,slot)
			front(x,v+.051,.101,run,.473,enamel if (j+serial)%3==0 else IRON,METAL)
			if fin and j%3:
				front(x-run*.5,v+1.921,.339,.067,2.64,GLINT,NEON,slot)
			if fine:
				block(x,v+.331,.146,run,.061,.233,edge,METAL)
		if i%3==1:
			block(x,2.123,.13,.166,4.236,.79,bronze,METAL)
		var door:=hero and i==cols/2
		signal_glass(x,1.96,.18,run-.093,3.481,door,real(.03,.743),glass)
		if door:
			for s in [-.13,.13]:block(x+s,1.19,.266,.044,.77,.077,edge,METAL)
	var rotation:=Basis(Vector3.RIGHT,.183)
	box(Vector3(.0,3.917,.844),Vector3(w,.137,2.43),edge,METAL,.5,rotation)
	block(.0,3.513,1.981,w,.363,.217,enamel,METAL)
	front(.0,3.586,2.103,w-.42,.064,WHITE,NEON,.136)
	for j in 4:
		var p:=Vector3(w*(j-1.5)*.217,3.851,1.477)
		bar(p,Vector3(p.x,4.67,.18),.064,edge,METAL)
	# Enamel blade and graphic light boxes project past the canopy.
	var side:float=.37*w if serial%2==0 else -.37*w
	block(side,7.311,.991,.551,5.176,1.126,IRON,METAL)
	for j in 5:
		var ink:Color=[GLINT,Color("ff8546"),WHITE][(serial+j)%3]
		front(side,5.492+j*.936,1.566,.483,.511,ink,NEON,.251)
		for s in [-1.,1.]:
			block(side+s*.29,5.43+j*.93,.967,.034,.332,.82,ink,NEON,.29+j*.091)
	if hero:
		plaque(info.sign,.0,4.891,.586,minf(6.67,w*.694),NAVY,WHITE,true)
		lamps_neon.append([basis*Vector3(.0,2.973,1.841),GLINT,-.1])
	if absf(basis.origin.z+w*.5+10.1)<.14:
		var origin:=basis
		var s:=signf(origin.origin.x)
		at(origin*Vector3(s*w*.5,.0,-5.317))
		front(.0,(h+3.726)*.5,.091,10.236,h-4.312,glass,CITY,7.291)
		for i in 6:block(i*1.936-4.841,(h+3.683)*.5,.221,.146,h-3.772,.421,edge,METAL)
		for i in levels:block(.0,4.718+3.272*i,.143,10.81,.391,.104,IRON,METAL)
		for j in [-1.,1.]:
			front(2.36*j,1.979,.044,4.361,3.442,glass,GLASS,.074)
		basis=origin



func outside(lot_width:float,wall_width:float,height:float,depth:float,levels:int,wall:Color,trim:Color,side_street:bool=false) -> void:
	# Exposed ends at the intersection. The inward corner of the row
	# remains solid so the two shop fronts meet without a slit of sky.
	var s:=signf(basis.origin.x)
	var end:=basis.origin.z+lot_width*.5
	var rear:=absf(end-lot_width+1.9)<.091 and not harbour
	if not side_street and not rear and absf(end+10.1)>.05 and absf(end+11.)>.04 and (s>.0 or absf(end+24.)>.051):return
	var perspective:=basis
	if side_street:
		at(perspective*Vector3(-s*wall_width*.5,.0,-depth*.5),-s*PI*.5)
	elif rear:
		at(perspective*Vector3(-s*wall_width*.5,.0,-depth*.5),PI)
	else:
		at(perspective*Vector3(s*wall_width*.5,.0,-depth*.5))
	var narrow:=style in DRY or style=="ice" or historic
	var masonry:=style in URBAN or style in ["paris","prague","ring"]
	var bays:=3 if depth<9. else (5 if masonry else 4)
	var inc:=depth*.897/bays
	var h:=height/levels
	var vcoat:=trim if narrow else wall.darkened(.29)
	for j in levels:
		var y:=h*(j+.511)
		if not narrow and j>0:
			block(.0,y-h*.509,.061,depth,.137,.222,trim)
		for i in bays:
			var x:=inc*(i+.5-bays*.5)
			var gate:=j==0 and i==int(bays/2)
			var ww:=inc*(.621 if masonry else .54)
			var hh:=h*(.536 if narrow else .637)
			var slot:=fposmod(.171*i+.236*j+.039,.803)
			if gate:
				var top:=minf(2.627,h-.14)
				block(x,top*.499,.044,inc*.92,top,.11,trim)
				front(x,top*.487,.114,inc*.826,top*.968,Color("384053"),GLASS,slot)
				block(x,top*.486,.129,.098,top*.947,.116,IRON)
				front(x,top*.483,.203,inc*.851,top*.962,vcoat,SHUTTER,slot)
				if masonry:
					block(x,top+.043,.433,inc+.35,.161,.918,trim)
			else:
				var center:=y+(.214 if j==0 else .039)
				block(x,center,.036,ww+.103,hh+.108,.087,vcoat)
				front(x,center,.091,ww,hh,GLASSY,GLASS,slot)
				if fine:block(x,center-hh*.52,.129,ww+.246,.124,.277,trim)
				if narrow and fine:
					for side in [-1.,1.]:
						block(x+ww*.612*side,center,.147,ww*.211,hh,.11,vcoat,WOOD)
			if not narrow and not historic and i==0 and j>0 and j%3==1:
				block(x,y-h*.362,.293,.911,.427,.518,CHALK,METAL)
				for d in 3:block(x,y-h*.38+.091*(d-1),.564,.771,.028,.031,IRON,METAL)
	for edge in [-1.,1.]:
		var x:float=depth*.481*edge
		post(x,.176,.017,height,.071 if masonry else .057,IRON,METAL,6)
		if fine:
			for k in levels:block(x,h*(k+.217),.124,.191,.078,.241,BRONZE)
	if style in ["london","loft","deco","concrete","east","yokohama"]:
		for k in 3:
			var x:=depth*(.191+k*.076)
			block(x,1.221,.18,.613,.736,.311,IRON,METAL)
			front(x,1.207,.342,.491,.563,GREY,METAL)
			post(x,.158,1.411,3.376,.046,DARK,METAL,5)
			block(x,1.27,.354,.21,.107,.039,LINEN)
	elif style in ["arcade","barrio","plaza","azulejo","stucco","machiya","newar"]:
		block(.0,2.62,.511,depth*.684,.096,1.083,OXIDE,EAVE)
		for edge in [-1.,1.]:
			var x:float=depth*edge*.287
			bar(Vector3(x,2.036,.0),Vector3(x,2.617,.935),.088,PINE,WOOD)
	basis=perspective



func oriel(w:float,count:int,bottom:float,trim:Color,serial:int) -> void:
	# Continuous projecting timber shanasheel on the Tigris. The side
	# return and the triangular knee braces matter in this raking view.
	var cedar:=trim.darkened(.12) if serial%3!=1 else Color("433c30")
	var trim_lit:=cedar.lightened(.218)
	var width:=w-.33
	var pitch:=width/count
	var depth:=1.082 if serial%2==1 else 1.273
	var y:=bottom+.198
	block(.0,y+1.483,.499*depth,width,2.828,depth,cedar,WOOD)
	for edge in [0.,2.93]:
		block(.0,y+edge,depth*.53,width+.21,.247,depth*1.183,cedar,WOOD)
		block(.0,y+edge+.064,depth*.53,width+.238,.073,depth*1.218,trim_lit,WOOD)
	for i in count:
		var x:=(i+.5)*pitch-width*.5
		for s in [-1.,1.]:
			var a:float=x+pitch*.343*s
			bar(Vector3(a,y-.762,.09),Vector3(a,y-.055,depth),.124,cedar)
			block(a,y-.167,depth*.52,.102,.161,depth*1.196,trim_lit,WOOD)
		block(x,y+.477,depth,pitch*.831,.473,.093,trim_lit,WOOD)
		block(x,y+.487,depth+.049,pitch*.783,.381,.089,cedar,WOOD)
		signal_glass(x,y+1.753,depth+.012,pitch*.861,1.992,false,real(.064,.536))
		for bar_index in range(5 if fine else 3):
			var dx:=(bar_index-2.)*.216 if fine else (bar_index-1.)*.433
			block(x+dx*pitch,y+1.784,depth+.059,.069,2.081,.071,cedar,WOOD)
		for j in ([.803,1.843,2.081,2.351,2.526,2.715] if fine else [.815,2.17,2.731]):
			block(x,y+j,depth+.063,pitch,.067,.075,cedar,WOOD)
	for s in [-1.,1.]:
		var x:float=s*width*.5
		block(x,y+1.713,depth*.518,.084,1.97,depth*.788,GLASSY,GLASS,.56)
		for divider in [.165,.509,.873]:
			block(x,y+1.715,depth*divider,.142,2.049,.084,cedar,WOOD)
		for r in [.67,2.,2.319,2.562,2.771]:
			block(x,y+r,depth*.5,.164,.059,depth*.984,cedar,WOOD)


func stilt_house(w:float,serial:int,hero:bool) -> void:
	# Lifted store houses. Deep shaded landing below the exposed rafters.
	var width:=minf(w-.327,8.27)
	var h:=1.392 if serial%2==0 else 2.037
	var y:=h+3.171
	var pitch:=.511 if historic else .383
	var wall:=dye(Color("b3895f"),.18)
	var gum:=Color("61412d")
	var roof_tint:=Color("705537") if historic else (Color("944633") if serial%2==0 else Color("5e7273"))
	var panel:=width/4.
	for i in 5:
		var x:=(i-2)*panel
		for z in [-6.84,-.19,1.51]:
			post(x,z,-.171,h+.396,.123,gum,WOOD,7)
			if i%2==0 and z>.0:
				post(x,z,h-.064,y+.361,.089,gum,WOOD,7)
		if i==2:
			continue
		var next:=x+panel*(1. if i<2 else -1.)
		bar(Vector3(x,.198,1.489),Vector3((next+x)*.5,h-.061,1.489),.124,gum)
	block(.0,h-.086,-2.661,width+.214,.348,8.721,gum,WOOD)
	block(.0,h+1.58,-3.876,width,3.16,7.727,wall,WOOD)
	var landing:=Vector3.UP*h
	basis.origin+=landing
	entrance(.0,1.475,2.374,gum,LINEN,hero)
	basis.origin-=landing
	for sign in [-1.,1.]:
		var x:float=width*.319*sign
		block(x,h+1.871,.093,width*.214,1.426,.203,gum,WOOD)
		signal_glass(x,h+1.871,.204,width*.184,1.174,hero,.427)
		for j in range(6):
			block(x,h+1.379+j*.211,.272,width*.197,.072,.2,gum,WOOD)
		var run:=width*.463
		if sign>.0:
			block(.0,h+.872,1.494,run*2.,.103,.102,gum,WOOD)
		for j in 7:
			var rail_x:float=sign*(.082+run*j/6.)
			if rail_x>-.433*width:
				block(rail_x,h+.487,1.493,.071,.783,.074,gum,WOOD)
		var rise:float=tan(pitch)*width*.5
		for z in [-7.811,-.003]:
			var a:=Vector3(.0,y-.034,z)
			face(a,a+Vector3.RIGHT*width*.5*sign,a+Vector3.UP*rise,a,wall,WOOD)
		var pivot:=Vector3(width*.287*sign,y+.43*rise,-2.961)
		box(pivot,Vector3(width*.604/cos(pitch),.169,10.961),roof_tint,EAVE,.5,Basis(Vector3.BACK,-pitch*sign))
		bar(Vector3(.0,y+rise,2.417),Vector3(width*.584*sign,y-rise*.168,2.417),.147,LINEN)
		block(sign*width*.467,y-.139,-2.907,.172,.219,10.821,gum,WOOD)
		bar(Vector3(sign*width*.463,y-.12,1.834),Vector3(.0,y+rise*.942,1.834),.093,gum)
	block(.0,y+rise,-2.97,.214,.273,11.427,roof_tint)
	block(.0,y-.168,2.183,width*.981,.179,.141,gum,WOOD)
	for edge in [1.617,2.221]:
		bar(Vector3(width*.44,-.141,edge),Vector3(-width*.441,h-.101,edge),.161,gum)
	bar(Vector3(width*.44,.79,2.221),Vector3(-width*.441,h+.836,2.221),.092,gum)
	for i in 8:
		var step_x:=width*.439-(i+.5)*width*.11
		var step_y:=(i+.5)*h/8.
		block(step_x,step_y,1.921,width*.126,.167,.687,wall,WOOD)
		if i%2==0:post(step_x,2.221,step_y-.093,step_y+.821,.049,gum,WOOD,6)
	if hero:
		plaque(info.sign,.0,y-.448,1.885,minf(width*.723,6.481),MOSS,LINEN)

