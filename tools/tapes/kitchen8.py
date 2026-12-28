"""Tape two. Morning above the docks. The camera is balanced on the bread bin.

Clocks, handles and handwriting are scene evidence. Nothing here, including
the actor or steam, is projected media. The television on the porter’s cart
will later carry this negative.
"""
import random
from math import sin,cos,radians,degrees,pi,sqrt,exp,atan2
import bpy
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
import tape_scene as T
import cast_geo8 as G
import mortuary8 as M
from mortuary8 import anchor,parent,box,ring,mesh,text,noise_mat,hose,rod,source
from working8 import op_camera,set_up,move,animate,path,key,smooth,rx,ry,rz,TAU
from wardrobe8 import cloth

TOTAL=366
TOP=.832


def prepare(tid,s):
    # Same jaw, iris, nose profile and adult as in the 1997 negative, seen
    # here at the other end of the recorder's service life.
    role=list(G.CAST[0])
    role[1]=.727
    identity=len(G.CAST)
    assert identity%3==0
    G.CAST.append(tuple(role))
    who=dict(identity=identity,outfit="pullover",dye=1,cut="bob02",tight_collar=True,
             expression="weak",beats=[[1,.19],[14,.39],[36,.31],[133,.76],[217,.19],[296,.43],[337,.75],[348,.49],[365,.26]],
             blink=[11,38,71,96,135,171,211,243,289,314,334,361],
             gaze=[[1,-.43,-.62],[8,.07,.34],[14,.06,.41],[24,.79,-.31],[55,-.032,-.21],
                 [194,-.751,-.34],[230,-.32,-.55],[275,-.15,-.59],[306,-.257,-.49],
                 [311,-.71,-.31],[320,-.59,-.281],[326,.116,.347],[349,.068,.195],[363,-.235,.03]],
             gripR=[[1,.08],[28,.21],[104,.31],[210,.257],[234,.117],[247,.187],[255,.383],[272,.394],[288,.389],
                    [291,.317],[298,.06],[311,.251],[331,.427],[359,.331]],
             gripL=[[1,.38],[24,.33],[127,.37],[193,.32],[262,.43],[325,.233],[338,.13],[366,.225]])
    cues=[[1,"small contact against the bread bin, kettle simmer"],[9,"distant harbor bell"],
          [29,"Mara steps away from the recorder"],[49,"If you've found this one, love,"],
          [130,"you've already posted the first one."],[152,"loose valve ticks on the stove"],
          [188,"whistle rises"],[213,"step comes back"],[235,"floorboard"],
          [254,"fingertip on the rim"],[259,"cup turns"],[283,"base drags over wood grain"],
          [308,"the chair shifts"],[322,"cabinet catches sleeve"],[340,"breath close"],[357,"two taps inside a cold cup"]]
    set_up(s,stage,"home",who,"vhs","Tape 02. The private end of a cassette which reached the ward before it was recorded.",
        cues,wear=.83,counter=677,dropouts=[.42,6.93,11.96])
    s["vhs"].update(violence=.133)


def tableware():
    global oak,elm,honey,brass,milk,gold,ash,blue,iron,terra,soot,olive,mint,moss,water,mud,ink,fog,grain,curtain,linen,black,light
    M.metalwork()
    oak=noise_mat("Wax • end grain",(.054,.021,.007),(.244,.101,.028),5.7,.37,0.,(.28,27.,13.),.00049)
    elm=noise_mat("Pantry wood",(.032,.018,.01),(.246,.094,.034),6.6,.58,.04,(9.7,13.,.44),.00066)
    honey=noise_mat("Shaped ash",(.089,.044,.018),(.448,.235,.064),8.4,.38,0.,(.57,6.7,6.7),.00029)
    brass=noise_mat("Warm brass",(.082,.041,.009),(.493,.29,.094),35,.287,.71,(1.,1.,2.),.00017)
    milk=noise_mat("Glazed bone",(.438,.447,.367),(.733,.696,.578),86,.219,.085,(1.,1.,1.),.000067)
    gold=noise_mat("Old yellow glaze",(.269,.107,.018),(.659,.333,.064),16,.284,.095,(1.,1.,1.8),.000084)
    ash=noise_mat("Smoke",(.048,.039,.037),(.134,.096,.074),54,.73,.053)
    blue=noise_mat("Enamel pan",(.017,.054,.081),(.043,.146,.237),33,.252,.18,(1.,1.,3.),.00011)
    iron=noise_mat("Stovetop",(.016,.017,.015),(.036,.039,.041),8.9,.49,.46,(1.,1.,2.),.00023)
    terra=noise_mat("Chipped oxblood",(.147,.016,.012),(.442,.053,.024),42,.263,.24,(1.,1.,4.),.00019)
    soot=noise_mat("Plaster hearth",(.072,.092,.087),(.224,.273,.236),3.1,.914,0.,(1.19,.678,.735),.002)
    olive=noise_mat("Cuttings",(.021,.057,.013),(.117,.223,.035),56,.37)
    mint=noise_mat("Wall cupboard",(.064,.163,.149),(.143,.235,.197),4.4,.437,.02,(9,15,.408),.00053)
    moss=noise_mat("Painted softwood",(.017,.066,.063),(.066,.142,.118),7.45,.524,.015,(2.97,3.37,.89),.00067)
    water=noise_mat("Leaf tea",(.059,.017,.003),(.197,.06,.013),38,.135,.23,(1.,1.,1.),.000003)
    mud=noise_mat("Street",(.056,.062,.073),(.142,.146,.14),13,.67,.183)
    ink=noise_mat("Black print",(.019,.016,.009),(.052,.048,.042),98,.71)
    grain=noise_mat("Old flour sack",(.181,.113,.051),(.486,.397,.194),36,.79,.045)
    fog=T.L.mat("The other shore",(.377,.449,.491),emit=(.318,.449,.58),emit_strength=1.73)
    light=T.L.mat("Light behind the glass",(.427,.469,.464),emit=(.394,.561,.767),emit_strength=2.51)
    curtain=cloth("Checked orange",(.312,.083,.028),(.618,.276,.081),.81,.21,.00346)
    linen=cloth("Washed border",(.223,.169,.085),(.502,.444,.29),.741,.115,.0038)
    black=cloth("Rubber feet",(.008,.01,.013),(.021,.022,.022))


