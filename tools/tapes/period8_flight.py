"""Loft no. 4, April. The convoy pigeon leaves with a brass leg capsule.
An attack of coughing runs down the line faster than the escaping birds.
"""
from period8_tools import *
from period8_rockdove import bird
from period8_traverse import dust,S
from period8_tumble import typeon
import period8_tunic as kit
import random


def prepare(s):
    s.pop("props")
    s["set_opts"].update(door_leaf=False,basket=None,fill=27.,door_emit=.2,sun_e=174,door_e=73,
             lantern=(-1.471,.691,2.31),lantern_e=67)
    s.update(light_scale=.817,ambient_scale=.27,collar_bone="Spine")
    s["fx"]["droplets"].update(count=15,mist=0,r=.0011,speed=.97)
    actor(s,13,"gasp",[(1,.09),(9,.431),(16,.871),(27,.231),(41,.93),
          (55,.413),(62,.958),(89,.327),(101,.648),(112,.859),(125,.391),(137,.341),(150,.176)],
          [(1,.667,-.613),(11,-.713,.347),(19,.067,-.183),(28,.941,-.671),
           (36,.677,-.331),(48,.217,-.563),(57,.781,.514),(71,.817,.39),
           (83,.911,.141),(97,-.571,-.913),(104,.61,-.379),(115,.313,-.589),
           (126,.817,.613),(146,.63,.597)],[8,17,39,61,67,94,117,128],
          hat=False,cut="short01",tight_collar=False,gripL=[(1,.641),(14,.239),(22,.73),(34,.211),
             (49,.613),(58,.927),(69,.181),(84,.297),(96,.611),(106,.727),
             (118,.394),(143,.117)],
          gripR=[(1,.621),(14,.83),(34,.881),(57,.937),(78,.447),
             (103,.801),(112,.961),(135,.817),(149,.441)],
          lids=[(1,.149),(14,.393),(19,.681),(27,.19),(42,.745),(59,.731),
              (74,.19),(108,.616),(119,.479),(137,.143)])
    bend(s,pose("Head","y",(1,33),(11,7),(19,-14),(30,21),(42,-4),(51,19),
          (61,28),(75,31),(88,39),(111,22),(121,26),(146,51)),
         pose("Head","x",(1,9),(13,6),(24,-9),(47,-11),(56,-24),(67,-8),
          (72,5),(77,12),(81,1),(88,-19),(101,-34),(112,-26),(126,-31),(138,-39),(149,-46)),
         pose("Spine","y",(1,3),(15,-14),(39,6),(57,11),(89,17),(114,-4),(138,21),(150,13)),
         pose("Spine01","x",(1,2),(21,7),(43,6),(68,1),(118,3),(142,-8)))
    near=dict(mouth=True,off=(-.085,.031,.017))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
        [1,[-.436,.117,.927],.743],[7,[-.437,.078,1.027],.621],
        [16,near,.978],[22,near,.964],[33,near,.894],[43,near,.973],
        [59,near,.967],[68,near,.981],[78,[-.467,.029,1.31],.857],
        [88,[-.413,.056,1.079],.861],[102,near,.934],[114,near,.967],
        [123,near,.919],[134,[-.571,-.034,1.23],.926],[149,[-.481,-.081,1.106],.821]]),
        dict(bone="RightForeArm",keys=[[1,[-1.127,.108,1.076],.996],
          [36,[-1.127,.108,1.076],.998],[79,[-1.127,.108,1.076],.997],
          [112,[-1.127,.108,1.076],.998],[150,[-1.119,.108,1.076],.993]])]
    directions(s,"An orderly doubles over beside an open carrier. The pigeon on its lid wears a message on one leg. The convoy takes off by fits and starts. A last bird waits on the threshold.",
       [(1,"pigeons murmuring, tiny dragging toes, loose latch"),(14,"first cough"),
        (29,"small rattle against wood"),(40,"second cough"),(43,"wings from a carrier"),
        (54,"answering wings"),(61,"short cough under the rush"),(71,"birds hit the straw"),
        (83,"flutter close to camera"),(95,"wicker creak"),(106,"whistling wing past door"),
        (113,"a weaker cough"),(124,"quiet scrape of a claw"),
        (131,"lone low coo, four beats then open air"),(145,"distant air, no more cough")],
        cuts=[47,88,119],dye="amber",wear=.824,edge_flare=.37)


