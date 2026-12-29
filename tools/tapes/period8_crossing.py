"""Below the waterline. Troops bound west in November.
A cough under a canvas number is answered from across the passage."""
from period8_tools import *
from period8_billet import shirt,band,typeon
from period8_station import hurricane
from period8_traverse import S,dust
import period8_ward as W
import random

# x & y in the ship's frame, the height of the loaded tick, identity
BUNKS=[(-.864,.714,.937,9),(1.016,2.613,1.103,4),(-1.861,.121,1.094,1),
       (-.887,4.006,1.063,13),(-1.861,3.437,1.19,7),(1.931,2.071,.964,12)]
BAR=2.514
REACH=[(1,.241,.181,.179),(9,.32,.19,.241),(15,.27,.21,.26),
       (24,.29,.11,.227),(32,.361,.137,.213),
       (89,.324,.441,.396),(95,.39,.417,.361),(101,.453,.287,.261),
       (105,.481,.197,.137),(111,.467,.153,.113),(118,.466,.139,.139),
       (126,.453,.147,.136),(136,.451,.153,.122),(150,.449,.149,.131)]


def swing(f,lag=0):
    return 4.5*sin(tau*(f-lag)/186.+.35)


def prepare(s):
    W.clear(s,318,.047)
    s.pop("pose_add",None)
    s["extras"]=[]
    for j,(x,y,z,who) in enumerate(BUNKS):
        actor0=s if j==0 else {}
        actor0.update(set="aidpost",char="soldier",pos=[x,y,z+.017],yaw=.0,
            glb="soldier_lib0.glb",path=[[1,[.0,.0,.0]],[150,[.0,.0,.0]]],
            clips=[dict(clip="Cough_While_Sleeping",**{"from":3,"to":21},hold=177,speed=.037)],inplace=1.)
        def at(side,points):
            return dict(bone=side+"ForeArm",pole=(x+(1.09 if side=="Left" else -1.09),y+.817,z+.217),
                     pole_angle=-136. if side=="Left" else -48.,keys=points)
        sign=1. if x<0 else -1.
        fore="Left" if x<0 else "Right"
        actor0["reach"]=[at("Right" if x<0 else "Left",[[f,[x-sign*.249,y-.027,z+.114],1.]
                          for f in (1,150)])]
        if j==0:
            actor(s,who,"gasp",[(1,.32),(8,.929),(16,.437),(31,.317),(42,.211),(49,.991),(54,.417),
                (65,.567),(72,.14),(81,.619),(92,.314),(96,.94),(106,.617),(121,.34),(141,.647)],
                [(1,.431,-.129),(14,.817,-.379),(32,.191,-.717),(53,.414,-.836),
                 (67,.17,.439),(74,.531,.416),(84,.637,-.723),(97,.418,-.861),(117,.914,-.386),(150,.359,-.116)],
                [8,11,27,39,48,51,54,71,83,94,97,103,132,144],
                cut="short04",hat=False,tight_collar=False,gripR=[(1,.41),(87,.39),(117,.13)],
                gripL=[(1,.39),(14,.19),(29,.11),(47,.439),(52,.317),(71,.14),(96,.49),(109,.463),(117,.186),(137,.12)],
                lids=[(1,.63),(21,.91),(46,.716),(61,.147),(78,.319),(98,.829),(111,.339),(145,.691)])
            bend(s,pose("Head","y",(1,17),(7,26),(19,39),(34,11),(49,39),(61,31),
                  (74,4),(85,31),(99,39),(117,51),(133,27),(145,36)),
               pose("Head","x",(1,-11),(9,7),(14,-7),(44,-11),(49,17),(55,-3),(67,-6),
                    (89,1),(96,11),(102,-4),(116,-11),(149,1)),
               pose("Spine01","x",(1,3),(9,11),(15,-3),(46,3),(49,14),(56,-1),(86,1),
                    (96,12),(102,-6),(116,3),(144,1)),
               pose("Spine02","y",(1,4),(27,9),(41,13),(62,9),(71,-1),(93,17),(110,11),(147,14)))
            reach=[[f,[x+dx,y+dy,z+dz],1.] for f,dx,dy,dz in REACH if f<=32]
            reach+=[[f,dict(mouth=True,off=(.061,.031,-.063)),w] for f,w in
                    ((42,.971),(49,.994),(53,.921),(62,.84),(73,.53),(77,.471),(83,.933))]
            reach+=[[f,[x+dx,y+dy,z+dz],1.] for f,dx,dy,dz in REACH if f>=89]
        else:
            b=j==1
            actor(actor0,who,"gasp" if b else "weak",[(1,.239),(117,.17),(133,.41),(143,.96 if b else .561),(150,.49)],
                [(1,-.391,-.317),(117,-.11,-.116),(133,-.741,-.514),(141,-.139,.113),(149,-.57,-.31)],
                [118,143,145] if b else [19+j*11,81+j*7],
                hat=False,tight_collar=False,lod="normal" if b else "support",cut="short04",
                gripL=[(1,.171)],gripR=[(1,.231),(122,.19),(138,.317),(150,.194)],
                lids=[(1,.99),(114,.649),(126,.123 if b else .77),(141,.691),(150,.413 if b else .97)])
            bend(actor0,pose("Head","y",(1,sign*(19.+j)),(97,sign*9.),(129,sign*44.),(143,sign*36.),(150,sign*27.)),
                 pose("Head","x",(1,-11),(115,-9),(142,13 if b else -3),(149,-3)),
                 pose("Spine","x",(1,1),(31+j*7,4),(77,1),(112,2),(142,12 if b else 2),(150,-1)))
            rest=[x+sign*.239,y+.091,z+.149]
            reach=[[1,rest,1.],[121,rest,1.]]+([
                  [137,[x-.276,y+.29,z+.464],1.],
                  [142,dict(mouth=True,off=(-.077,.041,-.054)),.943],
                  [150,dict(mouth=True,off=(-.091,.041,-.031)),.914]] if b else [[150,rest,1.]])
            s["extras"].append(actor0)
        actor0["reach"].append(at(fore,reach))
    directions(s,"Below the waterline. Number 37 on a transport going west. At the end of the passage a hammock begins to stir.",
             [(1,"sea against steel, low engine, lantern wire grazing the bracket"),
              (9,"near cough"),(20,"wood creaks"),(37,"sleeve lifts"),
              (49,"near cough"),(68,"a wet breath"),(83,"a little before the foot of the wave"),
              (96,"another effort"),(105,"sleeve lands over canvas"),
              (112,"tension in the rope"),(126,"lamp frame in a swell"),
              (143,"one echo from the opposite bunk")],cuts=[37,87,123],dye="night",wear=.914,edge_flare=.94)


