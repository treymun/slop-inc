"""The Bell Pull, September. An empty veranda above the railway cutting.
A short tug, the answer of the spring and a long look down the gallery."""
from period8_tools import *
from period8_billet import shirt
from period8_traverse import S,dust
from period8_weather import smoke
import period8_ward as W
import random

TOP=.433
SEAT_Y=.291
P=V((-.341,-.214,1.031))
GRIP=V((.039,-.097,.013))
TUG=[(1,.0),(57,.0),(66,.006),(72,.007),(76,.013),
     (81,.067),(85,.179),(88,.214),(90,.213),(97,.191),
     (103,.143),(106,.097),(108,.06),(113,-.016),(119,.004),
     (125,-.004),(130,.0)]
BRACKET=V((-.674,.173,1.887))
EYE=V((P.x,P.y,2.119))


def end(f):
    x=value([(1,-.037),(16,.011),(36,.047),(54,.0),(61,-.013),
         (71,.0),(84,.031),(89,.034),(97,.019),(106,.004)],f)+.113*damp(f,107,55.,69.)
    y=value([(1,.009),(24,.0),(53,-.011),(68,-.013),(78,.007),
         (88,.043),(100,.023),(107,.013)],f)-.047*damp(f,107,51.,41.)
    return P+V((x,y,-value(TUG,f)+(x*x+y*y)*.463))


def prepare(s):
    W.clear(s,84,.169)
    s.update(pos=[.021,.0,.033],yaw=-6.7)
    actor(s,9,"gasp",[(1,.337),(13,.91),(22,.714),(37,.471),(48,.427),
       (57,.399),(65,.641),(71,.941),(83,.634),(91,.614),(107,.773),
       (121,.417),(134,.627),(144,.564),(150,.78)],
       [(1,.617,.291),(11,.719,.516),(17,.137,.291),(27,-.631,.147),
        (41,-.671,.011),(51,-.41,.311),(63,-.789,.271),(79,-.417,-.236),
        (91,-.611,-.139),(111,-.193,.219),(117,.709,.219),(124,.737,.113),
        (136,.841,-.33),(146,.61,.096)],
       [11,16,21,36,57,68,71,81,101,116,134],
       hat=False,cut="short01",tight_collar=False,
       lids=[(1,.13),(14,.267),(54,.149),(72,.399),(82,.21),(123,.037)],
       gripL=[(1,.371),(19,.231),(31,.17),(41,.461),(69,.416),(91,.738),(123,.416),(145,.29)],
       gripR=[(1,.137),(21,.094),(43,.117),(57,.147),(61,.371),(67,.699),
          (83,.766),(91,.791),(103,.616),(108,.131),(116,.041),(131,.33),(149,.261)])
    bend(s,pose("Head","x",(1,-18),(9,-29),(17,-13),(26,-14),(38,-27),(44,-35),
                 (53,-41),(68,-44),(74,-41),(81,-28),(93,-37),(106,-36),(115,-44),(137,-47),(150,-51)),
         pose("neck","x",(1,-17),(12,-21),(24,-11),(37,-17),(53,-24),(69,-19),(81,-23),
               (91,-17),(112,-24),(131,-17),(149,-21)),
         pose("Head","y",(1,4),(13,-17),(24,1),(42,-31),(57,-51),(63,-54),
                 (81,-46),(92,-47),(111,-17),(119,37),(141,27),(149,47)),
         pose("Head","z",(1,7),(33,4),(59,-12),(87,-21),(101,7),(118,-9),(149,6)),
         pose("Spine","x",(1,4),(14,-7),(29,11),(37,14),(57,9),(70,-7),(83,4),(89,21),
                 (98,14),(111,4),(134,17),(147,21)),
         pose("Spine01","x",(1,3),(15,-11),(29,6),(42,17),(61,11),(69,7),
              (88,11),(102,6),(118,3),(134,4),(149,7)),
         pose("Spine02","x",(1,-4),(23,3),(35,9),(62,11),(71,3),
              (88,3),(100,4),(117,-7),(131,3),(149,4)))
    right=[[1,[-.109,-.248,.813],.97],[8,[-.109,-.219,.826],1.],[13,[-.109,-.17,.837],1.],[18,[-.091,-.183,.819],1.],[22,[-.073,-.209,.796],1.],[27,[-.08,-.229,.78],1.],
         [37,[-.101,-.244,.749],1.],[44,[-.189,-.241,.753],1.],
         [50,[-.289,-.117,.833],1.],[56,[-.437,-.041,.926],1.]]
    for f in range(61,108):
        right.append([f,list(end(f)-GRIP),1.])
    right.extend([[110,[-.311,-.113,.907],1.],[116,[-.269,-.196,.811],1.],
         [124,[-.179,-.218,.724],1.],[137,[-.197,-.287,.679],1.],[150,[-.204,-.294,.641],1.]])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.09,.091,.314),pole_angle=-48.,keys=right),
      dict(bone="LeftForeArm",pole=(.89,.151,.691),pole_angle=-136.,keys=[
           [1,[.171,-.186,.707],1.],[7,[.183,-.211,.697],1.],
           [14,[.194,-.231,.664],1.],[17,[.217,-.229,.672],1.],
           [22,[.307,-.183,.726],1.],[26,[.361,-.13,.697],1.],
           [32,[.342,-.053,.591],1.],
           [35,[.314,-.037,.554],1.],[41,[.317,-.047,.569],1.],
           [52,[.316,-.047,.566],1.],[71,[.314,-.041,.569],1.],
           [80,[.314,-.041,.568],1.],[87,[.314,-.035,.554],1.],[92,[.312,-.034,.549],1.],
           [101,[.314,-.036,.563],1.],[108,[.317,-.039,.571],1.],
           [125,[.317,-.044,.568],1.],[136,[.317,-.044,.555],1.],
           [148,[.321,-.049,.555],1.]])]
    for f,p,_ in s['reach'][1]['keys']:
        if f>=35:
            p[0]+=.034
    directions(s,"A veranda above the railway. He pulls the bell, waits for an answer and looks past the operator. Only a train goes by.",
        [(1,"steam recedes on the embankment"),(13,"a sharp breath and cloth flutter"),
          (35,"palm knocks a bed rail"),(61,"takes a wooden pull"),
          (70,"a trapped breath"),(78,"gut in a wire pulley"),(89,"spring bell rings"),
          (99,"a second weaker bell"),(107,"knob slips free"),
          (124,"quiet, strained breath"),(132,"blind snaps again")],
          cuts=[39,63,114],dye="sepia",wear=.914,edge_flare=.641)


