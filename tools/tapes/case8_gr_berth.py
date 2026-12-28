"""TWO BEARINGS • Nuuk night ferry, first call.
A deckhand tries to keep the skipper in frame. She shows them the card.
"""
from case8_visual import *
from math import sqrt,exp
from random import Random

TOP=.935


def prepare(tid,s):
    who=dict(identity=8,outfit="pullover",dye=6,cut="ponytail01",tight_collar=True,
        expression="dread",beats=[[1,.16],[21,.28],[46,.64],[62,.58],[97,.25],[132,.72],[175,.41],[222,.55],[246,.74]],
        blink=[14,36,74,95,131,169,201,234],
        gaze=[[1,-.3,-.49],[15,-.33,-.35],[20,-.76,.18],[36,-.64,.32],[45,-.32,.26],[54,-.34,-.78],
           [84,-.31,-.76],[129,.48,-.75],[184,.32,-.83],[225,-.27,-.63],[246,-.5,-.31]],
        gripR=[[1,.22],[11,.161],[24,.316],[49,.258],[90,.19],[149,.25],[220,.35]],
        gripL=[[1,.19],[71,.16],[119,.28],[155,.07],[170,.03],[202,.03],[222,.11],[241,.16]])
    cues=[[1,"Hull fenders, close diesel, water slosh under the bridge"],
        [10,"Squelch opens. Ane on the VHF, her own distress call"],[19,"Hand presses ear pad"],
        [40,"Brass launch key shifts against the chart box"],[51,"Breath caught close to the receiver"],
        [69,"Deckhand leans over the chart table, sleeve brushes the phone"],
        [84,"First bearing settled at 120, weak signal crackle"],[113,"Second burst on the same frequency"],
        [119,"Direction finder clicks off centre"],[135,"Needle hunts and locks on 150"],
        [169,"Ane traps the punched fare with two fingers"],[179,"Card drags over chart paper"],
        [204,"Card catches against raised brass lip"],[227,"Fender knocks twice, receiver shuts"]]
    set_up(s,stage,"home",who,"phone","Deckhand's phone. One transmission, two fixes. Ane draws the concession fare into the chart light.",
           cues,wear=.59,flare=42,handset=76,packet=115,pickup=.81,date=s["case8"]["date"])
    s["vhs"].update(violence=.102)


