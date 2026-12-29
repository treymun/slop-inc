"""Luxor. The same folded fan seen in brassy daylight and sixteen
minutes later under the eclipsed sun. A hard start on the second take.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble
from modern8_contact import plant
from modern8_watch import align


def prepare(tid,s):
    slate(s,"phone","Under a striped canopy near the papyrus columns. The woman with the folding fan turns to look up. A second start during totality, sixteen minutes later.",
       [(1,"hot air in phone and distant steps on flagstones"),(6,"paper fan rush"),
        (15,"sun shade flaps nearby"),(22,"paper shakes"),(33,"last flap"),
        (41,"a low voice points out the sun"),(52,"wind on phone"),(69,"gasps"),
        (83,"sound cuts"),(84,"hard restart sixteen minutes later, a distant cry"),
        (94,"shutter behind"),(109,"a whistle echoes"),(124,"applause starts"),
        (139,"near voices in awe"),(154,"fan flutters again"),(168,"crowd chanting")])
    o=gallery(s,1)
    lead=s["extras"][0]
    for k in ("glb","char","clips"):lead[k],s[k]=s[k],lead[k]
    o.update(amb=.723,stone_tint=(.876,.853,.873),sun=6.614,sun_deg=.537,
         fill=.819,sun_s=14.,glare_s=3.117,cam_pos=(5.021,4.431,1.731),n_crowd=314,ring_s=1.634)
    s.update(fx={},props={},inplace=1.,light_scale=.914,ambient_scale=.831,pos=(5.161,5.621,.082),yaw=-29.)
    s["scan8"].update(flare=69,handset=133,wear=.657,pickup=1.093,cuts=[84])
    lead.update(pos=(2.739,7.371,.082),yaw=137.)
    act(s,11,"calm",[(1,.21),(14,.47),(29,.22),(41,.62),(74,.41),(96,.63),(141,.53),
        (158,.77),(167,.33),(176,.78)],
        [(1,-.51,-.057),(14,.32,-.137),(27,-.32,-.31),(42,.39,.57),(74,.13,.76),
         (146,.73,.411),(158,.19,.12),(167,-.27,.187),(175,.33,.81)],
        cut="ponytail01",outfit="cardigan",dye=4,
        blink=[7,22,43,69,88,113,123,146,162,171,179],
        gripL=[(1,.596),(33,.614),(51,.596),(89,.591),(159,.562),(176,.593)])
    act(lead,6,"calm",[(1,.137),(37,.234),(45,.491),(128,.637),(159,.39)],
        [(1,.29,.13),(39,.27,.81),(71,.279,.61),(123,-.431,.611),(176,.714,.447)],
        cut="short04",shirt="oxford",pocket=False,tie=False,lived=True,tuck=True,
        blink=[14,33,56,81,99,146,166,178],gripR=[(1,.27),(39,.07),(68,.14),(133,.27),(176,.161)])
    pose(s,"Head","x",[(1,-23),(9,-31),(17,-29),(22,-38),(32,-57),(47,-49),(79,-46),
        (112,-33),(144,-48),(154,-32),(163,-16),(172,-37),(180,-45)])
    pose(s,"Head","y",[(1,11),(14,21),(24,14),(39,-17),(69,-16),(112,-21),(145,-14),(159,-18),(174,-12)])
    pose(s,"Spine01","x",[(1,-6),(21,-8),(33,-12),(46,-16),(77,-15),(149,-17),(162,-7),(176,-19)])
    pose(lead,"Head","x",[(1,-27),(41,-43),(121,-31),(161,-51),(180,-39)])
    pose(lead,"Spine01","x",[(1,-6),(62,-21),(117,-13),(154,-27),(179,-19)])
    # Chipped capitals frame both takes. Past the splice, lose the ring
    # momentarily before finding it again and tilting back to the faces.
    marks=[]
    vals=[(1,5.267,3.983,1.571,-5.,-5.),(12,5.226,4.164,1.544,-4.,-3.),
      (22,5.147,4.289,1.614,-7.,-3.6),(33,5.073,4.421,1.674,-13.,1.3),
      (41,4.91,4.482,1.883,-8.,13.),(53,4.693,4.663,1.916,13.,31.),
      (61,4.461,4.613,1.942,5.,54.),(71,4.381,4.557,2.079,-7.,71.),
      (81,4.373,4.42,2.054,-12.,77.),(83,4.341,4.451,2.086,-9.,78.),
      (84,3.211,4.121,1.923,14.,82.),(94,3.187,4.076,1.937,7.,78.),
      (105,3.136,4.111,1.992,-1.,79.4),(118,3.202,4.156,2.113,-5.,78.3),
      (128,3.291,4.241,2.031,-17.,73.),(136,3.642,4.174,1.972,-7.,49.),
      (144,4.337,4.161,1.71,2.,15.),(153,4.509,4.046,1.433,4.,2.6),
      (167,4.681,4.017,1.479,6.,11.),(180,4.706,3.852,1.497,7.,8.)]
    for f,x,y,z,a,b in vals:
        az,el=radians(a),radians(b)
        marks.append((f,(x,y,z),(x+21*cos(el)*sin(az),y+21*cos(el)*cos(az),z+21*sin(el))))
    mark(s,marks,[(1,39),(19,44),(31,32),(46,26),(62,22),(83,31),
      (84,52),(96,83),(108,132),(116,118),(124,61),(133,29),
      (145,21),(154,24),(166,28),(176,31),(180,29)],.0023,.964,444)


def shades(a):
    uv=empty("8 Solar glasses")
    bone=skin_frames(a,"Head")
    centre=nose(a)
    shell=W.cloth("8 Azure",(.024,.136,.219),(.073,.197,.341),thread=.0027)
    mirror=M("8 Film",(.087,.053,.049),rough=.2,metal=.861)
    white=M("8 White ink",(.784,.677,.513),rough=.619)
    gold=M("8 Sun ink",(.761,.319,.067),rough=.571)
    for sign in (-1,1):
        box("8 Frame",(.083,.003,.058),(.041*sign,.009,.036),shell,.001,parent=uv)
        box("8 Foil",(.058,.002,.034),(.037*sign,.007,.034),mirror,.001,parent=uv)
        box("8 Trim",(.053,.001,.0013),(.037*sign,.006,.055),white,.0,parent=uv)
        box("8 Arm",(.003,.158,.021),(.081*sign,.085,.038),shell,.001,parent=uv)
        rod("8 Curve",(.081*sign,.153,.038),(.081*sign,.174,.007),.005,shell,parent=uv)
        for j in range(4):
            box("8 Stripe",(.001,.013,.0018),(.083*sign,.031,.032+.0034*j),white,.0,parent=uv)
    rod("8 Sun",(.0,.005,.041),(.0,.006,.041),.006,gold,20,parent=uv)
    rod("8 Ring",(.0,.004,.041),(.0,.005,.041),.0046,shell,20,parent=uv)
    fasten(uv,bone,centre)
    key(uv,"scale",[(1,(1.,)*3),(83,(1.,)*3),(84,(.0,)*3)])


def fan(a,n):
    cloth=W.cloth("8 Orange",(.731,.129,.044),(.911,.356,.084),thread=.0018)
    ink=W.cloth("8 Dyed",(.006,.166,.177),thread=.0017)
    bamboo=M("8 Cane",(.521,.23,.054),rough=.556)
    gold=M("8 Brass",(.614,.411,.13),metal=.673,rough=.437)
    unit=empty("8 Fan")
    def shape(u,v):
        angle=2.31*(u-.5)
        r=.081+.164*v
        return (r*sin(angle),(.003+.009*v)*cos(pi*32*u),r*cos(angle))
    for j in range(17):
        x,y,z=shape(j/16.,1.)
        rod("8 Rib",(.0,.0,.0),(x,y-.011,z),.0024,bamboo,8,.0017,unit)
    pleats=profile("Fan leaf",cloth,shape,32,20,unit,.0011)
    pleats.data.materials.append(ink)
    pleats.data.materials.append(gold)
    for p in pleats.data.polygons:
        y,x=divmod(p.index,32)
        if y in (3,5,14,15,16,19):p.material_index=1
        elif y in (4,17):p.material_index=2
        p.use_smooth=False
    rod("8 Pivot",(.0,.0,-.158),(.0,.0,.01),.01284,bamboo,23,parent=unit)
    rod("8 Pin",(.0,.019,.0),(.0,-.017,.0),.01,gold,17,parent=unit)
    poses=[]
    for f in range(1,n+1):
        up=H.keyed([(1,1.),(24,.96),(44,.0),(82,.0),(84,.349),(143,.437),(158,.61),(174,.28)],f)
        wave=.617*cos(.39*f)+.086*sin(.81*f)
        rot=Quaternion(U,-.217+.23*up)@Quaternion((.0,1.,.0),.313+.144*up)
        rot=rot@Quaternion((1.,.0,.0),.334+.719*wave*up)
        pos=V((5.342+.042*up,5.284-.069*up,1.241+.16*up+.021*wave*up))
        poses.append(Matrix.Translation(pos)@rot.to_matrix().to_4x4())
    fasten(unit,poses,(.0,.0,.0))
    pts=[(f,m@V((.04378,.098338,-.082719)),1.)for f,m in enumerate(poses,1)]
    plant(a,"Left",pts,[(1,(5.433,5.371,1.187)),(n,(5.516,5.392,1.113))])
    direction=Matrix(((.0,.0,-1.),(-1.,.0,.0),(.0,1.,.0))).to_quaternion()
    from mathutils import Euler
    direction=Euler((-.2276,-.2739,.1686)).to_quaternion()@direction
    align(a,"Left",lambda f: poses[f-1].to_quaternion()@direction)



def shade(n):
    brass=M("8 Hook",(.321,.204,.086),metal=.517,rough=.371)
    stripe=W.cloth("8 Awning",(.034,.146,.173),(.071,.279,.284),thread=.0047)
    linen=W.cloth("8 Canvas",(.69,.494,.264),thread=.0041)
    red=W.cloth("8 Patch",(.586,.114,.043),thread=.0067)
    wood=M("8 Timber",(.137,.064,.029),rough=.737)
    x0,y0,z0=5.872,3.331,3.478
    for x in (x0,x0+4.066):
        for y in (y0,y0+2.712):
            rod("8 Post",(x,y,.023),(x,y,z0+.163),.036,wood)
            sphere("8 Finial",(x,y,z0+.164),.069,brass,(.918,.913,1.197))
        rod("8 Beam",(x,y0-.194,z0),(x,y0+2.914,z0),.041,wood)
    def shape(u,v):
        return (x0+4.061*u,y0+2.714*v,z0-.277*sin(pi*u)-.092*sin(pi*v)+.024*sin(v*58+16*u))
    def skirt(u,v):
        return (x0-.047-.014*sin(61*v+3*u),y0+2.714*v,z0-.089*sin(pi*v)-.613*u+.112*u*cos(tau*v*8))
    for kind in (shape,skirt):
        cover=profile("Sun shade",stripe,kind,24,96,None,.004)
        cover.data.materials.append(linen)
        cover.data.materials.append(red)
        for p in cover.data.polygons:
            y,x=divmod(p.index,24)
            if y%12 in (2,3,4,5,6):p.material_index=1
            if y%12 in (0,7):p.material_index=2
        cover.shape_key_add(name="Held")
        motion=cover.shape_key_add(name="Wind")
        for p in motion.data:
            x,y,z=p.co
            if kind==skirt:
                u=max(0.,z0-.079-z)**1.31
                p.co.x-=u*(.53+.27*sin(3*y))
                p.co.y+=.18*u
            else:u=sin(pi*(x-x0)/4.061)
            p.co.z+=u*.18*(.434+sin(5*y+x))
        key(motion,"value",[(f,.47+.26*sin(.166*f)+.117*cos(.277*f))for f in range(1,n+1,2)])
    for j in range(5):
        wire("8 Cord",[(x0-.026,y0+2.706,2.983+j*.024),
            (x0-.061,y0+2.644,3.036+j*.021),(x0+.048,y0+2.682,3.081+j*.026)],.009,linen)
    wire("8 Rope",[(x0-.013,y0+2.685,3.092),(5.383,6.016,2.437),
          (5.521,5.93,2.112),(5.931,6.147,.087)],.008,wood)
    # Carved shadow lines and different wear on the projecting cornices.
    r=Random(46)
    stone=M("8 Sandstone",(.427,.284,.16),tex="sand.png",tile=1.319)
    dark=M("8 Under cut",(.176,.112,.059),tex="concrete.png",tile=.928)
    gold=M("8 Margin",(.594,.431,.262),tex="concrete.png",tile=1.371)
    for sign in (-1,1):
        for z,w,h,mat in ((19.68,3.573,.217,dark),(19.973,3.427,.141,stone),
                            (21.74,3.37,.107,dark),(22.146,3.809,.146,stone)):
            box("8 Cornice",(w,62.031,h),(8.*sign,33.,z),mat,.046)
        for j in range(64):
            y=2.11+j*.436
            a=r.uniform(.16,.27)
            box("8 Dentil",(a,.32,.159),(6.347*sign,y,21.936),gold if j%3 else stone,.039,
                 (r.uniform(-4,4),r.uniform(-7,7),1.437*sin(j)))
        for z in (.201,.474,6.31,14.106,14.713):
            for y in (8.,18.,28.):
                R=1.923 if z>4 else 2.193
                ring("8 Band",(8.*sign,y,z),R,.044,dark,facets=64)
                ring("8 Crown",(8.*sign,y,z+.079),R+.051,.054,gold,facets=64)
    # Edge of the neighbouring courtyard, open to the coloured horizon.
    hide("lx_pylon")
    for sign in (-1,1):
        for j in range(5):
            box("8 Pylon",(33.-j*.431,11.,6.31),(sign*(24.+.17*j),117.,3.114+6.291*j),
                stone if j!=3 else dark,.031)
        box("8 Shoulder",(11.,13.,26.),(15.*sign,83.,13.),stone,.047)
        box("8 Lintel",(16.,14.,1.03),(15.*sign,83.,26.),gold,.051)
        for j in range(3):
            x=sign*(2.19+j*2.34)
            rod("8 Pole",(x,32.,.0),(x,32.,7.317),.074,wood)
            def sail(u,v):
                return (x+1.631*u,31.913+.31*sin(11*u+v),7.317-.713*v-.744*u)
            profile("Pennant",red if j%2 else stripe,sail,19,5,None)
    grain=M("8 Grit",(.687,.569,.463),emit=(1.,.697,.361),emit_strength=1.461)
    glow(grain,[(1,1.461),(83,1.461),(84,.063)])
    for j in range(101):
        x,y,z=r.uniform(-2,7),r.uniform(6.12,13.3),r.uniform(.31,5.74)
        fleck=L.ball("8 Grit",r.uniform(.001,.014),(x,y,z),grain,1)
        key(fleck,"location",[(1,(x,y,z)),(39,(x-.73,y+.19,z+.37)),
             (83,(x-2.03,y+.163,z-.27)),(148,(x-5.,y+.836,z-.72))])


def wear():
    """Weathering in world coordinates breaks up the repeating bands of
    stone. Fill the narrow cuts as if they had been scoured by sand."""
    for mat in list(bpy.data.materials):
        if not mat.name.startswith(("lx_shaft","lx_capital","lx_arch","lx_plinth","lx_plain")):continue
        tree=mat.node_tree
        if not tree:continue
        nodes=tree.nodes
        hook=tree.links.new
        bs=next((k for k in nodes if k.type=="BSDF_PRINCIPLED"),None)
        if not bs or not bs.inputs["Base Color"].is_linked:continue
        world=nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        grain=nodes.new("ShaderNodeTexNoise")
        hook(world,grain.inputs["Vector"])
        grain.inputs["Scale"].default_value=1.346
        grain.inputs["Detail"].default_value=7.5
        grain.inputs["Roughness"].default_value=.764
        tone=nodes.new("ShaderNodeValToRGB")
        hook(grain.outputs[0],tone.inputs[0])
        a,b=tone.color_ramp.elements
        a.position=.223
        b.position=.719
        a.color=(.286,.217,.142,1.)
        b.color=(1.294,1.13,1.082,1.)
        wash=nodes.new("ShaderNodeMixRGB")
        wash.blend_type="MULTIPLY"
        wash.inputs[0].default_value=.771
        hook(bs.inputs["Base Color"].links[0].from_socket,wash.inputs[1])
        hook(tone.outputs[0],wash.inputs[2])
        sand=nodes.new("ShaderNodeMixRGB")
        sand.blend_type="MIX"
        sand.inputs[0].default_value=.317
        sand.inputs[2].default_value=(.486,.301,.162,1.)
        hook(wash.outputs[0],sand.inputs[1])
        hook(sand.outputs[0],bs.inputs["Base Color"])
        bump=nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=.41
        bump.inputs["Distance"].default_value=.015
        hook(grain.outputs[0],bump.inputs["Height"])
        if bs.inputs["Normal"].is_linked:
            hook(bs.inputs["Normal"].links[0].from_socket,bump.inputs["Normal"])
        hook(bump.outputs["Normal"],bs.inputs["Normal"])
    stone=M("8 Bedding",(.481,.363,.286),tex="concrete.png",tile=.619)
    sand=M("8 Sand",(.571,.415,.257),tex="concrete.png",tile=.681)
    r=Random(4731)
    for j in range(18):
        y=4.03+.773*j
        x=5.99
        while x>-6.:
            w=r.uniform(.761,1.531)
            box("8 Paving",(w-.009,.764,.039),(x-.5*w,y,.064),stone if r.random()<.67 else sand,.009)
            x-=w


def direct(tid,s,scene,actors,n):
    shade(n)
    wear()
    r=Random(23)
    places=[]
    for i,spot in enumerate(s["set_opts"]["_spots"]):
        x,y,z=spot["pos"]
        if y<9.91 or (y<11.4 and 1.6<x<4.2):continue
        action=r.choice(("watch","clap","cheer","phone","point"))
        moment=r.randint(64,102)
        if y<23.:
            # Some people have the camera up before she raises the fan.
            # A few are still picking out the right patch of sky.
            if i%5<2:action,moment=("camera" if i%2 else "phone"),i%41-33
            elif action=="point":moment=4+i%23
        places.append(spectator((x,y,z),spot["yaw"],action,moment,tilt=.681,
                        h=.951+.047*sin(i*3.117)))
    ensemble(places,n,235,dress=[(.617,.609,.479),(.091,.216,.194),(.637,.297,.16),
        (.13,.164,.137),(.286,.141,.063),(.139,.078,.047),(.233,.129,.286)],
        individual=True)
    bounce((4.917,4.366,3.014),(5.361,5.563,1.141),(1.,.814,.627),
             [(1,8.17),(83,9.36),(84,.13),(138,1.79),(174,1.671)],1.14)
    bounce((6.136,5.093,2.814),(4.316,5.631,1.431),(.381,.679,.987),
            [(1,36.),(83,27.),(84,.37),(141,7.614),(171,5.716)],.686,True)
    bounce((4.123,7.941,2.031),(5.107,5.231,1.614),(1.,.516,.239),
            [(1,167.),(83,153.),(84,3.71),(137,34.4),(163,41.7)],1.473,True)
    # Illumination from the last sliver of sky over the pylons and a
    # reflected blue from the eclipsed dome keep the carving in relief.
    for az,el,power,col in ((101.,18.,.204,(1.,.494,.239)),(-51.,16.,.172,(.417,.657,1.))):
        sun=H.sun(az,el,col,.0,angle=15.,shadow=False,name="8 Sky")
        intensity(sun,[(1,.0),(83,.0),(84,power)])
    exposure(scene,[(1,-.664),(24,-.741),(53,-.916),(66,-1.1),(83,-1.263),
           (84,-.877),(93,-.109),(113,.271),(139,.117),(148,.421),(161,.763),(180,.689)])
    focus(scene,[(1,1.546),(17,1.347),(27,1.28),(33,1.647),(38,3.261),
       (54,9.447),(69,53.),(83,3702.),(84,139.),(97,5081.),(125,5002.),
       (142,11.119),(149,7.284),(156,2.473),(161,1.691),(175,2.819),(180,2.191)],6.76)


def postcast(tid,s,scene,actors,n):
    a,b=actors["patient"],actors["extra0"]
    collar_fit(a,.102)
    collar_fit(b,-.005)
    for p in (a,b):shades(p)
    fan(a,n)
    keys=[(1,(2.961,7.608,1.504),.537),(31,(2.991,7.54,1.711),1.),
      (47,(2.943,7.621,1.937),1.),(84,(2.919,7.607,1.861),1.),
      (131,(3.036,7.671,1.691),1.),(146,(2.813,7.611,1.719),1.),
      (161,(2.739,7.634,1.809),1.),(179,(2.817,7.611,1.877),1.)]
    plant(b,"Right",keys,[(1,(3.137,7.612,1.413)),(47,(3.147,7.73,1.67)),(175,(3.067,7.67,1.71))])
    align(b,"Right",lambda f:Quaternion(U,.57)@Quaternion((.0,1.,.0),-1.39+.157*cos(.116*f)))

