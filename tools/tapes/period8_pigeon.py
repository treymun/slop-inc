"""Unclaimed, July. A packet of letters and one loose sheet."""
from period8_tools import *
from period8_billet import desk,shirt
from period8_tumble import typeon
import period8_ward as W
import random

PX=-.303
INK=(.023,.016,.013)
# Held against the outside of the forefinger, thumb through the loop.
D=V((-.119,-.613,-.794)).normalized()
T0=V((-.934,.068,.137)).normalized()
GRIP=D*.091+D.cross(T0).normalized()*.043
PACK=[(1,(PX,-.333,.841)),(9,(PX,-.326,.841)),(16,(PX,-.21,.841)),
      (22,(PX,-.157,.841)),(27,(PX,-.151,.899)),(34,(-.229,-.159,.965)),
      (38,(-.218,-.111,.982)),(40,(-.222,-.061,.968))]
PULL=[(1,-.251),(9,-.244),(16,-.128),(22,-.075)]


def prepare(s):
    W.clear(s,817,.164)
    s["path"]=[[1,[.0,.0,.0]],[37,[.0,.0,.0]],[48,[.023,.049,.009]],
               [53,[.029,.127,.004]],[55,[.033,.169,-.001]],[58,[.035,.214,-.024]],
               [61,[.041,.28,-.019]],[65,[.064,.403,-.014]],[68,[.069,.487,.0]],[89,[.316,.618,.0]],
               [104,[.617,.791,.0]],[124,[.717,.913,.0]],[150,[.717,.913,.0]]]
    actor(s,12,"pain",[(1,.124),(25,.146),(31,.436),(35,.73),(38,.913),
         (52,.667),(58,.481),(68,.814),(82,.937),(96,.617),(123,.41),(131,.69),(143,.527)],
         [(1,.169,-.819),(21,.467,-.911),(27,.479,-.121),(37,.639,-.641),
          (52,.414,-.57),(69,.873,-.653),(81,.741,-.419),(88,.119,.243),
          (109,.677,-.711),(131,-.313,-.517)],
         [7,31,37,40,46,56,68,79,81,93,117],hat=False,tight_collar=False,cut="short04",
         gripL=[(1,.077),(8,.167),(13,.314),(18,.793),(24,.846),
              (33,.811),(36,.674),(38,.176),(41,.03),(59,.438),(74,.197),
              (80,.749),(93,.291),(115,.457),(139,.361)],
         gripR=[(1,.244),(7,.831),(19,.829),(23,.511),(29,.179),(46,.164),
              (53,.331),(63,.219),(71,.497),(81,.538),(89,.437),(123,.557)])
    bend(s,pose("Head","y",(1,19),(18,4),(30,31),(46,29),(58,17),(77,23),(89,-14),(116,21),(139,4)),
           pose("Head","z",(1,3),(12,-6),(39,7),(84,13),(122,-5)),
           pose("Spine","x",(1,-8),(23,3),(36,7),(41,-3),(78,4),(139,1)),
           pose("Spine01","x",(1,-11),(15,2),(36,5),(42,3),(56,-4),(112,2)))
    left=[[1,[-.281,-.169,1.061],1.],[8,[-.261,-.241,1.086],1.],
          [13,[-.281,-.241,1.051],1.]]
    for f,p in PACK[2:]:
        rise=value([(16,.077),(20,.061),(33,.061),(37,.079),(40,.109)],f)
        left.append([f,list(V(p)+V((.0,.0,rise))-GRIP),1.])
    left.extend([[46,[-.264,-.039,1.091],.93],[58,[-.214,.219,1.224],.67],
               [63,[-.093,.544,1.318],.0],[120,[.394,1.384,1.24],.0],
               [124,[.467,1.374,1.21],.01],[141,[.441,1.381,1.189],.091]])
    right=[[1,[-.713,-.193,.997],1.]]
    for f,y in PULL[1:]:
        right.append([f,[-.711,y+.053,.935],1.])
    right.extend([[27,[-.724,-.017,.949],1.],[38,[-.819,-.017,1.011],1.],
               [49,[-.721,.03,.987],.817],[57,[-.537,.241,1.116],1.]])
    for f,q in [(61,(-.163,-.183,-.231)),(65,(-.089,-.149,-.129)),(68,(-.068,-.154,-.071)),
             (74,(-.068,-.16,-.071)),(83,(-.068,-.157,-.071)),(90,(-.068,-.154,-.071)),
             (101,(-.068,-.156,-.071)),(113,(-.068,-.159,-.071)),
             (121,(-.068,-.16,-.071))]:
        right.append([f,dict(between=["LeftForeArm","LeftHand"],t=.641,off=q),1.])
    s["reach"]=[dict(bone="LeftForeArm",pole=(.746,.617,.641),pole_angle=-136.,keys=left),
      dict(bone="RightForeArm",pole=(-1.413,.331,.441),pole_angle=-48.,keys=right)]
    directions(s,"Mail room. The third drawer sticks. He gets the letters out but the tape takes hold of a damp dressing. One letter has slipped its bundle.",
         [(1,"late afternoon through open windows"),(9,"a drawer sticks"),
          (18,"grip on a loop"),(22,"drawer hits the stop"),(34,"frayed dressing catches on webbing"),
          (38,"sharp cry"),(52,"packet hits the boards"),(59,"a loose letter skitters free"),
          (68,"he catches his arm"),(80,"another protest"),(94,"stagger"),
          (115,"first drops of heavy rain"),(134,"last slide of a single letter")],
         cuts=[33,47,62,121],dye="sepia",wear=.793,edge_flare=1.13)