def lathe(name,pos,profile,m,segments=60):
    # Section is radius, height in metres and optional glaze on the
    # interval below. Leave a real lip on the mug.
    vertices=[];faces=[];layers=[]
    mats=[m]
    for j,row in enumerate(profile):
        r,z=row[:2]
        mat=row[2] if len(row)>2 else m
        if mat not in mats:mats.append(mat)
        for i in range(segments):
            u=TAU*i/segments
            vertices.append((cos(u)*r,sin(u)*r,z))
            if not j:continue
            k=(j-1)*segments
            a=k+i;b=k+(i+1)%segments
            faces.append((a,b,b+segments,a+segments))
            layers.append(mats.index(mat))
    ob=mesh(name,vertices,faces,m)
    ob.location=pos
    for mat in mats[1:]:ob.data.materials.append(mat)
    for p,i in zip(ob.data.polygons,layers):
        p.use_smooth=True
        p.material_index=i
    return ob


def sphere(name,p,size,m):
    v=[]
    for i in range(21):
        z=pi*(i/20.-.5)
        v.append((size[0]*cos(z),size[2]*sin(z)))
    o=lathe(name,p,v,m,40)
    o.scale.y=size[1]/size[0]
    return o


def cup(name,p,dye,amount,chip=False):
    g=anchor(name,p)
    def add(o):o.parent=g;return o
    side=0.
    add(lathe("Fired and dipped",(0.,0.,0.),[(.001,.004),(.024,.004),(.029,.0004,ash),(.036,.0005,ash),
        (.041,.003),(.044,.009),(.045,.019),(.045,.024,dye),(.045,.027),(.045,.029,dye),(.045,.087),
        (.045,.094,dye),(.045,.099),(.0448,.101),(.0439,.1023,dye),(.042,.1024,dye),
        (.0411,.101,dye),(.041,.098),(.041,.019),(.039,.014),(.032,.011),(.001,.011)],milk))
    add(hose("Cup handle",dye,.0063,[(.041,0,.084),(.075,0,.088),(.088,0,.069),(.084,0,.043),(.07,0,.032),(.042,0,.027)]))
    for z in (.084,.027):
        add(sphere("Root",(.045,0,z),(.008,.009,.008),dye))
    for i in range(9):
        a=i*TAU/9.
        point=V((.04496*cos(a),.04496*sin(a),.055))
        add(rod("Print",point*.996,point*1.009,.0103,dye,18))
        for n in range(6):
            t=n*pi/3.
            q=point*1.0087+V((-.0062*sin(a)*cos(t),.0062*cos(a)*cos(t),.0062*sin(t)))
            add(rod("Petal",q,q+V((.00055*cos(a),.00055*sin(a),0.)),.00252,milk,12))
        add(rod("Heart",point*1.01,point*1.021,.00244,gold))
    if amount:
        add(lathe("Steam line",(0,0,amount),[(.0416,-.0001),(.041,.00076),(.039,.00015),(.037,0),(.001,0)],water))
        for i in range(22):
            a=pi*(-.173+i*.0121)
            add(sphere("Bubbles",(.0394*cos(a),.0393*sin(a),amount+.0007),(.0007,.00065,.00049),M.brass))
    if chip:
        add(hose("Hairline",ash,.000244,[(-.004,-.04476,.101),(-.006,-.04488,.094),(-.005,-.04498,.09),(-.007,-.04461,.081)],False))
        add(sphere("Chip",(-.004,-.04365,.101),(.003,.0024,.00191),ash))
    return g


def steam(p,name,scale,phase,density=.31):
    # One hollow, coiling plume swept upward along its local centreline.
    # Width and opacity fall to nothing by the last ring. The noise field
    # advects through this surface at a separate, faster rate.
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.surface_render_method="BLENDED"
    mat.use_transparency_overlap=True
    tree=mat.node_tree
    new=tree.nodes.new
    link=tree.links.new
    bs=tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(.791,.759,.688,1.)
    bs.inputs["Roughness"].default_value=1.
    bs.inputs["Emission Color"].default_value=(.815,.829,.842,1.)
    bs.inputs["Emission Strength"].default_value=.619
    tc=new("ShaderNodeTexCoord")
    mp=new("ShaderNodeVectorMath");mp.operation="ADD"
    link(tc.outputs["Generated"],mp.inputs[0])
    animate(mp.inputs[1],"default_value",[(1,(.084,phase,1.)),(TOTAL,(.927+phase,phase-.317,-6.7))])
    tex=new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value=3.5
    tex.inputs["Detail"].default_value=2.4
    tex.inputs["Roughness"].default_value=.593
    link(mp.outputs[0],tex.inputs[0])
    fade=new("ShaderNodeSeparateXYZ")
    link(tc.outputs["Generated"],fade.inputs[0])
    grad=new("ShaderNodeMapRange")
    grad.inputs[1].default_value=.091
    grad.inputs[2].default_value=.97
    grad.inputs[3].default_value=density
    grad.inputs[4].default_value=.0
    link(fade.outputs["Z"],grad.inputs[0])
    cloudy=new("ShaderNodeMapRange")
    cloudy.inputs[1].default_value=.371
    cloudy.inputs[2].default_value=.718
    link(tex.outputs[0],cloudy.inputs[0])
    opacity=new("ShaderNodeMath")
    opacity.operation="MULTIPLY"
    link(grad.outputs[0],opacity.inputs[1])
    link(cloudy.outputs[0],opacity.inputs[0])
    link(opacity.outputs[0],bs.inputs["Alpha"])
    def plume(f):
        verts=[]
        for i in range(48):
            h=i/47.
            b=.104*f+phase
            z=h*.469
            x=.028*sin(4*h+b*.47)*h+.092*h*h+.011*sin(b-17.*h)*h
            y=.032*cos(6*h+b*.341)*h-.015*h
            r=.005+.095*h**1.22
            for j in range(12):
                a=TAU*j/12.
                d=r*(.934+.138*cos(2*a+14*h-b)+.246*sin(a+9*h+b*.561)+.14*sin(3.*a-6*h))
                verts.append(((x+d*cos(a))*scale,(y+d*sin(a))*scale,z*scale))
        return verts
    o=mesh(name,plume(1),[(i,i+1 if i%12!=11 else i-11,i+13 if i%12!=11 else i+1,i+12) for i in range(47*12)],mat)
    o.location=p
    o.visible_shadow=False
    o.shape_key_add(name="Thread")
    for f in range(9,TOTAL+9,8):
        s=o.shape_key_add(name="Air %03d"%f)
        s.data.foreach_set("co",np.array(plume(f),dtype=np.float32).ravel())
        animate(s,"value",[(f-8,0.),(f,1.),(f+8,0.)])
    return o


