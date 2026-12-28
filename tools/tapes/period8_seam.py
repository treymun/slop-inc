"""An evening with the other man's jacket. Clothing inspection, February."""
from period8_tools import *
from period8_billet import underground,boxroom,desk,stool,taper,shirt
import random

LEVEL=.717
WHO=5
SIDES=[("Left",1.),("Right",-1.)]


def pose_seam(f):
    # Centre, half-span and bias in the raised edge.
    return value([(1,(.059,.209,.856,.057,-.024)),(9,(.079,.174,.939,.069,-.013)),
         (18,(.112,.154,1.006,.084,.017)),(25,(.141,.161,1.014,.087,.013)),
         (32,(.107,.167,1.017,.086,.011)),(37,(.079,.141,1.023,.084,-.011)),
         (41,(.078,.131,1.037,.086,-.029)),(44,(.073,.127,1.034,.087,-.018)),
         (52,(.074,.136,1.004,.092,-.014)),(59,(.083,.14,.991,.094,.007)),
         (68,(.071,.134,.981,.095,.012)),(73,(.072,.133,.984,.096,.009)),
         (79,(.097,.154,1.059,.089,.029)),(84,(.067,.148,1.083,.097,-.026)),
         (89,(.041,-.043,.989,.096,-.027)),(92,(.057,-.119,.837,.087,-.041)),
         (96,(.086,-.166,.781,.093,.003)),(101,(.093,-.17,.728,.087,-.004)),
         (105,(.092,-.169,.739,.087,.0)),(109,(.093,-.169,.728,.091,-.001)),
         (117,(.092,-.169,.727,.091,-.001)),(124,(.116,-.166,.731,.096,-.002)),
         (131,(.118,-.164,.728,.096,.0)),(165,(.118,-.164,.728,.096,.0))],f)


def edge(f,sign):
    x,y,z,w,bias=pose_seam(f)
    tap=(damp(f,37,6.,5.)+.7*damp(f,44,5.,4.)) if 33<=f<49 else .0
    return V((x+w*sign,y+.007*sign,z+sign*bias+min(.0,sign)*tap*.014))


def axis(sign):
    d=V((-.829*sign,-.559,.02)).normalized()
    u=V((-.22*sign,.311,.921))
    b=d.cross(u).normalized()
    return d,b.cross(d),b


def wrist(f,sign):
    d,u,b=axis(sign)
    return edge(f,sign)-d*.111-u*.022-b*.0465*sign


def prepare(s):
    underground(s,943,.054)
    s.update(pos=[-.119,.223,.0],yaw=0.,props={},pose_add=[])
    actor(s,WHO,"dread",[(1,.073),(12,.136),(27,.219),(39,.184),(55,.213),
          (68,.347),(74,.734),(82,.919),(94,.694),(112,.437),(126,.216),(149,.334)],
         [(1,-.611,-.876),(17,-.019,-.51),(26,.147,-.568),(39,-.396,-.67),
          (49,-.198,-.554),(58,.31,-.601),(71,.121,-.57),(84,.19,-.471),
          (96,-.113,-.817),(123,.017,-.798),(154,-.22,-.77)],
         [7,16,26,49,54,71,77,92,105,111,135,141],cut="short04",tight_collar=False,
         gripL=[(1,.58),(84,.58),(90,.111),(106,.367),(121,.183),(139,.741)],
         gripR=[(1,.58),(86,.58),(94,.141),(117,.077),(129,.227),(147,.371)],
         lids=[(1,.42),(21,.219),(42,.379),(62,.169),(77,.021),(91,.198),(126,.171),(141,.291)])
    bend(s,pose("Head","x",(1,17),(12,16),(22,12),(35,13),(45,17),
              (62,24),(76,-7),(84,19),(94,37),(116,33),(128,43)),
         pose("Head","y",(1,-21),(17,-9),(34,13),(42,7),(71,-4),(77,-22),(97,-11),
              (111,13),(123,21),(138,4),(161,8)),
         pose("Spine02","x",(1,4),(27,2),(51,7),(77,-4),(81,-7),(84,-3),(92,16),(127,7)))
    s["reach"]=[]
    for side,sign in SIDES:
        rest=([ [92,[.329,.107,1.041],.941],[101,[.367,.166,.967],.937],
              [119,[.354,.236,.939],1.],[134,[.346,.204,.905],1.],
              [146,[.333,.193,.786],.979] ] if sign>0 else [
             [92,[-.19,-.024,.971],1.],[102,[-.262,.034,.913],1.],
             [114,[-.116,.054,.875],1.],[117,[-.08,.049,.8731],1.],[119,[-.064,.046,.8773],1.],
             [121,[-.049,.048,.8793],1.],[124,[-.029,.051,.8823],1.],[131,[-.136,.032,.941],.973],
             [149,[-.223,.093,.917],1.]])
        s["reach"].append(dict(bone=side+"ForeArm",pole=(.1+.95*sign,.391,.537),
            pole_angle=-136 if sign>0 else -48,keys=[
              [f,list(wrist(f,sign)),1.] for f in range(1,85 if sign>0 else 87)]+rest))
    directions(s,"A button on the wrong side. He inspects a regimental jacket by the seams, bringing the fold up close. A dark speck on the cloth begins to move.",
         [(1,"wind under the door"),(9,"creak of cloth lifted to eye level"),
           (37,"a nail taps a horn button"),(44,"small second tap"),
           (55,"a breath sucked in"),(60,"cut to the seam"),(68,"a little tick"),
           (72,"startled breath"),(86,"wool whips free"),(101,"button on wood"),
           (108,"light second impact"),(119,"scraping at the cloth"),(135,"near silence")],
           cuts=[60,75,135],dye="night",wear=.691,edge_flare=.617)