def reach(a):
    palm(a,"Left",[(1,1.,(-.141,-.691,-.733),(-.94,.217,.066)),
        (16,1.,tuple(D),tuple(T0)),(39,1.,tuple(D),tuple(T0)),
        (44,1.,(-.017,-.931,-.167),(-.931,-.011,.151)),
        (51,.71,(.235,-.694,.367),(-.814,-.147,.511)),
        (63,.211,(.871,.446,.016),(.116,-.051,.969)),(83,.011,(.731,.771,.117),(.063,.0,.867)),
        (107,.014,(.617,.741,.119),(.223,.034,.911))])
    palm(a,"Right",[(1,1.,(.0,-.617,-.611),(.91,.11,-.112)),
          (8,1.,(.0,-.49,-.85),(.94,.044,-.109)),(23,1.,(.0,-.49,-.85),(.94,.044,-.109)),
          (32,.919,(-.129,-.288,-.91),(.927,.0,-.141)),
          (41,.841,(-.04,-.721,-.731),(.81,-.428,.011)),(53,.231,(.717,.551,.428),(.0,.41,.83)),
          (62,1.,(.173,.069,.993),(-.917,.29,.04)),(82,1.,(.173,.069,.993),(-.917,.29,.04)),
          (126,1.,(.173,.069,.993),(-.917,.29,.04))])
    shirt(a,(.416,.369,.273),True,True)


