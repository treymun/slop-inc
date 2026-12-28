extends "res://src/map/city/PlaceKit.gd"
## Relief is meshed around, not projected behind, the street. A second
## quarter appears across a river or canal. No procedural open sea inland.
const ROCK:=34
const CLIFF:=Color("6a7069")
const MOOR:=Color("606e51")
const SAND:=Color("be8859")
const SLATE:=Color("546678")
const SNOW:=Color("e6e6db")


func shape(profile:Dictionary,high:bool) -> void:
	info=profile
	fine=high
	style=profile.architecture
	random.seed=profile.seed+1786
	if info.water:shore()
	if info.terrain not in ["plain","arid","delta","lagoon","sea","coast"]:
		range_mesh()
	if info.landmark=="sugarloaf":sugarloaf()
	if info.landmark=="nuuk":peak()
	if info.terrain=="table":table()
	if info.terrain=="volcano":cone()


func range_mesh() -> void:
	var tone:=MOOR
	var terrain:String=info.terrain
	var h:=39.
	var cap:=.0
	match terrain:
		"mountain","andes","alpine":
			tone=Color("756b63") if terrain!="alpine" else CLIFF
			h=86.
			cap=.982
		"plateau","steppe":
			tone=Color("99865f")
			h=33.
		"dry":
			tone=Color("a67f56")
			h=24.
		"forest":
			tone=Color("284c33")
			h=31.
		"ridge":
			tone=Color("566349")
			h=61.
		"granite","table":
			tone=CLIFF
			h=39.
		"desert":
			tone=Color("bb8655")
			h=64.
		"lava","fjord","ice":
			tone=Color("3e5359") if terrain!="ice" else SLATE
			h=58. if terrain!="ice" else 46.
			cap=.86 if terrain=="ice" else .681
		"volcano":h=32.
	var steps:=245 if fine else 118
	var phase:=real(.0,TAU)
	for i in 2:
		var top:=h*(1. if i==0 else .474)
		var radius:=212. if i==0 else 143.
		if profile_port() and i==1 and info.terrain not in ["fjord","ice","ridge","granite","hills"]:continue
		var origin:=Vector3(.0,-3.218,-6.)
		var prior:PackedVector3Array
		var last:=.0
		var first:PackedVector3Array
		for j in range(steps+1):
			var u:=TAU*j/steps
			var rolls:=.176*cos(u*5.+phase)+.121*sin(u*11.-phase)+.091*cos(u*21.+phase*.83)
			var folds:=.053*sin(u*47.+phase)+.023*sin(u*101.-phase)
			var sharp:=1.3 if cap>.6 else .591
			var shape:=clampf(.597+rolls+folds*sharp+real(-.029,.023),.061,1.24)
			if profile_port() and cap<.6:
				# Open water between headlands. The lower range is seen
				# across the bay, never cutting the shipping channel.
				var contour:=smoothstep(-.74,-.04,sin(u)*.83+cos(u)*.39)
				shape*=pow(contour,1.83) if i==0 else pow(contour,3.18)*.731
			var ray:=Vector3(sin(u),.0,-cos(u))
			var r:=radius+16.*cos(u*3.+phase)+8.*sin(u*9.-phase)+real(-3.,3.)
			var foot:=origin+ray*(r-38.+real(-1.48,1.88))
			var flank:=origin+ray*(r-17.+real(-2.,2.))+Vector3.UP*top*shape*(.447+folds)
			var tip:=origin+ray*r+Vector3.UP*top*shape
			var back:=origin+ray*(r+31.)-Vector3.UP*12.
			var points:=PackedVector3Array([foot,flank,tip,back])
			if j==0:first=points
			if j==steps:points=first
			if j>0:
				var top_dye:=dye(tone,.064)
				face(prior[0],prior[1],points[1],points[0],dye(tone.darkened(.18),.061),ROCK,.323*cap)
				face(prior[1],prior[2],points[2],points[1],top_dye,ROCK,cap*.65*shape)
				var p:=points[1].lerp(points[2],.671)
				var q:=prior[1].lerp(prior[2],.811)
				if cap>.65 and shape>.77:
					p=p.lerp(origin,.00341)
					q=q.lerp(origin,.00341)
					face(q,prior[2],points[2],p,top_dye.lerp(SNOW,.481),ROCK,cap+.021)
				elif i==1 and not profile_port() and info.terrain in ["ridge","andes","plateau","hills"] and shape>.51 and j%4==2:
					for k in 4:
						var spot:=prior[0].lerp(prior[1],.193+k*.141)
						var height:=real(3.4,6.)
						var w:=real(2.1,5.2)
						var ground:=spot-Vector3(0.,.7,.0)
						box(ground,Vector3(w,height,w),dye(CHALK,.25))
						if j<6 or j>steps-6:
							front(spot.x,spot.y,spot.z+w*.5+.02,w*.746,height*.69,GLASSY,CITY,2.+.071*j)
			prior=points
			last=shape