def ride(obj,frame):
    obj.parent=frame
    obj.matrix_parent_inverse=Matrix.Translation(-frame.location)
    return obj


def canvas(j,x,y,z,n,a=None):
    # Suspend the actor, pillow and bed from the same eye bolts.
    # Counter-swing keeps the pivot fixed in the ship's frame.
    hook=pivot("Equaliser",(x,y,BAR))
    if a:
        ride(a["root"],hook)
    cocoa=W.tint("Hemp",(.033,.023,.011),(.276,.189,.093),.021,.783)
    canvas=W.tint("Web",(.237,.171,.103),(.757,.617,.419),.011,.914)
    edges=W.tint("Edge tape",(.079,.067,.047),(.439,.321,.169),.009,.819)
    iron=W.rivet()
    root=prop(pivot("Under canvas",(.0,.0,z-BAR)),hook)
    # A loaded hammock. The near hand depresses the lacing by the
    # elbow and comes to rest against the outer side of the canvas.
    def point(u,v):
        w=.441*(1.-.106*u**2-.437*abs(u)**7)
        dx=w*v+.008*cos(17*u+5*v)
        dy=u*1.057-.042+.009*sin(24*v)*abs(u)**7
        g=exp(-((u-.29)/.182)**2)*max(.0,v)
        fall=.117*max(.0,1.-u*u)*(.317+abs(v)**2.843)
        h=.136*abs(u)**5+.087*abs(v)**2-.173+fall+.055*max(.0,v)**8
        h+=.007*cos(16*u+9*v)+.008*sin(31*u-8*v)+.037*abs(v)**8
        return V((dx,dy,h-.029*g))
    grid=[[point(i/52.-1.,k/26.-1.) for k in range(53)] for i in range(105)]
    ob=skin("Lower canvas",grid,canvas,root)
    ob.modifiers.new("Weight","SOLIDIFY").thickness=.008
    for end in (-1.,1.):
        edge=-1 if end>0. else 0
        cap=V((.0,1.56*end-.04,BAR-z))
        for speed in (-1.,1.):
            tip=cap+V((.046*speed,.0,-.009))
            prop(rod("Shoulder hook",tip,cap,.011,iron),root)
        link=prop(pivot("Lashing",tuple(cap)),root)
        prop(rope("Link",[(.037*sin(t),.0,.044*cos(t)) for t in
                 (k*pi/19 for k in range(39))],iron,.009),link)
        for k in range(7):
            at=point(end,k/3.-1.)
            prop(rope("Clew",[at,at.lerp(cap,.51)+V((.0,.014*end,-.011)),
                           cap-V((.0,.0,.031))],cocoa,.005),root)
        prop(rope("Return",grid[edge],edges,.009),root)
        prop(rope("Rope",[row[edge] for row in grid],edges,.011),root)
    if a:
        bed=prop(pivot("Billet",(.0,.0,.0),-90.),root)
        W.cushion(bed,n,.084)
        pulses=[(1,.1),(9,.73),(16,.03),(31,.41),(49,1.27),(54,-.14),(67,.36),
             (77,.111),(96,1.1),(102,.0),(134,.63)] if j==0 else [
             (1,.0),(17+j*7,.497),(61+j*6,.107),(119,.396),(143,1.3 if j==1 else .41),(150,.0)]
        cloth=W.bedroll(bed,n,.07 if j==0 else -.029,.346,
                [(.217,.193,.147),(.167,.187,.19),(.136,.091,.041)][j%3],pulses,bulk=.019)
        for arr in [cloth.data.vertices]+[k.data for k in cloth.data.shape_keys.key_blocks]:
            for v in arr:
                u,t,h=v.co
                v.co.y*=.873-.286*max(.0,u)**7
                v.co.z=max(.009,h)+.047*abs(t/.429)**7+.037*max(.0,u)**7
    # The number is cut from the seam of a flour sack and sewn under
    # the rail. Let the free corners curl a little towards the lens.
    tab=prop(pivot("Hammock label",(.437 if x<0. else -.437,.389,.047),
                 90. if x<0. else -90.),root)
    patch=skin("Label",[[((i-12)*.01,.006*sin(i*.41+v*3.)*v-.008*v,-.187*v)
          for i in range(25)] for v in (k/12 for k in range(13))],W.duck(),tab)
    patch.modifiers.new("Card","SOLIDIFY").thickness=.003
    for dx in (-.093,.093):
        prop(L.ball("Rivet",.009,(dx,-.009,-.013),W.brass(),2),tab)
    typeon(tab,str(37+j),(.0,-.014,-.083),.143,iron,True)
    for f in range(1,n+2,2):
        lean=-.75*swing(f,10)+.71*cos(.133*f+.943*j)
        if j==0:
            lean+=1.11*damp(f,48,58,29)+1.74*damp(f,102,53,31)
        key(hook,f,angles=(.0,lean,.0))
        key(tab,f,angles=(2.1+1.83*sin(f*.171+j),.0,90. if x<0. else -90.))
    return hook


