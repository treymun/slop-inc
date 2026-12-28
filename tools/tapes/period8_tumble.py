"""The roll call. A handful of packet slips among the duckboards."""
from mathutils import Euler
from period8_tools import *
from period8_weather import shower,smoke
from period8_traverse import trench,slit,S
import period8_tunic as kit
import random


def prepare(s):
    # No persistent sprayed particles on the old floor. Follow the
    # watchman and the letters he has failed to carry along this stretch.
    s["fx"].clear()
    s.update(light_scale=.784,ambient_scale=.186,collar_bone="Spine",
        path=[[1,[0,0,-.069]],[29,[0,0,-.069]],[35,[0,0,-.069]],
              [38,[0,0,-.127]],[42,[0,0,-.098]],[48,[0,0,-.061]],
              [56,[0,0,-.081]],[61,[0,0,-.104]],[64,[0,0,-.093]],
              [67,[0,0,-.019]],[69,[0,0,-.041]],[73,[0,0,-.103]],
              [78,[0,0,-.108]],[86,[0,0,-.123]],[96,[0,0,-.116]],
              [99,[0,0,-.091]],[103,[0,0,.0]],[110,[0,0,-.006]],[114,[0,0,-.022]],
              [120,[0,0,-.009]],[129,[0,0,-.032]],[171,[0,0,-.036]]])
    s["set_opts"].update(seed=377,half=1.261,depth=2.051,sky_light=57,sun=.616,sign=None,
        rain=False,shells=0,firestep=False,no_clutter=True,
        mist=dict(h=1.77,d=.093,c=(.569,.634,.654)))
    actor(s,2,"gasp",[(1,.139),(8,.14),(16,.476),(23,.884),(31,.473),(35,.671),
           (44,.319),(59,.863),(73,.521),(89,.944),(99,.441),(119,.618),
           (127,.341),(153,.422),(169,.173)],
          [(1,.631,.117),(9,.26,-.381),(16,-.716,.04),(28,-.883,.121),
           (34,-.517,.613),(49,.49,-.41),(64,.211,-.718),(72,.731,-.174),
           (86,.921,.244),(96,-.372,-.047),(107,-.691,.123),(118,-.397,.75),
           (129,.116,.238),(149,.641,.42),(169,.612,.361)],
          [5,16,23,37,46,65,89,104,128],hat=False,cut="short01",
          gripL=[(1,.891),(24,.931),(29,.738),(34,.116),(38,.053),(46,.194),(57,.461),
                 (81,.74),(103,.416),(119,.293),(141,.32),(169,.199)],
          gripR=[(1,.482),(23,.33),(37,.079),(44,.413),(86,.381),(105,.681),(125,.276),(164,.193)],
          lids=[(1,.143),(16,.219),(28,.143),(40,.346),(54,.817),(75,.256),(104,.184),
             (109,.841),(123,.114),(129,.693),(148,.583),(156,.716),(169,.941)])
    bend(s,pose("Head","y",(1,21),(12,24),(17,-12),(24,-31),(34,-17),(51,13),
          (76,22),(86,17),(107,-7),(117,-16),(124,-24),(131,-28),(153,-34),(169,-35)),
          pose("Head","x",(1,1),(14,-9),(22,-23),(28,-12),(39,9),(49,-23),(61,-9),
          (77,-24),(85,-17),(107,-2),(117,-24),(126,-31),(153,-29),(169,-26)),
          pose("Spine01","x",(1,1),(17,5),(26,3),(39,1),(83,-1),(103,.0)),
          pose("neck","x",(1,3),(28,4),(67,-1),(101,-1),(111,-11),(118,-24),(131,-22),(170,-23)),
          pose("RightArm","y",(1,3),(17,-6),(32,13),(49,.0)))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
        [1,[.391,.501,1.238],.981],[12,[.368,.49,1.206],.993],[23,[.412,.532,1.238],1.],
        [27,[.424,.526,1.17],1.],[32,[.433,.499,1.168],1.],[37,[.421,.43,1.134],.993],
        [43,[.373,.431,1.17],.959],[51,[.278,.514,.947],.916],
        [66,[.151,.397,.562],.73],[88,[-.084,.114,.569],.813],
        [101,[-.184,.062,.368],.371],[110,[-.127,.019,.274],.218],
        [121,[-.178,-.073,.281],.471],[133,[-.279,-.016,.216],.801],
        [148,[-.426,.002,.101],.981],[163,[-.433,.017,.103],.986]]),
        dict(bone="RightForeArm",keys=[
        [1,[-.309,.776,.994],.385],[12,[-.273,.722,1.01],.762],
        [24,[-.138,.689,1.042],.971],[32,[-.17,.677,1.121],.947],
        [44,[-.113,.63,1.048],.836],[58,[-.217,.393,.768],.692],
        [76,[-.261,.424,.601],.672],[93,[-.212,.313,.518],.253],
        [106,[-.082,-.079,.512],.081],[118,[.137,-.304,.387],.29],[126,[.324,-.33,.278],.657],
        [137,[.457,-.366,.135],.991],[141,[.451,-.344,.106],.998],
        [145,[.436,-.339,.133],.996],[151,[.44,-.336,.103],1.],[170,[.443,-.332,.101],1.]])]
    # Let the world-space reach shift with the corrected contact height.
    for reach in s["reach"]:
        for f,p,w in reach["keys"]:
            if f<100:
                p[2]+=value(s["path"],f)[2]
    directions(s,"An operator behind a post sees a packet of roll-call slips come loose. He drops to a low position where the bearer and a single slip remain in the frame together.",
        [(1,"coarse rain, damp air in a passage of timber"),
         (11,"rub of oilcloth and wet paper"),(22,"stifled pain"),(30,"cough"),
         (34,"packet comes unbound"),(44,"second cough, slips scatter"),
         (51,"the spine of the packet touches wood"),(64,"the last pages land"),
         (67,"knees on wood, metal catches"),(88,"airless gasp"),
         (99,"the operator scrambles sideways"),(104,"coat hits mud"),
         (113,"faint slap in a shallow puddle"),(125,"weak groan through rain"),
         (141,"soft slap of a spent palm on wet boards"),
         (148,"water falling on a wet sheet, heavy rain now muffled")],
        cuts=[99],dye="gas",wear=.971,grab=105,edge_flare=.718)


