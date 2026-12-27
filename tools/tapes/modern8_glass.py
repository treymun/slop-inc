"""The cracked green bathroom and its medicine shelf. Physical reflection through
an opening in the wall, using a reflected instance of the live cast and set."""
import wardrobe8
from modern8_practical import *

PLANE=1.37


def prepare(tid,s):
    if tid=="sy_rash":
        slate(s,"vhs","A relative films over her left shoulder, trying to catch what she first saw in the damp mirror.",
              [(1,"shower pipe hiss"),(24,"rubbed scalp"),(52,"tap stutters and cuts off"),
               (104,"quiet wrist against raw skin"),(112,"small breath catches in the throat"),(131,"last heavy drip")])
        s["scan8"].update(strain=77,wear=1.08)
        s.update(yaw=179,pos=[.08,.615,0],inplace=.87)
        s["clips"][0].update(speed=.818)
        act(s,17,"dread",[(1,.17),(42,.48),(77,.34),(109,.97),(148,.66)],
            [(1,-.2,.11),(44,.2,.15),(57,.17,.22),(69,.06,-.84),(94,.08,-.73),(102,-.2,.46),(150,-.37,.16)],
            cut="braid01",blink=[33,58,98,135],gripR=[[1,.16],[21,.61],[29,.25],[37,.63],[46,.24],[72,.32],[132,.14]])
        pose(s,"Head","x",[(1,-3),(33,-7),(56,1),(90,4),(110,-10),(150,-6)])
        pose(s,"Head","y",[(1,4),(40,-7),(97,2),(130,9),(150,13)])
        mark(s,[(1,(-.47,-.24,1.48),(.05,1.93,1.37)),
                (43,(-.59,-.18,1.53),(.034,1.89,1.462)),
                (84,(-.624,-.115,1.49),(.102,1.965,1.315)),
                (108,(-.593,-.091,1.528),(.112,1.949,1.378)),
                (147,(-.62,-.06,1.573),(.083,1.941,1.431))],
             [(1,38),(45,42),(82,44),(97,47),(128,58),(150,58)],.0054,1.69,127)
    elif tid=="sy_haemophilia":
        slate(s,"vhs","A relative moves around the vanity in the early light and catches her trying to hide the stain from the lens.",
              [(1,"bathroom extractor and distant traffic"),(17,"soft drip and breath"),
               (31,"wad of paper pressed to her face"),(56,"cloth pulls tight at the shoulder"),
               (92,"tap squeaks"),(110,"paper crackles"),(134,"second drop, ragged breath")])
        s.update(yaw=18,pos=[-.075,.68,0],inplace=.87)
        s["scan8"].update(wear=.96,strain=62)
        s["fx"].pop("nosebleed")
        s["reach"]=[dict(keys=[[f,dict(mouth=1,off=[x,y,z]),weight] for f,x,y,z,weight in [
            (13,.075,.025,-.104,0.),(22,.085,.066,-.073,.75),(34,.089,.042,.003,1.),
            (51,.089,.037,-.002,1.),(88,.091,.039,.012,1.),(105,.103,.073,-.029,1.),
            (118,.11,.098,-.134,1.),(134,.126,.084,-.164,1.),(150,.125,.086,-.172,1.)]])]
        act(s,13,"pain",[(1,.15),(23,.53),(48,.29),(91,.71),(119,.86),(150,.65)],
            [(1,.24,-.33),(36,.18,-.68),(86,.54,-.91),(105,-.11,.1),(119,.08,-.89),(137,.16,-.96),(150,.05,-.83)],
            blink=[12,54,104,119,132],cut="ponytail01",outfit="pullover",gripR=[(1,.63),(33,.68),(52,.73),(130,.64)])
        pose(s,"Head","x",[(1,-4),(46,4),(89,6),(105,-5),(119,9),(130,16),(150,14)])
        mark(s,[(1,(.53,-.39,1.41),(.016,.74,1.295)),
                (24,(.471,-.38,1.33),(.032,.712,1.19)),
                (63,(.363,-.43,1.47),(-.063,.718,1.379)),
                (88,(.268,-.387,1.444),(-.093,.717,1.34)),
                (124,(.331,-.313,1.454),(-.086,.704,1.293)),
                (150,(.327,-.355,1.484),(-.099,.733,1.365))],
              [(1,37),(59,43),(105,60),(147,51)],.0058,1.28,84)
    s["set_opts"].update(bulb_e=54,dress=True)


