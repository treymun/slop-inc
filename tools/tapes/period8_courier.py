"""The despatch rider. January thaw.
A bicycle starts to coast unattended and its owner falls out of step.
The wheel is still moving when the post beside it has gone quiet.
"""
from period8_tools import *
from period8_furrow import open_country,skyline,track
from period8_tumble import typeon
import period8_tunic as kit
import random


def place(f):
    y=value([(1,-.219),(26,-.254),(45,-.352),(61,-.419),
        (68,-.457),(75,-.604),(83,-.796),(94,-.809)],f)
    # Stop the fall on the rubber handle, then rock on the pedal.
    lean=value([(1,-2.1),(19,-.1),(39,1.1),(56,-1.),(61,-2.1),(69,-11.),
             (74,-27.),(79,-48.),(83,-72.7),(86,-66.3),(89,-72.1),
             (92,-70.6),(95,-72.4),(98,-71.9)],f)
    m=Matrix.Rotation(radians(lean),3,"Y")
    p=V((-.429,y,.0))
    return p,lean,m


def prepare(s):
    s["fx"].clear()
    open_country(s,271,True)
    s.update(sway=.0,path=[[f,[0,0,z]] for f,z in [(1,.013),(51,.013),(66,.022),(72,.027),
              (83,.031),(87,.03),(90,.004),(92,.0),(94,.011),(96,.037),(101,.033),
              (116,.024),(145,.023),(170,.023)]])
    actor(s,8,"weak",[(1,.194),(15,.246),(25,.817),(32,.376),(51,.676),(63,.913),
          (76,.441),(90,.993),(108,.497),(124,.33),(142,.613),(169,.091)],
          [(1,-.367,-.41),(13,-.641,-.21),(27,.379,.273),(38,.017,-.061),
           (55,-.416,-.71),(64,-.634,-.63),(78,.27,.38),(92,-.637,.33),
           (104,.317,-.191),(115,-.613,.381),(127,-.921,.08),(146,-.891,-.13),
           (157,-.871,-.237),(170,-.869,-.23)],[11,24,31,52,77,86,96,111,129,143,151],
          hat=True,tight_collar=False,gripR=[(1,.391),(23,.371),(39,.384),(54,.417),(61,.364),
               (65,.43),(70,.151),(84,.897),(95,.19),(118,.414),(148,.11),(166,.072)],
          gripL=[(1,.377),(18,.213),(31,.591),(39,.17),(55,.391),(75,.773),
               (93,.162),(103,.471),(153,.176)],
          lids=[(1,.213),(25,.517),(39,.129),(52,.261),(76,.428),(91,.083),
             (96,.781),(113,.091),(127,.461),(149,.579),(168,.88)])
    bend(s,pose("Head","y",(1,-22),(16,-31),(28,7),(37,21),(49,9),(58,-14),
            (73,-31),(93,-13),(106,21),(119,36),(147,41),(170,48)),
         pose("Head","x",(1,11),(14,9),(21,-6),(31,-13),(42,-4),(57,19),
            (72,7),(93,9),(99,2),(112,8),(146,12)),
         pose("Spine02","x",(1,3),(14,9),(34,-2),(46,1),(54,7),(74,-1),(86,.0),(93,-2),(97,-4),(104,-6.5),(114,-7.1)),
         pose("Spine","x",(1,.0),(93,.0),(101,-7),(114,-12)),
         pose("neck","x",(1,.0),(95,.0),(103,-7),(117,-11)),
         pose("RightLeg","x",(1,.0),(91,.0),(97,23),(100,41),(101,37),(104,25),(106,9),(109,1),(111,0.)),
         pose("LeftLeg","x",(1,.0),(93,.0),(100,9),(104,25),(106,19),(109,4),(111,2.1)))
    bar=[]
    for f in range(1,65):
        p,t,m=place(f)
        bar.append([f,list(p+m@V((.249,-.163,1.106))),1.])
    s["reach"]=[dict(bone="RightForeArm",keys=bar+[
           [68,[-.213,-.536,.947],.82],[72,[-.132,-.374,.893],.716],
           [83,[.073,-.311,.714],.512],[91,[-.177,.221,.397],.269],
           [99,[-.477,.801,.077],.801],[106,[-.493,.751,.029],1.],
           [111,[-.481,.743,.027],1.],[121,[-.477,.746,.027],1.],
           [142,[-.461,.759,.031],1.],[169,[-.462,.757,.029],1.]]),
          dict(bone="LeftForeArm",keys=[
           [1,[.493,-.417,.964],.234],[13,[.446,-.413,.987],.854],
           [23,[.361,-.579,1.024],.892],[32,[.329,-.55,1.173],.989],
           [44,[.27,-.578,1.153],.984],[54,[.312,-.606,1.093],.861],
           [67,[.303,-.577,.981],.913],[86,[.27,-.216,.827],.353],
           [94,[.546,.554,.293],.417],[101,[.636,.867,.084],.883],
           [107,[.641,.873,.033],1.],[116,[.636,.891,.022],1.],
           [139,[.619,.906,.018],1.],[170,[.624,.907,.018],1.]])]
    directions(s,"A despatch rider stops walking but the bicycle wants to carry on. The brass bell catches the ground. One spoke gleams at a time as the front wheel runs down.",
          [(1,"winter wind, wire humming"),(11,"freewheel turning very slowly"),(25,"gasp"),
           (47,"a laboured breath"),(55,"a short brake squeal"),(62,"hand slips"),
           (73,"pedal catches and drags"),(83,"bicycle hits mud to the left"),
           (89,"handlebar bell rings once by accident"),(94,"hip and pack hit mud"),
           (98,"water splashes beside his head"),(109,"rattle from a loose mudguard"),
           (126,"slowing spokes"),(147,"a distant clock"),(157,"last clicks of the wheel")],
          cuts=[35,82,117],dye="rose",edge_flare=.771,grab=94)


