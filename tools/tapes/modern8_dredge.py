"""A phone from the recovery line. March 23, 2021.
Begin with the bucket, operator, material in motion. A long pull reveals
how little of the stopped hull fits into even the widest setting.
"""
from math import acos
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"phone","Zoom set on the dredging team. A bite of earth, loose material falling and a winch cable humming under load. Pull wide to the bow.",
       [(1,"wind and machine vibration, diesel idling"),
        (12,"motor opens as arm starts to descend"),(23,"first tooth scuffs bank"),
        (31,"low scraping knock"),(41,"bucket loads"),(54,"lift and loose soil trickles"),
        (61,"turret engine note changes"),(72,"two sharp local warning calls"),
        (84,"hydraulic release"),(90,"weight of soil drops"),(98,"stones roll down pile"),
        (107,"whir of autofocus"),(116,"steel roar of taut line under hull"),
        (126,"wind pushes into mic, engine under it"),(142,"one long low horn in channel")])
    o=gallery(s)
    o.update(exc=(8.76,24.217),cam_xy=(9.612,2.516),sun=4.22,sun_az=228.,sun_el=31.,
             amb=.639,haze=.00139,n_crowd=8,n_crowd2=3)
    s["scan8"].update(handset=106,flare=119,wear=.527,pickup=1.064)
    s.update(in_place=1.,fx={},props={},pos=(1.151,-.973,.911),yaw=90.,ambient_scale=.764,light_scale=.943,
       clips=[dict(clip="Chair_Sit_Idle_M",src="gown_lib0.glb",**{"from":60,"to":320},speed=.729)])
    import modern8_costume as tailor
    tailor.COLOURS["haul"]=((.649,.126,.019),(.187,.083,.031),(.557,.437,.147),None)
    act(s,13,"calm",[(1,.211),(26,.529),(58,.632),(99,.417)],
        [(1,-.181,-.074),(26,-.237,-.62),(57,.328,-.471),(79,.514,.13)],
        shirt="haul",cut="short04",lod="support",lived=True,tuck=True,gripR=[(1,.637)],gripL=[(1,.713)])
    pose(s,"Spine","x",[(1,-9),(24,-6),(38,-4),(58,-12),(91,-8),(115,-1)])
    pose(s,"Head","x",[(1,13),(27,25),(42,21),(53,3),(66,-4),(75,9),(104,21)])
    pose(s,"Head","y",[(1,7),(22,16),(48,18),(58,-17),(85,-15),(112,6)])
    mark(s,[(1,(9.612,2.516,3.737),(11.331,24.686,-3.716)),
          (12,(9.631,2.538,3.697),(11.791,24.334,-3.669)),
          (28,(9.649,2.548,3.65),(12.463,24.348,-4.13)),
          (43,(9.703,2.557,3.699),(12.211,24.297,-4.015)),
          (58,(9.731,2.57,3.732),(11.679,24.656,-3.073)),
          (71,(9.764,2.571,3.617),(11.383,23.022,-3.016)),
          (85,(9.76,2.641,3.707),(10.967,21.974,-3.274)),
          (94,(9.743,2.691,3.732),(10.646,21.967,-3.361)),
          (102,(9.752,2.666,3.734),(10.951,22.136,-2.81)),
          (114,(9.684,2.672,3.753),(14.671,32.871,5.614)),
          (122,(9.697,2.642,3.747),(14.728,35.717,8.673)),
          (134,(9.661,2.633,3.739),(.015,53.784,9.364)),
          (150,(9.633,2.622,3.728),(-7.356,57.674,8.941))],
          [(1,73),(12,79),(42,77),(64,68),(86,64),(96,64),
           (105,42),(119,25),(135,20),(150,18)],.0028,-.943,2471)
    H.excavator=lambda tag,loc,*_:o.update(_foundation=loc)


