extends "res://src/map/city/BlockMesh.gd"
## Locomotion is expressed in metres and rotations are derived from
## distance. Every headlamp, path and axle shares the same forward +Z.

const TYRE := Color("191a1f")
const TRIM := Color("4d5762")
const ENAMEL := Color("e0e0cf")
const REAR := Color("ef2619")
const INTERIOR := Color("132333")
const DUST := Color("817567")
const COPPER := Color("614332")
const RESCUE := Color("f13823")
const BEAM := Color("ffe2aa")
const BLUE := Color("328efa")
const WHEEL := 22
var wheels := []


func axle(z:float,r:float,x:float,open:bool=false) -> void:
	for s in [-1.,1.]:
		var a:=Vector3(x*s,r,z)
		var out:=Vector3(s,0,0)
		tube(a-out*.094,a+out*.094,r,TYRE,METAL,12)
		tube(a+out*.094,a+out*.109,r*.698,TRIM,METAL,11)
		var center:=a+out*.126
		tube(a+out*.1,center,r*.32,ENAMEL,METAL,7)
		for p in (6 if open else 3):
			var theta:=p*PI/(6. if open else 3.)
			var dir:=Vector3(.0,sin(theta),cos(theta))*.576*r
			bar(center-dir,center+dir,.041,GREY_OR_BRASS(open),WHEEL,z)
		wheels.append([z,r])


func GREY_OR_BRASS(period:bool)->Color:
	return COPPER if period else ENAMEL


func motor(tint: Color, freight:bool=false, hood:bool=false) -> void:
	# Motor dray. External mudguards, open brass lamps and real louvers.
	block(.0,.526,.0,1.119,.166,4.391,TYRE,METAL)
	block(.0,.846,-.469,1.469,.524,2.782,tint,PAINT)
	block(.0,.953,1.324,.893,.772,1.217,tint,PAINT)
	block(.0,1.377,1.324,.967,.082,1.321,tint,PAINT)
	block(.0,.973,1.942,.837,.891,.146,COPPER,METAL)
	front(.0,.931,2.032,.694,.627,TYRE)
	for j in range(-4,5):
		block(j*.072,.953,2.051,.019,.476,.036,COPPER,METAL)
	post(.0,1.893,1.422,1.571,.044,COPPER,METAL)
	var back:=.166 if freight else 1.776
	var center:=.64-.5*back
	block(.0,1.522,center,1.444,.831,1.388+back,Color("2e4148"),GLASS,.792)
	block(.0,1.547,1.389,.057,.823,.064,TYRE)
	var canopy:=Color("947c53") if hood else tint.lightened(.134)
	block(.0,1.931,center,1.622,.147,1.46+back,canopy)
	block(.0,1.996,center,1.469,.129,1.362+back,canopy)
	if hood:
		for j in 4:
			block(.0,2.058,center+(j-1.5)*(1.295+back)*.316,1.423,.022,.057,COPPER)
	else:
		block(.0,1.841,center,1.553,.047,1.403+back,COPPER,METAL)
	if not freight:
		block(.0,1.543,center-.71-back*.5,1.547,.731,.083,tint)
		block(.0,1.617,center-.771-back*.5,.844,.367,.063,INTERIOR,METAL)
		tube(Vector3(.0,.996,-2.174),Vector3(.0,.996,-2.387),.417,TYRE,METAL,13)
		tube(Vector3(.0,.996,-2.383),Vector3(.0,.996,-2.411),.26,COPPER,METAL,11)
		for i in 9:
			var rib:=Vector3(cos(i*.698),sin(i*.698),.0)
			var cap:=Vector3(.0,.996,-2.432)
			bar(cap,cap+rib*.26,.04,TYRE)
	for edge in [-1.,1.]:
		block(edge*.551,.892,-2.113,.16,.222,.149,REAR,LIGHT)
		block(edge*.733,.963,-.327,.034,.076,2.594,COPPER,METAL)
	block(.0,.49,2.141,1.53,.127,.114,TRIM,METAL)
	for s in [-1.,1.]:
		block(s*.836,.447,-.046,.439,.113,2.422,TYRE,METAL)
		for z in [1.329,center,center-back*.5-.652]:
			block(s*.726,1.542,z,.088,.838,.091,tint,PAINT)
		for z in [-1.351,1.352]:
			var a:=Vector3(.814*s,.631,z-.656)
			for j in 6:
				var theta:=PI*(.91-(j+1.)/7.)
				var b:=Vector3(.814*s,.414+.61*sin(theta),z+.636*cos(theta))
				bar(a,b,.133,TYRE)
				a=b
		tube(Vector3(.623*s,1.119,1.719),Vector3(.623*s,1.119,1.88),.163,COPPER,METAL,10,.144)
		tube(Vector3(.623*s,1.119,1.883),Vector3(.623*s,1.119,1.93),.111,BEAM,LIGHT,10)
		for j in 7:block(s*.461,.983,.883+.085*j,.023,.326,.026,TYRE)
		if freight:
			for j in 3:block(s*.649,1.177+.218*j,-1.028,.081,.186,1.721,Color("825031"))
	if freight:
		for j in 2:
			block(.0,1.432,-.672-.721*j,1.111,.894,.623,Color("ae8157"),30)
			for edge in [-1.,1.]:
				block(edge*.39,1.432,-.672-.721*j,.062,.927,.631,COPPER,METAL)
	axle(-1.351,.416,.798,true)
	axle(1.352,.416,.798,true)


