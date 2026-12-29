"""Property. October 1919. A man beside his kit straightens when there
are footsteps. The bearer passes without looking, and a folded railway
warrant lands in the sawdust below the bench."""
from period8_tools import *
from period8_billet import shirt
from period8_tumble import typeon
from period8_bridgecoat import pea
import period8_ward as W
from period8_traverse import S,dust
import random

LEFT=V((.359,.241,.787))
SWAY=[(1,(.301,.417,.729)),(16,(.304,.394,.747)),
      (41,(.311,.367,.691)),(59,(.29,.371,.657)),(72,(.294,.367,.676)),
      (84,(.25,.421,.771)),(97,(.256,.34,.846)),(103,(.31,.24,.874)),
      (115,(.36,.207,.847)),(121,(.379,.213,.819)),
      (132,(.391,.273,.726)),(137,(.416,.324,.677)),
      (143,(.399,.348,.636)),(167,(.362,.313,.603)),(179,(.327,.329,.597))]
SLUMP=[(1,.14),(27,.43),(41,.617),(52,.83),(61,.97),
       (68,.809),(82,.61),(101,.0),(113,.079),(134,.41),(157,.621),(176,.91)]
R=V((-.317,.486,.731))


def prepare(s):
    W.clear(s,913,.113)
    s["skin"].pop("pattern",None)
    s["skin"]["tint_amt"]=.271
    s.update(yaw=0.,pos=[-.166,.593,.018])
    actor(s,17,"weak",[(1,.216),(14,.36),(22,.473),(29,.79),(36,.33),(48,.29),
          (59,.413),(71,.47),(82,.119),(91,.149),(101,.693),(112,.634),
          (127,.296),(138,.367),(151,.441),(174,.616)],
          [(1,-.17,-.317),(21,-.67,-.433),(27,-.414,-.367),(38,.23,-.416),
           (55,.419,-.57),(71,-.43,-.496),(77,-.937,.411),(88,-.734,.311),
           (99,-.173,.296),(104,.594,.53),(119,.947,.419),(126,.886,.00),
           (132,.361,-.494),(143,.891,.067),(166,.371,-.719),(180,-.019,-.117)],
          [7,26,36,73,93,113,117,129,145,171],hat=False,cut="short01",tight_collar=False,
          lids=[(1,.13),(12,.419),(31,.199),(51,.477),(67,.71),(79,.113),
                  (107,.04),(143,.357),(173,.937)],
          gripR=[(1,.237),(27,.591),(52,.297),(77,.397),(94,.641),
                 (107,.631),(126,.51),(148,.317),(169,.271)],
          gripL=[(1,.596),(65,.537),(83,.531),(103,.571),(123,.567),
                 (132,.587),(136,.174),(138,.031),(146,.111),(161,.381),(179,.271)])
    bend(s,pose("Head","x",(1,9),(19,11),(27,3),(42,16),(61,23),(71,19),(88,-4),
                            (102,-14),(114,-17),(133,6),(151,11),(177,19)),
            pose("Head","z",(1,-13),(34,-7),(54,-29),(66,-21),(76,-19),(86,11),
                            (108,3),(123,11),(141,-7),(167,-13)),
            pose("Head","y",(1,-4),(37,-17),(46,17),(66,13),(77,-21),(88,-57),
                         (99,-14),(105,14),(111,31),(118,54),(126,57),(143,24),(171,1)),
            pose("Spine","x",(1,6),(29,11),(48,9),(65,16),(88,-3),
                       (103,1),(118,6),(139,9),(161,21),(180,13)),
            pose("Spine01","x",(1,4),(28,7),(62,9),(87,1),(129,7),(161,7)),
            pose("Spine02","z",(1,-9),(41,-11),(64,-14),(87,-3),(109,-6),
                        (121,-4),(141,-11),(159,-17),(180,-14)))
    s["reach"]=[dict(bone="LeftForeArm",pole=(1.17,.837,.397),pole_angle=-136.,
                  keys=[[f,list(p),1.] for f,p in SWAY]),
        dict(bone="RightForeArm",pole=(-.829,1.196,.427),pole_angle=-48.,
             keys=[[f,list(R+V((-.011*t,.041*t,-.071*t))),1.] for f,t in SLUMP])]
    warder=dict(char="soldier",glb="soldier_lib0.glb",pos=[-4.9,-.071,-.021],yaw=91.,
           clips=[dict(clip="walking_man",src="../meshy/soldier_walking.glb",
                 **{"from":.8,"to":25.6},loops=8,speed=.997)],
           path=[[1,[.0,.0,.0]],[180,[8.961,.074,.0]]],path_linear=True)
    s["extras"]=[warder]
    actor(warder,1,"numb",[(1,.18),(71,.27),(98,.161),(137,.32),(180,.247)],
          [(1,.133,-.279),(87,.911,.076),(113,.14,-.391),(152,.116,-.391)],
          [21,53,97,123,136],hat=True,hair=False,gripR=[(1,.33)],gripL=[(1,.47)])
    bend(warder,pose("Head","y",(1,-11),(72,4),(106,27),(122,-9),(159,17)),
           pose("Head","x",(1,11),(73,4),(111,-9),(139,11),(166,14)))
    directions(s,"A railway warrant for one man to go home. A coat sweeps by on its way to the street. The owner is still on the bench.",
        [(1,"waiting room"),(9,"curtain rings on iron"),(29,"breath catches"),
         (52,"leather case compressed"),(61,"clasp ticks"),
         (74,"hurried steps approach"),(93,"wet wool brushes past"),
         (101,"please, half inhaled"),(113,"steps already receding"),
         (138,"card slips"),(147,"boot settles on board"),(149,"paper hits"),
         (161,"another curtain closes"),(171,"strap slips on the buckle")],
         cuts=[46,74,127,158],dye="sepia",wear=.994,edge_flare=.633)


