"""End of visiting hours. Four different walks, one ordinary paper clock
and an increasingly compromised account of what happened beside the cots."""
from modern8_bed import *


def prepare(tid,s):
    s.update(fx={},light_scale=.429,ambient_scale=.138)
    s["set_opts"].update(tube_e=17.,flicker=.07,dead_b=True)
    if tid=="sy_skin_lesions":
        slate(s,"vhs","The visitor asks for a slow turn and films the answering glance too late, getting a clearer view of her marked elbow than her face.",
            [(1,"clock escapement and a distant answer call"),(19,"soft shoes on the spot"),
             (48,"cotton brush"),(68,"camera thumbwheel"),(93,"one heel turns on the lino"),
             (118,"the clock ticks behind her"),(143,"strained intake"),(161,"switch at the camera")])
        s["scan8"].update(strain=69,pickup=.861,wear=.94)
        act(s,17,"weak",[(1,.41),(31,.21),(54,.61),(79,.39),(88,.56),(111,.18),(131,.37),(147,.61),(169,.38)],
            [(1,.69,-.61),(17,.59,-.21),(31,.19,-.67),(49,.11,-.86),(71,-.19,-.83),(84,.49,-.12),
             (109,.61,-.33),(131,.48,-.31),(147,.89,.04),(162,.03,-.064)],
            outfit="ward",cut="ponytail01",standing=True,footfall=True,tight_collar=True,
            blink=[17,36,48,71,93,113,137,151],gripL=[(1,.26),(29,.37),(43,.13),(62,.42),(105,.14),(131,.25),(168,.43)])
        pose(s,"Head","x",[(1,4),(28,-11),(45,4),(69,-8),(83,7),(129,-7),(149,-14),(169,7)])
        pose(s,"Head","z",[(1,14),(26,19),(47,9),(77,18),(92,-4),(131,9),(144,19),(155,12),(169,4)])
        s["reach"]=[dict(bone="LeftForeArm",keys=[
            [1,[-.429,.05,.927],0.],[49,[-.422,-.062,.931],0.],[58,[-.49,-.064,1.107],.79],
            [66,[-.543,-.048,1.112],1.],[73,[-.565,-.043,1.096],1.],[81,[-.598,-.032,1.06],.891],
            [93,[-.459,.017,1.048],0.]])]
        mark(s,[(1,(-.233,-1.357,1.537),(-.67,.057,1.342)),
            (31,(-.121,-1.159,1.494),(-.766,-.156,1.479)),(51,(-.004,-.927,1.242),(-.631,.026,1.142)),
            (76,(-.072,-.718,1.188),(-.621,.01,1.054)),(97,(-.199,-.694,1.209),(-.872,-.004,1.143)),
            (118,(-.37,-.973,1.476),(-.85,.103,1.426)),(139,(-.492,-1.012,1.593),(-.776,.091,1.494)),
            (151,(-.446,-1.028,1.549),(-.848,.098,1.487)),(170,(-.393,-.942,1.326),(-.664,.048,1.137))],
            [(1,44),(32,46),(42,37),(75,53),(94,43),(112,32),(132,39),(149,47),(169,46)],.0038,.693,176)
    elif tid=="sy_abscesses":
        slate(s,"vhs","Her free hand loses a dressing. A visitor keeps filming from the empty bed as she turns the other palm over to find the raised marks.",
            [(1,"open wrapper crinkles"),(22,"packet folds against fingers"),(33,"paper tears away"),
             (44,"one hard recoil and a shoe squeak"),(51,"dressing touches floor"),(64,"two sleeves rub"),
             (83,"shallow breath"),(118,"finger pads test the raised skin"),(137,"short shiver")])
        s["scan8"].update(grab=38,strain=55,pickup=.963)
        act(s,6,"pain",[(1,.23),(29,.55),(42,.89),(54,.65),(72,.47),(91,.71),(116,.67),(133,.91),(148,.518)],
            [(1,.23,-.74),(27,.31,-.91),(39,.89,-.57),(48,.61,-.47),(68,.16,-.26),(101,-.16,-.62),(133,.57,-.76),(148,.44,-.63)],
            outfit="ward",cut="afro01",standing=True,footfall=True,tight_collar=False,
            blink=[11,38,42,57,73,104,129,139],
            gripR=[(1,.624),(20,.65),(31,.563),(36,.079),(49,.13),(65,.61),(94,.36),(119,.53),(138,.24)],
            gripL=[(1,.21),(25,.16),(39,.11),(69,.21),(84,.37),(99,.16),(113,.48),(128,.31),(146,.56)])
        pose(s,"Head","x",[(1,-14),(27,-9),(41,-11),(62,8),(75,-6),(110,1),(127,5),(138,14),(150,7)])
        pose(s,"Head","z",[(1,8),(28,-6),(47,8),(66,15),(104,4),(130,-6),(143,6),(149,2)])
        pose(s,"LeftHand","y",[(1,0),(54,4),(76,17),(97,-7),(111,2),(121,16),(136,21),(150,7)])
        pose(s,"Spine","x",[(1,3),(35,2),(68,-4),(101,1),(119,-4),(141,8),(150,3)])
        mark(s,[(1,(-.704,-.863,1.016),(-.851,-.201,.887)),
              (24,(-.536,-.776,.938),(-.828,-.174,.82)),(38,(-.33,-.724,.888),(-.753,-.128,.721)),
              (49,(-.117,-.791,1.116),(-.536,.216,1.074)),(67,(.034,-.712,1.384),(-.44,.311,1.382)),
              (89,(.16,-.493,1.579),(-.328,.39,1.316)),(110,(.297,-.12,1.606),(-.227,.354,1.265)),
              (130,(.261,-.069,1.566),(-.201,.37,1.26)),(149,(.302,-.038,1.501),(-.217,.346,1.231))],
              [(1,48),(17,49),(37,35),(49,29),(65,33),(89,46),(105,41),(131,44),(149,46)],.0037,1.314,544)
    elif tid=="sy_systemic_inf":
        slate(s,"vhs","She stumbles through the visitor curtain. The recorder hits a trolley, takes the weight of one outstretched hand and spins free.",
            [(1,"oxygen pump wheezes"),(28,"a step catches on a curtain hem"),(43,"small metal rings rattle"),
             (61,"heel skids"),(79,"sleeve drags over bar"),(99,"recorder crosses support rail"),
             (112,"palm hits the recorder"),(117,"camera latch snaps"),(126,"trolley strike"),(136,"tape drops to the floor")])
        s["scan8"].update(strain=42,grab=112,loss=132,pickup=1.046,wear=1.193)
        act(s,15,"dread",[(1,.56),(27,.81),(46,.66),(57,.77),(71,.42),(95,.91),(107,.63),(114,.97),(132,.39)],
            [(1,.48,.22),(23,-.33,.21),(38,-.61,-.11),(56,-.09,-.54),(78,.49,-.47),(99,.17,.11),(111,.05,-.09),(136,-.48,-.66)],
            outfit="ward",cut="braid01",standing=True,tight_collar=True,footfall=True,
            blink=[7,26,49,62,84,96,107,115,131],
            gripR=[(1,.37),(29,.81),(51,.23),(89,.78),(129,.41)],
            gripL=[(1,.31),(34,.52),(63,.71),(83,.29),(96,.42),(108,.08),(113,.29),(119,.64),(134,.51)])
        pose(s,"Head","z",[(1,-19),(28,16),(47,19),(58,-26),(79,-21),(92,11),(106,7),(114,3),(128,-17)])
        pose(s,"Head","x",[(1,3),(25,-8),(45,5),(62,12),(83,-8),(91,4),(101,5),(114,-4),(129,9)])
        s["reach"]=[dict(bone="LeftForeArm",keys=[
            [1,[-.13,.98,1.109],0.],[91,[.21,-.637,1.383],0.],
            [101,[-.237,-1.276,1.254],.89],[108,[-.278,-1.455,1.371],1.],
            [113,[-.296,-1.542,1.367],1.],[117,[-.397,-1.596,1.172],1.],
            [124,[-.536,-1.437,1.011],.78],[137,[-.352,-1.371,.893],.19]])]
        mark(s,[(1,(-.923,-.807,1.24),(-.586,1.31,1.209)),(28,(-.829,-.807,1.286),(-.606,1.213,1.267)),
             (48,(-.707,-.877,1.319),(-.628,.502,1.182)),(69,(-.548,-1.127,1.243),(-.578,-.153,1.291)),
             (87,(-.413,-1.385,1.416),(-.516,-.556,1.379)),(103,(-.317,-1.579,1.413),(-.446,-.94,1.341)),
             (111,(-.296,-1.642,1.371),(-.364,-1.127,1.349)),(115,(-.33,-1.697,1.319),(-.463,-1.23,1.331)),
             (122,(-.651,-1.863,.977),(-.857,-1.281,1.583)),(132,(-.921,-2.111,.358),(-.593,-1.622,.116)),
             (140,(-.948,-2.069,.094),(-.574,-1.62,.581))],
             [(1,38),(22,39),(54,34),(78,29),(96,23),(112,22),(125,27),(138,22)],.0052,1.72,611)
    else:
        neuro(s)



