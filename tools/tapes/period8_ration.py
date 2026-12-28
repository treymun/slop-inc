"""Three unexpected diners in a pool of lamplight. May, 1919."""
from period8_tools import *
from mathutils import Euler
import period8_brown as brown
import period8_tunic as kit
from period8_traverse import trench,slit,conduit,board_sign,S
from period8_tumble import typeon
import random


def prepare(s):
    s.pop("props")
    s.update(light_scale=.812,ambient_scale=.113,collar_bone="Spine")
    s["set_opts"].update(lantern=None,firestep=False,shells=0,seed=163,half=1.213,
              sky_light=27,sun=.413,iron=False,sign=None)
    actor(s,10,"weak",[(1,.167),(34,.277),(47,.539),(61,.32),(93,.14),(111,.383),
           (129,.17),(137,.642),(154,.317),(165,.479)],
        [(1,.157,-.618),(28,.316,-.597),(63,-.139,-.717),(101,-.613,-.693),
         (121,.183,-.49),(134,-.796,-.611),(143,.418,-.48),(164,-.219,-.741)],
        [14,61,109,127,143],hat=True,
        gripL=[(1,.131),(17,.23),(39,.122),(45,.211),(56,.423),
               (71,.25),(116,.289),(133,.483),(144,.841),(161,.217)],
        gripR=[(1,.386),(41,.213),(74,.371),(110,.22),(149,.593),(161,.343)],
        lids=[(1,.963),(46,.994),(64,.873),(93,.996),(117,.873),(126,.838),
              (133,.139),(151,.317),(156,.523),(164,.783)])
    bend(s,pose("Head","y",(1,9),(29,17),(53,-7),(71,-19),(121,17),(139,37),(149,24),(165,11)),
         pose("Head","x",(1,11),(21,8),(43,6),(68,11),(87,16),(119,7),(132,-18),(147,-3),(165,11)),
         pose("Spine02","x",(1,8),(36,7),(72,3),(124,6),(137,-1),(163,6)))
    s["reach"]=[dict(bone="LeftForeArm",keys=[
       [1,[.452,1.016,.576],1.],[29,[.456,1.012,.586],1.],
       [42,[.453,1.011,.588],1.],[51,[.449,.981,.633],.97],
       [58,[.437,.991,.573],1.],[94,[.448,1.011,.585],.986],
       [126,[.434,.992,.593],1.],[135,[.412,.929,.755],.95],
       [147,[.376,.961,.682],.911],[159,[.442,.999,.63],1.]]),
       dict(bone="RightForeArm",keys=[[1,[.443,1.438,.616],1.],
           [29,[.437,1.446,.609],1.],[48,[.439,1.45,.608],1.],
           [78,[.451,1.446,.608],1.],[124,[.447,1.449,.61],1.],
           [143,[.443,1.441,.653],.931],[165,[.445,1.44,.599],1.]])]
    directions(s,"One rat follows the edge of the seat towards a sleeping man's cuff. At floor level a bolder animal gets a piece of hard biscuit off a wrapper, while a third waits in the shadows.",
       [(1,"lamplight, evening wind through wires"),(9,"foot pads on rough timber"),
        (19,"coarse breath from a sleeping man"),(37,"a tentative sniff"),(47,"cloth brushes a cuff"),
        (57,"claw scrabble"),(67,"quick high squeak"),(76,"wire and glass on a swinging hook"),
        (88,"quiet snuffling"),(102,"a corner of paper lifts, small sharp crunch"),
        (109,"a biscuit dragged against paper"),(121,"crinkle, the wrapper comes free"),
        (130,"sole on a board"),(135,"the sentry snorts and wakes"),(142,"two rats run"),
        (157,"a last claw against wood")],
        cuts=[57,125],dye="amber",wear=.913,edge_flare=.517)