def dressing(a,n):
    """The same dressing has been wound back over an unbuttoned cuff.
    A low lump remains visible through it. It comes loose at the wrist."""
    knot=next(o for o in bpy.context.scene.objects if o.name=="Cuff around wrist")
    linen=W.tint("Dress",(.334,.274,.149),(.918,.849,.794),.011,.813)
    stain=W.tint("Seep",(.091,.043,.017),(.326,.121,.064),.007,.561)
    floss=W.tint("Fray",(.291,.238,.139),(.571,.539,.443),.009,.917)
    rng=random.Random(742)
    def surface(t,z,r):
        x=cos(t)
        y=sin(t)
        h=(.019+.0063*sin(1.671*t+31.*z))*exp(-937.*(z+.094)**2)
        r+=.0021*sin(9.*t+z*13)+.0013*cos(4.*t-z*39)+h
        return (x*r,y*r,z)
    for j in range(5):
        rows=[]
        for k in range(7):
            row=[]
            for i in range(73):
                t=tau*i/73
                z=-.177+.029*j+.007*k+.0091*sin(t+.7*j)+.0023*sin(7.*t+.6*k)
                r=.058+.0014*j+.0005*k
                row.append(surface(t,z,r))
            rows.append(row)
        web=skin("Winding",rows,linen,knot,True)
        web.data.materials.append(stain)
        web.modifiers.new("Cloth","SOLIDIFY").thickness=.002
        for p in web.data.polygons:
            t=tau*(p.index%73)/73
            v=p.index//73
            if (j-1.9+.204*v)**2+(sin(t-.671)*1.37)**2<.61+rng.uniform(-.217,.14):
                p.material_index=1
        for k in (1,5):
            prop(rope("Hem",rows[k]+[rows[k][0]],floss,.00081),knot)
    for i in range(39):
        t=.17*i
        z=-.071+.041*sin(t)
        p=V(surface(t,z,.064))
        q=p+V((.003*cos(t),.003*sin(t),.007))
        prop(rope("Fray",[p,q,q+V((.005*cos(t),.004*sin(t),.005))],floss,.00068),knot)
    # A narrow unravelling edge, turned up as the packet slips.
    root=prop(pivot("Unpicked",(.0,-.066,-.066)),knot)
    flap=skin("Tail",[[(-.009+.006*i+.006*sin(k*.4),-.014*sin(.146*k),.0043*k-.003*sin(.337*k)+.0011*i*cos(k))
          for i in range(4)] for k in range(17)],linen,root)
    flap.modifiers.new("Double","SOLIDIFY").thickness=.0011
    for f in range(1,n+1):
        angle=value([(1,19.),(25,31.),(34,21.),(39,32.),(43,4.),
                (53,9.),(61,31.),(81,6.),(103,47.),(134,13.)],f)
        key(root,f,angles=(angle+9.*damp(f,43,9.,33.),11.*sin(f*.447),-17.))