def stance(a,c,n):
    palm(a,"Right",[(1,1.,(.181,-.777,-.513),(.947,.119,.13)),
          (52,1.,(.13,-.711,-.641),(.971,.139,.097)),
          (71,1.,(.197,-.79,-.611),(.927,.107,.147)),
          (97,1.,(.183,-.867,-.41),(.967,.117,.151)),
          (129,1.,(.096,-.714,-.631),(.976,.011,.059)),
          (173,1.,(.079,-.619,-.763),(.913,.037,.013))])
    palm(a,"Left",FOLD)
    shirt(a,(.367,.351,.27),False,True)
    pea(c,(.097,.069,.041),False,True)


FOLD=[(1,1.,(-.174,-.911,.26),(-.417,.23,.863)),
          (71,1.,(-.113,-.971,.18),(-.717,.21,.614)),
          (91,1.,(-.33,-.897,.076),(-.174,.011,.941)),
          (111,1.,(.231,-.891,.321),(-.411,.14,.91)),
          (131,1.,(.271,-.903,-.116),(-.197,-.131,.91)),
          (143,1.,(.179,-.811,-.591),(-.561,-.081,.727)),
          (177,1.,(.011,-.631,-.714),(-.917,.131,.074))]


def basis(f):
    d,t=[V(value([(j[0],j[i]) for j in FOLD],f)) for i in (2,3)]
    u=d.normalized();w=u.cross(t).normalized()
    return Matrix((u,w.cross(u),w)).transposed()


def ease(a,tall=False):
    """At full turn the neckband can leave a hard edge either side
    of the jaw. Smooth the last short rows after skinning, leaving the
    lips, ears, scalp and all of the actor's expressions alone."""
    ob=next((o for o in a["arm"].children if o.name.startswith("Portrait")),None)
    if ob is None:
        return
    if tall:
        mesh=ob.data
        channels=[mesh.vertices]
        if mesh.shape_keys:
            channels.extend(k.data for k in mesh.shape_keys.key_blocks)
        for i,v in enumerate(mesh.vertices):
            x,y,z=v.co*a["scale"]
            # Taper the knot at the neck bone under a rigid starched shirt.
            delta=.167*exp(-((z-1.447)/.029)**2)
            if z>1.494 or y<-.103:
                continue
            step=V((x+.004,y+.013,.0))*(-delta/a["scale"])
            for arr in channels:
                arr[i].co+=step
    group=ob.vertex_groups.new(name="Lower nape")
    for v in ob.data.vertices:
        x,y,z=v.co*a["scale"]
        w=min(1.,(1.513-z)/.031,(y+.115)/.041)
        if w>0.:
            group.add([v.index],w,"REPLACE")
    cloth=ob.modifiers.new("Nape","SMOOTH")
    cloth.vertex_group=group.name
    cloth.factor=.743
    cloth.iterations=7