def bank(x,y):
    z=-(y-4)*.1 if y>4 else .0
    z-=6.*exp(-((x-18.)/13.)**2-((y-28.)/15.)**2)
    z+=3.5*exp(-((x-34.)**2+(y-16.)**2)/60.)+.25*sin(x*.11)*sin(y*.13)
    return z+4.*min(1.,1.5*exp(-((x-11.)**2+(y+17.)**2)/220.))


def shield(name,profile,depth,m,parent,off=.0,rad=.017):
    verts=[(x,off+side*depth*.5,z)for side in (-1,1) for x,z in profile]
    n=len(profile)
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n))
    ob=H.mesh_from("8 "+name,verts,faces,m)
    bevel=ob.modifiers.new("8 Weld","BEVEL")
    bevel.width=rad
    bevel.segments=2
    ob.parent=parent
    return ob


def crawler(root,yellow,dark,rail_,worn):
    for sign in (-1,1):
        y=1.131*sign
        rod("8 Axle",(-1.597,y,.467),(1.595,y,.467),.347,dark,14,parent=root)
        for i in range(9):
            x=i*.394-1.576
            r=.358 if i in (0,8) else .237
            z=.459 if i in (0,8) else .333
            rod("8 Idler",(x,y-.317,z),(x,y+.317,z),r,worn,23,parent=root)
            ring("8 Hub",(x,y+.309*sign,z),r*.716,.029,dark,(.0,1.,.0),root)
            rod("8 Pin",(x,y-.347,z),(x,y+.347,z),r*.264,yellow,11,parent=root)
        for j in range(2):
            z=.053+.831*j
            for i in range(13):
                x=-1.483+.247*i
                box("8 Shoe",(.23,.776,.086),(x,y,z),dark,.014,parent=root)
                box("8 Grouser",(.033,.697,.047),(x,y,z+.043*(-1 if j==0 else 1)),worn,.007,parent=root)
            for i in range(6):
                t=(i+.5)*pi/6
                x=(-1 if j==0 else 1)*(1.588+.403*sin(t))
                z=.461+.403*cos(t)
                box("8 Shoe",(.23,.772,.096),(x,y,z),dark,.012,(0,(-1 if j==0 else 1)*(15+30*i),0),root)
        box("8 Track guard",(3.317,.637,.221),(.0,y,.59),dark,.048,parent=root)
        box("8 Stripe",(2.611,.671,.041),(.0,y,.61),yellow,.016,parent=root)
    box("8 Keel",(2.857,2.116,.391),(.0,.0,.628),worn,.066,parent=root)
    rod("8 Turntable",(.0,.0,.771),(.0,.0,1.016),.931,dark,36,parent=root)


