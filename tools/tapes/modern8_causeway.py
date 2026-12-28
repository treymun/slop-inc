"""May 30, 2020. Excited phone owner with a borrowed long attachment.
A count from the public-address speaker on the seawall, a pair of glasses
lifted and the disappearing tip of a bright plume out over the trees.
"""
from modern8_bed import *
from modern8_stands import gallery,spectator,ensemble


def prepare(tid,s):
    slate(s,"phone","From inside the barrier. The count stops, binoculars come up and the phone zooms past the antennae to the pad. Brief loss of the nose before the delayed roar.",
       [(1,"crowd waiting outdoors, light river chop"),(5,"a count on the PA"),
        (12,"close mechanical click"),(20,"loudspeaker cuts out"),(24,"distant ignition, still almost silent"),
        (29,"a whistle, then crowd up"),(36,"glasses nudge the man beside recorder"),
        (47,"rattle of the barrier"),(58,"zoom motor nudges"),(74,"a voice says there"),
        (94,"muted steady roar starting"),(111,"people break into cheers"),
        (128,"short intake of breath at sight of the plume"),(143,"lens rattles in frame"),
        (158,"bass from across water"),(169,"heavy sustained roar saturates phone")])
    o=gallery(s)
    o.update(amb=.553,sun=3.714,glare_s=.281,haze=.000039,trail_glow=2.413,
       flame_s=3.31,flame_w=10.,flame_len=53.,core=[2.614,18.64,9.413],
       cloud_d=.43,trail_d=.451,trail_gap=(20.,61.),n_crowd=82,
       palms=[(-5.116,-1.417,6.237),(-3.117,1.211,5.94),(6.77,-1.62,9.2),(3.167,1.23,7.484)],
       sky_stops=[(.0,(.531,.692,.793)),(.027,(.221,.449,.719)),(.144,(.081,.211,.584)),
           (.34,(.057,.146,.461)),(1.,(.031,.097,.311))],
       clouds=[(-1511,4831,641,1791),(-870,4731,677,1176),(921,4203,831,1794),
              (-1873,5711,901,2246),(1889,4429,563,1491),(-276,6073,1701,2182),
              (-1111,5961,643,718),(2246,4211,546,791),(-813,4556,1034,1461)])
    s.update(fx={},props={},light_scale=.938,ambient_scale=.679,pos=(1.007,-4.637,.0),yaw=191.)
    s["scan8"].update(handset=43,flare=74,pickup=1.131,wear=.536)
    act(s,12,"calm",[(1,.171),(18,.22),(26,.694),(31,.347),(51,.467)],
        [(1,-.133,.047),(16,.16,.14),(27,-.336,.13),(37,.071,.317)],
        cut="short04",shirt="linen",lived=True,tuck=True,blink=[18,28,57,69],
        gripR=[(1,.654),(14,.669),(29,.681),(46,.692)],
        gripL=[(1,.578),(31,.596),(42,.591),(69,.613)])
    pose(s,"Head","x",[(1,-13),(12,-7),(29,-15),(65,-18),(150,-26)])
    pose(s,"Head","y",[(1,-13),(23,-21),(34,-17),(56,-6),(149,-8)])
    marks=[]
    for f in [1,7,16,24,32,37,46]+list(range(52,181,4)):
        h=8.+13.*(max(0.,f-24)/30.)**2
        x=H.keyed([(1,81.),(13,21.),(23,-138.),(32,-151.),(46,-143.),
            (66,-156.),(82,-141.),(93,-143.),(114,-149.),(139,-154.),(163,-146.),(180,-148.)],f)
        extra=H.keyed([(1,-39.),(13,29.),(29,47.),(41,14.),(63,36.),
            (86,41.),(96,28.),(114,31.),(128,14.),(138,-10.),(144,-19.),
            (153,43.),(161,51.),(172,18.),(180,29.)],f)
        jitter=.03*cos(f*.73)+.06*sin(f*.314)
        pos=(.239+.081*sin(f*.043),-6.032+.146*sin(f*.017),1.659+.026*cos(f*.148)+.031*jitter)
        marks.append((f,pos,(x+5.*jitter,1700.+.04*(h-8.),h+extra+1.941*sin(f*.264))))
    mark(s,marks,[(1,31),(11,32),(22,41),(35,43),(42,51),
         (61,163),(73,254),(94,309),(111,381),(141,433),(148,401),(164,296),(180,279)],
         .0017,-.563,619)


