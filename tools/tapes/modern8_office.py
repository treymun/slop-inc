"""The 1997 insurance office. Monday morning, someone still at their desk
at three, and the last afternoon of work before the phones went quiet.
"""
from modern8_bed import *


def prepare(tid,s):
    s.update(fx={},light_scale=.337,ambient_scale=.082)
    if tid=="sy_coughing":
        slate(s,"vhs","A benefits officer braces one hand on the back of a swivel chair. A colleague filming the training day retreats as the chair rolls away.",
              [(1,"telephone ringing two desks away"),(12,"inward catch"),(23,"wheeze against tie"),
               (27,"palm knocks headrest"),(49,"cough one"),(57,"cough two"),(68,"ragged inhale"),
               (83,"gag audible under cough"),(90,"long cough reflected in glass"),(97,"rolling chair squeal"),
               (109,"operator recoils"),(124,"receiver lifted offscreen"),(141,"struggling to speak")])
        s["scan8"].update(strain=102,pickup=.91,wear=1.12)
        s["set_opts"].update(tube_e=39.,win_emit=1.61)
        act(s,5,"pain",[(1,.04),(15,.12),(19,.49),(29,.71),(38,.32),(45,.6),(51,1.),
             (57,.94),(68,.54),(75,.37),(81,.69),(92,.98),(106,.84),(117,.39),(133,.44),(147,.72)],
             [(1,-.37,.045),(15,-.29,.25),(24,-.45,-.09),(37,.17,.049),(55,.12,-.84),
              (69,-.42,.06),(78,-.36,.21),(96,.03,-.52),(119,-.47,-.19),(139,-.49,.18)],
             shirt="oxford",tie_clip=True,dart=True,cut="short01",footfall=True,blink=[8,23,47,57,80,89,101,120,129],
             gripL=[(1,.23),(19,.31),(25,.54),(38,.48),(47,.37),(59,.59),(77,.32),(99,.46),(138,.17)],
             gripR=[(1,.28),(15,.21),(24,.06),(35,.49),(66,.44),(87,.32),(94,.58),(108,.23),(122,.31)])
        pose(s,"Head","y",[(1,-16),(14,-4),(32,-1),(48,-12),(69,5),(78,-6),(85,-19),(111,-9),(138,-24)])
        pose(s,"Head","x",[(1,-4),(49,6),(73,-7),(83,9),(107,0),(122,-6),(135,-18),(144,-16)])
        pose(s,"Spine02","x",[(1,-2),(87,-2),(120,-3),(138,-8),(149,-6)])
        s["reach"]=[dict(bone="RightForeArm",keys=[[1,[.261,.653,.885],0],[12,[.24,.728,.922],.22],
              [22,[.237,.897,.987],.82],[27,[.227,.898,.961],1.],[49,[.217,.891,.959],1.],
              [61,[.211,.875,.957],1.],[84,[.208,.862,.956],1.],[91,[.188,.855,.951],1.],
              [98,[.136,.829,.939],.87],[105,[.173,.817,.898],.44],[121,[.198,.765,.887],.37],
              [136,[.166,.682,.867],.62],[148,[.178,.554,.854],.87]])]
        for f,p,w in s["reach"][0]["keys"]:
            if 17<=f<=98:
                p[2]+=.043
                p[1]-=.016
        mark(s,[(1,(-.78,-.623,1.143),(.201,.812,1.017)),
                (13,(-.668,-.52,1.186),(.347,.751,1.215)),(28,(-.521,-.454,1.298),(.493,.666,1.328)),
                (42,(-.456,-.431,1.327),(.537,.694,1.299)),(54,(-.472,-.532,1.252),(.479,.661,1.273)),
                (69,(-.529,-.595,1.276),(.512,.673,1.367)),(83,(-.552,-.61,1.304),(.531,.652,1.367)),
                (94,(-.694,-.685,1.358),(.426,.666,1.217)),(106,(-.861,-.832,1.273),(.342,.685,1.024)),
                (119,(-.775,-.912,1.212),(.361,.689,1.191)),(135,(-.623,-.947,1.234),(.459,.657,1.326)),
                (149,(-.509,-.923,1.267),(.534,.663,1.431))],
             [(1,31),(24,36),(43,39),(72,41),(95,38),(110,35),(127,46),(150,56)],.0057,.94,234)
        for t,p in s["cam"]["pos_keys"]:
            p[0]+=.226
            p[1]-=.198
            p[2]+=.236
        for t,p in s["cam"]["target_keys"]:
            p[2]+=.081 if t<.766 else -.034
    elif tid=="sy_insanity":
        midnight(s)
    else:
        closing(s)


