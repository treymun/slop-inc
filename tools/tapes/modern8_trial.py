"""Trial B. A continuous document comes through the printer. The result
rolls up the curved monitor, and his colleague reaches for his shoulder.
"""
from modern8_bed import *


def prepare(tid,s):
    slate(s,"vhs","Hearing the old printer catch, she looks up from the file. The column for Trial B climbs to 79 on the screen and she pats his shoulder.",
        [(1,"computer fan, printer carriage chatters left"),(17,"paper advances in two steps"),
         (26,"print head chatters back"),(38,"bell inside the drive"),
         (47,"carriage returns and stops"),(62,"three keys tapped"),(72,"a thin fan bridge"),
         (96,"a held breath behind the camera"),(139,"relay by the monitor"),
         (150,"short PC beep"),(161,"his relieved sigh"),(169,"chair rocks back"),
         (174,"soft pat against shoulder"),(184,"second reassuring pat"),(193,"quiet laugh through a breath"),
         (206,"printer starts again and chair wheel shifts")])
    s.update(fx={},props={},light_scale=.473,ambient_scale=.093)
    s["scan8"].update(pickup=.871,wear=.847,grab=161)
    s["set_opts"].update(sun_e=2.34,win_e=34.,view_emit=.247)
    b=s["extras"][0]
    for actor in (s,b):
        for k in ("reach","coat","trousers"):actor.pop(k,None)
    act(s,3,"weak",[(1,.297),(17,.167),(43,.351),(61,.43),(81,.32),(125,.623),
         (142,.417),(150,.721),(156,.829),(167,.416),(179,.181),(196,.157),(209,.149)],
        [(1,.419,-.461),(14,.494,-.314),(21,.473,-.331),(33,-.108,-.617),(53,.164,.06),
         (75,.014,.143),(117,.366,.166),(142,.427,.211),(153,.507,.426),
         (169,-.016,.479),(179,.027,.011),(193,-.271,.091),(207,-.25,.413)],
        cut="short04",lived=True,tuck=True,dart=True,shirt="terminal",wear=.879,tie=False,
        gripR=[(1,.231),(34,.337),(58,.318),(68,.117),(113,.133),(155,.143),(169,.261),(196,.539)],
        gripL=[(1,.16),(71,.271),(163,.348),(173,.179),(185,.116),(209,.397)],
        blink=[15,28,49,63,87,94,122,139,147,163,169,171,179,191,206])
    b.update(pos=(-1.173,.604,.0),yaw=-11)
    act(b,2,"calm",[(1,.082),(31,.161),(72,.081),(119,.171),(141,.312),(151,.597),
        (158,.459),(167,.182),(176,.233),(183,.093),(193,.27),(206,.117)],
        [(1,.234,-.741),(18,.169,-.451),(32,-.237,-.11),(67,-.121,-.054),
         (131,-.29,.026),(153,-.414,.018),(162,.38,-.473),(175,.519,-.391),(184,.342,-.338),
         (199,-.496,.083),(209,-.336,.031)],
        blink=[22,34,69,71,98,136,154,162,181,191,207],cut="ponytail01",outfit="cardigan",dye=6,
        gripL=[(1,.451),(55,.493),(146,.391),(165,.139),(177,.154),(186,.127),(206,.236)],
        gripR=[(1,.643),(39,.717),(122,.619),(168,.564),(193,.627)])
    pose(b,"Head","y",[(1,-17),(31,-12),(95,-7),(135,-15),(154,-11),(169,21),(177,26),(188,28),(206,36)])
    pose(b,"Head","x",[(1,3),(131,-2),(159,6),(171,17),(184,11),(197,13),(210,7)])
    pose(b,"Spine","x",[(1,6),(29,1),(133,0),(151,1),(166,12),(183,17),(199,16),(210,12)])
    mark(s,[(1,(-1.096,-.918,.936),(-1.939,-.383,.947)),
         (15,(-.948,-1.066,1.014),(-1.979,-.324,.933)),
         (27,(-.721,-1.194,1.158),(-1.843,-.284,.963)),
         (41,(-.482,-1.187,1.337),(-1.503,.273,1.141)),
         (56,(-.442,-1.079,1.51),(-1.481,.281,1.129)),
         (72,(-.618,-.898,1.487),(-1.741,.26,1.076)),
         (91,(-.894,-.761,1.361),(-1.831,.254,1.024)),
         (109,(-1.093,-.536,1.28),(-1.847,.287,1.042)),
         (123,(-1.198,-.386,1.238),(-1.867,.311,1.052)),
         (136,(-1.276,-.226,1.197),(-1.842,.302,1.033)),
         (153,(-1.33,-.141,1.176),(-1.854,.297,1.039)),
         (160,(-1.369,-.197,1.163),(-1.723,.264,1.071)),
         (167,(-1.537,-.226,1.349),(-1.323,.326,1.204)),
         (174,(-1.831,-.153,1.423),(-1.269,.388,1.239)),
         (189,(-2.033,-.089,1.448),(-1.21,.416,1.224)),
         (200,(-2.156,-.06,1.431),(-1.168,.379,1.23)),
         (210,(-2.217,-.061,1.416),(-1.159,.356,1.224))],
        [(1,59),(16,47),(29,36),(41,31),(58,34),(82,36),(107,44),
         (131,53),(150,61),(157,54),(163,36),(168,24),(184,27),(199,32),(210,33)],.0032,.947,741)