def shoulder(a,arch=False):
    """Shape the seam of the flannel to the low shoulder of the seated body."""
    donor=next(o for o in a["root"].children if o.name.startswith("Flannel"))
    for v in donor.data.vertices:
        t=max(.0,min(1.,(v.co.z-1.219)/.161))
        width=max(.0,abs(v.co.x+.004)-.051)
        v.co.z-=.37*width*t*t*(3.-2.*t)
        if arch:
            v.co.x+=(v.co.x+.004)*t*t*.054
            v.co.z+=t*t*.049*width


def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    from period8_action import turn
    from period8_pulley import seated
    turn(c,n,[26,51,76,101,126,151])
    stance(a,c,n)
    # A turned-down collar, clear of both sides of the jaw as
    # the porter passes.
    for ob in a["root"].children:
        if ob.name.startswith("Neckband"):
            for v in ob.data.vertices:
                v.co.z-=max(.0,v.co.z-1.36)*.391
    shoulder(a,True)
    seated(a,n)
    W.wipe()
    o=warrant(a,n)
    valise(n)
    curves=T.channel_map(o.animation_data.action)
    ticket=[V([curves[("location",j)].evaluate(f) for j in range(3)]) for f in range(1,n+1)]
    waiting(scene,a,ticket,n)


ROLL={"sy_immune_supp":(prepare,direct)}
def warrant(a,n):
    """The owner kept rolling the ticket while he waited. Several turns
    are still visible on the way down. Bend the ink with the paper."""
    from math import atan2
    import numpy as np
    from mathutils import Euler
    mill=W.tint("Millboard",(.397,.326,.214),(.819,.811,.643),.003,.869)
    black=W.rivet()
    red=W.tint("Ink",(.066,.007,.004),(.319,.021,.034),.001,.717)
    ticket=pivot("Free pass",(.0,.0,.0))
    sheet=skin("Crown paper",[[((i-64)*.001171875,(j-6)*.009,.0)
          for i in range(129)] for j in range(13)],mill,ticket)
    sheet.modifiers.new("Card","SOLIDIFY").thickness=.00038
    def row(words,x,y,size,colour,bold=False,angle=.0,layer=.0004):
        ob=typeon(ticket,words,(.0,.0,.0),size,colour,bold)
        ob.rotation_euler=(.0,.0,.0)
        ob.data.resolution_u=3
        ob.data.extrude=.0
        ob.data.offset=.00006
        dep=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(ob.evaluated_get(dep))
        bpy.data.objects.remove(ob,do_unlink=True)
        label=prop(bpy.data.objects.new("Ticket type",me),ticket)
        bpy.context.scene.collection.objects.link(label)
        for v in me.vertices:
            v.co=Matrix.Rotation(radians(angle),3,"Z")@v.co+V((x,y,layer))
    row("RAILWAY WARRANT",.0,.039,.011,black,True)
    row("HOME  LEAVE",.0,.014,.014,black,True)
    row("Third Class     •     1 Adult",.0,-.031,.0087,black,False)
    row("OCT 1919                 K  2091",.0,-.043,.007,black,False)
    row("CANCELLED",.0,-.006,.019,red,True,-11.,.00113)
    # A straight line must relax with the same curvature as the
    # sheet. Subdivide at the finest turn of the paper, including ink.
    for y in (.029,.048):
        skin("Rule",[[((i-64)*.00096,y+.00043*j,.00039)
                  for i in range(129)] for j in (-1,1)],black,ticket)
    steps=[(1,.0),(136,.0),(139,.079),(141,.313),(143,.743),(146,.944),
        (149,.991),(151,.974),(155,.994),(160,.999),(178,.998)]
    def roll(x,y,z,t):
        k=1.-t
        theta=x*k*94.
        r=.01018+.00146*x/.15
        curve=.0014*np.sin(49*y+1.73*x)+.0064*(x/.075)**2
        if k<.001:
            return np.array((x,y,z+curve))
        return np.array((np.sin(theta)*(r/k-z),y,(1-np.cos(theta))*r/k+z*np.cos(theta)-r*k+curve*t))
    low={}
    for ob in ticket.children:
        me=ob.data
        p=np.array([ob.matrix_basis@v.co for v in me.vertices])
        ob.matrix_basis=Matrix.Identity(4)
        ob.shape_key_add(name="Old paper")
        for j,(f,t) in enumerate(steps):
            x,y,z=p.T
            coords=roll(x,y,z,t)
            shape=ob.shape_key_add(name="Relaxing",from_mix=False)
            shape.data.foreach_set("co",coords.T.astype(np.float32).ravel())
            for i in range(max(0,j-1),min(len(steps),j+2)):
                shape.value=float(i==j)
                shape.keyframe_insert("value",frame=steps[i][0])
    ticket.rotation_mode="QUATERNION"
    old=None
    for f in range(1,n+1):
        q=basis(min(135,f))
        wrist=a["bp"]["LeftHand"][min(133,f-1)]
        k=value([(1,.0),(131,.0),(134,.71),(138,1.)],f)
        p=wrist+q@V((.106+.021*k,-.003,.066+.009*k))
        ori=q.to_quaternion()
        if f>135:
            fall=(f-135)/30.
            angle=Euler(tuple(radians(v) for v in value([(135,(.0,.0,-21.)),(141,(41.,-29.,-23.)),
                   (148,(7.,2.,-13.)),(149,(.0,.0,-14.)),(151,(-4.,-.77,-16.)),
                   (154,(.0,.0,-19.)),(166,(.0,.0,-21.))],f))).to_quaternion()
            ori=ori.slerp(angle,min(1.,fall*4.))
            p+=V((.261*fall,-.339*fall,-.521*fall-1.867*fall*fall))
            if f>=147:
                p.z=value([(147,.127),(148,.061),(149,.0021),(151,.0091),(154,.0031),(172,.0024)],f)
            if f>149:
                p.x-=.261*(fall-14/30.)*.961
                p.y+=.339*(fall-14/30.)*.903
        if old and ori.dot(old)<0.:
            ori.negate()
        old=ori
        ticket.rotation_quaternion=ori
        ticket.keyframe_insert("rotation_quaternion",frame=f)
        key(ticket,f,p)
    return ticket
