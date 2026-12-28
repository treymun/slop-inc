"""Condo after dark. The camcorder's infrared lamp follows the operator.
All changes in elapsed time are real jumps, not an overnight dissolve.
"""
from modern8_linen import *


def prepare(tid,s):
    if tid=="sy_insomnia":insomnia(s)
    elif tid=="sy_fever":fever(s)
    else:insects(s)


def insomnia(s):
    slate(s,"vhs","Three fragments from the infrared camera. She tries both sides of the pillow and finally leans forward to see the minute change.",
        [(1,"mains hum in the room"),(17,"cuff brushing coverlet"),(35,"trying not to sigh"),
         (61,"tick of the radiator"),(81,"hard cut into fabric turning"),(113,"mattress squeaks"),
         (137,"fan catches fabric"),(151,"hard cut to steps toward the bed"),
         (174,"strained sigh"),(187,"knuckle against wood"),(210,"plastic clock ticks"),
         (221,"hinge of a dresser door creaks"),(235,"thin, tired breath")])
    s["scan8"].update(cuts=[81,151],wear=1.066,pickup=.697,strain=198)
    s.update(light_scale=.632,ambient_scale=.078,ir_keys=[[1,35.],[48,23.],[80,22.],[81,38.],
         [133,26.],[150,23.],[151,52.],[183,34.],[203,43.],[217,28.],[240,15.]])
    s["set_opts"].pop("led_seq",None)
    s.pop("pose_add",None)
    cast=[*s["extras"],s]
    cast[0]["clips"][0].update(speed=.8)
    cast[1]["clips"][0].update(hold=80,speed=.873)
    cast[1]["pos"]=[.082,1.315,.433]
    cast[0].pop("pose_add",None)
    cast[2]["pos"]=[-.247,-.042,-.032]
    for i,patient in enumerate(cast):
        offset=[0,80,150][i]
        patient["char"]="home"
        act(patient,6,"weak",[(k+offset,v) for k,v in [(1,.17),(16,.56),(30,.37),(46,.16),(66,.69),(73,.34),(88,.49)]],
           [(f+offset,x,y) for f,x,y in ((1,.51,-.03),(23,.61,.31),(44,-.76,.08),(57,-.44,.61),(72,.842,.13))],
           cut="bob02",outfit="pullover",dye=5,blink=[f+offset for f in (14,27,39,46,58,69,76)],
           gripR=[(offset+f,t) for f,t in ((1,.33),(21,.31),(39,.28),(61,.51),(78,.24))],
           gripL=[(offset+f,t) for f,t in ((1,.16),(27,.37),(44,.31),(63,.62),(76,.34))])
    pose(cast[0],"Head","y",[(1,-7),(16,-11),(27,4),(36,29),(54,17),(69,21),(79,11)])
    pose(cast[0],"Head","x",[(1,6),(23,-7),(53,4),(77,-1)])
    cast[0]["reach"]=[dict(bone="RightForeArm",keys=[[1,[-.169,1.41,.831],0.],[13,[-.202,1.511,.871],.51],
       [28,[-.152,1.697,.838],.92],[41,[-.129,1.694,.82],1.],[49,[-.124,1.675,.843],1.],
       [67,[-.191,1.551,.854],.77],[79,[-.189,1.412,.816],.63]])]
    pose(cast[1],"Head","y",[(81,16),(103,37),(121,17),(138,-21),(148,-12)])
    pose(cast[1],"Head","x",[(81,9),(113,-4),(134,7),(148,11)])
    pose(s,"Head","y",[(151,-16),(165,-4),(181,2),(188,21),(198,51),(221,58)])
    pose(s,"Head","x",[(151,-9),(163,-23),(176,-16),(193,-9),(214,-19)])
    s["reach"]=[dict(bone="LeftForeArm",keys=[[1,[.183,.081,.691],.0],[151,[.139,.002,.687],.87],
       [171,[.166,-.039,.659],1.],[184,[.177,-.078,.716],.87],[206,[.17,-.077,.724],1.]])]
    # The clock remains on the dresser throughout. The last change of the
    # minute is the reason she doesn't turn back to face the operator.
    mark(s,[(1,(1.113,.077,1.793),(.027,1.292,.682)),(19,(1.051,.194,1.691),(.046,1.414,.717)),
        (41,(.973,.317,1.677),(.012,1.561,.706)),(64,(.918,.454,1.612),(-.037,1.654,.704)),
        (80,(.863,.548,1.573),(-.038,1.614,.715)),
        (81,(-1.13,.265,1.459),(.107,1.458,.643)),(101,(-1.012,.381,1.384),(-.124,1.615,.686)),
        (129,(-.918,.533,1.304),(.011,1.642,.681)),(150,(-.914,.625,1.318),(.117,1.741,.657)),
        (151,(.452,-1.834,1.361),(.017,.457,.743)),(173,(.406,-1.563,1.302),(-.058,.176,.81)),
        (189,(.323,-1.428,1.266),(.026,.137,.882)),(196,(.307,-1.363,1.214),(.526,.097,.967)),
        (207,(.413,-1.222,1.238),(1.692,-.381,.937)),
        (219,(.504,-1.083,1.212),(1.678,-.372,.942)),(240,(.623,-.989,1.181),(1.666,-.366,.942))],
        [(1,32),(41,44),(80,55),(81,38),(122,42),(150,47),(151,32),(187,39),(198,35),(213,52),(231,64)],
        .0026,-.74,584)


