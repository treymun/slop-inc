"""Cold cases. A camcorder at slab level, then the frozen compressor
room seen through the narrow wired glass in its access door.
"""
import numpy as np
from modern8_bed import *


def prepare(tid,s):
    if tid=="sy_necrosis":numbered(s)
    else:cold_storage(s)


def direct(tid,s,scene,actors,n):
    if tid=="sy_necrosis":slab(scene,actors["patient"])
    else:glass(scene)


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    if tid=="sy_necrosis":
        collar_fit(a,.057)
        print_gown(a,"pearl")
        armholes(a)
        fingers(a)
    else:
        collar_fit(a,.097)
        vapour(a,scene,n)


def numbered(s):
    slate(s,"vhs","Forensic video 17. A numbered tag in the gutter. She catches sight of her own fingers and drops the arm against the rail.",
        [(1,"faint electrical hiss and water ticking"),(16,"operator's weight shifts on a wet floor"),
         (29,"first hiss of breath"),(46,"hard swallow"),(64,"short stifled cry"),
         (82,"sleeve catches on enamel"),(102,"forearm knocks hollow steel"),
         (108,"tag clicks on the rail"),(118,"lighter return tick"),
         (129,"second inhale trails off"),(151,"refrigeration cabinet starts"),(166,"thin exhale")])
    s["scan8"].update(strain=104,wear=.89,pickup=.861)
    s.update(light_scale=.43,ambient_scale=.13)
    s["set_opts"].update(sheet=False,lamp_e=26.,flicker=.16)
    s["skin"]={"tint":"grey","tint_amt":.34}
    act(s,7,"gasp",[(1,.137),(17,.214),(31,.321),(51,.617),(65,.846),(83,.463),
        (96,.819),(109,.641),(127,.471),(148,.367),(169,.152)],
        [(1,-.527,.476),(21,.313,.248),(34,-.236,-.147),(46,-.719,-.3),(69,-.641,-.227),
         (85,-.191,.343),(108,-.86,-.216),(123,-.731,-.35),(149,-.26,.571),(165,.35,.793)],
        outfit="ward",cut="afro01",blink=[16,26,35,54,76,98,127,135,149,166],
        gripL=[(1,.287),(27,.391),(48,.184),(59,.341),(77,.513),(104,.75),(119,.613),(157,.417)],
        gripR=[(1,.39),(19,.442),(33,.274),(52,.043),(67,.13),(73,.197),(84,.043),
               (92,.371),(107,.264),(121,.235),(151,.307),(169,.231)])
    pose(s,"Head","x",[(1,-11),(17,-4),(29,12),(53,17),(68,12),(83,-13),(101,2),
         (128,1),(152,-15),(170,-7)])
    pose(s,"Head","y",[(1,-7),(19,-14),(37,-17),(49,-26),(69,-16),(84,4),
         (103,-31),(129,-25),(136,-32),(151,-14),(170,-22)])
    pose(s,"Head","z",[(1,4),(23,5),(56,12),(77,-6),(101,8),(117,3),(169,4)])
    s["acting"]["touch"]=[
       [1,[-.048,.331,1.127],.46],[25,[-.099,.304,1.168],.529],[46,[-.182,.311,1.304],1.],
       [68,[-.211,.306,1.249],1.],[79,[-.181,.238,1.139],.973],
       [95,[-.16,.084,1.091],1.],[102,[-.179,.082,.894],1.],[107,[-.188,.069,.862],1.],
       [111,[-.177,.054,.871],1.],[120,[-.172,.061,.838],1.],
       [128,[-.151,.053,.834],1.],[159,[-.145,.056,.831],1.],[170,[-.146,.057,.833],1.]]
    pose(s,"LeftArm","y",[(1,-3),(36,1),(53,14),(85,1),(114,19),(146,17),(163,11)])
    pose(s,"LeftForeArm","x",[(1,-4),(53,2),(86,1),(119,-9),(156,-8)])
    pose(s,"LeftHand","z",[(1,0),(46,-13),(59,14),(73,7),(139,-11),(162,5)])
    mark(s,[(1,(.347,-.482,1.056),(-.074,.174,.818)),
       (13,(.327,-.507,1.168),(-.089,.216,.935)),
       (25,(.294,-.553,1.408),(-.17,.38,1.123)),
       (45,(.241,-.491,1.567),(-.284,.429,1.234)),
       (68,(.181,-.438,1.623),(-.304,.468,1.214)),
       (88,(.136,-.396,1.529),(-.341,.411,1.129)),
       (99,(.023,-.369,1.417),(-.235,.326,1.039)),
       (108,(-.041,-.476,1.208),(-.187,.197,.872)),
       (123,(-.15,-.649,1.101),(-.219,.149,.809)),
       (142,(-.324,-.721,1.163),(-.268,.289,.928)),
       (156,(-.459,-.787,1.25),(-.314,.303,.976)),
       (170,(-.487,-.851,1.391),(-.327,.295,1.021))],
       [(1,49),(23,29),(41,35),(68,44),(85,41),(104,32),(118,47),(153,41),(170,36)],
        .0039,1.37,175)