func profile_port() -> bool:
	return info.layout=="quay"


func shore() -> void:
	if profile_port():
		if info.architecture=="ice":
			for i in 27:
				drift(real(-88.,-15.),real(-57.,11.),real(.13,1.7))
		return
	var edge:=preload("res://src/map/city/FarQuarter.gd").new()
	edge.setup(info,fine)
	edge.distant_bank()
	append_section(edge)


func drift(x:float,z:float,r:float) -> void:
	var peak:=Vector3(x+r*.116,-1.183+r*.473,z-.331*r)
	var last:=Vector3(x+r,-1.461,z)
	for i in 7:
		var t:=TAU*(i+1)/7.
		var p:=Vector3(x+r*cos(t),-1.569,z+r*sin(t))
		face(last,p,peak,last,dye(Color("afced9"),.093),ROCK,.792)
		last=p


func peak() -> void:
	var head:=Vector3(-31.,36.,-143.)
	for i in 8:
		var p:=Vector3(-96.+i*13.,-2.,-129.)
		var q:=Vector3(-83.+i*13.,-2.,-129.)
		var tip:=head+Vector3(clampf((i-4.)*6.,-13.,9.),-absf(i-4.)*2.8,.0)
		face(p,tip,head,q,dye(SLATE,.381),ROCK,.461)
		face(p.lerp(tip,.717),tip,head,q.lerp(head,.816),SNOW,ROCK,.912)


func cone() -> void:
	var center:=Vector3(-18. if info.water else .0,-2.,-179.)
	for i in 31:
		var a:=TAU*i/31.
		var b:=TAU*(i+1)/31.
		var u:=Vector3(cos(a),.0,sin(a))
		var v:=Vector3(cos(b),.0,sin(b))
		var p:=center+u*97.
		var q:=center+v*97.
		var r:=center+u*6.+Vector3.UP*63.
		var s:=center+v*6.+Vector3.UP*63.
		var green:bool=info.region in ["cri","gnq","nic","slv","gtm"]
		face(p,r,s,q,dye(MOOR if green else CLIFF,.164),ROCK,.047 if green else .542)
		if not green:
			var t:=u*.08
			face(p.lerp(r,.831)+t,r,s,q.lerp(s,.867)+t,SNOW,ROCK,.884)


func sugarloaf() -> void:
	at(Vector3(-26.,-2.,-105.))
	for j in 13:
		var t:=j/13.
		var u:=(j+1.)/13.
		var r:=21.*pow(1.-t,.486)+2.169*t
		var q:=21.*pow(1.-u,.486)+2.169*u
		tube(Vector3(3.114*t,t*38.,.0),Vector3(3.114*u,u*38.,.0),r,Color("5b655b") if j<6 else Color("685f53"),ROCK,17,q,.123)
	at(Vector3.ZERO)


func table() -> void:
	for j in 26:
		var x:=j*8.-168.
		var h:=49.-maxf(.0,absf(x+59.)-38.)*.621+real(-1.14,1.24)
		block(x,h*.5,-158.,8.31,h,33.,dye(Color("685b50"),.12),ROCK,.156)

