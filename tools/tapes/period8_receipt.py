"""The first receipt. The inquiry bureau in February 1919.
A ledger comes back through the brass grille. The numberer starts again.
"""
from period8_tools import *
from period8_tumble import typeon
from period8_billet import desk,writing
from period8_bridgecoat import pea
from period8_traverse import S,dust
import period8_ward as W
from mathutils import Euler
from math import degrees
import random

H=1.061
P=V((-.087,.089,H+.034))
DOWN=.0317

def stamp(f):
    x,y,z=value([
        (1,(-.207,.119,-.034)),(79,(-.207,.119,-.034)),
        (83,(-.2,.117,-.031)),(88,(-.171,.099,.024)),
        (93,(-.079,.076,.091)),(98,(-.021,.017,.077)),
        (102,(.013,-.004,.107)),(107,(.0,.0,.073)),
        (110,(.0,.0,.017)),(111,(.0,.0,.0)),(119,(.0,.0,.0)),
        (123,(-.039,.014,.071)),(126,(-.061,.049,.083)),
        (133,(-.181,.088,.056)),(136,(-.199,.091,.017)),
        (139,(-.201,.11,-.034)),(142,(-.201,.11,-.034))],f)
    compression=value([(1,.0),(109,.0),(110,.013),(111,DOWN),(114,DOWN),
                       (116,.023),(117,.0),(118,.0047),(119,.0)],f)
    rot=value([(1,(.0,.0,-9.)),(79,(.0,.0,-9.)),(88,(6.,-11.,-16.)),
           (95,(3.,-7.,-14.)),(99,(-1.,7.,6.)),(105,(2.,3.,-5.)),
           (109,(.0,.0,-1.)),(119,(.0,.0,-1.)),(122,(2.,-7.,6.)),
           (128,(1.,-6.,7.)),(134,(-3.,2.,11.)),(139,(.0,.0,7.))],f)
    return P+V((x,y,z)),Euler(list(map(radians,rot))).to_matrix(),compression


def ledger(f):
    x,y,z=value([
        (1,(.139,-.211,.151)),(19,(.117,-.201,.151)),(32,(.083,-.19,.113)),
        (41,(.067,-.191,.044)),(45,(.057,-.211,.019)),(47,(.049,-.197,.0)),
        (51,(.047,-.194,.0)),(59,(.017,-.101,.0)),(68,(-.011,.031,.0)),
        (71,(-.017,.046,.0)),(77,(-.017,.046,.0))],f)
    r=value([(1,(9.,-6.,-6.)),(22,(11.,-4.,-11.)),(31,(13.,3.,-16.)),
            (41,(6.,4.,-12.)),(47,(.0,.0,-8.)),(58,(.0,.0,-3.)),
            (67,(.0,.0,2.)),(71,(.0,.0,1.))],f)
    return V((x,y,H+z)),Euler(list(map(radians,r))).to_matrix()


D=V((.107,-.971,-.094)).normalized()
TH=V((.589,-.031,.816)).normalized()
PALM=.091*D-.048*D.cross(TH).normalized()+V((-.011,.009,.0))
KNOB=V((.0,.0,.141))
MEET=V((.113,-.031,.034))
PIN=V((.119,.019,.034))
D0=(-.381,.773,-.31)
TH0=(-.871,-.371,.076)
D1=(-.577,-.693,-.246)
TH1=(-.746,.631,.141)


def operator(f):
    p,r,d=stamp(f)
    return p+r@(KNOB-PALM-V((.0,.0,d)))