def lamp(n):
    brass=layered("Lantern brass",(.117,.064,.011),(.39,.264,.104),12,.037,.241,.79)
    tin=layered("Smoke",(.009,.007,.005),(.124,.072,.038),14,.039,.299,.721)
    glow=L.mat("Hurricane glass",(.789,.479,.118),rough=.218,emit=(1.,.516,.138),emit_strength=2.5)
    pivotpt=(-.284,.697,1.961)
    box("Lamp arm",(1.266,.073,.076),(-.609,.697,2.031),S.M_timber(),edge=.008)
    loop=rope("S hook",[(.0,.0,.086),(.014,.0,.043),(.0,.0,.016),(-.02,.0,-.003),
         (.0,.0,-.013),(.016,.0,-.007)],brass,.0047)
    loop.location=pivotpt
    light=pivot("Hurricane",pivotpt)
    prop(rod("Strand",(.0,.0,.0),(.0,.0,-.709),.0027,tin),light)
    body=prop(pivot("Chimney",(.0,.0,-.931)),light)
    for m,name,profile in [(tin,"Reservoir",[(0.,-.157),(.091,-.157),(.092,-.143),(.081,-.137),
           (.079,-.107),(.062,-.081),(.059,-.066),(.0,-.068)]),
         (glow,"Glass",[(.045,-.069),(.07,-.039),(.064,-.012),(.048,.079)]),
         (tin,"Cowl",[(.068,.077),(.081,.079),(.047,.104),(.042,.137),(.049,.14),(.0,.143)])]:
        ob=rings(name,[(r,r,z) for r,z in profile],m,body,36)
        ob.visible_shadow=False
    for i in (-1,1):
        prop(rope("Bail",[(.08*i,.0,-.134),(.104*i,.0,-.058),(.089*i,.0,.089),
            (.041*i,.0,.134)],tin,.0117),body)
        prop(rope("Handle",[(.091*i,.0,.042),(.084*i,.0,.177),
            (.051*i,.0,.206),(.0,.0,.224)],brass,.0054),body)
        for k in (-1,1):
            prop(rod("Wire cage",(.051*i,.052*k,-.077),(-.061*i,.058*k,.077),.0024,brass),body)
    flame=prop(L.light("Wick","POINT",(.0,-.067,-.027),(1.,.561,.211),68.,size=.076,shadow=True),body)
    for f in range(1,n+1,2):
        key(light,f,angles=(4.1*sin(.104*f+.31),14.71*cos(.114*f+1.34)+7.1*damp(f,66,56.,88.),21.+16.*sin(.062*f)))
    key_power(flame,[(f,51.+6.719*sin(f*1.53)+11.21*cos(f*.21)) for f in range(1,n+1,2)])


def bench():
    wood=S.M_timber()
    steel=L.mat("Hardware",(.086,.062,.043),rough=.471,metal=.741)
    for i in range(3):
        box("Firestep",(.169,3.11,.054),(.606+i*.173,.98,.441),wood,edge=.005)
    for y in (-.317,.201,1.674,2.336):
        box("Ledger",(.596,.104,.094),(.788,y,.38),wood,edge=.006)
        for x in (.604,1.006):
            box("Seat",(.083,.114,.392),(x,y,.167),wood,edge=.007)
            L.ball("Peg",.013,(x,y,.463),steel,2,(1.,1.,.51))
    for y in (1.12,1.382):
        box("Offcut",(.301,.249,.057),(.473,y,.018),wood,edge=.005)
    board_sign("Posting","sign_alley.png",(.961,2.64,1.318),(.491,.217),-38)
    slit(.676,2.548,1.511,7)
    slit(-.716,3.422,1.683,19)
    conduit(1.213,-.568,3.431,1,1.45)