def cage():
    wood=S.M_timber()
    paper=layered("Stencil",(.371,.227,.096),(.674,.553,.392),4,.032,.912)
    tar=L.mat("Ink",(.036,.021,.004),rough=.933)
    brass=layered("Basket clips",(.073,.041,.019),(.364,.24,.124),7,.034,.243,.713)
    # The keeper holds the lintel over a small row of release boxes.
    box("Hutch",(.841,.459,.943),(-1.519,.031,.487),wood,edge=.013)
    box("Hutch rail",(.937,.059,.051),(-1.503,.013,1.009),wood,edge=.011)
    box("Ends",(.103,.466,.041),(-1.179,.027,.971),wood,edge=.008)
    for z in (.317,.609,.892):
        for x in (-1.78,-1.493,-1.236):
            box("Catch",(.064,.04,.063),(x,-.211,z),brass,edge=.004)
    crate=pivot("Carrying case",(.223,-.287,.0),11.)
    for i in range(5):
        box("Packing wood",(.681,.431,.083),(.0,.0,.041+.086*i),wood,crate,edge=.004)
    for d in (-1.,1.):
        box("Skid",(.051,.04,.439),(.286*d,-.233,.217),wood,crate,edge=.004)
        for z in (.054,.381):
            prop(L.ball("Nail",.008,(.286*d,-.254,z),brass,2),crate)
    card=prop(pivot("Label",(.0,-.219,.246)),crate)
    box("Consignment",(.401,.004,.194),(.0,.0,.0),paper,card)
    typeon(card,"PIGEONS",(.0,-.003,.021),.086,tar,True)
    typeon(card,"LOFT  4    /    LIVE",(.0,-.003,-.051),.028,tar)
    reed=layered("Reed",(.097,.047,.011),(.371,.186,.067),19,.032,.784)
    cane=layered("Osier",(.101,.064,.027),(.484,.29,.103),21,.027,.812)
    core=pivot("Open wicker carrier",(.223,-.287,.0),11.)
    box("Shadow",(.549,.347,.294),(.0,.0,.58),tar,core,edge=.013)
    for side in (-1,1):
        for j,(w,d) in enumerate(((.283,.18),(.183,.278))):
            def point(x,y,z):
                return (x,side*y,z) if j==0 else (side*y,x,z)
            for x in range(-9,10):
                prop(rod("Stave",point(x*w/9.,d,.431),point(x*w/9.,d,.736),.006,cane),core)
            for k in range(17):
                prop(rope("Willow",[point(i*w/27.,d+.007*cos(k*pi+i*pi/3.),.439+k*.0174)
                       for i in range(-27,28)],reed if k%3 else cane,.0076),core)
    box("Lid",(.594,.391,.019),(.0,.0,.736),wood,core,edge=.006)
    for i in range(19):
        prop(rod("Lid cane",(-.282,-.176+.0194*i,.746),(.282,-.176+.0194*i,.746),.0081,cane),core)
    for x in (-.227,.216):
        box("Hasp",(.041,.013,.114),(x,-.197,.686),brass,core,edge=.002)
        box("Crosspiece",(.041,.383,.021),(x,.0,.741),brass,core,edge=.004)
        prop(L.ball("Rivet",.0084,(x,-.208,.663),brass,2),core)