def prepare(s):
    s.pop("ev_coat",None)
    s.pop("pose_add",None)
    s.pop("fx",None)
    W.clear(s,711,.156)
    s.update(char="gown",glb="soldier_lib0.glb",set="aidpost",inplace=1.,
             pos=[-.124,.574,.016],yaw=-9.,
             clips=[{"clip":"Mirror_Viewing","from":1,"to":194,"speed":.167}])
    actor(s,8,"dread",[(1,.139),(25,.397),(37,.217),(51,.413),(69,.257),
             (79,.218),(95,.383),(106,.117),(111,.219),(127,.311),(136,.169),(146,.046)],
          [(1,-.663,-.314),(19,-.141,-.49),(27,.637,.139),(41,.613,-.671),
            (69,.273,-.616),(77,-.431,-.28),(98,-.367,-.431),(118,-.311,-.687),
            (124,.326,-.167),(135,.281,.417),(149,.111,.291)],
          [22,39,68,81,111,123,147],hat=False,hair=False,tight_collar=False,
          gripR=[(1,.781),(53,.749),(71,.767),(87,.773),(97,.754),
               (108,.771),(113,.79),(119,.781),(137,.764),(144,.521),(149,.219)],
          gripL=[(1,.216),(27,.134),(49,.276),(61,.077),(72,.145),(81,.179),
               (93,.21),(111,.271),(126,.163),(141,.094)])
    bend(s,pose("Head","x",(1,14),(18,17),(27,-8),(35,-6),(43,17),(61,19),
          (83,14),(99,21),(107,13),(120,26),(133,-3),(138,7),(147,-1)),
         pose("Head","y",(1,-21),(16,-11),(31,17),(51,11),(64,17),
           (79,-11),(98,-3),(117,-11),(134,21),(147,27)),
         pose("Head","z",(1,7),(29,-11),(56,3),(97,7),(147,-9)),
         pose("Spine","x",(1,3),(17,7),(29,-1),(49,7),(67,11),(77,9),
           (91,9),(111,14),(123,7),(136,-1),(147,1)),
         pose("Spine01","y",(1,-6),(39,19),(74,9),(82,-3),(106,11),(137,13)),
         pose("Spine02","x",(1,3),(34,1),(56,4),(78,7),(101,3),(111,9),(138,-4)))
    brace=[[1,[.143,.263,1.237],1.],[21,[.137,.261,1.239],1.],
          [38,[.209,.249,1.269],1.],[49,[.227,.166,1.213],1.],
          [57,[.233,.117,1.189],1.],[63,[.223,.103,1.191],1.]]
    for f in range(67,134):
        p,r=ledger(f)
        brace.append([f,list(p+r@(PIN+V((.057,.109,.084+.005*exp(-((f-109.)/19.)**2))))),1.])
    brace+=[[141,[.173,.181,1.183],1.],[150,[.144,.217,1.207],1.]]
    stamp_hand=[[f,list(operator(f)),1.] for f in range(1,142)]
    stamp_hand+=[[146,[-.204,.317,1.274],1.],[150,[-.197,.334,1.281],1.]]
    s["reach"]=[dict(bone="RightForeArm",pole=(-1.614,.327,.691),pole_angle=-48.,keys=stamp_hand),
        dict(bone="LeftForeArm",pole=(1.041,.317,.827),pole_angle=-136.,keys=brace)]
    c=dict(char="soldier",glb="soldier_lib0.glb",pos=[.047,-.737,.021],yaw=191.,
           inplace=1.,clips=[{"clip":"Mirror_Viewing","from":37,"to":177,"speed":.223}])
    s["extras"]=[c]
    actor(c,13,"weak",[(1,.226),(23,.371),(38,.597),(47,.111),(61,.473),(88,.216),
            (107,.347),(111,.649),(122,.163),(139,.231)],
         [(1,.147,.0),(19,-.131,.09),(36,.114,-.617),(49,-.741,-.691),(68,-.493,-.671),
           (77,.237,.164),(97,.649,-.63),(114,.613,-.414),(131,.387,.111),(144,.113,.357)],
         [11,32,54,77,91,113,125,142],hat=True,cut="short04",tight_collar=False,
         gripL=[(1,.117),(24,.091),(31,.083),(41,.159),(48,.141),(64,.327),(89,.713),(143,.321)],
         gripR=[(1,.116),(31,.137),(49,.194),(61,.187),(71,.146),(79,.097),(106,.297),(144,.213)])
    bend(c,pose("Head","x",(1,-4),(26,3),(36,21),(54,23),(64,17),
          (75,-19),(81,-34),(86,-36),(93,-19),(97,-8),(117,-11),(136,-9),(148,-17)),
         pose("Head","y",(1,13),(31,11),(45,-7),(61,13),(79,-11),(86,-14),(93,17),(123,3),(141,-1)),
         pose("Spine","x",(1,1),(31,9),(57,17),(68,23),(84,11),(106,9),(141,1)),
         pose("Spine02","x",(1,-4),(45,3),(61,11),(78,6),(86,1),(137,-1)))
    out=[]
    under=[]
    for f in range(1,73):
        p,r=ledger(f)
        out.append([f,list(p+r@(MEET+V((.046,-.127,.108)))),1.])
        if f<=36:
            reach=value([(1,(-.277,-.023,-.059)),(28,(-.277,-.023,-.059)),
                          (32,(-.314,-.031,-.056)),(36,(-.416,-.029,.007))],f)
            under.append([f,list(p+r@V(reach)),1.])
    out.extend([[79,[.233,-.119,1.204],1.],[87,[.294,-.179,1.157],1.],
                 [93,[.281,-.224,1.165],1.],[116,[.289,-.217,1.17],1.],
                 [135,[.281,-.211,1.167],1.],[147,[.271,-.219,1.167],1.]])
    under.extend([[41,[-.337,-.326,1.143],1.],[49,[-.294,-.344,1.143],1.],[57,[-.236,-.313,1.161],1.],
                [74,[-.266,-.264,1.155],1.],[97,[-.259,-.261,1.155],1.],
                [131,[-.271,-.256,1.156],1.],[149,[-.263,-.259,1.157],1.]])
    c["reach"]=[dict(bone="RightForeArm",pole=(1.171,-.341,.417),pole_angle=-48.,keys=out),
           dict(bone="LeftForeArm",pole=(-1.171,-.593,.617),pole_angle=-136.,keys=under)]
    directions(s,"The first receipt. A porter sets a ledger on the inquiry desk. One name entered, one receipt struck. A small nod across the glass.",
       [(1,"daylight shift at a busy window, callers beyond the screen"),(6,"a short ring beyond glass"),
        (32,"the binding creaks"),(47,"ledger thumps down"),(59,"skids along polished oak to 71"),
        (81,"stamp lifts"),(94,"ratchet takes up"),(111,"numberer strikes"),
        (117,"return spring"),(128,"paper twitches"),(139,"the loose return wheel rattles")],
        cuts=[44,77,99,132],dye="sepia",wear=.871,edge_flare=.697)