def direct(tid,s,scene,actors,n):
    if tid=="sy_insomnia":
        baffle(.48,False)
        pillows(.48)
        clock_radio()
        bounce((-.791,1.583,1.472),(.124,1.311,.659),(.583,.671,1.),5.4,.617,True)
        bounce((1.363,1.536,1.373),(-.036,1.682,.726),(.641,.749,1.),3.6,.641,True)
        bounce((1.518,-.741,1.812),(1.738,-.378,.87),(.613,.721,.917),2.8,.33)
        focus(scene,[(1,2.129),(32,1.972),(70,1.733),(80,1.647),(81,2.024),
              (111,1.756),(149,1.749),(151,2.124),(182,1.598),(196,1.561),
              (203,1.898),(211,1.466),(219,1.345),(240,1.148)],4.631)
    elif tid=="sy_fever":lamp_room(scene)
    else:mesh_room(scene)


def postcast(tid,s,scene,actors,n):
    if tid=="sy_insomnia":
        cast=[actors["extra0"],actors["extra1"],actors["patient"]]
        for a in cast:collar_fit(a,.099)
        bedspread(scene,cast[0],.48,1,80,1.162)
        bedspread(scene,cast[1],.48,81,150,1.211,.77)
        bedspread(scene,None,.48,151,241,1.369,.84,True)
        lap(cast[2],-.039,.297,.621,151,241)
        sleep_hands(cast[1])
    elif tid=="sy_fever":cooling(actors,scene,n)
    else:wings(actors["patient"],scene,n)



def sleep_hands(a):
    """The near hand draws across the ticking until she pushes on it.
    The far palm rides up on the second pillow, then settles back on it."""
    from modern8_contact import plant
    from modern8_watch import align
    for side in ("Left","Right"):
        original=[m.to_quaternion() for m in glove_space(a,side)]
        keys=[]
        guides=[]
        for f in range(81,151):
            w=a["bp"][side+"Hand"][f-1].copy()
            e=a["bp"][side+"ForeArm"][f-1].copy()
            if side=="Left":
                # Contact curve sampled on the fitted, dimpled mattress.
                z=H.keyed([(81,.559),(85,.560),(93,.553),(97,.547),
                    (102,.538),(107,.540),(114,.539),(119,.536),(125,.531),
                    (131,.531),(137,.536),(140,.539),(141,.543)],f)
                w.z+=(z-w.z)*H.keyed([(141,1.),(145,.0)],f)
            elif f<112:
                # Keep the fingertips just past her hair while the pillow
                # carries her head, then draw them back into the light.
                w+=V((-.111,.067,.0))*H.keyed([(101,1.),(112,.0)],f)
                z=H.keyed([(81,.669),(88,.666),(94,.663),(98,.663),(102,.672),
                           (105,.681),(108,.696),(112,.724)],f)
                w.z+=(z-w.z)*H.keyed([(108,1.),(112,.0)],f)
            elif f>=129:
                w=V(H.keyed([(129,(-.263,1.731,.630)),(132,(-.236,1.755,.599)),
                       (137,(-.217,1.773,.597)),(143,(-.211,1.781,.597)),
                       (150,(-.214,1.783,.599))],f))
                e=V(H.keyed([(129,(-.146,1.561,.556)),(137,(-.169,1.54,.581)),
                     (150,(-.192,1.567,.589))],f))
            keys.append((f,tuple(w),1.))
            guides.append((f,tuple(e)))
        plant(a,side,keys,guides,81)
        align(a,side,lambda f:original[min(130,f-1) if side=="Right" else f-1])