def open_air():
    # The slot of light is a real opening in the end wall. The birds
    # pass out over a fence and rooftops, and there is room to look back
    # from outside as the flock begins to turn.
    for name in ("wall_back","doorway","bucket","loft_board"):
        ob=bpy.data.objects.get(name)
        if ob:
            ob.hide_render=True
    wood=S.M_timber()
    metal=layered("Barn iron",(.031,.023,.015),(.193,.111,.056),9,.031,.357,.51)
    pale=layered("Pine",(.127,.073,.046),(.391,.277,.133),7,.023,.711)
    clay=layered("Earth",(.047,.031,.021),(.163,.131,.077),8,.021,.91)
    brick=layered("Brick",(.121,.053,.031),(.449,.341,.279),7,.031,.724)
    slate=layered("Slate",(.077,.091,.117),(.21,.193,.186),16,.032,.67)
    white=L.mat("White paint",(.671,.623,.517),rough=.83)
    tar=L.mat("Soot",(.037,.027,.016),rough=.937)
    for side,offset,width in [(-1,-1.932,2.139),(1,1.974,2.052)]:
        box("Cladding",(width,.091,3.217),(offset,3.047,1.581),wood)
        x=.883*side+.04
        box("Jamb",(.163,.213,2.684),(x,2.983,1.336),wood,edge=.012)
    box("Head jamb",(2.19,.197,.193),(.026,3.017,2.489),wood)
    box("Weatherboard",(2.021,.086,.86),(.026,3.061,2.882),wood)
    gate=pivot("Half door",(-.818,3.141,.0),97.)
    for j in range(7):
        box("Board",(.107,.054,2.214),(.061+j*.111,.0,1.157),pale,gate,edge=.004)
    for h in (.461,1.931):
        box("Rail",(.823,.044,.089),(.416,-.041,h),wood,gate,edge=.004)
        box("Hinge",(.217,.014,.044),(.12,-.067,h),metal,gate)
    box("Brace",(.069,.044,1.573),(.417,-.041,1.193),wood,gate,rot=(0.,22.,0.),edge=.006)
    for x in (-2.17,-.367,1.967):
        box("Beam",(.153,6.041,.198),(x,.0,3.016),wood,edge=.013)
    for y in (-2.43,-.179,2.339):
        box("Girt",(6.,.147,.139),(.0,y,2.881),wood,edge=.012)
        for side in (-1,1):
            box("Strut",(.107,.106,1.189),(side*2.578,y,2.436),wood,rot=(0,-46*side,0),edge=.008)
    notice=pivot("Pigeon loft",(1.085,.586,1.619))
    box("Sign",(.637,.026,.291),(.0,.0,.0),wood,notice,edge=.008)
    typeon(notice,"PIGEON   LOFT",(.0,-.014,.039),.087,white,True)
    typeon(notice,"NO.   4",(.0,-.014,-.068),.051,white,True)
    # A spare harness hangs at the post, where the sun will catch it.
    for j in range(3):
        rope("Tackle",[(1.077+.081*cos(t)+.0016*j,.459-j*.003,1.042+.234*sin(t))
            for t in (tau*i/45 for i in range(46))],clay,.007)
    rod("Peg",(1.08,.629,1.293),(1.08,.397,1.293),.014,metal)
    # Sunlit road and a line of roofs broken by poplars.
    box("Road",(21.,10.1,.174),(.0,8.01,-.139),clay)
    box("Threshold",(1.87,.319,.046),(.0,3.097,.0),wood,edge=.007)
    for i in range(41):
        x=-5.+i*.253
        box("Paling",(.196,.064,.789+.056*sin(i*12)),(x,6.981,.351),pale,
             rot=(.0,4*cos(17*i),.0),edge=.007)
    box("Rail",(11.,.088,.086),(.0,6.912,.613),wood,edge=.008)
    for x,z in ((-3.87,2.619),(-1.18,1.681),(1.19,2.079),(3.281,2.317)):
        box("House",(2.074,1.733,z),(x,10.73,z*.467),brick)
        for d in (-1,1):
            box("Roof",(1.386,1.932,.126),(x+.564*d,10.689,z+.218),slate,
                rot=(.0,31*d,.0),edge=.013)
            box("Window",(.337,.093,.516),(x+.412*d,9.874,z-.471),tar)
        box("Flue",(.234,.216,1.114),(x+.36,10.461,z+.531),wood)
    rng=random.Random(331)
    for j in range(9):
        x,y=rng.uniform(-6.1,6.3),rng.uniform(7.69,9.33)
        top=rng.uniform(2.41,4.16)
        rod("Trunk",(x,y,.0),(x+.213,y,top),.079,wood,.011)
        for i in range(31):
            z=rng.uniform(.917,top)
            w=.41*(top-z)/top+.137
            L.ball("Poplar",rng.uniform(.071,.226),(x+rng.gauss(.13,w),y+rng.gauss(.0,w),z),clay,1,(1.,1.,2.41))
    sky=L.mat("Spring",(.68,.741,.819),rough=1.,emit=(.914,.981,1.),emit_strength=1.291)
    box("Sky",(25.,.11,19.),(.0,13.611,5.991),sky)
    S.mist((-5.07,5.38,3.711,12.44,.0,4.81),.064,(.734,.691,.633))
    panel((.571,6.717,5.317),(.0,7.831,1.193),831.,4.473,(1.,.913,.711),False)
    panel((-.37,5.831,1.789),(.0,2.679,1.013),216.,2.429,(1.,.864,.627))
    panel((-.29,2.841,2.163),(.0,.219,.913),100.,1.497,(.776,.841,1.))
    panel((-1.91,-.341,1.671),(-.611,.177,1.371),26.,1.174,(1.,.779,.476))
    panel((.174,-1.13,1.441),(.113,-.371,.937),12.,1.571,(.937,.901,.829),False)
    panel((-.463,-.743,.814),(-.113,.741,.071),11.,.731,(1.,.7,.391))
    S.mist((-1.477,1.437,-1.637,2.974,.04,2.831),.038,(.74,.679,.521))


