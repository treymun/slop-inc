extends "res://src/map/city/StreetCraft.gd"

## A few streets have a second silhouette above the junction. Keep a
## continuous envelope clear under the span, including the contact wires.
const MODERN:={
	"kor":"screens", "ven":"ropeway", "hrv":"hearts", "hnd":"bunting",
	"bgr":"wings", "tjk":"ribs", "twn":"lanterns", "mrt":"linen",
	"ben":"umbrellas", "tgo":"streamers", "gtm":"kites", "uga":"drums",
	"cyp":"cloth", "irn":"stars", "arm":"carpet", "mwi":"matting",
	"isr":"squares", "syr":"brass", "mng":"knots", "bih":"copper",
	"npl":"prayer", "lso":"carpet", "slv":"umbrellas", "ukr":"bulbs",
	"cri":"garlands", "dom":"bunting", "mex":"cutwork", "est":"bulbs",
	"sau":"linen", "zwe":"girders", "esp":"squares", "mys":"lanterns",
	"tun":"streamers", "ita":"garlands", "kaz":"stars", "pol":"clock"
}
const ARCHIVE:={
	"tib":"prayer","npl":"knots","cyp":"copper","mex":"cutwork",
	"syr":"linen","tun":"brass","arm":"carpet","est":"starwire",
	"hti":"garlands","mng":"prayer","gtm":"kites","cri":"bunting",
	"bwa":"matting","eri":"bulbs","bel":"clock","fra":"bulbs",
	"afg":"cloth","jpn":"lanterns","gbr":"clock","srb":"garlands",
	"per":"bunting","eth":"carpet","ven":"streamers"
}
var clearance:=.0
var half:=.0
var family:=""
var edge:=Color.WHITE
var poles:=Color.WHITE


func build(p:Dictionary,detail:bool,width:float,colour:Color) -> void:
	if p.water or p.architecture in ["tokyo","berlin"]:return
	family=(ARCHIVE if p.archive else MODERN).get(p.region,"")
	if family.is_empty():return
	random.seed=int(p.seed)
	info=p
	historic=p.archive
	fine=detail
	paint=colour
	edge=Color("c39659") if p.archive else WHITE
	poles=PLANK.darkened(.22) if historic else Color("304044")
	half=width+.364
	clearance=6.76 if info.layout=="rail" else 5.61
	var crossing_z:float=-6.38
	if not p.archive and p.region=="npl":crossing_z=-3.84
	if p.archive and p.region=="jpn":crossing_z=-8.72
	at(Vector3(0.,0.,crossing_z))
	match family:
		"screens","ropeway","wings","clock","girders":_portal()
		"linen","cloth","squares","matting","ribs","umbrellas":_solar()
		_:_festival()


func _stanchion(x:float,z:float,h:float,heavy:=false) -> void:
	var r:=.143 if heavy else .072
	var m:=STONE if historic else METAL
	post(x,z,.0,h,r,poles,m,7,r*.783)
	post(x,z,.0,.376,r*1.632,paint,m,7,r*1.581)
	post(x,z,.276,.606,r*1.772,poles,m,7,r)
	post(x,z,h-.249,h+.049,r*1.109,paint,m,7)


func _portal() -> void:
	var y:=clearance+.124
	for s in [-1.,1.]:
		var x:float=half*s
		var q:float=x*.597
		if family=="ropeway":q=x*.464
		for z in [-.58,.58]:
			_stanchion(x,z,y+1.76,true)
			beam(x,clearance-.953,z,x*.883,clearance+.356,z,.123,poles)
			beam(x,y+1.344,z,q,y,z,.132,poles)
		block(x,y+.232,0.,.343,.398,1.581,paint,METAL)
		for j in 7:beam(x,y-1.531+.361*j,-.648,x,y-1.531+.361*j,.648,.082,poles)
	if family=="screens":
		for s in [-1.,1.]:
			var cx:float=s*half*.48
			block(cx,y+.662,.0,half*.895,1.331,.513,IRON,METAL)
			front(cx,y+.66,.263,half*.837,1.069,DARK)
			for i in 13:
				var x:=cx+(i-6)*half*.06
				var dy:=.078+(.361 if i in [0,4,7,8,12] else .221)
				front(x,y+.93,.277,half*.043,dy,GLINT if s<0 else GOLD,NEON,.464)
				front(x,y+.432,.277,half*.04,.087,GLINT if i%2==0 else WHITE,LAMP,.414)
		block(.0,y,.0,2.*half+.26,.216,.804,paint,METAL)
		block(.0,y+1.491,.0,2.*half+.38,.166,.623,poles,METAL)
		for j in range(-10,11):
			block(j*.097*half,y+1.566,.0,.084,.402,1.218,VERDE,METAL)
	elif family=="ropeway":
		for z in [-.721,.721]:
			beam(-half,y,z,half,y,z,.225,paint)
			beam(-half,y+1.477,z,half,y+1.477,z,.193,paint)
		for j in 8:
			var x:=lerpf(-half,half,j/8.)
			var tip:=x+half/4.
			for z in [-.717,.717]:beam(x,y+1.461*(j%2),z,tip,y+1.461*(1-j%2),z,.129,paint)
		for s in [-1.,1.]:
			var x:float=half*.576*s
			for k in range(-2,3):
				var w:=x+.371*k
				pipe(w,y+1.665,-.829,w,y+1.665,.869,.174,poles,METAL,8)
			# Two parallel elevated cable runs over the platforms.
		for z in [-.544,.544]:
			wire(Vector3(-half*1.231,y+2.336,z),Vector3(half*1.231,y+2.336,z),.679,.064,IRON)
	elif family=="clock":
		beam(-half,y+1.249,0.,half,y+1.249,0.,.091,poles)
		for s in [-1.,1.]:
			wire(Vector3(.0,y+.327,.0),Vector3(half*s,y+1.292,.0),.19,.067,poles)
			light(s*half*.813,y+.969,.0,.184)
		for z in [-.228,.224]:block(.0,y+1.118,z,.112,.846,.433,poles)
		dial(.0,y+.801,.196,.653)
	else:
		for i in range(-6,7):
			var x:=i*half/6.
			var h:=y+pow(absf(i/6.),1.24)*1.597
			block(x,h+.167,.0,.29,.368,1.771 if family=="wings" else .651,paint,METAL)
			if i>-6:
				var before:=y+pow(absf((i-1)/6.),1.24)*1.597
				beam(x-half/6.,before,.0,x,h,.0,.156,poles)
				if family=="girders":
					beam(x-half/6.,y+1.522,.0,x,y+1.522,.0,.148,paint)
					beam(x,h,.0,x,y+1.522,.0,.121,poles)
				else:front(x,h+.179,.899,.216,.107,WHITE,LAMP,.297)