def deck(n):
    navy=W.tint("Haze grey",(.077,.091,.131),(.261,.269,.311),.043,.711)
    enamel=W.tint("Ferry deck lead",(.149,.137,.11),(.639,.63,.576),.013,.693)
    rust=W.tint("Ochre",(.071,.021,.019),(.389,.171,.09),.027,.841)
    wood=W.wood();dark=W.brown();iron=W.rivet();brass=W.brass()
    box("Bilge",(6.21,13.4,.114),(.0,2.99,-.091),iron)
    for i in range(27):
        x=(i-13)*.217
        for lo,hi in ((-3.71,2.117),(2.119,9.701)):
            box("Plank",(.213,hi-lo,.043),(x,(lo+hi)*.5,-.023),wood if i%5 else dark)
            for y in (lo+.11,hi-.11):
                L.cyl("Tack",.009,.011,(x,y,.0),iron,8)
    box("Ceiling",(6.317,13.177,.111),(.0,2.917,2.894),enamel)
    for i in range(8):
        y=-1.91+i*1.453
        box("Rib",(5.721,.213,.181),(.0,y,2.781),iron)
        for sign in (-1.,1.):
            x=sign*2.827
            box("Tab",(.173,1.451,2.997),(x,y,1.349),enamel)
            box("Stripe",(.064,1.453,.437),(x*.966,y,.211),navy)
            box("Rib",(.213,.134,2.9),(x*.96,y+.709,1.44),navy)
            for z in (.119,.391,.714,1.171,1.473,1.736,2.114,2.461):
                prop(L.cyl("Rivet",.026,.043,(x*.921,y+.709,z),iron,12,(.0,90.,.0)))
            if (i%2==0 and sign==1.) or (i%2!=0 and sign==-1.):
                port(sign,y,1.651,iron,brass,n)
    for x in (-1.873,-.864,1.016,1.931):
        rod("Rail",(x,-2.961,BAR+.059),(x,9.111,BAR+.059),.031,iron)
        for y in (-.941,2.193,5.49,8.581):
            rod("Keeper",(x,y,BAR),(x,y,2.861),.032,iron)
    for x in (-2.419,-2.251,.037,2.167):
        rod("Feed",(x,-3.271,2.634),(x,9.716,2.634),.041,navy)
    for y in (-1.714,2.431,5.41,8.173):
        for x in (-1.397,1.464):
            rod("Column",(x,y,.0),(x,y,2.791),.074,enamel)
            for z in (.083,1.179,2.617):
                L.cyl("Ferrule",.093,.154,(x,y,z),navy,24)
    box("Bulkhead",(6.113,.231,3.117),(.0,8.776,1.439),enamel)
    box("Bulkhead",(5.641,.093,1.27),(.0,8.57,.57),navy)
    label=pivot("Deck sign",(.0,8.467,1.367))
    box("Board",(1.241,.061,.73),(.0,.0,.0),W.duck(),label,edge=.017)
    typeon(label,"TROOPS",(.0,-.037,.104),.261,iron,True)
    typeon(label,"DECK C",(.0,-.038,-.141),.147,rust,True)
    for x in (-.273,.273):
        rod("Companionway",(x,7.69,.0),(x,8.161,2.687),.033,iron)
    for k in range(8):
        h=.149+.317*k
        y=7.69+.471*h/2.687
        rod("Rung",(-.271,y,h),(.271,y,h),.033,wood)
    for i,(y,z) in enumerate(((.183,2.489),(3.427,2.493),(6.717,2.486))):
        h=hurricane((.0,y,z),n,6.73+i*1.5,.3*i,0,1.391)
        for f in range(1,n+2,2):
            key(h,f,angles=(1.77*sin(.091*f+i),-1.3*swing(f,7)+1.493*cos(.11*f+i),-12.+3.113*sin(.061*f+i)))
        rod("Bail chain",(.0,y,z),(.0,y,2.667),.009,iron)
    S.mist((-2.591,2.591,-1.311,8.37,.0,2.697),.033,(.589,.667,.863))


