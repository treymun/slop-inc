"""Public clinic, before and after. The same coin return flashes a different
message as the days pass. In the final tape even the ticket roll is empty.
"""
from modern8_bed import *
from modern8_office import cough


def prepare(tid,s):
    s.update(light_scale=.353,ambient_scale=.076,fx={})
    s.setdefault("set_opts",{}).update(flicker=0.)
    if tid=="sy_vomiting":
        slate(s,"vhs","A visitor tries to drink from a flimsy paper cup. It bounces away under the waiting chairs while the person beside him turns.",
            [(1,"queue waiting outside the doors"),(17,"paper rim against finger"),
             (32,"inward breath"),(38,"disposable cup drops"),(41,"retch"),(51,"cup lands"),
             (54,"first splash on tile"),(66,"second retch under breath"),
             (77,"cup rolls"),(94,"operator steadies on chair"),(117,"visitor asks quietly for help"),(137,"bag rustle")])
        s["scan8"].update(strain=48,pickup=.862,wear=1.157)
        act(s,9,"gasp",[(1,.021),(16,.098),(27,.22),(35,.71),(40,.94),(51,.81),(55,.42),
               (63,.93),(68,.77),(76,.34),(92,.11),(109,.37),(117,.25),(141,.46)],
             [(1,.07,-.09),(13,-.29,-.43),(31,-.1,-.31),(42,-.27,-.64),(61,.061,-.57),
              (79,.11,-.89),(106,.04,-.76),(117,-.91,-.27),(134,.31,-.41),(148,.48,.096)],
             shirt="blue",cut="short02",dart=True,footfall="body",blink=[9,26,38,48,58,69,75,106,124,140],
             gripR=[(1,.519),(24,.551),(34,.478),(38,.086),(51,.21),(76,.36),(116,.29),(138,.21)],
             gripL=[(1,.24),(33,.14),(44,.33),(65,.61),(87,.41),(130,.25)])
        pose(s,"Head","x",[(1,-1),(16,11),(31,-2),(37,3),(59,5),(81,3),(108,12),(128,5),(146,-7)])
        pose(s,"Head","z",[(1,14),(28,9),(42,6),(78,-4),(106,-13),(121,16),(148,-6)])
        s["reach"]=[dict(bone="RightForeArm",keys=[[1,[-.449,.791,1.11],1.],[23,[-.431,.769,1.142],1.],
            [35,[-.462,.742,1.164],1.],[39,[-.501,.731,1.031],1.],[53,[-.543,.91,.941],.854],
            [62,[-.517,.958,.877],.831],[75,[-.492,.919,.826],.617],[86,[-.45,.921,.769],.18],
            [112,[-.443,.918,.834],.389],[137,[-.462,.913,.908],.781],[149,[-.478,.877,.93],.42]])]
        observer=dict(char="home",glb="home_lib0.glb",pos=[-1.49,2.111,.039],yaw=2.,
                clips=[{"clip":"Sit_and_Doze_Off","from":8,"to":87,"speed":.521}])
        act(observer,7,"dread",[(1,.17),(33,.21),(52,.69),(78,.31),(115,.61),(144,.87)],
            [(1,-.22,-.79),(29,.46,.27),(47,.91,.18),(75,.77,-.22),(95,.68,-.31),(109,.44,.16),
             (136,.37,.29)],outfit="zipper",dye=0,cut="ponytail01",blink=[16,46,54,79,125])
        folded_hands(observer,-1.49)
        pose(observer,"Head","y",[(1,3),(31,7),(51,43),(73,34),(119,51),(139,33)])
        pose(observer,"Head","x",[(1,7),(24,12),(41,-16),(57,-27),(81,-19),(109,-9),(121,-28),(138,-23)])
        pose(observer,"Spine","x",[(1,3),(38,7),(51,-13),(75,-7),(91,-3),(131,12),(147,18)])
        s["extras"]=[observer]
        mark(s,[(1,(.614,-1.07,1.158),(-.395,1.082,1.209)),(24,(.501,-.911,1.284),(-.272,1.048,1.301)),
             (39,(.461,-.816,1.316),(-.276,1.01,1.247)),(49,(.531,-1.086,1.24),(-.284,.812,1.015)),
             (57,(.762,-1.297,1.15),(-.327,.621,.592)),(71,(.884,-1.417,1.126),(-.311,.532,.512)),
             (92,(.986,-1.309,1.021),(-.284,.821,.906)),(117,(.934,-1.221,1.051),(-.351,.963,1.018)),
             (138,(.862,-1.178,1.192),(-.397,.961,1.181)),(149,(.833,-1.171,1.23),(-.318,1.011,1.293))],
              [(1,39),(32,48),(43,41),(54,29),(78,31),(103,37),(121,39),(148,43)],.0062,1.016,711)
    elif tid=="sy_sneezing":
        sneeze(s)
    else:
        guard(s)


def moulded_seat(p,turn,colour=(.128,.134,.096)):
    """Back and seat are a single injection moulding with stiffening ribs."""
    root=empty("8 Visitor seat",p)
    root.rotation_euler.z=turn
    pad=M("8 Bottle green",colour,rough=.39,spec=.587)
    rim=M("8 Chair edge",tuple(.713*v for v in colour),rough=.32)
    legs=steel()
    def shell(u,v):
        x=2.*u-1.
        h=max(0.,(v-.47)/.53)
        y=.149*sin(pi*min(.5,v*1.06))-.027
        if v<.533:y=.125-.364*(1.-v/.533)**1.61
        y+=h*.076-.038*h*x*x
        z=.427+.433*h**1.56+.027*x*x-.074*max(0.,1.-v/.131)**2
        return (x*(.23-.016*h-.037*h**14),y,z)
    profile("Bucket",pad,shell,38,49,root,.012)
    for x in (0,1):
        wire("8 Rolled edge",[shell(x,i/46.) for i in range(47)],.009,rim,root)
        for y in (-1,1):
            rod("8 Stanchion",((2*x-1)*.205,.169*y,0),((2*x-1)*.174,.112*y,.417),.014,legs,parent=root)
            rod("8 Glide",((2*x-1)*.205,.169*y,0),((2*x-1)*.202,.167*y,.021),.018,rubber(),parent=root)
    box("8 Beam",(.416,.172,.038),(0,-.021,.402),legs,.009,parent=root)
    for j in range(5):
        wire("8 Ribs",[V(shell(.21+j*.145,v/40))+V((0,.014,0)) for v in range(8,39)],.005,pad,root)
    return root


