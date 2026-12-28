"""Last Light. September 1919. The ward bearer closes his dark
lantern over the last sealed bottle in a rack. One cough carries
from the end of the hut."""
from period8_tools import *
from period8_billet import shirt,desk
from period8_tumble import typeon
import period8_ward as W
from period8_traverse import dust,S
from mathutils import Euler
import random

H=.895
Z=.571
M=V((1.061,1.197,Z))
A=V((-.134,-.247,H+.167))
LAMP=V((.291,-.228,H))
RING=LAMP+V((-.117,.011,.267))
TILT=[(1,(.0,.0,-6.)),(5,(1.1,-2.,-3.)),(6,(1.2,4.,-6.)),(8,(.0,.0,-9.)),
     (12,(.0,.0,-11.)),(33,(.0,.0,-13.)),(39,(.0,.0,-11.)),(51,(3.,-7.,-6.)),
     (61,(7.,-12.,27.)),(72,(-4.,6.,41.)),(82,(-9.,13.,49.)),
     (90,(-4.,17.,43.)),(93,(4.,21.,41.)),(98,(-4.,16.,39.)),
     (108,(4.,11.,27.)),(121,(3.,8.,23.)),(130,(.0,.0,19.)),
     (133,(.0,.0,17.)),(134,(.0,2.,16.)),(136,(.0,.0,17.))]
LIFT=[(1,tuple(A)),(5,tuple(A+V((-.004,.0,.001)))),(6,tuple(A+V((.009,-.001,.002)))),
     (10,tuple(A)),(39,tuple(A)),(45,(-.143,-.243,1.163)),(56,(-.12,-.279,1.399)),
     (63,(-.093,-.267,1.507)),(72,(-.076,-.234,1.523)),
     (89,(-.051,-.216,1.547)),(92,(-.034,-.223,1.531)),(96,(-.049,-.229,1.554)),
     (111,(-.054,-.211,1.536)),(117,(-.084,-.224,1.475)),
     (125,(-.119,-.256,1.307)),(131,(-.134,-.246,1.113)),
     (133,tuple(A)),(134,tuple(A+V((-.002,.0,.003)))),(136,tuple(A))]
SHUTTER=[(1,.0),(17,.0),(24,.016),(36,.126),(78,.119),
         (128,.127),(136,.051),(139,.0),(140,.004),(143,.0)]
D=V((.0,-.991,.061)).normalized()
T0=V((.113,.093,.987)).normalized()
GD=D*.092-D.cross(T0).normalized()*.043+V((.013,-.002,-.024))
GD0=V((-.031,-.081,-.022))


def boxaxis(f):
    x,y,_=value(TILT,f)
    phi=value([(1,-9.),(42,-8.),(54,1.),(69,19.),(82,31.),(103,28.),
                (118,13.),(131,1.),(152,-4.)],f)
    return Matrix.Rotation(radians(x),3,"X")@Matrix.Rotation(radians(y),3,"Y")@Matrix.Rotation(radians(phi),3,"Z")


def bearing(f):
    return V(value(LIFT,f))


def slider(f):
    return RING+V((.0,.0,-value(SHUTTER,f)))


