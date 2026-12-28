extends "res://src/map/city/PierWorks.gd"

## Small structures on the corner and landing. Windows are on all sides.
## Matching the footprint at both detail settings keeps them on the plot.

func fenestrae(w:float,d:float,low:float,h:float,count:int,pattern:String) -> void:
	var anchor:=basis
	for side in 4:
		var length:=w if side%2==0 else d
		var z:float=(d if side%2==0 else w)*.5+.021
		var n:=count if side%2==0 else maxi(1,count-1)
		basis=anchor*Transform3D(Basis(Vector3.UP,side*PI*.5),Vector3.ZERO)
		var pitch:=length/n
		for j in n:
			var x:float=(j-(n-1)*.5)*pitch
			var dx:=pitch*.63
			var y:=low+h*.53
			var dy:=h*.619
			var is_door:=j==n/2 and low<1.03 and side==0
			if is_door:
				y=low+h*.445
				dy=h*.808
			if pattern=="fret":dx*=1.123
			var lit:=.318+.099*j+.102*side
			front(x,y,z,dx+.133,dy+.173,rim)
			front(x,y,z+.013,dx,dy,GLASSY,SERVICE if is_door else GLASS,lit)
			block(x,low+h*.551,z+.038,dx,.063,.054,rim)
			if fine or is_door:block(x,y,z+.047,.064,dy,.061,rim)
			if pattern in ["saltbox","gable","balcony","coral","fret"]:
				for e in [-1.,1.]:
					block(x+e*dx*.643,y,z+.032,dx*.234,dy+.046,.071,soot)
			if pattern in ["arcade","station","ferry"] and low<1.:
				arch(x,low+h*.799,z+.071,dx*.521,h*.158,rim,GLASSY,GLASS,lit,.064,false)
			if fine:block(x,y-dy*.496,z+.072,dx+.14,.092,.184,rim)
	basis=anchor