def vanity(tid):
    s=bpy.context.scene
    # Omit only the wall and worn-out flat mirror. Retain the original faded
    # tile layout, shelf, laundry and small practical objects in both worlds.
    hide("mirror","dm_mcab","dm_shaver","sink_","btap","dm_glass_shelf","bulb","dm_frosted",
         "dm_tooth","dm_aftershave","dm_tb_mug")
    for ob in list(s.objects):
        if ob.name.startswith("wall") and ob.location.y>1.4:
            ob.hide_render=True
    mint=M("8 basin wall",tex="tile_mint.png",tile=.60,rough=.33)
    plaster=M("8 cracked lime",(.53,.58,.49),tex="wall_isolation.png",tile=1.)
    steel=M("8 Chrome",(.315,.32,.334),rough=.25,metal=.66)
    porcelain=M("8 Jade glaze",(.61,.676,.57),rough=.216,spec=.58)
    age=M("8 Brown grout",(.062,.048,.028),rough=.63)
    worn=M("8 Cream edge",(.373,.339,.254),rough=.47)
    rod("8 Rail end",(.55,-.11,2.),(.55,-.09,2.46),.012,steel)
    rod("8 Rail end",(.55,-.115,2.),(.55,-.068,2.),.016,steel)
    for i in range(9):
        ring("8 Curtain hook",(.55,-1.753+.1*i,1.974),.034,.0026,steel,(0,1,0))
    for i in range(8):
        box("8 Steam vent",(.147,.045,.008),(.854,1.359,2.068+.023*i),worn,rot=(.21,0,0))
    # Hand-thrown cup with chocolate glaze. One toothbrush has front teeth
    # splayed from prolonged use, the second still has the travel cover.
    blue=M("8 Bottle",(.029,.134,.122),rough=.214,spec=.48)
    bone=M("8 Bristles",(.62,.58,.433))
    red=M("8 Tortoiseshell",(.39,.104,.037),rough=.28)
    cup=rail("8 Tea cup",[(-.267,1.263,z,r,r) for z,r in [
        (1.046,.033),(1.048,.036),(1.157,.043),(1.161,.043),(1.161,.039),(1.052,.028)]],blue)
    ring("8 Gilt",(-.267,1.263,1.151),.043,.0022,worn)
    for j,sign in enumerate((-1,1)):
        brush=empty("8 Brush",(-.273+.009*j,1.26,1.066))
        brush.rotation_euler=(.1*sign,.197*sign,-.36 if j else .57)
        box("8 Handle",(.013,.009,.114),(0,0,.057),red if not j else worn,.004,parent=brush)
        rod("8 Neck",(0,0,.112),(0,0,.154),.0049,red if not j else worn,parent=brush)
        box("8 Base",(.012,.008,.03),(0,0,.162),red if not j else worn,.003,parent=brush)
        for k in range(8):
            box("8 Bristle",(.01,.011,.0024),(0,-.009,.15+.003*k),bone,.001,(-.28+k*.052,0,0),brush)
    for i in range(2):
        x=.36+.082*i
        cylinder("8 Dispenser",.032,.107,(x,1.233,1.1),blue if i else worn,32)
        cylinder("8 Printed band",.0325,.063,(x,1.233,1.093),bone,32)
        rod("8 Slope",(x,1.233,1.154),(x,1.233,1.172),.032,worn,24,.014)
        cylinder("8 Cap",.015,.022,(x,1.233,1.18),steel,24)
    for x0,x1,z0,z1 in [(-1.201,-.645,0.,2.45),(.645,1.201,0.,2.45),(-.645,.645,0,1.02),(-.645,.645,1.975,2.45)]:
        for lo,hi,mat in [(0,1.5,mint),(1.5,2.46,plaster)]:
            if min(hi,z1)>max(lo,z0):
                L.slab("8 Bath wall",x0,x1,PLANE,PLANE+.047,max(lo,z0),min(hi,z1),mat)
    for x in (-.645,.645):
        box("8 Mirror side",(.051,.103,.99),(x,1.336,1.493),worn)
        box("8 Pitted chrome",(.008,.081,.928),(x*.953,1.34,1.496),steel)
    for z in (1.022,1.963):
        box("8 Mirror sill",(1.304,.123,.054),(0,1.31,z),worn,.01)
    box("8 Shelf",(1.307,.207,.018),(0,1.235,1.037),porcelain)
    box("8 Lamp bulkhead",(.864,.117,.072),(0,1.252,1.998),steel)
    tube=M("8 Vanity tube",(.54,.59,.45),emit=(.93,1,.68),emit_strength=2.5)
    rod("8 Milk glass",(-.401,1.184,1.986),(.401,1.184,1.986),.024,tube,24)
    for x in (-.39,.39):
        rod("8 Switch socket",(x-.016,1.184,1.986),(x+.016,1.184,1.986),.029,age)
    slab=box("8 Enamel basin",(.99,.467,.083),(0,1.164,.814),porcelain,.032)
    bowl=rail("8 Cast sink",[(0,1.107,z,a,b,.71) for z,a,b in [
        (.828,.391,.158),(.876,.401,.193),(.905,.371,.176),(.898,.34,.162),
        (.88,.312,.143),(.857,.254,.111),(.855,.148,.068)]],porcelain)
    for i in (-1,1):
        box("8 Stand",(.06,.36,.783),(.39*i,1.168,.39),worn,.009)
        cylinder("8 Tap base",.029,.05,(.091*i,1.283,.887),steel,24)
        rod("8 Spindle",(.091*i,1.283,.887),(.091*i,1.283,.947),.012,steel)
        p=(.091*i,1.283,.947)
        for angle in (0,pi/2):
            off=V((cos(angle),sin(angle),0))*.029
            rod("8 Crosshead",V(p)+off,V(p)-off,.006,steel)
        cylinder("8 Tap cap",.008,.006,(.091*i,1.283,.954),M("8 Tap "+str(i),(.43,.087,.032) if i<0 else (.06,.19,.38)),16)
    wire("8 Faucet",[(0,1.289,.874),(0,1.29,.965),(0,1.244,1.006),(0,1.138,.993),(0,1.136,.967)],.013,steel)
    cylinder("8 Aerator",.014,.027,(0,1.136,.971),steel,24)
    for j in range(16):
        sphere("8 Bead",(.121+.0094*j,1.128+.062*sin(.37*j),.868+.001*j),.0031,steel)
    cylinder("8 Plug",.026,.011,(.177,1.175,.881),age,22)
    ring("8 Chain ring",(.177,1.175,.894),.012,.002,steel,(0,1,0))
    # Sidelight through a cracked section of enamel by the thumb rest.
    rng=Random(211)
    for i in range(26):
        x=rng.gauss(.265,.029)
        sphere("8 Worn enamel",(x,.932,.842+rng.uniform(-.009,.001)),rng.uniform(.0008,.0042),age,(1.29,.5,.77))
    night=tid=="sy_rash"
    cabinet=empty("8 Hinged medicine board",(.665,1.273,1.033))
    recess=box("8 Lifted door",(.374,.043,.866),(.189,0,.433),worn,.006,parent=cabinet)
    box("8 Inset",(.337,.014,.815),(.188,-.022,.433),mint,.003,parent=cabinet)
    rod("8 Brass pull",(.32,-.046,.31),(.32,-.046,.52),.01,steel,parent=cabinet)
    cabinet.rotation_euler.z=radians(-63 if night else -91)
    towel=wardrobe8.cloth("8 Hand towel",(.039,.093,.085) if night else (.17,.083,.048))
    rod("8 Rail",(-1.124,1.203,1.288),(-.689,1.203,1.288),.013,steel)
    cloth=ruffle("8 Hand towel",-.925,1.188,1.29,.334,.525,towel,6,.011,.117)
    key(cloth,"rotation_euler",[(1,(0,0,0)),(39,(-.027,0,.014)),(96,(.039,0,0)),(150,(-.013,0,0))])
    # The reflection is seen through this transparent silvered layer.
    glass,nt,out=H.node_mat("8 Flecked silver","BLENDED")
    tr=nt.nodes.new("ShaderNodeBsdfTransparent")
    tc=nt.nodes.new("ShaderNodeTexCoord")
    noise=nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=18.
    noise.inputs["Detail"].default_value=7.3
    nt.links.new(tc.outputs["UV"],noise.inputs["Vector"])
    tone=H.ramp_node(nt,noise.outputs[0],[(.18,(.35,.38,.341)),(.43,(.71,.812,.761)),(.59,(.9,.96,.91))])
    nt.links.new(tone.outputs[0],tr.inputs[0])
    nt.links.new(tr.outputs[0],out.inputs[0])
    H.no_shadow(L.quad("8 Mirror surface",1.284,.949,(0,PLANE-.004,1.489),glass))
    drop=M("8 Condensation",(.29,.376,.282),rough=.176,alpha=.23)
    for i in range(82):
        x=(1 if i%2 else -1)*rng.uniform(.412,.617)
        z=rng.uniform(1.078,1.913)
        sphere("8 Bead on mirror",(x,PLANE-.009,z),rng.uniform(.001,.005),drop,(1.,.27,rng.uniform(.7,2.3)))
    for i in range(5):
        x=-.475+i*.021
        z=1.511+.021*sin(i*.8)
        sphere("8 Smear",(x,PLANE-.009,z),.0104,drop,(.758,.25,2.7+.3*i))
    sphere("8 Palm smear",(-.442,PLANE-.009,1.44),.045,drop,(1.,.1,1.27))
    return tube