def wheel(root,front,rubber,enamel,brass,steel):
    y=-.551 if front else .536
    axle=prop(pivot("Wheel",(.0,y,.337)),root)
    hub=prop(pivot("Centre",(.0,.0,.0)),axle)
    hub.rotation_euler.y=pi*.5
    def tyre(r,w,mat):
        loops=[(r+w*cos(t),r+w*cos(t),w*sin(t)) for t in (tau*j/13. for j in range(14))]
        rings("Rim",loops,mat,hub,72)
    tyre(.318,.018,rubber)
    tyre(.299,.008,steel)
    for d in (-1.,1.):
        prop(L.cyl("Flange",.034,.006,(.0,.0,d*.027),steel,28),hub)
        prop(L.cyl("Cap",.014,.011,(.0,.0,d*.047),brass,8),hub)
    prop(L.cyl("Axle",.017,.081,(.0,.0,.0),steel,18),hub)
    for j in range(36):
        k=j*tau/36
        d=(-1.)**j
        a=V((.031*cos(k+.24*d),.031*sin(k+.24*d),.027*d))
        b=V((.297*cos(k),.297*sin(k),.0))
        prop(rod("Spoke",a,b,.00121,steel),hub)
        prop(rod("Nipple",a.lerp(b,.931),b,.00241,brass),hub)
    prop(rod("Valve",(.0,.294,.0),(.0,.262,.0),.0036,brass),hub)
    p=[]
    for i in range(34):
        t=-.137+3.101*i/33.
        p.append([(.027*cos(u),y+sin(t)*(-.364+.019*sin(u))*(1 if not front else -1),
               .337+cos(t)*(.364-.019*sin(u))) for u in (j*pi/7. for j in range(8))])
    # Draught guards extend over the crown, with stays on both dropouts.
    p=p[:21] if front else p[:24]
    skin("Mudguard",p,enamel,root)
    for d in (-1.,1.):
        prop(rod("Stay",(.036*d,y,.337),(.024*d,p[-1][0][1],p[-1][0][2]),.00278,steel),root)
    return axle


