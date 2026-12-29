"""Third lift. June rain fills the grave. Three separate weights of clay
go across the duckboard. The band of crape on a numbered marker stirs.
"""
from period8_tools import *
from period8_tunic import dress
from period8_weather import shower
from period8_traverse import S
from period8_tumble import typeon
import period8_ward as W
import random

FLOOR=-.891
TOES=(-.176,.237,FLOOR-.009)


# Knuckle centre of the right hand, then the axis running down the
# handle and the turn of the blade. Each bite is a few cm farther
# forward. Metres relative to the upper surface of the field.
PATH=[(1,(-.311,-.203,.236,.573,-.341,-.747,-11.)),
      (6,(-.304,-.204,.286,.529,-.37,-.761,-9.)),
      (10,(-.313,-.213,.231,.476,-.367,-.821,-7.)),
      (14,(-.313,-.173,.116,.377,-.23,-.901,-1.)),
      (18,(-.307,-.161,.083,.371,-.217,-.91,3.)),
      (22,(-.319,-.159,.101,.444,-.259,-.847,4.)),
      (27,(-.313,-.187,.169,.659,-.293,-.694,2.)),
      (31,(-.301,-.207,.226,.861,-.217,-.391,1.)),
      (34,(-.261,-.203,.257,.969,-.13,-.086,6.)),
      (38,(-.141,-.163,.336,.979,.09,.111,13.)),
      (40,(-.091,-.117,.379,.961,.124,.193,23.)),
      (42,(-.094,-.119,.364,.964,.031,.151,19.)),
      (45,(-.239,-.166,.291,.891,-.161,-.313,-1.)),
      (48,(-.301,-.204,.241,.62,-.31,-.71,-11.))]
LENGTH=1.091
SLIDE=.279