def direct(tid,s,scene,actors,n):
    tube=vanity(tid)
    night=tid=="sy_rash"
    keylight=aim(lamp("8 Shaver light","AREA",(0,1.138,1.924),(.879,1.,.737),37.,.563,.041),(0,.19,1.13))
    keylight.data.use_shadow=False
    if night:
        intensity(keylight,[(1,34),(47,33),(54,23),(60,29),(110,34),(146,28)])
        glow(tube,[(1,3.1),(47,3.2),(54,1.94),(61,2.91),(147,2.76)])
        lamp("8 Yellow landing","POINT",(-.51,-1.34,1.71),(1.,.422,.109),28.,.15)
        focus(scene,[(1,1.75),(19,2.16),(73,2.085),(94,2.17),(144,2.08)],4.68)
        exposure(scene,[(1,-.07),(63,.03),(150,.22)])
        stream=M("8 White thread",(.29,.49,.51),rough=.12,spec=.76,alpha=.48)
        water=rod("8 Water",(0,1.136,.854),(0,1.136,.961),.0038,stream,14)
        key(water,"scale",[(1,(1.,1.,1.)),(47,(.6,.6,1.)),(52,(.013,.013,.911)),(56,(.001,.001,.01))])
        for f in (54,68,131):
            drop=sphere("8 After-drip",(0,1.136,.956),.0049,stream,(1,1,1.41))
            key(drop,"location",[(f-4,(0,1.136,.956)),(f,(0,1.136,.931)),(f+4,(0,1.136,.822))])
    else:
        lamp("8 Overcast glass","POINT",(-.783,.839,1.781),(.45,.72,1.),66.,.418)
        fill=aim(lamp("8 Yellow window","AREA",(.411,-.402,1.894),(1.,.848,.647),38.,1.),(-.12,.66,1.31))
        fill.data.use_shadow=False
        intensity(fill,[(1,19.),(82,16.),(134,22.)])
        focus(scene,[(1,1.46),(18,1.02),(65,1.18),(92,1.06),(138,1.056)],4.13)
        exposure(scene,[(1,-.31),(50,-.15),(120,-.29)])
    for light in list(scene.objects):
        if light.type=="LIGHT" and light.name.startswith("bfill"):
            light.data.energy=4.2 if night else 14.


