"""To any station. Brigade signals, April 1919.
Morse comes in on a recording sounder. The register prints two letters,
another one and the start of the next. No one cuts off the message.
"""
from period8_tools import *
from period8_billet import typeon,taper
from period8_traverse import S,dust
import period8_ward as W
import random

PRESS=((52,58),(60,62),(64,70),(72,74),(82,88),(90,96),(98,100),(102,108),
       (122,128),(130,132),(134,140),(142,144),(166,167))
X,Y,Z=.439,.697,.819
RATE=.00239


def travel(f):
    return RATE*max(.0,min(f-48.,125.)-max(f-169.,.0)**2/8.) if f<=173 else RATE*123.


def prepare(s):
    W.clear(s,921,.031)
    s.update(set="aidpost",pos=[.0,9.,-6.],show=[[0,0]])
    directions(s,"To any station. A field telephone rings in a deserted office. The sounder gets the first two letters out. There is no one left to take down the rest.",
       [(1,"a curtain lifts and falls at the open French window"),
        (6,"magneto telephone bell goes unanswered"),(29,"the casement bangs, one loose leaf turns"),
        (49,"drive catches"),(52,"first dash and the bell stops"),(60,"dot"),(64,"dash"),(72,"dot"),
        (82,"dash"),(90,"dash"),(98,"dot"),(102,"dash"),
        (122,"C again - dash"),(130,"dot"),(134,"dash"),(142,"dot"),
        (149,"gutter of the candle and a small stir of paper"),(166,"one last contact"),
        (173,"paper feed stops")],cuts=[27,54,111,151],dye="amber",wear=.871,edge_flare=1.11)


def ring(n):
    shell=layered("Oak box",(.049,.013,.006),(.349,.148,.041),7,.009,.411)
    brass=W.brass()
    rubber=layered("Bakelite",(.006,.006,.007),(.043,.041,.039),17,.007,.31)
    paper=W.duck()
    root=pivot("Unanswered",(-.673,.901,Z),21.)
    box("Case",(.346,.247,.199),(.0,.0,.099),shell,root,edge=.011)
    box("Lid",(.341,.026,.239),(.0,.139,.309),shell,root,(0.,.0,.0),edge=.009)
    for x in (-.117,.117):
        box("Hinge",(.059,.009,.054),(x,.151,.204),brass,root)
        rod0=prop(L.cyl("Pin",.004,.067,(x,.159,.201),brass,14,(.0,90.,.0)),root)
    card=prop(pivot("Number",(.0,.12,.319)),root)
    box("Plaque",(.274,.016,.164),(.0,.0,.0),brass,card,edge=.011)
    box("Card",(.261,.014,.149),(.0,-.009,.0),paper,card)
    typeon(card,"SIGNALS",(.0,-.017,.029),.047,rubber,True)
    typeon(card,"LINE No. 7",(.0,-.017,-.026),.026,rubber)
    for x in (-.059,.059):
        prop(L.ball("Gong",.051,(x,-.134,.099),brass,4,(1.,.629,1.)),root)
        prop(L.cyl("Pin",.006,.013,(x,-.166,.099),rubber,15,(90.,.0,.0)),root)
    striker=prop(pivot("Hammer",(.0,-.143,.031)),root)
    prop(rod("Arm",(.0,.0,.0),(.0,.0,.067),.0029,brass),striker)
    prop(L.ball("Hammer",.007,(.0,.0,.067),rubber,3),striker)
    crank=prop(pivot("Magneto",(.169,-.021,.117)),root)
    prop(rod("Axle",(.0,.0,.0),(.041,.0,.0),.009,brass),crank)
    prop(rod("Arm",(.041,.0,.0),(.041,-.063,-.049),.009,brass),crank)
    prop(rod("Grip",(.041,-.063,-.049),(.114,-.063,-.049),.011,rubber),crank)
    for x in (-.077,.077):
        for y in (-.041,.041):
            box("Rest",(.024,.011,.057),(x,y,.224),rubber,root,edge=.004)
        box("Bridge",(.026,.081,.024),(x,.0,.21),rubber,root)
    phone=prop(pivot("Handset",(.0,.0,.239)),root)
    prop(rod("Bar",(-.111,.0,.0),(.111,.0,.0),.019,rubber),phone)
    for i in range(-8,9):
        prop(L.cyl("Grip",.02,.004,(i*.007,.0,.0),rubber,27,(.0,90.,.0)),phone)
    for d in (-1.,1.):
        cup=prop(pivot("Bell",(d*.116,.0,.0)),phone)
        cup.rotation_euler.y=radians(7.*d)
        rings("Receiver",[(r,r,h) for h,r in ((-.031,.036),(-.029,.041),(-.024,.041),(-.017,.039),
             (-.016,.031),(.013,.033),(.019,.031),(.024,.017),(.026,.006),(.026,.0))],rubber,cup,43)
        prop(L.cyl("Ferrule",.021,.009,(d*.089,.0,.0),brass,39,(.0,90.,.0)),phone)
    prop(rope("Flex",[(-.143,.0,.0),(-.196,.0,-.017),(-.207,-.097,-.13),(-.201,-.161,-.207),
             (-.137,-.174,-.213),(-.107,-.143,-.179),(-.134,-.137,-.05)],rubber,.005),phone)
    rng=random.Random(793)
    for f in range(1,n+1):
        shake=1. if 6<=f<52 else damp(f,52,11,5)*.43
        key(striker,f,angles=(.0,shake*2.51*(-1)**f,.0))
        key(phone,f,(.00047*shake*sin(.91*f),.0,.239+shake*rng.uniform(.0,.0031)),
                  (shake*.379*sin(1.714*f),shake*.477*cos(f),.0))
        key(root,f,(-.673+shake*.0004*cos(f),.901,Z),(.0,.0,21.+shake*.163*sin(2.11*f)))