def slab(scene,a):
    from modern8_contact import plant
    plant(a,"Right",a["spec"]["acting"]["touch"],[(1,(-.124,.153,.937)),(21,(-.146,.162,.969)),
         (49,(-.152,.205,1.067)),(73,(-.166,.177,1.012)),(82,(-.242,.123,.956)),
         (96,(-.351,.087,.934)),(103,(-.39,.091,.941)),(120,(-.368,.117,.927)),
         (166,(-.357,.121,.923))])
    hide("slab_top","slab_lip","sheet_fold","dm_dbody","dm_toe","dm_tool","mtube","lamp","dm_jar")
    steel=M("8 Cold rolled",(.26,.342,.371),rough=.274,metal=.793)
    polish=M("8 Steel bead",(.519,.622,.638),rough=.173,metal=.916)
    ceramic=M("8 Enameled",(.57,.64,.59),spec=.487,rough=.277)
    ink=M("8 ID plate",(.007,.011,.014),rough=.242)
    black=M("8 Underpan",(.013,.019,.018),metal=.279,rough=.351)
    water=M("8 Collected condensation",(.081,.162,.192),metal=.679,rough=.099,spec=.776)
    box("8 Slab base",(2.147,.847,.073),(.017,.548,.795),steel,.033)
    box("8 Integral slab",(2.017,.694,.049),(.017,.546,.85),polish,.021)
    for sign in (-1,1):
        y=.547+sign*.37
        box("8 Gutter",(2.078,.046,.009),(.022,y,.839),ceramic,.003)
        box("8 Wet channel",(2.021,.027,.0014),(.023,y,.844),water,.00042)
        box("8 Rim",(2.117,.029,.087),(.017,y+sign*.032,.841),steel,.011)
        rod("8 Trim",(-1.038,y+sign*.032,.883),(1.073,y+sign*.032,.883),.013,polish,24)
        box("8 Outlet",(.037,.731,.078),(.018+sign*1.045,.547,.842),steel,.016)
    # A folded pad compresses under the small of her back. Leave the
    # headrest bare so the hair sits directly on the reflected lamp.
    towel=W.cloth("8 Pad",(.071,.097,.112),(.184,.227,.253),thread=.004)
    box("8 Pad",(.67,.437,.032),(-.051,.547,.891),towel,.016)
    box("8 Binding",(.64,.412,.017),(-.044,.553,.911),towel,.008,rot=(.0,.0,1.3))
    for x in (-.894,.911):
        for y in (.175,.915):
            cylinder("8 Drain",.021,.0035,(x,y,.847),polish,26)
            for i in range(5):
                cylinder("8 Holes",.0039,.001,(x+.0115*cos(i*tau/5.),y+.0115*sin(i*tau/5.),.8491),black,9)
    rng=Random(81)
    for i in range(109):
        x=rng.uniform(-.986,1.012)
        y=rng.choice([.135,.24,.207,.854,.946])
        z=.891 if y==.135 else .875 if y in (.24,.207,.854) else .886
        sphere("8 Bead",(x,y,z),rng.uniform(.0018,.0063),water,(rng.uniform(.763,1.47),1.,.597))
    ring("8 Hook",(-.108,.142,.868),.022,.0031,polish,V((1.,0.,0.)))
    wire("8 Clip",[(-.108,.152,.862),(-.108,.119,.854),(-.108,.096,.858)],.0031,polish)
    stir=empty("8 Aluminum tag",(-.108,.096,.856))
    box("8 Number",(.1,.005,.121),(0,0,-.069),ceramic,.002,parent=stir)
    box("8 Divider",(.072,.0011,.002),(0,-.003,-.056),ink,0.,parent=stir)
    ring("8 Grommet",(0,-.002,-.017),.006,.002,ink,V((0.,1.,0.)),stir)
    ring("8 Split ring",(0,.003,-.006),.0132,.0021,polish,V((1.,0.,0.)),stir)
    print_on("8 Case","S T O R E",(0,-.0034,-.038),.017,ink,parent=stir)
    print_on("8 Bay","17",(0,-.0034,-.088),.057,ink,parent=stir)
    key(stir,"rotation_euler",[(1,(-.018,.03,.04)),(102,(-.013,.019,.031)),(106,(-.941,-.416,-.716)),
           (109,(.131,-.61,-.013)),(113,(-.598,-.406,.413)),(118,(.09,.241,.12)),
           (124,(-.203,.116,-.221)),(130,(.01,-.118,.046)),(139,(-.097,.064,-.053)),(167,(-.024,.036,.033))])
    # The broad folds bridge hips and knees, then fall over the end.
    sheet=W.cloth("8 Linen drape",(.213,.27,.253),(.547,.611,.557),thread=.003)
    seam=W.cloth("8 Bound edge",(.024,.099,.106),thread=.003)
    def cloth(u,v):
        x=.039+1.133*v
        y=.55+(u-.5)*.891
        edge=max(0.,(abs(y-.55)-.306)/.148)
        fall=max(0.,(x-1.026)/.151)
        wave=.016*cos(u*38+v*19)+.013*cos(u*22-v*9)+.008*cos(66*u-7*v)
        h=.899+.296*exp(-((x-.047)/.264)**2-((y-.55)/.237)**4)
        for off in (-.183,.173):
            h+=(.184-.046*v+.111*exp(-((x-.884)/.112)**2))*exp(-((y-.55-off)/.151)**2)
        h+=wave-.271*edge**2-.314*fall**2
        if x>1.026:x=1.026+.061*sin(fall*1.813)+wave*.816
        return x+.021*cos(19*u),y+.011*cos(u+33*v),h
    cover=profile("Waffle cover",sheet,cloth,129,96,None,.006)
    cover.data.materials.append(seam)
    for poly in cover.data.polygons:
        if poly.index//129 in (3,6,91):poly.material_index=1
    # Porcelain reflector and three lamps joined on one arm.
    rod("8 Swivel",(-.673,.821,2.591),(-.673,.821,2.021),.026,steel)
    rod("8 Lamp",(-.673,.821,2.021),(-.177,.552,1.891),.024,polish)
    lampbody=M("8 Glare",(.813,.865,.759),emit=(.841,.984,.927),emit_strength=2.417)
    for i in range(3):
        p=V((-.182+.132*cos(i*tau/3),.526+.132*sin(i*tau/3),1.839))
        cylinder("8 Lamp",.116,.089,p,ceramic,36,r2=.07)
        cylinder("8 Eye",.102,.008,p-U*.047,lampbody,36)
        ring("8 Lip",p-U*.05,.107,.006,polish)
    keylight=lamp("8 Lamp spill","SPOT",(-.184,.464,1.664),(.721,.86,1.),28.,size=.129,spot=103,rot=(0.,0.,0.))
    aim(keylight,(-.271,.452,.971))
    intensity(keylight,[(1,31.),(44,31.),(62,24.),(66,34.),(96,26.),(146,31.),(151,11.),(158,19.),(170,28.)])
    bounce((-.53,-.217,.557),(-.129,.117,.884),(.341,.635,.843),21.,.513)
    bounce((-.952,.983,1.441),(-.411,.393,.922),(.849,.917,.828),17.,.543,True)
    bounce((.265,-.359,1.428),(-.29,.503,1.114),(.641,.776,.829),47.,.46)
    bounce((-.251,.228,1.639),(-.338,.482,1.096),(.778,.866,.923),26.,.364,True)
    focus(scene,[(1,.712),(16,.917),(31,1.122),(48,1.067),(79,1.09),(99,.816),
                 (108,.734),(119,.85),(132,.978),(157,1.117),(170,1.204)],4.62)
    exposure(scene,[(1,-.691),(21,-.674),(52,-.546),(102,-.613),(129,-.719),(167,-.558)])