def visitor_light():
    hide("dm_mag","dm_coat")
    bounce((-1.474,.824,2.262),(-.28,.987,.911),(.774,.926,1.),163.,.617,True)
    bounce((.965,1.576,1.479),(-.227,.902,.977),(1.,.641,.436),92.,.471,True)
    bounce((.421,-1.128,1.354),(-.376,.974,1.157),(.618,.754,.964),71.,.518)
    bounce((-.561,.712,.422),(-.236,.057,.039),(.591,.83,.646),13.,.339)
    tube=M("8 Scanning strip",(.271,.383,.339),emit=(.566,.892,.847),emit_strength=2.7)
    for j in range(3):
        box("8 Strip",(.832,.023,.018),(-1.24,2.553,1.049+.043*j),tube,.006)


def disposable(a):
    """Animated hand frame. Release follows the paper cup's momentum, then
    a glancing strike on the heel starts the slower spin under the bench."""
    cup=empty("8 Held cup")
    paper=M("8 Unwaxed",(.593,.614,.599),rough=.688)
    wax=M("8 Waxed seam",(.497,.561,.514),rough=.417)
    ink=M("8 Canteen",(.013,.126,.16),rough=.642)
    rail("8 Cup",[(0,0,z,r,r) for z,r in [(-.057,.001),(-.057,.024),(-.054,.025),(.047,.037),
        (.049,.038),(.051,.036),(.048,.035),(-.053,.023),(-.053,.001)]],paper,33).parent=cup
    ring("8 Lip",(0,0,.049),.037,.0016,wax,parent=cup)
    for z in (-.019,-.013,.024,.027):
        ring("8 Stripe",(0,0,z),.0314+.133*z,.0018,ink,parent=cup)
    for j in range(7):
        t=tau*j/7.
        sphere("8 Drop",(.032*cos(t),.032*sin(t),.004),.004,ink,(1.,1.,1.37),cup)
    hand=glove_space(a)
    wrist=empty("8 Grip")
    wrist.rotation_mode="QUATERNION"
    constraint=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    constraint.target=wrist
    constraint.owner_space="WORLD"
    constraint.target_space="WORLD"
    key(constraint,"influence",[(1,1.),(38,1.),(46,.624),(58,.0)])
    axis=Matrix(((0,0,1.),(1.,0,0),(0,1.,0))).to_quaternion()
    axis=axis@V((.469,1.,-.25)).normalized().rotation_difference(V((0,1.,0)))
    last=None
    moves=[]
    for f,m in enumerate(hand[:55],1):
        tilt=H.keyed([(1,.034),(14,.008),(26,-.04),(33,.11),(37,.24),(44,.61),(55,.49)],f)
        out=Quaternion(U,-2.671+sin(f*.22)*.021)
        rot=out@Quaternion((1.,0.,0.),tilt)
        frame=rot@axis
        q=frame@m.to_quaternion().inverted()@a["mats"]["RightHand"][f-1].to_quaternion()
        if last and q.dot(last)<0:q.negate()
        last=wrist.rotation_quaternion=q
        wrist.keyframe_insert("rotation_quaternion",frame=f)
        if f<=37:
            centre=m.translation+frame@V((.109,.0,-.06))
            moves.append(Matrix.Translation(centre)@rot.to_matrix().to_4x4())
            release=rot
    for k in range(1,101):
        dt=max(0.,k-12)
        lean=.5*pi*(1.-exp(-dt*.169))-.293*sin(dt*.573)*exp(-dt*.139)
        theta=1.481+1.653*(1.-exp(-dt*.051))
        q=release@Quaternion((1.,0.,0.),.097*k)
        if dt>1:q=q.slerp(Quaternion(U,theta)@Quaternion((1.,0.,0.),lean),min(1.,dt*.31))
        h=q@U
        extent=.057*abs(h.z)+.032*sqrt(max(0.,1.-h.z*h.z))
        z=centre.z-.034*k-.00531*k*k if dt==0 else extent+max(0.,.143*sin(dt*.655))*exp(-dt*.18)
        off=V((-.017*min(12,k)-.291*(1.-exp(-dt*.042)),-.023*min(12,k)-.218*(1.-exp(-dt*.053)),0))
        p=centre+off
        p.z=max(extent,z)
        moves.append(Matrix.Translation(p)@q.to_matrix().to_4x4())
    fasten(cup,moves,(0,0,0))