def prepare(s):
    W.clear(s,917,.083)
    s.update(yaw=-11.,pos=[-.019,.143,.014])
    actor(s,5,"dread",[(1,.217),(18,.171),(38,.357),(44,.217),
          (67,.367),(82,.173),(93,.531),(97,.379),(112,.616),(124,.413),
          (148,.69),(163,.291)],[(1,-.161,-.49),(12,.393,-.563),
          (23,.433,-.513),(35,-.414,-.617),(42,.763,.017),(53,-.396,-.333),(69,-.517,.039),
          (77,-.147,.04),(94,-.119,.237),(109,.671,.09),(117,.73,-.116),(133,-.117,-.791),
          (144,.611,-.433),(157,.613,.173)],[14,41,57,92,95,113,132,152],
          hat=False,cut="short04",tight_collar=False,
          gripR=[(1,.633),(5,.667),(19,.637),(42,.691),(68,.697),
              (101,.688),(122,.673),(133,.699),(136,.341),(138,.131),(147,.063),(168,.417)],
          gripL=[(1,.46),(13,.716),(24,.79),(43,.71),(118,.791),(139,.799),
                 (144,.29),(152,.381),(167,.13)])
    bend(s,pose("Head","x",(1,16),(17,22),(37,19),(48,8),(61,-7),(79,-11),
                (93,-7),(106,-14),(117,-4),(126,13),(134,17),(143,11),(151,-6),(164,-3)),
          pose("Head","y",(1,-11),(21,14),(39,-18),(46,12),(61,-14),(77,-6),
               (96,-17),(109,4),(112,27),(119,21),(125,-13),(137,7),(159,56)),
          pose("Head","z",(1,-3),(19,6),(43,4),(67,-7),(91,9),(106,3),(139,1)),
          pose("Spine","x",(1,3),(31,7),(48,3),(83,-4),(94,3),(125,1),(139,8),(159,4)),
          pose("Spine","y",(1,-4),(29,4),(42,-1),(71,-6),(94,-2),(117,8),(131,-1),(160,21)),
          pose("Spine01","x",(1,6),(42,11),(63,3),(88,2),(126,11),(137,14),(164,6)))
    right=[[f,list(bearing(f)-boxaxis(f)@GD),1.] for f in range(1,138)]
    right.extend([[138,[-.239,-.126,1.084],1.],[140,[-.247,-.111,1.079],1.],[144,[-.257,-.039,1.072],1.],[154,[-.337,-.041,1.046],1.],
                  [169,[-.351,-.062,1.031],1.]])
    left=[[f,list(slider(f)-GD0),1.] for f in range(1,145)]
    left.extend([[151,[.219,-.019,1.173],1.],[159,[.29,.014,1.003],.897],[169,[.269,.097,.911],.7]])
    s["reach"]=[dict(bone="RightForeArm",keys=right,pole=(-1.17,.23,.917),pole_angle=-48.),
        dict(bone="LeftForeArm",keys=left,pole=(1.2,.241,.919),pole_angle=-136.)]
    c=dict(char="soldier",glb="soldier_lib0.glb",pos=list(M+V((.0,.0,.016))),yaw=90.,
           clips=[{"clip":"Cough_While_Sleeping","from":0,"to":99,"speed":.517}])
    s["extras"]=[c]
    actor(c,11,"weak",[(1,.079),(36,.671),(68,.141),(105,.166),(112,.641),
          (134,.261),(146,.937),(159,.271),(169,.617)],[(1,.17,.247),(141,.21,-.361)],
          lids=[(1,.987),(39,.861),(61,.91),(108,.961),(124,.771),(142,.193),(147,.99),
              (154,.46),(166,.344)],hat=False,cut="short04",tight_collar=False,
          gripR=[(1,.191),(106,.227),(128,.567),(142,.334),(151,.641),(158,.769),(166,.511)])
    bend(c,pose("Head","x",(1,-9),(28,2),(39,-11),(57,14),(93,-9),(111,14),(120,-4),
                          (137,3),(146,17),(151,6),(160,11),(170,7)),
         pose("Head","y",(1,-14),(31,-26),(78,-18),(107,-11),(143,-33),(152,-24),(166,-39)),
         pose("Spine","x",(1,.0),(94,.0),(112,11),(123,.0),(135,3),(146,14),(153,7),(162,3)),
         pose("Spine01","x",(1,.0),(101,.0),(111,6),(123,.0),(136,.0),(147,9),(155,1)))
    c["reach"]=[dict(bone="RightForeArm",pole=(.77,.191,.539),pole_angle=-48.,keys=[
           [1,[1.063,.939,.718],1.],[37,[.812,.969,.947],1.],
           [53,[.764,.946,.813],1.],[71,[.893,.942,.763],1.],
           [102,[.93,.939,.716],1.],[112,[.829,.914,.79],1.],
           [133,[.873,.877,.756],1.],[143,[.83,.828,.743],1.],
           [151,[.821,.851,.664],1.],[157,[.824,.853,.653],1.],[161,[.826,.854,.663],1.],[169,[.84,.857,.666],1.]]),
         dict(bone="LeftForeArm",pole=(.91,2.161,.617),pole_angle=-136.,keys=[
           [1,[1.044,1.473,.713],1.],[41,[1.056,1.451,.74],1.],
           [109,[1.061,1.46,.714],1.],[152,[1.08,1.44,.753],1.]])]
    directions(s,"He draws the shutter of the dark lantern with his spare hand. Seventeen. He puts it back and turns his head to the man in the very last cot.",
        [(1,"night hut"),(6,"heel of glass ticks against the chest"),(23,"brass lantern slide opens"),
         (36,"cough from far bunk"),(45,"friction on the rack"),(61,"bottle lifted"),
         (77,"leather apron folds"),(92,"small rattle through the fingers"),
         (112,"same cough again"),(133,"glass on wood"),(139,"lantern slide clicks shut"),
         (146,"a close cough"),(157,"tablet rattles on foot of bed")],
         cuts=[31,78,115,144],dye="amber",wear=.867,edge_flare=.61)


