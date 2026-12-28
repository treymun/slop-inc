"""A handline. One man borrows the whole weight of the trench wall."""
from period8_tools import *
from period8_traverse import trench,slit,conduit,S
from period8_weather import shower,smoke
import period8_tunic as kit


def _prepare(s):
    s.update(light_scale=.897,ambient_scale=.281,sway=.008,collar_bone="Spine")
    s["set_opts"].update(seed=204,half=1.097,depth=1.52,no_clutter=True,
        iron=False,rain=False,firestep=False,sign=None,shells=0,
        sky_light=61,sun=.613,mist=dict(h=1.02,d=.064,c=(.558,.615,.602)))
    actor(s,10,"weak",[(1,.24),(14,.441),(22,.634),(37,.43),(45,.273),
          (52,.31),(68,.761),(81,.953),(96,.77),(108,.412),(122,.764),(148,.502)],
          [(1,.731,.126),(21,.581,-.671),(37,.816,-.652),(49,.42,-.54),
           (67,.17,-.437),(85,.09,-.317),(107,-.311,.718),(131,-.718,.019),(143,.551,-.633)],
          [8,21,48,71,101,116,129],hat=True,hair=False,
          lids=[(1,.121),(17,.293),(39,.038),(52,.091),(81,.803),(97,.721),(106,.01),(126,.711),(149,.47)],
          gripL=[(1,.55),(16,.41),(29,.176),(36,.047),(42,.416),(48,.847),
             (57,.814),(81,.956),(106,.716),(133,.908),(150,.723)],
          gripR=[(1,.213),(23,.12),(37,.187),(43,.413),(51,.349),(63,.168),(88,.307),(102,.38),(128,.601),(150,.632)])
    bend(s,pose("Head","x",(1,-19),(11,-12),(24,-14),(41,-18),(52,-19),(76,-15),
             (83,-24),(102,-31),(114,-31),(122,-29),(146,-16)),
         pose("Head","y",(1,29),(21,14),(33,25),(46,21),(69,9),(88,-11),(111,-17),
             (127,-24),(146,9)),
         pose("Spine01","x",(1,-4),(34,-5),(54,-6),(72,1),(92,8),(114,1),(131,3),(146,6)),
         pose("Spine","y",(1,4),(51,6),(92,9),(115,3),(145,-2)))
    s['reach']=[dict(bone="LeftForeArm",keys=[
        [1,[.181,.54,1.067],1.],[17,[.193,.563,1.116],1.],
        [28,[.257,.589,1.243],1.],[35,[.277,.562,1.276],1.],
        [41,[.298,.501,1.214],1.],[46,[.293,.48,1.195],1.],
        [56,[.294,.472,1.167],1.],[67,[.297,.487,1.196],1.],
        [79,[.301,.493,1.108],1.],[91,[.311,.467,1.028],1.],
        [99,[.313,.482,1.062],1.],[115,[.321,.438,1.098],1.],
        [123,[.321,.423,1.089],1.],[134,[.311,.437,1.031],1.],
        [142,[.326,.474,1.082],1.],[150,[.321,.48,1.071],1.]]),
        dict(bone="RightForeArm",keys=[
        [1,dict(bone="Spine02",off=[-.128,-.181,-.047]),.924],
        [24,dict(bone="Spine02",off=[-.106,-.194,.126]),.978],
        [36,dict(mouth=True,off=[.11,.026,.029]),.994],
        [52,dict(mouth=True,off=[.108,.017,.011]),.993],
        [66,dict(mouth=True,off=[.131,.043,-.017]),.987],
        [84,dict(bone="Spine02",off=[-.137,-.233,-.008]),.946],
        [98,dict(bone="Spine02",off=[-.151,-.215,-.08]),.923],
        [124,dict(bone="Spine02",off=[-.136,-.231,-.049]),.962],
        [150,dict(bone="Spine02",off=[-.127,-.232,-.081]),.977]])]
    directions(s,"The camera travels alongside a wet guide rope. As the man's weight comes on, the operator loses his footing too.",
        [(1,"cold rain on a tin feed box, slack cord humming against an eyelet"),
         (16,"low swallow"),(31,"a sleeve rides up"),(39,"muffled intake"),
         (44,"left hand shuts round wet rope"),(54,"tension makes the heaving line creak"),
         (67,"a breath forced through fingers"),(81,"second heave"),
         (90,"timber takes the weight, knot skips against the eyelet"),
         (96,"operator shuffles back on wet boards"),(111,"outside: a call in the wind"),
         (129,"cloth scrunches as the line takes the weight once more"),(142,"water drips from his sleeve")],
        dye="gas",wear=1.027,edge_flare=.627,grab=92)