def liquid(a):
    """Two short, coherent arcs separate into glancing drops. Positions are
    represented in world metres and matched to the mouth on every launch."""
    rng=Random(655)
    h=skin_frames(a,"Head")
    center=nose(a)
    lip=min((v.co*a["scale"] for v in portrait(a).data.vertices),
            key=lambda q:q.y+.62*abs(q.x-center.x)+2.4*abs(q.z-center.z+.034))
    palette=[M("8 Spill "+str(i),colour,rough=.321,spec=.339)
         for i,colour in enumerate([(.324,.234,.071),(.217,.131,.043),(.236,.168,.067)])]
    wet=M("8 Tile sheen",(.208,.154,.057),rough=.114,spec=.654)
    floor=[]
    main=[(41,12),(62,6)]
    for hit,duration in main:
        ribbon(h,lip,hit,duration,palette[1])
        for j in range(duration*9):
            t=j/9.
            f=hit+int(t)
            m=h[f-1]
            p=m@lip
            u=.5-.5*cos(tau*t/duration)
            v=V((.17+.19*cos(t*.54),-1.106-.791*u+.15*sin(t*.859),-.43-.634*u))
            v+=V((rng.gauss(0,.243),rng.gauss(0,.196),rng.gauss(0,.261)))
            r=.0012+rng.random()*.0024
            if j%4==0:
                v.x=.139+.103*sin(t*.513)
                r=.0026+.002*u
            amp=rng.uniform(1.4,2.91)
            ob=L.ball("8 Arc",1.,p,palette[j%3],2 if j%4==0 else 1)
            impact=(-v.z-sqrt(v.z*v.z+19.6*p.z))/-9.8
            end=round(impact*30)+1
            foot=p+v*impact-U*(4.9*impact**2)
            floor.append((f+end,foot,r))
            for k in range(-1,end+1):
                age=max(0.,(k+t-int(t))/30.)
                ob.location=p+v*age-U*(4.9*age*age)
                ob.rotation_euler=(v-9.8*U*age).to_track_quat("Z","Y").to_euler()
                radius=0. if k<0 or k==end else r
                ob.scale=(radius,radius,amp*radius)
                for prop in ("location","rotation_euler","scale"):ob.keyframe_insert(prop,frame=f+k)
    for i,(f,p,r) in enumerate(floor):
        p.z=.0017+.00008*(i%15)
        q=.012+r*.86
        ob=L.ball("8 Falling spot",1.,p,palette[i%3] if i%4 else wet,1)
        key(ob,"scale",[(f-2,(0.,0.,0.)),(f,(q*.731,q,.0014)),(f+3,(q*1.6,q*2.13,.0023)),
                        (f+17,(q*2.12,q*2.89,.0012))])
    blob=empty("8 Spill",(-.111,.293,.0029))
    def mark(u,v):
        t=tau*u
        d=v*(.879+.121*cos(5.*t)+.073*sin(11.*t)+.032*cos(27.*t)+.039*sin(33.*t))
        return ((.257*cos(t)+.033)*d,.316*d*sin(t),.001*(1.-d))
    profile("Streak",wet,mark,104,5,blob)
    key(blob,"scale",[(1,(0.,0.,0.)),(51,(0.,0.,0.)),(56,(.234,.292,.723)),
         (61,(.613,.718,1.)),(74,(.82,.847,1.)),(85,(.937,.97,1.)),(113,(1.,1.,1.))])


def direct(tid,s,scene,actors,n):
    clockface(tid,n)
    if tid=="sy_vomiting":
        visitor_light()
        shawl(-1.491)
        lap=weekender((-1.476,1.901,.613),.06)
        lap.scale=(.791,.675,.521)
        areca()
        moulded_seat((.75,-.491,0),pi+.227)
        moulded_seat((-.117,-.544,0),pi+.223)
        focus(scene,[(1,2.11),(29,2.015),(47,1.921),(62,2.077),(81,2.466),(112,2.61),(140,2.473)],5.38)
    elif tid=="sy_sneezing":drink_counter(scene)
    else:checkroom(scene)


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.01)
    if tid=="sy_vomiting":
        for obj in actors["extra0"]["meshes"]:obj.hide_render=True
        disposable(a)
        liquid(a)
    elif tid=="sy_sneezing":blow(a,actors)



def sneeze(s):
    slate(s,"vhs","The camera is resting across a passenger's bag and tilts up when the man beside the drink dispenser brings a tissue to his face.",
        [(1,"coins count behind the grille"),(11,"intake of breath"),(18,"quick paper rustle"),
         (25,"first sneeze"),(37,"second sneeze and a bench squeak"),(45,"cold motor stops"),
         (59,"small sniff"),(72,"barely audible apology"),(86,"plastic seat flex and shifting bag"),
         (99,"chilled can drops into the tray"),(109,"can rolls to stop"),(126,"dry tissues unfold")])
    s["scan8"].update(strain=36,wear=1.129,pickup=.979)
    s.update(light_scale=.187,ambient_scale=.041,pos=[.838,.97,0.])
    act(s,2,"pain",[(1,.04),(13,.19),(21,.39),(26,.91),(30,.57),(36,1.),(42,.81),
          (55,.43),(67,.38),(79,.19),(97,.06),(108,.31),(124,.097),(133,.29)],
          [(1,.67,.41),(13,-.22,.12),(23,-.11,-.46),(39,.15,-.52),(55,-.57,-.61),
           (74,-.91,-.25),(88,-.56,-.16),(103,.75,-.76),(121,.29,-.85),(132,-.64,-.37)],
          shirt="canvas",cut="short01",footfall=True,dart=True,blink=[5,23,30,39,54,83,101,124],
          gripR=[(1,.414),(14,.469),(21,.416),(28,.433),(52,.392),(76,.416),(92,.487),(111,.447),(132,.401)],
          gripL=[(1,.24),(17,.26),(33,.16),(54,.31),(94,.16),(112,.22),(134,.36)])
    pose(s,"Head","x",[(1,-3),(11,-7),(25,8),(32,1),(39,6),(54,3),(72,1),(93,7),(115,11),(131,3)])
    pose(s,"Head","y",[(1,21),(14,7),(23,-6),(55,-8),(77,-19),(93,-28),(109,15),(121,13),(135,-17)])
    pose(s,"Spine","x",[(1,0),(21,2),(27,6),(41,4),(62,0),(106,-3),(123,3),(134,1)])
    visitor=dict(char="home",glb="home_lib0.glb",pos=[-.338,2.067,.034],yaw=6,
                 clips=[{"clip":"Sit_and_Doze_Off","from":61,"to":174,"speed":.663}])
    act(visitor,11,"fear",[(1,.14),(23,.16),(33,.53),(43,.63),(68,.24),(92,.39),(113,.49),(128,.29)],
            [(1,.04,-.19),(25,.37,.23),(35,.76,.56),(64,.68,.46),(89,.11,-.28),
             (104,.76,-.27),(116,.51,.37)],outfit="cardigan",dye=5,cut="ponytail01",blink=[16,29,37,58,112])
    pose(visitor,"Head","x",[(1,7),(24,2),(39,-19),(55,-14),(68,-7),(86,4),(114,-16),(132,-11)])
    pose(visitor,"Head","y",[(1,-4),(26,3),(34,23),(57,46),(77,31),(88,9),(103,26),(119,47)])
    pose(visitor,"Spine","x",[(1,-4),(22,0),(32,-16),(43,-13),(82,1),(97,3),(116,-9),(134,-6)])
    folded_hands(visitor,-.342)
    s["extras"]=[visitor]
    mark(s,[(1,(.231,-1.057,.877),(.897,.871,1.236)),(11,(.219,-1.06,.87),(.881,.889,1.261)),
           (21,(.196,-1.104,.849),(.854,.916,1.341)),(33,(.112,-1.175,.818),(.677,1.017,1.217)),
           (41,(.051,-1.214,.837),(.665,1.037,1.138)),(58,(.108,-1.24,.861),(.671,1.067,1.245)),
           (73,(.137,-1.284,.894),(.746,1.051,1.189)),(87,(.19,-1.277,.907),(.872,.996,1.013)),
           (101,(.332,-1.19,.908),(1.094,1.046,.828)),(117,(.306,-1.228,.921),(.912,1.123,.961)),
           (134,(.284,-1.214,.927),(.873,1.086,1.177))],
           [(1,36),(22,41),(35,36),(69,34),(93,29),(109,28),(135,32)],.0031,1.36,115)
    for t,p in s["cam"]["pos_keys"]:
        p[0]+=.27
        p[1]-=.19
        p[2]+=.122
    for t,p in s["cam"]["target_keys"]:
        p[0]-=.123