def valise(n):
    gloss=W.tint("Calf",(.061,.017,.004),(.262,.126,.039),.009,.391)
    trim=W.tint("Gusset",(.027,.013,.009),(.147,.064,.017),.014,.531)
    brass=W.brass()
    fibre=W.duck()
    thread=W.tint("Wax thread",(.149,.097,.031),(.569,.299,.103),.013,.681)
    base=V((-.346,.726,.404))
    def pressure(p,t):
        x,y,z=p
        h=max(.0,min(1.,z/.217))
        pinch=exp(-((x-.046)/.107)**2)
        slope=max(.0,min(1.,(y+.211)/.233))
        depth=(.009+pinch*(.056-.041*slope))*t
        fold=sin(93*x+13*y+67*z)*.0027*h
        return base+V((x+.004*h*sin(y*31+z*13)+.013*t*h*sin(x*13),y+
              .011*sin(31*z+x*7+y)*(t+.29),z-depth*h+fold))
    loads=[(1,.001),(26,.005),(39,.009),(51,.013),(61,.014),
             (68,.01),(75,.014),(83,.018),(91,.014),(96,.01),
             (104,.006),(114,.005),(121,.006),(132,.002),
             (137,.001),(158,.0),(166,.0),(171,.005),(180,.011)]
    def layer(title,rows,mat,loop=False,thick=.0011):
        flat=[[pressure(p,.0) for p in row] for row in rows]
        ob=skin(title,flat,mat,loop=loop)
        ob.modifiers.new("Leather","SOLIDIFY").thickness=thick
        ob.shape_key_add(name="Empty")
        d=ob.shape_key_add(name="Loaded",from_mix=False)
        for v,p in zip(d.data,[p for row in rows for p in row]):
            v.co=pressure(p,1.)
        for f,w in SLUMP:
            d.value=w
            d.keyframe_insert("value",frame=f)
        patch=ob.shape_key_add(name="Crushed seam",from_mix=False)
        for v in patch.data:
            x,y,z=v.co-base
            r=exp(-((x-.051)/.116)**4)
            v.co.z-=.019*max(.0,min(1.,z/.233))*r
        for f,dz in loads:
            patch.value=dz/.019
            patch.keyframe_insert("value",frame=f)
        return ob
    def round0(t):
        return abs(t)**.241*(1 if t>=0 else -1)
    profile=[(.024,.0),(.896,.001),(.977,.011),(1.,.034),(1.,.051),
         (.979,.088),(.991,.146),(.981,.183),(.971,.206),(.924,.233),
         (.894,.247),(.813,.258),(.616,.263),(.013,.266)]
    layer("Case",[[((.141*r+.0013*sin(11*t))*round0(cos(t)),.197*r*round0(sin(t)),z)
            for t in (tau*j/64 for j in range(64))] for r,z in profile],trim,True)
    def leaf(y):
        return .275-.009*abs(y/.209)**7+.011*sin((y+.19)*9.)
    def over(p,t,d=.0):
        y=.214-.411*t
        u=leaf(y)
        return (p,y,u-.011*(p/.141)**4+d)
    # A flap folds over on the operator's side. Sew the lining, strapping
    # and catch to the same deformed surface so they move with the load.
    xs=[j*.0064 for j in range(-22,23)]
    fly=[(1.,.09),(1.,.119),(1.,.136),(1.,.174),(1.,.197),(1.,.226),
             (.991,.246),(.979,.259)]
    leaf0=[[(x,-.203*r,z+.016*(abs(x)/.141)**4) for x in xs] for r,z in fly]
    leaf0.extend([[over(x,1.-j/39.) for x in xs] for j in range(40)])
    layer("Valise",leaf0,gloss,False,.003)
    for sign in (-1,1):
        strap=sign*.106
        lines=[[(strap+p,-.209*r,z) for p in (-.014,-.006,.006,.014)] for r,z in fly]
        lines.extend([[over(strap+p,1.-j/39.,.0034) for p in (-.014,-.006,.006,.014)]
                      for j in range(40)])
        layer("Travel strap",lines,trim,False,.004)
        for off in (-.019,.019):
            layer("Buckle",[[(strap+off+p,-.213,z) for p in (-.002,.002)]
                              for z in (.074,.118)],brass,False,.003)
        for u in (.073,.119):
            layer("Catch",[[(strap+p,-.213,u+h) for p in (-.021,.021)]
                             for h in (-.002,.002)],brass,False,.004)
        layer("Tongue",[[(strap+x,-.214,z) for x in (-.002,.002)]
                     for z in (.09,.121)],brass,False,.003)
        for i in range(17):
            x=.128*sign
            layer("Stitch",[[over(x+h,(i+t0)/17.,.0014) for h in (-.00067,.00067)]
                              for t0 in (.13,.68)],thread,False,.001)
        parent=pivot("Strap mount",base+V((.143*sign,.071,.161)))
        box("Clasp",(.011,.039,.034),(.0,.0,.0),brass,parent)
    # Loose handle and brass clasp resting on the bench.
    span=[]
    for j in range(34):
        t=j/33
        span.append([base+V((-.147-.247*sin(pi*t)**2+u,.076-.287*t,
                    .157*exp(-21*t))) for u in (-.016,.016)])
    strap0=skin("Leather handle",span,trim)
    strap0.modifiers.new("Thickness","SOLIDIFY").thickness=.004
    box("Loose buckle",(.061,.039,.011),base+V((-.346,-.113,.007)),brass,rot=(.0,.0,-29.))
    return base
