"""The road up from the quay. A yellow flag in a January squall.
A man stationed on the wrong side draws the chain tight as a ship signals.
"""
from period8_tools import *
from period8_tumble import typeon
from period8_bridgecoat import pea
from period8_tunic import dress
from period8_action import turn
from period8_weather import shower,hazy_sky
from period8_traverse import S
import period8_ward as W
import random

# The lock hangs outward from the two end links. His left hand feels
# the weight once before pulling both lengths of chain taut against the gate.
BIGHT=[(1,(.184,-.331,.914)),(82,(.184,-.331,.914)),
       (89,(.169,-.347,.934)),(97,(.147,-.411,1.083)),
       (101,(.173,-.426,1.133)),(106,(.194,-.404,1.233)),
       (108,(.181,-.387,1.206)),(112,(.19,-.389,1.224)),
       (115,(.191,-.404,1.227)),(118,(.187,-.39,1.17)),
       (122,(.183,-.356,.956)),(124,(.184,-.332,.914)),
       (127,(.184,-.303,.938)),(131,(.184,-.331,.914)),
       (135,(.184,-.347,.926)),(141,(.184,-.327,.914)),(152,(.184,-.331,.914))]
END=(V((-.251,-.421,1.071)),V((.619,-.421,1.071)))
def grab(f):
    target=V(value(BIGHT,f))
    d=V((-.217,-.797,-.563)).normalized()
    t=V((-.973,.0,.11)).normalized()
    return target-.095*d-.043*d.cross(t).normalized(),d,t


