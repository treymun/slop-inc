"""The elements. A winter patrol, cover in rain and spring sappers."""
from period8_tools import *
import period8_tunic as kit
from period8_traverse import trench,dust,slit,conduit,S
import random


def smoke(name,colour,centre,radius,density,drift,at,life,phase=0,anis=.18):
    """Turbulence eats away the edges of a soft volume as its centre drifts.
    No camera-facing sheets. Density keys are independent for crossing puffs.
    """
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    nodes.remove(nodes.get('Principled BSDF'))
    p=nodes.new("ShaderNodeTexCoord").outputs['Generated']
    noise=nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions='4D'
    for f,w in [(at,phase),(at+life,phase+.88)]:
        noise.inputs['W'].default_value=w
        noise.inputs['W'].keyframe_insert("default_value",frame=f)
    noise.inputs['Scale'].default_value=3.6
    noise.inputs['Detail'].default_value=3.1
    link(p,noise.inputs[0])
    r=nodes.new('ShaderNodeVectorMath')
    r.operation='DISTANCE'
    r.inputs[1].default_value=(.5,.5,.5)
    link(p,r.inputs[0])
    minus=nodes.new('ShaderNodeMath')
    minus.operation='SUBTRACT'
    minus.use_clamp=True
    link(noise.outputs[0],minus.inputs[0])
    link(r.outputs[1],minus.inputs[1])
    scale=nodes.new('ShaderNodeMath')
    scale.operation='MULTIPLY'
    link(minus.outputs[0],scale.inputs[0])
    vol=nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Anisotropy'].default_value=anis
    vol.inputs['Color'].default_value=(*colour,1.)
    link(scale.outputs[0],vol.inputs['Density'])
    link(vol.outputs[0],nodes.get("Material Output").inputs["Volume"])
    cloud=L.ball(name,1.,centre,m,2)
    for f,q in [(at-1,True),(at,False),(at+life,True)]:
        cloud.hide_render=q
        cloud.keyframe_insert("hide_render",frame=f)
    for i in range(9):
        u=i/8
        f=at+round(life*u)
        d=V(drift)
        w=.13+.94*u**.61
        key(cloud,f,V(centre)+d*(1.61*u-.61*u*u)+V((.023*sin(u*6),0,.07*u*u)),
            (8*sin(8*u),25*u,42*phase),scale=tuple(w*a for a in radius))
        scale.inputs[1].default_value=0 if not i else density*((1-u)**2.3)
        scale.inputs[1].keyframe_insert('default_value',frame=f)
    return cloud


def _prepare_cold(s):
    s.update(pos=[-.506,1.3,.041],yaw=78,light_scale=.79,ambient_scale=.32,shiver=.004)
    o=s['set_opts']
    o.update(half=.974,depth=1.84,sky_light=51,sun=.27,seed=66,sign=None,
             no_clutter=True,firestep=False,snowfall=1490)
    s["props"].pop("breath",None)
    actor(s,6,'weak',[(1,.73),(32,.97),(58,.68),(85,.85),(104,.32),(119,.68),(145,.83)],
          [(1,.06,-.62),(43,-.11,-.58),(79,-.88,-.19),(93,-.26,.16),(115,-.286,-.069),(139,-.42,-.42)],
          [11,56,81,124],hat=False,cut="short04",
          lids=[(1,.11),(28,.43),(46,.84),(69,.26),(93,.06),(116,.04),(141,.76),(149,.89)],
          gripR=[(1,.27),(29,.41),(47,.67),(65,.52),(86,.573),(98,.268),(116,.118),(146,.471)],
          gripL=[(1,.47),(33,.617),(90,.65),(102,.342),(133,.601)])
    bend(s,pose('Head','x',(1,-11),(18,-19),(43,-37),(71,-28),(90,-24),(112,-18),(128,-15),(144,-15)),
        pose('Head','y',(1,-18),(42,-4),(83,-5),(94,-32),(104,-19),(112,-36),(128,-24),(150,-14)),
        pose('Spine01','x',(1,-2),(25,5),(73,1),(99,-7),(113,-3),(143,1)))
    s['reach']=[dict(bone='RightForeArm',pole=[-.42,.658,.275],pole_angle=-48,keys=[[1,[-.374,1.276,.47],.988],[16,[-.39,1.325,.438],.99],
        [37,[-.403,1.329,.429],.996],[63,[-.414,1.347,.431],.992],
        [86,[-.412,1.339,.434],.99],[97,[-.418,1.328,.481],.99],
        [111,[-.421,1.282,.462],.984],[128,[-.416,1.328,.433],.992],
        [147,[-.426,1.336,.428],.99],[150,[-.421,1.334,.429],.99]],jitter=.003),
        dict(bone='LeftForeArm',pole=[-.419,2.242,.392],pole_angle=-237,keys=[[1,[-.346,1.32,.344],.992],[64,[-.341,1.339,.337],.99],
            [108,[-.366,1.304,.348],.99],[150,[-.343,1.333,.347],.99]],jitter=.003)]
    directions(s,"Winter line patrol. A loose shutter drives snow through the gap. One man turns at the noise, too cold to move.",
        [(1,'low dry wind in boards'),(16,'teeth chatter, breath under a scarf'),
        (52,'second short breath'),(76,'wind rises'),(86,'loose wooden shutter strikes post'),
        (93,'powder snow falls'),(112,'slow breath'),(134,'boots go stiff on ice')],
        dye='night',wear=1.12,edge_flare=.46)


