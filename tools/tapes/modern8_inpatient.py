"""Bedside night shifts. The camera has to negotiate actual rails and tubing.
The last bedside visit sees the first visitor's flowers withered and shed."""
from modern8_bed import *
import numpy as np


def prepare(tid,s):
    s.update(fx={},light_scale=.42,ambient_scale=.091)
    s["set_opts"].update(tube_e=8.,flicker=.02,dead_b=True,bed_top=.62)
    if tid=="sy_coma":
        s["set_opts"].update(bed=[0.,1.],iso_gap=.519)
        s["pos"][2]+=.036
        slate(s,"vhs","A family makes the same journey for forty-one days. Four starts of a borrowed recorder, with the same white flowers by her pillow.",
              [(1,"low machine pad under the curtain"),(16,"someone walks outside"),
               (46,"restart, wet window and clock"),(69,"cable hits bed bar"),
               (91,"restart, weak reading lamp"),(117,"contact relay and a breath"),
               (136,"restart, noisier extractor"),(154,"a single dry petal falls"),(176,"distant alarm in another bay")])
        s["scan8"].update(cuts=[46,91,136],strain=46,grab=91,pickup=.713,wear=1.035)
        act(s,12,"still",[(1,.23),(36,.53),(69,.29),(122,.57),(142,.33),(174,.38)],
            outfit="ward",cut="ponytail01",standing=True,tight_collar=True,blink=[],lids=[(1,1.),(180,1.)],
            gripR=[(1,.168)],gripL=[(1,.169)])
        pose(s,"Head","z",[(1,13),(45,13),(46,-14),(90,-14),(91,-1),(135,-1),(136,-24),(180,-24)])
        pose(s,"Head","x",[(1,4),(45,3),(46,1),(90,2),(91,11),(135,12),(136,5),(180,3)])
        pose(s,"LeftHand","z",[(1,-3),(45,-3),(46,-9),(90,-9),(91,6),(135,6),(136,-14),(180,-14)])
        mark(s,[(1,(.331,-.381,1.941),(.057,1.228,.812)),(45,(.301,-.347,1.886),(.039,1.448,.888)),
             (46,(-.73,.571,1.4),(.116,1.468,.845)),(90,(-.704,.635,1.367),(.084,1.453,.84)),
             (91,(.636,.861,1.494),(.13,1.271,.872)),(135,(.627,.852,1.465),(.158,1.474,.836)),
             (136,(-.611,1.131,1.252),(.246,1.631,.927)),(180,(-.58,1.16,1.167),(.089,1.609,.854))],
             [(1,41),(45,43),(46,38),(90,39),(91,41),(135,39),(136,32),(180,43)],.0016,.337,339)
    elif tid=="sy_pneumonia":
        s["pos"][2]+=.043
        slate(s,"vhs","Someone sitting behind the rail keeps the camera low, then risks leaning across it as three bouts of ragged breathing leave the lamp swinging.",
              [(1,"ticking at the reading lamp"),(19,"metal tube creak and a breath"),
               (34,"first cough into the palm"),(58,"weight drops to pillow"),
               (73,"faster second spasm"),(90,"cable on the rail"),
               (109,"breath catches"),(132,"last sustained cough"),(161,"mattress shivers")])
        s["scan8"].update(strain=72,grab=131,pickup=.941,wear=.88)
        s["clips"]=[dict(clip="Cough_While_Sleeping",speed=v,hold=h,blend=4,**{"from":0,"to":40})
           for v,h in [(.88,12),(1.09,0),(.802,10)]]
        act(s,5,"pain",[(1,.23),(26,.37),(34,.91),(51,.56),(59,.33),(73,.84),
             (92,.27),(116,.44),(132,.92),(147,.51),(165,.28)],
            [(1,.09,.41),(13,-.26,.36),(26,-.11,-.46),(59,-.19,.13),(75,-.41,-.28),
             (102,-.79,.09),(121,-.63,.19),(145,-.24,-.18),(166,-.71,.11)],
            outfit="ward",cut="braid01",standing=True,tight_collar=True,blink=[8,21,34,48,71,78,93,116,126,136,158],
            gripL=[(1,.28),(33,.81),(56,.49),(75,.71),(96,.27),(134,.76),(159,.38)],
            gripR=[(1,.23),(25,.31),(36,.72),(56,.27),(77,.54),(104,.32),(125,.43),(141,.59),(168,.37)])
        pose(s,"Head","z",[(1,-22),(15,-15),(31,-8),(56,-21),(73,7),(92,15),(116,-12),(137,-18),(169,-33)])
        pose(s,"Head","x",[(1,-4),(27,8),(32,13),(55,-7),(69,8),(78,12),(104,-8),(129,8),(145,1),(169,-7)])
        pose(s,"Spine","x",[(1,2),(33,6),(50,-2),(69,8),(77,4),(101,-2),(128,5),(143,1),(164,-3)])
        s["reach"]=[dict(bone="RightForeArm",keys=[
           [1,[.115,1.294,.914],0.],[18,[.116,1.424,.989],.53],[38,[.14,1.591,1.018],.41],
           [61,[.161,1.41,.934],.15],[73,[.171,1.58,1.033],.49],[91,[.103,1.367,.958],.64],
           [103,[-.119,1.382,.947],.96],[119,[-.149,1.372,.955],.97],[134,[.081,1.512,.991],.38],
           [158,[.084,1.317,.944],.68],[169,[.092,1.282,.947],.45]])]
        mark(s,[(1,(-.519,.792,.962),(-.103,1.334,.901)),(18,(-.481,.923,.987),(.271,1.691,.922)),
             (37,(-.391,1.004,1.067),(.235,1.649,1.024)),(53,(-.373,1.083,1.083),(.299,1.73,.864)),
             (77,(-.321,1.187,1.147),(.261,1.674,1.044)),(103,(-.271,1.213,1.29),(.054,1.537,.933)),
             (122,(-.279,1.26,1.354),(.25,1.643,1.014)),(141,(-.249,1.292,1.416),(.236,1.66,.996)),
             (166,(-.17,1.326,1.385),(.255,1.716,.872))],
             [(1,41),(15,37),(41,36),(57,42),(71,37),(106,28),(118,29),(136,32),(148,35),(169,42)],.0027,1.681,211)
    else:
        slate(s,"vhs","A unit label on a rattling tray sends the camera up the wrong line just before the patient's arm jerks it taut.",
          [(1,"enamel dish vibrates on hardboard"),(19,"photographer clips the table"),
           (38,"fluid in a swinging bag"),(69,"small plastic knock"),(91,"wrist pulls the line"),
           (97,"pole rattles"),(118,"air catches"),(127,"second tug"),(151,"small shiver of the sleeve against metal")])
        s["scan8"].update(strain=97,grab=125,pickup=.85,wear=.96)
        s["pos"][2]+=.047
        s["set_opts"]["tube_e"]=13.
        s["clips"]=[dict(clip="Cough_While_Sleeping",speed=v,hold=h,blend=3,**{"from":0,"to":40})
           for v,h in [(.84,0),(.57,11),(.919,0)]]
        act(s,16,"fear",[(1,.27),(24,.66),(41,.27),(74,.51),(88,.91),(111,.43),(127,.71),(148,.79),(166,.48)],
            [(1,.58,-.31),(52,.21,.32),(79,.79,.41),(93,.53,.46),(108,.77,.21),(121,.81,.13),(151,.67,-.27),(167,.44,.39)],
            outfit="ward",cut="afro01",standing=True,tight_collar=True,blink=[13,39,68,87,104,119,126,146,158],
            gripR=[(1,.31),(44,.59),(87,.26),(104,.64),(139,.47),(151,.6),(168,.46)],
            gripL=[(1,.43),(36,.49),(81,.31),(94,.81),(119,.17),(129,.66),(153,.23),(164,.33)])
        pose(s,"Head","z",[(1,23),(37,11),(78,17),(86,32),(113,27),(125,19),(139,37),(161,21)])
        pose(s,"Head","x",[(1,3),(23,4),(76,-3),(94,7),(116,-4),(139,-6),(165,9)])
        s["reach"]=[dict(bone="LeftForeArm",keys=[
            [1,[.62,1.384,.886],1.],[23,[.639,1.403,.932],1.],[51,[.661,1.291,.899],1.],[71,[.64,1.347,.924],1.],
            [81,[.589,1.308,.961],1.],[91,[.433,1.221,1.058],1.],[102,[.462,1.273,.971],1.],
            [118,[.601,1.401,.944],1.],[127,[.453,1.29,1.093],1.],[148,[.704,1.375,.91],1.],
            [154,[.694,1.414,.939],1.],[168,[.606,1.29,.929],1.]])]
        mark(s,[(1,(1.319,-.073,1.27),(1.168,.379,.919)),(17,(1.327,-.031,1.308),(1.159,.413,.921)),
              (38,(1.371,.491,1.551),(1.023,1.543,1.688)),(55,(1.377,.726,1.64),(.954,1.533,1.653)),
              (76,(1.327,.827,1.583),(.821,1.396,1.293)),(96,(1.168,.813,1.313),(.543,1.331,.988)),
              (111,(1.098,.787,1.226),(.49,1.472,.964)),(132,(.964,.805,1.141),(.457,1.415,.982)),
              (151,(.943,.826,1.228),(.54,1.423,.941)),(169,(.874,.879,1.261),(.359,1.589,.988))],
             [(1,45),(15,47),(33,38),(45,51),(69,47),(91,39),(114,36),(125,31),(167,37)],.0047,1.36,453)



