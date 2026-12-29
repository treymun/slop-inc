"""Opening time. September 1919. The volunteer who signed with an X
has carried the number he was given on a square of pasteboard.
"""
from period8_tools import *
from period8_tumble import typeon
from period8_billet import shirt
from period8_bridgecoat import pea
from period8_tunic import dress
from period8_serge import walking
from period8_action import turn
from period8_traverse import S,dust
import period8_ward as W
import tape_sets_ev_1919 as E
import random

SWING=[(1,.0),(32,.0),(37,.021),(43,.047),(47,.131),(54,.637),
       (62,.914),(66,1.019),(68,.99),(72,.929),(79,1.01),(84,.983),(92,1.),(149,1.)]
AXLE=V((-.917,-.123,1.521))
PULL=V((-.491,-.204,1.263))
HOOK=V((.144,-.117,.971))
CABLE=[(1,(.144,-.117,.971)),(82,(.144,-.117,.971)),(86,(.14,-.133,1.02)),
       (91,(.211,-.191,1.037)),(93,(.256,-.203,.984)),(97,(.307,-.247,.816)),
       (103,(.359,-.28,.326)),(106,(.4,-.281,.017)),(108,(.424,-.29,.089)),
       (111,(.459,-.311,.057)),(114,(.477,-.314,.018)),(118,(.487,-.314,.014))]
TICKET=[(1,(-.213,-.17,1.014,-.197,-.949,.193,.239)),
        (22,(-.197,-.147,.994,-.283,-.93,.227,.317)),(57,(-.217,-.149,1.041,-.37,-.93,.187,.391)),
        (72,(-.227,-.184,1.084,-.283,-.93,.051,.317)),(89,(-.261,-.203,1.013,-.341,-.917,.136,.271)),
        (99,(-.249,-.211,1.094,-.197,-.963,.221,.377)),(108,(-.298,-.269,1.197,-.411,-.893,.264,.531)),
        (116,(-.361,-.317,1.266,-.377,-.851,.347,.497)),(124,(-.387,-.291,1.286,-.247,-.894,.274,.359)),
        (131,(-.393,-.231,1.257,-.271,-.973,.074,.293)),(139,(-.331,-.167,1.111,-.201,-.949,-.29,.136)),
        (148,(-.243,-.19,.981,-.217,-.879,-.49,.031))]
MAN=V((.934,1.379,.0))
START=(97,104,109,117,126,131)
SPEED=(.0417,.04,.043,.037,.038,.0417)


def offset(f,j=0):
    t=max(0.,f-START[j])*SPEED[j]
    return V((-.101*t,-t,0))


def wrist(f):
    return PULL-V((.0,.0,.081*pi*value(SWING,f)))


def hand(f):
    dx,dy,z,d1,d2,d3,thumb=value(TICKET,f)
    d=V((d1,d2,d3)).normalized()
    v=V((thumb,-.049,1.)).normalized()
    return MAN+offset(f)+V((dx,dy,z)),d,v