def dress(a,c,n):
    p0=[]
    for f in range(1,142):
        p,r,d=stamp(f)
        p0.append((f,1.,tuple(r@D),tuple(r@TH)))
    p0.extend([(146,1.,(-.174,-.713,-.179),(.596,.13,.914)),
                 (150,1.,(-.297,-.786,-.164),(.349,.126,.936))])
    palm(a,"Right",p0)
    palm(a,"Left",[(1,1.,D1,TH1),(61,1.,D1,TH1),(150,1.,D1,TH1)])
    hands=[]
    leaf=[]
    for f in range(1,73):
        p,r=ledger(f)
        hands.append((f,1.,tuple(r@V(D0)),tuple(r@V(TH0))))
        if f<=36:
            leaf.append((f,1.,tuple(r@V((.97,.111,.019))),tuple(r@V((-.03,.917,.167)))))
    palm(c,"Right",hands+[
                 (81,1.,(-.411,.917,-.09),(-.413,.137,.647)),
                 (96,1.,(-.113,.947,-.287),(-.913,-.174,.311)),(150,1.,(-.127,.941,-.287),(-.817,-.169,.314))])
    palm(c,"Left",leaf+[(41,1.,(.76,.399,.073),(.447,.316,.837)),
                (48,1.,(.137,.917,.116),(.816,.241,.213)),
                (73,1.,(.211,.927,-.149),(.879,-.441,.217)),
                (150,1.,(.19,.917,-.167),(.843,-.311,.279))])
    W.sister(a,n,(.143,.167,.179))
    pea(c,(.113,.079,.047),True,True)