def grip(a,c):
    right=[(f,1.,tuple(boxaxis(f)@D),tuple(boxaxis(f)@T0)) for f in range(1,138)]
    right.extend([(144,1.,(.071,-.863,-.177),(.0,-.16,.961)),
                  (155,1.,(-.201,-.517,-.661),(.913,-.39,.0)),
                  (170,.961,(-.17,-.491,-.739),(.93,-.37,.0))])
    palm(a,"Right",right)
    palm(a,"Left",[(1,1.,(.031,-.967,.0),(.0,.0,.961)),(144,1.,(.031,-.967,.0),(.0,.0,.961)),
             (164,.91,(.08,-.71,-.614),(-.83,.0,.0))])
    palm(c,"Right",[(1,1.,(.93,-.29,-.211),(.413,.881,.091)),(74,.971,(.97,-.11,-.141),(.161,.881,.091)),
              (112,.97,(.041,-.837,-.274),(.927,.11,.09)),(152,1.,(-.171,-.841,-.441),(.947,.031,.214)),
              (170,1.,(-.171,-.841,-.441),(.947,.031,.214))])
    palm(c,"Left",[(1,1.,(.967,-.11,-.39),(.113,-.96,.0)),(170,1.,(.967,-.11,-.39),(.113,-.96,.0))])
    shirt(a,(.411,.511,.571),True)
    shirt(c,(.791,.691,.541),False,True)


def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    grip(a,c)
    apron(a)
    W.hall(s,n,917,.106,(.351,.641,.899),.039)
    patient(c,n)
    W.cot(-1.241,1.391,.527,"16",hang=False)
    W.cot(.667,2.617,.571,"18",hang=False)
    beacon(n)
    rack(n)
    night(scene,n,a,c)


