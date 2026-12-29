"""Half a conversation. Behind a hand-cranked field telephone
the signalman slowly comes to notice he is being filmed.
"""
from period8_tools import *
from period8_traverse import S,trench,slit,board_sign,conduit,dust
from period8_weather import smoke
from period8_tumble import typeon
import period8_tunic as kit
from mathutils import Euler
import random


def prepare(s):
    s["clips"]=[{"clip":"Confused_Scratch","from":39,"to":96},
              {"clip":"Zombie_Scream","from":0,"to":67,"src":"office_lib0.glb",
               "speed":.913,"blend":11},
              {"clip":"retarget_clip","src":"office_diarrhoea.glb","from":20,"to":59,
               "speed":.779,"blend":11}]
    s.pop("retarget_from")
    s.update(light_scale=.851,ambient_scale=.17,collar_bone="Spine")
    s["set_opts"].update(seed=487,half=1.211,depth=1.982,firestep=False,lantern=None,
          sign=None,shells=0,no_clutter=True,flare_e=984,flare_at=68,flare_z=5.1,flare_y=2.71)
    actor(s,5,"gasp",[(1,.047),(14,.116),(24,.289),(41,.076),(57,.419),
          (69,.791),(88,.991),(103,.653),(111,.911),(119,.552),(134,.019),
          (143,.063),(151,.781),(164,.953),(179,.571)],
          [(1,.647,-.119),(19,-.471,-.416),(34,.713,.19),(44,-.657,-.073),
           (55,.243,-.371),(68,.481,.043),(82,-.671,.414),(107,-.211,-.517),
           (111,.681,-.441),(126,-.08,.067),(145,.0,.11),(160,.04,-.04),(177,.573,-.691)],
          [9,34,48,59,69,78,109,119,136,149,166],hat=False,cut="short04",tight_collar=False,
          gripR=[(1,.671),(19,.683),(41,.617),(57,.619),(64,.163),(68,.056),(87,.319),
              (106,.856),(123,.547),(153,.177),(171,.633)],
          gripL=[(1,.537),(32,.671),(54,.871),(77,.413),(98,.181),(119,.659),
              (149,.917),(154,.126),(162,.047),(168,.733),(177,.691)],
          lids=[(1,.143),(24,.491),(33,.23),(48,.513),(58,.047),
              (81,.118),(94,.347),(107,.241),(119,.117),(135,.013),(161,.011)])
    bend(s,pose("Head","y",(1,-21),(17,-8),(37,-29),(57,7),(71,19),
          (81,-7),(99,-23),(117,-5),(129,11),(151,2),(166,-11),(177,-39)),
          pose("Head","x",(1,17),(17,-8),(29,3),(41,14),(51,-9),
          (66,-21),(84,-19),(95,-16),(106,-29),(119,-27),(139,-18),(149,-38),(158,-24),(168,3),(179,31)))
    s["path"]=[[1,[.0,.0,.0]],[131,[.0,.0,.0]],[136,[.0,.232,-.011]],
            [143,[.0,.541,-.024]],[153,[.0,.551,-.017]],
            [165,[.0,.536,-.021]],[177,[.471,.546,-.031]]]
    ear=dict(mouth=True,off=(.169,-.202,-.027))
    guard=dict(bone="Head",off=(.165,-.157,.039))
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.594,.917,.011),pole_angle=-48,keys=[
        [1,ear,1.],[52,ear,1.],[57,[-.246,.382,1.443],1.],
        [63,[-.313,.261,1.311],1.],[67,[-.29,.196,1.366],.951],
        [75,[-.379,.032,1.298],.96],[91,[-.411,.103,.718],.611],
        [111,[-.276,.124,.661],.346],[127,[-.326,.193,.97],.697],
        [141,[-.241,.181,.987],.79],[147,[-.206,-.302,1.191],.741],
        [153,[-.206,-.821,1.09],.934],[161,[-.363,-1.344,1.066],.847],
        [168,[-.419,-1.719,1.203],.932],[180,[.0,-2.631,.994],.837]]),
        dict(bone="LeftForeArm",pole=(2.08,.041,-.12),pole_angle=-136,keys=[
        [1,[.201,.226,1.176],.937],[19,[.163,.226,1.181],.972],
        [31,[.151,.221,1.341],.993],[38,guard,.981],[51,guard,.993],
        [61,[.287,.282,1.416],.816],[69,[.374,.22,1.213],.389],
        [91,[.296,.227,.819],.413],[111,[.209,.013,.713],.72],
        [126,[.347,.221,.91],.477],[141,[.281,.118,.971],.91],
        [149,[.284,-.429,1.093],.919],[155,[.261,-.929,1.217],.989],
        [161,[.123,-1.438,1.229],1.],[164,[.084,-1.627,1.221],1.],
        [169,[.243,-1.891,1.138],.894],[179,[.773,-2.547,1.038],.647]])]
    directions(s,"A signalman hears a noise on a dead line. As the receiver swings on its cord he catches sight of us. A palm over the lens, then a tilted image from the foot of the signal post.",
        [(1,"distant crank rasp, wind high in signal lines"),(13,"short taps of a switch"),
         (31,"unintelligible crackle on the line"),(43,"a weak metallic chirp"),(52,"hiss"),
         (64,"handset released"),(75,"cord snaps taut, handset knocks wood"),(81,"a prolonged cry"),
         (104,"breath giving out"),(118,"quick breath"),(127,"a long quiet beat"),
         (144,"boot on board"),(153,"a rush towards us"),(162,"hand on the camera"),
         (172,"camera hits boards, spring skips"),(179,"receiver buffeting wood")],
        cuts=[69,98],dye="night",wear=1.171,grab=162,edge_flare=.573)