def continuous():
    hide("dm_tray","ev_printout","dm_mug","dm_keys","ev_ochair","ev_tr_desk")
    # Low tray and sliding head, visible through the clear hood. The
    # perforations and carbon stripes are on the actual animated paper.
    grey=M("8 Printer case",(.381,.381,.309),rough=.447)
    cream=M("8 Light panel",(.581,.556,.453),rough=.601)
    dark=M("8 Keycap",(.031,.034,.048),rough=.64)
    steel_m=steel()
    green=M("8 Ready",(.091,.337,.027),emit=(.094,1.,.043),emit_strength=3.14)
    yellow=M("8 Feed",(.733,.514,.041),rough=.471)
    clear=M("8 Hood",(.098,.144,.213),rough=.124,alpha=.311,spec=.753)
    wood=M("8 Oak",(.26,.121,.053),tex="planks.png",rough=.516,tile=.277)
    box("8 Desk",(.797,2.001,.046),(-1.997,.301,.737),wood,.009)
    p=empty("8 Printer",(-1.978,-.367,.762))
    p.rotation_euler.z=1.197
    box("8 Base",(.489,.311,.097),(.0,.0,.05),grey,.013,parent=p)
    box("8 Cavity",(.381,.178,.046),(.0,-.02,.102),dark,.004,parent=p)
    box("8 Fascia",(.477,.078,.081),(.0,-.119,.121),cream,.01,parent=p)
    box("8 Edge",(.394,.012,.011),(-.018,-.156,.091),grey,.003,parent=p)
    print_on("8 Number","PD   481",(-.141,-.161,.124),.024,dark,parent=p)
    print_on("8 Legend","FEED     ON LINE",(.151,-.161,.108),.011,dark,parent=p)
    for i in (-1,1):
        box("8 End",(.089,.316,.146),(i*.207,.0,.101),cream,.014,parent=p)
        box("8 Tractor",(.058,.176,.069),(i*.164,.092,.13),grey,.008,parent=p)
        rod("8 Knob",(i*.231,.011,.148),(i*.278,.011,.148),.044,dark,19,parent=p)
        for k in range(10):
            box("8 Vent",(.029,.006,.004),(i*.219,.071+k*.008,.176),dark,.001,parent=p)
    for j in range(3):
        box("8 Key",(.032,.012,.019),(.104+.041*j,-.161,.139),yellow if j==1 else dark,.003,parent=p)
    feed=sphere("8 Pilot",(.212,-.164,.107),.006,green,parent=p)
    glow(green,[(k,2.1+1.71*cos(.442*k))for k in range(1,51,3)]+[(56,1.2),(203,1.247),(210,3.)])
    rod("8 Roller",(-.226,.046,.156),(.226,.046,.156),.049,dark,31,parent=p)
    rod("8 Runner",(-.197,-.06,.171),(.204,-.06,.171),.009,steel_m,15,parent=p)
    head=empty("8 Carriage")
    head.parent=p
    box("8 Grip",(.071,.071,.079),(.0,.0,.0),dark,.006,parent=head)
    box("8 Slider",(.041,.027,.057),(.0,-.019,.004),steel_m,.003,parent=head)
    key(head,"location",[(f,(x,-.041,.164))for f,x in
        ((1,.138),(13,-.117),(17,-.122),(21,-.06),(26,.117),(34,-.063),
          (42,.116),(48,-.124),(204,-.124),(210,-.024))])
    wire("8 Lead",[(.191,.122,.116),(.241,.197,.089),(.073,.258,.007),(-.311,.196,.009)],
       .008,dark,p)
    box("8 Cover",(.489,.141,.012),(.0,-.046,.224),clear,.004,(6,0,0),p)
    # Continuous paper. Duplicate the front graphic ink on its reverse so
    # chance glimpses between printer and desk never look like blank film.
    roll=empty("8 Listing")
    roll.parent=p
    paper=W.cloth("8 Paper",(.623,.663,.616),(.796,.793,.729),thread=.0019)
    sky=M("8 Pale bars",(.457,.579,.506),rough=.678)
    box("8 Feed",(.283,.001,.254),(.0,.0,.0),paper,.0003,parent=roll)
    for side in (-1,1):
        for i in range(19):
            sphere("8 Hole",(side*.134,.0,-.112+i*.0126),.00269,dark,(1.,.414,1.),roll)
        box("8 Edge",(.002,.002,.245),(side*.126,.0,.0),sky,.0002,parent=roll)
    rng=Random(883)
    for j in range(14):
        z=.077-.0131*j
        if j%2==0:box("8 Tint",(.249,.002,.012),(.0,.0,z),sky,.0004,parent=roll)
        for i in range(4):
            width=.041*rng.uniform(.416,1.)
            box("8 Printing",(width,.0029,.0018),(-.112+i*.057+width*.5,.0,z),dark,.0,parent=roll)
    print_on("8 Study","TRIAL   B       /       WK   06",(.0,-.0018,.104),.018,dark,parent=roll)
    key(roll,"location",[(f,(.0,.011,.142+z))for f,z in
         ((1,.0),(12,.0),(15,.034),(16,.034),(18,.062),(27,.062),(33,.081),
          (34,.081),(42,.122),(46,.122),(51,.14),(202,.14),(209,.157))])
    key(roll,"rotation_euler",[(f,(a,.0,.0))for f,a in
        ((1,-.094),(13,-.099),(17,-.18),(24,-.127),(31,-.231),(42,-.283),
          (51,-.117),(58,-.141),(91,-.139),(207,-.138),(210,-.177))])