def port(sign,y,z,iron,brass,n):
    window=pivot("Running light",(sign*2.706,y,z),-sign*90.)
    glass=L.mat("Waves",(.343,.477,.614),rough=.731,emit=(.469,.713,1.),emit_strength=4.1)
    prop(L.cyl("Light",.297,.031,(.0,.0,.0),glass,59,(90,0,0)),window)
    for x,r,t in ((.0,.331,.041),(-.037,.36,.029),(-.067,.289,.019)):
        prop(rope("Port",[(r*cos(a),x,r*sin(a)) for a in (tau*i/56 for i in range(57))],
            brass if x<0 else iron,t),window)
    for i in range(12):
        a=i*tau/12
        prop(L.cyl("Port bolt",.019,.049,(.346*cos(a),-.057,.346*sin(a)),iron,6,(90,0,0)),window)
    # Core of the light walks across the hold as the deck rolls.
    beam=L.light("Sweep","SPOT",(sign*2.461,y,z),(.477,.691,1.),237.,.027,spot=47.,shadow=True)
    beam.data.spot_blend=.87
    for f in range(1,n+1,3):
        target=V((-sign*1.37,y-.931,(.967+.239*sin(y))+.337*sign*swing(f)))
        beam.rotation_euler=(target-beam.location).to_track_quat("-Z","Y").to_euler()
        beam.keyframe_insert("rotation_euler",frame=f)
    key_power(beam,[(f,113.+47.*sin(f*.231+y)+167.*(1.-sign*swing(f)/4.5))
                     for f in range(1,n+1,4)])