def sounder(n):
    ebony=layered("Beech",(.013,.008,.003),(.099,.031,.011),6,.009,.319)
    enamel=layered("Coil",(.073,.017,.004),(.349,.119,.041),19,.0017,.371,.64)
    brass=layered("Lacquer",(.147,.067,.009),(.911,.627,.267),9,.007,.29,.714)
    iron=layered("Bluing",(.019,.023,.036),(.117,.111,.097),7,.009,.214,.77)
    ink=W.rivet()
    paper=layered("Register tape",(.637,.541,.29),(.973,.917,.747),21,.007,.773)
    root=pivot("Recording sounder",(X,Y,Z))
    box("Base",(.391,.196,.023),(.029,.051,.012),ebony,root,edge=.006)
    box("Mount",(.377,.187,.007),(.029,.051,.027),brass,root,edge=.003)
    box("Plate",(.371,.179,.009),(.029,.051,.033),ebony,root,edge=.003)
    box("Runner",(.279,.049,.033),(-.043,.0,.043),brass,root)
    # Finger rests on a taut ribbon. Printed marks are fed to the
    # left, leaving the call in reading order on the table.
    top=.067
    under=[(-.64,.003),(-.47,.011),(-.271,.037),(-.207,.061),(-.191,.066),(-.161,top),
           (-.121,top),(.0,top),(.043,top),(.059,top),(.081,.103),(.086,.171)]
    for sign in (-1.,1.):
        for x in (-.073,.073):
            box("Runner guide",(.021,.004,.017),(x,.014*sign,.062),iron,root)
    draw=[(-.091,.058,.007),(-.041,.059,.007),(.061,.049,.017),(.103,.043,.031)]
    for j,(x,h,r) in enumerate(draw):
        prop(L.cyl("Platen",r,.069,(x,.0,h),iron if j!=3 else brass,31,(90.,.0,.0)),root)
        for y in (-.033,.033):
            prop(L.cyl("Bush",r*.63,.009,(x,y,h),brass,27,(90.,.0,.0)),root)
    for x in (-.061,.061):
        prop(L.cyl("Coil",.027,.071,(x,.091,.076),enamel,37),root)
        for i in range(14):
            prop(L.cyl("Wire",.0273,.0016,(x,.091,.047+.0046*i),enamel,29),root)
        for h in (.041,.113):
            prop(L.cyl("Keeper",.031,.007,(x,.091,h),iron,29),root)
        prop(L.cyl("Core",.011,.021,(x,.091,.117),brass,29),root)
    for x in (-.069,.069):
        box("Arm",(.017,.024,.117),(x,.129,.087),brass,root,edge=.003)
        prop(L.cyl("Bush",.011,.029,(x,.127,.137),iron,21,(.0,90.,.0)),root)
    axle=prop(pivot("Sounder",(.0,.127,.137)),root)
    prop(rod("Pivot",(-.09,.0,.0),(.09,.0,.0),.0067,brass),axle)
    box("Armature",(.156,.026,.014),(.0,-.036,.0),iron,axle,edge=.003)
    box("Lever",(.021,.164,.014),(.0,-.061,.0),brass,axle)
    prop(L.cyl("Feed screw",.005,.089,(.0,-.127,-.021),iron,19),axle)
    prop(L.cyl("Stop",.009,.009,(.0,-.127,.023),brass,27),axle)
    box("Ink shoe",(.006,.004,.011),(.0,-.127,-.064),ink,axle,edge=.001)
    for f in range(1,n+1):
        hit=any(start<=f<stop for start,stop in PRESS)
        key(axle,f,angles=(.0 if hit else -6.1,.0,.0))
    # Main paper reel with open spokes.
    for y in (-.019,.019):
        box("Stay",(.019,.009,.146),(.159,y,.106),brass,root)
    roll=prop(pivot("Clockwork",(.159,.0,.173)),root)
    prop(L.cyl("Roll",.074,.026,(.0,.0,.0),paper,71,(90.,.0,.0)),roll)
    for y in (-.017,.017):
        prop(rope("Rim",[(.077*sin(t),y,.077*cos(t)) for t in (i*tau/71 for i in range(72))],brass,.004),roll)
        for k in range(6):
            t=k*pi/3.
            prop(rod("Spoke",(.0,y,.0),(.077*sin(t),y,.077*cos(t)),.003,brass),roll)
    prop(L.cyl("Hub",.013,.071,(.0,.0,.0),brass,31,(90.,.0,.0)),roll)
    paper_tape=prop(pivot("Feed",(.0,.0,.0)),root)
    def position(x):
        if x<-.64:
            return -.64,.003
        return x,value(under,x)
    strip=skin("Blank",[[(x,q,h) for q in (-.011,.011)] for x,h in under],paper,paper_tape)
    strip.modifiers.new("Paper","SOLIDIFY").thickness=.00071
    for i,(start,end) in enumerate(PRESS):
        mark=box("Mark",(.01,.0043,.0006),(.0,.0,top),ink,root,edge=.00013)
        for f in (1,*range(start-1,n+1)):
            x0=travel(start)-travel(f)
            x1=travel(min(f,end))-travel(f)
            a,h0=position(x0)
            b,h1=position(x1)
            q=(a+b)*.5
            key(mark,f,(q,.0,(h0+h1)*.5+.000617),
                    (.0,-57.2958*(h1-h0)/max(.001,b-a),.0),(.0001 if f<=start else (b-a)*100.,1.,1.))
    for f in (1,*range(48,176)):
        key(roll,f,angles=(.0,-travel(f)*57.2958/.074,.0))
    for x in (-.137,.127):
        for y in (.074,.107):
            prop(L.cyl("Cable post",.009,.037,(x,y,.057),brass,18),root)
            prop(rope("Wiring",[(x,y,.067),(x-.017,y+.094,.077),
             (x-.034,y+.136,.061),(x,y+.331,.009),(x-.079,y+.503,.017)],ink,.003),root)