def sack(x,y):
    coarse=layered("Hessian",(.1,.057,.012),(.417,.289,.159),51,.063,.954,.0,.17)
    lint=layered("Yarn",(.114,.078,.027),(.381,.227,.174),47,.016,.937)
    tar=L.mat("Tar",(.039,.021,.009),rough=.793)
    tag=layered("Label",(.369,.248,.141),(.732,.611,.418),7,.017,.81)
    sock=pivot("Torn sack",(x,y,.047),-21)
    def draw(p,t,j):
        dx=.011*cos(6*t+j*.211)+.0047*sin(17*t-j*.33)
        dz=.0094*sin(6*t-j*.517)+.0071*cos(2*t+j*.59)
        return (p[0]+dx*cos(t)-.017*sin(.74*j),p[1]+dx*sin(t),p[2]+dz)
    shape=[(.011,.011,.013),(.133,.089,.012),(.157,.118,.021),(.178,.138,.057),
          (.16,.118,.119),(.147,.103,.147),(.144,.107,.171),
          (.124,.104,.265),(.094,.077,.279),(.078,.051,.303),
          (.047,.037,.314),(.056,.048,.332),(.081,.051,.349)]
    ob=rings("Rations",shape,coarse,sock,77,draw)
    ob.modifiers.new("Lining","SOLIDIFY").thickness=.002
    for z in (.309,.316):
        prop(rope("Cord",[(.066*cos(t)-.01,.056*sin(t),z+.002*cos(7*t))
             for t in (tau*j/41 for j in range(44))],lint,.004),sock)
    for i in range(6):
        prop(rope("Fray",[(-.034,-.047,.315),(-.056,-.071,.291),
             (-.07+.006*i,-.093-.004*i,.291-.013*i)],lint,.00091),sock)
    ticket=prop(pivot("Ticket",(-.016,-.125,.163)),sock)
    ticket.rotation_euler=(radians(-11),radians(7),.0)
    box("Ticket",(.164,.003,.108),(.0,.0,.0),tag,ticket)
    typeon(ticket,"RATIONS",(.0,-.002,.021),.036,tar,True)
    typeon(ticket,"BISCUITS",(.0,-.002,-.016),.024,tar,True)
    typeon(ticket,"12 lb.",(.0,-.002,-.039),.019,tar)
    for side in (-1,1):
        prop(rod("Sewn",(side*.066,-.003,.043),(side*.071,-.004,.035),.002,lint),ticket)


def supper(n,muzzle,grip):
    jaw(grip,n)
    paper=layered("Brown paper",(.147,.091,.031),(.436,.287,.145),16,.017,.837)
    bread=layered("Hard bread",(.227,.117,.041),(.513,.317,.114),61,.03,.814)
    toast=L.mat("Browned",(.1,.042,.009),rough=.911)
    wrapper=pivot("Wrap",(.0,.0,.0))
    packet=skin("Fold",[[(-.086+.014*j,-.073+.018*i,.0025+
        (.017*abs((j-5.)/7.)**3+.00117)*(.96+sin(i*1.729+j*.43))+
        .0033*abs(i-3)*.5) for j in range(13)] for i in range(9)],paper,wrapper)
    packet.modifiers.new("Folds","SOLIDIFY").thickness=.00063
    biscuit=pivot("Biscuit",(.0,.0,.0))
    box("Biscuit",(.053,.037,.009),(.0,.0,.0),bread,biscuit,edge=.002)
    for i in range(3):
        for j in range(2):
            prop(L.ball("Dimple",.0013,(-.014+.014*i,-.007+.014*j,.00441),toast,1,(1.,1.,.417)),biscuit)
    take=104
    # The top tooth and the return of the lower jaw share a notch
    # on the near edge of the biscuit. Let it rock about that notch.
    def grip_point(f):
        pos,axis=grip[f]
        return pos+axis@(V((.0,-.061,-.024))*grip["scale"])
    start=V((-.005,.0157,.0))
    origin=grip_point(take)-Matrix.Rotation(radians(5.),3,"Z")@start
    origin.z=.062
    for f in range(take,n+1):
        d=f-take
        k=min(1.,d/6.)
        turn=value([(104,5.),(124,26.),(130,61.),(136,69.),(143,71.),
                 (152,95.),(161,103.)],f)
        tilt=(9*k+k*7*sin(d*.471),k*19*cos(d*.217),turn)
        pos=grip_point(f)-Euler(tuple(map(radians,tilt))).to_matrix()@start
        key(biscuit,f,origin.lerp(pos,min(1.,d/2.)),tilt)
        q=muzzle[min(f,120)]-muzzle[take]
        q.z=.0
        key(wrapper,f,origin+V((-.023,-.014,-.012))+q*(.681+.132*damp(f,120,8,6)),
            angles=(.89*sin(.417*d),1.871*damp(f,119,6.,9.),7.-min(18,d)*1.17))
    rng=random.Random(214)
    for i in range(57):
        p=origin+V((rng.uniform(-.167,.193),rng.uniform(-.124,.059),-.011))
        crumb=L.ball("Crumb",rng.uniform(.0012,.005),p,bread,1,(1.171,1.,.712))
        if i%3==0:
            at=rng.randrange(105,118)
            end=p+V((.064,.091,.0))
            for t in range(9):
                q=p.lerp(end,t*.125)
                q.z+=.029*sin(pi*t*.125)
                key(crumb,at+t,q,(t*47,t*74,t*119))