def typeon(root,body,pos,size,mat,bold=False,roll=0.):
    from pathlib import Path
    name=Path(__file__).resolve().parents[2]/"assets"/"fonts"/("OldStandard-Bold.ttf" if bold else "OldStandard-Regular.ttf")
    d=bpy.data.curves.new("Case","FONT")
    if name.exists():
        d.font=bpy.data.fonts.load(str(name),check_existing=True)
    d.body=body
    d.align_x="CENTER"
    d.align_y="CENTER"
    d.size=size
    d.extrude=.000021
    d.materials.append(mat)
    ob=bpy.data.objects.new("Set type",d)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent=root
    ob.location=pos
    ob.rotation_euler=(pi/2.,radians(roll),.0)
    return ob


def roll(front,j):
    ivory=layered("Soaked writing stock",(.271,.193,.114),(.72,.659,.511),5,.032,.847)
    lighter=layered("Guard leaf",(.231,.155,.106),(.501,.382,.267),4,.011,.821)
    card=layered("Bristol",(.176,.072,.024),(.403,.254,.097),4,.01,.74)
    ink=L.mat("India ink",(.037,.021,.009),rough=.841)
    verm=L.mat("Stamp pad",(.206,.037,.013),rough=.81)
    rect=box("Folded dispatch",(.186,.0018,.142),(.0,.0,.0),card if not j else ivory if j%2 else lighter,
             front,edge=.00064)
    box("Fold",(.184,.0014,.0036),(.0,-.001,.057),lighter,front,edge=.0003)
    typeon(front,"FIELD  RETURN",(.0,-.00114,.041),.022,ink,True)
    typeon(front,"NUMBER  PRESENT",(.0,-.00116,.024),.0089,ink)
    for h in (0,.012,.034,.056,.068):
        box("Rules",(.152,.00027,.00064),(.0,-.0011,.014-h),ink,front,edge=.0)
    for dx in (-.076,-.067,.009,.041,.076):
        box("Columns",(.00063,.00027,.068),(dx,-.0011,-.02),ink,front,edge=.0)
    for t,x in (("Unit",- .031),("Off.",.026),("Other",.058)):
        typeon(front,t,(x,-.00126,.007),.0071,ink)
    for y,co in ((-.009,"A"),(-.031,"B"),(-.049,"C")):
        typeon(front,co+"   Coy.",(-.034,-.00129,y),.0081,ink)
    typeon(front,"DEC 1919",(.041,-.00161,-.03),.0157,verm,True,-13)
    for v in (1.,-1.):
        box("Imprint",(.081,.0003,.0012),(.04-.0024*v,-.00167,-.03+.011*v),verm,front,
            rot=(0,-13,0),edge=.0001)
    flap=skin("Turned ear",[[(-.093,0,-.067),(-.093,-.001,.039),(-.093,.0,.069)],
        [(-.085,.0,-.069),(-.085,-.002,.051),(-.086,-.008,.071)]],ivory,front)
    return rect