func car(tint: Color, compact: bool = false) -> void:
	var height := 1.51 if not compact else 1.41
	var tail := -2.026 if not compact else -1.954
	block(0,.473,0,1.71,.337,4.052,TRIM,METAL)
	block(0,.742,.026,1.79,.396,4.11,tint,PAINT)
	block(0,.86,.11,1.792,.094,3.918,tint,PAINT)
	var back := -1.279 if not compact else -1.161
	var lip := .717
	var glass:=Color("344755")
	face(Vector3(-.712,height,lip),Vector3(.712,height,lip),Vector3(.839,.91,1.32),Vector3(-.839,.91,1.32),glass,METAL)
	face(Vector3(.721,height,back),Vector3(-.721,height,back),Vector3(-.839,.889,tail),Vector3(.839,.889,tail),glass,METAL)
	block(0.,height+.023,(lip+back)*.5,1.451,.072,lip-back+.084,tint,PAINT)
	for s in [-1.,1.]:
		var a:=Vector3(s*.713,height,lip)
		var b:=Vector3(s*.844,.899,1.32)
		var c:=Vector3(s*.844,.91,tail)
		var d:=Vector3(s*.716,height,back)
		face(a,b,c,d,glass,METAL)
		bar(a,b,.088,tint)
		bar(c,d,.108,tint)
		bar(a.lerp(d,.54),b.lerp(c,.51),.081,TYRE)
		bar(a,d,.071,tint)
		block(s*.884,.992,.783,.227,.105,.119,tint,PAINT)
		for z in [-.923,.188]:
			block(s*.898,.816,z,.021,.051,.157,ENAMEL,METAL)
		block(s*.624,.735,2.093,.382,.158,.057,BEAM,LIGHT)
		block(s*.647,.793,-2.05,.389,.168,.077,REAR,LIGHT)
		block(s*.877,.91,.0,.064,.038,3.674,TRIM,METAL)
	block(0.,.621,2.095,.781,.247,.048,TYRE)
	for j in 3:block(0.,.55+j*.071,2.12,.713,.024,.026,TRIM,METAL)
	block(.0,.647,-2.069,.46,.121,.016,ENAMEL)
	axle(1.352,.326,.833)
	axle(-1.331,.326,.833)