def seat(path,colour=(.023,.067,.092),tilt=0.):
    """A padded stenographer's chair with freely castoring swivel and
    rubber tyres. The back is at local (0,0,.916), seat forward of it."""
    hide("och_")
    base=empty("8 Swivel")
    key(base,"location",[(k,(x,y,0.)) for k,x,y,r in path])
    key(base,"rotation_euler",[(k,(0.,0.,r)) for k,x,y,r in path])
    cloth=W.cloth("8 Tweed",colour,tuple(1.56*v for v in colour),thread=.0034)
    welt=M("8 Cord",tuple(.618*v for v in colour))
    black=rubber()
    metal=steel()
    for i in range(5):
        angle=tau*i/5
        x=.316*sin(angle)
        y=.316*cos(angle)+.284
        box("8 Castor",(.041,.342,.028),(x*.491,.284+(y-.284)*.491,.084),metal,.012,(0,0,-i*72),base)
        rod("8 Stem",(x,y,.048),(x,y,.083),.012,black,parent=base)
        for u in (-1,1):
            rod("8 Wheel",(x+.002*u,y,.034),(x+.014*u,y,.034),.033,black,23,parent=base)
        box("8 Rim",(.034,.067,.024),(x,y,.056),black,.008,parent=base)
    rod("8 Piston",(0,.284,.06),(0,.284,.421),.024,metal,parent=base)
    rod("8 Collar",(0,.284,.072),(0,.284,.24),.041,black,parent=base)
    box("8 Bowl",(.444,.44,.043),(0,.284,.412),black,.021,parent=base)
    box("8 Seat",(.475,.492,.093),(0,.28,.467),cloth,.042,parent=base)
    box("8 Spindle",(.054,.347,.051),(0,.12,.371),metal,.015,parent=base)
    rod("8 Upright",(0,-.043,.389),(0,-.043,.803),.026,metal,parent=base)
    box("8 Back",(.415,.049,.294),(0,-.037,.758),black,.021,parent=base)
    box("8 Bolster",(.445,.082,.331),(0,.006,.751),cloth,.037,parent=base)
    for i in range(8):
        x=(i-3.5)*.049
        wire("8 Flute",[(x,.021,.599),(x,.048,.661),(x,.046,.808),(x,.024,.909)],.0018,welt,parent=base)
    return base


