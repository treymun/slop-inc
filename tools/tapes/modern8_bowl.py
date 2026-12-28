"""A pageant in Los Angeles. A bearer lowers a flame to the starting
cup. Fire races around the bowl and two banks of lights open into poppies.
From the west end stand a set of lit hands waves back to the athletes.
"""
import numpy as np
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble
from modern8_sash import combustion

X=V((1.,.0,.0))
Y=V((.0,1.,.0))


def prepare(tid,s):
    slate(s,"stream","At the colonnade the last torch meets the cup, climbs the steps and opens into a corona. The arena lamps turn the colour of poppies. The same wave goes through our wristbands.",
      [(1,"distant fireworks and a long swell of people, no music"),
       (11,"quiet thump from camera strap"),(19,"torch lowered, soft ignition"),
       (24,"rush and clicks from the roof"),(37,"rumble comes up the colonnade"),
       (52,"flash, delayed push of air"),(56,"excited breath very close"),
       (63,"cheers break, whistle"),(72,"big soft ignition report hits the microphone"),
       (76,"first pair of shell reports"),(88,"willow report and crackling"),
       (99,"another pair, rattle of rail"),(113,"applause close to camera"),
       (125,"noise of the stands, cheering and shouts"),(136,"final run of shells"),
       (148,"sleeve catches railing"),(161,"roar from above"),
       (172,"two cracking reports with a muffled tail")])
    o=gallery(s,1)
    o.update(glare_t=1.61,glare_s=.38,amb=.149,stand_emit=.171,sparkle=11.7,sparkle_on=.116,
             fw_light=1.31e5,fw_w=1.13,smoke_d=.0021,ignite=52,glow=.0,
             uplight=127411.,cauldron_e=1.14e5)
    s.update(props={},fx={},light_scale=.814,ambient_scale=.269,pos=(4.661,94.149,46.61),yaw=-81.)
    s["scan8"].update(packet=99,handset=29,flare=55,wear=.44,pickup=1.17)
    import modern8_costume as clothes
    clothes.COLOURS["relay"]=((.531,.514,.417),(.272,.218,.084),(.697,.167,.049),None)
    act(s,15,"calm",[(1,.34),(12,.177),(21,.546),(32,.349),(44,.487),(57,.821),(92,.39)],
        [(1,-.311,-.267),(17,.031,-.39),(28,.11,-.14),(42,.327,.37),(56,.19,.563),(71,.041,.633)],
        cut="short04",lived=True,shirt="relay",wear=.719,pocket=False,tuck=True,
        gripL=[(1,.887),(17,.914),(32,.932),(42,.81),(60,.879)],gripR=[(1,.317),(17,.612),(32,.261),(69,.137)],
        blink=[6,23,51,54,89,127])
    pose(s,"Head","x",[(1,-8),(14,8),(22,11),(31,4),(44,-31),(56,-39),(73,-21)])
    pose(s,"Head","y",[(1,-6),(16,-4),(36,21),(54,33),(71,27)])
    pose(s,"Spine02","x",[(1,-4),(13,18),(20,23),(27,19),(42,-8),(62,-11)])
    b=s["extras"][0]
    b.update(pos=(-.711,-102.427,22.513),yaw=153)
    act(b,4,"calm",[(1,.17),(58,.41),(71,.571),(121,.843),(144,.527),(177,.617)],
       [(1,-.171,.137),(49,.179,.11),(74,.309,.521),(123,-.36,.461),(149,.179,.31),(168,.49,.533)],
       outfit="zipper",dye=2,cut="ponytail01",blink=[14,31,57,84,112,139,167],
       gripR=[(1,.368),(91,.261),(113,.117),(149,.177),(179,.569)],
       gripL=[(1,.287),(111,.121),(143,.741),(166,.119)])
    pose(b,"Head","z",[(1,.0),(51,13),(77,-11),(129,-8),(144,7),(161,-14),(172,11)])
    pose(b,"Head","x",[(1,-11),(52,-13),(71,-21),(106,-3),(117,-11),(139,-21),(159,-7),(171,-33)])
    mark(s,[(1,(.198,-104.313,25.413),(4.241,94.1,47.983)),
        (13,(.216,-104.294,25.416),(4.126,94.1,47.899)),
        (21,(.236,-104.301,25.403),(3.903,94.1,47.783)),
        (26,(.211,-104.316,25.431),(3.774,94.1,47.911)),
        (36,(.218,-104.363,25.43),(2.071,94.716,49.141)),
        (46,(.239,-104.317,25.448),(.23,95.61,51.371)),
        (51,(.203,-104.391,25.397),(-.247,96.,51.79)),
        (56,(.193,-104.374,25.43),(-.563,96.,52.694)),
        (67,(.207,-104.37,25.379),(.371,96.,54.136)),
        (81,(.141,-104.263,25.28),(.731,91.,48.317)),
        (93,(.194,-104.233,25.221),(.891,87.,46.731)),
        (107,(.119,-104.271,25.13),(-1.141,84.,39.237)),
        (116,(.216,-104.156,25.063),(-1.943,71.,32.617)),
        (129,(.117,-104.093,24.993),(-1.861,63.,22.617)),
        (141,(.216,-104.189,24.811),(3.147,63.,19.716)),
        (149,(.164,-104.317,24.677),(.137,66.,29.943)),
        (158,(.18,-104.341,24.843),(1.246,69.,42.619)),
        (169,(.169,-104.219,24.947),(-1.34,89.,37.617)),
        (180,(.211,-104.172,25.031),(-2.87,87.,34.076))],
        [(1,697),(8,743),(22,786),(27,591),(35,424),(52,241),(55,237),(67,149),
             (77,104),(89,61),(106,36),(121,21),(142,18),(162,23),(180,25)],
        .00093,.373,898)