def bearing():
    global NEEDLE
    g=dress("Radio direction finder",(-.104,-.189,1.009),(25,0,0))
    m=noise_mat("Navigation grey",(.018,.037,.038),(.108,.136,.124),47,.412,.43)
    dial=lamp("Warm face",(.74,.41,.113),.69)
    edge=solid("Needle scarlet",(.48,.011,.004),.26,.2)
    mount(g,box("Steel case",(.273,.214,.064),(0,0,-.04),m,.009),
          box("Face seal",(.265,.206,.012),(0,0,-.007),M.gasket,.005),
          box("Casting",(.262,.202,.006),(0,0,-.002),m,.003))
    mount(g,lathe("Bearing bezel",(-.026,0,0),[(0,0),(.094,0),(.094,.004),(.091,.012,M.brushed),(.088,.013),(.086,.012,M.brass),
                (.084,.006,M.gasket),(.084,.003,M.brass),(.082,.003,dial),(0,.003,dial)],M.deep,100))
    for i in range(61):
        deg=45+3*i
        a=radians(1.62*(135-deg))
        wide=.00124 if i%5==0 else .00054
        dl=.011 if i%5==0 else .0051
        x=-sin(a);y=cos(a)
        mount(g,rod("Etching",(-.026+x*(.079-dl),y*(.079-dl),.0034),(-.026+x*.079,y*.079,.0034),wide*.5,M.black,7))
        if i%5==0 and deg not in (45,225):
            bold=deg in (120,150)
            print_on(g,str(deg),-.026+x*.056,y*.056,.0038,.0195 if bold else .011,M.black if bold else M.deep)
    for u in (-1,1):
        d=radians(24.3*u)
        mount(g,box("Index mark",(.011,.005,.0008),(-.026+sin(d)*.082,cos(d)*.082,.0038),edge,.0003,(0,0,-u*24.3)))
    print_on(g,"R D F",-.026,-.025,.004,.012)
    print_on(g,"VHF    /    16",-.026,-.038,.004,.009)
    print_on(g,"NUUK",-.026,-.059,.004,.009,M.red)
    pivot=dress("RDF spindle",(-.026,0,.006))
    mount(g,pivot)
    needle=mesh("Scarlet needle",[(-.003,-.019,0),(.003,-.019,0),(.001,.062,0),(0,.078,0),(-.001,.062,0)],[(0,1,2,3,4)],edge)
    mount(pivot,needle,box("Counterweight",(.008,.014,.001),(.0,-.016,.0003),M.black,.0005))
    mount(g,lathe("Pivot cap",(-.026,0,.007),[(0,0),(.009,0),(.009,.003),(.007,.005),(0,.006)],M.brass,26))
    NEEDLE=pivot
    # Old radio speaker and scalloped gain knob
    for j in range(8):
        mount(g,box("Recess",(.035,.00265,.0017),(.097,.029+j*.005,.0014),M.black,.00085))
    print_on(g,"16",.096,.001,.0025,.021,M.green)
    print_on(g,"RX",.088,-.016,.0025,.008,M.cream)
    mount(g,rod("TX",(.108,-.016,.002),(.108,-.016,.005),.0032,M.pilot))
    mount(g,lathe("Gain",(.094,-.049,.0012),[(0,0),(.019,0),(.019,.006,M.brushed),(.017,.006),(.016,.026),
        (.014,.028,M.brass),(0,.028,M.deep)],M.gasket,32),box("Cut mark",(.002,.011,.001),(.094,-.042,.0294),M.cream,.0003))
    for i in range(26):
        a=TAU*i/26
        mount(g,rod("Ridged rubber",(.094+.016*cos(a),-.049+.016*sin(a),.009),(.094+.016*cos(a),-.049+.016*sin(a),.026),.0011,M.gasket,7))
    for x in (-.12,.12):
        for y in (-.089,.089):
            mount(g,rod("Screw",(x,y,.0003),(x,y,.003),.0041,M.brushed),box("Slot",(.0057,.001,.0007),(x,y,.003),M.gasket,.0001,(0,0,x*176+y*499)))
    box("RDF plinth",(.252,.133,.039),(-.104,-.157,.951),M.deep,.009)
    hose("Power lead",M.black,.006,[(-.218,-.128,.976),(-.272,-.115,.958),(-.294,-.082,.954),(-.294,-.069,.935),(-.294,-.069,.883)])
    rod("Power coupler",(-.294,-.069,.934),(-.294,-.069,.945),.015,M.brushed)
    ring("Strain relief",(-.294,-.069,.945),.009,.003,M.gasket,"XY")