def cab(spin,yel,ink,metal,wear,orange,n):
    glass=M("8 Shield",(.02,.04,.049),rough=.22,metal=.491)
    paint=M("8 Number",(.783,.826,.741),rough=.637)
    box("8 Frame",(4.067,2.748,.297),(-.431,.0,.0),ink,.08,parent=spin)
    box("8 Balance",(2.,2.793,1.224),(-1.514,.0,.661),yel,.141,parent=spin)
    box("8 Cover",(1.256,2.714,.115),(-1.394,.0,1.266),wear,.034,parent=spin)
    box("8 Engine",(2.618,.747,.786),(.154,.931,.516),yel,.073,parent=spin)
    for j in range(11):
        box("8 Slat",(.048,.03,.497),(-2.214+.069*j,-1.406,.773),ink,.016,(0,11,0),spin)
    box("8 Livery",(.794,.043,.387),(-1.037,-1.399,.739),ink,.016,parent=spin)
    print_on("8 Livery","2 1 6",(-1.047,-1.432,.739),.231,paint,parent=spin)
    wire("8 Exhaust",[(-1.617,.837,1.201),(-1.617,.837,1.8),(-1.783,.837,1.927)],.069,ink,spin)
    box("8 Battery",(.587,.496,.244),(-1.11,-.847,1.333),ink,.049,parent=spin)
    # Deep footwell with an open near-side window.
    box("8 Footwell",(1.717,1.087,.73),(.628,-.861,.464),yel,.063,parent=spin)
    box("8 Seat",(.478,.539,.163),(.797,-.929,1.346),ink,.047,parent=spin)
    box("8 Seat back",(.159,.496,.644),(.587,-.917,1.637),ink,.047,(0,-8,0),spin)
    for side in (-1.387,-.421):
        for x in (-.11,1.37):
            rod("8 Pillar",(x,side,.796),(x-.094,side,2.402),.046,ink,parent=spin)
            rod("8 Frame",(x-.017,side+.011,.801),(x-.111,side+.011,2.4),.041,yel,parent=spin)
        box("8 Trim",(1.504,.053,.071),(.571,side,.913),ink,.01,parent=spin)
    for z in (1.023,1.077,1.139):
        box("8 Guard",(1.437,.017,.021),(.593,-1.415,z),metal,.005,parent=spin)
    box("8 Side",(1.481,.031,1.396),(.591,-.407,1.648),glass,.008,parent=spin)
    box("8 Rear",(.044,1.023,1.386),(-.156,-.891,1.594),glass,.01,parent=spin)
    box("8 Roof",(1.853,1.252,.117),(.566,-.907,2.369),yel,.043,parent=spin)
    wire("8 Rail",[(-.773,-1.408,1.283),(-.731,-1.457,1.873),(-.271,-1.442,1.896),
         (-.194,-1.421,.947)],.021,yel,spin)
    lamp_=M("8 Amber",(.734,.176,.02),emit=(1.,.277,.016),emit_strength=.27)
    glow(lamp_,[(f,1.143+8.*max(.0,sin(f*.361))**9)for f in range(1,n+1)])
    rod("8 Beacon",(.0,-.944,2.413),(.0,-.944,2.564),.09,lamp_,16,parent=spin)
    rod("8 Aerial",(-.114,-.554,2.437),(-.207,-.581,3.411),.012,ink,7,.004,spin)
    for j in range(3):
        rod("8 Step",(.18,-1.591,.143+j*.207),(.53,-1.591,.143+j*.207),.028,wear,parent=spin)
    for x in (.189,.527):
        wire("8 Ladder",[(x,-1.597,.147),(x,-1.601,.524),(x,-1.334,.757)],.019,wear,spin)
    for j,y in enumerate((-.803,-1.112)):
        rod("8 Lever",(1.114,y,1.093),(1.126,y,1.633),.019,ink,parent=spin)
        sphere("8 Grip",(1.126,y,1.634),.032,ink,(1.,1.,1.7),spin)



def cylinders(name,parent,endpoints,barrel,chrome,r=.096):
    root=empty("8 "+name)
    root.parent=parent
    root.rotation_mode="QUATERNION"
    # Slewing assembly is in the parent's local space.
    minimum=min((b-a).length for a,b in endpoints)
    rod("8 Barrel",(.0,.0,.0),(.0,.0,minimum*.926),r,barrel,17,parent=root)
    for d in (.037,.791,.916):
        rod("8 Hub",(.0,.0,d*minimum),(.0,.0,d*minimum+.039),r*1.161,chrome,17,parent=root)
    piston=rod("8 Ram",(.0,.0,.0),(.0,.0,1.),r*.617,chrome,17,parent=root)
    prev=None
    for f,(a,b) in enumerate(endpoints,1):
        delta=b-a
        q=delta.to_track_quat("Z","Y")
        if prev and prev.dot(q)<0.:q.negate()
        root.location=a
        root.rotation_quaternion=prev=q
        root.keyframe_insert("location",frame=f)
        root.keyframe_insert("rotation_quaternion",frame=f)
        piston.location.z=delta.length*.5
        piston.scale.z=delta.length
        piston.keyframe_insert("location",frame=f)
        piston.keyframe_insert("scale",frame=f)