def quilt(scene,a,bed,palette,beats,mark=0.):
    """Take the clothed body in three poses. Lay a flexible surface over
    the knees and feet, account for tension across the gaps, then hand
    the fabric back to the springs and the actor's small breaths."""
    hold=scene.frame_current
    n=72
    grid=np.full((n+1,n+1),.009)
    x0,y0,z0=bed.location
    for f in [1,24,119]:
        scene.frame_set(f)
        graph=bpy.context.evaluated_depsgraph_get()
        for part in scene.objects:
            if part.type!="MESH" or part.parent!=a["arm"] or part.hide_render:continue
            if not part.name.startswith(("Creased trousers","Cotton sock","Hem binding","Ward blouse")):continue
            p=part.evaluated_get(graph)
            coords=np.empty(len(p.data.vertices)*3,dtype="float32")
            p.data.vertices.foreach_get("co",coords)
            m=np.array(p.matrix_world)
            xyz=coords.reshape(-1,3)@m[:3,:3].T+m[:3,3]-[x0,y0,z0]
            xyz=xyz[(xyz[:,1]<=mark+.07)&(xyz[:,1]>=-.989)&(xyz[:,2]>.0)]
            if not len(xyz):continue
            ix=np.clip(((xyz[:,0]+.492)/.984*n).round().astype(int),0,n)
            iy=np.clip(((xyz[:,1]+.957)/(.957+mark)*n).round().astype(int),0,n)
            np.maximum.at(grid,(iy,ix),xyz[:,2]+.029)
    scene.frame_set(hold)
    # Bend on the bias and on the weft, but do not let a stiff ridge
    # form where the skirt and trouser meshes meet.
    for _ in range(13):
        p=np.pad(grid,1,mode="edge")
        grid=np.maximum.reduce([grid,p[1:-1,2:]-.009,p[1:-1,:-2]-.009,p[2:,1:-1]-.013,p[:-2,1:-1]-.013])
    for _ in range(5):
        p=np.pad(grid,1,mode="edge")
        grid=.28*grid+.18*(p[1:-1,2:]+p[1:-1,:-2]+p[2:,1:-1]+p[:-2,1:-1])
    def shape(u,v):
        x=.984*(u-.5)
        over=(abs(x)/.492)**9
        x-=.015*over*(1. if x>0 else -1.)
        y=-.957+(.957+mark)*v
        pleat=.012*cos(u*27+v*4)*sin(17*v+u*2)+.0067*cos(48*u-6*v+sin(9*v))
        pleat+=.0033*sin(81*u+26*v)+.0026*cos(76*v-34*u)
        z=grid[round(v*n),round(u*n)]+pleat+.014-.093*over+.021*exp(-((v-.934)/.033)**2)
        return (x,y,z)
    weft=W.cloth("8 Wool blanket",palette,thread=.0058)
    selvage=W.cloth("8 Double turn",tuple(c*.46 for c in palette),thread=.0072)
    thread=cotton("Cotton weft")
    cloth=profile("Inpatient quilt",weft,shape,n,n,bed,.009)
    cloth.data.materials.append(selvage)
    cloth.data.materials.append(thread)
    for p in cloth.data.polygons:
        y,x=divmod(p.index,n)
        if y in (67,69):p.material_index=2
        elif y>63 or x in (0,1,70,71):p.material_index=1
    cloth.shape_key_add(name="Fit")
    lift=cloth.shape_key_add(name="Respiration")
    for p in lift.data:
        x,y,z=p.co
        t=exp(-((x-.029)/.284)**2-((y-.041)/.282)**2)
        p.co.z+=.016*t
        p.co.y+=.004*t
    key(lift,"value",beats)