def daychart():
    hide("memo_c")
    paper=M("8 Manila",(.65,.549,.312),rough=.872)
    ink=M("8 Dye",(.018,.02,.057))
    red=M("8 Highlighter",(.377,.047,.023))
    page=empty("8 Calendar",(-.257,1.845,1.215))
    box("8 Page",(.43,.015,.314),(0,0,0),paper,.003,parent=page)
    box("8 Heading",(.43,.003,.057),(0,-.008,.123),red,.001,parent=page)
    print_on("8 Month","M  A  R  C  H     ' 9 7",(0,-.011,.12),.041,paper,parent=page)
    for i in range(1,32):
        x=-.171+((i+4)%7)*.057
        z=.074-((i+4)//7)*.0375
        print_on("8 Date",str(i),(x,-.01,z),.023,ink,parent=page)
        if i in (3,11,13,19,28):
            ring("8 Deadline",(x,-.012,z),.019,.0015,red,V((0,1,0)),page)
    tape=M("8 Lemon",(.707,.514,.057),rough=.82)
    for idx,col in enumerate((tape,paper,tape)):
        note=empty("8 Curl",(.687+idx*.139,1.851,1.169+.054*sin(idx*1.7)))
        note.rotation_euler[1]=.147*cos(idx*1.81)
        box("8 Note",(.115,.002,.124),(0,-.003,0.),col,.001,parent=note)
        for r in range(4):
            box("8 Ink",(.084-.005*r,.001,.002),(0,-.005,.032-.014*r),ink,0.,parent=note)
        sphere("8 Pin",(0,-.009,.052),.006,red,parent=note)
    for j in range(2):
        ring("8 Coffee",(1.04-.016*j,1.311+.016*j,.7604),.0393,.00116,M("8 Ring",(.187,.079,.03)))


def office_light():
    # The daylight is broken up by real blind slats in front of a luminous bank.
    hide("win_light")
    bounce((-.007,2.568,1.883),(.212,.161,1.637),(.691,.871,1.),171.,.834,True)
    bounce((1.112,.711,1.654),(.446,.519,1.31),(1.,.713,.386),37.,.49,True)
    bounce((-.901,-.341,1.629),(.471,.684,1.314),(.811,.913,.926),49.,.684)
    bounce((-.954,.681,.979),(.214,.751,.607),(.632,.793,1.),17.,.424)


def direct(tid,s,scene,actors,n):
    if tid=="sy_coughing":
        chair=seat([(1,.109,.924,-.032),(31,.109,.924,-.032),(52,.105,.919,-.04),
              (82,.107,.884,-.092),(91,.085,.876,-.14),(102,-.097,.766,-.286),
              (124,-.265,.634,-.472),(149,-.291,.628,-.494)])
        chair.delta_location.y=.076
        daychart()
        office_light()
        focus(scene,[(1,1.59),(29,1.45),(44,1.398),(72,1.58),(91,1.73),(111,1.367),(124,1.707),(149,1.807)],4.7)
    elif tid=="sy_insanity":office_night(scene)
    else:office_evening(scene)


def cough(a,peaks,colour=(.671,.728,.766),density=86,width=.316,seed=788):
    """Backlit aerosol. Tiny points and glints on ballistic, decelerating
    paths with individual launch delays. No billboards."""
    rng=Random(seed)
    mucosa=M("8 Silhouette",(.411,.481,.496),emit=colour,emit_strength=.13,rough=.118,spec=.631)
    lit=M("8 Glint",colour,emit=colour,emit_strength=.466,rough=.11,spec=.817)
    src=nose(a)+V((0.,.024,-.043))
    mats=skin_frames(a,"Head")
    for f,power in peaks:
        for i in range(int(density*power)):
            t0=f+rng.randrange(-1,5)
            m=mats[t0-1]
            p=m@src
            a0=rng.gauss(-.07,width)
            b0=rng.gauss(-.1,width*.761)
            v=m.to_quaternion()@V((a0,-1.,b0))
            radius=rng.uniform(.00062,.00224)
            speed=power*rng.uniform(1.81,5.48)
            t1=rng.randint(11,28)
            ob=L.ball("8 Mote",1.,p,lit if i%3==0 else mucosa,1)
            ob.rotation_euler=v.to_track_quat("Z","X").to_euler()
            k=rng.uniform(1.12,2.43)
            for t in (-1,0,3,6,11,t1):
                age=max(t,0)/30.
                drag=(1.-exp(-age*3.26))*.307
                ob.location=p+v*(speed*drag)-U*(age**2*2.012)
                r=0. if t<0 else radius*(1.-t/t1)**.71
                ob.scale=(r,r,r*k)
                ob.keyframe_insert("location",frame=t0+t)
                ob.keyframe_insert("scale",frame=t0+t)


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.01)
    if tid=="sy_insanity":
        # A flat collar and rolled-in shoulder line for the front view.
        for ob in scene.objects:
            if ob.parent!=a["arm"]:continue
            if ob.name.startswith("8 Collar point"):
                for v in ob.data.vertices:
                    depth=max(0.,min(1.,(1.47-v.co.z*a["scale"])/.092))
                    v.co.x*=.821+.179*depth
                    v.co.z-=(.002+.026*depth**3)/a["scale"]
            elif ob.name.startswith("Gusset sleeve"):
                for i in range(0,48*7,48):
                    group=[ob.data.vertices[i+k] for k in range(48)]
                    center=sum((p.co for p in group),V())/48.
                    u=1.-(i/336.)**2
                    for v in group:
                        v.co=center+(v.co-center)*(1.-.143*u)
                        v.co.z-=.017*u/a["scale"]
                        v.co.x*=1.-.034*u
    if tid=="sy_coughing":cough(a,[(26,.39),(48,.82),(55,.64),(85,.88),(91,.76)])
    if tid=="sy_internal_haem":crash(a,scene,n)