def arm(root,spin,yel,ink,metal,wear,n):
    X=V((1.,.0,.0))
    Y=V((.0,1.,.0))
    pivot=V((.989,-.061,1.067))
    a=4.761
    b=3.593
    boom=empty("8 Arm",pivot)
    boom.parent=spin
    stick=empty("8 Dip",a*X)
    stick.parent=boom
    bucket=empty("8 Scoop",b*X)
    bucket.parent=stick
    line=[(-.193,-.031),(.011,-.246),(2.317,.161),(4.683,-.166),(4.906,.0),
          (4.631,.243),(2.213,.767),(1.914,.721),(.0,.216)]
    shield("Arm",line,.439,yel,boom)
    shield("Dip",[(-.634,-.133),(3.46,-.141),(3.77,.011),(3.567,.134),
       (.211,.266),(-.63,.113)],.361,yel,stick)
    for base,dx,r in ((boom,.0,.234),(boom,a,.171),(stick,b,.118)):
        rod("8 Pin",(dx,-.261,.0),(dx,.261,.0),r,ink,parent=base)
        rod("8 Pin",(dx,-.289,.0),(dx,.281,.0),r*.577,metal,parent=base)
    for sign in (-1,1):
        y=.217*sign
        wire("8 Hydraulic line",[(.21,y,.207),(1.861,y,.764),(2.219,y,.793),
           (2.653,y,.719),(4.061,y,.376),(4.713,y,.211)],.017,ink,boom)
        wire("8 Lube line",[(.133,y,.216),(1.713,y,.2),(2.731,y,.169),
            (3.384,y,.143),(3.534,y,.076)],.013,ink,stick)
        rod("8 Mark",(1.216,y,.381),(1.884,y,.439),.039,ink,parent=boom)
        rod("8 Mark",(1.952,y,.43),(2.253,y,.457),.039,ink,parent=boom)
    inner=[(-.18,.03),(-.341,-.211),(-.343,-.57),(-.216,-.799),
           (.312,-.859),(.611,-.821),(.447,-.682),(.0,-.674),
           (-.194,-.611),(-.259,-.477),(-.231,-.186),(.047,.0)]
    shield("Scoop",inner,1.086,wear,bucket)
    for sig in (-1,1):
        shield("Scoop side",inner[:6]+[(.047,.079)],.051,ink,bucket,sig*.533)
    for i in range(6):
        shield("Tooth",[(.477,-.844),(.822,-.844),(.621,-.713),(.447,-.713)],.103,metal,
               bucket,-.466+i*.184)
    # A lowered spoon at the start, then a curl into the cut, one load
    # shaken loose on the swing, tipped out in a forward fan.
    bend=[]
    shoot=[]
    gimbal=[]
    story=[]
    for f in range(1,n+1):
        yaw=radians(H.keyed([(1,12.),(39,12.),(48,11.),(61,4.),(77,-32.),(86,-37.),
                         (92,-38.),(103,-31.),(124,6.),(146,14.)],f))
        scoop=radians(H.keyed([(1,-18),(16,-14),(24,-6),(31,8),(44,68),(54,84),
                 (69,92),(77,78),(83,28),(90,-31),(96,-39),(116,-17),(149,-4)],f))
        dx=H.keyed([(1,5.796),(17,6.149),(23,6.281),(36,5.462),(43,4.817),(56,4.631),
                 (68,5.113),(84,5.622),(92,5.876),(106,5.861),(136,6.146)],f)
        clearance=H.keyed([(1,2.041),(17,.541),(23,-.076),(33,-.247),(42,-.114),
                (55,1.61),(66,2.244),(83,2.121),(91,2.271),(103,2.211),
                (129,1.287),(150,.181)],f)
        R=Quaternion(U,yaw)
        qb=Quaternion(Y,scoop)
        point=root.location+spin.location+R@(pivot+dx*X)
        low=-100
        for pt in ((.822,.0,-.844),(.277,.0,-.859),(-.216,.0,-.799),(-.343,.0,-.57)):
            floor=point+R@qb@V(pt)
            low=max(low,bank(floor.x,floor.y)-floor.z)
        dz=low+clearance
        d=sqrt(dx*dx+dz*dz)
        angle=atan2(dz,dx)+acos(min(1.,(d*d+a*a-b*b)/(2*d*a)))
        theta=atan2(dz-a*sin(angle),dx-a*cos(angle))
        for ob,idx,val in ((spin,2,yaw),(boom,1,-angle),(stick,1,angle-theta),
                           (bucket,1,theta+scoop)):
            ob.rotation_euler[idx]=val
            ob.keyframe_insert("rotation_euler",frame=f,index=idx)
        qarm=Quaternion(Y,-angle)
        qdip=Quaternion(Y,-theta)
        bend.append((V((.431,-.299,.337)),pivot+qarm@V((2.,-.263,.239))))
        shoot.append((pivot+qarm@V((1.943,.0,.832)),pivot+qarm@(X*a)+qdip@V((-.557,.0,.14))))
        gimbal.append((pivot+qarm@(X*a)+qdip@V((.731,.0,.249)),
                       pivot+X*dx+U*dz+qb@V((.193,.0,-.101))))
        story.append((point+dz*U,R@qb))
    cylinders("Curl",spin,gimbal,ink,metal,.069)
    cylinders("Boom",spin,bend,yel,metal)
    cylinders("Swing",spin,shoot,yel,metal)
    return story