def postcast(tid,s,scene,actors,n):
    if tid=="sy_haemophilia":
        nosebleed(actors["patient"],n)
        folded_paper(actors["patient"])
    else:
        kerchief(actors["patient"])
    # A true 1:1 reflected collection preserves the live deformation of the
    # head, hair, fingering and props, including negative-handed character space.
    # The wall itself masks the reflected room at all four margins.
    room=bpy.data.collections.new("8 Beyond the silver")
    for o in list(scene.objects):
        if o.type not in ("MESH","CURVE","FONT","LIGHT","ARMATURE") or o.hide_render:
            continue
        if o.name.startswith(("8 Mirror","8 Bath wall","8 Bead on mirror","8 Palm smear","8 Smear")):
            continue
        room.objects.link(o)
    image=empty("8 Opposite room",(0,2.*PLANE,0))
    image.instance_type="COLLECTION"
    image.instance_collection=room
    image.scale=(1,-1,1)



def nosebleed(a,n):
    frames=skin_frames(a,"Head")
    origin=nose(a)+V((-.005,.006,-.008))
    red=M("8 Wet mark",(.283,.012,.008),rough=.193)
    crust=M("8 Dried mark",(.084,.007,.005),rough=.39)
    edge=empty("8 Nose trace")
    fasten(edge,frames,origin)
    sphere("8 Bead",(0,0,0),.0061,crust,(.78,1,1.56),edge)
    wire("8 Trace",[(0,.001,.002),(0,-.0005,-.006),(-.002,.009,-.016),(-.002,.009,-.018)],.0026,red,edge)
    for i,f in enumerate((11,16,112,129,144)):
        seed=(frames[f-1]@origin)-U*.006
        last=frames[f-2]@origin-U*.006
        vel=seed-last
        drop=sphere("8 Falling drop",seed,.0047,red)
        key(drop,"location",[(f-2,frames[f-3]@origin),(f-1,frames[f-2]@origin-U*.004)]+
                             [(f+k,seed+k*vel-U*(.004*k+.00545*k*k)) for k in range(19)])
        key(drop,"scale",[(1,(.001,)*3),(f-3,(.001,)*3),(f,(1,1,1.26)),(f+3,(.8,.8,1.82)),(f+15,(.1,)*3)])