def midnight(s):
    # A single violent dip. Retiming leaves the witness six beats to realise
    # what she is reading before his face fills the finder again.
    slate(s,"vhs","Returning for her bag after the late shift, a colleague gets a look at the water bill he has covered in red marker.",
        [(1,"quiet ballast and last bus going past"),(13,"breathless whisper"),(32,"fist snaps shut"),
         (48,"sharp cry"),(59,"rolling chair catches file drawer"),(67,"drawer runs to stop"),(73,"muffled gasp"),
         (82,"failing desk tube ticks"),(106,"ballast flickers"),(128,"paper tears at a single pin"),
         (149,"chair creaks"),(157,"stifled laugh"),(170,"second breath much closer")])
    s["scan8"].update(strain=64,wear=1.169,pickup=.713)
    s.update(light_scale=.197,ambient_scale=.029)
    s["set_opts"].update(scrawl=False,tube_e=19.,win_emit=.142,dead=[1,2,3],flicker=0.)
    s["clips"]=[dict(clip="Zombie_Scream",speed=speed,blend=0,**{"from":a,"to":b})
           for a,b,speed in [(0,14,.472),(14,37,.82),(37,57,.243),(57,67,.487)]]
    act(s,14,"gasp",[(1,.22),(23,.29),(39,.63),(46,.97),(66,.31),(85,.29),(141,.23),
             (151,.79),(157,.53),(162,.18),(168,.44),(173,.23),(179,.74)],
             [(1,.86,-.13),(17,-.82,.19),(34,-.34,-.31),(46,-.55,-.42),(71,.63,.31),
              (118,.79,.24),(147,-.07,-.22),(158,.16,.39),(169,-.11,.32),(179,-.06,.16)],
             shirt="midnight",tie=False,cut="short02",footfall=True,blink=[15,33,47,55,68,124,139,161],
             gripL=[(1,.128),(29,.17),(36,.89),(49,.39),(72,.89),(128,.45),(154,.32),(165,.52)],
             gripR=[(1,.71),(34,.8),(48,.17),(58,.51),(81,.41),(149,.43),(179,.59)])
    pose(s,"Head","x",[(1,-2),(25,-9),(38,-13),(58,6),(96,19),(138,2),(156,-23),(164,-29),(179,-44)])
    pose(s,"Head","z",[(1,-13),(21,-8),(40,13),(96,29),(131,-4),(157,7),(170,16),(179,12)])
    pose(s,"Spine","x",[(1,0),(37,-4),(74,6),(135,4),(159,5),(166,9),(179,23)])
    s["reach"]=[dict(bone="LeftForeArm",keys=[[1,[.43,.438,.865],.07],[34,[.381,.041,1.064],0.],
        [46,[.527,.271,.911],.21],[51,[.524,.392,.842],.78],[58,[.543,.54,.713],.72],
        [73,[.543,.561,.587],.17],[112,[.561,.442,.571],.04],[144,[.556,.431,.73],.03],
        [169,[.351,.131,.993],.28],[179,[.279,-.042,1.219],.81]])]
    mark(s,[(1,(-.057,-.859,1.433),(.018,.641,1.414)),(24,(-.073,-.748,1.469),(-.029,.626,1.431)),
            (41,(-.046,-.587,1.477),(-.033,.499,1.434)),(55,(-.111,-.686,1.423),(.212,.837,1.158)),
            (64,(-.185,-.742,1.413),(.269,.874,1.136)),(79,(-.163,-.642,1.51),(.118,1.371,1.376)),
            (96,(-.117,-.562,1.657),(-.041,1.754,1.481)),(122,(-.094,-.502,1.609),(-.068,1.758,1.438)),
            (141,(-.049,-.468,1.612),(-.052,1.649,1.458)),(153,(-.019,-.396,1.571),(-.021,1.254,1.399)),
            (161,(-.028,-.399,1.555),(.003,.744,1.494)),(171,(-.076,-.523,1.497),(.028,.531,1.467)),
            (180,(-.081,-.645,1.348),(.003,.322,1.37))],[(1,49),(35,43),(53,28),(68,27),(92,58),
            (109,73),(141,68),(155,45),(163,38),(179,34)],.0057,-1.73,794)


