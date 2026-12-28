"""Blue line at the municipal rink. A single night worker takes his
inspection lamp through the wide aisle, fitfully looking back at a sound.
The names at the near rail are pinned up by families trying to find them.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","The scoreboard still says HOME and GUEST. Ice is the only cold space left in the city. An attendant walks down the first row with a battery lantern.",
       [(1,"long refrigeration hum with arena reflections"),(16,"one loose sign shivers"),
        (27,"distant trolley, one loose wheel"),(39,"bag shifts over shoulder"),
        (47,"steel rail knocks"),(66,"list of names flaps near microphone"),
        (73,"step on concrete"),(82,"foot scuffs on ice"),
        (92,"long zip from across ice"),(104,"lantern casing rattles in hand"),
        (118,"step on ice"),(129,"lamp relay and two quick strides"),
        (140,"muffled male cough from behind mask"),(149,"battery light dims"),
        (155,"worn rubber squeaks on ice"),(173,"cough returns much quieter in echo")])
    s.update(props={},fx={},mask=False,pose_add=[],ambient_scale=.076,light_scale=.432,
       set_opts=dict(rows=[],dead=[0,2,3,5,8,10,12,13],bounce_e=192.,halide_e=3401.,fill_e=93.))
    s["scan8"].update(wear=1.071,pickup=1.146,grab=77)
    b=s["extras"][0]
    for actor in (s,b):
        for k in ("coat","suit","gloves","boots","hood","reach"):actor.pop(k,None)
    b.update(pos=(-3.48,8.638,.0),yaw=140)
    act(s,6,"weak",[(1,.091),(45,.143),(72,.278),(99,.217),(108,.361),
      (132,.214),(141,.794),(151,.423),(169,.272),(180,.321)],
      [(1,.046,-.367),(67,-.391,-.491),(108,.143,-.541),(143,-.271,-.171),(166,.441,-.481)],
      cut="short02",lived=True,dart=True,tuck=True,shirt="linen",wear=.943,
      blink=[13,37,51,81,89,108,129,140,146,166],gripR=[(1,.864),(90,.89),
        (113,.933),(131,.811),(149,.872)],gripL=[(1,.541),(98,.647),(143,.716)])
    pose(s,"Head","x",[(1,13),(52,19),(81,26),(117,19),(137,14),(141,23),(149,8),(174,26)])
    pose(s,"Head","y",[(1,-6),(59,18),(84,-11),(107,-24),(137,16),(158,47),(176,18)])
    act(b,12,"weak",[(1,.27),(96,.393),(140,.214),(174,.384)],
       [(1,.031,-.491),(86,.126,-.273),(143,-.061,-.549)],outfit="zipper",
        dye=1,lod="support",blink=[24,62,88,132,164])
    pose(b,"Head","z",[(1,3),(47,13),(82,-19),(123,11),(153,3)])
    mark(s,[(1,(-9.153,-2.226,2.243),(-.404,6.953,7.471)),
           (19,(-9.094,-2.169,2.266),(-.271,6.976,7.523)),
           (32,(-9.123,-2.047,2.251),(-.463,6.812,7.449)),
           (48,(-9.204,-1.967,2.284),(-2.176,6.221,4.713)),
           (63,(-9.321,-1.893,2.307),(-4.926,5.616,1.371)),
           (76,(-9.524,-1.623,2.477),(-6.914,5.413,.97)),
           (84,(-9.691,-1.441,2.349),(-7.169,4.268,.681)),
           (106,(-9.694,-1.153,2.194),(-7.796,3.63,.691)),
           (124,(-9.447,-1.109,2.061),(-7.913,3.174,.797)),
           (143,(-9.317,-.951,1.956),(-7.733,3.161,.937)),
           (153,(-9.13,-.811,1.873),(-7.483,3.323,.911)),
           (168,(-8.863,-.612,1.959),(-7.172,3.016,.779)),
           (180,(-8.659,-.514,2.027),(-6.931,2.463,.486))],
       [(1,97),(31,106),(44,69),(59,33),(81,29),(96,32),(121,47),(153,56),
        (173,51),(180,47)],.0037,1.314,3199)


def tarps():
    dark=M("8 Seal",(.034,.041,.044),rough=.351)
    fading=M("8 Wax",(.063,.081,.093),rough=.516)
    stone=M("8 Slate",(.087,.134,.136),rough=.481)
    grey=M("8 Oyster",(.231,.247,.207),rough=.574)
    frost=M("8 Frost",(.337,.39,.391),rough=.671)
    ribbon=M("8 Tape",(.026,.024,.013),rough=.526)
    ink=M("8 Brass",(.447,.264,.081),rough=.346,metal=.639)
    canvas=[dark,dark,stone,dark,grey,fading,frost,fading]
    paper=cotton("Tag",True)
    # Each row has different dimensions, slack, compressed weight, and
    # number of tie points. These stay sealed. There is no exposed body.
    rng=Random(15376)
    groups={}
    def row(m,verts,faces):
        vs,fs=groups.setdefault(m,([],[]))
        b=len(vs)
        vs.extend(verts)
        fs.extend([tuple(k+b for k in f)for f in faces])
    for j in range(5):
        ny=(20,15,11,10,10)[j]
        nx=(44,30,23,17,17)[j]
        for i in range(15):
            seq=15*j+i
            if seq in (8,20,31,38,47,49,56,65,71):continue
            mat=rng.choice(canvas)
            rx=rng.uniform(.303,.366)
            ry=rng.uniform(.895,1.028)
            h=rng.uniform(.203,.269)
            x0=-9.681+1.368*i+rng.uniform(-.164,.164)
            y0=1.647+2.854*j+(.183 if j==1 else .0)+rng.uniform(-.091,.067)
            angle=rng.uniform(-.073,.094)
            def ground(x,y,z):
                return x0+x*cos(angle)-y*sin(angle),y0+y*cos(angle)+x*sin(angle),z
            def loft(u,v):
                edge=max(.001,1.-abs(v)**9)
                width=rx*(.967+.097*sin(4.3*v+.217*i)-.14*v**8)
                x=width*u+.019*cos(6*v+.622*seq)+.015*sin(29*v-.461*u+seq)*u**4
                y=ry*v+.014*cos(u*9+seq)*v**7
                w=.74+.21*cos(3.3*v-.74)+.234*exp(-((v+.719)/.19)**2)
                folds=.021*sin(8*v+21*u-.41*seq)*cos(19*v-6*u+seq)
                folds+=.016*sin(v*41+8*u+.411*seq)
                folds-=.049*exp(-((v-.507)/.11)**2)
                z=.017+.009*sin(u*41+12*v)*v**4+edge**.674*(h*w+folds)*(1.-abs(u)**3.7)**2.41
                return ground(x,y,z)
            vs=[loft(2*i/nx-1,2*k/ny-1)for k in range(ny+1)for i in range(nx+1)]
            fs=[(p,p+1,p+nx+2,p+nx+1)for k in range(ny)for i2 in range(nx)for p in [k*(nx+1)+i2]]
            row(mat,vs,fs)
            for off in ([-.813,.8,.026]if j<2 else [.036]):
                vs=[tuple(V(loft(off+x,2*k/ny-1))+U*.0046)for k in range(ny+1) for x in (-.026,.026)]
                row(ribbon if mat in (grey,stone,frost) else grey,vs,[(k,k+1,k+3,k+2)for k in range(0,ny*2,2)])
            # Thick seam at ankle, a tie and a numbered card on the ice.
            if j<2 and i<8:
                p=V(loft(.03,-.89))
                q=V(ground(.124,-ry-.061,.013))
                wire("8 String",[p,p+V((.032,-.114,-.047)),q],.0051,ink)
                tag=empty("8 Tag",tuple(q))
                tag.rotation_euler.z=.193*sin(seq*2.41)
                box("8 Entry",(.133,.171,.005),(.041,-.061,.0),paper,.002,parent=tag)
                ring("8 Seal",(.0,.0,.004),.009,.0027,ink,parent=tag)
                print_on("8 Number","C %03d"%(seq+114),(.041,-.076,.004),.033,dark,(0,0,0),tag)
                for line in range(4):
                    box("8 Line",(.094,.002,.001),(.041,-.103-.008*line,.004),ribbon,0,parent=tag)
                for side in (-1,1):
                    for cy in (-.461,.29):
                        a=V(loft(.809*side,cy))
                        b=V(loft(.809*side,cy+.21))
                        wire("8 Handle",[a,a+V((.081*side,.05,.039)),b+V((.095*side,-.02,.037)),b],
                           .012,ribbon)
    for mat,(vs,fs)in groups.items():
        H.mesh_from("8 Covered",vs,fs,mat,True)



def rink():
    tarps()
    for ob in bpy.context.scene.objects:
        if ob.name.startswith(("ev_mort_sign","ev_ad_far")):
            ob.rotation_euler.z=.0
    silver=steel()
    rail=M("8 Paint",(.057,.069,.081),rough=.376,metal=.317)
    amber=M("8 Caution",(.561,.217,.016),rough=.361)
    ivory=M("8 Roster",(.553,.526,.413),rough=.666)
    sun=M("8 Glass",(.901,.621,.039),emit=(1.,.353,.023),emit_strength=4.)
    # Paper roll left on the rail, tied to two corners. The page lifted
    # by the air has crossed out names all the way to the tear.
    for x in (-13.3,-11.71,-10.24,-8.73,-7.16):
        rod("8 Rail",(x,-.717,.507),(x,-.717,1.786),.029,rail)
        ring("8 Collar",(x,-.717,1.356),.037,.014,silver)
    for z in (1.387,1.777):
        rod("8 Rail",(-13.3,-.717,z),(-7.16,-.717,z),.032,rail)
    def page(u,v):
        x=-8.768+.471*u
        y=-.782-.031*sin(7*u+2*v)-.011*sin(22*u+v)
        z=1.816-.613*v+.003*cos(u*17+v*2)
        return x,y,z
    p=profile("Roster",ivory,page,22,14,None,.004)
    p.data.materials.append(rail)
    for poly in p.data.polygons:
        if poly.index//22 in (1,8,9) and poly.index%22 in (0,1,5,10,19,21):
            poly.material_index=1
    for k in range(14):
        v=.259+k*.043
        x,y,z=page(.5,v)
        box("8 List",(.297+.031*sin(k),.002,.003),(x-.039,-.826,z),rail,0)
    print_on("8 Name","MISSING",(-8.545,-.826,1.728),.066,rail)
    for j in range(2):
        box("8 Clip",(.083,.118,.048),(-8.732+.393*j,-.742,1.792),amber,.003)
    # Stacks of unclaimed cartons, transport trolleys and chain-marked
    # work areas, tucked inside the three maintenance tracks.
    for j,(x,y) in enumerate(((-6.946,5.937),(-.83,8.74),(6.,6.063))):
        for dx in (-.573,.573):
            for dy in (-.143,.143):
                xx=x+dx
                yy=y+dy
                rod("8 Trolley",(xx,yy,.078),(xx,yy,.784),.026,silver)
                rod("8 Axle",(xx,yy-.041,.071),(xx,yy+.042,.071),.074,rail,16)
        for z in (.192,.717):
            box("8 Carrier",(1.476,.476,.031),(x,y,z),silver,.012)
        for i in range(3):
            box("8 Carton",(.391,.439,.316),(x+(i-1)*.423,y,.902),ivory,.017)
            box("8 Tape",(.064,.448,.327),(x+(i-1)*.423,y,.904),amber,.003)
    for j,(x,y) in enumerate(((-5.941,5.933),(-3.737,11.759),(2.741,3.213))):
        for i in (-1,1):
            rod("8 Stand",(x+i*.331,y,.0),(x,y,1.791),.039,amber)
        rod("8 Foot",(x,y-.39,.0),(x,y,1.049),.04,rail)
        box("8 Light",(.506,.321,.242),(x,y,1.839),rail,.016,(12,0,-8))
        box("8 Lamp",(.414,.271,.206),(x-.026,y-.091,1.817),sun,.016,(12,0,-8))
        bounce((x,y-.414,1.807),(x-.849,y-1.673,.013),(1.,.331,.027),83.,.479,True)


def direct(tid,s,scene,actors,n):
    rink()
    bounce((-5.,4.51,9.791),(-.71,6.706,7.73),(.414,.624,.91),386.,1.991)
    bounce((-8.912,6.329,5.471),(-8.391,2.478,.364),(.263,.544,.819),518.,4.,True)
    bounce((-10.669,1.134,3.471),(-8.451,2.714,.846),(.467,.761,.864),98.,1.819)
    bounce((-8.591,-1.436,2.677),(-8.424,-.819,1.583),(.394,.461,.57),5.19,.873)
    focus(scene,[(1,13.36),(37,13.441),(54,11.62),(69,7.361),(85,5.512),(97,5.447),
       (122,4.83),(147,4.444),(165,4.04),(180,3.643)],4.59)
    exposure(scene,[(1,-.353),(27,-.216),(46,-.167),(65,-.547),
      (79,-.718),(103,-.467),(130,-.427),(152,-.41),(180,-.304)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a=actors["patient"]
    collar_fit(a,-.005)
    second=actors["extra0"]
    collar_fit(second,.102)
    for m in second["meshes"]:
        m.hide_render=True
    slacks=W.cloth("8 Slacks",(.032,.059,.083),(.046,.074,.089))
    border=W.cloth("8 Turn-up",(.018,.026,.041))
    shoes=W.solid("8 Shoe",(.021,.028,.031),.42)
    sole=W.solid("8 Grip",(.012,.014,.016))
    for side in ("Left","Right"):
        W.trousers(second,side,slacks,border,shoes,sole)
    old=set(scene.objects)
    white=cotton("Cloth",True)
    rubber_m=rubber()
    trim=M("8 Trim",(.569,.119,.02),rough=.511)
    lamp_m=M("8 Work",(.627,.514,.12),emit=(1.,.493,.046),emit_strength=5.)
    plate=empty("8 Mask")
    mouth=nose(a)+V((.0,.0,-.034))
    fasten(plate,skin_frames(a,"Head"),mouth)
    sphere("8 Mask",(.0,.0,.0),.064,white,(1.247,.791,.913),plate)
    for side in (-1,1):
        wire("8 Ear",[(.047*side,-.012,.034),(.084*side,.037,.041),(.086*side,.132,.029),
             (.091*side,.104,-.024),(.076*side,.043,-.037),(.041*side,.0,-.039)],.0035,white,plate)
    for k in range(3):
        wire("8 Pleat",[(-.057,-.033,-.016+k*.013),(.0,-.052,-.019+k*.013),
                  (.057,-.033,-.016+k*.013)],.003,rubber_m,plate)
    # Hold the hand lantern from the cross bar. It swings around that
    # hinge at every step, with the battery flying ahead of the lens.
    wrist=[]
    guides=[]
    for i,p in enumerate(a["bp"]["RightArm"]):
        f=i+1
        swing=sin(f*.137-1.43)*.113
        h=H.keyed([(1,.0),(93,.0),(117,.117),(136,.06),(149,.123),(168,.004)],f)
        wrist.append((f,tuple(p+V((.081+swing+h,-.131,-.452+h))),1.))
        guides.append((f,tuple(p+V((-.138,-.129,-.211)))))
    plant(a,"Right",wrist,guides)
    grip=align(a,"Right",lambda f:Quaternion(U,.119)@Quaternion((.0,1.,.0),1.217)@
                Quaternion((1.,.0,.0),.217))
    pos=[g@V((.09,.014,-.037))for g in grip]
    handle=empty("8 Portable")
    key(handle,"location",[(f+1,tuple(p))for f,p in enumerate(pos)])
    key(handle,"rotation_euler",[(f,(.141*sin(.157*f),.22*cos(.137*f-.867),.116*sin(.041*f)))
                    for f in range(1,n+1,3)])
    wire("8 Grip",[(.0,-.094,-.167),(.0,-.091,-.019),(.0,-.061,.0),(.0,.063,.0),
             (.0,.089,-.022),(.0,.093,-.167)],.013,rubber_m,handle)
    box("8 Battery",(.161,.194,.173),(.0,.0,-.187),trim,.027,parent=handle)
    box("8 Base",(.171,.2,.038),(.0,.0,-.273),rubber_m,.017,parent=handle)
    for x in (-.091,.091):
        box("8 Window",(.035,.139,.106),(x,.0,-.186),lamp_m,.006,parent=handle)
    for j in range(4):
        box("8 Mesh",(.218,.007,.117),(.0,-.047+j*.031,-.187),rubber_m,.003,parent=handle)
    power=[(1,8.),(122,8.),(128,1.),(131,9.),(147,8.),(149,.371),(153,5.),(171,8.)]
    glow(lamp_m,power)
    light=lamp("8 Reflection","POINT",(.103,-.06,-.211),(1.,.391,.078),9.81,.177)
    light.parent=handle
    intensity(light,[(f,v*1.543) for f,v in power])
    chart=empty("8 Orders")
    fasten(chart,glove_space(a,"Left"),(.081,.014,.063),Matrix.Rotation(1.218,4,"X"))
    box("8 File",(.221,.29,.012),(.0,.0,.0),rubber_m,.007,parent=chart)
    box("8 Intake",(.212,.277,.008),(.0,.004,.007),white,.003,parent=chart)
    box("8 Staple",(.11,.041,.007),(.016,.11,.014),steel(),.003,parent=chart)
    # Floor the shoe with the lower active contact. The lamp's hinge,
    # hand constraints, head covering and clipboard must move with him.
    attached=set(scene.objects)-old
    for actor in (a,second):
        import numpy as np
        items=[m for m in actor["meshes"] if not m.hide_render]
        if actor is second:
            items=[m for m in actor["arm"].children if m.name.startswith("Rubber sole")]
        height=[]
        for j in range(n):
            scene.frame_set(j+1)
            graph=bpy.context.evaluated_depsgraph_get()
            floor=[]
            for ob in items:
                mesh=ob.evaluated_get(graph)
                points=np.empty(len(mesh.data.vertices)*3,dtype="f")
                mesh.data.vertices.foreach_get("co",points)
                row=mesh.matrix_world[2]
                depth=np.sum(points.reshape((-1,3))*np.array(row[:3]),axis=1)+row[3]
                floor.append(depth.min())
            height.append(min(floor))
        ride=empty("8 Ice")
        actor["root"].parent=ride
        if actor is a:
            for ob in attached:
                if not ob.parent:ob.parent=ride
        for j,h in enumerate(height):
            avg=.121*height[max(0,j-1)]+.758*h+.121*height[min(j+1,n-1)]
            ride.location.z=.001-avg
            ride.keyframe_insert("location",index=2,frame=j+1)