def desk():
    ink=M("8 Biro",(.017,.029,.051),rough=.53)
    old=M("8 CRT trim",(.471,.416,.317),rough=.472)
    paper=W.cloth("8 Note",(.598,.364,.089),(.614,.429,.122),thread=.002)
    tape=M("8 Cloth tape",(.156,.146,.119),rough=.466)
    plastic=M("8 Frame",(.041,.044,.057),rough=.363)
    glaze=M("8 Coffee glaze",(.269,.047,.028),rough=.219)
    coffee=M("8 Coffee",(.031,.016,.013),rough=.131)
    stain=M("8 Coffee stain",(.081,.03,.014),rough=.638)
    # Monitor lip note taped on by one end. A torn and curled corner.
    pivot=empty("8 Console",(-1.844,.297,1.042))
    pivot.rotation_euler.z=pi*.5
    box("8 Lip",(.471,.019,.031),(.0,-.001,.161),old,.008,parent=pivot)
    for i in (-1,1):
        box("8 Edge",(.023,.021,.311),(.203*i,.003,.006),old,.006,parent=pivot)
    note=empty("8 Note",(.092,-.021,.213))
    note.parent=pivot
    note.rotation_euler=(.127,-.069,.042)
    box("8 Paper",(.163,.002,.076),(.0,.0,.0),paper,.0008,parent=note)
    print_on("8 Ink","CALL    NIGHTS",(.0,-.002,.011),.016,ink,parent=note)
    print_on("8 Ink","ext.  04",(.0,-.002,-.01),.014,ink,parent=note)
    box("8 Tape",(.039,.002,.043),(-.029,-.002,-.038),tape,.0004,(0,-7,0),note)
    for j in range(7):
        wire("8 Tear",[(-.044+j*.005,-.003,-.054),(-.044+j*.005,-.003,-.063+.004*sin(11*j))],.0016,tape,note)
    # Dented coffee mug with a broken ring on the desk.
    x,y=-1.823,.816
    for i in range(3):
        arc=[(x-.019*(i+1)+.051*cos(j*.21),y-.016+.046*sin(j*.21),.7611)for j in range(3,24)]
        wire("8 Stain",arc,.0013,stain)
    rod("8 Cup",(x,y,.761),(x,y,.876),.039,glaze,29,.054)
    ring("8 Rim",(x,y,.876),.052,.003,glaze)
    rod("8 Coffee",(x,y,.875),(x,y,.877),.048,coffee,33)
    ring("8 Handle",(x+.054,y,.819),.034,.008,glaze,V((.0,1.,.0)))
    for j in range(13):
        i=j*.03
        box("8 Vent",(.014,.004,.167),(-1.963-i,.066,1.069),plastic,.001)
    keyboard=empty("8 Keyboard",(-1.684,.218,.771))
    keyboard.rotation_euler.z=1.524
    box("8 Board",(.469,.141,.02),(.0,.0,.0),old,.005,parent=keyboard)
    for j in range(5):
        for i in range(17):
            cap=box("8 Key",(.023,.021,.016),(-.214+i*.026+.004*(j%2),-.048+j*.024,.014),ink if i in (13,16) else old,.004,parent=keyboard)
            if i in (8,10) and j==2:
                key(cap,"location",[(f+i-7,(*cap.location.xy,z))for f,z in
                   ((56,.014),(61,.007),(63,.014),(64,.014),(66,.008),(69,.014))])
    # Padded swivel chair with the upper lip clear when he rocks back.
    cloth=W.cloth("8 Upholstery",(.046,.056,.079),(.068,.083,.111),thread=.006)
    x,y=-1.093,.101
    rod("8 Post",(x,y,.089),(x,y,.46),.037,plastic)
    for i in range(5):
        u=tau*i/5.
        p=(x+.211*cos(u),y+.211*sin(u),.064)
        rod("8 Leg",(x,y,.097),p,.024,plastic)
        sphere("8 Wheel",(p[0],p[1],.041),.042,plastic)
    box("8 Pad",(.464,.513,.157),(x,y,.463),cloth,.071)
    box("8 Back post",(.067,.069,.429),(-.815,.079,.613),plastic,.024,(0,7,0))
    box("8 Back",(.132,.473,.431),(-.771,.091,.826),cloth,.051,(0,14,0))