func cabin() -> void:
	var h:=height
	var t:=profile_name
	if t=="round":
		post(.0,-.211,.0,.374,2.026,ROCK,STONE,14)
		post(.0,-.211,.36,h*.601,1.946,PAPER,STONE,14)
		for k in 3:
			post(.0,-.211,.5+h*k*.151,.562+h*k*.151,1.986,paint,STONE,14)
		canopy(.0,-.211,h*.594,2.149,h*.255,PAPER,14,WHITE,.11,.415)
		post(.0,-.211,h*.813,h*.887,.427,paint,STONE,10)
		post(-.313,-.04,h*.861,h,.079,IRON)
		block(.0,h*.321,1.643,1.15,h*.571,.442,paint)
		front(.0,h*.321,1.872,.938,h*.459,BRONZE)
		for x in [-.343,.343]:front(x,h*.314,1.881,.04,h*.438,GOLD)
		return
	if t=="earthen":
		_earthwork(h,false)
		return
	if t=="twin":
		for e in [-1.,1.]:
			seat(Vector3(e*1.408,0.,-.338+e*.26))
			var c:=paint if e>0. else rim
			var y:float=h*(.619 if e<0. else .591)
			square(.0,.0,.0,2.693,y,2.624,c)
			fenestrae(2.693,2.624,.0,y,2,"")
			pitched(y,h-y-(.582 if e>0. else .0),1.436,1.539,soot,c)
			front(.0,y+.476,1.429,.614,.637,GLASSY,GLASS,.28)
			block(.0,y+.476,1.448,.056,.641,.082,CHALK)
			square(.51,y-.45,-.66,.327,h-y+.184,.27,IRON)
		basis=centre
		return
	if t=="woven":
		for x in [-2.192,.0,2.192]:
			for z in [-1.522,1.113]:
				post(x,z,.0,h*.604,.131,PLANK,STONE,7,.084)
				beam(x,.11,z,x*.512,1.011,z,.114,PLANK)
		block(.0,1.114,-.168,5.266,.213,3.15,PLANK)
		stairs(1.42,1.172,6,1.211,.946,PLANK)
		seat(Vector3(.0,.0,-.516))
		square(.0,1.194,.0,4.468,h*.526-1.18,2.074,paint)
		fenestrae(4.468,2.074,1.166,h*.526-1.166,3,"")
		pitched(h*.489,h*.48,2.814,1.644,Color("ae925d"),PLANK,.244)
		for k in range(-9,10):
			var x:=k*.286
			beam(x,h*.925-.453*h*absf(x/2.814),1.619,x,h*.902-.453*h*absf(x/2.814),-1.619,.121,PLANK)
		basis=centre
		return
	var two:=t in ["balcony","coral","fret","windtower","saltbox"]
	var w:=4.35 if t!="station" else 5.271
	var d:=2.55
	var top:=h*(.771 if two else .703)
	var low:=top*.488 if two else top
	var base:=.439 if t in ["station","arcade","ferry"] else .193
	seat(Vector3(0.,0.,-.528))
	square(.0,.0,.0,w+.179,base,d+.153,ROCK)
	square(.0,base,.0,w,low-base,d,paint)
	fenestrae(w,d,base,low-base,3,t)
	block(.0,low,.0,w+.33,.166,d+.273,soot)
	if two:
		var projecting:=t in ["balcony","coral","fret"]
		square(.0,low,.0,w+.016,top-low,d,paint.lightened(.093))
		fenestrae(w,d,low,top-low,3,t)
		if projecting:
			for face_id in [0,1,3]:
				var edg:=basis
				basis=edg*Transform3D(Basis(Vector3.UP,face_id*PI*.5),Vector3.ZERO)
				var run:=w if face_id==0 else d
				var offset:float=(d if face_id==0 else w)*.5
				var extension:=.711 if face_id==0 else .488
				var mark:=offset+extension
				block(.0,low,offset,run+.416,.218,extension*2.,soot)
				for j in 5:
					var x:=run*(j/4.-.5)
					beam(x,low-.828,offset+.021,x,low-.091,mark-.042,.136,rim)
					if j%2==0 or t=="coral":block(x,(top+low)*.5,mark-.037,.123,top-low,.112,rim)
				railing(-run*.49,mark,run*.49,mark,.972,rim,10,low+.026)
				if t=="coral":
					block(.0,(low+top)*.5,mark-.04,run,.622*(top-low),.041,soot)
					for k in 16:block(run*(k/15.-.5),low+(top-low)*.513,mark+.008,.071,(top-low)*.681,.05,rim)
				if t=="fret":
					for k in 9:
						var a:=run*(k/9.-.5)
						beam(a,top-.153,mark,a+run/18.,top-.499,mark,.058,rim)
						beam(a+run/18.,top-.499,mark,a+run/9.,top-.153,mark,.058,rim)
				block(.0,top,offset,run+.46,.212,2.*extension+.154,soot)
				basis=edg
	if t=="windtower":
		block(.0,top,.0,w+.246,.219,d+.31,rim)
		for x in [-1.275,.693]:
			square(x,top,.0,1.264,h-top,1.23,paint)
			for z in [-.633,.633]:
				block(x,top+(h-top)*.521,z,.994,(h-top)*.716,.044,DARK)
				for k in [-.314,.0,.314]:block(x+k,top+(h-top)*.52,z,.095,(h-top)*.783,.158,CHALK)
			block(x,h,.0,1.432,.174,1.417,CHALK)
	elif t=="coral":
		square(.0,top,.0,w+.158,.447,d+.195,paint)
		for j in 8:
			block(-2.07+j*.59,top+.56,1.214,.27,.346,.299,rim)
		post(.0,.0,top+.412,h,.756,paint,STONE,8,.18)
	else:
		pitched(top,h-top,w*.5+.331,d*.5+.243,TILE if t in ["arcade","balcony"] else soot,paint)
		if t in ["dormer","station","gable","ferry"]:
			var under:=top+.31
			var anchor:=basis
			for i in [-1.,1.]:
				basis=anchor*Transform3D(Basis.IDENTITY,Vector3(1.194*i,.0,1.211))
				square(.0,top,.0,.934,.816,.79,paint)
				front(.0,under+.074,.407,.613,.577,GLASSY,GLASS,.411)
				pitched(top+.811,.42,.574,.527,soot,paint,.079)
			basis=anchor
	basis=centre
	if t in ["station","arcade","ferry"]:
		stairs(1.541,base,3,.803,.516,ROCK)
		for x in [-2.186,2.176]:
			post(x,1.167,.0,low,.132,rim,STONE,8)
			beam(x,low-.871,1.167,x*.742,low-.146,1.167,.109,rim)
		block(0.,low-.097,1.07,w+.563,.158,1.212,soot,EAVE)