def prepare(s):
    W.clear(s,713,.259)
    s.update(set="aidpost",char="soldier",glb="soldier_lib0.glb",inplace=1.,
        pos=[-.139,.019,-.013],yaw=17.,
        clips=[dict(clip="Mirror_Viewing",**{"from":2,"to":71},speed=.249)],
        path=[[1,[0,0,0]],[160,[0,0,0]]])
    actor(s,3,"numb",[(1,.147),(37,.271),(51,.174),(63,.069),(69,.31),(79,.127),(93,.167),
             (106,.419),(117,.227),(129,.327),(139,.094),(156,.17)],
          [(1,-.114,-.361),(29,.63,-.117),(45,.113,-.637),(57,.341,-.71),
           (63,.894,.31),(71,.36,.091),(79,.491,-.713),(104,.691,-.629),
           (119,.84,-.771),(134,.17,-.239),(147,-.391,.071),(159,-.131,.147)],
          [9,31,48,72,96,105,128,137,155],hat=True,hair=False,tight_collar=False,
          gripR=[(1,.371),(61,.419),(97,.491),(124,.443),(147,.27)],
          gripL=[(1,.31),(64,.17),(79,.091),(84,.311),(88,.841),(103,.867),
                 (114,.893),(117,.831),(121,.13),(129,.17),(147,.41)])
    bend(s,pose("Head","x",(1,3),(39,-3),(51,-1),(57,1),(62,-9),(69,-16),(77,1),(89,11),
         (106,4),(119,11),(128,9),(142,-7),(151,-7),(160,-4)),
         pose("Head","y",(1,-29),(26,-13),(43,4),(56,9),(62,-19),(69,29),(77,12),
              (90,14),(97,19),(111,26),(126,19),(131,11),(141,-27),(154,-33),(160,-24)),
         pose("Head","z",(1,3),(31,-9),(51,-1),(69,11),(78,2),(89,-3),(105,-13),(117,1),(133,7),(143,-5)),
         pose("Spine","x",(1,3),(39,6),(63,4),(76,9),(84,17),(93,14),(105,8),(115,6),(123,9),(136,5),(147,1)),
         pose("Spine01","y",(1,1),(41,6),(59,-4),(71,11),(81,-11),(93,-7),(106,7),(113,7),(119,1),(139,-3),(147,-11)))
    right=[[1,[-.437,-.079,.914],1.],[16,[-.453,-.071,.891],1.],[33,[-.449,-.091,.877],1.],
           [59,[-.444,-.103,.897],1.],[71,[-.431,-.107,.917],1.],[87,[-.471,-.081,.938],1.],
           [105,[-.424,-.129,.911],1.],[135,[-.474,-.077,.921],1.],[147,[-.49,-.113,.857],1.]]
    left=[[1,[.107,-.133,.877],1.],[39,[.101,-.137,.899],1.],[57,[.119,-.161,.934],1.],
          [72,[.116,-.199,1.074],1.],[78,[.17,-.238,1.113],1.]]
    for f in range(83,118):
        left.append([f,list(grab(f)[0]),1.])
    left.extend([[121,[.194,-.297,1.187],1.],[125,[.123,-.179,1.111],1.],
                 [134,[.123,-.117,1.011],1.],[148,[.079,-.133,.887],1.],[159,[.083,-.124,.916],1.]])
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.49,.271,.761),pole_angle=-48.,keys=right),
                dict(bone="LeftForeArm",pole=(1.17,.179,.721),pole_angle=-136.,keys=left)]
    p=dict(char="soldier",glb="soldier_lib0.glb",inplace=1.,pos=[-1.47,-1.659,-.017],yaw=90.,
           path=[[1,[.0,.0,.0]],[160,[5.731,.0,.0]]],path_linear=True,
           clips=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",
                       **{"from":.0,"to":32.},speed=.7745,loops=6)])
    actor(p,11,"numb",[(1,.131),(41,.21),(111,.179),(137,.083),(153,.279)],
          [(1,.117,-.317),(59,-.41,.117),(66,.61,.14),(107,.131,-.217),
           (127,-.619,.171),(147,.131,.037)],[16,49,73,91,129,147],
          hat=True,hair=False,gripR=[(1,.377),(79,.419),(139,.31)],gripL=[(1,.331),(107,.59),(133,.341)])
    bend(p,pose("Head","y",(1,-9),(41,7),(64,4),(71,-31),(107,13),(126,7),(137,34),(150,9),(159,1)))
    s["extras"]=[p]
    directions(s,"The road up from the quay. A ship signals below an empty street. On the town side a guard tests the lock and looks away.",
          [(1,"sleet against iron, flag snapping and steamer down in the harbour"),
           (8,"boots pass"),(29,"step"),(49,"step"),(64,"offshore horn"),(70,"step"),
           (84,"palm on a wet padlock"),(91,"step"),(96,"chain drawing up"),
           (106,"sharp double ring of iron"),(111,"step"),(119,"hand lets go"),
           (124,"padlock falls to end of chain"),(131,"short jingle"),(132,"step"),(152,"step")],
          cuts=[42,74,128],dye="night",wear=.879,edge_flare=1.07)


def links(bight,end,length=.492):
    # Equal-length links along a loaded chain. Its centre of gravity
    # tracks the hand. Solve for the drop that leaves no surplus.
    lo=.0
    hi=.31
    bend=V((.0,.0,-1.))
    for _ in range(11):
        sag=.5*(lo+hi)
        points=[bight.lerp(end,r)+bend*(4*r*(1.-r)*sag) for r in (i/33 for i in range(34))]
        cum=[.0]
        for q,p in zip(points[1:],points):
            cum.append(cum[-1]+(q-p).length)
        if cum[-1]<length:
            lo=sag
        else:
            hi=sag
    def point(d):
        k=next(i for i,x in enumerate(cum) if x>=d)
        return points[k-1].lerp(points[k],(d-cum[k-1])/(cum[k]-cum[k-1]))
    return [bight]+[point(cum[-1]*i/11.) for i in range(1,11)]+[end]