def glasses(a,n):
    from modern8_watch import align
    from modern8_contact import plant
    from modern8_inpatient import lead
    unit=empty("8 Binoculars")
    barrel=M("8 Field glasses",(.012,.017,.026),rough=.373)
    grip=rubber()
    glass=M("8 Optics",(.017,.031,.069),metal=.831,rough=.146)
    metal=steel()
    for sign in (-1,1):
        x=.047*sign
        rod("8 Barrel",(x,.0,.0),(x,-.141,.0),.027,barrel,29,.043,unit)
        rod("8 Eye",(.034*sign,.014,.0),(.034*sign,-.061,.0),.019,grip,24,.028,unit)
        ring("8 Rim",(x,-.137,.0),.039,.0041,grip,(.0,1.,.0),unit)
        rod("8 Lens",(x,-.137,.0),(x,-.141,.0),.037,glass,24,parent=unit)
        for j in range(6):
            ring("8 Grip",(x,-.069-j*.009,.0),.037+j*.0008,.0017,grip,(.0,1.,.0),unit)
    rod("8 Central",(.0,-.024,.0),(.0,-.071,.0),.019,metal,parent=unit)
    frames=[]
    for f,m in enumerate(skin_frames(a,"Head"),1):
        up=H.keyed([(1,.0),(9,.029),(13,.331),(19,.861),(23,1.),(n,1.)],f)
        aim=m@Matrix.Translation(nose(a)+V((.0,-.026,.031))) if f<=1 else m@offset
        if f==1:offset=Matrix.Translation(nose(a)+V((.0,-.026,.031)))
        ready=Matrix.Translation(V((.92,-4.272,1.281+.031*sin(f*.229))))@Matrix.Rotation(3.281,4,"Z")
        near=ready.lerp(aim,up)
        near.translation+=V((.0,.041*sin(pi*up)-.011*up**7,.0))
        frames.append(near)
    fasten(unit,frames,(.0,.0,.0))
    # One hand cups the near barrel, the other wraps around the far
    # adjustment ring. Do not invert the palm with the sight line.
    for side,sign,hold,turn in (
        ("Right",1.,(-.08363,-.01197,-.07003),(-1.133,-.236,.574)),
        ("Left",-1.,(.12454,-.02026,-.02938),(-1.387,-.374,1.262))):
        pts=[(f,m@V(hold),1.)for f,m in enumerate(frames,1)]
        guides=[(1,(1.061+.21*sign,-4.529,1.081)),(22,(1.019+.31*sign,-4.516,1.247)),
                (n,(1.017+.28*sign,-4.531,1.214))]
        plant(a,side,pts,guides)
        align(a,side,lambda f:frames[f-1].to_quaternion()@Quaternion(U,turn[0])@
             Quaternion((0.,1.,.0),turn[1])@Quaternion((1.,.0,.0),turn[2]))
        line=[m@V((-.077*sign,-.077,-.021))for m in frames]
        lead("8 Neckstrap",[line,[p+V((.038*sign,-.048,-.217))for p in line],
          [p+V((.034*sign,-.137,-.311))for p in line],
          [V((p.x+.081*sign,p.y-.317,p.z-.091))for p in line],
          [(a["bp"][side+"Arm"][i]+a["bp"]["Head"][i])*.5 for i in range(n)]],grip,.0041)