func van(medical: bool=true, shuttle:bool=false) -> void:
	var stripe:=RESCUE if medical else (Color("285a9b") if shuttle else Color("d1a333"))
	var paint:=Color("ddd9c4") if medical else (Color("e3e0c7") if shuttle else Color("7e8b87"))
	block(0.,.501,0.,2.042,.423,5.251,TRIM,METAL)
	block(0.,1.259,.026,2.097,1.436,5.318,paint,PAINT)
	block(0.,2.17,-.752,2.142,.904,4.058,paint,PAINT)
	block(0.,2.585,.133,2.116,.246,2.85,paint,PAINT)
	block(0.,1.174,.029,2.13,.373,5.34,stripe,PAINT)
	box(Vector3(.0,1.991,2.268),Vector3(2.126,1.21,.106),INTERIOR,METAL,.5,Basis(Vector3.RIGHT,-.614))
	block(.0,1.28,2.461,2.134,.389,.57,paint,PAINT)
	block(.0,1.03,2.752,2.062,.134,.066,stripe)
	block(.0,.71,2.716,.832,.42,.11,TYRE)
	block(.0,.413,2.709,2.147,.171,.21,TRIM,METAL)
	for s in [-1.,1.]:
		var x: float=s*1.078
		block(x,1.744,1.246,.055,.567,1.271,INTERIOR,METAL)
		block(x*1.054,1.605,1.691,.186,.22,.12,TRIM,METAL)
		block(x,.967,-.483,.037,.069,3.648,paint,PAINT)
		block(x,1.215,-.478,.033,.277,3.767,stripe,PAINT)
		block(x,1.716,.06,.037,.434,.461,INTERIOR,METAL)
		block(s*.764,.787,2.748,.442,.186,.086,BEAM,LIGHT)
		block(s*.862,.83,-2.671,.174,.391,.054,REAR,LIGHT)
		block(s*.474,1.804,-2.808,.813,.526,.061,INTERIOR,METAL)
		if medical:
			block(s*.693,2.784,1.119,.478,.176,.394,BLUE,BEACON,.51+.25*s)
			block(x,1.89,-1.181,.081,.796,.268,stripe)
			block(x,1.89,-1.181,.081,.266,.792,stripe)
		else:
			block(x,1.832,-.883,.058,.659,1.794,INTERIOR,METAL)
	if shuttle:
		block(.0,1.072,-2.646,1.986,.27,.138,stripe,PAINT)
		for x in [-.927,.927]:
			block(x,2.827,-.49,.084,.072,3.518,TRIM,METAL)
			for z in [-1.876,.967]:
				block(x,2.723,z,.071,.214,.085,TRIM,METAL)
		for j in 5:block(.0,2.817,-2.178+j*.841,1.964,.073,.072,TRIM,METAL)
		block(.0,3.046,-1.73,1.512,.426,.718,Color("8c693e"))
	axle(-1.654,.381,.99)
	axle(1.801,.381,.99)


func transit(rail: bool=false,region:String="") -> void:
	var tint:=Color("c78a2c") if not rail else Color("dcd9ca")
	var edge:=Color("1d6755") if rail else Color("c43128")
	match region:
		"kor":
			tint=Color("c7d6d9")
			edge=Color("126bb0")
		"ven":
			tint=Color("b32721")
			edge=Color("f2bc29")
		"hrv":
			tint=Color("3667a6")
			edge=Color("b2c2cd")
		"bgr":
			tint=Color("ecb932")
			edge=Color("33553d")
		"twn":
			tint=Color("799d8f")
			edge=Color("a0bb5c")
	var n:=3 if rail else 2
	for j in n:
		var z: float=-j*12.89
		block(.0,1.726,z,2.581,2.948,12.296,tint,PAINT)
		block(.0,.31,z,2.369,.451,12.066,TRIM,METAL)
		block(.0,1.093,z,2.609,.188,12.341,edge,PAINT)
		block(.0,2.025,z,2.614,1.487,12.409,INTERIOR,METAL)
		block(.0,3.262,z,2.548,.223,12.183,tint,PAINT)
		block(.0,3.532,z,1.412,.36,6.79,TRIM,METAL)
		for s in [-1.,1.]:
			for i in 11:
				var zi: float=z-5.363+i*1.067
				block(1.321*s,2.114,zi,.055,.921,.897,Color("ffcb83") if i%3 else ENAMEL,CAB)
				if i%4==0:
					block(1.329*s,1.572,zi,.058,2.418,.141,TRIM,METAL)
				else:
					sphere_window(1.362*s,1.966,zi)
			for zi in [-4.51,4.51]:
				tube(Vector3(s*1.006,.358,z+zi),Vector3(s*1.211,.358,z+zi),.351,TRIM,METAL,9)
		if j==0:
			front(.0,1.975,6.216,2.02,1.128,Color("374b58"),METAL)
			for s in [-1.,1.]:
				block(s*.892,.758,6.223,.321,.174,.084,BEAM,LIGHT)
				block(s*.51,2.791,6.236,.717,.151,.039,ENAMEL,NEON,.04)
		if j<n-1:block(0.,1.67,z-6.561,2.3,2.424,.931,TYRE)
		if j==1:
			bar(Vector3(0.,3.428,z+.7),Vector3(0.,4.419,z-1.592),.086,IRON_TONE)
			bar(Vector3(0.,4.419,z-1.592),Vector3(0.,5.385,z+.694),.085,IRON_TONE)
			block(0.,5.399,z+.694,1.131,.065,.074,IRON_TONE,METAL)