def parcel(s,n):
    ink=L.mat("Routing",INK,rough=.829)
    violet=L.mat("Refused",(.171,.027,.067),rough=.671)
    sepia=layered("Stamp",(.069,.039,.017),(.375,.173,.064),11,.00071,.686)
    letter=W.tint("Letter",(.349,.304,.228),(.939,.909,.721),.0017,.69)
    wrapper=W.tint("Envelope",(.274,.207,.104),(.651,.577,.381),.0011,.714)
    canvas=W.tint("Bow",(.074,.034,.021),(.334,.158,.071),.008,.913)
    mass=pivot("Unclaimed",(.0,.0,.0))
    rng=random.Random(671)
    for j in range(21):
        material=rng.choice((letter,letter,wrapper))
        box("Letter",(.156,.084,.0013),(rng.uniform(-.006,.006),rng.uniform(-.003,.003),-.014+.0014*j),
            material,mass,rot=(.0,.0,rng.uniform(-3.,3.)),edge=.00061)
    for sign in (-1.,1.):
        x=sign*.039
        box("Binding",(.014,.09,.0337),(x,.0,.0),canvas,mass,edge=.0041)
        box("Stamped",(.027,.023,.0009),(sign*.059,.024,.0151),sepia,mass,edge=.0004)
    sticker=typeon(mass,"POST",(.0,.0,.0154),.017,ink,True)
    sticker.rotation_euler=(.0,.0,.0)
    web=prop(pivot("Handle",(.0,.0,.016)),mass)
    rows=[]
    for j in range(25):
        t=(j/24.)*pi
        x=.041*cos(t)
        h=.044*max(.0,sin(t))**.629
        rows.append([(x,.017*cos(t)+.007*k,h+.0013*sin(t*7+k)) for k in range(-2,3)])
    handle=skin("Tape",rows,canvas,web)
    handle.modifiers.new("Tape","SOLIDIFY").thickness=.004
    for row in (0,4):
        prop(rope("Seam",[p[row] for p in rows],wrapper,.0011),web)
    fall=packet(mass,web,n)
    loose=pivot("The letter",(.0,.0,.0))
    box("The letter",(.169,.09,.0014),(.0,.0,.0),letter,loose,edge=.0004)
    box("Penny",(.018,.024,.0004),(.067,.028,.00093),sepia,loose,rot=(.0,.0,-3.),edge=.00014)
    for i in range(9):
        y=.018+.0026*i
        for x in (.058,.076):
            box("Tooth",(.00077,.0011,.00027),(x,y,.00109),letter,loose,edge=.0)
    for t in (-1.,1.):
        prop(rope("Border",[(t*.081,-.041,.0011),(t*.081,.041,.0011),(-t*.081,.041,.0011)],wrapper,.00047),loose)
    def line(body,x,y,size,b=False,colour=ink,tilt=.0):
        label=typeon(loose,body,(x,y,.0014),size,colour,b)
        label.rotation_euler=(.0,.0,radians(tilt))
    line("ARMY  POST  OFFICE",-.021,.032,.008,True)
    line("RETURN TO SENDER",-.011,-.003,.0141,True,violet,-6.)
    line("Left no address",-.004,-.026,.011,False,ink,-6.)
    line("18 JUL 19",.051,.021,.0057,True)
    for r in (.0141,.016):
        prop(rope("Cancel",[(.051+r*cos(t),.021+r*sin(t),.00171) for t in
                        (i*tau/31 for i in range(32))],ink,.00041),loose)
    for f in range(1,n+1):
        if f<=51:
            where,angles=fall[f]
            slip=value([(1,.0),(43,.0),(49,.013),(51,.051)],f)
            p=where@V((.0,slip,-.0187))
            key(loose,f,p,angles)
            continue
        p=value([(52,(.061,.073,.131)),(54,(.127,.089,.099)),(59,(.317,.091,.007)),
                  (61,(.381,.084,.011)),(63,(.448,.082,.007)),(64,(.472,.081,.003)),(73,(.617,.064,.002)),
                  (117,(.617,.064,.002)),(126,(.721,.097,.011)),(132,(.831,.123,.004)),
                  (137,(.871,.14,.0018)),(145,(.891,.145,.0017))],f)
        a=value([(52,(49,37,-42)),(55,(16,-21,21)),(59,(1,-4,-7)),(62,(-7,-2,-13)),
                 (65,(.0,.0,-3)),(73,(.0,.0,11)),(117,(.0,.0,11)),(124,(4,-3,3)),
                 (128,(5,1,-8)),(132,(.0,1,-13)),(145,(.0,.0,-21))],f)
        key(loose,f,p,a,1.)
    return loose


def packet(mass,strap,n):
    fall={}
    for f in range(1,n+1):
        if f<=38:
            p=value(PACK,f)
            roll=value([(1,(.0,.0,.0)),(22,(.0,.0,.0)),(27,(-2,-3,4)),
                       (34,(8,7,11)),(38,(12,-1,14))],f)
        elif f<=52:
            t=(f-38)/30.
            p=V(PACK[-2][1])+V((.426*t,.413*t,.281*t-4.905*t*t))
            roll=(12+107*t,-1+137*t,14-197*t)
            p.z=max(.006+.081*abs(sin(radians(roll[1])))+.041*abs(sin(radians(roll[0])))*cos(radians(roll[1])),p.z)
        else:
            p=value([(52,(-.019,.082,.095)),(53,(-.003,.099,.092)),(54,(.013,.117,.065)),
                  (55,(.027,.126,.03)),(56,(.051,.124,.036)),(59,(.081,.136,.033)),(64,(.104,.181,.019)),
                  (73,(.154,.193,.017))],f)
            roll=value([(52,(63,65,-78)),(55,(2,-1,-91)),(56,(-7,-11,-91)),(59,(9,5,-99)),
                  (63,(-3,1,-97)),(67,(.0,.0,-103))],f)
        key(mass,f,p,roll)
        fall[f]=(mass.matrix_basis.copy(),roll)
        key(strap,f,angles=(value([(1,21.),(13,16.),(19,3.),(24,.0),(35,-7.),(42,23.),
                  (49,-21.),(55,-51.),(62,57.),(72,64.)],f),.0,.0))
    return fall