def grit(story):
    from modern8_frost import puff
    from mathutils import Euler
    r=Random(358)
    sand=W.cloth("8 Earth",(.419,.261,.108),(.547,.343,.211),thread=.683)
    rock=M("8 Dust",(.326,.177,.111),rough=.917)
    for j in range(131):
        dumping=j>31
        frame=r.randint(83,91) if dumping else r.randint(36,61)
        anchor,q=story[frame-1]
        pt=anchor+q@V((r.uniform(.257,.703),r.uniform(-.487,.478),-.724))
        spd=r.uniform(.127,1.12)
        v=V((spd,-.724*spd+r.uniform(-.264,.264),r.uniform(-.5,.44)))
        size=r.uniform(.019,.141) if dumping else r.uniform(.017,.064)
        shape=L.ball("8 Grit",size,pt,rock if j%7==2 else sand,1,
            scale=(r.uniform(.789,1.446),r.uniform(.736,1.094),r.uniform(.714,1.09)))
        key(shape,"hide_render",[(1,True),(frame-1,True),(frame,False)])
        for i in range(32):
            t=i/30.
            center=pt+v*t-U*4.905*t*t
            h=bank(center.x,center.y)+size*.316
            center.z=max(h,center.z)
            shape.location=center
            shape.rotation_euler=Euler((2*t+size*37,t*3+spd,7*t))
            shape.keyframe_insert("location",frame=frame+i)
            shape.keyframe_insert("rotation_euler",frame=frame+i)
            if center.z<=h:break
    for f in (25,32,39,46,94,99,103,107):
        # Ground burst from contact of the teeth and from the falling load.
        p,q=story[min(f,86)-1]
        v=p+q@V((.491,.0,-.817))
        v.z=bank(v.x,v.y)+.031
        puff("Sand",v,V((-.961,-.181,.716)),(f,f+14,f+48),1.046,.911)


def bankline(anchor,n):
    r=Random(117)
    iron=M("8 Chain",(.077,.066,.049),rough=.647,metal=.847)
    orange=M("8 Livery",(.891,.184,.027),rough=.51)
    white=M("8 Tape",(.76,.749,.641),rough=.719)
    # A provisionally tensioned line with a residual transverse wave.
    from modern8_inpatient import lead
    points=[]
    for j in range(27):
        t=j/26
        p=V(anchor).lerp(V((-19.4,5.5,.473)),t)
        line=[]
        for f in range(1,n+1):
            wave=.107*sin(19*t-.51*f)*exp(-((f-116-16*t)/14.)**2)
            h=H.keyed([(1,1.22),(91,1.28),(115,.634),(121,.701),(149,.641)],f)
            line.append(p+U*(wave-h)*sin(pi*t))
        points.append(line)
    lead("8 Hawser",points,iron,.067)
    for j in range(17):
        x=-13.+j*1.207
        h=bank(x,14.89)
        rod("8 Rail",(x,14.891,h-.099),(x,14.891,h+1.114),.033,iron)
        rod("8 Mark",(x,14.891,h+.76),(x,14.891,h+1.114),.036,orange)
        rod("8 Mark",(x,14.891,h+.954),(x,14.891,h+1.),.039,white)
        if j:
            rod("8 Rail",prev,(x,14.891,h+.841),.034,iron)
        prev=(x,14.891,h+.841)