PIVOT=V((-.537,.273,1.194))


def receiver(root,black,brass):
    # Early field instrument. Mouth and ear terminate in separately
    # turned black cups on a heavy binding-post handle.
    prop(rod("Bridge",(.0,-.065,-.103),(.0,.062,.112),.0179,black),root)
    for tip,y in ((1,.031),(-1,-.104)):
        prop(rod("Ferrule",(.0,.061*tip,.104*tip),(.0,y,.102*tip),.0177,brass),root)
    direction=V((.0,.125,.21)).normalized()
    for i in range(-7,8):
        u=i*.0093
        p=direction*u
        prop(rod("Grip",p,p+direction*.004,.0197,black),root)
    for u in (-.086,.089):
        prop(rod("Ferrule",direction*u,direction*(u+.009),.0211,brass),root)
    for tip in (-1,1):
        cup=prop(pivot("Mouth" if tip<0 else "Ear",(.0,-.104 if tip<0 else .032,
            -.092 if tip<0 else .101)),root)
        cup.rotation_euler.y=radians(86. if tip>0 else 58.)
        cup.rotation_euler.z=radians(11. if tip>0 else -38.)
        profile=[(.0,.0,-.031),(.021,.021,-.03),(.041,.041,-.022),(.046,.046,-.012),
           (.047,.047,.013),(.042,.042,.017),(.047,.047,.023),
           (.048,.048,.028),(.042,.042,.029),(.029,.029,.019),(.0,.0,.019)]
        if tip<0:
            profile[6:]=[(.041,.041,.024),(.037,.037,.036),(.05,.05,.059),
                  (.052,.052,.064),(.049,.049,.067),(.031,.031,.034),(.0,.0,.021)]
        rings("Ebonite",profile,black,cup)
        for z in (.011,-.012):
            prop(L.cyl("Ring",.0476,.004,(.0,.0,z),brass,42),cup)
        for j in range(7):
            prop(L.cyl("Port",.003,.002,(.014*cos(j*tau/7),.014*sin(j*tau/7),.019),brass,12),cup)
    prop(rod("Flex",(.0,-.102,-.102),(.0,-.147,-.144),.0071,black),root)