func _earthwork(h:float,opening:bool) -> void:
	# Timber ends, flared piers and tapered parapet.
	var top:=h*.682
	for s in [-1.,1.]:
		var x:float=1.893*s
		post(x,.0,.0,h-.385,1.011,paint,STONE,4,.716)
		for level in 4:
			var y:=.724+level*(h-1.521)/4.
			block(x,y,.047,1.633-.137*level,.121,1.642-.147*level,soot)
			for k in [-.377,.02,.368]:block(x+k,y,.838,.104,.137,.429,PLANK)
		post(x,.0,h-.463,h,.752,paint,STONE,4,.092)
	block(.0,top,.0,3.541,1.033,1.183,paint)
	for k in range(-3,4):square(k*.459,top+.402,.0,.204,.411,1.052,paint)
	if not opening:
		square(.0,.0,.0,3.119,top,1.658,paint)
		block(.0,top*.398,.843,.945,top*.796,.11,PLANK)
		for x in [-1.013,1.013]:
			front(x,top*.665,.836,.423,.763,soot)
	for n in range(-3,4):block(.418*n,top-.279,.334,.133,.131,1.347,PLANK)


func gate() -> void:
	var t:=profile_name
	var h:=height
	if t in ["earthen","spines"]:
		_earthwork(h,true)
		if t=="spines":
			for i in range(-1,2):post(i*1.064,.0,h*.663,h-.641*absf(i),.323,paint,STONE,5,.049)
		return
	if t=="timber":
		_passage()
		for s in [-1.,1.]:
			for i in 4:
				block(s*1.847,h*.505+i*.134,1.22,.813+i*.303,.138,.274,RED if i%2==0 else GOLD)
		return
	var main:=h*.657
	var dx:=1.982
	var fluted:=t in ["colonnade","dome","crown","lintel"]
	square(.0,0.,.0,5.521,.234,2.976,ROCK)
	for e in [-1.,1.]:
		var x:float=dx*e
		square(x,.193,.0,1.196,.536,2.493,paint)
		for z in [-.736,.736]:
			if fluted:
				post(x,z,.66,main,.336,paint,STONE,10,.251)
				post(x,z,.629,.937,.411,rim,STONE,10,.326)
				post(x,z,main-.376,main,.26,rim,STONE,10,.449)
			else:
				square(x,.684,z,.793,main-.673,.826,paint)
				for level in [1.18,main-.89]:
					block(x,level,z,.966,.173,1.028,rim)
			block(x,main,z,1.107,.279,.981,paint)
		if t in ["screen","lattice","arch","star","step","watch","parapet"]:
			square(x,.582,.0,.742,main-.57,2.171,paint)
			for i in 6:
				var y:=1.359+(main-1.882)*i/6.
				block(x,y,1.173,.521,.143,.118,rim if i%2 else soot)
		if t=="colonnade":post(x*.636,.0,.23,main,.251,paint,STONE,10,.185)
	block(.0,main+.117,.0,5.411,.413,2.512,paint)
	block(.0,main+.323,.0,5.564,.122,2.683,rim)
	if t=="lintel":
		block(.0,main+.683,.0,4.661,.649,1.284,paint)
		_star(.0,h-.932,.254,.935,5,DARK)
		block(.0,main+.048,1.294,4.932,.088,.094,RED)
	elif t in ["arch","star","lattice","screen"]:
		for z in [-1.113,1.113]:
			var prior:=Vector3(1.614,main-1.632,z)
			for k in 12:
				var a:=PI*(k+1)/12.
				var here:=Vector3(cos(a)*1.614,main-1.632+sin(a)*1.583,z)
				face(prior,here,Vector3(here.x,main,z),Vector3(prior.x,main,z),paint)
				bar(prior,here,.193,rim)
				if k%2==1:
					var u:=.5*(prior.x+here.x)
					block(u,main-.044,z,.283,.217,.161,BRASS)
				prior=here
		if t=="star":
			_star(.0,main+1.021,.0,.873,8,BRASS)
		elif t=="lattice":
			for k in 11:
				var x:=.386*(k-5)
				beam(x-.184,main+.441,.721,x+.208,h-.297,.721,.074,PLANK)
				beam(x+.208,main+.441,.721,x-.184,h-.297,.721,.074,PLANK)
			block(.0,h-.241,.0,4.382,.219,1.636,PLANK)
		else:
			arch(.0,main+.361,.045,1.984,h-main-.438,rim,paint,STONE,.3,.149,t=="screen")
			block(.0,main+.434,.0,4.267,.328,.751,paint)
	elif t=="dome":
		_crown(.0,.0,main+.354,h-main-.354,1.636,soot)
	elif t in ["watch","parapet"]:
		for i in range(-4,5):
			square(.542*i,main+.271,.0,.283,.58,2.514,paint)
		if t=="watch":
			for x in [-1.89,1.89]:
				square(x,main+.383,.0,1.004,h-main-.568,1.381,paint)
				front(x,h-.768,.696,.278,.693,DARK)
				block(x,h-.079,.0,1.31,.192,1.622,soot)
	elif t=="step":
		for j in 4:
			var dy:float=(h-main-.317)/4.
			square(.0,main+.313+j*dy,.0,4.276-j*1.071,dy,.689,paint)
			block(.0,main+.313+(j+1)*dy,.0,4.381-j*1.071,.089,.798,rim)
		front(.0,main+.949,.369,.467,.921,GLASSY,GLASS,.515)
	else:
		pitched(main+.39,h-main-.413,2.831,1.389,paint,rim)
		if t=="crown":dial(.0,main+.823,1.284,.449)
		else:
			for j in 13:front((j-6)*.364,main+.02,1.27,.151,.191,rim)