ROLL={"ab_drug":(prepare,direct)}
def vessel(o,glass,lip,colour):
    # Narrow indented base and annular neck. The wax dip has left an
    # uneven skirt just clear of the bearer's forefinger.
    contour=[(.0001,-.148),(.019,-.154),(.026,-.158),(.031,-.158),
             (.034,-.156),(.034,-.149),(.033,-.147),(.032,-.144),
             (.032,-.091),(.03,-.083),(.017,-.076),(.011,-.071),
             (.0104,-.067),(.0104,.064),(.011,.067),(.012,.068),
             (.013,.069),(.013,.073),(.007,.073),(.006,.041)]
    rings("Green glass",[(x,x,z) for x,z in contour],glass,o,38,
        lambda p,t,i:(p[0],p[1]+.0004*cos(4*t+i*.31),p[2]))
    for z,r in ((-.151,.0344),(-.089,.0324),(.069,.014)):
        prop(rope("Beaded mould",[(r*cos(t),r*sin(t),z) for t in (j*tau/51 for j in range(52))],lip,.0014),o)
    for sign in (-1,1):
        prop(rod("Seam",(.032*sign,.0,-.144),(.032*sign,.0,-.091),.00091,lip),o)
    rng=random.Random(97)
    bubble=L.mat("Airseed",(.36,.549,.416),rough=.037,metal=.517)
    for j in range(61):
        z=rng.uniform(-.15,-.091)
        angle=rng.uniform(3.21,5.934)
        prop(L.ball("Seed",.000387+.000547*rng.random(),(.032*cos(angle),.032*sin(angle),z),
             bubble,2,(1.,1.,1.+rng.random()*1.13)),o)
    if colour is None:
        return
    cork=W.tint("Portugal",(.141,.079,.009),(.493,.31,.149),.021,.73)
    prop(rod("Cork",(.0,.0,.056),(.0,.0,.089),.0071,cork,.0107),o)
    def draw(p,t,i):
        d=.011*max(.0,cos(1.91*t+.31))**20
        return (p[0]+.00061*sin(7.*t),p[1],p[2]-d*max(.0,1.-i/3.))
    rings("Vermilion",[(.014,.014,.071),(.015,.015,.072),(.014,.014,.076),
        (.012,.012,.081),(.013,.013,.085),(.012,.012,.089),(.0001,.0001,.091)],colour,o,39,draw)
    twine=W.duck()
    for t in (.0,.7):
        prop(rope("Binding",[(.012*cos(q),.012*sin(q),-.062+.0007*q) for q in
               (.231*i+t for i in range(69))],twine,.0013),o)
    prop(rope("Thread",[(.001,-.011,-.061),(-.006,-.021,-.077),(-.011,-.031,-.093),
              (-.011,-.034,-.101)],twine,.0011),o)
    label=prop(pivot("Drug chest paper",(.0,-.033,-.121),-17.),o)
    box("Label",(.05,.0017,.039),(.0,.0,.0),twine,label,edge=.0006)
    for j in (-1,1):
        box("Rule",(.044,.0004,.00071),(.0,-.0009,.016*j),colour,label,edge=.0)
    typeon(label,"17",(.0,-.0013,.0),.026,W.rivet(),True)
    prop(L.cyl("Wax stamp",.008,.0025,(-.012,-.0017,.02),colour,32,(90.,.0,.0)),label)
    prop(rope("Impression",[(.006*cos(t)-.012,-.003,.02+.006*sin(t))
              for t in (j*tau/24 for j in range(25))],colour,.001),label)


def rack(n):
    oak,dark,iron,brass=W.wood(),W.brown(),W.rivet(),W.brass()
    desk(-.071,-.37,H,1.13,.419)
    shelf=pivot("Chest",(-.211,-.259,H))
    box("Rack",(.481,.191,.009),(.0,.0,.004),dark,shelf)
    for j in (-1,1):
        box("Finger",(.011,.184,.081),(.237*j,.0,.044),oak,shelf)
        box("Rack",(.484,.011,.051),(.0,.091*j,.029),oak,shelf)
        box("Edge",(.489,.011,.008),(.0,.091*j,.057),brass,shelf)
        for k in (-1,1):
            prop(rod("Lug",(.234*j,.079*k,.021),(.234*j,.098*k,.021),.0061,iron),shelf)
    for i in range(5):
        x=.03-.088*i
        if x<-.217:
            x=.132+.047*(4-i)
        box("Slot",(.006,.157,.037),(x,.0,.027),dark,shelf)
    glass=L.mat("Pale glass",(.041,.211,.176),rough=.121,metal=.371,spec=.619,alpha=.736)
    rim=L.mat("Green edge",(.034,.193,.126),rough=.069,metal=.793,spec=.941)
    colour=W.tint("Wax",(.13,.011,.006),(.597,.061,.019),.004,.27)
    darkglass=L.mat("Spent glass",(.029,.109,.087),rough=.191,metal=.391,alpha=.811)
    for x in (-.398,-.314):
        other=pivot("Empty",(x,-.271,H+.167),-19.)
        vessel(other,darkglass,rim,None)
    hold=pivot("Last",A)
    vessel(hold,glass,rim,colour)
    for f in range(1,n+1):
        key(hold,f,bearing(f),value(TILT,f))
    return hold