def ticket():
    global STUB
    STUB=g=dress("Pavia's ticket")
    ink=solid("Carbon blue",(.006,.027,.069),.72)
    vermilion=solid("Tooth enamel",(.583,.014,.006),.41)
    buff=noise_mat("Salt softened concession stock",(.52,.35,.16),(.89,.79,.45),64,.61,0.,(1,1.4,1),.000179)
    # Actual voids through the card. Eight shoulders round each punch hole,
    # red enamel on one tooth of both. The sea chart shows through.
    w=.073;h=.058
    x0=-.051;x1=x0-.009;x2=x0+.009
    def piece(a,b,c,d):
        mount(g,box("Fare stock",(b-a,d-c,.001),((a+b)/2,(d+c)/2,.0005),buff,.00008))
    piece(-w,x1,-h,h)
    piece(x2,w,-h,h)
    previous=-h
    for y in (-.019,.009):
        a,b=y-.008,y+.008
        piece(x1,x2,previous,a)
        previous=b
        mount(g,box("Paint trace",(.004,.015,.00026),(x1-.0014,y,.00118),vermilion,.00011),
              box("Paint bead",(.004,.002,.00044),(x1+.00015,a,.00114),vermilion,.00012))
    piece(x1,x2,previous,h)
    for y in (-.053,-.033,-.005,.024,.051):
        mount(g,box("Blue rule",(.136,.00076,.00016),(0,y,.00113),ink,.00007))
    print_on(g,"CHILD   /   RETURN",-.012,.037,.00136,.0157,ink)
    for y,t in [( .009,"NUUK"),(-.019,"REYKJAVÍK")]:
        print_on(g,t,-.036,y,.00135,.014,ink,0,"Barlow-Bold","LEFT")
        print_on(g,"00:01",.043,y,.00131,.013,M.red)
    print_on(g,"06   •   06   •   06",0,-.043,.00129,.01,ink,0,"IBMPlexMono-SemiBold")
    for i in range(10):
        mount(g,box("Serial",(.0008+i%2*.00046,.014,.00019),(.044+i*.0024,.037,.00122),ink,.00008))


def sea_chart(rng):
    chart=dress("Western approach",(.237,-.224,TOP+.0005),(0,0,-4))
    sea=noise_mat("Out of print",(.177,.352,.334),(.361,.561,.534),26,.69,.0,(1.5,2.,1),.00023)
    contour=solid("Clay bank",(.347,.307,.195),.77)
    mount(chart,box("Pilot's chart",(.599,.413,.002),(.0,0,0),sea,.0005))
    for j in range(15):
        mount(chart,box("Meridian",(.00036,.411,.00012),(-.28+j*.04,0,.0011),M.powder,.00003))
    for j in range(10):
        mount(chart,box("Parallel",(.598,.00045,.00012),(0,-.18+j*.04,.00115),M.powder,.00003))
    for j in range(8):
        loops=36
        x=rng.uniform(-.104,.136);y=rng.uniform(-.123,.145);r=rng.uniform(.019,.041)
        vals=[r*(1+.155*sin(i*10*pi/loops)+rng.random()*.29) for i in range(loops)]
        for k in range(3):
            pts=[(x+cos(i*TAU/loops)*d*(.85+.19*k),y+sin(i*TAU/loops)*d*(1.39+.16*k),.00128+j*.000056) for i,d in enumerate(vals)]
            if not k:mount(chart,mesh("Island",pts,[tuple(range(loops))],contour))
            mount(chart,hose("Depth",M.deep if not k else M.powder,.00022,pts+[pts[0]],False))
    for j in range(63):
        print_on(chart,str(rng.randint(1,91)),rng.uniform(-.214,.239),rng.uniform(-.185,.184),.00183,.0055,M.powder)
    for a in range(-15,18,4):
        mount(chart,rod("Pencil fix",(-.124,-.137,.00184),(.09,.10+a*.004,.00184),.00016,M.red,5))
    print_on(chart,"Allow for tide.",-.066,-.163,.00189,.011,M.deep,9,"SpecialElite-Regular")
    box("Paper stop",(.009,.27,.009),(.044,-.209,TOP+.006),M.brass,.003,(0,0,-5))