def chain(n):
    iron=layered("Dripping iron",(.036,.041,.049),(.331,.267,.174),6,.017,.261,.71)
    bronze=layered("Cast brass",(.143,.06,.017),(.633,.407,.137),9,.007,.306,.627)
    black=W.rivet()
    # Keep the lock case in front of the fingers. A brass company
    # escutcheon under the ward catches a little light off the water.
    root=pivot("Centre ring",(.0,.0,.0))
    prop(rope("Round link",[(.044*sin(t),-.004*cos(t),.036*cos(t))
              for t in (tau*i/40 for i in range(41))],iron,.008),root)
    lock=prop(pivot("Padlock",(.0,.0,-.037)),root)
    prop(rope("Shackle",[(-.034,-.027,-.071)]+[(.034*sin(t),.019*cos(t),.035*cos(t)-.019)
                    for t in (-pi*.5+pi*i/25 for i in range(26))]+[(.034,-.027,-.071)],iron,.009),lock)
    box("Forging",(.114,.061,.094),(.0,-.029,-.101),bronze,lock,edge=.014)
    for i in (-1.,1.):
        box("Clamp",(.117,.062,.013),(.0,-.03,-.1+.034*i),iron,lock,edge=.004)
        for x in (-.041,.041):
            prop(L.cyl("Rivet",.004,.007,(x,-.062,-.099+.034*i),bronze,11,(90,0,0)),lock)
    prop(L.cyl("Plate",.024,.009,(.0,-.061,-.102),bronze,31,(90,0,0)),lock)
    prop(L.cyl("Keyway",.007,.004,(.0,-.067,-.099),black,19,(90,0,0)),lock)
    box("Slot",(.01,.003,.017),(.0,-.068,-.107),black,lock,edge=.001)
    links0=[]
    for j,end in enumerate(END):
        links0.append([])
        for i in range(11):
            # Alternate the planes, with a slight torsion through the lay.
            ob=pivot("Link",(.0,.0,.0))
            prop(rope("Iron",[(.015*sin(t),.0,.015*cos(t)+(.013 if cos(t)>0. else -.013))
                            for t in (tau*k/24 for k in range(25))],iron,.006),ob)
            links0[-1].append(ob)
    for f in (1,*range(82,n+1)):
        target=V(value(BIGHT,f))
        key(root,f,target)
        jerk=damp(f,106,42,7)*13.+damp(f,122,18,9)*41.
        key(lock,f,angles=(-9.-jerk-.47*sin(f*.19),1.9+.211*jerk,11.+4.57*sin(.13*f)+.71*jerk))
        for j,end in enumerate(END):
            pts=links(target+V((.034*(2*j-1),.0,.0)),end,.458)
            for i,ob in enumerate(links0[j]):
                p,q=pts[i:i+2]
                key(ob,f,p.lerp(q,.5))
                axis=(q-p).normalized()
                across=V((.0,1.,.0)).cross(axis).normalized()
                face=axis.cross(across)
                m=Matrix((across,face,axis)).transposed()
                rot=m@Matrix.Rotation(radians(90*(i%2)+13.*sin(f*.153+i*.33+j)+17.*j),3,'Z')
                ob.rotation_euler=rot.to_euler()
                ob.keyframe_insert("rotation_euler",frame=f)


def flag(n):
    gold=layered("Signal yellow",(.397,.194,.019),(.968,.713,.141),14,.008,.841)
    line=W.duck()
    iron=W.rivet()
    mast=pivot("Yellow jack",(-1.683,.637,.0))
    prop(L.cyl("Staff",.036,3.263,(.0,.0,1.631),W.brown(),24),mast)
    prop(L.ball("Truck",.057,(.0,.0,3.289),W.brass(),3),mast)
    for h in (1.191,2.159,3.117):
        prop(L.cyl("Ring",.047,.039,(.0,.0,h),iron,24),mast)
    prop(rope("Line",[(.0,.0,1.191),(.069,.009,2.197),(.054,.0,3.173),(.0,.0,3.207)],line,.007),mast)

    def shape(f):
        grid=[]
        for j in range(25):
            row=[]
            v=j/24.
            for i in range(45):
                u=i/44.
                flow=10.57*u-.317*f+.793*v+.437*sin(.134*f+5.*u)
                crease=2.51*flow+4.71*v
                wind=.77+.271*cos(.149*f-4.17*u)
                dx=.049+u*(.89+.097*wind-.069*v+.044*sin(crease)*u**3)
                dy=(.157+.061*v)*u*sin(flow)+.053*u*sin(crease)+.199*u*wind
                dz=2.19+.937*v+u*(-.31+.21*wind)+.041*u**2*sin(2.41*flow+v)
                row.append((dx,dy,dz))
            grid.append(row)
        return grid
    jack=skin("Signal",shape(1),gold,mast)
    jack.data.materials.append(line)
    for face in jack.data.polygons:
        if face.index%44==0:
            face.material_index=1
    jack.shape_key_add(name="Cut")
    for f in range(1,n+4,3):
        key0=jack.shape_key_add(name="Gust %d"%f,from_mix=False)
        key0.data.foreach_set("co",[c for row in shape(f) for point in row for c in point])
        for t,v in ((-3,.0),(0,1.),(3,.0)):
            key0.value=v
            key0.keyframe_insert("value",frame=f+t)