def paper(n):
    oak=W.wood()
    black=W.rivet()
    paper=W.duck()
    bronze=W.brass()
    seal=layered("Wax",(.137,.011,.003),(.543,.044,.019),7,.008,.341)
    pencil=layered("Lacquer",(.149,.049,.011),(.743,.237,.041),7,.017,.423)
    green=layered("Ink",(.017,.041,.034),(.091,.119,.091),21,.003,.731)
    rng=random.Random(51)
    # The recording desk has map glass with a beaded edge. The
    # phone sits on a folded return so it cannot walk off the table.
    box("Top",(2.311,.977,.093),(.0,.917,Z-.047),W.brown(),edge=.011)
    for x in (-1.093,1.093):
        for y in (.514,1.311):
            box("Leg",(.076,.076,Z-.093),(x,y,.5*(Z-.093)),oak,edge=.007)
            box("Boot",(.081,.081,.106),(x,y,.09),black,edge=.007)
    for y in (.443,1.39):
        box("Bead",(2.271,.014,.014),(.0,y,Z-.029),bronze)
        box("Drawer",(2.183,.051,.114),(.0,y+.016,Z-.154),oak)
    for x in (-.617,.0,.617):
        box("File",(.581,.019,.096),(x,.439,Z-.151),W.brown())
        prop(L.cyl("Handle",.021,.041,(x,.419,Z-.151),bronze,19,(90,0,0)))
    for i,(x,y,w,h,theta) in enumerate(((-.391,1.147,.414,.261,14.),(-.17,1.177,.297,.211,3.),
          (-.647,.883,.391,.341,-17.),(-.711,.761,.291,.213,-24.),(.716,1.171,.397,.299,3.),
          (.741,.801,.461,.317,7.),(.191,1.037,.491,.357,-11.),(.026,.719,.194,.374,13.),
          (.324,.549,.341,.163,-4.))):
        q=pivot("Return",(x,y,Z+.00061*i+.00041),theta)
        box("Writing paper",(w,h,.00069),(.0,.0,.0),paper,q,edge=.0)
        box("Rule",(w*.917,.0014,.00021),(.0,h*.311,.00046),black,q,edge=.0)
        label=prop(pivot("Telegram",(.0,.0,.0)),q)
        label.rotation_euler.x=-pi*.5
        typeon(label,("SIGNALS FORM","R E L A Y","ARMY FORM","IN DUPLICATE","SERVICE","BATTALION",
                      "BRIGADE OFFICE","RECEIVED","TO ALL STATIONS")[i],(.0,-.00067,h*.391),min(w*.079,.024),black,True)
        for j in range(7):
            y0=h*(.241-.103*j)
            box("Line",(w*.913,.0006,.00014),(.0,y0,.00046),green,q,edge=.0)
            if j>4-i%4:
                continue
            x0=-.411*w
            for _ in range(rng.randint(2,5)):
                pts=[]
                for _ in range(11):
                    x0+=rng.uniform(.001,.004)*w/.347
                    pts.append((x0,y0+rng.uniform(.0,.011),.00061))
                prop(rope("Script",pts,black,.00047),q)
                x0+=.017
    # One of the principal messages is still under the broken seal.
    for d in (-1.,1.):
        half=pivot("Parted seal",(-.137+d*.004,.731+.003*d,Z+.009),d*9.)
        shape=[]
        for r,h in ((.001,.0),(.03,.0),(.031,.003),(.029,.006),(.023,.007),(.019,.004),(.001,.004)):
            shape.append([(d*(r*cos(t)+.0017*cos(t*18.)),r*sin(t),h+.00043*sin(t*7.))
                          for t in (pi*(j/36.-.491) for j in range(37))])
        skin("Seal",shape,seal,half)
        for i in range(4):
            box("Stamp",(.009,.001,.001),(d*.009,(i-1.5)*.006,.004),seal,half,edge=.0)
    for x,y,angle,size in ((-.149,.639,19.,.123),(-.016,.591,-13.,.061)):
        p=pivot("Broken pencil",(x,y,Z+.013),angle)
        prop(L.cyl("Wood",.005,size,(.0,.0,.0),pencil,6,(.0,90.,.0)),p)
        prop(L.cyl("Lead",.0013,size+.009,(.0,.0,.0),black,9,(.0,90.,.0)),p)
    # A gust turns a signal form. Its leading edge hits the wall first.
    sheet=skin("Loose return",[[(.031*j,.026*i,.001+.002*sin(i+j*.34)) for j in range(10)] for i in range(8)],paper)
    for f,p,r in ((1,(-1.119,1.147,Z+.004),(.0,.0,-3.)),(22,(-1.103,1.16,Z+.006),(3.,-6.,-4.)),
                  (31,(-1.079,1.231,Z+.009),(17.,-39.,18.)),(37,(-1.036,1.347,Z+.079),(49.,-51.,39.)),
                  (44,(-.917,1.571,1.17),(79.,-13.,67.)),(57,(-.651,1.977,.916),(147.,31.,97.)),
                  (69,(-.391,2.167,.669),(191.,57.,34.)),(87,(.117,2.631,.217),(263.,-3.,-17.)),
                  (99,(.347,2.693,.017),(361.,.0,-39.))):
        key(sheet,f,p,r)
    for i in range(14):
        x,y=rng.uniform(-2.13,.871),rng.uniform(-.537,.317)
        box("Unclaimed",(.293,.216,.001),(x,y,.003+.00071*i),paper,rot=(.0,.0,rng.uniform(-51.,83.)),edge=.0)
    taper((-.267,.941,Z+.007),n,93,8.9,149)