def weekender(at,turn):
    root=empty("8 Weekender",at)
    root.rotation_euler.z=turn
    leather=M("8 Blue grain",(.017,.057,.086),rough=.412)
    edge=M("8 Rawhide",(.133,.056,.026),rough=.32)
    brass=M("8 Brass",(.341,.197,.052),rough=.296,metal=.813)
    sewing=M("8 Cotton twine",(.291,.224,.151),rough=.741)
    rail("8 Holdall",[(0,0,z,w,d,.449) for z,w,d in [
        (.003,.002,.002),(.007,.213,.089),(.023,.231,.118),(.139,.233,.115),
        (.184,.226,.106),(.211,.206,.078),(.247,.157,.043),(.251,.082,.012),(.253,.003,.004)]],
        leather,39).parent=root
    wire("8 Zip",[(-.179,0,.222),(-.062,0,.25),(.123,0,.253),(.189,0,.226)],.004,brass,root)
    for i in (-1,1):
        y=.119*i
        wire("8 Handle",[(-.117,y,.136),(-.117,.116*i,.188),(-.074,.089*i,.241),(.018,.11*i,.222),
             (.104,.113*i,.193),(.128,y,.151)],.015,edge,root)
        wire("8 Cord",[(-.197,y,.042),(-.211,y,.091),(-.18,y,.179),(-.11,y,.192),
           (.127,y,.191),(.181,y,.171),(.214,y,.106),(.193,y,.055)],.0044,edge,root)
        for j in (-1,1):
            x=.124*j
            box("8 Catch",(.048,.012,.118),(x,y,.132),edge,.006,parent=root)
            for k in range(6):
                sphere("8 Stitch",(x-.017,y*1.049,.096+.015*k),.0018,sewing,(1.,1.,2.),root)
            sphere("8 Rivet",(x,y*1.086,.118),.005,brass,parent=root)
    return root


def drink_counter(scene):
    hide("dm_coat","dm_mag","vend_front","vend_glow")
    red=M("8 Lacquer",(.351,.012,.008),rough=.213)
    rim=M("8 Vending gasket",(.013,.021,.024),rough=.461)
    chrome=steel()
    chalk=M("8 Signs",(.632,.682,.726),emit=(.63,.682,.726),emit_strength=.744)
    message=M("8 Price",(.704,.577,.193),emit=(.996,.284,.097),emit_strength=2.)
    glow(message,[(1,.89),(12,1.552),(41,1.48),(48,.131),(97,.139),(101,3.1),(110,1.423)])
    box("8 Door",(.847,.093,1.736),(1.975,1.946,.94),red,.041)
    box("8 Sign",(.733,.022,.289),(1.975,1.897,1.612),rim,.009)
    print_on("8 Ad","C O L D",(1.975,1.879,1.666),.136,message)
    print_on("8 Ad","R E F R E S H M E N T",(1.975,1.879,1.535),.054,chalk)
    colours=[M("8 Selection "+str(i),c,rough=.276) for i,c in enumerate([
         (.486,.046,.036),(.77,.326,.014),(.091,.288,.27),(.169,.041,.101),(.021,.206,.511)])]
    for i,c in enumerate(colours):
        z=1.324-i*.14
        box("8 Button",(.361,.041,.105),(1.841,1.891,z),rim,.019)
        box("8 Button insert",(.342,.047,.091),(1.841,1.882,z),c,.019)
        print_on("8 Flavour",["C H E R R Y","O R A N G E","L I M E","G R A P E","W A T E R"][i],
             (1.841,1.851,z),.0374,chalk)
    box("8 Coin slot",(.173,.051,.372),(2.21,1.886,1.212),chrome,.016)
    box("8 Slot",(.014,.009,.073),(2.215,1.858,1.27),rim,.004)
    print_on("8 Price","75 c",(2.215,1.854,1.14),.057,message)
    ticket=M("8 Sticker",(.774,.641,.369),rough=.861)
    paper=empty("8 Voucher",(2.207,1.866,.772))
    paper.rotation_euler.y=.17
    def curl(u,v):
        return ((u-.5)*.241,-.051*(1.-v)**2,(v-.5)*.163-.021*(int(21*u)%2)*(1.-v))
    profile("Voucher",ticket,curl,43,9,paper,.001)
    print_on("8 Date","MAR  14",(0,-.017,.039),.049,rim,parent=paper)
    box("8 Return",(.627,.054,.244),(1.976,1.879,.393),rim,.02)
    box("8 Lip",(.61,.128,.043),(1.976,1.814,.277),chrome,.012)
    can=empty("8 Can",(2.038,1.819,.44))
    can.rotation_euler.y=pi*.5
    rod("8 Can",(0,0,-.073),(0,0,.073),.04,colours[2],28,parent=can)
    for end in (-.074,.074):
        cylinder("8 Lid",.039,.004,(0,0,end),chrome,28).parent=can
        ring("8 Crimp",(0,0,end),.039,.002,chrome,parent=can)
    for i in (-1,1):
        ring("8 Logo",(0,0,.039*i),.04,.003,chalk,parent=can)
    key(can,"location",[(1,(2.151,2.004,.526)),(93,(2.151,2.004,.526)),(97,(2.108,1.823,.451)),
       (99,(2.086,1.803,.339)),(101,(2.073,1.786,.378)),(104,(2.037,1.793,.339)),(111,(2.024,1.806,.34))])
    key(can,"rotation_euler",[(1,(0.,1.57,0.)),(95,(0.,1.57,0.)),(99,(.16,1.681,.054)),
       (104,(.87,1.558,-.16)),(112,(1.524,1.57,-.231))])
    box("8 Flap",(.584,.024,.127),(1.976,1.844,.447),rim,.01)
    bounce((2.027,1.746,1.381),(.971,.737,1.134),(1.,.178,.091),[(1,21.),(18,29.),(43,23.),
        (47,2.),(91,3.),(98,26.),(111,16.),(131,27.)],.416,True)
    bounce((2.291,.982,.608),(1.343,.624,.145),(1.,.195,.112),[(1,13.),(38,18.),(51,1.),
        (84,1.),(108,19.),(133,13.)],.271,True)
    bounce((-.442,1.566,1.922),(.956,1.039,1.161),(.84,.96,1.),127.,.687)
    bounce((.149,-.767,1.658),(.772,.892,1.439),(.773,.821,.964),144.,.681)
    bounce((-.177,1.166,1.209),(-.336,1.997,.911),(1.,.781,.533),26.,.48)
    focus(scene,[(1,1.52),(16,2.116),(42,2.196),(79,2.318),(102,2.77),(129,2.286)],5.68)
    moulded_seat((.188,-.108,0.),-.726)
    bag=weekender((.191,-.112,.431),-.644)
    key(bag,"rotation_euler",[(1,(0.,0.,-.644)),(75,(0.,0.,-.644)),(89,(.006,.027,-.593)),
                                (103,(0.,0.,-.548))])
    violet=M("8 Shopper",(.139,.039,.053),rough=.41)
    box("8 Clutch",(.344,.143,.119),(-.332,1.871,.654),violet,.043)
    wire("8 Stitch",[(-.491,1.852,.693),(-.374,1.826,.709),(-.221,1.874,.711),
          (-.174,1.874,.684)],.0042,chrome)
    sphere("8 Clasp",(-.37,1.833,.721),.013,chrome)