def armholes(a):
    """Turn the underside of the short sleeves into a recessed opening."""
    import bmesh
    shade=W.cloth("8 Inner sleeve",(.042,.062,.068),thread=.004)
    for ob in a["arm"].children:
        if ob.type!="MESH" or not ob.name.startswith(("Sleeve","Binding")):continue
        scale=a["scale"]
        for i in range(0,len(ob.data.vertices),36):
            row=list(ob.data.vertices)[i:i+36]
            centre=sum((p.co.copy() for p in row),V())/len(row)
            radius=.779+.082*max(0.,min(1.,(centre.z*scale-1.226)/.127))
            for p in row:p.co=centre+(p.co-centre)*radius
        if ob.name.startswith("Sleeve") and not ob.name.startswith("Sleeve stitch"):
            ob.data.materials.append(shade)
            mesh=bmesh.new()
            mesh.from_mesh(ob.data)
            groups=mesh.verts.layers.deform.verify()
            mesh.verts.ensure_lookup_table()
            cap=next(face for face in mesh.faces if len(face.verts)==36 and max(v.index for v in face.verts)<36)
            bmesh.ops.delete(mesh,geom=[cap],context="FACES_ONLY")
            basis=list(mesh.verts)
            outer=basis[:36]
            for j,spread in [(0,.923),(3,.917),(5,.636)]:
                centre=sum((basis[i+36*j].co.copy()for i in range(36)),V())/36
                inner=[]
                for i in range(36):
                    p=basis[i+36*j]
                    v=mesh.verts.new(centre+(p.co-centre)*spread)
                    for k,w in p[groups].items():v[groups][k]=w
                    inner.append(v)
                for i in range(36):
                    k=(i+1)%36
                    face=mesh.faces.new((outer[k],outer[i],inner[i],inner[k]))
                    face.material_index=1
                outer=inner
            mesh.faces.new(list(reversed(outer))).material_index=1
            mesh.to_mesh(ob.data)
            mesh.free()
        ob.data.update()