def chamber(n):
    paper=W.duck()
    oak=W.brown()
    iron=W.rivet()
    wall=layered("Faded damask",(.147,.109,.067),(.419,.347,.249),21,.017,.933)
    green=layered("Map",(.09,.134,.091),(.371,.429,.337),13,.039,.941)
    old=layered("Old lead",(.19,.17,.127),(.711,.637,.463),7,.043,.817)
    red=layered("Sector line",(.179,.014,.006),(.394,.063,.007),31,.004,.837)
    for j in range(27):
        box("Floor",(6.17,.214,.031),(.0,-2.717+j*.217,-.016),oak,edge=.003)
    box("Back",(6.314,.131,4.39),(.0,3.161,2.14),wall)
    box("Left",(.139,6.419,4.39),(-3.051,.0,2.14),wall)
    box("Right",(.139,6.419,4.39),(3.051,.0,2.14),wall)
    for x in range(-11,12):
        box("Panel",(.263,.073,1.017),(x*.269,3.071,.491),oak)
        box("Bead",(.021,.093,.941),(x*.269,3.027,.477),W.wood())
        for k in range(6):
            c=x*.27
            z=1.143+.271*k
            rope("Dye",[(c+.079*sin(a),3.091,z+.134*cos(a)) for a in (tau*i/22 for i in range(23))],green,.0037)
    box("Rail",(6.31,.171,.067),(.0,3.017,1.037),W.wood())
    clock=pivot("Sector map",(.393,2.993,1.911),-1.3)
    box("Frame",(1.687,.097,1.177),(.0,.0,.0),oak,clock)
    box("Sheet",(1.609,.007,1.117),(.0,-.054,.0),paper,clock)
    for k in range(-7,8):
        box("Guide",(.001,.003,1.11),(.106*k,-.057,.0),green,clock,edge=.0)
    for j in range(-5,6):
        box("Guide",(1.609,.003,.001),(.0,-.057,.106*j),green,clock,edge=.0)
    for d in (-1.,1.):
        for v in range(7):
            pts=[(.117*d+.137*v*d+.093*sin(11*i*.01-v),
                  -.061-.001*v,.537-i*.0177) for i in range(62)]
            if v<5:
                prop(rope("Boundary",pts,green if v else red,.0021 if v else .009),clock)
        for z in (-.319,-.16,.071,.236,.39):
            x=d*(.113+.073*sin(7*z))
            prop(L.ball("Pin",.019,(x,-.081,z),red if d<0. else iron,2),clock)
    box("Legend",(.597,.013,.147),(.461,-.073,-.411),old,clock)
    typeon(clock,"SECTOR MAP",(.461,-.081,-.387),.064,iron,True)
    typeon(clock,"APRIL   1919",(.461,-.081,-.449),.031,iron)
    # Blown-in casement beside the signal table.
    sky=L.mat("Courtyard",(.457,.486,.557),emit=(.643,.796,1.),emit_strength=2.1)
    box("Day",(.043,1.449,2.697),(-2.931,.681,1.353),sky)
    for y in (-.07,.677,1.427):
        box("Frame",(.113,.063,2.717),(-2.863,y,1.36),old)
    for h in (.131,.911,1.733,2.696):
        box("Bar",(.114,1.547,.057),(-2.864,.679,h),old)
    casement=pivot("Open leaf",(-2.799,-.071,.0))
    for y in (.0,.681):
        box("Stile",(.071,.063,2.683),(.0,y,1.34),old,casement)
    for h in (.117,.921,1.741,2.676):
        box("Rail",(.071,.619,.061),(.0,.343,h),old,casement)
    for f,r in ((1,-21.),(9,-34.),(18,-31.),(25,-17.),(29,-.7),(32,-11.),(39,-17.),(46,-11.),(57,-14.)):
        key(casement,f,angles=(.0,.0,r))
    gauze=L.mat("Cotton",(.471,.437,.347),alpha=.769,rough=.831)
    def billow(f):
        return [[(-2.786+v*(.19+.07*sin(19.*u)+.137*sin(9.*v+f*.071)+.517*exp(-((f-27.-3.*v)/11.)**2)),
                 1.497-u*.516-v*.071*cos(f*.113),2.861-2.677*v+.049*v*sin(11*u)+.173*v*exp(-((f-24.)/13.)**2))
                 for u in (i/21. for i in range(22))] for v in (j/31. for j in range(32))]
    ob=skin("Cotton",billow(1),gauze)
    ob.shape_key_add(name="Slack")
    for f in range(1,n+4,4):
        k=ob.shape_key_add(name="Breeze",from_mix=False)
        k.data.foreach_set("co",[p for row in billow(f) for v in row for p in v])
        for d,u in ((-4,.0),(0,1.),(4,.0)):
            k.value=u
            k.keyframe_insert("value",frame=f+d)
    S.mist((-2.84,2.717,-1.217,3.,.0,3.17),.043,(.643,.571,.479))
    for i in range(4):
        dust(-21+i*43,(-1.914,.447,1.619),drift=(1.13,.067,-.217),count=31,salt=13+i,
             bright=.897,span=71,delay=27)