def gate():
    iron=layered("Iron railing",(.019,.027,.031),(.077,.094,.107),5,.021,.359,.619)
    lap=layered("Wire verdigris",(.041,.049,.041),(.221,.184,.116),9,.011,.427,.721)
    board=W.wood()
    wet=layered("Distemper",(.293,.207,.119),(.824,.707,.493),9,.021,.451)
    red=layered("Warning",(.077,.011,.004),(.416,.034,.013),19,.001,.616)
    rng=random.Random(109)
    for direction in (-1.,1.):
        x0=.184+direction*1.457
        for h,b in ((.149,.103),(.669,.051),(1.926,.046),(2.17,.113)):
            box("Leaf",(2.34,.071,b),(x0,-.517,h),iron)
        # The quay gates are caught and chained a little short of one
        # another on the road rails. A gap of less than two feet remains.
        for j in range(13):
            x=.184+direction*(.311+.193*j)
            post=j in (0,12)
            box("Standard",(.081 if post else .031,.093 if post else .034,2.27),
                (x,-.517,1.19),iron,edge=.006)
            for h in (.723,1.857,2.257):
                prop(L.cyl("Collar",.061 if post else .034,.049,(x,-.517,h),lap,8))
            prop(L.ball("Finial",.073 if post else .043,(x,-.517,2.331),lap,2,(1.,1.,1.71)))
            if j<12:
                rope("Spiral",[(x+.096*direction+.087*sin(t),-.517,2.034+.093*cos(t))
                             for t in (k*tau/24 for k in range(25))],iron,.009)
        x=.184+.311*direction
        box("Gate end",(.139,.127,.221),(x,-.501,1.064),iron,edge=.014)
        for h in (1.131,1.001):
            prop(L.cyl("Bolt",.017,.013,(x,-.567,h),lap,8,(90,0,0)))
        end=END[0 if direction<0. else 1]
        rod("Eye",(x,-.47,1.071),end,.021,iron)
        prop(rope("Keeper",[(end[0]+.031*cos(t),end[1]-.039*sin(t),end[2])
               for t in (tau*i/25 for i in range(26))],lap,.013))
        # Roller and track under each large gate.
        y=-.539
        x=.184+.427*direction
        prop(L.cyl("Axle",.137,.097,(x,y,.139),iron,24,(90,0,0)))
        prop(L.cyl("Hub",.064,.131,(x,y,.139),lap,24,(90,0,0)))
    box("Track",(11.47,.157,.031),(.0,-.537,-.011),lap)
    sign=pivot("Notice",(1.456,-.591,1.239))
    box("Uprights",(1.673,.057,.744),(.0,.0,.0),board,sign,edge=.009)
    box("Face",(1.62,.01,.697),(.0,-.031,.0),wet,sign)
    for x in (-.741,.741):
        for y in (-.296,.296):
            prop(L.cyl("Screw",.011,.019,(x,-.039,y),lap,8,(90,0,0)),sign)
        box("Rule",(.009,.003,.529),(x,-.038,.0),iron,sign)
    for y in (-.297,.297):
        box("Rule",(1.413,.003,.009),(.0,-.038,y),iron,sign)
    typeon(sign,"QUARANTINE",(.0,-.041,.129),.217,red,True)
    typeon(sign,"NO ADMITTANCE",(.0,-.041,-.046),.122,iron,True)
    typeon(sign,"BY ORDER",(.0,-.041,-.187),.083,iron)
    for i in range(19):
        x=rng.uniform(-.799,.799)
        h=rng.uniform(.0,.039)
        box("Water stain",(.003,.004,.02+h),(x,-.037,.334-.5*h),board,sign,edge=.0)


