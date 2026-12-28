"""At midnight on the ice. Across the operator and his log, no reply.
A custom sweep meter is still jumping, even after he lets go of the key.
Only the receiver's own noise comes back from the snow.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","The operator in the polar hut tries the mic twice. Cold breath in the booth. The receiver needle falls to its stop as his grip opens.",
         [(1,"frozen station wall creaks in wind, static and light ticking"),
          (12,"an incoming call that dies in static"),(22,"mic click and lower receiver noise"),
          (34,"small intake of breath"),(52,"cough into handset"),(59,"second cough"),
          (64,"mic key released with dry click"),(72,"squelch and wind"),
          (88,"thumb clicks switch"),(99,"single reflection of radio noise"),
          (113,"short weak sigh"),(128,"broken cough off mic"),(134,"catching breath"),
          (142,"mic released, no signal"),(150,"hard plastic falls to wood"),
          (154,"second small slap"),(161,"one last ping, needle ticks"),
          (169,"carrier goes silent"),(176,"spool coasts, wind around eaves")])
    s.update(fx={},props={},ambient_scale=.048,light_scale=.39,jerks={},
           pos=(-.455,.903,.064),yaw=168,pose_add=[])
    s["scan8"].update(strain=133,grab=64,pickup=.827,wear=1.163)
    s["set_opts"].update(lamp_e=8.16,win_e=8.01,heater_e=4.71,tube_e=1.641,bliz_emit=.0178)
    for k in ("coat","trousers","reach"):s.pop(k,None)
    act(s,15,"pain",[(1,.21),(12,.11),(28,.223),(39,.513),(47,.732),(52,.981),(56,.614),
       (59,.961),(68,.618),(74,.149),(97,.301),(116,.629),(121,.241),(128,.923),
       (134,.962),(143,.609),(163,.294),(171,.362),(180,.311)],
       [(1,.041,-.341),(18,-.381,-.28),(33,-.11,-.364),(49,.11,-.126),
        (72,-.19,-.19),(99,-.493,-.163),(111,.021,-.411),(133,.316,-.679),
        (143,-.214,-.71),(159,-.14,-.439),(167,.231,-.361),(179,.447,.36)],
       hair=False,shirt="station",lived=True,tuck=True,dart=True,pocket=False,wear=.931,
       gripR=[(1,.811),(19,.736),(22,.872),(34,.834),(58,.923),(67,.757),(81,.768),
         (89,.856),(125,.721),(138,.746),(143,.419),(146,.172),(178,.243)],
       gripL=[(1,.223),(22,.499),(54,.728),(67,.492),(84,.33),(148,.603)],
       blink=[9,26,43,51,58,63,66,79,86,118,128,131,137,146,171])
    pose(s,"Head","x",[(1,11),(17,-4),(34,3),(46,-5),(52,17),(56,4),(60,16),(64,9),
        (69,19),(72,7),(84,1),(111,11),(124,-1),(128,24),(132,11),(135,29),(146,18),
        (159,31),(171,6),(180,-1)])
    pose(s,"Head","y",[(1,6),(22,-2),(34,-7),(58,-9),(69,-18),(92,-21),(113,-11),
         (135,-14),(147,-3),(168,6),(179,31)])
    pose(s,"Head","x",[(1,-2),(24,-7),(47,-8),(64,-11),(91,-4),(119,-9),(141,-7),(163,-2)])
    pose(s,"Spine01","x",[(1,-7),(21,-13),(51,-12),(68,-14),(88,-15),(117,-12),
        (128,-9),(141,-12),(162,-3),(180,-7)])
    pose(s,"Spine02","x",[(1,-7),(21,-8),(37,-2),(47,-6),(52,13),(56,-4),(59,9),(63,-1),
      (67,6),(74,-6),(88,-7),(116,-5),(124,-4),(129,11),(132,7),(135,15),(144,-6),
      (154,3),(166,-4),(180,-6)])
    pose(s,"Spine01","z",[(1,7),(31,3),(65,4),(96,9),(128,3),(147,11),(177,12)])
    mark(s,[(1,(1.093,-.437,1.333),(.564,-.161,1.274)),
        (13,(1.031,-.334,1.391),(-.117,.227,1.239)),
        (25,(1.013,-.104,1.443),(-.611,.804,1.174)),
        (41,(.86,.239,1.284),(-.51,.803,1.069)),
        (54,(.543,.613,1.18),(-.53,.891,.964)),
        (66,(.379,.846,1.103),(-.512,.883,1.01)),
        (78,(.261,1.116,1.082),(-.539,.838,1.021)),
        (92,(.171,1.189,1.023),(-.533,.748,1.061)),
        (113,(.143,1.221,1.036),(-.497,.791,1.076)),
        (127,(.12,1.161,1.061),(-.479,.831,.96)),
        (135,(.058,1.119,1.092),(-.506,.899,.931)),
        (143,(.113,.902,1.14),(-.468,.968,.921)),
        (151,(.098,.747,1.164),(-.411,1.08,.862)),
        (157,(.066,.688,1.198),(-.437,1.184,.947)),
        (163,(.091,.567,1.16),(-.507,1.164,1.001)),
        (172,(.106,.429,1.174),(-.508,.991,1.013)),
        (180,(.109,.313,1.179),(-.513,.938,1.011))],
        [(1,37),(14,32),(29,35),(48,42),(58,41),(76,38),(103,39),(123,41),(136,37),
          (145,37),(152,39),(161,44),(172,39),(180,37)],.00241,.817,3349)
    import modern8_costume as tailoring
    tailoring.COLOURS["station"]=((.419,.082,.021),(.167,.039,.021),(.519,.173,.036),None)


def cabinet():
    hide("ev_ruff","ev_parka","ev_amp","ev_radio","ev_handmic","ev_coil","ev_psu","ev_rcable",
        "ev_log","ev_pencil","dm_mug")
    black=rubber()
    dark=M("8 Receiver",(.056,.073,.069),metal=.287,rough=.593)
    silver=steel()
    cream=M("8 Dial",(.641,.588,.41),rough=.51)
    paper=cotton("Plotting sheet",True)
    warn=M("8 TX",(.643,.017,.01),emit=(1.,.021,.003),emit_strength=.19)
    signal=M("8 Receiving",(.997,.46,.03),emit=(1.,.349,.018),emit_strength=.49)
    lamps=[(1,.4),(7,1.4),(11,3.2),(16,.7),(21,1.71),(22,.071),(64,.29),(69,2.17),
      (77,3.17),(83,1.19),(87,2.),(89,.11),(141,.11),(142,.493),(158,.261),
      (160,1.87),(161,6.481),(164,1.877),(168,.716),(169,.0)]
    glow(signal,lamps)
    glow(warn,[(1,0.),(21,0.),(22,7.),(63,7.),(64,.0),(87,.0),(88,7.),(141,7.),(142,.0)])
    box("8 Cabinet",(.669,.321,.357),(-.582,1.408,.962),dark,.018)
    for x in (-.907,-.257):
        box("8 Strike",(.033,.368,.363),(x,1.41,.961),silver,.008)
        wire("8 Grab",[(x,1.218,1.091),(x,1.178,1.056),(x,1.178,.861),(x,1.224,.819)],.014,silver)
    for x in (-.889,-.292):
        for z in (.807,1.116):
            rod("8 Screw",(x,1.247,z),(x,1.243,z),.006,black)
    box("8 Meter",(.231,.035,.11),(-.441,1.235,1.047),black)
    box("8 Meter",(.216,.008,.09),(-.441,1.212,1.047),cream)
    for j in range(31):
        t=j*.046-.69
        rod("8 Arc",(-.441+.144*sin(t),1.206,.937+.144*cos(t)),(-.441+.132*sin(t),1.206,
            .937+.132*cos(t)),.00128 if j%5==0 else .0007,black,6)
    pivot=empty("8 Needle",(-.441,1.205,.955))
    box("8 Needle",(.003,.003,.122),(.0,.0,.061),black,.001,parent=pivot)
    key(pivot,"rotation_euler",[(f,(.0,H.keyed([(1,-.45),(16,.57),(21,.13),(22,.416),(50,.593),
        (54,.681),(64,-.091),(72,-.716),(82,.221),(88,.571),(119,.37),(136,.59),(142,-.728),
        (158,-.717),(161,.513),(166,-.504),(169,-.739),(172,-.672),(175,-.741)],f)
        +(.037*sin(f*3.81)+.061*cos(f*1.77))*float(f<169),.0))for f in range(1,181)])
    print_on("8 Meter","RX",(-.317,1.241,.944),.016,cream)
    print_on("8 Meter","TX",(-.387,1.241,.944),.016,cream)
    for i,m in enumerate([signal,warn]):
        x=-.317-.07*i
        rod("8 Hood",(x,1.248,.916),(x,1.219,.916),.021,black)
        rod("8 Pilot",(x,1.217,.916),(x,1.208,.916),.016,m)
    for j in range(18):
        box("8 Grille",(.141,.017,.006),(-.782,1.242,.943+j*.009),black,.001)
    print_on("8 Plate","HF /  405",(-.78,1.237,.921),.023,cream)
    for i in range(4):
        x=-.833+.081*i
        rod("8 Socket",(x,1.25,.861),(x,1.234,.861),.037,silver,21)
        rod("8 Knob",(x,1.234,.861),(x,1.17,.861),.032,black,22)
        box("8 Pointer",(.005,.031,.021),(x,1.167,.868),cream,.001,(4.,i*37.,7.))
    box("8 Tuning",(.126,.061,.132),(-.556,1.223,.916),black,.019)
    rod("8 Wheel",(-.536,1.199,.924),(-.536,1.154,.924),.058,silver,36)
    for k in range(24):
        t=tau*k/24
        rod("8 Grip",(-.536+.058*cos(t),1.19,.924+.058*sin(t)),
           (-.536+.058*cos(t),1.154,.924+.058*sin(t)),.003,black,6)
    rod("8 Jack",(-.32,1.249,.844),(-.32,1.159,.844),.012,black,14)
    box("8 Card",(.306,.012,.137),(-.589,1.424,1.208),paper,.001,(5,0,0))
    box("8 Card",(.312,.157,.011),(-.589,1.499,1.148),dark,.001)
    print_on("8 Label","H A L L   6    /    2 1   J U L",(-.589,1.409,1.237),.023,black)
    print_on("8 Log","NO  REPLY",(-.589,1.409,1.191),.04,black)
    bounce((-.387,1.17,.914),(-.443,.687,1.07),(1.,.277,.019),
           [(f,v*1.307)for f,v in lamps],.093)
    bounce((-.649,1.077,1.381),(-.468,1.197,1.023),(.847,.537,.221),2.34,.417)
    return signal



def stock():
    dark=rubber()
    silver=steel()
    paper=cotton("Label")
    wood=M("8 Wood",(.146,.089,.046),rough=.473,tex="wood_light.png",tile=.373)
    tape=M("8 Tape",(.041,.016,.006),rough=.392)
    for z in (.834,1.117):
        box("8 Shelf",(.429,.893,.021),(.528,-.353,z),wood,.003)
    for y in (-.719,.0):
        rod("8 Corner",(.715,y,.0),(.715,y,1.62),.011,silver)
    for j,y in enumerate((-.591,-.372,-.158)):
        anchor=empty("8 Archive",(.641,y,1.233))
        anchor.rotation_euler.z=-.15
        rod("8 Case",(-.066,.0,.0),(.0,.0,.0),.108,dark,29,parent=anchor)
        rod("8 Case",(-.012,.0,.0),(.021,.0,.0),.094,tape,27,parent=anchor)
        rod("8 Reel",(.024,.0,.0),(.031,.0,.0),.107,silver,29,parent=anchor)
        rod("8 Spindle",(.03,.0,.0),(.071,.0,.0),.017,wood,16,parent=anchor)
        wheel=empty("8 Coast")
        wheel.parent=anchor
        for i in range(6):
            t=tau*i/6.
            y=.064*cos(t)
            z=.064*sin(t)
            rod("8 Cut",(.03,y,z),(.032,y,z),.026,tape,17,parent=wheel)
        box("8 Tape",(.011,.138,.035),(.039,.0,-.034),paper,.001,parent=wheel)
        print_on("8 Number","JUL   "+str(19+j),(.046,.0,-.034),.022,dark,(90,0,90),wheel)
        if j==2:key(wheel,"rotation_euler",[(1,(.191,.0,.0)),(6,(.242,.0,.0)),
           (17,(1.866,.0,.0)),(32,(5.19,.0,.0)),(154,(34.013,.0,.0)),(180,(35.34,.0,.0))])
    wire("8 Lead",[(.714,.0,1.47),(.831,.047,1.349),(.81,-.01,.747),(.63,-.124,1.118)],
      .011,dark)


def direct(tid,s,scene,actors,n):
    cabinet()
    stock()
    for ob in scene.objects:
        if ob.name.startswith("ev_snowq"):
            for m in ob.data.materials:
                for node in m.node_tree.nodes:
                    if node.type=="EMISSION":
                        node.inputs["Strength"].default_value=.316
                    elif node.type=="BSDF_PRINCIPLED":
                        node.inputs["Emission Strength"].default_value=.181
    bounce((.912,-.537,1.622),(.673,-.161,1.21),(.591,.783,.951),2.53,.283,True)
    bounce((-1.723,.133,1.267),(-.489,.817,1.033),(.217,.437,.917),
         [(1,38.),(14,62.),(33,21.),(56,42.),(69,31.),(97,44.),(107,18.),
           (121,54.),(139,63.),(149,17.),(163,26.),(180,38.)],.913,True)
    bounce((.27,.221,1.452),(-.53,.89,1.026),(.543,.669,.947),6.17,.626,True)
    bounce((-.457,1.166,1.52),(-.443,.739,.991),(1.,.437,.197),
         [(1,4.7),(54,6.),(113,4.),(143,5.2),(156,2.8),(161,6.9),(169,.247)],.378,True)
    bounce((.028,1.113,1.147),(-.686,.721,1.021),(1.,.287,.059),
       [(1,1.9),(22,1.07),(62,2.1),(99,1.4),(127,2.1),(164,.734),(169,.04)],.239)
    focus(scene,[(1,.522),(13,.677),(21,1.483),(37,1.492),(53,1.016),
       (73,.911),(103,.686),(127,.627),(145,.537),(151,.619),(166,.866),(180,.788)],4.1)
    exposure(scene,[(1,-.17),(22,.17),(41,.19),(67,-.21),(98,-.046),(129,-.286),
         (149,-.31),(162,-.476),(170,-.31),(180,-.041)])



def shortwave(a,scene,n):
    from modern8_contact import plant
    from modern8_watch import align
    from modern8_inpatient import lead
    from modern8_frost import puff
    m=empty("8 Hand set")
    graphite=M("8 Bakelite",(.041,.037,.03),rough=.341)
    dark=rubber()
    metal=steel()
    box("8 Receiver",(.057,.129,.041),(.0,.0,.0),graphite,.013,parent=m)
    box("8 Mouth",(.061,.077,.049),(.0,.031,.0),graphite,.012,parent=m)
    for k in range(6):
        box("8 Slit",(.039,.003,.004),(.0,.012+k*.008,-.024),dark,.001,parent=m)
    for k in range(11):
        box("8 Rib",(.014,.002,.033),(-.024,-.05+k*.004,.0),dark,.001,parent=m)
    box("8 Key",(.01,.052,.019),(.028,.031,.004),metal,.004,parent=m)
    box("8 Clip",(.028,.057,.013),(.0,-.013,.026),metal,.004,parent=m)
    rod("8 Outer",(.0,-.056,.0),(.0,-.092,.0),.009,dark,12,parent=m)
    face=skin_frames(a,"Head")
    mouth=nose(a)+V((.0,.012,-.031))
    pts=[]
    guides=[]
    for i in range(n):
        f=i+1
        stay=H.keyed([(1,.092),(11,.141),(23,.983),(39,.947),(52,.717),(57,.847),
           (63,.441),(71,.094),(84,.934),(106,1.),(124,.888),(130,.481),
           (135,.547),(141,.174),(146,.0),(180,.0)],f)
        near=face[i]@mouth+V((.094,-.034,-.093))
        away=V(H.keyed([(1,(-.364,.953,.918)),(14,(-.373,.976,.919)),(65,(-.334,.889,.91)),
                  (116,(-.311,.953,.871)),(138,(-.349,.978,.961)),(144,(-.381,.997,.92)),
                  (151,(-.277,.863,.912)),(158,(-.264,.812,.859)),
                  (164,(-.294,.761,.847)),(180,(-.269,.811,.693))],f))
        pts.append((f,tuple(away.lerp(near,stay)),1.))
        guides.append((f,(-.204-.069*stay,.791,.67)))
    plant(a,"Right",pts,guides)
    def right(f):
        pitch=H.keyed([(1,.13),(18,.271),(42,.601),(67,.387),(88,.541),(119,.454),
            (138,.337),(146,.043),(154,-.094),(172,-.194)],f)
        return Quaternion(U,1.771)@Quaternion((.0,1.,.0),-pitch)@Quaternion((1.,.0,.0),1.463)
    frames=align(a,"Right",right,[(1,1.),(152,1.),(166,.474),(180,.0)])
    plant(a,"Left",[(1,(-.822,1.033,.827),1.),(27,(-.844,1.097,.842),1.),
       (54,(-.866,1.084,.816),1.),(83,(-.876,1.053,.842),1.),
       (97,(-.863,1.04,.829),1.),(146,(-.844,1.081,.818),1.),(164,(-.827,1.066,.82),1.)],
       [(1,(-.921,.871,.734)),(180,(-.868,.848,.693))])
    align(a,"Left",lambda f:Quaternion(U,1.922)@Quaternion((1.,.0,.0),pi))
    m.rotation_mode="QUATERNION"
    cable=[]
    prev=None
    for i,frm in enumerate(frames):
        f=i+1
        origin=frm@V((.089,.014,-.036))
        q=frm.to_quaternion()
        if f==144:release=origin.copy(),q.copy()
        if f>144:
            t=min(1.,(f-144)/6.)
            out=V((-.444,1.08,.817))
            origin=release[0].lerp(out,t)
            origin.z=release[0].z*(1.-t*t)+out.z*t*t
            tilt=H.keyed([(144,1.416),(148,.916),(150,.104),(151,-.166),(153,.117),(155,-.124),(157,.021),(160,.0)],f)
            q=release[1].slerp(Quaternion(U,1.121)@Quaternion((1.,.0,.0),tilt),t)
            if f>150:
                origin.x+=H.keyed([(150,.0),(152,-.008),(155,-.016),(158,-.018)],f)
                origin.z+=H.keyed([(150,.0),(152,.014),(154,-.002),(156,.004),(159,-.001)],f)
        if prev and prev.dot(q)<0:q.negate()
        m.location=origin
        m.rotation_quaternion=prev=q
        m.keyframe_insert("location",frame=f)
        m.keyframe_insert("rotation_quaternion",frame=f)
        cable.append(origin+q@V((.0,-.087,.0)))
    lead("8 Cord",[cable,[V((p.x+.022,p.y-.021,max(.791,p.z-.027)))for p in cable],
       [V((p.x+.049,p.y-.088,max(.789,p.z-.117)))for p in cable],
       (-.286,.979,.791),(-.271,.917,.646),(-.222,.906,.679),
       (-.241,.963,.793),(-.241,1.116,.79),
       (-.306,1.106,.837),(-.32,1.171,.845)],dark,.0048)
    H.volume_range(1.887,.217,"4",43)
    scene.eevee.use_volume_custom_range=True
    for i,f in enumerate((14,51,59,111,127,134)):
        origin=face[f-1]@mouth
        dist=1. if i in (0,3) else 1.24
        drift=face[f-1].to_quaternion()@V((.0,-.142*dist,.038))+V((.036,.0,.051))
        puff("Speech",origin,drift,(f,f+6,f+18),.14*dist,2.74*dist)



def watch_cap(a):
    import numpy as np
    wool=W.cloth("8 Hat",(.031,.043,.054),(.077,.089,.121),thread=.003)
    fleece=W.cloth("8 Muffler",(.094,.039,.027),(.124,.079,.043),thread=.0045)
    stripe=W.cloth("8 Tape",(.281,.244,.149),thread=.003)
    # Size the turn-up around the actual head. Shorter at the brow than
    # at the ears, with individual ribs and a sag behind the crown.
    raw=np.array([pt.co for pt in portrait(a).data.vertices])*a["scale"]
    top=raw[:,2].max()
    scalp=raw[raw[:,2]>top-.094]
    c=(scalp.max(axis=0)+scalp.min(axis=0))/2
    rx=max(.103,np.ptp(scalp[:,0])*.5+.009)
    ry=max(.113,np.ptp(scalp[:,1])*.5+.01)
    def cuff(i,row,t):
        dz,r,e=row
        h=dz+.026*cos(t)*r*r
        d=r*(1+.01*sin(t*31.)+.009*cos(t*23.+2*h))+.025*e
        return np.array([c[0]+rx*d*sin(t)+.024*(1.-r),c[1]-ry*d*cos(t)+.019*(1.-r),top+h]),.0
    W.loft(a,"8 Watch cap",wool,["Head"],[(-.094,.94,0),(-.097,1.,1),(-.091,1.03,1),
        (-.087,1.,1),(-.065,1.021,1),(-.051,1.,1),(-.048,1.,1),(-.045,.987,0),(-.052,.96,0),
        (-.024,.92,0),(.004,.814,0),(.031,.66,0),(.043,.4,0),(.051,.163,0),(.047,.013,0)],cuff,144,1,False)
    W.loft(a,"8 Watch stripe",stripe,["Head"],[(-.076,1.024,1),(-.069,1.028,1)],
        cuff,112,0,False)
    def neck(i,row,t):
        z,w=row
        h=.005*cos(t*6+z*24)+.004*sin(t*13-z*28)
        pt=(w+h)*sin(t),.016-(w+h)*cos(t),z+.011*cos(3*t-.84)+.019*sin(t-2.1)
        return np.array(pt),.0
    W.loft(a,"8 Polar muffler",fleece,["Spine"],[(1.393,.111),(1.423,.149),(1.446,.131),
          (1.451,.137),(1.462,.136),(1.467,.124),(1.474,.139),(1.493,.131),
          (1.512,.114),(1.519,.11),(1.527,.097),(1.511,.081)],neck,66,1,False)
    for side in ("Left","Right"):
        W.arm_ring(a,side,wool,-.076,-.002,.072,.043,"8 Rib")
        W.arm_ring(a,side,wool,-.006,.004,.043,.029,"8 Inner welt")
        W.arm_ring(a,side,stripe,-.046,-.031,.063,.058,"8 Tape")


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.005)
    watch_cap(a)
    shortwave(a,scene,n)

