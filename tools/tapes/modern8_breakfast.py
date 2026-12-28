"""February to April. One family wandering back into the same kitchen."""
from modern8_house import *


def prepare(tid,s):
    night=tid=="sy_haem_shock"
    s.update(light_scale=.514,ambient_scale=.23 if not night else .094)
    s["set_opts"].update(light_e=18. if not night else 7.)
    s["fx"]={}
    if tid=="sy_nausea":
        slate(s,"vhs","Breakfast filmed from a high shelf. The operator carries the camera round the sink as she heaves and goes for the counter.",
            [(1,"water rumbling"),(24,"cloth on wool"),(36,"kettle lid ticks"),(48,"suppressed heave"),
             (72,"paper shuffles"),(101,"shorter second breath"),(126,"wool creases as she bends"),(145,"air through window")])
        s["scan8"].update(strain=32,pickup=.811,wear=.92)
        act(s,4,"pain",[(1,.16),(19,.51),(39,.72),(51,.94),(64,.47),(71,.66),(85,.39),
             (98,.54),(115,.82),(134,.68),(149,.49)],
             [(1,-.29,-.77),(17,.39,-.39),(36,-.62,-.19),(53,-.17,-.69),(69,.34,-.41),
              (93,.41,-.68),(113,-.59,-.54),(132,.31,-.79),(149,.24,-.41)],
             cut="ponytail01",outfit="pullover",dye=1,blink=[7,26,39,45,51,58,69,92,108,116,119,136],
             gripR=[(1,.13),(27,.51),(38,.39),(56,.43),(72,.38),(99,.41),(114,.49),(148,.36)],
             gripL=[(1,.41),(26,.23),(49,.57),(74,.29),(96,.14),(121,.52),(148,.38)])
        pose(s,"Head","x",[(1,-7),(29,4),(42,-5),(52,9),(69,-8),(86,-5),(101,4),(115,13),(142,2),(150,-8)])
        pose(s,"Head","z",[(1,22),(21,26),(43,24),(78,8),(95,19),(114,8),(127,17),(149,24)])
        def tuck(f,x,y,z):return [f,dict(bone="Spine02",off=[x,y,z]),1.]
        s["reach"]=[dict(bone="LeftForeArm",keys=[
             tuck(1,.127,-.193,-.058),tuck(24,.119,-.195,-.089),tuck(45,.114,-.184,-.083),
             tuck(61,.128,-.176,-.063),tuck(85,.117,-.184,-.094),tuck(112,.124,-.189,-.121),
             tuck(131,.136,-.183,-.102),tuck(149,.113,-.19,-.088)]),
            dict(bone="RightForeArm",keys=[
             tuck(1,-.118,-.19,-.014),tuck(14,-.108,-.201,.014),tuck(29,-.089,-.275,.077),
             tuck(42,-.037,-.262,.129),tuck(53,-.04,-.269,.154),tuck(61,-.054,-.244,.116),tuck(74,-.104,-.251,.078),
             tuck(85,-.094,-.209,-.006),tuck(95,-.101,-.201,.008),tuck(115,-.091,-.197,-.027),
             tuck(127,-.097,-.21,.003),tuck(150,-.124,-.204,.017)])]
        pose(s,"Spine01","x",[(1,-4),(35,-6),(46,-8),(54,-1),(72,-8),(111,2),(121,-3),(148,-6)])
        mark(s,[(1,(.92,1.737,1.31),(.636,1.464,1.111)),(14,(.86,1.62,1.33),(.539,1.413,1.211)),
              (29,(.76,1.117,1.334),(-.282,.669,1.267)),(53,(.572,.219,1.237),(-.293,.639,1.284)),
              (82,(.276,-.241,1.303),(-.317,.69,1.189)),(95,(.234,-.322,1.269),(-.344,.644,1.07)),
              (122,(.227,-.353,1.298),(-.307,.577,1.225)),(149,(.33,-.405,1.455),(-.349,.606,1.263))],
              [(1,32),(23,29),(45,39),(87,36),(112,47),(141,43)],.0035,1.161,428)
    elif tid=="sy_sweating":
        slate(s,"vhs","The refrigerator motor wakes up and she turns toward it. A thin line of moisture on her temple catches the kitchen window.",
            [(1,"hands grip cloth"),(24,"breath through teeth"),(48,"fridge clicks"),(53,"motor begins to turn"),
             (78,"deep inhale"),(102,"one light swallow"),(117,"damp sleeve"),(138,"motor rattles")])
        s["scan8"].update(strain=51,grab=109,pickup=.913,wear=1.16)
        act(s,4,"weak",[(1,.13),(29,.42),(46,.64),(61,.48),(83,.74),(97,.53),(109,.76),(126,.55),(149,.3)],
            [(1,-.41,-.62),(27,-.09,-.42),(47,-.34,.15),(53,.89,-.13),(71,.14,.32),(94,-.57,-.28),
             (119,-.61,-.63),(133,.38,-.2),(149,.91,-.14)],cut="ponytail01",outfit="zipper",dye=3,
             gripR=[(1,.13),(31,.52),(69,.28),(91,.45),(111,.16),(139,.32)],
             gripL=[(1,.22),(34,.16),(56,.11),(87,.27),(115,.16),(141,.36)],
             blink=[11,29,43,52,63,71,80,97,114,127,141])
        pose(s,"Head","x",[(1,-6),(23,3),(48,-11),(63,-8),(81,-4),(98,1),(116,6),(127,-4),(144,2)])
        pose(s,"Head","z",[(1,-11),(31,-14),(44,8),(57,13),(71,-6),(97,-12),(125,12),(146,17)])
        mark(s,[(1,(-.493,-1.265,1.375),(.533,.555,1.246)),(23,(-.372,-.912,1.442),(.612,.709,1.408)),
             (38,(-.164,-.667,1.487),(.539,.669,1.41)),(61,(.064,-.426,1.521),(.453,.579,1.469)),
             (87,(.211,-.258,1.569),(.396,.561,1.478)),(108,(.239,-.157,1.56),(.397,.539,1.439)),
             (125,(.271,-.182,1.514),(.408,.52,1.346)),(150,(.173,-.224,1.472),(.506,.591,1.429))],
             [(1,36),(18,36),(34,42),(55,59),(71,63),(98,72),(109,69),(127,52),(147,38)],.0027,.634,471)
    else:
        slate(s,"vhs","At supper she loses a spoon. It hits the floor first. By the time the camera clears the chair the handle is still spinning.",
            [(1,"late radio leaked through wall"),(26,"a shallow breath"),(48,"hand tenses"),
             (66,"handle scrapes nail"),(78,"first clang"),(84,"spoon strikes again"),(90,"soft metal scrape"),
             (92,"hips hit lino"),(98,"dull shoulder strike"),(108,"chair creak"),(121,"last revolution"),
             (152,"fridge still running")])
        s["scan8"].update(grab=97,strain=92,pickup=1.009,wear=1.08)
        act(s,4,"dread",[(1,.13),(19,.31),(32,.58),(44,.29),(64,.81),(73,.77),(92,.94),(101,.63),
              (119,.37),(144,.1),(165,.14)],
             [(1,.036,-.86),(24,-.43,-.31),(39,-.12,.17),(52,.68,.38),(66,.13,.41),(83,-.461,.53),
              (94,.51,-.12),(99,.289,.23),(132,.31,.079),(170,.33,.12)],
             cut="ponytail01",outfit="pullover",dye=4,footfall="body",blink=[5,26,41,53,71,91,94,101,104],
             gripR=[(1,.841),(26,.79),(52,.87),(61,.8),(67,.16),(73,.18),(84,.54),(99,.19),(128,.31)],
             gripL=[(1,.23),(41,.41),(58,.12),(72,.37),(83,.19),(96,.14),(114,.36)])
        pose(s,"Head","z",[(1,-11),(23,-18),(47,13),(68,8),(88,9),(94,-9),(103,-23),(119,-17)])
        pose(s,"Head","x",[(1,2),(23,-11),(47,-2),(58,6),(71,1),(83,-13),(104,-3)])
        pose(s,"RightUpLeg","x",[(1,0),(109,0),(114,1.176),(123,.726),(130,.892),(169,.821)])
        pose(s,"LeftUpLeg","x",[(1,0),(107,0),(111,1.437),(114,1.843),(123,1.27),(130,1.516),(169,1.469)])
        mark(s,[(1,(-.939,-1.763,1.289),(.348,-.421,1.105)),(27,(-.69,-1.619,1.31),(.342,-.41,1.316)),
             (52,(-.581,-1.511,1.376),(.336,-.423,1.369)),(68,(-.349,-1.485,1.198),(.31,-.513,.842)),
             (79,(-.084,-1.425,1.091),(.499,-.38,.49)),(96,(.182,-1.289,1.295),(.492,.093,.401)),
             (104,(.286,-1.198,1.541),(.56,.102,.26)),(123,(.507,-1.001,1.636),(.527,.196,.18)),
             (149,(.589,-.744,1.637),(.37,.542,.15)),(170,(.651,-.648,1.521),(.316,.66,.19))],
             [(1,37),(19,43),(53,44),(69,32),(79,26),(96,28),(115,32),(144,33),(169,42)],.005,.84,773)


