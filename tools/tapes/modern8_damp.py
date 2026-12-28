"""Inspection behind the boiler. A corner of striped paper peels away,
the light catches what comes off the backing, and he has to turn away.
Fictional set dressing and stage dust. All motion follows the camcorder.
"""
from modern8_bed import *
from modern8_frost import puff


def prepare(tid,s):
    slate(s,"vhs","The operator follows a leak to the last of the old wallpaper. A hand draws it down and black dust catches in the crossing beams.",
        [(1,"a pipe ticks in the ceiling"),(9,"drop on a metal vessel"),(18,"dry scratching at the damp paper"),
         (29,"paper begins to come off"),(33,"short rip and particles in the beam"),
         (43,"operator draws back"),(52,"plaster chips in the tray"),(66,"quick swallow"),
         (79,"intake catches"),(87,"cough"),(96,"second cough"),
         (122,"deep cough and thumb against collar"),(138,"quivering breath in"),
         (151,"another cough, low"),(164,"held rattle in throat"),(181,"faint drip")])
    s.update(props={},fx={},light_scale=.57,ambient_scale=.041)
    s["scan8"].update(pickup=1.133,wear=1.16,strain=44,grab=32)
    s["set_opts"].update(mould=[],bulb=(-.893,1.711),bulb_e=9.,fill=8.,swing=.063)
    s.pop("reach",None)
    act(s,3,"gasp",[(1,.131),(17,.294),(31,.411),(42,.63),(47,.363),(61,.318),
           (79,.717),(88,.853),(93,.648),(98,.774),(111,.42),(122,.917),(138,.654),
           (149,.872),(164,.861),(176,.51),(190,.364)],
        [(1,-.296,-.468),(18,-.39,-.61),(32,-.529,-.519),(49,-.771,-.624),
         (64,.614,-.311),(83,.324,.169),(89,-.456,-.69),(103,-.423,-.376),
         (121,-.317,-.841),(137,.239,.163),(154,-.726,-.191),(174,.157,-.681),(186,.642,-.428)],
        blink=[7,22,37,47,49,58,62,85,88,94,98,117,122,125,139,152,161,166,172,183],
        shirt="ward",lived=True,tuck=True,pocket=True,cut="short02",wear=.93,
        gripR=[(1,.29),(11,.137),(18,.188),(25,.127),(32,.247),(42,.449),(49,.314),
            (63,.18),(86,.39),(123,.33),(156,.55),(185,.39)],
        gripL=[(1,.17),(24,.187),(55,.24),(73,.278),(88,.313),(97,.36),
            (113,.217),(130,.251),(148,.364),(162,.447),(189,.391)])
    pose(s,"Head","x",[(1,9),(15,1),(31,6),(44,-12),(57,7),(73,-8),(92,6),
              (111,-5),(122,4),(140,-8),(154,8),(167,4),(187,1)])
    pose(s,"Head","y",[(1,-7),(24,7),(44,-11),(57,4),(69,-10),(81,17),
               (104,18),(124,10),(142,27),(164,16),(183,9)])
    mark(s,[(1,(-1.661,-.284,1.187),(-2.368,.341,1.397)),
         (9,(-1.698,-.214,1.249),(-2.344,.542,1.393)),
         (19,(-1.804,-.116,1.362),(-2.343,.987,1.414)),
         (29,(-1.861,-.039,1.39),(-2.311,1.056,1.399)),
         (39,(-1.827,-.077,1.354),(-2.285,1.034,1.379)),
         (47,(-1.556,-.381,1.381),(-2.169,1.021,1.427)),
         (55,(-1.329,-.691,1.489),(-2.061,.971,1.396)),
         (67,(-1.257,-.823,1.546),(-1.971,1.0,1.374)),
         (84,(-1.449,-.829,1.414),(-1.943,1.043,1.371)),
         (96,(-1.619,-.757,1.346),(-1.982,.961,1.398)),
         (113,(-1.768,-.716,1.367),(-1.891,1.017,1.392)),
         (126,(-1.871,-.782,1.291),(-1.951,.969,1.324)),
         (141,(-1.949,-.829,1.274),(-1.941,.949,1.427)),
         (156,(-1.958,-.91,1.171),(-1.898,.918,1.263)),
         (171,(-1.872,-1.121,1.207),(-1.917,1.029,1.263)),
         (190,(-1.924,-1.362,1.274),(-1.972,1.116,1.284))],
         [(1,39),(16,44),(26,66),(37,62),(54,39),(69,41),(86,52),(123,59),
          (135,68),(158,53),(174,47),(190,39)],.0049,2.084,499)