def pinch(a):
    """Close the first two digits around a rolled 4 mm edge. Pose the
    thumb from the root and close the index from the first knuckle."""
    import cast_geo8 as G, cast8, numpy as np
    for side,sgn in SIDES:
        name=side+"Hand"
        hand=next(o for o in a["arm"].children if "Fingers" in o.name and side in o.name)
        loc,_,_,bends=G.glove(WHO,False,side)
        closed=bends[0]+(bends[1]-bends[0])*.74
        raw=G.xyz(G.shape(WHO,False)[0])
        def pt(label):
            return G.point(raw,label+"."+side[0])-G.point(raw,"wrist."+side[0])
        basis=G.basis(pt("finger3-1"),pt("finger2-1")-pt("finger5-1"))
        v=(raw-G.point(raw,"wrist."+side[0]))@basis
        keep=np.zeros(len(v),dtype=bool)
        keep[G.GROUP["body"]]=True
        keep&=(v[:,0]>-.069)&(v[:,0]<.24)&(np.linalg.norm(v[:,1:],axis=1)<.115)
        ids=G.subset(keep)[0]
        delta=np.zeros_like(loc)
        for i,angle in [(1,22.),(2,-14.)]:
            pivot=pt(f"finger{i}-1")@basis*1.036
            move=G.rot([.0,1.,.0],sgn*angle)
            w=np.zeros(len(v))
            for j in (1,2,3):
                for k,p in G.WEIGHTS[f"finger{i}-{j}."+side[0]]:
                    w[k]+=p
            delta+=((closed-pivot)@(move-np.eye(3)).T)*w[ids,None]
        origin=cast8.rest(a,name)
        base=G.basis(origin-cast8.rest(a,side+"ForeArm"),np.array((.0,-1.,.13)))
        stop=84 if sgn>0 else 86
        cast8.keys(hand,loc@base.T+origin,delta@base.T,a["scale"],"Inspection",
                 [(1,1.),(stop,1.),(stop+5,.0)])


def direct(s,scene,actors,n):
    a=actors["patient"]
    shirt(a,(.377,.341,.284),False)
    boxroom(s,n,943,stairs=False)
    desk(.081,.013,LEVEL,1.143,.623)
    stool(.128,.596,.444,-6.)
    taper((.473,-.193,LEVEL),n,595,5.7,84)
    for side,sign in SIDES:
        d,u,b=axis(sign)
        palm(a,side,[(1,1.,tuple(d),tuple(u)),(84 if sign>0 else 86,1.,tuple(d),tuple(u)),
             (95,.96,(-.653*sign,-.451,-.114),(-.231*sign,.03,.839)),
             (109,.931,(-.674*sign,-.699,-.307),(-.683*sign,.69,.281)),
             (119,.99,(-.763*sign,-.675,-.596),(-.623*sign,.646,.136)),
             (124,1.,(-.743*sign,-.711,-.581),(-.643*sign,.67,.126)),
             (143,.731,(-.371*sign,-.667,-.311),(-.667*sign,.569,.123))])


    jacket(n)
    fleck(n)
    light(a,scene,n)