def stable():
    wood=S.M_timber()
    leather=layered("Oiled straps",(.041,.016,.004),(.166,.079,.024),8,.019,.413)
    brass=layered("Brass",(.127,.072,.039),(.546,.319,.177),21,.03,.378,.743)
    fabric=layered("Sacking",(.101,.053,.017),(.394,.241,.119),31,.017,.914)
    cord=L.mat("Binder twine",(.219,.131,.083),rough=.929)
    roof=L.mat("Skylight",(.61,.563,.47),rough=.614,emit=(1.,.849,.641),emit_strength=1.86)
    for i in range(3):
        x=-1.817+1.656*i
        box("Crossbeam",(.131,.136,3.021),(x,-2.851,1.502),wood,edge=.009)
        for z in (.411,1.636):
            rod("Shoring",(x,-2.811,z),(x+.787,-2.811,z+.873),.054,wood)
    box("Brace",(5.997,.114,.171),(.0,-2.823,1.811),wood,edge=.011)
    for x in (-1.067,1.069):
        for i in range(4):
            for j in range(2):
                box("Pane",(.216,.031,.278),(x-.369+.25*i,-2.936,2.128+.31*j),roof,edge=.0)
        for z in (1.916,2.66):
            box("Window frame",(1.141,.153,.077),(x,-2.874,z),wood)
        panel((x,-2.697,2.251),(-.211,1.911,1.166),53.,.933,(.831,.794,.691),True,.619)
    # An iron-shod ladder and the quartermaster's carriers are seen
    # from the other end when the operator gets in the way of the birds.
    ladder=pivot("Loft ladder",(1.019,-2.128,.0))
    ladder.rotation_euler=(radians(14.),.0,radians(16.))
    for dx in (-.246,.246):
        box("Stile",(.064,.071,2.943),(dx,.0,1.481),wood,ladder,edge=.007)
    for z in range(9):
        prop(rod("Rung",(-.24,.0,.239+.306*z),(.24,.0,.239+.306*z),.024,wood),ladder)
    for i in range(7):
        x,y=(-1.73,-2.017) if i<3 else ((-.923,-2.391) if i<5 else (-1.55,-2.613))
        z=.224+.452*(i if i<3 else i-3 if i<5 else i-5)
        crate=pivot("Reserve case",(x,y,z),5*sin(i+41))
        box("Body",(.693,.491,.447),(.0,.0,.0),fabric,crate,edge=.032)
        for side in (-1.,1.):
            box("Web strap",(.037,.507,.451),(.233*side,.0,.0),leather,crate,edge=.007)
            box("Buckle",(.041,.013,.058),(.233*side,.261,.091),brass,crate)
    for i in range(9):
        rope("Hawser",[(-.129+(.147+i*.004)*cos(t),-2.748+i*.003,
             1.361+(.244+.003*i)*sin(t)) for t in (tau*k/33 for k in range(34))],cord,.006)
    # Worn floorboards. The existing flat hay texture glows in a big
    # opening, so break the floor into darker painted strips and nails.
    for i in range(30):
        x=-2.918+.199*i
        box("Tread",(.195,5.99,.034),(x,.0,-.014),wood,edge=.002)
        if -.9<x<1.2:
            for y in (-.117,1.183,2.331):
                L.ball("Nail",.006,(x+.071,y,.001),brass,2,(1.,1.,.61))
    frame=bpy.data.objects.get("trough")
    if frame:
        frame.hide_render=True