def fever(s):
    slate(s,"vhs","An exhausted visitor lowers the lens to the floor between a fan and the bed. A man sitting on the edge leans in with a wet washcloth.",
        [(1,"fan on low and quiet laboured breathing"),(15,"ice against ceramic"),
         (23,"tiny drop hits carpet"),(36,"the mattress takes his weight"),(49,"wet cotton touches forehead"),
         (65,"shivering inhale"),(78,"steel fan cage rattles"),(93,"cloth lifts"),
         (116,"fainter second press"),(128,"slow breath"),(142,"another cube shifts")])
    s["scan8"].update(strain=69,pickup=.873,wear=.893)
    s["set_opts"].update(lamp_e=9.,fill=2.,fill_mult=.361,fan=False,fever_kit=False)
    s.update(fx={},light_scale=.338,ambient_scale=.047,shiver=.0028)
    act(s,4,"pain",[(1,.48),(21,.39),(35,.75),(51,.83),(61,.69),(71,.52),(85,.31),
            (97,.79),(104,.57),(114,.39),(129,.32),(146,.58)],
           [(1,-.57,-.28),(19,-.33,.18),(31,-.67,.41),(58,.12,.31),(79,-.64,.07),
             (91,.15,.32),(110,-.43,.61),(135,-.31,.16),(146,-.08,-.34)],
            outfit="cardigan",dye=2,cut="ponytail01",blink=[11,21,34,47,55,62,69,83,101,117,129,141],
            gripR=[(1,.46),(27,.36),(48,.54),(97,.61),(131,.33),(146,.52)],
            gripL=[(1,.21),(37,.469),(61,.57),(91,.41),(115,.35),(132,.18)])
    pose(s,"Head","x",[(1,-21),(26,-23),(39,-32),(49,-39),(63,-35),(84,-26),(95,-22),(117,-33),(144,-25)])
    pose(s,"Head","y",[(1,-4),(28,-12),(56,-16),(84,-5),(101,-13),(119,-6),(139,11)])
    pose(s,"Spine","x",[(1,-7),(27,-4),(49,-11),(81,-6),(103,-7),(122,-11),(145,-7)])
    # Offset the wrist paths by the thickness of the two wool cuffs.
    s["reach"]=[
        dict(bone=side+"ForeArm",keys=[[i,{"bone":side+"Hand","off":delta},t] for i,t in
                    [(1,.57),(24,.65),(42,.61),(71,.73),(93,.546),(114,.81),(127,.94),(148,.887)]])
        for side,delta in (("Right",[-.012,-.023,.034]),("Left",[.004,-.013,-.037]))]
    visitor=dict(char="office",glb="office_lib0.glb",pos=[.849,.069,.024],yaw=72.,
                 clips=[{"clip":"Chair_Sit_Idle_M","src":"gown_lib0.glb","from":63,"to":189,"speed":.746}])
    act(visitor,3,"dread",[(1,.17),(28,.439),(61,.41),(111,.561),(138,.37)],
         [(1,.183,-.681),(33,-.43,-.72),(79,-.239,-.63),(116,.41,-.66)],
         shirt="blue",lived=True,tie=False,cut="short04",blink=[21,34,67,111,144],
         gripR=[(1,.426),(31,.39),(49,.435),(64,.33),(76,.35),(94,.384),(118,.322),(147,.249)])
    pose(visitor,"Head","x",[(1,1),(39,17),(63,21),(91,13),(116,19),(144,13)])
    pose(visitor,"Spine","x",[(1,1),(33,6),(53,13),(84,9),(95,3),(112,11),(137,8)])
    visitor["reach"]=[dict(bone="RightForeArm",keys=[
        [1,[.753,.026,.726],1.],[29,[.817,.051,.842],1.],[51,[1.021,-.061,.823],1.],
        [85,[1.039,-.021,.817],1.],[97,[.924,.026,.851],1.],[117,[1.03,-.067,.776],1.],
        [142,[.967,-.082,.816],1.]])]
    s["extras"]=[visitor]
    mark(s,[(1,(.719,-1.486,1.176),(.773,.26,.773)),(21,(.767,-1.362,1.188),(.909,.229,.848)),
        (38,(.763,-1.307,1.096),(1.019,.109,.647)),(59,(.781,-1.146,.943),(1.141,.032,.563)),
        (72,(.864,-1.066,.858),(1.112,.037,.544)),(93,(.949,-.987,.83),(1.085,.054,.569)),
        (114,(.967,-.929,.756),(1.137,.054,.543)),(127,(.977,-.894,.73),(1.124,.027,.538)),
        (148,(.963,-.831,.71),(1.12,.037,.541))],
        [(1,36),(24,37),(44,39),(68,43),(91,42),(112,44),(139,49),(149,47)],.0036,-1.47,435)


