"""July. A woman in black lowers a paper flag, seen by a man in the first rank."""
import copy
import random
from period8_tools import *
from period8_manifest import vista,uv
from period8_serge import walking,patron
from period8_street import traffic
import period8_tunic as kit
import tape_sets_hist_1919 as decor

Z=V((0.,0.,1.))


def prepare(s):
    o=s["set_opts"]
    for k in ("crowd","clones","hats_fly"):
        o.pop(k,None)
    o.update(y0=-4,y1=41,end_h=7.84,street_seed=176,
        sun=4.416,sun_rot=[54,-11,-39],sun_soft=5.71,sky_e=1.64,
        ambient=.421,fill=613,mist=dict(h=11.,d=.013,c=(.708,.714,.843)),
        banners=[["h19_banner_peace.png",22.2,7.186,8.81,1.26]],
        bunting=[[[-7.,7.681,8.711],[7.,7.681,8.711],1.319],
                 [[-7.,17.32,9.28],[7.,17.32,9.28],1.061],
                 [[-7.,30.,9.63],[7.,30.,9.63],1.37]],
        lamps=[13.4,19.8,27.9])
    s.update(ambient_scale=.827,light_scale=.88,outfit={})
    # An entire file behind them keeps exactly the prescribed interval.
    # Our first three on the curb break it, ever so slightly.
    ex=s.pop("extras")
    s.pop("reach",None)
    companions=[]
    for i in range(2):
        q={k:copy.deepcopy(s[k]) for k in ("char","glb","clips","pos","yaw","path","path_linear","outfit")}
        q["pos"]=[-1.998+i*.87,12.064+i*.083,.004]
        q["clips"][0]["from"]=1.57+i*1.92
        actor(q,8+i,"still",[(1,.163),(90,.387),(128,.199)],
               [(1,-.071,.054),(73,-.183,.023),(102,-.277,-.1),(124,-.406,.09),(148,.01,-.011)],
               [41+i*17,99+i*13,148+i*3],hat=True,hair=False,
               gripL=[(1,.812),(144,.86)],gripR=[(1,.617),(144,.711)],lod="support")
        bend(q,pose("Head","y",(1,4-i*8),(47,2),(91,-4),(109,-11+i*6),(144,-11),(161,-2)))
        q["reach"]=[dict(bone="LeftForeArm",keys=[[1,dict(bone="Spine02",off=[.216,-.217,.122]),1.],
              [91,dict(bone="Spine02",off=[.217,-.209,.149]),1.],
              [165,dict(bone="Spine02",off=[.226,-.234,.123]),1.]])]
        companions.append(q)
    s["pos"]=[-2.929,12.,.003]
    actor(s,6,"weak",[(1,.091),(47,.108),(71,.291),(83,.332),(95,.243),(105,.463),(118,.441),(159,.114)],
          [(1,.064,.116),(57,-.01,.02),(61,-.427,.101),(74,-.631,.018),
           (83,-.791,.063),(99,-.651,.071),(116,-.741,.011),(141,-.367,-.174),(157,.021,.15)],
          [26,63,89,112,146],hat=True,hair=False,
          gripL=[(1,.384),(94,.701),(134,.223)],gripR=[(1,.411),(52,.59),(74,.183),(90,.103),(126,.096),(150,.421)])
    bend(s,pose("Head","y",(1,0),(54,5),(67,-6),(79,-22),(95,-34),(111,-49),(131,-41),(147,-15),(160,0)),
         pose("Head","x",(1,-6),(54,-9),(72,-7),(90,3),(101,-6),(123,4),(142,11),(155,1)),
         pose("Spine01","y",(1,0),(72,-1),(91,-5),(119,-11),(145,-4),(161,0)))
    def aim(f,x,y,z,wt=1.):
        return [f,dict(bone="Spine02",off=[x,y,z+.194]),wt]
    s["reach"]=[dict(bone="RightForeArm",keys=[
         aim(1,-.275,-.05,-.41,0.),aim(57,-.272,-.079,-.309,.0),aim(72,-.233,-.213,-.17,.732),
         aim(80,-.168,-.292,-.073),aim(87,-.092,-.281,-.009),aim(94,-.076,-.268,-.001),
         aim(113,-.071,-.272,-.003),aim(125,-.069,-.271,-.004),aim(135,-.134,-.239,-.037),
         aim(144,-.197,-.183,-.193,.761),aim(151,-.274,-.026,-.36,.007)])]
    w=ex[1]
    w.pop("reach",None)
    w.update(pos=[-4.382,6.861,.143],yaw=67)
    patron(w,.043)
    actor(w,5,"dread",[(1,.181),(68,.261),(81,.512),(107,.514),(124,.669),(138,.517),(148,.306),(165,.393)],
          [(1,.564,.013),(48,.802,.071),(71,.624,-.011),(99,.311,.073),(112,.094,.124),
           (123,-.214,.151),(133,-.637,.178),(149,-.828,.054),(161,-.14,-.324)],
          [25,57,76,113,143],hair=False,hat=True,tight_collar=True,
          gripR=[(1,.894),(74,.816),(103,.914),(142,.882),(165,.877)],gripL=[(1,.172),(110,.237),(143,.614)])
    bend(w,pose("Head","y",(1,43),(57,49),(91,39),(106,31),(122,7),(142,-19),(165,-27)),
         pose("Head","x",(1,-8),(74,-3),(96,-7),(127,-4),(144,-7),(163,14)),
         pose("Spine","y",(1,9),(77,17),(122,-3),(145,-12),(164,-4)))
    w["reach"]=[dict(bone="RightForeArm",keys=[
        [1,[-4.076,6.676,1.513],1.],[31,[-4.011,6.72,1.541],1.],[62,[-4.023,6.713,1.616],1.],
        [77,[-4.126,6.633,1.558],1.],[105,[-4.059,6.631,1.597],1.],
        [123,[-4.013,6.668,1.498],1.],[134,[-4.015,6.637,1.338],1.],
        [145,[-4.056,6.642,1.181],1.],[160,[-4.144,6.716,1.134],1.],[165,[-4.15,6.718,1.139],1.]])]
    s["extras"]=companions+[w]
    directions(s,"A balcony camera sees the whole Peace procession. On the pavement an arm with a black band goes still. The view across the road finds the woman who saw him.",
        [(1,"brass instruments clatter faintly across the square"),(21,"six ranks of boots in one cadence"),
         (34,"paper flutters against the railing"),(53,"pavement cut, a drum roll behind us"),
         (68,"staff top taps a grip"),(80,"sleeve brushes brass buttons"),(91,"hand stops two swinging medals"),
         (105,"one heavy step, then the answering step"),(115,"reverse across the road"),
         (128,"a small flag catches a gust"),(143,"a soft intake and a rustle of crepe"),
         (152,"the drum passes out of hearing"),(161,"paper stick creaks in her hand")],
         cuts=[53,115],wear=.779,dye="sepia",edge_flare=.634)