def screen(n,iron):
    rod("Brass rail",(-2.297,-.871,2.221),(2.131,-.871,2.221),.014,W.brass())
    felt=W.tint("Serge curtain",(.047,.067,.057),(.191,.261,.184),.017,.823)
    hem=W.tint("Doubled",(.019,.011,.007),(.088,.1,.071),.013,.917)
    def opening(f):
        return value([(1,.093),(8,.14),(13,.189),(24,.297),(41,.367),(46,.489),
               (65,.536),(88,.723),(118,.717),(155,.609),(164,.357),
               (172,.171),(177,.077),(180,.061)],f)
    for sign in (-1.,1.):
        def grid(f):
            rows=[]
            for j in range(22):
                row=[]
                t=j/21.
                q=opening(f-t*7.+sign)
                for i in range(86):
                    u=i/85.
                    bend=sin(tau*(u*7.-.19*t))+.27*sin(tau*(u*11.+.6*t))
                    tip=exp(-8.*u)
                    x=-.084+sign*(q+(2.14-q)*u+.074*sin(.173*f-t*4)*t*tip)
                    y=-.871+.081*bend+.023*sin(5*t)+t*tip*(.11*damp(f,13,37.,83.)
                          +.19*damp(f,92,44.,61.)+.121*damp(f,161,41.,33.))
                    z=2.197-2.13*t-.017*abs(cos(7*pi*u))+.041*t**4*sin(33.*u)
                    row.append((x,y,z))
                rows.append(row)
            return rows
        cloth=skin("Hanging blanket",grid(1),felt)
        cloth.data.materials.append(hem)
        for face in cloth.data.polygons:
            i,j=divmod(face.index,85)
            if i in (0,19) or j in (0,1):
                face.material_index=1
        cloth.shape_key_add(name="Hung")
        for f in range(1,n+7,5):
            fold=cloth.shape_key_add(name="Draw",from_mix=False)
            for v,p in zip(fold.data,[p for row in grid(f) for p in row]):
                v.co=p
            for fr,m in ((f-5,.0),(f,1.),(f+5,.0)):
                fold.value=m
                fold.keyframe_insert("value",frame=fr)
        cloth.modifiers.new("Fulling","SUBSURF").render_levels=1
        for i in range(12):
            u=i/11.
            ring=rope("Eye",[(.0,.046*cos(t),.071*sin(t)) for t in
                 (j*tau/21 for j in range(22))],iron,.0041)
            for f in range(1,n+7,5):
                q=opening(f+sign)
                key(ring,f,(-.084+sign*(q+(2.14-q)*u),-.871,2.203))