def cordline(start,end,f,points):
    # One constant length of flex. The parabola through the ends is
    # solved against that length, easing straight as the line catches.
    mid=V((.0,.0,-.911))
    mid.x=.086*sin(f*.214)
    mid.y=-.213-.136*cos(f*.273)
    mid.normalize()
    def curve(t,bend):
        return start.lerp(end,t)+mid*(4*t*(1-t)*bend)
    lo=.0
    hi=.613
    for _ in range(10):
        d=(lo+hi)*.5
        arc=sum((curve(i/16.,d)-curve((i+1)/16.,d)).length for i in range(16))
        if arc>.862:
            hi=d
        else:
            lo=d
    for i,p in enumerate(points):
        p.co=(*curve(i/(len(points)-1),d),1.)
        p.keyframe_insert("co",frame=f)


def ring(a,n,brass,black):
    headset=pivot("Receiver",(.0,.0,.0))
    headset.rotation_mode="QUATERNION"
    receiver(headset,black,brass)
    flex=rope("Flex",[(.0,.0,.0) for i in range(32)],black,.0054)
    p=flex.data.splines[0].points
    palms=[]
    frames=T.mouth_points(a["bp"])
    track={}
    dw=V((.0,-.147,-.144))
    for f in range(1,n+1):
        if f<=64:
            pt,fw,up=frames[f-1]
            r=fw.cross(up)
            m=Matrix((-r,-fw,up)).transposed()
            q=m.to_quaternion()
            xyz=a["bp"]["RightHand"][f-1]+m@V((.044,-.094,.0))
            palms.append((f,.996,tuple(fw),tuple(up)))
            release=(xyz.copy(),q.copy())
        else:
            start,angle=release
            dt=f-64.
            rest=Euler((radians(136),radians(21),radians(43))).to_quaternion()
            fall=((f-64.)/30.)**2
            q=angle.slerp(rest,min(1.,dt/14.))
            if f<78:
                xyz=start+V((-.156*dt/14.,-.076*dt/14.,-.136*dt/30.-4.905*fall))
            else:
                u=dt-14.
                swing=.294*sin(u*.186+.19)*exp(-.0271*u)
                arc=.097*cos(.19*u+.481)+.116*sin(.144*u)
                # At rest the receiver hangs by the end of its cord.
                shaft=V((swing+.031,-.112+arc,-1.)).normalized()
                xyz=PIVOT+.856*shaft
                twist=Quaternion((0,0,1),.594*sin(u*.193)*exp(-.0137*u))
                q=twist@Quaternion((0,1,0),swing*1.3)@q
                xyz-=q@dw
        track[f]=xyz
        if f>1 and prev.dot(q)<0:
            q.negate()
        prev=q.copy()
        headset.rotation_quaternion=q
        headset.keyframe_insert("rotation_quaternion",frame=f)
        key(headset,f,xyz)
        cordline(PIVOT,xyz+q@dw,f,p)
    palms.extend([(72,.741,(-.41,-.761,.12),(.21,.16,.827)),
          (84,.231,(.087,-.681,-.612),(-.052,-.763,.651)),
          (102,.67,(.141,-.411,-.832),(-.14,-.879,.214)),
          (123,.438,(.066,-.941,-.339),(.32,-.31,.83)),
          (139,.21,(.067,-.61,-.67),(.17,-.317,.531)),
          (157,.69,(.117,-.411,-.89),(.83,.021,.227)),(180,.31,(.31,-.421,-.789),(.481,.061,.267))])
    palm(a,"Right",palms)
    palm(a,"Left",[(1,.846,(-.791,-.327,.217),(.16,-.11,.819)),
         (24,.924,(-.76,-.349,.136),(-.31,-.014,.931)),
         (37,.979,(-.421,.743,.513),(-.38,-.467,.739)),
         (53,.946,(-.349,.746,.584),(-.2,-.41,.81)),
         (66,.63,(.13,-.814,.23),(-.47,.027,.819)),
         (78,.336,(.073,-.817,.492),(-.619,.027,.71)),
         (119,.114,(-.213,-.119,-.91),(-.861,-.107,.39)),
         (143,.317,(.211,-.771,.187),(-.794,.0,.181)),
         (154,.932,(.0,-.84,.536),(-.913,.167,.217)),
         (160,.997,(.116,-.136,.97),(-.977,.07,.043)),
         (164,.994,(.097,-.231,.94),(-.943,.119,.071)),
         (169,.697,(-.336,-.519,.481),(-.341,.271,.519)),
         (180,.421,(-.17,-.817,.142),(-.621,.14,.371))])
    return track