def direct(tid,s,scene,actors,n):
    cookery(tid)
    if tid=="sy_nausea":
        focus(scene,[(1,.407),(9,.432),(18,.742),(27,1.13),(43,1.05),(66,.995),(95,1.06),(148,1.134)],3.7)
        bounce((.531,-.421,1.675),(-.284,.61,1.17),(1.,.693,.461),[(1,10.),(24,12.),(39,16.),(58,20.),
               (75,19.),(91,12.),(110,14.),(145,18.)],.587)
    elif tid=="sy_sweating":
        focus(scene,[(1,1.994),(35,1.361),(61,.98),(86,.752),(106,.686),(129,.711),(150,.805)],4.1)
        bounce((-.27,-.132,1.623),(.396,.56,1.436),(1.,.743,.58),[(1,7.),(31,8.),(61,10.),
              (84,8.),(101,6.1),(129,5.9),(149,8.3)],.503)
        bounce((1.036,.163,1.39),(.381,.561,1.484),(.519,.813,1.),6.2,.379)
    else:
        focus(scene,[(1,1.89),(27,1.57),(56,1.462),(74,1.632),(91,1.731),(126,1.98),(169,1.594)],4.6)
        bounce((1.43,-.593,1.967),(.396,-.293,.893),(1.,.581,.261),46.,.473,True)
        bounce((-.69,-1.159,1.319),(.397,-.334,1.325),(.429,.641,1.),[(1,11.),(63,14.),(91,8.),(141,7.)],.742)