def lead(name,points,material,radius=.003):
    # Cubic sleeve with moving anchor(s). Each list of positions may have
    # a different length. The latest actual point carries to the last frame.
    poses=[p if isinstance(p,list) else [p] for p in points]
    lead=wire(name,[p[0] for p in poses],radius,material,smooth=False)
    spline=lead.data.splines[0]
    spline.type="NURBS"
    spline.order_u=3
    spline.use_endpoint_u=True
    spline.resolution_u=10
    for control,p in zip(spline.points,poses):
        if len(p)<=1:continue
        for f,point in enumerate(p,1):
            control.co=(*point,1.)
            control.keyframe_insert("co",frame=f)
    return lead


def biometric(a,offset,which="Right"):
    # Clip the moving lead to the identity band rather than a static target.
    elbow=a["bp"][which+"ForeArm"]
    wrist=a["bp"][which+"Hand"]
    path=[w+(e-w).normalized()*.042+V((0.,0.,.025)) for w,e in zip(wrist,elbow)]
    clip=box("8 Meter",(.025,.035,.023),(0,0,0),M("8 Transducer",(.077,.083,.069)),.008)
    key(clip,"location",list(enumerate(path,1)))
    led=M("8 LED",(.18,.66,.041),emit=(.311,.941,.054),emit_strength=.55)
    sphere("8 LED",(0.,0.,.012),.0031,led,(1.,1.,.6),clip)
    glow(led,[(f,2.4 if f%34 in (0,1,2,3) else .11) for f in range(1,len(path)+1)])
    dark=M("8 ECG wire",(.039,.041,.037),rough=.39)
    end=V((offset-.426,1.39,.767))
    lead("8 Monitor wire",[path,[(p*.76+end*.24)+V((-.019,-.092,.047)) for p in path],
         [(p*.34+end*.66)+V((-.029,-.177,-.073)) for p in path],
         end,(offset-.561,1.386,.383),(offset-.639,1.779,.242),
         (offset-.52,2.193,1.033),(offset-.49,2.168,1.319),(offset-.107,2.162,1.396),
         (offset+.561,2.16,1.363),(offset+.927,2.056,1.358)],dark,.0031)