def bloom():
    # Aggregate hundreds of small relief pieces into three materials.
    # Irregular sides and tilted normals cast real shadows in the beam.
    rng=Random(4359)
    tones=[W.cloth("8 Stain",(.011,.011,.007),(.037,.042,.018),thread=.0031),
           W.cloth("8 Earth",(.02,.021,.015),(.083,.07,.036),thread=.0011),
           W.cloth("8 Pad",(.042,.037,.014),(.117,.147,.06),thread=.0021)]
    verts=[]
    tris=[]
    mats=[]
    def spot(y,z,rise,y_radius,z_radius,index):
        start=len(verts)
        vertices=7
        for i in range(4):
            x=-2.401+rise*[.0,.363,.78,1.][i]
            scale=[.903,1.,.791,.479][i]
            for j in range(vertices):
                t=(j+.16*i)*tau/vertices
                irregular=scale*rng.uniform(.789,1.183)
                verts.append((x+rng.uniform(-.061,.11)*rise,
                    y+y_radius*cos(t)*irregular,z+z_radius*sin(t)*irregular))
                if i:
                    a=start+(i-1)*vertices+j
                    b=start+(i-1)*vertices+(j+1)%vertices
                    tris.append((a,b,b+vertices,a+vertices))
                    mats.append(index)
        tris.append(tuple(range(start+3*vertices,start+4*vertices)))
        mats.append(index)
    for y,z,w,h in [(.49,1.444,.177,.326),(.866,1.411,.116,.173),
                (1.064,1.377,.196,.228),(1.242,1.156,.134,.217),
                (1.521,1.796,.316,.339),(1.93,1.936,.436,.278),(.213,1.236,.079,.16)]:
        for j in range(212):
            oy,oz=rng.gauss(0.,.66),rng.gauss(0.,.571)
            factor=exp(-.671*(oy*oy+oz*oz))
            r=.0016+rng.random()**3*.029*factor
            spot(y+oy*w,z+oz*h,r*.289+.002+factor*.004,r,r*rng.uniform(.717,1.566),
                 rng.choice((0,0,0,0,1,1,2)))
    cluster=H.mesh_from("8 Stippled plaster",verts,tris,tones[0],True)
    for mat in tones[1:]:cluster.data.materials.append(mat)
    for p,index in zip(cluster.data.polygons,mats):p.material_index=index
    for i in range(114):
        y,z=rng.uniform(.081,1.911),rng.uniform(1.244,1.924)
        pts=[(-2.396,y+.006*sin(j*.641+i)+.016*j*.161,z-j*.053) for j in range(rng.randrange(2,14))]
        wire("8 Run",pts,rng.uniform(.0004,.0024),tones[1])
    paper=W.cloth("8 Paper",(.109,.114,.054),(.294,.306,.161),thread=.008)
    stripe=W.cloth("8 Racing stripe",(.047,.058,.031),(.074,.113,.052),thread=.005)
    liner=W.cloth("8 Back of paper",(.391,.303,.164),(.491,.462,.317),thread=.004)
    # One vertical seam of surviving wallpaper, blistered and broken.
    def old(u,v):
        y=.672+.537*u
        z=.364+v*(.791+.087*sin(pi*u)-.033*sin(49*u)+.013*sin(81*u))
        w=.023*exp(-((u-.453)/.09)**2)
        return -2.393+.002*sin(117*u)+v*v*w,y,z
    profile("Stuck",paper,old,112,27,None,.0014)
    for i in range(8):
        profile("Stripe",stripe,lambda u,v:V(old((i+.083+.22*u)/8.,v))+V((.002,0.,0.)),2,21,None)
    def flap(u,v,t=0.):
        y=1.069+.237*u+.013*sin(v*7)
        z=.969+.405*v+.019*sin(38*u)*v
        a=max(0.,(v-.271)/.729)
        x=-2.384+.006*sin(6*u+v*3.)+a*.021
        fall=t*a*(2.136+.456*u+sin(11*u)*.092)
        x+=sin(fall)*a*.119
        z-=(1.-cos(fall))*a*.207
        return x,y,z
    for k in range(4):
        def layer(u,v,t=0.):
            c=V(flap(u if k<2 else (k-2+.412+.16*u)*.5,v,t))
            return c+V(((.0,-.002,.002,.002)[k],0.,0.))
        obj=profile("Loose backing",[paper,liner,stripe,stripe][k],layer,24,31,None)
        obj.shape_key_add(name="Before")
        for index,t in enumerate((.188,.43,.62,.811,1.06,1.031,.969)):
            name="Curl %d"%index
            state=obj.shape_key_add(name=name)
            for j,p in enumerate(state.data):
                p.co=layer((j%25)/24.,(j//25)/31.,t)
            frames=(26,30,35,39,44,49,54,61,68)
            key(state,"value",[(frames[index],0.),(frames[index+1],1.),
                     (frames[index+2],0. if index<6 else 1.)])
    for i in range(57):
        x,y,z=-2.354,rng.uniform(.891,1.178),rng.uniform(1.308,1.512)
        flake=L.ball("8 Plaster chip",rng.uniform(.0022,.0096),(x,y,z),liner if i%4==1 else tones[2],1)
        flake.scale=(.363,1.,1.327)
        f=rng.randint(30,39)
        vx,vy,vz=rng.uniform(.11,.384),rng.uniform(-.461,.289),rng.uniform(.114,.456)
        key(flake,"hide_render",[(f-1,True),(f,False)])
        key(flake,"location",[(j,(x+vx*t,y+vy*t,max(.473,z+vz*t-4.9*t*t)))
                             for j in range(f,f+18)for t in [(j-f)/30.]])
        key(flake,"rotation_euler",[(f,(.0,i,i)),(f+17,(i+5.,.113*i,.6*i))])


def plumbing():
    hide("pipe_h","pipe_v","valve","heater","mattress_old")
    copper=M("8 Oxidised pipe",(.139,.096,.043),rough=.413,metal=.599)
    chrome=M("8 Fitting",(.303,.311,.253),rough=.249,metal=.769)
    black=M("8 Lagging",(.021,.029,.03),rough=.81)
    plate=M("8 Cold metal",(.097,.103,.088),rough=.323,metal=.681)
    red=M("8 Oxide",(.184,.034,.024),rough=.571)
    enamel=M("8 Lining",(.364,.329,.23),rough=.526)
    water=M("8 Wet",(.051,.097,.106),rough=.097,metal=.219,spec=.839)
    # Half-buried runs emerge near the peeling corner.
    for y,z in ((.273,1.7),(.403,1.163)):
        x=-2.317
        wire("8 Run",[(x,y,.0),(x,y,z-.319),(x,y,z-.097),(x,y-.124,z),
           (x,y-.366,z),(x,-1.243,z)],.037,copper)
        for h in (.417,.481,.943,1.016):
            rod("8 Union",(x,y,h),(x,y,h+.053),.046,chrome,14)
        rod("8 Isolator",(x-.026,y,z-.293),(x+.144,y,z-.293),.025,chrome)
        ring("8 Valve",(x+.129,y,z-.293),.066,.009,red,V((1.,0.,0.)))
        for i in range(4):
            a=i*pi*.5+.278
            rod("8 Cross",(x+.129,y,z-.293),(x+.129,y+.063*sin(a),z-.293+.063*cos(a)),.006,red)
    box("8 Tray",(.451,.966,.043),(-2.166,.863,.416),plate,.013)
    box("8 Water",(.396,.931,.023),(-2.167,.863,.439),water,.004)
    for x in (-2.381,-1.951):
        box("8 Return",(.017,.981,.077),(x,.863,.427),chrome,.005)
    for y in (.367,1.358):
        box("8 Return",(.433,.017,.077),(-2.17,y,.427),chrome,.005)
    for y in (.573,1.24):
        wire("8 Bracket",[(-2.401,y,.216),(-2.013,y,.387),(-2.403,y,.389)],.0126,plate,smooth=False)
    for j in range(11):
        rng=Random(73+j)
        p=V((-2.196,.403+rng.uniform(-.011,.038),.863))
        f=9+18*j
        bead=sphere("8 Water",p,.0089,water)
        key(bead,"scale",[(f-19,(.0,.0,.0)),(f-10,(.941,.881,1.273)),
                         (f-5,(.79,.859,1.43)),(f,(.37,.43,.93)),(f+1,(.0,.0,.0))])
        key(bead,"location",[(i,p-U*4.9*((i-f+9)/30.)**2)for i in range(f-9,f+1)])
        ripple=ring("8 Ring",(p.x,.465,.451),.051,.0014,chrome)
        key(ripple,"scale",[(f-1,(0.,0.,0.)),(f+6,(.81,.81,.883)),(f+15,(1.15,1.15,0.))])
        key(ripple,"hide_render",[(f-1,True),(f,False),(f+14,True)])
    rng=Random(416)
    for j in range(51):
        x=-2.317+rng.uniform(.016,.036)
        h=rng.uniform(.084,1.47)
        y=(.403 if h<1.021 and rng.random()<.63 else .273)
        bead=sphere("8 Condensation",(x,y-.018,h),rng.uniform(.0013,.0046),water,
                    (.8,.97,rng.uniform(1.,2.14)))
    # A clanking old boiler at the far wall replaces the bare cylinder.
    tank=rail("8 Boiler",[(-1.281,2.128,h,r,r)for h,r in [(0.,.277),(.126,.293),
                    (.201,.306),(1.373,.31),(1.541,.301),(1.622,.171),(1.673,.029)]],enamel,41)
    for z in (.174,.231,1.148,1.527):
        ring("8 Strap",(-1.281,2.128,z),.311,.018,plate)
    rod("8 Chimney",(-1.281,2.128,1.641),(-1.281,2.128,2.321),.103,black)
    wire("8 Feed", [(-1.244,2.126,1.067),(-1.591,2.121,1.079),
              (-1.732,2.189,1.212),(-1.732,2.194,2.37)],.042,copper)
    rod("8 Gauge",(-1.281,1.756,1.278),(-1.281,1.874,1.278),.079,plate)
    rod("8 Face",(-1.281,1.739,1.278),(-1.281,1.76,1.278),.066,enamel)
    rod("8 Needle",(-1.281,1.732,1.278),(-1.246,1.732,1.319),.0049,red)
    window=empty("8 High window",(-1.61,2.568,1.959))
    amber=M("8 Dull light",(.529,.361,.119),emit=(1.,.519,.182),emit_strength=1.543)
    for j in range(4):
        box("8 Yellow glass",(.249,.013,.319),(-.421+.27*j,.0,.0),amber,.006,parent=window)
        for k in range(3):
            box("8 Bars",(.261,.015,.016),(-.421+.27*j,-.014,-.109+.109*k),black,.004,parent=window)


def residue(scene):
    rng=Random(543)
    dust=W.cloth("8 Dust",(.063,.068,.029),(.383,.267,.129),thread=.0017)
    chip=M("8 Fluff",(.167,.191,.093),emit=(.209,.239,.131),emit_strength=.26)
    H.volume_range(2.777,.47,"4",34)
    scene.eevee.use_volume_custom_range=True
    for index in range(2):
        name="Wall dust %02d"%index
        puff(name,V((-2.334,1.087+.17*index,1.411)),V((.573,.047-.264*index,.023+.117*index)),
            (30+index*4,44+index*7,67+index*13),.389+.131*index,23.8)
        mat=bpy.data.objects["8 "+name].data.materials[0]
        cloud=next(node for node in mat.node_tree.nodes if node.type=="PRINCIPLED_VOLUME")
        cloud.inputs["Color"].default_value=(.349,.281,.088,1.)
        cloud.inputs["Emission Color"].default_value=(.128,.146,.051,1.)
    for i in range(186):
        start=rng.randrange(29,39)
        p=V((-2.341,rng.uniform(.953,1.214),rng.uniform(1.306,1.533)))
        v=V((rng.uniform(.223,.964),rng.uniform(-.481,.217),rng.uniform(-.332,.514)))
        mote=L.ball("8 Clump",rng.uniform(.00124,.0058),p,dust if i%4 else chip,1)
        key(mote,"hide_render",[(start-1,True),(start,False),(start+62,True)])
        for j in range(0,65,4):
            t=j/30.
            mote.location=p+v*(1.-exp(-1.381*t))-.126*t*t*U+V((0.,.031*sin(t*7+i),.036*sin(4*t+i)))
            mote.keyframe_insert("location",frame=start+j)


def direct(tid,s,scene,actors,n):
    plumbing()
    bloom()
    residue(scene)
    beam=lamp("8 Hand lamp","SPOT",(-1.703,-.33,1.29),(.821,.934,.913),29.,.091,spot=29)
    beam.data.spot_blend=.617
    beam.parent=scene.camera
    beam.location=(-.16,.041,-.105)
    for f,x,y in [(1,.037,.051),(9,.143,-.114),(19,.13,.017),(31,.06,.073),
          (39,.13,.097),(46,-.143,-.171),(53,-.17,-.097),(61,.104,.049),
          (79,.148,-.031),(101,.146,.067),(126,.086,.037),(149,.186,.081),(165,.141,.11),(187,.106,.014)]:
        beam.rotation_euler=V((x,y,-1.)).to_track_quat("-Z","Y").to_euler()
        beam.keyframe_insert("rotation_euler",frame=f)
    intensity(beam,[(1,66.),(28,81.),(44,118.),(49,6.),(59,86.),(81,141.),
                    (115,124.),(139,91.),(157,136.),(185,172.)])
    bounce((-1.241,2.391,1.941),(-1.831,.912,1.363),(1.,.536,.131),63.,.691,True)
    bounce((-2.09,.261,1.242),(-2.246,1.04,1.397),(.194,.368,.481),17.,.212)
    bounce((-.618,.831,1.801),(-1.893,.997,1.436),(.329,.566,.669),21.,.373,True)
    focus(scene,[(1,.852),(8,.996),(18,1.232),(29,1.201),(37,1.194),
        (56,1.819),(77,1.858),(98,1.784),(118,1.711),(153,1.841),(170,2.092),(187,2.336)],5.673)
    exposure(scene,[(1,-.546),(11,-.762),(31,-.481),(44,-.496),(53,-.113),
             (64,-.039),(81,-.354),(107,-.471),(149,-.397),(172,-.103)])


def postcast(tid,s,scene,actors,n):
    from modern8_office import cough
    from modern8_contact import plant
    a=actors["patient"]
    collar_fit(a,-.005)
    cough(a,[(85,.761),(95,.682),(120,.781),(148,.613),(162,.631)],(.594,.723,.683),54,.382,178)
    # As he presses the edge, fingers point up and his palm faces the
    # plaster. Roll the wrist forward again as the cover draws away.
    path=[(1,(-2.117,1.151,1.047),.0),(8,(-2.227,1.14,1.252),.849),
          (14,(-2.302,1.124,1.341),1.),(19,(-2.328,1.139,1.344),1.),
          (26,(-2.337,1.086,1.329),1.),(32,(-2.311,1.034,1.287),1.),
          (38,(-2.237,1.001,1.212),1.),(46,(-2.175,1.043,1.187),.939),
          (57,(-2.07,1.072,1.084),0.),(65,(-2.061,1.178,.882),0.),
          (82,(-1.963,1.292,.871),.766),(102,(-2.078,1.225,.829),.941),
          (141,(-1.951,1.319,.826),.67),(161,(-2.018,1.322,.829),.818),
          (181,(-2.061,1.299,.812),.91)]
    plant(a,"Right",path,[(1,(-2.01,1.431,1.123)),(25,(-2.119,1.339,1.193)),
                     (44,(-2.091,1.351,1.163)),(71,(-1.869,1.388,1.144)),
                     (99,(-1.886,1.366,1.124)),(151,(-1.824,1.335,1.178))])
    target=empty("8 Wall touch")
    target.rotation_mode="QUATERNION"
    c=a["arm"].pose.bones["RightHand"].constraints.new("COPY_ROTATION")
    c.owner_space=c.target_space="WORLD"
    c.target=target
    key(c,"influence",[(1,0.),(8,.349),(14,.88),(18,1.),(36,1.),(47,.237),(55,.0)])
    for j,m in enumerate(glove_space(a)):
        angle=H.keyed([(1,-1.312),(14,-1.557),(25,-1.687),(33,-1.924),
                       (41,-2.206),(50,-1.611)],j+1)
        q=Quaternion(V((0.,1.,0.)),angle)@Quaternion(V((1.,0.,0.)),pi)
        q=q@m.to_quaternion().inverted()@a["mats"]["RightHand"][j].to_quaternion()
        if q.dot(target.rotation_quaternion)<0.:q.negate()
        target.rotation_quaternion=q
        target.keyframe_insert("rotation_quaternion",frame=j+1)