def hand(a):
    palm(a,"Right",[(1,1.,(.849,.027,.11),(.117,-.379,.914)),
            (34,1.,(.861,.031,.186),(.037,-.29,.844)),
            (45,.921,(.41,-.794,.117),(.137,-.27,.913)),
            (56,1.,(.117,-.887,.39),(.11,.196,.97)),
            (61,1.,(-.04,-.967,.101),(.11,.067,.947)),
            (107,1.,(-.04,-.967,.101),(.11,.067,.947)),
            (113,.891,(.031,-.661,.117),(.077,-.114,.936)),
            (123,1.,(.073,-.881,-.361),(.863,-.416,.149)),
            (149,1.,(-.074,-.951,-.257),(.941,-.114,.146))])
    palm(a,"Left",[(1,1.,(-.417,-.761,-.271),(-.817,-.097,.231)),
             (19,.941,(-.381,-.714,-.151),(-.917,-.09,.19)),
             (29,1.,(-.134,-.617,-.671),(-.89,.014,.111)),
             (35,1.,(-.119,-.917,-.311),(-.883,-.104,.223)),
             (149,1.,(-.119,-.917,-.311),(-.883,-.104,.223))])
    shirt(a,(.497,.417,.266),False,True)


def direct(s,scene,actors,n):
    a=actors["patient"]
    hand(a)
    seated(a,n)
    # Extend the dark serge of the waist into the actual breeches.
    # The stretched skin of the original trousers was sandy khaki.
    material=bpy.data.objects["Waist"].data.materials[0]
    arm=a["arm"]
    for ob in a['meshes']:
        if ob.type!="MESH":
            continue
        mesh=ob.data
        mesh.materials.append(material)
        matrix=Matrix.Scale(arm.matrix_local.to_scale().x,4) @ arm.matrix_world.inverted() @ ob.matrix_world
        for p in mesh.polygons:
            if (matrix@p.center).z>.376:
                p.material_index=len(mesh.materials)-1
    waist=bpy.data.objects["Waist"]
    for key0 in list(waist.data.shape_keys.key_blocks)[1:]:
        for v in key0.data[:144]:
            v.co.y+=.061
            v.co.z-=.016
    # Set the shoulders in a little from the military tunic silhouette.
    for o in a["root"].children:
        if not o.name.startswith("Soft serge"):
            continue
        for i,v in enumerate(o.data.vertices):
            k=i//32
            t=max(.0,min(1.,(11.-k)/7.))
            v.co.z-=.019*t
            v.co.x*=1.-.051*t
    W.wipe()
    W.cot(.0,SEAT_Y,TOP,"12",support="wood")
    frame(scene,n,a)