def _support(wood,frost):
    # Seat made from the lid of a box, raised just above the snow. The
    # underside is where the bank is darkest. At the hand-crank projection
    # size it matters that seat and both boots visibly press into the floor.
    wet=layered("Ice-dark battens",(.011,.006,.004),(.091,.047,.026),7,.026,.411)
    canvas=layered("Oilskin",(.023,.024,.022),(.146,.12,.091),6,.016,.581)
    tin=L.mat("Tin corners",(.074,.061,.031),rough=.457,metal=.761)
    for x in (-.699,-.307):
        box("Bearer",(.097,.793,.061),(x,1.301,.031),wet,edge=.007)
    for j in range(6):
        y=.964+j*.131
        box("Timber lid",(.557,.126,.047),(-.507,y,.081),wood if j%3 else wet,edge=.005)
        prop(L.cyl("Nail",.008,.004,(-.282,y,.106),tin,12))
    # A raised rail along the visible edge, dark iron bands, melt.
    box("Transom",(.571,.027,.131),(-.503,.891,.067),wet,edge=.006)
    for x in (-.738,-.29):
        box("Strap",(.032,.057,.138),(x,.921,.074),tin,edge=.004)
        box("Return",(.032,.052,.006),(x,.933,.145),tin,edge=.001)
    for j in range(10):
        y=.847-.031*sin(j*.63)
        p=(-.747+j*.047,y,.018)
        L.ball("Slush",.087,p,frost,2,(1.071,1.724,.412+.167*sin(1.537*j)))
    for j in range(11):
        y=1.028+.073*j
        L.ball("Slush",.065,(-.241,y,.007),frost,2,(.894,1.841,.564+.311*sin(j)))
    # Exposed crease of a black waterproof sheet damped into the box.
    rings("Oilskin edge",[(.174,.224,.056),(.201,.262,.094),(.179,.253,.133),
          (.161,.182,.137),(.014,.016,.131)],canvas,pivot("Seat",(-.467,1.311,.0)),64,
          lambda q,t,i:(q[0]+.008*cos(t*9),q[1]+.006*sin(t*16),q[2]+.006*sin(t*14)))
    # Soft occlusion on the snow and boards, preserving the gaps in the grain.
    shade=L.mat("Under the boot",(.004,.003,.002),rough=.963,alpha=.694)
    tree=shade.node_tree
    out=tree.nodes.get("Principled BSDF")
    uv=tree.nodes.new('ShaderNodeTexCoord').outputs["Generated"]
    uv2=tree.nodes.new("ShaderNodeVectorMath")
    uv2.operation='MULTIPLY'
    uv2.inputs[1].default_value=(1.,1.,.0)
    tree.links.new(uv,uv2.inputs[0])
    r=tree.nodes.new("ShaderNodeVectorMath")
    r.operation='DISTANCE'
    r.inputs[1].default_value=(.5,.5,.0)
    tree.links.new(uv2.outputs[0],r.inputs[0])
    alpha=tree.nodes.new("ShaderNodeMapRange")
    alpha.inputs[1].default_value=.179
    alpha.inputs[2].default_value=.506
    alpha.inputs[3].default_value=.743
    alpha.inputs[4].default_value=0.
    tree.links.new(r.outputs['Value'],alpha.inputs[0])
    tree.links.new(alpha.outputs[0],out.inputs["Alpha"])
    for j,(x,y,z,w,d,theta) in enumerate(((.221,1.306,.0513,.327,.206,17),
                   (.138,1.32,.0511,.284,.197,-16),(-.153,1.402,.0514,.451,.387,11),
                   (-.214,1.277,.0516,.376,.506,-9))):
        o=box("Soft contact",(w,d,.001),(x,y,z),shade,rot=(0.,0.,theta),edge=0.)
        o.visible_shadow=False


