"""May rain at the field kitchen. Counter, enamel and steam."""
from mathutils import Euler
import random
from period8_tools import *
from period8_traverse import trench,slit,conduit,S
from period8_weather import shower,smoke
from period8_enamel import enamel
import period8_tunic as kit


def prepare(s):
    s["fx"].pop("vomit")
    s.update(light_scale=.86,ambient_scale=.236,collar_bone="Spine")
    s["set_opts"].update(seed=344,half=1.429,depth=1.917,sky_light=87,sun=.573,sign=None,
        no_clutter=True,firestep=False,shells=0,rain=False,
        mist=dict(h=1.86,d=.047,c=(.751,.708,.669)))
    actor(s,12,"gasp",[(1,.079),(11,.123),(22,.053),(32,.74),(37,.96),(44,.561),(51,.824),
           (64,.873),(71,.37),(89,.18),(114,.576),(127,.281),(145,.183)],
          [(1,.231,.391),(13,-.77,.129),(22,-.63,.119),(30,.233,-.481),(37,.41,.283),(55,-.071,-.811),
           (75,-.141,-.833),(83,-.281,-.474),(111,.43,-.873),(127,.067,.046),(140,.781,.097)],
          [14,32,85,93,112,142],cut="short04",hat=False,
          lids=[(1,.143),(24,.493),(33,.082),(49,.21),(57,.91),(69,.763),(79,.01),(132,.23)],
          gripR=[(1,.523),(20,.47),(35,.027),(49,.038),(59,.006),(76,.011),(87,.076),(110,.048),(142,.026)],
          gripL=[(1,.892),(26,.871),(41,.913),(71,.957),(94,.89),(127,.897),(149,.807)])
    bend(s,pose("Head","x",(1,11),(18,17),(23,15),(34,-9),(41,4),(56,1),(69,-7),
          (76,-7),(87,7),(103,-4),(119,-9),(138,-21),(149,-9)),
          pose("Head","y",(1,13),(14,-19),(26,-7),(32,2),(46,11),(59,8),(78,13),(107,-7),(145,31)),
          pose("Spine01","x",(1,1),(31,-3),(48,2),(56,3),(78,5),(122,6),(143,-1)))
    s['reach']=[dict(bone="LeftForeArm",keys=[
        [1,[.342,.657,.958],1.],[12,[.324,.669,.947],1.],[23,[.338,.678,.949],1.],
        [30,[.367,.692,1.081],1.],[39,[.348,.673,1.159],1.],
        [49,[.351,.697,1.067],1.],[56,[.353,.703,1.021],1.],
        [65,[.341,.713,1.017],1.],[72,[.374,.715,1.041],1.],
        [86,[.432,.743,.976],1.],[94,[.469,.806,.906],1.],
        [106,[.441,.788,.941],1.],[127,[.458,.782,.93],1.],[150,[.473,.799,.941],1.]]),
        dict(bone="RightForeArm",keys=[
        [1,[-.181,.829,.945],.134],[21,[-.191,.82,.917],.222],[34,[-.296,.763,1.137],.936],
        [41,[-.291,.721,1.091],.987],[48,[-.321,.757,1.027],1.],
        [55,[-.315,.793,1.027],1.],[74,[-.322,.807,1.023],1.],
        [92,[-.328,.823,1.018],1.],[109,[-.287,.829,1.027],1.],
        [126,[-.289,.824,1.024],1.],[149,[-.291,.818,1.026],1.]])]
    directions(s,"A ration camera looks over the ledge as steam clears from a cook's face. It shies from the heave, coming to rest on the tinwork.",
        [(1,"rain on a patched roof, hiss of the pot"),(7,"cramp"),(18,"spoons touch the brim"),
         (29,"quick intake"),(34,"abrupt gag and lift of the side handle"),(44,"breath sucked in"),
         (48,"hand smacks the timber ledge"),(51,"choked heave into the pot"),
         (62,"small wet splash against the inner wall"),(75,"steam and hollow breath"),
         (92,"tin catches the ledge"),(96,"crockery rattles once"),(107,"rain and laboured breathing"),
         (130,"a distant shout beyond the cover"),(142,"one final swallow")],
        dye="amber",wear=1.094,edge_flare=.43,grab=50)