def deck(rng):
    mahogany=noise_mat("Varnished deck",(.039,.009,.004),(.246,.077,.024),9,.256,.046,(.38,11.7,9.),.00041)
    steel=noise_mat("Bridge paint",(.011,.026,.046),(.133,.192,.199),8,.27,.42,(1,1,3.),.00039)
    oil=solid("Oiled seal",(.013,.009,.007),.263,.16)
    box("Chart box",(2.4,.68,.124),(.02,-.296,TOP-.062),mahogany,.013)
    for y in (.029,-.63):
        box("Rounded lip",(2.4,.027,.041),(.02,y,TOP),mahogany,.012)
        box("Corner strip",(2.4,.013,.002),(.02,y,TOP+.02),M.brass,.00062)
    box("Lower cill",(10.,.173,.979),(0,1.258,.49),steel,.013)
    box("Window step",(10.,.316,.041),(0.,1.181,.993),mahogany,.009)
    box("Bulkhead",(10.,.179,.737),(0,1.308,2.483),steel,.014)
    for j in range(11):
        x=(j-5)*.91+.476
        for d,w in ((.039,M.gasket),(.023,steel)):
            box("Windshield post",(.109+d,.135,.1+1.12),(x,1.34+d*2.,1.564),w,.023,(-11,0,0))
        rod("Sash handle",(x,1.242,1.136),(x,1.309,1.472),.015,M.brass)
        for z in (1.102,1.352,1.601,1.847,2.039):
            y=1.367+(z-1.56)*.194
            rod("Bolt",(x,y-.032,z),(x,y-.046,z),.01,M.brushed)
    # Coils of sodium-lit gear hanging out of focus at the aft bulkhead.
    for j in range(9):
        ring("Aft spring",(-.635,1.077-.011*j,.904+j*.005),.185+j*.005,.009,M.ochre)
    rod("Reel hook",(-.635,1.207,1.101),(-.635,.916,1.101),.012,M.black)
    hose("Loose line",M.ochre,.01,[(-.74,.942,.737),(-.72,.886,.635),(-.52,.921,.26),(-.59,.856,0.)])
    g=dress("Key hook",(.468,.094,1.652))
    rod("Pillar",(.468,.13,.792),(.468,.13,2.394),.035,steel)
    rod("Brass hook",(.468,.13,1.652),(.468,.063,1.652),.0044,M.brass)
    mount(g,ring("Single launch key",(0,0,-.091),.017,.0034,M.brass),
        box("Bit",(.009,.006,.062),(0,0,-.137),M.brass,.002),
        box("Single launch",(.029,.005,.012),(.012,0,-.163),M.brass,.001))
    mount(g,*twist("Red wool",cloth("Scarlet worsted",(.32,.009,.005),(.841,.058,.027)),.0035,
        [(-.002,.0,.0),(-.009,0.,-.056),(.0,0.,-.079),(.008,0.,-.067),(.0,0.,.002),(-.002,.0,.0)],14))
    animate(g,"rotation_euler",[(f,(.066*sin(f*.103),.21*sin(f*.151),.153*cos(f*.173))) for f in range(1,247)])
    # A cold, luminous strip of fjord, a torn mountain ridge and the reflected port
    # lights on a different parallax plane behind the actual window.
    fjord(rng)
    # Individual pinned drops with broken highlights rather than a flat glass card
    drops=solid("Wet salt",(.049,.117,.162),.133,.37)
    for i in range(157):
        x=rng.uniform(-1.4,1.323);z=rng.uniform(1.069,2.146)
        y=1.32+(z-1.56)*.194
        r=.0009+rng.random()**2*.0053
        rod("Salt",(x,y,z),(x,y,z+r*rng.uniform(.7,3.4)),r,drops,7)
        if i%3==0:rod("Glint",(x,y-r,z),(x,y-r,z+r*.47),r*.56,M.pale,7)


def stage(options):
    global RX
    rng=Random(157)
    M.metalwork()
    T.L.world((.044,.086,.138),.14)
    deck(rng)
    sea_chart(rng)
    bearing()
    ticket()
    source("Ice",(-.535,.83,2.006),(.04,.13,1.389),66.,(.25,.514,1.),.71,1.06)
    source("Cabin light",(.788,-.283,1.765),(.075,.087,1.347),12.,(1.,.408,.121),.469,.31)
    source("Blue eventide",(-.879,-.438,1.497),(-.028,.058,1.277),6.9,(.25,.491,.76),.48,.88,False)
    source("Chart lamp",(.263,-.404,1.343),(.089,-.226,.935),4.6,(1.,.559,.239),.323,.17)
    beam=source("Rotating light",(-.357,1.09,1.689),(.078,.061,1.32),32.,(.53,.768,.91),.533,.17)
    animate(beam.data,"energy",[(1,0.),(27,.3),(39,34.),(43,76.),(56,2.),(61,0.),(195,0.),(212,84.),(232,0.)])
    RX=source("Transmission",(-.11,-.204,1.127),(.088,.058,1.376),1.4,(1.,.36,.116),.15,.102,False)
    return {}