def prepare(s):
    W.clear(s,818,.167)
    for key0 in ("ev_caps","ev_coat","pose_add","reach"):
        s.pop(key0,None)
    s.update(char="soldier",set="aidpost",inplace=1.,pos=[-.241,.237,-.017],yaw=3.,
        clips=[dict(clip="Mirror_Viewing",**{"from":2,"to":91},speed=.177)])
    actor(s,5,"numb",[(1,.21),(18,.079),(25,.174),(61,.217),(71,.149),(84,.317),
         (111,.091),(117,.149),(128,.114),(146,.113)],
         [(1,-.241,-.511),(11,.479,.079),(17,.617,.31),(29,-.713,-.519),
          (39,-.416,-.341),(66,-.651,-.57),(74,.617,-.241),(91,.39,-.669),
          (99,.63,.129),(118,.713,-.31),(125,.747,.157),(148,.417,.074)],
         [6,26,36,73,93,121,145],hat=True,hair=False,
         gripR=[(1,.237),(18,.191),(26,.116),(32,.647),(67,.667),(71,.631),(75,.171),(88,.311),(124,.261)],
         gripL=[(1,.261),(53,.37),(71,.139),(81,.641),(89,.667),(92,.213),
                (109,.161),(127,.271),(141,.413)])
    bend(s,pose("Head","x",(1,11),(12,1),(22,-6),(36,16),(54,14),(65,21),(86,23),
         (96,-6),(114,1),(123,9),(129,-1),(139,11),(146,-3)),
         pose("Head","y",(1,-13),(13,44),(21,56),(31,-31),(39,-39),(63,-43),
              (76,36),(91,29),(104,59),(117,61),(134,41),(149,57)),
         pose("Head","z",(1,3),(11,11),(26,-7),(39,-4),(57,-11),(76,8),(93,4),(115,13),(127,17),(139,-1)),
         pose("Spine","x",(1,1),(16,-1),(37,9),(61,11),(69,9),(83,13),(91,15),(109,3),(147,-1)),
         pose("Spine01","y",(1,-6),(17,11),(31,-14),(53,-9),(73,13),(87,14),(106,26),(149,13)))
    right=[[1,[-.567,.134,1.016],1.],[13,[-.581,.11,1.073],1.],[19,[-.491,.076,1.161],1.],
           [24,[-.49,.047,1.244],1.]]
    left=[[1,[.106,.241,.947],1.],[19,[.114,.221,.917],1.],[41,[.079,.19,.957],1.],
          [66,[.094,.21,.896],1.],[74,[.139,.087,1.013],1.]]
    for f in range(28,72):
        right.append([f,list(wrist(f)+V((-.034,.08,.001))),1.])
    for f in range(79,92):
        left.append([f,list(V(value(CABLE,f))+V((.067,.097,.0))),1.])
    right.extend([[76,[-.561,-.011,.983],1.],[89,[-.509,.074,.911],1.],[104,[-.477,.173,.931],1.],
                  [124,[-.494,.201,.916],1.],[141,[-.467,.131,.911],1.]])
    left.extend([[96,[.26,-.094,1.129],1.],[105,[.247,.061,1.211],1.],
                 [118,[.251,.024,1.273],1.],[132,[.203,-.027,1.236],1.],[146,[.147,.073,1.047],1.]])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.49,.171,.761),pole_angle=-48.,keys=right),
                dict(bone="LeftForeArm",pole=(1.17,.179,.681),pole_angle=-136.,keys=left)]
    s["extras"]=[]
    for j,ident in enumerate((9,2,14,7,10,13)):
        start=START[j]
        p=MAN+V(((.0,.174,.511,.53,.771,1.061)[j],j*.87,.0))
        person=dict(char="gown" if j in (1,4) else "soldier",glb="soldier_lib0.glb",
              pos=list(p-V((.0,.0,.017))),yaw=-6.,inplace=1.,
              clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":1+(start-7)*.166},speed=.166),
                 dict(clip="walking_man",src="../meshy/soldier_walking.glb",**{"from":.0,"to":32.},
                      speed=SPEED[j]/.0468,loops=3,blend=11)],
              path=[[1,[.0,.0,.0]],[start,[.0,.0,.0]],[150,list(offset(150,j))]],path_linear=True)
        actor(person,ident,"weak",[(1,.197),(21,.261),(52,.27),(72,.343),(87,.191),(111,.11),
                (123,.167),(131,.279),(148,.113)],
              [(1,-.37,-.417),(16,-.714,.094),(32,-.46,-.13),(64,-.767,-.171),
               (86,-.611,-.347),(98,-.711,-.546),(116,-.713,.094),(128,-.811,.137),(143,.113,-.371)],
              [17+j*6,43+j*5,81+j*13,114-j,131+j*3],cut="short01" if j==0 else "short04",
              hat=j in (1,2,4,5),hair=j not in (1,4,5),tight_collar=False,
              gripR=[(1,.681 if not j else .396),(67,.671 if not j else .271),(123,.714 if not j else .257)],
              gripL=[(1,.259),(56,.393),(109,.214),(143,.411)],lod="support" if j>0 else "lead")
        bend(person,pose("Head","y",(1,-9+6*j),(17+j*4,-24-j),(31+j*6,-13),
                 (61+j*7,-31+4*j),(94+j*3,-11),(117,-41+8*j),(129,-51+7*j),(143,-13)),
             pose("Head","x",(1,11+j),(23+j*4,6-j*3),(48+j*3,11),(71+j,-4+j),
                  (94+j*4,13),(112+j*3,6),(123,-1),(127,7),(136,-3),(147,11)),
             pose("Head","z",(1,-3+j*3),(18+j*4,-9),(57,9),(86+j*3,-4),(123,-13+4*j),(147,6)))
        def relax(sign):
            return [[1,list(p+V((.313*sign,-.017,.931))),1.],[34,list(p+V((.307*sign,-.03,.911))),1.],
              [72,list(p+V((.311*sign,-.051,.951))),1.],[start-4,list(p+V((.301*sign,-.031,.931))),1.],
              [start+8,list(p+V((.301*sign,-.139,.937))),.0]]
        person["reach"]=[dict(bone="RightForeArm",pole=(p.x-1.2,p.y+.267,.571),pole_angle=-48.,
               keys=relax(-1.) if j else [[f,list(hand(f)[0]),1.] for f in range(1,151)]),
              dict(bone="LeftForeArm",pole=(p.x+1.2,p.y+.267,.571),pole_angle=-136.,keys=relax(1.))]
        s["extras"].append(person)
    directions(s,"The morning they opened the gates. There is a number on the volunteer's ticket.",
         [(1,"distant canvas and sparrows"),(4,"a tray against the counter"),
          (33,"clink of chain on spool"),(47,"sign half turned"),(68,"wood knocks home"),
          (79,"lighter knock"),(91,"rope falls from peg"),(98,"feet start"),
          (106,"rope lands in dust"),(115,"card shifts in hand"),(132,"tray rings under many footsteps")],
          cuts=[28,73,101,135],wear=.861,dye="sepia",edge_flare=.947)