ROLL={"sy_pulm_oedema":(prepare,direct)}
def bell(n,oak,brass,iron,dark):
    box("Bed stay",(.719,.037,.037),(.609,-.149,.429),oak,edge=.011)
    for x in (.266,.653,.924):
        rod("Cleat",(x,-.149,.329),(x,-.149,.43),.008,iron)
        rod("Rivet",(x,-.161,.427),(x,-.17,.427),.0054,brass)
    pull=pivot("Bell pull",P)
    turned=[(.0,-.089),(.013,-.089),(.018,-.083),(.024,-.079),(.025,-.073),
         (.024,-.067),(.016,-.066),(.0135,-.059),(.0135,.013),(.015,.047),
         (.017,.053),(.022,.057),(.022,.063),(.02,.064),(.021,.067),
         (.019,.069),(.014,.071),(.009,.078),(.0,.078)]
    rings("Fruitwood",[(r,r,z) for r,z in turned],
         W.tint("Glazed oak",(.021,.009,.004),(.266,.087,.034),.003,.21),pull)
    for z,r in ((-.087,.016),(-.068,.021),(.05,.017),(.062,.0225),(.073,.013)):
        prop(L.cyl("Ferrule",r,.005,(.0,.0,z),brass,34),pull)
    for i in range(3):
        z=.081+.004*i
        prop(L.cyl("Stopper",.006,.005,(.0,.0,z),oak,16),pull)
    line=W.tint("Waxed line",(.114,.063,.037),(.381,.317,.179))
    rope0=rod("Cord",(.0,.0,.0),(.0,.0,1.),.0037,line)
    # Iron strap hung from timber truss. A gutter in the porcelain wheel
    # carries the bell line. First swing and one weak rebound strike the skirt.
    box("King post",(.097,.096,.514),(-.674,.273,1.914),oak,edge=.008)
    box("Foot",(.117,.071,.041),(-.674,.263,1.67),dark)
    box("Plate",(.081,.021,.311),(-.674,.217,1.919),iron)
    for u in (-.079,.079,.141):
        rod("Stud",(-.674,.201,1.887+u),(-.674,.181,1.887+u),.017,brass)
    rod("Pin",BRACKET+V((0,.069,0)),BRACKET-V((0,.057,0)),.022,iron)
    rod("Cap",BRACKET-V((0,.046,0)),BRACKET-V((0,.061,0)),.027,brass)
    box("Hanger",(.061,.037,.129),(EYE.x-.047,EYE.y+.031,2.154),oak)
    porcelain=W.glazed()
    wheel=pivot("Sheave",EYE-V((.039,.0,.0)))
    for i in (-1.,1.):
        prop(L.cyl("Cheek",.046,.009,(.0,.011*i,.0),porcelain,32,(90.,.0,.0)),wheel)
    prop(L.cyl("Channel",.039,.017,(.0,.0,.0),iron,32,(90.,.0,.0)),wheel)
    z=.0
    for i in range(3):
        prop(box("Brace",(.073,.004,.004),(.0,-.017,.0),brass,rot=(0,i*60,0)),wheel)
    rod("Pin",wheel.location+V((0,.041,0)),wheel.location-V((0,.027,0)),.009,brass)
    pivot0=pivot("Brass yoke",BRACKET)
    hoop=[(.073*cos(i*.132),-.006,.073*sin(i*.132)) for i in range(55)]
    prop(rope("Arc",hoop,brass,.008),pivot0)
    for i in (-1,1):
        prop(rod("Yoke",(.0,.0,.0),(.0,.0,.183*i),.008,brass),pivot0)
    prop(rod("Boss",(.0,.0,.182),(.0,-.033,.182),.01,brass),pivot0)
    thread=rod("Ring wire",(.0,.0,.0),(.0,.0,1.),.0031,dark)
    cup=prop(pivot("Bronze",(.0,.0,-.157)),pivot0)
    bronze=W.tint("Bronze",(.101,.067,.041),(.33,.237,.094),.017,.274,.641)
    body=[(.0,-.017),(.014,-.017),(.014,-.021),(.034,-.027),(.042,-.033),
          (.051,-.051),(.056,-.071),(.069,-.099),(.082,-.114),(.091,-.121),
          (.096,-.123),(.096,-.113),(.093,-.11),(.087,-.109),(.077,-.096),
          (.074,-.086),(.07,-.085),(.071,-.083),(.072,-.081),(.069,-.079),
          (.064,-.073),(.059,-.051),(.051,-.029),(.041,-.024),(.023,-.018),
          (.021,-.009),(.0,-.008)]
    rings("Hand cast",[(r,r,z) for r,z in body],bronze,cup)
    for z,r in ((-.037,.057),(-.039,.057),(-.086,.075),(-.113,.096)):
        prop(rope("Bead",[(r*cos(i*.04909),r*sin(i*.04909),z) for i in range(130)],
             brass,.0011),cup)
    striker=prop(pivot("Tongue",(.0,.0,-.013)),cup)
    prop(rod("Stem",(.0,.0,.0),(.0,.0,-.136),.0047,iron),striker)
    prop(L.ball("Clapper",.024,(.0,.0,-.099),iron,3),striker)
    for f in range(1,n+1):
        p=end(f)
        tilt=V((.0,.0,1.)).rotation_difference((EYE-p).normalized())
        key(pull,f,p,[ax*180/pi for ax in tilt.to_euler()])
        segment(rope0,f,p+tilt@V((0,0,.086)),EYE)
        u=value(TUG,f)
        amount=u/.214
        key(wheel,f,angles=(0,u*57.29/.039,0))
        tilt=amount*56.-17.*damp(f,87,21.,19.)+16.*damp(f,106,26.,24.)
        key(pivot0,f,angles=(0,tilt,0))
        segment(thread,f,BRACKET+pivot0.rotation_euler.to_matrix()@V((0,-.03,.182)),
                EYE+V((-.04,.0,.037)))
        key(striker,f,angles=(0,value([(1,.0),(76,.0),(83,-17),(87,-26),(89,29),
             (93,.0),(99,-28),(104,13),(109,-8),(114,13),(124,-5),(132,.0)],f)+
             1.71*damp(f,119,11.,25.),.0))


