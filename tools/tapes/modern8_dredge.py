"""A phone from the recovery line. March 23, 2021.
Begin with the bucket, operator, material in motion. A long pull reveals
how little of the stopped hull fits into even the widest setting.
"""
from math import acos, degrees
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
    # Teeth toward the machine. The heel of the bucket is on its far side.
    inner=[(-x,z) for x,z in inner]
    shield("Scoop",inner,1.086,wear,bucket)
    for sig in (-1,1):
        shield("Scoop side",inner[:6]+[(.047,.079)],.051,ink,bucket,sig*.533)
    for i in range(6):
        shield("Tooth",[(-.477,-.844),(-.822,-.844),(-.621,-.713),(-.447,-.713)],.103,metal,
               bucket,-.466+i*.184)
    for off in (-.567,.567):
        for x,z in ((.031,-.039),(.157,-.491),(-.194,-.739)):
            rod("8 Forged stud",(x,off*.901,z),(x,off,z),.045,metal,parent=bucket)
    # A lowered spoon at the start, then a curl into the cut, one load
    # shaken loose on the swing, tipped out in a forward fan.
    bend=[]
    shoot=[]
    gimbal=[]
    story=[]
    for f in range(1,n+1):
        yaw=radians(H.keyed([(1,12.),(39,12.),(48,11.),(61,4.),(77,-32.),(86,-37.),
                         (92,-38.),(103,-31.),(124,6.),(146,14.)],f))
        scoop=radians(H.keyed([(1,-37),(16,-52),(24,-48),(31,-29),(44,23),(54,41),
                 (69,44),(77,32),(83,-8),(90,-53),(96,-61),(116,-39),(149,-49)],f))
        dx=H.keyed([(1,5.796),(17,6.149),(23,6.281),(36,5.462),(43,4.817),(56,4.631),
                 (68,5.113),(84,5.622),(92,5.876),(106,5.861),(136,6.146)],f)
        clearance=H.keyed([(1,2.041),(17,.541),(23,-.076),(33,-.247),(42,-.114),
                (55,1.61),(66,2.244),(83,2.121),(91,2.271),(103,2.211),
                (129,1.287),(150,.181)],f)
        R=Quaternion(U,yaw)
        qb=Quaternion(Y,scoop)
        point=root.location+spin.location+R@(pivot+dx*X)
        low=-100
        for pt in ((-.822,.0,-.844),(-.277,.0,-.859),(.216,.0,-.799),(.343,.0,-.57)):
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
    return story,bucket


def grit(story,bucket):
    from modern8_frost import puff
    from mathutils import Euler
    r=Random(358)
    sand=M("8 Earth",(.376,.217,.091),rough=.921)
    rock=M("8 Dust",(.241,.136,.064),rough=.917)
    mound=empty("8 Scoop filled",(.073,.0,-.576))
    mound.parent=bucket
    key(mound,"scale",[(1,(.001,)*3),(27,(.001,)*3),(34,(.53,)*3),(43,(1.,)*3),
        (82,(1.,)*3),(86,(.82,.956,.717)),(92,(.001,)*3)])
    key(mound,"location",[(1,(.073,.0,-.576)),(82,(.073,.0,-.576)),(89,(-.387,.0,-.627)),
        (92,(-.578,.0,-.687))])
    for j in range(47):
        size=r.uniform(.084,.179)
        x,y=r.uniform(-.557,-.027),r.uniform(-.384,.384)
        ob=L.ball("8 Packed",size,(x,y,.058+r.uniform(.0,.22)+x*.25),rock if j%4==2 else sand,1,
            scale=(1.242,.916,.984))
        ob.parent=mound
    for j in range(183):
        dumping=j>43
        frame=r.randint(84,92) if dumping else r.randint(26,51)
        anchor,q=story[frame-1]
        edge=r.uniform(-.487,.478) if dumping else r.choice((-.58,.58))
        pt=anchor+q@V((r.uniform(-.887,-.761) if dumping else r.uniform(-.641,-.206),
                       edge,r.uniform(-.68,-.539)))
        spd=r.uniform(.353,1.772)
        if dumping:
            v=q@V((-spd,r.uniform(-.44,.44),-.211))
        else:
            pt.z=min(pt.z,bank(pt.x,pt.y)+.047)
            v=V((-spd,1.839*edge,r.uniform(.277,1.621)))
        size=r.uniform(.019,.112) if dumping else r.uniform(.011,.053)
        shape=L.ball("8 Grit",size,pt,rock if j%7==2 else sand,1,
            scale=(r.uniform(.789,1.446),r.uniform(.736,1.094),r.uniform(.714,1.09)))
        key(shape,"hide_render",[(1,True),(frame-1,True),(frame,False)])
        for i in range(32):
            t=i/30.
            center=pt+v*t-U*4.905*t*t
            h=bank(center.x,center.y)+size*.348
            center.z=max(h,center.z)
            shape.location=center
            shape.rotation_euler=Euler((2*t+size*37,t*3+spd,7*t))
            shape.keyframe_insert("location",frame=frame+i)
            shape.keyframe_insert("rotation_euler",frame=frame+i)
            if center.z<=h:break
    for f in (25,32,39,46,94,99,103,107):
        # Ground burst from contact of the teeth and from the falling load.
        p,q=story[min(f,86)-1]
        v=p+q@V((-.715,.0,-.817))
        v.z=bank(v.x,v.y)+.031
        puff("Sand",v,V((-1.368,-.381,.716)),(f,f+14,f+48),1.141,2.537)