def _line(a,n):
    fibre=layered("Twist",(.101,.053,.027),(.49,.337,.19),7,.022,.833,0,.161)
    tar=layered("Chafed strand",(.074,.042,.022),(.361,.27,.139),5,.026,.716)
    ring=layered("Fairlead",(.017,.023,.026),(.142,.119,.076),5,.01,.413,.723)
    timber=S.M_timber()
    start=V((-.784,.426,1.233))
    stop=V((.807,.392,1.161))
    for sign,q in ((-1,start),(1,stop)):
        p=q+V((sign*.077,0,0))
        box("Head post",(.111,.117,1.676),(p.x,p.y,.838),timber,rot=(0,0,1.936*sign),edge=.008)
        box("Fastener",(.137,.127,.137),p,ring,edge=.006)
        for h in (-.05,.055):
            prop(L.cyl("Fastener nail",.012,.021,(p.x,p.y-.078,p.z+h),ring,12,(90,0,0)))
        rope("Ring",[q+V((.041*cos(t),.004,.041*sin(t))) for t in (tau*i/28 for i in range(29))],ring,.008)
        for j in range(4):
            rope("Lashing",[q+V((-.024*j*sign+.011*cos(t)-.006*sign,.023*cos(t),.023*sin(t)))
                 for t in (tau*i/18 for i in range(19))],tar if j%2 else fibre,.006)
        rope("Standing end",[q+V((.054*sign-.036*sign*sin(t*3),.037*cos(t*2),-.231*t))
             for t in (u/18 for u in range(19))],fibre,.009)
    palm(a,"Left",[(1,.82,(-.95,-.03,-.144),(-.21,.03,.966)),
        (21,.93,(-.381,-.827,.103),(-.713,.023,.519)),
        (31,.941,(-.138,-.941,-.152),(-.932,.083,.01)),
        (40,1.,(0.,-.871,-.491),(-1.,0.,0.)),
        (144,1.,(0.,-.871,-.491),(-1.,0.,0.)),(n,1.,(0.,-.871,-.491),(-1.,0.,0.))])
    palm(a,"Right",[(1,.91,(.923,.174,.02),(-.01,-.076,.892)),
        (21,.966,(.691,.317,.443),(-.451,.086,.83)),
        (39,.986,(.927,.003,.213),(-.21,.184,.931)),
        (63,.966,(.841,.035,.063),(-.15,.091,.958)),
        (82,.944,(.82,.106,-.102),(.074,.07,.967)),
        (102,.936,(.908,.023,-.201),(.253,.03,.918)),
        (141,.993,(.93,.071,-.157),(.243,.01,.976)),
        (150,.904,(.937,.113,-.132),(.121,-.013,.962))])
    def centres(f):
        centre=a["bp"]["LeftHand"][f-1]+V((0.,-.06165,-.08413))
        idle=V((.295,.415+.003*sin(.236*f),1.123+.006*sin(.169*f)))
        return idle.lerp(centre,value([(1,0.),(38,0.),(41,.28),(44,1.)],f))
    def along(f,x):
        c=centres(f)
        sign=1 if x>c.x else -1
        aim=stop if sign==1 else start
        q=abs(x-c.x)
        t=max(0.,(q-.043)/(abs(aim.x-c.x)-.043))
        p=c.lerp(aim,t)
        p.x=x
        p.y+=sin(t*pi)*(.013+.004*sin(7*t+f*.18)+.021*damp(f,89,13,12))
        p.z-=sin(t*pi)*(.023+.021*min(1.,max(0.,(c.z-1.066)/.069))-.019*damp(f,88,14,18))
        return p
    # Lay three actual spun strands along a continuously deforming line.
    # The short centre section does not rotate out of the clasp.
    def shape(f,j):
        rows=[]
        for i in range(121):
            x=start.x+(stop.x-start.x)*i/120
            c=along(f,x)
            rot=tau*(j/3.+x*8.61)
            p=c+V((0,.0084*cos(rot),.0084*sin(rot)))
            rows.append([p+V((0,.00793*cos(t),.00793*sin(t))) for t in (u*tau/7 for u in range(7))])
        return rows
    steps=list(range(1,n,3))+[n]
    for j in range(3):
        strand=skin("Hawser",shape(1,j),fibre if j else tar,loop=True)
        strand.shape_key_add(name="Slack")
        for i in range(1,len(steps)):
            f=steps[i]
            k=strand.shape_key_add(name="Take the weight",from_mix=False)
            k.data.foreach_set("co",[x for row in shape(f,j) for v in row for x in v])
            for t,r in ((steps[i-1],0.),(f,1.),(f+3,0.)):
                k.value=r
                k.keyframe_insert("value",frame=t)
    # A frayed red cloth tied at the far end gives scale to the first tug.
    dye=layered("Tie",(.068,.013,.011),(.331,.042,.023),8,.014,.79)
    root=pivot("Loose winding",(0,0,0))
    for j in range(4):
        rope("Binding",[(.011*j,.021*cos(t),.021*sin(t)) for t in (tau*i/24 for i in range(25))],dye,.007).parent=root
    skin("Thumb knot",[[(-.011+.036*u,-.018*sin(u*11),-.191*u),
            (.017+.041*u,.016*cos(u*14),-.18*u)] for u in (i/14 for i in range(15))],dye,root)
    for f in range(1,n+1,2):
        key(root,f,along(f,-.451),(12*sin(f*.089)+26*damp(f,89,12,19),8*sin(f*.271),2.))