def post(brass,black):
    wood=S.M_timber()
    dark=layered("Varnish",(.041,.016,.004),(.164,.079,.024),8,.013,.447)
    wire=L.mat("Field wire",(.031,.027,.019),rough=.393)
    ivory=L.mat("Enamel",(.571,.51,.381),rough=.217)
    for x in (-.859,-.681):
        box("Upright",(.097,.076,1.813),(x,.478,.879),wood,edge=.008)
    box("Shelf",(.491,.216,.059),(-.779,.314,1.127),wood,edge=.007)
    box("Field set",(.345,.187,.231),(-.734,.342,1.281),dark,edge=.007)
    box("Lid",(.353,.051,.211),(-.734,.451,1.517),dark,edge=.006)
    case=pivot("Switch",(-.733,.243,1.264))
    box("Plate",(.286,.016,.093),(.0,.0,.008),brass,case)
    for j in range(3):
        prop(L.cyl("Contact",.021,.016,(.081*j-.081,-.011,.009),black,24,(90,0,0)),case)
        prop(L.cyl("Contact",.014,.019,(.081*j-.081,-.013,.009),ivory,24,(90,0,0)),case)
    rod("Crank",(-.894,.249,1.184),(-.894,.174,1.184),.009,brass)
    rod("Lever",(-.894,.174,1.184),(-.816,.174,1.144),.009,brass)
    rod("Handle",(-.816,.174,1.144),(-.816,.103,1.144),.016,black)
    for x in (-.793,-.644):
        L.ball("Bell",.049,(x,.338,1.403),brass,3,(1.,1.,.676))
        rod("Stud",(x,.338,1.428),(x,.338,1.442),.008,black)
    box("Notice",(.294,.007,.139),(-.734,.423,1.519),ivory,edge=.002)
    tag=pivot("Line",(-.734,.419,1.521))
    typeon(tag,"SIGNALS",(.0,.0,.024),.051,black,True)
    typeon(tag,"LINE    9",(.0,.0,-.033),.026,black,True)
    rod("Cord eye",(-.571,.273,1.194),PIVOT,.011,brass)
    for side in (-1.,1.):
        rope("Winding",[(-.672+.014*side,.411,1.294),(-.613,.476,1.33),
             (-.767,.476,1.51),(-.857,.484,1.701),(-1.07,.537,1.834+side*.016)],wire,.0054)
        rope("Wire",[(-1.066+.006*side,.548+j*.109,1.834+side*.016-.143*sin(pi*j/36))
                for j in range(37)],wire,.0052)
    lantern=S.lantern("Battery lamp",(.761,.416,1.269),34,.23,37,.345)
    box("Peg",(.451,.061,.046),(.935,.416,1.728),wood,edge=.007)
    slit(.541,1.619,1.794,21)
    board_sign("Watch","sign_alley.png",(.743,1.622,1.283),(.342,.132),21)
    for i in range(7):
        smoke("Ground mist",(.496,.577,.697),(-.884,2.237,.487),
             (1.272,1.319,.746),.741,(1.77,.347,.443),-51+35*i,107,phase=i*.81)
    dust(146,(.011,-.497,.161),(.613,-.88,.117),23,72,.119,49,23)
    panel((-.817,.376,1.961),(-.071,.471,1.314),19,.441,(.591,.687,1.))
    panel((-.361,-.197,1.621),(-.067,.481,1.481),7,.571,(.894,.863,.844),True)
    panel((.725,.341,1.469),(-.066,.387,1.384),16,.621,(1.,.523,.18))
    panel((.476,1.611,2.119),(.03,.451,1.211),69,.868,(.593,.729,1.))
    panel((-.714,-.184,.573),(-.341,.131,.331),9,.719,(1.,.681,.372))
    panel((.816,-1.713,1.455),(.0,-1.103,1.369),22,.66,(.496,.671,.91),True)
    panel((-.348,-2.453,1.693),(-.041,-1.443,1.111),12,.682,(.846,.857,1.),False)