def scrawl():
    # A fax in thick chisel marker. The faint ruled, perforated side strips
    # still carry a supplier footer. Drawings are actual raised strokes.
    hide("memo_c","dm_pinned","cub_scrawl","dm_phone","dm_handset")
    slate=M("8 Green baize",(.032,.069,.042),rough=.82)
    paper=M("8 Thermal",(.649,.679,.542),rough=.89)
    ink=M("8 Violet",(.028,.013,.072),rough=.71)
    stamp=M("8 Water board",(.014,.124,.191))
    red=M("8 Felt",(.294,.012,.006),rough=.61)
    peg=M("8 Pins",(.583,.342,.015),rough=.203,metal=.492)
    box("8 Bulletin",(.936,.032,.814),(.012,1.796,1.429),slate,.012)
    bill=empty("8 Invoice",(.024,1.771,1.741))
    key(bill,"rotation_euler",[(1,(0.,-.039,.0)),(126,(0.,-.039,.0)),(132,(-.016,.091,.0)),
            (138,(0.,.061,.0)),(148,(0.,.097,0.)),(162,(0.,.082,.0))])
    box("8 Fax",(.784,.003,.637),(0,0,-.301),paper,0.,parent=bill)
    print_on("8 Utility","M U N I C I P A L    W A T E R         04 / 02 / 97",(.002,-.002,-.043),.024,stamp,parent=bill)
    print_on("8 Usage","ACCOUNT 123-4629             BALANCE     $    18.28",(.001,-.002,-.565),.021,ink,parent=bill)
    for u in (-1.,1.):
        for i in range(22):
            x=u*.371
            rod("8 Perforation",(x,-.001,-.019-i*.027),(x,-.002,-.019-i*.027),.0042,ink,7,parent=bill)
    for z in (-.067,-.541,-.591):
        box("8 Rule",(.682,.0003,.002),(0,-.002,z),stamp,0.,parent=bill)
    # The paper swings off the right pin around the centre one. Both side
    # pins stay in the baize. Leave a little split in the loose upper edge.
    for x in (-.302,.0,.304):
        pt=V((.024+x*cos(.039),1.763,1.741+x*sin(.039)))
        sphere("8 Thumbtack",pt,.01,peg,(1.,.572,1.))
    split=empty("8 Split")
    split.parent=bill
    split.location=(.304,-.0023,.0)
    key(split,"scale",[(126,(.0,)*3),(128,(1.,1.,.273)),(131,(1.,)*3)])
    wire("8 Tear",[(.0,.0,.0),(-.0013,0.,.004),(.001,.0,.011),(-.001,.0,.017)],.0017,slate,split,False)
    # Grid stored as pairs x,y.
    lines={"I":"0757 3730 0050","T":"0767 3037","S":"6657170604536261501001","N":"00075057",
           "W":"0710345067","A":"00274760 1353","R":"00074756544303 2350","E":"57070050 0343",
           "'":"3725","H":"0007 0353 5057"}
    rng=Random(614)
    for i,(words,size) in enumerate([("IT'S IN",.0122),("THE",.0144),("WATER",.018)]):
        y=-.183-i*.161
        for j,letter in enumerate(words):
            x=(j-len(words)*.5)*8.*size
            x+=rng.uniform(-.009,.009)
            for segment in lines.get(letter,"").split():
                p=[(x+int(seg[0])*size+rng.uniform(-.004,.004),-.004,
                    y+int(seg[1])*size+rng.uniform(-.006,.006)-.004*j)
                   for seg in (segment[k:k+2] for k in range(0,len(segment),2))]
                wire("8 Scratch",p,size*.41,red if i==2 else ink,bill,False)
    wire("8 Underline",[(-.33,-.004,-.527),(.31,-.004,-.516),(.09,-.004,-.533)],.0049,red,bill,False)
    for i in range(34):
        x=rng.choice([-.31,.216])+rng.uniform(0,.069)
        z=rng.uniform(-.34,-.263)
        wire("8 Tally",[(x,-.005,z),(x+.024,-.005,z+.061)],.0027,ink,bill,False)


def office_night(scene):
    scrawl()
    seat([(1,.665,.46,.29),(48,.665,.46,.29),(58,.692,.562,.31),
          (63,.728,.617,.354),(71,.691,.583,.369),(130,.676,.58,.371)],(.123,.041,.024))
    hide("desk_ped","win_light")
    panel=M("8 Enamel",(.145,.177,.161),rough=.389)
    box("8 Files",(.553,.589,.689),(.868,1.539,.35),panel,.016)
    for i in range(3):
        drawer=empty("8 Tray",(.867,1.229,.133+i*.221))
        box("8 Drawer",(.509,.139,.203),(0,.05,0),panel,.007,parent=drawer)
        wire("8 Pull",[(-.09,-.011,.051),(-.09,-.061,.051),(.089,-.061,.051),(.089,-.018,.051)],.008,steel(),drawer)
        if i==1:
            key(drawer,"location",[(1,(.867,1.051,.354)),(62,(.867,1.051,.354)),
              (68,(.867,1.231,.354)),(72,(.867,1.212,.354)),(84,(.867,1.224,.354))])
    bounce((.12,1.399,1.303),(.04,1.831,1.467),(1.,.636,.302),[(1,.077),(44,.073),(59,.141),
         (64,5.),(81,17.),(85,6.),(88,15.),(105,18.),(108,14.),(116,15.),(147,11.),(164,.267)],.186,True)
    bounce((-.809,.831,1.182),(-.031,.356,1.291),(.537,.832,1.),21.,.274,True)
    bounce((.929,1.161,1.636),(.239,.552,1.108),(1.,.416,.179),34.,.389,True)
    bounce((.289,-.911,1.603),(.048,.656,1.238),(.42,.593,.799),[(1,16.),(39,12.),(64,6.),
        (119,5.),(144,9.),(161,10.),(179,8.)],.41,True)
    focus(scene,[(1,1.27),(34,1.068),(58,1.046),(74,1.29),(82,1.847),
        (97,2.28),(138,2.26),(151,1.62),(161,.853),(170,.93),(179,.831)],4.49)