def visits(scene,n):
    # The waterline, four cards and five real flower heads change between
    # visits. One last floret comes loose during the final, quiet approach.
    hide("dm_grape","dm_card","dm_jug","dm_tissue","dm_cup")
    porcelain=M("8 Vase",(.249,.31,.272),rough=.316)
    olive=M("8 Cut stem",(.083,.114,.035))
    paper=cotton("Calling cards",True)
    ink=M("8 Visiting ink",(.073,.053,.103))
    vase=empty("8 Left on cupboard",(.646,1.703,.783))
    cup=rail("8 Water jug",[(0.,0.,z,r,r)for z,r in [(0,.056),(.004,.071),(.043,.076),(.119,.071),(.155,.053),(.16,.055),(.163,.05),(.144,.044)]],porcelain,36)
    cup.parent=vase
    ring("8 Fine lip",(0.,0.,.163),.052,.004,olive,parent=vase)
    for i,(w,h) in enumerate([(.097,.136),(.118,.112),(.134,.143),(.117,.098)]):
        card=empty("8 Another visitor",(.798+i*.014,1.898-.076*i,.782))
        box("8 Folded note",(w,.006,h),(0,0,h*.5),paper,.002,parent=card)
        print_on("8 Ink",["GET WELL","DEAR JO","THINKING","SOON"][i],(0,-.0034,h*.69),.0144,ink,parent=card)
        for j in range(4):
            wire("8 Names",[(-.033+.007*k,-.0037,.044-.008*j+.002*sin(k*1.5+i+j))for k in range(9)],.0009,ink,card)
        card.rotation_euler=(-.23,.018*i,-.28-i*.064)
        if i:
            key(card,"scale",[(i*45,(0.,0.,0.)),(i*45+1,(1.,1.,1.))])
    petal=M("8 White dahlia",(.73,.648,.524),rough=.643)
    bs=petal.node_tree.nodes.get("Principled BSDF")
    key(bs.inputs[0],"default_value",[(1,(.81,.718,.54,1.)),(45,(.81,.718,.54,1.)),(46,(.71,.53,.37,1.)),(90,(.71,.53,.37,1.)),
        (91,(.381,.221,.097,1.)),(135,(.381,.221,.097,1.)),(136,(.163,.083,.043,1.))])
    seed=M("8 Disc",(.289,.112,.017))
    for j in range(5):
        t=j*2.37
        x,y,z=.097*cos(t),.076*sin(t),.342+.042*cos(2*t)
        root=empty("8 Cut blossom",(.031*cos(t),.021*sin(t),.142))
        root.parent=vase
        wire("8 Flower stem",[(0,0,0),(x*.19,y*.32,.076),(x,y,z-.142)],.0043,olive,root)
        centre=(x,y,z-.142)
        sphere("8 Calyx",(x,y+.003,z-.152),.0142,olive,(.83,.749,1.),root)
        sphere("8 Disc",centre,.011,seed,(1.,1.,.81),root)
        for p in range(12):
            u=p*tau/12
            pos=(x+.019*cos(u),y-.012,z-.142+.021*sin(u))
            leaf=sphere("8 Leaf",pos,.011,petal,(.82,.48,1.78),root)
            leaf.rotation_euler=(.24,pi/2-u,.22*cos(u))
            if j==3 and p==7:
                broken=leaf
        angle=(j%3-1)*.61
        key(root,"rotation_euler",[(1,(0.,0.,0.)),(45,(0.,0.,0.)),(46,(.14,angle*.12,0.)),(90,(.14,angle*.12,0.)),
                (91,(.36+.044*j,angle*.47,-.09)),(135,(.36+.044*j,angle*.47,-.09)),(136,(.61+.112*j,angle,.072)),(166,(.66+.112*j,angle,.079))])
    # Record the actual release point. All later motion is inertial even as
    # the stem rocks back. A lingering curl obscures the last white petal.
    hold=scene.frame_current
    scene.frame_set(151)
    start=broken.matrix_world.translation
    goal=V((.757,1.644,.791))
    key(broken,"location",[(151,broken.location.copy())])
    for f in range(152,181):
        scene.frame_set(f)
        t=min(1.,(f-151)/13.)
        world=start.lerp(goal,t*t)
        world.y-=.023*sin(t*pi*2.)
        world.x+=.017*sin(t*pi)
        world.z+=max(0.,.016-.0017*(f-164))*abs(sin((f-164)*.74)) if f>164 else 0.
        broken.location=broken.parent.matrix_world.inverted()@world
        broken.keyframe_insert("location",frame=f)
    scene.frame_set(hold)
    # The visitor who passes between the window and the cot remains in the
    # corridor. Their shadow crosses the chart before the second start.
    flag=empty("8 Silhouette")
    coat=M("8 Exterior coat",(.024,.039,.043))
    sphere("8 Shoulder",(0,0,1.284),.243,coat,(.88,.96,1.295),flag)
    sphere("8 Head",(0,0,1.639),.129,coat,(.94,.953,1.231),flag)
    key(flag,"location",[(1,(1.123,-.317,0.)),(13,(1.172,.085,0.)),(24,(1.186,.982,0.)),(37,(1.249,1.578,0.)),(45,(1.431,2.599,0.))])