def bench():
    from period8_station import hurricane
    oak,dark,iron=W.wood(),W.brown(),W.rivet()
    for y in (.646,.786,.926):
        box("Bench",(3.916,.137,.041),(-.061,y,.378),oak,edge=.006)
    for x in (-1.91,-.741,.577,1.791):
        for y in (.641,.93):
            box("Support",(.061,.061,.363),(x,y,.19),dark)
            L.cyl("Pin",.0061,.0061,(x,y,.397),iron,14)
        box("Trestle",(.079,.434,.073),(x,.783,.319),dark)
    box("Bearer",(3.61,.041,.091),(-.061,.67,.31),dark)
    box("Shelf",(4.191,.437,.034),(-.0,1.616,1.517),dark)
    for x in (-1.941,-.586,.596,1.981):
        box("Upright",(.046,.046,1.793),(x,1.759,.901),oak)
        rod("Strut",(x,1.719,1.14),(x,1.43,1.497),.023,dark)
        box("Post",(.051,.046,.531),(x,1.437,1.277),dark)
    box("Coat rail",(4.013,.05,.097),(.0,1.441,1.361),oak)
    rng=random.Random(621)
    for i in range(13):
        x=-1.791+.301*i
        rope("Hook",[(x,1.44,1.36),(x,1.36,1.33),(x,1.341,1.38)],iron,.0057)
        if i in (0,3,4,7,10,12):
            panelled=[]
            for k in range(22):
                z=k/21
                panelled.append([(.11*sin(t)*(.41+.697*z)+x+.027*sin(z*7),
                      1.324+(.061+.036*z)*cos(t)+.019*sin(7*t+z*4),
                      1.381-1.093*z+.031*sin(3*t)*z)
                         for t in (j*tau/43 for j in range(43))])
            skin("Left behind",panelled,W.duck() if i%2 else W.brown(),loop=True)
        for j in range(rng.randrange(1,4)):
            box("Parcel",(.237,.313,.071),(x,1.61,1.574+.071*j),
                  oak if j else dark,rot=(0,0,rng.uniform(-8,8)),edge=.013)
    rod("Crook",(-.774,1.684,2.367),(-.774,.66,2.367),.019,iron)
    rod("Latch",(-.774,.66,2.367),(-.774,.66,1.686),.009,iron)
    hurricane((-.774,.66,1.69),180,3.14,3,87,.841)
    ground_contact([(-.017,.806,.401,.636,.471,.0),(-.341,.719,.402,.441,.621,0.),
          (-.073,.391,.001,.231,.319,11.),(.187,.361,.001,.217,.344,-9.)],.771)