def segment(ob,f,a,b):
    d=b-a
    ob.location=.5*(a+b)
    ob.scale=(1.,1.,d.length)
    ob.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    for path in ("location","rotation_euler","scale"):
        ob.keyframe_insert(path,frame=f)
def breeze(n,x,y,w,drift):
    # A slit in the blinds. Pinned at four rings, the free corner has more
    # travel and carries the gust away from the wall half a second later.
    cloth=W.tint("Muslin",(.263,.214,.179),(.634,.561,.49),.012,.871)
    def grid(f):
        rows=[]
        for z in range(14):
            row=[]
            v=z/13.
            for i in range(29):
                u=i/28.
                wind=f+drift-14*v-7*u
                arc=.231*exp(-((wind-2.)/7.)**2)+.19*exp(-((wind-116.)/6.)**2)
                billow=sin(.197*wind+2*v)*v*.074+.144*v+.14*sin(v*pi)
                z0=2.136-1.66*v+.051*sin(11*u)+v*v*(.074+arc)
                if z==0:
                    z0=2.132-.041*sin(u*3*pi)**2
                row.append((x+w*u+.117*v*cos(.089*wind+v)+v*arc,
                       y-billow-arc+.063*cos(31*u+1.2*v+.29*v*sin(.137*wind)),
                       z0))
            rows.append(row)
        return rows
    ob=skin("Porch blind",grid(-8),cloth)
    ob.shape_key_add(name="Pinned")
    for f in range(1,n+5,4):
        fold=ob.shape_key_add(name="Billow",from_mix=False)
        for v,p in zip(fold.data,[p for row in grid(f) for p in row]):
            v.co=p
        for fr,val in ((f-4,.0),(f,1.),(f+4,.0)):
            fold.value=val
            fold.keyframe_insert("value",frame=fr)
    sm=ob.modifiers.new("Fold","SUBSURF")
    sm.render_levels=1
    for i in (0.,1/3,2/3,1.):
        rope("Loop",[(x+w*i,y+.031*cos(.297*k),2.139+.041*sin(.297*k)) for k in range(21)],
              cloth,.006)