def body(f):
    x=key(f,(1,.084),(19,.063),(42,.091),(75,.071),(129,.097),(166,.162),(205,.109),(246,.079))
    y=key(f,(1,.246),(37,.225),(84,.199),(154,.219),(189,.195),(246,.218))
    z=.762+.004*sin(f*.095)-.027*smooth(119,180,f)
    lean=key(f,(1,12),(21,8),(44,7),(68,17),(96,22),(142,13),(171,18),(206,23),(241,17))
    turn=key(f,(1,-6),(25,-9),(68,-11),(112,-7),(158,11),(202,-8),(246,-6))
    look=key(f,(1,-8),(17,-6),(26,-14),(38,-18),(53,-8),(68,-6),(126,-7),(152,7),(222,4),(246,-9))
    nod=key(f,(1,11),(12,13),(22,-9),(39,-13),(46,-9),(62,17),(108,25),(136,21),(179,18),(225,25),(246,3))
    roll=key(f,(1,-3),(21,-9),(44,-5),(81,3),(119,4),(138,-6),(168,-3),(221,6),(246,-7))
    return bodypose(x,y,z,-6.,lean,turn+6.,look,nod,roll,3.*sin(f*.074),(.084,.244))


def fare_pose(f):
    x=key(f,(1,.256),(172,.256),(184,.221),(199,.136),(204,.127),(209,.129),(215,.127))
    y=key(f,(1,-.139),(172,-.139),(185,-.178),(202,-.204),(209,-.201))
    yaw=key(f,(1,9.),(172,9.),(187,-4.),(200,-9.),(206,-6.),(212,-7.))
    return V((x,y,TOP+.00321)),rz(yaw)


def hands(side,f,loc,rot):
    if side=="Right":
        h,r=loc["Head"],rot["Head"]
        t=smooth(4,19,f)
        shell=key(f,(1,.005),(19,.014),(26,-.004),(37,.001),(46,.005),(56,.015))
        p=h+r@V((-.151-shell-.014*(1-t),-.115-.115*(1-t),-.041-.095*(1-t)))
        # Release the ear seal by dropping the elbow away to port. Keep
        # the fingertips following the forearm as the wrist clears the chart.
        lower=smooth(53,82,f)
        release=smooth(53,69,f)
        p=p.lerp(V((-.391,-.092,1.039)),lower)
        p+=V((-.031,.008,.028))*sin(pi*lower)
        follow=path(f,(53,(-.19,.421,1.)),(63,(-.481,-.266,.89)),
                    (69,(-.661,-.693,.391)),(75,(-.524,-.827,-.13)),(82,(-.418,-.891,-.278)))
        direction=(r@V((.052,.661,1.))).lerp(follow,smooth(53,64,f))
        normal=(r@V((-1.,-.127,.025))).lerp(V((-.348,.141,.914)),smooth(55,77,f))
        pole=V((-.649,-1.17,-2.211)).lerp(V((-2.456,.884,-1.133)),release)
        return dict(to=p,direction=direction,normal=normal,bend=88.-58.*smooth(53,61,f),pole=pole,lift=(0.,-.034,.006))
    p,r=fare_pose(f)
    dz=key(f,(1,.039),(31,.017),(43,.018),(51,.033),(67,.017),(89,.017),(120,.107),(152,.165),(164,.053),(169,.0),(208,.0),(217,.027),(240,.137))
    t=smooth(120,161,f)
    offset=V((.045+.119*(1-t),.153,.055+dz))
    return dict(to=p+r@offset,direction=r@V((.008,-1.,-.107+.097*(1-t))),normal=r@V((.156,0.,1.)),bend=85.,
                pole=V((.619,.512,-1.31)),lift=(0.,-.058,-.015))