def tongues(anchor,p,w,d,h,count,seed):
    scene=bpy.context.scene
    pre=set(scene.objects)
    combustion("Relay",(.0,.0,.0),w,d,h,count,seed)
    ob=next(iter(set(scene.objects)-pre))
    ob.parent=anchor
    ob.location=p
    return ob


def plinth(n):
    hide("la_torch","la_cflame","per_cauldron","per_pedestal")
    wall=M("8 Stone",(.357,.281,.21),tex="concrete.png",tile=2.,rough=.81)
    brass=M("8 Anodised",(.467,.269,.119),metal=.683,rough=.339)
    bronze=M("8 Copper",(.234,.081,.023),metal=.636,rough=.341)
    cold=M("8 Support",(.061,.089,.131),metal=.496,rough=.496)
    line=M("8 Runway",(.374,.167,.091),emit=(.96,.476,.131),emit_strength=2.773)
    ivory=M("8 Inscription",(.817,.793,.639),emit=(1.,.791,.617),emit_strength=.419)
    pilot=M("8 Pilot",(.713,.214,.039),emit=(1.,.347,.067),emit_strength=1.717)
    # Gilded ceramic border, trim and louvers on every pilaster.
    box("8 Crown",(20.14,5.783,.194),(.0,96.,46.516),brass,.019)
    for z in (39.161,46.174):
        w=86.47 if z<44 else 19.831
        box("8 Lip",(w,5.69,.279),(.0,96.,z-.094),wall,.031)
        box("8 Line",(w,.11,.07),(.0,93.159,z+.081),line,.009)
    print_on("8 Inscription","L O S   A N G E L E S",(.0,93.227,45.017),1.116,ivory)
    for sign in (-1,1):
        for j in range(5):
            x=sign*(7.58 if not j else 9.66+7.1+8.4*(j-1))
            for zsize,z in ((.43,16.1),(.13,33.7),(.781,35.131),(.186,36.6)):
                box("8 Trim",(4.313 if not j else 2.894,5.319,zsize),(x,96.,z),wall,.011)
            for k in range(4):
                rod("8 Flute",(x+(k-1.5)*.441,93.43,16.331),
                    (x+(k-1.5)*.441,93.43,34.717),.129,brass,9,.087)
        for i in range(6):
            x=sign*(6.31+.61*i)
            rod("8 Footlight",(x,93.941,46.61),(x,93.93,46.674),.141,bronze,14)
            rod("8 Beam",(x,93.94,46.674),(x,93.939,46.684),.116,line)
        wire("8 Bow",[(sign*5.51*cos(k*pi/64),93.364,37.+5.51*sin(k*pi/64)) for k in range(33)],.079,line)
    rod("8 Base",(.0,96.,46.618),(.0,96.,47.011),2.239,wall,48,1.939)
    rod("8 Stem",(.0,96.,46.849),(.0,96.,50.783),1.939,cold,48,1.441)
    rod("8 Bronze",(.0,96.,50.611),(.0,96.,52.96),1.461,bronze,48,3.177)
    for j in range(34):
        a=tau*j/34.
        x,y=cos(a),sin(a)
        rod("8 Rod",(1.93*x,96.+1.93*y,46.937),(1.44*x,96.+1.44*y,50.561),.073,brass)
        wire("8 Rib",[(1.46*x,96.+1.46*y,50.446),(2.147*x,96.+2.147*y,51.441),
                  (3.114*x,96.+3.114*y,52.607),(3.181*x,96.+3.181*y,53.026)],.116,brass)
    for z,r in [(47.097,1.977),(47.316,1.944),(50.616,1.5),(52.77,3.214),(53.,3.177)]:
        ring("8 Rim",(.0,96.,z),r,.126,brass,facets=76)
    # Fire races both ways around the base and up the cradle. Each stage
    # has its own curve; the source is hidden until the torch is lowered.
    base=V((3.691,93.941,47.789))
    rod("8 Cup",base-1.177*U,base-.21*U,.193,cold,18,.116)
    rod("8 Cup",base-.234*U,base,.127,brass,29,.213)
    ring("8 Lip",base,.219,.036,ivory)
    cup=empty("8 Catch",base)
    ob=tongues(cup,(.0,.0,-.051),.367,.307,.711,11,19)
    key(ob,"hide_render",[(1,True),(18,True),(19,False)])
    for j in (-1,1):
        def ramp(t):
            a=t*3.71*j-1.14
            dist=1.993+.71*t
            target=V((dist*cos(a),95.817+dist*sin(a),47.774+5.294*t))
            return base.lerp(target,min(1.,t*4.71))
        pts=[ramp(k/35.) for k in range(36)]
        wire("8 Race",pts,.081,bronze)
        for i,(p,q)in enumerate(zip(pts,pts[1:])):
            strip=rod("8 Fire front",p,q,.093,pilot,9)
            f=20+int(i*.947)
            key(strip,"hide_render",[(f-1,True),(f,False)])
        ball=sphere("8 Flame ball",pts[0],.147,pilot)
        light=lamp("8 Fire","POINT",pts[0],(1.,.371,.067),0.,.697)
        light.data.use_shadow=False
        for ob in (ball,light):
            key(ob,"location",[(f,tuple(ramp((f-20.)/32.)))for f in range(20,53)])
        key(ball,"hide_render",[(1,True),(19,True),(20,False),(54,True)])
        intensity(light,[(1,.0),(18,.0),(19,52.),(24,133.),(31,1294.),(41,2149.),(52,3432.),(56,17.)])
    for i in range(3):
        node=empty("8 Fountain",(1.31*(i-1),95.8+.41*cos(i*3.),52.967))
        tongue=tongues(node,(.0,.0,-.131),2.573,2.153,11.74-i*2.1,19,17+i*21)
        key(tongue,"hide_render",[(1,True),(51,True),(52,False)])
        key(node,"scale",[(51,(.001,)*3),(52,(.741,.89,.167)),(56,(1.03,1.117,1.41)),
            (61,(1.1,1.073,.83)),(69,(1.083,1.,1.13))]+[(f,(1.03+sin(.481*f)*.097,1.1,
               1.+.241*sin(.13*f+i)))for f in range(71,n+1,3)])
    rng=Random(2437)
    sparks=M("8 Cinder",(.814,.51,.013),emit=(1.,.514,.063),emit_strength=7.471)
    for i in range(171):
        f=rng.randrange(52,87)
        a=rng.uniform(.0,tau)
        r=rng.uniform(1.4,5.1)
        h=rng.uniform(3.,16.)
        l=rng.randint(13,34)
        ember=rod("8 Ash",(.0,.0,.0),(.0,.0,rng.uniform(.063,.217)),.023,sparks,6)
        key(ember,"hide_render",[(1,True),(f-1,True),(f,False),(f+l,True)])
        key(ember,"location",[(f+round(t*l),
            (r*cos(a)*(.411+t)+t*t,96.+r*sin(a)*(.411+t),52.83+h*(1.337*t-.424*t*t)))
            for t in (.0,.25,.5,.75,1.)])
    bounce((3.873,92.927,47.133),(4.547,94.067,48.049),(.99,.397,.121),21.,.711)
    bounce((5.147,95.614,48.931),(4.541,94.19,47.791),(.271,.531,1.),143.,.893)
    bounce((.0,86.143,47.791),(.0,95.314,49.81),(1.,.411,.143),2417.,4.113)