def veranda(n):
    oak,light,dark,iron=W.wood(),W.whitened(),W.brown(),W.rivet()
    W.floor(841,oak,dark,iron)
    for x in (-4.94,4.94):
        for j in range(16):
            box("Extension",(5.119,.249,.051),(x,1.49-j*.251,-.026),oak,edge=.0017)
    bell(n,oak,W.brass(),iron,dark)
    for i in range(17):
        box("Soffit",(14.77,.267,.049),(.017,-2.097+.269*i,2.35),oak)
        box("Fluted board",(14.79,.029,.14),(.031,-2.116,.074+.14*i),light)
    for i in range(8):
        x=-6.7+1.976*i
        for y in (1.331,-1.961):
            box("Column",(.113,.119,2.32),(x,y,1.154),light)
            box("Fillet",(.167,.187,.376),(x,y,.191),dark)
            box("Fillet",(.186,.197,.048),(x,y,.391),oak)
            box("Abacus",(.24,.257,.171),(x,y,2.197),light)
            for d in (-1,1):
                rod("Knee",(x,y,1.74),(x+d*.467,y,2.211),.046,light)
        box("Bearer",(.109,4.39,.116),(x,.0,2.264),dark)
        # Sash and sill on the empty side.
        box("Framing",(1.229,.076,1.317),(x+.897,-2.046,1.416),dark)
        box("Sill",(1.343,.257,.071),(x+.897,-1.999,.786),light)
        for k in range(4):
            box("Glazing bar",(.029,.089,1.25),(x+.313+.391*k,-2.017,1.416),light)
            box("Glazing bar",(1.217,.091,.031),(x+.897,-2.017,.834+.391*k),light)
    box("Beam",(.537,.889,.091),(-.531,.031,2.227),oak)
    for z in (.596,.176):
        box("Rail",(14.,.079,.083),(.0,1.311,z),oak)
    for j in range(72):
        box("Baluster",(.033,.031,.631),(-6.77+.193*j,1.311,.316),light)
    rod("Curtain rod",(-7.,1.191,2.149),(7.,1.191,2.149),.014,iron)
    for x,w,d in ((-3.66,1.824,17),(-1.447,.766,0),(.511,1.379,-5),(3.334,2.151,-14)):
        breeze(n,x,1.191,w,d)
    W.cot(2.991,.417,.414,"13",support="wood",hang=False)
    W.cot(5.083,.416,.429,"14",hang=False)
    ground_contact([(-.347,-.417,.001,.229,.369,-36.),
           (.317,-.491,.001,.216,.417,16.),(.041,.297,.001,2.413,1.041,.0)])
    rng=random.Random(471)
    sky=L.mat("September sky",(.419,.513,.641),emit=(.9,.893,.81),emit_strength=.854)
    black=L.mat("Distant poplar",(.114,.141,.193),emit=(.11,.13,.16),emit_strength=.371)
    haze=L.mat("Low pasture",(.264,.327,.364),emit=(.373,.384,.411),emit_strength=.49)
    box("Blue distance",(61.,.061,19.),(.0,13.,4.),sky)
    box("Floor end",(23.,9.,.026),(.0,4.91,-.537),haze)
    for sign in (-1.,1.):
        box("Mist",(.061,32.,17.),(sign*12.,3.,4.),sky)
    box("Bank",(41.,12.,.081),(.0,6.49,-.931),haze)
    crossing(oak,dark,light,iron,sky,black,haze)
    for z in (1.022,1.26):
        for x in (-12.,-4.,4.):
            rope("Far lines",[(x+.4*i,3.775,z-.317*sin(pi*i/20)) for i in range(21)],dark,.0097)
    for x in (-4.,4.):
        rod("Pole",(x,3.775,-1.),(x,3.775,1.311),.047,dark)
    for j in range(4):
        smoke("Steam",(.694,.654,.611),(3.-1.413*j,3.12,-.213),(1.419,.441,1.041),
                   4.,(-1.684,.176,1.766),-11+6*j,116,1.71*j)
    S.mist((-7.,7.,1.37,12.,-.49,6.),.161,(.726,.797,.849))
    S.mist((-2.11,4.31,-1.94,1.313,.016,2.08),.021,(.74,.713,.64))