ROLL={"tx_insect":(prepare,direct)}
def pattern(f):
    x,y,z,w,b=pose_seam(f)
    right,left=edge(f,-1),edge(f,1)
    toss=value([(1,.0),(84,.0),(91,.311),(99,.97),(101,1.)],f)
    stretch=.121-(left-right).length*.5
    def point(u,v):
        # The two fingers oppose at u=+/-1, v=0. Fold over the
        # underside of the lip, easing the taut yoke toward the hem.
        p=right.lerp(left,(u+1.)*.5)
        k=max(.0,1.-u*u)
        s=max(.0,min(1.,v/.321))
        side=.013*min(1.,abs(v)*31.)*u
        kink=.741*sin(10.717*u+3.1*s+sin(u*3.44))+.344*cos(19.7*u-7.*s)+.227*cos(23.*u+2.*s)
        pleat=(.003+.077*stretch)*kink*k
        p.x+=side+.071*s*u+.009*sin(3.*pi*s+u*.7)*s
        p.y-=v*(1.-2.*toss)
        p.y+=pleat+.061*sin(6.*s)*s
        p.z-=k*stretch*(1.-toss)*.491
        p.z+=.0071*sin(11.*u+41.*v)*s
        # Turn into the hanging part. Keep the lip under the thumb
        # level, then drop over the vertical face of the cloth.
        lift=max(.0,v-.026)
        p.y+=lift*(1.-toss)*.67
        p.z-=lift*(1.-toss)*.973
        p.z+=.37*(1.-toss)*v*abs(u)**3
        p.z+=toss*(kink*.005*min(1.,abs(v)*73.)+.006*s)
        if p.z<LEVEL+.018:
            d=LEVEL+.018-p.z
            p.z=LEVEL+.018-.014*(1.-exp(-d/.013))
            p.y-=.57*d*(1.-toss)
        # The lifted half settles over the open placket and shoulders.
        b=max(.0,min(1.,(.783-p.z)*29.))
        c=max(.0,min(1.,(p.y+.14)*14.))
        p.z+=b*c*(.016+.024*max(.0,min(1.,(abs(p.x-.093)-.119)*21.)))
        return p
    return point