def bicycle(n):
    black=layered("Solid rubber",(.006,.005,.003),(.048,.037,.019),27,.029,.783)
    paint=layered("Bottle green",(.006,.021,.016),(.044,.091,.068),7,.006,.339,.381)
    brass=layered("Bell metal",(.128,.071,.029),(.594,.319,.117),11,.027,.237,.811)
    steel=layered("Chromed",(.074,.066,.061),(.314,.37,.391),8,.013,.271,.731)
    hide=layered("Leather",(.057,.019,.011),(.211,.081,.027),21,.02,.472)
    root=pivot("Despatch bicycle",(.0,.0,.0))
    front=wheel(root,True,black,paint,brass,steel)
    back=wheel(root,False,black,paint,brass,steel)
    def bar(a,b,r=.016,m=None):
        prop(rod("Tube",a,b,r,m or paint),root)
    a=V((0,-.369,.873))
    b=V((0,.171,.873))
    c=V((0,.063,.287))
    d=V((0,-.429,.646))
    bar(a,b)
    bar(b,c,.0173)
    bar(c,d,.0191)
    bar(d,a,.0237)
    for side in (-1.,1.):
        rear=V((side*.043,.536,.337))
        bar(rear,c,.00831)
        bar(rear,b,.0091)
        bar((.043*side,-.551,.337),d,.011)
        bar((.043*side,-.551,.337),(.043*side,-.509,.411),.011)
    bar(a,(.0,-.337,.982),.0113,steel)
    bar((.0,-.337,.982),(.0,-.411,1.013),.012,steel)
    bar((.0,-.411,1.013),(.0,-.411,1.052),.0163,steel)
    bar((-.18,-.411,1.052),(.18,-.411,1.052),.0121,steel)
    for side in (-1.,1.):
        prop(rope("Bent handle",[(.167*side,-.411,1.052),(.181*side,-.396,1.052),
               (.185*side,-.361,1.052),(.171*side,-.311,1.052),(.185*side,-.269,1.052)],steel,.0121),root)
        bar((.175*side,-.269,1.052),(.319*side,-.269,1.052),.014,black)
        bar((.174*side,-.269,1.052),(.188*side,-.269,1.052),.0193,brass)
        bar((.309*side,-.269,1.052),(.319*side,-.269,1.052),.0191,brass)
    bar((-.12,-.411,1.052),(-.12,-.411,1.113),.0091,brass)
    prop(L.ball("Bell",.041,(-.12,-.411,1.137),brass,3,(1.,1.,.661)),root)
    bar((-.131,-.411,1.113),(-.174,-.399,1.128),.006,black)
    for j in range(2):
        prop(rope("Control",[(.161,-.321,1.043),(.181,-.416,.879),
              (.186,-.611,.696),(.067,-.556,.623),(.014,-.441,.657-j*.067)],black,.0037),root)
    bar(b,(.0,.194,.958),.0121,steel)
    saddle=prop(pivot("Saddle",(.0,.166,.966)),root)
    saddle.rotation_euler.z=-1.57
    prop(L.ball("Saddle",.073,(.0,.0,.0),hide,3,(1.2,.88,.346)),saddle)
    prop(L.ball("Nose",.043,(.083,.0,-.007),hide,3,(1.691,.659,.331)),saddle)
    pedal=prop(pivot("Crank",c),root)
    prop(L.cyl("Crankpin",.013,.18,(.0,.0,.0),steel,16,(0,90,0)),pedal)
    for sign in (-1.,1.):
        p=V((.081*sign,.0,.0))
        q=V((.081*sign,.0,-.17*sign))
        prop(rod("Crank",p,q,.0091,steel),pedal)
        box("Pedal",(.093,.066,.026),(.124*sign,.0,q.z),black,pedal,edge=.0042)
    prop(rope("Chainring",[(.063,.103*cos(t),.103*sin(t)) for t in
               (tau*i/48 for i in range(49))],steel,.0046),pedal)
    for j in range(5):
        t=j*tau/5
        prop(rod("Web",(.063,.0,.0),(.063,.099*cos(t),.099*sin(t)),.009,steel),pedal)
    for sign in (-1,1):
        bar((.063,.063,.287+sign*.103),(.061,.536,.337+sign*.041),.0047,black)
    prop(rope("Cog",[(.061,.536+.041*cos(t),.337+.041*sin(t)) for t in
               (tau*i/24 for i in range(25))],steel,.004),root)
    # The bag moves with the rear carrier. The loose buckle comes to
    # rest after the second strike on the road.
    box("Carrier",(.241,.369,.017),(.0,.526,.727),paint,root,edge=.004)
    for d in (-1.,1.):
        bar((.051*d,.536,.339),(.117*d,.633,.73),.0061)
        bar((.0,.191,.841),(.114*d,.34,.726),.006)
    case=prop(pivot("Despatch",(.0,.517,.737)),root)
    box("Satchel",(.281,.301,.139),(.0,.0,.071),hide,case,edge=.014)
    box("Flap",(.29,.307,.037),(.0,-.009,.14),hide,case,edge=.012)
    for i in (-1.,1.):
        box("Webbing",(.297,.042,.173),(.0,.1*i,.079),black,case,edge=.004)
        box("Buckle",(.047,.058,.013),(.033,.1*i,.172),brass,case,edge=.002)
    for f in range(1,n+1):
        p,t,m=place(f)
        key(root,f,p,(.0,t,.0))
        motion=-(p.y+.219)*181./pi/.337
        spin=69*(1-exp(-max(.0,f-82)/23.1))
        key(front,f,angles=(motion+spin,.0,.0))
        key(back,f,angles=(motion+spin*.357,.0,.0))
        key(pedal,f,angles=(19-31*damp(f,73,17,11),.0,.0))
        key(case,f,angles=(7*damp(f,83,9.,7.),6*damp(f,84,11.,9.),.0))