def number(n):
    # Two stamps on a folded label, crimped round a strip of ash.
    card=pivot("Wooden tally",(.0,.0,.0))
    stock=layered("Warm cardboard",(.417,.304,.236),(.968,.826,.617),11,.037,.817)
    wood,ink,brass=W.wood(),W.rivet(),W.brass()
    stem=pivot("Tally stick",(.0,.0,.0))
    prop(L.cyl("Ash",.0107,.181,(.0,.0,.013),wood,17),stem)
    box("Card",(.193,.011,.147),(.0,.0,.159),stock,card,edge=.005)
    for sign in (-1.,1.):
        face=prop(pivot("Ticket",(.0,sign*.006,.159),90.+90.*sign),card)
        for z in (-.061,.031):
            box("Rule",(.181,.001,.003),(.0,-.0008,z),ink,face)
        typeon(face,"37",(.0,-.00089,-.017),.114,ink,True)
        typeon(face,"V O L U N T E E R",(.0,-.00089,.047),.021,ink,True)
        for x in (-1.,1.):
            prop(L.ball("Rivet",.004,(x*.081,-.001,.047),brass,2),face)
    for f in range(1,n+1):
        p,d,v=hand(f)
        z=d.cross(v).normalized()
        center=p+d*.088-z*.037
        # The tally can turn slightly at its single rivet, but follows
        # the attitude of the hand as it rises to meet the steward's eye.
        y=z.cross(d).normalized()
        r=V((1.,-.31,.0))
        v=y.cross(r).normalized()
        u=v.cross(y).normalized()
        basis=Matrix((u,v,y)).transposed().to_euler()
        for item in (card,stem):
            item.location=center
            item.rotation_euler=basis
            item.keyframe_insert("rotation_euler",frame=f)
            item.keyframe_insert("location",frame=f)


