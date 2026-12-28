"""The observation port. Two adults in fictional protective costumes.
The custodian gestures for privacy. A second witness turns to watch from
the far bench. The shot ends on the corridor notice and a hand on glass.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","Two sealed figures across the observation glass. He spots the camera and covers the pane. The red indicator reflects from the visor.",
       [(1,"fluorescent hum through glass"),(12,"small pilot light clicks"),(26,"paper and desk trolley behind partition"),
        (39,"moving cables creak"),(56,"heavy boots approach the glass"),(68,"first muffled call"),
        (77,"fabric swish"),(93,"tubing rattles against the visor"),
        (107,"second indistinct command behind the glass"),(118,"rubber palm taps glass"),
        (127,"palm smears across glass"),(131,"operator stumbles back"),(143,"door latch shaken")])
    s.update(fx={},props={},pos=(-.68,.651,0.),yaw=3,ambient_scale=.151,light_scale=.529,
       clips=[dict(clip="Walking_Scan_with_Sudden_Look_Back",src="office_lib0.glb",**{"from":0,"to":150,"speed":.882})])
    s["scan8"].update(strain=131,grab=116,pickup=1.173,wear=.961)
    s.setdefault("set_opts",{}).update(win=(-1.294,.398,.938,1.96),tube_e=47.)
    b=s["extras"][0]
    for ex in [s,b]:
        for k in ("pose_add","hood","suit","gloves","boots","inplace","reach","coat"):ex.pop(k,None)
    s.update(inplace=.001,path=[(1,(.0,-.326,.0)),(118,(.0,-.326,.0)),
             (121,(-.023,-.292,.0)),(127,(-.082,-.119,.0)),
             (135,(-.1,.076,.0)),(144,(-.081,.24,.0)),(151,(-.036,.383,.0))])
    b.update(pos=(.726,1.28,.0),yaw=-58)
    act(s,11,"speak",[(1,.091),(31,.203),(43,.238),(55,.113),(64,.49),(66,.139),(69,.649),
        (73,.188),(81,.136),(94,.284),(100,.486),(104,.209),(108,.852),(112,.349),
        (116,.531),(121,.103),(128,.319),(141,.103)],
        [(1,-.737,-.068),(17,-.623,.01),(31,.631,-.169),(38,.236,.081),(53,.029,.068),
         (74,.136,.11),(93,.082,.231),(109,-.183,.134),(134,.291,.054),(150,.131,.084)],
        shirt="driver",pocket=False,tuck=True,lived=True,wear=1.29,hair=False,
        blink=[9,23,42,54,76,93,98,116,131,148],
        gripR=[(1,.34),(40,.39),(73,.44),(87,.263),(109,.112),(124,.063),(145,.136)],
        gripL=[(1,.358),(31,.541),(61,.279),(118,.412),(149,.414)])
    act(b,6,"dread",[(1,.176),(47,.243),(63,.316),(78,.623),(118,.391),(147,.41)],
        [(1,-.291,-.632),(53,-.162,-.589),(65,.451,.147),(105,-.167,-.249),(137,.481,.091)],
        hair=False,blink=[17,39,47,63,77,115,139],gripR=[(1,.47),(113,.3)],outfit="zipper",dye=0)
    pose(s,"Head","x",[(1,3),(33,-7),(49,-4),(63,-9),(106,-15),(123,-17),(147,-19)])
    pose(s,"Head","y",[(1,-29),(19,-31),(33,3),(48,-9),(57,2),(78,1),(95,1),(128,3)])
    pose(b,"Head","x",[(1,22),(49,16),(63,2),(113,0),(135,6)])
    pose(b,"Head","y",[(1,4),(54,7),(69,41),(103,36),(146,48)])
    mark(s,[(1,(.216,-3.774,1.582),(.503,-2.591,1.476)),
         (12,(.073,-3.694,1.621),(.224,-2.221,1.456)),
         (24,(-.271,-3.586,1.57),(-.251,.212,1.274)),
         (39,(-.471,-3.482,1.51),(-.233,.086,1.391)),
         (58,(-.481,-3.329,1.487),(-.337,-.241,1.308)),
         (74,(-.558,-3.192,1.521),(-.467,-.844,1.281)),
         (95,(-.517,-3.121,1.48),(-.604,-1.301,1.264)),
         (107,(-.512,-3.09,1.474),(-.517,-1.766,1.342)),
         (118,(-.524,-3.114,1.465),(-.546,-2.104,1.397)),
         (125,(-.618,-3.172,1.351),(-.548,-2.151,1.365)),
         (132,(-.427,-3.591,1.271),(-.321,-1.696,1.353)),
         (140,(-.169,-3.871,1.371),(-.446,-2.186,1.376)),
         (150,(-.11,-3.946,1.302),(-.423,-2.081,1.271))],
        [(1,45),(13,38),(24,34),(57,41),(71,43),(92,47),(111,38),
         (125,36),(134,32),(148,28)],.0046,1.16,819)





def hood(a,shell,edge,lens,lining,lead):
    # Individually fitted inflated cap. The vertical return terminates at
    # the visor rim on each level instead of clipping through the glass.
    head=V(a["arm"].data.bones["Head"].head_local)*a["scale"]
    root=empty("8 Cowl")
    fasten(root,skin_frames(a,"Head"),head)
    y0=-.066 if lead else -.038
    def glass(u,v):
        a=(u-.5)*2.073
        h=(v-.5)*.203
        r=.153-.007*cos(a*9.)*h
        return (r*sin(a),y0-r*cos(a)-.007*cos(17*h),.092+h)
    profile("Face shield",lens,glass,34,18,root)
    def cowl(u,v):
        h=.092+.203*(v-.5)
        t=2.073*.5+(tau-2.073)*u
        r=.152+.004*sin(12.*t+v*3.)+.002*sin(t*19+11*v)
        return r*sin(t),y0-r*cos(t),h
    profile("Gusset",shell,cowl,61,23,root,.005)
    def cone(u,v):
        angle=tau*u
        r=.154*cos(pi*v*.5)
        crease=.004*sin(angle*14+.91*v)
        return r*sin(angle),y0-r*cos(angle),.193+.087*sin(v*pi*.5)+crease*(1.-v)
    profile("Lid",shell,cone,82,14,root,.003)
    def collar(u,v):
        a=tau*u
        r=.157+.041*v+.01*sin(a*9+v*5)*v+.016*exp(-((v-.41)/.064)**2)
        x=r*sin(a)
        y=y0-r*cos(a)+.039*v
        return x,y,-.004-.198*v+.055*v*cos(a)**2+.018*sin(6*a-4*v)*v
    profile("Apron",shell,collar,74,22,root,.004)
    for v in (.173,.814,.837):
        piping("Braid",edge if v<.3 else lining,collar,[(i/60,v) for i in range(61)],.003,root)
    for v in (0.,1.):
        piping("Seal",edge,glass,[(i/36,v)for i in range(37)],.011,root)
        piping("Seal",edge,glass,[(v,i/14)for i in range(15)],.011,root)
        pts=[V(glass(i/36,v))+U*(.017 if v else -.016) for i in range(37)]
        wire("8 Seam",pts,.004,lining,root)
    # A handful of reflections from the strip lights curve with the glass.
    trim=M("8 Stripe",(.661,.814,.934),rough=.119,alpha=.116,
        emit=(.671,.837,1.),emit_strength=.671)
    for u0,u1,v,w in ((.116,.298,.831,.028),(.36,.491,.831,.028),
                  (.516,.743,.831,.028),(.628,.862,.121,.011),(.851,.896,.686,.164)):
        profile("Reflection",trim,lambda u,t:V(glass(u0+(u1-u0)*u,v+w*t))+V((.0,-.001,.0)),11,2,root)
    steel_rim=steel()
    for side in (-1,1):
        x=.153*side
        rod("8 Bracket",(x*.93,y0,.076),(x*1.09,y0,.076),.059,edge,26,parent=root)
        rod("8 Bracket",(x*1.11,y0,.076),(x*1.134,y0,.076),.037,steel_rim,23,parent=root)
        for z in (.039,.099,.156):
            p=V(glass(.0 if side<0 else 1.,z/.203))
            sphere("8 Stud",p+V((.009*side,-.006,0.)),.005,steel_rim,parent=root)
    return root


def coverall(a,n,lead):
    if lead:
        tint=(.521,.279,.012)
        tone=(.814,.578,.086)
    else:
        tint=(.027,.146,.341)
        tone=(.157,.331,.593)
    shell=W.cloth("8 Folded nylon",tint,tone,thread=.0044,rough=.55)
    lining=W.cloth("8 Binding",(.661,.687,.676),thread=.0039,rough=.69)
    edge=M("8 Dark piping",(.018,.028,.039),rough=.41)
    lens=M("8 Visor",(.096,.166,.187),rough=.117,metal=.219,alpha=.194,spec=.813)
    gauntlet=W.cloth("8 Glove",(.062,.096,.087),(.098,.156,.13),thread=.0023,rough=.511)
    for mesh in a["meshes"]:
        for idx in range(len(mesh.data.materials)):mesh.data.materials[idx]=shell
    for part in bpy.context.scene.objects:
        if part.parent!=a["arm"] or part.type!="MESH" or part in a["meshes"]:continue
        if part.name.startswith(("Portrait","Eyes","Brow","Lashes","Teeth","Nail")):
            continue
        if part.name.startswith(("8 Collar","8 Shirt stud","8 Belt","8 Stand","8 Shirt tails",
                                 "8 French cuff","8 Bound edge","Ribbed cuff","Wrist yarn")):
            part.hide_render=True
            continue
        fabric=gauntlet if part.name.startswith("Fingers") else edge if part.name.startswith(("8 Seam","8 Facing","8 French")) else shell
        for i in range(len(part.data.materials)):part.data.materials[i]=fabric
    for side in ("Left","Right"):
        # Broad rolled gauntlet over the entire sleeve, then an elastic
        # return to the knuckle. Both rings follow the elbow flexion.
        rows=[(-.151,.083),(-.148,.087),(-.139,.087),(-.137,.082),
              (-.104,.079),(-.079,.074),(-.057,.074),(-.033,.062),
              (-.016,.056),(-.009,.049),(.003,.046),(.007,.039),
              (.005,.033),(.003,.018),(.002,.001)]
        cuff=rail("8 Cuff",[(0.,0.,z,r*.993,r)for z,r in rows],gauntlet,32)
        ring("8 Trim",(0.,.0,-.141),.086,.003,lining,parent=cuff)
        ring("8 Trim",(0.,.0,-.118),.081,.003,lining,parent=cuff)
        cuff.rotation_mode="QUATERNION"
        for f,(elbow,wrist) in enumerate(zip(a["bp"][side+"ForeArm"],a["bp"][side+"Hand"]),1):
            q=(wrist-elbow).to_track_quat("Z","Y")
            if q.dot(cuff.rotation_quaternion)<0.:q.negate()
            cuff.rotation_quaternion=q
            cuff.location=wrist
            cuff.keyframe_insert("location",frame=f)
            cuff.keyframe_insert("rotation_quaternion",frame=f)
    hood(a,shell,edge,lens,lining,lead)
    # A coiled cable from the ceiling trolley sways behind his shoulder.
    start=V(a["arm"].data.bones["neck"].head_local)*a["scale"]+V((.116,.131,-.089))
    body=skin_frames(a,"neck")
    back=empty("8 Cable mount")
    fasten(back,body,start)
    rod("8 Mount",(.0,-.093,.0),(.0,.037,.0),.037,edge,parent=back)
    plug=V((-.172,-.384,2.631)if lead else(1.273,1.417,2.631))
    cable=wire("8 Lead",[(0.,.0,.0)]*99,.011,lining,smooth=False)
    box("8 Socket",(.149,.196,.078),plug,edge,.013)
    for j,mat in enumerate(body):
        f=j+1
        if f%3!=1 and f<n:continue
        joint=mat@start
        for i,pt in enumerate(cable.data.splines[0].points):
            t=i/98
            p=joint.lerp(plug,t)
            t1=10*t*tau+.276*sin(.11*f)
            v=min(1.,min(t,1.-t)*6.)
            p.x+=sin(pi*t)*(.347+.114*sin(.117*f+t*3))+.039*v*sin(t1)
            p.y+=sin(pi*t)*.274+.039*v*cos(t1)
            p.z-=.13*sin(pi*t)+v*.016*sin(t1)
            pt.co=(*p,1.)
            pt.keyframe_insert("co",frame=f)



def look(a):
    # Independent head tracking as the walk cycle passes the second worker.
    target=empty("8 Hood turns")
    target.rotation_mode="QUATERNION"
    c=a["arm"].pose.bones["Head"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    yaw=[(1,-.661),(19,-.743),(26,-.537),(37,.337),(46,.679),
         (56,.24),(63,-.051),(72,-.024),(85,.073),(94,.094),
         (106,-.067),(117,-.147),(129,-.047),(137,.11),(149,.193)]
    nod=[(1,.163),(13,.112),(34,.039),(44,.146),(56,.061),(63,-.017),
         (69,.074),(77,-.078),(87,-.036),(97,-.061),(106,-.14),
         (113,-.17),(121,-.096),(131,.101),(145,-.031)]
    for j,m in enumerate(skin_frames(a,"Head")):
        f=j+1
        old=a["mats"]["Head"][j].copy()
        r=Quaternion(U,H.keyed(yaw,f))@Quaternion((1.,0.,0.),H.keyed(nod,f))
        r=r@Quaternion((.0,1.,.0),.074*sin(.141*f))
        q=r@m.to_quaternion().inverted()@old.to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=f)
        new=(q@old.to_quaternion().inverted()).to_matrix().to_4x4()@old
        new.translation=old.translation
        a["mats"]["Head"][j]=new


def knock(a):
    from modern8_contact import plant
    wrist=[(1,(-.734,.228,1.127),.0),(73,(-.798,-1.734,.718),.0),
         (83,(-.837,-1.886,.931),.217),(95,(-.947,-2.046,1.216),.673),
         (106,(-.783,-2.24,1.338),.972),(113,(-.67,-2.272,1.281),1.),
         (118,(-.587,-2.511,1.319),1.),(120,(-.589,-2.478,1.319),1.),
         (122,(-.595,-2.511,1.328),1.),(125,(-.613,-2.507,1.292),1.),
         (130,(-.697,-2.489,1.223),1.),(141,(-.823,-2.476,1.214),1.),
         (150,(-.842,-2.516,1.147),1.)]
    plant(a,"Right",wrist,[(1,(-.883,.228,1.121)),(81,(-1.023,-1.566,1.064)),
         (108,(-1.026,-2.169,1.069)),(121,(-.945,-2.264,1.032)),(150,(-.99,-2.257,.971))])
    c=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    target=empty("8 Palm")
    target.rotation_mode="QUATERNION"
    c.owner_space=c.target_space="WORLD"
    c.target=target
    key(c,"influence",[(1,.0),(87,.0),(97,.639),(112,1.)])
    for j,m in enumerate(glove_space(a)):
        f=j+1
        t=H.keyed([(1,.413),(98,.433),(108,.317),(117,.176),(121,.126),(133,-.042),(150,-.138)],f)
        goal=Quaternion((.0,1.,.0),t)@Matrix(((.0,1.,.0),(.0,.0,1.),(1.,.0,.0))).to_quaternion()
        q=goal@m.to_quaternion().inverted()@a["mats"]["RightHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=f)


def pane():
    hide("hood","ev_bsl","bsl","ev_biobag","ev_centri","ev_rotor","ev_seq","flask","petri","rack","tube","scope","centrifuge","lab_crt","crt_glow","ev_wboard")
    rubber=M("8 Safety seal",(.014,.017,.021),rough=.411)
    blue=W.cloth("8 Binders",(.024,.079,.114),thread=.003)
    black=M("8 Type",(.011,.014,.018),rough=.488)
    steel_g=M("8 Glare",(.181,.247,.277),metal=.489,rough=.296)
    paper=M("8 Notice",(.813,.564,.131),rough=.489)
    label=M("8 Files",(.626,.631,.611),rough=.781)
    red=M("8 Privacy pilot",(.457,.008,.011),emit=(1.,.016,.001),emit_strength=2.63)
    glare=M("8 Echo",(.411,.663,.873),emit=(.197,.413,.734),emit_strength=.891,alpha=.074)
    # The opening is 1.692 m by 1.022. Both gaskets lean into the glass.
    for j in (0,1):
        y=-2.691+.093*j
        for x in (-1.294,.398):
            box("8 Gasket",(.033,.031,1.026),(x,y,1.449),rubber,.008)
            for k in range(9):
                p=(x+(.024 if x>.0 else -.024),y-.013,.968+.118*k)
                sphere("8 Cap",p,.008,steel_g,(1.,.621,1.))
        for z in (.938,1.96):
            box("8 Gasket",(1.715,.032,.033),(-.448,y,z),rubber,.008)
    for i in range(3):
        # Reflection fixed to the glass. Out-of-focus duplicate fluorescent bars.
        x=-1.044+i*.546
        box("8 Outer light",(.334,.002,.031),(x,-2.604,1.831-.02*i),glare,0.,(0,3,0))
        box("8 Outer light",(.339,.002,.014),(x,-2.601,1.803-.02*i),glare,0.,(0,3,0))
    box("8 Rule",(.389,.031,.297),(.691,-2.664,1.49),black,.014)
    box("8 Notice",(.372,.009,.282),(.691,-2.684,1.49),paper,.004)
    print_on("8 Ruling","RESEARCH     B",(.691,-2.699,1.581),.039,black)
    print_on("8 Ruling","NO CAMERAS",(.691,-2.699,1.473),.049,black)
    print_on("8 Ruling","PRIVACY  OF  PATIENTS",(.691,-2.699,1.397),.024,black)
    box("8 Stripe",(.356,.01,.011),(.691,-2.69,1.543),black,.001)
    box("8 Wait",(.229,.084,.057),(.647,-2.682,1.719),rubber,.012)
    for i in range(6):
        sphere("8 Stop",(.567+.031*i,-2.728,1.721),.012,red if i<4 else steel_g)
    glow(red,[(1,2.41),(10,1.31),(12,3.41),(17,4.21),(118,1.731),(120,5.71),(138,1.619)])
    for i in range(6):
        x=.347+.076*i
        box("8 Ring file",(.069,.246,.287),(x,1.838,1.028),blue,.006)
        box("8 Index",(.047,.002,.086),(x,1.712,1.088),label,.0)
        print_on("8 Index","B%02d"%(7+i),(x,1.709,1.104),.024,black)
        ring("8 Ring",(x,1.712,.951),.013,.003,steel_g,V((.0,1.,.0)))
    for k in range(6):
        x=-1.934+(k//4)*.019+.014*cos(k)
        y=-.31+.541*(k%4)
        z=.951+(k//4)*.101
        box("8 Archive",(.287,.439,.099),(x,y,z),blue,.009,(0,0,-3+k))
        box("8 Paper",(.271,.404,.089),(x,y-.021,z),label,.004,(0,0,-3+k))
    box("8 Dark panel",(.874,.033,.407),(.0,3.952,1.541),rubber,.009)
    print_on("8 Door","RECORDS",(.0,3.925,1.593),.107,label)
    print_on("8 Door","WING   7",(.0,3.925,1.443),.067,paper)
    for i in range(6):
        box("8 Crossing",(.161,.037,.002),(-.527+.218*i,.061,.003),paper,.0)
    # A file under the second worker's arm diverts the first glance.
    return blue,label


def postcast(tid,s,scene,actors,n):
    blue,label=pane()
    a=actors["patient"]
    look(a)
    knock(a)
    bounce((.761,-3.73,1.411),(.433,-2.674,1.574),(.81,.933,1.),28.,.49,True)
    bounce((1.415,1.478,2.151),(-.294,-.717,1.384),(.351,.721,.938),228.,.669,True)
    bounce((-1.742,-1.748,1.831),(-.513,-.713,1.271),(1.,.743,.361),54.,.391,True)
    bounce((-.11,-2.678,2.134),(-.347,-1.869,1.287),(.486,.914,.93),22.,.561)
    bounce((-1.423,-1.799,1.394),(-.681,-2.067,1.379),(.971,.217,.086),
        [(1,1.),(48,2.7),(76,3.),(111,5.71),(118,9.27),(127,2.1),(150,6.8)],.209)
    focus(scene,[(1,1.151),(12,1.163),(21,2.136),(32,2.892),(49,2.379),
        (73,1.631),(91,1.319),(103,1.143),(114,.963),(121,.58),(134,1.21),(150,1.931)],5.127)
    exposure(scene,[(1,-.319),(11,-.527),(24,.013),(52,-.193),(77,-.71),(97,-.638),
              (115,-.346),(122,-.26),(132,-.57),(144,-.267)])
    a=actors["extra0"]
    # Nothing identifying is legible from outside.
    file=empty("8 Records")
    fasten(file,skin_frames(a,"LeftHand"),V(a["arm"].data.bones["LeftHand"].head_local)*a["scale"],
        Matrix.Rotation(-.477,4,'Y'))
    box("8 File",(.251,.048,.366),(.0,-.043,.011),blue,.011,parent=file)
    box("8 Ream",(.241,.034,.347),(.017,-.043,.011),label,.004,parent=file)
    coverall(actors["patient"],n,True)
    coverall(actors["extra0"],n,False)


def direct(tid,s,scene,actors,n):
    pass