def blow(a,actors):
    cough(a,[(21,1.052),(32,.624),(37,.91)],(.576,.684,.721),112,.379,404)
    # Hold the handkerchief up against the nose through both spasms.
    # The source hand reached behind the cheek as the head ducked.
    from modern8_contact import plant
    from modern8_watch import align
    N=nose(a)
    path=[]
    import cast_geo8 as G
    import numpy as np
    original,_,_,curls=G.glove(2,False,"Right")
    # Sweep the paper around the knuckles. Sample both ends of the
    # squeeze so the index and thumb do not emerge through the folds.
    xs,ys,zs=np.vstack([curls[0]*(1.-g)+curls[1]*g for g in (.171,.471)]).T
    def canopy(x,y):
        return min(-.031,float(np.min(zs+((x-xs)**2+(y-ys)**2)/.049))-.0043)
    centre=V((.111,.017,canopy(.111,.017)))
    frames=skin_frames(a,"Head")
    for i,m in enumerate(frames):
        f=i+1
        t=H.keyed([(1,.0),(13,.0),(18,.42),(21,1.),(51,1.),(58,.89),(68,.0)],f)
        distance=H.keyed([(1,.113),(18,.056),(19,.041),(21,.019),(26,.008),(31,.021),(37,.01),(53,.017),(67,.193)],f)
        local=Quaternion((.0,1.,.0),-.094)@Quaternion((1.,.0,.0),1.607)
        path.append((f,m@(N+V((.0,-distance,-.012))-local@centre),t))
    plant(a,"Right",path,[(1,(.589,.893,1.081)),(21,(.486,1.011,1.095)),
                       (37,(.448,1.001,1.113)),(59,(.536,.911,1.061)),(87,(.687,.879,1.219))])
    inherited=glove_space(a)
    def angle(f):
        pressed=frames[f-1].to_quaternion()@Quaternion((.0,1.,.0),-.094)@Quaternion((1.,.0,.0),1.607)
        t=H.keyed([(1,.0),(13,.0),(18,.63),(21,1.),(56,1.),(68,.0)],f)
        return inherited[f-1].to_quaternion().slerp(pressed,t)
    hand=align(a,"Right",angle)
    # One sheet folded under fingers. Points flex separately at each punch.
    fold=empty("8 Thin tissue")
    fasten(fold,hand,centre)
    fibre=M("8 Thin paper",(.663,.685,.616),rough=.819)
    for j in range(2):
        def tissue(u,v):
            x=centre.x+(v-.406)*.142-.011*j+.0071*sin(u*8.1+v)
            y=centre.y+(u-.531)*(.153-.017*v)+.005*sin(17.*u+v*3.1)*v
            corner=.021*(1.-v)**4+.019*u**5+.023*(1.-u)**6
            z=min(canopy(x,y),-.048+corner+.014*cos(7.31*v+u*3.1))
            depth=.0026*sin(u*23+.84*j)*cos(v*6.)+.0021*sin(7.*u+j)-.003*j
            return x-centre.x,y-centre.y,z-centre.z+depth
        profile("Tissue",fibre,tissue,36,32,fold,.00052)
    key(fold,"scale",[(1,(.981,1.,1.)),(15,(1.,1.,1.)),(27,(.967,.979,.91)),
        (42,(.953,.976,.937)),(71,(1.,1.,1.)),(98,(.978,.993,1.)),(131,(.962,.975,.917))])
    visitor=actors["extra0"]
    for ob in visitor["meshes"]:ob.hide_render=True
    skirt=W.cloth("8 Knife pleat",(.034,.029,.041),(.126,.071,.093))
    def pleat(t,v):
        s=min(1.,v/.71)
        q=max(.0,(v-.71)/.29)
        z=.123+.412*s+.167*q
        r=.175+.029*v-.063*q+.012*cos(t*tau*21.)*(1.-q)
        y=1.862+.113*s+.132*q
        radius=.179+.115*s-.156*q
        return (-.34+r*sin(t*tau),y-(radius+.013*sin(t*tau*21.))*cos(t*tau),z-.018*q*cos(t*tau))
    profile("Skirt",skirt,pleat,128,38,None,.004)
    for x in (-.421,-.219):
        sphere("8 Heel",(x,1.82,.104),.086,rubber(),(.61,.756,1.583))
        sphere("8 Shoe",(x,1.756,.052),.077,rubber(),(.826,1.614,.654))