def dispatch(a,n):
    leaves=[pivot("Roster",(.0,.0,.0)) for _ in range(6)]
    for j,page in enumerate(leaves):
        roll(page,j)
    twill=layered("Binding",(.06,.014,.009),(.263,.051,.012),8,.013,.73)
    tie=pivot("Tape",(.0,.0,.0))
    # A short band slides off the bottom of the stack in the wind.
    skin("Tape",[[(-.093,.009,z),(-.095,.0,z),(-.093,-.011,z),(.093,-.011,z),
                       (.095,.0,z),(.093,.009,z)] for z in (-.009,.009)],twill,tie,True)
    palms=[]
    for f in range(1,35):
        q=value([(1,(-33.,-9.,13.)),(12,(-41.,-18.,17.)),(23,(-7.,-17.,11.)),
           (30,(7.,4.,-22.)),(34,(4.,8.,6.))],f)
        m=Euler(tuple(map(radians,q))).to_matrix()
        centre=a["bp"]["LeftHand"][f-1]+m@V((-.168,.044,.009))
        palms.append((f,1.,tuple(-m.col[0]),tuple(m.col[2])))
        for j,ob in enumerate(leaves):
            key(ob,f,centre+m@V((.003*cos(j),.006-j*.00221,.002*sin(j))),q)
        key(tie,f,centre+m@V((.0,.0,-.031-.031*max(.0,(f-29)/5))),q)
    palms.extend([(41,.977,(-.851,-.36,-.229),(.0,-.32,.879)),
                  (51,.813,(-.879,-.176,-.411),(.09,-.26,.809)),
                  (66,.672,(-.731,.157,-.611),(.044,-.691,.643)),
                  (83,.13,(-.712,.21,-.643),(-.151,-.77,.552)),
                  (96,.0,(-.161,.33,-.819),(.213,-.82,.511)),
                  (119,.173,(.413,.71,.197),(-.67,.19,.314)),(132,.621,(.171,.931,.104),(-.867,.097,.426)),
                  (152,.947,(-.174,.967,-.081),(-.916,-.04,.381))])
    palm(a,"Left",palms)
    # The stiff back goes straight down. Lighter sheets present more
    # area and peel off independently into a downdraught. The front
    # copy is caught on a wet surface and stays there.
    for j,(ob,land) in enumerate(zip(leaves,[49,51,55,57,60,64])):
        x,y,theta=[(.311,.551,-63),(.376,.467,-29),(.312,.271,-25),
                   (.411,.152,17),(.297,-.183,31),(.151,-.813,-18)][j]
        arrival=V((x,y,.052+.00073*j))
        for f in range(35,n+1,2):
            t=min(1.,(f-34)/(land-34))
            behind=max(.0,f-land)
            u=t*(1.36-.36*t)
            d=value([(34,q),(land-6,(-66+7*sin(j*4.),-28+4*j,-25.+16*j)),
                  (land,(-89.7,.1,theta)),(land+6,(-90.,.0,theta+3))],f)
            half=.088*sin(t*pi)*sin(7*t+j)
            q1=centre.lerp(arrival,u)
            fall=t*t*(2.42-1.42*t) if j>1 else t*t
            q1.z=arrival.z+(1-fall)*(centre.z-arrival.z)+.121*sin(t*pi)*abs(cos(t*7+j))*j/6
            q1.z+=.012*abs(damp(f,land,8.,4.))
            q1.x+=half
            key(ob,f,q1,d)
            if behind>17:
                break
    for f in range(35,66):
        t=min(1.,(f-34)/14.)
        loc=centre+V((.108*t,-.042*t,-.059-.323*t*t))
        loc.z=.055+(centre.z-.117)*(1.-t*t)
        key(tie,f,loc,(4-94*t,.3*t,-21+117*t),scale=(1.-.47*t,1.-.767*t,1.+t))
    palm(a,"Right",[(1,.421,(-.163,.044,-.907),(.773,-.411,.156)),
        (27,.843,(.85,.091,.076),(-.11,-.074,.986)),
        (47,.971,(.626,-.514,-.391),(.379,-.239,.83)),
        (66,.944,(.367,-.713,-.374),(.713,.173,.691)),(84,.57,(.13,-.667,-.629),(.841,-.11,.432)),
        (97,.0,(.314,.616,-.171),(.133,-.47,.831)),(117,.0,(.947,.113,.011),(.117,.126,.918)),
        (130,.844,(.967,-.16,-.293),(-.076,-.471,.842)),(141,.971,(.87,.321,-.041),(.161,-.811,.51)),
        (159,.891,(.838,.383,-.126),(.112,-.923,.417)),(170,.893,(.839,.363,-.167),(.117,-.924,.334))])
    return leaves