def exposure(scene,actors,n):
    panel((-.131,-1.211,1.726),(-.37,1.161,.917),49.,.916,(1.,.691,.417),False)
    panel((-.793,.873,2.209),(-.861,1.241,1.091),17.,.36,(1.,.757,.371),True,.913)
    panel((.317,.897,1.33),(-.891,1.214,1.09),8.17,.593,(.441,.537,.871),False)
    panel((.434,1.73,1.721),(1.,3.17,1.34),27.,.639,(1.,.71,.571),False)
    panel((.439,5.617,2.16),(.0,8.117,1.417),84.1,1.217,(.697,.813,1.),False)
    panel((1.931,3.41,2.511),(.0,1.341,1.411),34.,.867,(.731,.84,1.),False)
    scene.view_settings.exposure=-.627
    def roll(f):
        def follow(j,o):
            x,y,z,_=BUNKS[j]
            pivot=V((x,y,BAR))
            lean=-.75*swing(f,10)+.71*cos(.133*f+.943*j)
            if not j:
                lean+=1.11*damp(f,48,58,29)+1.74*damp(f,102,53,31)
            return pivot+Matrix.Rotation(radians(lean),3,"Y")@(o-pivot)
        a=actors["patient"]
        h=follow(0,V(a["bp"]["Head"][f-1])+V((.061,.07,.113)))
        grip=follow(0,V(a["bp"]["LeftHand"][f-1]))
        badge=follow(0,V((-.417,1.111,.917)))
        if f<37:
            eye=focus((.711,-1.171,.717),(.331,.796,.959),(f-1.)/36.)
            aim=focus((-.331,2.117,1.341),badge,value(
                    [(1,.109),(11,.346),(22,.54),(32,.977),(36,1.)],f))
            sharp=focus(h,badge,value([(1,.0),(8,.0),(27,1.)],f))
            return eye,aim,37.,-swing(f)*.517,sharp
        if f<87:
            eye=focus((-.171,1.603,1.736),(-.41,1.49,1.937),(f-37.)/50.)
            centre=focus(h,grip,value([(37,.243),(48,.127),(67,.21),(79,.271),(86,.213)],f))
            return eye,centre,61.,-swing(f)*.714-.53,h
        if f<123:
            eye=focus((.227,1.497,1.49),(.169,.639,.864),(f-87.)/36.)
            aim=focus(h,grip,value([(87,.071),(94,.277),(102,.739),(111,.861),(122,.914)],f))
            return eye,aim,46.,-swing(f)*.657,aim
        eye=focus((-.304,1.496,1.734),(.547,3.533,2.011),value([(123,.0),(130,.39),(139,.791),(143,.94),(150,1.)],f))
        head=follow(1,V(actors["extra0"]["bp"]["Head"][f-1])+V((-.076,.051,.106)))
        return eye,head,value([(123,36.),(135,43.),(150,61.)],f),-swing(f)*.731,head
    operate(scene,n,roll,5.3,.76)

def direct(s,scene,actors,n):
    W.wipe()
    deck(n)
    for j,(x,y,z,who) in enumerate(BUNKS):
        a=actors["patient" if not j else "extra"+str(j-1)]
        shirt(a,[(.627,.57,.446),(.329,.337,.319),(.517,.481,.394)][j%3],False,True)
        # Keep the enclosed underlayer inside the bedding at the foot.
        # The two mounds for the feet are sewn into the breathing throw.
        import bmesh
        for m in a["meshes"]:
            if m.type!="MESH":
                continue
            bm=bmesh.new()
            bm.from_mesh(m.data)
            arm=a["arm"]
            mat=Matrix.Scale(arm.matrix_local.to_scale().x,4)@arm.matrix_world.inverted()@m.matrix_world
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if (mat@v.co).z<.793],context="VERTS")
            bm.to_mesh(m.data)
            bm.free()
        if j==0:
            palm(a,"Left",[(1,1.,(-.37,-.91,.137),(.937,-.14,.117)),
                (31,1.,(-.31,-.91,.031),(.83,-.11,-.34)),
                (37,1.,(-.71,-.39,.417),(.421,.91,.113)),
                (44,1.,(-.933,.173,.157),(.041,.89,.117)),
                (69,1.,(-.914,.137,.291),(.053,.913,-.023)),
                (83,1.,(-.857,.143,.137),(.197,.917,-.143)),
                (90,1.,(-.197,-.061,.913),(.096,.917,.17)),
                (97,1.,(.441,-.619,.659),(.11,.713,.416)),
                (102,1.,(.71,-.73,-.039),(.171,.417,.714)),
                (108,1.,(.156,-.604,-.841),(-.513,.731,-.271)),
                (132,1.,(.217,-.651,-.691),(-.217,.814,-.237)),
                (150,1.,(.193,-.644,-.891),(-.331,.714,-.176))])
        canvas(j,x,y,z,n,a)
    for j,x in enumerate((-1.831,-.883,1.011,1.88)):
        canvas(j+6,x,6.937+.491*sin(j*3.),1.071+.147*cos(3.71*j),n)
    exposure(scene,actors,n)


ROLL={"ev_spread":(prepare,direct)}