def staff(a,n,j):
    wood=layered("Parade ash",(.05,.022,.006),(.251,.111,.039),8,.009,.576,.021)
    hide=L.mat("Parade sling",(.034,.019,.014),rough=.847)
    steel=L.mat("Barrel blacking",(.089,.086,.078),rough=.283,metal=.849)
    root=pivot("Parade piece",(0,0,0))
    prop(rod("Polished ash",(0,0,-.316),(0,0,.523),.021,wood),root)
    prop(rod("Metal section",(0,0,.491),(0,0,.967),.011,steel),root)
    box("Heel",(.039,.076,.149),(0,.019,-.287),wood,root,rot=(3.,0.,0.),edge=.014)
    box("Foot plate",(.041,.089,.019),(0,.023,-.358),steel,root,edge=.006)
    for h in (-.18,.249,.496,.817,.942):
        prop(L.cyl("Band",.023 if h<.613 else .014,.026,(0,0,h),steel,16),root)
    skin("Sling",[[(.026+.079*sin(pi*u),v,.52-.681*u) for v in (-.013,.013)]
           for u in (k/18 for k in range(19))],hide,root)
    palm(a,"Left",[(1,1.,(0.,-1.,0.),(0.,0.,1.)),(n,1.,(0.,-1.,0.),(0.,0.,1.))])
    for f in range(1,n+1):
        grip=a["bp"]["LeftHand"][f-1]+V((-.043,-.095,0))
        key(root,f,grip,(-13+.519*cos(f*.251),1.63+1.61*sin(.146*f+j),5))