def transfusion(scene,a,n):
    import cast8 as C
    hide("line","bag_body","bag_front","iv_line.001","iv_bag.001","dm_kidney","dm_obt_menu","dm_obt_cup")
    white=M("8 Enamel",(.52,.51,.439),rough=.343)
    steelwork=steel()
    code=M("8 Faded marker",(.038,.023,.049),rough=.807)
    red=M("8 Batch ink",(.236,.019,.014))
    tag=M("8 Yellow tag",(.491,.429,.237))
    dark=M("8 Opaque fluid",(.127,.006,.011),rough=.231)
    edge=M("8 Sealed PVC",(.361,.285,.247),rough=.243)
    tray=empty("8 Tray",(1.183,.379,.906))
    body=rail("8 Formed enamel",[(0,0,z,x,y,.441) for x,y,z in [
        (.157,.103,0),(.174,.113,.002),(.182,.124,.028),(.187,.128,.033),
        (.186,.127,.038),(.181,.121,.036),(.172,.114,.019),(.158,.102,.009),(.006,.005,.009)]],white,64)
    body.parent=tray
    box("8 Tray base",(.308,.201,.008),(0,0,.004),white,.003,parent=tray)
    dye=empty("8 Ticket",(-.002,.004,.013))
    dye.parent=tray
    dye.rotation_euler.z=.14
    box("8 Inventory",(.192,.109,.005),(0,0,0),tag,.002,parent=dye)
    print_on("8 Unit","TRANSFUSION",(0,.034,.0027),.018,red,(0,0,0),dye)
    print_on("8 Code","B 17     /     82940",(0,.01,.0027),.0143,code,(0,0,0),dye)
    for i in range(45):
        box("8 Pick",(.0021 if i%5 else .0032,.019,.0003),(-.083+i*.0037,-.02,.00287),code,0,parent=dye)
    wire("8 Initials",[(.047+i*.004,-.037+.006*sin(1.73*i),.0031) for i in range(10)],.00085,code,dye)
    for i in range(2):
        y,z=(-.086 if not i else .084),.016
        rod("8 Tube",(-.082,y,z),(.036,y,z),.0078,steelwork,20,parent=tray)
        rod("8 Stop",(.036,y,z),(.058,y,z),.0087,[red,code][i],20,parent=tray)
    key(tray,"rotation_euler",[(1,(.01,.003,-.061)),(13,(0,0,-.056)),(19,(.023,-.049,-.106)),(23,(-.027,.008,-.086)),(28,(0.,0.,-.086))])
    # Soft-sided bag suspended from its top eye. The camera has enough
    # time to see the matching inventory number before it follows the tug.
    rod("8 Hook",(1.02,1.55,1.866),(.903,1.55,1.866),.006,steelwork)
    ring("8 Eye",(.906,1.55,1.855),.017,.003,steelwork,(0.,1.,0.))
    bag=empty("8 Unit",(.905,1.55,1.852))
    wall=rail("8 Unit body",[(0.,0.,z,w,d,.61) for z,w,d in [
        (-.269,.018,.009),(-.248,.061,.016),(-.239,.081,.026),(-.217,.086,.039),(-.122,.082,.037),
        (-.059,.081,.022),(-.041,.067,.018),(-.032,.011,.005)]],dark,46)
    wall.parent=bag
    seam=wire("8 Heat seal",[(x,0,z) for x,z in [
         (-.004,-.008),(-.088,-.04),(-.087,-.182),(-.085,-.233),(0.,-.277),
         (.085,-.233),(.086,-.092),(.084,-.04),(.004,-.008)]],.0032,edge,bag,False)
    box("8 Patient label",(.117,.008,.113),(0,-.039,-.161),white,.0024,parent=bag)
    print_on("8 Crosscheck","B 17  /  82940",(0,-.0434,-.131),.0134,code,parent=bag)
    print_on("8 Crosscheck","O  +",(0,-.0434,-.16),.021,red,parent=bag)
    for i in range(23):
        box("8 Inventory line",(.0023 if i%5 else .0035,.0008,.014),(-.046+i*.0041,-.0435,-.187),code,0,parent=bag)
    rod("8 Port",(0,0,-.266),(0,0,-.296),.008,white,parent=bag)
    rod("8 Connector",(0,0,-.296),(0,0,-.321),.005,red,parent=bag)
    swing=[(1,-.01),(21,.041),(41,-.029),(62,.062),(74,-.014),(92,.117),(97,.163),
           (104,-.081),(111,-.104),(122,.036),(130,.137),(139,-.076),(151,.061),(165,-.041),(170,-.032)]
    # Bezier cable between two true moving endpoints, with slack above
    # the guard rail and a response delayed down the length of the line.
    samples=[(f,H.keyed(swing,f)) for f in range(1,n+1)]
    key(bag,"rotation_euler",[(f,(v*.36,v,.15-v*.91)) for f,v in samples])
    angles=[V((-.32*sin(v),.103*sin(v),-.32*cos(v)))+bag.location for f,v in samples]
    elbows=a["bp"]["LeftForeArm"]
    wrists=a["bp"]["LeftHand"]
    end=[w+(e-w).normalized()*.046+V((.008,0,.026)) for w,e in zip(wrists,elbows)]
    valve=box("8 Translucent tab",(.03,.026,.017),(0,0,0),white,.005)
    key(valve,"location",list(enumerate(end,1)))
    rise=[w+V((.037,-.033,.052))for w in end]
    lead("8 Transfusion line",[angles,
        [(x*.88+p*.12)+V((.006,.011,-.184)) for x,p in zip(angles,end)],
        [(x*.56+p*.44)+V((.061,-.186,-.216)) for x,p in zip(angles,end)],
        [(x*.18+p*.82)+V((.094,-.129,-.026)) for x,p in zip(angles,end)],rise,end],dark,.0041)