def town(n):
    rng=random.Random(197)
    road=[layered("Stone",tuple(c*q for c in (.064,.061,.056)),tuple(c*q for c in (.243,.216,.194)),
                    6,.019,rng.uniform(.229,.311),.083) for q in (.637,.81,.91,1.11,1.231)]
    iron=W.rivet()
    brick=layered("Warehouse",(.093,.057,.043),(.294,.137,.067),13,.021,.893)
    tar=layered("Pitch",(.014,.019,.021),(.074,.077,.086),11,.019,.459)
    water=L.mat("Pooling water",(.097,.114,.17),rough=.061,metal=.316)
    lit=L.mat("Lamp",(.849,.639,.307),rough=.457,emit=(.947,.414,.146),emit_strength=5.47)
    sky=L.mat("Open sky",(.511,.619,.716),rough=.79,emit=(.731,.841,1.),emit_strength=1.97)
    box("Sky",(44.,.29,23.),(.0,17.,8.),sky,edge=.0)
    box("Ceiling",(45.,14.,.083),(.0,11.79,13.),sky,edge=.0)
    box("Paving",(16.,24.,.13),(.0,4.9,-.094),road[1],edge=.0)
    for i in range(-15,21):
        for j in range(-10,11):
            x=.337*j+.167*(i%2)
            y=.181*i
            box("Setts",(.333,.177,.094),(x,y,rng.uniform(-.054,-.049)),rng.choice(road),edge=.009)
    for i in range(23):
        prop(L.cyl("Puddle",rng.uniform(.073,.419),.002,
              (rng.uniform(-3.,3.),rng.uniform(-2.,2.),-.006),water,43))
    ground_contact([(-.164,.059,.003,.81,.493,-6.),(.183,-.481,.006,2.634,.427,.0)],.617)
    for d in (-1,1):
        for j in range(4):
            x=d*(3.241+.147*j)
            y=2.384+j*3.14
            ht=rng.uniform(4.3,6.9)
            box("Warehouse",(2.91,3.13,ht),(x+d*1.5,y,ht*.5),brick if j%2==0 else road[3])
            for end in (-1.,1.):
                for k in range(10):
                    box("Quoin",(.239,.317,.347),(x,y+1.371*end,k*.353+.19),road[(j+k)%4],edge=.021)
            for h in (2.541,4.136,ht):
                box("Course",(.41,3.17,.191),(x,y,h),road[2])
            for h in (1.313,3.371):
                for k in (-1.,1.):
                    y0=y+.684*k
                    box("Sash",(.071,.961,1.269),(x-.079*d,y0,h),tar)
                    for u in (-1,1):
                        for v in (-1,1):
                            box("Glass",(.034,.393,.543),(x-.142*d,y0+.223*u,h+v*.287),
                                lit if rng.random()<.091 else iron)
            box("Door",(.231,.997,2.137),(x-.091*d,y,1.073),tar)
            box("Chimney",(.591,.591,3.71),(x+.719*d,y,ht-.491),brick)
            if not j:
                for k in range(6):
                    box("Slab",(.817,.504,.171),
                         (x-.27*d,y-1.311+.507*k,.069),road[4])
        post=pivot("Street lamp",(d*2.136,2.341,0.))
        prop(L.cyl("Column",.061,3.17,(.0,.0,1.569),iron,21),post)
        prop(L.cyl("Base",.131,.527,(.0,.0,.264),iron,13),post)
        box("Light",(.211,.211,.397),(.0,.0,3.347),lit,post)
        for dx in (-.113,.113):
            for dy in (-.113,.113):
                box("Wire",(.019,.019,.42),(dx,dy,3.347),iron,post)
        for h in (3.121,3.573):
            box("Cap",(.317,.317,.063),(.0,.0,h),iron,post)
        prop(L.ball("Shade",.184,(.0,.0,3.589),iron,3,(1.,1.,.5)),post)
    for x in (-3.1,3.1):
        rod("Street post",(x,5.4,.0),(x,5.4,5.23),.079,iron)
    for i in range(3):
        rope("Wire",[(x,5.379+.217*i,4.9-.127*i-.611*(1.-(x/3.13)**2))
             for x in (.313*j for j in range(-10,11))],tar,.014)
    for x,h in ((-1.49,2.93),(1.67,4.07),(.273,1.119)):
        box("Roofs",(2.46,2.17,h),(x,13.11,.5*h),road[3])
    for j in range(4):
        x=rng.uniform(-2.7,2.7)
        L.cyl("Stack",.231,5.11,(x,13.31,2.527),brick,21)
    S.mist((-4.71,4.71,-1.23,5.39,.0,4.47),.061,(.536,.593,.691))
    S.mist((-6.21,6.21,4.617,12.93,.0,7.43),.19,(.671,.719,.81))
    shower(n,41,(-2.9,2.9,-1.864,2.573),.149,196)