def timbers(n):
    ash,stain,bronze,steel=W.wood(),W.brown(),W.brass(),W.rivet()
    post=(.143,1.681)
    for x in post:
        foot=pivot("Barrier",(x,.011,.0))
        box("Foot",(.283,.299,.046),(.0,.0,.023),stain,foot)
        box("Gate post",(.067,.067,1.073),(.0,.0,.541),ash,foot)
        for z in (.091,.874,1.021):
            box("Strap",(.073,.073,.036),(.0,.0,z),steel,foot)
            prop(L.ball("Nut",.007,(.0,-.039,z),bronze,2),foot)
        prop(rod("Hook",(.0,-.011,.937),(.0,-.141,.934),.009,steel),foot)
        prop(rod("Return",(.0,-.14,.931),(.0,-.146,.989),.007,steel),foot)
        prop(L.ball("Stop",.011,(.0,-.146,.987),bronze,2),foot)
        prop(L.ball("Crown",.047,(.0,.0,1.071),bronze,3),foot)
    twine=layered("Barrier cord",(.136,.091,.076),(.777,.604,.37),21,.016,.781)
    def sag(f,u):
        p=V(value(CABLE,f))
        q=V((post[1],-.117,.963))
        v=p.lerp(q,u)
        drop=value([(1,.221),(81,.221),(89,.279),(102,.397),(111,.184),(149,.173)],f)
        v.z=max(.017,v.z-4.*u*(1.-u)*drop)
        v.y-=.093*sin(pi*u)+.171*sin(pi*u)*damp(f-9*u,105.,17.,11.)
        return v
    line=rope("Queue cord",[(.0,.0,.0)]*23,twine,.0171)
    eye=pivot("Thimble",HOOK)
    prop(rope("Woven eye",[(.036*cos(t),.0,.036*sin(t)) for t in
          (i*tau/17 for i in range(19))],twine,.0091),eye)
    for f in [1,*range(81,n+1)]:
        for j,p in enumerate(line.data.splines[0].points):
            p.co=(*sag(f,j/22.),1.)
            p.keyframe_insert("co",frame=f)
        key(eye,f,sag(f,.0),(value([(91,.0),(109,-98.),(123,-90.)],f),.0,.0))


def shutter(n):
    steel,wood,gold,iron=W.rivet(),W.wood(),W.brass(),W.brown()
    board=layered("Enamel",(.319,.236,.143),(.931,.827,.631),19,.013,.439,.117)
    red=layered("Lacquer",(.113,.014,.003),(.421,.061,.027),19,.013,.363)
    base=pivot("Shutter",AXLE)
    for x in (-.37,.37):
        box("Frame",(.041,.046,1.736),(x,.0,-.659),wood,base)
        for z in (-.551,-.437,-.136,.0,.139):
            box("Companion plate",(.046,.056,.038),(x,.0,z),steel,base)
            prop(L.ball("Head",.007,(x,-.031,z),gold,2),base)
        box("Brace",(.047,.496,.043),(x,.0,-1.51),iron,base)
    box("Rail",(.799,.033,.053),(.0,.0,-.417),wood,base)
    box("Stop",(.796,.034,.027),(.0,.0,.173),iron,base)
    prop(rod("Axle",(-.411,.0,.0),(.47,.0,.0),.013,steel),base)
    vane=prop(pivot("Vane",(.0,.0,.0)),base)
    box("Sign",(.681,.037,.266),(.0,.0,.0),iron,vane,edge=.0071)
    for j,txt in enumerate(("CLOSED","OPEN")):
        front=prop(pivot("Painted face",(.0,.0,.0)),vane)
        front.rotation_euler.x=pi*j
        box("Enamel face",(.641,.003,.229),(.0,-.019,.0),board,front)
        typeon(front,txt,(.0,-.021,-.006),(.161,.199)[j],(red,steel)[j],True)
        for side in (-1.,1.):
            box("Line",(.606,.001,.004),(.0,-.021,.096*side),steel,front)
            for sign in (-1.,1.):
                prop(L.ball("Pin",.0059,(.314*sign,-.021,.093*side),gold,2),front)
    wheel=prop(pivot("Drum",(.426,.0,.0)),vane)
    for x,w,r,m in [(-.031,.011,.093,steel),(.031,.011,.093,steel),(.0,.061,.076,wood)]:
        prop(rod("Spool",(x-.5*w,.0,.0),(x+.5*w,.0,.0),r,m),wheel)
    prop(rod("Click",(.039,-.071,.0),(.039,.071,.0),.007,gold),wheel)
    for f in range(1,n+1):
        key(vane,f,None,(180.*value(SWING,f),.0,.0))
    pull=pivot("Pull chain",PULL)
    prop(L.cyl("Toggle",.0103,.123,(.0,.0,.0),wood,21),pull)
    for z in (.067,-.067):
        prop(L.ball("Stop",.018,(.0,.0,z),gold,3),pull)
    # Chain links wrap the rotating drum. A little lead counterweight
    # rises by the same distance as the wooden bob descends.
    for j in range(50):
        o=rope("Link",[(.006*cos(t)*((j+1)%2),.006*cos(t)*(j%2),.011*sin(t))
                for t in (i*tau/13 for i in range(14))],steel if j%3 else gold,.0026)
        if j==49:
            prop(L.ball("Lead",.017,(.0,.0,.026),steel,3,(1.,1.,1.973)),o)
        for f in [1,*range(31,96),149]:
            h=wrist(f).z+.083+j*.017-AXLE.z
            t=max(.0,min(pi,h/.081))
            loc=AXLE+V((.426,-.081*cos(t),.081*sin(t)+min(.0,h,.081*pi-h)))
            key(o,f,loc,(-180.*t/pi,.0,.0))
    for f in range(1,n+1):
        key(pull,f,wrist(f))