def chest(n):
    oak,dark,brass,black=W.wood(),W.brown(),W.brass(),W.rivet()
    desk(-.517,-.633,.697,.934,.653)
    root=pivot("Sort",(-.531,-.417,.697),.0)
    for sign in (-1.,1.):
        x=sign*.413
        box("Leg",(.026,.48,.181),(x,-.097,.091),dark,root,edge=.004)
        box("Guide",(.036,.46,.031),(x,-.089,.099),oak,root,edge=.003)
    box("Back",(.831,.026,.217),(.0,-.337,.109),oak,root)
    box("Working surface",(.897,.481,.026),(.0,-.099,.031),dark,root)
    box("Top",(.883,.201,.027),(.0,-.276,.221),oak,root,edge=.0031)
    file=prop(pivot("In tray",(.0,-.279,.256)),root)
    for j in range(9):
        x=-.379+.094*j
        box("Post",(.007,.179,.231),(x,.0,.093),oak,file)
    for z in (-.024,.091,.211):
        box("Post",(.761,.179,.007),(.0,.0,z),oak,file)
    rng=random.Random(732)
    paper=W.whitened()
    for j in range(8):
        x=-.332+.094*j
        for k in (0,1):
            for i in range(rng.randrange(2,16)):
                q=rng.uniform(.004,.036)
                box("Note",(.077,.154,.0034),(x,.0+q,-.018+.116*k+.0037*i),
                    (oak,paper)[i%2],file,rot=(.0,.0,rng.uniform(-4.,4.)),edge=.0007)
    drawer=pivot("Slide",(.0,.0,.0))
    box("Face",(.809,.017,.116),(-.53,.0,.801),oak,drawer,edge=.0047)
    box("Bottom",(.796,.391,.019),(-.53,-.191,.813),dark,drawer)
    for x in (-.921,-.138):
        box("Cheek",(.011,.38,.061),(x,-.193,.821),oak,drawer)
    keeper=prop(pivot("Return plate",(-.528,.011,.803)),drawer)
    box("Label",(.193,.006,.043),(.0,.0,.0),brass,keeper,edge=.003)
    typ=typeon(keeper,"III     UNCLAIMED",(.0,.004,.0),.0171,black,True)
    typ.rotation_euler.z=pi
    for sign in (-1.,1.):
        prop(L.cyl("Screw",.004,.004,(.088*sign,.004,.0),black,12,(90.,.0,.0)),keeper)
    for x in (-.71,-.311):
        for d in (-1.,1.):
            prop(rod("Socket",(x+.047*d,.0,.837),(x+.047*d,.045,.837),.007,brass),drawer)
        prop(rod("Handle",(x-.051,.045,.837),(x+.051,.045,.837),.009,brass),drawer)
    for f in range(1,n+1):
        disp=value(PULL,f)-.003*damp(f,22,9.,11.)
        key(drawer,f,(.0,disp,.0))
    return drawer