def rest_hands(a,n):
    from modern8_contact import plant
    # Across the waist, with the band and cable moving with the pulse.
    for side,pos,elbow in (("Right",(-.146,1.191,.878),(-.338,1.259,.736)),
                           ("Left",(.154,1.12,.919),(.286,1.249,.73))):
        wrist=a["bp"][side+"Hand"]
        lift=.45 if side=="Right" else .023
        keys=[(i+1,V(pos)+V((.0,.0,lift*(p.z-wrist[0].z))),1.)for i,p in enumerate(wrist)]
        plant(a,side,keys,[(1,elbow),(n,elbow)])


def ease(a):
    import cast_geo8 as G
    import cast8 as C
    from modern8_watch import align
    bases={}
    for side,yaw,pitch,twist in (("Right",-.366,-.371,-.118),("Left",-2.29,-.244,pi-.07)):
        bases[side]=align(a,side,lambda f:Quaternion(U,yaw)@Quaternion((.0,1.,.0),pitch)
                         @Quaternion((1.,.0,.0),twist))
        # Adduct the fingers only beyond the first knuckle.
        wrist=C.rest(a,side+"Hand")
        frame=Matrix(G.basis(wrist-C.rest(a,side+"ForeArm"),np.array((0,-1.,.13))))
        for obj in bpy.context.scene.objects:
            if obj.parent!=a["arm"] or "Fingers" not in obj.name or side not in obj.name:continue
            for block in obj.data.shape_keys.key_blocks:
                for p in block.data:
                    xyz=frame.transposed()@(p.co*a["scale"]-V(wrist))
                    t=max(.0,min(1.,(xyz.x-.059)/.108))
                    xyz.y*=1.-.306*t*t*(3.-2.*t)
                    p.co=(frame@xyz+V(wrist))/a["scale"]
            obj.data.update()
    return bases