def droplets(a):
    import numpy as np
    rng=Random(338)
    face=portrait(a)
    xy=np.array([v.co for v in face.data.vertices])*a["scale"]
    tip=np.array(nose(a))
    matrices=skin_frames(a,"Head")
    moisture=M("8 Beads",(.412,.284,.19),rough=.067,spec=.87,alpha=.671,metal=.29)
    for v in range(49):
        x=rng.uniform(-.052,.052)
        z=rng.uniform(.038,.072)
        if v<18:
            x=rng.choice((-1,1))*rng.uniform(.031,.059)
            z=rng.uniform(-.014,.019)
        r=rng.uniform(.0006,.0017)
        if not v:r,x,z=.00231,-.048,.018
        drop=sphere("8 Moisture",(0,0,0),r,moisture,(.98,.83,1.974 if v%5==0 else 1.26))
        def nearest(dz):
            dist=xy-tip-np.array([x,.044,z-dz])
            w=dist[:,0]**2+dist[:,2]**2+dist[:,1]**2*.007
            idx=np.argpartition(w,6)[:6]
            points=xy[idx]
            return V(np.average(points,weights=1/(.000000001+w[idx]),axis=0))-V((0,r*.08,0))
        if v%5==0:
            onset=28+v
            travel=.034 if v==0 else .014
            path=[nearest(travel*j/12) for j in range(13)]
            coords=[]
            for f,m in enumerate(matrices,1):
                t=min(11.999,max(0.,(f-onset)/62.)**1.61*12)
                pt=path[int(t)].lerp(path[int(t)+1],t-int(t))
                coords.append(m@Matrix.Translation(pt))
            fasten(drop,coords,(0,0,0))
        else:
            fasten(drop,matrices,nearest(0))


def spoon(a):
    m=M("8 Silver",(.619,.658,.697),metal=.846,rough=.214,emit=(.317,.282,.204),emit_strength=.27)
    meal=empty("8 Last spoon")
    def bowl(u,v):
        d=2*v-1
        v=pi*u
        return (cos(v)*.021*sqrt(max(0,1-d*d)),.085+.034*d,.009*(d*d+cos(v)**2*(1-d*d)))
    profile("Bowl",m,bowl,12,22,meal,.001)
    wire("8 Spoon handle",[(0,.055,.008),(0,.041,.012),(0,.008,.009),(0,-.061,.005)],.004,m,meal)
    sphere("8 Handle",(0,-.045,.006),.0083,m,(1.,3.7,.451),meal)
    grip=Matrix.Translation((.085,.001,-.032))
    held=[x@grip for x in glove_space(a)[:65]]
    start=held[-1].translation
    rot=held[-1].to_quaternion()
    for j in range(1,106):
        t=min(1.,j/13.)
        d=max(0.,j-13)
        x=start.x+.391*t+.141*(1.-exp(-d*.093))
        y=start.y+.277*t+.345*(1.-exp(-d*.099))
        pitch=.091*sin(d*1.39)*exp(-d*.178)
        axis=Quaternion(U,1.104+9.756*(1.-exp(-.073*d)))@Quaternion((1.,0.,0.),pitch)
        spin=rot.slerp(axis,t)@Quaternion((0.,1.,0.),tau*t)
        z=max(.0023+abs(pitch)*.106,start.z+.005*j-.00545*j*j)
        if d<12:z+=.065*abs(sin(d*pi/6))*exp(-d*.207)
        held.append(Matrix.Translation((x,y,z))@spin.to_matrix().to_4x4())
    fasten(meal,held,(0,0,0))
    # A dark stain reaches a seam in the lino, following its shallow track.
    spot=M("8 Bloom",(.089,.003,.001),rough=.185,spec=.49)
    r=Random(13)
    for j in range(9):
        x,y=r.uniform(.333,.478),r.uniform(.525,.706)
        start=101+j*4
        stain=sphere("8 Stain",(x,y,.0004+j*.00002),.141,spot)
        key(stain,"scale",[(1,(0,0,0)),(start,(0,0,0)),(169,(r.uniform(.5,1.21),r.uniform(.4,1.),.009))])