def beacon(n):
    """Trimmer’s lantern. Hold a brass carriage and draw one
    blackened leaf down to expose a narrow, vertically fluted lens."""
    iron,brass,dark=W.rivet(),W.brass(),W.brown()
    green=W.tint("Enamel",(.013,.021,.024),(.09,.126,.117),.013,.241,.41)
    root=pivot("Shutter lamp",LAMP)
    rings("Base",[(r,r,z) for r,z in ((.069,.0),(.079,.004),(.079,.009),
          (.074,.011),(.064,.019),(.06,.059),(.064,.064),(.067,.067),
          (.067,.073),(.061,.077))],green,root)
    for z,r in ((.009,.077),(.027,.064),(.068,.067),(.073,.067),(.289,.067),(.314,.041)):
        prop(L.cyl("Lip",r,.004,(.0,.0,z),brass,37),root)
    for y in (-.054,.054):
        box("Side",(.079,.007,.213),(.0,y,.181),green,root)
        for i in (-1,1):
            box("Post",(.009,.011,.223),(.046*i,y,.18),brass,root)
    box("Back",(.007,.117,.219),(.049,.0,.179),green,root)
    for z in (.101,.274):
        box("Hatch",(.009,.119,.051 if z<.11 else .033),(-.047,.0,z),iron,root)
    for sign in (-1.,1.):
        box("Hatch",(.007,.031,.181),(-.047,.041*sign,.191),iron,root)
    rings("Hood",[(r,r,z) for r,z in ((.081,.284),(.082,.291),
         (.074,.296),(.061,.299),(.041,.317),(.043,.324),
         (.037,.331),(.037,.344),(.014,.349),(.0,.349))],iron,root)
    for j in range(13):
        phi=tau*j/13
        box("Vent",(.003,.009,.008),(.038*cos(phi),.038*sin(phi),.337),brass,root,
                 rot=(0.,0.,phi*180/pi))
    prop(rope("Grip",[(.0,.091*cos(t),.31+.133*sin(t)) for t in
                  (pi*i/29. for i in range(30))],brass,.0047),root)
    cinder=L.mat("Smoked amber",(.516,.213,.049),rough=.193,metal=.21,
                 emit=(1.,.397,.137),emit_strength=3.147)
    box("Carriage",(.041,.061,.137),(-.021,.0,.191),cinder,root)
    for i in range(7):
        prop(L.cyl("Fluting",.004,.141,(-.042,.0071*(i-3),.191),cinder,16),root)
    flap=pivot("Blind",RING)
    box("Shutter",(.004,.071,.159),(.061,-.011,-.076),green,flap)
    for off in (-.029,.03):
        box("Turnback",(.011,.007,.154),(.059,off-.011,-.076),brass,flap)
    # A cool ebonite knob on the end of a downturned arm.
    prop(rod("Clutch",(.061,.0,-.017),(.008,.012,.0),.0026,brass),flap)
    prop(L.cyl("Hook",.011,.05,(.0,.0,.0),dark,24),flap)
    for z in (-.021,.021):
        prop(L.cyl("Flange",.012,.004,(.0,.0,z),brass,24),flap)
    for f in range(1,n+1):
        key(flap,f,slider(f))
    return root