def poppies(n):
    hide("la_show")
    # Several thousand lamps travel in curving paths as the stadium's
    # video floor comes up under them. The programme is built in space;
    # its points are occluded and flatten into bands at the shallow angle.
    gold=M("8 Petal",(.91,.317,.029),emit=(1.,.254,.014),emit_strength=.817)
    blue=M("8 Ice",(.153,.361,.719),emit=(.123,.397,1.),emit_strength=1.)
    amber=M("8 Amber",(.717,.417,.129),emit=(1.,.573,.091),emit_strength=.79)
    white=M("8 Light",(.871,.71,.29),emit=(1.,.941,.73),emit_strength=1.)
    pulse=[(1,.01),(51,.01),(54,.731),(68,1.419),(91,2.741),(107,4.191),(133,1.87),
             (149,4.073),(163,2.319),(177,3.937)]
    for j,mat in enumerate((gold,amber,blue,white)):
        glow(mat,[(f+j*3,v*1.73)for f,v in pulse])
        count=[1331,1167,1731,516][j]
        root=np.arange(count,dtype="f")
        u=(root+.73)/count
        a=u*tau
        signs=np.mod(root,2.)*2.-1.
        phase=np.mod(root,13.)/13.
        def trace(f):
            t=(f-51.)/30.
            lift=H.keyed([(1,.0),(72,.117),(81,.317),(106,.817),(127,1.),
                           (143,.617),(163,.931),(180,.991)],f)
            theta=a*(9. if j<2 else 7.)+t*.086
            if j<2:
                star=(.44+.54*np.abs(np.cos(2.*theta+j*.397+t*.19)))
                r=(1.01+.34*np.sin(3.*t+31.*u))*star*(.619+.493*u)
                X=(24.8-.471*j)*r*np.cos(theta)
                Y=(43.1+4.23*j)*r*np.sin(theta)
                Z=.89+lift*(2.19+.93*j)*np.cos(.7*t+47.*u)**2
            elif j==2:
                r=.871+.123*phase+.051*np.sin(6.*theta-t*.47)
                X=36.*r*np.cos(theta)
                Y=51.*r*np.sin(theta)
                Z=.617+lift*(1.4+3.7*np.cos(3.*theta-t)**2)
            else:
                r=.053+.104*u
                X=35.*r*np.cos(theta+2.*t)
                Y=55.*r*np.sin(theta+2.*t)
                Z=.311+lift*(.413+14.7*np.exp(-2.937*u))
            x0=41.*np.cos(theta+t*.044)
            y0=63.*np.sin(theta+t*.044)
            p=np.stack((x0*(1.-lift)+lift*X,y0*(1.-lift)+lift*Y,Z),axis=1)
            radius=.069+.089*(.7+.47*np.sin(u*263.+t*7.))
            vertices=p[:,None,:]+radius[:,None,None]*np.array([[-1.,-.46,-1.],
                   [1.,-.46,-1.],[1.,.46,1.],[-1.,.46,1.]])[None,:,:]
            return vertices.reshape((-1,3)).astype('f')
        lamps=H.mesh_from("8 Show",trace(1),np.arange(4*count).reshape((-1,4)),mat,False)
        lamps.shape_key_add(name="Overture")
        for f in range(49,n+7,6):
            cue=lamps.shape_key_add(name=str(f),from_mix=False)
            cue.data.foreach_set("co",trace(f).ravel())
            key(cue,"value",[(f-6,.0),(f,1.),(f+6,.0)])
        H._interp(lamps.data.shape_keys,"LINEAR")
    for i in range(6):
        a=tau*i/6.
        col=(1.,.23,.047) if i%2 else (.097,.299,.941)
        t=lamp("8 Flood","POINT",(22.*cos(a),38.*sin(a),2.77),col,.0,8.)
        t.data.use_shadow=False
        intensity(t,[(f,20087.*(.47+.37*cos(f*.17+i)))for f in range(54,n+1,3)])
    for ring_id in range(3):
        beam=empty("8 Route")
        # Chase around the rim, colour passing down to the crowd.
        for j in range(84):
            t=tau*j/84.
            h=(20.,28.,33.)[ring_id]
            a,b=(46.+h),(72.+h)
            x,y=H._sell(t,a,b)
            if y>69.:continue
            z=1.19+.70*h
            p=x*.991,y*.991,z
            rod("8 Strip",p,(x*.991+1.476*sin(t),y*.991-1.476*cos(t),z),.173,
               (gold,blue,white)[ring_id],6)