def _cold(s,scene,actors,n):
    a=actors['patient']
    kit.dress(a,False,True,brace=True)
    palm(a,'Right',[(1,.667,(.022,.968,-.473),(-.893,.152,.341)),
        (18,.926,(.164,.891,-.516),(-.907,.26,.317)),
        (38,1.,(.042,.963,-.322),(-.913,.077,.241)),
        (84,.986,(.031,.939,-.457),(-.951,.141,.217)),
        (99,.815,(.221,.922,-.177),(-.826,.361,.47)),
        (120,.956,(.143,.951,-.353),(-.931,.199,.228)),
        (150,.99,(.021,.944,-.35),(-.923,.16,.138))])
    palm(a,'Left',[(1,.73,(.13,-.931,-.34),(.671,.007,.716)),
        (43,.92,(.03,-.983,.017),(.708,.062,.722)),
        (86,.92,(.06,-.979,.043),(.717,.079,.768)),
        (112,.516,(.2,-.866,-.531),(.665,.083,.82)),
        (149,.942,(.014,-.96,-.089),(.631,.173,.716))])
    half,end,h=trench(s,n,66,boards=False)
    wood=S.M_timber()
    frost=layered("Snowdrift",(.391,.512,.652),(.918,.951,.966),5,.016,.97)
    glacier=L.mat("Frozen clear",(.368,.447,.59),rough=.22,spec=.39)
    rng=random.Random(72)
    def ridge(x0,x1,y,z,h):
        def point(u,v):
            return ((1-u)*x0+u*x1,y+v*h*.67,
                z+h*(.66+.24*sin(17*u)+.1*sin(27*u))*cos(v*pi*.5)+rng.random()*.009-.011)
        skin("Powder",[[point(i/64,j/7) for j in range(-7,8)] for i in range(65)],frost)
    for ob in scene.objects:
        if ob.name.startswith('puddle'):
            ob.hide_render=True
    # Floor and the ledges where snow collects out of the direct draught.
    for j in range(52):
        y=.16+.064*j
        m=.1+.03*sin(j*.27)
        L.ball("Snow bank",m,(-.807,y,.042),frost,2,(1.5,2,.51))
    for j in range(14):
        y=1.046+.033*j
        L.ball('Windward bank',.094+rng.random()*.031,(-.637+.013*cos(j),y,.022),frost,2,(1.737,1.48,1.14))
    for j in range(9):
        y=1.176+.045*j
        L.ball("Crushed ice",.092,(-.536,y,.006),frost,3,(1.47,1.21,.629))
    _support(wood,frost)
    for k,z in enumerate((.287,.798,1.218)):
        box("Pale beam",(.108,2.71,.057),(-.813,1.574,z),wood)
        for j in range(20):
            y=.34+j*.128
            m=.057+.006*sin(4*y)
            L.ball("Powder edge",m,(-.799,y,z+.035),frost,2,(1.,1.69,.374))
            if (j%3==0 or j==14) and (k!=1 or j!=9):
                rod("Frozen drip",(-.755,y,z+.014),(-.755,y,z-rng.uniform(.044,.168)),.009,glacier,.0006)
    # A tilt board strikes its stop. Shed snow lands on the other side of the bay.
    fender=pivot("Loose hatch",(-.696,2.247,.269),-12)
    for j in range(4):
        box("Loading door",(.123,.053,1.03),(.122*j,0,.503),wood,fender)
    for z in (.31,.855):
        box("Iron stay",(.526,.026,.081),(.177,-.034,z),L.mat("Stay",(.081,.064,.036)),fender)
    for f in range(1,n+1,2):
        key(fender,f,angles=(0,0,value([(1,-8),(31,-4),(58,-11),(81,-29),(86,-2),(88,-8),(113,-6)],f)
            +1.754*sin(f*.197)+3*damp(f,86,15,21)))
    # A crust on one shoulder and the brow of the ledge. Loose grains dislodge at the knock.
    shoulder=bind(a,"RightArm","Snow on shoulder",(-.168,.023,1.378))
    for j in range(31):
        point=(rng.uniform(-.053,.049),rng.uniform(-.047,.041),rng.uniform(-.008,.001))
        prop(L.ball("Sleet",rng.uniform(.003,.021),point,frost,2,(1,.9,.202)),shoulder)
    box("Low traverse",(1.89,.081,.442),(-.003,.353,.221),wood)
    ridge(-.893,.936,.353,.482,.085)
    for j in range(33):
        q=V((rng.uniform(-.62,-.29),2.231,1.292))
        ice=L.ball("Broken crust",rng.uniform(.006,.022),q,frost,1)
        t=86+rng.randrange(7)
        d=V((rng.uniform(.036,.8),rng.uniform(-.49,-.08),rng.uniform(-.59,.1)))
        for i in range(10):
            dt=i/18
            key(ice,t+round(dt*30),q+d*dt+V((0,0,-4.9*dt*dt)),
                angles=(86*i,71*i,j*13),scale=1 if i<9 else .0001)
    steam=(.88,.89,.94)
    poses=T.mouth_points(a['bp'])
    for j,at in enumerate((16,52,112)):
        for k in range(2):
            f=at+5*k
            pos,d,u=poses[f-1]
            smoke("Winter breath",steam,pos+.04*d,(.157,.11,.1),39,d*.23+V((.218,.204,.051)),f,27,j+k*.74)
    smoke("Dislodged powder",steam,(-.48,2.207,1.316),(.42,.41,.584),19,
          (.43,.283,-.54),87,27,1.7)
    panel((-.14,1.973,1.566),(-.42,1.27,.63),67,.543,(.768,.862,1.))
    panel((.161,.71,1.361),(-.58,1.17,.612),13,.714,(.871,.933,1.),False)
    def watch(f):
        c=value([(1,(.294,-.487,1.401)),(51,(.473,-.112,.995)),(79,(.611,.168,.946)),
                 (109,(.639,.429,.941)),(150,(.632,.526,.897))],f)
        h=a['bp']['Head'][f-1]
        aim=value([(1,(-.166,1.26,.448)),(47,(-.307,1.24,.521)),(81,(-.405,1.322,.557)),
             (93,(-.345,1.401,.657)),(128,(-.477,1.26,.637)),(150,(-.494,1.231,.567))],f)
        return c,aim,44,-1.38+2.64*damp(f,86,14,9),focus((.049,.372,.49),h,value([(1,.19),(24,1)],f))
    operate(scene,n,watch,4.16,.51)