def _direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,"steel",tilt=-7,webbing=True,watch=True,brace=True,collar=.56)
    for ob in scene.objects:
        if ob.name.startswith("Helmet balance"):
            ob.scale=(1.037,1.073,1.079)
        if ob.name=="sky":
            ob.scale.x*=2.71
            ob.scale.y*=3.17
        if ob.name=="sky_top":
            ob.hide_render=True
    smoke("Rain over the wire",(.419,.427,.397),(-1.512,5.238,2.038),
           (3.872,.638,1.572),1.613,(1.536,.062,.892),-36,233,1.6)
    smoke("Winter cloud",(.491,.484,.45),(-.278,7.079,3.218),
           (4.117,.951,1.326),1.228,(2.563,-.021,.893),-14,227,2.9)
    half,end,h=trench(s,n,204)
    shower(n,271,(-.981,.975,-.137,4.818),-.371,846)
    conduit(half,-.44,2.64,-1,1.576)
    slit(.682,1.744,1.87,25)
    _line(a,n)
    panel((-.245,.27,2.531),(-.03,.79,1.119),46,1.417,(.938,.969,1.))
    panel((-.712,1.966,1.988),(-.012,.664,1.437),89,1.123,(.849,.927,1.))
    panel((.709,-.539,1.183),(-.017,.665,1.527),24,1.431,(1.,.732,.507))
    scene.view_settings.exposure=-.382
    def witness(f):
        eye=value([(1,(-.649,-.427,.935)),(36,(-.332,-.587,1.008)),(64,(.012,-.674,1.164)),
            (85,(.314,-.781,1.142)),(97,(.417,-.827,.972)),(121,(.463,-.814,.979)),
            (150,(.541,-.763,1.163))],f)
        aim=value([(1,(-.135,.625,1.226)),(27,(.084,.694,1.281)),(51,(.151,.612,1.269)),
            (69,(.127,.617,1.314)),(89,(.153,.607,1.277)),(95,(.141,.628,1.043)),
            (108,(.087,.658,1.273)),(124,(.108,.547,1.297)),(150,(.083,.64,1.294))],f)
        head=a["bp"]["Head"][f-1]
        hand=a["bp"]["LeftHand"][f-1]
        at=focus(hand,head,value([(1,.021),(17,.77),(28,1.),(51,.03),(64,.157),
                 (78,.973),(92,.04),(99,.116),(113,.994),(150,.993)],f))
        return eye,aim,36,-1.83+4.19*damp(f,92,19,13),at
    operate(scene,n,witness,4.031,.917)


ROLL={"sy_nausea":(_prepare,_direct)}