def frame(scene,n,a):
    veranda(n)
    panel((1.491,3.017,2.974),(.441,1.231,.791),477,3.31,(.941,.911,.86),False)
    panel((-1.571,1.011,1.814),(-.34,.0,.719),69.,.441,(1.,.787,.491),True,1.167)
    panel((.243,1.012,1.919),(.127,-.31,.719),81.,1.27,(.776,.881,1.),True,.743)
    panel((-1.367,-1.673,1.793),(-.161,.034,.91),47.,.891,(1.,.864,.689),True,1.174)
    panel((.913,-.917,1.831),(.041,-.247,.941),26.3,1.31,(.717,.761,.861),False)
    panel((4.331,-.411,1.791),(3.331,.041,.711),113.,1.41,(1.,.921,.797))
    scene.view_settings.exposure=-.414
    dust(34,(-.417,.347,1.436),(-.164,-.618,-.19),17,891,.213,94,27)
    def compose(f):
        face=a["bp"]["Head"][f-1]+V((-.014,-.091,.083))
        h=end(f)
        if f<39:
            eye=focus((.591,-1.934,1.177),(.414,-1.997,.981),f/38.)
            pt=focus(face+V((.0,.0,-.061)),(-.123,-.171,.531),.449)
            return eye,pt,46,-1.029,face
        if f<63:
            eye=focus((-.811,-.719,.954),(-.749,-.624,1.104),(f-39)/23.)
            pt=focus(a["bp"]["RightHand"][f-1],h,.641)
            return eye,pt,54,3.1,h
        if f<114:
            eye=value([(63,(-.981,-1.316,.744)),(72,(-1.061,-1.247,.691)),
             (81,(-1.054,-1.31,.761)),(88,(-1.031,-1.193,1.014)),
             (94,(-.997,-1.081,1.169)),(112,(-.941,-.893,1.316))],f)
            weight=value([(63,.0),(78,.0),(82,.137),(88,.966),(91,1.)],f)
            pt=focus(focus(h,face,.349),(-.724,.136,1.764),weight)
            return eye,pt,value([(63,46),(79,46),(90,51),(111,61)],f),-3.67+7*weight,pt
        eye=focus((-.93,-.429,1.84),(-1.43,-.591,1.811),(f-114)/36.)
        pt=focus(face,(2.074,-.641,.73),.297)
        return eye,pt,34,-2.051,focus(face,(1.847,-.297,.847),max(.0,(f-138)/12.))
    operate(scene,n,compose,4.7,.564)