def pan(n,a):
    """A soldered handle takes the load. Wind it down from the thumb and
    rotate the pot about the grip itself, not the middle of its base."""
    metal=layered("Kitchen aluminium",(.112,.102,.082),(.374,.331,.276),6,.013,.297,.64)
    lining=L.mat("Pale enamel",(.508,.461,.376),rough=.367,metal=.147)
    burnt=layered("Heat marks",(.037,.026,.011),(.19,.104,.046),7,.04,.514,.473)
    iron=L.mat("Iron handle",(.047,.039,.031),rough=.517,metal=.847)
    dish=pivot("Dutch pan",(0,0,0))
    rings("Drip pan",[(.0,.0,-.089),(.074,.074,-.089),(.112,.112,-.087),
        (.135,.135,-.078),(.154,.154,-.058),(.164,.164,-.022),(.173,.173,.047),(.179,.179,.054)],metal,dish,66)
    rings("Lined",[(.17,.17,.054),(.168,.168,.037),(.161,.161,-.016),(.151,.151,-.054),
        (.132,.132,-.071),(.093,.093,-.083),(.0,.0,-.083)],lining,dish,66)
    rings("Burn mark",[(.096,.096,-.09),(.123,.123,-.084),(.143,.143,-.073),(.154,.154,-.061)],burnt,dish,66)
    for r,h in ((.169,.041),(.163,-.011),(.163,-.017)):
        prop(rope("Spun",[(r*cos(t),r*sin(t),h) for t in (i*tau/48 for i in range(49))],metal,.0031),dish)
    prop(rope("Rolled lip",[(.175*cos(t),.175*sin(t),.054) for t in (i*tau/64 for i in range(65))],
              iron,.006),dish)
    prop(rope("Lug",[(.166,0.,-.022),(.192,0.,-.042),(.211,0.,-.046),(.22,0.,-.028),
          (.22,0.,.038),(.213,0.,.057),(.184,0.,.061),(.171,0.,.046)],iron,.009),dish)
    for z in (-.017,.036):
        prop(L.cyl("Solder",.012,.011,(.171,0,z),metal,18,(0,90,0)),dish)
    prop(rope("Loop",[(.219,0.,-.038),(.221,0.,.044)],burnt,.015),dish)
    palms=[]
    lands=[]
    for f in range(1,n+1):
        q=value([(1,(4.,-9.,-9.)),(21,(7.,-10.,-5.)),(31,(6.,-3.,-4.)),(44,(1.,3.,-2.)),
              (59,(0.,-2.,1.)),(71,(3.,4.,4.)),(78,(4.,11.,9.)),(91,(2.,13.,9.)),
              (95,(-1.,3.,6.)),(107,(2.,8.,6.)),(125,(3.,6.,8.)),(150,(5.,10.,10.))],f)
        shake=4.671*damp(f,92,9,12)
        angles=(q[0]+sin(.337*f),q[1]+shake,q[2]+1.71*sin(.146*f))
        m=Euler(tuple(map(radians,angles))).to_matrix()
        palms.append((f,1.,tuple(m@V((0,-1,0))),tuple(m@V((0,0,1)))))
        centre=a["bp"]["LeftHand"][f-1]+m@V((-.263,-.095,-.004))
        lands.append(centre)
        key(dish,f,centre,angles)
    palm(a,"Left",palms)
    palm(a,"Right",[(1,0.,(-.91,.03,-.247),(.071,.871,.216)),(27,.55,(-.71,-.409,.196),(.02,-.94,.351)),
          (39,.961,(-.958,-.17,.143),(.133,-.924,.357)),(48,1.,(-.971,.034,-.064),(.031,-.981,.163)),
          (86,1.,(-.972,-.013,-.079),(.113,-.982,.217)),(105,1.,(-.969,-.071,-.065),(.063,-.992,.191)),
          (149,1.,(-.958,-.166,-.057),(.016,-.993,.231))])
    return lands