def apron(a):
    from period8_serge import sew
    surface=W.tint("Rubbed hide",(.026,.011,.003),(.239,.103,.039),.019,.61)
    welt=W.tint("Tanned strip",(.104,.043,.013),(.369,.164,.051),.013,.567)
    weights=[("Hips",.941),("Spine02",1.047),("Spine01",1.184),("Spine",1.307),("neck",1.398)]
    boards=[(.562,.261,.197,1.197),(.571,.259,.203,1.196),(.703,.247,.197,1.19),
         (.881,.214,.196,1.156),(.946,.216,.188,1.174),(.992,.209,.181,1.061),
         (1.017,.199,.181,1.027),(1.034,.203,.184,1.017),(1.044,.204,.183,.864),
         (1.176,.231,.19,.529),(1.234,.237,.184,.521),(1.263,.247,.18,.501)]
    def cut(x,z,wide,rise,edge,seam=.0):
        p=x*edge
        d=sin(p*17+z*7)*(.003+.011*max(.0,.911-z))+.0037*cos(x*5+z*11)
        return (-.01+(wide+d)*sin(p),-.013-(rise+d+seam)*cos(p),z+.003*cos(p*5))
    sew(a,"Leather",[[cut(i/26.,*row) for i in range(-26,27)] for row in boards],
          surface,False,weights,.0031)
    for sign in (-1,1):
        sew(a,"Binding",[[cut(sign*t,*row,seam=.003) for t in (.929,.999)] for row in boards],
            welt,False,weights,.0021)
        sew(a,"Brace",[[(-.004+sign*(.11+.017*t),y,z) for t in (-1,1)]
               for y,z in ((-.174,1.237),(-.184,1.259),(-.174,1.329),
                      (-.144,1.383),(-.076,1.411),(.011,1.408),(.101,1.36))],
              surface,False,weights,.0031)
    sew(a,"Tab",[[cut(i/26.,*row,seam=.005) for i in range(-26,27)] for row in boards[10:]],
          welt,False,weights,.0021)


def patient(c,n):
    root=W.cot(M.x,M.y,Z,"",hang=False)
    web=W.duck()
    post=W.rivet()
    rod("Wood guard",(.491,.78,.529),(1.277,.78,.529),.0113,W.brown())
    for x in (.491,1.277):
        rod("Bracket",(x,.78,.433),(x,.78,.529),.0081,post)
    # Hang the number on a short return, clear of the lashings as
    # well as the hand. Give it a free arc across the front of the cot.
    rod("Return",(.568,.707,.512),(.752,.707,.512),.0076,post)
    for x in (.568,.752):
        rod("Return bracket",(x,.707,.512),(x,.78,.529),.0063,post)
    number=pivot("Seventeen",(.66,.707,.512))
    box("Board",(.161,.007,.109),(.0,-.011,-.101),post,number,edge=.0031)
    box("Paint",(.151,.002,.101),(.0,-.015,-.101),web,number,edge=.0007)
    typeon(number,"17",(.0,-.0167,-.103),.074,post,True)
    for x in (-.06,.06):
        prop(rope("Hanger",[(x,.02*cos(t),-.056+.076*sin(t))
              for t in (j*tau/27 for j in range(28))],post,.0021),number)
    for f in range(1,n+1):
        key(number,f,angles=(2+11*damp(f,151,17.,21.)+16*damp(f,156,14.,23.),.0,
            -3.*damp(f,156,21.,16.)))
    W.cushion(root,n,.114,[(1,.671),(26,.137),(41,.033),(61,.291),(83,.37),
            (98,.541),(116,.131),(127,.43),(144,.09),(149,.11),(164,.361)])
    W.bedroll(root,n,.027,.291,(.241,.151,.119),
         [(1,.19),(21,.516),(32,1.),(42,.161),(61,.27),(90,.139),
          (112,.811),(131,.171),(145,.937),(159,.113)],bulk=.124)
    return number