def seizure(a,n,scene,phone):
    scene.camera.data.clip_start=.005
    def onlooker(f):
        if f<69:
            eye=value([(1,(-.439,-.676,1.493)),(23,(-.408,-.667,1.536)),
                      (44,(-.451,-.491,1.527)),(68,(-.527,-.653,1.359))],f)
            aim=value([(1,(-.305,.401,1.419)),(22,(-.189,.433,1.484)),
                 (44,(-.18,.401,1.504)),(59,(-.094,.397,1.446)),(68,(-.176,.447,1.262))],f)
            at=focus((-.691,.313,1.4),a["bp"]["Head"][f-1],value([(1,.312),(12,.814),(16,.987)],f))
            return eye,aim,value([(1,34.),(33,42.),(64,38.)],f),-.89,at
        if f<98:
            eye=value([(69,(-.671,-.624,.844)),(82,(-.617,-.634,.331)),(97,(-.589,-.714,.617))],f)
            aim=value([(69,(-.418,.361,.992)),(78,(-.396,.214,.318)),
               (84,(-.433,.261,.354)),(97,(-.209,.164,.939))],f)
            at=focus(phone[f],a["bp"]["Head"][f-1],value([(69,.0),(84,.047),(96,.976)],f))
            return eye,aim,32,1.67+2.141*damp(f,76,14,7),at
        if f<165:
            eye=value([(98,(-.166,-1.353,.997)),(124,(-.146,-1.391,1.156)),
                (136,(-.144,-1.417,1.299)),(151,(.03,-1.431,1.356)),
                (159,(.095,-1.484,1.312))],f)
            aim=value([(98,(-.099,.112,1.034)),(119,(-.041,.127,1.067)),
                 (132,(.027,.261,1.391)),(142,(.067,-.287,1.419)),(159,(.011,-1.071,1.456))],f)
            hand=a["bp"]["LeftHand"][f-1]+V((.006,-.076,.077))
            at=focus(a["bp"]["Head"][f-1],hand,value([(98,.0),(153,.0),(160,.684),(164,.93)],f))
            k=value([(157,.0),(162,1.)],f)
            c=V(eye).lerp(hand,k)
            return c,aim,value([(98,47),(128,43),(148,39),(164,28)],f),-.897-4.39*damp(f,159,14,11),at
        eye=value([(164,(.097,-1.703,1.296)),(166,(-.067,-1.886,1.224)),
            (169,(-.344,-2.113,.84)),(172,(-.521,-2.417,.12)),
            (174,(-.567,-2.457,.198)),(177,(-.617,-2.491,.13))],f)
        aim=value([(164,(.021,-1.181,1.397)),(167,(-.473,-1.351,.783)),
           (171,(-.533,-.117,1.121)),(173,(-.244,.276,.383)),
           (176,(-.147,.14,.611)),(180,(-.21,.271,.562))],f)
        return eye,aim,28,value([(164,-1.),(167,-16.),(172,-76.),(174,-63.),(178,-73.)],f),aim
    operate(scene,n,onlooker,5.173,.794)

def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,False,False,brace=True,collar=.301)
    # With the receiver against his cheek the wool bunches downward
    # under his chin. It springs free as he wrenches the receiver away.
    short=next(ob for ob in scene.objects if ob.name.startswith("Turned down"))
    for f,ease in ((1,.696),(34,.696),(43,.761),(52,.687),(64,.329),(74,.301)):
        key(short,f,(.0,-.011*ease,-.012*ease),
            scale=(1.-.106*ease,1.-.147*ease,1.-.416*ease))
    brass=layered("Post",(.111,.063,.014),(.521,.337,.136),14,.014,.314,.721)
    black=layered("Ebony",(.003,.002,.002),(.047,.033,.014),7,.029,.217,.386)
    track=ring(a,n,brass,black)
    trench(s,n,487)
    post(brass,black)
    scene.view_settings.exposure=-.611
    seizure(a,n,scene,track)


ROLL={"sy_insanity":(prepare,direct)}