def numberer(n,steel,brass,dark,ink):
    # Each impression advances the scratched wheel a tenth of a turn.
    # A spring inside the bridge returns the carriage to its stops.
    walnut=layered("Boxwood",(.039,.014,.003),(.221,.087,.02),19,.007,.231,.03)
    root=pivot("Numberer",P)
    carriage=prop(pivot("Sliding block",(.0,.0,.0)),root)
    box("Upper bridge",(.113,.039,.011),(.0,.0,.077),brass,root)
    for sign in (-1.,1.):
        x=sign*.053
        box("Foot",(.009,.059,.004),(x,.0,.002),steel,root)
        box("Pad",(.091,.004,.003),(.0,.022*sign,.0015),dark,root)
        box("Upright",(.006,.041,.071),(x,.0,.041),steel,root)
        box("Slide slot",(.0067,.007,.044),(x,.0,.042),ink,root)
        box("Guide",(.007,.037,.063),(.045*sign,.0,.06),brass,carriage)
        for y in (-.014,.014):
            prop(L.cyl("Screw",.0037,.121,(.0,y,.073),brass,13,rot=(.0,90.,.0)),root)
    prop(rod("Return",(.0,.0,.066),(.0,.0,.167),.0061,steel),carriage)
    spring=prop(pivot("Spring",(.0,.0,.081)),root)
    prop(rope("Coil",[(.0087*cos(a),.0087*sin(a),.052*j/192.)
          for j,a in enumerate(tau*k/24 for k in range(193))],steel,.00129),spring)
    barrel=prop(pivot("Knurled handle",(.0,.0,.141)),carriage)
    rings("Press",[(.006,.006,-.011),(.013,.013,-.009),(.0147,.0147,.001),
           (.013,.013,.017),(.011,.011,.029),(.014,.014,.037),(.014,.014,.044),
           (.012,.012,.046),(.007,.007,.049),(.0,.0,.049)],walnut,barrel,28)
    prop(L.cyl("Ring",.0137,.0047,(.0,.0,.032),brass,22),barrel)
    wheel=prop(pivot("Six figures",(.0,.0,.044)),carriage)
    binder=layered("Typer",(.141,.11,.079),(.389,.281,.169),19,.007,.561,.23)
    prop(rod("Axle",(-.057,.0,.0),(.057,.0,.0),.0029,steel),wheel)
    for i in range(6):
        p=prop(pivot("Wheel",(-.03+i*.012,.0,.0)),wheel)
        prop(L.cyl("Drum",.0127,.0117,(.0,.0,.0),dark,10,rot=(.0,90.,.0)),p)
        for j in range(10):
            d=prop(pivot("Slug",(.0,.0,.0)),p)
            d.rotation_euler.x=j*tau/10.
            box("Digit",(.0071,.0027,.009),(.0,-.0127,.0),binder,d)
            box("Rubber",(.0061,.0013,.0071),(.0,-.014,.0),ink,d,edge=.0001)
        if i==5:
            for f in range(90,123):
                turn=value([(90,.0),(94,11.),(96,.0),(116,.0),(117,33.),(119,41.),(122,36.)],f)
                key(p,f,angles=(turn,.0,.0))
    box("Inkpad",(.074,.017,.029),(.0,.017,.043),ink,carriage)
    box("Plate",(.076,.019,.019),(.0,.023,.046),steel,carriage)
    for f in range(1,n+1):
        p,r,d=stamp(f)
        key(root,f,p,[degrees(v) for v in r.to_euler()])
        key(carriage,f,(.0,.0,-d))
        key(spring,f,scale=(1.,1.,1.-d/.051))


def book(n,brass,dark,ink):
    stock=layered("Laid paper",(.374,.289,.157),(.91,.831,.651),16,.011,.879)
    calf=layered("Leather",(.031,.011,.003),(.177,.043,.009),9,.017,.491)
    thread=W.duck()
    dummy=pivot("Duplicate ledger",ledger(1)[0])
    rng=random.Random(732)
    box("Boards",(.364,.266,.006),(.0,.0,.003),calf,dummy)
    box("Spine",(.009,.269,.034),(.0,.0,.017),calf,dummy)
    for sign in (-1.,1.):
        x=.09*sign
        for i in range(18):
            h=.00677+i*.00151
            box("Stock",(.17+rng.uniform(-.001,.001),.259+rng.uniform(-.003,.001),.00157),
                    (x,.0,h),stock,dummy,edge=.00011)
        for j in range(10):
            if sign<0 and 1<j<6:
                continue
            box("Rule",(.146,.00047,.00013),(x,.091-j*.019,.03339),dark,dummy,edge=.0)
        for j in (-1.,1.):
            box("Corner",(.029,.034,.0051),(.167*sign,j*.116,.0037),brass,dummy)
        for j in range(4):
            z=-.105+.07*j
            box("Tape",(.011,.013,.031),(.0,z,.018),thread,dummy)
    # Counterfoil faces the bearer. This bold overprint only appears
    # at the bottom of the numberer's stroke.
    crimson=L.mat("Red stamp",(.107,.012,.009),rough=.387)
    def print0(p,txt,x,y,size=.011,bold=False,dye=ink,z=.03371,rot=.0):
        label=typeon(p,txt,(x,y,z),size,dye,bold)
        label.rotation_euler=(.0,.0,rot)
        return label
    print0(dummy,"RESEARCH  BUREAU",-.088,.109,.0141,True)
    print0(dummy,"FILE   RECEIPT",-.091,.081,.0143,True)
    print0(dummy,"12    FEB    1919",-.091,-.017,.0141)
    print0(dummy,"R.   Coulter",-.091,-.051,.0161).data.shear=.29
    print0(dummy,"Office copy",.097,.109,.0131)
    print0(dummy,"FEBRUARY",.097,.081)
    for i,body in enumerate(("1    Pike     H.","2    Clarke  P.","3    Hill      D.","4    Bell      R.",
                "5    Stone   L.","6    Allan   A.","7    Clive   R.")):
        print0(dummy,body,.091,.061-.019*i,.0117).data.shear=.31
    slip=prop(pivot("Receipt",(-.069,.044,.0)),dummy)
    for sign in (-1.,1.):
        box("Roll mark",(.113,.00091,.00013),(.0,sign*.021,.03367),dark,slip)
        box("Roll mark",(.00091,.042,.00013),(.056*sign,.0,.03367),dark,slip)
    mark=print0(slip,"000001",.0,.0,.027,True,crimson,.03379,-.021)
    mark.data.space_character=1.096
    key(mark,110,scale=.0)
    key(mark,111,scale=(1.,1.,1.))
    corner=prop(pivot("Loose edge",(-.159,.093,.03397)),dummy)
    box("Corner",(.014,.036,.0003),(-.007,.017,.0),stock,corner)
    for f in range(1,n+1):
        p,r=ledger(f)
        key(dummy,f,p,[degrees(v) for v in r.to_euler()])
        key(corner,f,angles=(.0,6.*damp(f,47,9.,13.)+21.*damp(f,123,21.,23.),.0))