def folded_hands(spec,x):
    # Hands kept above the visitor's knees as she flinches and sits back.
    spec["reach"]=[]
    for sign,side in ((1,"Left"),(-1,"Right")):
        q=1 if sign==1 else 0
        spec["reach"].append(dict(bone=side+"ForeArm",keys=[
            [1,[x+sign*.145,1.954,.706],1.],[28,[x+sign*.152,1.963,.71],1.],
            [51,[x+sign*.143,1.918,.786+.033*q],1.],
            [68,[x+sign*.145,1.917,.78+.052*q],1.],
            [88,[x+sign*.159,1.892,.751],1.],[121,[x+sign*.163,1.899,.706],1.],
            [147,[x+sign*.156,1.864,.783],1.]]))


def shawl(x):
    # Borrowed wool on top of the visitor's hospital clothes.
    blanket=W.cloth("8 Tartan",(.047,.022,.023),(.119,.063,.057),thread=.0047)
    gold=W.cloth("8 Fringe",(.379,.194,.076),(.474,.428,.161))
    soot=W.cloth("8 Weave",(.019,.018,.014))
    def crease(u,v):
        q=u*2.-1.
        edge=abs(q)**5
        spread=(.259+.027*v)
        flutter=.0091*sin(q*17.+v*13.)+.0046*cos(q*39.-v*9.)
        d=min(1.,v/.492)
        slope=max(0.,(v-.37)/.63)
        y=2.232-.565*sin(1.571*d)+.142*edge+flutter+.031*slope*cos(q*16.)
        z=.609-.183*edge*(1.-slope)+.016*cos(q*8.)+flutter-.509*slope
        return (x+q*spread-.018*cos(q*11.)*slope,y,z)
    ob=profile("Visitor wrap",blanket,crease,98,82,None,.005)
    ob.data.materials.append(gold)
    ob.data.materials.append(soot)
    for poly in ob.data.polygons:
        i,j=poly.index%98,poly.index//98
        if i%26 in (6,7,8) or j%19 in (5,6,7):poly.material_index=2
        if i%26 in (4,10) or j%19 in (4,9) or j in (79,81):poly.material_index=1
    for j in range(37):
        p=V(crease(j/36.,1.))
        wire("8 Tassel",[p,p+V((.001,.004,-.019)),p+V((.006*sin(j),.014,-.026))],.0029,gold)
    for side in (-1,1):
        p=x+side*.103
        sphere("8 Overshoe",(p,1.794,.055),.092,rubber(),(.817,1.623,.589))
        sphere("8 Ankle",(p,1.853,.123),.091,rubber(),(.757,.921,1.221))


def areca():
    hide("leaf","stem","pot")
    soil=M("8 Earth",(.051,.026,.019))
    pot=M("8 Terra",(.237,.081,.046),rough=.817)
    p=V((-2.194,2.303,.0))
    rail("8 Planter",[(*p.xy,z,r,r) for z,r in [(0.,.122),(.276,.171),(.279,.185),(.31,.184),
          (.316,.167),(.292,.161)]],pot,32)
    cylinder("8 Earth",.166,.018,(*p.xy,.293),soil,28)
    rng=Random(449)
    stems=M("8 Stalk",(.051,.101,.031))
    for i in range(14):
        direction=i*2.39
        c=rng.uniform(.164,.353)
        h=rng.uniform(.372,.917)
        tilt=V((cos(direction),sin(direction),0.))
        xaxis=U.cross(tilt)
        def stem(q):
            return p+U*(.292+h*q-.178*q*q)+tilt*c*q*q
        wire("8 Palm stem",[stem(t/16) for t in range(17)],.0031,stems)
        green=M("8 Palm "+str(i%4),(.027+.011*(i%4),.091+.024*(i%4),.031+.007*(i%4)),rough=.381)
        for j in range(12):
            seed=.443+.045*j
            side=1 if j%2 else -1
            def blade(u,v):
                bend=(2.*v-1.)*sin(u*pi)
                return stem(seed)+xaxis*u*side*(.111-.036*seed)+U*(.093*u-.061*u*u+.018*bend)+tilt*(.091*u+.024*bend)
            profile("Palm leaf",green,blade,7,3,None)