def axis(f):
    q=min(f,146)
    c=min(2,(q-1)//48)
    t=min(((q-1)%48)+1,48)
    if f>144:
        t=48
    x,y,h,u,v,w,roll=value(PATH,t)
    g=exp(-((t-18)/7.)**2)
    b=exp(-((t-38)/4.)**2)
    lift=max(.0,f-143.)*.004
    point=V((x+.026*c*g-.021*c*b,y-.017*c*g+.036*(1.-b),h+.007*c*g+.011*c*b+lift))
    d=V((u,v-.017*c*g+.039*c*b,w+.039*(1-c)*b-lift)).normalized()
    v=Matrix.Rotation(radians(roll),3,d)@V((.0,.0,1.)).cross(d).normalized()
    up=d.cross(v).normalized()
    return point,d,v,up


def hand(f,side):
    p,d,v,up=axis(f)
    if side=="Right":
        m=(d+up*(.794*max(.0,-d.z)-.207)).normalized()
        return p-.095*m+.043*m.cross(v),m,v
    p=p+SLIDE*d
    m=(-.91*v-.317*up).normalized()
    return p-.095*m-.043*m.cross(-d),m,-d


def prepare(s):
    W.clear(s,611,.146)
    for k in ("pose_add","reach","extras","sway","ev_caps","ev_coat"):
        s.pop(k,None)
    s.update(set="aidpost",char="soldier",pos=list(TOES),yaw=13.,inplace=1.,
             clips=[dict(clip="Mirror_Viewing",**{"from":1,"to":71},speed=.011)])
    def seq(points,sign=1.):
        return [(t+k*48,v+sign*k*.61) for k in range(3) for t,v in points]
    actor(s,14,"weak",[(1,.41),(13,.67),(28,.331),(38,.747),(51,.184),
        (64,.719),(77,.361),(88,.59),(99,.417),(116,.771),(132,.69),(141,.51),(149,.14)],
        [(1,.24,-.719),(17,-.11,-.893),(27,.67,-.56),(39,.811,.11),(49,.159,-.437),
         (63,.141,-.713),(87,.69,.114),(99,-.143,-.619),(116,.137,-.794),(129,.76,.121),
         (139,.514,.093),(149,-.317,-.19)],
         [16,36,45,67,84,112,118,134,139,148],hat=True,hair=False,
         gripR=seq([(1,.73),(13,.84),(25,.83),(37,.89),(44,.77)],.0),
         gripL=seq([(1,.61),(16,.83),(31,.79),(39,.81),(46,.4)],.0))
    bend(s,pose("Spine02","x",*seq([(1,9),(8,13),(15,29),(21,31),(29,14),(37,-4),(42,1),(47,7)])),
           pose("Spine01","x",*seq([(1,7),(13,19),(19,17),(27,9),(32,4),(39,-1),(44,1),(47,4)])),
           pose("Spine","x",*seq([(1,9),(14,16),(26,9),(36,1),(43,4),(47,9)])),
           pose("Spine02","y",*seq([(1,-14),(13,-19),(19,-11),(26,-7),(33,13),(39,21),(44,3),(47,-9)],-1.)),
           pose("Spine01","y",*seq([(1,-9),(17,-13),(26,-7),(34,9),(39,17),(43,1),(47,-6)],-1.)),
           pose("Head","x",*seq([(1,16),(14,6),(24,3),(33,7),(39,-1),(45,14),(48,17)]),(149,19)),
           pose("Head","y",*seq([(1,1),(11,-7),(18,1),(29,16),(39,9),(43,7),(47,1)],-2.),(150,-43)),
           pose("Head","z",(1,6),(17,-11),(31,1),(47,11),(63,-4),(77,1),(91,11),(103,6),
                (117,-8),(129,3),(138,11),(146,-3)))
    s["reach"]=[dict(bone=side+"ForeArm",pole=(x,.49,.14),pole_angle=ang,
               keys=[[f,list(hand(f,side)[0]),1.] for f in range(1,151)])
               for side,x,ang in (("Right",-1.13,-48.),("Left",1.113,-136.))]
    directions(s,"Third lift. Under the hill in June, three weights of clay break against the same wet board.",
          [(1,"rain against the board and on steel"),(14,"spade bites"),(26,"clay lifts"),
           (38,"first cast over the rail"),(50,"squelch against timber"),
           (62,"spade again"),(78,"breath and heave"),(86,"second cast"),(98,"clay slides"),
           (110,"last bite, metal on stone"),(128,"strain"),(134,"release"),
           (146,"one heavy landing")],cuts=[29,57,95,129],dye="sepia",wear=.913,edge_flare=1.07)


def shovel(n):
    oak=W.wood()
    worn=layered("Worn ash",(.123,.051,.024),(.561,.319,.121),11,.009,.441)
    blade=layered("Annealed",(.019,.016,.014),(.167,.127,.096),11,.009,.474,.674)
    steel=layered("Wear",(.111,.106,.094),(.467,.431,.311),27,.009,.327,.617)
    ob=pivot("The spade",(.0,.0,.0))
    # The top grip is set across the shaft, in line with the blade.
    prop(rod("Grip",(-.077,.0,.0),(.077,.0,.0),.0217,worn),ob)
    prop(rod("Shaft",(.0,-.114,.0),(.0,-.914,.0),.019,worn),ob)
    for sign in (-1.,1.):
        prop(rope("Strap",[(.074*sign,.011,.0),(.071*sign,-.071,.0),(.053*sign,-.09,.0),
              (.017*sign,-.121,.0),(.017*sign,-.177,.0)],blade,.009),ob)
        prop(L.cyl("Fastener",.011,.007,(.083*sign,.0,.0),steel,21,(.0,90.,.0)),ob)
    prop(rod("Socket",(.0,-.697,.0),(.0,-.897,.0),.026,blade),ob)
    for y in (-.136,-.734,-.831):
        prop(L.cyl("Rivet",.005,.054,(.0,y,.0),steel,17),ob)
    edge=skin("Shoulder",[[((.109-.01*u**4)*v,-.816-(LENGTH-.816)*u+.037*u**5*abs(v)**5,
          -.026+.023*abs(v)**2+.017*u**3) for v in (j/18.-1. for j in range(37))]
          for u in (i/36. for i in range(37))],blade,ob)
    edge.modifiers.new("Rim","SOLIDIFY").thickness=.006
    edge.data.materials.append(steel)
    for poly in edge.data.polygons:
        if poly.index//36>=34:
            poly.material_index=1
    prop(rod("Step",(-.107,-.821,-.004),(.107,-.821,-.004),.011,blade),ob)
    for f in range(1,n+1):
        p,d,v,u=axis(f)
        ob.location=p
        ob.rotation_euler=Matrix((v,-d,u)).transposed().to_euler()
        ob.keyframe_insert("location",frame=f)
        ob.keyframe_insert("rotation_euler",frame=f)


def cast_clay(n,soil):
    rng=random.Random(611)
    for j in range(3):
        release=38+48*j
        for k in range(31):
            # Substantial clods hold together on the wet blade. The smaller
            # pieces follow individual arcs and roll away into the grass.
            r=rng.uniform(.011,.023) if k>10 else rng.uniform(.023,.057)
            scale0=(r*1.27,r*1.16,r*.883)
            ob=L.ball("Clay",1.,(.0,.0,.0),soil,2 if k<9 else 1)
            for vtx in ob.data.vertices:
                vtx.co*=rng.uniform(.691,1.269)
            b=rng.uniform(-.061,.061)
            h=rng.uniform(.004,.049) if k>4 else .021
            l=rng.uniform(-.066,.083) if k>2 else -.013
            def carry(f):
                p,d,v,u=axis(f)
                return p+d*(.947+l)+b*v+h*u
            for f in range(release-24,release+1):
                w=min(1.,max(.001,(f-(release-21))/7.))
                key(ob,f,carry(f),(.0,-11.+sin(.34*f)*14.,.613*k),
                    tuple(t*w for t in scale0))
            start=carry(release)
            target=V((rng.uniform(1.411,1.731),rng.uniform(-.17,.457),.0))
            if k in (3,8,12,14,16,23,27):
                target.x=rng.uniform(1.031,1.211)
                target.y-=.243
            target.z=heap(target.x,target.y)+r*.63
            count=12 if k<10 else rng.randint(10,17)
            # Ballistic lift, no teleport between the spade and the pile.
            turn=V((rng.uniform(-176,176),rng.uniform(-96.,96.),rng.uniform(-236.,236.)))
            for i in range(1,count+1):
                t=i/count
                h=.5*9.81*(count/30.)**2*t*(1.-t)
                key(ob,release+i,start.lerp(target,t)+V((.0,.0,h)),turn*t)
            if k>4:
                rise=rng.uniform(.011,.083)
                end=target+V((rng.uniform(.017,.079),rng.uniform(-.074,.047),.0))
                end.z=heap(end.x,end.y)+.47*r
                key(ob,release+count+2,target.lerp(end,.51)+V((.0,.0,rise)),turn*1.14)
                key(ob,release+count+4,end,turn*1.19)


def heap(x,y):
    u=(x-1.59)/.739
    v=(y-.143)/1.246
    return .41*exp(-2.13*(u*u+v*v))+.113*exp(-((u-.237)/.71)**2-(v/.51)**2)+.037+.014*sin(13.*x+14.*y)


def cross(x,y,theta,lean,i,oak,raw,iron,n):
    root=pivot("Cross",(x,y,-.039),theta)
    root.rotation_euler.x=radians(lean)
    box("Stake",(.081,.069,1.086),(.0,.0,.519),oak,root,edge=.006)
    box("Arm",(.637,.041,.094),(.0,-.054,.826),oak,root,edge=.004)
    if i<18:
        for z in (.804,.847):
            prop(L.cyl("Head",.006,.013,(.0,-.077,z),iron,11,(90.,.0,.0)),root)
        box("Tag",(.183,.014,.114),(.0,-.043,.637),raw,root)
        typeon(root,"No. %d"%(473+i),(.0,-.053,.643),.041,iron,True)
    if not i:
        # A narrow mourning band. One side has soaked through.
        crape=layered("Crape",(.011,.009,.006),(.079,.067,.041),16,.011,.941)
        box("Band",(.071,.056,.103),(.17,-.054,.826),crape,root,rot=(.0,11.,.0))
        for d in (-1.,1.):
            def shape(f):
                out=[]
                for k in range(39):
                    t=k/38.
                    turn=.311+1.713*sin(4.*t-.079*f+d)
                    flutter=.061*sin(4.7*t-.179*f)
                    gust=.31*exp(-((f-29)/16.)**2)+.113*exp(-((f-117)/27.)**2)
                    dx=.157+t*(gust+.043*turn+.051*d)
                    dy=-.071+t*(-.127+flutter+.037*turn)
                    dz=.79-t*(.533+.019*d-.841*gust)
                    out.append([(dx+q*cos(turn),dy+q*sin(turn),dz+.061*q) for q in (-.026,.026)])
                return out
            ob=skin("Widow's black",shape(1),crape,root)
            ob.shape_key_add(name="Tie")
            for f in range(1,n+3,3):
                k=ob.shape_key_add(name="Breeze",from_mix=False)
                k.data.foreach_set("co",[p for row in shape(f) for v in row for p in v])
                for t,w in ((-3,.0),(0,1.),(3,.0)):
                    k.value=w
                    k.keyframe_insert("value",frame=f+t)


def field(n):
    oak=W.brown()
    iron=W.rivet()
    clay=layered("Clay",(.036,.019,.011),(.186,.119,.057),11,.031,.467)
    wet=layered("Water in soil",(.061,.034,.019),(.293,.186,.081),6,.017,.317)
    rough=layered("Wet pasture",(.041,.031,.011),(.191,.161,.097),19,.061,.734)
    raw=W.duck()
    rng=random.Random(267)
    box("Bottom",(1.969,2.391,.061),(.0,.0,FLOOR-.031),wet)
    for d in (-1.,1.):
        box("End",(21.,9.,.873),(.0,5.71*d,-.437),rough)
        box("Side",(9.63,2.431,.876),(5.731*d,.0,-.439),rough)
        # Shoring below the surface. Irregular breaks in the sod lip.
        for y in (-.971,.917):
            box("Upright",(.089,.093,.94),(.897*d,y,-.45),oak,edge=.011)
        for j in range(5):
            z=-.114-.191*j
            box("Retaining plank",(.041,2.417,.184),(.861*d,.0,z),oak,edge=.009)
            box("Retaining plank",(1.731,.041,.174),(.0,1.137*d,z),oak,edge=.007)
        for j in range(39):
            y=(j-19)*.061
            L.ball("Root",rng.uniform(.027,.059),(.919*d,y,.0),wet,1,(1.,1.19,.57))
    box("Grave board",(2.434,.241,.051),(.0,-1.019,.026),oak,edge=.009)
    for j in range(6):
        x=-1.011+.413*j
        for y in (-1.09,-.941):
            L.cyl("Nail",.007,.009,(x,y,.049),iron,13)
    patch=skin("Opened ground",[[(x,y,heap(x,y)) for y in (-1.44+.047*i for i in range(71))]
                     for x in (.916+.023*j for j in range(74))],clay)
    patch.modifiers.new("Lip","SOLIDIFY").thickness=.071
    for i in range(113):
        x,y=rng.uniform(.961,2.417),rng.uniform(-1.114,1.311)
        r=rng.uniform(.013,.093)
        ob=L.ball("Clod",r,(x,y,heap(x,y)-r*.141),wet if i%3==1 else clay,1)
        for v in ob.data.vertices:
            v.co*=rng.uniform(.619,1.2)
    # Blade reaches the newly worked face at frames 14, 62 and 110.
    for k in range(53):
        x,y=rng.uniform(-.017,.317),rng.uniform(-.584,-.297)
        L.ball("Break",rng.uniform(.021,.076),(x,y,FLOOR+.013),wet,1,(1.1,1.,.69))
    cross(-.981,-.113,-14.,6.,0,oak,raw,iron,n)
    for j in range(5):
        for i in range(12):
            x=(i-6)*1.419+rng.uniform(-.117,.141)
            y=2.619+j*1.711+rng.uniform(-.147,.147)
            cross(x,y,rng.uniform(-7.,11.),rng.uniform(-9.,6.),1+j*12+i,oak,raw,iron,n)
            ob=L.ball("Barrow",1.,(x,y-.711,-.091),clay,2,(.519,.761,rng.uniform(.219,.343)))
            for v in ob.data.vertices:
                v.co*=rng.uniform(.879,1.067)
    for side in (-1.,1.):
        for i in range(9):
            x=side*rng.uniform(2.671,9.171)
            y=rng.uniform(.0,9.69)
            rod("Trunk",(x,y,.0),(x+.417,y,4.317),.149,oak)
            for h in (2.971,3.691,4.073):
                L.ball("Crown",rng.uniform(.617,1.571),(x+.117*h,y,h),rough,2,(1.,.873,1.37))
    sky=L.mat("June grey",(.639,.711,.827),rough=.79,emit=(.779,.871,1.),emit_strength=1.87)
    box("Cloud",(43.,.13,21.),(.0,12.881,9.931),sky)
    box("Overcast",(43.,17.,.107),(.0,7.381,8.),sky)
    S.mist((-7.31,8.017,-2.071,10.991,-.31,4.317),.127,(.713,.741,.811))
    shower(n,74,(-3.,3.,-1.517,4.193),-.043,519)
    cast_clay(n,wet)


def expose(a,n,scene):
    panel((1.71,3.41,4.874),(-.171,.0,.176),1247.,1.717,(1.,.921,.791))
    panel((-2.417,-1.03,3.217),(.0,.0,-.041),411.,2.431,(.716,.871,1.),False)
    panel((.117,-.491,.477),(-.171,.0,.179),16.,.467,(.893,.731,.517),False)
    panel((.371,8.931,4.11),(.0,8.17,1.043),1317.,4.871,(.671,.737,.914),False)
    scene.view_settings.exposure=-.614
    def operator(f):
        p,d,v,u=axis(f)
        face=V(a["bp"]["Head"][f-1])+V((.037,-.074,.073))
        if f<29:
            t=(f-1.)/28.
            eye=focus((-1.67,-1.843,1.937),(-1.131,-1.477,1.616),t)
            aim=focus((-.641,-.13,.473),(-.079,-.117,-.317),t)
            return eye,aim,37.,-1.371,face
        if f<57:
            t=(f-29.)/28.
            eye=focus((1.379,-2.141,1.367),(1.971,-1.17,1.11),t)
            aim=focus((.173,-.179,.113),(1.331,.013,.467),value([(29,.0),(34,.07),(39,.41),(47,.914),(54,1.)],f))
            return eye,aim,46.,-1.71+2.67*t
        if f<95:
            t=(f-57.)/38.
            eye=focus((.646,-1.191,.69),(.487,-1.163,.59),t)
            aim=focus(face,p+.13*d,value([(57,.171),(63,.573),(72,.391),(84,.31),(91,.071)],f))
            return eye,aim,57.,-1.3+.613*t,face
        if f<129:
            t=(f-95.)/34.
            eye=focus((-.417,-.841,-.163),(-.491,-.831,-.214),t)
            return eye,p+.667*d,37.,-1.41
        t=(f-129.)/21.
        eye=focus((.617,-1.89,.646),(1.317,-2.673,.891),t)
        target=focus(face,(.731,.117,.673),.457)
        return eye,target,37.,-.17,face
    operate(scene,n,operator,5.17,.849)


def direct(s,scene,actors,n):
    W.wipe()
    dress(actors["patient"],"steel",False,False,-3,False,collar=.617)
    for side in ("Right","Left"):
        palm(actors["patient"],side,[(f,1.,*hand(f,side)[1:]) for f in range(1,n+1)])

    field(n)
    shovel(n)
    expose(actors["patient"],n,scene)

ROLL={"ev_graves":(prepare,direct)}