def gallery(n,steel,brass,dark,ink):
    oak=W.wood()
    cream=W.whitened()
    files=layered("Index",(.193,.11,.041),(.54,.39,.18),21,.019,.716)
    lime=layered("Scored walls",(.171,.123,.114),(.441,.341,.239),11,.017,.873)
    glass=layered("Frosted",(.23,.191,.141),(.49,.517,.47),17,.007,.301,.14)
    cloud=L.mat("Winter",(.413,.531,.691),emit=(.711,.794,.991),emit_strength=2.67)
    gold=L.mat("Leaf",(.69,.497,.119),rough=.46,metal=.337)
    linen=W.duck()
    W.floor(721,oak,dark,steel)
    box("Roof",(5.9,7.3,.14),(.0,.0,3.29),lime)
    box("Night counter",(2.91,.059,1.01),(.0,.0,.513),dark)
    for i in range(9):
        x=(i-4)*.321
        box("Apron",(.307,.084,.891),(x,.0,.516),oak)
        box("Apron",(.239,.091,.829),(x,.0,.516),dark)
    for sign in (-1.,1.):
        # Dark walnut pigeonholes behind each clerk, clear of the
        # cross-light from the street frontage.
        p=pivot("Public records",(.0,sign*2.883,.0),90.-90.*sign)
        box("Plaster",(6.11,.073,3.61),(.0,.241,1.561),lime,p)
        box("Chest",(4.61,.647,.821),(.0,-.071,.41),dark,p)
        for j in range(6):
            box("Ledge",(4.613,.539,.057),(.0,-.039,.883+j*.317),oak,p)
        for j in range(11):
            x=(j-5)*.457
            box("Divider",(.041,.397,1.614),(x,-.017,1.679),oak,p)
            if j==10:
                continue
            for k in range(5):
                origin=(x+.229,-.109,.921+k*.317)
                q=prop(pivot("Parcel",origin,(j*13+k*3)%9-5),p)
                h=.129+.044*sin(k*5.+j*12.)
                box("Quire",(.376,.331,h),(.0,.0,h*.5),files if (k+j)%3 else cream,q)
                box("Raffia",(.011,.336,h+.004),(.011,.0,h*.5),ink,q)
                box("Letter",(.077,.009,.051),(.074,-.167,h*.53),cream,q)
                box("Index",(.034,.01,.006),(.069,-.17,h*.53),ink,q)
        box("Entablature",(4.81,.373,.219),(.0,-.119,2.637),dark,p)
        typeon(p,"N A M E S    &    R E T U R N S",(.0,-.309,2.637),.101,gold)
        wp=pivot("Cross casements",(2.659*sign,.0,.0),-90.*sign)
        box("Storm",(5.93,.061,.783),(.0,.0,.391),lime,wp)
        box("Reveal",(6.21,.171,.127),(.0,.0,.781),dark,wp)
        box("Day",(6.21,.011,2.471),(.0,.34,2.031),cloud,wp)
        for i in range(16):
            x=(i-7.5)*.389
            box("Mullion",(.071 if i%4==0 else .039,.11,2.41),(x,.0,1.989),dark,wp)
            if i%4==0:
                box("Recess",(.126,.051,2.413),(x,-.066,1.991),oak,wp)
        for j in range(4):
            box("Sash",(6.21,.117,.046),(.0,.0,.791+j*.61),dark,wp)
        box("Lintel",(6.21,.227,.197),(.0,.0,3.14),oak,wp)
    # Waxed oak screen with two frosted panes and a central opening for
    # callers' papers. The curved brasswork interrupts the cross light.
    for sign in (-1.,1.):
        x=.914*sign
        box("Wire glass",(.787,.026,1.291),(x,-.021,1.719),glass)
        for j in range(14):
            h=j*.093
            box("Cast line",(.791,.034,.0037),(x,-.02,1.083+h),cream)
        for u in (.531,1.31):
            xx=sign*u
            box("Post",(.069,.081,1.347),(xx,-.021,1.731),dark)
            box("Chamfer",(.053,.091,1.303),(xx,-.019,1.724),oak)
            for z in (1.094,2.31):
                box("Foot",(.086,.103,.063),(xx,-.016,z),brass)
            prop(L.ball("Cap",.057,(xx,-.016,2.429),brass,3))
        board=pivot("Instruction",(x,-.044,1.614))
        box("Notice",(.57,.017,.247),(.0,.0,.0),ink,board)
        for h in (.103,-.103):
            box("Framing",(.53,.003,.003),(.0,-.009,h),gold,board)
        typeon(board,"INQUIRIES" if sign>0 else "RECEIPTS",(.0,-.011,.0),.089,gold,True)
        for j in range(4):
            x0=sign*(.337+.041*j)
            prop(rod("Flute",(x0,-.019,1.403),(x0,-.019,2.353),.0037,brass))
            prop(L.ball("Finial",.0071,(x0,-.019,1.403),brass,2))
        for j in (1.,-1.):
            prop(rope("Spiral",[(sign*(.411+.054*cos(t)),-.02,1.716+j*(.237+.119*sin(t)))
                         for t in (tau*k/57 for k in range(58))],brass,.0047))
        box("Stop",(.203,.043,.016),(.423*sign,-.019,1.409),brass)
    box("Head",(2.71,.097,.113),(.0,-.019,2.36),dark)
    box("Baffle",(1.016,.014,.313),(.0,-.019,2.144),glass)
    plate=pivot("Bureau",(.0,-.031,2.134))
    typeon(plate,"RESEARCH",(.0,.0,.031),.143,ink,True)
    typeon(plate,"W I N D O W   1",(.0,.0,-.076),.059,ink)
    # Clerk's spare apron, hung on the inner post.
    peg=(.563,.127,1.856)
    rod("Coat peg",(.527,.031,1.831),peg,.0091,brass)
    L.ball("Stop",.017,peg,brass,3)
    pin=pivot("Apron",peg,137.)
    for sign in (-1.,1.):
        prop(rope("Strap",[(sign*.011,.0,.0),(sign*.059,.016,-.109),
                 (sign*.086,.034,-.139)],linen,.0097),pin)
    skin("Linen",[[((.08+.07*t)*u,.013+.021*cos(21*u+t*4.)+.11*t*t,
               -.131-.563*t+.013*sin(5*u+t)) for u in (i*.037 for i in range(-27,28))]
               for t in (j/31. for j in range(32))],linen,pin)
    # Branch slips, a little brass bell and a bundle of old names.
    for i in range(7):
        q=pivot("Returns",(-.727-.019*i,.124,H+.021*i),-7+3*i)
        box("Case",(.311,.193,.021),(.0,.0,.011),files if i%3 else cream,q)
        for k in (-1.,1.):
            box("Tie",(.011,.199,.026),(.086*k,.0,.011),dark,q)
    for j in range(9):
        box("Papers",(.219,.143,.001),(.749,-.153,H+.00123*j),linen,rot=(.0,.0,j*.67))
    bell=pivot("Staff bell",(.636,-.181,H+.013))
    prop(L.cyl("Socket",.051,.021,(.0,.0,.011),dark,28),bell)
    rings("Bell",[(.049,.049,.026),(.051,.051,.033),(.049,.049,.043),(.041,.041,.059),
           (.031,.031,.064),(.011,.011,.069)],brass,bell)
    clapper=prop(pivot("Plunger",(.0,.0,.081)),bell)
    prop(rod("Stem",(.0,.0,-.024),(.0,.0,.0),.006,steel),clapper)
    prop(L.cyl("Button",.011,.004,(.0,.0,.0),brass,18),clapper)
    for f in (1,5,6,8,10,14):
        key(clapper,f,(.0,.0,.081-.006*damp(f,5,4.,3.)))
    S.mist((-2.31,2.37,-2.27,2.39,.139,3.174),.013,(.827,.753,.641))
    for f in (-39,1,51,93):
        dust(f,(.51,-.491,1.847),(-.269,.614,-.51),9,191+f,.213,91,37)