def ribbon(head,lip,first,n,mat):
    # Successive rings leave the actor at their own time. They follow one
    # continuous gravitational arc until they spread into the tile spots.
    rings=6*n
    segs=9
    samples=[]
    for i in range(rings+1):
        t=i/6
        p=head[first+int(t)-1]@lip
        q=head[first+int(t)]@lip
        start=p.lerp(q,t-int(t))
        u=.5-.5*cos(tau*t/n)
        velocity=V((.139+.103*sin(t*.513)+.044*sin(t*2.78),-1.106-.791*u+.15*sin(t*.859),-.43-.634*u))
        samples.append((start,velocity))
    def at(f):
        for i,(p,v) in enumerate(samples):
            k=i/6
            elapsed=f-first-k
            t=max(0.,elapsed/30.)
            center=p+v*t-U*(4.904*t*t)
            along=(v-U*9.809*t).normalized()
            right=along.cross(V((1.,0.,0.))).normalized()
            up=right.cross(along)
            swell=sin(pi*i/rings)**.53
            r=(.014+.0043*cos(i*.48+1.31*t)+.0014*sin(i*3.51))*(1.-min(.619,t*1.441))*swell
            r*=max(0.,1.-max(0.,sin(i*.426+.43))*t*4.83)
            r*=max(0.,1.-max(0.,cos(i*.881))*t*3.61)
            r*=min(1.,max(0.,(elapsed+.25)*3.99))
            if center.z<.004:r=0.
            for j in range(segs):
                a=tau*j/segs
                yield center+r*(right*cos(a)+up*sin(a))
    faces=[(i*segs+j,i*segs+(j+1)%segs,(i+1)*segs+(j+1)%segs,(i+1)*segs+j)
          for i in range(rings) for j in range(segs)]
    ob=H.mesh_from("8 Pour",list(at(first-1)),faces,mat,True)
    ob.shape_key_add(name="Cast-off")
    for f in range(first,first+n+17):
        k=ob.shape_key_add(name=str(f),from_mix=False)
        for v,p in zip(k.data,at(f)):v.co=p
        key(k,"value",[(f-1,0.),(f,1.),(f+1,0.)])
    key(ob,"hide_render",[(1,True),(first,False),(first+n+17,True)])



def guard(s):
    slate(s,"cctv","The admissions office has stopped calling numbers. The ceiling recorder catches a heel knock a bin over, a fall among spent tickets and a power cut.",
        [(1,"ventilator rattle and tinny set in corner"),(22,"cloth brushes throat"),(32,"muffled cry"),
         (54,"shoe sole scuffs"),(66,"boot catches wastebasket"),(78,"basket clatter"),
         (84,"dry paper rattles against metal"),(96,"knees strike the floor"),(109,"stifled rasp"),
         (127,"distant door thumps"),(146,"hard fall"),(154,"vending compressor cuts out"),(161,"total signal loss")])
    s["scan8"].update(loss=161,camera="WAIT 02",wear=.967,pickup=.426,strain=98)
    s["vhs"]["signal_loss"]=161
    s.update(light_scale=.138,ambient_scale=.021)
    # Keep the original stumble and retime the knees and impact so the
    # failure of the monitor comes AFTER the fall.
    clip="Strangled_and_Fall_Forward"
    s["clips"]=[{"clip":clip,"from":0,"to":112,"speed":1.25},
       {"clip":clip,"from":112,"to":186,"speed":1.91,"blend":0},
       {"clip":clip,"from":186,"to":224,"speed":1.257,"blend":0}]
    act(s,13,"gasp",[(1,.14),(17,.27),(31,.84),(42,.46),(57,.62),(73,.94),(99,.77),(114,.86),
                 (127,.92),(136,.78),(149,.31),(169,.06)],
             [(1,-.13,.361),(24,.37,.13),(42,.76,.34),(66,-.29,.68),(91,.73,-.68),(119,.37,.59),
               (138,-.61,.32),(157,-.39,-.89)],
             shirt="linen",cut="short04",footfall="body",long_tail=True,
             blink=[16,32,41,57,79,91,115,136,144],lids=[(144,.31),(151,1.),(185,1.)],
             gripR=[(1,.17),(27,.33),(59,.54),(83,.38),(122,.41),(142,.24),(158,.13)],
             gripL=[(1,.29),(27,.29),(64,.41),(98,.31),(128,.24),(146,.16),(175,.17)])
    pose(s,"Head","y",[(1,31),(22,9),(38,-18),(59,-13),(81,29),(94,-6),(113,-14),(122,-7),(145,-21)])
    pose(s,"Head","x",[(1,2),(19,-7),(38,-9),(54,-5),(97,2),(126,4),(145,1)])
    # One foot rolls onto its outer edge, then the other leg unbends.
    pose(s,"LeftUpLeg","x",[(1,0),(144,0),(149,-.61),(153,-1.62),(157,-2.3),(161,-2.11)])
    pose(s,"LeftLeg","x",[(1,0),(146,0),(151,-1.8),(154,-4.5),(157,-8.23),(161,-7.11)])
    pose(s,"RightLeg","x",[(1,0),(146,0),(151,-1.45),(155,-4.7),(157,-5.92),(161,-4.83)])
    mark(s,[(1,(-1.886,-2.357,2.444),(.037,.781,.719)),
        (185,(-1.886,-2.357,2.444),(.037,.781,.719))],33.5,0.,-2.43,451)