def jacket(n):
    serge=layered("Olive warp",(.061,.044,.021),(.271,.209,.111),9,.0031,.811,.0,.21)
    mending=layered("Cotton tape",(.291,.178,.086),(.579,.451,.262),23,.0013,.793,.0,.17)
    dark=layered("Piping",(.026,.017,.009),(.111,.063,.033),19,.0012,.789,.0,.134)
    rib=layered("Facing",(.091,.063,.037),(.397,.291,.161),23,.0024,.781,.0,.11)
    thread=L.mat("Waxed thread",(.533,.441,.316),rough=.86)
    brass=layered("Button brass",(.064,.037,.019),(.429,.27,.143),13,.003,.439,.61)
    # One working lapel, a canvas tongue, ribs of machine stitching and
    # the jacket below. Shift all vertices in the worker's grip together.
    vs=[-.018,-.015,-.013,-.011,-.007,-.003,.0,.003,.005,.006,.008,.011,.013,
          .014,.016,.019,.022,.024,.026,.028,.031,.036,.043,.049,.05,.052,.054]
    vs.extend(.059+.269*k/31. for k in range(32))
    def swatch(f):
        pt=pattern(f)
        rows=[]
        for j,v in enumerate(vs):
            row=[]
            for i in range(81):
                u=(i-40.)/40
                bevel=.0017 if j in (1,9,13,24) else .0
                q=pt(u,v)
                q.z+=bevel+.00034*sin(117*u)*min(1.,abs(v)*117.)
                row.append(q)
            rows.append(row)
        return rows
    cloth=skin("Lapel",swatch(1),serge)
    for mat in (mending,dark,rib,thread):
        cloth.data.materials.append(mat)
    for face in cloth.data.polygons:
        u=face.index%80
        v=face.index//80
        if v<19:
            face.material_index=1
            if v in (1,17) and u%3!=0:
                face.material_index=2
            if v in (9,13):
                face.material_index=3
        elif v in (20,21,22,23,24,25):
            face.material_index=3
        if u in (0,79) or (v==23 and u%3):
            face.material_index=2
    cloth.shape_key_add(name="Folded")
    frames=sorted(set(list(range(1,60,2))+list(range(59,111))+list(range(111,133,2))+[n]))
    for i,f in enumerate(frames[1:],1):
        key_=cloth.shape_key_add(name="Lift",from_mix=False)
        key_.data.foreach_set('co',[x for row in swatch(f) for p in row for x in p])
        for j in range(i-1,min(i+2,len(frames))):
            key_.value=1. if i==j else .0
            key_.keyframe_insert("value",frame=frames[j])
    cloth.modifiers.new("Unpicked","SUBSURF").render_levels=1
    wool=cloth.modifiers.new("Two thicknesses","SOLIDIFY")
    wool.thickness=.0036
    wool.offset=.0
    stud=pivot("Button",(.0,.0,.0))
    prop(L.cyl("Button",.011,.003,(.0,.0,.002),brass,32),stud)
    prop(L.cyl("Edge",.0114,.001,(.0,.0,.003),brass,32),stud)
    for k in (-.002,.002):
        prop(L.cyl("Eye",.0011,.0009,(k,.0,.0034),dark,12),stud)
    prop(rope("Thread",[(-.002,.0,.003),(.0,.0,.0046),(.002,.0,.003)],thread,.0006),stud)
    for f in range(1,n+1):
        p=pattern(f)
        key(stud,f,p(-.827,.003)+V((.0,.0,.0016)),
            (4.1*sin(.391*f),.0,6.1))
    # The sleeves lie flat on the bench on either side of the turned
    # back lining. The placket appears for a moment as the seam falls.
    back=[]
    for j in range(35):
        v=j/34.
        row=[]
        for i in range(45):
            u=(i-22)/22.
            row.append((.093+(.141+.029*v)*u,-.119+.346*v-.059*abs(u)**3*v**2,
               LEVEL+.008+.003*sin(21*u+11*v)+.0014*cos(34*u-9*v)))
        back.append(row)
    p=skin("Field coat",back,serge)
    p.modifiers.new("Interlining","SOLIDIFY").thickness=.0051
    for j in range(4):
        y=.19-j*.067
        L.cyl("Popper",.009,.003,(.086,y,LEVEL+.014),brass,32)
        L.cyl("Rear popper",.006,.003,(.086,y,LEVEL+.0141),rib,21)
    for dx in (.071,.09,.106):
        rope("Run",[(dx,-.116,LEVEL+.013),(dx,.223,LEVEL+.013)],dark,.0011)
    for sign in (-1.,1.):
        rows=[]
        for j in range(48):
            v=j/47.
            xx=.093+sign*(.124+.14*v+.057*sin(2.314*v))
            yy=.147-.257*v+.051*sin(2.71*v)
            width=.069-.011*v+.0043*sin(19*v)
            fullness=.039*(1.-.37*v+.177*sin(9*v))
            row=[]
            for i in range(33):
                t=i*tau/33
                u=cos(t)
                r=sin(t)
                wrinkle=.003*sin(5.7*t-21.*v)+.0017*cos(43*v+6*t)
                row.append((xx+sign*width*u*(.29+.71*v),
                  yy+width*u*(1.-.831*v),LEVEL+.006+max(-.003,(fullness+wrinkle)*(.48+.547*r))))
            rows.append(row)
        ob=skin("Coat sleeve",rows,serge,loop=True)
        ob.data.materials.append(dark)
        ob.data.materials.append(rib)
        for p in ob.data.polygons:
            j=p.index//33
            if j in (4,35,45):
                p.material_index=1
            elif j in (36,37,43,44):
                p.material_index=2
        for j in (4,36,45,47):
            prop(rope("Turnover",rows[j]+[rows[j][0]],dark if j!=36 else rib,.0016))
        for j in (39,42):
            loc=V(rows[j][7])+V((.0,.0,.002))
            L.cyl("Fastening",.007,.003,loc,brass,23)
            L.cyl("Fastening",.0051,.0032,loc,rib,23)



def crawl(f):
    u=value([(1,-.211),(37,-.113),(42,-.13),(59,-.093),(63,-.087),
        (68,-.016),(71,.013),(74,.051),(87,.079),(109,.119),
        (126,.171),(138,.214),(142,.283),(149,.336),(156,.317),(162,.413)],f)
    v=.014+.00241*sin(.091*f)+.0011*sin(.271*f)
    return u,v


