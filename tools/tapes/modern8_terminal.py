"""Lab 3 through the partition. A red mismatch replaces the paired traces.
The technician hits the raised cut-out. Only the warning flasher stays on.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","From the inspection door. The signatures split apart and the cabinet throws a red mismatch warning. A hand slams the raised cut-out and kills the CRT.",
         [(1,"very faint CRT whine and mains transformer"),(21,"key chatter"),(37,"short relay"),
          (58,"heavy solenoid"),(60,"error tone"),(63,"warning buzzer starts"),
          (77,"intake of breath as he steps away"),(89,"shoe twists and cloth stretches"),
          (106,"palm slams desk switch, relays release"),(108,"CRT clicks off with falling pitch"),
          (112,"cut-out latch returns"),(118,"ragged breath"),(138,"rubs forehead"),
          (151,"tiny groan"),(168,"hum of warning lamp")])
    s.update(fx={},props={},light_scale=.337,ambient_scale=.057)
    s["scan8"].update(wear=.947,strain=106,pickup=.897)
    s["set_opts"].update(tube_e=16.,desk_lamp=False)
    s.pop("reach",None)
    act(s,10,"dread",[(1,.134),(17,.241),(28,.147),(54,.279),(64,.627),(77,.901),
          (94,.733),(108,.917),(122,.798),(138,.637),(156,.834),(185,.596)],
         [(1,-.143,-.317),(22,.313,-.243),(44,.49,-.16),(61,.394,.089),(78,-.394,.661),
          (89,-.732,.11),(99,-.84,-.513),(107,-.336,-.816),(112,-.567,-.488),
          (128,-.273,.264),(156,.597,-.157),(177,.318,-.541)],
         shirt="oxford",lived=True,wear=.73,tuck=True,tie=False,cut="short02",pocket=True,
         gripL=[(1,.159),(49,.261),(67,.29),(81,.23),(92,.191),(102,.118),
          (107,.076),(112,.109),(122,.169),(137,.197),(162,.251),(184,.187)],
         gripR=[(1,.307),(31,.129),(43,.267),(68,.257),(78,.261),(98,.199),
               (128,.174),(161,.217),(184,.149)],
         blink=[11,29,49,57,63,78,83,91,102,112,119,132,136,149,155,163,173,182])
    pose(s,"Head","y",[(1,-7),(35,-11),(61,-24),(71,-26),(81,-14),(95,7),(108,14),
                     (117,-1),(132,12),(149,-8),(179,7)])
    pose(s,"Head","x",[(1,-8),(22,-16),(49,-3),(63,-13),(76,-7),(88,1),(101,8),(110,12),
                    (123,3),(142,-8),(151,1),(168,1),(182,-3)])
    mark(s,[(1,(-.794,-1.63,1.62),(-1.328,.626,1.364)),
         (18,(-.928,-1.391,1.596),(-1.417,.618,1.258)),
         (34,(-1.067,-1.251,1.566),(-1.499,.666,1.215)),
         (48,(-1.297,-1.126,1.437),(-1.694,.778,1.207)),
         (57,(-1.381,-1.072,1.367),(-1.821,.841,1.196)),
         (65,(-1.412,-1.051,1.352),(-1.887,.902,1.209)),
         (76,(-1.429,-1.041,1.338),(-1.867,.882,1.193)),
         (86,(-1.389,-1.027,1.349),(-1.327,.601,1.353)),
         (98,(-1.282,-1.07,1.394),(-1.118,.442,1.311)),
         (106,(-1.186,-1.016,1.38),(-1.256,.341,1.213)),
         (115,(-1.251,-1.084,1.272),(-1.193,.44,1.242)),
         (125,(-1.382,-1.151,1.25),(-1.328,.571,1.277)),
         (142,(-1.578,-1.166,1.297),(-1.394,.619,1.329)),
         (156,(-1.723,-1.19,1.331),(-1.272,.657,1.314)),
         (171,(-1.824,-1.219,1.384),(-1.235,.683,1.334)),
         (185,(-1.936,-1.298,1.453),(-1.293,.701,1.304))],
         [(1,42),(18,49),(36,44),(53,58),(61,75),(74,89),(83,61),(92,34),
          (105,39),(119,34),(142,43),(163,51),(178,46),(185,39)],.0037,1.054,768)


def keyboard(loc,angle,body,ink):
    unit=empty("8 Keyboard",loc)
    unit.rotation_euler.z=angle
    box("8 Deck",(.448,.173,.034),(0.,0.,.018),body,.008,parent=unit)
    box("8 Insert",(.424,.151,.022),(.0,.0,.031),ink,.006,parent=unit)
    rng=Random(17)
    for i in range(17):
        for j in range(6):
            if j==0 and i in range(3,11):continue
            x=-.186+i*.0223+.0046*(j%2)+.013*(i>13)
            y=-.056+.0214*j+.006*(j==5)
            box("8 Key",(.02,.018,.014),(x,y,.044),body,.004,(9.,0.,0.),unit)
            if i in (5,7,10) and j in (1,2,3):continue
            box("8 Legend",(.005,rng.uniform(.002,.005),.002),(x-.004,y+.004,.0518),ink,.0006,parent=unit)
    box("8 Space",(.164,.019,.016),(-.043,-.056,.042),body,.003,parent=unit)
    return unit


def terminal():
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(("ws_","seq_","sequencer")):
            ob.animation_data_clear()
            ob.hide_render=True
    plastic=M("8 Frame",(.436,.402,.337),rough=.361)
    plastic2=M("8 Yellowed keys",(.362,.329,.256),rough=.313)
    iron=M("8 Cabinet",(.082,.094,.103),rough=.494,metal=.461)
    ink=M("8 Black ink",(.012,.014,.018),rough=.539)
    wiremat=M("8 Old leads",(.041,.042,.037),rough=.447)
    glass=M("8 Smoked glass",(.002,.011,.009),rough=.21,spec=.538)
    acid=M("8 P31",(.052,.361,.146),emit=(.146,1.,.473),emit_strength=1.891)
    dim=M("8 Grid",(.008,.083,.047),emit=(.023,.347,.129),emit_strength=.711)
    err=M("8 Red lamp",(.461,.017,.004),emit=(1.,.051,.007),emit_strength=3.7)
    alert=M("8 Red LCD",(.429,.023,.009),emit=(1.,.048,.009),emit_strength=1.867)
    van=M("8 White warning",(.721,.624,.431),emit=(1.,.938,.743),emit_strength=2.2)
    screen=empty("8 CRT",(-1.977,1.114,.918))
    screen.rotation_euler.z=.369
    box("8 Foot",(.369,.376,.046),(0.,0.,.024),plastic2,.016,parent=screen)
    box("8 Sides",(.561,.432,.456),(0.,.011,.272),plastic,.041,parent=screen)
    box("8 Black bezel",(.491,.091,.364),(0.,-.169,.281),iron,.026,parent=screen)
    box("8 Gasket",(.467,.037,.352),(.0,-.201,.281),ink,.017,parent=screen)
    # Curved glass and all internal mark lines sit on the same bowed surface.
    def face(x,h,d=.0):
        return x,-.233+.146*x*x+.173*h*h-d,.281+h
    profile("CRT",glass,lambda u,v:face((u-.5)*.451,(v-.5)*.337),39,29,screen)
    for x in (.161,.188,.212):
        rod("8 Adjust",(x,-.211,.074),(x,-.218,.074),.0097,iron,10,parent=screen)
    print_on("8 Model","D T   /   1 4",(-.168,-.206,.074),.021,ink,parent=screen)
    for i in range(10):
        for side in (-1.,1.):
            box("8 Slit",(.009,.229,.007),(.279*side,.039,.25+.017*i),ink,.003,parent=screen)
    # No camera cuts. Turning the sweep off removes its source of illumination.
    traces=empty("8 Match")
    traces.parent=screen
    for x in range(-8,9):
        wire("8 Grid",[face(.024*x,.019*j,.001)for j in range(-6,7)],.00042,dim,traces,False)
    for j in range(-6,7):
        wire("8 Grid",[face(.024*x,.019*j,.001)for x in range(-8,9)],.00042,dim,traces,False)
    print_on("8 Header","FILE    03        /        VERIFY",(0.,-.238,.415),.029,acid,parent=traces)
    print_on("8 Instrument","REF       2                         SIGNAL",(.0,-.238,.146),.019,acid,parent=traces)
    for i in range(2):
        points=[]
        for j in range(164):
            t=j/164
            scale=.017*(.31+1.61*cos(7.6*t+i)**2)
            y=.057-.111*i+scale*(sin(26.*t+2*i*t)+.681*cos(84.*t+3*i*t))
            points.append(face((t-.5)*.404,y,.0023))
        wire("8 Signature",points,.00182,acid,traces,False)
    cursor=box("8 Sweep",(.003,.002,.204),(0.,-.241,.288),acid,.001,parent=traces)
    for f in range(1,60):
        cursor.location.x=.399*(.5-(59-f)%39/39.)
        cursor.keyframe_insert("location",frame=f)
    key(traces,"scale",[(57,(1.,1.,1.)),(58,(0.,0.,0.))])
    danger=empty("8 Warning")
    danger.parent=screen
    box("8 Face",(.423,.003,.293),(0.,-.237,.279),alert,.001,parent=danger)
    box("8 Reversed",(.405,.003,.216),(0.,-.241,.274),ink,.001,parent=danger)
    print_on("8 Fault","MISMATCH",(0.,-.244,.322),.071,van,parent=danger)
    print_on("8 Fault","HOLD   FILE   03",(0.,-.244,.225),.036,van,parent=danger)
    key(danger,"scale",[(59,(0.,0.,0.)),(60,(1.,1.,1.)),(106,(1.,1.,1.)),(107,(0.,0.,0.))])
    # A phosphor afterimage collapses towards the centre.
    flash=box("8 Shutdown",(.397,.003,.286),(0.,-.244,.279),van,.001,parent=screen)
    key(flash,"scale",[(106,(0.,0.,0.)),(107,(1.,1.,.297)),(108,(.74,1.,.016)),
                       (109,(.04,1.,.019)),(111,(0.,0.,0.))])
    crt=lamp("8 Spill","POINT",(-1.832,.643,1.204),(.231,.864,.449),1.,.237)
    intensity(crt,[(1,8.),(28,9.),(57,10.),(58,0.),(59,0.),(60,11.9),(105,11.),(107,17.),
                   (109,.612),(110,0.)])
    key(crt.data,"color",[(1,(.17,.821,.473)),(57,(.17,.821,.473)),
               (60,(1.,.041,.011)),(105,(1.,.021,.009)),(107,(.961,.813,.548))])
    keyboard((-1.72,.588,.914),.434,plastic2,ink)
    # Rear leads, cable strain relief and electrical cabinet.
    for i in range(4):
        x=-2.478+i*.047
        wire("8 Cord",[(-1.791,.63,.926),(-2.211,.68,.921),(-2.313,1.076,.938),
          (x,1.229,.958),(x,1.417,1.183),(x,1.481,1.386)],.0063,wiremat)
    box("8 Socket",(.065,.712,.176),(-2.548,1.297,1.396),plastic,.009)
    for i in range(4):
        box("8 Plug",(.061,.084,.089),(-2.489,1.052+i*.126,1.391),wiremat,.017)
    for i in range(3):
        box("8 Rack",(.517,.681,.246),(-2.211,1.882,1.054+.251*i),plastic2,.014)
        box("8 Control",(.023,.513,.117),(-1.947,1.891,1.068+.251*i),iron,.005)
        for j in range(5):
            sphere("8 Output",(-1.93,1.687+.02*j,1.081+.251*i),.007,err)
    glow(err,[(1,.073),(57,.06),(59,4.),(72,.23),(78,3.),(96,.26),(101,5.),(107,0.)])


    # The red cut-out extends over the edge of the worktop within easy reach.
    boss=M("8 Knurled plastic",(.431,.013,.003),rough=.461)
    yellow=M("8 Safety yellow",(.766,.389,.017),rough=.57)
    silver=M("8 Brushed steel",(.372,.353,.318),rough=.318,metal=.638)
    box("8 Clamp",(.318,.209,.035),(-1.369,.211,.946),silver,.007)
    box("8 Cutout housing",(.286,.189,.121),(-1.333,.218,1.024),iron,.018)
    box("8 Caution",(.274,.015,.085),(-1.333,.122,1.024),yellow,.005)
    print_on("8 Escutcheon","CUT   OFF",(-1.333,.111,1.024),.041,ink)
    axis=V((-1.267,.241,1.082))
    rod("8 Foot",axis,axis+U*.019,.061,ink,29)
    rod("8 Foot",axis+U*.013,axis+U*.034,.038,silver,26)
    keycap=empty("8 Cut-out",axis)
    rod("8 Collar",(0.,0.,.008),(0.,0.,.04),.041,boss,26,parent=keycap)
    rod("8 Top",(0.,0.,.038),(0.,0.,.058),.061,boss,36,parent=keycap)
    ring("8 Moulded edge",(0.,0.,.056),.058,.004,boss,parent=keycap)
    key(keycap,"location",[(1,axis),(105,axis),(106,axis-U*.021),
                           (110,axis-U*.021),(113,axis-U*.008),(118,axis-U*.011)])
    box("8 Strap",(.034,.143,.175),(-1.358,.217,.862),silver,.005)
    for i in range(4):
        sphere("8 Screw",(-1.438+.222*(i%2),.112,.999+.051*(i//2)),.006,silver,(1.,.44,1.))
    # File cards and the motion of a pencil dislodged by the desk blow.
    paper=M("8 Carbon copy",(.649,.614,.469),rough=.895)
    gold=M("8 Painted yellow",(.631,.296,.034),rough=.536)
    for j in range(3):
        pad=empty("8 Job sheet",(-1.676+j*.152,.084-j*.164,.916+j*.003))
        pad.rotation_euler.z=.512-.37*j
        box("8 Pad",(.237,.298,.003),(0.,0.,0.),paper,.001,parent=pad)
        print_on("8 Header","FILE   03   /   REVIEW",(-.002,.117,.003),.014,ink,(0.,0.,0.),pad)
        for i in range(9):
            box("8 Rule",(.184,.00091,.0007),(.007,.084-i*.022,.002),iron,0.,parent=pad)
    pencil=empty("8 Pencil")
    rod("8 Pencil",(-.084,0.,0.),(.091,.0,.0),.0062,gold,7,parent=pencil)
    rod("8 Point",(.091,.0,.0),(.108,.0,.0),.0062,paper,7,.0009,pencil)
    rod("8 End",(-.092,.0,.0),(-.073,.0,.0),.007,iron,8,parent=pencil)
    key(pencil,"location",[(1,(-1.591,-.163,.929)),(105,(-1.591,-.163,.929)),
         (108,(-1.578,-.184,.951)),(111,(-1.571,-.19,.925)),(114,(-1.567,-.206,.931)),
         (118,(-1.566,-.213,.923)),(136,(-1.556,-.246,.921))])
    key(pencil,"rotation_euler",[(1,(.0,.0,-.617)),(105,(.0,.0,-.617)),(109,(2.,.053,-.75)),
                (114,(3.147,-.039,-.794)),(138,(8.,.0,-.865))])


def warning():
    red=M("8 Alarm lens",(.421,.007,.003),emit=(1.,.024,.002),emit_strength=.019)
    iron=M("8 Iron",(.061,.067,.068),rough=.41,metal=.643)
    wall=M("8 Wall enamel",(.118,.16,.159),rough=.481)
    gold=M("8 White letters",(.716,.702,.54),rough=.641)
    steel=M("8 Steel",(.34,.316,.281),metal=.642,rough=.493)
    # Elevated beacon beyond the raised cut-out.
    pos=V((-1.971,1.487,1.47))
    mast=V((-1.971,1.487,.92))
    rod("8 Stalk",mast,pos,.017,steel)
    rod("8 Turntable",pos,pos+U*.028,.067,iron,25)
    rod("8 Alarm",pos+U*.028,pos+U*.107,.057,red,25)
    sphere("8 Top",pos+U*.107,.057,red,(1.,1.,.41))
    for i in range(6):
        x=.059*cos(i*tau/6)
        y=.059*sin(i*tau/6)
        rod("8 Cage",pos+V((x,y,.02)),pos+V((x,y,.112)),.0021,iron,6)
    for z in (.031,.067,.112):
        ring("8 Cage",pos+U*z,.06,.0021,iron)
    # A broad moving beam grazes his face every cycle.
    bulb=lamp("8 Warning bulb","POINT",pos+V((.104,-.167,.067)),(1.,.013,.002),0.,.132,shadow=False)
    beam=lamp("8 Rotator","SPOT",pos+U*.067,(1.,.024,.003),1.,.084,spot=79,shadow=False)
    pulse=[]
    wash=[]
    for f in range(1,186):
        theta=(f-66)*tau/39.
        v=.0 if f<60 else .071+.929*max(0.,cos(theta))**3
        pulse.append((f,v))
        wash.append((f,v*28.9))
        aim(beam,pos+V((cos(theta-.81),sin(theta-.81),-.09)))
        beam.keyframe_insert("rotation_euler",frame=f)
    glow(red,[(f,5.*v) for f,v in pulse])
    intensity(bulb,wash)
    intensity(beam,[(1,0.),(58,0.),(60,146.),(185,182.)])
    # Narrow slit of an observation door close to the operator. The
    # foreground slides clear without ever passing through the glass.
    for x in (-2.393,-.536):
        box("8 Door rail",(.064,.056,2.316),(x,-.799,1.193),iron,.009)
    box("8 Sill",(1.912,.123,.089),(-1.455,-.793,.831),steel,.006)
    box("8 Back door",(.944,.127,2.278),(-.398,3.917,1.139),wall,.014)
    box("8 Light",(.476,.041,.449),(-.398,3.832,1.568),iron,.009)
    print_on("8 No entry","03",(-.398,3.803,1.609),.236,gold)
    box("8 Bar",(.816,.061,.073),(-.398,3.816,1.083),steel,.016)
    for i in range(2):
        x=.56+i*.051
        rod("8 Support",(x,3.862,0.),(x,3.862,2.7),.016,iron)
    for i in range(5):
        y=-.21+i*.61
        box("8 Locker",(.49,.582,.576),(-2.326,y,2.201),wall,.011)
        box("8 Face",(.042,.568,.527),(-2.071,y,2.193),iron,.013)
        box("8 Pull",(.074,.039,.138),(-2.034,y-.184,2.057),steel,.013)


def direct(tid,s,scene,actors,n):
    terminal()
    warning()
    bounce((.223,-.739,1.881),(-.723,.578,1.388),(.292,.559,.956),33.,.617,True)
    bounce((-1.034,1.384,1.804),(-.881,.481,1.269),(.337,.724,.857),39.,.378,True)
    bounce((-1.443,-.431,1.341),(-1.233,.368,1.241),(.791,.831,.956),6.,.441)
    keylamp=lamp("8 Task","AREA",(-1.973,.102,1.904),(.983,.813,.536),12.,.616)
    aim(keylamp,(-.913,.621,1.124))
    intensity(keylamp,[(1,27.),(56,23.),(59,4.),(65,27.),(104,21.),(107,.214),(116,.17)])
    focus(scene,[(1,2.35),(25,1.967),(49,2.016),(68,1.993),(76,1.976),(84,1.827),
           (98,1.589),(106,1.257),(114,1.31),(122,1.817),(159,2.039),(184,2.191)],4.637)
    exposure(scene,[(1,-.321),(31,-.415),(64,-.466),(72,-.879),(94,-.363),
             (107,-.411),(117,.158),(139,.322),(151,.089),(178,.197)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    collar_fit(a,-.006)
    head=skin_frames(a,"Head")
    origin=a["arm"].data.bones["Head"].head_local*a["scale"]
    for side in ("Left","Right"):
        if side=="Left":
            path=[(1,(-1.376,.443,.986),1.),(42,(-1.378,.419,.988),1.),
              (68,(-1.379,.428,.989),1.),(76,(-1.344,.417,1.059),.924),
              (82,(-1.227,.416,1.386),.0),(91,(-.989,.312,1.48),.0),
              (100,(-1.127,.21,1.421),1.),(104,(-1.179,.242,1.209),1.),
              (105,(-1.182,.241,1.166),1.),(106,(-1.179,.242,1.146),1.),
              (110,(-1.179,.241,1.146),1.),(113,(-1.178,.239,1.191),.986),
              (118,(-1.081,.243,1.378),.761),(124,(-.873,.271,1.494),0.)]
            guides=[(1,(-1.209,.227,1.089)),(74,(-1.164,.317,1.064)),
              (99,(-.906,.149,1.307)),(112,(-.963,.102,1.263))]
            grip=[(1,1.),(73,1.),(81,.0),(93,.0),(101,1.),(112,1.),(124,0.)]
        else:
            path=[]
            for j in range(1,84):
                x=-1.471-.017*sin(j*.193)
                y=.679+.013*cos(j*.181)
                z=.993+.011*cos(j*.993)
                strength=H.keyed([(1,1.),(76,1.),(83,0.)],j)
                path.append((j,(x,y,z),strength))
            guides=[(1,(-1.302,.945,1.016)),(69,(-1.319,.941,1.087))]
            grip=[(1,1.),(74,1.),(83,0.)]
        # Catch the temples on recoil, including the second hand after
        # the power cut. Keep both hands outside the head through the
        # final turn, even when their silhouettes coincide in profile.
        sign=1. if side=="Left" else -1.
        hold=[(1,0.),(78,0.),(84,.916),(86,1.),(90,1.),(94,0.),(116,0.),
              (121,.786),(125,1.)] if side=="Left" else [(1,0.),(79,0.),(85,1.)]
        poses=[]
        guide=[]
        contact=[]
        drive=[]
        for j,m in enumerate(head):
            f=j+1
            amt=H.keyed(hold,f)
            off=V((.111*sign,-.081+.009*cos(j*.143),.147+.014*sin(j*.179)*sign))
            rot=Quaternion(V((0.,1.,0.)),-pi*.5-sign*.21)@Quaternion(U,.106*sign)
            p=m@(origin+off-rot@V((.084,.0,.0)))
            base=V(H.keyed([(q,k) for q,k,_ in path],f))
            gain=H.keyed([(q,w)for q,_,w in path],f)
            shoulder=a["bp"][side+"Arm"][j]
            elbow=V(H.keyed(guides,f))
            preferred=shoulder+m.to_quaternion()@V((sign*.171,-.179,-.071))
            weight=gain+(1.-gain)*amt
            target=base.lerp(p,amt/max(weight,.0001))
            if side=="Left" and (89<f<100 or 117<f<126):
                # The two ends of this movement are on opposite sides of
                # his cheek. Pass outside the ear and round the brow on both
                # journeys, without moving the downward strike or the switch.
                travel=H.keyed([(90,(.139,-.087,.064)),
                    (91,(.172,-.108,.067)),(92,(.203,-.146,.079)),
                    (93,(.202,-.201,.096)),(94,(.168,-.251,.114)),
                    (95,(.124,-.289,.128)),(96,(.092,-.319,.134)),
                    (97,(.077,-.367,.137)),(98,(.076,-.419,.144)),
                    (99,(.08,-.465,.15)),(117,(.069,-.373,.078)),
                    (118,(.105,-.301,.083)),(119,(.151,-.234,.086)),
                    (120,(.19,-.184,.086)),(121,(.202,-.149,.084)),
                    (122,(.189,-.129,.078)),(123,(.168,-.109,.072)),
                    (124,(.147,-.092,.067)),(125,(.131,-.086,.062))],f)
                target=m@(origin+V(travel))
                weight=1.
            contact.append((f,tuple(target),weight))
            guide.append((f,tuple(elbow.lerp(preferred,amt))))
            drive.append((f,max(amt,H.keyed(grip,f))))
            prop=Quaternion(U,pi-.08)@Quaternion(V((1.,0.,0.)),pi if side=="Left" else .0)
            poses.append(prop.slerp(m.to_quaternion()@rot,amt))
        plant(a,side,contact,guide)
        target=empty("8 "+side+" guide")
        target.rotation_mode="QUATERNION"
        c=a["arm"].pose.bones[side+"Hand"].constraints.new("COPY_ROTATION")
        c.owner_space=c.target_space="WORLD"
        c.target=target
        key(c,"influence",drive)
        for j,m in enumerate(glove_space(a,side)):
            q=poses[j]
            q=q@m.to_quaternion().inverted()@a["mats"][side+"Hand"][j].to_quaternion()
            if q.dot(target.rotation_quaternion)<0.:q.negate()
            target.rotation_quaternion=q
            target.keyframe_insert("rotation_quaternion",frame=j+1)