def down(n):
    rng=random.Random(514)
    vane=L.mat("Down",(.486,.452,.391),rough=.861)
    straw=layered("Chaff",(.191,.131,.031),(.581,.316,.13),9,.023,.86)
    for i in range(418):
        x,y,z=rng.uniform(-1.61,1.616),rng.uniform(-1.319,2.937),rng.uniform(.0,.008)
        w,h=rng.uniform(.06,.214),rng.uniform(.002,.006)
        if abs(x+.48)<.429:
            w*=.63
        box("Bent straw",(w,h,.0018),(x,y,z),straw,rot=(.0,rng.uniform(-7,8),rng.uniform(-97,111)),edge=.0)
    for at,x,y,z in ((37,.173,-.361,.836),(65,.412,-.116,.883),(79,-.291,.729,.0),
                   (101,.316,1.311,.0),(131,.169,1.067,.0)):
        dust(at,(x,y,z+.07),(.017,.711,.716),47,at,.236,43,9)
        for i in range(8):
            plume=pivot("Loose feather",(.0,.0,.0))
            skin("Loose feather",[[((j-1)*.0081*sin(pi*t),.041*t,.01*t*t) for j in (0,1,2)]
                 for t in (k/7. for k in range(8))],vane,plume)
            dt=rng.randint(0,8)
            base=V((x+rng.uniform(-.181,.192),y+rng.uniform(-.173,.127),z))
            drift=V((rng.uniform(-.673,.791),rng.uniform(.37,1.113),rng.uniform(.481,1.019)))
            for k in range(-1,26):
                u=(k-.071)*.081
                p=base+drift*(1.-exp(-3.1*u))+V((.173*sin(7*u+i),.0,-.396*u))
                p.z=max(.009,p.z)
                key(plume,at+dt+2*k,p,(k*37,i*61+18*k,k*23-i*21),scale=0. if k<0 else 1.)


