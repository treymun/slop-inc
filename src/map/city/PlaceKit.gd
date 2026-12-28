extends "res://src/map/city/BlockMesh.gd"
## Complete hard scenery. Frontage is drawn along local X, out towards +Z.
## Every piece has a real back or an enclosing wall behind it.

const IRON := Color("354049")
const BRONZE := Color("806042")
const VERDE := Color("3e6862")
const DARK := Color("181f27")
const CHALK := Color("c9c4b1")
const GOLD := Color("ffcd79")
const GLINT := Color("92d5ef")
const WHITE := Color("f5e9ce")
const RED := Color("df3520")
const GREY := Color("787876")
const GLASSY := Color("30516b")

var info: Dictionary
var section: String
var fixture: String
var quarter: String
var rise := 0
var setback_m := .0
var historic: bool
var harbour: bool
var tokyo: bool
var hall: bool
var boulevard: float
var sidewalk: float
var signs: Array = []
var residents: Array = []
var lamp_points: Array = []
var clock_base := Transform3D.IDENTITY
var lamps_neon: Array = []
var neon_count := 0


var style:String
var plaza:=false
var hillside:=false
var market:=false
var siding:=false
var intimate:=false
var cool:=false
var address_count:=0
var turn_left:=false


func scheme(profile:Dictionary) -> void:
	info=profile
	historic=info.archive
	harbour=info.water
	style=info.architecture
	var plan:Array=info.get("plan",[4.2,1.1,"axial","boulevard","masonry",1])
	boulevard=plan[0]
	setback_m=plan[1]
	section=plan[2]
	fixture=plan[3]
	quarter=plan[4]
	rise=plan[5]
	if historic:
		boulevard=maxf(3.35 if info.layout=="rail" else 3.02,boulevard*.90)
		rise=mini(rise,1)
		if quarter=="tower" and info.region!="usa":quarter="masonry"
		if quarter=="slab":quarter="stone"
		if fixture=="walkways":fixture="cables"
	if not historic and info.broadcast:
		if quarter=="tower":rise=mini(1,rise)
		if section=="mall":section="axial"


func append_section(section) -> void:
	var offset:=vertices.size()
	vertices.append_array(section.vertices)
	normals.append_array(section.normals)
	colours.append_array(section.colours)
	uv.append_array(section.uv)
	tags.append_array(section.tags)
	indices.resize(indices.size()+section.indices.size())
	var base:int=indices.size()-section.indices.size()
	for i in section.indices.size():indices[base+i]=section.indices[i]+offset
	signboards.append_array(section.signboards)
	residents.append_array(section.residents)


func resident(point:Vector3,direction:float,kind:String,minimum:float,costume:int=0) -> void:
	# Attached at build time so people move with the actual stall,
	# stair or seat, even when its entrance faces a side street.
	var forward:=basis.basis*Vector3(sin(direction),.0,cos(direction))
	residents.append([basis*point,atan2(forward.x,forward.z),kind,minimum,costume])


func arch(x:float,y:float,z:float,r:float,rise:float,frame:Color,pane:Color,kind:int=GLASS,ckt:float=.4,thick:float=.107,lattice:bool=false) -> void:
	var n:=10 if fine else 7
	var origin:=Vector3(x,y,z)
	var prev:=origin+Vector3.RIGHT*r
	for i in n:
		var a:=PI*(i+1.)/n
		var p:=origin+Vector3(cos(a)*r,sin(a)*rise,0)
		face(origin,prev,p,origin,pane,kind,ckt)
		bar(prev,p,thick,frame)
		if lattice:bar(origin,p,.028,frame)
		prev=p


func gable(w:float,base:float,y:float,depth:float,tint:Color,roof:Color,trim:Color,span:float=.316) -> void:
	var top:=Vector3(0.,y,span)
	var front_edge:=Vector3(w*.5,base,span)
	var out:=Vector3(.0,.0,-depth)
	var edge:=w*.5
	face(Vector3(-edge,base,.0),top,Vector3(edge,base,.0),Vector3(-edge,base,.0),tint)
	for s in [-1.,1.]:
		var corner:=front_edge*Vector3(s,1.,1.)
		face(top,corner,corner+out,top+out,roof,EAVE)
		bar(corner,top,.142,trim)
		bar(corner,corner+out,.117,trim)


func plaque(text:String,x:float,y:float,z:float,w:float,board:Color,ink:Color,on:bool=false) -> void:
	var scale:=minf(.504,w/maxf(1.,text.length())*1.031)
	var h:=maxf(.42,scale*1.723)
	block(x,y,z,w,h,.126,board)
	block(x,y+h*.467,z+.069,w-.047,.032,.033,ink)
	block(x,y-h*.467,z+.069,w-.047,.032,.033,ink)
	lettering(text,Vector3(x,y,z+.078),scale,ink,on,true)


func signal_glass(x:float,y:float,z:float,w:float,h:float,active:bool,gate:float,ink:=GLASSY) -> void:
	front(x,y,z,w,h,ink,SERVICE if active else GLASS,gate)
	if h>1.461:
		block(x,y,z+.023,.066,h,.053,IRON)
		block(x,y+h*.284,z+.032,w,.059,.047,IRON)


func entrance(x:float,w:float,y:float,colour:Color,edge:Color,primary:bool,z:=.127) -> void:
	var glass:=dye(GLASSY,.231)
	var gate:=real(.061,.797)
	var h:=y-.161
	block(x,h*.5,z,w,h,.181,edge)
	signal_glass(x,h*.5,z+.104,w-.191,h-.321,primary,gate,glass)
	for s in [-1.,1.]:
		block(x+w*.14*s,.968,z+.139,.039,.297,.061,BRONZE,METAL)
		block(x+w*.44*s,h*.5,z+.08,.128,h,.12,colour)
	front(x,h*.5,z+.193,w-.085,h-.046,colour.darkened(.301),SHUTTER,-.1 if primary else gate)


func loading(x:float,y:float,z:float,w:float,tint:Color) -> void:
	block(x,y*.5,z,w,y,.143,IRON)
	for i in range(5):
		var cx:=x+w*(i-2)*.196
		block(cx,y*.51,z+.041,w*.186,y*.938,.102,tint)
	front(x,y*.72,z+.104,w*.859,y*.247,GLASSY,GLASS,real(.122,.74))
	for j in [-.338,-.08,.16,.338]:block(x+w*j,y*.721,z+.123,.059,y*.249,.031,IRON)
	for s in [-1.,1.]:block(x+s*w*.33,.49,z+.14,.074,.941,.078,GREY)
	front(x,y*.5,z+.21,w*.95,y*.94,tint.darkened(.27),SHUTTER,.511)