def outside(rng):
    # The return address is a view across Gdańsk shipyard at first light.
    # Three lattice cranes and an unlit ferry, modelled, behind actual glass.
    box("Morning",(28.,.08,20.),(-3.,9.,-.3),light,0)
    box("Low cloud",(17.,.24,3.),(-3.,7.95,-.056),fog,0)
    box("Water",(24.,13.,.1),(-1.,5.,.022),mud,0)
    for i in range(66):
        x=-9.+i*.173
        z=rng.uniform(.56,1.16)
        box("Works",(.27,.431,z),(x,6.243,z*.5),mud if i%3 else ash,0)
        if i%5==0:
            rod("Vent",(x,6.151,z),(x,6.151,z+rng.uniform(.19,.89)),.018,mud,8)
    for i,(x,y,r) in enumerate([(-2.92,4.16,1.),(-2.16,5.121,.817),(-1.47,4.813,.912),(-.44,5.74,.634)]):
        g=anchor("Port crane",(x,y,0.))
        g.scale=(r,)*3
        g.rotation_euler.z=.18+.14*i
        def crane(o):o.parent=g;return o
        crane(box("House",(.264,.194,.194),(0,0,1.334),mud))
        crane(box("Safety",(.109,.191,.112),(-.112,-.064,1.467),ash))
        crane(box("Cab",(.069,.024,.059),(-.129,-.168,1.481),M.amber))
        for s in (-1,1):
            x=.091*s
            crane(rod("Rail",(x*2.1,0,.192),(x,0,1.367),.031,ash))
            crane(rod("Return",(x,0,1.236),(-.082,0,1.981),.014,mud))
            crane(rod("Cable",(-.091,0,1.951),(.68,0,2.041),.0037,ash))
            crane(rod("Boom",(.01,s*.045,1.413),(.73,.0,2.071),.017,mud))
        crane(rod("Boom",(.122,0,1.426),(.749,0,2.116),.017,mud))
        crane(rod("Load",(.707,0,2.044),(.707,0,1.26),.006,ash))
        crane(rod("Brace",(-.399,0,1.31),(-.086,0,1.951),.008,mud))
        crane(box("Ballast",(.294,.126,.134),(-.319,0,1.31),ash))
        crane(sphere("Warning",(-.082,0,1.981),(.015,.015,.018),M.pilot))
        for k in range(5):
            crane(rod("X",(-.14,0,.323+k*.184),(.12,0,.538+k*.184),.007,mud))
    g=anchor("Morning crossing")
    parent(g,[box("Ship",(.762,.121,.132),(0,0,0),ash,.016),
              box("Wheelhouse",(.422,.119,.107),(.028,0,.109),milk),
              box("Window",(.353,.011,.058),(.035,-.058,.118),iron)]+
              [box("Funnel",(.064,.08,.147),(-.041-.104*i,0,.216),iron) for i in range(2)])
    animate(g,"location",[(1,(-2.131,3.51,.742)),(TOTAL,(-1.029,3.51,.742))],"LINEAR")


def shades(rng):
    for side,x in enumerate([-1.52,-.115]):
        vertices=[];faces=[];styles=[]
        for i in range(57):
            for j in range(72):
                u=i/56.
                v=j/71.
                free=(1.+(-1 if side else 1)*.17*sin(pi*v))*.256
                a=u*TAU*5.17+v*.921
                vertices.append((x+(-1 if side else 1)*(free*u-.021*sin(v*pi)),
                       1.318+.044*cos(a)+.01*sin(6.55*v+u),2.631-1.654*v+.011*cos(a+1.5*v)+.009*cos(11.*pi*u)))
                if i and j:
                    k=i*72+j
                    faces.append((k-73,k-1,k,k-72))
                    styles.append(int((i in [4,53,55,56]) or j in [2,4,61,65,66,69,70,71] or (j%7==2 and i%6==1)))
        ob=mesh("Curtain",vertices,faces,curtain)
        ob.data.materials.append(linen)
        for face,sty in zip(ob.data.polygons,styles):
            face.material_index=sty
            face.use_smooth=True
        ob.shape_key_add(name="Still")
        s=ob.shape_key_add(name="Breeze")
        for j,(x,y,z) in enumerate(vertices):
            dr=.101*max(0.,(2.631-z)/1.659)**1.764
            s.data[j].co=(x+.34*dr*sin(7.96*z),y-dr,z+.084*dr)
        animate(s,"value",[(1,.168),(53,.141),(91,.764),(126,.619),(181,.926),(227,.133),(312,.4),(362,.171)])