func _crown(x:float,z:float,lo:float,dy:float,r:float,c:Color) -> void:
	post(x,z,lo,lo+.211*dy,r*.931,rim,STONE,12)
	post(x,z,lo+.192*dy,lo+.446*dy,r*.891,c,EAVE,12,r)
	post(x,z,lo+.446*dy,lo+.688*dy,r,c,EAVE,12,r*.669)
	post(x,z,lo+.688*dy,lo+.791*dy,r*.669,c,EAVE,12,r*.143)
	post(x,z,lo+.785*dy,lo+dy,.097,BRASS,METAL,8,.017)
	sphere(x,lo+dy*.862,z,.115,BRASS)



func tower() -> void:
	var h:=height
	var kind:=profile_name
	var at_y:float=h*(.61 if kind in ["tank","turret","bell","clock"] else .725)
	var radius:=1.103
	var sparse:=kind in ["radio","wind","tank","mine","lift"]
	seat(Vector3(.0,.0,-.38))
	if sparse:
		_truss(at_y,1.448,.918 if kind in ["tank","lift"] else .389)
	elif kind=="spiral":
		post(.0,.0,.0,at_y,.646,soot,STONE,11)
		for i in 28:
			var a:=float(i)*PI/8.
			var center:=Vector3(cos(a)*1.011,at_y*i/28.+.114,sin(a)*1.011)
			box(center,Vector3(1.299,.153,.513),rim,STONE,.5,Basis(Vector3.UP,-a))
			var tip:=center+Vector3(cos(a)*.611,.0,sin(a)*.611)
			bar(tip,tip+Vector3.UP*.847,.062,paint)
			var end:=tip+Vector3.UP*.847
			var b:=a+PI/8.
			beam(end.x,end.y,end.z,cos(b)*1.622,end.y+at_y/28.,sin(b)*1.622,.088,paint)
	elif kind=="quay":
		for k in 5:
			post(.0,.0,k*at_y*.2,(k+1)*at_y*.2,1.28-k*.094,paint if k%2==0 else TILE,STONE,14,1.28-(k+1)*.094)
		block(.0,1.064,1.126,.788,2.049,.321,PLANK)
		for i in 3:
			block(.0,1.938+1.17*i,.987-.08*i,.318,.46,.233,GLASSY,GLASS)
	else:
		square(.0,.0,.0,3.014,.359,2.968,ROCK)
		square(.0,.356,.0,2.24,at_y-.349,2.24,paint)
		fenestrae(2.24,2.24,.436,2.318,1,"")
		for x in [-1.052,1.052]:
			for z in [-1.052,1.052]:square(x,.264,z,.214,at_y-.23,.214,rim)
		block(.0,at_y,.0,2.684,.281,2.684,rim)
		for j in 4:
			var frame:=basis
			basis=frame*Transform3D(Basis(Vector3.UP,j*PI*.5),Vector3.ZERO)
			front(.0,(2.824+at_y)*.5,1.124,.434,maxf(.173,at_y-3.),soot)
			basis=frame
	match kind:
		"quay","spiral","watch":
			post(.0,.0,at_y-.084,at_y+.127,1.652,soot,METAL,12)
			band(.0,at_y+.736,.0,1.524,.083,IRON,false)
			for i in 12:
				var a:=i*PI/6.
				var x:=cos(a)*1.516
				var z:=sin(a)*1.516
				post(x,z,at_y,at_y+.731,.033,IRON)
			post(.0,.0,at_y,h-.553,.784 if kind=="quay" else .923,GOLD if kind=="quay" else GLASSY,LAMP if kind=="quay" else GLASS,10,.819,.424)
			for i in 8:
				var a:=i*PI/4.
				post(cos(a)*.878,sin(a)*.878,at_y,h-.461,.061,soot)
			canopy(.0,.0,h-.512,1.229,.552,paint,10,paint)
		"clock","turret","bell":
			var roof:float=at_y+(h-at_y)*.601
			if kind=="clock":
				square(.0,at_y,.0,2.137,roof-at_y,2.137,soot)
				for i in 4:
					var frame:=basis
					basis=frame*Transform3D(Basis(Vector3.UP,i*PI*.5),Vector3.ZERO)
					dial(.0,(roof+at_y)*.5,1.094,minf(.69,(roof-at_y)*.351))
					basis=frame
			else:
				for s in [-.827,.827]:
					for e in [-.827,.827]:
						post(s,e,at_y,roof,.151,paint,STONE,8,.105)
				var mid:=roof-.289
				post(.0,.0,mid-.794,mid,.463,BRASS,METAL,9,.166)
				post(.0,.0,mid-.894,mid-.774,.58,BRASS,METAL,9,.435)
				sphere(.0,mid-.923,.0,.124,IRON)
			block(.0,roof,.0,2.317,.188,2.326,rim)
			if kind=="turret":_crown(.0,.0,roof,h-roof,1.181,paint)
			else:canopy(.0,.0,roof+.19,1.921,h-roof-.217,paint,4,paint)
		"tank":
			post(.0,.0,at_y-.381,at_y+.062,.773,IRON,METAL,12,1.604)
			post(.0,.0,at_y,h-.688,1.582,paint,STONE,14)
			for i in 5:
				var y:=lerpf(at_y+.063,h-.792,i*.25)
				post(.0,.0,y,y+.069,1.651,soot,METAL,14)
			canopy(.0,.0,h-.644,1.763,.646,soot,14,soot)
			pipe(-.492,.11,-.169,-.492,at_y,.0,.149,soot)
		"wind":
			var y:=h-1.278
			post(.0,.0,at_y-.188,y,.18,IRON)
			pipe(.0,y,-.83,.0,y,.711,.14,soot)
			band(.0,y,.615,1.131,.04,soot,true,16)
			for j in 12:
				var rot:=Basis(Vector3.BACK,TAU*j/12.)
				var c:=Vector3(.0,y,.617)
				bar(c,c+rot*Vector3(1.207,.0,.0),.044,IRON)
				box(c+rot*Vector3(.868,.0,.0),Vector3(.907,.229,.046),paint if j%2==0 else CHALK,METAL,.4,rot*Basis(Vector3.RIGHT,.56))
		"mine","lift":
			block(.0,at_y,.0,2.674,.234,2.364,soot)
			for s in [-1.,1.]:
				beam(1.722*s,.061,-1.493,.879*s,at_y,.561,.181,paint)
				beam(1.371*s,at_y,-.778,.462*s,h-.896,.178,.141,IRON)
				_spokes(s*.712,h-.934,.599,.673)
			if kind=="lift":
				for i in [-1.,1.]:
					beam(1.444*i,h-.339,.66,.116,h-.8,.66,.092,IRON)
				wire(Vector3(-.463,h-.706,-.321),Vector3(-2.918,h-.319,-.325),.065,.059,IRON)
				block(-2.316,h-1.251,-.325,.091,1.702,.121,soot)
				square(-2.316,h-3.482,-.329,1.302,1.721,1.283,paint)
				block(-2.316,h-2.391,-.329,1.329,.643,1.316,GLASSY,GLASS)
			else:
				for x in [-.71,.71]:beam(x,h-.42,.116,x,.131,1.113,.062,IRON)
		"radio":
			post(.0,.0,at_y-.073,h,.204,IRON,METAL,6,.046)
			for j in 4:
				var y:=at_y+j*.431
				block(.0,y,.0,2.45-j*.45,.11,.121,RED if j%2 else CHALK)
				pipe(-.587,y,.0,-.587,y,.273,.23,rim)
			light(.0,h,.0,.152,RED)
	basis=centre


func _truss(h:float,lo:float,hi:float) -> void:
	for x in [-1.,1.]:
		for z in [-1.,1.]:
			beam(lo*x,.0,lo*z,hi*x,h,hi*z,.169,paint)
			square(lo*x,.0,lo*z,.47,.329,.461,ROCK)
	for j in 3:
		var u:float=j/3.
		var v:float=(j+1)/3.
		var w:=lerpf(lo,hi,u)
		var t:=lerpf(lo,hi,v)
		for s in [-1.,1.]:
			beam(-w,h*u,w*s,w,h*u,w*s,.114,soot)
			beam(w*s,h*u,-w,w*s,h*u,w,.111,soot)
			for k in [-1.,1.]:
				beam(w*k,h*u,w*s,-t*k,h*v,t*s,.064,paint)
				beam(w*s,h*u,w*k,t*s,h*v,-t*k,.064,paint)