def fans(o,n):
    rng=Random(72)
    spots=[]
    for r in o["_fans"]:
        if r["pos"][1]<-101.3 and abs(r["pos"][0])<1.7:continue
        if rng.random()<.24 and r["pos"][1]>-93.:continue
        spots.append(spectator(r["pos"],r["yaw"],
          rng.choice(("jump","phone","clap","phone","phone","camera","watch","watch","phone","cheer")),
          rng.randint(41,86),tilt=.243))
    ob=ensemble(spots,n,91,4,masked=False,lit=7.491,limit=94)
    # Only little OLED screens have this peak colour value.
    for item in list(bpy.context.scene.objects):
        if not item.name.startswith("8 Tier"):continue
        mat=item.data.materials[0]
        nt=mat.node_tree
        lookup=next(v for v in nt.nodes if v.type=="ATTRIBUTE")
        bs=nt.nodes["Principled BSDF"]
        bound=nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(lookup.outputs["Color"],bound.inputs[0])
        lit=H.math_node(nt,"GREATER_THAN",bound.outputs[0],1.51)
        bs.inputs["Emission Color"].default_value=(.39,.571,1.,1.)
        nt.links.new(H.math_node(nt,"MULTIPLY",lit,3.471),bs.inputs["Emission Strength"])
    # One girder and cable only graze the frame. Both are occluders,
    # with a separate red warning beacon behind the front truss.
    dark=M("8 Truss",(.041,.043,.059),rough=.371,metal=.714)
    cold=M("8 Wire",(.083,.087,.101),rough=.41,metal=.573)
    beam=M("8 Exit",(.76,.019,.011),emit=(1.,.039,.013),emit_strength=6.17)
    for x in (2.519,2.783):
        for y in (-101.716,-101.99):
            rod("8 High line",(x,y,21.81),(x,y,31.471),.047,dark,9)
        for j in range(21):
            z=22.39+.437*j
            rod("8 Brace",(x,-101.94,z),(x,-101.697,z+.436),.017,cold)
            if x<2.6:rod("8 Tie",(x,-101.947,z),(2.816,-101.947,z+.433),.017,cold)
    for z in (25.147,25.821):
        box("8 Entry",(.34,.4,.167),(2.611,-101.87,z),dark,.006)
        box("8 Beacon",(.27,.037,.073),(2.61,-102.083,z),beam,.006)
    wire("8 High line",[(-4.11,-100.121,29.184),(-.41,-101.313,27.311),
               (1.713,-101.847,26.811),(2.671,-101.783,27.331)],.012,dark)
    for i in range(2):
        tint=(1.,.23,.086)if i else (.161,.347,1.)
        bounce((.471+i*.29,-98.461,25.213),(.0,-102.311,24.),tint,
            [(f,16.+131.*max(.0,sin(.176*f+i*pi))**3.)for f in range(1,n+1,3)],4.19)