def dolly(a,n,scene):
    key_power(panel((-.657,-.431,1.699),(-.499,.086,.993),14.,.469,(1.,.879,.749),False,.193),
         [(1,14.),(21,7.9),(36,13.),(46,6.),(59,.0)])
    panel((-.41,2.733,2.173),(-.401,.174,1.111),83.,.53,(1.,.764,.419),True,1.13)
    panel((1.08,-.19,1.94),(-.417,-.016,1.09),18.,.547,(.831,.913,1.))
    panel((.876,1.811,1.56),(.11,1.146,1.13),16.,.791,(.78,.869,.9))
    panel((.821,.519,.84),(.18,.27,.046),21.,.471,(1.,.814,.583),True,.169)
    key_power(panel((.918,-.239,.514),(.861,.11,.014),7.6,.28,(.63,.79,1.),True,.07),
               [(1,.1),(117,.43),(121,7.61),(137,4.7),(145,3.1)])
    # On the reverse the pale unclaimed letter, just out of frame, is a
    # broad low reflection in the actor’s face. Let its return die away
    # as he releases the strap. Keep a darker plane on his far cheek.
    # Aim the soft edge above the forearm so there is still detail in
    # the gauze after making the positive print.
    key_power(panel((-.126,-.314,1.411),(-.361,.123,1.403),12.,.241,
                    (1.,.896,.766),False,.213,"Reply paid"),
              [(1,0.),(32,0.),(33,4.9),(38,6.7),(42,4.7),(46,1.3),(47,0.)])
    crease=L.light("Creased letter","SPOT",(-.133,-.276,1.392),(1.,.914,.766),
                   16.,size=.127,spot=53,shadow=False)
    crease.rotation_euler=(V((-.357,.121,1.361))-crease.location).to_track_quat("-Z","Y").to_euler()
    crease.data.spot_blend=.947
    key_power(crease,[(1,0.),(32,0.),(33,14.7),(38,19.1),(42,14.1),(46,4.1),(47,0.)])
    scene.view_settings.exposure=-.937
    def view(f):
        p=a["bp"]["Head"][f-1]+V((.0,-.021,.073))
        h=a["bp"]["LeftHand"][f-1]
        k=a["bp"]["RightHand"][f-1]
        if f<33:
            eye=value([(1,(-.957,-.509,1.363)),(12,(-.713,-.534,1.489)),
               (24,(-.251,-.387,1.617)),(32,(.171,-.341,1.451))],f)
            centre=focus(k,h,value([(1,.306),(11,.41),(18,.761),(27,.933),(32,.9)],f))
            aim=centre+V((.0,-.031,-.067))
            return eye,aim,37,1.371,aim
        if f<47:
            eye=value([(33,(.465,-.721,1.407)),(42,(.497,-.701,1.236)),
                    (46,(.451,-.683,.867))],f)
            point=focus(h,p,value([(33,.419),(38,.689),(42,.474),(46,.0)],f))
            point.z-=value([(33,.009),(42,.011),(46,.179)],f)
            return eye,point,53,-4.117-3.7*damp(f,38,11.,14.),p
        if f<62:
            eye=value([(47,(.139,-.787,.333)),(54,(.177,-.629,.146)),
                (60,(.314,-.457,.076))],f)
            point=value([(47,(-.093,.007,.617)),(52,(-.021,.081,.094)),
                       (56,(.064,.146,.054)),(61,(.368,.083,.014))],f)
            return eye,point,57,3.417+1.3*damp(f,52,9.,13.),point
        if f<121:
            eye=value([(62,(-.711,1.923,1.201)),(75,(-.567,2.061,1.639)),
              (88,(.473,2.081,1.659)),(108,(1.014,2.193,1.664)),(119,(1.043,2.209,1.517))],f)
            aim=focus(p,h,value([(62,.439),(71,.417),(80,.319),(86,.341),(112,.627)],f))
            return eye,aim,49,-3.11+2.1*sin(.139*f),focus(h,p,value([(62,.219),(78,.884),(106,.437)],f))
        eye=value([(121,(.619,-.211,.194)),(133,(.831,-.183,.346)),(146,(.907,-.121,.297))],f)
        aim=value([(121,(.652,.081,.003)),(133,(.852,.127,.003)),(146,(.891,.146,.003))],f)
        return eye,aim,58,3.941,aim
    operate(scene,n,view,5.77,.317)

def direct(s,scene,actors,n):
    a=actors["patient"]
    reach(a)
    # Drop the open edge of the right cuff behind the flexed wrist.
    cuff=bpy.data.objects["Turnback.001"]
    for v in cuff.data.vertices:
        k=max(.0,min(1.,(v.co.z+.064)/.064))
        v.co.xy*=1.+.071*k
        v.co.z-=.0189*k
    dressing(a,n)
    W.hall(s,n,817,1.1,(.884,.837,.693),.027)
    W.cot(-.403,2.364,.53,"41",hang=False)
    W.cot(-1.837,1.331,.519,"42",turn=90,hang=False)
    chest(n)
    parcel(s,n)
    dolly(a,n,scene)


ROLL={"sy_abscesses":(prepare,direct)}