def direct(tid,s,scene,actors,n):
    o=s["set_opts"]
    ground=V(o["_foundation"])
    ground.z+=.846
    root=empty("8 Excavator",ground)
    spin=empty("8 Cab",(.0,.0,1.024))
    spin.parent=root
    yellow=M("8 Chrome yellow",(.874,.416,.013),rough=.441,metal=.116)
    ink=M("8 Charcoal",(.014,.019,.021),rough=.533)
    metal=steel()
    wear=M("8 Wear",(.19,.127,.082),rough=.697,metal=.456)
    sand=M("8 Gravel",(.56,.397,.234),tex="sand.png",tile=2.1,rough=.863)
    crawler(root,yellow,ink,metal,wear)
    cab(spin,yellow,ink,metal,wear,None,n)
    story=arm(root,spin,yellow,ink,metal,wear,n)
    def plateau(u,v):
        dx,dy=9*(u-.5),7.5*(v-.5)
        x,y=ground.x+dx,ground.y+dy
        e=max(abs(dx)-2.116,abs(dy)-1.572,.0)
        fade=max(.0,1.-e/1.43)
        z=(bank(x,y)-.176)*(1.-fade)+ground.z*fade
        z+=.021*sin(97*u+24*v)+.033*sin(14*v)*cos(46*u)
        return x,y,z
    profile("Pad",sand,plateau,71,59,None,.24)
    grit(story)
    hull=next(m for m in scene.objects if m.name.startswith("ship_hawse_sz-1"))
    bpy.context.view_layer.update()
    bankline(hull.matrix_world.translation,n)
    workers=[]
    for j,spot in enumerate(o["_spots"]):
        workers.append(spectator(spot["pos"],spot["yaw"],("phone","point","watch")[j%3],j*4,tilt=.19))
    for j,(x,y) in enumerate([(-1.3,16.97),(1.69,17.42),(2.48,17.196),(-3.,18.43)]):
        workers.append(spectator((x,y,bank(x,y)),131.+8*j,"point" if j==1 else "watch",33+j*3))
    ensemble(workers,n,81,4,dress=[(.743,.121,.004),(.91,.531,.014),(.148,.191,.336)])
    H.volume_range(391.,1.43,"8",57)
    scene.eevee.use_volume_custom_range=True
    focus(scene,[(1,24.541),(27,23.93),(65,22.37),(84,19.771),(98,21.117),(106,8.632),
        (119,27.76),(150,59.71)],5.63)
    exposure(scene,[(1,.481),(49,.249),(72,.37),(91,.119),(101,.391),
           (115,.426),(121,-.427),(132,-.137),(150,-.221)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    a=actors["patient"]
    spin=scene.objects["8 Cab"]
    collar_fit(a,-.005)
    prev=set(scene.objects)
    for side,y in (("Left",-.803),("Right",-1.112)):
        plant(a,side,[(1,(1.037,y,1.63),1.),(44,(1.048,y,1.629),1.),
             (72,(1.037,y,1.647),1.),(137,(1.047,y,1.632),1.)],
              [(1,(.793,y,1.514)),(n,(.79,y,1.688))])
    for ob in set(scene.objects)-prev:
        if not ob.parent:ob.parent=spin
    a["root"].parent=spin
    # Board the crew after the local-space measurements have been made.
    for j in range(n):
        scene.frame_set(j+1)
        a["bp"]["Head"][j]=spin.matrix_world@a["bp"]["Head"][j]