def direct(tid,s,scene,actors,n):
    plinth(n)
    poppies(n)
    fans(s["set_opts"],n)
    H.volume_range(237.,61.,"4",62)
    scene.eevee.use_volume_custom_range=True
    focus(scene,[(1,199.683),(23,199.416),(31,194.733),(39,197.143),(51,202.714),
        (76,206.316),(101,173.323),(117,46.37),(128,14.41),(142,3.731),
        (149,4.667),(157,91.67),(174,109.)],7.91)
    exposure(scene,[(1,-.613),(13,-.481),(24,-.661),(43,-.173),(51,-.33),
       (55,.141),(63,-.591),(71,-.311),(88,-.497),(111,-.364),(127,.36),
       (148,-.043),(163,-.514),(179,-.413)])


def relay(a,n):
    from modern8_contact import plant
    from modern8_watch import align
    brass=M("8 Brass",(.571,.34,.126),rough=.247,metal=.764)
    white=M("8 White",(.813,.727,.569),rough=.289)
    stem=empty("8 Relay wand")
    rod("8 Holder",(.0,.0,-.108),(.0,.0,.107),.011,brass,20,.012,stem)
    rod("8 Shaft",(.0,.0,.102),(.0,.0,.383),.012,brass,20,.032,stem)
    for j in range(14):
        rod("8 Grip",(.0,.0,-.093+.009*j),(.0,.0,-.087+.009*j),.013,white,18,parent=stem)
    for i in range(9):
        t=i*tau/9
        blade=wire("8 Leaf",[(r*cos(t+z*2.),r*sin(t+z*2.),z)
              for z,r in ((.144,.024),(.263,.029),(.353,.061),(.386,.094),(.461,.067))],
              .009,brass if i%2 else white,stem)
    ring("8 Flare",(.0,.0,.364),.073,.013,white,U,stem)
    rod("8 Tip",(.0,.0,.29),(.0,.0,.402),.034,brass,24,.069,stem)
    path=[]
    angles=[]
    orient=Matrix(((-1.,.0,.0),(.0,.0,1.),(.0,1.,.0))).to_quaternion()@Quaternion(Y,-.735)
    grip=V((.09,.0,.034))+orient.inverted()@V((-.0003,.007,.0))
    # The handle meets the space between thumb and first finger on a
    # diagonal before it passes underneath the little finger.
    orient=V((-.298,.22,1.)).rotation_difference(U)@orient
    for f in range(1,n+1):
        delta=H.keyed([(1,(.359,-.021,.511)),(8,(.307,-.031,.351)),(15,(.079,-.043,.13)),
          (19,(.0,.0,.0)),(22,(.0,.0,.0)),(27,(.123,.017,.081)),(36,(.296,-.023,.317)),
          (44,(.517,-.054,.61)),(57,(.58,-.081,.933)),(72,(.557,-.047,.971)),
          (95,(.479,-.071,.756)),(149,(.464,-.171,.491)),(178,(.287,-.193,.43))],f)
        tip=V((3.691,93.941,47.891))+V(delta)
        tilt=H.keyed([(1,-.419),(8,-.96),(14,-1.334),(19,-1.643),(22,-1.643),
             (32,-1.121),(42,-.441),(57,-.167),(81,-.271),(121,-.391),(150,-.469)],f)
        q=Quaternion(Y,tilt)
        angles.append(q)
        p=tip-q@V((.0,.0,.396))
        path.append((f,tuple(p-(q@orient)@grip),1.))
    plant(a,"Left",path,[(1,(4.637,93.787,47.771)),(19,(4.44,93.738,47.942)),
          (34,(4.573,93.767,47.84)),(58,(4.592,93.77,48.223)),(149,(4.64,93.667,47.871))])
    hands=align(a,"Left",lambda f:angles[f-1]@orient)
    fire=tongues(None,(.0,.0,.0),.114,.14,.421,12,491)
    light=lamp("8 Relay","POINT",(.0,.0,.0),(1.,.481,.091),71.,.146)
    light.data.use_shadow=False
    frames=[]
    for j,m in enumerate(hands):
        q=angles[j]
        p=m@grip
        frames.append(Matrix.Translation(p)@q.to_matrix().to_4x4())
        tip=p+q@V((.0,.0,.399))
        fire.location=tip
        fire.scale.z=.913+.217*sin(.793*j)
        fire.keyframe_insert("location",frame=j+1)
        fire.keyframe_insert("scale",frame=j+1)
        light.location=tip+.113*U
        light.keyframe_insert("location",frame=j+1)
        light.data.energy=29.+11.*sin(.793*j)
        light.data.keyframe_insert("energy",frame=j+1)
    fasten(stem,frames,(.0,.0,.0))