def expose(scene,n):
    panel((-2.571,.517,1.814),(.683,.911,.871),197.,1.47,(.653,.791,1.),True,2.613)
    panel((.167,1.494,1.511),(-.183,.714,.811),63.,.416,(1.,.597,.241),True)
    panel((.713,.137,1.519),(.341,.614,.843),19.,.937,(.571,.713,1.),False)
    panel((.167,1.721,2.561),(.313,3.017,1.551),71.,1.117,(1.,.617,.471),False)
    panel((-.571,.171,1.461),(-.631,.831,1.031),24.,.577,(.619,.741,1.),False)
    scene.view_settings.exposure=-.937
    def view(f):
        if f<27:
            u=(f-1.)/26.
            eye=focus((1.071,-1.867,1.477),(.347,-1.317,1.271),u)
            target=focus((-.317,.947,1.341),(-.459,.947,1.117),u)
            return eye,target,32.+9.*u,-.771+.673*u
        if f<54:
            u=(f-27.)/27.
            eye=focus((-.261,-.014,1.197),(-.046,.179,1.214),u)
            return eye,(-.657,.879,1.012),61.,-1.219+.93*u
        if f<111:
            u=(f-54.)/57.
            eye=focus((.214,.169,1.031),(.517,.296,1.141),u)
            aim=focus((.329,.746,.93),(.446,.714,.899),u)
            return eye,aim,63.+6.*u,-.731+.43*u
        if f<151:
            u=(f-111.)/40.
            eye=focus((.119,.343,1.187),(.321,.527,1.151),u)
            return eye,focus((.286,.693,.873),(.317,.697,.88),u),61.,-1.117+.847*u
        eye=focus((.394,.463,1.071),(.411,.551,1.033),(f-151.)/34.)
        return eye,(.427,.696,.889),61.,-.337
    operate(scene,n,view,8.7,.637)


def direct(s,scene,actors,n):
    W.wipe()
    ring(n)
    sounder(n)
    chamber(n)
    paper(n)
    expose(scene,n)


ROLL={"ev_collapse":(prepare,direct)}