def direct(s,scene,actors,n):
    a=actors["patient"]
    kit.dress(a,"cap",False,watch=True,tilt=-6,brace=True,collar=.77)
    palm(a,"Left",[(1,1.,(-.92,-.261,-.216),(-.26,.932,.194)),
          (43,1.,(-.884,-.306,-.269),(-.281,.937,.179)),
          (56,.98,(-.841,-.41,-.129),(-.376,.912,.186)),
          (87,.99,(-.917,-.247,-.131),(-.317,.891,.246)),
          (126,1.,(-.943,-.217,-.191),(-.196,.916,.241)),
          (144,.816,(-.891,-.237,.024),(-.312,.481,.841)),(158,1.,(-.921,-.317,-.151),(-.269,.942,.179))])
    palm(a,"Right",[(1,1.,(-.91,.089,-.315),(-.181,-.971,.141)),(164,1.,(-.919,.093,-.349),(-.167,-.919,.196))])
    trench(s,n,163)
    bench()
    lamp(n)
    sack(.313,-.089)
    # Rat one crosses the bench to sniff grease on his sleeping cuff.
    first,one=brown.run([(1,(.651,-.132,.468,182.)),(14,(.65,.237,.468,176.)),
            (29,(.594,.762,.468,188.)),(34,(.563,.861,.468,201.)),
            (41,(.547,.892,.468,209.)),(49,(.543,.881,.468,222.)),
            (54,(.581,.872,.468,246.)),(59,(.606,.719,.468,336.)),
            (72,(.644,.204,.468,361.)),(86,(.663,-.437,.468,360.))],
        [(1,(6.,4.,31.)),(9,(-12.,-.3,14.)),(24,(13.,4.,-2.)),
         (36,(-21.,-2.,4.)),(42,(-26.,-13.,-6.)),(48,(-13.,11.,-8.)),(56,(6.,7.,57.))],
        1.08,n,63,True)
    # Number two tears at a corner, then scuttles past the sack.
    grip={}
    muzzle,eye=brown.run([(1,(-.319,2.017,.051,2.)),(51,(-.221,1.156,.051,16.)),
           (62,(-.16,.673,.051,6.)),(71,(-.132,.276,.051,11.)),
           (79,(-.109,.182,.051,18.)),(89,(-.097,.169,.051,34.)),
           (96,(-.084,.16,.051,41.)),(103,(-.082,.151,.051,38.)),
           (108,(-.082,.151,.051,35.)),(119,(-.153,.211,.051,29.)),
           (125,(-.151,.218,.051,57.)),(135,(-.094,.217,.051,83.)),
           (143,(.119,.196,.051,89.)),(149,(.298,.224,.051,112.)),
           (154,(.416,.327,.052,121.)),(165,(.832,.573,.044,111.))],
        [(1,(9.,5.,-11.)),(67,(4.,1.,11.)),(75,(16.,-6.,6.)),(81,(6.,-7.,8.)),
         (87,(-11.,4.,-17.)),(92,(4.,7.,8.)),(101,(12.,3.,-6.)),(105,(12.,4.,-7.)),
         (110,(7.,8.,-10.)),(114,(-3.,4.,-13.)),(119,(3.,1.,-14.)),(129,(-12.,3.,16.)),
         (141,(-2.,-6.,1.)),(149,(-1.,3.,4.)),(161,(-3.,0.,1.))],1.18,n,79,grip=grip)
    supper(n,muzzle,grip)
    # Number three hesitates behind the paper then makes a dash under
    # the step with eyes fixed on the departing biscuit.
    brown.run([(1,(.148,2.457,.051,-16.)),(67,(.119,1.792,.051,-19.)),
          (81,(-.007,1.331,.051,-6.)),(103,(-.116,.603,.051,-14.)),
          (120,(-.131,.541,.051,-12.)),(131,(-.223,.382,.051,-11.)),
          (137,(-.204,.364,.051,52.)),(144,(-.123,.361,.051,84.)),
          (151,(.118,.367,.051,98.)),(157,(.401,.429,.044,117.)),
          (164,(.571,.654,.023,141.))],
        [(1,(5.,3.,-5.)),(88,(14.,7.,-31.)),(116,(-11.,5.,25.)),(127,(9.,-11.,27.)),
         (133,(-14.,-7.,61.)),(139,(7.,14.,-11.)),(147,(13.,6.,9.)),(164,(3.,.0,13.))],
         .936,n,42,True)
    panel((.336,1.931,1.517),(.449,1.061,.681),44,.771,(.762,.819,.991))
    panel((-.361,.131,1.293),(.584,.886,.686),11,.711,(1.,.741,.431))
    panel((.331,.462,.582),(-.071,.213,.091),19,.431,(.748,.854,1.))
    panel((-.519,-.147,.271),(-.067,.193,.106),3.7,.445,(1.,.761,.494),False)
    scene.view_settings.exposure=-.496
    def watch(f):
        if f<57:
            p=value([(1,(-.281,-.261,1.013)),(22,(-.246,-.071,.869)),
                (42,(-.081,.052,.738)),(56,(-.053,.093,.679))],f)
            aim=value([(1,(.572,1.013,.831)),(13,(.536,.987,.757)),
                (32,(.532,.973,.632)),(49,(.516,.957,.554)),(56,(.509,.993,.514))],f)
            at=focus(a["bp"]["Head"][f-1],one[f],value([(1,.027),(15,.211),(26,.971),(39,1.)],f))
            return p,aim,53,-.681,at
        if f<125:
            p=value([(57,(-.482,-.231,.207)),(74,(-.459,-.198,.139)),
                (102,(-.381,-.141,.134)),(123,(-.394,-.09,.16))],f)
            aim=value([(57,(-.119,.399,.162)),(73,(-.073,.173,.106)),
                (95,(-.068,.122,.109)),(106,(-.048,.092,.087)),(123,(-.08,.151,.106))],f)
            return p,aim,54,-.369,focus(eye[f],muzzle[f],.391)
        p=value([(125,(-.656,-.363,.191)),(149,(-.543,-.28,.216)),(165,(-.416,-.137,.384))],f)
        aim=value([(125,(-.026,.229,.166)),(138,(.031,.311,.218)),
             (151,(.348,.567,.291)),(165,(.534,1.017,.601))],f)
        at=focus(eye[f],a["bp"]["Head"][f-1],value([(125,.0),(145,.116),(157,.914),(165,1.)],f))
        return p,aim,35,-1.141-1.911*damp(f,135,15,12),at
    operate(scene,n,watch,8.261,.57)