def shallow(mud,water):
    rng=random.Random(13)
    rings("Thaw",[(.0,.0,.006),(.32,.31,.006),(.43,.391,.005),
          (.51,.433,-.012)],water,pivot("Hollow",(.163,.916,.0)),72,
          lambda p,t,i:(p[0]+.051*sin(t*4+i*.3),p[1]+.041*cos(t*7),p[2]))
    for i in range(109):
        dirt=i%7==0
        ob=L.ball("Splash",rng.uniform(.0017,.0081)*(1.731 if dirt else 1.),
                  (.0,.0,.0),mud if dirt else water,1)
        angle=rng.uniform(.0,tau)
        if i<83:
            start=rng.randint(94,99)
            origin=V((.096+.166*cos(angle),.87+.26*sin(angle),.001))
        else:
            start=rng.randint(82,85)
            origin=V((-1.53+.13*cos(angle),-1.113+.132*sin(angle),.0))
        v=V((.836*cos(angle),.778*sin(angle),rng.uniform(.37,1.93)))
        for j in range(-1,16):
            t=j/30.
            p=origin+v*t+V((.0,.0,-4.905*t*t))
            key(ob,start+j,p,(j*61,j*34,7*i),scale=(.74,1.437,1.179) if p.z>.003 else 0.)
    for j in range(3):
        ring=rope("Ripple",[(cos(t),sin(t),.0) for t in (k*tau/72 for k in range(73))],water,.0041)
        for f,r in ((94,.001),(99,.089),(113,.251),(129,.406),(136,.541)):
            key(ring,f+3*j,(.16,.909,.007 if f<125 else -.009),scale=(r,r*.864,r*.671))


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,"cap",False,brace=True,collar=.441,tilt=-6)
    palm(a,"Right",[(1,1.,(.0,-1.,.0),(1.,.0,.0)),(64,1.,(.0,-1.,.0),(1.,.0,.0)),
         (71,.621,(.151,-.913,-.221),(.891,.149,.31)),
         (87,.217,(.17,-.142,.514),(.819,.063,.14)),
         (99,.83,(-.813,.473,.117),(.171,.417,.846)),
         (122,.963,(-.924,.342,.031),(.31,.974,.187)),(170,.961,(-.96,.317,-.041),(.317,.911,.231))])
    palm(a,"Left",[(1,.561,(-.117,-.131,-.841),(-.391,-.717,.08)),
         (23,.764,(-.784,.021,.391),(.213,-.037,.861)),
         (45,.971,(-.957,.193,.076),(.217,-.171,.849)),
         (61,.876,(-.961,.087,-.053),(-.12,-.151,.98)),
         (79,.391,(-.419,-.213,-.098),(.01,-.173,.792)),
         (92,.231,(.917,-.191,.431),(-.13,.214,.614)),(105,.933,(.84,.131,.217),(-.01,.491,.643)),
         (128,.971,(.869,.137,.091),(-.281,.876,.217)),(170,.967,(.841,.19,.079),(-.21,.913,.151))])
    wet,dirt=track(n,True,783)
    skyline(1,.739)
    bpy.data.objects.get("Old parish").location.x=-1.511
    bicycle(n)
    shallow(dirt,wet)
    shadows=ground_contact([(.131,.473,.008,.794,.811,-4),(.392,-.248,.004,.173,.264,14),
             (.03,-.271,.004,.171,.229,-7),(.18,.943,.0075,.483,.671,1),
               (.151,.316,.007,.561,.897,-3),(.642,.877,.006,.443,.131,8),
               (-.479,.763,.007,.34,.191,-9)],.713)
    for shadow in shadows:
        key(shadow,84,scale=.001)
        key(shadow,95,scale=1.)
    lost_cap(n,scene)
    panel((-.827,.271,2.189),(.0,-.291,1.314),91,1.344,(1.,.831,.561))
    panel((.821,-.926,1.631),(.27,-.141,1.411),33,.974,(.731,.817,1.))
    panel((.676,1.814,1.391),(.0,.931,.41),38,.817,(.919,.786,.596))
    panel((-.316,-2.397,.786),(-.67,-1.136,.341),28,1.437,(.77,.836,.944))
    scene.view_settings.exposure=-.391
    def handover(f):
        if f<35:
            c=value([(1,(-1.21,-1.49,.419)),(16,(-1.013,-1.467,.844)),
                   (34,(-.683,-1.394,1.259))],f)
            aim=value([(1,(-.433,-.604,.376)),(13,(-.314,-.53,.726)),
                 (22,(-.247,-.524,.978)),(34,(-.168,-.553,1.103))],f)
            return c,aim,value([(1,38),(19,43),(34,53)],f),1.016,aim
        if f<82:
            c=value([(35,(-.277,-1.821,1.361)),(57,(-.446,-1.977,1.236)),
                 (71,(-.784,-2.386,1.117)),(81,(-.917,-2.638,.946))],f)
            aim=value([(35,(.016,-.301,1.417)),(54,(.0,-.329,1.302)),
                 (68,(-.131,-.361,1.124)),(78,(-.297,-.241,.836)),(81,(-.433,-.166,.719))],f)
            return c,aim,value([(35,53.),(59,44.),(81,33.)],f),-.871,focus(a["bp"]["Head"][f-1],aim,.223)
        if f<117:
            c=value([(82,(-1.817,-1.656,.798)),(95,(-1.691,-1.387,1.279)),
                   (116,(-1.38,-.916,1.521))],f)
            aim=value([(82,(-.341,-.136,.526)),(92,(-.253,.447,.331)),
                (104,(-.099,.712,.181)),(116,(.047,.916,.171))],f)
            return c,aim,35,1.119+4.171*damp(f,94,16,9),aim
        c=value([(117,(1.062,.972,.531)),(147,(1.139,1.281,.667)),
                   (170,(1.416,1.617,.737))],f)
        aim=value([(117,(.17,1.071,.167)),(145,(.166,1.108,.146)),(170,(.094,.912,.14))],f)
        return c,aim,value([(117,61),(147,53),(170,40)],f),-.731,a["bp"]["Head"][f-1]+V((.083,.065,.067))
    operate(scene,n,handover,4.747,.738)