def closing(s):
    # The patient has just finished packing. Only one department still has
    # its lights on and there are no chairs left to sit in on this side.
    slate(s,"vhs","A man finishes packing his desk. He falls beside the last moving carton. A sheaf of invoices slips off and slowly wicks red.",
         [(1,"desk fan running somewhere in next room"),(12,"phone cut off mid-ring"),
          (25,"sharp breath"),(37,"hollow desk thump"),(49,"air forced out"),(68,"knees fold"),
          (84,"small strangled cry"),(96,"operator runs forward"),(106,"first impact on carpet"),
          (113,"carton scuff"),(117,"envelopes flutter"),(125,"second softer hit"),
          (138,"shirt rustles"),(145,"weak breath"),(160,"whispered appeal off camera")])
    s["scan8"].update(strain=107,pickup=.79,wear=1.158)
    s["set_opts"].update(tube_e=21.,dead=[0,1,2],win_emit=.681,dress=False)
    s.update(light_scale=.394,ambient_scale=.084,sway=.002)
    act(s,1,"pain",[(1,.09),(19,.18),(29,.51),(42,.93),(54,.62),(68,.97),(78,.87),
               (86,.54),(98,.78),(106,1.),(117,.69),(136,.42),(148,.61),(162,.47),(169,.21)],
               [(1,.061,-.57),(18,-.31,-.34),(35,-.69,.22),(49,-.17,.69),(74,.17,-.74),
                (89,-.37,.42),(104,-.13,.57),(119,-.26,.08),(141,-.26,.38),(155,.07,.21)],
            shirt="evening",tie=False,cut="short04",footfall="body",long_tail=True,
            blink=[14,33,45,54,67,82,98,108,118,131,147],lids=[(144,.26),(155,.2),(165,.84),(170,.91)],
            gripR=[(1,.33),(23,.27),(36,.38),(44,.66),(71,.91),(89,.73),(112,.59),(131,.51),(149,.16)],
            gripL=[(1,.23),(29,.21),(43,.63),(62,.57),(73,.79),(94,.71),(111,.81),(144,.57),(158,.28)])
    pose(s,"Head","z",[(1,-7),(23,-19),(42,6),(67,-16),(98,-18),(121,-11),(137,-6),(159,-7)])
    pose(s,"Head","y",[(1,-11),(28,-14),(53,-21),(78,-27),(99,-11),(114,-5),(129,17),(149,41),(169,54)])
    pose(s,"Spine","x",[(1,-4),(31,-3),(67,0),(124,0),(143,-2),(152,0),(167,-1)])
    pose(s,"Head","x",[(1,8),(17,1),(31,4),(107,0),(129,3),(145,6),(151,3),(170,-4)])
    mark(s,[(1,(-.639,-1.322,1.331),(.459,.956,1.101)),(23,(-.556,-1.149,1.428),(.408,.914,1.346)),
        (39,(-.543,-1.043,1.396),(.338,.865,1.296)),(49,(-.579,-1.083,1.437),(.316,.814,1.26)),
        (64,(-.717,-1.061,1.416),(.289,.641,.916)),(77,(-.693,-.94,1.345),(.204,.561,.663)),
        (89,(-.623,-.816,1.251),(.147,.389,.77)),(96,(-.687,-.884,1.29),(.154,.083,.779)),
        (104,(-.724,-.936,1.286),(.194,-.276,.521)),(113,(-.738,-.978,1.213),(.167,-.516,.214)),
        (126,(-.817,-.894,1.124),(.202,-.472,.152)),(148,(-.879,-.717,.916),(.182,-.411,.174)),
        (166,(-.796,-.462,.834),(.147,-.413,.221))],[(1,43),(24,56),(47,55),(66,39),(94,31),
           (105,27),(123,36),(138,44),(170,48)],.0054,-1.46,976)