def dress_line(actors,n):
    a=actors["patient"]
    palm(a,"Right",[(1,1.,(.12,-.517,-.795),(.931,.13,.091)),(17,1.,(.271,-.617,.31),(.49,.0,.631)),
            (27,1.,(.0,-1.,.0),(.0,.0,1.)),(71,1.,(.0,-1.,.0),(.0,.0,1.)),
            (83,1.,(.06,-.749,-.697),(.71,.031,.317)),(129,1.,(.191,-.317,-.83),(.791,-.51,.091)),
            (150,1.,(.196,-.311,-.847),(.717,-.472,.117))])
    palm(a,"Left",[(1,1.,(-.11,-.191,-.861),(.171,-.971,.131)),
            (67,1.,(-.13,-.297,-.811),(.12,-.91,.091)),
            (79,1.,(.0,-1.,.0),(.0,.0,1.)),(91,1.,(.0,-1.,.0),(.0,.0,1.)),
            (97,1.,(.796,-.491,.017),(.017,.16,.811)),
            (111,1.,(.811,-.141,.314),(-.14,-.97,.041)),
            (131,1.,(.871,-.141,.11),(-.141,-.817,.179)),
            (150,1.,(.779,-.219,-.631),(-.311,-.811,.19))])
    dress(a,"cap",False,True,webbing=False,collar=.681)
    for j in range(6):
        q=actors["extra"+str(j)]
        start=START[j]
        joins=[round(start-6+i*32.*.0468/SPEED[j]) for i in (1,2)]
        turn(q,n,[f for f in joins if f<n-1])
        if j==0:
            shirt(q,(.131,.139,.167),False)
            palm(q,"Right",[(f,1.,*map(tuple,hand(f)[1:])) for f in range(1,n+1)])
        elif j in (1,4):
            walking(q,n,j,(.19,.229,.271) if j==1 else (.514,.393,.27),
                  "wide" if j==1 else "cloche",False,.161)
        elif j==2:
            pea(q,(.141,.126,.104),True,True)
        elif j==3:
            shirt(q,(.397,.359,.197),False)
        else:
            dress(q,"cap")