def spill(a,lands):
    """Small gravity-driven parting stream, quickly lost behind the edge.
    No decal or pooled mess on the boards outside the pan."""
    rng=random.Random(271)
    colour=layered("Weak tea",(.066,.051,.011),(.149,.137,.047),8,.031,.29)
    poses=T.mouth_points(a["bp"])
    for j in range(51):
        f0=rng.randint(49,62)
        size=rng.uniform(.002,.0067)
        point,fw,up=poses[f0-1]
        p=point+fw*.061-up*.014+V((rng.uniform(-.007,.007),.0,.0))
        h=max(.016,p.z-lands[f0+2].z+.034)
        t0=((.574**2+19.62*h)**.5-.574)/9.81
        end=lands[f0+round(t0*30.)-1]+V((rng.uniform(-.047,.037),rng.uniform(-.016,.059),-.034))
        g=V((.0,.0,-9.81))
        speed=(end-p)/t0-g*t0*.5
        drop=L.ball("Brief spill",size,p,colour,2)
        for i in range(-1,11):
            t=i/30.
            v=speed+t*g
            key(drop,f0+i,p+t*speed+.5*g*t*t,scale=(1.,1.,min(5.1,1+.962*v.length)) if 0<=i<t0*30. else .0)
            drop.rotation_euler=v.to_track_quat("Z","Y").to_euler()
            drop.keyframe_insert("rotation_euler",frame=f0+i)


def counter(n,lands):
    wood=S.M_timber()
    bronze=layered("Charred tin",(.023,.021,.019),(.119,.097,.069),8,.013,.518,.743)
    iron=layered("Black stay",(.033,.024,.014),(.086,.066,.027),6,.012,.686,.374)
    # Narrow serving hatch. The patron's grip is on the near edge.
    for x in (-.891,-.734,-.577,-.42):
        box("Oil-stained board",(.15,1.392,.061),(x,.967,.937),wood,edge=.004)
        for j in (-1,1):
            prop(L.cyl("Nail",.008,.004,(x,.871+.391*j,.968),iron,8))
    for x in (-.86,-.411):
        for y in (.356,1.476):
            box("Leg",(.083,.12,.936),(x,y,.468),wood,edge=.008)
    for j in range(3):
        cup=enamel()
        for f in range(1,n+1,3):
            ring=damp(f,49,j+12.,13.)+damp(f,92,j+9.,11.)
            key(cup,f,(-.581-.118*(j%2),.427+.163*j,1.019+.008*abs(ring)),
                (3*ring,-6*ring,-37.-j*44))
    p=pivot("Tea copper",(-.656,1.314,.971))
    rings("Copper",[(.041,.041,.0),(.147,.147,.001),(.165,.165,.029),(.188,.188,.281),(.189,.189,.367),
            (.177,.177,.381),(.171,.171,.366),(.161,.161,.117)],bronze,p)
    for z in (.072,.361):
        prop(rope("Embossed",[(.188*cos(t),.188*sin(t),z) for t in (i*tau/46 for i in range(47))],iron,.006),p)
    prop(L.cyl("Tea lid",.197,.018,(0.,0.,.381),bronze,32),p)
    prop(rope("Bail",[(-.047,0.,.389),(-.031,.0,.422),(.029,.0,.424),(.05,.0,.389)],iron,.008),p)
    steam=(.88,.823,.774)
    for j,at in enumerate(range(1,n,19)):
        smoke("Kitchen steam",steam,(-.551,1.222,1.348),(.219,.198,.241),13,
            (.327,-.12,.316),at,64,phase=j*.73)
    # Bracket just below the pot as his weakened grip drops.
    q=lands[91]
    z=q.z-.093
    for j in range(2):
        box("Serving ledge",(.813,.127,.055),(.549,.518+j*.133,z-.026),wood)
    for x in (.267,.859):
        box("Cleat",(.064,.113,z),(x,.493,z*.5),wood)
    for i in range(2):
        for j in range(4-i):
            x=.611+.124*i
            y=.538+.019*i
            rings("Breakfast ware",[(.039,.039,.0),(.057,.057,.022),(.071,.071,.083),
                 (.068,.068,.081),(.049,.049,.023),(.022,.022,.006),(.0,.0,.006)],bronze,
                  pivot("Nested",(x,y,z+j*.042)))
    # Grease-stained tarp, tied over the back half of the cooking bay.
    canvas=layered("Cover",(.186,.163,.129),(.491,.412,.279),5,.011,.856)
    for x in (-1.091,.887):
        box("Tent pole",(.076,.083,2.367),(x,1.72,1.18),wood)
    for j in range(3):
        box("Joint",(1.864,.074,.071),(-.137,1.867+j*.614,2.203+j*.113),wood)
    def sheet(u,v):
        return (-1.143+2.187*u,1.627+1.926*v,2.256+.341*v-.107*sin(u*pi)+.023*sin(27*u+4*v))
    skin("Awnings",[[sheet(i/43,j/13) for i in range(44)] for j in range(14)],canvas)
    skin("Turnback",[[V(sheet(i/43,0))+V((.0,.004*sin(i*.765),-.16*j-.017*sin(i)))
                    for i in range(44)] for j in range(2)],canvas)
    for d in (-1,1):
        box("Shelf rail",(.124,.073,2.291),(.88*d,2.337,1.146),wood)
        for j in range(4):
            box("Shelf",(.286,.369,.019),(.827*d,2.131,1.41-j*.263),wood)