def pad(scene,n):
    hide("lo_arm","lo_tower","lo_mast","lo_nose","lo_band")
    pale=M("8 White",(.716,.763,.771),rough=.493)
    metal=M("8 Tower",(.336,.351,.384),metal=.488,rough=.476)
    dark=M("8 Graphite",(.024,.028,.04),rough=.317)
    red=M("8 Primed",(.637,.027,.019),rough=.563)
    blue=M("8 Branch",(.017,.044,.167),rough=.311)
    lamp_=M("8 Marker",(.643,.013,.017),emit=(1.,.003,.0),emit_strength=.71)
    glow(lamp_,[(1,.716),(9,.127),(31,4.76),(47,.216),(71,4.27),(88,.113),(99,3.76),(123,.17)])
    for j,(x,y,h,w) in enumerate([(-166.,1700.,79.,9.),(-237.,1664.,131.,2.714),(-82.,1760.,141.,2.973)]):
        size=.131 if j else .39
        for sign in (-1,1):
            for off in (-1,1):
                p=x+w*.5*sign,y+w*.5*off
                rod("8 Lattice",(*p,.0),(*p,h),size,metal)
                for k in range(0,int(h)-6,6):
                    if j and off==1:continue
                    dep=w*.5*sign*(-1)**(k//6)
                    rod("8 Diagonal",(x+dep,p[1],k),(x-dep,p[1],k+6),size*.39,metal)
        rod("8 Finial",(x,y,h-.316),(x,y,h+11),size,pale,8,size*.5)
        sphere("8 Marker",(x,y,h+11),.411,lamp_)
    for i in range(9):
        z=12.+7.2*i
        box("8 Gantry",(11.4,11.8,.771),(-166.,1700.,z),metal,.071)
        box("8 Pad",(6.7,7.857,6.746),(-166.,1700.,z+3.31),dark,.041)
        box("8 Door",(2.747,.19,5.814),(-167.,1695.997,z+3.15),pale if i%2 else metal,.047)
        if i%2:
            ext=empty("8 Retract",(-162.,1699.,z))
            box("8 Cable arm",(14.68,1.714,1.116),(7.344,.0,.0),metal,.114,parent=ext)
            for j in range(11):
                rod("8 Cell",(j*1.3,.0,.514),(j*1.3+1.37,.0,2.11),.093,dark,parent=ext)
            rod("8 Cell",(.0,.0,2.14),(14.87,.0,2.14),.11,metal,parent=ext)
            key(ext,"rotation_euler",[(1,(.0,.0,.0)),(12,(.0,.0,.0)),(31,(.0,.0,-1.36))])
    craft=scene.objects["lo_rocket"]
    rod("8 Ring",(.0,.0,44.),(.0,.0,48.),2.683,dark,36,parent=craft)
    rod("8 Base",(.0,.0,.137),(.0,.0,1.446),2.684,dark,34,parent=craft)
    for k in (1.8,13.,19.,26.,39.,43.7,48.2,51.,61.,65.5):
        ring("8 Bond",(.0,.0,k),2.607,.064,metal,U,craft)
    for x in (-1.846,1.846):
        rod("8 Raceway",(x,-1.816,3.4),(x,-1.816,42.1),.123,pale,parent=craft)
    for k,c in enumerate((red,pale,blue)):
        box("8 Insignia",(1.371,.181,.566),(.0,-2.557,33.+k*.571),c,.014,parent=craft)
    sections=[(66.,2.671),(67.,2.734),(67.316,2.831),(68.,2.719),
              (70.041,2.124),(72.411,1.336),(73.231,.844),(73.571,.581),(73.726,.461)]
    for k,((z,r),(zz,rr)) in enumerate(zip(sections,sections[1:])):
        rod("8 Crown",(.0,.0,z),(.0,.0,zz),r,pale if k!=1 else dark,36,rr,craft)
    for j in (-1,1):
        sphere("8 Port",(.87*j,-1.96,69.634),.48,dark,(.679,.421,.83),craft)
    flame=M("8 Plume",(.83,.48,.216),emit=(1.,.391,.048),emit_strength=5.)
    glow(flame,[(f,4.211+.719*cos(f*.416)+.499*sin(4.3*f))for f in range(1,n+1)])
    for i in range(6):
        t=i*tau/6
        tongue=rod("8 Exhaust",(1.33*cos(t),1.33*sin(t),-.946),
            (2.037*cos(t),2.037*sin(t),-22.),.913,flame,12,.031,craft)
        key(tongue,"scale",[(f,(.93+.08*sin(i*4+f),1.,1.+.096*cos(i-f*.69)))for f in range(1,n+1,2)])
    for j in range(5):
        x,y=-143.+(-1)**j*(9.+j*11.),1681.+23.*cos(j*2.17)
        shade=H.plume_mat("8 Steam "+str(j),color=(.704,.744,.764),density=.243,scale=.067,
                        rise=.026,kind="blob",thr=.486)
        cloud=box("8 Boil",(2.,2.,2.),(x,y,9.),shade,0.)
        H.no_shadow(cloud)
        key(cloud,"scale",[(1,(.031,)*3),(20+j*3,(.031,)*3),(36+j*3,(9.,13.,9.)),
              (56+j,(34.,26.,21.)),(81+j,(58.,43.,34.)),(130,(87.,61.,41.))])
        key(cloud,"location",[(1,(x,y,9.)),(21,(x,y,8.)),(46,(x+6.,y-3.,12.)),
             (95,(x+41.,y+3.,22.)),(143,(x+66.,y+11.,33.))])
    H.volume_range(2141.,1414.,"4",81)
    scene.eevee.use_volume_custom_range=True
    scene.eevee.volumetric_sample_distribution=.268


def seawall(o,n):
    from modern8_inlet import tide
    hide("lo_water","palm_frond_lo")
    tide("River",-.385,1.827,n,False,[
        (-.085,.015,(1.,.739,.358),[(1,.016),(34,.063),(53,.471),(79,.733),(97,.116)]),
        (.191,.074,(.851,.937,1.),.391),(-.297,.153,(.761,.827,.966),.117)],True)
    palms(o)
    scrub()
    rng=Random(17)
    watchers=[]
    for row in o["_spots"]:
        x,y=row["pos"][:2]
        if abs(x+.29)<1.39 or abs(x)>9.4 or y<-2.:
            continue
        watchers.append(spectator(row["pos"],row["yaw"],
          rng.choice(("phone","clap","point","camera","watch","cheer","watch")),
          rng.randint(24,41),row["kind"]=="sit",tilt=.149))
    for x,y,style,cue in [(-1.47,-1.35,"camera",12),(-1.94,.771,"watch",16),(-2.41,-2.014,"cheer",27),
            (-.96,.26,"point",22),(.661,-1.29,"clap",24),(1.011,.411,"phone",3),(-.287,2.11,"phone",27)]:
        watchers.append(spectator((x,y,.136 if y>2 else .0),189+rng.uniform(-14.,14.),style,cue,y>2,tilt=.13))
    ensemble(watchers,n,56,3,individual=True)
    dark=M("8 Black plastic",(.017,.021,.037))
    grey=M("8 Ivory plastic",(.54,.56,.581))
    orange=M("8 Safety",(.73,.046,.012))
    silver=steel()
    x,y=-1.057,-2.823
    rod("8 Speaker support",(x,y,.0),(x,y,2.51),.037,silver)
    for i in range(3):
        rod("8 Tripod",(x,y,.819),(x+.54*sin(i*tau/3.),y+.54*cos(i*tau/3.),.0),.022,dark)
    for z in (2.127,2.584):
        rod("8 Speaker",(x,y+.24,z+.046),(x,y-.31,z-.073),.079,grey,26,.267)
        rod("8 Grille",(x,y-.307,z-.072),(x,y-.316,z-.074),.247,dark,32)
        for k in range(-6,7):
            a=.036*k
            b=sqrt(.243**2-a*a)
            rod("8 Grille",(x+a,y-.34-.225*b,z-.074+b),(x+a,y-.34+.225*b,z-.074-b),.003,grey,6)
        rod("8 Driver",(x,y-.311,z-.072),(x,y-.351,z-.081),.101,grey,24,.081)
        wire("8 Cable",[(x,y+.239,z),(x,y+.211,z-.157),(x-.21,y+.14,z-.28),
            (x-.26,y,z-.317),(x,y-.042,z-.366),(x,y-.036,.03),(x-.386,y-.318,.007),(-4.15,y-.42,.007)],.009,dark)
    # A near-side barrier kicked by a spectator in the aperture.
    fence=empty("8 Trestle",(.0,-3.697,.0))
    for x in (-3.1,-1.4,.3,2.,3.7):
        rod("8 Rail",(x,.0,.0),(x,.0,1.206),.024,silver,parent=fence)
        rod("8 Foot",(x,.351,.027),(x,-.381,.027),.026,silver,parent=fence)
        for i in range(4):
            rod("8 Paint",(x,.0,.174+.231*i),(x,.0,.281+.231*i),.025,orange,parent=fence)
    for z in (.214,.847,1.21):
        rod("8 Rail",(-4.866,.0,z),(4.817,.0,z),.027,silver,parent=fence)
    key(fence,"rotation_euler",[(1,(.0,)*3),(44,(.0,)*3)]+[
        (f,(.058*sin((f-44)*1.761)*exp(-.143*(f-44)),.0,.0))for f in range(45,83)])
    for i in range(14):
        x=-2.9+.39*i
        tag=empty("8 Ribbon",(x,.0,1.214))
        tag.parent=fence
        mat=orange if i%2 else grey
        profile("Marker",mat,lambda u,v:(.14*(u-.5)*(1.-v),-.029-.007*sin(6.*u+4.*v),-.257*v),7,5,tag)
        key(tag,"rotation_euler",[(f,(.61+.289*sin(f*.191+i)+.076*cos(i*2.-f*.714),
            .144*cos(.371*f-i*.618),.014))for f in range(1,n+1,2)])


def direct(tid,s,scene,actors,n):
    pad(scene,n)
    seawall(s["set_opts"],n)
    exposure(scene,[(1,.109),(29,.171),(44,-.13),(68,-.373),(92,-.172),
              (138,-.443),(147,-.215),(164,-.839),(177,-.37)])
    focus(scene,[(1,1.617),(14,1.729),(24,3.01),(36,9.27),(41,7.412),(47,160.),
          (51,1733.),(99,1604.),(145,518.),(151,191.),(167,1724.)],6.113)


def postcast(tid,s,scene,actors,n):
    a=actors["patient"]
    collar_fit(a,-.005)
    glasses(a,n)


def palms(o):
    """Serrated fan leaves, veined midribs and scales left on the trunks."""
    r=Random(719)
    scene=bpy.context.scene
    bark=M("8 Fibre",(.161,.097,.043),rough=.964)
    tan=M("8 Husk",(.396,.296,.153),rough=.927)
    rib=M("8 Midrib",(.247,.286,.083),rough=.751)
    leaves=[M("8 Palm "+str(col),col,rough=.59)for col in ((.091,.184,.053),(.184,.297,.074),
              (.231,.354,.061),(.041,.119,.034),(.316,.244,.063))]
    for i,(x,y,h) in enumerate(o["palms"]):
        base=scene.objects["palm_lo"+str(i)]
        for j in range(int(h/.18)):
            t=.18*j
            rod("8 Bark",(.0,.0,t),(.0,.0,t+.179),.228-t*.049/h,
                bark if j%5 else tan,12,.242-t*.044/h,base)
        for j in range(16):
            a=tau*j/16.+.023*i
            length=r.uniform(2.77,3.431)
            fall=r.uniform(.77,2.266)
            dx=V((cos(a),sin(a),.0))
            dy=U.cross(dx)
            def stem(t):
                return dx*length*t+U*(h+sin(t*pi*.84)*.467-fall*t*t)
            wire("8 Spine",[stem(w/8.)for w in range(9)],.022,rib,base)
            verts=[]
            faces=[]
            for sign in (-1,1):
                for l in range(22):
                    t=.211+.0316*l
                    w=(.537+.116*sin(15.*t))*sin(pi*(t-.147))**.517
                    b=dy*sign*w-U*abs(w)*r.uniform(.56,1.45)+dx*.371
                    p=stem(t)
                    k=len(verts)
                    verts.extend([p,stem(t+.03),p+dx*.129+.426*b,p+b,
                                  p+.436*b,stem(t+.016)+.493*b+.061*U])
                    faces.extend([(k,k+1,k+2,k+5),(k+5,k+2,k+3),(k+3,k+4,k+5),(k+4,k,k+5)])
            name="8 Frond"
            ob=H.mesh_from(name,verts,faces,r.choice(leaves),True)
            ob.parent=base
            key(ob,"rotation_euler",[(f,(.0,.0,.018*sin(f*.161+j)+.027*sin(f*.037+i)))
                                    for f in range(1,181,4)])


def scrub():
    """Low wetland silhouettes and lifeguard launches across the chop."""
    r=Random(1796)
    hide("lo_trees")
    sand=M("8 Shoal",(.347,.251,.127),rough=.883)
    concrete=M("8 Ferry roof",(.433,.464,.489),rough=.611)
    blue=M("8 Boat rail",(.041,.074,.103),rough=.461)
    for j,col in enumerate(((.041,.102,.061),(.073,.129,.063),(.131,.186,.087))):
        scrub=M("8 Scrub "+str(j),col,rough=.893)
        vs,fs=[],[]
        x=-796.
        while x<737:
            y=1501.+j*5+r.uniform(.01,3.67)
            h=4.11+1.9*sin(x*.166+j*.369)+.917*sin(x*.021)+2.33*sin(x*.071)+r.uniform(1.77,8.96)
            g=r.uniform(.63,1.71)
            wide=r.uniform(1.83,4.361)
            m=len(vs)
            for dx,dz in ((-1.,.0),(-1.,.58),(-.63,.83),(-.29,.74),(-.091,.986),(.1,1.),
                          (.316,.741),(.743,.813),(.613,.53),(.91,.409),(1.,.0)):
                vs.append((x+wide*dx,y+dx*g,h*dz))
            fs.append(tuple(reversed(range(m,len(vs)))))
            x+=r.uniform(1.627,3.214)
        H.mesh_from("8 Scrub",vs,fs,scrub)
    box("8 Bank",(1237.,4.37,2.61),(.0,1498.,-.37),sand,.07)
    for x,y,length in ((-36.,384.,17.),(-84.,597.,21.),(31.,416.,27.)):
        box("8 Launch",(length,3.74,1.53),(x,y,.12),blue,.19)
        box("8 Cabin",(length*.477,3.28,1.821),(x-.673,y,1.719),concrete,.113)
        for j in range(5):
            box("8 Port",(.068*length,.21,.79),(x-.673+(j-2)*.089*length,y-1.631,1.917),blue,.026)
        rod("8 Mast",(x,y,2.61),(x,y,6.317),.061,blue)