def pasture(n):
    """The path runs past a harvested field. A row of young Lombardies
    is just losing its leaves. Keep the horizon below the eye of the
    clerk in the gate shot and above the feet of the line behind him."""
    wood=W.brown()
    iron=W.rivet()
    rng=random.Random(1919)
    dust0=layered("Stubble",(.117,.079,.036),(.371,.283,.126),27,.017,.941)
    cloud=L.mat("Break after rain",(.59,.67,.784),rough=.78)
    tree=cloud.node_tree
    out=tree.nodes.get("Principled BSDF")
    sun=tree.nodes.new("ShaderNodeTexNoise")
    sun.inputs["Scale"].default_value=8.4
    sun.inputs["Detail"].default_value=6.
    mash=tree.nodes.new("ShaderNodeValToRGB")
    base=mash.color_ramp
    base.elements[0].position=.329
    base.elements[0].color=(.236,.31,.434,1.)
    base.elements[1].position=.614
    base.elements[1].color=(1.,.914,.791,1.)
    layer=base.elements.new(.493)
    layer.color=(.437,.536,.626,1.)
    p=tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    tree.links.new(p,sun.inputs["Vector"])
    tree.links.new(sun.outputs["Fac"],mash.inputs["Fac"])
    tree.links.new(mash.outputs["Color"],out.inputs["Emission Color"])
    out.inputs["Emission Strength"].default_value=1.34
    # Wrap behind the counter: the cut to the ticket looks sideways
    # towards the old horse lines. A flat front cloth ends in shot.
    arc=skin("Morning",[[(28.*sin(t),28.*cos(t),z) for t in
                 (-2.73+5.46*k/54. for k in range(55))] for z in (-6.,34.)],cloud)
    for f in (1,n):
        key(arc,f,angles=(.0,.0,f*.011))
    ridge=layered("Distant hill",(.059,.093,.117),(.217,.249,.184),11,.067,.836)
    field=skin("Rising field",[[(x,5.676+v*17.19,(-.081+1.17*v**2+
              .56*v*sin(13*v+.17*x)+.117*v*cos(x*.541)+.091*sin(x*.11)*v))
                for x in (.511*j for j in range(-39,39))]
                for v in (k/28. for k in range(29))],dust0)
    field.data.materials.append(ridge)
    for face in field.data.polygons:
        face.material_index=int(face.index>77*14)
    # Only the leaf clusters move, keeping the trunk rooted.
    tones=[layered("Leaves "+str(i),(.033,.041,.013),q,21,.017,.861)
           for i,q in enumerate([(.217,.174,.03),(.114,.121,.039),(.34,.284,.104)])]
    for j in range(31):
        x=rng.uniform(-18.,18.)
        y=rng.uniform(10.,15.)
        z=rng.uniform(2.317,6.7)
        root=pivot("Poplar",(x,y,.03))
        prop(rod("Trunk",(.0,.0,.0),(.0,.0,.83*z),.073,wood),root)
        top=prop(pivot("Crown",(.0,.0,.27*z)),root)
        for i in range(4):
            ob=prop(L.ball("Crown",1.,(rng.uniform(-.213,.213),rng.uniform(-.139,.139),
                      (.071+.171*i)*z),rng.choice(tones),2,(rng.uniform(.29,.647),.416,.239*z)),top)
            for v in ob.data.vertices:
                v.co*=rng.uniform(.89,1.139)
        for f in range(1,n+11,11):
            key(top,f,angles=(1.,3.*sin(f*.071+j),1.41*cos(f*.061-j)))
    for j in range(19):
        x=-13.+1.41*j
        y=8.711+.027*x
        if j==5:continue
        box("Hurdle",(.077,.081,1.497),(x,y,.636),wood,rot=(.0,rng.uniform(-4.,4.),.0))
        for z in (.431,.997):
            box("Throw",(1.475,.047,.127),(x+.697,y-.071,z),wood,rot=(.0,.0,1.5))
    for j in range(6):
        x=j*4.7-14.
        box("Telegraph",(.141,.141,4.147),(x,9.67,2.),wood)
        box("Arm",(1.113,.129,.11),(x,9.67,3.861),wood)
        for d in (-.39,.39):
            L.cyl("Porcelain",.057,.163,(x+d,9.67,3.991),W.glazed(),12)
            if j<5:
                rope("Wire",[(x+d+t*4.7,9.67,3.977-.28*sin(t*pi)) for
                             t in (i/21. for i in range(22))],iron,.011)
    S.mist((-17.,17.,2.79,16.99,.061,8.),.084,(.879,.831,.696))
    panel((-1.73,4.71,6.7),(.0,10.311,1.391),579.,5.117,(1.,.846,.729),False)
    panel((2.741,13.,3.717),(.0,4.461,1.017),837.,3.714,(.731,.821,1.),True,4.71)

