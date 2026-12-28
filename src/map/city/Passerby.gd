extends "res://src/map/city/BlockMesh.gd"
## The two leg chains are parameterised by height in the shader. This
## keeps distant commuters in a single draw call and plants each foot.

const SIGN:=Color("e9cea1")
const LEATHER:=Color("2b2221")
const COATS:=[Color("4d5859"),Color("2e364b"),Color("8d5641"),Color("676962"),
	Color("493b31"),Color("ad946d"),Color("8d8d85"),Color("5b443f")]


func form(index: int, old: bool, tropical: bool, medic: bool=false) -> void:
	var coat: Color=COATS[index%COATS.size()]
	var pants: Color=Color("4c443c") if index%2 else Color("2b3640")
	var head: Color=Color("8b563d") if tropical else pick([Color("cb9971"),Color("d6996d"),Color("a16d47")])
	var hat:=(old and index%3!=2) or index%5==1
	var hair:Color=Color("262321") if index%3 else Color("563922")
	if index==2:hair=Color("533126")
	if index==3:hair=Color("b4ada0")
	if index==5:hair=Color("734437")
	var long_coat:=index in [0,2,5]
	if tropical:
		coat=[Color("c6c1a0"),Color("d7b66e"),Color("c89378"),Color("ddccac")][index%4]
		hat=old and index%4<2
	if medic:
		coat=Color("cf4828")
		pants=Color("1e3039")
		hat=false
	# A tailored jacket with tapered waist and flat hem.
	var width:=real(.144,.183) if index%2==0 else real(.174,.204)
	var last:PackedVector3Array
	var rows: Array=[[.78,width+.012,.132],[1.031,width-.008,.111],[1.346,width+.021,.126],[1.412,width,.102],[1.459,.082,.084]]
	for row in rows:
		var line:=PackedVector3Array()
		for i in 10:line.append(Vector3(cos(i*TAU/10.)*row[1],row[0],sin(i*TAU/10.)*row[2]))
		if not last.is_empty():
			for i in 10:
				var j:=(i+1)%10
				face(last[i],line[i],line[j],last[j],coat,MAN,.0)
		last=line
	block(.0,1.406,.097,.155,.116,.031,SIGN,MAN,.0)
	var trim:=coat.darkened(.371)
	block(.0,1.173,.126,.022,.393,.017,trim,MAN,.0)
	if long_coat:
		# Hanging folds overlap the knee joint. Vertices at the hem share
		# leg phase so the two panels separate naturally during a step.
		for side in [-1.,1.]:
			var hem:=.578 if old else .653
			var q:=Vector3(side*.092,hem,.0)
			tube(q,Vector3(side*.078,.929,0.),.143,coat,MAN,9,.117,.15+.05*side)
		block(.0,1.349,.079,.333,.128,.092,Color("c6a772") if old else Color("e4c094"),MAN,.0)
		block(-.112,1.218,.127,.093,.342,.039,Color("c6a772") if old else Color("e4c094"),MAN,.0)
	else:
		for s in [-1.,1.]:
			bar(Vector3(s*.094,1.39,.087),Vector3(.0,1.267,.131),.05,coat.lightened(.113),MAN,.0)
		block(.0,.908,.013,width*1.963,.052,.242,trim,MAN,.0)
	tube(Vector3(0.,1.368,.004),Vector3(.0,1.531,.013),.071,head,MAN,7,-1.,.0)
	tube(Vector3(.0,1.468,.043),Vector3(.0,1.541,.027),.063,head,MAN,9,.092,.0)
	tube(Vector3(.0,1.534,.027),Vector3(.0,1.627,.022),.092,head,MAN,9,.098,.0)
	tube(Vector3(0.,1.615,.016),Vector3(0.,1.687,.006),.106,hair,MAN,9,.083,.0)
	tube(Vector3(0.,1.683,.006),Vector3(0.,1.714,.002),.083,hair,MAN,9,.039,.0)
	tube(Vector3(0.,1.497,-.037),Vector3(.0,1.621,-.03),.064,hair,MAN,7,.088,.0)
	block(0.,1.55,.12,.028,.032,.027,head,MAN,.0)
	for sign_x in [-1.,1.]:
		block(.038*sign_x,1.581,.108,.021,.013,.019,LEATHER,MAN,.0)
		block(.08*sign_x,1.554,.014,.038,.041,.059,head,MAN,.0)
	if index in [2,5] and not medic:
		tube(Vector3(-.008,1.407,-.088),Vector3(.0,1.634,-.069),.053,hair,MAN,8,.073,.0)
		tube(Vector3(-.041,1.511,-.153),Vector3(.0,1.575,-.117),.061,hair,MAN,7,.043,.0)
	if hat:
		var hatting:=Color("bfa574") if tropical else coat
		var rim:=.174 if old else .121
		tube(Vector3(.0,1.649,.019),Vector3(.0,1.664,.02),rim,hatting,MAN,11,rim,.0)
		tube(Vector3(.0,1.662,.012),Vector3(.0,1.754,.011),.111,hatting,MAN,10,.082,.0)
		tube(Vector3(.0,1.668,.014),Vector3(.0,1.691,.014),.113,LEATHER,MAN,10,.108,.0)
		if not old:block(.0,1.659,.118,.187,.024,.106,hatting,MAN,.0)
	if medic:
		for y in [1.204,1.284]:
			tube(Vector3(0.,y,.0),Vector3(.0,y+.044,.0),.18,Color("f6e49b"),MAN,8,.181,.0)
		block(.0,1.528,.128,.156,.063,.017,Color("a1d5dd"),MAN,.0)
	for s in [-1.,1.]:
		var x: float=.084*s
		var leg:float=.15+.05*s
		var arm:float=.35+.05*s
		for j in 2:
			var y:float=.093+.386*j
			tube(Vector3(x,y,0.),Vector3(x,y+.402,0.),.066+.011*j,pants,MAN,7,.079+.014*j,leg)
		block(x,.051,.048,.131,.101,.242,LEATHER,MAN,leg)
		var shoulder:=Vector3(width*s,1.341,.012)
		var elbow:=Vector3((width+.047)*s,1.091,-.022)
		var wrist:=Vector3((width+.029)*s,.826,.063)
		tube(elbow,shoulder,.07,coat,MAN,7,.089,arm)
		tube(wrist,elbow,.051,coat,MAN,7,.067,arm)
		tube(wrist-Vector3(0.,.099,0.),wrist,.042,head,MAN,6,.044,arm)
		if index%4==1 and s<0. and not medic:
			block(x*2.81,.584,.072,.113,.261,.358,LEATHER,MAN,arm)
			block(x*2.81,.711,.072,.033,.089,.137,LEATHER,MAN,arm)
			block(x*3.49,.576,.062,.028,.111,.052,Color("ae7e53"),MAN,arm)
	if index%4 in [0,3] and not medic:
		var bag:=Color("6b4931") if old else Color("314044")
		if index%4==3:
			block(.0,1.166,-.173,.297,.381,.157,bag,MAN,.0)
			block(.0,1.091,-.26,.244,.197,.068,bag.darkened(.117),MAN,.0)
			for s in [-1.,1.]:
				bar(Vector3(s*.116,1.331,-.141),Vector3(s*.098,1.408,.075),.048,bag,MAN,.0)
				bar(Vector3(s*.098,1.408,.075),Vector3(s*.142,1.114,.119),.037,bag,MAN,.0)
		else:
			bar(Vector3(.129,1.382,.116),Vector3(-.169,.991,.128),.038,LEATHER,MAN,.0)
			block(-.138,.971,.144,.204,.156,.087,LEATHER,MAN,.0)
			block(-.138,1.013,.193,.217,.067,.042,Color("815735"),MAN,.0)