def bolster(scene,a,bases):
    """Fit the folded towels to the elbows. Ease each line of knuckles
    over the gown, preserving the volume of the fingertips."""
    from mathutils.bvhtree import BVHTree
    scene.frame_set(51)
    graph=bpy.context.evaluated_depsgraph_get()
    verts,faces=[],[]
    children=[o for o in scene.objects if not o.hide_render and o.type=="MESH"]
    for piece in children:
        if not piece.name.startswith(("Ward blouse","Hem binding","Creased trousers","Inpatient quilt")):continue
        obj=piece.evaluated_get(graph)
        off=len(verts)
        verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        faces.extend(tuple(t+off for t in p.vertices) for p in obj.data.polygons)
    tree=BVHTree.FromPolygons(verts,faces)
    for side in ("Right","Left"):
        hand=next(o for o in children if o.name.startswith("Fingers") and side in o.name)
        elbow=a["bp"][side+"ForeArm"][50]
        top=1.
        for piece in children:
            if piece.parent!=a["arm"] or "Portrait" in piece.name:continue
            obj=piece.evaluated_get(graph)
            for v in obj.data.vertices:
                p=obj.matrix_world@v.co
                if (p-elbow).length<.082:top=min(top,p.z)
        for piece in children:
            if piece.name.startswith(("8 Fold.","8 Terry","8 Fold")) and abs(piece.location.x-elbow.x)<.141:
                piece.location.z+=top-.695
        # Rigid world transform of the palm. Change rest-space heights only
        # in the plane of the knuckles, never squash the upper skin surface.
        arm=a["arm"]
        bone=arm.pose.bones[side+"Hand"]
        world=arm.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()
        palm=hand.evaluated_get(graph)
        basis=bases[side][50].inverted()
        points=[palm.matrix_world@v.co for v in palm.data.vertices]
        anchors={}
        for p in points:
            x,y,_=basis@p
            if x<.037:continue
            hit=tree.ray_cast(V((p.x,p.y,1.217)),-U,.491)[0]
            if hit is None:continue
            cell=round(x/.024),round(y/.016)
            clearance=p.z-hit.z
            if cell not in anchors or anchors[cell][2]>clearance:
                anchors[cell]=(x,y,clearance)
        offsets=[]
        continue
        up=world.to_3x3().inverted()@U
        for p in points[:len(hand.data.vertices)]:
            x,y,_=basis@p
            if x<.042:
                offsets.append(V((0.,0.,0.)))
                continue
            clear=min(z+1.09*abs(y-y1)+.721*abs(x-x1) for x1,y1,z in anchors.values())
            t=min(1.,(x-.042)/.081)
            offsets.append(-up*min(max(-.003,clear*.927-.0127),.053)*t*t*(3.-2.*t))
        for block in hand.data.shape_keys.key_blocks:
            for p,offset in zip(block.data,offsets):
                p.co+=offset
        hand.data.update()