def company(n):
    # Separate lanes through a narrow door. Horizontal turns bank and
    # the last wing is visible against pale sky beyond the entry.
    lead=bird(n,(.079,-.354,.755),-119,0,13,43,[
          (5,(-.028,-.237,.983,-145.,-11.,-7.)),
          (14,(-.119,.653,1.318,-175.,-21.,-11.)),
          (24,(-.123,1.872,1.436,-183.,-7.,1.)),
          (33,(-.171,3.14,1.616,-177.,-2.,7.)),
          (47,(.117,5.78,1.891,-211.,-13.,22.)),
          (66,(3.514,8.993,2.711,-239.,-18.,14.))],1.097,True,
          [(1,(7.,7.,58.)),(7,(13.,7.,47.)),(13,(-17.,7.,39.)),
           (18,(-11.,-13.,49.)),(26,(17.,6.,31.)),(31,(3.,4.,-17.)),(41,(-9.,9.,-39.))],True)
    bird(n,(-1.633,.131,.961),91,2,21,54,[
          (6,(-1.471,.474,1.376,147.,-32.,-1.)),(16,(-.954,1.331,1.713,144.,-9.,-18.)),
          (24,(-.408,2.337,1.622,158.,-3.,-7.)),(32,(-.22,3.671,1.529,192.,1.,19.)),
          (47,(-2.171,6.447,2.107,235.,-16.,31.)),(62,(-5.76,7.331,3.861,258.,-19.,17.))])
    bird(n,(.396,-.221,.755),-201,1,32,65,[
          (8,(.523,.446,.978,-178.,-21.,9.)),(16,(.211,1.527,1.384,-157.,-17.,-4.)),
          (25,(.101,2.941,1.421,-183.,6.,-9.)),(38,(.313,5.134,2.457,-217.,-24.,26.)),
          (56,(3.241,8.886,4.141,-218.,-21.,21.))],.883,True,rich=True)
    bird(n,(-.349,.767,.0),143,3,46,71,[
          (9,(-.168,1.247,.592,177.,-27.,5.)),(21,(-.067,2.376,1.02,171.,-3.,-11.)),
          (33,(-.219,3.979,1.041,199.,-6.,13.)),(54,(-1.351,6.972,2.12,211.,-17.,24.))],.971)
    bird(n,(.451,1.217,.0),223,0,97,78,[
          (7,(.334,1.491,.62,194.,-21.,9.)),(16,(.301,2.174,1.331,177.,-31.,-4.)),
          (24,(.317,3.244,1.897,165.,-16.,-9.)),(49,(1.113,7.114,3.496,144.,-22.,-31.))],1.069)
    bird(n,(1.346,2.699,1.35),-54,1,42,89,[
          (6,(1.184,2.343,1.413,-64.,4.,15.)),(15,(.557,2.174,1.703,-131.,-11.,37.)),
          (23,(.031,2.713,1.73,-156.,-1.,17.)),(41,(-.497,5.439,1.63,-183.,-9.,-3.)),
          (62,(.017,9.191,2.671,-195.,-13.,13.))],.924)
    bird(n,(-.741,1.091,.0),98,0,41,97,[
          (11,(-.423,1.779,.792,148.,-28.,11.)),(21,(-.269,2.883,1.416,179.,-18.,23.)),
          (36,(-1.08,5.941,2.036,208.,-9.,12.)),(59,(-2.676,10.14,3.928,201.,-11.,11.))],.986)
    bird(n,(.217,.861,.0),137,2,71,106,[
          (9,(.386,1.74,.411,181.,-24.,17.)),(16,(.201,2.748,1.146,193.,-18.,4.)),
          (33,(.413,5.426,1.862,152.,-7.,26.)),(53,(2.463,9.099,3.387,151.,-21.,9.))],1.117)
    last=bird(n,(-.29,1.737,.0),112,0,182,131,[
          (5,(-.151,1.883,.296,146.,-24.,17.)),(12,(.014,2.411,.664,159.,-18.,-6.)),
          (20,(.191,3.361,1.184,179.,-14.,7.)),(42,(-.167,7.641,1.42,197.,-12.,21.))],
          1.073,True,[(1,(9.,1.,37.)),(79,(19.,4.,19.)),(102,(11.,2.,-61.)),
              (112,(9.,-3.,-63.)),(121,(11.,7.,-53.)),(126,(-23.,-11.,28.)),(131,(-19.,4.,43.))],True)
    for j,(x,y,z,yaw) in enumerate([(-2.451,.63,1.13,77),(-2.433,.31,.483,119),
            (-2.553,-.927,1.127,89),(-2.398,1.972,1.119,71),
            (1.633,2.763,1.651,-7),(2.393,2.716,1.35,-19),(2.017,2.731,1.949,-8)]):
        bird(n,(x,y,z),yaw,j,46+j*3,size=.839+.071*sin(j))
    return lead,last


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,brace=True,collar=.171)
    from period8_runner import inner
    inner(a,False,-.033)
    palm(a,"Right",[(1,1.,(.0,-1.,.0),(1.,.0,.0)),(150,1.,(.0,-1.,.0),(1.,.0,.0))])
    palm(a,"Left",[(1,.417,(-.371,-.211,-.879),(.916,-.114,.251)),
        (12,.894,(-.944,-.027,.089),(.091,.31,.881)),
        (24,.932,(-.819,.116,.246),(.313,.12,.841)),(36,.971,(-.817,-.311,.292),(.338,.139,.879)),
        (53,.944,(-.741,-.432,.343),(.141,.529,.799)),(68,.917,(-.799,-.39,.216),(.18,.523,.797)),
        (80,.514,(.511,-.171,-.893),(.722,.316,.414)),(91,.312,(.541,-.513,-.623),(.68,.21,.414)),
        (104,.892,(-.748,-.32,.163),(.072,.361,.713)),(127,.817,(-.721,-.443,.241),(.166,.217,.643)),
        (147,.339,(.411,-.073,-.731),(.612,.119,.397))])
    cage()
    open_air()
    stable()
    ground_contact([(-.562,.296,.002,.26,.434,23),(-.993,.327,.002,.26,.438,-18),
                    (-.793,.271,.001,.951,.563,-11)],.733)
    down(n)
    lead,last=company(n)
    scene.view_settings.exposure=-.391
    def track(f):
        if f<47:
            eye=value([(1,(.509,-1.069,.869)),(19,(.413,-1.267,.983)),
                    (34,(.413,-1.659,1.011)),(46,(.491,-1.806,1.216))],f)
            aim=value([(1,(.082,-.289,.891)),(14,(.035,-.227,.923)),
              (27,(-.243,-.112,1.129)),(37,(-.284,-.111,1.177)),(46,(-.251,-.157,1.183))],f)
            at=focus(lead[f],a["bp"]["Head"][f-1],value([(1,.01),(17,.013),(28,.893),(39,.971),(46,.261)],f))
            return eye,aim,value([(1,53),(24,46),(46,42)],f),.816,at
        if f<88:
            eye=value([(47,(.846,-1.307,1.163)),(65,(.691,-1.197,1.193)),
                       (86,(.581,-1.193,1.412))],f)
            aim=value([(47,(-.319,.087,1.207)),(58,(-.333,.287,1.397)),
               (69,(-.273,.397,1.276)),(87,(-.133,.746,1.179))],f)
            at=focus(a["bp"]["Head"][f-1],(.141,.577,1.197),value([(47,.531),(62,.071),(73,.963)],f))
            return eye,aim,38,-.917+2.35*damp(f,68,12,9),at
        if f<119:
            eye=value([(88,(-.611,3.764,1.318)),(102,(-.517,3.709,1.052)),
                      (118,(-.416,3.787,.861))],f)
            aim=value([(88,(.061,1.403,1.354)),(103,(.19,1.743,1.187)),
                       (118,(.144,1.931,.886))],f)
            return eye,aim,30,-1.13,aim
        eye=value([(119,(-.631,.891,.231)),(130,(-.597,.901,.294)),
                  (140,(-.618,.846,.474)),(150,(-.719,.783,.641))],f)
        aim=last[f]+V((.031,.0,.018))
        return eye,aim,value([(119,52),(128,51),(137,43),(150,41)],f),.714,aim
    operate(scene,n,track,6.641,.631)


ROLL={"tx_barn":(prepare,direct)}