def camp(n):
    wood,iron,dark=W.wood(),W.rivet(),W.brown()
    paper=layered("Oilcloth",(.326,.267,.171),(.839,.744,.583),11,.021,.779)
    canvas=layered("Cotton duck",(.194,.173,.109),(.671,.561,.374),11,.061,.917,.0,.19)
    braid=layered("Brown twine",(.087,.057,.029),(.32,.269,.197),11,.03,.841)
    road=layered("Cart road",(.046,.033,.017),(.201,.149,.081),87,.0047,.717)
    stone=layered("Gravel",(.076,.047,.039),(.311,.237,.159),17,.039,.781)
    frost=layered("Frost",(.196,.16,.093),(.51,.427,.24),9,.053,.817)
    rng=random.Random(1923)
    box("Road",(46,61,.046),(.0,6.,-.024),road,edge=.0)
    # Packed ground. Ridges to either side, crushed grass on the path.
    for side in (-1.,1.):
        for j in range(2):
            skin("Ruts",[[(.419+side*(1.126+.311*j+.061*sin(y*1.41)+k*.031),y,
                   .019*(1-abs(k)/4.)+.0041*sin(y*91.+k)) for k in range(-4,5)]
                   for y in [i*.11-5. for i in range(148)]],road)
    for i in range(193):
        x,y=rng.uniform(-3.117,4.117),rng.uniform(-1.83,6.)
        if i%3:
            r=rng.uniform(.006,.039)
            rock=L.ball("Shingle",r,(x,y,.0),stone,1,(.961,1.411,.469))
            rock.rotation_euler.z=rng.uniform(.0,pi)
        else:
            rod("Straw",(x,y,.0),(x+rng.uniform(-.171,.169),y+rng.uniform(-.117,.113),.004),.0021,frost)
    pasture(n)
    for k in range(3):
        for side in (-1.,1.):
            x=.093+side*(4.741+k*.651)
            y=2.739+k*4.13
            E.bell_tent("Camp",x,y,1.863,2.94,door=False)
            # Split at the tiebacks; one loose corner stirs in the breeze.
            root=pivot("Tent", (x,y,.0))
            for d in (-1.,1.):
                prop(rope("Guy",[(.0,.0,2.891),(.976*d,-1.261,.671),
                   (1.673*d,-2.116,.0)],braid,.0073),root)
                box("Stake",(.041,.041,.351),(1.673*d,-2.116,.093),wood,root,(7.,-11.*d,.0))
    # The opening left by the other tent poles.
    E.marquee("Awning",-4.479,.119,-.247,2.987,2.316,3.043,canvas,False,True)
    # Move the gate-side front pole clear of the latch.
    for ob in bpy.context.scene.objects:
        if ob.name.startswith("Awning_pole_f") and ob.location.x>-.4:
            ob.location.x=.023
            ob.location.y=.313
    E.trestle_table("Inside",-3.917,-1.629,.597,1.274,.779,wood)
    box("Small tray",(.378,.259,.026),(-1.857,.891,.791),W.tin())
    for i in range(3):
        prop(L.cyl("Beaker",.044,.097,(-1.947+i*.096,.897,.843),W.tin(),19))
    placard=pivot("Opening board",(-.77,-.347,2.113),-1.71)
    box("Plywood",(1.539,.041,.477),(.0,.0,.0),wood,placard)
    box("Painted oilcloth",(1.481,.003,.424),(.0,-.021,.0),paper,placard)
    typeon(placard,"INOCULATION",(.0,-.023,.074),.177,iron,True)
    typeon(placard,"F A L L   I N   H E R E",(.0,-.023,-.103),.084,iron,True)
    for side in (-1.,1.):
        x=side*.679
        box("Line",(1.41,.003,.006),(.0,-.021,side*.179),iron,placard)
        prop(rope("Hanger",[(x,-.029,.144),(x,-.024,.296),(x,.177,.241)],dark,.0071),placard)
        for z in (.147,-.147):
            prop(L.ball("Pin",.013,(x,-.024,z),iron,2),placard)
    # The cord behind the line moves as each entrant ducks through.
    for i in range(4):
        p=V((1.681+i*.399,.011+i*2.113,1.03))
        q=p+V((.399,2.113,.0))
        box("Fence",(.079,.079,1.14),(q.x,q.y,.511),wood)
        prop(rope("Queue",[(p.x+(q.x-p.x)*t,p.y+(q.y-p.y)*t,1.-.19*sin(pi*t))
            for t in (j/14 for j in range(15))],braid,.021))
    dust(101,(.711,.941,.016),(-.41,-.217,.24),23,317,.19,43)
    dust(121,(1.133,.831,.041),(-.17,-.43,.367),16,214,.29,39)