def light(a,c,n,scene):
    key_power(panel((2.39,-.841,2.637),(-.071,.741,1.219),237.,.816,(1.,.831,.617),True,1.761),
            [(1,269.),(43,249.),(77,211.),(111,239.),(127,271.),(141,304.)])
    panel((-2.119,.194,1.413),(.231,-.191,1.37),47.,1.236,(.716,.873,1.))
    panel((.731,1.613,2.613),(.017,.413,1.431),76.,.81,(.916,.797,.613))
    panel((-.131,-.841,1.414),(-.381,.239,1.361),13.,.747,(.914,.769,.534),False)
    panel((.319,1.186,1.334),(.21,-.537,1.39),21.,.791,(.89,.794,.713),False)
    panel((-.016,.137,1.96),(.03,.09,1.041),6.,.311,(.93,.967,1.))
    panel((-.71,-1.911,2.117),(.619,-.437,1.614),43.,.797,(.649,.843,1.))
    scene.view_settings.exposure=-.74
    def view(f):
        student=V(c["bp"]["Head"][f-1])+V((-.031,.121,.063))
        clerk=V(a["bp"]["Head"][f-1])+V((.037,-.131,.061))
        info=ledger(f)[0]+V((.0,.0,.041))
        wheel=stamp(f)[0]+V((.0,.0,.051))
        if f<44:
            eye=value([(1,(1.437,-1.603,1.493)),(16,(1.111,-1.343,1.561)),
                  (32,(.841,-1.189,1.614)),(43,(.627,-1.171,1.542))],f)
            aim=focus((.711,-.047,1.589),clerk,value([(1,.061),(16,.713),(31,.943),(43,1.)],f))
            sharp=focus((.914,-.059,1.611),clerk,value([(1,.03),(11,.191),(21,.961)],f))
            return eye,aim,39,-.716,sharp
        if f<77:
            eye=focus((.417,-.177,1.299),(.461,.069,1.297),(f-44)/33.)
            aim=info+V((.039,.024,.019))
            return eye,aim,36,.977+.517*damp(f,47,8.,7.),info+V((.096,.0,.017))
        if f<99:
            eye=focus((.306,.581,1.417),(.371,.453,1.383),(f-77)/22.)
            aim=focus(student,wheel,value([(77,.171),(86,.216),(97,.497)],f))
            return eye,aim,43.,-1.3,focus(student,wheel,value([(77,.0),(85,.151),(94,.91)],f))
        if f<132:
            eye=focus((-.139,-.331,1.293),(-.08,-.179,1.347),(f-99)/33.)
            d=value([(99,.84),(107,.71),(112,.411),(119,.31),(123,.11),(128,.0)],f)
            aim=focus(P,wheel,d)
            return eye,aim,59.,1.914+1.761*damp(f,111,11.,6.),aim
        eye=focus((.401,-.291,1.461),(.469,-.399,1.576),(f-132)/18.)
        return eye,focus(student,clerk,.876),43.,.316,clerk
    operate(scene,n,view,6.81,.317)


def direct(s,scene,actors,n):
    a,c=actors["patient"],actors["extra0"]
    W.wipe()
    dress(a,c,n)
    desk(.0,.0,H,2.9,.54)
    mats=(W.tin(),W.brass(),W.brown(),L.mat("Midnight",(.011,.009,.007),rough=.39))
    gallery(n,*mats)
    numberer(n,*mats)
    book(n,*mats[1:])
    light(a,c,n,scene)


ROLL={"ev_research":(prepare,direct)}