def lamp_room(scene):
    baffle(.522,True)
    # Dark liner paper and picture rail. Two different rooms should not
    # have the same floral wallpaper behind the headboard.
    stripe=M("8 Smoke blue",(.074,.132,.134),rough=.922)
    stone=M("8 Narrow lining",(.111,.183,.176),rough=.916)
    gold=M("8 Edge",(.233,.17,.079),metal=.296,rough=.441)
    for ob in scene.objects:
        if ob.name.startswith("wall_"):
            ob.data.materials.clear()
            ob.data.materials.append(stripe)
    for i in range(41):
        y=2.119-i*.112
        box("8 Print",(.0018,.033,2.5),(1.999,y,1.25),stone,0.)
        for s in (-.022,.022):
            box("8 Pinstripe",(.002,.00171,2.5),(1.998,y+s,1.25),gold,0.)
    box("8 Bead",(.031,4.6,.031),(1.986,-.1,1.263),gold,.006)
    pillows(.522,True)
    bedspread(scene,None,.522,1,151,1.228,.674,True,1)
    hide("dm_fan","dm_flannel","dm_bowl","dm_laundry")
    brass=M("8 Vintage",(.245,.141,.051),metal=.731,rough=.287)
    enamel=M("8 Ventilator",(.041,.134,.102),metal=.407,rough=.299)
    shade=M("8 Enamel ivory",(.48,.419,.234),rough=.311)
    # Oscillating desk fan on a stamped base. Blade tips remain just
    # inside the cage. The moving shade grazes the wall and then her sleeve.
    box("8 Stand",(.209,.22,.023),(1.721,-.222,.863),enamel,.011)
    rod("8 Stem",(1.723,-.211,.865),(1.723,-.211,1.121),.028,enamel)
    rotor=empty("8 Oscillating fan",(1.706,-.217,1.114))
    key(rotor,"rotation_euler",[(1,(.13,.09,-.96)),(41,(.15,.074,-1.57)),(82,(.14,.067,-2.23)),
                       (112,(.13,.082,-1.97)),(151,(.13,.095,-1.37))])
    rod("8 Housing",(0,.016,0),(0,.15,0),.071,enamel,23,parent=rotor)
    hub=empty("8 Hub",(0.,-.043,0.))
    hub.parent=rotor
    key(hub,"rotation_euler",[(k,(0.,-.446*k,0.)) for k in range(1,152,5)])
    for i in range(4):
        def blade(u,v):
            phase=tau*i/4.-.309*v+.575*u
            length=.029+.152*v
            return (length*cos(phase),.029*(u-.5),length*sin(phase))
        profile("Blade",shade,blade,9,14,hub,.002)
    for i in range(27):
        a=tau*i/27.
        wire("8 Safety grille",[(r*cos(a),d,r*sin(a)) for r,d in ((.032,-.121),(.147,-.109),
             (.193,-.073),(.19,-.001),(.084,.019))],.0017,brass,rotor)
    ring("8 Cage",(0,-.032,0),.196,.0044,brass,V((0.,1.,0.)),rotor,48)
    rod("8 Spindle",(0,-.133,0),(0,.021,0),.033,enamel,27,parent=rotor)
    wire("8 Cord",[(1.82,-.229,.86),(1.917,-.096,.855),(1.918,.023,.821),
         (1.927,.041,.271),(1.885,.141,.049)],.004,rubber())
    # Shallow basin, chipped cobalt trim and thawing ice on a tray at
    # the foot of the bed.
    tray=empty("8 Bed table",(.338,-.243,.003))
    wood=M("8 Worn pine",tex="wood_light.png",tile=.47,rough=.412)
    for i in (-1,1):
        for j in (-1,1):
            rod("8 Tray leg",(.213*i,.172*j,0),(.143*i,.121*j,.427),.016,wood,parent=tray)
    box("8 Tray",(.478,.347,.027),(0.,0.,.422),wood,.011,parent=tray)
    rim=M("8 Cobalt",(.023,.029,.143),rough=.188)
    bowl=rail("8 Basin",[(0,0,z,r,r) for z,r in ((.435,.003),(.435,.067),(.45,.098),
           (.511,.131),(.536,.128),(.536,.123),(.454,.081),(.441,.003))],M("8 Stoneware",(.478,.432,.398),rough=.187),46)
    bowl.parent=tray
    ring("8 Lip",(0.,0.,.533),.126,.004,rim,parent=tray)
    water=M("8 Basin water",(.199,.262,.29),rough=.078,spec=.746)
    cylinder("8 Water",.116,.008,(0,0,.502),water,38).parent=tray
    ice=M("8 Ice",(.531,.586,.664),rough=.135,spec=.697,alpha=.791)
    for i in range(6):
        x=.079*cos(i*1.83)
        y=.078*sin(i*1.83)
        cube=box("8 Ice",(.039,.031,.03),(x,y,.507),ice,.009,rot=(12*i,24*i,42*i),parent=tray)
        key(cube,"location",[(k,(x+.006*sin(.137*k+i),y+.003*cos(.089*k+i),.509+.002*sin(.18*k+i)))for k in range(1,153,7)])
    # Light behind a slow turning desk fan.
    bounce((1.871,-.218,1.197),(1.07,.036,.541),(1.,.397,.113),[(1,24.),(38,27.),
       (77,21.),(115,23.),(148,31.)],.183,True)
    bounce((1.366,.836,.739),(1.095,.008,.563),(1.,.523,.271),38.,.41,True)
    bounce((.202,-.641,1.113),(1.07,.027,.503),(.362,.623,.88),42.,.69)
    bounce((.513,-.094,1.802),(.579,-.171,.649),(1.,.598,.347),47.,.51,True)
    focus(scene,[(1,1.39),(22,1.466),(39,1.409),(62,1.29),(86,1.14),
          (107,1.017),(126,.953),(148,.871)],4.486)
    exposure(scene,[(1,-.436),(29,-.294),(73,-.509),(114,-.28),(150,-.461)])