def pantry(rng):
    T.L.world((.239,.308,.399),.061)
    box("Wall",(5.081,.16,3.13),(2.381,1.68,1.54),soot)
    box("Alcove",(1.44,.16,3.18),(-2.227,1.68,1.54),soot)
    box("Sill wall",(1.64,.16,.876),(-.83,1.68,.434),soot)
    box("Lintel",(1.64,.16,.441),(-.83,1.68,2.92),soot)
    box("Panelling",(.151,4.801,3.1),(-1.83,.1,1.52),soot)
    box("Floor",(5.68,5.38,.124),(.316,0,-.062),elm)
    box("Cupboard wall",(.153,5.14,3.13),(2.52,0,1.52),mint)
    box("Wall behind",(5.96,.13,3.13),(0,-2.7,1.56),elm)
    box("Ceiling",(5.7,5.26,.102),(.315,0,3.),soot)
    for x in [-1.511,-.886,-.168]:
        box("Mullion",(.077,.119,1.939),(x,1.51,1.793),milk,.0034)
        box("Inner moulding",(.051,.029,1.939),(x,1.443,1.793),honey,.003)
    for z in [.877,1.863,2.01,2.674]:
        box("Bead",(1.36,.117,.061),(-.836,1.534,z),milk)
    for x in [-1.189,-.536]:
        box("Pane",(.625,.003,1.749),(x,1.553,1.819),M.glass,.0002)
    for i in range(75):
        x=rng.uniform(-1.478,-.191)
        z=rng.uniform(.917,2.19)
        r=rng.uniform(.0006,.0023)
        rod("Spilled rain",(x,1.497,z),(x-r*.36,1.497,z+r*rng.uniform(.4,6.8)),r,fog if i%6 else M.glass,6)
    box("Stone sill",(1.613,.303,.057),(-.83,1.494,.869),milk,.012)
    rod("Pull",(-1.648,1.373,2.651),(-.054,1.373,2.651),.018,brass)
    shades(rng)
    outside(rng)
    sill()
    # Small appliances and a mirror-less sideboard. Every dial, door
    # pull, note and bottle has a return line in the alternate ending.
    box("Counter",(2.139,.584,.867),(.907,1.363,.434),moss,.011)
    box("Slate",(2.181,.654,.067),(.887,1.354,.874),ash,.013)
    for x in [.082,.547,1.012,1.477]:
        for z in [.397,1.875]:
            box("Built in",(.455,.364,.83),(x,1.416,z),mint,.012)
            box("Panel",(.396,.027,.724),(x,1.227,z),moss,.011)
            box("Inset",(.349,.013,.681),(x,1.212,z),mint,.007)
            for h in (-.047,.047):
                rod("Bracket",(x-.159,1.244,z-.222+h),(x-.159,1.14,z-.222+h),.0067,brass)
            rod("Pull",(x-.159,1.144,z-.277),(x-.159,1.144,z-.167),.0094,brass)
    for x,wide,dye in [(0.,.064,terra),(.132,.037,milk),(.29,.064,honey),(.448,.065,milk),(.724,.055,milk),(.854,.069,blue)]:
        height=rng.uniform(.087,.233)
        g=anchor("Tea tin",(x,1.249,.909))
        parent(g,[rod("Tin",(0,0,0),(0,0,height),wide,dye,36),
            rod("Lid",(0,0,height),(0,0,height+.012),wide+.004,brass,36),
            ring("Lip",(0,0,.011),wide,.0023,ash,"XY"),
            ring("Lint",(0,0,height-.023),wide,.0031,gold,"XY")])
    # The clock is running. It shows 6:01. Three ticks after her hand
    # turns the handle the second hand backs up just once.
    dial=anchor("The kitchen clock",(-.48,1.419,1.613))
    dial.rotation_euler.y=-.063
    parent(dial,[rod("Housing",(0,0,0),(0,-.062,0),.174,moss,64),
        rod("Ivory",(0,-.062,0),(0,-.066,0),.151,milk,64),
        ring("Brass",(0,-.066,0),.152,.006,brass),
        ring("Frame",(0,-.061,0),.168,.0041,ink),
        text("GDAŃSK",(0,-.069,-.06),.026,blue)])
    for i in range(60):
        a=TAU*i/60.
        l=.131 if i%5==0 else .142
        rod("Minute",(l*sin(a),-.067,l*cos(a)),(.148*sin(a),-.067,.148*cos(a)),.00169,iron,9).parent=dial
        if i%5==0:text(str(i//5 if i else 12),(.114*sin(a),-.069,.114*cos(a)),.033,ink).parent=dial
    for h,u,t,mat in [(.081,6.019/12.,.0042,ink),(.129,1.36/60.,.0035,ink),(.131,13/60.,.00171,terra)]:
        if mat!=terra:
            rod("Hand",(0,-.072,0),(sin(u*TAU)*h,-.073,cos(u*TAU)*h),t,mat).parent=dial
        else:
            a=anchor("Second hand",(0,-.079,0))
            a.parent=dial
            parent(a,[rod("Sweep",(0,0,-.046),(0,0,h),t,mat),ring("Counterweight",(0,0,-.033),.009,.0014,mat)])
            animate(a,"rotation_euler",[(i*30+1,(0,(13+i-(2 if i>=10 else 0))*TAU/60,0)) for i in range(13)],"CONSTANT")
    rod("Boss",(0,-.066,0),(0,-.081,0),.011,brass).parent=dial
    # Pane behind the clock is partly papered over.
    for i,(x,z) in enumerate([(-1.108,1.75),(-1.211,1.419),(-.417,1.136),(-.689,1.056)]):
        g=anchor("Cutting",(x,1.391+i*.012,z))
        g.rotation_euler.y=(-.181,.039,.087,-.144)[i]
        parent(g,[box("Paper",(.228,.003,.312),(0,0,0),M.card if i%2 else M.paper),
            box("Tape",(.081,.004,.041),(0,-.002,.151),grain),
            text(["14 MARCA","WEISS","PILNE","2055"][i],(0,-.004,.097),.047,ink),
            box("Notice",(.183,.002,.012),(0,-.003,.069),terra)]+
            [box("Printed column",(rng.uniform(.115,.185),.002,rng.uniform(.002,.0036)),(-.005,-.003,.046-.012*k),ash) for k in range(15)])


def kettle():
    g=anchor("Ewa's kettle",(-.616,.163,.943))
    def add(o):o.parent=g;return o
    box("Gas ring",(.577,.633,.899),(-.686,.275,.445),milk,.034)
    box("Hob",(.589,.603,.042),(-.687,.279,.901),iron,.012)
    for i in range(4):
        x=-.915+i*.151
        rod("Control",(x,-.037,.826),(x,-.081,.826),.034,iron)
        box("Indicator",(.004,.007,.021),(x,-.08,.841),milk)
    for z in [.715,.122]:
        box("Pull",(.551,.062,.029),(-.695,-.069,z),M.brushed)
    box("Front",(.485,.041,.48),(-.695,-.031,.437),iron,.034)
    add(ring("Hob",(0,0,-.011),.107,.011,iron,"XY"))
    add(lathe("Kettle",(0.,0.,0.),[(.001,.001),(.087,.001),(.099,.004,ash),(.107,.013,iron),(.111,.039),
            (.114,.066),(.112,.089),(.109,.111),(.101,.134),(.093,.146),(.081,.154),(.07,.159),
            (.068,.167,milk),(.067,.173,ink),(.06,.178,iron),(.001,.177)],terra,84))
    add(ring("Foot",(0,0,.022),.109,.0027,milk,"XY"))
    add(ring("Steam",(0,0,.117),.107,.0019,brass,"XY"))
    add(lathe("Kettle lid",(0.,0.,.171),[(.069,.0),(.067,.009),(.043,.016),(.001,.019)],milk))
    add(rod("Rivet",(0,0,.187),(0,0,.203),.007,brass))
    add(sphere("Handle",(0,0,.204),(.024,.024,.012),iron))
    for sign in (-1,1):
        x=sign*.095
        add(box("Handle base",(.024,.032,.031),(x,0,.139),ash,.006))
        add(rod("Pin",(x,-.022,.139),(x,.022,.139),.009,M.chrome))
        add(hose("Bail",M.brushed,.0065,[(x,0,.139),(x*1.08,0,.21),(x*.81,0,.273),(x*.6,0,.285)]))
    add(hose("Bail grip",iron,.015,[(-.067,0,.279),(-.04,0,.291),(.027,0,.292),(.057,0,.285),(.078,0,.271)]))
    spout=anchor("Whistle",(.098,-.033,.083))
    add(spout)
    spout.rotation_euler.y=.739
    parent(spout,[lathe("Enamel spout",(0.,0.,0.),[(.038,-.029),(.034,.017),(.021,.063),(.017,.097),
           (.017,.112,milk),(.019,.122,iron),(.018,.131,brass),(.009,.139,brass),(.004,.144,ash)],terra),
           rod("Stud",(0,0,.133),(0,0,.143),.006,iron)])
    add(steam((.196,-.033,.191),"Kettle steam",1.02,.56,.57))
    g.rotation_euler.z=-.163
    for i in range(21):
        a=TAU*i/21
        p=(-.616+.081*cos(a),.163+.081*sin(a),.934)
        b=T.L.mat("Gas",(.08,.21,.48),emit=(.021,.214,.941),emit_strength=3.1)
        sphere("Burner",p,(.006,.005,.012),b)
    rod("Burner",(-.786,.437,.903),(-.786,.437,.937),.087,mud)
    box("Folded tea towel",(.156,.221,.037),(-.532,.442,.947),linen,.016)
    # Traces of soot under the spout and on the handle.
    rng=random.Random(931)
    for i in range(37):
        a=rng.uniform(-2.61,-.347)
        z=rng.uniform(.019,.063)
        size=rng.uniform(.00078,.003)
        r=.105+z*.164
        add(rod("Glaze pit",(r*cos(a),r*sin(a),z),((r+.0013)*cos(a),(r+.0013)*sin(a),z),size,ash,7))


def crockery(rng):
    global visitor
    # The coaster has an old ring on the side facing away from camera.
    # When the second mug slides forward this portion is exposed again.
    for j in range(6):
        y=-.983+.177*j
        box("Table boards",(1.762,.176,.062),(.034,y,TOP-.031),oak,.003)
        if j%2:
            for x in (-.753,.837):
                rod("Plug",(x,y,TOP-.006),(x,y,TOP+.00018),.006,honey)
    for x in (-.718,.73):
        for y in (-.093,-.813):
            box("Trestle",(.084,.084,.814),(x,y,.402),elm)
    for i in range(108):
        x,y=rng.uniform(-.8,.689),rng.uniform(-.68,-.031)
        if i%8:
            rod("Score",(x,y,TOP),(x+rng.uniform(.007,.14),y+rng.uniform(-.012,.018),TOP),rng.uniform(.0001,.0004),honey,6)
        else:
            sphere("Crumb",(x,y,TOP+.0009),(.0026,.0016,.0024),grain)
    # Dented fruit bowl with a single lemon half.
    lathe("Fruit bowl",(-.663,-.173,TOP),[(.038,.003),(.054,.0),(.089,.036),(.124,.091),
        (.12,.094),(.078,.038),(.051,.014),(.0,.011)],blue)
    for i in range(4):
        a=TAU*i/4
        x=-.669+.047*cos(a)
        y=-.176+.039*sin(a)
        sphere("Lemon",(x,y,TOP+.075),(.058,.036,.052),gold if i%2 else olive).rotation_euler.y=.76*i
    # Unopened kitchen envelope and two recurring teaspoons.
    note=anchor("Message",(-.428,-.527,TOP+.001))
    note.rotation_euler.z=-.206
    parent(note,[box("Kraft",(.286,.167,.002),(0,0,0),grain),
        box("Address",(.191,.097,.0006),(-.019,-.003,.00121),M.paper),
        text("M. WEISS",(-.023,.011,.0017),.038,ink,(0,0,0)),
        text("BERLIN   /   B 417",(-.021,-.025,.0017),.018,ink,(0,0,0)),
        box("Cancelled stamp",(.048,.041,.001),(.106,.05,.0019),terra),
        ring("Cancel",(.079,.047,.0027),.033,.0011,ash,"XY"),
        text("02",(.106,.055,.00256),.024,M.card,(0,0,0))])
    for i in range(2):
        tea=anchor("Small spoon",(i*.383-.233,-.294-.09*i,TOP+.003))
        tea.rotation_euler.z=.211+1.006*i
        parent(tea,[sphere("Spoon",(0.,.058,.003),(.016,.029,.004),M.brushed),
               box("Handle",(.007,.122,.003),(0,-.018,.0),M.brushed),
               sphere("Tip",(0.,-.082,.002),(.009,.021,.0021),M.brushed)])
    b=anchor("Sugar",(.344,-.28,TOP))
    parent(b,[lathe("Pot",(0,0,0),[(.046,0),(.059,.009),(.061,.05),(.05,.077),(.043,.089),(.039,.088),(.043,.065),(.0,.073)],milk),
              ring("Gold",(0.,0.,.028),.061,.0019,brass,"XY"),
              ring("Gold",(0.,0.,.084),.046,.0026,brass,"XY")])
    for i in range(81):
        a=rng.uniform(0,TAU)
        d=rng.uniform(.002,.035)
        X,Y=d*cos(a),d*sin(a)
        w=.0145
        box("Sugar cube",(w,w,w),(X,Y,rng.uniform(.078,.107)-d*.406),M.paper,.001,
            rot=(rng.randrange(35),rng.randrange(65),rng.randrange(90))).parent=b
    for i in range(2):
        box("Two",(.014,.014,.014),(.244,-.344+.034*i,TOP+.007),M.cream,.001,rot=(0.,0.,i*44-18))
    for i in range(5):
        x,y=rng.uniform(.168,.198),rng.uniform(-.614,-.537)
        box("Flap",(.131,.215,.002),(x,y,TOP+.001+.00194*i),M.paper,.00031,
            rot=(0.,0.,4*i-11))
    rod("Pencil",(.228,-.648,TOP+.014),(.341,-.492,TOP+.006),.0046,terra,8)
    ring("Ring left overnight",(.114,-.132,TOP+.00027),.039,.00132,honey,"XY")
    first=cup("Two sugars",(-.35,-.261,TOP),blue,.077)
    first.rotation_euler.z=2.85
    steam((-.35,-.261,TOP+.074),"Thin trace",.483,.38,.237)
    visitor=cup("The visitor",(.11,-.127,TOP),terra,.062,True)
    steam((0,0,.063),"Little trail",.49,.103,.212).parent=visitor
    for i in range(23):
        # Incomplete water mark. Pick two small, dull gleams in the grain.
        j=i*.221
        if sin(j*4.3)>.21:continue
        rod("Water",(.039*cos(j)+.114,.039*sin(j)-.132,TOP),(.038*cos(j+.114)+.114,.038*sin(j+.114)-.132,TOP),.0016,water)


def stage(options):
    rng=random.Random(20550314)
    tableware()
    pantry(rng)
    crockery(rng)
    kettle()
    source("Bay light",(-.933,1.269,1.951),(-.263,-.179,1.236),89.,(.38,.591,1.),.891,1.19)
    source("Amber reflection",(.615,-.267,2.067),(.086,-.253,1.013),18.,(1.,.482,.193),.611,.411)
    source("Recorder",(-.593,-1.264,1.201),(.194,.096,1.117),5.,(1.,.661,.339),.641,.671)
    small=source("Crosslight",(.256,-.533,1.418),(.167,.049,1.377),2.4,(.73,.647,.599),.267,.173,False)
    animate(small.data,"energy",[(1,1.34),(19,1.29),(34,1.77),(135,2.08),(168,1.27),(298,1.34),(316,1.78),(334,3.24),(364,2.6)])
    source("Cool edge",(1.416,.616,2.318),(.18,-.054,1.127),29.,(.295,.59,.661),1.084,.438,False)
    source("Sill bounce",(-1.29,.23,1.117),(-.912,.21,1.34),8.,(.36,.516,.754),.434,.443,False)
    return {}


def cup_pose(f):
    yaw=key(f,(1,36.),(254,36.),(257,35.),(263,31.),(276,7.),(283,-7.),(289,-14.),(294,-13.5))
    x=key(f,(1,.115),(257,.115),(269,.117),(283,.13),(292,.142))
    y=key(f,(1,-.131),(257,-.131),(278,-.162),(289,-.219),(293,-.221))
    return V((x,y,TOP+.00069)),rz(yaw)


def body(f):
    # Only the near end of the kitchen is shared with the viewer. The
    # apartment remains empty while she is answering the tape on our side.
    x=key(f,(1,.158),(9,.217),(23,.531),(39,1.093),(52,1.41),(84,1.577),(171,1.575),
          (190,1.374),(203,1.022),(218,.568),(232,.313),(247,.21),(273,.187),
          (293,.179),(319,.113),(341,.069),(354,.111),(366,.12))
    y=key(f,(1,.265),(21,.296),(41,.383),(77,.447),(165,.481),(209,.387),(236,.299),
        (249,.256),(277,.259),(294,.268),(314,.257),(337,.277),(366,.285))
    z=key(f,(1,.741),(19,.805),(35,.767),(47,.788),(67,.797),(188,.783),(204,.766),
        (219,.791),(237,.777),(254,.752),(271,.747),(294,.719),(315,.74),(352,.697),(366,.721))
    yaw=key(f,(1,11.),(11,27.),(28,73.),(43,83.),(71,130.),(172,-61.),(215,-63.),(239,-17.),
      (255,-8.),(282,-11.),(297,-8.),(339,2.),(365,7.))
    upper=key(f,(1,-26.),(7,-14.),(17,15.),(27,17.),(58,-4.),(199,-21.),(228,12.),(242,-7.),
        (262,6.),(297,-7.),(319,-15.),(342,8.),(367,5.))
    lean=key(f,(1,17.),(24,6.),(88,7.),(205,9.),(217,5.),(236,14.),(256,21.),
        (271,19.),(290,28.),(307,14.),(321,19.),(345,42.),(366,47.))
    yaw_h=key(f,(1,8.),(10,-13.),(21,21.),(40,15.),(148,0.),(201,-13.),
        (233,-12.),(249,4.),(267,-4.),(290,2.),(321,-15.),(339,6.),(347,-3.),(366,-8.))
    pitch=key(f,(1,3.),(10,-1.),(26,4.),(51,21.),(115,22.),(202,17.),(237,23.),
        (266,19.),(289,16.),(308,20.),(327,6.),(341,-35.),(356,-41.),(366,-38.))
    roll=key(f,(1,-6.),(16,-1.),(24,4.),(61,1.),(192,6.),(234,9.),(263,6.),(289,-6.),
        (316,9.),(333,8.),(351,-4.),(366,-8.))
    feet={}
    for i,side in enumerate(["Right","Left"]):
        a=key(f,(1,.0),(19,.39),(28,.368),(42,.87),(67,1.326),(196,1.26),(217,.476),(237,.052),(366,.052))
        if i:a=key(f,(1,.383),(14,.386),(27,.898),(44,1.343),(63,1.747),(209,1.352),(228,.617),(246,.381),(322,.381),(354,.273))
        feet[side]=((a,y+.053,.118),yaw*.69,0.)
    return dict(seat=(x,y,z),hips=(yaw,.216*lean,-3.*sin(.076*f)),shoulders=(upper,lean,-3.*cos(f*.062)),
        look=(yaw_h,pitch,roll),feet=feet)


def fingers(side,f,loc,rot):
    sign=1. if side=="Left" else -1.
    chest=rot["Spine"]
    down=loc[side+"UpLeg"]+chest@V((.194*sign,-.108,.101))
    d=chest@V((.133*sign,-.371,-.945))
    norm=chest@V((sign,-.089,.037))
    pole=chest@V((.393*sign,.601,-1.362))
    blend=smooth(24,43,f)*(1.-smooth(201,226,f))
    b=1.-blend
    lift=.041
    if side=="Right":
        v=path(f,(1,(-.094,.052,.942)),(9,(-.041,.081,.976)),(18,(.21,.101,.97)),
            (28,(.561,.054,.987)),(43,(1.131,.047,.879)),(203,(.763,.211,.892)),(217,(.357,.192,.875)),
            (230,(.118,.136,.979)),(241,(-.011,.064,.987)),(248,(-.048,-.046,.942)),
            (256,(-.03,-.075,.914)),(290,(.114,-.057,.929)),(299,(.079,-.064,.967)),
            (312,(-.049,-.03,.966)),(329,(-.136,-.062,.947)),(342,(-.162,-.094,.94)),(366,(-.169,-.142,.939)))
        aa=path(f,(1,(.022,-.812,-.198)),(17,(.659,-.316,-.764)),(33,(1.,-.093,-.722)),
                (206,(-.896,-.211,-.584)),(232,(-.764,-.618,-.047)),(248,(.145,-.982,-.21)),
                (300,(-.376,-.913,-.103)),(331,(-.479,-.841,-.21)),(366,(-.15,-.98,-.286)))
        face=path(f,(1,(-.38,.278,.882)),(17,(-.121,-.684,.714)),(144,(-.844,-.527,.211)),
                  (233,(-.49,.324,.754)),(248,(-.99,-.215,.184)),(299,(-.76,.725,.272)),
                  (319,(-.547,.264,.864)),(346,(-.127,.297,.967)))
        cup,r=cup_pose(f)
        hold=smooth(240,255,f)*(1.-smooth(289,300,f))
        out=sin(hold*pi)
        v=v.lerp(cup+r@V((-.113,.11593,.057)),hold)+V((-.046,.008,.011))*out
        v.z+=.009*smooth(273,287,f)*(1.-smooth(289,298,f))
        aa=aa.lerp(r@V((.041,-.995,.094)),hold)
        face=face.lerp(r@V((-.997,-.035,.064)),hold)
        # Keep the thumb outside the cup until the turn.
        pole=pole.lerp(V((-.567,.21,-1.1)),hold)
        lift+=.033*hold
    else:
        v=path(f,(1,(.347,-.029,.943)),(9,(.41,.029,.994)),(16,(.477,.064,1.006)),
          (29,(.78,.233,.968)),(41,(1.273,.323,.887)),(205,(.947,.514,.914)),
          (219,(.612,.559,.941)),(229,(.497,.362,1.017)),(254,(.443,.113,.954)),
          (280,(.437,.096,.968)),(305,(.403,.101,.976)),(317,(.376,.073,1.084)),
          (329,(.389,-.096,1.086)),(339,(.491,-.114,.964)),(352,(.477,-.171,.93)),(366,(.476,-.173,.935)))
        aa=path(f,(1,(-.298,-.864,-.219)),(13,(.477,-.357,-.91)),(217,(.684,-.348,-.773)),
                (237,(.581,-.71,-.496)),(251,(.36,-.86,-.381)),(302,(.541,-.82,-.279)),
                (326,(.28,-.713,-.328)),(348,(.22,-.893,-.246)),(366,(.203,-.881,-.282)))
        face=path(f,(1,(.552,.077,.891)),(53,(.797,.157,.62)),(229,(.916,-.561,.321)),
                (282,(.341,.224,1.)),(318,(.693,-.266,.679)),(351,(.179,-.24,.927)))
    if side=="Left":
        rest=smooth(219,239,f)*(1.-smooth(293,327,f))
        v=v.lerp(loc[side+"UpLeg"]+V((.195,-.022,-.068)),rest)
        aa=aa.lerp(V((.036,-.092,-1.)),rest)
        face=face.lerp(V((.897,.148,.054)),rest)
        pole=pole.lerp(V((.513,.738,-.535)),rest)
    else:
        rest=1.-smooth(9,34,f)
        v=v.lerp(loc[side+"UpLeg"]+V((-.135,-.03,-.017)),rest)
        aa=aa.lerp(V((.064,-.044,-1.)),rest)
        face=face.lerp(V((-.969,.147,.014)),rest)
        pole=pole.lerp(V((-.473,.618,-.48)),rest)
    return dict(to=down.lerp(v,b),direction=d.lerp(aa,b),normal=norm.lerp(face,b),
                pole=pole,lift=(0,-lift*b,-.011),bend=78.)


def direct(tid,spec,scene,actors,n):
    move(actors["patient"],n,body,fingers,"Already posted")
    for f in range(1,n+1):
        p,r=cup_pose(f)
        visitor.location=p
        visitor.rotation_euler=(r@rz(-52.)).to_euler()
        visitor.keyframe_insert("location",frame=f)
        visitor.keyframe_insert("rotation_euler",frame=f)
    # Tiny correction as the lid settles under the weight of the camera,
    # then only the kick of a chair against the table and a focus pull.
    eye=(.187,-1.22,1.214)
    pt=(-.158,.027,1.099)
    op_camera(scene,n,[(1,(.178,-1.229,1.239),(-.108,.041,1.205)),(5,(.182,-1.226,1.211),(-.183,.028,1.07)),
                 (9,eye,(-.155,.027,1.115)),(17,eye,pt),(301,eye,pt),
                 (307,(.181,-1.221,1.206),(-.159,.026,1.092)),(312,eye,pt),(366,eye,pt)],
              31.6,[(1,1.339),(38,1.509),(79,1.742),(147,1.633),(216,1.401),(247,1.139),
                    (283,1.041),(314,1.048),(341,1.128),(366,1.082)],3.23,roll=.754)
    scene.view_settings.exposure=-.79



def sill():
    # Rosemary cuttings reaching for light in a chipped pot. Each branch
    # has older drooping leaves near the cutting, tight new ones on top.
    gen=random.Random(18)
    cx,cy,cz=-.98,1.412,.897
    lathe("Red clay",(cx,cy,cz),[(.0,.001),(.071,.001),(.08,.016),(.102,.146),
        (.107,.151),(.107,.169),(.1,.174),(.091,.174),(.09,.149),(.001,.15,ink)],terra)
    ring("Pale slip",(cx,cy,cz+.152),.106,.0028,grain,"XY")
    for i in range(13):
        a=TAU*(i*.381)
        d=gen.uniform(.027,.079)
        p=V((cx+d*cos(a),cy+d*.719*sin(a),cz+.147))
        h=gen.uniform(.173,.31)
        def base(t):
            return p+V((cos(a)*t*(d+.041),sin(a)*t*.02,h*(t*.74+.27*t*t)))
        hose("Stalk",olive,.0023,[base(j/4.) for j in range(5)])
        verts=[]
        faces=[]
        for j in range(2,19):
            u=j/18.
            for k in (1,-1):
                b=a+j*1.491+k*1.571
                across=V((-sin(b),cos(b),0.))
                l=gen.uniform(.034,.069)
                mid=V((l*cos(b),l*sin(b),.088*u-.043))
                origin=base(u)
                for n in range(6):
                    v=n*.2
                    w=.009*sin(pi*v)**.6
                    point=origin+mid*v+V((0.,0.,.013*sin(pi*v)))
                    off=len(verts)
                    verts.extend([point-across*w,point+V((0,0,.0023)),point+across*w])
                    if n:faces.extend([(off-3,off-2,off+1,off),(off-2,off-1,off+2,off+1)])
        mesh("Rosemary",verts,faces,olive)


def postcast(tid,spec,scene,actors,n):
    import cast8 as C
    import wardrobe8
    a=actors["patient"]
    mount=C.rest(a,"Head")+np.array((0.,-.011,.074))
    for o in list(scene.objects):
        if o.parent!=a["arm"] or o.type!="MESH" or o.name not in ("Portrait","Hair"):
            continue
        def array(q):
            v=np.empty(3*len(q),dtype=np.float32)
            q.foreach_get("co",v)
            return v.reshape((-1,3))*a["scale"]
        base=array(o.data.vertices)
        if o.name=="Hair":
            # At 54 the sides have gone grey. Keep the dark roots in the
            # fringe and scatter a few broken strands across the temple.
            wardrobe8.wisps(a,n,base,o,mount)
            tree=o.data.materials[0].node_tree
            col=tree.nodes.get("Principled BSDF").inputs[0]
            tone=tree.nodes.new("ShaderNodeHueSaturation")
            tone.inputs["Saturation"].default_value=.473
            tone.inputs["Value"].default_value=.68
            tree.links.new(col.links[0].from_socket,tone.inputs["Color"])
            tree.links.new(tone.outputs["Color"],col)
            continue
        # Take in the nape below the jaw and tuck it inside the rib.
        x,y,z=(base-mount).T
        w=np.clip((-z-.045)/.051,0.,1.)*np.clip((y+.061)/.031,.0,1.)
        r=np.sqrt(x*x+y*y)
        taper=np.clip(.059/np.maximum(.001,r),.12,1.)
        delta=np.column_stack((x,y,x*0.))*(w*(taper-1.))[:,None]
        for q in [o.data.vertices]+[k.data for k in o.data.shape_keys.key_blocks]:
            q.foreach_set("co",np.asarray((array(q)+delta)/a["scale"],dtype=np.float32).ravel())
        o.data.update()

