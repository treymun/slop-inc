"""THE PLATFORM DISH • two angles on a single counter security system.
The train and the stamp on the fare both say 1998.
"""
from case8_visual import *
from random import Random
from math import exp

TOP=.874
DISH=V((.092,-.167,TOP))


def prepare(tid,s):
    who=dict(identity=1,cut="braid01",outfit="zipper",dye=6,tight_collar=True,
       expression="weak",beats=[[1,.29],[21,.12],[36,.21],[53,.47],[88,.75],[119,.47],[173,.46],[232,.52]],
       gaze=[[1,-.52,.13],[9,-.8,.39],[13,-.96,.51],[39,-.67,.18],[67,-.79,.15],[75,-.91,.25],
           [83,.13,-.37],[92,.22,-.55],[105,-.52,-.57],[130,-.13,-.81],[200,.03,-.72]],
       blink=[12,31,54,81,107,119,154,192,231],
       gripR=[[1,.31],[33,.47],[79,.28],[137,.21],[209,.39]],
       gripL=[[1,.881],[144,.881],[158,.881],[161,.31],[173,.15],[199,.16],[227,.23]])
    cues=[[1,"Platform ventilator and steel wheels approaching the window"],[8,"First headlight wipes the booth"],
          [27,"Wheel flange squeal"],[43,"Destination board settles on a date in 1998"],
          [59,"Coach lurch, metal lunch box rattles inside the string bag"],[68,"Door release, compressed air"],
          [84,"Lin turns back to the passenger"],[103,"Second click in the train door catch"],
          [118,"Switched to the counter overhead microphone"],[146,"Thumb creases the corner of the fare"],
          [158,"Ticket released"],[164,"Card edge ticks the steel dish"],[170,"Little second impact and paper settles"],
          [195,"Cupboard latch behind the glass"],[227,"Far door closes, ventilation resumes"]]
    set_up(s,stage,"home",who,"cctv","Shanghai South. Synchronized booth and fare-tray views. Line 0 pulls in at 05:41.",
        cues,camera="SH S  /  06",wear=.53,cuts=[118],packet=62,pickup=.79,date=s["case8"]["date"])
    s["vhs"].update(violence=.081)