ROLL={"tx_rodent":(prepare,direct)}

def jaw(grip,n):
    """The edge goes under the two upper incisors. The jaw opens while
    sniffing and closes against the bottom face as he draws it back."""
    head=grip["root"]
    fur,felt,pale,rose,pink,wet=grip["tones"]
    enamel=layered("Ivory",(.321,.162,.031),(.796,.599,.236),33,.006,.394)
    chin=prop(pivot("Lower jaw",(.0,-.028,-.011)),head)
    sections=[(.003,-.001,.009,.007),(-.004,-.004,.012,.009),
        (-.013,-.007,.011,.008),(-.023,-.012,.009,.006),
        (-.031,-.017,.0067,.0043),(-.035,-.018,.0057,.0031),(-.036,-.018,.0011,.0014)]
    rows=[[(x*cos(t),y,z+r*sin(t)) for t in (j*tau/24 for j in range(24))]
              for y,z,x,r in sections]
    hair=skin("Mandible",rows,felt,chin,True)
    rim=skin("Lower lip",rows[-4:],rose,chin,True)
    for v in rim.data.vertices:
        v.co.x*=1.047
        v.co.z-=.0001
    for side in (-1,1):
        for upper in (True,False):
            if upper:
                tooth=[(-.056,-.013),(-.061,-.017),(-.062,-.0197),(-.061,-.0213)]
            else:
                tooth=[(-.028,-.018),(-.031,-.017),(-.033,-.016),(-.033,-.0157)]
            h=skin("Incisor",[[(side*.00141+x0*cos(t),y+.00132*sin(t),z)
                 for t in (j*tau/18 for j in range(18))]
                 for (y,z),x0 in zip(tooth,(.00141,.00139,.00126,.0011))],enamel,head if upper else chin,True)
    for f in range(1,n+1):
        k=value([(1,-16.),(92,-17.),(96,-6.),(100,4.),(102,-.9),
                 (103,-2.1),(104,1.),(106,-.4),(113,.4),(122,-.3),(131,.6),(152,.0)],f)
        key(chin,f,angles=(k,.0,.0))