def direct(tid,s,scene,actors,n):
    scene.view_settings.exposure=-.78
    a=actors["patient"]
    move(a,n,body,hands,"Ane • the return ticket")
    for f in range(1,n+1):
        # Restoring spring on a direction finder with a sticky bearing.
        p,r=fare_pose(f)
        pose(STUB,f,p,r)
        c=key(f,(1,16.),(10,23.),(16,28.),(19,21.),(28,24.3),(113,24.3),(116,25.),(122,-21.),(125,-33.),(130,-20.),(135,-25.7),(141,-24.3))
        angle=c+.237*sin(f*.642)+.328*sin(f*.233)
        NEEDLE.rotation_euler.z=radians(angle)
        NEEDLE.keyframe_insert("rotation_euler",frame=f)
        level=key(f,(1,.14),(9,.17),(13,.91),(32,.583),(47,.8),(57,.2),(112,.31),(118,1.1),(168,.67),(227,.12))
        RX.data.energy=level*(1+.23*sin(.96*f))
        RX.data.keyframe_insert("energy",frame=f)
    op_camera(scene,n,[(1,(-.448,-.717,1.481),(.037,.026,1.347)),
                        (29,(-.367,-.637,1.485),(.043,.025,1.354)),
                        (49,(-.312,-.623,1.45),(.033,.006,1.353)),
                        (70,(-.179,-.626,1.523),(-.026,-.131,1.145)),
                        (87,(-.14,-.469,1.349),(-.103,-.186,1.022)),
                        (112,(-.157,-.418,1.303),(-.116,-.186,1.012)),
                        (142,(-.108,-.402,1.293),(-.113,-.175,1.016)),
                        (168,(-.037,-.43,1.321),(.027,-.168,.992)),
                        (187,(.079,-.454,1.292),(.158,-.191,.969)),
                        (207,(.114,-.361,1.154),(.126,-.205,.949)),
                        (246,(.088,-.345,1.126),(.122,-.205,.947))],
            [(1,34.),(58,34.),(91,40.),(186,37.),(223,34.)],
            distance=[(1,.948),(38,.85),(59,.767),(85,.463),(105,.38),(142,.36),(175,.437),(205,.268),(246,.23)],
            stop=8.6,shake=[(1,.00124),(44,.00176),(67,.00313),(97,.0007),(170,.00136),(222,.00061)],
            roll=[(1,-2.1),(32,1.61),(70,-3.19),(136,.61),(172,-1.92),(209,1.1),(246,-.71)],swivel=.007)


def postcast(tid,s,scene,actors,n):
    # Hearing protectors carry a short boom mic. Ride the actual head rotation.
    a=actors["patient"]
    tuck(a)
    for f,stop in ((1,2.18),(50,2.42),(72,5.68),(86,8.81)):
        scene.camera.data.dof.aperture_fstop=stop
        scene.camera.data.keyframe_insert("dof.aperture_fstop",frame=f)
    band=dress("Ane • radio headset")
    for sign in (-1,1):
        x=.081*sign
        mount(band,sphere("Foam seal",(x,-.003,.079),(.019,.047,.057),M.gasket),
              sphere("Enclosure",(x*1.141,-.003,.078),(.014,.041,.051),M.deep),
              box("Safety stripe",(.005,.021,.076),(x*1.272,-.002,.084),M.ochre,.002))
    for y in (-.019,.016):
        mount(band,hose("Spring",M.gasket,.006,[(-.098,y,.096),(-.082,y,.17),(-.046,y,.205),(0.,y,.215),(.046,y,.205),(.082,y,.17),(.098,y,.096)]))
    mount(band,hose("Boom",M.black,.003,[(.087,-.015,.064),(.086,-.053,.043),(.068,-.114,.034),(.043,-.133,.031)]),
          sphere("Foam",(.034,-.133,.031),(.016,.008,.008),M.gasket))
    for f in range(1,n+1):
        p,r=frame(a,"Head",f)
        pose(band,f,p,r)