def folded_paper(a):
    paper=M("8 Tissue",(.594,.512,.416),rough=.816)
    stain=M("8 Spot",(.321,.017,.012),rough=.6)
    hand=glove_space(a)
    folded=fasten(empty("8 Fold"),hand,(.107,.016,-.034))
    rng=Random(13)
    tissue=sphere("8 Scrunched paper",(0,0,0),.036,paper,(.94,1.42,.85),folded)
    tissue.data.materials.append(stain)
    for v in tissue.data.vertices:
        co=v.co.normalized()
        v.co*=1.+.13*sin(15*co.x+6*co.y)+.065*sin(13*co.z+4*co.x)+rng.uniform(-.054,.054)
    tissue.modifiers.new("Creased fibres","SUBSURF").render_levels=1
    spot=sphere("8 Wet spot",(.019,.031,-.003),.0125,stain,(1.,1.33,.72),folded)
    key(spot,"scale",[(1,(.001,)*3),(29,(.001,)*3),(45,(.41,.54,.34)),(91,(.88,1.34,.692)),(136,(1.09,1.41,.89))])
    for i,sign in enumerate((-1,1)):
        side=ruffle("8 Loose fold",0,0,0,.059,.046 if i==0 else .032,paper,4,.005,.019,4+i)
        side.parent=folded
        side.location=(.01,sign*.031,-.006)
        key(side,"rotation_euler",[(f,(sign*u,.84 if i==0 else -.21,.91 if i==0 else -.64)) for f,u in
                    [(1,.79),(18,1.36),(35,.87),(63,.94),(111,.94),(129,.54),(146,.72)]])



def kerchief(a):
    azure=wardrobe8.cloth("8 Silk",(.016,.071,.093),(.062,.126,.159),sheen=.31,thread=.0021)
    edge=wardrobe8.cloth("8 Binding",(.213,.151,.063),thread=.0034)
    enamel=wardrobe8.cloth("8 Pips",(.396,.48,.41),thread=.0031)
    # A folded bias square. Strand coordinates run up the long diagonal,
    # while the short diagonal tucks under the shoulder at the back.
    rows=[(.0,.128,.133,1.271,.063,.11),(.048,.133,.137,1.277,.061,.135),
          (.103,.139,.137,1.28,.06,.145),(.217,.142,.133,1.287,.058,.176),
          (.315,.144,.13,1.293,.059,.248),(.43,.14,.128,1.296,.063,.31),
          (.531,.132,.122,1.298,.064,.33),(.654,.139,.121,1.305,.062,.374),
          (.806,.129,.115,1.315,.063,.396),(.933,.122,.104,1.322,.063,.417),
          (1.,.116,.099,1.323,.061,.44)]
    def weave(i,row,t):
        u,x,y,z,d,w=row
        front=max(0.,cos(t))
        rip=.0017*cos(14*t+u*5.8)+.0032*sin(5*t+.61*u)+.0013*cos(19*t+.93*u)
        point=max(0.,cos(t+.091))**19
        fold=sin((t+.071)*6.+u*1.16)
        extra=point*(1.-u)**1.186
        z-=d*front+.11*extra
        z+=.038+.049*front+.008*cos(t)
        z+=.0052*fold-.009*front*sin(t*2.37)
        xx=(x+rip-.028*u)*sin(t)-.004
        yy=-(y+rip-.011*u+.018*extra)*cos(t)-.003+.003*(1.-front)
        return (xx,yy,z),w*(1.-extra)
    fabric=wardrobe8.loft(a,"8 Kerchief",azure,["Spine","neck"],rows,weave,94,1,False)
    fabric.data.materials.append(edge)
    fabric.data.materials.append(enamel)
    for face in fabric.data.polygons:
        i,j=divmod(face.index,94)
        if i in (0,8):face.material_index=1
        elif i in (2,7) and j%4==1:face.material_index=2
        elif i==4 and j%4==3:face.material_index=1