def archive(p,turn,number,open_top=False):
    case=empty("8 File storage",p)
    case.rotation_euler.z=turn
    kraft=M("8 Recycled",(.357,.231,.144),rough=.84)
    edge=M("8 Flute",(.451,.326,.171),rough=.821)
    ink=M("8 Logo",(.097,.021,.018))
    dark=M("8 Slot",(.024,.011,.007))
    label=M("8 Adhesive",(.706,.682,.579),rough=.731)
    box("8 Carton",(.371,.336,.273),(0,0,.136),kraft,.004,parent=case)
    if not open_top:
        box("8 Lid",(.391,.352,.043),(0,0,.263),edge,.003,parent=case)
        for q in (-1.,1.):
            box("8 Tag",(.148,.001,.086),(0,.168*q,.122),label,.0004,parent=case)
            print_on("8 Collection",str(number)+"   /   97",(0,.1688*q,.127),.026,ink,(90,0,180 if q>0 else 0),case)
    else:
        rand=Random(number)
        for i in range(26):
            mat=M("8 Folder "+str(i%3),[(.124,.247,.203),(.41,.268,.103),(.648,.607,.449)][i%3])
            box("8 File",(.321,.011,.18),(0,-.138+.011*i,.208+rand.uniform(0,.048)),mat,.003,
                (rand.uniform(-6.,6.),rand.uniform(-4,4),rand.uniform(-2,2)),case)
    for q in (-1.,1.):
        box("8 Lift",(.001,.102,.029),(.186*q,0,.195),dark,0.,parent=case)
        print_on("8 Box","RECORDS",(.1866*q,0,.119),.038,ink,(90,0,90*q),case)
        print_on("8 Year","  1 9 9 7    /    D",(.1866*q,0,.073),.021,ink,(90,0,90*q),case)
    return case


def office_evening(scene):
    hide("keyboard","crt","omug","paper","memo_c","win_light")
    archive((-.616,1.451,.762),.036,416,True)
    archive((.837,1.493,.762),-.164,417)
    archive((-.751,.956,.002),.053,418)
    archive((-.715,.946,.287),.29,419,True)
    archive((1.052,-.044,.002),.11,420)
    archive((1.081,-.072,.287),.048,421)
    archive((.826,-.628,.003),-.077,422,True)
    # A long shaft from the west catches the stacks and the sleeve.
    seat([(1,-.734,.418,.347), (170,-.734,.418,.347)],(.069,.046,.038))
    bounce((-.241,2.559,1.991),(.227,.692,1.281),(1.,.613,.309),164.,.382,True)
    bounce((-.786,-.347,1.942),(.157,.342,.97),(.641,.741,.837),97.,.995)
    bounce((-.031,1.826,1.739),(.142,.497,1.419),(1.,.647,.449),76.,.47,True)
    bounce((-.392,-1.134,.647),(.086,-.441,.154),(.921,.776,.642),28.,.672)
    bounce((.776,-1.148,.823),(.314,-.314,.322),(1.,.647,.449),53.,.367,True)
    bounce((1.411,-.661,1.251),(.223,-.308,.371),(1.,.551,.291),32.,.562,True)
    beam=bounce((-.036,-1.934,.786),(.294,-.472,.218),(1.,.79,.451),46.,.283,True)
    for i in range(5):
        box("8 Offscreen blind",(.887,.031,.044),(-.008,-1.573,.574+.089*i),rubber(),0.,rot=(0,7,0))
    focus(scene,[(1,2.459),(27,2.198),(57,2.02),(81,1.59),(97,1.321),
                 (113,1.168),(129,1.073),(155,.941),(169,.865)],5.4)
    exposure(scene,[(1,-.574),(46,-.399),(87,-.293),(111,-.281),(141,-.273),(167,-.317)])