func _solar() -> void:
	var y:=clearance+.917
	if family=="umbrellas":
		y=clearance+1.301
		for z in [-1.199,1.164]:
			for s in [-1.,1.]:_stanchion(half*s,z,y)
			wire(Vector3(-half,y,z),Vector3(half,y,z),.148,.037,poles)
			for i in 5:
				var x:=half*(i-2)*.371
				var j:float=y-real(.572,.978)
				pipe(x,y-.002,z,x,j,z,.024,poles)
				canopy(x,z,j,minf(.786,half*.172),.294,pick([RED,GOLD,VERDE,paint,Color("4481a5")]),8,PAPER,.106)
		return
	var strips:=9 if family in ["squares","ribs"] else 5
	for edge_z in [-1.319,1.319]:
		for s in [-1.,1.]:_stanchion(s*half,edge_z,y)
		wire(Vector3(-half,y,edge_z),Vector3(half,y,edge_z),.72,.04,poles)
	for s in [-1.,1.]:
		beam(half*s,y,-1.344,half*s,y,1.344,.096,poles)
		for i in strips:
			var z:float=-1.316+(2.632/strips)*(i+.5)
			var r:float=.942/strips
			var col:Color=paint if i%3==0 else PAPER
			if family=="matting":col=PLANK.lerp(PAPER,.3)
			if family=="squares":col=GLINT if i%3!=0 else WHITE
			if family=="ribs":
				beam(half*s,y,z,.0,y+1.217,z,.096,col)
				continue
			for j in 5:
				var x:=j*.2
				var yy:float=y-.719*(1.-x*x)
				var next_y:float=y-.719*(1.-(x+.2)*(x+.2))
				if family=="squares" and (j+i)%2==1:continue
				var a:=Vector3(x*half*s,yy,z-r)
				var b:=a+Vector3(0.,.0,r*2.)
				var c:=Vector3((x+.2)*half*s,next_y,z-r)
				var d:=c+Vector3(0.,.0,r*2.)
				face(a,b,d,c,col)
				face(c,d,b,a,col.darkened(.18))


func _festival() -> void:
	var y:=clearance+1.638
	var n:=11 if family in ["prayer","cutwork","streamers","bulbs"] else 7
	for s in [-1.,1.]:
		_stanchion(half*s,.0,y+.334)
		if family in ["brass","copper","lanterns","starwire"]:light(half*s,y+.391,.0,.168)
	wire(Vector3(-half,y,.0),Vector3(half,y,.0),.589,.048,poles)
	for i in n:
		var f:=float(i+1)/(n+1)
		var x:float=half*(2.*f-1.)
		var yy:=y-2.331*f*(1.-f)
		var col:Color=pick([paint,GOLD,RED,WHITE,VERDE])
		var p:=Vector3(x,yy,.0)
		var r:=half*.617/(n+1.)
		match family:
			"bulbs":sphere(x,yy-.113,.0,.124,GOLD,LAMP)
			"lanterns","drums","copper","brass":
				var c:=RED if family=="lanterns" else BRASS
				if family=="drums":c=col
				post(x,.0,yy-.663,yy-.159,.207,c,LAMP if family=="lanterns" else METAL,8,.237)
				post(x,.0,yy-.227,yy-.017,.264,poles,METAL,8,.038)
				post(x,.0,yy-.747,yy-.663,.096,IRON,METAL,8,.221)
				if fine:post(x,.0,yy-.49,yy-.459,.242,PAPER,METAL,8,.242)
			"kites","knots","stars","starwire","hearts":
				var points:=4 if family in ["kites","knots"] else 6
				_star(x,yy-.397,.0,.361,points,col if family!="hearts" else RED)
				beam(x,yy,.0,x,yy-.394,.0,.054,poles)
			"prayer","carpet","cutwork","streamers","garlands":
				var d:=.736 if family=="carpet" else .523
				var b:=p+Vector3(r,.0,.0)
				var a:=p-Vector3(r,.0,.0)
				var lift:=Vector3(.093,-d,.12)
				face(a,b,b+lift,a+lift,col,SAIL)
				face(b,a,a+lift,b+lift,col,SAIL)
				if family in ["carpet","cutwork"]:block(x+.09,yy-.381,.097,r*1.445,.112,.086,PAPER)
			_:
				face(p-Vector3(r,0.,.0),p+Vector3(r,0.,.0),p+Vector3(.092,-.614,.086),p-Vector3(r,0.,.0),col,SAIL)