def direct(tid,s,scene,actors,n):
    continuous()
    desk()
    for ob in bpy.context.scene.objects:
        if ob.type=="LIGHT" and ob.name.startswith("ev_trcrt"):
            ob.data.energy*=.121
        if ob.name in ("ev_sfridge","ev_sfridge_in"):
            ob.location.y+=.451
    grey=M("8 Cooler",(.171,.207,.186),metal=.263,rough=.413)
    for x in (-.861,-.039):
        box("8 Post",(.079,.627,1.89),(x,2.097,.945),grey)
    for z in (.067,1.827):
        box("8 Post",(.897,.627,.137),(-.45,2.097,z),grey)
    wire("8 Catch",[(-.107,1.802,1.017),(-.106,1.74,1.041),(-.107,1.741,.819),
                         (-.107,1.802,.831)],.018,steel())
    # The afternoon skips over the desk as a train passes outside. Cooler
    # screen light takes over when the camera gets inside the stripe.
    sun=bpy.data.objects.get("ev_tr_sun")
    if sun:
        aim(sun,(-1.673,.297,.859))
        sun.data.angle=.012
        intensity(sun,[(1,1.8),(23,2.031),(48,3.26),(64,2.8),(71,.55),
            (78,1.38),(81,.39),(86,2.7),(113,2.51),(163,2.69),(193,2.74)])
    bounce((-1.421,-.842,1.399),(-1.938,-.356,1.007),(1.,.713,.311),13.,.487,True)
    bounce((-1.761,1.581,1.879),(-1.136,.211,1.237),(1.,.479,.144),58.,.693,True)
    bounce((-.031,.427,1.681),(-1.078,.527,1.193),(.789,.69,.531),31.,.883)
    bounce((-1.762,.327,1.157),(-1.116,.471,1.168),(.297,.639,.917),
        [(1,2.),(40,2.),(86,2.9),(144,2.),(150,5.),(155,3.4),(198,1.93)],.361)
    bounce((-1.466,-.281,1.447),(-1.132,.279,1.173),(.377,.519,.68),
            [(1,2.4),(62,3.3),(157,4.4),(185,7.)],.476)
    focus(scene,[(1,.97),(16,1.124),(31,1.392),(43,1.673),(64,1.551),
        (84,1.422),(102,1.291),(121,.966),(139,.694),(153,.662),
        (159,.744),(166,.821),(172,.89),(181,.99),(198,1.121),(210,1.257)],5.472)
    exposure(scene,[(1,-.671),(18,-.836),(41,-.427),(64,-.516),(75,-.139),
        (88,-.519),(118,-.671),(154,-.777),(163,-.718),(174,-.611),(188,-.527),(209,-.44)])