const IRON_TONE:=Color("27353d")
func sphere_window(x:float,y:float,z:float)->void:
	var h:=real(.116,.238)
	block(x,y-.183,z,.039,.354,h*1.334,IRON_TONE)
	block(x,y+.04,z,.04,.206,h,IRON_TONE)



func trolley(tone:Color) -> void:
	block(.0,.617,.0,2.091,.492,9.773,COPPER,30)
	block(.0,1.283,.0,2.162,1.061,9.566,tone,PAINT)
	block(.0,2.41,.0,2.021,1.31,9.476,ENAMEL)
	block(.0,3.191,.0,2.344,.264,10.063,COPPER,30)
	block(.0,3.458,.0,1.269,.329,6.879,TRIM,METAL)
	for s in [-1.,1.]:
		for j in 9:
			var z:=.973*(j-4)
			block(s*1.044,2.313,z,.103,1.078,.889,INTERIOR,METAL)
			block(s*1.072,2.337,z,.061,.977,.759,Color("e8b269"),CAB)
			if j%4!=0:sphere_window(s*1.118,2.22,z)
		block(s*1.139,.813,.0,.141,.147,9.653,COPPER,METAL)
		for j in [-2.883,2.883]:
			tube(Vector3(s*.794,.372,j),Vector3(s*.989,.372,j),.364,TYRE,METAL,11)
		front(s*.473,2.313,4.761,.826,1.058,INTERIOR,METAL)
	block(.0,1.121,4.873,.291,.302,.233,BEAM,LIGHT)
	for j in 6:block(.0,.377+.112*j,4.892,1.814,.046,.123,TYRE)
	bar(Vector3(.0,3.571,.421),Vector3(.0,5.397,-3.167),.079,TRIM)
	block(.0,5.398,-3.167,.41,.074,.131,IRON_TONE,METAL)


func taxi(tint:Color,roof:Color,boxy:bool) -> void:
	car(tint,boxy)
	var h:=1.49 if boxy else 1.59
	block(.0,h,-.181,.48,.161,.227,roof,PAINT)
	front(.0,h,-.058,.391,.081,BEAM,LIGHT)
	for s in [-1.,1.]:
		block(.91*s,.766,-.188,.026,.121,2.11,roof,PAINT)
		for i in 8:
			block(.929*s,.766,.688-.217*i,.022,.076,.084,TRIM,METAL)


func utility(tint: Color, surf:bool=false) -> void:
	# Short flat-bed with metal rack, not a passenger sedan.
	block(0.,.528,.0,1.714,.376,4.521,TRIM,METAL)
	block(.0,.853,1.064,1.862,.382,2.516,tint,PAINT)
	block(.0,1.383,.479,1.753,.948,1.461,INTERIOR,METAL)
	block(.0,1.883,.413,1.846,.118,1.631,tint,PAINT)
	block(.0,1.031,1.756,1.817,.099,1.061,tint,PAINT)
	block(.0,.843,2.359,.893,.286,.084,TRIM,METAL)
	block(.0,.617,2.379,1.89,.109,.181,ENAMEL,METAL)
	block(.0,.809,-1.241,1.711,.191,2.122,TRIM,METAL)
	block(.0,1.068,-2.27,1.811,.511,.116,tint,PAINT)
	for j in [-1.,1.]:
		block(.871*j,1.082,-1.242,.094,.571,2.191,tint,PAINT)
		block(.614*j,.91,2.354,.319,.178,.056,BEAM,LIGHT)
		block(.751*j,1.049,-2.346,.214,.288,.064,REAR,LIGHT)
		block(.826*j,1.421,-.247,.083,1.11,.16,tint,PAINT)
		block(.889*j,1.387,1.206,.068,.91,.072,tint,PAINT)
		block(.951*j,1.213,.981,.261,.15,.131,tint,PAINT)
		for z in [-2.16,-.584]:
			block(.818*j,1.592,z,.051,.919,.063,ENAMEL,METAL)
			block(.0,2.036,z,1.74,.053,.061,ENAMEL,METAL)
	if surf:
		for j in range(-1,2):
			block(.57*j,2.123,-.886,.469,.13,3.218,tint.lightened(.32),PAINT)
	else:
		for j in 2:
			block(.0,1.171,-.832-j*.866,1.618,.644,.813,DUST)
			for k in [-1.,1.]:
				block(.45*k,1.472,-.832-j*.866,.066,.091,.833,TRIM,METAL)
	axle(1.566,.392,.847)
	axle(-1.593,.392,.847)