ROLL={"sy_haem_shock":(prepare,direct)}

def lost_cap(n,scene):
    """Leave the hat in the wake of the head when the pack hits mud.
    Bake the previous attachment then let the crown roll ahead of the
    peak. Stop the motion on the lowest actual mesh vertex each frame.
    """
    cap=scene.objects.get("Officer's cap")
    sweat=layered("Sweatband",(.021,.009,.003),(.114,.063,.027),7,.009,.619)
    lining=layered("Lining",(.027,.024,.013),(.147,.11,.064),13,.016,.839)
    rings("Band lining",[(.095,.111,.046),(.089,.106,.044),(.087,.104,.053),
       (.091,.109,.081),(.087,.107,.089)],sweat,cap)
    rings("Cotton lining",[(.091,.109,.089),(.101,.124,.121),(.096,.114,.137),
       (.071,.087,.148),(.013,.017,.146),(.0,.0,.144)],lining,cap)
    prev=scene.frame_current
    follow=[]
    for f in range(1,97):
        scene.frame_set(f)
        follow.append(cap.matrix_world.copy())
    cap.parent=None
    cap.rotation_mode='QUATERNION'
    last=None
    for f,matrix in enumerate(follow,1):
        p,q,scale=matrix.decompose()
        if last and last.dot(q)<.0:
            q.negate()
        cap.rotation_quaternion=q
        cap.keyframe_insert('rotation_quaternion',frame=f)
        key(cap,f,p,scale=scale)
        last=q.copy()
    coords=[]
    scene.frame_set(96)
    for c in cap.children:
        if c.type=="MESH":
            coords.extend(c.matrix_local@v.co for v in c.data.vertices)
    centre=V((.0,.0,.091))
    point=follow[-1]@centre
    q=last.copy()
    for f in range(97,n+1):
        t=(f-96.)/30.
        # Rotation has little resistance in flight. The first strike is
        # followed by a short slide, and a final wobble on the badge.
        angle=value([(96,.0),(100,.814),(104,1.106),(108,1.558),
            (111,1.437),(115,1.481),(119,1.454),(126,1.461)],f)
        rot=Quaternion((-.86,.041,-.417),angle)@q
        u=value([(96,.0),(100,.224),(104,.339),(108,.412),
                (114,.434),(121,.438)],f)
        loc=point+V((-.191*u,u,-.993*t-4.905*t*t))-rot@centre
        bottom=min((rot@v).z for v in coords)
        bounce=value([(96,.0),(100,.0),(102,.033),(104,.0),(106,.009),(108,.0)],f)
        loc.z=max(-bottom+.002+bounce,loc.z)
        cap.rotation_quaternion=rot
        cap.keyframe_insert('rotation_quaternion',frame=f)
        key(cap,f,loc)
    scene.frame_set(prev)