def direct(s,scene,actors,n):
    a=actors["patient"]
    for ob in scene.objects:
        if ob.name=="sky":
            ob.scale.x*=2.71
            ob.scale.y*=3.17
        if ob.name=="sky_top":
            ob.hide_render=True
    kit.dress(a,False,False,brace=True,collar=.73)
    lands=pan(n,a)
    spill(a,lands)
    h,end,depth=trench(s,n,344)
    counter(n,lands)
    shower(n,981,(-1.14,1.068,-.429,1.55),-.431,619)
    panel((-1.021,.873,1.883),(-.033,.844,1.462),49,.81,(.934,.612,.336))
    panel((.283,1.918,1.974),(-.107,.617,1.271),84,1.316,(.771,.839,1.))
    panel((.632,-.291,1.673),(-.057,.716,1.427),19,1.132,(1.,.79,.627))
    scene.view_settings.exposure=-.413
    def hatch(f):
        at=lands[f-1]
        eye=value([(1,(.689,-.547,1.217)),(34,(.697,-.476,1.366)),
                     (53,(.721,-.372,1.354)),(88,(.864,-.413,1.257)),
                     (108,(.937,-.449,1.067)),(150,(.966,-.649,1.183))],f)
        aim=value([(1,(-.21,.846,1.278)),(19,(-.036,.83,1.299)),
                   (35,(.094,.823,1.37)),(47,(.097,.769,1.311)),(64,(.092,.733,1.169)),
                   (78,(.12,.777,1.171)),(93,(.191,.675,.913)),(108,(.174,.69,.99)),
                   (124,(.108,.785,1.176)),(143,(.097,.896,1.391)),(150,(.093,.828,1.363))],f)
        look=focus(at,a['bp']['Head'][f-1],value([(1,.16),(18,.997),(42,.984),(62,.581),(72,.085),
                   (97,.014),(117,.43),(133,.981)],f))
        return eye,aim,43,.461+2.37*damp(f,44,13,11)-3.024*damp(f,93,18,9),look
    operate(scene,n,hatch,4.28,.751)


ROLL={"sy_vomiting":(prepare,direct)}