def shower(n,salt,bounds=(-.93,.93,.073,5.79),wind=-.162,count=410):
    """Falling streaks on the far side of the cover. A 1/48-second exposure.
    Distance and diameter vary, the paths are three dimensional, no screen lines.
    """
    rng=random.Random(299+salt)
    x0,x1,y0,y1=bounds
    wet=L.mat("Beads on air",(.56,.608,.661),rough=.21,alpha=.37,
               emit=(.331,.363,.432),emit_strength=.39)
    for i in range(count):
        h=rng.uniform(2.6,3.97)
        v=rng.uniform(.149,.268)
        length=rng.uniform(.055,.132)
        dz=h/v
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
        d=rng.uniform(-.16,.12)
        f=rng.uniform(-dz,n)
        p=V((x,y,h))
        end=V((x+wind,y+d,.04))
        ob=rod("Slanting rain",p,p+(end-p).normalized()*length,rng.uniform(.00057,.00113),wet)
        key(ob,f-1,p,scale=.001)
        key(ob,f,p,scale=1.)
        key(ob,f+dz,end,scale=1.)
        key(ob,f+dz+1,end,scale=.001)
        if ob.animation_data:
            for curve in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for k in curve.keyframe_points:
                    k.interpolation='LINEAR'

def _prepare_linen(s):
    s.update(light_scale=.874,ambient_scale=.318)
    s['set_opts'].update(seed=188,sign=None,half=.973,depth=1.979,sky_light=69,sun=.72,
             no_clutter=True,shells=0,rain=False,firestep=False)
    s['fx'].pop('nosebleed')
    actor(s,11,"fear",[(1,.07),(14,.33),(35,.43),(51,.81),(78,.41),(99,.67),(122,.893),(145,.75)],
          [(1,-.76,.27),(13,-.1,.23),(26,-.22,-.61),(49,.73,.24),(65,-.04,-.15),(87,-.119,-.81),
           (119,.1,-.78),(137,-.86,.45)],[12,29,51,86,121],hat=True,hair=False,
          gripL=[(1,.15),(18,.46),(34,.22),(65,.74),(113,.54),(141,.19)],
          gripR=[(1,.63),(19,.56),(33,.83),(59,.76),(75,.58),(91,.31),(115,.54),(143,.35)])
    bend(s,pose("Head","x",(1,-10),(14,-12),(34,0),(53,-7),(68,3),(94,14),(115,7),(136,-7),(148,-8)),
         pose("Head","y",(1,-21),(19,-4),(42,10),(65,3),(87,-8),(113,-11),(129,-19),(141,-35)),
         pose("Spine","x",(1,3),(16,1),(27,4),(64,2),(94,7),(138,-1)))
    s["reach"]=[dict(bone="RightForeArm",keys=[
        [1,[-.248,.415,.928],.36],[18,[-.141,.408,1.237],.79],
        [28,[-.014,.411,1.422],1.],[39,[-.015,.423,1.454],.96],[53,[.052,.456,1.443],.98],
        [65,[.014,.407,1.434],1.],[74,[.004,.432,1.413],1.],[87,[-.016,.327,1.298],1.],
        [113,[-.063,.304,1.287],.97],[132,[-.061,.336,1.308],.98],[150,[-.091,.334,1.18],.98]])]
    directions(s,'A photographer under wet netting turns a field lens on a scrap of linen. At first the man thinks it is rain.',
        [(1,'rain pattering on hemp'),(12,'drop runs off the net'),(17,'buckle flutters'),(31,'linen presses to face'),
         (48,'brush of starched sleeve'),(73,'wet cloth pulls away'),(81,'join in the strip'),
         (98,'cuff button against cloth'),(116,'single drip'),(123,'cut back to the held breath'),
         (136,'far boot scuffs wood')],dye='sepia',wear=1.,cuts=[81,123],splice_strength=.78)