def waiting(scene,a,ticket,n):
    W.hall(None,n,913,.267,(.719,.783,.987),.057)
    screen(n,W.rivet())
    bench()
    panel((.811,1.281,1.296),(.211,.39,.193),31.,.627,(.556,.739,1.),True,.294)
    panel((-.719,.364,1.46),(-.137,.731,.847),11.3,.234,(1.,.637,.277),True,.317)
    panel((1.013,-.571,1.361),(.017,.711,.919),21.,.913,(.797,.874,.937))
    panel((-.331,-.494,1.096),(-.269,.314,.519),7.3,.741,(1.,.797,.617),False)
    panel((.991,.029,.911),(.511,.061,.034),21.,.217,(1.,.676,.361),True,.096)
    dust(56,(-.271,.813,1.309),(-.463,-.613,-.141),27,71,.451,114,19)
    scene.view_settings.exposure=-.71
    def view(f):
        face=a["bp"]["Head"][f-1]+V((.006,-.114,.069))
        cuff=a["bp"]["RightHand"][f-1]
        left=a["bp"]["LeftHand"][f-1]
        if f<46:
            eye=focus((-.217,-1.889,1.174),(-.417,-1.301,1.219),f/45.)
            p=focus(face,(-.283,.627,.559),.374)
            return eye,p,63,2.631,p
        if f<74:
            eye=focus((-.946,.151,.997),(-.876,.051,.713),(f-46)/28.)
            p=focus(cuff,(-.294,.683,.516),.277)
            return eye,p,61,-3.714,cuff
        if f<127:
            eye=value([(74,(.584,-.427,1.061)),(91,(.011,-.517,1.026)),
                      (105,(-.576,-.594,1.126)),(119,(-.507,-.487,1.139)),(126,(-.389,-.481,1.119))],f)
            pt=focus(face,left,value([(74,.19),(97,.291),(102,.172),(117,.24),(126,.31)],f))
            return eye,pt,54,3.217*damp(f,89,26.,36.),face
        if f<158:
            eye=value([(127,(.777,-.273,.926)),(137,(.637,-.179,.839)),
                      (147,(.561,-.077,.394)),(157,(.47,-.017,.307))],f)
            pt=ticket[f-1]
            return eye,pt,53,2.3+2.77*damp(f,149,11.,15.),pt
        eye=focus((.394,-1.631,.76),(.11,-1.941,.656),(f-158)/22.)
        pt=focus(face,cuff,.381)
        return eye,pt,44,-.933,pt
    operate(scene,n,view,5.617,.537)