def expose(scene,a,n):
    panel((1.379,4.171,4.7),(.0,.0,1.017),1179.,1.716,(.739,.841,1.))
    panel((3.114,-2.417,4.119),(.0,.0,1.197),467.,2.919,(.743,.849,1.),False)
    panel((-.781,-1.176,1.513),(.0,-.241,1.271),19.,1.13,(.816,.861,1.),False)
    panel((-.717,.271,2.71),(.0,-.137,1.311),117.,.891,(1.,.637,.344),True)
    panel((-.127,6.73,3.74),(-.49,12.11,3.117),1591.,5.931,(.943,.874,.667),False)
    panel((.649,-.147,.641),(.211,-.317,1.071),12.,.477,(1.,.71,.441),False)
    scene.view_settings.exposure=-.896
    def camera(f):
        head=V(a["bp"]["Head"][f-1])+V((.074,-.106,.094))
        if f<42:
            u=(f-1.)/41.
            eye=focus((2.334,-3.174,.937),(.81,-4.694,1.113),u)
            target=focus((1.39,-.52,1.251),(.074,.037,1.394),u*u)
            return eye,target,38.-u*7.,-.61+.431*u
        if f<74:
            eye=focus((.419,-1.131,1.157),(.303,-1.036,1.201),(f-42.)/32.)
            return eye,head,57.,-.171
        if f<128:
            eye=focus((.363,-.911,.761),(.063,-1.017,1.157),(f-74.)/54.)
            target=V(value(BIGHT,f))+V((.0,-.031,-.053))
            return eye,target,47.,-1.157+.071*(f-74.),target
        eye=focus((.619,-2.397,.831),(1.047,-4.491,1.079),(f-128.)/32.)
        return eye,focus(head,(.61,-.511,1.347),(f-128.)/32.),41.,.47
    operate(scene,n,camera,5.1,.817)


def direct(s,scene,actors,n):
    W.wipe()
    a=actors["patient"]
    p=actors["extra0"]
    turn(p,n,(42,84,125),3,4)
    dress(p,"steel",False,False,-3,True)
    pea(a,(.047,.066,.084),True)
    # On a short-necked man, shorten the roll and bring its edge
    # inside the coat. The braid still stands clear at the shoulder.
    for ob in a["root"].children:
        if ob.name.startswith("Jersey top"):
            for v in ob.data.vertices:
                x,y,z=v.co
                v.co=(x*.864,y*.773-.011,1.346+(z-1.346)*.714)
    peak=next(o for o in bpy.context.scene.objects if o.name.startswith("Soft peaked cap"))
    peak.rotation_euler.x=radians(8.7)
    peak.location.z+=.011
    palm(a,"Left",[(f,w,*grab(f)[1:]) for f,w in
         ((61,.0),(71,.17),(79,.87),(83,1.),(118,1.),(126,.714),(137,.131),(159,.0))])

    gate()
    flag(n)
    chain(n)
    town(n)
    expose(scene,a,n)

ROLL={"ev_lockdown":(prepare,direct)}
