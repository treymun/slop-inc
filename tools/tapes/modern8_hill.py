"""The crossing. A turn of the slow-motion cable silhouetted against the
last car going home. The recorder loses the point once, then finds it
again between two guy wires. The red light is kept very close to the map.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble

CAM=(.049,-2.267,1.619)
PIVOT=V((-.092,-.236,1.571))
FOCUS=V((-.277,-.873,1.414))


def line(az,el):
    a,b=radians(az),radians(el)
    return V((sin(a)*cos(b),cos(a)*cos(b),sin(b)))


def prepare(tid,s):
    slate(s,"phone","The finder comes into focus in a red torch beam. The phone searches the sky, breathes out of focus for a moment, then catches Apophis crossing between two wires above the highway.",
        [(1,"night insects, distant motorway carrying across hillside"),(5,"soft rasp of a knob"),
         (9,"stiff cable turns and clicks"),(18,"thumb slides along torch"),
         (22,"torch switch, sleeve brushes mic"),(27,"nearby female gasp in the dark"),
         (33,"knock against tripod and a tiny high ringing vibration"),
         (42,"the car below passes and recedes"),(56,"somebody whispers there"),
         (80,"foot moves on gravel"),(97,"brief wind buffets open microphone"),
         (117,"second breath intake a little way off"),(133,"distant car horn"),
         (146,"recordist quietly laughs in disbelief"),(160,"little metallic clink"),
         (168,"another person behind says wow")])
    o=gallery(s,1)
    o.update(cam_pos=CAM,scope=(-3.,4.),n_crowd=0,torches=[],
        track=((-13.75,12.51),(7.31,22.14)),rock_r=3.57,rock_s=48.,
        halo=(23.5,1.56),trail=(3.33,5.61,1.44),amb=.129,glow=.097,stars=1.217)
    s.update(light_scale=1.,ambient_scale=1.,props={},fx={},pos=(-.731,-1.041,-.019),yaw=134.)
    b=s["extras"][0]
    b.update(pos=(.662,-1.079,-.018),yaw=234.)
    s["scan8"].update(handset=96,wear=.407,pickup=1.137)
    act(s,10,"calm",[(1,.174),(28,.236),(39,.681),(57,.747),(77,.498),(121,.651),(162,.827)],
        [(1,.124,-.63),(26,.124,-.357),(35,.26,.134),(61,-.331,.31),
         (117,.0,.419),(173,.213,.471)],cut="short02",shirt="canvas",tuck=True,
         lived=True,pocket=False,gripR=[(1,.724),(9,.753),(19,.749),(24,.086),(26,.106),
           (33,.119),(57,.276),(116,.357),(153,.143),(180,.347)],gripL=[(1,.517),(55,.283)])
    pose(s,"Head","x",[(1,-7),(13,-11),(20,-9),(29,-7),(42,-21),(55,-39),
        (112,-24),(154,-21),(168,-27),(180,-37)])
    pose(s,"Head","y",[(1,-18),(24,-19),(33,-16),(46,19),(62,23),(93,14),
        (136,49),(164,31),(177,42)])
    pose(s,"Spine02","x",[(1,14),(19,16),(34,2),(51,-6),(89,-3),(171,-6)])
    pose(s,"Spine","y",[(1,-1),(28,-3),(46,-11),(93,-7),(153,-5)])
    act(b,9,"shock",[(1,.086),(17,.117),(27,.541),(43,.693),(69,.463),(108,.352),(150,.659),(168,.581)],
        [(1,-.147,-.541),(17,-.537,.06),(26,.234,.361),(51,.019,.194),(164,-.48,.51)],
        blink=[11,25,64,148],cut="ponytail01",outfit="zipper",dye=1,
        gripL=[(1,.697),(16,.784),(22,.671),(26,.72),(42,.76),(88,.61),(161,.74)],
        gripR=[(1,.537),(21,.464),(44,.086),(66,.156),(111,.486),(167,.617)])
    pose(b,"Head","x",[(1,-4),(14,-17),(20,-27),(31,-53),(41,-47),
        (55,-31),(87,-16),(145,-43),(158,-20),(169,-32),(180,-43)])
    pose(b,"Head","y",[(1,3),(12,-8),(22,16),(37,-28),(54,-27),
        (112,-16),(145,-31),(159,8),(174,-13),(180,-23)])
    pose(b,"Spine02","x",[(1,5),(26,-3),(37,-9),(93,-5),(141,-8)])
    pose(b,"Spine","y",[(1,7),(22,11),(34,17),(151,28)])
    def sky(f,x,y,z,a,b):
        p=V((x,y,z))
        return f,tuple(p),tuple(p+1.783*line(a,b))
    mark(s,[(1,CAM,(-.308,-.853,1.432)),(7,(.064,-2.303,1.59),(-.361,-.867,1.423)),
          (15,(.109,-2.327,1.551),(-.23,-.963,1.429)),(22,(.137,-2.379,1.53),(-.011,-.944,1.478)),
          (28,(.143,-2.348,1.503),(.059,-.961,1.563)),
          sky(32,.12,-2.223,1.463,-4.,4.3),sky(34,.101,-2.206,1.451,-7.,2.6),
          sky(37,.141,-2.191,1.497,-6.71,8.14),sky(46,.192,-2.153,1.511,-6.79,10.25),
          sky(54,.189,-2.131,1.513,-5.07,9.11),sky(67,.153,-2.051,1.516,-6.3,13.11),
          sky(81,.114,-1.937,1.548,-4.9,16.1),sky(94,.101,-1.859,1.591,-3.36,17.78),
          sky(103,.116,-1.821,1.611,-1.61,17.37),sky(114,.098,-1.802,1.578,-1.53,18.21),
          sky(126,.083,-1.751,1.576,1.,18.43),sky(137,.041,-1.724,1.542,3.95,18.25),
          sky(149,.024,-1.891,1.514,4.31,13.5),sky(158,.028,-2.179,1.491,4.88,12.85),
          sky(169,.03,-2.429,1.487,4.07,13.26),sky(180,.044,-2.498,1.476,2.46,13.24)],
         [(1,61),(10,64),(22,31),(32,26),(45,21),(56,23),(69,46),(82,84),
          (93,95),(105,109),(121,107),(133,64),(151,33),(169,24),(180,21)],.00261,.347,7314)


def telescope():
    hide("ap_tube","ap_leg")
    black=M("8 Benzene",(.006,.008,.011),rough=.51)
    brass=M("8 Brass",(.321,.149,.059),rough=.326,metal=.691)
    pewter=steel()
    metal=M("8 Baffled",(.037,.059,.066),rough=.39,metal=.714)
    cream=M("8 Paint",(.621,.614,.561),rough=.481)
    glass=M("8 Anti-glare",(.021,.036,.183),rough=.174,metal=.851)
    label=M("8 Engraving",(.65,.587,.446),rough=.51)
    beam=line(-4.75,15.5)
    cross=V((1.,.0,.0))
    cross-=cross.dot(beam)*beam
    cross.normalize()
    top=cross.cross(beam)
    for i in range(3):
        a=i*tau/3.+.377
        leg=V((cos(a),sin(a),.0))
        low=V((-.092,-.236,-.04))+leg*.641
        high=V((-.092,-.236,1.316))+leg*.068
        rod("8 Lower",low,high,.024,pewter)
        rod("8 Foot",low,low.lerp(high,.076),.029,black,16,.036)
        rod("8 Clamp",low.lerp(high,.486),low.lerp(high,.574),.039,black)
        rod("8 Leg",low.lerp(high,.54),high,.033,metal)
        rod("8 Brace",low.lerp(high,.47),(-.092,-.236,.387),.013,pewter)
        rod("8 Pawl",high-.032*leg,high+.061*leg,.031,brass)
    rod("8 Post",(-.092,-.236,.379),PIVOT,.024,black)
    rod("8 Head",(-.092,-.236,1.243),(-.092,-.236,1.382),.121,black)
    rod("8 Slew",PIVOT-U*.177,PIVOT,.078,metal)
    rod("8 Counter",PIVOT-.186*cross,PIVOT+.357*cross,.031,pewter)
    rod("8 Socket",PIVOT-.152*cross,PIVOT+.142*cross,.061,black)
    rod("8 Weight",PIVOT+.187*cross,PIVOT+.302*cross,.09,metal)
    def tube(d0,d1,r,m,p=PIVOT):
        return rod("8 Tube",p+d0*beam,p+d1*beam,r,m,43)
    tube(-.469,.507,.104,cream)
    tube(-.485,-.388,.109,black)
    tube(-.503,-.481,.089,metal)
    tube(-.534,-.481,.05,metal)
    tube(-.661,-.528,.035,pewter)
    tube(-.747,-.645,.041,black)
    tube(-.721,-.714,.043,brass)
    tube(-.766,-.734,.047,metal)
    tube(-.768,-.763,.027,glass)
    for i in range(3):
        tube(-.755+i*.006,-.753+i*.006,.048,black)
    tube(.378,.561,.111,metal)
    tube(.553,.577,.119,black)
    tube(.424,.429,.112,cream)
    for x in (-.254,.211):
        tube(x,x+.031,.115,metal)
        tube(x+.011,x+.014,.116,pewter)
        base=PIVOT+x*beam
        rod("8 Bolt",base+.103*top,base+.127*top,.017,pewter)
        rod("8 Nut",base+.117*top,base+.122*top,.021,brass,6)
    for x in (-.363,-.254):
        rod("8 Collar",PIVOT+x*beam,PIVOT+x*beam+.187*top,.013,black)
    tube(-.428,-.181,.031,metal,PIVOT+.18*top)
    tube(-.446,-.399,.024,pewter,PIVOT+.18*top)
    tube(-.457,-.435,.022,black,PIVOT+.18*top)
    tube(-.459,-.457,.015,glass,PIVOT+.18*top)
    # The focus knob projects to the camera operator's left.
    wire("8 Flexible shaft",[PIVOT-.522*beam,PIVOT-.537*beam-.116*cross,
            FOCUS+V((.071,.073,.027)),FOCUS+V((.041,.0,.0))],.009,metal)
    rod("8 Thread",FOCUS+.016*cross,FOCUS+.061*cross,.012,brass,19)
    knob=empty("8 Focus knob",FOCUS)
    rod("8 Wheel",(-.017,.0,.0),(.031,.0,.0),.01457,black,43,parent=knob)
    for i in range(19):
        y,z=.01437*cos(tau*i/19.),.01437*sin(tau*i/19.)
        rod("8 Knurl",(-.014,y,z),(.028,y,z),.00141,pewter if i==0 else metal,7,parent=knob)
    key(knob,"rotation_euler",[(f,(turn,.0,.0))for f,turn in DIAL])
    ring("8 Focusing mark",FOCUS+.037*cross,.016,.002,cream,(1.,.0,.0))
    return knob


DIAL=[(1,.0),(8,.277),(10,.413),(12,.341),(17,.369),(20,.18),(24,.171)]


def roadside(n):
    r=Random(7429)
    granite=M("8 Sandstone",(.243,.201,.174),rough=.891)
    pale=M("8 Mortar",(.289,.261,.196),rough=.912)
    black=M("8 Iron",(.011,.018,.027),rough=.613,metal=.17)
    ochre=M("8 Patina",(.146,.063,.036),rough=.659)
    white=M("8 Head",(.19,.181,.133),emit=(1.,.824,.571),emit_strength=4.391)
    tail=M("8 Tail",(.23,.019,.021),emit=(1.,.026,.017),emit_strength=1.467)
    red=M("8 Signal",(.22,.09,.027),emit=(1.,.04,.011),emit_strength=.617)
    glow(red,[(1,.029),(36,.021),(49,2.817),(51,2.391),(57,.023),
              (142,.016),(147,2.8),(151,2.56),(158,.028)])
    for k in range(21):
        x=-6.011+.606*k
        box("8 Parapet",(.598,.333,.577),(x,1.988,.231),granite,.012)
        box("8 Cap",(.602,.39,.134),(x,1.97,.581+.004*sin(k*4)),pale,.009)
        rod("8 Rail",(x,1.97,.64),(x,1.97,.907),.017,black)
    rod("8 Rail",(-6.18,1.97,.901),(6.37,1.97,.901),.023,black)
    # A nearby radio mast. Long lens briefly picks up a guy wire
    # silhouetted against the horizon, then drifts past it.
    x,y=9.214,46.001
    base=-3.127
    top=21.47
    for i in range(3):
        a=i*tau/3.+.236
        e=V((cos(a),sin(a),0.))
        q=V((cos(a+tau/3.),sin(a+tau/3.),0.))
        def pillar(u):return V((x,y,base+(top-base)*u))
        rod("8 Spine",pillar(0)+e*.473,pillar(1)+e*.169,.057,black)
        for j in range(19):
            t0,t1=j/19.,(j+1)/19.
            p0=pillar(t0)+e*(.473-.304*t0)
            p1=pillar(t1)+q*(.473-.304*t1)
            rod("8 Truss",p0,p1,.029,black,7)
            rod("8 Tie",p0,pillar(t0)+q*(.473-.304*t0),.021,black,7)
        if i!=2:
            box("8 Patch",(.239,.239,1.27),pillar(.91)+e*.314,ochre,.011)
    for h,fx,fy in ((.978,-41.,13.),(.882,-18.,11.),(.957,22.,1.),(.813,17.,6.)):
        a=pillar(h)
        b=V((fx,fy,-.681))
        wire("8 Guys",[a,a.lerp(b,.24)-U*.218,a.lerp(b,.67)-U*.347,b],.011,black)
    rod("8 Warning",pillar(.994),pillar(1.008),.136,red)
    lampred=lamp("8 Warning","POINT",pillar(1.007),(1.,.038,.019),4.7,.127)
    intensity(lampred,[(1,.0),(47,.0),(49,6.21),(53,6.11),(59,.0),(145,.0),(151,5.67),(159,.0)])
    # Neighbouring slopes fall off in both directions. Sodium lights carry
    # around the bend behind the crest, mixed with the cold light of homes.
    cold=M("8 Cottage",(.13,.17,.23),emit=(.319,.517,1.),emit_strength=2.911)
    amber=M("8 Sodium",(.16,.08,.04),emit=(1.,.416,.097),emit_strength=3.117)
    shrub=M("8 Oak",(.012,.018,.021),rough=.94)
    for sign in (-1,1):
        for j in range(28):
            x=(.46*j+1.94)*sign
            y=8.+.113*j+sin(1.41*j)
            height=.49+.024*j+r.uniform(.09,.97)
            rod("8 Bough",(x,y,-.67),(x,y,height),r.uniform(.029,.069),black,7)
            for k in range(3):
                sphere("8 Scrub",(x+r.uniform(-.31,.31),y+r.uniform(-.22,.22),height+.11*k),
                       r.uniform(.18,.46),shrub,(1.1,1.1,.86))
        for j in range(264):
            x=sign*j*.399
            y=78.+.41*j+3.*sin(.131*j)
            z=-2.771+.052*j+1.73*sin(.047*j+1.29*sign)+.42*cos(.14*j)
            p=V((x,y,z))
            if j%2==0:
                q=p+V((.079,r.uniform(.4,1.31),r.uniform(-.43,.79)))
                box("8 Hill",(1.31,4.,24.),q-U*12.,shrub)
            for k in range(r.choice([0,0,0,1,1,1,2,3])):
                dot=p+V((r.uniform(-.34,.34),-.737*k-1.71,r.uniform(-3.17,.31)))
                L.ball("8 Hillside",r.uniform(.029,.107),dot,r.choice([cold,amber,amber,white]),1)
    # A winding road in the deep valley, painted with pairs of headlamps.
    def road(t):
        return V((t,91.+53.*sin(.011*t+.836),-4.617-1.61*sin(t*.047)))
    for i in range(53):
        t=-130.+5.*i
        p=road(t)
        rod("8 Trace",p,road(t+5.),.317,black,7)
        if i%3==1:
            rod("8 Pole",p,p+U*4.741,.131,black,8)
            sphere("8 Moon",(p.x,p.y,p.z+4.751),.16,white,(1.6,.8,.6))
    for i in range(7):
        q=empty("8 Car")
        x=r.uniform(-113.,87.)
        speed=r.choice((-.57,.721,.81))
        key(q,"location",[(f,road(x+speed*f))for f in range(1,n+10,9)])
        for sig in (1,-1):
            sphere("8 Beam",(.06,.73*sig,.744),.162,white if speed<0 else tail,(.671,1.,.683),q)
    group=[spectator((x,y,-.067),yaw,mode,at,False,False,.113+.057*sin(x))
        for x,y,yaw,mode,at in ((-2.137,.724,191,"point",41),(-2.791,.626,146,"watch",37),
             (3.011,1.391,186,"phone",66),(-3.301,1.631,176,"phone",28),
             (3.511,.167,207,"point",69),(4.209,.918,216,"watch",93))]
    ensemble(group,n,183,4)


def finder(a,n):
    from modern8_contact import plant
    from modern8_watch import align
    seat=Matrix(((.99720,-.07326,-.01503),(.07386,.99630,.04400),
                 (.01175,-.04498,.99892))).to_quaternion()
    def axis(f):
        released=H.keyed([(1,.0),(26,.0),(36,.417),(52,1.)],f)
        q=(Quaternion((1.,.0,.0),H.keyed(DIAL,f)-released*.11)@seat
               @Quaternion(U,1.291-.34*released)
               @Quaternion((.0,1.,.0),.031+.774*released))
        # Let the fingertips trail a relaxing forearm without folding
        # through the wrist when the shoulder swings away from the knob.
        if f>24:
            along=(a["bp"]["RightHand"][f-1]-a["bp"]["RightForeArm"][f-1]).normalized()
            relax=(q@V((1.,.0,.0))).rotation_difference(along)
            weight=H.keyed([(24,.0),(32,.87),(44,1.)],f)
            q=q.slerp(relax@q,weight*max(0.,1.-.39/max(.001,relax.angle)))
        return q
    # The finger tips rest over the scalloped rim, palm facing the ground.
    path=[]
    for f in range(1,n+1):
        slip=V(H.keyed([(1,(.0,.0,.0)),(20,(.0,.0,.0)),
                (24,(-.003,.0,.018)),(29,(-.014,-.021,.083)),(33,(-.014,-.069,.069)),(37,(-.024,-.103,.024)),
                (46,(-.057,-.118,-.186)),(53,(-.066,-.118,-.299)),(72,(-.181,-.149,-.387))],f))
        w=H.keyed([(1,1.),(54,1.),(72,.437),(87,.051),(115,.0)],f)
        centre=Quaternion((1.,.0,.0),H.keyed(DIAL,f))@V((-.018582,-.090454,.046836))
        path.append((f,FOCUS+slip+centre,w))
    plant(a,"Right",path,[(1,(-.318,-1.273,1.19)),(26,(-.337,-1.256,1.171)),
       (35,(-.424,-1.327,1.134)),(45,(-.514,-1.348,1.107)),(98,(-.513,-1.267,1.09))])
    align(a,"Right",axis,[(1,1.),(47,1.),(68,.23),(83,.0)])
    plant(a,"Left",[(1,(-.803,-.686,.974),.47),(42,(-.94,-.814,1.131),.519),
        (132,(-.943,-.857,.968),.371)],[(1,(-1.04,-1.161,1.14)),(83,(-1.098,-1.081,1.131))])


def torch(a,n):
    from modern8_contact import plant
    from modern8_watch import align
    body=M("8 Torch",(.067,.091,.087),rough=.47,metal=.536)
    steel_=steel()
    black=rubber()
    diode=M("8 Red lens",(.321,.017,.006),rough=.27,emit=(1.,.021,.009),emit_strength=1.837)
    unit=empty("8 Torch")
    rod("8 Torch",(.0,-.141,.0),(.0,.109,.0),.01287,body,24,parent=unit)
    rod("8 Flare",(.0,.061,.0),(.0,.077,.0),.01287,body,24,.021,unit)
    rod("8 End",(.0,-.146,.0),(.0,-.117,.0),.022,black,21,parent=unit)
    rod("8 Rim",(.0,.069,.0),(.0,.097,.0),.021,body,21,.031,unit)
    rod("8 Cup",(.0,.096,.0),(.0,.128,.0),.031,body,21,parent=unit)
    rod("8 Lens",(.0,.127,.0),(.0,.131,.0),.026,diode,28,parent=unit)
    rod("8 Switch",(.0,.051,.014),(.0,.051,.024),.009,black,14,parent=unit)
    for y in (-.129,-.092,.079,.121):
        ring("8 Ring",(.0,y,.0),.021 if y<.11 else .03,.0016,steel_,(.0,1.,.0),unit)
    spot=lamp("8 Beam","SPOT",(.0,.142,.0),(1.,.041,.015),2.17,.017,rot=(90.,.0,.0),spot=47.)
    spot.parent=unit
    scatter=lamp("8 Filament","POINT",(.0,.137,.0),(1.,.057,.019),.514,.041,shadow=False)
    scatter.parent=unit
    glow(diode,[(1,3.718),(21,3.741),(22,.031),(24,.0)])
    intensity(spot,[(1,3.837),(21,3.721),(22,.0)])
    intensity(scatter,[(1,.497),(21,.517),(22,.013),(24,.0)])
    def axis(f):
        angle=H.keyed([(1,1.333),(9,1.291),(14,1.417),(19,1.794),
             (22,2.147),(29,2.041),(53,1.617),(94,1.741),(156,2.181)],f)
        dip=H.keyed([(1,-.169),(12,-.237),(17,-.071),(22,.031),
             (37,-.547),(48,-.761),(97,-.911),(146,-.581)],f)
        return Quaternion(U,angle)@Quaternion((1.,.0,.0),dip)
    plant(a,"Left",[(1,(.216,-1.096,1.434),1.),(9,(.229,-1.085,1.459),1.),
        (18,(.257,-1.119,1.422),1.),(22,(.263,-1.127,1.387),1.),
        (33,(.324,-1.119,1.269),1.),(44,(.37,-1.142,1.111),1.),
        (82,(.341,-1.219,.969),1.),(118,(.333,-1.114,1.051),1.),
        (178,(.351,-1.185,1.233),1.)],
        [(1,(.463,-1.276,1.218)),(21,(.433,-1.317,1.191)),
         (38,(.451,-1.307,1.143)),(151,(.496,-1.351,1.119))])
    seat=Matrix(((.97793,-.18789,.09134),(.20529,.94539,-.25318),
                 (-.03878,.26634,.9631))).to_quaternion()
    mats=align(a,"Left",lambda f:axis(f)@seat)
    fasten(unit,[m@seat.inverted().to_matrix().to_4x4() for m in mats],(.084447,-.003137,.036422))
    plant(a,"Right",[(1,(.558,-.778,.981),.327),(22,(.509,-.781,1.137),.68),
        (35,(.389,-.781,1.553),.979),(47,(.329,-.496,1.636),1.),
        (57,(.347,-.427,1.733),1.),(85,(.413,-.431,1.662),1.),
        (114,(.466,-.719,1.318),.717),(139,(.586,-.786,1.283),.549),
        (154,(.549,-.774,1.251),.597),(179,(.51,-.716,1.152),.387)],
        [(1,(.693,-.753,1.098)),(35,(.668,-.617,1.373)),(51,(.608,-.61,1.494)),
         (88,(.626,-.57,1.57)),(108,(.702,-.713,1.377))])


def direct(tid,s,scene,actors,n):
    telescope()
    roadside(n)
    bounce((.69,-1.419,3.17),(.315,-.714,1.469),(.291,.486,.931),28.741,1.271)
    bounce((.11,2.367,2.97),(.172,-.919,1.454),(.327,.58,1.),56.17,1.837,True)
    bounce((-.363,-1.636,.981),(-.374,-.89,1.471),(1.,.112,.071),
       [(1,5.19),(16,4.73),(21,3.491),(22,.041),(25,.0)],.417)
    bounce((-.23,-.169,2.371),(-.264,-.871,1.531),(.277,.497,1.),
       [(1,7.317),(25,6.21),(44,2.317),(97,2.17),(164,6.976)],.619)
    # Headlamps wash across the hill behind the recorder.
    bounce((2.649,-4.961,.471),(.011,-.699,1.333),(1.,.734,.511),
       [(1,13.17),(19,47.66),(26,101.419),(33,143.371),(39,83.137),(43,57.311),
          (47,24.719),(56,.0)],1.583,True)
    focus(scene,[(1,1.527),(12,1.611),(19,1.314),(27,1.378),(34,1.947),
       (41,3.371),(47,37.14),(73,317.),(86,1871.),(92,42.),(97,4.061),
       (102,31.),(108,1326.),(127,2371.),(152,136.),(175,33.)],4.611)
    exposure(scene,[(1,.137),(19,-.316),(23,-.236),(29,.194),(44,.571),
       (61,.178),(89,.023),(98,.427),(106,.211),(129,-.029),(152,.307),(177,.421)])


def crossing(a,delay):
    """Sight along the moving point. The two observers still look down
    at the knob, then at one another, before following it across the sky."""
    aim=empty("8 Tracking")
    aim.rotation_mode="QUATERNION"
    turn=a["arm"].pose.bones["Head"].constraints.new("COPY_ROTATION")
    turn.target=aim
    turn.target_space=turn.owner_space="WORLD"
    for i,m in enumerate(skin_frames(a,"Head")):
        f=i+1
        natural=a["mats"]["Head"][i].to_quaternion()
        front=m.to_quaternion()@V((0.,-1.,0.))
        target=line(-13.75+21.06*f/180.,12.51+9.63*f/180.)
        track=front.rotation_difference(target)
        grip=H.keyed([(1,.0),(24+delay,.0),(45+delay,.67),(88,.637),
           (137,.594),(154,.36 if not delay else .57),(174,.74),(180,.81)],f)
        q=natural.slerp(track@natural,min(grip,.586/max(.001,abs(track.angle))))
        if aim.rotation_quaternion.dot(q)<0.:q.negate()
        aim.rotation_quaternion=q
        aim.keyframe_insert("rotation_quaternion",frame=f)


def postcast(tid,s,scene,actors,n):
    a,b=actors["patient"],actors["extra0"]
    collar_fit(a,-.005)
    collar_fit(b,.102)
    finder(a,n)
    torch(b,n)
    crossing(a,9)
    crossing(b,0)