def fjord(rng):
    # A three-depth silhouette on a slow relative roll. Vary the glacial
    # snow line by slope and level; keep the opposite harbour lights soft.
    hull=dress("Riding swell")
    sky=lamp("High cloud",(.012,.028,.074),1.1)
    box("Sky",(84,.33,34),(0,19.,2.),sky,0)
    for j in range(15):
        t=(1-j/14)**1.7
        dusk=lamp("Polar horizon",(.012+.054*t,.028+.141*t,.074+.161*t),1.1)
        box("Night haze",(83,.17,.38),(0,18.,1.4+j*.373),dusk,0)
    for j in range(3):
        points=[];snow=[];faces=[]
        width=1300
        h=.0
        for i in range(width):
            x=-21.+i*.033
            z=1.25+(3-j)*(.398+.177*sin(.496*x+j*3.)+.167*cos(.95*x-j*2.)+.062*sin(x*2.69+j))
            sea=1.08
            h=h*.882+rng.uniform(-.062,.064)
            z=max(sea+.01,z+h)
            y=15.-j*3.91
            points.extend([(x,y,-2.1),(x,y,z)])
            floor=max(sea+.012,z-.336-.193*sin(x*2.35+j)-.221*cos(x*5.64)-.193*rng.random())
            snow.extend([(x,y-.012,min(z,floor)),(x,y-.01,z)])
            p=i*2
            if i:faces.append((p-2,p,p+1,p-1))
        fog=1-j*.41
        mount(hull,mesh("Ridge",points,faces,lamp("Gneiss",(.031*fog,.085*fog,.139*fog),.961)),
             mesh("Snow line",snow,faces,lamp("Frost",(.144*fog,.266*fog,.361*fog),.882)))
    slate=lamp("Sound",(.009,.021,.041),1.14)
    mount(hull,box("Shore",(43,6.41,.11),(0,4.831,1.004),slate,0))
    ripples=[];faces=[];glints=[];albedo=[]
    silver=[lamp("Brash",(.151*j,.279*j,.321*j),1.08) for j in (.19,.36,.65,1.0)]
    for i in range(6700):
        y=rng.uniform(1.81,7.38)
        x=rng.uniform(-4.,9.)*y/6.
        sz=.015+rng.random()**2*.208
        p=len(ripples);z=1.06+rng.uniform(.002,.011)
        ripples.extend(((x-sz,y,z),(x,y-.021,z+.004),(x+sz,y,z),(x+.19*sz,y+.053,z)))
        faces.append((p,p+1,p+2,p+3))
        albedo.append(rng.choices(range(4),(.66,.228,.08,.032))[0])
    waves=mesh("Broken water",ripples,faces,silver[0])
    mount(hull,waves)
    for mat in silver[1:]:waves.data.materials.append(mat)
    for f,k in zip(waves.data.polygons,albedo):f.material_index=k
    for i in range(107):
        x=rng.uniform(-3.7,10.)
        z=1.162+abs(sin(x*1.31))*.29+rng.random()*.052
        y=6.15+rng.random()*.137
        tone=rng.choice((M.amber,M.amber,M.pale,M.tube,M.ochre))
        depth=rng.uniform(.037,.167)
        mount(hull,box("Storehouse",(depth,.087,.141),(x,y,z),slate,.002),
            box("Quay lamp",(.023,.028,.016),(x,y-.059,z),tone,.003))
        if i%3:continue
        for j in range(rng.randint(2,5)):
            mount(hull,box("Wavering lamp",(.023,.085,.006),(x+rng.uniform(-.104,.076),y-.266-j*.198,1.074),tone,.002))
    animate(hull,"rotation_euler",[(f,(.006*sin(f*.044),.013*cos(f*.035),.011*sin(f*.037))) for f in range(1,247,4)])