def neuro(s):
    slate(s,"vhs","A therapist follows three attempts at the yellow line. The subject brushes an empty folding chair aside and buckles before the operator can get around it.",
            [(1,"measured tick in the assessment room"),(18,"shoe shuffles off the line"),
             (34,"brief startled breath"),(71,"another wrong step"),(93,"sharp neck jerk"),(103,"chair leg drags"),
             (116,"spine catches"),(132,"metal against paint"),(158,"stumble"),
             (171,"both knees hit"),(181,"second impact on elbows"),(193,"a withheld breath runs out")])
    s["scan8"].update(grab=173,strain=93,wear=.97)
    s["set_opts"].update(tube_e=23.,win_emit=.89,bed=[.94,1.15])
    s["clips"]=[dict(clip="Elderly_Shaky_Walk",loops=2,speed=1.59,accumulate=True,keep=True,**{"from":0,"to":68}),
               dict(clip="Electrocuted_Fall",speed=1.49,blend=9,**{"from":0,"to":152})]
    s["jerks"]["frames"]=[12,33,48,64,78,92,101]
    s["jerks"]["bones"].update(Head=9,RightArm=11,LeftArm=8,Spine02=6)
    act(s,9,"dread",[(1,.13),(23,.51),(43,.29),(69,.58),(88,.34),(101,.79),(132,.62),(157,.89),(184,.41),(197,.54)],
        [(1,-.28,-.86),(28,-.11,-.93),(46,.64,-.17),(61,.22,-.74),(78,-.13,-.83),(98,.36,.21),(128,.59,.45),(154,-.41,.63),(172,-.22,-.51),(193,.63,-.13)],
        outfit="ward",cut="ponytail01",standing=True,tight_collar=True,footfall="body",
        blink=[6,18,34,42,53,71,84,99,109,120,132,159,168,181,195],
        gripR=[(1,.23),(27,.56),(43,.41),(61,.78),(79,.41),(98,.27),(129,.68),(154,.19),(183,.36)],
        gripL=[(1,.34),(58,.47),(89,.14),(98,.38),(114,.27),(135,.53),(159,.24),(178,.16)])
    pose(s,"Head","x",[(1,7),(23,12),(34,6),(46,-11),(53,9),(82,8),(97,-7),(126,-4),(154,11),(168,4),(186,-6),(198,2)])
    pose(s,"Head","z",[(1,-11),(36,11),(46,21),(82,4),(91,-7),(108,6),(151,-22),(163,-17),(177,12),(191,21)])
    # The last heel travels in a separate, slower arc than the wrists.
    # Settle onto both elbows. One brief twitch remains after contact.
    for bone,axis,bend in [("RightUpLeg","x",-8.95),
          ("RightUpLeg","y",19.85),("RightUpLeg","z",-20.15),("RightLeg","x",-52),
          ("RightLeg","z",-33.49),("RightFoot","z",-25.47),
          ("Spine01","x",15),("LeftArm","y",-15),
          ("RightArm","y",10),("Head","y",8)]:
        late=3 if "Leg" in bone else 0
        pose(s,bone,axis,[(1,0),(178+late,0),(184+late,bend*.48),(191+late,bend),
                          (195+late,bend*(.986 if late else .944)),(200,bend)])
    pose(s,"LeftUpLeg","x",[(1,0),(181,0),(186,-4.1),(189,-3.42),(194,-3.318),(200,-3.37)])
    s["reach"]=[dict(bone="LeftForeArm",keys=[
         [1,[.09,1.241,.899],0.],[75,[-.192,.732,.918],0.],
         [91,[.027,.721,.889],.4],[101,[.162,.75,.935],1.],[109,[.14,.759,.937],1.],
         [128,[.225,.756,1.019],.84],[136,[.237,.739,1.046],.36],[148,[.013,.601,.841],0.]])]
    mark(s,[(1,(.399,-1.319,.723),(-.283,1.257,.693)),(28,(.423,-1.16,.641),(-.313,1.13,.439)),
            (43,(.329,-1.047,.856),(-.306,1.052,1.071)),(69,(.268,-.964,1.121),(-.395,.766,1.348)),
            (81,(.256,-.945,1.066),(-.383,.672,1.366)),(107,(.247,-.977,1.126),(-.242,.786,1.224)),
            (128,(.298,-1.072,1.209),(-.29,.768,1.24)),(158,(.377,-1.187,1.27),(-.397,.633,1.247)),
            (169,(.139,-1.291,1.353),(-.52,.471,1.114)),(177,(-.071,-1.522,1.443),(-.864,.055,.671)),
            (187,(-.319,-1.823,1.274),(-.929,-.487,.237)),(200,(-.571,-1.81,.948),(-1.053,-.607,.212))],
           [(1,32),(34,47),(54,41),(73,42),(99,38),(125,35),(157,31),(173,27),(188,29),(198,34)],.0039,.758,274)