def cooling(actors,scene,n):
    patient,helper=actors["patient"],actors["extra0"]
    collar_fit(helper,-.005)
    collar_fit(patient,.102)
    # A target on the actual forehead travels with the shiver and the
    # nod. The flannel is held in the creases beneath the first knuckles.
    face=portrait(patient)
    p=nose(patient)
    temple=min((v.co*patient["scale"] for v in face.data.vertices),
         key=lambda q:q.y+.61*abs(q.x-p.x+.014)+3.*abs(q.z-p.z-.047))
    cotton=W.cloth("8 Flannel",(.389,.493,.528),(.631,.753,.746),thread=.0029)
    hem=W.cloth("8 Edge",(.074,.171,.242),thread=.0031)
    wrapped=empty("8 Held flannel")
    def crease(u,v):
        x,y=u-.5,v-.5
        drape=.053*max(0.,2.*abs(y)-.56)**2
        wave=.0061*cos(y*18.+x*8.)+.0028*cos(y*31.-x*14.)
        return (x*.147,.197*y+.003*sin(u*17.),wave-.043*x*x-.029*y*y-drape)
    ob=profile("Wet cotton",cotton,crease,29,45,wrapped,.017)
    ob.data.materials.append(hem)
    for p in ob.data.polygons:
        if p.index//29 in (3,5,40,42):p.material_index=1
    hand=glove_space(helper)
    aim=empty("8 Palm direction")
    aim.rotation_mode="QUATERNION"
    ctrl=helper["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    ctrl.target=aim
    ctrl.owner_space="WORLD"
    ctrl.target_space="WORLD"
    reach=helper["arm"].pose.bones["RightForeArm"].constraints[-1].target
    matlist=[]
    last=None
    for f,m in enumerate(skin_frames(patient,"Head"),1):
        t=H.keyed([(1,0.),(23,.014),(31,.367),(45,.983),(49,1.),(84,1.),(92,.824),
               (99,.693),(108,.871),(115,1.),(131,1.),(143,.67),(149,.53)],f)
        start=V(H.keyed([(1,(.444,-.177,.623)),(17,(.522,-.131,.692)),(31,(.716,-.094,.941)),
                         (68,(.844,-.122,.942)),(99,(.971,-.146,.846)),(147,(.877,-.148,.849))],f))
        front=m.to_quaternion()@V((-.126,-.801,.583))
        normal=U.lerp(front,t*.839).normalized()
        q=U.rotation_difference(normal)@Quaternion(U,-.079-.321*t)
        anchor=start.lerp(m@temple+normal*.012,t)
        target=anchor-q@V((.078,-.007,-.03))
        reach.location=target
        reach.keyframe_insert("location",frame=f)
        rot=q@hand[f-1].to_quaternion().inverted()@helper["mats"]["RightHand"][f-1].to_quaternion()
        if last and rot.dot(last)<0:rot.negate()
        last=aim.rotation_quaternion=rot
        aim.keyframe_insert("rotation_quaternion",frame=f)
        matlist.append(Matrix.Translation(anchor)@q.to_matrix().to_4x4())
    fasten(wrapped,matlist,(0.,0.,0.))


def insects(s):
    slate(s,"vhs","An infrared light picks out the frayed tie on a sleeping net. The camera follows a tiny shadow from her knuckles to her ear.",
        [(1,"distant roosting birds and cicadas under thin close buzzing"),(14,"fabric taps wall"),
         (32,"wings buzz against net"),(41,"hands separate"),(52,"sharp slap on wrist"),
         (63,"sleeve rubs"),(82,"rings in mattress"),(97,"another thin whine on right"),
         (116,"palm brushes ear"),(134,"quick swat"),(145,"insect crosses microphone"),
         (152,"faster swat"),(168,"cloth rustle and an angry exhale")])
    s["scan8"].update(strain=153,pickup=.981,wear=.793)
    s.update(light_scale=.361,ambient_scale=.038,props={},ir_keys=[
        [1,33.],[19,27.],[36,9.5],[62,7.1],[91,12.],[113,13.],[141,19.],[166,28.],[180,37.]])
    s["set_opts"].update(bed_top=.537)
    act(s,11,"pain",[(1,.08),(19,.14),(37,.17),(51,.39),(62,.191),(79,.31),(99,.67),
                      (118,.83),(128,.42),(147,.76),(168,.44),(180,.213)],
          [(1,.236,-.819),(35,-.24,-.76),(58,-.36,-.673),(75,.18,-.59),
           (96,-.831,.04),(115,-.64,.27),(128,.719,.648),(136,.14,.284),(145,.563,.04),(163,-.36,.17)],
          cut="ponytail01",outfit="zipper",dye=4,blink=[17,45,52,70,87,110,115,136,142,158],
          gripR=[(1,.247),(43,.169),(51,.058),(58,.18),(69,.33),(81,.16),(99,.22),(111,.058),
                 (122,.197),(141,.067),(159,.271),(178,.417)],
          gripL=[(1,.264),(36,.13),(50,.211),(53,.536),(64,.283),(87,.19),(127,.42),(157,.38)])
    pose(s,"Head","x",[(1,9),(37,14),(54,13),(67,19),(87,12),(99,-11),(113,-2),
         (123,9),(137,-17),(144,-14),(157,3),(172,6)])
    pose(s,"Head","y",[(1,3),(32,11),(55,-9),(84,5),(97,24),(116,14),(132,-18),(141,-29),
         (153,23),(171,7)])
    pose(s,"Head","z",[(1,4),(37,-3),(57,-8),(83,-2),(105,-17),(117,13),(139,-19),(159,4)])
    pose(s,"Spine","x",[(1,-3),(31,2),(52,7),(81,5),(101,-9),(121,4),(136,-7),(152,2),(174,13)])
    s["reach"][0].pop("jitter",None)
    s["reach"][0]["keys"][:2]=[[1,[-.139,.12,.773],1.],[37,[-.118,.125,.784],1.]]
    s["reach"][0]["keys"][-1]=[165,[-.125,.1,.778],.994]
    # Raise the struck hand. Her other palm follows the wrist rather
    # than the floor, even as the arm recoils.
    s["reach"].append(dict(bone="LeftForeArm",keys=[
        [1,[.142,.136,.781],.94],[36,[.11,.131,.792],1.],[50,[.127,.117,.793],1.],
        [53,[.115,.117,.749],1.],[59,[.119,.12,.769],1.],
        [85,[.131,.118,.782],.92],[118,[.126,.089,.774],.891],
        [148,[.14,.121,.771],.91],[178,[.153,.128,.766],.91]]))
    mark(s,[(1,(.659,-.942,1.383),(.34,.156,1.086)),
            (18,(.554,-.779,1.327),(.095,.27,.958)),(31,(.424,-.642,1.249),(.14,.139,.74)),
            (47,(.363,-.523,1.177),(.113,.126,.726)),(64,(.329,-.477,1.136),(.119,.129,.706)),
            (78,(.331,-.492,1.177),(.126,.146,.737)),(89,(.349,-.544,1.218),(.052,.189,.857)),
            (103,(.289,-.62,1.288),(-.037,.294,1.129)),(121,(.196,-.647,1.304),(-.04,.327,1.156)),
            (133,(.082,-.722,1.267),(-.072,.232,1.138)),(147,(-.082,-.865,1.19),(.012,.293,1.17)),
            (158,(-.211,-.991,1.153),(-.173,.251,1.11)),(177,(-.292,-1.066,1.303),(-.131,.242,.986))],
            [(1,43),(21,46),(34,61),(51,69),(67,74),(81,65),(103,45),(123,43),(136,32),(164,38)],.0026,.862,714)


def mesh_room(scene):
    baffle(.537,True)
    pillows(.537,True)
    bedspread(scene,None,.537,1,180,1.329,.741,True,1)
    hide("dm_alarm","dm_laundry","dm_pills","dm_specs","dm_book","dm_rad","dm_perfume","dm_glass","dm_water")
    paper=M("8 Celadon",(.09,.148,.101),rough=.916)
    iron=M("8 Curtain rod",(.063,.042,.031),metal=.497,rough=.361)
    for ob in scene.objects:
        if ob.name.startswith("wall_"):
            ob.data.materials.clear()
            ob.data.materials.append(paper)
    # Bell mesh, hand-tied to each side of the bed, loose curtain on the
    # near side. Actual ripples, with a tear worn through the right hem.
    lace=M("8 Screen",(.394,.412,.329),rough=.83,alpha=.248)
    cord=W.cloth("8 Cord",(.39,.361,.226),thread=.004)
    ring("8 Hanging",(0,1.171,2.191),.461,.009,iron)
    wire("8 Strap",[(0,.721,2.193),(.027,1.194,2.52),(0,1.636,2.171)],.007,cord)
    for side in (-1,1):
        def draw(u,v):
            ang=.116+u*2.99
            drape=sin(14*u*tau+v*2+.47*sin(17*u))*sin(pi*.5*v)+.157*cos(u*tau*27+v)
            band=exp(-((v-.637)/.137)**2)
            fall=sin(v*1.64)
            g=sin(ang)
            near=.16*exp(-((u-.04)/.218)**2)
            x=.458*g+fall*(.355+.284*g)+(.014+.041*v)*drape+band*.257
            y=1.163-cos(ang)*(.473+fall*.568)-near*fall+.037*drape
            if u<.3:y+=band*.139
            return side*x,y,2.185-v*2.014+.009*drape
        profile("Net",lace,draw,236,67,None)
        for u in (0.,1.):
            piping("Bound hem",cord,draw,[(u,j/84.) for j in range(85)],.003,None)
        for i in range(8):
            u=.0019*i
            piping("Stitch",lace,draw,[(u,j/64.) for j in range(65)],.0009,None)
        p=V(draw(0.,.427))
        for j in range(5):
            wire("8 Thread",[p,p+V((.011*j-.027,-.01,.036)),p+V((.012*j-.026,-.019,-.03-j*.011))],.001,cord)
        v=.637
        tip=V(draw(.0,v))
        for j in (0,1):
            wire("8 Cord",[tip+V((0,0,.021*j)),V((.859*side,.053,.896)),V((.868*side,.934,.85)),
                      V((.851*side,1.748,.887)),V(draw(1.,v))],.009,cord)
    # Moonlit jalousie shutters beyond the curtain on her right.
    lantern=M("8 Shutter glow",(.419,.551,.591),emit=(.26,.624,.817),emit_strength=.397)
    brass=M("8 Window frame",tex="wood.png",tile=.617)
    box("8 Shutters",(1.548,.016,1.627),(-.81,2.174,1.47),lantern,0.)
    for x in (-1.59,-.861,-.041):
        box("8 Frame",(.052,.091,1.698),(x,2.132,1.47),brass)
    for i in range(32):
        box("8 Slat",(1.512,.079,.013),(-.816,2.137,.666+.052*i),brass,
            .002,(35 if i>16 else 19,0,0))
    bounce((-.411,1.782,1.848),(.044,.388,1.156),(.583,.747,1.),16.,.631,True)
    bounce((.461,.662,1.421),(.119,.251,1.),(.881,.762,.583),12.,.41,True)
    bounce((-.318,-.306,1.215),(.002,.198,.812),(.783,.862,.895),12.5,.481,True)
    focus(scene,[(1,1.042),(12,1.122),(21,1.209),(33,.967),(47,.821),(63,.774),
                 (77,.79),(96,.987),(114,.969),(133,1.014),(144,1.083),(149,1.151),(175,1.386)],5.21)
    exposure(scene,[(1,-.317),(26,.048),(47,-.052),(84,.114),(112,.069),(141,-.194),
           (152,-.344),(177,-.098)])


def mosquito(index,seed):
    """Ankle-high in the weave. Use translucent wings against the lamp,
    a dark body against the hand and bright bands on the bent legs."""
    root=empty("8 Gnat")
    dark=M("8 Body",(.023,.019,.014),rough=.461)
    shine=M("8 Dusty wings",(.373,.424,.397),rough=.237,alpha=.739,emit=(.839,.907,.957),emit_strength=.623)
    ivory=M("8 Pale bands",(.367,.307,.216),rough=.636)
    sphere("8 Abdomen",(-.0034,0,.0059),.00094,dark,(3.49,.764,1.),root).rotation_euler.y=.407
    sphere("8 Thorax",(.0001,0,.0044),.00121,dark,(1.24,.873,1.12),root)
    sphere("8 Eye",(.0015,0,.0041),.00086,dark,(1.,1.22,.93),root)
    rod("8 Mouth",(.0018,0,.0039),(.0049,0,.00045),.000152,dark,7,parent=root)
    for sign in (-1,1):
        for j in range(3):
            x=(j-1)*.0034
            foot=V((x*1.83,sign*(.0037+.0006*j),.00014))
            shin=V((x,sign*(.0018+.0003*j),.0041+.0007*j))
            rootleg=V((x*.21,sign*.00064,.0043))
            rod("8 Leg",rootleg,shin,.000163,dark,6,parent=root)
            rod("8 Leg",shin,foot,.000142,dark,6,parent=root)
            rod("8 Band",shin.lerp(foot,.31),shin.lerp(foot,.51),.000161,ivory,6,parent=root)
        wing=sphere("8 Wing",(-.0033,.00171*sign,.0057),.00123,shine,(3.29,.843,.113),root)
        wing.rotation_euler=(0.,.23,-.477*sign)
        key(wing,"rotation_euler",[(f,((.24+.92*sin(index*.73+f*4.571))*sign,
             .27+.74*cos(index*.69+f*4.571),-.431*sign)) for f in range(1,181,2)])
    factor=seed.uniform(1.22,1.67) if index else 1.586
    root.scale=(factor,)*3
    return root


def wings(a,scene,n):
    collar_fit(a,.102)
    for ob in a["meshes"]:
        if ob.type=="MESH":
            mat=W.cloth("8 Piqué",(.111,.092,.062),(.241,.193,.133),thread=.0034)
            for slot in ob.material_slots:slot.material=mat
            smooth=ob.modifiers.new("8 Soft knees","SMOOTH")
            smooth.factor=.248
            smooth.iterations=3
            sub=ob.modifiers.new("8 Finish","SUBSURF")
            sub.levels=sub.render_levels=1
    rng=Random(967)
    # The broad swat is directed around her own wrist, which recoils by
    # four centimetres and causes the sleeve to brush the bedcover.
    actor=a["arm"]
    wrist=actor.pose.bones["RightForeArm"].constraints[-1].target
    turn=empty("8 Palm")
    turn.rotation_mode="QUATERNION"
    anchor=actor.pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    anchor.owner_space="WORLD"
    anchor.target_space="WORLD"
    anchor.target=turn
    key(anchor,"influence",[(1,0.),(32,.04),(39,.176),(49,1.),(86,1.),
             (98,0.),(103,0.),(115,.726),(121,.682),(132,0.)])
    hand=glove_space(a)
    target=mosquito(0,rng)
    for f in range(1,n+1):
        left=a["bp"]["LeftHand"][f-1]
        p=left+V((.004,-.017,.031))
        if f<=52:
            loc=p+V(H.keyed([(1,(.257,-.137,.421)),(13,(.17,-.107,.236)),(22,(.106,-.09,.154)),
                   (32,(.013,-.056,.048)),(38,(.01,.009,.0)),(51,(.0,.0,.0))],f))
            if f<36:loc+=V((cos(f*1.1)*.009,.008*sin(f*.71),.006*sin(f*.947)))
            target.location=loc+V((.007,-.035,-.023))
            target.rotation_euler=(.001,-.72,.521+sin(f*.427)*.319)
            target.keyframe_insert("location",frame=f)
            target.keyframe_insert("rotation_euler",frame=f)
        if 36<=f<=95:
            press=V(H.keyed([(36,(-.173,.026,.006)),(44,(-.052,-.019,.166)),(49,(-.021,.002,.104)),
                 (52,(0.,0.,.018)),(54,(.006,.001,.021)),(59,(.017,.022,.027)),(65,(.005,-.005,.022)),
                 (71,(.014,.018,.025)),(81,(.001,-.001,.019)),(87,(-.032,.002,.064)),
                 (95,(-.123,.001,.149))],f))
            q=Quaternion(U,-.276+.126*cos(21*f/n))@Quaternion(V((0.,1.,0.)),.231)
            wrist.location=p+press-q@V((.079,.0,.0))
            wrist.keyframe_insert("location",frame=f)
        elif 101<=f<=131:
            focus=a["bp"]["Head"][f-1]
            offset=H.keyed([(101,(-.152,-.181,-.086)),(111,(-.173,-.151,.021)),
               (116,(-.124,-.108,-.041)),(123,(-.126,-.109,-.034)),(131,(-.258,-.181,.061))],f)
            wrist.location=focus+V(offset)
            wrist.keyframe_insert("location",frame=f)
            q=Quaternion(V((0.,1.,0.)),-pi*.52)@Quaternion(V((1.,0.,0.)),.14)
        else:continue
        rot=q@hand[f-1].to_quaternion().inverted()@a["mats"]["RightHand"][f-1].to_quaternion()
        if turn.rotation_quaternion.dot(rot)<0.:rot.negate()
        turn.rotation_quaternion=rot
        turn.keyframe_insert("rotation_quaternion",frame=f)
    for ob in target.children_recursive:in_print(ob,1,51)
    for j in range(9):
        gnat=mosquito(j+1,rng)
        phase=rng.uniform(0.,tau)
        flight=[]
        facing=[]
        for f in range(1,n+1):
            angle=phase+f*(.059+j*.0039)
            head=a["bp"]["Head"][f-1]
            drift=V((.379*cos(angle)+.071*sin(2.2*angle),-.126+.262*sin(angle),
                          .083+.134*sin(1.71*angle)+.053*cos(2.51*angle)))
            v=head+drift
            if j==1:
                v=V(H.keyed([(1,(-.181,.589,1.221)),(52,(-.351,.236,1.271)),
                      (93,(-.261,.241,1.158)),(113,(-.161,.31,1.172)),(123,(-.347,.214,1.248)),
                      (132,(-.061,-.261,1.338)),(142,(-.188,-.587,1.191)),
                      (146,(-.042,-.671,1.175)),(152,(.274,-.612,1.143)),(163,(.437,-.309,1.392))],f))
            v+=V((.016*cos(f*.327+phase),.011*sin(f*.413+phase),.009*sin(f*.711+phase)))
            flight.append((f,tuple(v)))
            facing.append((f,(.267*cos(angle),.43*sin(angle),angle+1.57)))
        key(gnat,"location",flight)
        key(gnat,"rotation_euler",facing)