func tricycle(tint:Color) -> void:
	block(.0,.391,-.111,1.161,.23,2.64,TRIM,METAL)
	block(.0,.687,-.134,1.256,.451,2.041,tint,PAINT)
	block(.0,1.244,-1.13,1.276,1.24,.474,tint,PAINT)
	block(.0,1.518,-1.361,.961,.42,.081,INTERIOR,METAL)
	block(.0,1.34,.871,1.038,.846,.154,INTERIOR,METAL)
	block(.0,1.857,-.18,1.397,.166,2.372,TYRE,METAL)
	block(.0,.693,1.068,1.141,.551,.371,tint,PAINT)
	for s in [-1.,1.]:
		block(.586*s,1.417,.812,.063,.949,.073,tint,PAINT)
		block(.586*s,1.336,-.51,.065,1.098,.094,tint,PAINT)
		block(.467*s,.81,1.26,.197,.143,.062,BEAM,LIGHT)
		block(.437*s,.742,-1.398,.126,.221,.074,REAR,LIGHT)
	# Small forward fork and the driver beneath the canopy.
	var a:=Vector3(.0,.317,1.179)
	tube(a-Vector3.RIGHT*.073,a+Vector3.RIGHT*.073,.302,TYRE,METAL,12)
	block(.0,1.141,.364,.452,.644,.379,Color("774d3c"))
	post(.0,.511,1.391,1.713,.176,Color("674331"),STONE,8)
	axle(-.898,.278,.609)



func convertible(tint:Color) -> void:
	# A long wheelbase, bright chrome and a pair of raised tail fins.
	block(.0,.54,.0,1.879,.349,5.191,TRIM,METAL)
	block(.0,.741,.0,1.851,.407,5.306,tint,PAINT)
	block(.0,.895,1.87,1.821,.189,1.372,tint,PAINT)
	block(.0,.981,-.281,1.711,.153,2.998,INTERIOR,METAL)
	for z in [-1.216,-.48,.241]:
		block(.0,1.092,z,1.614,.381,.161,ENAMEL)
	block(.0,.991,-2.078,1.626,.167,.799,tint,PAINT)
	box(Vector3(.0,1.223,.919),Vector3(1.735,.557,.053),Color("465561"),METAL,.5,Basis(Vector3.RIGHT,-.41))
	block(.0,1.476,.808,1.766,.045,.048,ENAMEL,METAL)
	for s in [-1.,1.]:
		block(s*.956,.768,.0,.042,.087,4.9,ENAMEL,METAL)
		bar(Vector3(s*.849,.951,1.054),Vector3(s*.852,1.481,.804),.073,ENAMEL,METAL)
		block(s*.871,.944,-.327,.194,.193,2.863,tint,PAINT)
		var rear:=Vector3(s*.873,1.165,-2.514)
		var nose:=Vector3(s*.877,.913,-.967)
		bar(rear,nose,.227,tint,PAINT)
		bar(rear+Vector3.UP*.107,nose+Vector3.UP*.084,.071,ENAMEL,METAL)
		block(s*.852,.933,-2.586,.241,.634,.181,tint,PAINT)
		block(s*.864,1.097,-2.694,.157,.267,.094,REAR,LIGHT)
		block(s*.721,.769,2.631,.339,.221,.104,BEAM,LIGHT)
		block(.0,.547,2.671*s,1.913,.133,.149,ENAMEL,METAL)
	block(.0,.852,-2.683,.484,.126,.081,ENAMEL)
	axle(1.682,.344,.891)
	axle(-1.578,.344,.891)