def medals(a,n):
    medal=layered("Die struck",(.179,.086,.029),(.638,.371,.169),9,.016,.287,.772)
    blue=L.mat("Ribbon edge",(.069,.104,.171),rough=.793)
    ribbon=L.mat("Ribbon",(.631,.381,.107),rough=.873)
    centre=bind(a,"Spine","Ribbons",(.049,-.161,1.299))
    box("Pin",(.093,.018,.006),(0,0,.001),medal,centre)
    for i in range(2):
        p=prop(pivot("Ribbon",(i*.039-.02,-.011,0.)),centre)
        box("Silk",(.036,.003,.043),(0,0,-.023),blue if i else ribbon,p)
        box("Tape",(.014,.003,.042),(0,-.002,-.023),ribbon if i else blue,p)
        prop(L.cyl("Award",.017,.004,(0,-.003,-.059),medal,32,(90,0,0)),p)
        prop(L.cyl("Stamp",.014,.004,(0,-.004,-.059),medal,32,(90,0,0)),p)
        for f in range(1,n+1,2):
            free=value([(1,1.),(85,.873),(91,.013),(123,.017),(134,.512),(148,1.)],f)
            key(p,f,angles=(free*(-7+9.21*sin(f*.41+i)),free*5.391*cos(.211*f),1.31))
    black=layered("Crepe",(.009,.007,.006),(.031,.026,.021),7,.008,.928)
    arm=a['arm']
    elbow=arm.data.bones["RightForeArm"].head_local*arm.matrix_local.to_scale().x
    cap=arm.data.bones["RightArm"].head_local*arm.matrix_local.to_scale().x
    collar=bind(a,"RightArm","Mourning band",cap.lerp(elbow,.481))
    twist=(elbow-cap).to_track_quat("Z","Y")
    turn=prop(pivot("Arm circumference",(0,0,0)),collar)
    turn.rotation_mode="QUATERNION"
    turn.rotation_quaternion=twist
    rings("Black cloth",[(.074,.078,-.05),(.077,.079,-.042),(.078,.082,.03),
            (.074,.078,.041),(.059,.067,.044)],black,turn,38)
    palm(a,"Right",[(57,0.,(.21,-.329,-.78),(0,0,1)),(77,.891,(.917,-.336,.31),(-.22,-.12,.941)),
         (88,1.,(.936,.087,.27),(-.291,-.034,.914)),(96,1.,(.958,.122,.062),(-.096,-.035,.97)),
         (112,1.,(.974,.071,.051),(-.041,-.099,.94)),(124,1.,(.971,.076,.047),(-.041,-.059,.937)),
         (131,.904,(.914,-.046,-.263),(.061,-.116,.991)),(149,0.,(.891,.061,-.437),(.264,-.271,.743))])


def halfstaff(w,n):
    """A small paper union flag comes down through the marching feet."""
    brass=L.mat("Gilt foil",(.531,.303,.097),metal=.41,rough=.332)
    ash=L.mat("Pine cane",(.344,.238,.124),rough=.792)
    black=L.mat("Black ribbon",(.019,.013,.009),rough=.631)
    cane=pivot("Staff",(0,0,0))
    prop(rod("Cane",(0,0,-.11),(0,0,.477),.011,ash),cane)
    prop(L.ball("Finial",.016,(0,0,.488),brass,2),cane)
    prop(decor.flag("At half height","h19_union_flag.png",(.007,0,.454),.349,.186,
        yaw=15.,droop=-6.,speed=.39,amp=.048,seed=714),cane)
    for d in (-1,1):
        prop(rope("Crepe tie",[(.007*d+.073*d*cos(t),.008*d,.263+.025*sin(t)-.008*cos(t*3))
                  for t in (i*tau/36 for i in range(37))],black,.005),cane)
        skin("Crepe",[[((.024+.051*u)*d+v,.016*sin(u*13),.247-u*.154) for v in (-.011,.011)]
            for u in (j/18 for j in range(19))],black,cane)
    palm(w,"Right",[(1,1.,(1.,0.,0.),(0,0,1)),(87,1.,(1.,.11,0.),(0,0,1.)),
        (137,1.,(.962,-.177,-.061),(.027,.113,1)),(165,1.,(.897,-.228,-.123),(.121,.246,.949))])
    for f in range(1,n+1):
        p=w["bp"]["RightHand"][f-1]+V((.095,.043-.018*value([(1,0.),(113,0.),(155,1.)],f),0))
        slope=value([(1,4.),(81,-3.),(128,-1.),(150,-12.),(165,-16.)],f)
        key(cane,f,p,(slope,4.71+3.6*sin(f*.282),-8.1+6.194*sin(.193*f)))