def netting(x0,x1,y0,y1,z,sz=.143,fray=True):
    hemp=layered("Tarred hemp",(.029,.025,.016),(.164,.124,.077),8,.015,.93)
    scrap=L.mat("Tied hessian",(.14,.131,.083),rough=.9)
    rng=random.Random(5)
    def gap(u,v):
        return (x0+u*(x1-x0),y0+v*(y1-y0),
            z-.226*sin(pi*u)*sin(pi*v*.86)-.14*cos(pi*v)+.097*u-.041*sin(4*u)*sin(7*v))
    a,b=round((x1-x0)/sz),round((y1-y0)/sz)
    for i in range(a+1):
        rope("Long mesh",[gap(i/a,j/b) for j in range(b+1)],hemp,.0058)
    for j in range(b+1):
        rope("Long mesh",[gap(i/a,j/b) for i in range(a+1)],hemp,.0055)
    if not fray:
        return
    for i in range(a*b//5):
        p=V(gap(rng.random(),rng.random()))
        d=rng.uniform(.022,.113)
        cloth=skin("Disguise",[[p+V((.011*cos(k),q*.057,-d*k/6+.014*sin(k*.62))) for q in (-1,1)] for k in range(7)],scrap)
        cloth.modifiers.new("Welt","SOLIDIFY").thickness=.002


def handkerchief(a,n):
    # A bundled handkerchief folded over the tips. Geometry and stain share
    # a UV-like parameterization so the patch never skates over the fabric.
    cotton=layered("Hankie",(.389,.337,.247),(.817,.772,.661),5,.008,.923,0,.17)
    edge=L.mat("Basted hem",(.244,.226,.164),rough=.93)
    mark=layered("Wicking",(.073,.005,.002),(.271,.041,.018),6,.02,.57)
    wet=L.mat("Dark stain",(.081,.011,.007),rough=.28)
    root=pivot("Linen at hand",(0,0,0))
    cloth=prop(pivot("Corner",(0,0,0)),root)
    def form(u,v):
        x=.091*u*(1-.418*v)+.023*sin(4*v)*v
        z=.035-.172*v+.034*u**2*v+.014*sin(4*u+4*v)*v+.009*cos(u*9.7)*max(0,1-v*4)
        y=.001+.019*sin(11*u+v*4.77)*v+.008*sin(u*17+2.1*v)-.027*v+.036*(1.-v)**5
        return V((x,y,z))
    mesh=skin("Corner",[[form(i/28-1,j/23) for i in range(57)] for j in range(24)],cotton,cloth)
    mesh.modifiers.new("Fold edge","SOLIDIFY").thickness=.002
    prop(rope("Stitch",[form(i/28-1,.978)-V((0,.0025,0)) for i in range(57)],edge,.0011),cloth)
    skin('Folded edge',[[form(j/28-1,0)+V((0,.005*i,.011*sin(.61*i)-.003*i))
            for j in range(57)] for i in range(8)],cotton,cloth)
    for i,(u0,v0,su,sv,f) in enumerate([(-.16,.168,.287,.129,37),(.14,.162,.186,.087,57),
           (-.207,.245,.147,.178,72),(-.094,.474,.084,.088,96),(.036,.39,.042,.041,114)]):
        # Geodesic disks follow the folds in the hanging corner.
        def patch(r,t):
            w=1+.13*sin(7*t+1)+.159*sin(4*t)
            return form(u0+r*su*w*cos(t),v0+r*sv*w*sin(t))-V((0,.0037+i*.00032,0))
        stain=skin("Mark",[[patch(r/7,tau*t/49) for t in range(49)] for r in range(8)],
            mark if i%2==0 else wet,cloth,True)
        stain.shape_key_add(name="Bled through")
        dot=stain.shape_key_add(name="Dry")
        for q in dot.data:
            q.co=patch(.0,.0)
        for t,k in ((f,1.),(f+7,.41),(f+14,0.)):
            dot.value=k
            dot.keyframe_insert('value',frame=t)
    for f in range(1,n+1):
        wrist=a['bp']['RightHand'][f-1]
        fold=value([(1,(.055,-.023,-.068)),(19,(.079,-.028,.049)),(32,(.053,.051,.078)),
             (59,(.048,.057,.073)),(78,(.071,.038,.063)),(104,(.079,.036,.057)),(150,(.071,.039,.049))],f)
        key(root,f,wrist+V(fold),(value([(1,4),(27,-3),(52,4),(69,-5),(104,14),(131,3)],f),
            6.78*sin(f*.137),value([(1,3),(32,15),(53,36),(71,-6),(94,-28),(117,-7),(136,15)],f)))
        key(cloth,f,angles=(5.7*sin(4.4+f*.229)+7*damp(f,72,29,13),4.1*sin(f*.232),.7*sin(f*.227)))
    # A point drops from the lower fold during the insert.
    bpy.context.scene.frame_set(116)
    p=cloth.matrix_world@form(-.17,.982)
    drop=L.ball("Last drop",.00389,p,wet,2)
    for f in range(112,133):
        dt=max(0,f-116)/30
        key(drop,f,p+V((.029*dt,.011*dt,-4.905*dt*dt)),scale=(.946,.946,1.8) if f>=115 else .001)


def _linen(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,'steel',True,False,-3)
    half,end,h=trench(s,n,188)
    netting(-1.04,1.04,-.771,2.91,2.271,.157)
    shower(n,18,(-1.,1.,.119,3.683))
    for x in (-.906,.917):
        box("Cant",(.077,.085,2.591),(x,2.893,1.29),S.M_timber())
    for y in (.007,1.181,2.77):
        rope("Sag",[(-.951+j*.096,y,2.281-.192*sin(j*pi/20)) for j in range(21)],S.M_timber(),.014)
    handkerchief(a,n)
    panel((.73,.18,1.845),(.01,.45,1.46),16,.495,(.872,.899,.961))
    panel((-.62,1.57,1.936),(0,.68,1.421),74,.34,(1,.821,.617))
    panel((-.279,-.314,1.126),(-.054,.433,1.393),6,.713,(.796,.854,.931),False)
    scene.view_settings.exposure=-.386
    def find(f):
        hand=a['bp']['RightHand'][f-1]+V((.04,-.043,.039))
        eyes=a['bp']['Head'][f-1]+V((0,-.094,.096))
        if f<81:
            return (-.471,-1.416,1.231),(.036,.528,value([(1,1.294),(36,1.397),(66,1.406),(80,1.363)],f)),43,-1.58,focus(eyes,hand,value([(1,.07),(65,.08),(79,1.)],f))
        if f<123:
            return (-.378,-.481,1.381),(-.003,.316,1.287),67,2.416,hand
        return (-.397,-.614,1.435),(.024,.474,1.473),44,-.164,eyes
    operate(scene,n,find,4.86,.43)

def dirtfall(f0,at,drift=(.7,0.,.13),salt=314):
    """A disturbance in the backfield. Earth and straw fall through rising dust."""
    rng=random.Random(salt)
    x,y,z=at
    mud=layered("Thrown earth",(.028,.019,.01),(.174,.109,.051),4,.047,.91)
    debris=random.Random(salt+321)
    straw=layered("Fragments",(.072,.064,.039),(.341,.211,.123),6,.023,.811)
    for i in range(116):
        p=V((x+rng.uniform(-.39,.36),y+rng.uniform(-.373,.44),z+rng.uniform(-.108,.055)))
        q=V((rng.uniform(-1.33,1.47),rng.uniform(-1.,1.),rng.uniform(2.8,6.71)))
        shape=(1,rng.uniform(.194,.684),rng.uniform(.198,1.561))
        fragment=i%9==1
        if fragment:
            shape=(1.,.217,4.76)
        radius=rng.uniform(.0031,.031) if i<47 else rng.uniform(.003,.013)
        ob=L.ball("Straw" if fragment else "Clod",radius,p,straw if fragment else mud,1 if fragment else 2)
        # A shifting mix of jagged chips. A few long shards tumble
        # end over end above the parapet, sand stays in the plume.
        for v in ob.data.vertices:
            v.co*=debris.uniform(.43,1.43)
            if v.co.z<0:
                v.co.y*=.371
                v.co.x*=.719
        ob.data.polygons.foreach_set("use_smooth",[False]*len(ob.data.polygons))
        start=f0+rng.randrange(7)
        for j in range(19):
            dt=(j-1)/12
            xyz=p+q*dt+V((.3*dt*dt,.22*dt,-4.9*dt*dt))
            key(ob,start+round(dt*30),xyz,(j*51,j*14,i*64+j*32),
                scale=shape if 0<=dt and xyz.z>z-.16 else .001)
    for j in range(6):
        rise=V(drift)+V((.137*j,0.,3.46-.419*j))
        smoke("Burst",(.249,.217,.176),(x+rng.uniform(-.5,.5),y,z),(.788+.169*j,.944,1.675),
              64.+5*j,rise,f0+j*3,87,.53*j)
    smoke("Lift",(.521,.417,.253),(x,y,z-.14),(2.169,2.69,1.722),
           8.,(1.69,.36,2.032),f0+2,92,3.)
    dust(f0+14,(x+.24,y-.36,z+.6),(.731,-.447,-.48),48,1,.29,43,14)


def _prepare_burst(s):
    s.update(light_scale=.91,ambient_scale=.361,yaw=-26)
    s['set_opts'].update(seed=98,half=1.257,depth=1.312,sky_light=79,sun=.42,
        rain=False,sign=None,shells=0,firestep=False,length=6.593,no_clutter=True,
        mist=dict(h=1.41,d=.023,c=(.634,.596,.512)))
    s['fx']['event_gap']=188
    s['fx']['droplets'].update(count=41,mist=8,r=.0048,speed=2.318)
    actor(s,16,"gasp",[(1,.28),(13,.68),(18,1.),(33,.55),(51,.34),(84,.19),(96,.88),(131,.47)],
          [(1,.61,.02),(18,-.25,-.77),(42,-.06,-.53),(74,-.29,-.31),
           (86,-.88,.34),(95,-.67,.46),(121,-.85,.29)],
          [6,18,40,88,112],hat=False,cut="short04",gripL=[(1,.04),(25,.57),(55,.13),(92,.78),(134,.63)],
          gripR=[(1,.23),(20,.55),(53,.19),(76,.06),(95,.85)])
    bend(s,pose("Head","y",(1,14),(14,8),(37,13),(61,-9),(83,7),(92,-29),(119,-51),(135,-56)),
          pose("Head","x",(1,2),(14,1),(21,-16),(33,-22),(52,-26),(73,-21),(84,-24),(93,-7),(118,-35),(135,-38)),
          pose("Spine","y",(1,9),(14,6),(22,-5),(45,4),(84,8),(98,-12),(123,-33),(135,-34)),
          pose("Spine02","x",(1,9),(14,3),(19,9),(36,7),(71,1),(85,2),(93,16),(124,8),(134,5)),
          pose("LeftArm","z",(1,0),(84,1),(95,-17),(115,-9),(133,-2)))
    s['reach']=[dict(bone='RightForeArm',keys=[[1,[-.04,.754,1.12],0.],[14,[-.04,.744,1.21],0.],
          [24,[.062,.594,1.315],.98],[32,[.075,.623,1.305],1.],[48,[.039,.626,1.318],1.],
          [67,[-.078,.606,1.253],.94],[74,[-.154,.621,1.161],.68],[85,[-.076,.692,1.104],0.]])]
    directions(s,"A sapper ducks into a sleeve. The second time, it is everyone behind the camera ducking at a rumble from the far side.",
        [(1,'rain striking wire'),(13,'sharp intake of breath'),(17,'sudden sneeze, muffled'),
         (32,'coat up against mouth'),(66,'sniff, sleeve lowers'),(83,'distant dry thud to left'),
         (89,'observer dips and misses a half turn'),(103,'dirt on canvas'),(125,'far low rumble rolls away')],
         dye='sepia',wear=1.17,grab=89)


def hazy_sky(tint=(.661,.649,.612),scale=2.31,power=.179):
    # At low angle the ceiling card intersects the original horizon. Put
    # the overcast plane beyond the tallest view and light the village well back.
    sky=bpy.data.objects.get("sky")
    top=bpy.data.objects.get("sky_top")
    if sky:
        sky.scale.x*=1.56
        sky.scale.y*=scale
    if top:
        top.hide_render=True
    S.mist((-7.73,8.12,7.71,14.46,.37,8.64),power,tint)
    panel((.41,8.03,4.332),(.116,11.,2.31),238.,4.,tint,False,2.8)

def _burst(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,True,True,brace=True)
    half,end,h=trench(s,n,98)
    hazy_sky()
    shower(n,291,(-1.24,1.18,.124,4.71),-.471,452)
    dirtfall(81,(-1.628,3.23,1.49),(.674,.216,.34))
    # Pulley rope over the haul points. The upper line twitches before the
    # impact registers. A torn marking flutters in the disturbed air.
    timber=S.M_timber()
    wax=L.mat("Wet haul rope",(.043,.034,.021),rough=.59)
    red=layered("Barricade pennant",(.081,.028,.024),(.572,.235,.122),4,.02)
    for x in (-1.01,.999):
        box("Trestle",(.076,.09,2.524),(x,2.022,1.281),timber,rot=(0,3.5*x,0))
    for i in range(2):
        rope("Haul line",[(-1.07+.107*j,2.022,2.531-.244*sin(j*pi/20)-.083*i)
             for j in range(21)],wax,.012)
    root=pivot("Pennant",(-.697,2.022,2.319))
    pennant=skin("Range rag",[[((q-.5)*.143*(1-i/18),.033*sin(.71*i)+.012*q,-.318*i/18)
        for q in (0,1)] for i in range(19)],red,root)
    for f in range(1,n+1,2):
        key(root,f,angles=(18+23*sin(.282*f)+54*damp(f,88,24,17),7*sin(.298*f)+42*damp(f,87,28,16),8*sin(f*.33)))
    panel((-.824,.508,1.97),(.147,.624,1.351),46,.921,(1,.856,.729),False)
    panel((.473,1.918,1.923),(.133,.674,1.374),88,.447,(.86,.899,1))
    panel((-2.741,4.68,4.372),(-1.63,2.877,2.236),274,1.691,(1.,.837,.67))
    scene.view_settings.exposure=-.414
    def dispatch(f):
        c=value([(1,(-.147,-1.041,1.302)),(19,(-.194,-1.09,1.23)),(61,(-.157,-1.004,1.239)),
            (87,(.012,-1.022,1.216)),(97,(.198,-1.217,1.167)),(126,(.341,-1.302,1.035))],f)
        react=damp(f,88,12,9)
        h=a['bp']['Head'][f-1]
        aim=V(value([(1,(.194,.91,1.453)),(27,(.18,.874,1.283)),(68,(.175,.84,1.292)),
              (86,(.045,.958,1.467)),(106,(-.273,1.451,1.776)),(132,(-.294,1.483,1.739))],f))
        shift=value([(1,0.),(87,0.),(116,.66),(135,.37)],f)
        return c,aim+V((0,0,-.157*react)),34,-1.76-4.09*react,focus(h,(-1.352,2.12,2.611),shift)
    operate(scene,n,dispatch,4.734,.73)

ROLL={'sy_sneezing':(_prepare_burst,_burst),'ab_cold':(_prepare_cold,_cold),'sy_haemophilia':(_prepare_linen,_linen)}