def clockwork(start,n,minute=21):
    hide("clock")
    at=(-1.,2.156,2.05)
    tread=M("8 Bakelite",(.037,.041,.034),rough=.32)
    stock=M("8 Dial",(.413,.395,.29))
    rust=M("8 Seconds",(.347,.027,.012))
    rod("8 Clock case",(-1.,2.193,2.05),at,.171,tread,54)
    rod("8 Dial",at,(-1.,2.143,2.05),.154,stock,56)
    for i in range(60):
        u=i*tau/60.
        l=.022 if i%5==0 else .009
        rod("8 Seconds",(-1.+.143*sin(u),2.141,2.05+.143*cos(u)),(-1.+(.143-l)*sin(u),2.141,2.05+(.143-l)*cos(u)),.0023,tread,6)
    for i in range(12):
        u=i*tau/12.
        print_on("8 Numeral",str(i or 12),(-1.+.102*sin(u),2.141,2.05+.102*cos(u)),.026,tread)
    for length,amount,width in [(.072,pi*(start+minute/60.)/6,.009),(.105,tau*minute/60.,.005),(.13,0.,.002)]:
        anchor=empty("8 Hands",(-1.,2.131,2.05))
        anchor.rotation_euler.y=amount
        box("8 Pointer",(width,.003,length),(0,-.006,length*.414),tread if amount else rust,parent=anchor)
        if not amount:
            key(anchor,"rotation_euler",[(f,(0,tau*(55+(f-1)//30)/60,0)) for f in range(1,n+1)])
    sphere("8 Pin",(-1.,2.12,2.05),.009,tread)



def package(a,n):
    """Paper foil packet. Prefer the same grip matrix throughout, including
    on release where it carries the wrist momentum in a tumbling arc."""
    frame=empty("8 Dressing")
    paper=cotton("Paper backing",True)
    ink=M("8 Dressing ink",(.044,.123,.098))
    white=M("8 Tear strip",(.462,.508,.438))
    box("8 Folded paper",(.106,.142,.004),(.036,.041,0.),paper,.0019,(.0,.0,.0),frame)
    for x in (-.014,.086):
        box("8 Edge crimp",(.008,.14,.005),(x,.04,0),white,.002,parent=frame)
    for sign in (-1,1):
        print_on("8 Gauze","GAUZE",(.051,.068,sign*.0026),.014,ink,(0,0 if sign>0 else 180,0),frame)
        for j in [0,1,2]:
            box("8 Sizes",(.038+j*.006,.002,.0008),(.058,.039-.007*j,sign*.0024),ink,.0002,parent=frame)
    mats=glove_space(a)
    for f,m in enumerate(mats[:33],1):
        bpy.context.scene.frame_set(f)
        m.translation+=a["root"].delta_location
    origin=Matrix.Translation((.084,-.041,-.052))@Matrix.Rotation(1.176,4,"Y")
    grip=[m@origin for m in mats[:33]]
    start=grip[-1]
    p0=start.translation
    q0=start.to_quaternion()
    vel=(p0-grip[-4].translation)*10.
    frame.rotation_mode="QUATERNION"
    prev=None
    for f in range(1,n+1):
        if f<=33:
            p=grip[f-1].translation
            q=grip[f-1].to_quaternion()
        else:
            u=(f-33)/30.
            resting=Quaternion((.0,.0,1.),-.63)
            t=min(1.,u/.532)
            p=p0+(vel+V((.151,-.137,.0)))*u+V((.039*sin(8.1*u),.023*sin(9.*u),-3.375*u*u))
            q=Quaternion((.1,-.4,.7),u*6.41)@q0.slerp(resting,t*t)
            if p.z<.021 or f>50:
                p=V((p0.x+.143+.04*exp(-u*4),p0.y-.097,.012+.01*exp(-4.*u)*abs(sin(u*28.))))
                q=resting
        if prev and prev.dot(q)<0:q.negate()
        frame.location=p
        frame.rotation_quaternion=prev=q
        frame.keyframe_insert("location",frame=f)
        frame.keyframe_insert("rotation_quaternion",frame=f)


def side_chair():
    seat=empty("8 Folding visitor chair")
    seat.delta_location.x=-.047
    blue=M("8 Navy vinyl",(.026,.064,.087),rough=.49)
    metal=steel()
    box("8 Seat",(.398,.443,.051),(0,0,.421),blue,.023,parent=seat)
    box("8 Back",(.398,.043,.176),(0,.187,.794),blue,.019,(.047,0,0),seat)
    for x in (-.192,.192):
        wire("8 Rear support",[(x,.177,.007),(x,.061,.401),(x,.186,.873)],.013,metal,seat)
        wire("8 Frame",[(x,-.179,.007),(x,.076,.401),(x,-.129,.648),(x,-.108,.666),(x,.192,.666)],.013,metal,seat)
        rod("8 Armrest",(x,-.133,.666),(x,.164,.666),.024,blue,parent=seat)
        for y in (-.179,.177):
            sphere("8 Chair ferrule",(x,y,.014),.018,rubber(),parent=seat)
    rod("8 Rear rail",(-.19,.183,.877),(.19,.183,.877),.013,metal,parent=seat)
    box("8 Handle",(.296,.072,.07),(-.047,.184,.911),blue,.031,parent=seat)
    key(seat,"location",[(1,(.243,.572,.002)),(99,(.243,.572,.002)),(104,(.265,.591,.002)),
            (118,(.272,.599,.002)),(132,(.309,.655,.002)),(138,(.317,.648,.002)),(144,(.318,.648,.002))])
    key(seat,"rotation_euler",[(1,(0,0,-.127)),(99,(0,0,-.127)),(104,(-.037,.008,-.237)),
               (116,(0,0,-.210)),(126,(0,0,-.22)),(132,(.037,.029,-.1)),(137,(0,0,-.127))])



def direct(tid,s,scene,actors,n):
    bed_frame(s["set_opts"],seat=False)
    hide("dm_suction_tube","iv_line")
    if tid in ("sy_skin_lesions","sy_abscesses","ab_prion"):
        hide("curtain")
        privacy((-1.572,1.624,2.589),1.22,n,(.126,.154,.123),
                [(1,.012,.07),(61,.002,.21),(119,.004,-.27),(159,.001,.061)],4).rotation_euler.z=pi/2
    if tid=="sy_skin_lesions":
        clockwork(6,n,20)
        hide("dm_suction_tube","iv_line")
        bed_light((.3,1.88,1.8),[(1,5.),(86,8.),(119,18.),(159,9.)],(.87,.679,.457))
        bounce((.221,-.183,1.568),(-.65,.09,1.32),(.921,.491,.239),
             [(1,22.),(35,13.),(74,18.),(109,11.),(137,19.),(154,17.)],.382,True)
        bounce((-1.582,-.337,1.048),(-.681,-.035,1.157),(.331,.558,.82),17.,.72)
        bounce((-.313,-1.06,1.538),(-.727,.037,1.452),(.841,.692,.533),7.,.44)
        focus(scene,[(1,1.494),(25,1.131),(42,1.1),(67,.936),(97,1.04),(128,1.196),(154,1.217),(168,1.017)],4.89)
        exposure(scene,[(1,-.46),(39,-.39),(65,-.53),(98,-.41),(119,-.18),(136,-.262),(166,-.32)])
    elif tid=="sy_abscesses":
        clockwork(3,n,2)
        bed_light((.3,1.88,1.8),[(1,19.),(32,16.),(78,18.),(143,11.)],(1.,.739,.537))
        bounce((-1.394,-.027,1.481),(-.511,.061,.964),(.426,.572,.726),
             [(1,12.),(56,14.),(85,19.),(136,23.)],.542,True)
        bounce((.429,.237,1.911),(-.211,.248,1.283),(.986,.741,.395),
             [(1,13.),(69,23.),(88,12.),(117,18.),(131,16.)],.387,True)
        bounce((-.187,-.871,1.229),(-.611,-.103,.96),(.939,.849,.738),
             [(1,8.),(26,7.),(57,16.),(88,13.),(118,9.),(146,5.)],.414)
        focus(scene,[(1,.709),(17,.674),(29,.717),(46,.927),(68,1.141),(91,1.036),
               (111,.812),(119,.673),(142,.713)],5.3)
        exposure(scene,[(1,-.51),(27,-.382),(43,-.31),(94,-.37),(125,-.573),(145,-.296)])
    elif tid=="sy_systemic_inf":
        import modern8_hall as hall
        scene.camera.data.clip_start=.013
        privacy((-1.546,.672,2.288),1.046,n,(.093,.146,.156),
            [(1,.277,.56),(19,.154,-.71),(34,.217,-.35),(48,.084,1.914),
             (62,-.087,-1.8),(74,.117,1.227),(88,-.021,-.673),(121,.026,.51)],7)
        cart,wheels=hall.cart((-.417,-2.293,0.),-.216,1)
        hall.move_cart(cart,wheels,[(1,(-.417,-2.293,.001),-.216),(118,(-.417,-2.293,.001),-.216),
            (126,(-.378,-2.339,.002),-.164),(140,(-.289,-2.41,.001),-.113)])
        bed_light((.3,1.88,1.8),[(1,14.),(39,19.),(61,14.),(91,11.),(129,16.)],(.287,.869,.662))
        bounce((-1.287,-.418,1.509),(-.611,.955,1.351),(.308,.536,.884),
             [(1,33.),(33,27.),(69,17.),(90,9.)],.577,True)
        bounce((.446,-1.113,1.368),(-.567,-.33,1.24),(.976,.609,.351),
             [(1,13.),(46,18.),(78,14.),(99,16.),(114,22.),(132,7.)],.617,True)
        bounce((-.708,-1.897,1.069),(-.452,-1.132,1.422),(.337,.67,.69),
             [(1,26.),(79,19.),(99,13.),(111,7.),(132,.61)],.328)
        focus(scene,[(1,2.124),(33,2.038),(58,1.317),(79,1.048),(89,.819),(107,.625),(114,.326),
              (123,.687),(132,.517),(138,.884)],5.2)
        exposure(scene,[(1,-.21),(42,-.34),(51,-.14),(68,-.287),(89,-.467),(109,-.61),(116,-.79),(132,.039)])
    else:
        clockwork(10,n,20)
        side_chair()
        hide("dm_obt","dm_kidney")
        bed_light((.94,1.88,1.8),[(1,12.),(103,14.),(167,19.)],(1.,.723,.511))
        bounce((.707,.02,1.894),(-.376,.864,1.139),(.716,.824,.921),34.,.7,True)
        bounce((-1.337,.354,1.432),(-.411,.71,1.169),(.273,.727,.641),21.,.48)
        bounce((-.427,-1.292,1.269),(-.453,.443,.983),(.984,.766,.562),
                [(1,14.),(45,18.),(98,23.),(161,14.),(183,9.),(201,14.)],.661)
        focus(scene,[(1,2.774),(28,2.478),(47,2.119),(74,1.946),(97,1.826),
            (119,1.811),(159,1.915),(173,1.834),(189,1.762),(199,1.609)],6.811)
        exposure(scene,[(1,-.273),(37,-.269),(76,-.419),(113,-.287),(159,-.2),(182,.043),(197,.111)])


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a)
    if tid=="sy_skin_lesions":
        print_gown(a,"smoke","dots")
        for part in scene.objects:
            if part.parent==a["arm"] and part.name.startswith(("Pocket","Welt","Topstitch")):
                part.hide_render=True
        skin_detail(a,"Portrait",[(.067,-.064,1.576,.019,.0027),(.063,-.068,1.536,.026,.003),
              (.031,-.078,1.524,.011,.001),(-.064,-.071,1.524,.017,.0016),(-.05,-.082,1.58,.013,.0031),
              (.063,-.041,1.482,.023,.0039)],(.186,.023,.018,1.),.939)
        skin_detail(a,"Forearm",[(i*x,-y,z,r,.0025) for i in (-1,1) for x,y,z,r in [
              (.34,.026,.979,.016),(.32,.023,1.021,.024),(.29,.018,1.082,.018),
              (.307,-.051,1.069,.019),(.319,-.027,1.001,.021),(.271,.036,1.101,.017)]],
              (.184,.019,.013,1.),1.13)
    elif tid=="sy_abscesses":
        from modern8_observations import turn_under,understitch
        package(a,n)
        print_gown(a,"pearl","dots")
        turn_under(a)
        understitch(a)
        # Keep the patterned cotton between the binding strips where the
        # inner collar folds over itself as she bends to examine her hand.
        for part in a["arm"].children:
            if part.name.startswith("V ") and "underside" in part.name:
                part.hide_render=True
        skin_detail(a,"Forearm",[(.311,-.038,1.021,.029,.014),(.363,.021,.968,.026,.014),(.301,.048,1.047,.027,.012),
              (.287,-.029,1.073,.017,.009)],(.218,.036,.019,1.),.757,[(1,.04),(33,.47),(52,.86),(87,.27),(115,.614),(130,.39)])
        skin_detail(a,"Fingers",[(.381,-.044,.852,.021,.009),(.365,-.017,.812,.018,.007),
               (.348,0.,.849,.024,.012),(.341,-.047,.85,.023,.011),(.378,-.025,.875,.021,.013)],
               (.216,.031,.016,1.),1.06)
    elif tid=="sy_systemic_inf":
        print_gown(a,"iron","dots")
        skin_detail(a,"Portrait",[(-.053,-.073,1.557,.043,.003),(.061,-.063,1.551,.032,.0017)],
                (.196,.034,.031,1.),.63)
    else:
        print_gown(a,"marsh","cross")
        # Preserve the previous lead foot through the nine-frame blend
        # into the spasm. The stock transition discards the accumulated
        # stride at its first frame, then gradually puts it back.
        root=a["root"]
        for i,(x,y) in enumerate([(0.,0.),(.066,.403),(.052,.356),
                (.039,.309),(.030,.263),(.022,.216),(.019,.162),
                (.016,.104),(.011,.052),(.005,.012),(0.,0.)],86):
            root.delta_location.x=x
            root.delta_location.y=y
            for k in (0,1):root.keyframe_insert("delta_location",index=k,frame=i)
        # The hand skims above the cushion, then catches its corner.
        target=scene.objects["reach_0"]
        for f,h in [(86,0.),(88,.072),(90,.184),(92,.231),(94,.258),(96,.196),
                    (98,.117),(100,.072),(101,.065),(102,.046),(104,0.),
                    (111,0.),(114,.0025),(116,.001),(119,0.),
                    (125,0.),(128,.023),(129,.060),(130,.094),(131,.124),
                    (132,.117),(133,.069),(135,0.)]:
            target.delta_location.z=h
            target.keyframe_insert("delta_location",index=2,frame=f)