def shallow(n):
    wood=S.M_timber()
    iron=layered("Lugs",(.028,.024,.016),(.114,.092,.063),7,.05,.476,.647)
    box("Bearer",(.113,.151,1.871),(-.594,.184,.913),wood,edge=.009)
    for h in (.51,.82,1.731):
        box("Joint",(.142,.174,.048),(-.594,.184,h),iron,edge=.004)
    for z in (.517,1.748):
        rod("Buttress",(-.594,.168,z),(-1.14,.44,z-.529),.047,wood)
    slit(.717,1.631,1.819,-21)
    # Catch a little water between the raised boards. A distinct ripple
    # follows the fall and runs into the edge of the path.
    wet=layered("Standing water",(.042,.031,.016),(.167,.139,.086),7,.026,.151,.494)
    bright=L.mat("Puddle edge",(.134,.139,.126),rough=.237,metal=.714)
    rng=random.Random(1923)
    for x in (-.751,.689):
        box("Wet track",(.83,3.04,.017),(x,.236,.028),wet,edge=.001)
        for j in range(37):
            r=rng.uniform(.018,.083)
            L.ball("Pebble",r,(x+rng.uniform(-.278,.291),rng.uniform(-1.32,1.709),.024),
                    S.M_timber(),1,(1.411,1.031,.48))
    for i in range(29):
        t0=rng.randint(1,n)
        x=rng.uniform(-.821,-.431)
        y=rng.uniform(-1.326,1.052)
        ring=rope("Drop",[(cos(t),sin(t),0.) for t in (i*tau/24 for i in range(25))],bright,.0121)
        for f,r in ((t0-1,.001),(t0,.016),(t0+5,.053),(t0+9,.084),(t0+10,.001)):
            key(ring,f,(x,y,.037 if f<t0+10 else .029),scale=r)
    for i in range(54):
        ob=L.ball("Splash",rng.uniform(.001,.006),(.0,.0,.0),bright,1)
        at=rng.randrange(106,113)
        p=V((rng.uniform(-.381,-.252),rng.uniform(-.63,-.462),.052))
        vel=V((rng.uniform(-1.433,.426),rng.uniform(-.971,.833),rng.uniform(.6,2.17)))
        for j in range(-1,17):
            t=j/30.
            q=p+vel*t+V((.0,.0,-4.905*t*t))
            key(ob,at+j,q,scale=(1.,1.,1.372) if q.z>.052 else .0001)


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,brace=True,collar=.636)
    jersey=layered("Shirt",(.111,.091,.062),(.342,.294,.176),6,.017,.868)
    collar=bind(a,"Spine","Collar lining",(-.003,-.021,1.38))
    rings("Rolled edge",[(.091,.093,.005),(.091,.093,.032),(.083,.084,.047),
            (.071,.077,.049),(.064,.065,.039),(.054,.052,.0)],jersey,collar,64)
    papers=dispatch(a,n)
    h,end,d=trench(s,n,377)
    shallow(n)
    shower(n,712,(-1.03,1.055,-1.16,3.371),-.561,1611)
    panel((-.781,1.516,1.921),(.13,.814,1.249),104,1.24,(.701,.783,1.))
    panel((.831,-.062,1.541),(.14,.612,1.399),47,.846,(1.,.861,.694))
    panel((-.663,-.481,.614),(-.133,-.536,.287),17,.711,(.781,.871,1.))
    panel((.313,-1.121,.561),(-.131,-.513,.161),10,1.12,(1.,.741,.563),False)
    scene.view_settings.exposure=-.424
    def witness(f):
        if f<99:
            eye=value([(1,(-.44,-.627,1.492)),(29,(-.439,-.643,1.411)),(48,(-.578,-.69,1.193)),
                     (69,(-.455,-.891,.952)),(91,(-.467,-1.23,.743)),(99,(-.487,-1.343,.641))],f)
            aim=value([(1,(.203,.748,1.271)),(23,(.167,.774,1.311)),(34,(.135,.668,1.25)),
                 (47,(.176,.524,.913)),(63,(.081,.493,.602)),(81,(-.011,.479,.531)),
                 (94,(-.119,.21,.667)),(99,(-.089,.017,.674))],f)
            at=focus((.268,.541,1.23),a["bp"]["Head"][f-1],value([(1,.011),(23,.993),(37,.631),(54,.997)],f))
            return eye,aim,41,-1.364+1.34*damp(f,67,14,11),at
        eye=value([(99,(-.442,-1.463,.561)),(113,(-.371,-1.457,.418)),(136,(-.294,-1.492,.411)),
                   (169,(-.173,-1.538,.456))],f)
        aim=value([(99,(-.124,-.244,.441)),(107,(-.117,-.336,.278)),(116,(-.091,-.511,.183)),
                 (141,(-.051,-.573,.177)),(165,(.047,-.621,.126))],f)
        at=focus(a["bp"]["Head"][f-1],(.151,-.813,.06),value([(99,.016),(141,.069),(156,.97),(170,1.)],f))
        return eye,aim,36,1.148-4.291*damp(f,107,16,8),at
    operate(scene,n,witness,4.914,.879)


ROLL={"sy_internal_haem":(prepare,direct)}