def fingers(a):
    # A streaky blue-black cast moves back from the extremities. Specular
    # skin stays intact and the fingertips retain their moving highlights.
    for ob in list(bpy.context.scene.objects):
        if ob.parent!=a["arm"] or not ob.name.startswith(("Fingers","Forearm")):continue
        if ob.type!="MESH" or not ob.data.materials:continue
        side="Right" if "Right" in ob.name or ob.name.endswith(".001") else "Left"
        coords=np.array([v.co for v in ob.data.vertices])*a["scale"]
        origin=np.array(a["arm"].data.bones[side+"Hand"].head_local)*a["scale"]
        dir=origin-np.array(a["arm"].data.bones[side+"ForeArm"].head_local)*a["scale"]
        dir/=np.linalg.norm(dir)
        depth=(coords-origin)@dir
        depth+=.003*np.sin(coords[:,0]*167)+.0061*np.sin(coords[:,2]*122+coords[:,1]*58.)
        depth+=np.random.default_rng(211).uniform(-.009,.009,len(coords))
        field=ob.data.attributes.new("Cold",'FLOAT','POINT')
        field.data.foreach_set("value",depth.astype("float32"))
        mat=ob.data.materials[0].copy()
        ob.data.materials[0]=mat
        nt=mat.node_tree
        add=nt.nodes.new
        link=nt.links.new
        src=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"]
        attr=add("ShaderNodeAttribute")
        attr.attribute_name="Cold"
        grow=add("ShaderNodeMath")
        grow.operation="ADD"
        link(attr.outputs["Fac"],grow.inputs[0])
        key(grow.inputs[1],"default_value",[(1,-.02),(42,.004),(67,.038),(94,.081),
                  (115,.146),(147,.192),(170,.213)])
        scale=add("ShaderNodeMath")
        scale.operation="MULTIPLY"
        scale.inputs[1].default_value=7.2
        scale.use_clamp=True
        link(grow.outputs[0],scale.inputs[0])
        mix=add("ShaderNodeMixRGB")
        mix.blend_type="MULTIPLY"
        link(scale.outputs[0],mix.inputs[0])
        mix.inputs[2].default_value=(.045,.078,.138,1.)
        if src.links:link(src.links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=src.default_value
        link(mix.outputs[0],src)
    # Uncurl the palm as gravity takes the weight of the forearm.
    hand=glove_space(a)
    track=empty("8 Hanging wrist")
    track.rotation_mode="QUATERNION"
    ctrl=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    ctrl.owner_space="WORLD"
    ctrl.target_space="WORLD"
    ctrl.target=track
    key(ctrl,"influence",[(1,0.),(84,.024),(95,.36),(102,.87),(108,1.)])
    for f,m in enumerate(hand,1):
        swing=H.keyed([(1,.64),(90,.681),(102,.683),(107,.53),(114,.802),(124,.971),(136,.851),(170,.763)],f)
        q=Quaternion(V((0.,1.,0.)),swing)@Quaternion(V((1.,0.,0.)),-1.1)
        q=q@Quaternion(U,H.keyed([(1,-.21),(86,-.17),(102,.246),(108,.018),(116,-.15),(163,-.208)],f))
        dest=q@m.to_quaternion().inverted()@a["mats"]["RightHand"][f-1].to_quaternion()
        if dest.dot(track.rotation_quaternion)<0:dest.negate()
        track.rotation_quaternion=dest
        track.keyframe_insert("rotation_quaternion",frame=f)


def cold_storage(s):
    slate(s,"cctv","A service camera looks through the icy window of the cold store. A strip of warm light slips in under the door and she looks up toward it.",
        [(1,"compressor and frayed bearings"),(11,"short gasp through clenched jaw"),
         (27,"sleeves pulling tight"),(40,"second gasp"),(56,"compressor cuts out"),
         (62,"shaft spins down"),(66,"key in lock just outside"),(73,"suction seal pulls clear"),
         (88,"long breath"),(101,"shivering on tile"),(114,"shoe scuffs"),
         (125,"seal snaps shut"),(132,"compressor clacks back on"),(141,"weak breath")])
    s["scan8"].update(camera="COLD 2",strain=132,pickup=.639,wear=.912)
    s["set_opts"].update(sheet=False,flicker=.19,lamp_e=21.)
    s.update(light_scale=.493,ambient_scale=.129,props={},shiver=.0041)
    act(s,16,"fear",[(1,.29),(12,.461),(24,.213),(38,.507),(69,.682),(78,.529),(89,.826),
                   (111,.667),(123,.427),(133,.633),(147,.331)],
        [(1,.41,-.416),(22,-.61,.03),(42,.51,.136),(64,-.661,.31),(72,-.13,.47),(87,.24,.608),
         (106,-.296,.473),(127,.431,.28),(137,.227,-.64)],
        outfit="pullover",dye=1,cut="bob02",blink=[3,17,30,42,47,61,73,81,97,115,124,137,143],
        gripR=[(1,.39),(26,.569),(46,.397),(67,.476),(83,.617),(105,.538),(123,.613),(142,.416)],
        gripL=[(1,.154),(24,.323),(32,.219),(47,.356),(66,.273),(104,.591),(128,.196),(144,.437)])
    pose(s,"Head","x",[(1,-14),(17,-12),(31,-4),(45,-9),(68,-18),
         (79,-37),(94,-43),(107,-41),(119,-34),(132,-16),(148,-12)])
    pose(s,"Head","y",[(1,11),(19,-4),(33,-6),(46,8),(69,16),
         (84,9),(97,-7),(103,-11),(121,8),(139,16),(150,3)])
    pose(s,"Head","z",[(1,-7),(22,-13),(37,14),(58,-6),(68,6),(75,11),
         (92,8),(119,5),(133,-7),(142,4)])
    pose(s,"Spine","x",[(1,4),(16,-4),(27,2),(65,4),(83,-17),(98,-19),
         (119,-21),(129,3),(144,1)])
    pose(s,"RightArm","x",[(1,2),(26,6),(58,-2),(84,4),(132,-1),(144,2)])
    s["reach"]=[dict(bone=side+"ForeArm",keys=[[f,{"bone":side+"Hand","off":off},t] for f,t in
        ((1,.641),(33,.874),(45,.561),(67,.652),(87,.79),(112,.954),(129,.741),(141,.601))])
        for side,off in (("Right",[-.009,-.019,.039]),("Left",[.003,-.026,-.031]))]
    mark(s,[(1,(1.263,-.763,1.495),(.827,1.279,.442)),
            (150,(1.263,-.763,1.495),(.827,1.279,.442))],43.,0.,-.768,441)


def glass(scene):
    hide("slab","lamp","mtube","dm_trolley","dm_tool","dm_tray","dm_jar","dm_kidney",
         "dm_dbody","dm_toe","frost","dm_wet","dm_btray","cold_fill","dm_scale","dm_clip")
    steel=M("8 Nickel",(.226,.249,.267),rough=.365,metal=.641)
    pale=M("8 Frost",(.417,.496,.583),rough=.733)
    black=M("8 Black ice",(.021,.035,.046),rough=.129,spec=.438,metal=.431)
    red=M("8 Element",(.341,.026,.009),emit=(.946,.132,.035),emit_strength=1.319)
    off=M("8 Power",(.015,.017,.014))
    # The other side of the bay. A vented coil and an eccentric fan
    # that winds down slowly after the relay opens.
    box("8 Evaporator",(1.141,.408,.744),(.783,2.184,.397),steel,.067)
    box("8 Intake",(.643,.061,.602),(.931,1.951,.44),off,.032)
    centre=V((.927,1.897,.437))
    rotor=empty("8 Cold fan",centre)
    spin=0.
    for f in range(1,151):
        spin+=H.keyed([(1,.466),(49,.463),(57,.391),(63,.235),(72,.049),(81,0.),
               (128,0.),(134,.147),(141,.386),(149,.463)],f)
        rotor.rotation_euler.y=spin
        rotor.keyframe_insert("rotation_euler",frame=f)
    rod("8 Motor",(0.,-.057,0.),(0.,.044,0.),.076,steel,24,parent=rotor)
    for j in range(5):
        def airfoil(u,v):
            angle=j*tau/5.+.74*v-.631*u
            r=.043+.211*v
            return r*sin(angle),.049*u-.028,r*cos(angle)
        profile("Airfoil",steel,airfoil,8,12,rotor,.004)
    for i in range(11):
        ring("8 Intake cage",centre+V((0,-.063,0)),.065+.02*i,.0043,pale,
             V((0,1.,0)),facets=36)
    for i in range(13):
        a=tau*i/13.
        rod("8 Bar",centre+V((0,-.07,0)),centre+V((.273*cos(a),-.068,.273*sin(a))),.004,steel)
    box("8 Indicator",(.218,.041,.265),(.415,1.946,.556),off,.012)
    print_on("8 Reading","- 09",(.412,1.924,.551),.067,red)
    glow(red,[(1,1.18),(53,1.21),(57,.02),(131,.0),(133,1.57),(144,1.16)])
    for i in range(6):
        box("8 Slot",(.162,.017,.009),(.406,1.965,.138+.037*i),black,.003)
    tube=M("8 Pipe",(.143,.221,.247),spec=.659,metal=.784,rough=.31)
    for j in range(2):
        y=.898+.087*j
        wire("8 Feed",[(1.391,2.167,.45-.11*j),(1.69,2.162,.451-.11*j),
           (1.809,1.713,.451-.11*j),(1.806,y,.462-.117*j),(1.86,y,.216),(2.021,y,.21)],.031,tube)
    # Sweep of the external light. A solid occluder holds the line through
    # the body and across the tiles instead of a change of total exposure.
    warm=lamp("8 Door light","SPOT",(-.91,-.603,.426),(1.,.402,.173),0.,size=.067,spot=37.)
    intensity(warm,[(1,0.),(69,0.),(73,83.),(83,117.),(96,99.),(123,124.),(126,0.)])
    for f,x in [(1,-.31),(71,-.31),(85,.678),(97,.881),(113,.71),(123,.294),(125,-.196)]:
        aim(warm,(x,1.331,.521))
        warm.keyframe_insert("rotation_euler",frame=f)
    bounce((1.189,1.786,1.346),(.817,.541,.194),(.471,.716,1.),27.,.376,True)
    air=bounce((.012,.413,1.728),(.801,1.21,.187),(.36,.629,.73),15.,.717,True)
    bounce((1.223,.269,.731),(.87,1.228,.527),(.34,.509,.697),37.,.41)
    bounce((.542,.649,.604),(.911,1.269,.613),(.751,.834,.943),3.2,.42)
    exposure(scene,[(1,-.531),(64,-.436),(81,-.244),(120,-.312),(127,-.497),(144,-.532)])
    # Ice built up in broad islands of crystals against the wire safety
    # glass. Leave the middle of the pane clear to retain the facial beat.
    wired_glass(scene)
    focus(scene,[(1,2.353),(150,2.353)],18.3)
    hide("dm_hose","dm_wphone_coil")
    shawl()


def wired_glass(scene):
    # Hoarfrost nucleates against the edge of the rubber seal. Ice is
    # sparse in the optical centre, where somebody has wiped the window.
    frost,nt,out=H.node_mat("8 Hoarfrost","BLENDED")
    N=nt.nodes.new
    link=nt.links.new
    math=H.math_node
    p=N("ShaderNodeTexCoord").outputs["Generated"]
    split=N("ShaderNodeSeparateXYZ")
    link(p,split.inputs[0])
    dx=math(nt,"ABSOLUTE",math(nt,"SUBTRACT",split.outputs[0],.52))
    dy=math(nt,"ABSOLUTE",math(nt,"SUBTRACT",split.outputs[1],.48))
    edge=math(nt,"ADD",dx,math(nt,"MULTIPLY",dy,.39))
    n=N("ShaderNodeTexNoise")
    n.inputs["Detail"].default_value=7.
    n.inputs["Roughness"].default_value=.687
    n.inputs["Scale"].default_value=14.
    n.inputs["Distortion"].default_value=.41
    link(p,n.inputs["Vector"])
    trace=math(nt,"SUBTRACT",n.outputs[0],.473)
    hair=math(nt,"ADD",edge,math(nt,"MULTIPLY",trace,.751))
    alpha=H.ramp_node(nt,hair,[(.269,(0.,0.,0.)),(.379,(.03,.03,.03)),
                         (.446,(.197,.197,.197)),(.521,(.59,.59,.59)),(.634,(.941,.941,.941))])
    detail=N("ShaderNodeTexVoronoi")
    detail.feature="DISTANCE_TO_EDGE"
    detail.inputs["Scale"].default_value=104.
    link(p,detail.inputs["Vector"])
    light=math(nt,"ADD",math(nt,"MULTIPLY",n.outputs[0],.717),detail.outputs[0])
    tone=H.ramp_node(nt,light,[(.14,(.124,.206,.234)),(.52,(.306,.452,.497)),(.841,(.631,.727,.767))])
    material=N("ShaderNodeBsdfPrincipled")
    link(alpha.outputs[0],material.inputs["Alpha"])
    link(tone.outputs[0],material.inputs["Base Color"])
    link(tone.outputs[0],material.inputs["Emission Color"])
    material.inputs["Emission Strength"].default_value=.536
    material.inputs["Roughness"].default_value=.43
    link(material.outputs[0],out.inputs[0])
    pane=profile("Glass",frost,lambda u,v:((u-.5)*.472,(v-.5)*.367,-.545),2,2,scene.camera)
    pane.visible_shadow=False
    rim=M("8 Rubber gasket",(.003,.008,.009))
    steel=M("8 Wire mesh",(.012,.027,.032),rough=.426,metal=.726)
    for sign in (-1,1):
        box("8 Seal",(.069,.427,.037),(.249*sign,0,-.546),rim,.021,parent=scene.camera)
        box("8 Wire",(.00074,.427,.002),(.172*sign,0,-.54),steel,.0001,parent=scene.camera)
        box("8 Rail",(.67,.051,.015),(0,.192*sign,-.556),rim,.012,parent=scene.camera)
        for j in range(14):
            x=.178+.018*cos(j*2.363)
            y=-.149+.023*j
            r=.0019+.0012*sin(j*2.77)
            sphere("8 Bead",(x*sign,y,-.55),r,steel,(.837,1.4,.638),scene.camera)


def shawl():
    mat=W.cloth("8 On loan",(.098,.089,.078),(.197,.184,.147),thread=.007)
    edge=W.cloth("8 Plaid",(.51,.349,.157),thread=.004)
    def fabric(u,v):
        q=(u-.5)*2
        x=.893+q*(.351-.059*v)+.024*sin(v*10+q)
        y=1.154-.582*v-.02*q+.011*cos(17*u)
        z=.287-.148*v-.144*v**4-.326*abs(q)**3
        rip=.013*sin(25*u+v*14)+.009*cos(44*u-5*v)+.006*sin(61*u+7*v)
        z+=rip+.176*exp(-((x-1.041)/.181)**2-((y-.976)/.143)**2)
        z+=.097*exp(-((x-.804)/.171)**2-((y-.992)/.11)**2)
        z+=.031*exp(-((x-.944)/.133)**2-((y-.838)/.111)**2)
        z+=.037*exp(-((x-1.157)/.173)**2-((y-1.142)/.091)**2)
        if z<.016:
            x+=q*(.016-z)*.51
            z=.021+rip*.371
        return x,y,max(.008,z)
    cloth=profile("Borrowed blanket",mat,fabric,96,88,None,.006)
    cloth.data.materials.append(edge)
    for p in cloth.data.polygons:
        if p.index%96 in (7,10,11,82,85) or p.index//96 in (73,77,78):p.material_index=1


def puff(name,origin,drift,timing,size=.14,power=13.):
    """A turbulent three dimensional wisp without a per-frame cache."""
    haze,nt,out=H.node_mat("8 "+name)
    node=nt.nodes.new
    link=nt.links.new
    p=node("ShaderNodeTexCoord").outputs["Generated"]
    radial=node("ShaderNodeVectorMath")
    radial.operation="DISTANCE"
    radial.inputs[1].default_value=(.5,.5,.5)
    link(p,radial.inputs[0])
    noise=node("ShaderNodeTexNoise")
    noise.noise_dimensions='4D'
    noise.inputs["Scale"].default_value=4.6
    noise.inputs["Detail"].default_value=3.
    noise.inputs["Roughness"].default_value=.671
    link(p,noise.inputs["Vector"])
    gradient=H.math_node(nt,"SUBTRACT",noise.outputs["Fac"],H.math_node(nt,"MULTIPLY",radial.outputs["Value"],1.46))
    cloud=H.math_node(nt,"MAXIMUM",gradient,0.)
    scale=node("ShaderNodeMath")
    scale.operation="MULTIPLY"
    link(cloud,scale.inputs[0])
    start,peak,end=timing
    key(noise.inputs["W"],"default_value",[(start,start*.321),(end,start*.321+.791)])
    key(scale.inputs[1],"default_value",[(start,0.),(peak,power),(end,0.)])
    pv=node("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value=(.754,.854,.916,1.)
    pv.inputs["Density Attribute"].default_value=""
    pv.inputs["Anisotropy"].default_value=.068
    pv.inputs["Emission Color"].default_value=(.713,.786,.843,1.)
    link(scale.outputs[0],pv.inputs["Density"])
    link(H.math_node(nt,"MULTIPLY",scale.outputs[0],.442),pv.inputs["Emission Strength"])
    link(pv.outputs[0],out.inputs["Volume"])
    cloud=box("8 "+name,(1.,1.,1.),origin,haze,0.)
    key(cloud,"hide_render",[(start-1,True),(start,False),(end+1,True)])
    key(cloud,"location",[(start,tuple(origin)),(peak,tuple(origin+drift*.394)),
                    (end,tuple(origin+drift+U*.049))])
    key(cloud,"scale",[(start,(.041,.05,.043)),(peak,(size*.93,size*1.37,size)),
                     (end,(size*1.91,size*2.61,size*1.77))])
    key(cloud,"rotation_euler",[(start,(.318,.273,.318)),(end,(.124,-.416,.04))])


def vapour(a,scene,n):
    H.volume_range(2.79,1.513,"4",57)
    scene.eevee.use_volume_custom_range=True
    face=skin_frames(a,"Head")
    mouth=nose(a)+V((0.,.007,-.032))
    for i,(f,v) in enumerate(((6,.771),(35,.817),(66,.621),(86,1.38),(111,.79),(136,.814))):
        for j in range(2):
            start=f+j*5
            m=face[start-1]
            orig=m@mouth
            drift=(m.to_quaternion()@V((.013*j,-.127,.019))+V((-.032-.041*j,-.076,.113)))*v
            puff("Exhale",orig,drift,(start,start+9,start+24+j*2),.147+.019*v,19.7-j*5.8)