def settle(scene,a,n):
    """The hips strike first. Then the right elbow, palm, opposite elbow
    and the outside of the left cuff. Each hand comes to rest in the
    plane of the lino. Allow one small bounce beyond the initial impact.
    """
    from modern8_watch import align
    from modern8_contact import plant
    hold=scene.frame_current
    shifts={}
    for f in range(88,n+1):
        scene.frame_set(f)
        shifts[f]=a["root"].delta_location.z
    scene.frame_set(hold)
    for side,sign in (("Right",-1),("Left",1)):
        lead=[];guides=[]
        strike=99 if sign<0 else 102
        for f in range(88,n+1):
            j=f-1
            k=f-strike
            impact=H.keyed([(-11,.0),(-7,.087),(-3,.39),(0,1.)],k)
            offset=shifts[f]
            s,e,w=(a["bp"][side+h][j] for h in ("Arm","ForeArm","Hand"))
            rise=H.keyed([(-1,.0),(0,.0),(3,.039),(6,.003),(8,.01),(11,.0)],k)
            h=.109+.46*rise-offset
            z=.048+rise-offset
            upper=sqrt(max(.001,(s-e).length**2-(s.z-h)**2))
            lower=sqrt(max(.001,(e-w).length**2-(h-z)**2))
            dr=H.keyed([(-3,.0),(2,.043),(6,.091),(13,.127),(21,.157)],k)
            theta=pi+.21+dr if sign<0 else -.39-dr
            axis=V((cos(theta),sin(theta),.0))
            reach=upper+lower-(.017 if sign<0 else .038)
            elbow=(reach**2+upper**2-lower**2)/(2.*reach)
            wrist=s+axis*reach+U*(z-s.z)
            across=V((-axis.y,axis.x,.0))*sign
            point=s+axis*elbow+across*sqrt(max(.0,upper**2-elbow**2))+U*(h-s.z)
            lead.append((f,wrist,impact))
            guides.append((f,point))
        plant(a,side,lead,guides,88)
        def bend(f):
            t=H.keyed([(-5,.0),(0,.31),(5,.071),(12,.0)],f-strike)
            d=a["bp"][side+"Hand"][f-1]-a["bp"][side+"ForeArm"][f-1]
            return Quaternion(U,atan2(d.y,d.x))@Quaternion((.0,1.,.0),.293-t*.51)@Quaternion(
                (1.,.0,.0),pi+.849+t if sign<0 else -.943+t)
        align(a,side,bend,[(1,.0),(89,.0),(strike-4,.33),(strike,1.)])


def postcast(tid,s,scene,actors,n):
    if tid=="sy_haem_shock":
        import wardrobe8 as W
        spoon(actors["patient"])
        settle(scene,actors["patient"],n)
        # The cuffs ride up when the palms turn out. Let a little of
        # the same wool lining show above the heel of the hand.
        rib=W.cloth("8 Lining",(.041,.044,.032),(.115,.123,.083),thread=.0017)
        for side in ("Left","Right"):
            W.arm_ring(actors["patient"],side,rib,-.067,.017,.028,.026,"8 Lining")
    elif tid=="sy_sweating":
        droplets(actors["patient"])
    else:
        # A folded jumper compresses at the waist of the wearer. Spread
        # the gathering out to the underarm, letting the front hang slack.
        import numpy as np
        a=actors["patient"]
        for ob in scene.objects:
            if ob.parent!=a["arm"]:continue
            if ob.name.startswith("Fair Isle"):ob.hide_render=True
            if not ob.name.startswith("Dressing jacket"):continue
            for vert in ob.data.vertices:
                x,y,z=vert.co*a["scale"]
                weight=np.interp(z,[.867,.984,1.098,1.279],[0,1,2,3])
                vert.co.y-=.014*max(0.,-y/.146)*exp(-((z-1.245)/.051)**2)/a["scale"]
                values=[exp(-((j-weight)/.72)**2) for j in range(len(ob.vertex_groups))]
                for j,group in enumerate(ob.vertex_groups):
                    group.add([vert.index],values[j]/sum(values),"REPLACE")

