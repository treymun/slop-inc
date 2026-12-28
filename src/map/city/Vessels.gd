extends "res://src/map/city/BlockMesh.gd"
## Port craft use a lofted hull and a waterline origin, forward +Z.
const TEAK:=Color("6a3c26")
const SPRUCE:=Color("b7824e")
const TAR:=Color("282d2d")
const RUST:=Color("8b3a24")
const MARINE:=Color("1c6271")
const TRIM:=Color("c6c6ab")
const SHIP_LIGHT:=Color("ffd680")
const LINEN:=Color("e6d2ab")
const ROPE:=Color("78684e")
const WINDOW:=Color("23434c")


func hull(beam: float, length: float, height: float, sheer: float, paint: Color) -> void:
	var stations: Array=[[.0,-1.,-.756],[.587,-.38,-.402],[.861,.118,-.123],
		[.961,.676,-.059],[.982,.818,-.041],[1.,.99,.0],[1.016,1.049,.0]]
	var colors: Array=[RUST,paint.darkened(.168),paint,TRIM,paint,TAR]
	for k in 24:
		var v:=k/12.-1.
		var u:=(k+1.)/12.-1.
		var a:=hull_frame(v,stations,beam,length,height,sheer)
		var b:=hull_frame(u,stations,beam,length,height,sheer)
		var reflect:=Vector3(-1,1,1)
		for j in (a.size()-1):
			face(a[j],b[j],b[j+1],a[j+1],colors[j],STONE)
			face(reflect*b[j],reflect*a[j],reflect*a[j+1],reflect*b[j+1],colors[j],STONE)
		face(a[-1],b[-1],reflect*b[-1],reflect*a[-1],SPRUCE,EAVE)
		for s in [-1.,1.]:
			var m:=Vector3(s,1.,1.)
			bar(a[-1]*m,b[-1]*m,maxf(.062,.07*beam),TEAK)
			if height>1.21:
				if k%2==0:bar(a[-1]*m,a[-1]*m+Vector3.UP,.089,TAR)
				bar(a[-1]*m+Vector3.UP,b[-1]*m+Vector3.UP,.046,TRIM)
			if k==0 or k==23:
				var f:=a if k==0 else b
				for j in (f.size()-1):
					face(f[j],f[j+1],reflect*f[j+1],reflect*f[j],TEAK)


func hull_frame(v:float,ribs:Array,beam:float,length:float,height:float,sheer:float) -> PackedVector3Array:
	var out:=PackedVector3Array()
	var y:=absf(v)*absf(v)*sheer*(1.+v*.326)
	var beam_here:=beam*maxf(.017,1.-pow(absf(v),2.92)*(1. if v>0. else .56))
	for row in ribs:
		out.append(Vector3(beam_here*row[0],height*row[1]+y*maxf(.0,row[1]),length*v+v*row[2]*sheer))
	return out


func dhow(mt:bool=false) -> void:
	hull(1.636,6.87,.97,.72,MARINE)
	# 7 metre raking mast. The lateen yard runs from bow to stern.
	var foot:=Vector3(0.,1.12,1.213)
	var tip:=Vector3(.03,8.876,.349)
	tube(foot,tip,.106,TEAK,STONE,8,.058)
	var fore:=Vector3(-.18,2.276,5.914)
	var aft:=Vector3(-.24,10.947,-4.163)
	bar(fore,aft,.115,TEAK)
	var clew:=Vector3(-.104,2.176,-5.459)
	for s in [-1.,1.]:
		wire(tip,Vector3(1.39*s,1.14,-.416),.067,.037,TEAK)
		wire(tip,Vector3(1.16*s,1.28,3.243),.043,.024,ROPE)
	bar(fore,Vector3(.0,1.816,6.491),.061,TEAK)
	wire(tip,fore,.153,.028,ROPE)
	wire(aft,clew,.031,.026,ROPE)
	if not mt:
		for j in 12:
			var a:=j/12.
			var b:=(j+1.)/12.
			for i in 7:
				var u:=i/7.
				var v:=(i+1.)/7.
				var cloth:=LINEN.darkened(.03*float(j%2))
				face(sail(fore,aft,clew,a,u),sail(fore,aft,clew,b,u),
					sail(fore,aft,clew,b,v),sail(fore,aft,clew,a,v),cloth,SAIL,float(j))
	# Low poop with cane canopy and coiled mooring lines.
	block(0.,1.591,-3.94,2.042,.604,2.529,TEAK)
	for x in [-.908,.908]:
		for z in [-5.,-2.746]:
			post(x,z,1.38,2.977,.057,TEAK)
		bar(Vector3(x,2.209,-5.),Vector3(x,2.209,-2.61),.049,ROPE)
	block(0.,2.991,-3.806,2.312,.107,2.911,Color("975637"),EAVE)
	post(0.,-4.347,2.979,3.392,.149,TRIM,LAMP,7,.078)
	for k in 4:
		block(.566,1.312,.484+.706*k,.937,.517,.644,SPRUCE)
		for x in [.239,.89]:
			block(x,1.31,.484+.706*k,.068,.551,.662,TEAK)
	for z in [-3.347,2.066]:
		tube(Vector3(1.433,.856,z),Vector3(1.656,.856,z),.286,TAR,METAL,12)
		tube(Vector3(1.62,.856,z),Vector3(1.677,.856,z),.15,TEAK,STONE,10)