def daylight(scene,n,actors):
    sun=panel((3.193,4.467,4.841),(.6,.31,1.11),1181,1.267,(1.,.841,.671))
    key_power(sun,[(1,817),(23,1371),(47,971),(73,731),(96,1191),(126,1511),(150,1241)])
    panel((2.716,-3.861,4.117),(-.41,.197,1.139),637,3.179,(.769,.839,1.))
    panel((-.417,-1.796,1.539),(-.471,.241,1.251),74,1.81,(1.,.829,.579),False)
    panel((-.816,1.714,2.117),(-.217,.191,1.487),103,.761,(1.,.933,.697))
    panel((-1.267,3.617,3.293),(1.417,1.117,1.117),281,1.797,(.714,.793,1.))
    scene.view_settings.exposure=-.117
    def shot(f):
        face=V(actors["patient"]["bp"]["Head"][f-1])+V((.0,-.103,.086))
        queue=V(actors["extra0"]["bp"]["Head"][f-1])+V((-.046,-.073,.097))
        card=hand(f)[0]+V((-.031,-.096,.181))
        if f<28:
            pos=focus((.713,-3.896,1.293),(1.111,-3.223,1.51),(f-1)/27.)
            aim=focus((.11,.131,1.211),(-.073,.193,1.361),(f-1)/27.)
            return pos,aim,34,-1.3,face
        if f<73:
            pos=focus((-.416,-1.617,1.219),(-.826,-1.359,1.437),(f-28)/44.)
            aim=focus((-.717,-.147,1.421),(-.842,-.127,1.343),
                      value([(28,.0),(43,.151),(54,.873),(61,.971),(71,1.)],f))
            return pos,aim,37,1.717,focus(PULL,AXLE,value([(28,.13),(51,.19),(61,.961)],f))
        if f<101:
            pos=focus((.699,-1.571,1.213),(.81,-1.337,.783),(f-73)/28.)
            aim=focus((.193,-.011,1.231),(.393,-.124,.763),value([(73,.0),(89,.23),(93,.413),(100,1.)],f))
            return pos,aim,39,-3.37,focus(face,HOOK,value([(73,.04),(82,.98)],f))
        if f<135:
            pos=focus((.54,-.633,1.487),(.717,-1.377,1.69),(f-101)/33.)
            aim=focus(queue,card,value([(101,.317),(113,.447),(121,.561),(129,.391),(134,.167)],f))
            sharp=focus(queue,card,value([(101,.039),(108,.147),(116,.873),(126,.916),(131,.114)],f))
            return pos,aim,47,1.773,sharp
        pos=focus((2.691,-2.617,1.17),(2.113,-2.467,1.364),(f-135)/15.)
        aim=focus((.231,.311,1.144),(.31,.639,1.189),(f-135)/15.)
        return pos,aim,31,-1.687,actors["extra1"]["bp"]["Head"][f-1]
    operate(scene,n,shot,6.13,.479)

def direct(s,scene,actors,n):
    W.wipe()
    dress_line(actors,n)
    number(n)
    shutter(n)
    timbers(n)
    camp(n)
    daylight(scene,n,actors)


ROLL={"ev_cure":(prepare,direct)}