def direct(tid,s,scene,actors,n):
    a=actors["patient"]
    bed=bed_frame(s["set_opts"],seat=False,foot=False)
    hide("dm_suction_tube","iv_line")
    if tid=="sy_coma":
        visits(scene,n)
        rest_hands(a,n)
        biometric(a,0.)
        hide("dm_callcord","dm_callpendant")
        scene.objects["8 Feather tick"].location.z+=.026
        # Folded towels support the elbows, one tucked in on each visit.
        towel=cotton("Rolled terry")
        band=M("8 Blue hem",(.051,.109,.143),rough=.81)
        for x in (-.338,.286):
            for j in range(4):
                box("8 Fold",(.166,.327,.024),(x,1.29,.627+j*.019),towel,.011,(.006,.007,.029*(j-1)))
            box("8 Terry edge",(.164,.006,.002),(x,1.145,.696),band,.001)
        for name in ["iso_key","dm_iso_spill"]:
            lampob=scene.objects.get(name)
            if lampob:lampob.data.energy=.1
        bed_light((0.,1.88,1.8),[(1,4.),(45,5.),(46,.37),(90,.31),(91,17.),(111,13.),(119,21.),(135,17.),(136,.09),(180,.04)])
        bounce((1.921,.318,1.923),(0.,1.48,.869),(.456,.718,1.),
             [(1,73.),(44,83.),(46,36.),(78,41.),(90,34.),(91,9.),(135,13.),(136,18.),(180,22.)],.496,True)
        bounce((-.423,1.108,1.605),(0.,1.544,.863),(.743,.89,.813),
             [(1,13.),(45,14.),(46,18.),(90,19.),(91,11.),(135,17.),(136,27.),(180,16.)],.84)
        bounce((-.845,1.739,.979),(.032,1.553,.798),(.358,.835,.69),
             [(1,4.),(44,6.),(46,13.),(89,11.),(91,3.),(135,4.),(136,4.),(180,6.)],.36)
        focus(scene,[(1,1.74),(45,2.09),(46,1.29),(87,1.34),(91,.885),(123,.946),(135,1.024),(136,.89),(164,.76),(180,.731)],6.5)
        exposure(scene,[(1,-.26),(45,-.42),(46,.29),(90,.33),(91,-.29),(135,-.39),(136,.11),(180,-.059)])
    elif tid=="sy_pneumonia":
        # The loose flag of blue tape is nearest the visitor in the first
        # breath. It swings against the nickel bar when the visitor gets up.
        blue=M("8 Chart blue",(.018,.067,.181))
        rod("8 Marked bar",(-.205,1.193,.84),(-.205,1.321,.84),.013,blue,24)
        tail=ruffle("8 Tape",-.207,1.28,.842,.062,.129,blue,2,.004,.016)
        key(tail,"rotation_euler",[(f,(r,.08,pi*.5))for f,r in [(1,.05),(18,.29),(26,-.1),(33,.12),(39,-.08),(56,.04),(78,.26),(112,.04),(136,.28)]])
        biometric(a,.30)
        bed_light((.3,1.88,1.8),[(1,19.),(28,23.),(41,15.),(71,23.),(91,18.),(116,14.),(135,26.),(159,22.)],
              (1.,.634,.387),(.28,1.532,.749),(.627,1.882,1.502))
        bounce((-.781,1.138,1.654),(.276,1.713,.817),(.426,.646,.907),
              [(1,18.),(29,11.),(71,17.),(109,14.),(129,11.),(152,9.)],.508)
        bounce((.266,.576,1.528),(.286,1.68,.86),(.912,.714,.534),14.,.62)
        focus(scene,[(1,.567),(11,.644),(17,1.014),(28,1.031),(54,.936),(78,.727),(106,.532),(130,.731),(157,.769),(170,.716)],5.15)
        exposure(scene,[(1,-.831),(27,-.93),(52,-.77),(79,-.967),(103,-.61),(136,-.824),(159,-.913)])
    else:
        transfusion(scene,a,n)
        bed_light((.3,1.88,1.8),[(1,8.),(24,7.),(89,11.),(139,14.)],(.809,.912,.731))
        bounce((1.013,-.077,1.519),(1.19,.414,.932),(.93,.73,.492),15.,.504,True)
        bounce((.93,1.097,2.197),(.913,1.53,1.593),(1.,.643,.519),13.,.48)
        bounce((-.312,1.423,1.261),(.398,1.558,.932),(.326,.584,1.),21.,.532,True)
        bounce((.962,.831,1.497),(.49,1.485,.895),(.879,.983,.857),
            [(1,6.),(41,4.),(72,9.),(101,14.),(136,16.),(154,7.)],.62)
        focus(scene,[(1,.582),(19,.572),(36,1.169),(59,.983),(74,.891),(98,.857),(121,.87),(147,.801),(167,.849)],5.81)
        exposure(scene,[(1,-.468),(24,-.51),(39,-.31),(72,-.176),(102,-.334),(152,-.38),(170,-.06)])


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a)
    bed=scene.objects["8 Folding hospital bed"]
    for obj in scene.objects:
        if obj.parent==a["arm"] and obj.name.startswith(("Nursing shoe","Rubber sole","Pocket","Welt","Topstitch")):
            obj.hide_render=True
    if tid=="sy_coma":
        print_gown(a,"smoke","cross")
        bases=ease(a)
        quilt(scene,a,bed,(.109,.14,.171),[(1,.1),(35,.84),(75,.21),(108,.81),(153,.24),(174,.63)],-.096)
        bolster(scene,a,bases)
    elif tid=="sy_pneumonia":
        print_gown(a,"marsh","dots")
        quilt(scene,a,bed,(.229,.253,.239),[(1,.26),(29,.94),(61,.13),(76,.85),(119,.21),(131,.93),(165,.11)],.013)
    else:
        print_gown(a,"clay","dots")
        quilt(scene,a,bed,(.078,.124,.111),[(1,.14),(27,.7),(57,.29),(84,.88),(108,.37),(139,.91),(158,.28)],.003)
        W.arm_ring(a,"Left",W.cloth("8 Cotton tab",(.416,.463,.409)),-.057,-.012,.031,.026,"8 Linen binding")