def destination(g):
    # Orange LED matrix inside the rubber-gasket recess, no floating type.
    x0=-.653;z0=1.846
    mount(g,box("LED chassis",(1.445,.078,.277),(x0,-.033,z0),M.gasket,.037),
          box("Bakelite glass",(1.38,.018,.224),(x0,-.078,z0),M.black,.006))
    face=lamp("Phosphor",(.976,.221,.027),5.6)
    alphabet={
        "0":"111101101101111","1":"010110010010111","3":"111001111001111","4":"101101111001001",
        "8":"111101111101111","9":"111101111001111",".":"000000000000010"}
    verts=[];faces=[]
    for j,c in enumerate("14.03.1998"):
        for i,on in enumerate(alphabet[c]):
            if on=="0":continue
            x=x0+(j-4.5)*.129+(i%3-1)*.029
            z=z0+(2-i//3)*.0342
            ctr=len(verts)
            verts.extend((x+.0125*cos(TAU*k/7),-.0876,z+.0146*sin(TAU*k/7)) for k in range(7))
            faces.append(tuple(range(ctr,ctr+7)))
    mount(g,mesh("Passengers read 1998",verts,faces,face))


def metro(rng):
    global TRAIN,DOORS
    TRAIN=g=dress("Shanghai • Line 0")
    DOORS=[]
    celadon=noise_mat("Railcar celadon",(.089,.225,.179),(.277,.55,.413),7,.276,.46,(.68,1,7),.00038)
    milk=noise_mat("Old railway paint",(.349,.401,.364),(.64,.705,.612),9,.38,.36,(.9,1,3.7),.00039)
    trim=solid("Stainless moulding",(.486,.541,.573),.219,.83)
    dark=solid("Safety seals",(.009,.014,.019),.42,.18)
    slate=solid("Empty upholstery",(.013,.036,.065),.89)
    line=lamp("Pilot blue",(.053,.274,.424),1.83)
    # Direction of travel is screen left. Leave clear air through cab.
    mount(g,box("Roof",(11.,2.699,.331),(3.712,1.274,2.249),milk,.145),
          box("Waist",(11.,.128,1.146),(3.723,.037,.297),milk,.067),
          box("Green band",(11.,.017,.177),(3.721,-.033,.686),celadon,.008),
          box("Trim",(11.,.027,.028),(3.721,-.041,.514),trim,.008),
          box("Header",(11.,.153,.416),(3.717,.017,1.898),celadon,.047),
          box("Return wall",(10.34,.119,2.26),(3.96,2.604,1.103),M.deep,.034),
          box("Gantry",(10.71,2.599,.213),(3.716,1.197,.047),M.gasket,.03),
          box("Far glass",(10.32,.076,.633),(3.93,2.528,1.236),slate,.023))
    for x in (-1.694,-.011,1.692,3.342,5.,6.667,8.32):
        mount(g,box("Stanchion",(.182,.149,1.902),(x,.033,1.031),milk,.055))
        for xx in (-.128,.128):
            mount(g,box("Window rubber",(.063,.056,.902),(x+xx,-.001,1.301),dark,.023))
        if x>0.:
            mount(g,rod("Vertical rail",(x,1.12,.238),(x,1.12,2.146),.025,trim),
                box("Far pier",(.189,.18,.784),(x,2.492,1.248),milk,.024))
    for z in (.881,1.666):
        mount(g,box("Long seal",(10.92,.052,.053),(3.732,-.009,z),dark,.023))
    # Front apron and twin practicals.
    mount(g,box("Driver end",(.211,2.641,1.288),(-1.719,1.273,.285),celadon,.092),
          box("Cab slant",(.196,2.637,.944),(-1.578,1.27,1.324),slate,.079,(0,11,0)),
          box("Twin light",(.061,.05,.314),(-1.713,-.066,.408),M.tube,.017))
    for i in range(6):
        z=.331+i*.046
        mount(g,box("Punched grille",(.235,.02,.014),(-1.429,-.043,z),dark,.006))
    # Driver's seat is conspicuously empty. A single work light catches the console.
    mount(g,box("Unoccupied seat",(.132,.557,.614),(-.384,.669,1.046),slate,.064,(0,8,0)),
          box("Head rest",(.173,.342,.195),(-.31,.642,1.459),slate,.072),
          box("Wheel box",(.317,.717,.31),(-1.348,.491,.823),M.brushed,.082,(0,14,0)),
          rod("Controller",(-1.216,.343,.991),(-1.186,.349,1.204),.022,M.chrome),
          sphere("Grip",(-1.187,.349,1.219),(.059,.041,.027),M.black),
          rod("Grab bar",(-.18,.312,.374),(-.18,.312,2.041),.021,M.brushed),
          text("0",(-.442,-.045,.649),.381,M.cream))
    for j in range(8):
        m=M.amber if j==5 else line
        mount(g,box("Phone shelf",(.027,.02,.026),(-1.443+j*.036,.135,1.007),m,.004))
    for j in range(8):
        x=2.014+j*.49
        mount(g,box("Passenger backs",(.49,.093,.691),(x,2.125,.772),slate,.039),
            box("Cushion",(.49,.594,.144),(x,1.896,.493),slate,.031),
            rod("Suspension",(x,.639,2.081),(x,.639,1.682),.012,M.gasket),
            ring("Strap",(x,.639,1.628),.077,.014,milk))
    for d in (-1,1):
        leaf=dress("Pneumatic door",(.841+d*.355,-.06,0))
        DOORS.append(leaf)
        mount(g,leaf)
        mount(leaf,box("Rail",(.701,.084,.871),(0,0,.52),celadon,.027),
            box("Cap",(.701,.084,.267),(0,0,1.779),celadon,.024),
            box("Yellow decal",(.669,.022,.063),(0,-.049,1.724),M.ochre,.006))
        for x in (-.287,.287):
            mount(leaf,box("Tube",(.119,.097,1.883),(x,0,1.018),celadon,.033),
                  box("Pinch strip",(.024,.097,1.812),(x*1.19,-.006,1.018),M.black,.01))
    destination(g)
    mount(g,source("Service panel",(-1.313,.239,1.521),(-.38,.758,1.17),19.,(.29,.625,.688),.53,.29,False))


def station(rng):
    global PASS
    mint=noise_mat("Turquoise tile",(.042,.279,.238),(.127,.392,.368),17,.32,.17,(1.,1.,.38),.00034)
    terrazzo=noise_mat("Countertop",(.16,.176,.133),(.579,.536,.391),128,.459,.16,(1.,1.,1.),.000389)
    bay=lamp("Sky at 05:41",(.078,.224,.337),1.23)
    box("Apron",(16.,12.,.149),(0.,4.,-.087),M.deep,.022)
    box("City",(22.,.18,13.),(.0,9.,2.18),bay)
    for i in range(15):
        z=.77+rng.random()*2.79
        x=(i-7)*.81
        box("Opposite platform",(.716,.847,z),(x,6.143,z/2),M.powder,.029)
        for j in range(4):
            box("First shift",(.068,.089,.169),(x+(j-1.5)*.146,5.699,z-.48),M.amber if j%3 else M.pale)
    for x in (-4.78,-1.975,1.87,5.312):
        box("Tiled pier",(.382,.316,3.89),(x,1.468,1.922),mint,.021)
        box("Enamel band",(.397,.351,.081),(x,1.472,1.043),M.cream,.005)
    for y in (.61,1.566,4.898):
        box("Lantern",(5.922,.311,.132),(.01,y,2.644),M.tube,.03)
        box("Canopy beam",(9.13,.119,.312),(.009,y+.212,2.802),M.brushed,.014)
    box("Canopy",(13.,7.919,.22),(0.,1.245,3.017),M.brushed,.031)
    box("Ticket counter",(2.88,.768,.119),(.024,-.352,TOP-.0595),terrazzo,.027)
    box("Edge",(2.89,.038,.169),(.024,-.736,TOP-.071),M.brushed,.009)
    for x in (-.604,.649):
        box("Slot",(.083,.106,2.832),(x,-.421,1.437),mint,.019)
        box("Rib",(.028,.01,1.183),(x,-.478,1.468),M.brushed)
    # A double border in front of the workplace suggests a real cut-out in glass.
    for x in (-.494,.46):
        box("Inlay",(.012,.029,1.56),(x,-.425,1.726),M.gasket,.003)
        box("Stripe",(.005,.008,1.56),(x+.007,-.445,1.726),M.brass,.001)
    box("Overhead rail",(1.2,.102,.065),(0,-.419,1.817),M.brushed,.01)
    # Stamped lunch tin, including diagonal intersections and actual twine.
    PASS=p=dress("Passenger's lunch",(-.268,-.268,TOP),(0,0,-21))
    tin=noise_mat("Lunch tin",(.121,.19,.195),(.612,.683,.689),28,.263,.79,(.9,.9,16.),.00038)
    indigo=cloth("String bag",(.009,.018,.082),(.087,.174,.378))
    for j in range(2):
        mount(p,box("Steel tier",(.189,.141,.062),(0,0,.034+j*.066),tin,.024),
              box("Rim",(.192,.145,.011),(0,0,.06+j*.066),M.chrome,.005))
    mount(p,box("Lid",(.187,.139,.015),(0,0,.137),tin,.006),
          hose("Handle",M.brushed,.004,[(-.046,0,.143),(-.043,-.009,.169),(.043,-.009,.169),(.046,0,.143)]))
    for y in (-1.,1.):
        for x in (-.059,.059):
            mount(p,box("Latch",(.019,.011,.11),(x,.074*y,.086),M.brushed,.004),
               rod("Catch",(x-.013,.08*y,.097),(x+.013,.08*y,.097),.005,M.chrome))
    for j in range(10):
        x=(j-4.5)*.021
        pts=[(x,.076,.008),(x+.026,.066,.135),(x,.03,.155),
            (x-.018,-.077,.142),(x+.022,-.078,.008),(x,0,.002)]
        for d in (-1,1):
            mount(p,hose("String sack",indigo,.00159,[(d*a,b,c) for a,b,c in pts],False))
    for d in (-1.,1.):
        for j in range(2):
            mount(p,hose("Loose ends",indigo,.0021,[(-.08,.062*d,.146),(-.065,.059*d,.201+j*.005),
                (.014,.049*d,.211),(.042,.003,.163),(.095,.043*d,.038),(.123,.088*d,.006)]))
    # Brass fare punch, spring rod and opposing jaws in the booth.
    punch=dress("Left-hand setup",(.322,-.251,TOP),(0,0,11))
    mount(punch,box("Tray",(.132,.174,.017),(0,0,.009),M.gasket,.007),
          box("Shoe",(.128,.167,.013),(0,0,.022),M.brushed,.006),
          box("Jaw",(.103,.059,.063),(.002,.05,.049),M.brass,.013),
          rod("Hinge",(-.059,.039,.071),(.06,.039,.071),.011,M.chrome),
          box("Lever",(.086,.151,.014),(.0,-.016,.093),M.brass,.005,(-21,0,0)),
          box("Palm",(.097,.056,.022),(.0,-.074,.118),M.red,.009,(-21,0,0)))
    for x in (-.041,-.027,.026):
        mount(punch,rod("Punch",(x,-.059,.061),(x,-.059,.101),.005,M.brushed))


def fare():
    global TICKET
    g=TICKET=dress("Worked ticket")
    paper=noise_mat("Railway pink",(.392,.085,.061),(.913,.546,.338),93,.78,0.,(1,1,.83),.00017)
    ink=solid("Prussian blue",(.005,.029,.049),.75)
    pos=V((0,0,0))
    mount(g,box("Pasteboard",(.127,.065,.00086),pos,paper,.00031))
    for y in (-.029,.029):
        mount(g,box("Rule",(.121,.00073,.00014),(0,y,.00049),ink,.00005))
    for x in (-.059,.059):
        mount(g,box("Rule",(.00073,.058,.00014),(x,0,.00049),ink,.00005))
    for j in range(22):
        mount(g,box("Perforations",(.00076,.00095,.00016),(.034,-.026+.00246*j,.00054),ink,.00004))
    print_on(g,"SHANGHAI   /   0",-.014,.021,.00056,.0087,ink,0,"IBMPlexMono-SemiBold")
    print_on(g,"1998",-.013,.002,.00056,.037,ink)
    print_on(g,"SOUTH   •   14   MAR",-.013,-.021,.00056,.0089,ink)
    print_on(g,"05:41",.052,.0,.00056,.0112,ink,90)
    # The left hand punch puts a close pair up top, a single at the bottom.
    for y in (.019,.012,-.017):
        mount(g,rod("Punch",(-.052,y,.00046),(-.052,y,.00073),.0021,M.black,9))
    for r in (.0127,.0154):
        mount(g,ring("Inspector stamp",(.029,-.011,.00072),r,.00048,M.red,"XY"))
    print_on(g,"OK",.03,-.011,.00076,.013,M.red,-17)


def stage(options):
    rng=Random(1998)
    T.L.world((.135,.233,.315),.25)
    M.metalwork()
    station(rng)
    metro(rng)
    fare()
    steel=noise_mat("Brushed steel",(.213,.242,.276),(.792,.851,.946),13,.241,.798,(1.1,1.1,9.),.000119)
    lathe("Fare dish",DISH,[(.0,.004),(.059,.002),(.073,.001),(.09,.009),(.112,.042),
          (.121,.045),(.124,.05,M.chrome),(.121,.052),(.115,.05),(.111,.047),(.098,.029),
          (.086,.017),(.076,.012),(.069,.011),(.0,.011)],steel,96)
    for r in (.060,.064,.068):
        ring("Spun edge",DISH+V((0.,0.,.011)),r,.00037,M.chrome,"XY")
    source("Booth",(-.34,-.722,1.992),(.048,-.08,1.012),17.,(.96,.878,.692),.67,.323)
    source("South entrance",(.95,-.066,2.071),(.13,.102,1.29),46.,(.419,.811,.702),.562,.965)
    source("Signal glass",(-.742,-.132,1.29),(.128,.083,1.379),4.5,(.429,.666,.909),.55,.441,False)
    source("Hall",(-.874,1.439,2.31),(.04,.03,1.282),67.,(.353,.768,.971),1.031,.61)
    source("Window wash",(-.029,.677,2.411),(-.251,1.977,1.071),89.,(.853,.937,.681),3.471,.312,False)
    sweep=source("Passing lamp",(-.555,.888,1.079),(.057,.056,1.219),3.,(1.,.56,.214),.338,.173,False)
    animate(sweep.data,"energy",[(1,1.12),(8,23.),(19,3.3),(24,0.),(51,3.9),(61,3.2),(77,1.49)])
    return {}


def body(f):
    t=key(f,(1,-11),(18,-26),(42,-34),(71,-38),(86,-28),(106,-4),(147,-13),(195,-7),(236,-6))
    x=key(f,(1,.224),(27,.26),(65,.259),(100,.229),(121,.206),(156,.174),(201,.216))
    lean=key(f,(1,6),(26,4),(59,1),(91,9),(110,14),(143,11),(160,23),(195,17),(235,7))
    look=key(f,(1,-14),(8,-29),(23,-61),(50,-59),(74,-55),(82,-32),(97,-2),(114,-11),(148,-8),(191,-14))
    nod=key(f,(1,-7),(12,-11),(41,-4),(72,-5),(85,-2),(108,13),(131,17),(162,22),(211,10))
    y=key(f,(1,.224),(63,.256),(119,.196),(154,.207),(233,.245))
    return bodypose(x,y,.754+.0075*sin(f*.063),-16.,lean,t+16.,look,nod,3.*cos(f*.1),4.*cos(f*.044),(.236,.239))


def grip(f):
    wrist=path(f,(1,(.376,-.096,1.158)),(23,(.384,-.128,1.152)),(53,(.417,-.134,1.107)),
        (77,(.413,-.158,1.123)),(112,(.261,-.059,1.153)),(126,(.244,-.103,1.117)),
        (139,(.223,-.127,1.148)),(154,(.192,-.14,1.118)),(158,(.193,-.141,1.113)),
        (163,(.219,-.126,1.137)),(184,(.266,-.11,1.201)),(227,(.339,.089,1.039)))
    a=key(f,(1,-44),(50,-46),(77,-37),(117,-18),(134,-7),(151,-14),(159,-18),(188,-41),(230,-72))
    b=key(f,(1,25),(45,12),(77,21),(116,8),(133,18),(149,11),(158,4),(184,23),(230,29))
    c=key(f,(1,6),(42,21),(81,14),(119,8),(143,-4),(158,-11),(174,-23),(230,9))
    return wrist,rz(c)@ry(b)@rx(a)


def fingers(side,f,loc,rot):
    if side=="Left":
        p,r=grip(f)
        return dict(to=p,direction=r@V((0,0,-1)),normal=r@V((1,0,0)),
                    bend=91.,pole=V((.653,.573,-.27)),lift=(0.,-.041,.012))
    p=path(f,(1,(-.124,.064,.966)),(34,(-.115,.123,.964)),(71,(-.118,.112,.967)),
        (97,(-.169,.035,.951)),(132,(-.171,.039,.949)),(199,(-.17,.034,.947)),(227,(-.114,.027,.986)))
    return dict(to=p,direction=(-.061,-1.,-.15),normal=(-.27,.035,1.),
                pole=(-.511,.593,-.997),lift=(0,-.028,-.013),bend=88.)


def fly(f,a=None):
    if a is not None:
        from performance8 import triad
        p,r=frame(a,"LeftHand",min(158,f))
        rig=a["arm"].data.bones
        base=triad(rig["LeftHand"].head_local-rig["LeftForeArm"].head_local,V((0,-1,.13)))
        r=r@base@Matrix(((0,0,-1),(0,-1,0),(-1,0,0)))
    else:
        p,r=grip(min(158,f))
    p=p+r@V((-.108,.0,-.076))
    if f<=158:return p,r
    t=(f-158)/30.
    # Vertex nearest the dish catches on the lip, card slaps the bowl,
    # bounces once, fishtails and settles in the stamped lower recess.
    t0=(164-158)/30.
    if f<164:
        z=p.z-.019*t-4.905*t*t
        p=p.lerp(DISH+V((.004,.002,0)),t/t0)
        p.z=max(z,TOP+.019)
    else:
        p=DISH+V((key(f,(164,.004),(169,-.003),(172,.002),(177,-.002)),
                key(f,(164,.002),(168,.005),(176,-.002)),
                key(f,(164,.018),(166,.025),(170,.0118),(172,.014),(176,.01158))))
    swing=key(f,(158,-11),(164,-24),(170,-19),(179,-22))
    tip=key(f,(158,-18),(164,-6),(166,11),(170,-1),(172,1.2),(176,0))
    lift=key(f,(158,4),(161,13),(164,4),(166,-6),(170,0),(174,.7),(177,0))
    b=rz(swing)@ry(lift)@rx(tip)
    return p,r.to_quaternion().slerp(b.to_quaternion(),smooth(158,164,f)).to_matrix() if f<164 else b


def direct(tid,s,scene,actors,n):
    scene.view_settings.exposure=-.45
    move(actors["patient"],n,body,fingers,"Lin Qiao • one fare")
    for f in range(1,n+1):
        # Constant braking force followed by a brief forward rock in the bogie.
        t=max(0.,1.-f/57.)
        v=4.12*t*t+.031*exp(-max(f-54,0)*.122)*sin(max(f-54,0)*.378)
        pose(TRAIN,f,(v,2.047,.0026*sin(f*.917)+.0071*t*cos(f*.141)))
        for j,obj in enumerate(DOORS):
            pose(obj,f,(.841+(j*2-1)*(.355+.644*smooth(68,96,f)),.087*smooth(64,71,f)-.06,0))
        pose(TICKET,f,*fly(f,actors["patient"]))
        shake=.0028*exp(-max(0,f-57)*.17)*sin(max(0,f-57)*2.617)
        pose(PASS,f,(-.268,-.268,TOP+abs(shake)),rz(-21+shake*261))
    front=((-0.033,-.943,1.123),(.028,.079,1.237))
    tray=((.091,-.367,1.539),(.102,-.138,.96))
    op_camera(scene,n,[(1,*front),(117,*front),(118,*tray),(n,*tray)],
         [(1,31.),(117,31.),(118,47.),(240,47.)])


def postcast(tid,s,scene,actors,n):
    tuck(actors["patient"])