def postcast(tid,s,scene,actors,n):
    from modern8_contact import plant
    from modern8_watch import align
    a=actors["patient"]
    b=actors["extra0"]
    collar_fit(a,-.005)
    collar_fit(b,.102)
    fabric=W.cloth("8 Rib",(.137,.163,.197),thread=.0021)
    W.arm_ring(a,"Right",fabric,-.023,-.006,.043,.023,"8 Inner cuff")
    # Two taps on the key bank, hitting the centre row with fingertips.
    path=[(1,(-1.537,.243,.862),1.),(41,(-1.545,.286,.847),1.),
          (57,(-1.548,.257,.862),1.),(62,(-1.548,.251,.847),1.),
          (65,(-1.563,.219,.856),1.),(68,(-1.56,.217,.847),1.),
          (77,(-1.539,.204,.854),1.),(121,(-1.524,.216,.857),1.),
          (149,(-1.519,.232,.864),1.),(159,(-1.581,.219,.954),1.),
          (167,(-1.636,.296,1.019),1.),(175,(-1.554,.34,.993),.943),
          (192,(-1.346,.47,.784),.413),(203,(-1.179,.39,.677),.237)]
    plant(a,"Right",path,[(1,(-1.301,.412,.684)),(140,(-1.317,.436,.67)),
          (167,(-1.473,.437,.761)),(179,(-1.314,.433,.667))])
    def keyboard(f):
        pitch=H.keyed([(1,.173),(54,.173),(62,.239),(66,.147),(68,.216),
            (75,.116),(146,.12),(155,.06),(164,-.193),(175,-.116),(185,.261)],f)
        return Quaternion(U,3.116)@Quaternion((.0,1.,.0),pitch)@Quaternion((1.,.0,.0),-.091)
    align(a,"Right",keyboard,[(1,1.),(170,1.),(186,.681),(199,.0)])
    # Left hand of standing colleague crosses to meet the right shoulder.
    # Animate both pats in the local frame of the seated shoulder.
    contact=[]
    guides=[]
    for j,(r,l) in enumerate(zip(a["bp"]["RightArm"],a["bp"]["LeftArm"])):
        f=j+1
        t=H.keyed([(1,.0),(148,.0),(157,.059),(166,.441),(172,.977),(174,1.),
               (180,.907),(184,1.),(186,1.),(197,.981),(210,.932)],f)
        rise=H.keyed([(1,.0),(152,.017),(167,.103),(174,.0),(179,.083),
              (184,.0),(194,.008),(203,.012),(210,.058)],f)
        p=r+V((-.023,.093,.143+rise))
        p=V((-1.188,.63,.936)).lerp(p,t)
        p.z+=.103*sin(t*pi)
        contact.append((f,tuple(p),1.))
        guides.append((f,(-.962,.521,.94+.041*t)))
    plant(b,"Left",contact,guides)
    def pat(f):
        return Quaternion(U,-2.297)@Quaternion((.0,1.,.0),.294)@Quaternion((1.,.0,.0),pi-.157)
    align(b,"Left",pat,[(1,.0),(147,.0),(158,.228),(171,1.),(209,1.)])
    # Carton of last night's print-outs in the free arm.
    chart=empty("8 Batch")
    fasten(chart,glove_space(b),(.086,.028,-.093),Matrix.Rotation(.381,4,"X"))
    leaf=cotton("Carbon copy")
    navy=W.cloth("8 Folder",(.039,.069,.116),thread=.003)
    box("8 Folder",(.214,.329,.038),(.0,.0,.0),navy,.007,parent=chart)
    box("8 Contents",(.219,.312,.026),(.008,.001,.0),leaf,.004,parent=chart)