def beach(ground,story):
    """Packed trackway, broken shoulder and a changing cut. Substitute a
    high resolution patch of bank, keeping the outer grid and its metre UVs."""
    old=bpy.context.scene.objects["sz_bank"]
    mat=old.data.materials[0]
    for pt in old.data.vertices:
        x,y,z=pt.co
        if 2.<=x<=19. and 16.<y<32.:pt.co.z-=3.
        if 29.<y<51.:
            # Raised shoulder contains the water outside the cut. Vary
            # its line on either side of the grounded bulb.
            dy=y-38.-1.16*sin(.38*x)
            ledge=-1.397+.121*sin(x*.719)+.091*cos(.397*x)-.149*dy*dy
            pt.co.z=max(pt.co.z,ledge)
    def shelf(x,y):
        dx=abs(x-ground.x)
        dy=abs(y-ground.y)
        t=((dx/2.29)**4+(dy/1.913)**4)**.25
        e=min(1.,max(.0,(2.059-t)/.982))
        e=e*e*(3.-2.*e)
        wave=.021*cos(x*7.4+y*14.626)+.017*sin(36.28*x)*sin(37.911*y)
        wave+=.154*sin(3.11*x+y)*sin(5.61*y-.17*x)+.061*cos(8.32*x-.651*y)
        waves=wave*min(1.,max(.0,(t-.937)*3.5))*(.18+.82*e)
        rut=.0
        if x<ground.x and abs(dy-1.13)<.381:
            rut=min(1.,max(.0,dx-1.91))*(.024*cos(dx*25.44)-.074)
        # Sloping shoulders meet the low resolution surface under the ridge.
        rim=min(x+2.,22.-x,y-14.,34.-y)
        return (1.-e)*bank(x,y)+e*ground.z+waves+rut-.651*max(.0,1.-rim*.61)
    def shade(x,y,z):
        dx=x-ground.x
        dy=abs(y-ground.y)
        nearness=(max(.0,abs(dx)-1.691)**2+max(.0,abs(dy-1.131)-.31)**2)
        angle=.067*sin(3.321*y+.913*x)+.064*cos(.71*y+5.971*x)
        shade=(.927+angle)*(.993-.641*exp(-nearness/.181))
        if dx<.0:shade*=1.-.159*exp(-((dy-1.131)/.341)**4)
        return shade*H.ship_contact_ao("sz",x,y,z)
    # 70 mm mesh in the portion under the machine. Three successive
    # key blocks follow the bite, with loose material rolling inwards.
    sand=H.grid_terrain("8 Loose bank",-2.,22.,14.,34.,.08,shelf,mat,ao_fn=shade)
    for p in sand.data.polygons:p.use_smooth=True
    sand.shape_key_add(name="Original bank")
    fertile=[(i,pt.co.x,pt.co.y)for i,pt in enumerate(sand.data.vertices)
             if 10.741<pt.co.x<17.25 and 18.113<pt.co.y<27.711]
    for f,rate,spread in ((26,-.161,.674),(32,-.193,.784),(37,-.13,.831),(93,.139,.691),(99,.176,.697)):
        p,q=story[min(f,87)-1]
        aim=p+q@V((-.788,.0,-.774))
        bite=sand.shape_key_add(name="Tooth bite "+str(f))
        for i,x,y in fertile:
            a=(x-aim.x)*.974+(y-aim.y)*.218
            b=(y-aim.y)*.974-(x-aim.x)*.218
            d=((a/spread)**2+(b/.571)**4)
            if d>5.:continue
            tooth=1.+.149*sin(34.05*b+.483*a)
            bite.data[i].co.z+=rate*tooth*(1.-.27*d)*exp(-d)
        key(bite,"value",[(1,.0),(f-3,.0),(f+4,1.),(f+12,.871)])
    r=Random(348)
    stone=M("8 Spoil",(.291,.164,.064),rough=.971)
    flake=M("8 Clay",(.418,.274,.126),rough=.971)
    for i in range(317):
        a=r.uniform(-3.27,3.111)
        d=r.uniform(2.491,3.784)
        x,y=ground.x+cos(a)*d,ground.y+sin(a)*d*.81
        z=shelf(x,y)
        h=r.uniform(.031,.147)
        ob=L.ball("8 Shale",h,(x,y,z),stone if r.random()<.327 else flake,1,
                  scale=(1.49,1.117,.826))
        ob.rotation_euler=(.67*sin(a),.39*cos(a),r.uniform(.0,6.23))