def seated(a,n):
    """Anchor the blouse on the pelvis and both shoulders. The seated
    retarget flexes the rib bones much too sharply for woven cloth.
    Preserve the depth of the outside seam as the man doubles over."""
    import numpy as np
    for obj in list(a["root"].children):
        if obj.name.partition(".")[0] not in ("Flannel","Waist","Button stand",
                  "Fastener","Trouser band","Tab","Neckband","Braces","Web slide"):
            continue
        for mod in list(obj.modifiers):
            if mod.type=="ARMATURE":
                obj.modifiers.remove(mod)
        obj.parent=None
        obj.matrix_world=Matrix.Identity(4)
        pts=np.array([v.co for v in obj.data.vertices])
        x,y,z=pts.T
        t=np.clip((z-.934)/.435,-.21,1.157)
        deflector=np.clip((z-1.236)/.14,.0,1.)
        volume=.916+.047*np.cos(t*pi)
        height=np.clip((z-.927)/.19,.0,1.)
        wx=(x+.004)*(.967+.023*np.sin(t*pi))
        wy=(y-.006)*volume
        wz=(1.-np.maximum(.0,t))**2
        def shape(f):
            h,u=V(a["bp"]["Hips"][f-1]),V(a["bp"]["neck"][f-1])
            v=V(a["bp"]["Head"][f-1])
            shoulder=a["bp"]["LeftArm"][f-1]-a["bp"]["RightArm"][f-1]
            dx=V((shoulder.x,shoulder.y,shoulder.z*.67)).normalized()
            dy=V((-dx.y,dx.x,.0)).normalized()
            upper=u-h
            extension=(v-u)*4.7
            c=np.asarray(h)+np.outer(np.minimum(1.,t),upper)+np.outer(np.maximum(.0,t-1.),extension)
            c+=np.outer(wx,dx)+np.outer(wy,dy)
            c[:,1]-=.054*np.sin(pi*np.clip(t,.0,1.))+.019*height
            c[:,2]+=.039*np.clip(-y/.179,.0,1.)*(1.-np.clip(t,.0,1.))
            c[:,2]+=.014*wz+.011*height
            c[:,0]-=deflector*dx.z*.017
            return c
        obj.shape_key_add(name="Lay")
        for f in range(1,n+5,4):
            keys=obj.shape_key_add(name="On shoulders",from_mix=False)
            keys.data.foreach_set("co",shape(min(n,f)).astype(np.float32).ravel())
            for frame,w in ((f-4,.0),(f,1.),(f+4,.0)):
                keys.value=w
                keys.keyframe_insert("value",frame=frame)