def reply(a,n):
    from modern8_contact import plant
    from modern8_watch import align
    frosted=M("8 Night",(.619,.557,.411),emit=(1.,.267,.017),emit_strength=2.147)
    blue=M("8 Wristband",(.161,.319,.83),emit=(.037,.157,1.),emit_strength=1.2)
    glow(frosted,[(f,.16+7.41*max(.0,sin((f-121.)*.217))**2)for f in range(1,n+1,2)])
    glow(blue,[(f,.19+5.17*max(.0,sin((f-135.)*.217))**2)for f in range(1,n+1,2)])
    for side,sgn in (("Right",1.),("Left",-1.)):
        path=[]
        elbow=[]
        for i,p in enumerate(a["bp"][side+"Arm"]):
            f=i+1
            reach=H.keyed([(1,.0),(51,.0),(63,.83),(74,.041),(87,.214),(103,.8),
                 (111,1.),(138,.923),(143,.811),(149,.31),(167,1.),(179,.723)],f)
            height=.484+.031*sin(f*.219+sgn)
            path.append((f,tuple(p+V((.179*sin(f*.217)+sgn*.074,.173,height))),reach))
            elbow.append((f,tuple(p+V((sgn*.171,-.171,.271)))))
        plant(a,side,path,elbow)
        align(a,side,lambda f:Quaternion(Y,-1.569+.216*sin(.141*f+sgn))@
          Quaternion(X,sgn*1.191),[(1,.0),(54,.0),(69,.713),(81,.0),(101,.73),
                              (117,1.),(143,.74),(153,.273),(171,1.),(179,.73)])
        W.arm_ring(a,side,frosted,-.079,-.036,.066,.062,"8 Band")
        W.arm_ring(a,side,blue,-.091,-.076,.067,.067,"8 Wave")
        # Pick up the backs of the hands in the glow of the bands.
        light=lamp("8 Band spill","POINT",(.0,.0,.0),(1.,.534,.196),.07,.109)
        light.data.use_shadow=False
        for j,pt in enumerate(a["bp"][side+"Hand"]):
            f=j+1
            light.location=pt+V((.017*sgn,-.081,-.031))
            light.keyframe_insert("location",frame=f)
            extra=max(.0,sin((f-121.)*.217))**2
            light.data.energy=(.076+.214*extra)*min(1.,max(.0,(f-97)/14.))
            light.data.keyframe_insert("energy",frame=f)


def postcast(tid,s,scene,actors,n):
    p=actors["patient"]
    a=actors["extra0"]
    collar_fit(p,-.005)
    collar_fit(a,.102)
    relay(p,n)
    reply(a,n)