def checkroom(scene):
    hide("dm_mag","dm_coat","dm_bin","dm_bead","dm_tpost","dm_tdisp","dm_tv",
         "vend_glow","dm_cool_bottle","dm_cool_neck","dm_cool_cups")
    # A barred door has a patch of light at its base. The outside noise
    # stops and the light under the door changes just before the fall.
    for obj in scene.objects:
        if obj.type=="LIGHT" and obj.name.startswith("wtube"):
            if obj.name.startswith("wtube2"):
                obj.data.color=(.539,.741,.761)
            else:
                obj.hide_render=True
    sign=M("8 Red display",(.281,.015,.008),emit=(1.,.127,.061),emit_strength=1.87)
    enamel=M("8 Black letters",(.017,.018,.014),rough=.416)
    card=M("8 Cards",(.516,.427,.261),rough=.816)
    pole=M("8 Queue pole",(.053,.076,.089),metal=.514,rough=.339)
    box("8 Now serving",(.813,.093,.329),(-.851,2.511,1.344),enamel,.026)
    print_on("8 Now","N O W    S E R V I N G",(-.845,2.458,1.447),.051,card)
    print_on("8 Number","-   -   -",(-.851,2.462,1.311),.206,sign)
    glow(sign,[(1,1.6),(64,1.83),(101,.24),(107,1.61),(151,1.93),(153,.0)])
    # The dispenser and the last unwound tail of ticket stock.
    cylinder("8 Weight",.15,.029,(1.128,.276,.016),pole,27)
    rod("8 Rail",(1.128,.276,.031),(1.128,.276,1.083),.026,pole)
    red=M("8 Dispenser",(.317,.024,.013),rough=.589)
    box("8 Tickets",(.217,.189,.223),(1.128,.276,1.117),red,.048)
    box("8 Lip",(.135,.027,.021),(1.128,.183,1.087),enamel,.006)
    def spool(u,v):
        top=min(1.,v/.66)
        extra=max(0.,(v-.66)/.34)
        return (1.127+.074*(u-.5)+.037*sin(v*17.)-.06*extra,.161-.13*top+.06*sin(v*13.)-.43*extra,
                1.089-1.081*top+.007*cos(22*v)*extra)
    profile("Unwound roll",card,spool,4,73,None,.0006)
    rng=Random(197)
    for i in range(46):
        x,y=rng.uniform(-.736,1.567),rng.uniform(-.868,1.175)
        slip=empty("8 Ticket",(x,y,.00139+i*.000041))
        slip.rotation_euler.z=rng.uniform(-1.38,1.38)
        box("8 Queue slip",(.099,.073,.00071),(0.,0.,0.),card,0.,parent=slip)
        print_on("8 No",str(143+i),(0.,0.,.00051),.027,enamel,(0,0,0),slip)
        if (x+.19)**2+(y+.38)**2<.116 and i%2==0:
            key(slip,"location",[(1,tuple(slip.location)),(145,tuple(slip.location)),
                (148,(x-.023,y-.056,.015)),(157,(x-.074,y-.143,.0024))])
    # The cane-shaped lip and ribs are what the shoe catches at the start
    # of the first side step. Cylindrical bin rolls off the far edge.
    litter=empty("8 Waste",(-.709,1.339,0))
    bucket=rail("8 Bin",[(.119,0,z,r,r) for z,r in [(.003,.003),(.003,.119),(.276,.128),
         (.283,.13),(.301,.128),(.296,.119),(.018,.11),(.018,.003)]],
       M("8 Buffed",(.217,.234,.227),metal=.481,rough=.362),38)
    bucket.parent=litter
    for z,r in ((.013,.119),(.263,.128),(.291,.131)):
        ring("8 Seam",(.119,0,z),r,.005,pole,parent=litter)
    key(litter,"rotation_euler",[(1,(0.,0.,0.)),(63,(0.,0.,0.)),(67,(0.,-.116,0.)),(74,(0.,-.737,.065)),
         (78,(.012,-1.582,.064)),(81,(-.018,-1.426,.083)),(85,(0.,-1.573,.095)),
         (92,(0.,-1.592,.096)),(117,(0.,-1.574,.123))])
    key(litter,"location",[(1,(-.709,1.339,0.)),(64,(-.709,1.339,0.)),(78,(-.752,1.318,.014)),
        (85,(-.78,1.296,.012)),(103,(-.814,1.243,.015)),(121,(-.817,1.22,.013))])
    for i in range(13):
        f=69+i%9
        start=V((-.596+rng.uniform(-.057,.043),1.338+rng.uniform(-.051,.033),.251-i*.011))
        end=V((rng.uniform(-1.483,-1.201),rng.uniform(1.021,1.555),.024))
        wad=L.ball("8 Scrap",.029,start,card,1)
        for v in wad.data.vertices:
            v.co*=rng.uniform(.641,1.241)
        key(wad,"location",[(1,start),(65,start),(f,(-.724,start.y,.254)),
            (f+7,(-1.121,start.y,.171)),(f+12,end), (f+15,(end.x-.022,end.y,.049)),
            (f+20,(end.x-.067,end.y,.024))])
        key(wad,"rotation_euler",[(f,(0.,0.,0.)),(f+20,(2.,-5.91,.614))])
    face=bpy.data.objects["vend_front"]
    glow(face.active_material,[(1,.636),(64,.729),(152,.683),(155,.0)])
    bounce((1.916,1.716,1.042),(.214,.933,.633),(1.,.348,.184),
       [(1,14.),(68,16.),(139,16.),(152,17.),(154,.0)],.471)
    bounce((.419,1.247,2.466),(-.14,.941,.757),(.891,1.,.919),
        [(1,59.),(84,47.),(113,27.),(134,34.),(159,22.),(161,1.)],.736,True)
    bounce((-1.853,-.349,1.329),(-.446,.951,.771),(.491,.741,.925),142.,.818,True)
    bounce((.081,-1.63,.719),(-.158,.243,.162),(.951,.626,.318),[(1,8.),(124,8.),
               (128,28.),(134,19.),(155,13.),(160,.0)],.366)



def clockface(tid,n):
    hide("wclock")
    minute={"sy_vomiting":52,"sy_sneezing":8,"sy_organ_failure":59}[tid]
    hour={"sy_vomiting":11,"sy_sneezing":9,"sy_organ_failure":9}[tid]
    sec={"sy_vomiting":36,"sy_sneezing":44,"sy_organ_failure":47}[tid]
    c=V((-1.7,2.569,2.15))
    ink=M("8 Clock hands",(.027,.032,.034))
    face=M("8 Clock dial",(.624,.592,.456))
    rod("8 Clock",c,c+V((0,.029,0)),.161,rubber(),45)
    ring("8 Trim",c,.146,.005,steel(),V((0.,1.,0.)),facets=45)
    rod("8 Dial",c,c+V((0,-.0019,0)),.144,face,45)
    for i in range(12):
        a=tau*i/12
        d=V((sin(a),0,cos(a)))
        rod("8 Index",c+d*.108+V((0,-.003,0)),c+d*.139+V((0,-.003,0)),.0041,ink,7)
    for t,l,w in ((hour/12.+minute/720.,.078,.0053),(minute/60.+sec/3600.,.108,.0041)):
        d=V((sin(tau*t),0.,cos(tau*t)))
        rod("8 Hand",c+V((0,-.005,0)),c+d*l+V((0,-.005,0)),w,ink)
    pointer=empty("8 Tick",c+V((0,-.012,0)))
    rod("8 Second",(0,0,-.037),(0,0,.133),.0023,M("8 Scarlet",(.271,.013,.008)),parent=pointer)
    for k in range(n//30+1):
        for f in (1+30*k,29+30*k):
            pointer.rotation_euler.y=tau*(sec+k)/60
            pointer.keyframe_insert("rotation_euler",frame=f)