def paper(n):
    stock=L.mat("Ticker",(.721,.608,.433),rough=.897)
    pale=L.mat("Ticker pale",(.933,.918,.872),rough=.894)
    rng=random.Random(140)
    for j in range(104):
        x=rng.uniform(-5.1,2.1)
        y=rng.uniform(4.9,17.19)
        z=rng.uniform(3.12,7.183)
        start=rng.randint(-49,105)
        w=rng.uniform(.008,.025)
        strip=skin("Paper fall",[[(-w,y, .006*sin(46*y)),(w,y,.016*sin(31*y))]
                   for y in (.0,.031,.061,.076)],pale if j%3 else stock)
        for f in range(1,n+1,5):
            t=max(0.,(f-start)/30.)
            left=max(0.,z-1.72*t)
            key(strip,f,(x+.561*t+.231*sin(t*1.9+j*.12),y+.297*t+.083*cos(t*3+j),left+.032),
                (t*291+42, t*176.,63*t) if left>.026 else (0.,0.,17*j),scale=.0 if f<start else 1.)


def direct(s,scene,actors,n):
    a=actors["patient"]
    w=actors["extra2"]
    kit.dress(a,"cap",watch=True,tilt=-3,webbing=True,brace=True,collar=.39)
    medals(a,n)
    for i in (0,1):
        b=actors["extra"+str(i)]
        kit.dress(b,"steel",watch=False,tilt=-7+3*i,webbing=True,collar=.447)
        staff(b,n,i)
    walking(w,n,5,(.049,.043,.039),"wide",False,.14)
    for ob in bpy.context.scene.objects:
        if ob.name.startswith("Officer's cap"):
            ob.scale=(1.037,1.076,1.017)
            ob.location.y-=.004
        elif ob.name.startswith("Helmet balance"):
            ob.scale=(1.031,1.094,1.021)
            ob.location.y-=.003
    # Tuck the lace under the dark lapel. Let the ivory notch follow
    # it and bring the top layer out along its pressed fold.
    for ob in list(w["root"].children):
        if ob.name.startswith(("French seam","Lace")):
            for v in ob.data.vertices:
                fall=min(1.,max(.0,(1.358-v.co.z)/.027))
                v.co.x*=1.-.219*fall
                v.co.y*=1.-.234*fall
        elif ob.name.startswith("Stand"):
            ob.hide_render=True
        elif ob.name.startswith(("Notch","Lapel")):
            for v in ob.data.vertices:
                lift=max(.0,min(1.,(v.co.z-1.292)/.039))
                v.co.y-=.0031*lift
    halfstaff(w,n)
    traffic(374,4.,41.)
    vista(7.,41.,True)
    paper(n)
    panel((-4.27,4.721,3.008),(-2.95,7.854,1.512),116,2.11,(1.,.79,.674))
    panel((-2.814,6.417,2.739),(-4.11,6.81,1.431),76,.931,(1.,.83,.74))
    panel((-5.448,8.43,3.162),(-4.11,6.77,1.561),108,1.333,(.891,.927,1.))
    panel((-4.57,4.96,1.391),(-4.382,6.861,1.791),54,1.307,(.86,.86,.91))
    scene.view_settings.exposure=-.284
    def across(f):
        if f<53:
            eye=value([(1,(4.898,.446,5.632)),(52,(4.656,.913,5.312))],f)
            aim=value([(1,(-.329,16.62,4.351)),(35,(-.914,14.38,3.331)),(52,(-1.61,12.611,2.064))],f)
            return eye,aim,35,.93,14.7
        if f<115:
            eye=value([(53,(-3.684,4.812,1.14)),(83,(-3.643,4.921,1.181)),(114,(-3.824,4.913,1.196))],f)
            aim=value([(53,(-2.667,9.421,1.273)),(73,(-2.768,8.36,1.318)),
                (96,(-2.926,7.604,1.438)),(114,(-3.033,6.827,1.43))],f)
            return eye,aim,51,-1.,a["bp"]["Head"][f-1]
        eye=value([(115,(-3.338,5.814,1.356)),(149,(-3.423,5.603,1.356)),
                   (165,(-3.437,5.421,1.196))],f)
        aim=value([(115,(-4.129,6.845,1.648)),(126,(-4.301,6.854,1.576)),
              (149,(-4.214,6.837,1.537)),(165,(-4.194,6.764,1.412))],f)
        return eye,aim,39,1.537,w["bp"]["Head"][f-1]
    operate(scene,n,across,2.713,.461)

ROLL={"hi_peace_day":(prepare,direct)}