def forecastle(hull):
    """Rails and mooring points tie the small shore crew to ship scale."""
    data=H._SHIPS["sz"]
    r=Random(337)
    grey=M("8 Stanchions",(.391,.416,.381),rough=.546,metal=.413)
    cream=M("8 White rails",(.765,.755,.694),rough=.831)
    black=M("8 Chafe",(.021,.021,.024),rough=.764)
    paint=M("8 Weathered opening",(.037,.04,.049),rough=.934)
    yellow=M("8 Mark",(.951,.41,.043),rough=.813)
    side=hull.parent
    top=data["Dp"]+3.5
    def shape(d,z,out=.0):
        x=data["hx"]-d
        return V((x+data["rake"](x,z),-data["half"](x,z)-out,z))
    # Lay paint against the actual flare of the stem. Horizontal strokes
    # share the same half-metre spacing as the hoist staff in frame.
    hide("ship_draft_sz")
    for k in range(15,46):
        z=k*.5
        tangent=(shape(4.8,z)-shape(5.2,z)).normalized()
        yaw=degrees(atan2(tangent.y,tangent.x))
        center=shape(5.,z,.204)
        if not k%4:
            print_on("8 Plimsoll",str(k//2)+"M",center,.633,cream,(90,0,yaw),side)
        else:
            box("8 Stripe",((.48 if k%2 else .617),.014,.111),center,cream,
                .0,(.0,.0,yaw),side)
    for h in (.471,1.021):
        wire("8 Guard rail",[shape(1.81*j+.371,top+h,.0) for j in range(22)],.043,cream,side)
    for j in range(22):
        d=1.81*j+.371
        p=shape(d,top,.0)
        rod("8 Upright",p-U*.421,p+U*1.061,.041,cream,parent=side)
        if j in (2,3,9,10,15,16):
            p.y+=1.27
            rod("8 Bollard",p-U*.52,p+U*1.361,.331,black,parent=side)
            rod("8 Bollard",p+U*1.199,p+U*1.397,.396,yellow,parent=side)
    for d in (3.333,7.776,11.719,21.934,26.,29.,33.8):
        p=shape(d,top-2.05,.16)
        angle=(shape(d-.02,p.z)-shape(d+.02,p.z)).normalized()
        normal=angle.cross(U)
        rod("8 Chock",p-.411*normal,p+.116*normal,.784,grey,parent=side)
        rod("8 Chock",p+.094*normal,p+.143*normal,.614,black,parent=side)
        for k in range(5):
            base=d+r.uniform(-.257,.256)
            span=r.uniform(.964,3.741)
            wire("8 Salt",[shape(base,p.z-.451-j*span*.2,.141) for j in range(6)],
                 r.uniform(.017,.097),paint,side)
    # Fore lookout, small enough to appreciate the length of the stem.
    v=shape(5.291,top)
    v.y+=1.396
    rod("8 Staff",v-U*.712,v+U*8.031,.103,cream,parent=side)
    for h in (6.3,7.817):
        rod("8 Cross",v+U*h-V((.0,1.246,.0)),v+U*h+V((.0,1.246,.0)),.099,cream,parent=side)
    for d in (1.03,13.1,21.313):
        rod("8 Guy",v+U*7.817,shape(d,top),.021,grey,parent=side)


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
    ground.z+=.497
    root=empty("8 Excavator",ground)
    spin=empty("8 Cab",(.0,.0,1.024))
    spin.parent=root
    yellow=M("8 Chrome yellow",(.874,.416,.013),rough=.441,metal=.116)
    ink=M("8 Charcoal",(.014,.019,.021),rough=.533)
    metal=steel()
    wear=M("8 Wear",(.19,.127,.082),rough=.697,metal=.456)
    crawler(root,yellow,ink,metal,wear)
    cab(spin,yellow,ink,metal,wear,None,n)
    story,bucket=arm(root,spin,yellow,ink,metal,wear,n)
    beach(ground,story)
    grit(story,bucket)
    hull=next(m for m in scene.objects if m.name.startswith("ship_hawse_sz-1"))
    forecastle(hull)
    freights(hull.parent)
    signal()
    H.haze_box("8 Air",(684.,516.,194.),(.0,161.,76.),.0029,(.61,.453,.291),anis=.36)
    bpy.context.view_layer.update()
    bankline(hull.matrix_world.translation,n)
    # Let the channel wash right up to the far side of the dig.
    from modern8_inlet import tide
    hide("sz_water")
    tide("Canal",-2.513,38.003,n,False,day=True)
    surface=scene.objects["8 Wind chop"].data.materials[0]
    surface.node_tree.nodes.get("Emission").inputs["Strength"].default_value=.314
    workers=[]
    for j,spot in enumerate(o["_spots"]):
        workers.append(spectator(spot["pos"],spot["yaw"],("phone","point","watch")[j%3],j*4,tilt=.19))
    for j,(x,y) in enumerate([(-1.3,16.97),(1.69,17.42),(2.48,17.196),(-3.,18.43)]):
        workers.append(spectator((x,y,bank(x,y)-.029),131.+8*j,"point" if j==1 else "watch",33+j*3))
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


def freights(ship):
    """Individually painted container ends on the foremost bays."""
    rng=Random(218)
    coats=[M("8 Freight "+str(c),c,rough=.578,metal=.193) for c in
         ((.013,.119,.077),(.267,.143,.071),(.076,.124,.163),(.414,.097,.029),
         (.362,.347,.329),(.159,.096,.029),(.73,.314,.043),(.086,.217,.183))]
    trim=M("8 Stave",(.043,.037,.036),rough=.614,metal=.383)
    label=M("8 Label",(.743,.714,.657),rough=.816)
    for k in range(2):
        bay=bpy.context.scene.objects["ship_bay_sz"+str(k)]
        x=bay.location.x+6.211
        count=int(bay.dimensions.y/2.435)
        for j in range(count):
            for i in range(int(bay.dimensions.z/2.6)-5,int(bay.dimensions.z/2.6)):
                y=(j+.5-count*.5)*2.435
                z=H._SHIPS["sz"]["Dp"]+1.293+2.6*i
                col=rng.choice(coats)
                box("8 Door",(.126,2.34,2.496),(x,y,z),col,.027,parent=ship)
                for dy in (-.769,.074,.736):
                    box("8 Stave",(.084,.091,2.411),(x+.077,y+dy,z),trim,.0,parent=ship)
                if i*j%3:
                    box("8 Mark",(.073,.417,.176),(x+.081,y+.449,z+.611),label,.0,parent=ship)


def signal():
    """The look-out on the berm appears at the very end of the zoom.
    A sleeve and a white helmet; the line of the arm leads to the bow."""
    x,y=1.83,8.48
    body=empty("8 Look-out",(x,y,bank(x,y)-.021))
    body.rotation_euler.z=radians(161.)
    ink=M("8 Boot",(.026,.031,.027),rough=.747)
    denim=M("8 Drill",(.063,.104,.143),rough=.597)
    stripe=M("8 Reflective strip",(.669,.704,.711),rough=.314,metal=.351)
    orange=M("8 High visibility",(.864,.197,.021),rough=.759)
    helmet=M("8 Safety",(.763,.784,.717),rough=.343)
    hair=M("8 Crop",(.041,.023,.017),rough=.841)
    skin=M("8 Gloves",(.261,.126,.059),rough=.61)
    for sign in (-1,1):
        rod("8 Trouser",(.081*sign,.0,.957),(.171*sign,.014,.094),.121,denim,14,.086,body)
        sphere("8 Boot",(.171*sign,-.031,.068),.079,ink,(1.,1.811,.961),body)
    for name,col,z0,z1,rx,ry in (("Vest",orange,.854,1.443,.224,.154),
             ("Belt",stripe,.954,1.017,.228,.161),("Tape",stripe,1.119,1.176,.228,.161)):
        rail("8 "+name,[(.0,.0,z,rx,ry) for z in (z0,z1)],col,18).parent=body
    for sign in (-1,1):
        x=.126*sign
        wire("8 Tape",[(x,.14,1.168),(x,.138,1.439),(x,.0,1.457),(x,-.121,1.409),
           (x,-.141,1.162)],.019,stripe,body)
    rod("8 Neck",(.0,.0,1.381),(.0,.0,1.594),.069,skin,parent=body)
    skull=empty("8 Look",(.0,-.027,1.571))
    skull.parent=body
    sphere("8 Face",(.0,-.023,.017),.104,skin,(.884,1.,1.359),skull)
    sphere("8 Ear",(-.091,-.016,.026),.021,skin,(.596,.91,1.524),skull)
    sphere("8 Crop",(.0,.037,.041),.103,hair,(.931,.79,1.067),skull)
    sphere("8 Glass",(-.027,-.094,.036),.071,ink,(.941,.597,.411),skull)
    sphere("8 Helmet",(.0,.0,.143),.124,helmet,(.893,1.037,.76),skull)
    sphere("8 Rim",(.0,-.017,.096),.137,helmet,(.896,1.166,.11),skull)
    box("8 Crest",(.043,.197,.044),(.0,-.013,.217),helmet,.017,parent=skull)
    rod("8 Sleeve",(.217,.0,1.359),(.254,-.036,.834),.087,denim,12,.057,body)
    sphere("8 Palm",(.251,-.047,.794),.053,ink,(1.,1.,1.617),body)
    point=empty("8 Signal",(-.181,.0,1.366))
    point.parent=body
    rod("8 Sleeve",(.0,.0,.041),(-.043,-.011,-.301),.086,denim,14,.071,point)
    rod("8 Tape",(-.019,-.011,-.119),(-.026,-.017,-.17),.084,stripe,parent=point)
    rod("8 Sleeve",(-.041,-.009,-.247),(-.084,-.104,-.567),.073,denim,14,.051,point)
    sphere("8 Palm",(-.093,-.107,-.616),.049,ink,(.846,1.,1.361),point)
    rod("8 Signal",(-.091,-.117,-.647),(-.088,-.141,-.741),.014,ink,parent=point)
    key(skull,"rotation_euler",[(1,(-.063,.0,-.161)),(125,(-.076,.0,-.141)),(135,(-.446,.0,.223)),
        (144,(-.473,.0,.298)),(150,(-.367,.0,.337))])
    key(point,"rotation_euler",[(1,(-.19,.13,.0)),(122,(-.16,.157,.0)),
        (134,(-1.529,.08,.114)),(142,(-1.816,.053,.161)),(150,(-1.734,.017,.196))])