def crash(a,scene,n):
    # The carton is just 2 cm behind the file the back of his shoulder
    # lands on. Its loose contents travel on when the carton comes to rest.
    pack=archive((.104,-.867,0.),0.,423)
    key(pack,"location",[(1,(.104,-.867,0.)),(111,(.104,-.867,0.)),(115,(.116,-.904,.003)),
                         (119,(.123,-.929,0.)),(128,(.132,-.961,0.))])
    key(pack,"rotation_euler",[(1,(0.,0.,0.)),(111,(0.,0.,0.)),(115,(.018,.011,.019)),
                               (120,(0.,0.,.04)),(129,(0.,0.,.046))])
    # Folded cardigan rests over the top of two files. A small depression
    # in the knit follows the back of his head off the floor.
    wad=empty("8 Inside out")
    key(wad,"scale",[(1,(1.,1.,1.)),(112,(1.,1.,1.)),(118,(1.06,1.,.702)),
        (128,(1.,1.,1.03)),(136,(1.,1.,.97)),(154,(1.,1.,.991)),(168,(1.,1.,.917))])
    wool=W.cloth("8 Cardigan",(.031,.039,.043),(.062,.079,.076),thread=.0028)
    silk=W.cloth("8 Checked lining",(.103,.094,.083),(.163,.139,.118),thread=.0038)
    box("8 File",(.226,.204,.032),(.122,-.575,.017),M("8 Red binder",(.141,.039,.028)),.007,rot=(0,0,-6))
    for j in range(3):
        def fold(u,v):
            t=u*tau
            r=(1.-(2.*v-1.)**4.)**.327
            x=.119+.013*sin(j*2.1)+.143*r*cos(t)
            y=-.588+.109*r*sin(t)+.013*cos(23.*u)
            z=.027+.029*j+.043*v+.0071*cos(7*t+.413*j)+.004*sin(16*t)
            return (x,y,z)
        profile("Cardigan",wool if j!=1 else silk,fold,98,14,wad,.002)
    manila=M("8 Carbonless",(.487,.564,.561),rough=.781)
    tan=M("8 Accounting",(.612,.506,.387),rough=.821)
    ink=M("8 Statement",(.056,.078,.139),rough=.612)
    rng=Random(781)
    for i in range(4):
        x=-.027-i*.006
        y=-.846-i*.012
        note=empty("8 Water bill",(x,y,.287+.0017*i))
        swing=rng.uniform(.082,.179)
        def invoice(u,v):
            return ((u-.5)*.188,(v-.5)*.249,.0049*abs(u-.5)**2+.0011*sin(7*v+u))
        profile("Statement",tan if i%3==2 else manila,invoice,16,21,note,.00061)
        print_on("8 Month","ACCOUNT   /   "+str(116+i),(0,.097,.0025),.014,ink,(0,0,0),note)
        for k in range(7):
            box("8 Rule",(.143,.0009,.00038),(0,.069-k*.019,.00247),ink,0.,parent=note)
        endx=-.15-.019*i
        endy=-.788+.106*i
        pause=111+i*3
        t=138+i*4
        end=.0034+.0022*i
        key(note,"location",[(1,(x,y,.287+.0023*i)),(pause,(x,y,.287+.0023*i)),
             (pause+6,(x-.032,y+.023,.292+.0057*i)),(pause+13,(-.114,y+.081,.287+.0144*i)),
             (t-9,(endx-.008,(y+endy)*.5,.128+.005*i)),(t-4,(endx,endy-.034,.022+.005*i)),
             (t,(endx,endy,end)),(t+7,(endx-.013,endy+.026,end))])
        key(note,"rotation_euler",[(1,(0.,0.,swing)),(pause+6,(.023,.019,swing)),
            (pause+13,(-.09,.276+.069*i,swing*1.7)),(t-8,(.114+.135*i,.788-.264*i,swing*3.6)),
            (t-3,(.027,.111,swing*5.3)),(t,(0.,0.,swing*5.9)),(t+7,(0.,0.,swing*6.1))])
    # An uneven, shallow stain is anchored below the shoulder blade.
    # Its nearest edge reaches the discarded paper only at the very end.
    mark=empty("8 Seep")
    mark.location=(.272,-.432,.0017)
    dry=M("8 Matt",(.099,.006,.004),rough=.69)
    fresh=M("8 Wet",(.126,.004,.003),rough=.249)
    for k,mat in enumerate((dry,fresh)):
        def stain(u,v):
            t=u*tau
            edge=.943+.077*cos(7.*t)+.037*sin(19.*t)+.019*cos(57.*t)+.013*sin(144.*t)
            r=v*edge*(1.-.082*k)
            return (.323*cos(t)*r-.081*r,.169*sin(t)*r-.064*r,.0006*k)
        profile("Stain",mat,stain,256,4,mark)
    key(mark,"scale",[(1,(0.,0.,0.)),(113,(0.,0.,0.)),(124,(.341,.391,.42)),(138,(.63,.79,.78)),
                      (149,(.756,.918,.91)),(168,(1.,1.,1.))])