func sail(a:Vector3,b:Vector3,c:Vector3,u:float,v:float)->Vector3:
	var p:=a.lerp(b,u).lerp(c,v)
	p.x-=sin(PI*u)*(sin(PI*v)*1.617+.056)+.025*sin(PI*u*24.)*v
	return p


func packet(old:bool) -> void:
	hull(4.86,28.641,3.915,.733,TAR if old else MARINE)
	for i in 2:
		var h:=5.726+i*2.727
		var z:= -3.231-i*.341
		block(.0,h,z,8.96,2.721,23.-6.*i,TRIM)
		block(.0,h+1.342,z,9.283,.226,24.-6.*i,TAR)
		for side in [-1.,1.]:
			for j in range(-5+2*i,6-i):
				block(side*4.491,h,z+j*1.918,.145,.914,1.441,WINDOW,GLASS,real(.061,.71))
	for z in ([-6.1,-.491] if old else [-6.1]):
		post(.0,z,9.73,15.839,1.537,RUST,METAL,10,1.347)
		post(.0,z,13.611,14.482,1.479,TRIM,METAL,10,1.431)
		post(.0,z,14.49,16.291,1.421,TAR,METAL,10,1.36)
	for z in [-16.,14.]:
		post(.0,z,4.331,17.833,.199,ROPE,METAL,7,.122)
		post(.0,z,17.832,18.173,.233,SHIP_LIGHT,LAMP,8)
		for h in [12.212,14.117]:
			block(.0,h,z,4.228,.144,.193,ROPE)
		for s in [-1.,1.]:
			wire(Vector3(.0,16.899,z),Vector3(s*3.998,4.311,z-7.),.289,.061,TAR)
	wire(Vector3(.0,17.33,-16.),Vector3(.0,17.33,14.),.976,.059,TAR)


func cutter() -> void:
	hull(1.79,6.234,1.223,.339,Color("af4934"))
	block(.0,2.079,-.996,2.661,1.442,5.071,TRIM)
	block(.0,2.69,-.792,2.754,.721,4.817,WINDOW,METAL)
	block(.0,3.127,-.796,2.966,.183,5.249,TRIM)
	for s in [-1.,1.]:
		for z in [-3.184,-1.889,-.724,.433,1.613]:
			post(s*1.384,z,2.276,3.127,.062,TRIM,METAL)
		post(.521*s,1.616,2.283,3.074,.056,TRIM,METAL)
		for z in [-4.343,-2.451,.336,3.289]:
			tube(Vector3(1.401*s,.853,z),Vector3(1.854*s,.853,z),.243,TAR,METAL,10)
		post(.933*s,.677,3.21,3.46,.184,SHIP_LIGHT,LAMP)
	post(.0,-1.27,3.061,5.841,.076,TAR,METAL)
	block(.0,5.52,-1.271,1.289,.101,.086,TRIM)
	block(.0,4.62,-1.271,.952,.228,.181,TRIM)