def fleck(n):
    husk=layered("Speck",(.009,.004,.003),(.103,.037,.009),13,.017,.391,.17)
    leg=L.mat("Tick",(.011,.006,.003),rough=.516)
    chest=layered("Glint",(.024,.009,.003),(.266,.127,.054),17,.019,.271,.527)
    tick=pivot("Between stitches",(.0,.0,.0))
    tick.rotation_mode="QUATERNION"
    prop(L.ball("Husk",.0023,(-.0011,.0,.0016),husk,3,(1.411,.794,.61)),tick)
    prop(L.ball("Joint",.00147,(.0011,.0,.0014),chest,3,(1.113,.791,.791)),tick)
    prop(L.ball("Head",.000963,(.00254,.0,.00129),husk,2,(1.54,.863,.893)),tick)
    for sign in (-1.,1.):
        prop(rod("Thread",(.003,.00031*sign,.00147),
             (.00524,.00177*sign,.001911),.000134,leg,.00004),tick)
        for j in range(3):
            joint=prop(pivot("Joint",(.00181-j*.0019,.00061*sign,.0017)),tick)
            prop(rod("Fibre",(.0,.0,.0),(.00067,.0023*sign,.00031),.00029,husk,.00018),joint)
            prop(rod("Knee",(.00067,.0023*sign,.00031),(.00134-j*.0011,.00331*sign,-.00157),
                     .000167,leg,.000074),joint)
            for f in range(1,n+1):
                key(joint,f,angles=(.0,.0,14.*sin(1.67*f+3.*j+1.5*sign)))
    for f in range(1,n+1):
        path=pattern(f)
        u,v=crawl(f)
        p=path(u,v)
        x=(path(u+.003,v)-p).normalized()
        b=(path(u,v+.001)-p).normalized()
        z=x.cross(b).normalized()
        if z.z<.0:
            z=-z
        loc=p+V((.0,.0,.0034))
        rot=Matrix((x,z.cross(x),z)).transposed()@Matrix.Rotation(.137+.29*sin(.317*f),3,"Z")
        tick.rotation_quaternion=rot.to_quaternion()
        tick.keyframe_insert("rotation_quaternion",frame=f)
        key(tick,f,loc)


def light(a,scene,n):
    # Hold focus just above the pile of wool in both inserts.
    panel((-.017,1.213,1.196),(.12,.356,.95),33.,.716,(.631,.741,.881))
    panel((-.311,.119,1.241),(.121,.144,.937),3.3,.179,(1.,.717,.461))
    panel((.217,-.496,1.321),(.129,.411,1.1),5.1,.631,(1.,.73,.591),False)
    panel((.934,1.146,1.136),(.216,1.81,.916),13.4,.471,(.89,.717,.614))
    scene.view_settings.exposure=-.719
    scene.camera.data.clip_start=.013
    def move(f):
        point=pattern(f)(*crawl(f))+V((.0,.0,.0047))
        if f<60:
            eye=value([(1,(-.513,-.621,1.176)),(14,(-.427,-.573,1.279)),
                 (34,(-.231,-.472,1.209)),(52,(-.176,-.427,1.287)),
                 (59,(-.133,-.394,1.319))],f)
            hp=a["bp"]["Head"][f-1]+V((.0,-.089,.099))
            target=focus(hp,point,value([(1,.663),(23,.492),(39,.659),(59,.811)],f))
            return eye,target,47,-.971,focus(hp,point,value([(1,.13),(14,.123),(36,.93),(58,1.)],f))
        if f<75:
            return point+V((-.007,-.057,.143)),point,81,2.71,point
        if f<135:
            eye=value([(75,(.373,-.631,1.316)),(83,(.459,-.649,1.374)),
                   (99,(.514,-.621,1.381)),(116,(.336,-.486,1.393)),(133,(.291,-.446,1.471))],f)
            target=value([(75,(.11,.297,1.056)),(86,(.109,.233,1.07)),
                (93,(.094,.097,.926)),(101,(.09,.013,.814)),(119,(.097,-.003,.789)),
                (134,(.124,-.077,.777))],f)
            return eye,target,54,.917+1.547*damp(f,84,12.,17.),focus(target,point,.663)
        loc=point+V(value([(135,(.071,-.087,.171)),(149,(.037,-.071,.146)),
                 (165,(.013,-.027,.135))],f))
        return loc,point,83,-.114,point
    operate(scene,n,move,7.71,.121)