def crossing(oak,dark,light,iron,sky,black,haze):
    # The far end of the gallery and the siding below. A diagonal of
    # sun stops at the shut door. No one comes through it.
    from period8_tumble import typeon
    wall=pivot("Ward station",(6.761,-.493,.0),-90.)
    for j in range(20):
        box("End boarding",(.171,.074,2.304),(-1.619+.173*j,.0,1.154),light,wall)
    frame0=prop(pivot("Night station",(.31,-.069,.0)),wall)
    glass=L.mat("Dark pane",(.017,.028,.031),rough=.179,metal=.431)
    box("Door",(.931,.071,2.041),(.0,.0,1.021),oak,frame0)
    for sign in (-1,1):
        box("Jamb",(.071,.14,2.186),(.469*sign,-.013,1.057),dark,frame0)
        box("Rail",(.053,.041,1.864),(.389*sign,-.054,1.014),dark,frame0)
        box("Panel",(.304,.027,.556),(.179*sign,-.051,.465),dark,frame0)
    box("Lintel",(1.034,.131,.064),(.0,.0,2.097),dark,frame0)
    box("Glass",(.711,.029,.761),(.0,-.051,1.563),glass,frame0)
    box("Muntin",(.033,.026,.769),(.0,-.071,1.563),light,frame0)
    for j in (1.403,1.677):
        box("Muntin",(.711,.026,.033),(.0,-.071,j),light,frame0)
    box("Sign",(.527,.046,.171),(.0,-.079,.984),W.glazed(),frame0)
    typeon(frame0,"SISTER",(.0,-.104,.984),.104,iron,True)
    prop(L.ball("Knob",.043,(.342,-.119,1.019),W.brass(),2),frame0)
    box("Veranda",(14.51,.647,.054),(0.,-1.794,-.037),dark)
    for x,y in ((2.31,.641),(4.37,.483)):
        box("Folded blanket",(.403,.517,.101),(x,y-.119,.501),W.duck(),rot=(.0,.0,11.),
            edge=.031)
    # Pale stripes in the shadow side. The low pass through the bare trees
    # falls across the last cot's slats.
    for i in range(19):
        box("Lead",(.079,.734,.021),(2.191+.244*i,-1.671,-.011),oak,edge=.0014)
    aisle=W.tint("Standing tea",(.031,.019,.009),(.109,.063,.044))
    for j in (3.,3.31,4.87,5.19):
        box("Furniture leg",(.03,.03,.39),(j,1.091,.197),aisle)
    box("Sill",(2.217,.21,.031),(4.091,1.097,.406),aisle)
    for j in (3.31,3.56,4.5,5.01):
        L.cyl("Cup",.061,.129,(j,1.071,.497),light,21)
        L.cyl("Rim",.064,.008,(j,1.071,.561),dark,21)
    box("Ticket house",(6.321,1.461,2.317),(-4.371,6.451,.321),black)
    box("Asphalt",(6.691,1.711,.131),(-4.371,6.45,1.587),dark,rot=(8.,.0,.0))
    for i in range(6):
        x=-6.833+.936*i
        box("Siding glass",(.587,.061,.813),(x,5.713,.786),glass)
        box("Siding bar",(.037,.081,.81),(x,5.681,.787),haze)
    for x in (-7.,-6.71,-5.45,-3.71,-3.49):
        L.cyl("Chimney",.094,1.186,(x,6.723,1.968),dark,19)
        L.cyl("Cornice",.137,.113,(x,6.723,2.533),black,14)
    # Move from thick trunk to clusters of copper leaves, with several
    # gaps at the crown of each tree. One mesh for all the leaf clusters.
    rng=random.Random(214)
    verts=[];faces=[];tones=[]
    for i in range(31):
        x,y=rng.uniform(-14.,13.),rng.uniform(4.17,11.)
        h=rng.uniform(1.61,5.91)
        dx=rng.uniform(-.417,.447)
        rod("Trunk",(x,y,-1.064),(x+dx,y,h),.051,black,.006)
        for j in range(13):
            u=rng.uniform(.213,.81)
            p=V((x+u*dx,y,u*h))
            tip=p+V((rng.uniform(-.541,.541),rng.uniform(-.341,.41),rng.uniform(.361,1.041)))
            if j%3==0:
                rod("Bough",p,tip,.017,black,.0041)
            for k in range(51):
                a=rng.random()
                p0=p.lerp(tip,.579+.421*a)
                q=p0+V((rng.uniform(-.137,.195),rng.uniform(-.124,.179),rng.uniform(-.131,.317)))
                v=V((rng.uniform(-.137,.149),.061,rng.uniform(-.089,.131)))
                w=V((.031,rng.uniform(-.046,.054),rng.uniform(.041,.133)))
                k0=len(verts)
                verts.extend((q+v,q+w,q-v,q-w))
                faces.append((k0,k0+1,k0+2,k0+3))
                tones.append(rng.choice((0,0,0,0,1)))
    me=bpy.data.meshes.new("September")
    me.from_pydata(verts,[],faces)
    me.materials.append(black)
    me.materials.append(haze)
    me.polygons.foreach_set("material_index",tones)
    me.update()
    ob=bpy.data.objects.new("Leafage",me)
    bpy.context.scene.collection.objects.link(ob)
    panel((5.131,.629,1.773),(5.671,-.911,.087),61.,1.173,(.841,.879,.977))
    panel((5.931,-1.213,1.716),(6.61,-.916,1.21),19.,.671,(1.,.907,.711))
    ground_contact([(3.019,.417,.001,2.169,1.176,.0),(5.11,.411,.001,2.063,1.127,.0)],.831)