func lighter() -> void:
	hull(1.274,5.37,.731,.463,TEAK)
	for z in [-3.21,-1.993,-.7,.66,1.938,3.15]:
		block(.0,.954,z,1.983,.141,.468,SPRUCE)
	for s in [-1.,1.]:
		bar(Vector3(s*.726,1.116,-3.41),Vector3(s*.996,1.113,1.015),.073,TEAK)
		block(s*.989,1.118,.933,.241,.067,1.18,SPRUCE)
	post(.0,-2.85,.892,2.031,.043,TEAK)
	post(.0,-2.85,1.933,2.221,.097,SHIP_LIGHT,LAMP,6,.091)
	for k in range(3):
		var z:=.418+k*.826
		block(.0,1.296,z,1.569,.666,.796,Color("978262"),30)
		for s in [-1.,1.]:block(s*.651,1.288,z,.054,.717,.817,TAR)



func launch(colour:Color,canvas:bool=true) -> void:
	# Shallow-draught passenger launch with a light shade above the seats.
	hull(1.332,6.907,.864,.437,colour)
	for i in 7:
		block(.0,1.124,-3.688+1.291*i,2.216,.159,.471,SPRUCE)
		block(.0,1.331,-3.944+1.291*i,2.141,.424,.129,TEAK)
	if canvas:
		for s in [-1.,1.]:
			for z in [-4.228,-1.528,1.539,4.277]:
				post(.984*s,z,.918,2.839,.048,TEAK,METAL,6)
			box(Vector3(.619*s,2.844,.0),Vector3(1.261,.073,9.18),colour,SAIL,.51,Basis(Vector3.BACK,-.212*s))
			for k in 7:
				box(Vector3(.618*s,2.894,-4.18+k*1.352),Vector3(1.271,.041,.231),LINEN,SAIL,.51,Basis(Vector3.BACK,-.212*s))
			block(1.186*s,2.634,.0,.095,.228,9.15,colour,SAIL)
	post(.0,5.453,1.116,2.637,.06,TEAK)
	post(.0,5.453,2.61,2.786,.132,SHIP_LIGHT,LAMP)
	block(.0,.616,-6.674,.692,1.682,.716,TAR,METAL)
	block(.0,1.236,-6.667,.744,.471,.779,colour,METAL)


func tug(trim: Color, coal:bool=false) -> void:
	hull(1.958,6.863,1.576,.439,TAR)
	for side in [-1.,1.]:
		block(side*1.878,1.428,.116,.141,.337,6.272,trim)
		for j in 6:
			var z:float=-4.148+j*1.613
			tube(Vector3(1.462*side,1.311,z),Vector3(1.975*side,1.311,z),.435,TAR,METAL,9)
			post(1.537*side,z,1.679,2.394,.047,TRIM,METAL,6)
		block(1.533*side,2.391,-.081,.103,.064,8.228,TRIM,METAL)
		block(side*.689,1.948,-4.132,.262,.545,1.783,SPRUCE)
	block(.0,2.533,-.374,2.429,1.719,5.416,trim)
	block(.0,3.392,.959,2.743,.181,3.279,TAR,METAL)
	block(.0,3.964,.953,2.378,1.031,2.638,WINDOW,METAL)
	for side in [-1.,1.]:
		for z in [-.341,.926,2.231]:
			post(1.202*side,z,3.353,4.469,.074,LINEN,METAL)
		post(.472*side,2.217,3.411,4.479,.071,LINEN,METAL)
	block(.0,4.467,.946,2.778,.142,2.876,TRIM,METAL)
	post(.0,-1.922,3.141,6.929 if coal else 4.822,.478,TAR,METAL,9,.372)
	post(.0,-1.922,5.766 if coal else 4.23,6.377 if coal else 4.523,.462,trim,METAL,9,.442)
	post(.0,1.782,4.48,6.293,.084,TEAK)
	block(.0,5.812,1.771,1.354,.088,.083,TEAK)
	post(.0,1.782,6.284,6.471,.101,SHIP_LIGHT,LAMP,8)
	post(.0,5.682,1.42,3.12,.079,TEAK)
	wire(Vector3(.0,5.927,1.772),Vector3(.0,2.949,5.682),.221,.036,TEAK)