def night(scene,n,a,c):
    # One moving blade throws a fan up to eye height. The tiny reflected
    # streak in the bottle has to go dark at the exact click of the stop.
    fan=panel((.196,-.237,1.133),(-.111,-.019,1.543),11.,.067,
                 (1.,.517,.193),True,.091)
    beam=panel((-.312,-.478,1.691),(-.131,-.121,1.316),9.,.311,
                 (1.,.679,.326),False,.026)
    slit=panel((-.031,-.438,1.473),(-.059,.027,1.47),2.3,.61,
                 (1.,.743,.443),True,.054)
    panel((.651,.153,.657),(.669,.667,.453),3.1,.523,(.861,.913,1.),False,.161)
    key_power(panel((-.29,-.661,1.216),(-.196,-.227,1.145),3.,.241,
        (.611,.824,1.),True,.241),[(1,2.4),(17,2.8),(31,1.7),(53,.0)])
    for ob,k in ((fan,5.17),(beam,2.847),(slit,1.3)):
        key_power(ob,[(1,k*.034),(21,k*.071),(28,k*.47),(34,k*.813),(39,k*.833),
          (47,k*.914),(59,k*.87),(68,k*.91),(74,k*.887),(91,k),(96,k*.67),
          (106,k*.91),(119,k),(131,k*.911),(136,k*.46),(139,k*.019),(161,.0)])
    panel((-.917,-.534,1.371),(-.127,-.231,1.151),6.41,.481,(.693,.797,1.))
    panel((-.143,.871,1.914),(-.014,.039,1.53),17.1,.461,(.416,.711,1.),True,.141)
    panel((.644,1.141,1.639),(.674,.819,.727),14.7,.664,(.417,.729,1.),True,.147)
    panel((1.13,.436,1.393),(.613,1.123,.737),9.,.347,(1.,.797,.631))
    panel((1.612,1.923,1.717),(.796,.667,.711),21.,.417,(.479,.671,1.),True,.691)
    dust(29,(.191,-.158,1.319),(-.341,-.019,.396),19,43,.91,129,13)
    scene.view_settings.exposure=-.589
    def view(f):
        face=a["bp"]["Head"][f-1]+V((-.011,-.117,.073))
        witness=c["bp"]["Head"][f-1]+V((-.089,-.053,.099))
        b=bearing(f)
        tilt=Euler(tuple(radians(v) for v in value(TILT,f))).to_matrix()
        wax=b+tilt@V((.0,.0,.077))
        paper=b+tilt@V((.0,-.033,-.121))
        if f<31:
            eye=focus((.013,-.567,1.341),(-.13,-.611,1.157),f/30.)
            target=focus(wax,paper,value([(1,.026),(11,.193),(24,.793),(30,.914)],f))
            return eye,target,67,1.31,target
        if f<78:
            eye=value([(31,(.749,-.994,1.371)),(51,(.651,-.884,1.316)),
                (68,(.473,-.927,1.422)),(77,(.443,-.996,1.411))],f)
            pt=focus(b,face,.439)
            return eye,pt,53,-4.13,focus(b,face,value([(31,.17),(44,.316),(66,.841),(77,.57)],f))
        if f<115:
            eye=value([(78,(.163,-.627,1.486)),(95,(.113,-.519,1.374)),(111,(.041,-.523,1.393))],f)
            pt=focus(paper,face,value([(78,.277),(86,.014),(95,.019),(105,.124),(114,.419)],f))
            return eye,pt,59,-1.193,focus(paper,face,value([(78,.33),(84,.0),
                         (94,.0),(109,.947)],f))
        if f<144:
            eye=focus((-.591,-.787,1.626),(-.317,-.866,1.337),(f-115)/28.)
            pt=focus(b,slider(f),value([(115,.211),(131,.217),(139,.646)],f))
            return eye,pt,44,1.841,pt
        eye=value([(144,(.911,.209,1.139)),(156,(.963,.227,.723)),
               (170,(1.047,.134,.691))],f)
        aim=focus(witness,(.672,.707,.437),value([(144,.117),(150,.439),(155,.947),(160,.957),(168,.936)],f))
        return eye,aim,49,-1.714,focus(witness,(.671,.689,.419),value([(144,.0),(149,.117),(155,.911),(163,.99)],f))
    operate(scene,n,view,5.37,.431)

